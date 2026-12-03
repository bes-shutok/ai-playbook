---
worth: yes
reason: the py-guard review round parked at the 2026-12-01 92 percent quota pause left no record, carrier, or claim; it resumed only through the 2026-12-04 operator census, and the current protocol's pause record still dies with the worktree
where: agents/skills/plans/budget-gate.md (budget_pause record sink at {tmp_dir}/plan-requirements-<slug>.md; resume reconciliation runs only inside resume paths)
added: 2026-12-04
seen: 1
level: cause
---
# Backlog: a parked review round leaves no survey-visible resume trace

## Observed versus expected

Expected: a parked plan-authoring round survives its own session's death; some standing surface (record or survey) carries the park so a fresh-probe boundary or survey turn can reconcile it.

Observed: the py-guard r1 record's verdict line (`.ai-playbook/reviews/2026-12-01-plan-review-py-guard-suite-ambient-env-launch-paths-r1.md`) reads "r2 blind probe pending, parked by the quota probe pause at 92 percent", dated 2026-12-01; the branch's last authoring touch is 20:39 that day (commits `11fa6b601`, `37a683104`). No `budget_pause` record exists, no resume automation was armed, and the scheduler-state `children[]` registry carries no entry for the run. The round resumed only via the 2026-12-04 operator census (r2 record `2026-12-04-plan-review-py-guard-suite-ambient-env-launch-paths-r2.md`, landing 1f7b64a83). The budget-gate module existed at the then-tip (`18d47cb59`, blob `94b6cd5fb`), and its record-before-carrier ordering hardening landed three hours later (a01feb25a, archiving the origin row that admitted exactly the interruption gap), so the park predated the hardened ordering.

Two structural residues survive the hardening: the pause record's sink is `{tmp_dir}/plan-requirements-<slug>.md` inside the run's worktree, so a teardown destroys it and no survey reads the sink; and the `resume_scheduled: no` reconciliation runs only inside a resume path (the scheduled automation's prompt or a manual resume), so when the session dies with no automation armed, the record is read by nobody.

## Why it keeps happening

The pause protocol's state lives inside the owning session and its worktree; death between the park decision and a completed record-plus-carrier, or a session end after a refused carrier creation, leaves a gitignored review-record sentence as the only trace, and that sink is invisible to the survey arms.

## Candidate directions

Duplicate or move the pause-record sink to a survey-visible path, or add a survey sweep for `budget_pause` records carrying `resume_scheduled: no` and for review-record park sentences, report-only first. Any sweep is new machinery and needs the admission witness per the protocol (this row's incident is in-repo only and does not qualify alone). Accept-as-is is recorded as the standing baseline: hardened ordering plus the operator census.
