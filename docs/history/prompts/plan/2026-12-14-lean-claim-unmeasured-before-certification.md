## lean-claim-unmeasured-before-certification

Added: 2026-12-14

Terms: A lean claim is the plan line `Lean claim: no machinery; harness non-test lines <= 0`. The landing lean-check measures the real diff. Its bound comes from the operator ack entry's `max_net_lines`, and it is zero when no entry exists. Net growth is added non-test harness lines minus removed ones.

Work-type verdict: plan-worthy. The fix has an open design choice: an authoring-side measurement in the plans skill, or a lean-check that reads a bound from the plan. The second choice changes a guard. It fails the no-guard-change clause of the eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`).

Origins:
- `docs/history/backlog/2026-12-14-lean-claim-unmeasured-before-certification.md`

Cause check:
1. Seen: 1. The count covers the plans quality gate and the lean-check script. It comes from this run's records only, and it excludes the origin item.
2. Why chain: `scripts/plan_readiness.py:129-130` checks only that a `Lean claim` line exists. `scripts/cause_check.py:1026` takes the lean-check bound from the operator ack entry's `max_net_lines`, and the bound is zero when no entry exists. Nothing measures the claim against a probe of the smallest fix before certification. The deployed-prompt plan claimed `<= 0`, its fix added 45 non-test lines, and the landing refused it.
3. Level: cause. The gap is that no step measures the claim before it is certified. The claim text itself is not the cause.
4. Self-made: the playbook owns the readiness check, the lean-check, and the plan template. Reuse the existing lean-check measure and add the measurement to the authoring duty.
5. Delete option: removing the lean claim line removes the only lean record that the landing gate reads. The root-cause skill requires that record for every lean resolution (`agents/skills/root-cause/SKILL.md` lines 78-80).

Triggers: T1 no, T2 no, T3 no, T4 no.

Prompt: Author a plan with a text-only change. In `agents/skills/plans/plan-quality-gate.md`, add to the lean-claim readiness step: before a `Lean claim` line is written, measure the smallest implementation with a dry patch. Record the net non-test harness line count in the plan's Assumptions. If the net is above zero, set `Resolution: operator` with a question file, or reduce the fix. In `agents/skills/root-cause/SKILL.md`, add the same measurement requirement at the lean rule (lines 78-80), by reference. Do not change `scripts/cause_check.py` or `scripts/plan_readiness.py`. Verify with a grep that the new sentence exists in both files. Then run `scripts/test_plan_readiness.py` and `scripts/test_cause_check.py` unchanged.

Rejected alternatives:
- Make the lean-check read a bound from the plan's `Lean claim` line. Rejected because it changes a guard in `scripts/cause_check.py` and adds a parse with no admission fields. The only witness is one landing refusal, so no witnessed incident supports a new guard yet. Evidence: `scripts/cause_check.py:1026`.
- Keep the claim as it is and let the landing refuse. Rejected because the author learns of the refusal only after the work is done. The one witness cost an operator stop. Evidence: `docs/history/backlog/2026-12-14-lean-claim-unmeasured-before-certification.md`.
- Remove the `Lean claim` line from lean plans. Rejected because the landing gate and the cause pass both read that record. The lean rule is at lines 78-80. Evidence: `agents/skills/root-cause/SKILL.md`
