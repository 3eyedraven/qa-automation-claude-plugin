# Automation Guardrails

## Correctness and Defect Integrity

- Never invent test requirements or manufacture coverage that was not specified.
- Never hide a real application bug, including HTTP 500 server crashes or broken UI behavior, by weakening assertions, reducing expected results, catching and swallowing failures, or making a failed test pass.
- A test failure must remain visible unless the specification clearly contradicts the observed behavior. In that case, fix the test expectation and document the correction.

## Selenium and Synchronization

- Never use `Thread.sleep(...)` in Selenium UI code.
- Use explicit `WebDriverWait` conditions through `BasePage` and Page Objects.
- Keep waits bounded, explicit, and aligned with observable UI state.

## Cucumber Architecture

- Keep Cucumber step definitions thin.
- Do not place raw `By.*` locators or HTTP calls inside step definitions. Delegate UI interactions to Page Objects and API interactions to appropriate runners, helpers, or Karate features.
- Keep assertions out of Page Objects. Page Objects must return state, text, or booleans to step definitions, where assertions belong.

## Configuration and Secrets

- Never hardcode environment URLs, tokens, passwords, or other secrets in `.feature` files or Java classes.
- Read configuration through `ConfigReader`, `karate-config.js`, or CLI `-D` properties.
- Keep environment-specific values in the appropriate QA configuration files or test invocation.

## Shared-State Safety

- Require explicit user confirmation before:
  - overwriting shared configuration files;
  - disabling existing tests with `@ignore`;
  - modifying non-QA or production endpoints.
- Use thread-safe patterns for parallel execution: `ThreadLocal<WebDriver>`, `ThreadLocalRandom`, and UUID-based unique test data.
