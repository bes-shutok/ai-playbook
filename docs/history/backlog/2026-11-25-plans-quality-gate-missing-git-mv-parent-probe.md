---
worth: yes
reason: a plan pinned a bare git mv into folders that do not exist and passed two review rounds, the second recorded witness of lesson 495, because neither the plans quality gate nor the review panel names the move probe
where: agents/skills/plans/plan-quality-gate.md
added: 2026-11-25
seen: 6
level: cause
---
# Backlog: the plans quality gate has no step for a prescribed move into a missing folder, so the git mv refusal class reached a certified plan twice

- **Skill/step:** the pre-finalization structural checks of `agents/skills/plans/plan-quality-gate.md` (the list that already holds "Symbol-move patch audit" and "Branch count verification")

## Observed versus expected

Observed (2026-11-25, playbook repo, the session-rem skill plan): Task 1 moved two files with `git mv` into two skill folders that do not exist on the tree; a bare move exits 128 (`destination directory does not exist`, git 2.56.1). Two review rounds, a five-worker panel and a focused round, did not raise it. The plan's learn pass found it through lesson 495 of `docs/maintenance/development_lessons.md`, which records the same class from 2026-11-21, and the correction needed a further verification round after certification.

Expected: a plan that prescribes a move names how the destination folders come to exist, and the authoring checks or the review panel catch a bare move before certification.

## Why it keeps happening

Why chain: the certified plan carried a step that fails on its first run (symptom); neither the authoring checklist nor the panel looked at the move's destination (mechanism); the knowledge lives only in a corpus lesson that no authoring step cites, so it reaches a plan only when a learn pass reads it (cause).

## Suggested direction

Extend the existing "Symbol-move patch audit" bullet rather than adding a duty: a prescribed `git mv` into a folder absent today gets an explicit `mkdir -p` in the same task, with lesson 495 cited. Two witnesses are recorded (2026-11-21 and 2026-11-25); a third turns this row into fix pressure under the recurrence route.
