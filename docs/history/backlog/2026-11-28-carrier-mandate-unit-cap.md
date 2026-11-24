---
worth: yes
reason: operator-armed one-shot carriers end their sessions at the payload unit cap (loop-exit:directive-cap) while quota and eligible work remain, so each nightly slot converts a full five-hour window into at most one unit and the lanes idle between slots
where: agents/skills/maintenance/template-authoring.md
added: 2026-11-28
seen: 31
level: cause
---

# Backlog: carrier mandates stop at the payload unit cap; leftover quota never converts to units

**Skill/step:** the stop-boundary sections of the authoring and execution blueprints (agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md), as bounded by the payload lines every operator-armed one-shot carrier carries ("at most 1 plan ... then stop").

## Observed versus expected

**Observed (night of 2026-11-27/28, this repository):** five operator-armed one-shot carriers ran across two full quota windows and each converted its slot into at most one unit: the 23:04Z author walk landed one plan (af1d4f375) and stopped at its cap; the 23:45Z and 00:15Z author passes landed their declines and stopped; the 01:15Z author pass overlap-skipped the lane's sole entry and ended with zero units; the 04:05Z exec landed its plan (5894df8c1) and stopped. The scheduler turns recorded the unused capacity in the same window: the 22:15Z and 00:15Z turns dispatched nothing under the Armed-arm spacing holds with "4 eligible of 6 open" in the selection report and quota probes reading fresh (31% used, 228 minutes to reset at 00:15Z), and the state file's turn notes record loop-exit:directive-cap and "no successor chained (payload stop boundary)" as the terminal reasons (.ai-playbook/scheduler-state.json, children[] rows 2026-11-27T21:5x and 23_0x).

**Expected (operator direction, 2026-11-28):** work-conserving mandates: after the mandated unit, a skip, or a stand-down, the session re-runs its lane's urgency-ordered selection and keeps taking units while every stop condition holds — eligible set non-empty, quota probe below the standing bound, no merge or rebase in progress, no operator-gated refusal, no failure cap — and an explicit payload unit cap stays a hard session boundary only when the ask states one. At the wall the session arms the reset-anchored successor (the probe's reset time plus the standing margin) instead of leaving the rest of the window to the next arbitrary slot.

## Why it keeps happening

symptom: lanes idle with quota remaining while eligible work sits listed. mechanism: the payload unit cap is a session-ending stop boundary and the blueprints treat a cap stop as terminal, with no work-conservation re-selection behind it. why the mechanism produces this class: the cap shape was built as deconfliction against same-slot twin carriers (the 2026-10-29 twin hardening), and every later arming inherited it as the default mandate even when the operator wanted window coverage, not a unit count.

**Options (design choice):** (a) blueprint-side work-conserving continuation as the default behind explicit operator caps; (b) scheduler-side conservation only (the survey dispatches follow-up units when a one-shot completes early); (c) arming-pattern change only (fewer unbounded carriers per night). Not fixed now: the operator directed the backlog-plus-investigate route in the same ask that set the expected shape, and the fix is blueprint machinery that needs the answered-question witness.

capture hygiene: scan not applicable (private owning repository).
