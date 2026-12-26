# TC1001 — Open a Savings Account

**Application:** ParaBank  
**Layer:** UI — Selenium 4 / Cucumber  
**Priority:** High  
**Tags:** `@TC1001 @ui @smoke`

## Objective

Verify that an authenticated customer can open a new savings account from Accounts Overview and that ParaBank displays the newly generated numeric account ID.

## Preconditions

- ParaBank is available in the QA environment.
- A fresh authenticated customer is prepared using the existing `@BS_CreateFreshUser` setup concept.
- The corresponding `@AS_CleanupUser` cleanup concept removes the test customer and its data after the scenario.
- The customer has an eligible existing account to use as the opening deposit source, if required by the application.
- The environment URL and credentials come from QA configuration; do not embed them in the feature or Java code.

## Scenario

1. Sign in as the prepared customer.
2. Open **Accounts Overview**.
3. Select the action to open a new account.
4. Choose account type **SAVINGS**.
5. Select the eligible source account when prompted and submit the request.

## Expected Results

- The account-opening request succeeds without hiding application errors.
- The confirmation shows that the new account was opened.
- The new account ID is present, numeric, and distinct from the source account ID.
- The new savings account appears in the customer's account overview.
- The `@AS_CleanupUser` cleanup concept runs after the scenario, including on scenario failure where supported by the framework.
