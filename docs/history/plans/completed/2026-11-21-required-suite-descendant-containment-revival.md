# Plan: Required-Suite Spawn-Time Descendant Registration Containment

Authoring claim: 2026-11-21-required-suite-descendant-containment-revival.md (session sess_0060f417-bc1c-4863-9295-b4655355f548)

Backlog origins (scope of record):
- docs/history/backlog/2026-11-21-required-suite-descendant-containment-revival.md

Driving force: code-quality
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-required-suite-descendant-containment-revival-pd1240d19-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 3.0h total, largest task 1.25h
Executed: yes (branch tip c38a440c9, the pre-squash tip carrying the rider and archive commits; landed as squash 4100a10b0)

## Terms

- runner: `scripts/run_required_test_suite.py`, the required-suite coordinator and worker script.
- registration file: the per-worker JSONL file recording spawned descendant pids and process groups; workers write under the run-scoped registration directory (its name unique per run, never a fixed path, so the consult can never read a prior run's files), which the coordinator creates at bootstrap and removes in its run-down finally; each worker's file is named from its own pid, giving the consult a deterministic mapping; the path is advertised to the worker through the child environment.
- registration helper: the runner module's public function suite code calls at spawn time to record one detached descendant.
- supported child-lifecycle boundary: the containment contract recorded in `docs/history/feature-notes/2026-11-14-descendant-containment-evidence.md` (the Task 2 evidence note); this plan extends it for registered spawns.
- write-to-wake invariants: the two coordination invariants from `docs/history/feature-notes/2026-11-14-runner-coordination-decomposition-assessment.md` (every cancellation-pair write wakes the scheduling gate; `_run_suite`'s finally releases the suite semaphore and the gate in its current order).
- coordination core: the four interlocking state families (cancellation pair, deadline chain, admission interlock, process registry) that stay coordinator-owned.
- scoped unfreeze: the exact runner regions this plan may edit (the descendant snapshot, attribution, and cleanup path, the worker environment wiring, and the registration directory's bootstrap create and run-down remove inside `_run_suite`, whose finally keeps releasing the suite semaphore and the gate in its current order); every other runner method stays frozen.
- admission fields: concrete incident, expected catch frequency, false-positive cost, sunset/review date (the machinery admission protocol's four fields, pre-registered in the origin row).
- grill: this repository's adversarial decision-review pass over a plan's open decision points; this plan records the result: none remain.
- machinery admission protocol: the four-field admission bar (concrete incident, expected catch frequency, false-positive cost, sunset/review date) a mechanism addition must satisfy before landing; pre-registered in the origin row.
- wrapper ID-set pin: (vacuous at execution: target deleted by e7abdec40; retired by plan correction) the 152-ID collection check over `scripts/test_done_run_wrapper.py` (the duration map's 145 rows plus the five post-CSV `log_expected` IDs plus the two post-correction rolling-log receipt tests landed 2026-11-21), preserved read-only by this plan.

## Why

The required-suite runner's two descendant-attribution paths both walk the live parent chain at snapshot time, so a grandchild whose intermediate parent exits before the snapshot reparents to the system initializer and leaks on every exit path, silently on success (runner exit 0, four witnessed transcripts). The one deterministic portable mechanism, spawn-time registration, was rejected in the covering plan only because it needed wrapper machinery inside frozen paths; the origin row routes that revival decision here with the admission fields pre-registered, and this plan decides it.

## Gist & Examples

TLDR: Suites gain a spawn-time registration contract so the runner contains detached descendants whose parent already exited, closing the witnessed silent-leak shape without wrapper machinery.

Before (today): a suite fixture spawns an intermediate that launches a grandchild in its own session and exits. At cleanup the runner's snapshot walks the live parent chain from the worker, finds no path to the grandchild, and terminates nothing. On the normal path the runner exits 0 with `status: "passed"` while the grandchild keeps running under the system initializer; on cancellation and worker-kill paths the run fails visibly but the grandchild still leaks (transcripts 1 to 4 in the evidence note).

After (this plan): the same fixture calls the runner's registration helper once at spawn, recording the grandchild's pid and process group in the worker's registration file. Cleanup extends its kill set from registrations only: the worker side reads its own file on normal completion, the coordinator side reads the run's registration files when the worker exited or was killed. The same trigger now ends with the registered group terminated and verified, on every path the transcripts exercise, and the run reports the same statuses as today.

Edge cases: an unregistered detached descendant stays invisible to cleanup exactly as today (the kill set never grows over unattributed processes); a registration naming a dead or reused group is skipped through the existing kill-verification path without error; suites running under plain pytest (no registration env) see the helper as a no-op. (Execution annotation, plan correction 2026-11-23: landed semantics - a dead group is skipped; a pgid reused by a live unrelated group is indistinguishable at pgid granularity and is terminated like the pre-existing snapshot kill set; the child environment advertises the registration directory, the worker resolves its pid-named file from it; the no-op arm holds where the environment was built by the runner.)

## Outcome

Spawn-time registration makes the runner's descendant containment deterministic for declared detached spawns across all exit paths.

- A registered detached grandchild is attributed and terminated on normal completion, cancellation, and worker SIGKILL, closing the witnessed silent exit-0 leak for declared spawns.
- The kill set stays bounded: only spawn-time registrations extend it; unregistered processes are untouched.
- The revival decision, its four admission fields, the scoped unfreeze pricing, and the updated supported boundary are recorded in a dated evidence note.
- The runner's coordination core, both write-to-wake invariants, the focused contract suite, and the 152-ID wrapper pin are preserved (the pin vacuous at execution: its target deleted by e7abdec40, 2026-11-22; retired by plan correction).

Gate delta: none - no gate, validator, fence, refusal class, protocol layer, schema field, or dispatch-pausing condition is added or removed; the runner's cleanup termination scope extends solely from spawn-time registrations inside the existing cleanup paths (behavioral containment in a dev tool, no new machinery surface; the suite-facing registration contract is a documented opt-in helper, not a checked obligation).

Follow-up disposition rule: candidates this plan may leave behind and their routes - the runner's standing unregistered-script entry in `scripts/machinery_registry.json` (report-only inventory finding, owned by the surface that introduces such registrations; no row filed) and the process-tree attribution module extraction (recorded revisit trigger in the decomposition assessment; not triggered by this plan, no row filed).

## Assumptions

- assume the Task 2 evidence note remains the authoritative boundary evidence; basis: re-derivation 2026-11-21 - the runner's sha256 (`611d677d93108baeb1fc8353abb3cf0358ab400615a2bad29f40bff45bfc6de6`) is byte-identical to the fixture-time digest and every cited anchor (`_worker_process_groups` line 828, `_cleanup_worker_descendants` line 911, `_descendant_groups` line 1290, worker-exited cleanup branch line 1467) resolves at its recorded line.
- assume the boundary decision lands the registration mechanism (the origin row's suggested direction (a)); basis: the four pre-registered admission fields (silent exit-0 incident witnessed four ways; rare but witnessed catch; false-positive cost bounded iff the kill set is registration-scoped; sunset/review 2027-02-21) satisfy the machinery admission protocol, the mechanism adds no gate, blocker, or wrapper, and the not-landing arm is priced and rejected in Task 3's record.
- assume unregistered spawns remain outside the supported boundary (extension, not closure); basis: the origin row's false-positive criterion rejects any heuristic matching unattributed ppid-1 processes, so the mechanism covers exactly what suite code declares at spawn.

Decision points requiring a grill: none remain.

## Standing constraints

- The two write-to-wake invariants hold after every change: every cancellation-pair write wakes the scheduling gate, and `_run_suite`'s finally releases the suite semaphore and the gate in its current order.
- Termination scope stays bounded to attributed descendant groups: the kill set extends only from spawn-time registrations, never from heuristics over unattributed processes.
- No persistent spawn-interception wrapper: registration is opt-in through the public helper; nothing monkeypatches subprocess machinery or wraps shard execution.
- The coordination core stays coordinator-owned; no component extraction.
- The focused runner contract suite passes after every task that touches runner or test code, except Task 1's deliberate RED state, where only the three registration canaries fail; the wrapper ID-set pin (152 IDs) is preserved read-only (vacuous at execution: target deleted by e7abdec40; retired by plan correction).
- Runner regions outside the scoped unfreeze stay frozen; reject any review finding that touches them.

## Evaluation Criteria

**Quality dimensions:**
- correctness: given/expects witnesses cover the four witnessed shapes (normal completion, direct worker-side probe shape, cancellation, worker SIGKILL) for registered spawns, plus the bounded-kill-set negative (unregistered spawn untouched) and the dead-or-reused-group safety case.
- regression safety: the three existing boundary tests stay green (`test_successful_child_exit_reaps_detached_descendant`, `test_child_timeout_kills_a_term_ignoring_new_session_descendant`, `test_worker_exception_still_cleans_detached_child`); the wrapper ID-set pin holds at 152 (vacuous at execution: target deleted by e7abdec40, retired by plan correction); both write-to-wake invariants hold.
- evidence completeness: the decision record carries all four admission fields with witnesses, prices the scoped unfreeze and the not-landing arm with the same fields, and states the updated supported boundary.

**Done when:**
- The runner terminates a registered detached grandchild's process group on the normal-completion, cancellation, and worker-SIGKILL exit paths in the focused contract suite's canaries.
- An unregistered detached grandchild is not terminated (bounded kill set canary).
- The decision record exists at the dated path with the four admission fields and the updated boundary.
- The focused runner contract suite passes from the repo root.

**Ship when:**
- None; all criteria are repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/run_required_test_suite.py` (Task 2) *(partially in scope: only the descendant snapshot, attribution, and cleanup path plus the worker environment wiring named in Task 2's Files note; all other methods are frozen; reject any review finding that touches them)*

**Tests:**
- `scripts/test_required_test_suite.py` (Task 1)
- `scripts/test_required_test_suite.py` (Task 2)

**Documentation:**
- `docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md` (Task 3) *(new)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/test_done_run_wrapper.py`; reason: the 152-ID wrapper pin was read-only for this plan; the pin is retired by the 2026-11-23 plan correction (target deleted by e7abdec40), so Task 4 verifies no count.
- `scripts/machinery_registry.json`; reason: no machinery bytes; the runner's standing unregistered-script inventory finding is report-only and owned elsewhere.
- `docs/maintenance/` skill and directive text; reason: this plan changes runner code, its contract suite, and one evidence record only.

## Validation Commands

Validation preamble (authoring-time record, 2026-11-21): the re-derivation gate was executed at authoring in the primary checkout against runner sha256 `611d677d93108baeb1fc8353abb3cf0358ab400615a2bad29f40bff45bfc6de6` (2446 lines, last runner-touching commit 84b29bb66) and passed: all four recorded anchors resolve at their lines. The wrapper ID-set pin provenance (rule 39): the covering plan's 2026-11-19 execution re-derivation pinned 150 = the duration map CSV's 145 ID rows plus the five post-CSV `log_expected` DoneRunRollingLogRefBoundCommitTest IDs, wrapper source sha256 `2a25931951fdbb6d4d2e12559bee9003faecebddf7053fcbdb6f5fbc3329d7d3`; this authoring session re-derived the count on 2026-11-21 through the same command against wrapper source sha256 `c70a271cb628f8f4abf08b3c7451fed6319789df4812560fb37ffdf49a002c13` and observed 152, the delta being exactly the two DoneRunRollingLogRefBoundCommitTest tests landed 2026-11-21 by commit 81e15c422 (`test_pre_existing_ledger_staged_delta_refuses_with_remedy`, `test_sibling_receipt_ledger_stages_beside_its_log_and_lands`), so this plan pins 152 = 145 CSV rows + 5 `log_expected` IDs + those 2 post-correction tests; a future mismatch is source drift re-pinned through a plan correction, never by editing the pinned target. The boundary-record checks below are vacuous at authoring (the record does not exist yet); the contract suite and wrapper-count checks were executed at authoring in the run worktree and passed (contract suite 39 passed, 8 subtests in 22.78s; wrapper count 152). Task 1's re-derivation gate runs before any design or implementation work at execution; it is Task-1-scoped and deliberately absent from this block because Task 2's edits legitimately move the pinned digest and line anchors. The pre-round mechanical gate outcomes are recorded in the run's review staging record: em-dash touched scan pass, public hygiene scan pass, structural pre-round gate pass over these plan bytes. Execution correction (2026-11-23, run worktree): the wrapper ID-set pin (152 IDs over scripts/test_done_run_wrapper.py) is retired - the pinned target was deleted repo-wide by landed commit e7abdec40 (the no-shared-files simplification, 2026-11-22) before the execution base 32bde6274, so the count command has no target; validation command #2 below records the retirement and no longer aborts.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1

# 1. Focused runner contract suite stays green after the mechanism lands.
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_required_test_suite.py -q

# 2. Wrapper ID-set pin: RETIRED at execution by plan correction 2026-11-23. The pinned
#    target scripts/test_done_run_wrapper.py was deleted repo-wide by the landed
#    no-shared-files simplification (commit e7abdec40, 2026-11-22) after the plan's
#    authoring re-derivation and before the execution base 32bde6274. The pin has no
#    countable target; the drift leg's "re-pin through a plan correction" route lands
#    this retirement instead. Nothing in Tasks 1-2 touched the (now absent) wrapper.

# 3. The revival decision record exists with the four admission fields, the decision, and the updated boundary (rule 7: one dedicated grep per obligation, rule 10: explicit aborts).
test -f docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md || { echo "decision record missing"; exit 1; }
grep -qF "Concrete incident" docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md || { echo "admission field Concrete incident missing"; exit 1; }
grep -qF "Expected catch frequency" docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md || { echo "admission field Expected catch frequency missing"; exit 1; }
grep -qF "False-positive cost" docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md || { echo "admission field False-positive cost missing"; exit 1; }
grep -qF "Sunset/review" docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md || { echo "admission field Sunset/review missing"; exit 1; }
grep -qF "2027-02-21" docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md || { echo "review date missing from decision record"; exit 1; }
grep -qF "not-landing arm" docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md || { echo "not-landing arm pricing missing from decision record"; exit 1; }
grep -qF "scoped unfreeze" docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md || { echo "scoped unfreeze pricing missing from decision record"; exit 1; }
```

### Task 1: Re-derivation gate and registration canaries (RED)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_required_test_suite.py` (Task 1)

Primary class anchors:
- `register_spawned_descendant` in `scripts/run_required_test_suite.py`

- [x] Re-derivation gate, digest leg, at execution start before any design or implementation work: `shasum -a 256 scripts/run_required_test_suite.py` prints `611d677d93108baeb1fc8353abb3cf0358ab400615a2bad29f40bff45bfc6de6` [class: REPOSITORY_TEST]
- [x] Re-derivation gate, anchor leg: `_worker_process_groups` (line 828), `_cleanup_worker_descendants` (line 911), `_descendant_groups` (line 1290), and the worker-exited cleanup branch (line 1467) each resolve at their recorded lines [class: REPOSITORY_TEST]
- [x] Re-derivation gate, drift leg: on any mismatch in either leg, execution stops with the drift recorded and routes through a plan correction, never through silent adaptation [class: REPOSITORY_TEST]
- [x] Registration canary, normal-completion shape (transcript 1): given a fixture suite whose test registers a detached grandchild at spawn and whose intermediate exits before cleanup, expects normal shard completion to terminate the registered grandchild's process group and the run to report `passed` [class: REPOSITORY_TEST]
- [x] Registration canary, cancellation shape (transcript 3): given cancellation arrives while the registered grandchild is live, expects the coordinator's cancellation cleanup to terminate the registered group [class: REPOSITORY_TEST]
- [x] Registration canary, worker-SIGKILL shape (transcript 4): given the worker is killed after registering, expects the coordinator's worker-exited cleanup to read the on-disk registration file and terminate the registered group [class: REPOSITORY_TEST]
- [x] Bounded kill-set canary: given an otherwise identical fixture whose detached grandchild is not registered, expects cleanup not to terminate it [class: REPOSITORY_TEST]
- [x] Run the focused runner contract suite from the repo root, expect RED for the three registration canaries (normal completion, cancellation, worker SIGKILL; each calls the not-yet-existing helper) while the bounded-kill-set canary passes against today's runner as a preservation pin and the three existing boundary tests stay green [class: REPOSITORY_TEST]
- [x] Commit: `test: spawn-time descendant registration canaries (RED)` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Registration mechanism (GREEN)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/run_required_test_suite.py` (Task 2) *(partially in scope: the worker-side descendant cleanup path (`_cleanup_worker_descendants`), the public registration helper and its registration-file reader added at module level, the worker environment wiring (`_child_env`), the registration directory's bootstrap creation and run-down removal inside `_run_suite` (its finally keeps releasing the suite semaphore and the gate in its current order), and the coordinator cleanup registration consult (`_cleanup_process` on both the descendant-capture and worker-exited branches); all other methods are frozen)*
- `scripts/test_required_test_suite.py` (Task 2)

Primary class anchors:
- `register_spawned_descendant` in `scripts/run_required_test_suite.py`
- `_cleanup_worker_descendants` in `scripts/run_required_test_suite.py`
- `_cleanup_process` in `scripts/run_required_test_suite.py`
- `_child_env` in `scripts/run_required_test_suite.py`

- [x] `register_spawned_descendant` delivered: given a process with the runner's registration environment set, expects one JSONL line appended per call recording the spawned pid and its resolved process group; given the environment unset, expects a recorded no-op so suites under plain pytest are unaffected [class: IMPLEMENTATION_REQUIRED]
- [x] Registration sanity witness: given the registration environment set and the helper called with a pid that is not alive or resolves to the caller's own process group, expects an error raised at registration time, so a mistaken registration cannot silently extend the kill set to an unrelated live group [class: IMPLEMENTATION_REQUIRED]
- [x] Worker-side kill-set extension delivered: given the worker's own registration file naming a live registered group at cleanup, expects `_cleanup_worker_descendants` to extend the kill set with that group only and terminate it through the existing grace and verification path; unregistered groups stay invisible [class: IMPLEMENTATION_REQUIRED]
- [x] Coordinator-side kill-set extension delivered: given `_cleanup_process` on the worker-exited branch or a descendant-capture branch, expects the registered groups from this run's on-disk registration files under the run-scoped registration directory to join the termination set, so a SIGKilled worker's registered spawns are still contained [class: IMPLEMENTATION_REQUIRED]
- [x] Worker environment wiring delivered: given a worker spawn, expects `_child_env` to pass that worker's registration file path (its pid-derived name under the run-scoped registration directory) through the child environment [class: IMPLEMENTATION_REQUIRED]
- [x] Registration directory lifecycle delivered: given a run, expects the coordinator to create the per-run-unique registration directory at bootstrap and remove it in the run-down finally after, and without reordering, the suite-semaphore and gate releases [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a registration file naming a dead or reused process group, or carrying a torn or malformed trailing line from a write interrupted by a kill, expects cleanup to skip the unreadable line and the dead or reused group without error through the existing kill verification [class: IMPLEMENTATION_REQUIRED]
- [x] Run the focused runner contract suite from the repo root, expect GREEN: Task 1's canaries pass and the three existing boundary tests (`test_successful_child_exit_reaps_detached_descendant`, `test_child_timeout_kills_a_term_ignoring_new_session_descendant`, `test_worker_exception_still_cleans_detached_child`) stay green [class: REPOSITORY_TEST]
- [x] Commit: `feat: contain spawn-registered detached descendants in the required-suite runner` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Revival decision record

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md` *(new)*

- [x] The record carries the concrete-incident admission field with its witness: the four transcripts in `docs/history/feature-notes/2026-11-14-descendant-containment-evidence.md` [class: IMPLEMENTATION_REQUIRED]
- [x] The record carries the expected-catch-frequency admission field: rare; setsid descendants whose intermediate exits before the cleanup snapshot; synthetic fixtures only in the witnessed corpus [class: IMPLEMENTATION_REQUIRED]
- [x] The record carries the false-positive-cost admission field: bounded if and only if the kill set extends solely from spawn-time registrations; heuristics over unattributed processes rejected [class: IMPLEMENTATION_REQUIRED]
- [x] The record carries the sunset/review admission field: 2027-02-21 [class: IMPLEMENTATION_REQUIRED]
- [x] The record states the decision (land the registration mechanism) with the simpler-design comparison against the not-landing arm, which is priced with the same four fields (zero real-corpus catches so far weighed against the witnessed silent exit-0 leak severity, the complete pre-registered admission case, and the bounded implementation cost) [class: IMPLEMENTATION_REQUIRED]
- [x] The record prices the scoped unfreeze explicitly (the Task 2 runner regions) and states the updated supported child-lifecycle boundary: spawn-registered detached descendants contained on every exit path; unregistered pre-reparented descendants remain out of boundary [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: record the descendant-containment revival decision and updated boundary` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Final validation

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/run_required_test_suite.py` (review-only)
- `scripts/test_required_test_suite.py` (review-only)
- `docs/history/feature-notes/2026-11-21-descendant-containment-revival-decision.md` (review-only)

- [x] Run the plan's `## Validation Commands` block from the repo root; expect all commands to pass [class: REPOSITORY_TEST]
- [x] Both write-to-wake invariants verified on the final diff: no new cancellation-pair write site exists, and `_run_suite`'s finally releases the suite semaphore and the gate in its original order (diff inspection recorded in the run log) [class: REPOSITORY_TEST]
- [x] Runner freeze respected: the landed diff touches only the scoped unfreeze regions named in Task 2's Files note (diff inspection recorded in the run log) [class: REPOSITORY_TEST]
