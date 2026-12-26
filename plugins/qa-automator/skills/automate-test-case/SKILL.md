---
name: automate-test-case
description: Automate a test case by ID against a target QA server URL using repository rules, @TC/@BS_*/@AS_* hooks, and a bounded self-healing verification loop.
argument-hint: "<TC_ID> <QA_SERVER_URL> [optional note, e.g. 'retry 8 times']"
disable-model-invocation: true
allowed-tools: Read, Glob, Grep, Edit, Write, Bash
---

# Automate Test Case

Parse `$ARGUMENTS` and perform the following workflow.

1. Parse `<TC_ID>`, `<QA_SERVER_URL>`, and the optional `[NOTE]`.
   - `<TC_ID>` must match `TC\d+`.
   - `<QA_SERVER_URL>` must be an `http://` or `https://` non-production URL.
   - Stop and ask the user for missing values or if a URL appears to target production.

2. Read all four rule files under `references/` first, before making a plan or edit:
   - `automation-guardrails.md`
   - `java-selenium-karate.md`
   - `hook-catalog.md`
   - `self-heal-policy.md`

3. Fetch the test case specification:
   - Check whether a test-management MCP tool, such as Rally or Jira, is active.
   - Otherwise, search the target workspace first for `specs/<TC_ID>*.md`, then `examples/specs/<TC_ID>*.md`.
   - Marketplace-installed plugins are cached independently and cannot rely on `../../` paths escaping above the plugin root. Do not search outside the target workspace or plugin root for bundled examples.
   - If no specification is found, stop cleanly and ask the user to supply it.

4. Inspect the target repository:
   - Read `pom.xml`, existing `.feature` files, `Hooks.java`, Page Objects, `karate-config.js`, `common/` helpers, and `ConfigReader`.
   - Decide whether the scenario belongs to UI or API.
   - Prefer the most relevant existing `.feature` file. Create a new `.feature` file only when no existing file aligns with the module or domain.

5. Select or reuse existing lifecycle hooks:
   - Reuse `@BS_*` and `@AS_*` hooks or API `@ignore` helpers where possible.
   - Add a paired hook only when the scenario needs new setup or revert behavior.
   - Always attach `@<TC_ID>`, the `@ui` or `@api` layer tag, and a suite tag.

6. Implement minimal, clean code:
   - Add or update the selected Gherkin scenario.
   - Add only the Page Object or step-definition changes required for UI coverage.
   - Add only the required Karate schema, payload, feature, or helper changes for API coverage.

7. Execute the bounded self-healing loop:
   - Parse retry overrides from the optional note: `"try 8 times"`, `"retry 10 times"`, `"max attempts: 3"`, or `"1 attempt only"`.
   - Use `DEFAULT_MAX_ATTEMPTS = 5` unless a valid note overrides it.
   - If more than 15 attempts are requested, pause and obtain confirmation before exceeding 15.
   - Run the targeted Maven command for the detected layer:
     - UI: `mvn test -Dtest=UiTestRunner -Denv=qa -Dheadless=true -Dcucumber.filter.tags="@<TC_ID>"`
     - API: `mvn test -Dtest=ApiKarateRunner -Dkarate.env=qa -Dkarate.options="--tags @<TC_ID>"`
   - If the run passes, stop and invoke the `test-reviewer` checklist.
   - If it fails, inspect `docs/LATEST_RUN_DIAGNOSTICS.md`, JSON/HTML reports, and UI screenshots. Classify the failure and apply one targeted fix.
   - Retry only within the remaining attempt limit.
   - Stop immediately for HTTP 500, connection refusal, missing target host, or another clear environment/server blocker.

8. Report the result:
   - On success, print a crisp completion summary: files touched, feature file selected, hooks reused or added, attempts taken, and a command to re-run the scenario.
   - If the run is still failing after `MAX_ATTEMPTS`, stop editing and write `docs/automation-reports/<TC_ID>_report.md` using the exact fallback template in `references/self-heal-policy.md`.
