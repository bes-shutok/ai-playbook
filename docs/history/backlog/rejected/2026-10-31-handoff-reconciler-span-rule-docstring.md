# Backlog: Fix the shared span-rule claim in the handoff reconciler docstring

Status: rejected (2026-11-22; low priority, no witness, no recurrence for 3+ weeks; 2026-11-22 triage sweep under the Machinery admission protocol)

Cluster: docs/history/backlog/2026-10-31-handoff-reconciler-cas-reread-window.md; docs/history/backlog/2026-10-31-handoff-reconciler-dead-drift-mappings.md; docs/history/backlog/2026-10-31-handoff-reconciler-env-hermeticity.md; docs/history/backlog/2026-10-31-handoff-reconciler-reread-contract-shape.md; docs/history/backlog/2026-10-31-handoff-reconciler-uppercase-checkbox.md; docs/history/backlog/2026-11-02-handoff-reconciler-launch-digest-pinning.md; docs/history/backlog/2026-11-02-handoff-reconciler-outcome-contract-row.md; docs/history/backlog/2026-11-02-handoff-reconciler-reviews-dir-facts-resolution.md (shared reconcile_execute_plan_handoff.py implementation surface; each residual retains its own defect scope)

Driving force: docs (source-of-truth drift). `scripts/reconcile_execute_plan_handoff.py` claims it uses "the shared plan_task_span span rule" but restates the span extraction inline; the receipt's scope binding rests on two unlinked implementations. Either import the span extraction from `scripts/plan_task_span.py` or reword the docstring to "same rule, restated here". Found by the Task 1 intermediate review (contract-docs lens, 2026-10-31).
