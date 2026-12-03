---
worth: yes
reason: third witness of lesson 213; a resume order typed into the session that paused started a fresh authoring walk although a sibling session had discharged the park and landed the unit four hours earlier
where: agents/skills/maintenance/survey-arms.md (Parked-intent discharge duty)
added: 2026-12-05
seen: 31
level: cause
---
# A typed resume order starts a fresh walk without re-deriving the paused run's disposition

## Observed versus expected

Expected: a resume order for a paused run first re-derives the run's disposition
from the scheduler state file, and a discharged park stands the resume down.
Observed: on 2026-12-05 the operator typed a resume order into the session that had
paused on a quota stop. The session ran the quota probe and the entry walk, picked
the next entry, and began the placement step. It never read the park's discharge
state.

The park had been discharged four hours earlier by another session, which authored
the mandate's one plan and stopped. The state file showed the park field holding a
different park and a `children[]` note naming the discharge. A host hook failure
stopped the walk before any write.

Source: interactive session 2026-12-05, learn pass over the fired carrier's session.

## Why it keeps happening

Symptom: a session resumes work that another session already finished. Mechanism:
the resume path an operator triggers by typing has no step that reads the park's
discharge state. Cause: the Parked-intent discharge duty covers a park that is
still set, and the authoring pre-work gates check the target entry, not the
mandate. Lesson 213 states the re-derivation rule for a session that executes the
parked artifacts directly. A typed resume order did not read as that case, so the
rule did not fire. The corpus now carries three witnesses in six weeks.

## Cause check

1. **Seen:** 31 for `agents/skills/maintenance/survey-arms.md`, computed with
   `scripts/cause_check.py seen`. Trigger T1 fires.
2. **Level:** cause. The fix puts the re-derivation where the typed resume runs.
3. **Why chain:** the session read the order as a fresh walk (observed: its first
   actions were the quota probe and the walk). No skill step orders a discharge
   check on that path (observed: the duty text covers a park that is still set).
   The lesson's trigger named only the parked-artifact path (observed: lesson 213
   before this capture).
4. **Self-made:** yes. The harness's own park machinery moved the resume to another
   session, and its skill text does not tell the pausing session how to recognize
   that.
5. **Delete option:** none removes the mechanism. No existing sentence causes the
   failure by existing; the missing step is the defect.

## Candidate directions

Suggested fix: the Parked-intent discharge duty names the typed resume order as a
discharge path and binds it to the lesson 213 re-derivation. One sentence, paid by
tightening in the same file.

Rejected direction: rely on the corpus lesson alone. Three witnesses show that a
corpus rule without a step on the path that runs does not prevent the failure.

Not fixed now: the fix edits a duty sentence in a tracked skill surface, so it needs
a plan and a review panel.
