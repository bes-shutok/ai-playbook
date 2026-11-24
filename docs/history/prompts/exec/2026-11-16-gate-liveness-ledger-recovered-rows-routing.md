## gate-liveness-ledger-recovered-rows-routing

Added: 2026-11-16, investigate over the interactive exec two-pick sweep's recovery leg (the deployed-home reconcile recovered two 2026-10-06 gate-liveness ledger rows verbatim into an open row instead of hand-appending them)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): one bounded change-set routed through an existing writer contract, no open design choice, no plan-scale surface; the routing work is exactly the recovery row's stated Work needed.

Origins:
- docs/history/backlog/2026-11-16-gate-liveness-ledger-home-only-rows-recovery.md

Cluster: docs/history/backlog/2026-10-29-prune-audit-same-branch-receipt-rewrite-flag.md (same session's harvest, distinct surface: that row owns the prune-audit receipt-line rewrite flag and its candidate rider excusal; this entry owns the ledger-row routing)
Cluster: docs/history/backlog/2026-10-21-sync-runtime-scripts-prefixed-manifest-lines.md (shared deployed-home maintenance surface, the reconciliation row's own cluster)

Urgency: low - the two rows' content is durably recovered in the open row's fenced record, so the cost of waiting is provenance routing only (the rows stay invisible to the live ledger's readers until routed), not data loss.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): re-derive from disk - read the two 2026-10-06 incident rows verbatim from the recovery row's fenced record, re-derive the live ledger's writer contract (`scripts/gate_liveness_ledger.py` and its save-path freshness arm; never a hand append into `scripts/gate_liveness_ledger.json`), route each row into the live ledger or its lesson-equivalent home in `docs/maintenance/development_lessons.md` through that contract, then close the recovery row covered with a receipt naming where each row landed; if the writer contract refuses a 2026-10-06 backfill date, record that refusal as the disposition and route the rows' content into the lessons corpus instead, closing the row with that receipt either way.

Rejected alternatives:
- Hand-append the two rows into scripts/gate_liveness_ledger.json at reconcile time: rejected - the ledger's save-path freshness arm owns the writer contract and a hand append is the unowned-edit class (the recovery row's own Work needed section; writer contract landed at 538f1f085, its repo copy removed by e7abdec40 with the contract living on in the deployed home)
- Drop the two rows as stale 2026-10-06 noise: rejected - they are incident witness rows absent from every durable surface; the row-set diff proved the repository twin lacks them (evidence basis: docs/history/backlog/2026-11-16-gate-liveness-ledger-home-only-rows-recovery.md)
- Reconcile the whole deployed home before recovering the deltas: rejected - deletion-before-recovery loses the rows irrecoverably; the recovery-before-reconcile ordering is the origin row's own disposition leg (witness: the deleted docs/history/backlog/2026-10-18-runtime-scripts-home-residue.md disposition 1, cited in the recovery row)
