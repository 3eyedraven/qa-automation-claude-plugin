# Tagging and Lifecycle Hook Policy

## Required Traceability Tags

Every automated scenario must carry:

- Exactly one traceability tag: `@<TC_ID>` (for example, `@TC1001` or `@TC2001`)
- One layer tag: `@ui` or `@api`
- One suite tag: `@smoke`, `@regression`, `@negative`, or `@security`

Example:

```gherkin
@TC1001 @ui @smoke
Scenario: A customer signs in with valid credentials
```

## Hook Naming and Lifecycle

- Configuration hooks use `@BS_<SetupAction>` and run as BeforeScenario hooks.
- Revert or cleanup hooks use `@AS_<RevertAction>` and run as AfterScenario hooks.

## Reuse-First Rule

Before creating a hook:

1. Scan `src/test/java/com/qa/ui/steps/Hooks.java`.
2. Scan `src/test/resources/features/api/common/` for reusable `@ignore` helpers.
3. Reuse existing setup, revert, session, and cleanup behavior whenever it matches the scenario.

Do not duplicate lifecycle logic already provided by a repository hook or helper.

## Pairing Rule

Whenever a scenario uses a `@BS_*` hook that creates records, modifies configuration, or alters state, add or reuse its matching `@AS_*` revert hook. The pair must make tests idempotent and parallel-safe.

## Example Catalog

| Setup hook | Revert/cleanup hook | Purpose |
|---|---|---|
| `@BS_CreateFreshUser` | `@AS_CleanupUser` | Create and remove a user unique to the scenario |
| `@BS_SeedAccount` | `@AS_DeleteOrResetAccount` | Seed account data and restore it afterward |
| `@BS_ApiSession` | `@AS_ClearSession` | Establish and invalidate API session state |
| `@BS_EnableFeatureConfig` | `@AS_RevertFeatureConfig` | Temporarily enable a feature and restore prior configuration |
