#!/usr/bin/env python3
"""Report common test hygiene issues for Claude Code and GitHub Copilot CLI."""

import json
import os
import re
import sys


SAFE_MARKERS = ("safe:", "test label", "config key", "placeholder", "example only")


def feature_issues(lines):
    issues = []
    pending_tags = []
    setup_hooks = False
    revert_hooks = False
    scenario_pattern = re.compile(r"^\s*Scenario(?:\s+Outline)?\s*:", re.IGNORECASE)

    for line_number, line in enumerate(lines, 1):
        tags = re.findall(r"@[\w-]+", line)
        if tags:
            pending_tags.extend(tags)
            setup_hooks = setup_hooks or any(tag.startswith("@BS_") for tag in tags)
            revert_hooks = revert_hooks or any(tag.startswith("@AS_") for tag in tags)
            continue
        if scenario_pattern.match(line):
            if not any(re.fullmatch(r"@TC\d+", tag) for tag in pending_tags):
                issues.append(
                    "line {}: Scenario is missing a @TC<number> traceability tag immediately above it.".format(
                        line_number
                    )
                )
            pending_tags = []
        elif line.strip() and not line.lstrip().startswith("#"):
            pending_tags = []

    if setup_hooks and not revert_hooks:
        issues.append("file: @BS_ setup tag(s) found without any @AS_ revert/cleanup tag.")
    return issues


def java_issues(lines):
    issues = []
    for line_number, line in enumerate(lines, 1):
        if re.search(r"Thread\.sleep\s*\(", line):
            issues.append("line {}: replace Thread.sleep with an explicit WebDriverWait.".format(line_number))

        if any(marker in line.casefold() for marker in SAFE_MARKERS):
            continue
        if re.search(r"\b(?:password|apiKey)\s*=\s*[\"'][^\"']+[\"']", line):
            issues.append(
                "line {}: move the hardcoded password/apiKey value to safe test configuration.".format(
                    line_number
                )
            )
    return issues


def payload_target(payload):
    if "tool_name" in payload or "tool_input" in payload:
        tool_input = payload.get("tool_input")
        if not isinstance(tool_input, dict):
            return "claude", None
        return "claude", tool_input.get("file_path")

    if "toolName" in payload or "toolArgs" in payload:
        tool_args = payload.get("toolArgs", {})
        if isinstance(tool_args, str):
            try:
                tool_args = json.loads(tool_args)
            except json.JSONDecodeError:
                print("Hygiene check skipped: malformed Copilot toolArgs JSON.", file=sys.stderr)
                return "copilot", None
        if not isinstance(tool_args, dict):
            return "copilot", None
        path = next(
            (
                tool_args[key]
                for key in ("path", "file_path", "filePath")
                if isinstance(tool_args.get(key), str) and tool_args[key]
            ),
            None,
        )
        return "copilot", path

    return "", None


def main():
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        print("Hygiene check skipped: unexpected PostToolUse JSON ({})".format(error), file=sys.stderr)
        return 0

    try:
        if not isinstance(payload, dict):
            print("Hygiene check skipped: hook payload is not a JSON object.", file=sys.stderr)
            return 0
        runtime, path = payload_target(payload)
        if not isinstance(path, str) or not path.lower().endswith((".java", ".feature", ".js")):
            return 0
        if not os.path.isfile(path):
            return 0
        with open(path, "r", encoding="utf-8") as source:
            lines = source.readlines()
    except (OSError, UnicodeError, AttributeError, TypeError) as error:
        print("Hygiene check skipped: unable to inspect edited file ({})".format(error), file=sys.stderr)
        return 0

    extension = os.path.splitext(path)[1].lower()
    if extension == ".java":
        issues = java_issues(lines)
    elif extension == ".feature":
        issues = feature_issues(lines)
    else:
        issues = []

    if issues:
        message = "QA hygiene warnings for {}:\n{}".format(
            path, "\n".join("- " + issue for issue in issues)
        )
        if runtime == "copilot":
            print(json.dumps({"additionalContext": message}))
            return 0
        print(message, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
