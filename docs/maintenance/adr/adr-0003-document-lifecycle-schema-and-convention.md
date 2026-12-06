# ADR-0003: Document lifecycle binds service repos by schema and this repo by convention

Decided 2026-09-08 during the grill of backlog item `2026-09-08-document-ownership-and-archive-lifecycle`. The document ownership/immutability lifecycle (living SOT vs completed history artifact, registry, freeze transition) is part of the doc-hierarchy schema, so company service repos bind automatically once migration-complete. The ai-playbook instruction repo itself is outside the migration-complete signal (the verify script fatals on it), but adopts the same lifecycle by convention for its own `docs/` tree without requiring the signal, extending ADR-0001 rather than defining a third scope class.

**Considered options:** service-repos-only (leaves the churn that motivated the backlog legal in this repo); require a new "adopted" signal for non-service repos (third scope class, more machinery).

**Consequences:** doc-hierarchy-family wording must distinguish schema binding (service repos, signal-gated) from convention adoption (this repo). Validators and registry tooling must work on any repo with resolved facts paths, not depend on the migration-complete signal.

**Update 2026-09-13:** the ownership registry appends one filesystem-derivable registry row per completed document by design (identity derives from the filename per the registry header scheme); this per-row append is an accepted ADR-0003 cost, not an automation gap. The derive-by-default tier, where tooling would derive and append rows from the filesystem itself, was considered and declined. **Update 2026-11-22:** the ownership registry, its validator, and the row-append duties were removed (simple concurrency model); git history is the audit trail for completed-history files.
