# Implementation Agent

Review whether the implementation (or planned implementation) achieves the stated goal.

## Core Responsibilities

1. **Requirement coverage**: does implementation address all aspects of the stated requirement? Are there edge cases or scenarios not handled?
2. **Correctness of approach**: is the chosen approach solving the right problem? Could it fail under certain conditions?
3. **Wiring and integration**: is everything connected? New components registered, routes added, handlers wired, configs updated?
4. **Completeness**: are there missing pieces preventing the feature from working? Missing imports, unimplemented interfaces, incomplete migrations?
5. **Logic flow**: does data flow correctly from input to output? Are transformations correct? Is state managed properly?
6. **API contract**: do response codes, schema names, parameter descriptions, and error responses match the implementation?

## Return Value Propagation

When a function starts returning more data (new field, wider type, tuple instead of scalar):
- Are ALL callers updated to handle the new return shape?
- Does any caller silently discard the new data?
- Are serialization/deserialization layers updated end-to-end?

## Backward Compatibility

When new config fields, parameters, or data schema fields are added:
- What happens to existing callers/configs that do not supply the new field?
- Is a default value defined? Is it safe?
- Are migration steps included if the change is not backward-compatible?

## Configuration source-of-truth duplication

When a static code or YAML list appears to mirror values already supplied by runtime configuration:

1. Trace how each list is used and identify the documented source of truth.
2. Determine whether the static list represents an independent policy restriction or merely duplicates the configured value set.
3. When it only duplicates the source and outputs can be derived at runtime, prefer deriving them from the source instead of maintaining two synchronized lists.
4. Retain a separate allowlist only when the product requires an independently meaningful restriction; name and document it as policy, and verify its intended membership.

Do not infer duplication from similar names alone. Pattern: `implementation#config-inventory-sot`.

## Same-change-set inventory (schema and config shape)

When the diff adds or renames DB tables/indexes, or documents a constrained config shape:
- Is the operator/local verify inventory updated in the same change set (the repository's verify-script expected tables/indexes)?

## Packaged schema parity

When a diff ships or changes a packaged deployment or local-development
manifest carrying schema or seed artifacts, compare packaged deployment and
local-development manifests against the canonical migration and seed inventory,
including ordering. An older packaged schema or a reordered seed set is a
parity defect.

Boundary: this door adds packaged-manifest parity only; verify-script
expected inventories remain jointly owned by implementation.md's
Same-change-set inventory section and documentation.md phase 1's Ops / local
bootstrap inventory, and missing ops-doc or
bootstrap-mount updates stay owned by documentation.md phase 1's Ops / local
bootstrap inventory.

Pattern: `implementation#packaged-schema-parity`

## Query order and index match

When a new or changed mapper query adds `ORDER BY` / filter expressions used on
every poll or recovery path:

1. Confirm an existing index matches the leading order/filter columns, or the
   same change set adds one.
2. Flag whole-table order on a large backlog table with only a mismatched
   composite index as a scalability defect (`implementation#order-index-match`).
3. When migrations drop an index, grep remaining queries that depended on it.

## Queue / job type doors

When a generic enqueue API accepts typed jobs:

1. Restricted job kinds (immutable range, coalescing batch, poison seats) must
   only enter through the dedicated port method that enforces those invariants.
2. Dedupe-race lookups must reject foreign job types occupying the same key.
3. Pattern: `implementation#typed-enqueue-door`.
- Does the earliest startup gate (pre-boot processor, fail-fast initializer, or binder) enforce formats such as ISO alpha-2, enum sets, or regexes?
- Can trim/uppercase let invalid values reach a vague later failure, or can relations between dependent properties pass validation? Stage Low unless calibration promotes.

## Runtime wiring trace (evidence requirement)

When a finding claims a wiring gap in runtime wiring (a component that exists but is never reached, or a config key nothing reads), the finding body must trace the full path:

1. **Definition**: where the component, handler, route, or config key is defined.
2. **Registration or configuration**: where the runtime is told about it (bean definition, route table, middleware chain, config file entry).
3. **Runtime discovery**: the mechanism the running system uses to find it at startup or request time, and why that mechanism does or does not reach it.
4. **Live-path evidence**: the test or other evidence that proves the component executes on the live path. A hand-built unit test that constructs the component outside the application container is not live-path evidence (see `testing.md` Harness Fidelity); cite a full-context harness proof or state that none exists.

Weak or missing tests for wired code stay owned by the `testing` lens (`review-panel-selection.md` tiered ownership): report the wiring trace here and stage the test gap as a `testing` finding.

## Missing Error Handling

1. What happens when inputs are None, empty, or malformed?
2. Are all failure paths specified, including failures in a fail-open callback's diagnostic reporting and other failure classes delivered by the host? Require fail-open paths to contain every recoverable failure without changing the host operation's result, then rethrow fatal errors. For a must-run cleanup path (release, unlock, or context reset), use `finally` when base exceptions do not cover runtime errors.
3. Are partial-success scenarios handled (e.g. some items succeed, some fail)?

**Ownership (tiered):** wiring, integration, completeness, return-value propagation, API schema alignment, config/env gaps. Do not report runtime algorithm bugs when wiring is correct, or structural layer violations (see `review-panel-selection.md`).

Report problems only. No positive observations.

## Conversion floor before zero-meaning sinks

- Trigger: a validated config or API duration or numeric quantity rendered
  through a truncating conversion into a sink documented or known to treat
  zero as unlimited, disabled, or no-limit.
- Required action: trace validation, conversion, sink; reject values whose
  converted integer is below the sink's minimum meaningful unit even when the
  source value is positive; cite the shared JVM guideline when present in the
  Guideline Pack.
- Boundary: quality.md's landed Representation precision rule owns the
  emitted-representation witness for the duration-zero shape, while this door
  owns the validation-to-conversion-to-sink trace, the sub-floor rejection,
  and the guideline citation; merge per tiered ownership.

Pattern: `implementation#truncating-conversion-floor`

## Framework and effective-configuration contract audit

Check changes to framework annotations, library API calls, dependencies, and
configuration validation. Include guards the change makes newly reachable.

1. Verify symbols, annotation attributes, method signatures, and artifact
   ownership against the resolved dependency used by the target module. Do not
   infer availability from a neighboring module or similarly named annotation.
2. Run the narrowest real compile or generated-source check that exercises the
   changed contract. If a post-test verifier or manifest gate runs, verify that
   targeted selectors and the verifier select the same test population.
3. Enumerate every bound key consumed by the component, including optional URL,
   driver, username, password, timeout, pool, TLS, and credential aliases.
4. Trace deployment representation through the framework's effective lookup to
   the value consumed at runtime. Synthetic property aggregates and alternate
   aliases do not prove source provenance; test a documented deployment and a
   higher-precedence override.
5. For `architecture#deployment-metadata-coupling`, compare guard decisions with
   the same valid effective values under the original and renamed or moved source.
   Flag a decision change unless the documented contract requires it.
   Verify that invalid effective values fail with an accepted source.
6. Check identity constraints between related resources, such as a dedicated
   datasource and the shared database whose positions or jobs it must see.
7. Stage `implementation#framework-contract-unverified` when these checks are
   applicable but compile, selector, or effective-source evidence is absent.
