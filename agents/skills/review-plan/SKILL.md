---
name: review-plan
description: >
  Review implementation plans for correctness, completeness, and risks. Orchestrates parallel
  sub-agents that analyze different quality dimensions of a plan document. Use when a plan is
  written or updated and needs validation before execution. Trigger phrases: "review the plan",
  "review plan", "check the plan", "validate the plan", "plan review".
---

# Plan Review

## Boundary

Use this skill for **reviewing implementation plan documents** under resolved `{plans_dir}/` (read path keys from `.ai-playbook/facts.md` per `using-skills` Step 0).

Do not use for:
- Reviewing actual code diffs (use `doing-code-review`)
- Creating or editing plans (use `plans`)
- General premortem stress-testing of ideas (use `premortem`)

## Plan-review boundary

This skill establishes implementation readiness, not implementation completeness. Block only when the plan leaves public behavior contradictory, an invariant without an owner or state path, duplicated security-sensitive ownership, an observable behavior without an acceptance witness, an unsafe fallback or unbounded resource path, a declared driving force that contradicts the plan's actual content, or an unpaid counted-class machinery addition under the Declaration findings paragraph. Review readiness is about behavior, invariants, ownership, state transitions, safety, observable acceptance, and external release conditions: a behavior-complete plan is ready without test identities, supporting path inventories, fixture details, or exact task commands, and a plan without an observable behavior or safety witness stays blocked. Missing guessed inventory (test identities, supporting files, fixture wiring, schema resources, task commands) is never a blocker on its own and adds no new blocking duty; the paired readiness boundary examples below pin both judgments and `scripts/test_plan_review_boundary_examples.py` executes them as the focused regression. Record fixture and report mechanics, generated-source details after schema behavior is fixed, CI-helper hardening, and rollout evidence as implementation or activation follow-ups unless they reveal one of those blockers. Use three stages: plan review, implementation/code review, and activation review. Stop plan iterations once the current plan satisfies these blocker criteria and hand off to implementation.

### Readiness boundary examples (paired)

The two fixtures below pin the boundary's two outcomes. They are the fixtures `scripts/test_plan_review_boundary_examples.py` executes, so the `BOUNDARY-READY-FIXTURE` and `BOUNDARY-BLOCKED-FIXTURE` marker lines and the `Judgment:` lines are load-bearing: a wording change here must keep the marker grammar, and the regression test parses these blocks from this file.

Ready (observable acceptance, no guessed test identities):

```markdown
BOUNDARY-READY-FIXTURE
### Task 2: Retry the digest notification once

Files:
- `scripts/notify.py`

Primary class anchors:
- `NotificationRetry` in `scripts/notify.py`, which owns delivery retry decisions.

- [ ] `NotificationRetry` redelivers once after a failed send: given a first send that fails and a second that succeeds, expects exactly one notification delivered to the recipient and the delivery recorded as retried; given a first and second send that both fail, expects no notification delivered and the delivery recorded as failed. [class: IMPLEMENTATION_REQUIRED]
- [ ] A retry never duplicates a delivered notification: given an already-delivered receipt, expects the retry pass to be a no-op. [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `notify: retry the digest notification once` [class: IMPLEMENTATION_REQUIRED]

Judgment: ready - every behavior carries an observable scenario-and-outcome witness and a named primary class with its source path; the plan names no test identities, supporting test paths, fixture wiring, schema resources, or exact task commands, and none are required for readiness.
```

Blocked (no observable behavior witness):

```markdown
BOUNDARY-BLOCKED-FIXTURE
### Task 3: Harden the ingest scheduler

Files:
- `scheduler/ingest.py`
- `tests/test_ingest.py`

Primary class anchors:
- `IngestScheduler` in `scheduler/ingest.py`

- [ ] Harden the ingest scheduler and update its tests. [class: IMPLEMENTATION_REQUIRED]
- [ ] Add coverage for the new scheduler paths. [class: REPOSITORY_TEST]

Judgment: blocked - the task names classes and files but states no observable behavior or safety witness (no scenario with an observable outcome), so review keeps the plan blocked; adding a test inventory would not unblock it.
```

Declaration findings: a missing driving-force line, a missing Gist TLDR, a force outside the taxonomy, a non-principle force without its one-line justification, a missing or misstating `Gate delta` line, or a force that contradicts the plan's actual content (declared `simplicity`, adds machinery) is a finding. Pricing: a missing driving-force line, a missing Gist TLDR, a force outside the taxonomy, a non-principle force without its one-line justification, and a missing or misstating `Gate delta` line are ordinary (non-blocking by default) findings; a force that contradicts the plan's content is blocking. A plan that adds machinery (gates, protocol depth, fencing, state fields) without naming the witness it serves (a recorded incident, a red test, or an explicit user decision) is an ordinary finding under the simplicity force's active-elimination rule; the same witness bar applies to machinery a plan extends or keeps when it could delete it instead. Gate delta counts the five machinery classes plus dispatch-pausing task or prose conditions, including external surveys; the completed-integrity-failure bar supersedes the witness list above for additions, while the witness list above continues to apply to machinery a plan extends or keeps when it could delete it instead: when the plan adds any of the five, including growing an existing item's refusal surface or checked-condition set (the grown surface is an addition, not a keep or extend), whether or not its `Gate delta` line declares the addition, and names neither a paying sibling arm (a refusal class, protocol layer, or schema state field deleted or simplified in the same plan and present in the tree before this plan's change set; the payment target must itself lack a witness; hard gates and fences never pay; each named target and each counted-class addition is classified by its runtime function and never by the plan's label: protection classes prevent a completed integrity failure, ceremony classes re-verify or record already-established state; a claimed simplification names the concrete refusal, check, or field removed), nor a cited completed-integrity-failure witness (citing the specific recorded failure and where it is recorded, so the reviewer can re-derive it; recorded state left wrong or evidence lost; a saved manual step or a stoppable block is never a witness, and a conclusory citation that names no re-derivable record is not payment), nor, for a fix-class origin's (fix-class per receiving-review's Backlog capture convention, declared or author-judged per the plans authoring rule) refusal-path addition (a refusal class, hard gate, or fence), a recorded no-exit justification that names the three class-default alternatives (add the sanctioned exit, remove the false positive, simplify the flow) and any further alternatives the origin body records, each with the concrete reason it is impossible, so the reviewer can re-derive the no-exit claim from the cited evidence (a conclusory justification, or an origin body recording none of the three defaults, is not payment), the machinery-without-witness finding fires on that basis regardless of any older-form witness and is blocking; the finding stays in this paragraph as the one home, and no second finding class is created.

Growth balance: operative skill or guidelines text that a change grew without a deletion is a distinct finding class beside, not a second home for, the machinery-without-witness class, priced ordinary by this sentence itself, per the repository guidelines' skill text anti-growth rules; this sentence is the class's one home and creates no new panel duty. The landed byte-budget gate (scripts/skill_text_budget.py, promoted to blocking on the ceiling class 2026-11-10) is the enforcing instrument for that duty: its advisory rows (every gate line whose class label is advisory or informational) are growth-watch signals a lens consumes as advisory, a lens never escalates an advisory-class row to blocking, and the ceiling class stays the gate's own blocking exit, so review never re-litigates the posture the gate's machinery-registry row records. When a plan's arm shaping contradicts its origin's `Class:` line, the authoring-recorded body judgment, or the substance the origin body records under a declared line, that contradiction takes a blocking finding through the carriers above: the force-contradicts-content finding where the declared force is contradicted, and the unpaid-addition escalation where the addition condition holds; a contradiction surfacing as neither is an ordinary declaration finding. A Gate delta line that declares a gate or fence addition and cites no ledger ratio (the guard liveness ledger's catch-to-incident ratio per the plans skill's Gate delta ledger citation bullet) is an ordinary declaration finding. Review-layer duties whose sole sanction is an ordinary finding sit outside the counted set; a review-layer duty whose violation blocks is a review-layer counted addition declared on the Gate delta line, and its own text records the explicit-user-decision witness that names its surface, as this clause does with the 2026-09-28 adjudication and the 2026-09-29 operator direction recorded in the symmetry origin's Source field.

## When to Run

- After creating or significantly updating a plan
- Before starting execution of a plan
- When asked to "review the plan" or "validate the plan"

## Step 1: Load Plan and Context

1. Read the plan file in full
2. Identify all source files referenced in the plan (from Review Scope, Task file lists)
3. Read key referenced source files to understand current code shape (function signatures,
   data structure definitions, pipeline order, return types)
4. **Existing-method modification audit**: for every existing method the plan modifies, compute
   pre-change line count and the new line count implied by the planned edits. Flag any
   post-modification method that would exceed repo complexity limits (cyclomatic, nesting depth,
   line length; see repo-specific overrides in Step 2 item 5). New methods get audited by the
   relevant agent; modifications to existing methods are easy to miss otherwise.
5. **Replacement / supersession map**: list any new class, enum, method, or table the plan
   introduces that overlaps in purpose with existing code (e.g. a new policy enum that supersedes
   a static-constants class). For each, check whether the plan also deletes the original or
   justifies retention. Unaddressed supersession is a finding for the simplification agent.
6. **Behavior and safety closure matrix**: for every task, verify the plan-owned decisions are present and owned: the task names its primary production class or classes with their source paths (the `Primary class anchors:` block per the plans template), states an observable behavior or safety witness (a scenario with an observable outcome) for every behavior it owns, names the invariants it must preserve and the state transitions it introduces or mutates, and carries any external release condition it owns as Ship-when prose with its closure condition. Readiness never requires test identities, supporting path inventories, fixture details, schema resources, or exact task commands: their absence is never a finding, and a behavior-complete plan is ready without them. Structural path checks stay: every task `Files:` path appears in the global Review Scope inventory without a category mismatch (the readiness validator's Review Scope rule is the mechanical counterpart). Report a missing or unowned anchor, a witnessless behavior or safety claim, an unowned invariant or state transition, or an unowned release condition as an implementation, testing, documentation, or consistency finding according to the missing element; a plan without an observable behavior or safety witness stays blocked. When a task lists both
   `operational-guides.md` and `local-development.md`, flag any plan step that pastes the same
   disposable Compose/JAR recipe into both; laptop how-to belongs only in local-development,
   ops keeps production/UAT checks plus a one-line pointer (`doc-hierarchy` company-decisions;
   ai-playbook backlog `2026-09-25-layer2-laptop-vs-ops-recipe-home.md`).
7. **Unresolved decision-point audit**: flag for the correctness-completeness worker: (a) plan tasks that implement one of multiple plausible designs where the plan records neither a decision-point receipt nor a `none remain` grill result; (b) a cleanup plan lacking a scope ledger or a grill result while material ownership, preservation, or history-strategy choices remain open; (c) a material candidate appearing in the branch diff or task scope with no keep/remove/defer disposition and no evidence or explicit-confirmation basis; a generic `user confirmed` or `behavior unchanged` phrase is not a basis. Each hit is a correctness-completeness finding.
8. **Declaration audit**: check the plan's header region for the `Driving force:` line per the plans skill template and the first line of `## Gist & Examples` (which the plans format places directly after Why and before Outcome); classify per the Declaration findings paragraph and flag for the correctness-completeness worker, and the required `## Outcome` section (after the always-rendered `## Terms` dictionary, the `## Why` reason-for-change section, and the `## Gist & Examples` section; one aim sentence plus two to four plain-globish result bullets, plus the `Gate delta:` line per the plans template, priced per the Declaration findings paragraph; findings on its absence or jargon density block like any other required element); the plan-readability duty lives in the documentation lens (`review-agents/documentation.md`): human-readable prose, required jargon only, and every plan- or project-specific term in the Why through Evaluation Criteria range defined in Terms, with Terms first and Why present, findings blocking like required elements.
9. **Tracker-source audit**: for a plan whose header, backlog origin, tasks, or story-key filename stem reference a tracker issue (a reference means an issue-key-shaped token or a tracker URL appearing in those surfaces; a filename, path, or prose token that merely contains a ticket-shaped word, and non-tracker key-shaped tokens such as ADR, lesson, or review ids, quoted example keys, digest literals, encoding labels, and timezone labels, is not a reference), verify the plan carries the Sources inspected record (an Assumptions bullet naming each authoritative source with its read state, or why an unavailable source could not be read). A missing record, or a record that names no source for a linked contract named by the request or issue that the tasks expose or implement, is an ordinary correctness-completeness finding. A plan with no tracker reference passes vacuously; the vacuous pass means only that no byte-level reference exists, and when the origin request is available to review and names an issue for the work being planned (per the Tracker-linked request definition), the request-keyed Phase 1 trigger applies instead of the byte-level one.

10. **Dependency-derived scope audit**: for a tracker-linked plan whose Sources inspected record, origin row, or task prose names a linked or dependent ticket beyond the requested item, verify every deliverable in the Tasks or Files lists that is traceable to a linked or dependent ticket carries a recorded Phase 1 reconciliation decision (a Scope extensions entry naming it with its grill outcome). A dependency-derived deliverable with no recorded decision is a blocking correctness-completeness finding: dependency ordering alone does not authorize inclusion. A recorded include decision admits the deliverable; split and defer decisions must leave it out of the current plan's tasks and files. A plan whose linked tickets contribute no deliverable passes vacuously with no finding. The witness for this duty is the operator's 2026-10-06 clarification that a dependency-owned deliverable was out of scope (the origin row's cited completed failure).

## Step 2: Launch Workers in Parallel

Read `review-agents/review-panel-selection.md` for the recommended five-worker plan panel. `contract-docs` loads consistency; `risk` conditionally loads concurrency and premortem. Record selection rationale and Domains in staging metadata.

Launch precondition: before any worker launches, run the mint procedure from the staging skill's **Usage capture (production write path)** paragraph and carry the printed identity into the round's record, because from the validator constant `USAGE_MINT_PAIR_MIN_DATE` a canonical record without the minted pair or the `usage-attribution: bare-capture-fallback` marker fails the staging validator, so a skipped mint is launch-blocking.

Launch all selected workers in parallel, each under a bounded wait (see `### Bounded attempts and retry classification` below); a worker whose bounded deadline passes is recorded as a timeout attempt, never left pending. Launch heavy workers in waves of at most three concurrent launches rather than one full-panel batch: witnessed 2026-09-28, five concurrent full-artifact workers tripped provider-side rate limits and killed two workers at launch. A worker whose launch or run fails with a provider rate-limit error is classified `concurrency-limit` and retried sequentially (one at a time, not in a fresh parallel batch) within its retry budget.

Each worker receives:
1. The full plan content
2. Relevant source file excerpts (signatures, data structure definitions, pipeline structure)
3. Its assigned lens catalogs from `review-panel-selection.md`
4. The project's CLAUDE.md content (for repository conventions)
5. **Repo-specific overrides take precedence**: if `CLAUDE.md`, `{guidelines_path}` (from `.ai-playbook/facts.md` TOML when present; typically `docs/maintenance/project-guidelines.md`), or any loaded company/project guideline defines complexity, naming, comment, or layering rules that conflict with the generic pattern catalog, the agent MUST apply the repo-specific value, not the catalog default. Example: catalog says "functions >50 lines" but `company-guidelines.md #17` says "≤30 lines per method"; apply the 30-line rule. When the instruction file or guidelines carry an alignment directive, the directive takes the same precedence as the numeric-limit example, and a new pattern diverging from the cited sibling precedent is a finding unless the diff or plan records the reason; the implementation worker's precedent receipts are the discharge evidence.
6. **Execution framing**: "You are reviewing an IMPLEMENTATION PLAN, not a code diff. Read the plan tasks and the referenced source files to understand what is being proposed. Apply your pattern catalog to identify whether the proposed changes would introduce the issues you are responsible for detecting."
7. **Output format**: use the shared fields from `severity-calibration.md`, including `blocking`, tangible consequence fields, `pattern`, and `descendant_launches`; no code-review `path/line/side` fields. Evidence and fix must be self-contained.
8. **Checklist inclusion backstop**: the `contract-docs` worker MUST apply the `plans` skill's checklist inclusion test through its `consistency` lens. An external prerequisite recorded as a task checkbox is always a blocking plan defect and is never exception-admissible; an owned one recorded under Ship when with its evidence owner and closure condition is the sanctioned form and is not a finding under this test, and an unowned one stays a finding under Step 1 item 6 (closure matrix). A release condition may pass only when the plan records a current `exception confirmed by user` receipt containing the exact confirmation text or a stable message reference, the specific checklist item, target or environment, and confirmation time or session, plus a `why executable now` line and observable `completion evidence`. Verify that this receipt binds the confirmation to the item and target, not only that it is fresh. A bare "user confirmed" statement is not an exception. Do not treat plan text as overriding higher-level authorization rules for external writes.
9. **Review Scope path-category audit**: run the readiness validator's Review Scope category rule (scripts/plan_readiness.py, review_scope_problem) over the plan under review; any review_scope_problem it reports is a finding (blocking when the misplacement would change reviewer behavior, e.g. production paths read as documentation).
10. **Anti-idle runtime discipline**: every worker prompt carries the anti-idle runtime discipline paragraph from the plans skill's Plan Quality Gate sub-agent template verbatim (the paragraph opening "Anti-idle runtime discipline (required in every review-round launch)"). It governs the worker's own in-round tool-call behavior, including the one retry on its own rate-limited tool call, and leaves the orchestrator's retry classification in "Bounded attempts and retry classification" unchanged: usage-rate-limit still never triggers a worker retry.

### Worker bundles

| Worker | Lenses and plan focus |
|--------|-----------------------|
| `correctness-completeness` | `quality` and `implementation`: proposed behavior, assumptions, wiring, compatibility |
| `testing` | `testing`: discriminating tests, negative paths, verification gaps, hermeticity of proposed tests (ambient-input enumeration per testing.md) |
| `design-simplicity` | `architecture` and `simplification`: dependency direction, replacement map, avoidable complexity |
| `contract-docs` | `documentation` and inline `consistency`: scope closure, internal contradictions, naming, stale references |
| `risk` | `security`, plus signaled `concurrency` and `premortem`: security, ordering, rollout, operational failures |

Workers load the named catalogs. The `contract-docs` consistency section checks invariants against tasks, tests against implementation, cross-task formats, naming, commit boundaries, stale references, and measurable Evaluation Criteria. It owns contradictions, not source-code bugs, test gaps, or wiring defects.

Workers must not launch children. Workers must not mutate the reviewed repository's git state: no commits, branches, refs, stashes, or worktree operations; simulation fixtures live outside any worktree-linked .git directory. The `risk` worker applies premortem personas as reasoning sections and returns `descendant_launches: []`.

### Bounded attempts and retry classification

Every worker launch is a bounded attempt with a recorded deadline and outcome; the orchestrator never waits indefinitely for a worker. Pinned constants (each may be re-pinned from measured completion data; the panel enforces a fixed attempt count and total wall-clock ceiling regardless of per-attempt size; basis: the 2026-09-14 staged-corpus census found no recorded timeouts and no elapsed times, so the values start conservative):
- `DEFAULT_ATTEMPT_TIMEOUT_MINUTES = 15` (per bounded wait; a worker still running at the deadline is recorded as an attempt with outcome `timeout` and failure class `provider-timeout`).
- `DEFAULT_RETRY_BUDGET_PER_WORKER = 2` (bounded retries per worker; each bounded wait consumes one unit; exhaustion is recorded with its reason).
- `DEFAULT_PANEL_WALL_CLOCK_MINUTES = 120` (fixed total budget for the panel's attempts; never extended silently by retries or replacements).

Retry classification: retryable within budget are `provider-timeout`, `provider-unavailable`, `orchestrator-wait-timeout`, `concurrency-limit`, `capacity-denied` (under the bounded capacity retry rule: a capacity-class failure consumes one retry-budget unit and retries under the same bounded wait; when the budget or the launch slots are exhausted the round records the capacity state and stops at the degraded or report-only boundary, never escalating to a full-panel relaunch), and `worker-crash` as a transient infrastructure failure. Never retried as worker retries: `malformed-output`, `parse-failure`, and `data-error` are classified and logged. `unknown`-class attempts are never auto-retried: the attempt is recorded and the round stops at the report-only boundary. `usage-rate-limit` never triggers a worker retry and routes to the existing usage-budget gate. `stale-release-suspected` is recorded and stops at the bounded retry or report-only boundary without claiming a worker release. Retries additionally obey the launch-slot precedence rule pinned in `review-panel-selection.md` (a retry may proceed only while more than one launch slot remains).

The runner pins the separation rule that usage state and worker admission are separate signals, and must not interpret a capacity denial as usage exhaustion, spends no usage reset on a denial, and never relaunches the whole panel for one lens. Lifecycle rule: record the task-state transition plus the capacity result when observable, and never terminate an unrelated user-owned task as a capacity workaround. Local-fallback rule: a local execution mode may contribute coverage only with the same lens, prompt scope, artifact lineage, sidecar evidence, and readiness rules, recorded via `execution_mode: local`; otherwise the result stays capacity-blocked or degraded.

Each worker's prompt carries the artifact, its assigned lens or lens group, the changed-risk signals, and the exact evidence fields it must return; workers do not re-derive the whole plan and do not perform broad cross-lens audits. Any broader audit is a separately scoped escalation or replacement, never a widening of an existing worker's prompt. Each brief is bounded to a one-pass slice a worker can finish inside the runtime's worker-inactivity window; silence past that window is the dead-leg procedure's trigger, never left running.

## Step 3: Synthesize Findings

After all workers complete, synthesize from their returns. The orchestrator deduplicates, orders, formats, and records statistics. When a reviewed plan promotes or files backlog items, check each newly filed item carries its Dedup probe line; a missing Dedup probe line is a Low finding, not a gate.

1. **Deduplicate**: merge the same root issue, preserve distinct fixes, and record contributing workers and lead lens.
2. **Calibrate, group, and order** with `severity-calibration.md`. Keep `blocking` independent.
3. **Cross-reference with plan**: For each finding, note whether the plan already
   addresses it (and mark as "Already mitigated" if so). Discarded mitigated items go in **Discarded findings** with reason `already-mitigated`.
4. **Incomplete agent output**: if a finding lacks `evidence` or a concrete `fix`, relaunch that agent focused on the gap; do not fill it inline. Failed relaunches: Panel Status `failed` or `timeout`, discards use `agent-failed` or `insufficient-evidence`.
5. **Quoted-literal verification**: before staging a finding whose evidence quotes a literal from the reviewed artifact (a command, a prose anchor sentence, a code span), check the reviewed artifact contains that literal (the check covers only spans the finding attributes to the reviewed artifact; literals quoted from source files stay under the Evidence-gated findings rule; a wrap-tolerant fixed-string check suffices: flatten newlines first per plans Validation rule 19, or match a distinctive single-line fragment); zero occurrences on the flattened text means the evidence is mis-transcribed or fabricated: discard the finding with reason `excerpt-mismatch`, or return it to the originating worker for re-anchoring, never stage it as-is. Witness: the 2026-09-30 panel round that staged, then discarded, a High finding whose quoted command string occurs nowhere in the artifact.
6. **Coverage production**: Populate the sidecar coverage object per review-staging (outcome, material_lens_set, completed, replacement, inherited_coverage, missing, attempts, retry_budget) in the same pass as the `.stats.json` sidecar; a timed-out or failed material worker without accepted replacement coverage forces verdict `no` with outcome `degraded`.
7. **Record statistics**: populate full `## Review Statistics` per `review-staging` (Panel with Solo/Echo, Counts, Deduplication groups, Discarded with Pattern, Severity calibration, Triage placeholder) before writing `## Findings`. Write the matching `.stats.json` sidecar in the same pass. A staged record's Panel rows, counts, and verdict describe only workers that actually returned; if staging is interrupted before a worker returns (for example on a provider usage wall), complete the record before triage begins by dispatching the worker for real and amending it with the dispatch evidence (completion time, pause note, corrected counts), or relabel the panel row to the honest incomplete state (the vocabulary's `failed` or `timed-out`); never leave an anticipatory `complete` row standing for a later turn to ratify.

**Sidecar schema (stable-core summary; the enforced contract is the validator, not this copy).** Every `.stats.json` is a version-1 record (`"schema_version": 1`). This summary exists so a producer can shape a record without loading `review-staging`; it deliberately carries only the stable core and may lag the enforced shape. As part of staging, before the round is reported complete, run the Step 4 mechanical gate (`validate_review_staging.py --hard` with `--source-plan`); on any schema error, read the validator source for the enforced shape; this summary is not the contract. At minimum a record carries:
- Top level (version-1 required field names): `schema_version`, `review_type`, `date`, `artifact_slug`, `round`, `panel_mode`, `selection_reason`, `source_kind`, `source_digest`, `escalation_reason`, the four freshness fields (`review_mode`, `risk_signals`, `prior_findings_filter`, `last_fix_commit`), `record_kind`, `counts`, `panel`, `deduplication_groups`, `discarded`, `severity_calibration`, `triage_outcomes`, `findings`, `overflow`, `soften_watchlist`, and the date-fenced `coverage` object. Optional top-level field names: `depth`, `domains`, `verdict`, `extensions`, `usage`. The enforced contract behind every name above is the validator `validate_review_staging.py`, never this copy: its schema descriptor owns the structural field shapes and the coverage per-key inventories it declares (the attempts rows, the retry_budget values; review-staging points to its generated scaffold), while the validator's gate code owns the date-fenced obligations (including the coverage object and the record-kind fence), the vocabularies the descriptor does not bind (the pattern-owner set, the discarded wrong-owner rows), the finding ordering rule and the per-worker non-blocking Low overflow budget, the staging Markdown obligations (the record-kind Metadata line, the coverage line, the exact last-fix-commit witness shape, and the attempt-ledger row parity), and the `extensions` cap-closure shape.
- Pattern IDs: canonical `<lens>#<kebab-slug>`; each Markdown finding carries the same canonical `- **Pattern**:` bullet as its sidecar entry.
- Each `panel[]` row carries `descendant_launches` (shape owned by the validator).
- Each `findings[]` row carries `id`, `severity`, `blocking`, `consequence`, `reachability`, `blast_radius`, `confidence`, `pattern`, `workers`, `triage` (shapes and enums owned by the validator).
- Discarded-row key names (`reason`, `lead_worker`, `lead_lens`, `lead_agent`) are pointers; their conditional shape rules are validator-owned.

Skipping the sidecar is not allowed for plan reviews: the mechanical gate below fails the round if the sidecar is missing or schema-non-compliant.

## Step 4: Output

Write only the pair emitted by `review_record_selection.py select --kind plan-review --source-plan <path>`. New names carry a path-derived `-p<8-hex-token>` before `-r<N>`; copy the emitted `plan_identity` into `extensions.plan_identity` in the sidecar. An identity-unresolvable legacy record (neither `extensions.plan_identity` nor a readable `URL or Artifact` line) no longer blocks readiness by itself: at or below the resolved round it is excluded from the identity match and named in a non-blocking advisory line, an unresolvable record outranking the resolved round still refuses with a named reason, and a series with zero identity-bearing records resolves lexically (highest rN, ties by filename) under the same advisory. The canonical artifact slug remains the plan's lowercased feature slug, and readiness selects the highest round for this exact source-plan path. Follow the staged hierarchy and **Review Statistics** section from `review-staging` (gold source).

**Round-close convergence object:** the round-close pass writes the convergence telemetry under the key `extensions.convergence` in the sidecar's optional `extensions` object, populated from the orchestrator-supplied fold history, with the five classification counters `{"new_root": 0, "fold_defect": 0, "test_witness_gap": 0, "wording": 0, "blocking_open": 0}` and the run-wide `self_heal_attempt` member. Beside these counters, the round-close pass also records the evaluated controlling-trigger outcome (or `none`, with the two compared open-blocking counts) in the same `extensions.convergence` object, per the Reconciliation gate's round-close evaluation step. A new artifact chain starts at r1 with `{"status":"unused","run_id":"<r1-review-run-id>"}`; later rounds preserve the stable run_id. Missing or malformed prior identity evidence makes the recovery round record `unknown` bound to its current minted `review-run-id`, an explicit exception that creates no new artifact chain; a consumed value adds `round` and `source_digest`, and both carry forward unchanged. The classification mirrors the plans skill's Plan Quality Gate loop rule so both skills name the same classes.

**Reviewer-side review-state ban:** a finding whose only subject is a plan's review-state prose being stale (a round chain omitting the round just staged, a verdict citation naming a superseded record, a residual narrative lagging the record) is invalid when the plan carries the round-independent review-record pointer; the staging record, not the plan bytes, owns review state. The `## Residual findings (cap closure)` section is exempt from this ban: stale-disposition findings about it stay valid; the staging record remains authoritative for verdicts and round chains.

**Mechanical gate (before reporting round complete):** run the review-staging validator on the staging path and confirm the `.stats.json` sidecar exists; do not report the round complete until both pass. This catches sidecar schema drift (string-vs-integer finding ids, missing consequence fields, missing `panel_mode`/`source_digest`/`descendant_launches`) **and stale-review-on-folded-plan** (sidecar `source_digest` no longer matches the plan on disk) that prose-only "follow `review-staging`" instructions cannot:

```bash
VALIDATOR="${REVIEW_STAGING_VALIDATOR:-$HOME/.ai-playbook/scripts/validate_review_staging.py}"
STAGING_PATH="<selector-emitted-markdown-path>"   # select with --kind plan-review --source-plan <path>
PLAN_PATH="<path-to-the-plan-file-under-review>.md"   # whose bytes source_digest must match
python3 "$VALIDATOR" --hard "$STAGING_PATH" --source-plan "$PLAN_PATH"
```

`--source-plan` recomputes the plan's SHA-256 and fails hard if it differs from the sidecar's `source_digest`; the one accepted stale shape is verified corrections, owned by the review-staging validator's corrections arm: when the sidecar declares `extensions.corrections` rows whose verified chain terminates at the current plan bytes, that arm owns the freshness verdict, never hand-composed prose, and the digest mismatch is not a failure. Pass the plan path on every round, especially after folds: a `ready=yes` recorded against a pre-fold digest fails the gate and cannot be reported as round-complete.

The validator owns counts parity: its counts-parity arms refuse a record whose declared counts surfaces (the sidecar `counts` quantities, the per-severity sums, the panel Findings column, the declared overflow count, and the record Counts lines) disagree with the record's itemized findings and overflow rows, naming the mismatched surface and both values; reconcile by fixing the record, never by editing the gate (witness: a 13-claimed/12-itemized staged-count slip that rode a round record into its certification round, the 2026-10-08 memory-index-consolidation r2 record).

**Post-fix certification mode:** a round whose sidecar carries a non-null `Last fix commit` can record a clean verdict only under `Review mode: fresh-adversarial`; a `targeted` post-fix round that returns zero unresolved blocking findings records its findings but never carries the certifying verdict. The certification is the following `fresh-adversarial` round (a focused panel satisfies it; the mode label is what the gate checks), so plan the post-fix composition in one pass instead of discovering the refusal here.

**Round-close seal (plan family):** the staging-close step of a plan review round records the certification seal entry for the round it certified in the local seal file `.ai-playbook/review-certs/<artifact-slug>.md`: a `## round <N>` block carrying the lowercase `key: value` lines `parse_seal` and `load_seal_entry` in `scripts/corrections_record.py` read (`artifact:`, `round_start_commit:`, `round_start_digest:`, `round_close_commit:`; other lowercase fields are tolerated), with the example below. Context (no validator or gate): verify each anchor sha resolves at mint time with `git cat-file -e` before writing the entry, per development_lessons.md #449 (a nonexistent anchor surfaces under the wrong leg's refusal). The seal feeds the readiness validator's plan-family correction context and the Step 4 gate's freshness arm beside which this duty sits. `round_start_commit` must resolve the exact plan blob whose bytes hash to the recorded `round_start_digest`; the producer side of that anchor (the pre-first-review checkpoint, and a fresh checkpoint and anchor after every later plan edit) is the canonical authoring sequence in `agents/skills/plans/SKILL.md` (authoring checkpoint duty, Phase 0 Step 0.2), this duty adding only the round-close requirement. Both `round_start_commit` and `round_close_commit` take full 40-hex ids: an abbreviated sha parses the entry as unresolvable (`HEX40_RE` in `scripts/corrections_record.py`), degrading the round to the exact-match digest rule with the `corrections grading degraded` warning (witnessed: development_lessons.md #32). A certification degraded to the exact-match digest rule for want of a resolvable seal entry (the staging validator's `corrections grading degraded` warning) is a round-close defect to fix before closeout, never a passing round. For a re-bind round over already-landed bytes, bind `round_close_commit` to the ancestor commit where the certified bytes landed (the covering landing commit), never the then-current tip; the staging validator refuses a tip-bound anchor as a hop predating its own seal. For a cap-closure round the seal entry anchors at the checkpoint carrying the certified bytes: its `round_start_commit` and `round_close_commit` resolve the plan blob whose bytes hash to the re-bound `source_digest` (with `round_start_digest` carrying that same re-bound digest, and the anchor checkpoint supplied by the authoring-checkpoint duty named above), so a seal drafted from the reviewed pre-fold state must be re-anchored to the post-fold bytes rather than bare-rewritten in place. For a code-family certification whose tip moves after the certified round, take the one re-pin and re-validation step the execute-plan Phase 4 text names after its archive commit step, never a separately derived procedure.

```
## round 1
artifact: docs/history/plans/2026-10-20-example-plan.md
round_start_commit: 1111111111111111111111111111111111111111
round_start_digest: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
round_close_commit: 2222222222222222222222222222222222222222
```

**Canonical verdict line (readiness-validator output contract):** the `## Summary` of every review round must contain a final canonical line exactly `Verdict: ready=yes` or `Verdict: ready=no` (machine-exact for the readiness validator; this is the post-adoption producer contract). The validator's consumer rule accepts any `## Summary` line carrying a word-bounded `ready=yes`/`ready=no` token (last occurrence wins) for pre-adoption artifacts, but new rounds produced by this skill always end their Summary with the canonical line so downstream gates never depend on legacy verdict shapes. The same verdict is recorded in the sidecar `verdict` field in the same pass; the readiness validator prefers the sidecar field and falls back to Summary parsing only for artifacts whose sidecar lacks it.

Cursor hooks also warn via `postToolUse` after staging writes and may inject a `stop` follow-up if the newest round file is still a stub.

```markdown
# Plan Review: <Plan Title>

## Metadata
- Type: Plan Review
- Date: YYYY-MM-DD
- URL or Artifact: `{plans_dir}/<filename>.md`
- Depth: light | full *(when applicable)*
- Domains: concurrency, SQL *(when known)*
- Round: r1
- Prior: `{reviews_dir}/<prior-rN>.md` *(omit on r1)*
- Review mode: fresh-adversarial | targeted | verification-only
- Changed-risk signals: <comma list or none>
- Prior findings supplied as filter: no
- Last fix commit: <sha or none>
- Witness ledger: <populated | N/A (no public mutators)>
- Release-gate ledger: <rows or none>
- Findings: <staged count>
- Status: STAGED

## Review Statistics

### Panel
| Worker | Lenses | Status | Raw | Solo | Echo | Relaunch | Parent worker |
|--------|--------|--------|-----|------|------|----------|--------------|
| correctness-completeness | quality, implementation | complete | 0 | 0 | 0 | no | none |
| contract-docs | documentation, consistency | complete | 1 | 1 | 0 | no | none |

### Counts
- Workers launched: 5
- Workers skipped: 0
- Raw findings (all workers): 3
- Staged findings: 2
- Discarded during synthesis: 1
- Solo staged (unique agent origin): 1
- Echo staged (multi-agent dedup): 1

### Deduplication groups
| Staged # | Workers | Theme |
|----------|---------|-------|
| 1 | correctness-completeness, risk | Missing guard on concurrent delete |

When none: `None (each staged finding had a single agent origin).`

### Discarded findings
| Worker | Worker severity | Pattern | Theme | Reason | Notes |
|--------|------------------|---------|-------|--------|-------|
| contract-docs | Low | documentation#glossary | Add glossary link | already-mitigated | Plan Review Scope lists glossary |

When none: `None.`

### Severity calibration
| Staged # | Worker | Worker severity | Staged severity | Delta |
|----------|--------|-----------------|-----------------|-------|

When none: `None (agent severities matched staged severities).`

### Triage outcomes
Pending triage. *(After Step 5 plan fold: update Fixed, Dropped, Deferred, and Pending from finding triage.)*

## Findings

### Critical

#### F1. <short title>
- **Severity**: Critical | High | Medium | Low
- **Blocking**: true | false
- **Consequence**: <tangible outcome>
- **Reachability**: expected | common | plausible-edge | theoretical
- **Blast radius**: global | multi-service | single-service | local
- **Confidence**: verified | strong-evidence | hypothesis
- **Worker severity**: Medium *(omit when equal to Severity)*
- **Pattern**: quality#concurrent-access
- **Workers**: correctness-completeness, risk
- **Triage**: pending
- **Anchor**: Task N, bullet M (plan section heading or nearby prose anchor)
- **Source**: [Prose] | [Premortem] | [Code]

#### Comment (posted as-is when approved)
<Self-contained, suggestion-tone explanation of the issue and the concrete change to the plan.>

#### Analysis (not posted)
<Originating worker and lens, source evidence, and severity rationale.>

---

### High

None.

### Medium

#### F2. <short title>
- **Severity**: Critical | High | Medium | Low
- **Blocking**: true | false
- **Consequence**: <tangible outcome>
- **Reachability**: expected | common | plausible-edge | theoretical
- **Blast radius**: global | multi-service | single-service | local
- **Confidence**: verified | strong-evidence | hypothesis
- **Pattern**: implementation#wiring-gap
- **Workers**: correctness-completeness
- **Triage**: pending
- **Anchor**: <plan section heading or nearby prose anchor>
- **Source**: [Prose] | [Premortem] | [Code]

#### Comment (posted as-is when approved)
<...>

#### Analysis (not posted)
<...>

---

### Low

None.

### Overflow manifest
| Worker | Pattern | Anchor | Severity | Confidence | Consequence |
|--------|---------|--------|----------|------------|-------------|
```

## Step 5: Amend Plan

After writing the review document:

1. Fold every accepted finding with `blocking: true` into the plan before the next round.
2. Fold non-blocking `Critical`, `High`, and material `Medium` findings when they expose a concrete implementation risk.
3. Treat non-blocking `Low` as optional; do not extend the cycle for document inconsistency without demonstrated behavior impact.
4. Add a reference line to the plan header: `Plan review record: the staging series {reviews_dir}/YYYY-MM-DD-plan-review-<artifact-slug>[-p<identity-token>]-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list; a series in which no round carries a source-plan identity resolves to its highest rN lexically)`
5. Add the observable acceptance witness or criterion each folded behavioral finding lands as; leave selecting its verifying commands and tests to execution discovery, never pin guessed commands into the plan, and when the fold adds, moves, or removes a count obligation on a file, its verification includes the joint re-simulation of that file's complete remaining count-gate set (the gates that survive the fold, plus any new one) over a temp copy carrying all prescribed insertions and removals (plans Validation Commands rule 36).
6. **Accounting-surface re-derivation**: after each fold batch, re-derive the plan's accounting set mechanically before the round is reported: every surface a task checkbox edits appears in the Review Scope editable-region list, the Gate delta count recomputes exactly from the checkboxes, no span any task mandates editing sits in the read-only list, and every Validation Command's pinned literal occurs exactly once, case-exact, in the task text that prescribes it, and every Evaluation Criteria criterion remains owned by at least one task checkbox; this is the accounting-surface companion of plans Validation rules 22 and 25 (which own the pin/text contract inside tasks), and the reconciliation fold batch runs the same re-derivation when its trigger was fold-propagation class (see review-reconciliation's output contract). Witness: the 2026-09-30 review loop for docs/history/plans/completed/2026-09-30-maintenance-loop-interruption-resume-and-cycle-harvest.md, whose r2 and r4 both staged accounting drift that a fold-batch-side re-derivation would have caught.
7. **Premise-verification pass**: beside the accounting-surface re-derivation, re-derive each folded finding's load-bearing premises from the on-disk source in the same bounded pass: the named signatures and inputs, the cited call-site shapes, and the cross-family claims the folded fix's wording leans on are each checked against source; a premise the fold cannot verify gets one more targeted read or is reworded to the verified subset before it enters the artifact; this binds every fold batch that runs Step 5, the reconciliation fold batch included (that batch already runs the sibling accounting re-derivation under review-reconciliation's Fold-propagation probe). Witness: the 2026-11-07 r3-to-r4 fold-defect blocking inflation.
8. Update finding triage and Review Statistics. Historical artifacts with older vocabularies remain valid legacy input.
9. Classify findings located in Completed history artifacts (vocabulary per `doc-hierarchy` "Document states") as immutable context pointing at the current Living SOT: the recommended fix is a pointer, successor, or a successor (`superseded_by`) ownership-registry row recorded from the Living SOT, never an edit to the historical artifact body.
10. Beside the fold rules, the certification-residual routing applies by reference per review-staging's certification-residual routing note: at certification, non-blocking findings are recorded in the terminal record's overflow section with durable backlog capture and never force a re-round or a plan fold; intermediate-round fold discipline is unchanged.

11. A fold's mechanical artifacts are verified per the review-loop skill's fold-output verification duty (the bar's home, beside the fix-and-fold batch step), and the duty's arms there are the only how; this rule names the bar only and never restates it, so neither skill voices a different fold verification bar; review-plan's own rule 12 below is the dispatch ordering that runs the named battery at the fold boundary and voices no verification bar of its own, with a staging-doc outcome line distinct from review-loop's fold-output verification record; the bar's home duty runs under review-loop's own loop scope, and on plan-family folds rule 12's battery runs beside that duty at the fold boundary, whose extract-and-run arms stay bound wherever a fold batch's delta touches a pinned command or witness sentence.

12. After each fold batch, once Step 5's re-derivation and premise duties (rules 6 and 7) and the fold-owning loop's plans Plan Quality Gate rule 14 fold-receipts audit complete, the fold-gate-dispatch ordering runs on the folded bytes before the batch's digest-binding record steps (cap-closure re-binds, seal anchors; the em-dash fixer's own correction-row pre/post digests are fix-pass artifacts written when the fixer runs, not digest-binding record steps), any re-probe launch, and the next round's worker launch: run the mechanical gate battery, each member named by reference to its own home and never restated here: plans Validation rule 29's mechanical-gate subset (the readiness structural pre-round invocation, the no-em-dash scan in the form matching the fold's commit state, and the public-hygiene scan), the plans Pre-review text-policy sweep's pins-suite member when the batch's delta touches a file the pins suite pins (the home sweep keeps its own refusal semantics at its own boundary), and plans Validation rule 22's post-fold pin/text audit. The em-dash member runs the added-lines form over the batch's opening anchor once the fold bytes are checkpoint-committed, and the touched form over the touched path set while they are uncommitted; the batch's opening anchor is the round-start anchor for the round's first batch and the previous batch's terminal checkpoint for each later batch, never a fix edit's own; the pins member's pass condition is no PIN FAIL line outside the pre-edit captured baseline set (subset including empty passes; a repaired or recorded-red posture passes with a note recording the executed-vs-unexecuted boundary: the firing checkpoints passed, the fail-gate that ended the run, and the pin families behind it), the baseline re-derived from disk at run time, and a PIN FAIL line over a file outside the batch's owned paths, or an expired recorded-red row, is recorded proceeded with the foreign attribution named and excluded from the prior-findings filter hand-off. A battery blocker is fixed inside the same fold boundary only on paths this fold owns: a bounded edit (an em-dash hit routes through the em-dash fixer and its CLI correction row, never a hand edit) then the whole battery re-runs over the whole post-fix bytes, at most two fix passes; a blocker whose only hits are on paths this fold does not own is never edited, and the outcome line records them as proceeded; the fix edit is a fold-class edit (the delta classifier, its own wip checkpoint whose subject carries the marker fix-edit:) that re-runs rules 6, 7, and the plans Plan Quality Gate rule 14 receipts audit scoped to its delta before the battery re-run, re-asserts the review-loop skill's fold-output verification duty beside the battery whenever its delta touches a region containing a pinned command or witness sentence (the duty's extract-and-run arms stay bound), and is never a new fold batch for this rule's trigger; the fix edit's delta joins its batch's fold delta for classification, and plans Plan Quality Gate rule 2's fix-edit carve-out and plans phase-0-placement.md's D-10 checkpoint-duty carve-out carry this exception. Each fold batch records one prevalidation outcome line as a prose line directly under the staging doc's Metadata section of the round whose findings the batch folded (a fully exempt fold batch with no folded round records no outcome line; its CLI-produced correction row is the record), written before the round's next worker launch, or before the round-close gate when no launch follows, one line per batch with a 1-based batch ordinal (a single-batch round records 1): fold-prevalidation: <ordinal> pass digest=<12-hex> scanned=<n>[; <note>], or fold-prevalidation: <ordinal> fixed <N> (<slug>[, ...]) digest=<12-hex> scanned=<n>[; <note>], or fold-prevalidation: <ordinal> proceeded (<slug>: <path>[, ...]): <flattened failure, at most 200 characters> digest=<12-hex> scanned=<n>[; <note>], or fold-prevalidation: <ordinal> degraded (<slug>): <reason> digest=<12-hex> scanned=<n>[; <note>]; digest is the validated bytes' 12-hex digest, scanned=<n> is the scanned selection's line count (the added-lines diff selection's line count once checkpoint-committed, the touched path set's total line count while uncommitted), and the optional note carries the pins pass-with-note evidence; member advisory output on a passing member (warning lines, caps-gap lines) is recorded in the batch's own notes beside the outcome line and never inflates the line's state. Warning-only: the ordering holds no dispatch edge; pass and fixed dispatch, proceeded dispatches with the failure named and hands it to the next launch supplied in its prior-findings filter (the filter entry beside the line names this line's ordinal and the failure's gate slug and path; no triage value changes), degraded dispatches named, and park stays owned by the gates' own refusal vocabulary at their pre-existing round-1 boundary; no gate or validator is edited mid-run. A budget pause anywhere inside the ordering leaves the completion to the resumed session, which finishes it before dispatch; the quota-probe boundaries are the governing Budget gate's own. Witnessed incidents: the 2026-11-09 fold-introduced mechanical-blocker rounds (origin row filed 2026-11-10).

Report to user:
> "Plan review r<N> complete: C critical, H high, M medium, L low.
> Review saved to `{reviews_dir}/<filename>-r<N>.md`.
> Ready for execution: Yes/No (requires zero unresolved blocking findings)."

## Scope and complexity policy

Select review effort from the plan and changed work's scope and complexity using the shared policy in `review-agents/review-panel-selection.md`. Consider affected components and contracts, interactions, behavioral and state-transition complexity, concurrency or safety boundaries, and reasoning effort. Plan size (task/file count) is one signal, not a class resolver or sufficient reason by itself to escalate. Use the shared default panel when the evidence does not justify an adjustment. Project ownership, type, and artifact visibility do not change review strictness.

Configured round intervals are trajectory-reflection checkpoints, not automatic stops. Reflect at every configured interval; coincident total-round and full-panel intervals need one reflection. Cap alone does not trigger reconciliation. A park under these stop conditions routes through the plans skill's Uncertain workflow stops duty before the park is recorded. When fewer than two comparable rounds exist, continue one review round to establish the trajectory baseline if blockers remain and no churn or recurrence trigger is active. After a comparable baseline exists, continue without asking for direction when no mechanical-churn or recurrence trigger is active and either the current round is a comparable round whose blocking count fell from the previous comparable round or there are zero open blockers; when the current round is not a comparable round, the trajectory comparison is skipped for that round, its round record carries the same excluded-window prose line the Reconciliation gate prescribes for an excluded window member, and the loop continues one round under the same guards as the baseline-establishment sentence. Any active churn or recurrence trigger means non-convergence: reconcile before another review, then invoke `self-heal` to assess convergence and make at most one concrete simplification or refactor attempt for the entire review run when the execution plan explicitly authorizes that attempt and the attempt state below is still `unused`; this one assessment runs before any pause, the attempt is reserved below before any concrete change, and the allowance never renews across later rounds or triggers. If no suitable option exists, the plan does not authorize it, or the attempt state is consumed or unknown, pause for operator direction before another change or review. An unattended or standing-authorized run does not pause for a user reply while the assessment names an option the execution plan explicitly authorizes: the run carries out that option and continues the loop under the unchanged review budgets, cap-closure mechanics, and exit criteria. The pause arms of this policy stay the only pause paths: no suitable option, an unauthorized attempt, a consumed or unknown attempt state, the same blockers after a fresh review, and a review-budget breach. If a fresh review of the changed alternative leaves the same blockers, pause before another review. Follow `receiving-review` for architectural moves and refactors that lack this explicit scoped authorization. Preserve configured cap-closure mechanics under their existing contract. The full-panel round budget derives from the plan's declared execution budget per the plans skill's Plan Quality Gate budget formula, delta rounds never consume it, and breach pauses the loop for operator direction per this same policy's pause duty; the reconciliation triggers keep precedence. The pause duty's operator-direction set covers the breach mechanics: extend the derived budget by a stated number of full-panel rounds, continue for one further full-panel round, or park and report; an unattended lane parks and reports. The plans skill's budget rule (the Plan Quality Gate's rule beside the round-cap rule) is the pinned mirror of this owner duty and carries the same mechanics; both spans are pinned, so a later mechanics change finds both.

For canonical records dated on or after `SELF_HEAL_STATE_MIN_DATE` (`2026-10-09`), require `extensions.convergence.self_heal_attempt`. A new artifact chain starts at r1 with `{"status":"unused","run_id":"<r1-review-run-id>"}` where run_id equals that first minted `review-run-id`. Before changing the branch, reserve the single attempt with `{"status":"consumed","run_id":"<stable-run-id>","round":"rN","source_digest":"<sha256>"}` and carry it forward unchanged. A fresh allowance starts only at a new artifact chain's r1; r2 and later cannot reset the marker. If the prior record is missing, malformed, or legacy, resume records `status:"unknown"` with the current round's `review-run-id`; this exception replaces unavailable identity without creating a new artifact chain. The validator rejects `unused` in that case; the run reads the latest value and, when it is consumed or unknown, pauses before another review reusing the existing evidence instead of assessing again.

## Iteration Discipline (plans skill gate)

When the user asks to run reviews until clean (e.g. "no medium problems", "until ready", "keep review loop until gates are met", "don't ask anymore"):

0. **No mid-loop re-prompt:** once the user directs continuous review, fold accepted blocking findings, write staging, and continue until the exit or reconciliation gate.
1. **Exit condition:** one fresh review of the current source digest with zero unresolved blocking findings and no unresolved reconciliation trigger, except through the cap-closure terminal shape or through verified corrections rows.
2. **Severity alignment:** all workers use the shared four-tier calibration and independent blocking field.
3. **Treat a clean review as data, not proof of catalog completeness.** Run the self-audit before stopping.
4. **Run a brief self-audit alongside the agent review.** Before declaring iteration complete, scan the change types introduced by the latest plan revision (new domain types, decomposed methods, replaced classes, modified existing methods, restructured tasks) and verify the catalog has an active pattern for each. If a change type has no corresponding pattern in your review-agent prompts (often under `~/.agents/skills/review-agents/*.md`, and sometimes vendored under `agents/skills/review-agents/`), the agents cannot detect defects of that class. **Also list every "inherited/validated/tested/unchanged" claim in the plan and confirm the panel re-probed each by measurement** (see Signal-to-Noise: Inherited/validated claims are claims, not proof). A clean round that did not re-probe the plan's "settled" mechanisms is not evidence those mechanisms are correct.
5. **Catalog gap discovered → update the skill before re-iterating.** If the self-audit identifies a missing pattern (e.g. "no agent owns 'type-boundary discipline'", "no agent enumerates switches", "no agent checks for superseded code"), add the pattern to the relevant agent file FIRST, then re-run the review. Patching the plan around a catalog gap leaves the gap for future plans. **Landing clause:** when this rule forces a runtime-catalog (skill file) edit during an execution, either land the vendored copy in the same run when the file is in the plan's scope, or file a vendored-sync backlog item naming the changed files, so the twin is a tracked handoff instead of orphan dirt.
6. **Stop when both conditions hold**: the latest fresh review has zero unresolved blocking findings and a self-audit finds no material catalog gap.
7. **Record self-audit gaps as catalog improvements**, not as one-off plan patches. When the self-audit found something the catalog missed, the fix is two-part: patch the plan AND update the agent file or `SKILL.md`. The catalog improvement is the persistent gain; the plan patch is local.
8. **Cap-closure procedure (at the configured round cap):** perform the trajectory reflection first. Cap alone does not require reconciliation or an operator ask. The operator-authorization requirement applies at the configured round cap and at full-panel budget breach alike, the closure mechanics byte-identical. An active churn or recurrence trigger means non-convergence and follows the Scope and complexity policy's sequence. Preserve any configured cap-closure terminal mechanics under their existing authorization contract. Retained mechanics (unchanged): close it through the cap-closure terminal shape instead of stranding the plan: fold accepted blocking findings and mark every folded staged finding resolved in the round's own record surfaces (the review Markdown `- **Triage**:` bullet and the matching sidecar `findings[].triage`, the same resolved-triage value on both per the finding-conservation triage-agreement arm, using the resolved vocabulary `fixed`, `dropped`, or `done`), record every staged finding of the cap round with its disposition (`folded` or `accepted`) in the plan section `## Residual findings (cap closure)`, re-bind the final round sidecar `source_digest` to the post-fold plan bytes (the re-bind rewrites only `source_digest`, which remains the only other sidecar edit after the triage marks, with `extensions.corrections` rows as the only other sanctioned post-round record edit outside that shape, beside the plans skill's round-close step record-side repair), and declare `extensions.cap_closure` carrying `pre_fold_digest` (lowercase hex64 recorded before folding, different from the re-bound `source_digest`). The declaration's `residuals` count must equal the number of section-body entries carrying the `accepted` disposition, and every body line containing a disposition word tallies, so section preamble prose must avoid the words `folded` and `accepted`; each entry must carry its pattern id beside its disposition; declare cap closure only when the operator authorizes it at a reflection checkpoint, an earlier unilateral declaration is a falsified certification.

Long review loops run under the plans skill's degraded-generation disk-truth protocol: each round launch and each fold batch updates the disk-truth record, digests and sidecar values entering round commands are re-derived from the files on disk (the sidecar `source_digest` is recomputed, not quoted), worker findings land in the staging docs, and a detected garble or cross-check mismatch stops the loop before the next panel launch.

## Reconciliation gate

Count one review-fix cycle only after a complete staged review has been triaged and every accepted blocking finding has been amended into the plan. Do not run an unbounded loop: at every configured cycle cap, reflect on the trajectory as defined above, but cap alone does not trigger reconciliation. Reconcile before another panel when the same root issue recurs, review evidence contradicts itself, or the measured churn trigger fires against `extensions.convergence`: fold-defect plus wording findings exceeding half of a comparable round's staged findings, total staged findings not decreasing across the two most recent comparable rounds, or a positive open-blocking count not decreasing across the two most recent comparable rounds. The recurrence arm's evidence over the two compared rounds is cross-round pattern recurrence read beside review-reconciliation's root-issue normalization, so a root that recurs under changed wording or ids is not missed and a shared pattern class tag alone never fires the arm. A comparable round is a review round whose staging sidecar coverage outcome is neither `degraded` nor `failed` and whose panel carries no row whose status is anything other than `complete`; the churn trigger's comparison window runs over comparable rounds only, so when fewer than two comparable rounds exist, the loop continues one round to establish the baseline instead of firing the trigger, and when the window excludes a round, the round that runs the comparison records one prose line in its own round record naming the excluded window member, written at the same close pass that evaluates the trigger, while the excluded round's already-closed record is never edited retroactively. Pass the chronological staging artifacts and sidecars, plan digest, triage history, cycle counter, and permitted mutation scope to reconciliation.

The trigger evaluation is a round-close step, not a later hand read: at every round close, while the round's staging sidecar is written, the orchestrator evaluates the churn and recurrence triggers against the two most recent comparable rounds and records the evaluated outcome in the round's `extensions.convergence` (the controlling trigger among the evaluated churn and recurrence arms, or `none` when no evaluated arm fired, with the two compared open-blocking counts; review evidence self-contradiction remains the gate's separate in-round reconcile condition and stays outside this recorded member set). Each round's open-blocking count is read from that round's own sidecar, from its written convergence blocker counts when present and otherwise from its staged findings rows carrying `blocking: true` without a resolved triage value, so a round whose convergence counters were never written still yields the count the trigger compares; the same two sidecars source the other arms (the findings rows' pattern fields, whose owner prefix names the lens per the sidecar pattern-id contract, for the fold-defect and wording ratio arm, the staged findings row count for the total-staged arm, and cross-round pattern recurrence for the recurrence trigger). The evaluation runs before the loop records the round's continue-or-pause decision; when a trigger fires at the close, the Scope and complexity policy's non-convergence sequence (reconcile, then the bounded self-heal assessment) starts at that close instead of a later hand-recognized pause.

The reconciliation result is recorded in the next staging artifact or linked note. If it changes the plan, review catalog, or review rules, `review-plan` remains the original orchestrator and must run a fresh review of the changed plan with its normal worker selection and source-digest gate. It resets the recurrence counter only after that fresh review completes. A material architectural, scope, or rollout decision remains a user decision.

## Signal-to-Noise Rules

Adapted from `doing-code-review`:

- **Report problems only.** No positive observations or praise.
- **No vague concerns.** Every finding must name specific components, data flows, or functions.
- **Skip findings the plan already addresses.** Read the full plan (including Design Invariants)
  before generating findings. This applies to *specific prior findings that were mitigated* -
  NOT to mechanisms the plan merely *asserts* are proven (see the next rule).
- **Inherited/validated claims are claims, not proof.** When a plan says a mechanism is
  "inherited," "validated by prior rounds," "already tested," "unchanged from a prior phase,"
  or "gate-core inherited," treat that phrasing as a flag to RE-VERIFY the mechanism, not as a
  reason to skip it. The areas a plan declares settled are precisely where latent defects hide
  unchallenged (a prior review declaring "X is tested" discourages the next panel from
  measuring X). Re-probe by exercising the mechanism against the real artifact it operates on,
  not by re-reading the plan's assertion.
- **Measure the real artifact, don't just re-assert the plan's claims about it.** When a plan
  operates on a real file, schema, config, or API (a parser over a corpus, a migration over a
  dataset, a loader over a config), run at least one structural measurement of that artifact
  that the code's correctness depends on - fence-marker parity, key uniqueness, encoding,
  delimiter/count parity, nullability - beyond re-asserting the counts the plan states. Reading
  the source is necessary; measuring the property the code relies on is the verification.
- **Agent empirical assertions are claims, not measurements.** A review agent may state a
  runtime fact (an exception type, a return shape, an encoding or serialization outcome) with
  measured-sounding confidence without having executed it. When a finding turns on such an
  assertion, re-run the one-line reproduction yourself before folding the finding: agents
  regularly invert language semantics, and a false assertion reads identical to a true one.
  Shape witnessed this session: two agents asserted `json.dumps({"k": b"x"}, default=str)`
  raises; an empirical check showed it succeeds (`default=str` degrades `bytes`), and the real
  residual vectors were circular-reference and `__str__`-raising.
- **No markdown formatting nitpicks** on the plan document itself (heading levels, list style). Redundant or verbose plan prose is owned by `documentation.md` phase 2.
- **Evidence-gated findings:** correctness claims must be backed by reading the actual source
  file. Do not assume; verify.
- Apply the shared finding budget. If a worker finds nothing credible,
  it reports "No findings."

## Integration Points

### With `review-staging` skill
Writes the selector-emitted pair from `review_record_selection.py select --kind plan-review --source-plan <path>`. New names carry a path-derived identity token and sidecars carry `extensions.plan_identity`. Follow `review-staging` for hierarchy and required `## Review Statistics`. Read `{reviews_dir}` from `.ai-playbook/facts.md` TOML (absent key or file ⇒ stop; never guess a location). Step 3 carries a stable-core summary of the sidecar schema (the enforced contract is the validator (its schema descriptor for the structural shapes; review-staging points to the generated scaffold)), and the Step 4 mechanical gate runs `validate_review_staging.py --hard` before the round is reported complete, subordinated to the validation-level partition per review-staging's record-validation-levels subsection: intermediate rounds whose staged record carries unresolved blocking findings and that cannot record the certifying verdict run the lint-level `--preflight` pass and resolve its findings; the certification round keeps the full `--hard --source-plan` gate before its verdict is recorded, and the round-close and the execution and finalization gates keep their full strength; a round in doubt or able to certify runs full. At plan-review round closes the same subsection's series-sweep duty also applies: the non-certification close loops the `--preflight` over the plan-review series' earlier members warning-only per review-staging's record-validation-levels subsection, and the certification close runs no sweep.

### With `plans` skill
The `plans` skill provides the Checklist inclusion rule and required exception shape to its consumer, `review-plan`. Plan review uses `consistency` as the mandatory review home for that rule. The external-prerequisite scope is Step 2 item 8's. A release condition may pass only with a current bound `exception confirmed by user` receipt plus `why executable now` and observable `completion evidence`.

plans SKILL.md declares the `Gate delta:` line in its Outcome template and consumes the origin `Class:` line at authoring; the Plan-review boundary's Declaration findings paragraph verifies the declaration, reads the origin's `Class:` line for the contradiction routing, and cites this Backlog capture convention for fix-class (provider: plans; the class convention's home: receiving-review's Backlog capture).

Plan review's Step 1 tracker-source audit (item 9) consumes the Sources inspected record plans renders at Step 1.4 and carries into Assumptions; plans SKILL.md owns the record's shape (provider: plans; consumer: review-plan).

Plan review's Step 1 dependency-derived scope audit (item 10) consumes the reconciliation decisions plans' Phase 1 dependency-derived deliverable reconciliation records in the confirmation block's Scope extensions entry (provider: plans; consumer: review-plan).

The plans skill's Plan Quality Gate rule 14 mirrors this rule's ordering on the authoring loop's fold batches (provider: review-plan; consumer: plans).

### With the plan readiness gate (`scripts/plan_readiness.py`)
The review artifacts and sidecars this skill writes feed the readiness validator (`scripts/plan_readiness.py`) that the `execute-plan` and `done` gates call. The validator derives the canonical artifact slug from the plan filename stem (the feature slug lowercased), selects the latest round under `{reviews_dir}` for the exact source-plan path, never mtime (the highest identity-bearing round; the identity-unresolvable and zero-identity-series resolution cases are the Step 4 legacy-record paragraph's and are not restated here), and passes only when that round's `.stats.json` sidecar exists, passes schema validation, carries `source_kind: "plan"` and a `source_digest` equal to the current plan bytes, and reports zero unresolved blocking findings (`is_review_ready`); the verdict is established from the sidecar `verdict` field first, with the Summary total rule over the review Markdown as the legacy fallback. A missing or malformed sidecar, a `ready=no` verdict, or an unresolved blocking finding therefore fails the downstream gates, not just this skill's own Step 4 mechanical gate, except under a conforming cap-closure declaration: a `ready=no` verdict paired with a conforming `extensions.cap_closure` declaration (the operator-authorized terminal shape over the plan section `## Residual findings (cap closure)`) passes the downstream gates. The sidecar digest covers the PLAN bytes only: a post-round plan edit fails the gates as a stale digest, except under the sanctioned cap-closure re-bind declared by a conforming `extensions.cap_closure` or when the delta is carried by a verified corrections record (the second accepted stale shape; the plans skill's graded fold rules own the row producer and the review-staging validator's corrections arm owns the verification, and this paragraph does not restate their mechanics), while a post-round edit of the review Markdown is still caught when it breaks the blocking consistency the validator recomputes over the current review text; once the sidecar carries a conforming `verdict` field, the Summary verdict token is no longer consulted, so Summary-only edits no longer flip readiness. The gate additionally requires the plan's decision-points trailer under the sidecar-date rule owned by scripts/plan_readiness.py (the DECISION_MARKER_MIN_DATE constant and the evaluate_readiness step-6 comment in scripts/plan_readiness.py together own the exact date and exemption semantics); treat a missing or unresolved trailer in such a plan as a blocking documentation finding. The gate additionally runs the Review Scope category rule owned by scripts/plan_readiness.py (review_scope_problem) under its own sidecar-date rule.
The Step 4 filenames are bound to that same discovery shape by construction, and the plans skill's Plan Quality Gate re-verifies every written round pair against it with the `--check-review-name` probe after each round.

### With `review-reconciliation` skill
The Step 5 fold discipline's accounting-surface re-derivation is the probe this skill's fold-propagation trigger names; the reconciliation fold batch re-runs it under the output contract's Fold-propagation probe (bidirectional attestation).
When the reconciliation gate fires, this skill owns the chronological recurrence analysis and closure ledger. `review-plan` owns the follow-up review and cannot accept reconciliation's own refactor as proof of closure.
