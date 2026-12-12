## child-ledger-lifecycle-cleanup

Added: 2026-12-12

Terms: The child ledger is the `children[]` array in `.ai-playbook/scheduler-state.json`. A terminal row records a child run that has ended. A creation permit reserves a target before a worker is created.

Work-type verdict: Plan-worthy. The maintenance ad-hoc arm admits small, bounded changes. This work changes the shared state contract, multiple append and outcome writers, and the read-only verifier. It also needs a reader-and-writer lifecycle map. This scope fails the direct-change test.

Origins:
- `docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md`

Cause check: Seen is 3 for `scripts/scheduler_state_lock.py`. The matches include a recent writer-shape plan and an earlier state-lock issue. Why chain: appenders retain child rows under a fixed cap. Pre-append checks can leave 21 rows. The verifier then fails, although no runtime task limit was crossed. Fix level: cause. Self-made: yes. The maintenance policy, append helper, and verifier implement the cap. Delete option: remove the ledger and replace lane, outcome, permit, and retry readers. This loses in-session worker evidence unless another source is added. Triggers: T1 yes, T2 yes, T3 no, T4 no.

Cause evidence: `agents/skills/maintenance/state-file.md:22` defines keep-last-20 and deferral when no safe row exists. `scripts/maintenance_fire_outcomes.py:1875` and `scripts/scheduler_state_verify.py:161` enforce the same number. The original plan, `docs/history/plans/completed/2026-09-13-maintenance-scheduler-skill.md`, gives no rationale for 20. The 2026-12-09 recurrence shows two pre-append checks leaving 21 rows. An answered operator question selects lifecycle cleanup: `docs/history/questions/2026-12-11-keep-cap-writer-guard.md`.

Resolution: operator
Operator decision: `docs/history/questions/2026-12-11-keep-cap-writer-guard.md`

Prompt:
Create an implementation plan for lifecycle-based child-ledger cleanup. Preserve the ledger and all current consumers. Remove the fixed 20-row retention cap from the shared state contract, append helpers, and verifier. First map every writer and reader of `children[]`. Preserve unresolved creation permits and rows that still hold a lane or liveness decision. Keep terminal scheduled rows while the retry-lineage reader needs their fire-time evidence, currently protected for 24 hours. Remove a row after all readers release it. Define safe handling for missing outcomes, unknown runtime evidence, and rows whose cleanup writer did not run. Do not invent a numeric replacement cap. Keep the separate concurrent-worker cap unchanged. The plan must state how storage follows live work and still-needed evidence rather than lifetime task count.

Rejected alternatives:
- Keep the 20-row cap and add a writer guard: rejected because the original plan gives no reason for 20. Safe trimming already defers when every row is protected. Evidence: `agents/skills/maintenance/state-file.md`.
- Remove the ledger: rejected because the guards use it as the primary in-flight detector for self-dispatched children, including in-session runs. Evidence: `agents/skills/maintenance/guards.md`.
- Remove the cap without cleanup: rejected because completed rows would remain after their readers no longer need them. The selected lifecycle option prevents cumulative-history growth. Evidence: `docs/history/backlog/2026-12-09-keep-cap-assert-before-append-recurrence.md`.
