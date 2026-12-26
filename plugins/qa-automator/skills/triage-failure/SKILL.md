---
name: triage-failure
description: Read QA diagnostics and failure evidence to classify a test failure without editing code.
argument-hint: "[optional diagnostics path or TC_ID]"
disable-model-invocation: true
allowed-tools: Read, Glob, Grep
---

# Triage Failure

Perform a read-only diagnosis of the supplied test failure.

1. Resolve the diagnostics input from `$ARGUMENTS`.
   - Prefer `docs/LATEST_RUN_DIAGNOSTICS.md`.
   - If `$ARGUMENTS` supplies a diagnostics path, read that path.
   - If `$ARGUMENTS` supplies a `TC_ID`, locate its report under `docs/automation-reports/` and use the diagnostics paths referenced there.

2. Read:
   - `docs/LATEST_RUN_DIAGNOSTICS.md` or the supplied diagnostics file.
   - Failure screenshots and logs referenced by the diagnostics.
   - The referenced `.feature` file and related Page Object or Karate feature files.

3. Do not edit or create code or files.

4. Classify the verdict as one of:
   - **Locator Drift**
   - **Wait Flake**
   - **Data Issue**
   - **Spec Mismatch**
   - **Server Bug**
   - **Unconfirmed**

5. Output:
   - A concise verdict.
   - The evidence supporting it.
   - A proposed fix without applying it.
   - A separate application-defect or environment-blocker note when HTTP 500, server crash, connection refusal, or broken UI behavior is confirmed.
