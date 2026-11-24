---
worth: yes
reason: 14 of the 20 question files stand answered, 6 of them fully served with only dead for-list members, because the disposal duty's delete-when-the-list-is-empty condition is unreachable from the flows that consume members
where: agents/skills/plans/plan-lifecycle.md
added: 2026-11-28
seen: 5
level: cause
---
# Backlog: the question-file disposal condition never fires when the for-list members are consumed outside a plan archive

- **Skill/step:** the Question-file closeout duty (`agents/skills/plans/plan-lifecycle.md`) and its only trigger, the Phase 4 archive leg (`agents/skills/execute-plan/archive-and-cleanup.md`); the question lifecycle rule 5 (`docs/history/questions/README.md`)

## Observed versus expected

Observed (census 2026-11-28): `docs/history/questions/` holds 20 question files; 14 carry a
non-empty `answer:` (the `cause_check.py digest` open set is 6). Six of the 14 are fully served
with every `for:` member dead on disk, standing 2 to 4 days past their value:
`2026-11-23-quota-pause-self-resume.md`, `2026-11-24-investigate-emission-alignment.md`,
`2026-11-24-orphan-plan-claim-branch-recovery.md`,
`2026-11-24-scoped-dry-exit-adjacent-queue-report.md`,
`2026-11-25-carrier-handoff-and-question-guard.md`,
`2026-11-26-direct-fix-and-question-routes-search-open-plans.md`.

Witness of the mechanism, commit 5894df8c1 (2026-11-28 04:47): the landing archived the
question-guard plan and executed the closeout duty faithfully (it removed the plan path from the
question file's `for:` list and appended the `## Disposition of question file` section), and in the
same commit deleted the two backlog rows the file names. The list kept two members, now dead; the
delete-when-empty test never reads empty; the answered file stands. The same flows put dead members
into four open files (`2026-11-26-execute-plan-twin-alias-adjudication-recurrence.md`,
`2026-11-26-investigate-stage2-seen-span-recurrence.md`,
`2026-11-27-required-suite-retry-clean-scratch-lean-growth.md`,
`2026-11-28-done-skill-recurrence-adjudication.md`; their decline commits 2026-11-26 to
2026-11-28 00:21 predate the pending-targets sentence landed in
`agents/skills/root-cause/question-standard.md` at 04:47), and
`2026-11-26-run-placement-plan-surface-lean-check-adjudication.md` names its plan through a wrong
path (a `completed/` prefix on a plan that still stands active at
`docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md`, so the answered-question
readiness check never binds that plan).

Expected: a question file leaves `docs/history/questions/` when its value is served: the answer
recorded verbatim in a durable home, no live member left in the `for:` list, the file deleted by
the stream that consumed the last live member.

## Why it keeps happening

Why chain: the closeout duty fires only inside a plan archive (symptom); `for:` members are
consumed by flows that run no closeout: landing commits deleting covered origin rows, decline
commits deleting routed rows and entries, dispatch-entry consumption after authoring or execution,
and archive renames or wrong paths the list never notices (mechanism); the duty's one home carries
no dead-member prune, so once a dead member joins a list the empty test can never pass and no flow
ever revisits the file again (cause). Two amplifiers: the surface-join rule (later work on the same
surface joins the `for:` list) re-arms answered files (`2026-11-24-fire-outcome-script-recurrence.md`
grew to 6 members, all now dead), and `cause_check.py digest` prints only unanswered files, so
answered residue is invisible to every survey and cleanup duty.

Recurrence note: `seen` for this `where:` path is 5, but no open row at this path shares this cause.
The landed 2026-11-24 disposal-duty row is completed and deleted; the only open question-lifecycle
row (`docs/history/backlog/2026-11-24-answered-question-dispatch-restoration.md`) owns the
different answer-to-dispatch restoration cause. This row is filed at cause level per the recurrence
rule.

## Suggested fix (for the plans lane to shape)

1. Add the dead-member prune to the closeout duty's one home: prune `for:` members that no longer
   exist on disk before the empty test. The 2026-11-24 sweep performed this prune as a one-time
   task (its Task 3); the duty never gained the step. This closes a gap in the duty family the
   operator answer on `docs/history/questions/2026-11-24-question-file-disposal-regrowth-arm.md`
   already approved ("Sweep + checklist leg").
2. Give the answer-recording stream a disposal step: after recording an operator answer, prune dead
   members and delete the file when no live member remains and the answer records no open sub-choice
   and no dated trigger, preserving the answer verbatim in the duty's durable homes (the disposition
   section on the consuming archived plan, or the deleting commit message). The retained
   `2026-11-23-lessons-corpus-consumption.md` and the fire-outcome 30-day trigger are the precedents
   the step must respect.
3. Extend `cause_check.py digest` to print answered-but-present files with dead-member counts, so
   surveys see the residue class at all.
4. Scope the surface-join rule to unanswered files, so an answered file stops absorbing new surface
   rows.

Machinery admission note: arm 1 extends existing, operator-approved machinery; arms 2 to 4 are net
growth and need the admission witness or an operator answer at plan time. Not fixed now: the
operator asked for capture and investigation; the fix is plans-lane work. Companion census row:
`docs/history/backlog/2026-11-28-answered-question-residue-census-adjudication.md`.
