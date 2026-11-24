---
worth: yes
reason: the questions folder holds 14 answered files (6 fully served past value) and 6 open files, 5 of them with dead or wrong members; each needs a dispose, prune, or confirm adjudication before the disposal fix re-baselines the folder
where: docs/history/questions/README.md
added: 2026-11-28
seen: 1
level: cause
---
# Backlog: adjudicate the standing question-file residue: 14 answered files, 5 open files with dead or wrong members

- **Skill/step:** the question lifecycle (`docs/history/questions/README.md`) over
  `docs/history/questions/*.md`; disposal arms per the Question-file closeout duty
  (`agents/skills/plans/plan-lifecycle.md`)

## Observed versus expected

Observed (census 2026-11-28; answer state per `cause_check.py digest` and the files' `answer:`
fields; member liveness tested on disk): 20 question files stand; 14 are answered, 6 are open.
Expected: the folder holds only files whose value is still unserved (open decisions or live
members), per the lifecycle's own deletion rule. Every file below needs exactly one adjudication:
dispose with the answer preserved in a durable home, prune dead members and keep, or confirm.

1. Dispose (fully served, every member dead):
   `2026-11-23-quota-pause-self-resume.md`, `2026-11-24-investigate-emission-alignment.md`,
   `2026-11-24-orphan-plan-claim-branch-recovery.md`,
   `2026-11-24-scoped-dry-exit-adjacent-queue-report.md`,
   `2026-11-25-carrier-handoff-and-question-guard.md`,
   `2026-11-26-direct-fix-and-question-routes-search-open-plans.md`.
2. Served, but the answer carries a live dated trigger: `2026-11-24-fire-outcome-script-recurrence.md`
   (6 dead members; the 30-day redesign trigger in the answer runs to about 2026-12-25). Prune the
   dead members and record the trigger in a durable home before any delete.
3. Waiting on live members (keep; re-verify each member):
   `2026-11-23-authoring-blueprint-disposal.md`, `2026-11-23-lessons-corpus-drift-remediation.md`,
   `2026-11-24-same-slot-carrier-stacking.md`, `2026-11-24-harvest-session-digest-recipe.md` (its
   plan member is the in-flight session-rem-skill plan),
   `2026-11-25-indefinite-operation-emission-retention.md` (one row member open),
   `2026-11-26-friction-audit-log-phase-memory-shape.md` (open sub-choice in the answer; one member
   is an anticipated plan path not yet authored, which is forward-looking, not dead).
4. Sanctioned retention: `2026-11-23-lessons-corpus-consumption.md` (empty `for:` list; the
   operator's answer keeps the reading-path choice open; confirmed by the 2026-11-24 disposal plan).
5. Open with dead or wrong members:
   `2026-11-26-execute-plan-twin-alias-adjudication-recurrence.md`,
   `2026-11-26-investigate-stage2-seen-span-recurrence.md`,
   `2026-11-27-required-suite-retry-clean-scratch-lean-growth.md`,
   `2026-11-28-done-skill-recurrence-adjudication.md` (members deleted by decline commits while
   pending, the shape the pending-targets sentence in
   `agents/skills/root-cause/question-standard.md` now regulates: the file stays the decision home
   until answered); `2026-11-26-run-placement-plan-surface-lean-check-adjudication.md` (member names
   `docs/history/plans/completed/2026-11-24-run-placement-must-honor-project-policy.md`, a wrong
   path: the plan stands active without the `completed/` segment at
   `docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md`, so the
   answered-question readiness hold never binds that plan until the member is corrected).
6. Healthy open, confirm: `2026-11-28-governor-constrained-lean-check-fourth-file.md` (live plan
   member).

## Suggested fix (this change)

Run the per-file adjudication as one sweep: dispose group 1 through the duty's durable-answer arms
(a disposition section on the consuming archived plan where one exists, else the deleting commit
message quoting the answer verbatim); in group 2 prune the dead members and give the fire-outcome
trigger a durable home in the same change; in groups 3 and 4 change nothing but re-verify every
live member against disk; in group 5 correct the run-placement member path and leave the
decline-consumed members standing until their answers arrive; confirm group 6. After the sweep run
`python3 scripts/cause_check.py lint-question` on every retained file and `python3
scripts/cause_check.py digest --repo .`, plus the hygiene scan over the changed set. The systemic
regrowth stopper is the companion row
`docs/history/backlog/2026-11-28-question-file-disposal-condition-never-fires.md`; the ordering
(machinery first or sweep first) is a plans-lane decision.

## Why it keeps happening

Same cause chain as the companion row: the disposal condition never fires outside a plan archive,
so every consumed member leaves its question file standing. This row is the standing residue; the
companion row is the regrowth stopper.
