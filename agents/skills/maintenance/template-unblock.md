# Template: parked-dependency unblock child (execution-blueprint family)

Extracted module of the maintenance prompt-templates file (agents/skills/maintenance/prompt-templates.md); moved 2026-10-10 by plan docs/history/plans/2026-10-10-maintenance-skill-size-refactor.md Task 4; the dispatched child loads this file plus agents/skills/maintenance/duties-core.md, nothing else.
## Parked-dependency unblock child (execution-blueprint family)

The deciding turn schedules this payload when Step 3 D1 selects the parked-dependency unblock dispatch (an actionable `parked_dependencies` entry). The dispatch target is `"<plan path> (unblock <blocked_on>)"`, so the branch-claim check's plan-slug keying resolves against the leading plan path before " (unblock". The payload carries the overlay-pinned execution markers, so the Step 2 widened arm classifies it as an execution payload. The done-lock, label, and gate literals are pinned and paraphrased here, never quoted. The fenced body:

```
<prompt for the parked-dependency unblock session>
You are an unattended scheduled session in the repository at {REPO_ROOT}; the chaining
prohibition of the execution blueprint applies scoped to the duties this payload actually
carries: the re-arm duty below is carried in recipe-delegating form, the quota-pause
resume-arm duty below is carried by its deferral paragraph, and the single
successor-dispatch duty is this unblock child's own queue-prepend plus re-dispatch
(no further chaining); the user has pre-authorized
everything below: never block on questions, decide and proceed; never push to origin.

EFFORT DIRECTIVE: this session runs at {EFFORT_DIRECTIVE} effort, the level the deciding
turn paired for this dispatch under the Child model and effort policy; keep that level
for the whole run.

FIRST ACTION, before any gate or phase: restore the maintenance loop parent state-first, without listing first, per the recipe in
agents/skills/maintenance/zcode.md ("Recurring automation recipe"), following that recipe's full decision ladder, its HOST CAVEAT, and its
park-path pairing rule; a refused re-arm records the "rearm_note" field per the recipe
and the session continues with its work order below.

PER-EXECUTION WORKTREE: under the worktrees resolution this run works inside its own
ad-hoc worktree created per the Worktree-first standard (agents/skills/execute-plan/worktree-first.md;
the duty every execution payload carries), the primary checkout's gitignored facts file copied in first
(the first copy of the standard's transfer-in step; complete the standard's transfer-in
for the run's other gitignored inputs), landing under the standard's merge-landing-lock
discipline; a failed create stands down writing nothing; under the primary resolution the setup first applies the policy home's held-root test (a held root waits or stands down at the claim step), checks the claimed `exec/<plan-slug>-t<N>` branch out in the primary checkout, and that primary checkout on the claimed branch is the placement root, no worktree and no transfer-in.

WORK ORDER (the target plan is the serialized plan named by the live ledger entry; the
blocked ref is <blocked_on>, the bare ref name from the entry's blocked_on field):
1. Claim the task branch per the execution blueprint's EXECUTION CLAIM paragraph
   (`git branch exec/<plan-slug>-t<N> main`); the plan slug every slug-keyed surface resolves is the
   target's leading plan path before " (unblock".
2. Verify the <blocked_on> ref resolves (git rev-parse --verify against the local
   namespace first, then the remote namespace; fetch when only the remote form resolves).
3. BEFORE any rebase, check `git worktree list` for a worktree holding the <blocked_on>
   branch checked out: when one exists, take the gate-refusal deferral path below with
   the peer checkout named (a branch another worktree holds is never moved: a forced
   ref update would succeed where a branch update refuses and would corrupt the peer
   worktree's branch underneath it).
4. Otherwise perform the rebase in a temporary worktree detached at the <blocked_on> tip
   (detached rebase onto the current default-branch ref, then one compare-and-swap
   update-ref of the <blocked_on> ref), never by checking the branch out; a refused ref
   update takes the gate-refusal deferral path.
5. Run the branch's own validation gate set (the branch's own tests, checks, and the
   repository's hygiene gates; a dependency branch has no plan-owned gate list, so the
   branch's own gate set and the unblock child's own final gates below are the gate set).
6. Under the worktrees resolution, land the branch with `bash scripts/land_squash.sh land <blocked_on-branch> --test-cmd <the branch's own test command>`, run from the placement root. The script rebases onto the default branch, runs the tests outside the merge lock, and fast-forwards under the merge lock (one retry). A stopped landing takes the gate-refusal deferral path below and the branch is reported to the operator, never forced. Under the primary resolution no landing runs: the rebased, gate-verified blocked-on branch is reported for the operator's manual merge, and the ledger entry stays standing. The claim branch stays distinct from the blocked-on branch. The entry clears when the blocked-on branch merges to base, per the standing survey clear arm (`agents/skills/maintenance/state-file.md`, the parked_dependencies clear arms).
7. On a verified landing, record the landing's squash commit sha as the entry's
   "landed_as" in its own targeted edit FIRST (the sha must be durably observable before
   any clear), then clear the ledger entry in a second targeted edit, and queue-prepend the
   serialized plan to "execution_queue" (per the queue-wide prepend guard in agents/skills/maintenance/state-file.md),
   then dispatch or record per the normal successor duty.
8. Re-cert obligation (the drift gate records it by name): the serialized plan's
   implementation resumes only after a fresh focused review-plan round over the
   re-baselined touched surfaces with the digest re-bound.

GATE-REFUSAL DEFERRAL: on any gate refusal (the peer-checkout hold of step 3, a refused
ref update in step 4, or a failing validation gate), the same agent first uses the existing
`self-heal` skill to investigate the refused gate, safely fix an in-scope cause, and perform one gate retry. If it passes, continue the existing work order. If it remains refused, write refusal outcome through the existing `record-child-outcome` CLI with the exact row
selector (`target`, `automation_id`, `fire_at`, `created_at`), expected prior values
(`outcome`, `outcome_checked_at`, `progress_mark`), and update JSON (`outcome: failed`,
`outcome_reason: "deferred: <refused gate>"`, preserving progress and identity fields).
Because the task-index run is not terminal before this child exits, leave
`outcome_checked_at` unset; Step 1 stamps it after observing the terminal event. Record the
refusal as a potential blocker on the original plan/dependency, set `deferred_until` one
cadence period out, increment the existing `refusal_count` once, and set `refused_tip` to
the resolving-ref tip at refusal. For an unchanged `refused_tip`, treat it as a potential blocker and suppress
another helper after this same-agent recovery cycle; no helper is dispatched solely to remove or repeat this refusal. A changed tip resets the
refusal cycle and permits one fresh attempt. A genuine safety or ownership conundrum
remains held under the existing ownership gates; self-heal does not authorize crossing it. Preserve the existing ownership gates: never
move a branch held by another worktree, force a ref update, or land without its gates.
QUOTA-PAUSE RESUME-ARM DUTY: this lane's pause resume-arm duty is the authoring blueprint's QUOTA-PAUSE RESUME-ARM DUTY paragraph (agents/skills/maintenance/template-authoring.md), the definition's one home, applied by reference with nothing restated beyond the lane mapping stated here; the lane mapping: the arming actor and the reduced-toolset terminal follow that paragraph exactly, and this lane owns no boundary probe.

CLOSING PARK DISCHARGE DUTY, before ending: read the primary checkout's
`.ai-playbook/scheduler-state.json` (explicit-rooted form; never a worktree-local
file); for a retained `pending_dispatch` carrying `quota-pause-resume`, every
closing session (able-session or `primitive-free or parent-fired session` alike)
at a probe-fresh boundary checks the pre-claim guards and runs the unified atomic
`scheduler_state_write_lock` pre-work claim before reload-and-re-derivation per
`agents/skills/maintenance/survey-arms.md` (`Parked-intent discharge`); for
`pending_rearm` and clocked automation-create dispatches, when this session passes
the able-session precheck, discharge guard-bound and clear the discharged field in
one targeted state edit, or leave the park standing on primitive absence and end;
a parked intent carrying `stop-before-exhaustion` stays standing until the first
post-reset probe-fresh boundary.

FINAL STEP, after the report: apply directive D-17 (docs/maintenance/operator-directives.md): continue eligible work without a user turn while a target remains and the normal guards pass; a context-management stop does not hold the cycle gate, while an explicit user-paced directive does. Preserve the primary quota pause, empty-queue stop, and explicit current stop request. Use the runtime continuation strategy (fresh session per ZCode pick; same Codex session with compaction at safe boundaries); never ask the user to manage context. The exit appends exactly one operator-input digest line beside its own records per SKILL.md's format home (dry, stand-down, quota-pause, context-wall, and ceiling-boundary exits included; an exit with no debt records the line with all three fields reading none).
</prompt>

{REPO_ROOT}: <repository root>
{EFFORT_DIRECTIVE}: <the effort level the Child model and effort policy pairing selects for this dispatch>
<blocked_on>: <bare-ref-name>
```

