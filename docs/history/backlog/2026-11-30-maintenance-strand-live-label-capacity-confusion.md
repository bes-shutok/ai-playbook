---
worth: yes
reason: A report-only claim verdict labeled live was mistaken for a current-runtime fleet worker
where: scripts/execute_plan_runtime.py
added: 2026-11-30
seen: 21
level: cause
---

**Observed vs expected:** On 2026-11-30, a maintenance authoring decision treated five claim-level strand-liveness rows with verdict: live and reason claim-stall-unattributed as evidence that the three-worker cap was full. The operator clarified that the claims were retained or frozen work, or belonged to ZCode, and did not consume this Codex run's throughput. The existing G1a rule already counts only corroborated live workers of the deciding runtime, and the survey arm says live and unknown strand verdicts are report-only and block nothing. Keep the claim monitor and its target protections; do not equate its live label with a fleet worker.

**Consequence:** The authoring lane held a distinct available candidate based on a report-only classification.

**Why it keeps happening:** The claim monitor uses live to mean that an unattributed claim was not proven stranded; the fleet cap uses “live worker” for a worker whose activity is bound to the deciding runtime. The shared label can be read without checking the runtime and session evidence required by the capacity rule.

**Suggested fix:** Rename the verdict for only the claim-stall-unattributed row to an unambiguous value such as unattributed, while retaining live for the rows backed by fresh activity or the grace-window rule. Update the existing test pins and the survey's description. Keep the fleet-cap rule, same-target protection, report-only fence, and stranded-work recovery unchanged. Add no field, gate, validator, or other machinery.

**Source reference:** scripts/execute_plan_runtime.py; scripts/test_strand_liveness.py; agents/skills/maintenance/survey-arms.md; agents/skills/maintenance/guards.md; docs/history/plans/completed/2026-11-29-maintenance-live-capacity-and-reservations.md; docs/history/plans/completed/2026-11-29-strand-detector-untracked-claim-strands.md.

**Why deferred:** Changing a result value crosses the runtime output contract and its test and survey consumers, so it needs a plan rather than the ad-hoc backlog arm.

capture hygiene: scan not applicable (private owning repository)

**Why it keeps happening:** A report's status word can be mistaken for a stronger claim when two consumers use the same label for different evidence predicates.
