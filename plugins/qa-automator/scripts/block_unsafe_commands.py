#!/usr/bin/env python3
"""Block unsafe commands for Claude Code and GitHub Copilot CLI hooks."""

import json
import os
import re
import shlex
import sys
from urllib.parse import urlparse


def command_from_payload(payload):
    if "tool_name" in payload or "tool_input" in payload:
        tool_input = payload.get("tool_input")
        if not isinstance(tool_input, dict):
            return "claude", ""
        command = tool_input.get("command", "")
        return "claude", command if isinstance(command, str) else ""

    if "toolName" in payload or "toolArgs" in payload:
        tool_args = payload.get("toolArgs", {})
        if isinstance(tool_args, str):
            try:
                tool_args = json.loads(tool_args)
            except json.JSONDecodeError:
                print("Unsafe-command check skipped: malformed Copilot toolArgs JSON.", file=sys.stderr)
                return "copilot", ""
        if not isinstance(tool_args, dict):
            return "copilot", ""
        for key in ("command", "cmd"):
            command = tool_args.get(key)
            if isinstance(command, str):
                return "copilot", command
        return "copilot", ""

    return "", ""


def remove_item_targets_project(command):
    if not re.search(r"\bRemove-Item\b", command, re.IGNORECASE):
        return False
    if not re.search(r"(?:-Recurse\b.*-Force\b|-Force\b.*-Recurse\b)", command, re.IGNORECASE):
        return False

    try:
        tokens = shlex.split(command, posix=False)
    except ValueError:
        tokens = command.split()

    for token in tokens:
        if token.startswith("-"):
            continue
        normalized = token.strip("\"'").replace("/", "\\").rstrip("\\")
        if normalized in ("", ".", "..", "\\") or re.fullmatch(r"[A-Za-z]:", normalized):
            return True
        if re.fullmatch(r"\.\.(?:\\\.\.)*", normalized):
            return True
        if ".git" in normalized.casefold():
            return True
        try:
            if os.path.normcase(os.path.abspath(token.strip("\"'"))) == os.path.normcase(os.getcwd()):
                return True
        except (OSError, ValueError):
            continue
    return False


def delete_url_is_local_or_qa(command):
    match = re.search(r"\bcurl\b(?P<args>[^;\r\n]*)", command, re.IGNORECASE)
    if not match or not re.search(
        r"(?:-X\s*=?\s*DELETE|--request(?:=|\s+)DELETE)", match.group("args"), re.IGNORECASE
    ):
        return None

    urls = re.findall(r"https?://[^\s\"'<>]+", match.group("args"), re.IGNORECASE)
    if not urls:
        return False
    for raw_url in urls:
        try:
            hostname = (urlparse(raw_url.rstrip("),;")).hostname or "").casefold()
        except ValueError:
            return False
        qa_host = re.search(r"(?:^|[.-])qa\d*(?:$|[.-])", hostname) is not None
        if hostname in ("localhost", "127.0.0.1", "::1") or qa_host:
            continue
        return False
    return True


def block_reason(command):
    destructive_patterns = (
        (r"\brm\s+-[^\s]*(?:rf|fr)[^\s]*(?:\s|$)", "recursive force-delete command (rm -rf)"),
        (r"\bdel(?:ete)?\s+/f\s+/s\s+/q\b", "recursive forced delete command (del /f /s /q)"),
        (r"\bgit\s+push\b(?:(?![;&|]).)*(?:--force(?:-with-lease)?\b|(?:^|\s)-f(?:\s|$))", "forced git push"),
        (r"\bgit\s+reset\s+--hard\b", "hard git reset"),
        (r"\bgit\s+clean\s+-[^\s]*f[^\s]*d[^\s]*x", "destructive git clean (git clean -fdx)"),
        (r"\bDROP\s+TABLE\b", "DROP TABLE statement"),
        (r"\bTRUNCATE\s+TABLE\b", "TRUNCATE TABLE statement"),
    )
    for pattern, reason in destructive_patterns:
        if re.search(pattern, command, re.IGNORECASE):
            return "Blocked unsafe command: " + reason + "."

    if remove_item_targets_project(command):
        return "Blocked unsafe command: Remove-Item -Recurse -Force targets a root or project path."

    delete_locality = delete_url_is_local_or_qa(command)
    if delete_locality is False:
        return "Blocked unsafe command: curl DELETE is allowed only for localhost or an explicitly QA host."

    production_patterns = (
        r"(?i)(?:^|\s)-D(?:karate\.)?env\s*=\s*[\"']?(?:prod|production)\b",
        r"(?i)(?:^|\s)--?environment(?:=|\s+)[\"']?(?:prod|production)\b",
        r"(?i)\.(?:production|prod)\.",
        r"(?i)\b(?:https?://)?(?:[a-z0-9-]+\.)*(?:prod|production)(?:-[a-z0-9-]+)?\.[a-z]{2,}\b",
    )
    if any(re.search(pattern, command) for pattern in production_patterns):
        return "Blocked unsafe command: command targets an obvious production environment or hostname."

    return None


def main():
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        print("Unsafe-command check skipped: malformed hook JSON ({}).".format(error), file=sys.stderr)
        return 0

    if not isinstance(payload, dict):
        print("Unsafe-command check skipped: hook payload is not a JSON object.", file=sys.stderr)
        return 0

    runtime, command = command_from_payload(payload)
    reason = block_reason(command)
    if reason:
        if runtime == "copilot":
            print(
                json.dumps(
                    {
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason,
                    }
                )
            )
        else:
            print(reason, file=sys.stderr)
        return 0 if runtime == "copilot" else 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
