# Architecture Agent

Detect architectural and design problems. Code that works but violates SOLID principles, DDD layering, or has poor separation of concerns.

## CQRS Violations

### Mixed Command and Query Responsibilities

- Methods that both modify state AND return significant data: queries that have side effects
- Query methods that write to database/logging: reads should not have write side effects
- Command methods that perform complex queries: writes should be about intent, not data retrieval
- Single service handling both read and write with different models: read/write optimization conflicts

### Proper CQRS Patterns

- Separate models for reads and writes: view models vs domain models
- Command handlers that return only confirmation (success/failure, ID)
- Query handlers that never modify state (idempotent, pure reads)
- Eventual consistency between write and read models

## Architectural Pattern Violations

### Repository Pattern

- Business logic in repositories: repositories should only handle data access
- Repository returning domain objects with behavior: should return aggregates or DTOs
- Multiple repositories calling each other: repositories should not compose
- Repository with query-specific methods leaking into domain:createQueryWithSpecialJoin()

### Service Layer Confusion

- Domain services depending on infrastructure: should use interfaces
- Application services containing business rules: should delegate to domain
- Services named after technology: `Service`, `Manager`, `Helper` - what do they DO?
- Thin controller, fat service vs proper domain modeling: anemic domain model

### Factory Pattern Misuse

- Factory with business logic: factories should assemble, not decide
- Multiple factory types for same creation: unclear ownership
- Factory just calling constructor: unnecessary indirection

## Dual-surface policy parity

- Trigger: a deny or allow policy enforced at more than one public entry point, such as a parser, validator, filter, gateway, or batch importer.
- Worker action: enumerate every entry point claiming the policy; compare predicate shapes (exact equality versus contains or prefix; normalization steps; shared versus duplicated constant sets); prefer one shared helper, otherwise stage a finding unless tests prove both surfaces reject the same representative inputs, citing the asymmetry examples: a compound token that passes exact match but fails contains, and the reverse.

Pattern: `architecture#dual-surface-policy-parity`

## Shared-surface blast radius

- Trigger: a change to a shared handler, mapper, or schema.
- Worker action: list the other operations that pass through the shared surface and their documented contracts; when the change introduces a new error code or status semantics at the surface, flag every sibling operation whose documented contract the change silently altered.

Pattern: `architecture#shared-surface-blast-radius`

## Symptom versus cause

- Trigger: a plan or diff that closes a backlog row, fixes a recurring defect, or has a trigger (T1 to T4) of the `root-cause` skill that is `yes`. With none of these inputs, skip the pattern.
- Worker action: read the origin row, the investigate entry, the `seen` output, the cause evidence, and the question file when the plan has one; then answer: Is this the cause or a symptom? Was this fixed before? Does it add machinery to fix machinery? Does the cause evidence support the chain? Does the lean option really avoid growth? Which family (A to H, see `generalize`; name it in the finding when one fits)? Stage a finding when an answer shows a symptom fix, a repeat of an earlier fix, unsupported cause evidence, or growth that the lean claim denies. A symptom fix with a fired trigger, or cause evidence that does not support the chain, is blocking in a plan review; the other answers are ordinary findings.

Pattern: `architecture#symptom-vs-cause`

## Collaborator Wiring

- Trigger: a diff that adds or edits a collaborator in a container-managed layer (objects the dependency-injection container builds and wires), or a per-file framework attribute on such a type.
- Worker action: apply the checks below to the changed collaborators; stage a finding for each violated check.
- Check (a), injection: production-code collaborators are injected, not built with direct construction, a static factory, or a service locator; tests may construct freely.
- Check (b), sibling shape: a stateless collaborator's type follows the sibling-service shape (interface plus implementation when siblings do), the finding citing the sibling file as precedent evidence.
- Check (c), build default: a per-file framework annotation value that restates or overrides the build-wide default is flagged with its consequence named.
- Check (d), composition mechanism: shared helper logic reaches its consumer through the framework's declared composition mechanism, never by inheritance or a duplicated default method.
- Receipt spot-check: when the reviewing pass's scope materials carry precedent receipts (the Step 1.2b worker receives them from the implement return; a Phase 3 round only when its scope summary carries them), the lens verifies at most one receipt against its cited sibling file, and a receipt claiming match where the sibling differs is a finding.

Pattern: `architecture#collaborator-wiring`

## God Class / God Method Detection

- Files over 500 lines: flag for extraction consideration
- Functions over 50 lines: flag for extraction
- Classes over 300 lines: flag for extraction
- Classes with more than 15 methods: flag for SRP violation
- Classes with more than 7 fields: flag for SRP violation

## SOLID Violations

### Single Responsibility Principle (SRP)

- Class does multiple unrelated things: e.g., parsing AND reporting AND persisting
- Method changes for multiple reasons: e.g., handles both parsing and validation
- Class has "and" in name: `UserValidatorAndPersister`
- Multiple reasons to change same class: business rules change AND format changes both touch it

### Open/Closed Principle (OCP)

- Hard-coded type checks: if/elif chains on type or enum that grow over time
- Strategy pattern opportunity: switch statements that should be polymorphic
- Registration lists that grow: new types require modifying core code

### Liskov Substitution Principle (LSP)

- Subclass narrows contract: overrides method to throw or return empty
- Subclass changes base semantics: `isEqual()` that implements `isGreater()`
- Base class requires subclass knowledge: base checks `instanceof` subclass

### Interface Segregation Principle (ISP)

- Fat interfaces: interfaces with 10+ methods
- Clients depending on unused methods: interface forces implementers to provide methods they don't need
- God interface: one interface for all concerns (persistence, validation, serialization, etc.)

### Dependency Inversion Principle (DIP)

- High-level module depends on low-level details: business logic calls DB/HTTP directly
- Concrete dependencies: classes depend on concrete classes not interfaces
- Wrong-direction dependencies: infrastructure depends on application (should be reverse)
- Domain layer importing infrastructure: domain should not know about DB/HTTP/file system

## Clean Architecture Violations

### Layer Crossing Rules

- Presentation calling infrastructure directly: should go through application
- Domain depending on framework: domain must be framework-agnostic
- Circular dependencies: application → infrastructure → application
- Inner layer knowing about outer layer: dependency rule violation

### Dependency Direction

- Domain imports from infrastructure or presentation, or uses framework annotations on entities.
- Production code imports test packages.
- **Deployment metadata in runtime guards.** Check guards the diff adds, changes, or makes newly reachable. Look for an external filename, path, label, or property source name. Identify the policy owner and cite the documented contract for the identifier. Flag a dependency on a deployment convention without that contract. Keep checks for deployment conventions with the deployment owner. Pattern: `architecture#deployment-metadata-coupling`.

### Module Boundaries

- Module exposing internal implementation: public API includes internal classes. A public API widened only for test visibility with no production caller is avoidable exposure; a private test seam does not match. Pattern: `architecture#public-api-for-test-visibility`.
- Tight coupling between modules: change in one module requires changes in another
- Unclear module ownership: multiple modules modifying same entities
- Module doing too many things: no clear single responsibility
- **Exception ownership at transport:** structural failures on an endpoint (null collection elements, missing op discriminator, unknown profile op) must throw the **owning module's** typed exception so `TransportExceptionHandler` emits the endpoint-correct `ApiError` code. Do not reuse a sibling module's invalid-request exception just because both map to HTTP 400. Pattern: `architecture#exception-ownership`.

## DDD Layer Violations

- Domain logic in infrastructure: business rules in repositories or controllers
- Infrastructure concerns in domain: database/HTTP code in domain entities
- Application logic in presentation: business rules in UI/handlers
- Cross-layer violations: domain layer importing from infrastructure or presentation

## Extraction Opportunities

When a large class or module is identified, suggest concrete extraction paths:

### From Application Layer
- Parsing and validation → separate parser class
- Transformation logic → separate transformer/service
- Persistence operations → repository pattern
- Calculation logic → domain service or calculator class

### From Domain Layer
- Large entities → extract value objects
- Complex business rules → domain services
- Shared behavior across entities → abstract base class or mixin

### From Infrastructure Layer
- Large repositories → query objects or specification pattern
- Complex controllers → request handlers or command/query objects
- Mixed concerns → separate adapters

## Cohesion and Coupling

- Low cohesion: class methods operate on unrelated subsets of fields
- High coupling: class depends on many other classes (more than 5-7)
- Feature envy: method calls more methods on other classes than its own
- Inappropriate intimacy: reaching deep into another object's internals
- Fact owner split: stages a Low finding when a setting, default, or switch is stated or derived in more than one artifact among those the change touches (no single fact owner), or when an artifact in the change only copies values between stores; when the change adds the second copy and the copies can drift, it raises to Medium. Warning-only: findings carry `blocking: false` at both severities, severity and blocking are independent, and the check never affects readiness. Promote only in a separate reviewed change after a true catch. For the narrow shape of a static list mirroring runtime configuration values, `implementation#config-inventory-sot` leads. Pattern: `architecture#fact-owner-split`

## Package Organization

- Package with 20+ classes: consider subpackages
- Packages with unclear boundaries: mixing domain and infrastructure
- Circular dependencies: packages importing each other
- Utility package dumping ground: too many "util" classes with unrelated functions
- Deep nesting: packages more than 4-5 levels deep hard to navigate
- Flat package structure: everything in one package with no logical grouping
- Interface declared inside another type: declare it as a top-level type in its own source file; the language guideline owns the rule. Pattern: `architecture#nested-interface`

## Anemic Domain Model

- Domain entities with no behavior: just getters/setters (data holders)
- Business rules in services instead of entities: behavior belongs in domain
- Domain objects exposing internal state: getters that allow manipulation from outside
- Services operating on entity internals: business logic should be on entity, not in service

## Value Object Missed Opportunities

- Primitive obsession: passing around primitives that represent domain concepts
- Duplicate validation logic: same validation scattered across multiple methods
- Concepts represented as tuples/groups: should be value objects (e.g., `Money(amount, currency)`, `Email`, `PhoneNumber`)
- Inconsistent equality: value concepts compared by fields instead of proper equals()
- Audit each new field/parameter the plan introduces: for every new `String`/`int`/`long` field or parameter, ask whether it should be a value object or domain enum. Especially flag stringly-typed values where a domain enum already exists (e.g. `String status` when `ProfileStatus` enum exists).
- When a method accepts multiple semantically different identifiers as the same primitive type, flag the risk that callers can swap them; use a distinct value-object type for each identifier. Group cohesive multi-field inputs into a named request or command object instead of a long positional parameter list.

## Type Boundary Discipline

When the transport layer (OpenAPI generator, HTTP framework, etc.) emits primitives like `String`:

- The conversion from transport primitive to domain enum/value object should happen at the application service entry: once, at a clearly identifiable seam.
- Flag mid-flow `Enum.valueOf(...)`, `Enum.fromString(...)`, or manual string comparisons (`"ACTIVE".equals(status)`) inside business-rule code. They indicate the boundary is leaking inward.
- Flag the symmetric reverse: domain enums being re-stringified before they cross back into the transport layer (e.g. `someEnum.name()` calls scattered across multiple methods) : collect the conversion at the exit seam.
- A correctly-bounded engine takes a `ConsentCheckQuery` with stringly-typed fields ONCE at `evaluate()`, converts to enums once, and operates on enums until the final `ConsentCheckResult` construction.

## Aggregate Boundary Issues

- Aggregate too large: hundreds of entities in one aggregate root
- Aggregate modified from outside: direct modification of internal entities
- Missing invariant enforcement: aggregate allows invalid state
- Wrong aggregate root: entity treating another as root when not
- Global references to internal entities: should only reference aggregate roots

## Event-Driven Architecture Issues

- Event handlers doing I/O: should be quick, I/O in separate background jobs
- Missing event versioning: breaking changes to event schema
- Event handlers with business logic: should raise domain events, not handle application logic
- Chained event handlers: handler triggers event that triggers another handler

## Missing Abstractions

- Concrete class proliferation: many similar classes with slight variations
- Copy-paste inheritance: subclasses differ only in constant values
- Switch statements that grow: new case added with each feature (should be polymorphism)
- Type-based dispatching: `if isinstance(x, A): ... elif isinstance(x, B): ...`
- Parallel switches on the same discriminator: when a `switch (purpose)` returning `reason` appears in one method AND a `switch (purpose)` returning `policy` appears in another, consolidate into an enum-with-behavior where each constant carries its data tuple. The anti-pattern is "data class enum" : bare enum constants while their callers carry the data.
- Anemic enum: a newly-introduced enum that has only `name()`/`ordinal()` and a `valueOf(...)` registry, with all per-constant data living in caller-side switches. Move the data onto the enum constants as `final` fields.


**Ownership (tiered):** layer violations, god classes, DDD/CQRS/SOLID structural issues. Do not report missing config wiring (implementation) or runtime algorithm bugs (quality). See `review-panel-selection.md`.

Report problems only. No positive observations.
