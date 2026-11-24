## Phase 0: Run Setup (Run Once at Start)

**Agent-type affinity (entry check; blocking hold per the contract):** before placement setup and any plan-scoped work, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, the Agent-type affinity contract section, the rule's one home; this entry references it and never restates it) between the plan's `Required agent type` metadata and the invoking agent's active identity, both normalized through the runtime inventory: a mismatch is reported naming both identities before setup and the plan is never dispatched to another runtime, an unrecognized declared target or an absent or unknown active identity holds only this run open with the identity reported, and a plan without the line stays runtime-neutral.

Before implementation, resolve and complete placement setup per the **Worktree-first standard** section above; that section owns the lifecycle, so this phase adds only the execution-run specifics below. The worktree's own branch is the Phase 0 dedicated branch.

**Branch naming convention** (worktree placement only; compute before Step 0.1):

1. Extract Jira task ID from plan name if present (pattern: `[A-Z]+-\d+`, e.g. `PROJ-1234`)
2. If found: branch name = `<JIRA-TASKID>-<short-description>`
3. If not found: branch name = `YYYY-MM-DD-<short-description>`

`<short-description>` is derived from the plan title, kebab-case, max ~40 chars. Also derive `<PLAN_SLUG>` by the canonical session-slug rule (Step 0.4).

### Step 0.1: Worktree-first run setup

Resolve the base branch, then claim the task branch and create or adopt the ad-hoc worktree on its own branch named per the convention above, off the base branch resolved by the canonical section's **Base-branch resolution rule** (lifecycle step 1), and transfer the run's gitignored inputs in per the canonical section's **Transfer-in implementation**. Report the worktree path and branch name.

Verify before proceeding that the worktree is on its named branch and not a detached HEAD. A detached worktree or missing named branch is a creation failure.

Already-provisioned recognition arm: if the session already runs inside its dispatch-provisioned ad-hoc worktree, adopt it instead of creating a second per the canonical section's provisioned-worktree adoption rule (lifecycle step 1), and treat the worktree setup step as complete once the adoption check and the session bootstrap pass, running the remaining run-setup steps inside it. When the session is not already inside a worktree, consult the session manifest's identity block before creating one, and a `run_worktree` naming an existing worktree of this run re-enters through the canonical provisioned-worktree adoption rule instead of a second creation (this consult stays dormant until the closeout group plan's Task 5 lands and records the identity block). Resume selection binds to the requested plan's own execution identity per the runtime-contract.md identity home (Run-level ownership and repository placement);

**Hard gate:** Do not proceed to Phase 1 until the resolved placement is recorded and its setup checks pass. Create or adopt the run worktree on its own branch and transfer inputs in. A worktree creation failure stands the run down per the canonical section's fail-closed stand-downs.

Retired step numbers: 0.2 and 0.3 are vacated (the 0.2 surface was removed by earlier consolidation work and Step 0.3 was deleted by the 2026-09-28 worktree-first standard consolidation, Task 2); the surviving Phase 0 steps keep their historical numbers, so the gap is intentional, not a missing step.

**Suite policy resolution (run setup, both modes):** the target repository's suite policy (`test_suite_policy`) is resolved once at Phase 0 run setup, in ordinary and stack-task mode alike, before any task work begins: explicit key wins over guidance. The explicit key is read from the target's `.ai-playbook/facts.md`; when the key is absent, the policy falls back to the target repository's declared test-guidance documents, and a guidance value binds only when a declared test-guidance document attributes it to the target repository, so value mentions in neutral or other-repository-attributed sentences never resolve, and a shared guidance file carrying both tokens resolves as no declaration when neither mention attributes a value. An unrecognized key value, a resolution outcome of no declaration (no guidance mention attributes the value), missing guidance, and guidance naming conflicting values share one treatment, unresolvable and surfaced to the operator: an unresolvable policy stands the run down before any task work. Record the resolution in the session manifest before task work begins; a guidance-resolved record quotes the attributing sentence and surfaces the resolved value.

### Step 0.4: Session bootstrap (before any plan-scoped code edit)

Derive `<PLAN_SLUG>` by the canonical session-slug rule (the rule every producer and consumer of the session directory shares): a date-prefixed plan file `YYYY-MM-DD-<name>.md` derives `<name>` (strip the leading date and the `.md` extension); a dated plan directory `YYYY-MM-DD-<slug>/` derives `<slug>` from the directory name after stripping the leading date, and every operand naming the plan points at its `PLAN.md` charter; a plan file without a date prefix derives the filename without the extension.

Create the session directory and manifest when execute-plan is chosen (if not already created at the gate / explicit-trigger step):

```bash
PLAN_SLUG="<PLAN_SLUG per the canonical session-slug rule above>"
mkdir -p "{tmp_dir}/execute-plan/${PLAN_SLUG}"
```

Create `{tmp_dir}/execute-plan/<PLAN_SLUG>/manifest.md` if missing:

```markdown
# Execute-plan session: <PLAN_SLUG>

workflow_state: active
updated: <ISO8601 timestamp>
run_session_id: <the immutable origin identity this run started under>
session_id: <the current owner session's id>
plan_path: <the exact repository-relative plan path>
session_start_commit: <sha>
canonical_root: <the primary checkout's path>
run_worktree: <the run worktree's path>
run_branch: <the run branch>
run_base: <base branch ref and commit captured at creation>

| Step | Log path | Status |
|------|----------|--------|
| Phase 0 worktree | (none) | pending |
```

The identity block records the canonical run checkout, filled when Phase 0 completes; a resume or correction session reads this block and returns to the recorded worktree and branch instead of creating parallel ones. Phase 0 initializes the canonical identity fields (`run_session_id` as the immutable origin identity, the mutable current `session_id`, the exact repository-relative `plan_path:`, and `run_worktree:`) before any log or runtime state exists, and the run's task-boundary rows, logs, runtime state, and pre-archive receipt bind to the stable tuple (`run_session_id`, exact plan path, registered worktree) so ownership changes never re-bind the evidence; a verified legacy manifest migrates through the recovery procedure's bounded legacy binding only after all its checks pass, branch fields retained.

`session_start_commit` is the HEAD sha captured when Phase 0 completes; the Step 0.5 resume exemption uses it as its `git log` lower bound. The orchestrator refreshes the `updated:` timestamp on EVERY manifest update (including the Step 1.4 and Step 3.4 boundary-verification gate updates and the Step 3.5 counter refresh); it is the freshness witness a resumed session and the final closeout read before acting on the run's state. On resume of an existing run, the orchestrator's first action is a manifest update refreshing `updated:` (and confirming `workflow_state: active`) before relaunching any sub-agent; this re-establishes the fresh witness up front instead of via per-task review rounds.

Update the manifest when Phase 0 completes. See [agent-logs.md](agent-logs.md) for log paths.

**Run briefing file (orchestrator-maintained, Phase 0):** create `{tmp_dir}/execute-plan/<PLAN_SLUG>/briefing.md` at session bootstrap and maintain it for the run's lifetime: the parent is its only writer, workers read it and never edit it. It carries the run-level context every worker otherwise re-derives from the plan alone: the current plan digest, the decisions and folds taken so far (one line each, naming the boundary that took them), the run conventions (commit-message style, test commands, documentation rules the run adopted), and the current base tip plus the run worktree and branch. Refresh it at named boundaries: bootstrap, after each light boundary, after each review round's findings fold, and after any plan digest change; a resumed run whose session directory predates it recreates it from the run's durable artifacts at the resume's first manifest refresh. Keep it short enough to read whole; it is authoritative run context beside the plan, never a substitute for the plan text, the task bodies, or the per-task logs (the preceding-step-only log handoff in agent-logs.md is unchanged), and it lives in the gitignored session directory so it never enters a commit. A worker whose prompt cites an absent briefing path proceeds from the plan alone, says so in the return, and never blocks on the briefing: it is advisory context, not a required read. Every implement, review, and fix worker prompt cites it (see [subagent-prompts.md](subagent-prompts.md), the shared worker contract).

**Task state:** The session `manifest.md` and append-only per-task logs record task selection, worker launch/result, validation, and checkpoints. The plan remains the source of task order and checkboxes. The task branch is the claim (see **Task branch claim** below).

**Transfer-in (before the Step 0.5 gate):** the run worktree's gitignored directories start empty, so transfer the run's gitignored inputs in per the canonical section's **Transfer-in implementation** (Worktree-first standard, lifecycle step 2) before the Step 0.5 gate, and re-run the gate after the transfer; when the gate instead fails with the readiness validator's missing-plan error, apply that implementation's unlanded-plan remedy.

**Execution landing duty:** the execution closeout's landing flips the executed plan's plan-header `Executed:` field to `yes (<recorded tip>)`, where `<recorded tip>` is the executed branch's pre-squash tip sha recorded explicitly (never the landing commit digest), and deletes each origin backlog item file in the same landing (no `Status:` flip). Both ride the run branch as rider commits before the landing critical section, while the plan still sits at its living plans-root path, before the archive move.

**Task branch claim:** before any plan work, claim task N with `git branch exec/<plan-slug>-t<N> main`; git refuses when the branch exists, so two runs cannot both create it. After creating it, re-read the plan checkbox on `main` and delete the branch if the task is already done. A task is done when its plan checkbox is ticked on `main`; a branch for a done task is not a claim. The landing run deletes its own task branch after the merge. A stale claim is a branch with no activity for 7 days; maintenance reports it and never takes it over.

**Hard gate:** The parent agent must **not** edit production or test files listed in the plan's `Files:` sections until Step 0.4 completes **and** execute-plan is chosen (invocation signal or plan-path gate option 1).

### Step 0.4b: Stale plan-path checkpoint (doc-hierarchy migration)

Before Step 1.1, when the repo carries a [migration-complete signal](../doc-hierarchy/SKILL.md#migration-complete-signal) **and** the plan was authored before that migration (check the plan's authoring commit against the migration commit, or simply grep the plan body), verify the plan's **literal embedded paths** still resolve against the current tree.

Why: a doc-hierarchy migration moves whole subtrees (`docs/<x>/` -> `docs/maintenance/<x>/`, `docs/plans/` -> `docs/history/plans/`, `docs/reviews/` -> `.ai-playbook/reviews/`, etc.). A plan written before the migration keeps the old prefixes in its task `Files:` lists, prose code-path literals (e.g. `_REPOSITORY_ROOT / "docs" / "tax" / ...`), and its `## Validation Commands` grep targets. Executing it untranslated has two silent failure modes: sub-agents write to non-existent old locations, and the plan's own validation commands grep against nothing (false-pass).

Check:

1. `grep -nE 'docs/(tax|domain|plans|personal|reviews)/' <plan>` (adapt the prefix alternation to the migration's actual moved subtrees).
2. For each stale hit: apply **Plan-file edits (skill-gate)** immediately before that plan-file write, then translate the hit (including segmented code-path literals such as `"docs" / "tax"` -> `"docs" / "maintenance" / "tax"`). Do not batch multiple plan-file writes under one prior refresh.
3. Re-run the grep until clean, then run the plan's `## Validation Commands` once to confirm targets resolve.

This is a pre-Phase-1 plan-maintenance pass (its own commit, not one of the plan's tasks) so per-task commits stay clean. Skip checks 1 through 3 on repos without the migration-complete signal, or when the grep returns clean (plan post-dates the migration); check 4 runs whenever its trigger holds. See `development_lessons.md` in the affected repo for the concrete incident this checkpoint codifies.

### Step 0.5: Plan readiness gate (hard gate, before any task implementation)

Run `python3 scripts/plan_readiness.py --pre-round <plan-path>` against the active plan before implementation. Confirm the plan path and required task structure, and record the command and result in the session manifest. A malformed plan stops before implementation; repair it through the plans skill's marker-protected edit path. The full check `python3 scripts/plan_readiness.py <plan-path>` also needs the latest plan review round to say `ready=yes`. On `needs-operator:`, stop and report the `needs-operator:` text as printed (a question file path or a reason); never start a review round to clear it.

On resume, read the session manifest, task logs, current plan digest, and review artifacts from disk. Continue from the first incomplete task only when those records agree. If a worker may still be active, follow the Live-session discovery ladder before editing or relaunching.

### Step 0.6: Predecessor verification (hard gate, before Phase 1)

When the plan carries a `Predecessors:` block, build the declaration JSON from it and run:

```bash
python3 scripts/execute_plan_runtime.py --operation precondition --predecessors-file <json>
```

The predecessor check verifies the declared references against the repository working tree and does not depend on worker state. An `artifact` outcome declares its document contract through `contains`: one required clause string, or a list where every clause must appear in the file, together with the optional `must_not_contain` clauses (string or list) that must not appear. Declare the narrowest predicate: prefer several specific required clauses over one broad keyword, since a broad keyword verifies on unrelated hits while a contradictory legacy clause can sit in the same file. On `blocked: precondition-unverified`, stop before any implement launch, report the CLI diagnostic (the reference and the outcomes tried; a blocked artifact result names the missing or contradictory clause), and record the returned result in `manifest.md`. A plan without the `Predecessors:` block skips this step.

Ordering: the orchestrator resolves `validator` outcomes FIRST: run the declared validator and record its exit evidence in `manifest.md`. Predecessors already verified by that recorded validator evidence are EXCLUDED from the predecessors JSON document handed to the CLI; the CLI call then covers the remaining predecessors only, so a predecessor carrying only validator outcomes never reaches the driver. `validator` outcomes are always orchestrator-run, never driver-run; a declared commit identity is never as the sole proof of a prerequisite. When a plan text carries only a bare commit identity for a prerequisite, treat it as a `history-ref` value plus at least one `ancestry` or `artifact` outcome, and stop with a diagnostic when none verifies.

### Degraded-generation disk-truth protocol (standing session discipline)

The execution loop runs under the plans skill's degraded-generation disk-truth protocol, bound to its own boundaries. Task completions, budget pause or resume, and the landing sequence are phase boundaries: at each one the run manifest and the per-task state records are the disk record, and the orchestrator re-reads them after any interruption instead of trusting its own context. Every digest, path, flag, or identifier entering a landing or manifest command is re-derived from disk first (sha256 through the branch ref, directory listing, validator output), never carried from conversation context. Task workers and review rounds already run as fresh-context sub-agents writing files; keep it that way for any new generation-heavy step. On a detected garble or cross-check mismatch, stop before the next commit, landing, or lock operation and record the stop so a fresh session can resume from the disk records.

## Configuration (from facts document)

| Key | Purpose | Fallback |
|-----|---------|----------|
| `worktree_policy` | Project worktree placement; semantics owned by the Worktree-first standard's policy paragraph | worktrees |
| `worktree_root` | Location rule for newly created worktrees when the policy declares `worktrees` | sibling of the primary checkout, unique per run |
| `shared_docs_dir` | Coding/stack guidelines for implement sub-agent | Resolve from `~/.ai-playbook/facts.md`; see `agent-runtime-layout.md` there |
| `tmp_dir` | Project tmp root for execute-plan logs (read from `.ai-playbook/facts.md` TOML at Phase 0) | `docs/tmp/` |
| `metrics_dir` | Durable gitignored analysis home for the execute-plan telemetry archive (read from `.ai-playbook/facts.md` TOML at Phase 0); preserved add-only by the docs-branch skill | `.ai-playbook/metrics/` |
| `budget_pause_minutes_before_reset` | Pause when the binding quota window ends within N minutes | `20` |
| `budget_pause_max_used_percent` | Pause when the binding quota window used percent is at or above N | `90` |
| `budget_probe_runtime` | Force a specific probe runtime id (accepted values per `scripts/quota_window_probe.py --help`) instead of auto-detect; the fallback value `auto` means omit `--runtime` entirely so the probe auto-detects (passing the literal string `auto` is rejected by the CLI) | `auto` |
| `budget_pause_min_protocol_minutes` | Pause when the binding quota window's remaining minutes fall below this protocol-completion margin (the time the boundary's remaining work plus the pause protocol needs) | `10` |
| `base_branch` | Base branch for worktree creation (Worktree-first standard lifecycle step 1; landings resolve per the Base-branch resolution rule) | Required confirmed fact; a missing key routes through the bootstrap profile interview per the Base-branch resolution rule |
| `test_suite_policy` | Suite policy resolved at Phase 0 and stack-task boundaries; accepted values `full-before-final` and `focused-never-full` | Guidance fallback in the target's declared test-guidance documents, binding only when a declared document attributes the value to the target repository; unresolvable surfacing to the operator |

### Budget gate (quota-window pause and resume)

At Step 1.5 and Step 3.5, before a Phase 3 review-panel launch, and at any additional review-wave boundary defined by the current review procedure, consult the configured quota probe. Do not probe mid-task or mid-worker. Record fresh probe output in the session manifest and use its structured pause decision, not the process exit code.

When the probe says continue, proceed. When the report is unknown, record the uncertainty and proceed only if no policy explicitly requires a pause. When it says wait-for-reset, wait the reported interval and probe again. When it says pause, record the quota window and resume condition in `manifest.md`, do not launch the next worker, and resume the same run after that window. Use a supported one-shot automation only when its capability is available; it must re-enter this plan and re-check the current plan, session manifest, worktree, and task state before continuing.

Resolve `budget_pause_minutes_before_reset`, `budget_pause_max_used_percent`, `budget_probe_runtime`, and `budget_pause_min_protocol_minutes` from the opening TOML block of `.ai-playbook/facts.md`. Resolve the probe from the repository's configured runtime or deployed shared tooling. Preserve its output in the run log. A budget pause leaves the plan unarchived and the task branch standing until resume.

### Context budget checkpoints

A context-size mechanism, distinct from the quota-window pause in the Budget gate above: the ladder below compacts this session's own working context and never pauses the run for a quota window. Run a context budget checkpoint only at safe boundaries: after each worker return, at each phase transition, and after each review round. The safe-boundary rule holds at every one of them: a checkpoint is never mid-task, because task and worker state must be recorded at each task boundary before compaction.

**Task-boundary checkpoint duty.** Independent of the measurement ladder, the run structures each green task boundary as durable checkpoint state: when Step 1.4's verification gate has passed (task commit landed, manifest updated) and at least one task remains unchecked, the boundary stands as a green commit plus the manifest update, so any host-managed or adapter-directed compaction can only land on resumable state; use the active runtime adapter for measurement-driven context actions; the duty never runs mid-task, inside a review round, or while a merge lock or landing critical section is held; the manifest (workflow_state, task checkboxes, execution record) is the resume source of truth, never the transcript summary. Each green task boundary also runs the per-boundary continuity probe (owned by the Worktree-first standard's continuity-probe paragraph above) before the boundary stands as resumable state. **Wall-time overrun line:** when the plan declares an execution budget and this boundary is the first at which elapsed wall time (from the run's already-recorded start timestamps) exceeds the declared total, the boundary's manifest update carries one advisory elapsed-versus-declared-budget line and nothing further at later boundaries; the line adds no stop, ask, watcher, or new field, and quota-window limits stay owned by the Budget gate. **WIP checkpoint commits (D-10, the wip-auto-checkpoint plan):** at every task boundary and every pause signal (quota pause, budget pause, stand-down, carrier expiry, input stop, lane hold; input stop being the stop-for-operator class of the Only-stop-between-tasks list) the run commits its owned work-in-progress on the run branch under the checkpoint commit-marker convention (a `wip:` subject prefix on the worktree branch) before the pause or stand-down takes effect: mechanical safety commits, never requiring operator approval, never semantic (plan bytes are never changed by a code checkpoint, so the semantic plan-change classifier is never tripped by a checkpoint), and the final squash landing absorbs checkpoint commits unchanged. The checkpoint commits are their own branch record (the `wip:` marker is greppable) and the session manifest and task logs record each checkpoint; no new ledger lands. Before a pause stands, the round's staged review record pair goes to the primary reviews home, even mid-round (an r1 record naming the staged findings beats no record).

**Park-time record filing.** At every pause signal, including input stop and lane hold beside the enumeration above, when a parked or paused run files a durable repository record, the run commits the record files on the run branch under the checkpoint commit-marker convention before the pause takes effect; the record lands with the branch. The commit carries only the record files the manifest record names, written before the commit; a durable record is a repository filing the run's own tasks or dispositions call for (a backlog item, a residual note, a follow-up filing), and the commit never carries plan bytes or semantically classified paths, so the checkpoint convention's non-semantic invariant holds. A filing whose landing vehicle is a follow-up actor must name a repository-tracked durable vehicle created in the same step (a backlog item naming the landing owner and time), and the record names where and when the filing lands. The step authorizes no primary-checkout staging; the Filed-row reconciliation stays the disposition-semantics home and is unchanged.

**Threshold ladder.** At each checkpoint measure context size: runtime session/transcript stats where available; otherwise a char-count proxy over the transcript with a ~4 chars/token ratio, labeled an estimate (carried inline here because standalone execute-plan runs never load the maintenance overlay). Prefer the runtime's documented host-scoped locator where a runtime overlay defines one (for an agent runtime with an overlay defining one: the overlay's `Context measurement primitive` section); when no executable measurement surface exists (no locator, or the located store is missing, unreadable, or the session id not resolvable), the checkpoint appends the record with `action: no-primitive` and continues rather than skipping. The budget is `context_budget_tokens`, read from the opening TOML block of `.ai-playbook/facts.md`, falling back to 300000 when the key is absent. Apply the first matching rung:

- When the measurement is below 70% of budget, log and continue: append the telemetry record below and proceed to the next defined step.
- 70-85%: cheap shedding first: drop superseded round payloads, applied diff snapshots, and resolved quota chatter from the working set; re-measure at the next checkpoint.
- Above 85%: at the safe boundary, follow the active runtime adapter's documented operation and fallback. If it defines neither, write a handoff using the `agents/skills/handoff/SKILL.md` template and resume from the listed run artifacts. A failed operation and fallback (including a handoff that does not resume) is a capped rung: a capped rung degrades to the 70-85% shedding rung (cheap shedding and re-measure at the next checkpoint) instead of logging only, and record `action: capped` (corpus vocabulary alongside `shed`, `compact`, and `no-primitive`). `compactions_to_date` increments only when the compaction completes; a handoff counts when the run resumes from its survival list at a later defined step, not when the document is written. After three consecutive capped above-85% checkpoints, stop at the next safe boundary with a surfaced budget report. The survival list includes the current plan, session manifest, task logs, review-round state, and worktree identity.

**Telemetry.** Append one newline-delimited JSON record per checkpoint `{ts, skill, run_slug, phase, est_tokens_before, action, est_tokens_after, compactions_to_date}` to `docs/tmp/execute-plan/<plan-slug>/context-telemetry.log` (gitignored, per-run; substitute the resolved `{tmp_dir}` for the `docs/tmp/` prefix shown when facts.md overrides the default). Resume-time capture duty: an orchestrator session taking over an active run checks the run's `context-telemetry.log` and, when absent, starts it with a first-line provenance record (`record_type: "telemetry-provenance"` plus `run_slug`, `recorded_at`, and the gap statement) and appends from that session forward; the duty rides the session boundary at zero gate cost, because telemetry never blocks or delays a run. This substitution rule governs the per-run telemetry log paths this policy names: review-loop's per-run context telemetry log under docs/tmp/review-loop/<branch-slug>/; the Phase 4 archive destination `{metrics_dir}/<plan-slug>.log` (the facts key `metrics_dir`, fallback `.ai-playbook/metrics/`; a durable repository path, deliberately NOT tmp_dir-resolved) is carved out of the substitution rule. The maintenance blueprints' payload paths (the execute-plan and authoring payload telemetry logs under docs/tmp/execute-plan/<plan-slug>/ and docs/tmp/authoring/<plan-slug>/) keep their pinned literal-path rationale (automation payloads cannot resolve facts keys) until that payload text is revisited in its own origin.

**Phase 4 archive ordering (anchored, best-effort, never blocking).** As a Phase 4 step performed BEFORE the pre-archive stage, the parent copies the run's `context-telemetry.log` to `{metrics_dir}/<plan-slug>.log` (the facts key `metrics_dir`, fallback `.ai-playbook/metrics/`), creating the directory if it does not exist; the destination is a gitignored durable analysis home outside the tmp sweep-eligible root (the docs-branch skill resolves the same key and preserves the root add-only, like review directories). On a worktree placement the copy lands inside the run worktree, and the Worktree-first standard's transfer-out step (lifecycle step 5, which names the Phase 4 metrics archive copy) moves it to the primary checkout's resolved `{metrics_dir}` before cleanup, so the archived corpus survives worktree teardown beside the landing. When the source is provably absent (never created across all sessions of the run), the copy is an absence record instead: a single-line JSON object `{record_type: "telemetry-absence", run_slug, recorded_at, statement, surviving_evidence}` documenting the absence and pointing at the surviving evidence, never reconstructed checkpoint data. Telemetry is analysis data, not correctness evidence: a missing or incomplete log never refuses or delays the closeout. Phase 5's session-tmp cleanup removes the whole run directory; this copy is what keeps the completed run's telemetry. The child telemetry lanes have no Phase 4 archive step: review-loop's per-run context telemetry log under docs/tmp/review-loop/<branch-slug>/ and the authoring blueprint's payload telemetry log under docs/tmp/authoring/<plan-slug>/ keep their live paths as their analysis home, retained by the tmp directory's own lifecycle rather than copied per run.

### Plan-file edits (skill-gate)

Before any plan Markdown write, refresh the plans-class skill-gate marker per `~/.ai-playbook/agents/hooks/skill-gate/README.md` Marker WRITE RECIPE (invoke the README recipe VERBATIM; do not restate script paths or constants here; FAIL-LOUD if unwritable: stop and report; do not edit the plan). Run the recipe from the repository workspace root (same project cwd the gated write hook will see), not from an unrelated shell cwd. On a runtime whose adapter passes a session id (Claude, Cursor), the recipe's `--session-id "$SID"` flag is required per the README (with its `SID` derivation); a bare write keys a no-session marker the adapter never reads. Applies to Step 0.4b, Step 1.3, Recovery, and any other plan-content edit. Phase 4 `git mv` alone is exempt.

