---
asked: 2026-11-28
for:
  - docs/history/backlog/2026-11-29-strand-detector-misses-untracked-claim-strands.md
  - docs/history/plans/2026-11-29-strand-detector-untracked-claim-strands.md
  - docs/history/backlog/2026-11-29-claim-held-dry-pick-idles-until-parent-cadence.md
  - docs/history/plans/2026-11-29-claim-held-dry-pick-window-conservation.md
  - docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md
answer: "Indefinite operation approved (2026-11-28, interactive, Option 1): the operator directed that maintenance work indefinitely, until no tasks remain or the five-hour limit, scheduling the continuation right after the limit, while pointing at the overnight idle window; carrier mandates become work-conserving behind explicit operator caps, a wall arms the reset-anchored successor, and silent strand death gains the observer-side detector."
---
# Question: How should carrier mandates spend leftover quota: work-conserving sessions with reset-anchored wall successors, or unit-capped one-shots?

## Options

1. **Approve work-conserving mandates plus the strand detector (recommended).** The blueprints gain the continuation duty (keep taking units while the eligible set, the quota probe, and the standing guards allow; explicit operator caps stay hard boundaries), a wall arms the reset-anchored successor, and the survey gains the session-liveness cross-check that turns a silently dead strand into a dispatch; the cost is new duty text on harness-internal surfaces, admitted by this answer.
2. **Scheduler-side conservation only.** The carrier payloads stay unit-capped; the survey dispatches follow-up units when a one-shot completes early and detects dead strands the same way; the cost is that the fix stays hostage to the Armed-arm spacing holds that already kept the survey from dispatching during the witnessed window.
3. **Keep the status quo.** Unit-capped one-shots and manual resumes stay; the cost is the witnessed pattern repeating: one unit per slot, dead strands waiting hours, and a carrier fleet armed every night to cover one.

## What happened

- Night of 2026-11-27/28, two full quota windows: five operator-armed one-shot carriers ran and each converted its slot into at most one unit; the 01:15Z author pass ended with zero units on an overlap skip; the survey turns at 22:15Z and 00:15Z dispatched nothing under the spacing holds with four eligible plans recorded and quota probes reading fresh.
- 04:04Z to 08:23Z: the session-rem strand sat dead after its review workers failed on the wall; the survey turns at 04:15Z and 06:15Z worked around it without resuming it; resume came by an ad-hoc probe roughly four hours late, the second witness of the silent-death class after the 2026-11-23 startup death.
- 2026-11-28: `scripts/cause_check.py` measures 31 touching records in 60 days on `agents/skills/maintenance/template-authoring.md` and 4 on `agents/skills/maintenance/zcode-dispatch-ladder.md`, so the recurrence rule applies to both rows and this question replaces the fix authoring.
- Machinery admission: both arms add duty text to harness-internal surfaces whose witnesses are this repository's own idle windows; the operator's live answer to this question is the recorded net-growth approval, and three sibling entries were declined on 2026-11-27 for exactly this missing-witness shape.

## Why it matters

The five-hour windows are the fleet's whole fuel budget: a mandate that spends one unit per slot, plus a death shape no detector covers, means the operator arms a carrier fleet every night to get a fraction of the available work done and then resumes the walled strands by hand. Both gaps also sit directly under the indefinite-operation mandates the landed loop-parent backbone already declares.

## What I tried

The cause pass: symptom, carriers idle with quota remaining and a dead strand waits for a human; mechanism, the payload unit cap is a terminal stop boundary and every continuation duty executes on the dying session's own path; cause, the cap shape was built for twin deconfliction and inherited as the default mandate, while the self-resume arm assumed the pausing session can still run its pause code. Level: cause. The fix adds duty text and an observer-side probe, so it is not lean; the recurrence trigger fires first (31 and 4 records in 60 days) and the recurrence rule replaces the fix authoring with this question. Survey-side conservation alone was priced and rejected as the recommended shape: the survey's own spacing holds held four eligible plans back during the witnessed window.

## Examples

- Option 1 after: a 01:15Z-style author pass overlap-skips the sole entry, re-runs its selection, finds the lane dry, and ends on a recorded dry pass instead of burning a slot on one skip; a carrier that lands its unit with two hours of window left takes the next eligible unit; a strand killed at the wall is dispatched for resume by the next survey turn after the reset.
- Option 2 after: the same detection and follow-up dispatch exist, but only the survey can exercise them, inside the spacing holds.
- Option 3 after: the next wall death repeats the four-hour manual gap.

## Words used

- `agents/skills/maintenance/template-authoring.md`: the authoring blueprint, where the continuation duty's definition home lives.
- `agents/skills/maintenance/template-execution.md`: the execution blueprint that defers the same duty.
- `agents/skills/maintenance/zcode-dispatch-ladder.md`: the dispatch ladder file whose rungs and survey probes the strand detector extends.
- `docs/history/plans/completed/2026-11-24-quota-pause-self-resume-arm-completed.md`: the landed plan that put the pause-side resume duties in place.
- `docs/history/backlog/2026-11-24-carrier-fire-failure-silent-gap.md`: the open row for the first silent-death witness.
- `.ai-playbook/scheduler-state.json`: the scheduler state file whose turn notes and children rows carry the witnessed window.
- `scripts/cause_check.py`: the counter script that reports seen and lints questions.
- reset-anchored successor: the one-shot armed at the quota reset time plus the standing margin, named by the landed self-resume arm.
- Armed-arm spacing hold: the survey guard that binds a lane while any armed child automation fires within five hours of the proposed slot.
- work-conserving mandate: a carrier mandate that keeps taking units from its lane's urgency-ordered selection until a stop condition, with an explicit operator cap still ending the session.
- strand: one carrier session's in-flight execution, its claim, and its worktree, read together.
- recurrence rule: the rule that asks a question instead of landing another fix when a surface has three or more touching records in 60 days.
- seen: the touching-record count reported for a surface over 60 days.
