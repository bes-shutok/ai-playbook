---
worth: yes
reason: the single-valued pending_dispatch park loses intents when a second discharging actor needs to park a different target - the successor-chain terminal rung orders writing pending_dispatch plus its payload copy, but the field already holding a foreign actor's live park forces a choice between discarding that older owner-recorded intent and leaving the new target without any mechanically dispatchable record (the memory-note-only shape the loop's own records call insufficient); today both discharges that hit this shape defaulted to leaving the foreign park and demoting the new intent to a memory note, so dispatchability now rests on D1 re-derivation alone.
where: agents/skills/maintenance/zcode.md

Also touched: the pending_dispatch field contract in .ai-playbook/scheduler-state.json (gitignored state), the ZCode successor dispatch's both-legs-fail branch, the closing park discharge duty.
added: 2026-11-24
seen: 1
level: defect
---

Witnessed 2026-11-24 (playbook repo, one interactive payload-driven execution run's ending block): two parks stood when the run completed (pending_rearm from the 15:26Z scheduler turn's loop-guard stop, pending_dispatch kind audit weekly-skill-review decided 15:41Z). The run's own closing duties then needed the same field twice more - the successor chain's terminal rung (create primitives statically absent in the session toolset) and implicitly any later discharging actor - and the successor target (docs/history/plans/2026-11-24-em-dash-policy-residue-operative-sweep.md, selected by D1 over three oracle-passing candidates) could not be parked without overwriting the scheduler turn's audit park, a foreign owner record on a single-valued field. The session kept the foreign park and recorded the successor as a memory note only, the exact shape the loop's records describe as no longer standing alone.

Possibility space sketched for the repair arm: a small pending_dispatch queue (each entry keeping its paired payload copy), a named second slot (the loop reads a bounded list, not one record), or upgrading the loop-dark memory note to a scheduler-state notes[] entry so the next Step 1 survey read-back sees the demoted target without any new field. The smallest arm that removes the witnessed cost outranks the schema-adding ones; no arm is chosen here - this row is capture, not authorization.
