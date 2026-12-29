# QA Automator — Cross-CLI Plugin Reference

An open-source reference architecture for AI-assisted QA automation across Java, Maven, Selenium 4, Cucumber BDD, and Karate DSL.

## Clean-room disclaimer

This repository demonstrates plugin patterns inspired by production QA workflows. It contains zero proprietary code, credentials, or internal URLs. ParaBank is used only as a public example application and for illustrative test specifications; this repository does not include or claim to be the `unified-qa-automation-suite`.

`YOUR_NAME` in both marketplace and plugin manifests is a placeholder to update before publishing.

## Dual-runtime compatibility

The plugin keeps one shared copy of `skills/` and `scripts/`. Each client has its own metadata and hook envelope, while the shared Python scripts detect the runtime's input format.

| Component | Claude Code CLI | GitHub Copilot CLI | VS Code |
|---|---|---|---|
| Marketplace | `.claude-plugin/marketplace.json` | `.github/plugin/marketplace.json` | Copilot plugin catalog; marketplace discovery depends on the installed VS Code version |
| `plugin.json` | `.claude-plugin/plugin.json` | Agent Plugins 1.0 `plugin.json` at the plugin root | Agent Plugins 1.0 root manifest |
| `skills/` | Shared skill folders with `SKILL.md` | Same shared Agent Skills folders | Same portable skill folders |
| Agents | `agents/*.md` | `com.github.copilot/agents/*.agent.md` | Copilot-namespaced agents, subject to current VS Code plugin support |
| Hooks | `hooks/hooks.json` (Claude hook schema) | `com.github.copilot/hooks/hooks.json` (Copilot hook schema v1) | Hook behavior is client-specific; verify support in your installed version |
| MCP | Existing `.mcp.json` (inactive examples; unchanged) | Root `mcp.json` (valid Agent Plugins config, empty/offline by default) | Root Agent Plugins `mcp.json`; no server is enabled by default |
| Shared `scripts/` | Same Python scripts; Claude JSON input and exit-code feedback | Same Python scripts; Copilot JSON input/output decisions | Scripts are not automatically wired to VS Code hook events by this repository |

Copilot custom-agent `tools` frontmatter is intentionally omitted: available read-only tool aliases can vary by Copilot CLI version. Both agent instructions explicitly prohibit edits and shell commands. Verify current `copilot` documentation before adding a tool allowlist for stronger runtime enforcement.

## Architecture and workflow

```text
Marketplace Add/Install
        |
        v
/qa-automator:automate-test-case <TC_ID> <QA_URL> [NOTE]
        |
        v
Load shared skills/automate-test-case/references/*.md rules
        |
        v
Fetch Spec (MCP or workspace specs/*.md)
        |
        v
Smart Feature Placement + @TC/@BS_*/@AS_* Hooks
        |
        v
Targeted mvn test
        |
        v
Self-Heal Loop (default 5, note override)
       / \
      /   \
 Pass     Exhausted retries
  |              |
  v              v
Reviewer     Exhausted Retry Report
Checklist    docs/automation-reports/<TC_ID>_report.md
```

The automation skill is opt-in (`disable-model-invocation: true`), uses the supplied test case ID and QA URL, and follows repository rules before making changes. Failures caused by a server outage or application defect are surfaced rather than hidden or retried fruitlessly.

The invocation name stays `automate-test-case` or `triage-failure` in both CLIs. Claude Code additionally prefixes plugin skills, for example `/qa-automator:automate-test-case`.

## Install and verify: Claude Code CLI

Validate and start the local plugin from the repository root:

```bash
claude plugin validate .
claude --plugin-dir ./plugins/qa-automator
```

After publishing, add the marketplace and install the plugin:

```text
/plugin marketplace add <your-github-username>/qa-automation-claude-plugin
/plugin install qa-automator@qa-automation-marketplace
```

## Install and verify: GitHub Copilot CLI

Install Copilot CLI using either supported package method:

```bash
npm install -g @github/copilot
```

On Windows, the alternative is:

```powershell
winget install GitHub.Copilot
```

Add the marketplace and install the plugin:

```text
copilot plugin marketplace add <your-github-username>/qa-automation-claude-plugin
copilot plugin install qa-automator@qa-automation-marketplace
```

The requested local development install command is:

```text
copilot plugin install ./plugins/qa-automator
```

Current Copilot CLI documentation notes that direct local-path installation may be deprecated or unavailable. If so, load the plugin for a development session with:

```bash
copilot --plugin-dir ./plugins/qa-automator
```

Verify discovery and component loading:

```text
copilot plugin list
/skills list
/agent
```

Example skill invocations:

```text
/automate-test-case TC1001 https://qa.example.test "retry 8 times"
/triage-failure TC1001
```

Use `/skills list` to confirm the names available in the installed CLI version.

The sample URL is illustrative only. Use a non-production QA URL for real runs, and confirm the target repository's configuration keys and Maven runner names before execution.

## VS Code

The root `plugin.json`, shared skills, and root `mcp.json` use the Agent Plugins 1.0 layout. VS Code's supported plugin components and marketplaces are version-dependent; use the Plugins UI and check the VS Code Agent Plugin reference for current support. Copilot-specific agent definitions are under `com.github.copilot/agents/`. This repository does not claim that the Copilot CLI hook payload/output contract is interchangeable with VS Code hook events.

## Shared rules and stack conventions

| Component | Purpose |
|---|---|
| `skills/` | Current skill-based workflows; shared between supported Agent Plugins clients instead of the legacy `commands/` layout. |
| `skills/automate-test-case/references/` | Reusable guardrails, repository conventions, lifecycle-hook policy, and retry policy beside the skill that consumes them. This avoids relying on plugin-root `CLAUDE.md`, which Claude Code does not load as plugin instructions. |
| `agents/` and `com.github.copilot/agents/` | Bounded, read-only failure triage and test review in each client's agent format. |
| `hooks/hooks.json` and `com.github.copilot/hooks/hooks.json` | Runtime-specific lifecycle wiring. Claude's unsafe-command hook blocks with exit code `2`; Copilot's `preToolUse` hook returns a JSON deny decision with exit code `0`. |
| `scripts/` | One shared Python 3 standard-library implementation for destructive-command checks and test hygiene; no pip packages are required. |
| `mcp.json` | Strict Agent Plugins 1.0 MCP config. It has no active servers so the plugin works offline. |
| `examples/mcp/mcp.templates.json` | Non-loaded opt-in Rally and Playwright examples. Copy a configured server entry into your own workspace `.mcp.json` or `~/.copilot/mcp-config.json` only when you want live MCP integration. |

The MCP template contains placeholders `${RALLY_API_KEY}` and `${RALLY_WORKSPACE_URL}`, not real credentials. Replace them with locally configured values using the mechanisms supported by your MCP host. Agent Plugins 1.0 treats packaged environment/header values as literal package data; do not rely on variable expansion in this plugin's `mcp.json`. The Rally command is only a path placeholder for a locally configured Rally MCP server. The Playwright example runs `npx @playwright/mcp@latest` and may require network access. The plugin and bundled `examples/specs/` work offline without either server.

The stack conventions are modeled as a concrete example of a unified Java/Maven QA suite: Java 25 runtime, Maven compiler release 17, Selenium 4, Cucumber, and Karate. See [java-selenium-karate.md](plugins/qa-automator/skills/automate-test-case/references/java-selenium-karate.md) for example paths and targeted commands; always verify the actual target repository before using them.

## Hook runtime notes

Claude hooks use `python3` by default. On Windows, if any version of `python3` is unavailable, change the interpreter in `hooks/hooks.json` to `python` or `py -3`.

The Copilot hook commands use `${PLUGIN_ROOT}` in Bash and `$env:PLUGIN_ROOT` in PowerShell. Confirm placeholder/environment-variable expansion against the installed Copilot CLI version. If Windows only has `python` or `py -3`, update the PowerShell interpreter in `com.github.copilot/hooks/hooks.json` accordingly.

## Offline Python smoke tests

Run these from the repository root in a POSIX-compatible shell with Python 3. The unsafe Claude payload returns exit code `2` and writes the reason to stderr; the unsafe Copilot payload returns exit code `0` and writes a single deny JSON object to stdout:

```bash
printf '%s' '{"tool_name":"Bash","tool_input":{"command":"rm -rf /tmp/demo"}}' \
  | python3 plugins/qa-automator/scripts/block_unsafe_commands.py
echo $?  # 2

printf '%s' '{"toolName":"bash","toolArgs":"{\"command\":\"rm -rf /tmp/demo\"}"}' \
  | python3 plugins/qa-automator/scripts/block_unsafe_commands.py
echo $?  # 0; stdout contains permissionDecision=deny JSON
```

For hygiene feedback, create a deliberately untagged feature and pass its path in each runtime's payload:

```bash
printf '%s\n' 'Scenario: missing traceability tag' > /tmp/qa-hook-warning.feature

printf '%s' '{"tool_name":"Write","tool_input":{"file_path":"/tmp/qa-hook-warning.feature"}}' \
  | python3 plugins/qa-automator/scripts/check_test_hygiene.py
echo $?  # 2; warning is on stderr

printf '%s' '{"toolName":"write_file","toolArgs":{"filePath":"/tmp/qa-hook-warning.feature"}}' \
  | python3 plugins/qa-automator/scripts/check_test_hygiene.py
echo $?  # 0; stdout contains additionalContext JSON
```

Copilot `postToolUse` warnings are delivered as `additionalContext` because the edit has already completed; the hook cannot undo it. Malformed hook input is logged and safely skipped with exit code `0`.

## Sample specifications

- [TC1001 — Open a Savings Account](examples/specs/TC1001-open-savings-account.md)
- [TC2001 — Fund Transfer API](examples/specs/TC2001-fund-transfer-api.md)
