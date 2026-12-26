# TC2001 — Fund Transfer API

**Application:** ParaBank  
**Layer:** API — Karate DSL  
**Priority:** High  
**Tags:** `@TC2001 @api @regression`

## Objective

Verify that an authenticated customer can create a savings account, deposit funds, transfer funds from the primary account, and retrieve the resulting transaction through the API.

## Preconditions

- ParaBank API is available in the QA environment.
- Reuse the existing `@BS_ApiSession` session setup concept when present; do not create a duplicate authentication helper.
- Use customer/account identifiers and unique test data from the configured QA environment. Do not hardcode credentials, tokens, or environment URLs.
- If setup creates or changes persistent state, pair it with the repository's matching `@AS_*` cleanup/revert behavior.

## Positive Scenario

1. Authenticate or reuse the prepared API session.
2. Create a **SAVINGS** account for the prepared customer, using the primary account as the funding source when required.
3. Verify the account-creation response succeeds and capture the generated numeric savings account ID.
4. Deposit the requested test amount into the savings account using the supported ParaBank deposit operation.
5. Transfer a smaller positive amount from the primary account to the savings account.
6. Query the relevant account's transaction history.
7. Use Karate JsonPath to select the transaction associated with the transfer and verify its amount, type/description, and target account details against the response contract.

## Expected Results

- Account creation, deposit, and transfer return successful responses with the expected response shape.
- The generated savings account ID is numeric and is used consistently in subsequent requests.
- The transaction history contains the transfer entry with the requested amount and correct destination.
- No failure is hidden by weakening response assertions or swallowing errors.

## Negative Sub-case: Invalid Target Account

Repeat the transfer request with a syntactically valid but nonexistent target account ID. The API must reject the request with HTTP **400** and must not create a successful transfer transaction. Preserve the failure if the application instead returns success or an unexpected server error; report it as a possible application defect.
