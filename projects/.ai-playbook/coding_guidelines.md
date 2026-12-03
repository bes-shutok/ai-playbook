# Generic Coding Guidelines

Language-agnostic software engineering rules applicable across all projects and stacks.
Instruction files reference numbered clauses here rather than restating full text.

JVM/Spring-specific rules live in `~/Projects/.ai-playbook/jvm_guidelines.md`.
Language-specific rules live in `~/Projects/.ai-playbook/kotlin_guidelines.md`,
`~/Projects/.ai-playbook/java_guidelines.md`, and `~/Projects/.ai-playbook/python_guidelines.md`.

## 1. Merge Tests That Share Identical Setup

When two test methods use identical setup (same fixture, same stubs or mocks) and differ
only in **which side-effects they assert on the same single method invocation**, merge them
into one test. Name the merged test to enumerate both verified behaviors, e.g.
`given_X_when_Y_then_A_and_B` (or the equivalent convention used in the codebase).

Keeping them separate creates:
- Duplicated arrange/act code that drifts independently
- A misleading appearance that the two behaviors are independently testable
- A stub-without-verify smell: one test stubs a collaborator but never verifies it; the
  other verifies it but duplicates all the setup; split tests conceal that both
  assertions belong to a single invocation

**Exception:** keep tests separate when they require genuinely different setups (different
failure conditions, different fixture values, different mock responses) or when each test
exercises a distinct code path.

## 2. Narrow try-catch blocks to the intended operation

Wrap only the specific operation that can throw the expected exception in `try`. When multiple operations share one `try` block, an exception from a different operation is caught, producing a misleading error message and triggering fallback logic that was not intended for that failure.

**Example:** A cache read with a fallback: if the fallback call is inside the same `try` as the cache read, a fallback exception fires the catch block, logs "cache failed" (wrong), and retries the fallback a second time.

Each distinct failure mode should have its own narrowly-scoped try-catch.

## 3. Do not use test/staging environment measurements as production capacity baselines

Load test results, throughput numbers, latency observations, and fan-out ratios measured in non-production environments (UAT, staging, STG, dev) are not representative of production capacity. Key reasons:

- **Rule / data volume differs**: STG typically has far fewer configured rules, users, or records than PROD. A fan-out ratio of 13× on STG tells you nothing about the PROD multiplier.
- **Traffic is synthetic**: GoReplay replays, JMeter scripts, and similar tools produce artificial traffic patterns that don't match real user behaviour distributions.
- **Infrastructure differs**: resource limits, pod counts, DB instance sizes, and network topology are usually smaller in non-prod environments.

When documenting load test findings:
- Always label observed numbers with the environment and the traffic source (e.g. "STG, GoReplay replay of March 28 capture").
- Do not embed test-env-derived formulas (e.g. `~300 × ~13 ≈ ~4k`) in canonical capacity docs; they imply generality that doesn't exist.
- If numbers must be recorded for historical reference, place them in a clearly scoped section (e.g. "STG-only / artificial load") and explicitly state they are not production guidance.

## 4. Safe Sentinel for Absent Optional Fields

When an optional field from external input is absent, use a type-safe sentinel value
(e.g. `"0"` for numeric fields, empty collection for lists) rather than an empty string
that may cause downstream parse errors. The sentinel should be chosen so that downstream
parsing and arithmetic treat the absent field as a no-op.

## 5. Data-Loss Conditions Must Be Logged at Warning Level or Higher

When a matching, aggregation, or transformation step discards or fails to match data,
the condition must be logged at `warning` level or higher, never `debug`. Data-loss
conditions are always production-visible and must not be hidden behind debug-level
filtering.

## 6. Descriptive Output Labels for User-Facing Surfaces

User-facing output labels (column headers, report section titles, API field names,
error messages) should use self-explanatory terminology, not terse names inherited from
upstream source formats or internal abbreviations. When labels are clear on their own,
no separate terminology legend is needed.

## 7. Config Validation Failures Must Not Be Swallowed by Infrastructure Catch Blocks

When a property getter or guard throws a validation exception (`require()`,
`checkArgument()`, `Preconditions.checkArgument()`), calling it inside a `try-catch` that
broadly catches `RuntimeException` or `Exception` swallows the config error and masks a
startup misconfiguration as a transient infrastructure error.

Resolve the config value **before** entering the try-catch block so that config validation
failures propagate immediately.

## 8. Numbered Enum Slot Reservation: Use Explicit Entries

When reserving a gap in a numbered enum (e.g. `METRICS0007` reserved for an upcoming feature
while `METRICS0008` already exists), add the entry as an actual (unused) enum constant rather
than only a comment. The explicit entry ensures that any future PR introducing a second
`METRICS0007` fails to compile instead of silently overriding the reservation.

## 9. Slim Projection Types for Batch Read Paths

When a batch read path only needs a subset of a domain entity's fields, define a dedicated
slim projection type rather than returning the full entity. Returning the full entity forces
the query to fetch unused columns and tempts callers to use fields that were not the intent
of the operation.

Name the projection after what it represents, not after what it omits (e.g.
`UserNotificationTypeSwitch`, not `UserNotificationTypeSettingWithoutTimestamps`).

The slim type is backed by a separate query method with a narrower `SELECT` clause. This
pattern is especially valuable on high-frequency batch paths where reduced payload multiplies
across many rows.

## 10. Hoist Batch-Invariant Checks Outside Loops

When a flag, config value, or feature-gate is the same for every item in a batch, compute it
once before the loop, not inside the loop body. This avoids redundant work and makes the
invariant intent explicit.

## 11. Use Lifecycle-Specific Names for Fields That Hold Different Life Phases

When a class holds two or more fields that represent the same kind of entity at different
lifecycle phases, name each field after its specific phase, not a relative or positional term.

Relative terms like "current" and "latest" feel interchangeable and force the reader to trace
all usages to understand which phase each field holds.

**Bad:** `currentRevisionId` vs `latestRevisionId`: both sound like "the most recent one".
Reading `archiveCurrentRevisionIfNeeded()` right before activating `latestRevisionId` looks
contradictory until you trace both field meanings.

**Good:** `activeRevisionId` (published) vs `draftRevisionId` (pending activation): the phase
is encoded in the name; the flow reads as "archive the active one, promote the draft".

## 12. PII Redaction Before Committing Personal Docs to Shared Repos

When copying personal reference documents (team notes, onboarding facts, project inventories) from a private location into a shared or team repository, redact all third-party PII before committing:

- **Colleagues' full names** → replace with role descriptors: `[tech-lead]`, `[product-manager]`, `[onboarding-buddy]`
- **AWS/cloud account IDs** → replace with `<AWS_ACCOUNT_ID>`
- **Internal credentials, tokens, passwords** → replace with `<REDACTED>` or remove entirely
- **Personal email addresses** → acceptable in MIT/Apache LICENSE copyright headers regardless of folder (this is standard copyright attribution, not PII); remove from all other contexts (facts files, team notes, configuration, docs)

The author's own name is acceptable in their own profile folder. Everything else that identifies a specific individual must be replaced with a role or placeholder before the first commit. Redaction is easier before the content enters version history than after.

## 13. Filter Before Aggregation to Avoid Overfiltering

When a filter removes entries by a key that unrelated entries may also share (e.g., date+asset+platform), apply the filter to individual items before they are aggregated into groups. Filtering after aggregation removes entire groups including unrelated entries that happened to share the group key. Pre-aggregation filtering preserves unrelated entries while still removing the targeted ones.

## 14. Self-Documenting Config Property Names

Config keys should name what they guard or control, not just that they configure something. Prefer `ZERO_BASIS_REVIEW_THRESHOLD` (names the condition: zero cost basis) over `REVIEW_THRESHOLD` (ambiguous: review of what?). A reader should understand the property's purpose from the name alone, without looking up its usage.

## 15. Test Exact Boundary Values

When testing conditional logic that uses threshold comparisons (`>=`, `<=`, `>`), always include a test case at the exact boundary value. Off-by-one errors at boundaries are a common source of incorrect behavior.

**Examples:**
- Holding period thresholds: test exactly 365 days (not just 364 and 366)
- Zero-basis review thresholds: test exactly `threshold` value
- Pagination limits: test exactly `page_size` items

The boundary value itself is where the bug most often lives: one direction wrong and the classification flips.

## 16. Use Exact Equality for Known Counts

When the expected count of items is known (not just "at least one"), use exact equality (`==`) in assertions rather than inequalities (`>=`, `<=`).

**Why:** `assert len(entries) >= 1` accepts any positive count, hiding duplications and partial failures. If the test scenario produces exactly one entry, the assertion should be `assert len(entries) == 1` so that unexpected extras or splits fail visibly.

## 17. Root-Cause Principle Catalog (Recall by Problem Shape)

This catalog is **finalized** by the `generalize audit` (see the `generalize` skill). The
anchor sets below are the authoritative illustrative subset drawn from the audit; the
complete per-repo lesson map is reachable in each repo's `development_lessons.md`
(`grep -nE '^\*\*Principle:\*\* Family X'` on single-file repos, or directly via
`docs/maintenance/lessons/family-<key>*.md` behind the `#N` index at
`development_lessons.md` on sharded repos), and cross-project lessons live in the
user-level `development_lessons.md` (strict, gated). Shape triggers may be revised by a
future audit run, but the family set (A to H) is stable.

The rest of this file (clauses #1 to #16) is incident-anchored: a rule is recalled by the code location
or the incident surface that produced it. That helps prevent the same bug in the same place, but it
under-helps when the same root cause reappears in a new module under a different surface, because no
cross-ref points there and the headline does not match. This catalog re-anchors recurring lessons to the
underlying root-cause *family* and to a *shape trigger* (the situation, independent of file or module,
that should make you suspect the family). Recall then works by problem shape, not by where the last bug
bit.

**How to use it.** When you capture a lesson (via the `learn` skill's Generalization pass) or review one,
name its family from #18 onward and write a shape trigger that a reader in a different module would
recognize. Use the `generalize` skill's `map` mode for a single incident and its `audit` mode to cluster
a whole corpus. The catalog is the family authority; the concrete incident is always kept as the witness
(a bare precept with no failure mode is unfalsifiable and forgettable).

**Family map (A to H).** Each family below links to its section:

- A. Equivalence-class coverage: a passing test pins one cell; fix the class, not the cell. See #18.
- B. Error-policy propagation: a centralized fallible op must carry each call site's raise/degrade policy. See #19.
- C. Representation: sentinel vs None vs exception: each carries distinct recoverability; do not conflate. See #20.
- D. Single source of truth: two authoritative copies drift; one source, the rest are views. See #21.
- E. Temporal / ordering invariants: earlier events cannot consume later state; recompute preconditions after each input change. See #22.
- F. Layering / dependency direction: dependencies point one way; logic lives at the layer that owns it. See #23.
- G. Data-loss observability: unmatched or dropped records must surface; never silent discard. See #24.
- H. Verify the real thing, not the abstraction: do not trust names, summaries, or mocks; trace actual data and behavior. See #25.

Inline anchors in each family are an illustrative subset; read each sharded repo's
`docs/maintenance/lessons/family-<key>*.md` shards (or grep single-file
`development_lessons.md` with `grep -nE '^\*\*Principle:\*\* Family X'`) for the full
project-tier lesson map per family, and the user-level `development_lessons.md` for
cross-project lessons.

### Lesson tag format

Every catalogued lesson carries exactly one family tag as the **first body line** of the
lesson, in the form:

```
**Principle:** Family <X> (<free-text reason>)
```

- `<X>` is one of the family letters in #18-#25 (currently A-H), or the literal `excluded`
  (a process-only or out-of-catalog lesson, kept for history but not recalled by shape), or
  `unclassified` (the lesson has not yet been routed through the `generalize` audit). Do NOT
  invent letters outside the catalog; growing the family set means adding the #18-#25 section
  AND the gate's `VALID_FAMILIES` together.
- The parenthetical `(<free-text reason>)` is **mandatory**: a short, specific phrase naming
  the failure mode or shape (e.g. `Family H (verify the real thing, not the abstraction)`).
  A bare `Family H` with no reason is rejected; the reason is what makes recall by shape work.
- Exactly one tag per lesson. A lesson spanning two families is split into two lessons (the
  audit exists to force that decision), not double-tagged.

**Strictness split.** The tag is enforced at two different strengths:

- **User level** (`shared_docs_dir`/`development_lessons.md`, the cross-project corpus): the
  tag is **mandatory and enforced**. `lessons_index.py` rejects any `UL#N` lesson that has
  zero tags, more than one, or a tag outside `VALID_FAMILIES`; a catalog change that adds a
  family surfaces as a visible `invalid-family` failure until `VALID_FAMILIES` and the #18-#25
  section are updated together. The `learn` Step 6.6 gate hard-blocks on a violation.
- **Project level** (each repo's `docs/maintenance/development_lessons.md`, plus
  `docs/maintenance/lessons/family-<key>*.md` when sharded behind the numbered index): the
  tag is a **convention**, written by `learn`/`generalize` for best-effort in-project AI
  recall. Project files are plain markdown, valid standalone with NO skill, gate, or
  user-corpus dependency; nothing enforces the tag and a missing/malformed tag does not
  break the project. A project that wants strictness can opt into a project-local gate
  later.

Cross-project lessons live in the user-level `development_lessons.md` (strict, gated);
repo-specific lessons live in each repo's `development_lessons.md` (single file, or slim
`#N` index with family shards under `docs/maintenance/lessons/`; convention). Both layers
load on demand, so recall works from either.

## 18. Equivalence-class coverage (A)

A passing test pins one cell of an N-dimensional input space; the fix belongs at the partition class,
not at the cell the test happened to exercise.

**Failure signature:** A bug is fixed with a test for the specific failing case, yet a sibling case that
shares the same partition (different caller, different branch of the same condition, different config
arm) still fails silently. The regression suite grows, but coverage of the *class* does not.

**Shape trigger:** You just added a test or guard after extracting a shared helper, centralizing a policy,
or widening a conditional to cover more callers/branches. Ask: of the equivalence classes that now flow
through the changed code (each caller, each raise-vs-degrade arm, each value partition), is there a test
that would fail if the implementation were wrong for *that* class specifically? If two classes could be
wrong independently, they need independent assertions, not one OR'd case.

**Example:** A shared helper normalizes a value and raises on malformed input. It is extracted from three
callers: one that must raise hard, one that must warn-and-degrade, and one that must skip the row. A test
is written for the raising caller and passes. The warn-and-degrade caller, with a different exception
policy, still swallows the malformed value and produces a wrong output, because the centralized helper
was not taught each caller's policy and no test exercised the degrade arm. The class is "centralized
fallible op across callers with distinct policies"; the cell is "the one caller the test pinned."
(Illustrative anchors: tax-reporting #91, #111, #117, #119, #125, #133, #136.)

**Exception:** When the changed code genuinely has exactly one equivalence class (a single caller, a
single branch, a total function with no partition), one test suffices. The family bites when N > 1.

## 19. Error-policy propagation (B)

A centralized fallible operation must carry each call site's raise-vs-degrade policy; a single hard-coded
policy in the shared code serves only the call site whose policy happens to match.

**Failure signature:** Reusing a validated security or parsing pattern (symlink rejection, size limit,
rate lookup, parse) at a new call site fixes the *primary* failure but leaks the original site's error
handling, which is calibrated to that site's cost of silent failure. The new site either raises where it
should degrade, or degrades where it should raise.

**Shape trigger:** You are centralizing a fallible op (rate lookup, parse, resolve, guard) that more than
one caller now invokes, or you are reusing an existing validation/security pattern at a new location.
For each caller, ask: what is the cost of a silent failure here, and does the centralized code's raise or
degrade match that cost? If the cost differs across callers, the policy is a per-call argument, not a
constant in the helper.

**Example:** A rate-lookup helper returns a sentinel on failure, and one caller multiplies that sentinel
through and raises an uncaught type error at a different layer, because the helper's "return None on
miss" policy was right for the original caller (which checked the result) but wrong for the new caller
(which used the result unconditionally). The fix is not to make the helper raise; it is to make the
policy explicit per call site (raise inside the per-row boundary that catches it, or degrade explicitly)
so each caller's recoverability is honored. (Illustrative anchors: tax-reporting #9, #105, #124, #130,
#135.)

**Exception:** When every caller shares the same recoverability and the same cost of silent failure, a
single hard-coded policy in the shared code is correct and a per-call argument is over-engineering.

## 20. Representation: sentinel vs None vs exception (C)

The representation chosen for "this value is absent or invalid" (a sentinel value, a null/None, or a
thrown exception) carries a distinct recoverability contract; conflating them produces wrong downstream
behavior that looks like a valid result.

**Failure signature:** A field that can be absent, unknown, or invalid is represented one way internally
(e.g. a sentinel string) but rendered or consumed as if it were a different representation (None, an
empty string, a thrown exception). The output either crashes on an unexpected type, or worse, renders a
plausible-but-wrong value with no signal that anything was missing.

**Shape trigger:** You are choosing how to represent an absent/unknown/invalid value, or you are passing
such a value across a boundary (internal resolver to user-facing output, one layer to another, a string
format that interpolates it). Ask three questions: is this representation recoverable by the receiver
(caught exception vs uncaught), is it distinguishable from a legitimate value (sentinel vs bare empty),
and does it degrade explicitly when the field is reachable via a warn-only path? If the answers differ
across boundaries, convert at the boundary rather than letting the internal representation leak.

**Example:** An internal resolver marks an unresolved origin with a review-sentinel string. Downstream, a
user-facing cell interpolates that sentinel into prose, so the review-required flag is silently rendered
as if it were a real value. The fix is to convert: the sentinel is internal-only; the user-facing field
uses the raw input value (or an explicit "unknown" token), and any f-string that interpolates a possibly
null field degrades explicitly rather than printing "None". (Illustrative anchors:
tax-reporting #113, #114, #131.)

**Exception:** Within a single layer where one representation is used consistently and never crosses a
boundary, no conversion is needed. The family bites at the boundary or when the null-path is reachable.

## 21. Single source of truth (D)

When the same fact is authoritative in two places, the two copies drift; designate one source and make
the rest views (or recompute), never a second independent authority.

**Failure signature:** A total, a derived value, or a classification exists in two places that are each
treated as authoritative. One is updated (the merge applies a fix, an override corrects a row); the other
is not. The two disagree, and downstream code trusts the stale copy. The same bite applies to two
implementations of one mechanical check: the shared validator gains a flag or fixes a bug, and the
hand-rolled parallel check (a shell snippet recomputing the same digest, a local re-parse of the same
contract) silently keeps the old behavior.

**Shape trigger:** You are about to write a second authoritative copy of a fact that already has a home
(a duplicate key in an index, a derived total that is also summed elsewhere, an override applied before
an aggregation that recomputes the same field, a shell snippet that recomputes a digest the canonical
validator already checks). Ask: is there already one source for this value or check, and is the new
copy a view over it or a second authority? If two authorities exist, one must be demoted to a view, or
the duplicate-key case must sum rather than overwrite, or the parallel check must be collapsed into a
call on the canonical one.

**Example:** An aggregation sums FIFO lots into per-disposal totals, and a separate override report also
holds the per-disposal total. The override is applied, but the aggregation recomputes from the lots
afterward and clobbers the override, because both were authoritative for the same field. The fix is
ordering plus demotion: the override is the authority and is applied before aggregation, and aggregation
treats the overridden total as the source of truth rather than recomputing it. (Illustrative anchors:
tax-reporting #59, #75, #77, #85, #103.)

**Example (mechanical check):** A review skill defined a post-fold digest gate as an inline `shasum` +
`json.load` snippet, while a shared validator already owned the same check via `--source-plan`. The two
implementations drifted (the snippet did not type-check `source_kind`; the validator later gained
`--source-rfc`). Fix: add `--source-rfc` to the validator and collapse the skill gate to one call on it.
The canonical check is the only implementation; the skill points at it rather than restating it.

**Example (test fixture SQL):** Several integration tests inserted the same row shape with only values
changed. A schema change then required editing every copy. Put repeated fixture SQL in one
domain-named test helper with the differing values as arguments; keep assertions in the tests and
scenario-specific SQL local.

**Exception:** A genuinely independent second copy that is never consumed as authoritative (a cache that
is always validated against the source, a display snapshot) does not drift dangerously. The family bites
when both copies are read as the answer.

## 22. Temporal / ordering invariants (E)

An earlier event cannot consume state that only a later event establishes; when inputs change the
preconditions, recompute them after each change rather than once at the start.

**Failure signature:** Logic computed a precondition (a tolerance, a candidate set, a parsed value) once,
then mutated the inputs (shrank a window, removed matched items, advanced a cursor), and reused the stale
precondition against the new state. The result admits an invalid candidate, or rejects a valid one, or
consumes a second value from a now-exhausted source.

**Shape trigger:** You are writing a multi-phase or sliding-window matcher, a loop that mutates a shared
structure, or code that parses a value inside a try block and then derives a second value from it
outside the block. Ask: after each mutation, are the preconditions (window tolerance, candidate count,
parsed object, cursor position) still valid for the remaining state? If the mutation changes what would
be admissible, recompute before the next step. Prefer an ordered structure (a deque popped once per
event) over a dict keyed by a non-unique tuple, which silently overwrites on collision.

**Example:** A two-pointer sliding-window matcher computes a tolerance proportional to the current window
size, then shrinks the window from the left but reuses the stale tolerance, so the shrunken window admits
a candidate that is invalid for its new size. Or: phase 1 of a matcher removes exact matches, and phase 2
brute-force-checks the fallback against the original full set rather than the post-phase-1 remainder, so
its feasibility prediction is wrong because the candidate count changed. The fix in both is to recompute
the precondition after every state change. (Illustrative anchors: tax-reporting #106, #107,
#108, #110.)

**Exception:** When preconditions are genuinely invariant across all mutations (a constant tolerance, a
monotonically growing candidate set), recomputing is redundant. The family bites when the mutation can
change admissibility.

## 23. Layering / dependency direction (F)

Dependencies point one way; logic that depends on a lower layer's detail does not belong at a higher
layer, and a lower layer must not reach up for a constant or type owned above it.

**Failure signature:** An orchestration layer accumulates domain logic until it is both the coordinator
and the rule book, or a lower layer imports a constant or type from a higher layer and creates a cycle.
The module grows past its size budget, or an extraction fails with a circular import.

**Shape trigger:** You are adding logic to an orchestration layer, extracting a helper to a new module,
or splitting responsibilities. Ask: does this logic belong to the layer that owns the data or rule it
operates on, or has it accreted in the orchestrator by convenience? And does the extracted module depend
only on lower layers, or does it reach back up for a constant from its source module? Move domain logic
to a dedicated service when coordination grows; resolve constants downward.

**Example:** A thin orchestrator grows past its size budget because each new rule was added there for
convenience. Extracting the rules into a dedicated service reveals that the service needs a constant
still owned by the orchestrator, so a naive extraction creates a circular import. The fix is to move the
constant to the layer that owns it (downward) so the extracted service depends only on lower layers, and
to keep the orchestrator as coordination only. (Illustrative anchors: tax-reporting #28, #49,
#86, #87, #88, #121.)

**Exception:** A genuinely cross-cutting concern (logging, telemetry) that is intentionally allowed to
appear at every layer does not violate directionality. The family bites when domain rules or owned
constants flow the wrong way.

## 24. Data-loss observability (G)

When a matching, aggregation, dedup, or transformation step drops or fails to match a record, the drop
must surface visibly; a silent discard is a data-loss bug even when the program exits zero.

**Failure signature:** Records that should have been matched, paired, or carried through are absent from
the output, and nothing in the logs at warning or above explains where they went. The output looks
complete and valid; it is not.

**Shape trigger:** You are writing or reusing a matcher (FIFO pairing, key join), a dedup step, a
filter-before-aggregation, or any guard that reads a manifest or patterns file. Ask: for every input
record that is not carried to the output, is there an explicit fallback and a warning? And for every
guard that depends on a file (a manifest, a patterns list), does it fail closed when the file is absent
(a missing grep target exits non-zero, so a naive "cmd and echo BAD or echo GOOD" reports GOOD exactly
when the guard cannot run)? Matched-target counts should warn when one source event matches more than one
target item, to surface amount collisions without blocking splits.

**Example:** A matcher pairs source events to target items by a key tuple, and unmatched source events
are simply not emitted, with no warning. Or a hygiene guard runs "grep -f patterns && echo BAD || echo
GOOD", but the patterns file is gitignored and absent in CI, so grep exits non-zero and the guard prints
GOOD, a false pass, exactly when it cannot run. The fix is an explicit fallback for every unmatched
record logged at warning or higher, and a fail-closed guard that distinguishes "could not run" from
"ran clean". (Illustrative anchors: tax-reporting #40, #51, #73, #102, #126.)

**Exception:** A drop that is intentional and documented by the domain (a materiality filter, a known
suppression) does not need a warning, provided the suppression is itself visible elsewhere (a stated
threshold, a logged count). The family bites when the drop is silent and unintentional.

## 25. Verify the real thing, not the abstraction (H)

Do not trust names, summaries, mocks, or plan pseudocode; trace the actual data from source to output
and confirm the behavior against the real implementation.

**Failure signature:** A claim about production code (a field's semantics, a file path, a line number, a
function's return shape, an enumeration's cases) is asserted from a name, a docstring, or a plan's
pseudocode, and the assertion is wrong. A test passes against a mock that does not match the real
collaborator, or a plan task is built on a field-name conflation that the real data contradicts.

**Shape trigger:** You are about to assert that something is "handled correctly", write a plan task that
claims a fact about production code, or trust a summary (a docstring, a headline, a reviewer's gloss).
Code inspection alone is insufficient. Ask: have I traced the actual data from the source to the output,
and have I read the function's implementation (not just its name) to learn what patterns it really
supports? For plan pseudocode that compares two same-named fields across objects, trace the fixture to
confirm the two names denote the same economic quantity before implementing. For an enumeration claimed
as N-case, count the implemented branches.

**Example:** A plan compares two fields by name across two domain objects and assumes they are the same
quantity, but the objects name two different economic values that happen to share a label, so the
comparison is meaningless. Or a test verifies "YES/NO" rendering against a flag the fixture sets via a
nested object, but the real renderer reads a different field, so the test passes against a mock and the
production path is untested. Or a request-boundary filter/middleware is covered only by constructing it
outside the application container (or by a controller harness that never registers production filters),
while a coverage matrix marks the live path "checked". The fix is a data trace: read the implementation,
set the fixture fields to different-but-realistic values so a conflation fails visibly, assert against the
real collaborator, and for request boundaries require a full-context harness that loads the registered
chain (resolve naming from company and project guidelines; do not invent a universal class-name suffix).
(Illustrative anchors: tax-reporting #71, #72, #99, #100, #101, #116, #120, #123, #132;
request-boundary harness fidelity also encoded in review-agents `testing#harness-fidelity-gap`.)

**Exception:** A purely structural claim (a file exists, a function is exported) can be settled by
inspection alone. The family bites for any claim about semantics, behavior, or data identity.

## 26. Tests Must Not Depend on Gitignored Data

Test data that a test reads at runtime must be committed to version control, inlined in the test, or
generated deterministically at test time. It must never live in a gitignored path. A test that opens a
gitignored fixture (a local snapshot, a scratch JSON, a personal data file) passes on the machine that
happens to have the file and errors at setup on every fresh clone and CI run, because the file is absent
there. Such a test is not a portable contract; it is a latent CI failure that surfaces only when someone
else runs the suite.

This applies to characterization/golden-snapshot tests in particular: capturing a "golden" value into a
gitignored file and asserting against it from a test re-creates this failure mode by design. Inline the
expected value as a literal in the test, or commit the snapshot to the repo.

**Failure signature:** A test's `setup_method` / fixture loader calls `pytest.fail` (or raises) when a
data file is missing, and that file lives under a gitignored directory (`docs/tmp/`, a personal data
folder, a machine-local scratch path). The suite is green locally and red on CI or a fresh clone.

**Shape trigger:** You are about to read a data file from within a test, or to capture pipeline output
into a snapshot file for a characterization test. Ask: is this path version-controlled? Run
`git check-ignore <path>`. If it returns the path, the test depends on data that does not exist on a clean
checkout. Either inline the value, commit the fixture, or generate it deterministically in the test.

**Example:** A characterization test captures two aggregated gain values into
`docs/tmp/derivatives-characterization-golden.json` (gitignored) and reads them in `setup_method`,
calling `pytest.fail` when the file is absent. The test passes on the author's machine and errors at
setup everywhere else. The fix is to inline `Decimal("136.01")` and `Decimal("-1.00")` directly in the
test methods and delete the snapshot file, so the contract holds on any checkout.
(Illustrative anchors: tax-reporting #189.)

## 27. Prefer Safe-Default Autodiscovery Over Operator-Supplied Parameters When Generalizing a Tool

When generalizing a tool that was hardcoded to one context (one repo, one domain, one config), the
first instinct is to **parameterize** the hardcoded values: turn the embedded keyword list, magic
constant, or fixed ordering into a CLI flag or config file the operator supplies per run. This
relocates the bespoke knowledge from the engine to a per-run file but does not remove the manual
step; the tool is technically context-agnostic yet practically bespoke-per-run.

Before parameterizing, ask whether the parameter is needed at all. If the tool performs a
classification or routing where the buckets have **asymmetric cost** (mis-assigning to one bucket is
costly, e.g. promoting a project-specific record into a shared cross-project store where it pollutes
every consumer; mis-assigning to the other is harmless, e.g. keeping a genuinely-shared record local
just loses some reuse), then identify only the **costly bucket** via stable, context-independent
signals and default everything else to the **safe (harmless) bucket**. The safe default makes the
costly error impossible by construction, so the classifier never needs to recognize the safe-bucket
inputs precisely and therefore never needs the operator to supply the domain vocabulary that would
let it do so. The result is zero-config; keep the parameter only as an optional override.

**Failure signature:** A "generalized" tool ships with a required `--<domain>-keywords <file>` flag
(or equivalent) and the run book instructs the operator to curate the repo's domain terms by hand
before each run. The manual step is the symptom of a parameter that safe-default autodiscovery could
have eliminated.

**Shape trigger:** You are converting a hardcoded value into a parameter (adding a CLI flag, a config
key, or a "curate this file per repo" instruction) so a tool built for one context can run elsewhere.
Pause and ask: is there a bucket whose correct identification lets me default every other input
safely? If yes, detect that bucket from stable signals and drop the parameter.

**Example:** A migration tool classifies each legacy lesson as project-specific or cross-project. The
first generalization extracted the hardcoded domain keywords into a `--domain-keywords <file>` flag
the operator curates per repo. The better design recognizes the asymmetry: mis-promoting a
project-specific lesson into the shared cross-project corpus is costly; keeping a cross-project
lesson local is harmless. So the classifier identifies the cross-project bucket only, via a stable
family tag or a generic engineering-shape vocabulary drawn from a shared catalog, and defaults
everything else to project-specific. No domain keywords are needed; the tool runs zero-config.
(Illustrative anchors: tax-reporting lessons-corpus plan, 2026-06-29.)

## 28. Minimal Solution Ladder (Before Writing Code)

Climb this ladder **after** reading the task and tracing the code the change touches. The ladder shortens the solution, not the understanding. Lazy about implementation, never about comprehension.

Stop at the first rung that holds:

1. **Does this need to exist?** Speculative or "for later" work: skip it and say so in one line (YAGNI).
2. **Already in this codebase?** Reuse existing helper, util, type, or pattern; re-implementing nearby code is the most common slop.
3. **Standard library does it?** Use it.
4. **Native platform feature covers it?** Prefer built-ins (HTML input types, CSS, DB constraints) over custom code or new dependencies.
5. **Already-installed dependency solves it?** Use it; do not add a dependency for what a few lines can do.
6. **Can it be one line?** One line.
7. **Only then:** the minimum code that works.

**Bug fixes:** a ticket names a symptom. Before editing, grep callers of the function you will touch. Fix at the shared choke point where all callers route through; patching only the reported path leaves sibling callers broken.

**Never simplify away:** input validation at trust boundaries, error handling that prevents data loss, security measures, accessibility basics, anything explicitly requested.

**Deliberate simplifications** with a known ceiling (global lock, O(n²) scan, naive heuristic): leave a short comment naming the ceiling and the trigger to revisit (for example throughput threshold, second implementation needed).

**Tests:** non-trivial logic (branch, loop, parser, money/security path) deserves one runnable check (smallest `test_*` or self-check); trivial one-liners need no test (YAGNI applies to tests too).

**Upstream pattern:** adapted from [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail); deep links in `skill-upstream-catalog.md` **Merged pattern index**. Merged here instead of a persistent session-mode skill. Complexity review tags live in `review-agents/simplification.md`.

## 29. Unbounded Loops and Unbounded Accumulation Are Resource Bugs, Not Style Issues (H)

Language-agnostic form of the 2026-20 GB incident (Python details in `python_guidelines.md` #21):

- Every unbounded loop (pagination drains, cursor/retry loops, polling, event consumption) must have TWO independent exits: a hard ceiling (iteration count or accumulated-size cap) and a no-progress guard (an iteration that yields nothing new stops loudly, logging the potential data loss). "The server terminates the loop for us" is an assumption, not a bound; any refactor that changes the advance/dedup strategy must re-prove termination.
- Anything that grows per iteration inside a loop (log records, buffers, result lists) inherits the loop's bound. Test frameworks that capture logs or output turn a log-per-iteration infinite loop into unbounded memory growth; the host dies, not the test.
- Test suites for any language should run under a per-test wall-clock timeout so a runaway test is killed early; treat a timeout as a loop bug, never a flake to suppress.
- Synthetic test fixtures must model the fields the production code branches on; fixtures skinnier than real input data validate strategies under conditions that cannot occur in production.

## 30. Derive Bit Lengths From Byte Layout Sizes (Multiply, Do Not Divide)

When a binary layout is measured in whole bytes (envelope tag, nonce, fixed-width field) and an API also needs a bit count, define the **byte** constant as the source of truth and derive bits by multiplying (`bytes * 8` / `Byte.SIZE`). Do not define a bit constant and derive bytes via integer division (`bits / 8`): truncation silently under-sizes layout checks when someone later picks a non-byte-aligned bit value.

**Shape trigger:** Paired `*_BITS` / `*_BYTES` constants for crypto or wire framing.

**Example:** AES-GCM tag layout: `TAG_LENGTH_BYTES = 16` then `TAG_LENGTH_BITS = TAG_LENGTH_BYTES * Byte.SIZE` (still 128). Prefer this over `TAG_LENGTH_BITS = 128` with `TAG_LENGTH_BYTES = TAG_LENGTH_BITS / Byte.SIZE`.

## 31. Cite Code in Durable Documents by Stable Anchors, Not Line Numbers

**Principle:** Family C (shared-artifact coordination: a document and the code it describes must co-evolve).

**Shape trigger:** A long-lived document (backlog item, review finding, architecture note, ADR) points at production code as `file.py:NNN` or "the guard at line N".

**Rule:** In any document expected to outlive the current edit, cite code by a stable anchor: a quoted snippet of the target expression plus its enclosing symbol (function, method, or named constant), or a unique searchable string. Never by line number. Line numbers re-stale on every unrelated insert or delete above the target, so each later review round re-finds the same defect; when fixing a stale line cite, replace the cite form itself rather than bumping the number. Line numbers remain fine in throwaway artifacts (diffs, logs, session scratch) whose lifetime is shorter than the code they cite.

**Example:** A residuals backlog item cited a guard predicate as `orchestrator.py:631` and a scrub call as `orchestrator.py:660`. A docstring expansion one review round earlier shifted both by one line; the next review flagged the item as stale. The durable fix kept the quoted predicate and scrub text and referenced the enclosing `_deliver_follow_up` method, plus a line-free description of where the regex constant lives. A coincidentally still-correct line cite in the same item was stabilized too, since it belonged to the same volatile class.

## 32. Split a Guard's Unsuitability Causes: Out-of-Scope Skips with a Witness, Config Drift Warns Loudly (B)

**Principle:** Family B (error-policy propagation: each unsuitability cause of a guard gets its own outcome direction, matched to its cost of silent failure).

**Shape trigger:** A guard's applicability test (scope check, ownership key, license or feature precondition) can fail for more than one reason, and the guard protects a fail-closed value. Ask: which failure causes are legitimate "not applicable here", and which are evidence the wiring broke?

**Rule:** On failure, split the outcome by cause. A legitimate out-of-scope failure skips the guard with a one-line witness note so the skip is reconstructable later. A wiring/config-drift failure (the guarded resource moved, the configured path went stale) emits a loud warning that names the drift, never records the outcome as a clean pass, and never silently inherits the out-of-scope branch. Collapsing both causes into one unresolved branch flips the guard fail-open exactly where it is needed most; the pre-change behavior that failed closed becomes a silent skip.

**Example:** A pre-commit duplicate audit scoped its company-guidelines check to repos under the company workspace root. The rewritten test treated "repo outside the root" and "under the root but the master file moved" as one unresolved case with a single silent trivial pass, where the drift case had previously failed closed as a tool error. The fix split the branches: the out-of-scope skip prints a one-line note; the missing master prints a config-drift WARNING, continues to the placement-evidence check, and is never recorded as a clean pass.

## 33. Silent Clamps Must Be Observable On Record And Report (G)

**Principle:** Family G (silent data handling must surface; the mutation-side sibling of #24's drop-side rule).

**Shape trigger:** A trust-boundary guard rewrites a hostile input value into the valid range (clamp to a horizon or budget, truncation, coercion, floor/ceil) instead of dropping the record. Ask: after the rewrite, can any consumer or operator tell the field's value is synthetic?

**Rule:** When a guard clamps or normalizes an out-of-range external value into validity, the rewrite must be visible at two levels. Mark the mutated record with an explicit flag so programmatic consumers can distinguish clamped data from genuine data, and surface the clamp in the human-facing report or reasons so any decision made on the clamped value names its basis. A silent clamp lets synthetic data masquerade as upstream-genuine, hides whether the guard ever engaged, and leaves the guard testable only through internals.

**Example:** A probe clamps an externally supplied reset timestamp that lies beyond its maximum horizon to the horizon value. Without a marker, a scheduler treats the clamped epoch as the upstream system's genuine answer, and no report line explains why a pause was or was not armed. The fix marked the clamped record and appended a "reset clamped to horizon" reason to the report.

**Distinguishing from #24:** #24 covers records absent from the output; this covers records present with falsified fields. Both share the failure signature "the output looks complete and valid; it is not".

## 34. A Missing Timestamp in an Expiry Admission Check Must Refuse, Not Default to Zero

**Principle:** Family B (error-policy direction: a guard's degraded input must route to the outcome whose failure is cheaper to recover from).

**Shape trigger:** An admission check compares elapsed time against a lease, TTL, token expiry, or staleness horizon (`now - t >= limit`), and the timestamp is read from stored state that an interrupted or partial writer may have left missing or malformed.

**Rule:** Treat a missing, non-numeric, or unparseable timestamp as failing the admission condition: not expired, action refused, resumable reason emitted. Never substitute a default. Epoch zero (or a minimal datetime) maximizes apparent age and converts missing data into an authorization grant for the privileged action; a far-future sentinel silently blocks recovery forever. Refusal is the only direction whose failure cost is a retry instead of a duplicate execution.

**Example:** A runtime driver's reclaim operation releases an interrupted worker's claim only when the claim's stored timestamp is at least a fixed lease old. Reading a missing timestamp as epoch 0 would make every timestamp-less claim instantly reclaimable, so a half-written manifest could hand a live worker's task to a second worker. The shipped behavior refuses such claims with a resumable stale-claim reason and no mutation; only a real, old, numeric timestamp admits.

**Distinguishing from #4:** #4 picks a numeric sentinel so absent-field arithmetic is a no-op. Inside an admission comparison no numeric sentinel is a no-op, so the absent field must fail the check itself.

## 35. Do Not Duplicate Relocatable Identifiers in Comments (D)

**Principle:** Family D (single source of truth)

**Shape trigger:** A header comment or operator note lists versioned filenames, enum ordinals, or other identifiers that already appear in mounts, resource paths, or generated code, and a later rename updates the code path but not the comment (or the reverse).

**Rule:** Prefer a pointer to the owning artifact ("migrations mounted in `docker-compose.yml`", "see the SQL file header") over copying the identifier list into a comment. Comments that restate relocatable identifiers go stale without failing CI.

**Example:** A Compose header said "Segments V3 + V4" after the event-ingest script was renumbered to V5. Reviewers flagged the mismatch. The fix dropped the version inventory from the comment and pointed operators at the mount list and Layer 2 docs.

## 36. A Grep Pattern Beginning With a Dash Needs an Explicit Option Separator

**Shape trigger:** Any grep/ripgrep invocation whose pattern argument starts with `-` (for example matching an option-like token such as `--incoming-root` in config or script text).

**Rule:** When a grep-family pattern can begin with a dash, pass it after `-e` (or `--`): `grep -nF -e '--flag "value"' file`. Without the separator, grep parses the pattern as a command-line option and exits with a usage error (rc 2), which a fail-closed gate reads as "marker missing" and a fail-open pipeline can read as success. Verify the exact command form once against the shell's real grep at authoring time; BSD and GNU grep differ in message but both refuse.

**Example:** A plan's ordering gate keyed a line number on `grep -nF '--incoming-root "$VAR"'`; BSD grep exited 2 on every tree, so the gate reported "marker missing" even on a correct tree, and the plan's exit-0 done-when was unreachable. Adding `-e` restored both runnability and discrimination (a faithful tree passed, inverted and absent-marker trees failed).

## 37. An Exported Variable Reaches Only Children: Sibling Scripts Share No Environment

**Shape trigger:** Two helper scripts invoked one after another by a wrapper (or by an agent shell), where the first must hand state (a directory path, a token, an id) to the second, and someone reaches for `export VAR=...` in the first script.

**Rule:** An export propagates only downward, to the exporting process's descendants; a script that has already exited cannot hand its environment to the sibling that runs next. Pass cross-script state through a file artifact instead: the producer writes the value to its documented output path and the consumer reads and derives it from that path (normalize and validate before use). When the state is a directory, the consumer should verify it matches the expected location pattern before acting on it, so a caller-supplied arbitrary path is never trusted blindly.

**Example:** A plan prescribed that an authoring script export its temp-run directory so the sibling rewrite script's cleanup trap could remove it. The reviewer probed the mechanism empirically: the variable was unset in the rewrite step, because the two scripts are sibling processes spawned by the calling shell, and the first had exited before the second started. The fold replaced the export with deriving the directory from the input file's own path (the producer writes its output inside that directory), which needs no environment at all.

## 38. Never Inline a Single-Quoted Bash Trap String That Contains Single Quotes

**Shape trigger:** Writing `trap '...multi-line body...' EXIT` where the body needs quoted arguments (a `printf` format, a message string).

**Rule:** Bash cannot nest single quotes, so an embedded `'` in a single-quoted trap string terminates it and silently corrupts the body (a `printf '%s\n'` degrades to `printf %sn`, appending a literal `n` to the output). Put the trap body in a handler function and register the bare name: `cleanup() { ...; }` then `trap cleanup EXIT`. The function also keeps `$?` capture and late evaluation of variables readable.

**Example:** An EXIT trap relaying lock-export lines was written inline single-quoted; the corrupted format appended a stray character to the relayed token, so the calling shell's eval captured a value that could not release the lock, on exactly the fault paths the trap existed to protect. A test that only counted `export ` lines passed vacuously; the catch came from asserting the relayed values equal the acquire-log values. See also #37 (sibling-script state passing) from the same incident.

## 39. No Temporal Commentary in Code or Config Comments

**Shape trigger:** A comment in code, a config file, or any file a program reads at runtime narrates when something happened or what changed: dates, release or version numbers, "added", "removed", "changed", "previously", "no longer", "temporary", "for now", "until X migrates", or a dated TODO.

**Rule:** Comments explain why the code exists and what invariants it keeps. Git history owns when things changed and what the diff was; a comment that retells it rots the first time someone edits the code and cannot fail CI. Do not write temporal commentary. When a comment seems to need deeper context than a few lines can give, do not narrate the history: point at the owning record instead: a tracker ticket key or a document path, so one canonical source carries the story.

Allowed: a comment that states why the code is the way it is; a bare ticket key or document reference left where a future reader would otherwise reverse-engineer the reason; a revisit trigger stated as a condition (per Minimal Solution Ladder), not as a date.

Not commentary (out of scope of this rule): license and copyright headers; changelog-type documents whose only purpose is history; time values that are data (a schedule expression, a TTL, a timeout); a condition-based revisit note.

**Example:** Bad: `// Removed the retry loop in v2.3 (2026-01-15) after INC-4012; reinstate if the queue grows.` Good: `// Retries are unnecessary: the broker redelivers on its own (see INC-4012).` The bad comment forces every future reader to reconcile two histories; the good one states the invariant and names the record that carries the evidence.

## 40. Commit Messages Lead With the Why

**Shape trigger:** Any commit message: a one-line subject, or a subject plus body.

**Rule:** The reason for the change is the main content of a commit message. The subject leads with a compressed why, after any prefix the repository requires (a story key, a change type); the body opens with the short why explanation when the subject cannot carry it. Strictly required formats stay: story-key prefixes, change-type prefixes, structural-versus-behavioral statements, and review-marker trailers are all kept; they wrap the why, they do not replace it. A message that says only what changed is a defect: git already shows what changed; only the author knows why it was worth changing.

**Example:** Weak: `PROJ-1234: add retries to invoice sync`. Strong: `PROJ-1234: retry invoice sync because the billing API drops about 1% of requests under load`. With a body: the body opens with the why in one to three sentences, then the notes.

## 41. Expand the Variable After a Base Prefix in Bash Arithmetic

**Shape trigger:** Bash arithmetic over zero-padded numeric fields (calendar dates, timestamps, fixed-width counters), especially `10#`-forced operands inside `$(( ))`.

**Rule:** A base prefix does not expand a bare variable name after it: `$((10#mm))` parses `mm` as literal digits and errors; write `$((10#$mm))`. Keep the forced base on every zero-padded field: plain arithmetic reads a leading zero as octal, so `08` and `09` fail without it. Each field needs both halves: the `10#` prefix plus its own `$`.

**Example:** An iso8601-to-epoch helper wrote its month and day terms as `10#mm`-style tokens and failed on the first real timestamp; expanding every field (`10#$mm`, `10#$d`, `10#$HH`) fixed it. A fixture using month `07` passes both wrong forms, so the test fixture must include an `08` or `09` field to pin the rule.

## 42. Gate a Cleanup Trap on Ownership and Disarm at the Irreversible Step

**Shape trigger:** A script creates an external artifact mid-flight (a claim, lock, or temp directory) and an exit or signal trap removes it on failure.

**Rule:** The trap deletes only while every gate holds: this process created the artifact (a flag set only at the creation site) and the operation has not passed its irreversible success step (a flag set immediately after it). Refusal arms that delete the artifact themselves do so under the same gates, so cleanup never double-deletes and never touches an artifact this process did not create. Disarm at the irreversible step, not at exit: a failure after that step must leave the artifact and its resource paired, not delete one and strand the other.

**Example:** A take-style operation created its claim file, then the resource-creation step failed on an uncreatable parent directory: the run exited with the fresh claim stranded, and a signal mid-creation had no handler at all. The fix armed the trap at claim creation, set the done flag right after the resource was secured, and had the explicit refusal arms clean their own state. Four independent reviewers converged on the same hole in one round; treat that convergence as the shape's recurrence signal. See also #37 (sibling-script state passing) and #38 (trap string quoting).

## 43. An Invocation Is Not an Inspection: Never Probe a State-Changing CLI by Running It Bare

**Principle:** Family H (verify the real thing, not the abstraction: reading a command's contract is a read operation; invoking it is the operation).

**Shape trigger:** you want a script's usage text, or to confirm it is wired and reachable, and the script sits in an operational family (setup, acquire, release, migrate, deploy) whose arguments are optional.

**Rule:** inspect with `--help` or by reading the argument-parsing source; never invoke the command bare to "see what it does". A command with no required arguments executes its full effect the moment it runs: locks are acquired, markers and manifests are written, and when the invoking shell dies the partial state strands for recovery. If a probe already ran, verify the side effects with the tool's own read-only status surface before any recovery, and release a stranded hold only with the token that invocation itself printed.

## 44. The ai-playbook skills repository Declares the focused-never-full Test Suite Policy

**Shape trigger:** Any execution-validation guidance, skill text, or plan that decides whether a repository's complete test suite runs, and any run in the ai-playbook skills repository selecting what plan validation executes.

**Rule:** A repository declaring the `full-before-final` suite policy runs its complete suite once at its final boundary; a repository declaring the `focused-never-full` suite policy never runs it. The ai-playbook skills repository declares `focused-never-full`: its execution validation never runs its whole suite and instead runs plan-specific commands, the relevant focused regression suites (the liveness pin suite included when its pinned surfaces are touched), and the named repository gates (this repository's pins suite and public-hygiene scan). The declaration lives in the repository's `.ai-playbook/facts.md` as the `test_suite_policy` key.

**Example:** A plan executed in the ai-playbook skills repository lists two focused pytest commands under its validation commands: Phase 2 runs those two commands plus the pins suite and the public-hygiene scan, and never assembles a whole-suite inventory run. The same plan executed in a repository declaring `full-before-final` adds one complete-suite run at that repository's final boundary.

## 45. Never Assume an Environment Fact: Verify in the Actual Execution Context

**Principle:** Family H (verify the real thing, not the abstraction) extended to the execution environment: what the fired context resolves is the contract, not what the authoring shell resolved.

**Shape trigger:** you are authoring or reviewing anything a script, template, or generated artifact will later run in another context (command templates, launchers, plists, wrappers, cron payloads).

**Rule:** never assume an environment fact - a utility's availability at any path, PATH resolution, a file at a named path, a tool version, a reachable service, permissions - in anything that artifact will later run. Resolve and verify each assumed fact at creation time in the actual execution context that will run the artifact (the scheduler or daemon context, not the interactive shell), and fail creation loudly when resolution fails. A success side effect of an early leg (a touched sentinel, a clean exit of an early chain stage) is not proof the payload ran: verify the payload's own start signal (its log, its exit, a post-start probe) before reporting the work done.
