# Backlog: dead authoring carriers strand claim, worktree, and frozen entry past every decay bound, and walks honor the residue as liveness evidence

- **Filed:** 2026-11-22, 24h session-pattern harvest (window 2026-11-21T02:00Z - 2026-11-22T02:00Z)
- **Status:** open
- **Workflow:** backlog
- **Priority:** high
- **Class:** fix-class
- **Origin class:** witnessed strand with no decay duty (three live residues at window close, one blocking a high-urgency entry since 2026-11-19)
- **Skill/step:** `docs/history/backlog/PLAN-PROMPTS.md` Freeze rule; `agents/skills/maintenance/template-authoring.md` (authoring claim cadence, parked-state vocabulary); maintenance walk selection text (raced-(b) liveness read)

Cluster: docs/history/plans/completed/2026-11-19-maintenance-dry-exit-conversion-fall-through.md
Cluster: docs/history/plans/completed/2026-11-19-scheduler-dark-converter-prune-dependency.md
Cluster: docs/history/backlog/2026-11-21-maintenance-resume-carrier-after-time-bounded-lane-blocks.md
Cluster: docs/history/backlog/2026-11-20-clocked-order-launcher-bare-zcode-launchd-path.md

## Observed versus expected

Observed: an authoring session died in a review-panel wait on 2026-11-21T21:10Z; its claim (`docs/tmp/authoring-claims/2026-11-21-machinery-registry-canonical-form-regrowth.md`, `updated: 2026-11-21T21:10:01Z`, `parked-state: none`), its worktree and branch (`ai-playbook-worktrees/authoring/2026-11-21-machinery-registry-canonical-form-regrowth` at b3a02c716, two wip commits carrying the drafted plan), and its frozen PLAN-PROMPTS entry all survived window-close (2026-11-22T02:00Z) untouched: no plan file exists in the plans root, so the freeze rule's reopen condition ("the authoring aborts without a plan file in the plans root") never fires - the plan bytes exist only worktree-side; no walk duty decays a claim whose owning session is dead past the cadence; and the window's night walks (00:35/01:00/01:30 slots) honored the orphaned worktree as live raced-(b) evidence and passed the frozen entry by. A second, older residue: the `maintenance-loop-intake-continuity` entry has stood frozen since 2026-11-19 over claim `docs/tmp/authoring-claims/2026-11-19-authoring-dry-exit-conversion-fall-through.md` (mtime 2026-11-19T12:02Z, three days stale) with no plan file in the plans root - a high-urgency entry undispatchable for three days for the same reason. A fired 21:30Z carrier whose session produced no records still carries a memory-index record describing it as scheduled-not-executed. Expected: a residue whose owning session is dead past the cadence gets a recorded disposition (freeze cleared per the existing reopen semantics or the claim marked dead per the template's parked-state vocabulary, worktree-only plan bytes rescued or discarded per the authoring-checkpoint rules, stale downstream record corrected), and walks stop citing dead residue as liveness evidence.

## Mechanism

Provider kills during panel waits strand the authoring quartet (claim, worktree, branch, frozen entry). The freeze rule's reopen condition reads only the plans root, so worktree-only plan bytes keep the freeze standing forever; the claim cadence bound detects staleness but no duty disposes of the detection; the walk's raced-(b) read treats any live-looking worktree as a takeover witness without a session-liveness cross-check; and no owner corrects a dead carrier's memory record.

## Expected

A maintenance walk (or the G1a discovery arm it already runs) that meets a claim/worktree past the cadence with no live owning session records the decay in the same walk: clear the frozen entry's mark under the existing reopen semantics, disposition the worktree-only plan bytes explicitly, and correct or annotate the dead carrier's memory record; the walk then treats the entry as dispatchable. No new machinery: detection exists (cadence bound), the vocabulary exists (parked-state), the reopen semantics exist (freeze rule).

## Suggested correction

Extend the Freeze rule's reopen condition with a stale-claim arm (claim past cadence plus no live owning session, verified the way the existing G1a discovery arm verifies liveness), and add the walk-time decay step to the maintenance walk selection text, reusing the template's parked-state vocabulary for the claim and the authoring-checkpoint rules for worktree-only plan bytes. The resume-watcher arm (non-quota wait deaths currently have no watcher; the budget watcher's launcher defect is separately owned) prices as a companion arm in the same plan.

## Evidence

- Stranded quartet verified at window close: claim file mtime 2026-11-21T21:10:01Z with `parked-state: none`; worktree at b3a02c716 on branch `authoring/2026-11-21-machinery-registry-canonical-form-regrowth` (`wip: add validation preamble...`); no `machinery-registry-canonical-form-regrowth` plan in `docs/history/plans/`; entry frozen on main since fdfe2722a (2026-11-21T21:01Z).
- Three-day freeze with its covering work already landed: `maintenance-loop-intake-continuity` frozen line dated 2026-11-19 naming claim `2026-11-19-authoring-dry-exit-conversion-fall-through.md` (mtime 2026-11-19T12:02:21Z); the entry's two origin rows are deleted-covered by executed plans (`docs/history/plans/completed/2026-11-19-maintenance-dry-exit-conversion-fall-through.md`, landing 4918f288a; `docs/history/plans/completed/2026-11-19-scheduler-dark-converter-prune-dependency.md`, landing 51d5e3e29) - so the entry is simultaneously prune-eligible (its plan files exist as completed twins) and still marked frozen over a dead claim, a residue shape no walk leg touches because walks skip frozen entries without re-checking the prune condition.
- Night walks honoring the orphaned worktree: the 2026-11-22 00:35-01:30 authoring walks each recorded the machinery-registry entry unavailable via the live worktree witness.
- Wait-death witnesses across the window: sessions killed mid panel wait needing manual operator resumes (twice in one authoring run, once in another, once in an execute-lane r2 wait); the 19:34 triple-twin slot produced one dead session and the stranded quartet above.

## Rejected alternatives

- Automatic cron-driven deletion of stale claims/worktrees: rejected - destructive automation needs more than this strand record; the walk-time duty disposes with judgment and leaves an audit trail (evidence basis: this row's Evidence section; the worktree-collision incident class in the session-friction memory corpus).
- Lowering the claim cadence bound alone: rejected - the three-day intake-continuity freeze shows detection without a disposition duty changes nothing (evidence basis: the freeze rule's existing one-cadence staleness bound in `docs/history/backlog/PLAN-PROMPTS.md`; this row's second residue).
- A blocking gate refusing landings while any frozen entry exceeds an age bound: rejected under the machinery admission protocol - no witnessed incident of a harmful decay, only of non-decay; the cost lands on unrelated landings (evidence basis: the repository guidelines' Machinery admission protocol section).
- Treat memory-record staleness as out of scope: rejected - the stale record actively misinformed the window's classification of that carrier's fate; the sweep already touches the session state, so the correction is one step (evidence basis: this row's third residue).
