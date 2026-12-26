# Bounded Self-Healing Policy

## Retry Configuration

- `DEFAULT_MAX_ATTEMPTS = 5`
- Parse an optional retry override from `$ARGUMENTS`.
- Supported examples include `"try 8 times"`, `"retry 10 times"`, `"max attempts: 3"`, and `"1 attempt only"`.
- Clamp sanity guard: if the note asks for more than 15 attempts, pause and ask the user for confirmation before proceeding.

The retry loop edits code only between attempts and applies one targeted fix per failure.

## Classification Decision Matrix

Before editing code, classify the failure:

1. **Locator / DOM drift**: inspect the page, DOM, and screenshot. Update the Page Object locator cleanly. Prefer `By.id`, `By.name`, semantic CSS, and stable accessibility attributes over brittle absolute XPath.
2. **Timing / synchronization flake**: refine the explicit `WebDriverWait` condition in `BasePage` or the Page Object. Never use `Thread.sleep`.
3. **Test data / session state collision**: use unique data from `TestDataGenerator`, or add/fix a paired `@BS_*` / `@AS_*` hook.
4. **Assertion / contract mismatch**: re-check the specification against the actual response or UI state. Fix the test only if its expectation contradicts the spec; otherwise flag a possible application defect.
5. **Environment / server outage**: HTTP 500, connection refused, missing target host, or another clear server/environment outage is an immediate environment/server blocker. Stop retrying and report it.

## Exhausted-Retry Fallback Report

When all attempts are exhausted, stop editing and save this exact Markdown structure to `docs/automation-reports/<TC_ID>_report.md`:

```markdown
# <TC_ID> Automation Report

## Metadata
- TC ID:
- Target:
- Layer:
- Date:
- Attempts:
- Maximum Attempts:

## Summary of Files Added/Modified
- 

## Hooks Used
- Setup:
- Revert:
- Reuse or Added:

## Attempt-by-Attempt Table
| Attempt | Result | Classification | Fix Applied | Evidence |
|---|---|---|---|---|

## Last Failure Evidence & Screenshot/Log Paths
- Diagnostics:
- HTML/JSON report:
- Screenshot:
- Log:

## Likely Classification
- 

## Recommended Human Next Step
- 
```
