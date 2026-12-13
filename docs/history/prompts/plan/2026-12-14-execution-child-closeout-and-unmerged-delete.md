## execution-child-closeout-and-unmerged-delete

Added: 2026-12-14

Terms: Closeout duties are the done skill and learn, run at a clean exit. Preserve-tip means saving a branch's last commit under a ref before the branch is deleted.

Work-type verdict: plan-worthy. The fix has open design choices: a closeout gate script, or a text-only exit report line. A gate script is a new guard and fails the eligibility test's no-guard-change clause in the Ad-hoc backlog arm.

Origins:
- `docs/history/backlog/2026-12-14-execution-child-closeout-and-unmerged-delete.md`

Cause check:
1. Seen: 1. Both defects happened in one run. The count comes from this run's records only.
2. Why chain: the template and the done skill state both duties. Nothing at child exit checks that the done and learn records exist. The landing script keeps a refused branch, but a hand delete of that branch has no preserve-tip step.
3. Level: symptom. The duties exist, so the gap is in checking them at exit, not in the duty text.
4. Self-made: the playbook owns the template and the landing path. Reuse the existing duties and the existing landing script.
5. Delete option: deleting the closeout duties would drop the learn capture and the done commit. The existing duties protect that work.

Triggers: T1 no, T2 no, T3 no, T4 no.

Prompt: Author a plan with a text-only change. In `agents/skills/maintenance/template-execution.md`, have the child exit report name the done record and the learn record by path. Each one must be named or marked as not run. Add one sentence: an unmerged branch is deleted only after its tip is saved under a `refs/recovery/` ref. The orchestrator reports that ref. Do not add a gate or a script. Verify with a grep that both sentences exist and that the exit report template names both records. Keep the duties unchanged.

Rejected alternatives:
- Add a closeout gate script that refuses the exit when a record is missing. Rejected because the only witness is this run, and the gate would be a new guard with no admission fields. The landing already keeps a refused branch. Evidence: scripts/land_squash.sh
- Rely on operator review of each exit. Rejected because both defects happened in one run. Evidence: docs/history/backlog/2026-12-14-execution-child-closeout-and-unmerged-delete.md
- Remove the closeout duties from the template. Rejected because the done and learn steps capture real work. Evidence: agents/skills/maintenance/template-execution.md
