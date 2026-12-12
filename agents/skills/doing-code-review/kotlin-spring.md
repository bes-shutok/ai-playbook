# Language Overlay: Kotlin + Spring

Additional review context for Kotlin/Spring projects. Append to each sub-agent prompt.

## Kotlin-Specific Concerns

- In fail-open paths, handle `NotImplementedError` as recoverable when policy allows; in suspend code, rethrow `CancellationException` before handling, and rethrow `VirtualMachineError` unconditionally. Use `finally` for must-run cleanup when a failure could skip it.
- **Null safety**: Kotlin's type system distinguishes nullable (`T?`) from non-nullable (`T`). Flag:
  - Unnecessary `!!` (non-null assertion) when safe call (`?.`) or `let` would work
  - Platform types from Java interop used without null checks
  - Nullable return types where the caller always does `!!`: consider making non-nullable
- **Data classes**: verify `copy()` usage does not accidentally preserve stale state. If a data class has mutable internal state, `copy()` is shallow.
- **Coroutines**:
  - Verify `suspend` functions are called within proper coroutine scope
  - `GlobalScope.launch` leaks coroutines: use structured concurrency (`coroutineScope`, `supervisorScope`)
  - Exception handling: `launch` vs `async` have different exception propagation. `async` stores exceptions in `Deferred`; uncaught until `.await()`.
  - `Dispatchers.IO` for blocking calls; never block `Dispatchers.Default`
- **Extension functions**: verify they do not shadow member functions. Member functions always win in resolution.
- **Sealed classes/interfaces**: verify `when` expressions are exhaustive. Non-exhaustive `when` on sealed types compiles but misses future additions.
- **Companion object**: avoid putting heavy initialization in companion. It runs at class-load time and cannot be injected/mocked.

## Spring + Kotlin Integration

- **Constructor injection**: Kotlin classes with single constructor do not need `@Autowired`. Multiple constructors need explicit annotation.
- **`@Transactional` on suspend functions**: Spring's `@Transactional` does NOT work with coroutines by default. Use `TransactionalOperator` for reactive/coroutine transactions.
- **Transaction-manager begin hooks**: same Spring mapping as `java-spring.md`: treat framework callback arguments as framework-specific handles and verify their runtime type before invoking rollback or cleanup on them; audit the superclass cleanup contract when extending begin hooks; on post-begin setup failure, roll back and unbind the already-bound resource before propagating.
- **`open` classes**: Spring requires classes and methods to be `open` for proxying. The `kotlin-spring` plugin handles this for `@Component`, `@Service`, etc., but verify custom annotations are covered.
- **Jackson + Kotlin**: use `jackson-module-kotlin`. Without it, deserialization of data classes fails at runtime (no default constructor). Default parameter values only work with this module.
- **`lateinit var`**: acceptable for Spring-injected fields. Do not use for fields that might be accessed before injection completes (e.g. in `init {}` blocks).

## Observability

- Structured logging: use `KotlinLogging.logger {}` or SLF4J. Avoid string templates in log calls at disabled levels: use lambda-based logging.
- Coroutine context: verify `MDC` (Mapped Diagnostic Context) propagates across coroutine boundaries. Use `MDCContext()` dispatcher element.
- No PII in logs. System identifiers are not PII.

## Testing

- **MockK** over Mockito for Kotlin: Mockito struggles with final classes, companion objects, and coroutines.
- **`runTest`** for coroutine tests: ensures proper virtual time advancement and structured concurrency.
- Verify `@SpringBootTest` tests do not accidentally load the full context when a slice (`@WebMvcTest`, `@DataJpaTest`) suffices.
- **Request-boundary harness fidelity:** same Spring mapping as `java-spring.md` (`OncePerRequestFilter`, `HandlerInterceptor`, `FilterRegistrationBean` vs `standaloneSetup` without filters). Maps `testing#harness-fidelity-gap`. Resolve naming from the Guideline Pack; do not invent a required class-name suffix here.

## Transport Exception Mapping

- In transport converters, registries, and dispatchers: verify that ALL client-caused error paths (unsupported enum values, null discriminators, unknown operation types) throw typed domain exceptions mapped to 4xx, never generic `IllegalArgumentException`/`IllegalStateException` that fall through to the 500 handler.
- When a `Map[key]` or `enumValues` lookup returns null for a client-supplied key, the resulting error must surface as 400, not 500.
- **Endpoint-owned error taxonomy:** a typed 4xx is not enough when the exception maps to the **wrong module error code** for that route. Match structural request-shape failures to the endpoint's owning module (example: null elements or missing discriminators on a profile/user-updates path use profile-owned invalid-property exceptions, not a sibling module's consent-update exception). Field validation that is clearly sibling-module-op-specific may still use that module's exceptions. Flag `architecture#exception-ownership` or `quality#wrong-endpoint-error-code` when HTTP status is 400 but the wire `code` / handler ownership is wrong for the path.

## Collection Invariants in Data Classes/Commands

- Data classes and command objects with collection parameters: verify constructors or `init {}` blocks check for null elements (relevant for Java-interop collections where `List<T>` can still contain nulls at runtime despite non-nullable type parameter). A missing guard allows NPEs to surface later in hard-to-diagnose locations.
- Maps `quality#validate-after-assign`: prefer validating emptiness/null on inputs before `toList()` / defensive copy reassignment when post-copy checks would hide clearer failures.

## Guideline trigger table (Kotlin)

The orchestrator records applied hints from this table as `Kotlin guideline
checks: #<rules>` in staging Metadata; a path-only `kotlin_guidelines.md`
listing without applied hints is not evidence of application. Rule numbers
resolve from the `kotlin_guidelines.md` numbered index:

- Coroutine boundaries and cancellation (`suspend` functions, `GlobalScope`,
  structured-concurrency violations, swallowed `CancellationException`):
  kotlin_guidelines.md #4, #16; async fire-and-forget assertions: #11.
- MockK test surfaces (relaxed mocks, `clearAllMocks`, vararg matchers, stubbed
  Reactor/R2DBC error flows): kotlin_guidelines.md #2, #6, #9.
- Configuration binding (`@ConfigurationProperties` init validation, Duration
  fields, Spring Cloud Config identity keys, swallowed config failures):
  kotlin_guidelines.md #7, #10, #14, #15.
- Data-class and collection boundaries (null-safe chains, `forEach` misuse,
  numbered enum slots): kotlin_guidelines.md #5, #8, #12.
- Logging and metrics (exception object not `e.message`, boolean metric tags):
  kotlin_guidelines.md #13, #17.
- Batch read paths and terminal handlers (slim projections, hoisted invariant
  checks, throwing terminal handlers): kotlin_guidelines.md #19, #20, #21.

File-qualified JVM guideline checks, separate from the table above (whose
rule numbers resolve from the `kotlin_guidelines.md` index): the shared
`jvm_guidelines.md` in the Guideline Pack carries two more rules, applied on
every Kotlin review, not only after an incident:

- `jvm_guidelines.md` #18: floor `Duration.toMillis()` and every other
  truncating conversion before sinks that treat zero as unlimited or disabled;
  the rule applies to any such sink, not only the guideline's named timeout
  sink.
- `jvm_guidelines.md` #20: drop perpetual "old migration path is null" asserts
  after a rename.
