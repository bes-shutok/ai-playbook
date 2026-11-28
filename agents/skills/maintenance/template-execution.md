# Template: execution child (execute-plan skill)

Extracted child blueprint; load it with `agents/skills/maintenance/duties-core.md`. Load the matching adapter only as duties-core directs.
## Execution child (execute-plan skill)

Distinguishable by the span "You are the SCHEDULER, not the executor". This blueprint keeps its own fill-in field lines at the end of the fenced body; the SCHEDULER-voice opening and the `{execution_time}: at` field line are deciding-turn instructions, and `{execution_time}` is an input to the scheduling call, never part of the payload. What enters the scheduled payload follows the SKILL.md Step 5 dispatch slice. The fenced body:

```
Schedule at {execution_time} the following. You are the SCHEDULER, not the executor:
your ONLY job in this turn is to create the one-shot automation below and confirm it.
Do NOT start Phase 0, do NOT create branches or session dirs, do NOT run the plan,
readiness gate, or any plan work yourself. Everything else in this message is for the
scheduled session, not for you.

<prompt for the scheduled session>
You are an unattended scheduled session in the repository at {REPO_ROOT}; do not create
or schedule further automations beyond the re-arm duty below, the single successor-dispatch duty below, and the quota-pause resume-arm duty below. The user has pre-authorized
everything below: never block on questions, decide and proceed; never push to origin.

EFFORT DIRECTIVE: this session runs at {EFFORT_DIRECTIVE} effort, the level the deciding
turn paired for this dispatch under the Child model and effort policy; keep that level
for the whole run.

EXECUTION CLAIM, the branch this session creates before any plan work: the branch is the claim. A plan task is done when its checkbox is ticked on `main`; a branch for a done task is not a claim. Run `git branch exec/<plan-slug>-t<N> main` for the first unticked task `<N>`; git refuses when the exact name exists, and that refusal means another run holds the task: stand down writing nothing and report the branch name. After the branch exists, re-read the plan checkbox on `main`; when the task is already done, delete the branch this session created and stand down. A stale claim is another run's branch with no activity for 7 days (the newer of its last own commit, `git log -1 main..<branch>`, and its creation, `git reflog show <branch>`, last entry; a missing reflog is unknown): report it to the operator and never take it over. Delete only a branch this session created: the landing run deletes its own task branch after the merge, and an owned stand-down deletes it at once.

PER-EXECUTION WORKTREE, created before any plan work: this run resolves its placement
per the Worktree-first standard (agents/skills/execute-plan/worktree-first.md); under the
worktrees resolution it creates its own ad-hoc worktree on the branch it claimed
(`exec/<plan-slug>-t<N>`); under the primary resolution the setup first applies the policy home's held-root test (a held root waits or stands down at the claim step) and the primary checkout on that
claimed branch is the placement root; all plan work, task commits, the archive
commit, and the review loop run inside the placement root (`git worktree add <dir>
exec/<plan-slug>-t<N>` under the worktrees resolution); under the worktrees resolution complete the standard's full
Transfer-in implementation in the placement root before the PRE-STEP readiness gate; under the primary resolution the placement root's homes already carry the run's gitignored inputs, no transfer-in, and
capture the closeout baseline (the execute-plan session bootstrap's closeout-baseline
capture) as part of the run's setup so the closeout migration never refuses on a
missing baseline; under the worktrees resolution, if the worktree cannot be created, delete the branch this session created and stand down writing nothing.

Before any plan work (in the placement root, after the standard's transfer-in
step): verify no merge or rebase is in progress in the placement root and
the run's own per-worktree done lock is free; if either fails, stand down and
write nothing. Pick-time same-target coverage re-derivation (lesson 250,
docs/maintenance/development_lessons.md, the rule of record): before the first
owned edit, re-derive the picked item's coverage state from disk - the entry
unfrozen in its log, its origin entry not removed and its work not present in the default
branch's history, no peer worktree, branch, or claim holding the item, no
live sibling run; a covered item is a raced-pick stand-down (verify the served
arms from disk and complete only the uncovered remainder), never a build
candidate. Boundary probe and park arm (this boundary and every later
mandate boundary: between mandate picks and before a successor dispatch): the
run expects a fresh probe read per the Quota leg's freshness duty
(agents/skills/maintenance/quota-policy.md Step 4; a read taken since the
previous boundary counts as fresh, a read older than one cadence period,
2 hours, always re-runs scripts/quota_window_probe.py; the boundary's
fresh read for the stop arm is the carried read when one stands since the
previous boundary, otherwise one plain scripts/quota_window_probe.py run,
one run serving both duties (the plain run's report is the shared report);
the successor fire-time fixing's --fire-at invocation is scoped to pricing
and runtime fit, deriving its deferral from the same boundary's window
data; it is not the boundary's quota read) and applies the
stop-before-exhaustion arm on a primary-binding used_percent at or above 95:
park the remaining mandate on the run's parkable-kind remainder per the
Quota leg's routing (agents/skills/maintenance/quota-policy.md Step 4): the
pending_dispatch park is the surface this run owns (the stop-threshold park
write, carrying the reason token stop-before-exhaustion in the park's note
member), with the boundary's budget_pause record named beside it only where
the run owns the Budget gate protocol's sink,
never a continuation; the mandate resumes at window start through the duties
this payload already sanctions: when the run arms its re-arm or successor
dispatch after parking, that duty's fire time targets the next window's start
(exempt from the spacing evaluation; the runtime-fit and pricing fixing rules
still apply), and absent such a duty the mandate resumes at the first boundary
after the reset whose probe is fresh; an unsupported harness
proceeds under the overlay's Unsupported-harness budget skip arm
(agents/skills/maintenance/zcode.md, Quota leg), and a probe that errors or
reports unknown keeps the dead-probe posture, the boundary recorded unknown,
never a block.

PRE-STEP (mandatory before Phase 1): run the Step 0.5 readiness gate
(python3 scripts/plan_readiness.py <plan-path>) and branch on its result
(scripts/OUTCOME_CONTRACT.md). Exit 0 with the final `OUTCOME: pass` line
proceeds. Exit 1 whose first failed condition is `not ready: needs-operator:`
stands the run down and runs no review round: write nothing beyond the report, and
end the run reporting the `needs-operator:` text exactly as printed (a question file
path or a reason). Any other exit 1 means run
a fresh review-plan round and write a plain-markdown
`r<N>` review record that ends with ready=yes, then re-run the gate. Exit 3, or
a run with no final `OUTCOME:` line, means stop the run without writing and
re-derive the state from disk. Only start Phase 1 once the gate exits 0.

Recovery procedure: when the target plan already carries checked checkboxes or a saved run manifest exists, this is a resume run. A resume takes the task branch the same way as a fresh run (`git branch exec/<plan-slug>-t<N> main` refuses when it exists); an existing branch of another run is a claim held by that run and is never taken over (a stale or unknown claim is reported to the operator). 

Stand-down report duty: when the target plan's own first task prescribes an
edit-nothing stand-down (its external gate is unsatisfied), you execute that
stand-down and nothing beyond it: write .ai-playbook/last-stand-down.json with
exactly the keys {"plan": "<plan path>", "reason": "<gate-unsatisfied-reason>",
"date": "<iso date>"} as your LAST action before reporting, and your final
report opens with the literal marker line STAND-DOWN: <plan-path>
<gate-unsatisfied-reason>; if this session runs in an ad-hoc worktree, write
that json into the primary checkout's .ai-playbook/last-stand-down.json
(.ai-playbook/ is gitignored, so a worktree copy never reaches the checking
scheduler turn, which reads only the primary checkout) and verify it present
there; on any other outcome the marker must not appear anywhere in the report
and the file must not be written, so an ordinary failure report can never fake
a stand-down.

CONTEXT CHECKPOINTS, a standing duty for every step block of this run: after each blueprint step block, at a boundary only, never mid-task, log one telemetry record (skill: execute-plan) to docs/tmp/execute-plan/<plan-slug>/context.jsonl, creating the run's telemetry directory if needed; at that same boundary follow the active runtime adapter for context measurement and action, recording `no-primitive` when no executable meter is exposed, and apply the threshold ladder of the execute-plan `Context budget checkpoints` policy.

TASK-BOUNDARY CHECKPOINT, a standing duty at every green task boundary of this run: the duty at every green task boundary is the durable checkpoint state (the task's plain boundary commit landed with its `task_boundary:` manifest row written, the session manifest updated, the execute-plan Step 1.4 verification gate passed), so host-managed or adapter-directed compaction can only land on resumable state; follow the active runtime adapter for context actions; the manifest (workflow_state, task checkboxes, execution record) is the resume source of truth, never the transcript summary; the boundary telemetry record duty is unchanged.

CANDIDATE DERIVATION (mirror; the owning rule is D1's Executed-field dispatch input bullet in agents/skills/maintenance/decisions.md): the execution candidate set derives from the plans root plus the plan-header `Executed:` field, never from landing-commit surface; both execution lanes own their terminal-state writer (the `done: execute` closeout's `Executed:` flip to `yes (<recorded tip>)`, the pre-squash branch tip sha).

Execute {some_plan} via the execute-plan skill: inside the placement root the
PER-EXECUTION WORKTREE duty resolved before any plan work (under the worktrees
resolution the run's own ad-hoc worktree, whose branch already satisfies the
Phase 0 worktree setup; run the remaining run-setup steps inside it; under the
primary resolution the primary checkout on the claimed branch), one task at a time with
tests green, plan checkboxes marked, plain boundary commits
per task (each boundary writes its `task_boundary:` manifest row; done runs once
per run at the final closeout), then Phase 3 review/fix loop until one fresh review of the current
digest reports zero unresolved blocking findings (cap 5 total rounds; defer the
two regenerating classes to backlog per ADR-0002). Pre-panel freshness recheck
(lesson 250's pick-to-landing window): immediately before dispatching the review panel (or the next mutating
boundary after the change-set is built), re-read the default branch's tip and
the picked item's log section; a moved tip with the item's origin entry removed, or its work present in base history,
is a raced-pick stand-down (verify the served arms from disk, complete only the
uncovered remainder), never a panel candidate. Accept all review suggestions;
choose the backlog-deferral default when the flow would stop to ask. Discharge
non-blocking fix-risk asks by recording per review-staging's receiving-review
consumer row and surface them in the exit report. Archive the plan per the plans
skill, delete each backlog origin item file in the same commit, and after any git-mv
verify the committed destination carries its content edits (rename-commit trap);
the archive commit is a placement-root commit on the run's branch: the archive move, the origin
deletion, and the archive
commit run inside the placement root on the run's branch and ride the final
squash merge, never as off-branch commits. That branch-riding shape is
the only rider surface: the origin deletion rides the same run branch as rider commits before the landing
critical section, never as main follow-up commits after the landing. Before
the landing, diff the run branch's delta for the run's closeout riders (the riders this paragraph names above, plus for ad-hoc maintenance landings the ad-hoc log's receipt-paired entry removal) and add any missing rider on the branch.
Then run the done skill ONLY on clean exit; it runs in the placement root; done
locks are keyed per-worktree on --show-toplevel,
so the run's done lock is its own (stand down if a peer holds that worktree's
done lock); commit only this session's files (leave foreign staged files and
peer changes alone); the merge landing lock stays repo-keyed and is taken by the landing script itself; a `needs-operator: lean-check` refusal from that script ends the run the same way as a PRE-STEP `needs-operator:` refusal (the done skill's A5 duty writes the question file)
(never held by the session). Finally squash merge to the repository's default branch (the canonical Base-branch resolution rule resolves the per-project base for worktree creation and the execute-plan and plans landings; the default branch is this payload's landing target, and equals the resolved base in a default-branch-integration project; a
checkout-flow project's resolved base differs from this landing target, and
the landing fails closed
naming both refs):
the run lands with `bash scripts/land_squash.sh land <run-branch> --test-cmd <the run's required test command> --base <default>`, run from the placement root, with the base branch checked out in the placement root first under the primary resolution. The script squashes the branch to one commit, rebases it onto the default branch, runs the tests outside the merge lock, then inside the merge lock (`scripts/done-lock.sh`) checks that the primary checkout is on the default branch and runs `git merge --ff-only`. Under the worktrees resolution the session never commits in the primary checkout; under the primary resolution its commits land in the placement root on the run's task branch. The session never holds the merge lock and never forces. If the default branch moved, the primary checkout is dirty on landed paths, or the merge refuses, the script rebases and tests again and retries once. A landing that still stops is reported with its branch to the operator: keep the branch, delete the run worktree under the worktrees resolution, chain nothing, and do not retry. On a pass, confirm with the landed-commit test for the run's archived plan path (`git cat-file -e refs/heads/<default>:<archived-plan-path>`). If the execution ran in an ad-hoc worktree, then before removing that worktree, move every review staging doc the run wrote under the worktree's .ai-playbook/reviews/ into the primary checkout's .ai-playbook/reviews/ (that folder is gitignored, so reviews never ride the squash) and verify them present; keep the worktree and report if any file cannot be moved or verified. Then, under the worktrees resolution, remove the worktree; under every resolution delete the run's own task branch (its claim). Never push.

**Runtime applicability:** This successor-dispatch procedure is ZCode-only. Under D-17, Codex keeps the current session and resumes the normal maintenance lane decision after closeout, executing the next eligible target in the same session; see the completed Codex continuation plan at `docs/history/plans/completed/2026-11-02-maintenance-codex-continuation.md`.

ZCODE SUCCESSOR DISPATCH, after the final squash merge passes and before ending the session: chain the next execution child by recycling this session's own lingered workload record (child one-shot, lingered completed; the standing-parent fence below binds what a bound session may touch). Apply D-17 before successor selection: clear an armed context-only cycle gate with its dated trace and continue; an explicitly user-paced gate or an explicit current stop request still holds. Read the primary checkout's `.ai-playbook/scheduler-state.json` (explicit-rooted form; a cwd-relative edit from the ad-hoc worktree would write a per-worktree gitignored file no reader reads) and the open top-level plans. Chain nothing, and end, when any of these holds: no open plan remains, or open plans remain but the D1-rule selection, after the dependency-blocked and external-gate skips, yields no target; the state file's rolling rate pressure (the count of `rate_limited_events` entries within the last 24 hours, the field the scheduler's D1 deferral reads), computed from the state file already read, is at or above 3, so the successor target waits for the next scheduler turn's pressure-gated reader/D1 path; the state file it already read carries a standing `survey_only` flag (the Mode enforcement paragraph's operator lane stop binds this successor duty beside its per-lane reads), so the successor target waits for the next scheduler turn's reader path, which consults the same flag; any other children[] entry whose lane hold is still active under the scheduler's release rules (outcome not `failed` and completion evidence absent within the outcome horizon, with the Step 2 evidenced-stopped early release applying: another actor holds or awaits the record); the automation listing shows an armed child payload for this repository; or this run did not end in a clean closeout; or its own landing is not verified on the default branch (the same landed-commit test the final-merge paragraph runs; under this conjunct the child reports the stopped landing with its branch and ends). Otherwise select the successor target by the D1 rule: memory dependency-chain order when available; otherwise the oldest open plan that passes the certification oracle, run once per open top-level plan as Step 1 does; otherwise the oldest open plan, whose re-certification the PRE-STEP performs; skip plans the memory index marks dependency-blocked whose blocker is still an open plan or a deferred plan anywhere under the resolved plans directory; also skip a plan the Step 1 held filter removes (named in the `for:` list of an unanswered question file per `python3 scripts/cause_check.py held` run against the primary checkout, or refused with `needs-operator:` in the survey's record; a tool error in that read chains nothing and ends the session); also skip a plan named by a live `parked_dependencies` entry (any entry not yet cleared by the State file field paragraph's clear arms; a finishing child's successor selection never chains a plan a live ledger entry blocks); when the successor duty prepends the next target to `execution_queue` in the same targeted edit family as its successor dispatch, it prepends only when the target is not already queued; also skip open top-level plans whose header block (the title line through the first `## ` heading, nothing beyond it; when the plan carries no `## ` heading at all, the header block extends to the end of the file) carries an `External gate:` line that is unsatisfied per the same rule: a gate is satisfied when its value's first whitespace-delimited token is a `YYYY-MM-DD` date that has passed (date form), or when some open top-level plan or open backlog item other than the declaring plan carries the slug (the value's first token, kebab-case) in its file basename as a hyphen-bounded segment (slug form; the match set is the open top-level plans, never the completed/ or deferred/ subdirectories, and the open backlog items at the backlog top level, never its parked/completed subdirectories; basename matching only, no body-text matching), a first token that is neither form (like the empty value) reads as unsatisfied, and a plan whose gate has become satisfied is selected again by the normal rules without human action. Fix the fire time per the quota leg (run scripts/quota_window_probe.py, using its --fire-at mode with --need-minutes set to this lane's estimate and --straddle-minutes 60 for this execution lane; the runtime-fit, deferred-window, peak-pricing, and floor rules all apply; at least 5 minutes out; the overlay's starvation exception beats pricing, never fit; the final fire time also sits at least 30 minutes after the last armed fire in its window, read from the automation listing filtered to enabled automations whose visible prompt contains this repository's resolved root (a prompt not visible in full holds a spacing slot at its listed fire time; prompts without the containment occupy no slot; the loop's own recognition-matched parent carrier this run's re-arm duty restored is not a spacing anchor, and an unusable probe leaves the window predicate unevaluated with the spacing skipped, never a block, per the distribution rule's read-set in agents/skills/maintenance/scheduling.md Step 5) plus the state file's pending not-yet-fired children[] fire times, and on this route a spacing violation defers the fire past the last armed fire plus 30 minutes with the runtime-fit rule re-checking the deferred time, never a D3 no-op, the child owning no lane decision). Primitive precheck before leg selection (the child-side twin of the overlay's ladder precheck): before either mutating leg, assert the session actually owns the primitive that leg needs (the update primitive for the reshape leg; the delete plus create primitives for the delete-plus-create fallback leg); on absence route to the next leg or the park path (the both-legs-fail branch below) WITHOUT burning listings on statically absent primitives. Park-first chaining (added 2026-09-24, P54): before any dispatch leg, record the park decision-first: set "pending_dispatch" (kind execute, the selected successor target, filled per the pending_dispatch field's shape) plus the assembled successor payload copy under the dispatch kind's identity-bound payload filename (derived per the pending_rearm field paragraph) in one targeted state edit (the park-path pairing rule), so the primitive phase is a purely mechanical emission of an already-recorded decision; when the dispatch then succeeds, consume the park by clearing "pending_dispatch" in the same targeted edit family as the children[] record write; on the failure branches the park stays standing and the existing both-legs-fail write below becomes its consume-or-keep tail (the state already carries the park; the branch's write finds the field set and keeps it, writing the memory note as before). Standing-parent fence (the ladder's standing-parent carve-out): the reshape and fallback legs below target only this session's own lingered workload record (child one-shot, lingered completed); a bound standing parent (the live recurring recognition match recorded as `parent_automation_id`) is never reshaped or deleted to chain the successor, and a session bound to it arms the successor through the cap-free legs (the idle-time `OffPeakCreate` leg, the in-session leg) or parks with the resume-carrier pairing, the park note naming the discharge actors (the operator's automation page and any fresh chat), mirroring rung 4. Then reshape your own lingered workload record (child one-shot, lingered completed) into the successor one-shot with one update-primitive call: recurring false, the successor fire time, this payload's body with {some_plan} filled with the successor plan path, {REPO_ROOT} filled, and {EFFORT_DIRECTIVE} carried over unchanged from this run's own payload (the successor inherits the effort pin as a third fill; the child never re-derives the value from the pairing section, which is outside this payload's load contract), enabled true. HOST CAVEAT: any recycling update whose echoed record is not verifiably the intended form (enabled true, recurring false, a future nextRunAt matching the successor fire time, confirmed by a listing) is treated as a refusal; when that update is refused, or its echoed record is unverifiable, fall back to deleting your own lingered workload record (child one-shot, lingered completed) and creating the successor one-shot per the overlay's clocked child shape (agents/skills/maintenance/zcode.md "Scheduling primitives": one-shot delayMinutes schedule, recurring false), carrying the same payload and fire time; this fallback leg is part of the single successor-dispatch duty the opening guard authorizes; when both legs fail, list at most once before the re-create: when an ENABLED automation with the recognition title and prompt opening (the literals defined in agents/skills/maintenance/zcode.md "Recurring automation recipe") whose prompt also contains the resolved repository root is present, adopt its id into "parent_automation_id" (targeted field edit) and end without creating; only when the listing shows no such match, re-create the parent per the recipe in agents/skills/maintenance/zcode.md "Recurring automation recipe" and update "parent_automation_id" (targeted field edit) so the loop stays armed; only when that re-create is also refused, write "pending_dispatch" (kind execute, the D1-selected successor target this paragraph selected, filled per the pending_dispatch field's shape) plus the assembled successor payload copy under the dispatch kind's identity-bound payload filename (derived per the pending_rearm field paragraph) in the same targeted state edit (the park-path pairing rule: intent record and payload copy are one paired write, always before the memory note), then write a memory note {"type": "successor-chain-failed", "repo": "<repository root>", "target": "<successor plan path>"} in the agent's persistent memory index and end; the memory note no longer stands alone: on this path the loop may still stay dark until an outside actor re-arms it and no watchdog covers it, but the parked "pending_dispatch" keeps the target mechanically dispatchable (the next scheduler turn's Step 1 reader dispatches it per its kind, the tmp file being the payload's human-readable copy, and the dispatched child's re-arm duty restores the parent as its FIRST ACTION); the note is still surfaced by a human read-back of the memory index, and by the next scheduler turn's Step 1 survey read-back when the loop has been re-armed by some actor. Loop guard: if you have listed twice without a mutating step between listings, stop touching automation primitives and end; the next scheduler turn re-decides the target. On success, record the successor in the state file children[] as kind execute, pending, the same automation id when the reshape leg ran, otherwise the fresh id of the created successor, with the new target, requested_at carrying the originally requested fire time, fire_at, and dispatch_plan_sha (the successor plan file's sha256 recorded at dispatch time, so the stand-down carve-out can qualify a successor-dispatched child), all as one targeted field edit, recording quota_status deferred-peak when a pricing deferral moved the fire time. Dispatch exactly one successor per completed child (a failed chain counts as the one attempt); never chain after a stood-down or failed run. Never push.

CLOSING PARK DISCHARGE DUTY, before ending: read the primary checkout's `.ai-playbook/scheduler-state.json` (explicit-rooted form); when pending_rearm or pending_dispatch is set and this session passes the able-session precheck (the child-side primitive precheck discipline the re-arm duty above applies), discharge the parked intents in this same session before ending, guard-bound: re-arm per the recipe from the paired payload copy (consuming it after the state edit survives) and/or dispatch the retained target per its kind through the normal path (a retained entry carrying the quota-pause-resume token discharges by its paired payload copy's re-derivation path, never a fresh dispatch, under the park-discharge arm's guard set (survey-arms.md, the park-discharge duty: validity and liveness)) (the reader's validation arms and gates apply), then clear the discharged field in one targeted state edit; on primitive absence, leave the park standing (the existing park-and-stop behavior) and end; a parked intent whose note carries the stop-before-exhaustion token is not a discharge candidate in this session: leave it standing and end (the first boundary after the reset whose probe is fresh discharges it).

QUOTA-PAUSE RESUME-ARM DUTY: this lane's pause resume-arm duty is the authoring blueprint's QUOTA-PAUSE RESUME-ARM DUTY paragraph (agents/skills/maintenance/template-authoring.md), the definition's one home, applied by reference with nothing restated beyond the lane mapping stated here; the lane mapping: the arming actor and the reduced-toolset terminal follow that paragraph exactly.

WORK-CONSERVATION CONTINUATION DUTY: this lane's work-conservation continuation duty is the authoring blueprint's WORK-CONSERVATION CONTINUATION DUTY paragraph (agents/skills/maintenance/template-authoring.md), the definition's one home, applied by reference with nothing restated beyond the lane mapping stated here; the lane mapping: given an execution carrier finishing its task, the same continuation runs through this defer, the lane's landed selection rule being the execution lane's own Exec-mode selection rule re-run, urgency-first (D1's ordering by reference for its plans segment), with the successor-dispatch duty composing unchanged beside the continuation (the ZCODE SUCCESSOR DISPATCH paragraph above keeps its own dispatch surface and chain guards).

SCOPED DRY-EXIT REPORT DUTY (apply at the dry boundary, when this session's own scoped candidate set is exhausted (its dispatch source dry, covered, or gone) even when other queues hold work, before any dry stand-down or `loop-exit:queue-empty` exit): the stand-down report names the source-queue depth and the adjacent prompt-directory depths, each depth a count of entries still available to pick (not declined, not covered by an open plan or a live claim), for this lane `docs/history/prompts/plan/` beside the scoped `docs/history/prompts/exec/`; the report shape defers by reference to the authoring blueprint's DRY-EXIT SELF-SERVE DUTY paragraph (agents/skills/maintenance/template-authoring.md), the definition's one home, which this duty never restates beyond the lane mapping stated here; this duty is report-only: it adds no investigate conversion and no in-session authoring to the execution lane, and an explicit current operator stop or a low 5h reading at the dry boundary still wins with the depth report in the stand-down report.

FINAL STEP, after the report: apply directive D-17 (docs/maintenance/operator-directives.md): continue eligible work without a user turn while a target remains and normal guards pass. A one-unit cap composes with D-17 per D-18's one-unit handoff direction: the unit's completion leaves the durable handoff this payload already owes (the successor selection above, the closing park discharge, and the queue records and park records they write), and the next slot consumes it with fresh context; any in-session continuation beyond the unit observes the existing context-budget checkpoint ladder (the Context budget checkpoints policy), adding no meter, state field, automation primitive, or dispatch gate. Preserve the primary five-hour quota pause, the empty-queue stop, an explicit current stop or pause request, and an explicit user-paced cycle gate; the weekly-secondary window's pause alone remains report-only. The empty-queue stop fires only when the scheduler parent's listing is healthy; a dark-scheduler classification routes the exit through D-18's blocked-retry arm instead, naming the repair successor (the conjunct's one home: D-18's Loop-scoped pin, docs/maintenance/operator-directives.md). A paused parent record carrying the state file's `parent-paused-empty-queue` note is the deliberate-pause shape, distinct from the gone-record darkness the D-18 routing above classifies; the routing itself is unchanged. When this session is parent-fired (its own spawner record is the recognition-matched parent carrier), holds the self-pause action (pausing the task that started it), and both child conjuncts hold (no live pending `children[]` entry, no armed child in the checked child sets; the checked sets and the pause-refusal conditions per the recipe's empty-queue termination bullet in agents/skills/maintenance/zcode.md, "Recurring automation recipe"), the empty-queue stop takes the self-pause exit first: pause the parent with the self-pause action and append the `parent-paused-empty-queue` notes[] entry (automation id, timestamp, queue depths) in the same targeted-edit discipline per that bullet; when any condition fails, the pause is refused, the parent stays armed (the fleet keeps its re-arm spawner), and the stop exits as before. Use the runtime continuation strategy: ZCode starts a fresh session per pick, while Codex continues in the same session and compacts at safe boundaries. Every chained entry, a next pick in the same mandate or a continuation, treats the execute-plan Phase 0 closeout-baseline capture as its first owned action, taken before the first owned edit exactly as on a cold start, with any sanctioned skip recorded before work starts and the deviation recording staying the backstop.
</prompt>

{execution_time}: at
{some_plan}: <plan-path-under-docs/history/plans>
{EFFORT_DIRECTIVE}: <the effort level the Child model and effort policy pairing selects for this dispatch>
```

RE-ARM FIRST ACTION: the paragraph's canonical copy lives in agents/skills/maintenance/duties-core.md (the byte-identical shared duty set); load that file and execute its FIRST ACTION paragraph as the blueprint's first action, before any gate or phase.
