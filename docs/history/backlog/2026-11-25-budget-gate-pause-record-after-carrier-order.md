---
worth: yes
reason: the plans Budget gate orders its pause protocol carrier before its record, so a turn that ends right after the resume automation is created leaves no budget_pause record for the resume path to reconcile
where: agents/skills/plans/budget-gate.md
added: 2026-11-25
seen: 3
level: cause
---
# Backlog: the plans Budget gate appends its pause record after arming the carrier, so an interrupted pause leaves the resume with nothing to reconcile

- **Skill/step:** steps 3 and 4 of the pause protocol in the Budget gate (`agents/skills/plans/budget-gate.md`, the list under "On `pause`, run the pause protocol")

## Observed versus expected

Observed (2026-11-25, playbook repo, an interactive plan-authoring session): the probe said pause at 98 percent used; the session kept the guard flag armed and created its one-shot resume automation, then its turn ended. The `budget_pause` record that step 4 appends to `{tmp_dir}/plan-requirements-<slug>.md` was never written. The resume prompt described the record as present; the resumed session found none two hours later and reconstructed it from inherited history, which an automation-born session normally lacks.

Expected: the durable record exists before the carrier is created, so an interruption after the creation still leaves the runtime, reset time, thresholds, next step, and the carrier's identity on disk for the resume path to read.

## Why it keeps happening

Why chain: the resume path had to reconstruct its own record (symptom); the protocol lists the record append last (mechanism); the record is framed as the log of a completed step rather than as the state the resume depends on, so nothing forces it ahead of the step that can end the turn (cause).

## Suggested direction

Write the record first with `resume_scheduled: no`, the manual-resume value the gate already defines, then update that line to `yes` with the carrier's identity after step 3 succeeds. An interruption before step 3 then leaves exactly the record the resume path already reconciles by completing the scheduling step. The execute-plan Budget gate section is the canonical home of the shared protocol: give it the same order or state that only the plans module appends the record.
