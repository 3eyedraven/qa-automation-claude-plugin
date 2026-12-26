# Java, Selenium, and Karate Repository Conventions

## Runtime and Dependencies

Use a unified Java/Maven suite with these target conventions:

- Java runtime: Java 25
- Maven compiler release: `maven.compiler.release` 17
- Karate JUnit 5: `karate-junit5` 1.5.2
- Selenium Java: `selenium-java` 4.54.0
- Cucumber Java: `cucumber-java` 7.34.1

Verify the target repository's existing dependency versions and conventions before introducing changes.

## UI Paths

- Java source: `src/test/java/com/qa/ui/base/`
- Page Objects: `src/test/java/com/qa/ui/pages/`
- Step definitions: `src/test/java/com/qa/ui/steps/`
- Cucumber runners: `src/test/java/com/qa/ui/runners/`
- UI features: `src/test/resources/features/ui/`
- QA configuration: `src/test/resources/config/qa.properties`

## API Paths

- Karate runners: `src/test/java/com/qa/api/runners/`
- API features: `src/test/resources/features/api/`
- Common or helper features: `src/test/resources/features/api/common/`
- Shared helper features may use `@ignore`
- Schemas: `src/test/resources/schemas/`
- Payloads: `src/test/resources/payloads/`
- Karate configuration: `src/test/resources/karate-config.js`

## Shared Utilities

- `ConfigReader`: centralizes environment configuration and CLI property access.
- `TestDataGenerator`: generates unique, collision-resistant test data. Access it from Karate with:

  ```javascript
  Java.type('com.qa.common.TestDataGenerator')
  ```

- `MarkdownRunLogger`: writes run diagnostics to `docs/LATEST_RUN_DIAGNOSTICS.md` and overwrites that file on each run.

## Targeted UI Run

```bash
mvn test -Dtest=UiTestRunner -Denv=qa -Dheadless=true -Dcucumber.filter.tags="@<TC_ID>"
```

If supported, override the QA UI base URL with:

```bash
mvn test -Dtest=UiTestRunner -Denv=qa -Dheadless=true -Dcucumber.filter.tags="@<TC_ID>" -Dui.base.url=<QA_SERVER_URL>
```

Verify the exact `ConfigReader` key name before using the override.

## Targeted API Run

```bash
mvn test -Dtest=ApiKarateRunner -Dkarate.env=qa -Dkarate.options="--tags @<TC_ID>"
```

Check `karate-config.js` before injecting a custom server URL override.

## Failure Evidence

Prefer these evidence locations:

- `docs/LATEST_RUN_DIAGNOSTICS.md`
- `target/cucumber-ui-reports/cucumber.json`
- `target/cucumber-ui-reports/cucumber-ui.html`
- `target/karate-reports/karate-summary.html`
- Embedded Cucumber screenshots on UI failures
