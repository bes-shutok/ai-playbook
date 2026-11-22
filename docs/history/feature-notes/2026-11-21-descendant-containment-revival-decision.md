# Required-suite descendant containment revival decision: spawn-time registration admitted and landed

Date: 2026-11-21 (the revival decision date per the origin row and the plan filename; the mechanism landed 2026-11-23, see the landing commits below)
Worktree: the plan execution worktree of this repository for the branch named below (branch and commits identify it)
Branch: exec/required-suite-descendant-containment-revival-t1, base main @ 32bde6274
Landing commits (2026-11-23): 909d82811 (Task 1 registration canaries), d0ec8fdf5 (Task 2 registration mechanism); this record is Task 3 of the plan and its own commit is orchestrator-owned
Plan: docs/history/plans/2026-11-21-required-suite-descendant-containment-revival.md
Origin row: docs/history/backlog/2026-11-21-required-suite-descendant-containment-revival.md (the admission fields pre-registered there are restated here)
Evidence base: docs/history/feature-notes/2026-11-14-descendant-containment-evidence.md (the four transcripts, the candidate comparison, and the boundary this decision extends)
Provenance digests at landing:

- `scripts/run_required_test_suite.py` sha256 `e2040b5aec5d79c2ac8d2c5122528fc312bd657fe791d5fbf36045e61b3d1563` (2578 lines; the fixture-time digest in the evidence note was `611d677d93108baeb1fc8353abb3cf0358ab400615a2bad29f40bff45bfc6de6` at 2446 lines, moved only inside the scoped unfreeze named below plus its two required module imports)
- `scripts/test_required_test_suite.py` sha256 `a1300388680eeca48f9679a34d48d4c02ad742dca1455caa5dfae3fd79d7b067`

## Question decided

The 2026-11-14 evidence note reproduced the pre-reparented-grandchild blind spot four ways, scored seven candidate containment mechanisms against pre-registered close-gap criteria, and rejected the only deterministic portable route (launch-time registration) on one ground alone: it needed a spawn-interception wrapper inside runner paths that plan had frozen. The origin row routed the revival to the machinery admission protocol with two arms: (a) design registration as a witnessed proposal with the scoped runner unfreeze named, or (b) record the supported boundary as final and land nothing.

Decision: arm (a), land the registration mechanism. The boundary is extended, not closed. The four pre-registered admission fields below were satisfied before landing, the mechanism adds no gate, blocker, or wrapper, and the not-landing arm is priced with the same fields in the comparison section and rejected.

## Machinery admission fields (the landed mechanism)

- Concrete incident: the four-transcript silent leak witnessed in docs/history/feature-notes/2026-11-14-descendant-containment-evidence.md. A grandchild launched in its own session whose intermediate parent exits before the cleanup snapshot reparents to the system initializer (`ppid 1` observed in all four transcripts) and survives every exit path. Transcript 1 is the full silent shape: runner exit 0, status `passed`, report complete, no cleanup error anywhere, live ppid-1 grandchild in the probe window. Transcript 2 shows the worker-side snapshot returning empty and `_cleanup_worker_descendants` succeeding vacuously against the live grandchild. Transcript 3 shows cancellation terminating only the worker's own captured group. Transcript 4 shows an external worker SIGKILL after which no cleanup runs at all. The incident is synthetic-fixture-witnessed four ways; the corpus carries no real-suite catch of the shape.
- Expected catch frequency: rare. The shape requires a suite spawning a setsid descendant whose intermediate exits before the cleanup snapshot; the witnessed corpus shows it only in synthetic fixtures so far, never in a real suite run.
- False-positive cost: bounded if and only if the kill set extends solely from spawn-time registrations. Heuristics over unattributed processes are rejected on this field (the recently-orphaned ppid-1 candidate in the evidence note's comparison table is the rejected shape). The landed mechanism keeps the bound: the helper raises ValueError on a dead pid or a pid resolving to the caller's own process group; the registration directory is per-run-unique (`mkdtemp`); each consult reads only the cleaned worker's own pid-named file; the reader accepts only positive integer pgids from well-formed JSONL records.
- Sunset/review: 2027-02-21, the next scheduled machinery review batch. Review inputs at that date: whether a real-corpus catch has accumulated, whether either priced residual below has a witnessed incident (the recorded promote trigger), and whether the registration contract remains opt-in.

## The landed mechanism (what the admission covers)

Suite code declares each detached descendant at spawn time through the public helper `register_spawned_descendant(pid)`, which appends one JSONL line recording the spawned pid, its resolved process group, and a timestamp to the caller's pid-named file under the run-scoped registration directory. The coordinator creates that directory at suite bootstrap and removes it in its run-down finally. Every cleanup path extends its kill set from those recorded registrations only: the worker consult unions its own file before the snapshot-error early return in `_cleanup_worker_descendants`, and the coordinator consult in `_cleanup_process` unions the cleaned worker's file on every branch (descendant capture and worker exited), so the on-disk registration file, which survives even a SIGKilled worker, still contains the worker's registered spawns. Under plain pytest the directory is never advertised through the child environment and the helper is a recorded no-op. Registered groups terminate through the existing SIGTERM-then-verify-then-SIGKILL path with no new kill machinery.

## Priced residuals (read before relying on the bound)

- Reuse leg, stated plainly: a registered pgid since reused by an unrelated live group is indistinguishable at pgid granularity and is terminated, like the pre-existing snapshot kill set; it is NOT detected and skipped. Only a dead registered group, or a torn or malformed trailing line from a write interrupted by a kill, is skipped without error. The pre-existing snapshot kill set carries the same reuse race but only across the cleanup instant; registration freezes the pgid at spawn, so the exposure window spans the run. Accepted under the false-positive-cost field because the kill set still contains only groups some spawn declared: the extension over unattributed processes remains zero.
- Mis-registration trust boundary: the registration-time sanity covers dead pids and the caller's own group; any other live pid handed in by suite code (for example a parent or sibling pid) passes sanity and its group is killed at cleanup. The helper is a contract for suite authors, not a defense against hostile callers; residual recorded at Task 2 review, non-blocking.

## Simpler-design comparison: the not-landing arm

The not-landing arm (origin row direction (b): record the supported boundary as final, land nothing) priced with the same four fields:

- Concrete incident: no new incident, but the arm leaves the witnessed four-transcript leak standing with no fix on any exit path.
- Expected catch frequency: the shape stays rare in the real corpus; zero real-corpus catches so far weigh in the arm's favor on volume alone.
- False-positive cost: zero new cost, the cheapest possible price on this field; nothing lands, so nothing new can misfire.
- Sunset/review: none; a final boundary record carries no mechanism to re-review beyond the decomposition assessment's existing extraction trigger.

Resolution: the arm loses despite its low price. The witnessed silent exit-0 leak severity dominates the zero-catch count: the required-suite runner is this repository's verification coordinator, and before this decision its success path ended with a live detached grandchild under the system initializer and zero signal in the report or stderr (transcript 1). Against that severity stand the mechanism's complete pre-registered admission case (all four fields satisfied at authoring, before any code landed) and its bounded implementation cost: the runner diff is pure addition inside the named regions (plus the two required imports), no wrapper machinery, no persistent interception of shard execution, no gate or validator, both write-to-wake invariants preserved, the coordination core still coordinator-owned. The 2026-11-14 rejection ground (wrapper inside frozen paths) no longer applies because the revival plan names the scoped unfreeze instead, so the deterministic route is available at bounded cost. A rare, witnessed, silent-severity incident with a complete admission case and a bounded deterministic fix outweighs a zero-catch count; land.

## Scoped unfreeze pricing

The plan's scoped unfreeze admits exactly these runner regions (Task 2's Files note); everything else stayed frozen and the landed diff touched only these plus the two module imports they require (`contextvars`, `shutil`):

1. the module-level registration block: `REGISTRATION_DIR_ENV`, the per-suite `_registration_dir_var` context variable, `_advertised_registration_path`, `_coordinator_registration_path`, `_read_registered_groups`, and the public `register_spawned_descendant`;
2. `_cleanup_worker_descendants`: the registration consult unioned into the kill set before the snapshot-error early return (a failed tree snapshot still returns its error unchanged; the coordinator consult backstops the registered groups);
3. `_child_env`: advertisement of the run-scoped registration directory through the child environment (the pid-named file is resolved worker-side, since the worker pid does not exist when the environment is built);
4. `_cleanup_process`: the registration consult on both branches, descendant capture and worker exited, reading only the cleaned worker's own pid-named file;
5. `_run_suite`: bootstrap creation of the per-run-unique registration directory and its removal in the run-down finally, appended after the suite-semaphore and gate releases, which keep their exact existing order.

Pricing: 132 added runner lines, zero deleted runner lines (2446 to 2578 lines); no monkeypatching of subprocess machinery, no wrapper around shard execution (suite code calls the helper at its own spawn sites); no gate, validator, refusal class, protocol layer, or schema field added; both write-to-wake invariants verified on the diff (no new cancellation-pair write site; the finally releases the gate then the suite semaphore in its original order). Contract cost: a suite that declares detached spawns calls one helper per spawn; a suite that does not is unaffected, and under plain pytest the helper is a recorded no-op.

## Updated supported child-lifecycle boundary

Supported (unchanged from the 2026-11-14 record): detached children and grandchildren whose lineage is still visible in the snapshot-time parent chain, contained on every exit path, pinned by the three existing boundary tests (`test_successful_child_exit_reaps_detached_descendant`, `test_child_timeout_kills_a_term_ignoring_new_session_descendant`, `test_worker_exception_still_cleans_detached_child`).

Supported (added by this decision): spawn-registered detached descendants declared directly in a runner-spawned worker. A descendant declared at spawn through `register_spawned_descendant` (called in worker code) is attributed and terminated on every exit path the transcripts exercise: normal completion (worker-side consult), cancellation (coordinator consult), and external worker SIGKILL (coordinator consult over the surviving on-disk registration file). Pinned by the Task 1 canaries realized in Task 2: `test_registered_grandchild_reaped_on_normal_completion`, `test_registered_grandchild_reaped_on_cancellation`, `test_registered_grandchild_reaped_after_worker_sigkill`; the bounded kill set is pinned negatively by `test_unregistered_grandchild_stays_outside_the_kill_set`; the dead-group and torn-line safety case by the Task 2 reader tests.

Out of the supported boundary (unchanged): unregistered pre-reparented descendants remain out of boundary. A detached spawn that is not declared keeps the pre-decision semantics exactly, including the silent exit-0 leak shape for that undeclared spawn; the kill set never grows over unattributed processes. The 2026-11-14 record's out-of-boundary paragraph now holds for unregistered spawns only; the rest of that record remains authoritative for the shapes it witnessed.

## Post-fixture validation

Focused runner contract suite from the worktree root at landing: `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_required_test_suite.py -q`, exit 0, 52 passed, 10 subtests passed (39 pre-plan tests plus the 4 Task 1 canaries plus 9 mechanism tests; 8 pre-plan subtests plus 2 added by Task 2). Leak checks: no fixture grandchildren left live and no `required-suite-registrations-*` directories left in the temporary directory after the whole suite.

### Priced residuals (review additions, 2026-11-23 phase-3 r1)

- Nested-declaration scope: only the runner-spawned worker's own pid-named registration file is consulted at cleanup. A helper call from any other process that inherited the advertised directory returns a success receipt whose record no consult reads; its declared descendant is not contained. Behavioral remediation (directory-wide consult or loud caller refusal) routes to the 2027-02-21 review.
- Plain-child inherited environment: a plain (non-worker) child spawned under a worker inherits the advertised directory and can register into unread files; the no-op arm holds only where the environment was built by the runner's child-environment wiring. Same remediation route.
- Mis-registration reach: the sanity witness rejects dead pids and the caller's own process group only; a live parent or sibling pid is accepted, and the coordinator's process group is typically the invoking shell's group, so a mistaken registration of such a pid is terminated at cleanup and can reach the invoking session. Hardening (rejecting the parent's group) routes to the 2027-02-21 review.
- Consult read window: the coordinator consult reads the worker's file once before termination; a registration completing between that read and the worker's death on cancellation or timeout escapes containment (parity with the pre-existing one-shot snapshot kill set; millisecond window, abnormal paths only).

## Disposition

Decision executed: the registration mechanism landed (909d82811, d0ec8fdf5; this record is Task 3). The origin row is covered by the plan; no separate backlog row is filed from this record. The mechanism returns to the machinery admission protocol at review 2027-02-21 with the inputs named under Sunset/review above; a witnessed residual incident is the recorded promote trigger for any extension (for example start-time identity pinning at kill time). The runner's coordination core, both write-to-wake invariants, and the frozen regions outside the scoped unfreeze are unchanged by this decision.
