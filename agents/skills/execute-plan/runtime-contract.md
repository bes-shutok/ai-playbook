# Execute-plan runtime contract

## Sequential native execution

The execute-plan workflow is host-native and sequential. The parent selects one
plan task, launches one native worker for it, waits for its result, verifies the
result and task checkpoint, completes the task's light boundary, and only
then selects the next task.

Parallelism remains available for independent review-panel workers. The review
panel returns findings to the parent, which owns synthesis and all accepted
changes. Review-fix work proceeds one sequential worker task at a time.

A worker receives the complete task body, canonical allowed paths, declared
validation commands, acceptance criteria, run briefing, and log destination.
The worker edits only those paths, runs the relevant checks, records the output
and changed paths in its execution log, and returns a structured result:

- `success`: implementation and validation completed, with evidence and
  criterion coverage.
- `blocked`: a named hard gate prevents safe completion; include the next safe
action.
- `aborted`: an explicit stop was requested and recorded.
- `error`: a runtime or tool failure occurred.
- `contract-violation`: a worker rule was violated; name the recovery action
  and the evidence.

A log path or narrative claim alone is not evidence. A successful result names
each validation command, its working directory and exit status, where its fresh
output was captured, selected test identities, changed paths measured against
the launch baseline, and the plan acceptance criteria satisfied by those
changes. A result covering a validating command also carries the runner's test
totals and the skipped-total comparison result defined by the evidence envelope
(`agents/skills/execute-plan/agent-logs.md`, the comparison rule it states); the
same totals, baseline, and comparison result are recorded at the task boundary
and at Phase 2, an unavailable total stays explicitly unavailable, and a
skipped-total increase remains a warning that leaves a passing command,
boundary, or Phase 2 validation passing. Parent-owned commit and landing
actions are not worker evidence.

## Sequential launch, timeout, and inline fallback

Launch one task at a time in plan order. Record the worker launch and task
identity in the session's `manifest.md` and execution log. Do not launch the
next task until the current worker has returned, its result has been checked,
and its task checkpoint is recorded.

Parent-inline fallback is allowed before a worker launches when native
delegation is unavailable, or after the worker is verified terminal following
a timeout. The parent uses the same task body, path scope, validation commands,
and acceptance criteria. If a timed-out worker may still be active, or its
terminal state cannot be verified, make no parent edits and do not launch a
duplicate worker. Stop and obtain operator disposition.

Use the existing bounded timeout and recovery behavior in the execute-plan
skill. A timeout does not prove worker termination. On relaunch, verify the
branch tip and expected in-flight paths against the recorded pre-restart state.
Append to existing logs; never overwrite a prior pass.

## Recovery after plan-byte drift or an interrupted task

If a task is still `pending` and has no terminal evidence, the plan bytes are not drift by themselves. Compare the plan with the run manifest's recorded launch digest, and recover the plan only from the exact plan path at the manifest's recorded `run_base` or `session_start_commit`, or from a snapshot path the manifest records. Do not search other refs. Accept a source only when its full-byte SHA-256 equals the saved launch digest.

Before any plan or task-path write, observe the original worker through the native session interface. When its liveness is unknown, stop, leave plan bytes, task-path files, and state unchanged, and launch no duplicate worker. When termination is verified, launch one distinct recovery worker to check the existing diff against the task section, run the task's validation, and return fresh evidence under `task-<N>-recovery.log.md`. The recovery worker cannot widen task paths. Never edit `runtime_state.json` by hand.

Accepted checkbox projection and the hold. Build the accepted checkbox projection from the launch bytes plus only checkbox changes backed by a completed matching `task_boundary:` manifest row and agreeing task evidence; missing or conflicting evidence leaves the projection unresolved, and unresolved counts as unexplained. Before any plan, task-path, or state write, compare the current plan bytes against the launch bytes plus the accepted projection. On any other difference, hold: write nothing, leave the held plan bytes in place, and record the held-plan digest in the task recovery log. An attended session offers keep, discard, and abort in chat; an unattended session reports the same three choices without filing a question file. Keep retains the held bytes and ends the recovery attempt. Discard is explicit and digest-conditional: it proceeds only when the held digest still matches the log's recorded identity. Abort and a missing answer leave the bytes held. A resume reruns the termination, launch-source, task-scope, and projection checks, and changed bytes re-hold.

Conditional restore. After the recovery worker's checks pass, the parent serializes the final full-byte guard and the restore under recovery ownership: an atomic compare-and-write replaces the plan bytes only when their full-byte digest still equals the final guard's digest, and a changed digest re-holds before any write. Never describe held bytes as restored. Current format validation stays read-only; an unexpected post-launch formatting change follows the same hold path above.

## Run-level ownership and repository placement

Resume selection binds to the requested plan's own execution identity: start from the plan's exact repository-relative path and saved execution manifest, cross-checked against the registered placement, before any saved-manifest refresh or worktree provisioning. Missing or conflicting identity evidence preserves the existing work and reports the conflicting plan or placement, never supplied by branch-name resemblance or newest timestamp.

Preserve the Worktree-first standard: a run resolves its placement and closeout from the project's
`worktree_policy` key per the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`).
Under the worktrees resolution it lands with `scripts/land_squash.sh`. Under the primary resolution it ends with the commit-and-report closeout on the kept task branch. Do not move existing work between worktrees as part of execution.

Each task's boundary is the parent-owned light boundary and follows successful
implementation, validation, and the required intermediate review: the parent
commits plainly by explicit pathspec, runs learn, mirrors new review and
session records to the primary checkout homes, and records one `task_boundary:`
manifest row; the done skill runs only once per run at the final closeout. The
normal commit, completion, Phase 2 validation, Phase 3 review, archive, and
closeout gates remain in force. A worker result or review completion never
substitutes for them.

## Stack-task entry point

The explicit `--stack-task <plan-path> --task <N>` mode first follows ordinary Phase 0 placement, and manifest setup and the selected task's Inclusion Hard Gate. A caller with an existing stack run passes its registered placement (the registered worktree under the worktrees resolution, the primary checkout on its task branch under the primary resolution), exact task branch, and run context without resetting to base. The stack orchestrator must record a `stack_branch_transition:` row, update manifest `run_branch`, and pass the continuity probe (`scripts/check_run_continuity.py`, `scripts/OUTCOME_CONTRACT.md`) on that branch. When that transition receipt is present and the manifest agrees, the stack-task adoption arm accepts the intentional branch change; it does not apply the ordinary resume refusal for a stale prior branch. A missing receipt or disagreement remains a hard stop. The mode runs exactly one selected task through its implement worker, required intermediate review, task-specific and scope-intersecting plan validation, and parent-owned light boundary, applying the target's suite policy (`test_suite_policy`) instead of a universal complete-suite requirement and deferring any whole-repository suite to the policy's final boundary; a plan command invoking the whole test inventory is a conflict surfaced to the operator before the command runs at this boundary. The suite policy is resolved once at Phase 0 per the Suite policy resolution paragraph of `agents/skills/execute-plan/SKILL.md` (accepted values `full-before-final` and `focused-never-full`); this contract names that home by reference and does not restate the resolution semantics. The run's final stack-task boundary, the one whose selected task is the stack plan's last task (no unchecked later task at invocation time), carries the policy's final-boundary obligation under `full-before-final`: the complete repository-standard suite once, recorded like the Phase 2 run, before the stack run closes out; no intermediate boundary runs it. A suite policy that is unresolvable at the boundary blocks run closeout, the gap surfaced to the operator. The worker records validation evidence before commit; the parent binds it to the resulting commit SHA and branch head in the post-boundary return. The boundary requires its policy-qualified validation set to pass, with complete command identities, working directories, exit statuses, and fresh output identities. This explicit one-boundary mode then exits, overriding whole-plan continuous-execution and terminal-response gates; it does not enter Phase 2, Phase 3, archive, or closeout and performs no PR operation.

The ordinary full-plan lifecycle remains unchanged except that Phase 2 runs the plan validation commands plus the project-wide final validation the resolved suite policy requires, after all tasks pass and before Phase 3; the resolution home and its unresolvable treatment are the Suite policy resolution paragraph of `agents/skills/execute-plan/SKILL.md`, and an unresolvable policy leaves Phase 2 incomplete with the gap surfaced to the operator. Unavailable commands, or any failure of the validation the resolved policy requires, leaves the applicable boundary incomplete; after repair, rerun that boundary's policy-qualified validation.

## Hold and cutover evidence

Before removing a legacy route or recovery surface, use the dated Task 1 survey
and its operator dispositions. Stale records are excluded only when the dated
disposition is recorded. Survey incompleteness alone does not stop route
changes. Before each removal, establish complete consumer-scope coverage or
perform an independent source-by-source check. If a relevant source is
unavailable without equivalent evidence ruling out affected live consumers,
retain the affected route or recovery surface. If evidence verifies a live/resumable affected run, resolve it through its
documented legacy route and record its terminal/completed disposition before
removing the recovery it needs. If terminal/completed evidence is absent, retain
that recovery until disposition. Task 3 repeats the read-only state check before
recovery removal.

Classify every surfaced consumer record by route ownership before any
disposition applies. A session, launcher, automation, or runtime record is an
affected consumer of the removed route only when dated evidence shows its
owning session or launcher can invoke that route; record existence,
repository co-location, or a shared configured root alone never qualifies.
The usual evidence components (record route identity, owning runtime or
project identity, launcher or automation reachability) are illustrative, not
prerequisites; directly verified invocation of the removed route is by
itself sufficient. Evidence is valid only when each cited component is read
from an artifact captured or re-validated within the cutover window, which
runs from cutover start to the check being performed.

Signals conflict when any in-window read artifact indicates invocability and
anything points otherwise. Exclusion then requires operator confirmation,
forced by any invocability artifact regardless of weighing, and is recorded
as a dated operator disposition with the entry fields defined below. A read
that fails, is partial, or yields no citable artifact counts as
uninspectable, including a complete read silent on ownership and an
ownership component with no attempted in-window read; only a complete read
artifact affirmatively identifying the owner as unable to invoke supports
default exclusion. A known-existing record whose source is uninspectable
stays in the affected-consumer set under the retain rule above unless an
operator disposition covers it; this reclassification does not alter that
retain trigger.

Ownership is the membership precondition. The stale-record sentence above
governs records carrying ownership evidence; a record without ownership
evidence, and not covered by the uninspectable-source boundary, is outside
the affected-consumer set for this cutover and needs no disposition.

An attributed dated operator disposition is recorded once in the cutover's
durable implement log, applies for the rest of that cutover only, and binds
to the route and record it classifies. Each entry records its
operator-utterance attribution (the recorded utterance itself identifies the
record and route, or it was given in the cutover's session in direct
response to the survey question about that record), the route and cutover it
was given for, the record identity, and the recording session and date.
Later checks apply the disposition after re-running the lift scan over the
record's sources within the window, re-validating per the evidence
standard. The disposition lifts when fresh dated ownership evidence valid
under the standard exists, regardless of the surfacing party: the record's
own verified launch or a newly active launcher, a newly readable source
artifact, or operator-provided evidence. Operator supersession re-enters
the record and re-applies the hold; a different record with its own
ownership evidence always re-enters; a later cutover re-runs the ownership
check regardless of prior-log dispositions.

These checks are route-removal correctness conditions, separate from the
warning-only survey machinery entry. Missing or incomplete survey evidence
alone does not promote that entry or block beginning route changes.
