# Review Panel Selection

## Shared scope and complexity policy

This document is the single source of truth for selecting focused or broader review panels. Use scope and complexity evidenced by the plan and changed work: affected components and contracts, interactions, behavioral and state-transition complexity, concurrency and safety boundaries, and reasoning effort. Task and file counts are useful signals, but plan size alone does not determine the panel. Project ownership, type, and visibility never change review strictness on correctness, while the `security` lens applies its single-user and pet-project boundary (`security.md`) when that section's personal or pet trigger matches (company projects keep full security review). Use the shared default five-worker panel when evidence does not justify an adjustment; use a focused panel when work is demonstrably narrow and the risk-signal floor below permits it. Scope and complexity can raise panel breadth; the risk-signal floor remains a minimum and overrides narrower selection.

All orchestrators (`doing-code-review`, `review-plan`, `rfc-design`, `review-confluence-doc`, and `execute-plan` for per-task intermediate selection) reference this file for worker launch, lens load, and focused or escalated panel validity; do not duplicate panel policy inline.

## Recommended five-worker panel

Normal full code, plan, and RFC reviews launch exactly these workers:

| Worker | Required lenses | Conditional lenses | Owns |
|--------|-----------------|--------------------|------|
| `correctness-completeness` | `quality`, `implementation` | none | Runtime correctness, requirement coverage, wiring, compatibility |
| `testing` | `testing` | none | Test strategy, discriminating assertions, failure paths, test hermeticity (ambient-input enumeration) |
| `design-simplicity` | `architecture`, `simplification` | none | Dependency direction, maintainability, unnecessary structure |
| `contract-docs` | `documentation` | `consistency` for plans and RFCs and when contract-impact closure triggers (duty: `documentation.md` phase 1) | Contracts, source-of-truth drift, prose, cross-section consistency |
| `risk` | `security` | `concurrency`, `premortem` when signals below match | Security, ordering, rollout, and operational failure modes |

Prepend `severity-calibration.md` to every worker prompt. Each worker records every loaded lens. Pattern IDs retain the originating lens prefix, with one exception: the conditional risk lenses `concurrency` and `premortem` are loaded lenses but NOT Pattern-ID owners: findings from those lenses are staged under the `risk` worker's base lens owner as `security#<slug>` (for example a race outcome becomes `security#race-condition`). A plan prescribing verbatim multi-line bash where a script file under scripts/ would carry the mechanical logic is a design-simplicity finding candidate (the runnable-carrier preference).

An execute-plan run record claiming backlog filings whose tree leaves them uncommitted and untracked is a blocking finding, never pass-with-notes; a recorded tracked landing path satisfies the check.

## Launch accounting

- A worker is one launched sub-agent. Every descendant sub-agent is an additional worker.
- Worker returns declare `descendant_launches`; use an empty list when none launched.
- Flatten every descendant into staging Panel accounting with its `parent_worker`.
- Review workers must not launch nested review sub-agents. Premortem personas are independent reasoning sections inside `risk`.
- The hard ceiling is six actual launches per review pass, including descendants.
- At most one optional sixth escalation worker may launch in an active review run. Record `escalation_reason`; a second escalation is prohibited until a new run begins.
- The sixth worker requires an independent high-risk domain that cannot be covered credibly by `risk`, or an explicit user request. Do not use it for routine breadth.

A worker death inside a round is a dead leg, not a panel failure: inventory the dead leg's partial disk effects (records written, commits made) before any relaunch, relaunch only the missing panel member, and never the whole panel; the declared-dead worker is not awaited, and a silent worker past the runtime's worker-inactivity window counts as dead at the next parent check. The recovery runs through the reserved-slot precedence's replacement-focused-round regime (an in-round retry proceeds only while more than one launch slot remains), never as a fresh arming of the whole panel; a relaunch names a fresh emit-early path, never the dead leg's.
## Focused panels

A narrow review may launch fewer than five workers when the artifact and user request do not need a full panel. Record `panel_mode: focused` and `selection_reason`.

Before launching a focused code round, check for a changed-code readability signal: a changed callback or nested block with substantial cognitive load or an observable side effect, a method-local type, or ambiguous local names as `quality.md` item 6 defines them, or a changed method meeting the method-length signal defined in `projects/.ai-playbook/jvm_guidelines.md` section 28. Also check for a semantic-naming signal: the diff changes a type's responsibility in a way that conflicts with its name, or changes, introduces, or renames a type in an evidenced analogous pair when the changed scope exposes inconsistent names for the shared role. When either signal exists and the selected panel does not load the `quality` lens, issue a warning-only recommendation to include the existing `correctness-completeness` worker, which owns that lens. Also check for a first-review signal: a branch whose first staged review round's diff adds a new production mechanism, a new configuration key, or a new production artifact type (docs-only and test-only branches are out of scope); when this signal fires, extend the warning-only recommendation's set with the `design-simplicity` worker. If no signal applies, keep the selection unchanged; if a signal's matching lens is loaded or its matching worker is included, hold that signal's recommendation. The recommendation adds no worker role or review round; omitting it never blocks launch or readiness.

Common focused panels:

- docs-only prose: `contract-docs`, plus `correctness-completeness` when prose specifies normative behavior;
- test-only change: `correctness-completeness`, `testing`;
- narrow security review: `correctness-completeness`, `testing`, `risk`;
- explicit `only check X`: the worker that owns X, plus correctness when the requested review can affect behavior.

Do not label a focused panel as a full review.

### Targeted follow-ups

When `review-loop` or an `execute-plan` Phase 3 round runs a targeted round after fixes:

- Always include `correctness-completeness` plus every worker that owned a staged finding or whose domain the fixes touched.
- Prefer a focused targeted round over a full-panel round when verifying narrowly scoped fixes (additive guards, single-component edits), especially late in a loop; reserve full panels for fresh full-digest rounds. The preference applies only when the final selected set (ownership plus soften-watchlist additions) has fewer than five workers.
- Exit-coverage rules still apply before declaring exit on a focused clear round: `review-loop` exit criteria (including the design-simplicity hybrid) for loop runs; for Phase 3, exit is governed by the Step 3.4/3.5 clear-round quality bar plus the one-fresh-clean-review condition; exit coverage additionally follows the once-only allowance of the at-most-one exit hybrid rule in this section.
- Before loop **exit**, if the clear-candidate round would omit `design-simplicity`, include it in a hybrid pass (see `review-loop` exit criteria); this coverage is the once-only allowance's single exit hybrid, never an additional pass. Do not exit on contract-docs/risk-only cleanliness alone after architecture-relevant code landed earlier on the branch.
- When the plan has production paths and a prior round was blocking-clean on them under the risk and correctness lenses, schedule at most one exit hybrid (the missing quality-bar lenses, typically design-simplicity) for clear-round coverage; when the plan has no production paths, any blocking-clean round satisfies that precondition; in both branches the exit hybrid is still required before execute-plan Step 3.5's clean-review row may exit, unless the prior blocking-clean round was a full panel (it already carried every quality-bar lens, so exit coverage is satisfied). Do not resume docs/test-only focused rounds after it, and a blocking finding in the exit hybrid re-enters the normal address path. The exit-hybrid once-only allowance resets when any address pass after the hybrid mutates the digest, so the post-fix exit attempt again requires coverage.
- When a soften watchlist has `open` rows, include the lead worker for each open pattern (tiered ownership table above).
- Paired-surface renumber and dual-entry policy changes: after a migration renumber, force the `contract-docs` and `correctness-completeness` workers on the paired surfaces even in a focused round; after a dual-entry validation-policy change, additionally force the `design-simplicity` and `testing` workers so the architecture and testing lenses load the new doors (`architecture#dual-surface-policy-parity`, `testing#cross-surface-policy-witness`).

### Risk-signal floor

Before any focused selection is honored, derive risk signals from the plan's explicit must-fix paths and the current diff. A risk signal is a code-mutation signal: the change touches a public API, a cross-service call, a generated or nullable model, a serializer or message converter, or a security or rollout boundary. One more signal covers any of: a concurrent or transactional mutation of shared state, a lock or claim, a fail-open path, or log redaction.

- One or more risk signals: the worker set must include `correctness-completeness`, `testing`, `contract-docs`, and `risk`.
- Two or more risk signals: the full five-worker panel (adding `design-simplicity`).
- Catalog / helper door change: when the diff changes a materialize / floor / catalog loop, or pairs a production guard change with shared test helper edits, the `testing` and `correctness-completeness` (quality) workers must run the catalog-enumeration check (`quality#typed-catalog-enumeration-door`) and the helper-retarget check (`testing#helper-path-retarget-after-door`), naming both pattern ids.

Precedence: when the floor is triggered, it overrides both the focused-round preference in the late-loop paragraph of `### Targeted follow-ups` and the `## Focused panels` section above; a focused panel is not valid for that round even when the fixes are narrowly scoped.

Boundary: a changed normative documentation example alone (docs-only or docs-plus-scripts diffs with no code-mutation signal) escalates `contract-docs` plus `correctness-completeness` coverage but does not trigger the `risk-signal floor`'s worker escalation, so docs-only focused panels stay valid; a living-documentation status claim on such a diff still requires the `doing-code-review` Step 2.5 guideline checks for the changed files' overlay, without adding a `risk` worker. Within execute-plan Step 3.1 item 6, doc/skill-only plans keep grep/hygiene commands as the `testing` worker's primary evidence.

Treat changed dependency coordinates, outbound service URL configuration, downstream error-response mapping, and the shared changed-scope trigger surfaces of the `doing-code-review` Step 2.5 mandatory-evidence rules as risk signals even when the diff is small. They require the `risk` worker and the changed files' language-overlay guideline checks per those rules; the consuming orchestrator owns which stacks those overlays enumerate.

### Boundary-contract coverage floor

Use a boundary-contract checklist in review metadata for changes to an
asynchronous lifecycle, transaction manager, database mapper, configuration
provenance, security setting, logging filter, migration, dependency coordinate,
or test runner/manifest.

Name the applicable witness layers. Cover lifecycle ownership, effective
configuration source and value, persistence state and representation,
fail-closed logging render surfaces, framework/dependency availability,
migration/runner parity, packaged deployment artifact parity, and an enabled
safety-boundary test with assertions.

A changed public contract invariant is a boundary-contract family. List directly
dependent examples and source references from `documentation.md` phase 1.

Before launch, scan new, changed, or newly reachable runtime guards and their
callees for deployment filenames, paths, labels, or property source names. Include
`design-simplicity` and `correctness-completeness` when this signal is present.
Record the policy owner, contract, comparison with the same effective values,
and any deployment gate (`architecture#deployment-metadata-coupling`).

Record a witness for each family or mark it `not applicable` after scanning
changed files and direct call paths. A generic happy-path test or source-level
import is insufficient. A missing record or dependent surface prevents a clear round.
List signals in staging Metadata `Changed-risk signals` (comma list or `none`).

### Per-task intermediate review selection

For execute-plan Step 1.2b, select workers by tier. Also apply the deployment
metadata worker rule above before launch.

| Tier | Trigger | Workers |
|------|---------|---------|
| Tier L | demonstrably narrow scope and low interaction/behavioral complexity, with no risk signals; docs/skill-only work is a common signal | one worker: `correctness-completeness`, or `contract-docs` for a docs-only diff |
| Tier M | moderate scope or interaction/behavioral complexity, with no risk signals; file count is supporting evidence | `correctness-completeness` plus `testing` |
| Tier H | any risk signal or a public-contract change | the `### Risk-signal floor` worker set; the full five-worker panel at two or more risk signals |

Exception at every tier: a diff carrying a changed normative documentation example and no code-mutation signal selects `contract-docs` plus `correctness-completeness` coverage in addition to the tier's own workers, never triggering the risk-signal floor's escalation; prose-only documentation without a changed normative example keeps the tier's own worker set.

The plan's Review tier hint sets the starting tier; post-implement risk signals may raise it and never lower it, and so may the trigger table. When triggers overlap, the highest matching tier wins (a behavior change never resolves below Tier M).

When the plan records no tier hint, derive the tier from the task's `Files:` list and the post-implement diff.

Claims census, upstream outcome matrix, and shared-surface blast radius extend the per-task lens set (patterns `documentation#prose-claims-census`, `testing#upstream-outcome-matrix`, `architecture#shared-surface-blast-radius`; bodies live in their lens catalogs): a shared handler, mapper, or schema change adds design-simplicity; a behavioral-claim-bearing docs or contract diff adds contract-docs; an external-call-boundary diff adds testing. Each mapping adds that worker to the per-task tier set when the shape is present and the worker absent. A plan or diff that closes a backlog row or has a fired trigger of the `root-cause` skill adds design-simplicity (`architecture#symptom-vs-cause`) when the worker is absent. A diff adding or editing a container-managed collaborator or a per-file framework attribute adds design-simplicity (whose architecture lens carries `architecture#collaborator-wiring`) to the per-task tier set when the shape is present and the worker absent.

A per-task pass is a separate pass from Phase 3 rounds: it carries its own launch accounting under the six-launch ceiling.

### Replacement-lens selection

When a material worker is unavailable after its permitted attempts, select the replacement through this declared rule, not narrative judgment. The selection record names the missing lens or lens group, why the original worker was not used again, the replacing round's worker or focused mode, and the review record that establishes completion. The replacement is a fresh worker instance with a narrowed evidence scope; it must not reuse the original worker's late or partial output, the replacement prompt is no broader than the missing lens requires, and it must not recreate the timed-out broad audit under a different name. Partial coverage is stated in the replacing round's record as the lenses completed and the lenses missing.

Every attempt, retry, and replacement launch counts toward the six-launch ceiling. A replacement-lens selection launches as a separate focused review round with its own launch accounting, and its own record, never as an in-round sixth worker. Within a round, when no launch slot remains for further attempts the round records the lens in `missing` (verdict `no`) and the loop proceeds to the replacement round per this section. Precedence: in a full panel the last remaining launch slot is reserved for replacement-lens selection, and worker retries may proceed only while more than one launch slot remains. Derived consequence: with five base workers launched, one slot remains and is reserved, so retries can only proceed when at least two slots remain, which in practice means focused rounds; a full-panel timeout proceeds directly to replacement-or-missing via the follow-up focused round.

Linkage: the replacing round's record names the original round and why its worker failed. When no suitable replacement exists, the lens is recorded as missing and never silently absorbed by a nearby lens.

## Manual overrides

User args bypass lens heuristics when explicit:
- `include premortem` / `include concurrency` -> load that lens in `risk`
- `skip premortem` / `skip concurrency` -> do not load that conditional lens
- `only check X` -> honor the focused-panel rules

Record selection and conditional-lens rationale in staging Metadata.

## Conditional `premortem` lens

Load inside `risk` when any domain tag or diff signal matches:

| Signal | Examples |
|--------|----------|
| `cross-service` | BFF calling multiple backends, shared catalog contracts, event ingestion vs consumer |
| `auth` | RBAC, JWT, API keys, service-to-service auth surfaces |
| `infra-config` | K8s/Helm, datasource rollout, broker autostart, env-specific YAML |
| `rollout` | Feature flags, migration ordering, backward-incompatible deploy steps |
| `concurrency` | See concurrency signals below (premortem also launches when concurrency launches) |
| `new-public-api` | New REST/OpenAPI endpoints, published SDK contracts |

**Default skip** when none match:
- Localized feature code in one module
- Docs-only or comment-only diffs
- Deletion / simplify sweeps with no behavioral change
- Test-only PRs

Do **not** use changed-line count alone as a skip gate.

## Conditional `concurrency` lens

Scan all changed files, not diff hunks only, for:

| Signal | Examples |
|--------|----------|
| Transactional scope | declarative transaction annotations, row-lock clauses, isolation-level configuration |
| Synchronization | language lock primitives, mutex types, virtual-thread pinning risks |
| Retry / backoff | retry-template abstractions, retryable-method annotations, rate-limit response mapping, circuit breakers |
| Messaging / async | message-broker consumers, outbox workers, async-method annotations, thread pools |
| Shared mutable state | Cross-request caches with TTL races, compare-and-set upserts, deque queues shared across threads |
| Job / claim SQL | claim generation columns, `PARTIAL`/`FAILED`/`DONE` transitions, cleanup CTEs that delete claims beside an optimistic UPDATE, scheduler permit/lease acquire before claim |
| Domain narrowing | `BIGINT`/`long` values cast or bound into 32-bit SQL/`set_bit`/byte[] capacity on write paths |

**Default skip** when none match in changed files or their direct call paths visible in the diff.

**SQL CTE deep-read:** when any changed file is a MyBatis mapper (annotation or XML) with multi-CTE claim/job transitions, the `risk`/`concurrency` worker must read the full statement bodies (not hunk-only) and apply `concurrency#cleanup-gated-on-update`, `concurrency#terminal-not-partial`, `concurrency#claim-generation`, and `security#null-tuple-claim-predicates` before returning zero findings on that family.

**execute-plan override:** When Phase 3 scope includes concurrency, transactional mutators, `FOR UPDATE`, or race ITs, load `premortem` in `risk` even on quiet follow-up rounds unless the user said `skip premortem`.

## `documentation` lens: two-phase execution

The `contract-docs` worker runs one or two documentation phases:

1. **Missing-docs phase**: when the run condition in the `documentation.md` opening paragraph holds.
2. **Prose-clarity phase** : only when human-readable prose was added or modified (same scope as legacy prose-clarity skip inverse).

In a focused panel, skip `contract-docs` only when neither phase above runs.

Pattern tags:
- Missing docs: `documentation#missing-<slug>`
- Prose issues: `documentation#prose-<slug>`
- Deprecated alias (legacy records only; the noncanonical Pattern ID gate requires a relaunch or `unknown#<slug>` mapping before staging; prose-clarity findings map to `documentation#prose-<slug>`): `prose-clarity#<slug>`

Prose findings default to `Low` unless the tangible consequence rules in `severity-calibration.md` justify promotion.

## Tiered ownership (dedup, not discard)

Ownership boundaries affect which worker and lens lead a dedup group, not silent discard of a different fix at the same site.

| Finding type | Lead worker | Lead lens |
|--------------|-------------|-----------|
| Runtime logic bug, wrong algorithm, edge case | `correctness-completeness` | `quality` |
| Missing wiring, incomplete feature, return propagation, API schema drift | `correctness-completeness` | `implementation` |
| Layer violation or excessive structure | `design-simplicity` | `architecture` or `simplification` |
| Missing or weak test | `testing` | `testing` |
| Hand-written third-party text in a test fixture, merged with an unsourced claim about it in the same test file | `testing` | `testing` |
| Missing compatibility witness for changed direct dependency API usage (`java_guidelines` #24) | `correctness-completeness` | `implementation` |
| Config incomplete for feature to work | `correctness-completeness` | `implementation` |
| Cross-service, security, concurrency, or rollout failure | `risk` | closest loaded risk lens |
| Missing user-facing docs or prose issue | `contract-docs` | `documentation` |
| Plan or RFC internal contradiction | `contract-docs` | `consistency` |
| Cross-artifact contract drift after a changed public contract | `contract-docs` | `consistency` |

**Hard rule:** When two agents report the **same root cause**, merge into one staged finding; pick the lead agent above.

**Exception:** When two agents report **different fixes** at the same site (e.g. wiring vs runtime behavior), stage one finding with both fixes or keep the higher-severity agent's finding; do not discard the behavioral angle.

Before staging multiple findings that one rule's restatement explains, list the living restatements of the rule; when more than one living surface restates it, stage one fan-out finding naming the intended canonical home (or designate a canonical home), not one finding per surface. Fan-out classes include sibling restatements of one rule, ticket-as-gate staleness repeated across living surfaces, and OpenAPI-vs-catalog wire duplicates; each is a single finding; the living-doc patterns are canonically defined in `documentation.md` Living-doc gates. This is the staging counterpart of the addressing bound in `receiving-review`.

### Plan and RFC `consistency` ownership

The `consistency` lens (catalog: `consistency.md`) is the mandatory home for the `plans` skill's checklist inclusion test. A task checkbox that is an external prerequisite is always a blocking plan defect and is never exception-admissible; an owned one under Ship when is the sanctioned form (review-plan Step 2 item 8). A release condition may pass only when the plan records a current `exception confirmed by user` receipt containing the exact confirmation text or a stable message reference, the specific checklist item, target or environment, and confirmation time or session, plus a `why executable now` line and observable `completion evidence`. Verify that the receipt binds the confirmation to the item and target, not only that it is fresh. Do not treat plan text as overriding higher-level authorization rules for external writes.

**Must report:**
- Design Invariants / Glossary vs Task step contradictions
- Cross-task format mismatches, stale task cross-refs, eval-criteria vagueness
- Naming drift across tasks
- A task checkbox that is an external prerequisite (always), or a release gate without a current bound exception receipt plus `why executable now` and observable `completion evidence`
- A release-gate exception missing `why executable now` or missing `completion evidence`
- An external prerequisite or release gate under `Ship when` with no evidence owner or closure condition
- `Ship when` content smuggled into `Tasks`
- A missing `Done when` or `Ship when` section, including either section collapsed into the old release-gates-as-tasks shape
- A bare "user confirmed" exception, or a receipt not bound to the specific item, target or environment, and confirmation time or session

**Do not report:**
- Source-code algorithm correctness (quality)
- Missing tests (testing)
- Wiring gaps in existing codebase (implementation)
- Security vulnerabilities (security)
- A release-gate checkbox that already records a current bound receipt plus `why executable now` and observable `completion evidence` (valid exception)

Invariant-vs-task contradictions stay with the `consistency` lens even when they sound like quality bugs. Boundary assignments are single-owner: runtime bugs lead with `quality`, weak or missing tests with `testing`, wiring gaps with `implementation`; only abstract-artifact contradictions, stale cross-references, source-of-truth drift, and invalid validation claims lead with `consistency` (see `consistency.md`).

## Recording wrong-owner discards

When tiered ownership merges duplicate root causes, discard non-lead returns with reason `wrong-owner`, not `duplicate`. Record `lead_worker` and `lead_lens`.
