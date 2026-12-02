# Java / Kotlin TDD Specifics

## Test Execution

- Run Maven tests via `unit-test-runner` (`agents/skills/unit-test-runner/maven.md`, which owns Maven JDK and execution flags)
- Selectors: `-Dtest=ClassNameTest` (class) or `-Dtest=ClassNameTest#methodName` (method)

## Naming Conventions

- Test class: `<ClassUnderTest>Test` (e.g., `OrderServiceTest`)
- Test method (Java): `shouldDoSomething_whenCondition` or `@DisplayName` annotation
- Test method (Kotlin): backtick names, `` `should do something when condition` ``

## Frameworks

- JUnit 5 preferred (Jupiter)
- AssertJ for fluent assertions
- Mockito for mocks (use sparingly, prefer real collaborators)
- Kotlin: consider MockK for idiomatic Kotlin mocking

## Spring-Specific

- Use `@SpringBootTest` only for integration tests
- Prefer `@WebMvcTest`, `@DataJpaTest`, `@JsonTest` for sliced unit tests
- Use `@MockBean` / `@SpyBean` only at slice boundaries
- Constructor injection makes classes naturally testable without Spring context
