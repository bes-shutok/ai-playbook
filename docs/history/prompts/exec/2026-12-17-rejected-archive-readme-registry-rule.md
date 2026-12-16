## rejected-archive-readme-registry-rule

Added: 2026-12-17

Work-type verdict: ad-hoc-able. The origin row names one tracked docs file, docs/history/plans/rejected/README.md, and one fix named in its body. The fix touches no guard-bearing path. It adds no dependency and changes no state schema. It passes the eligibility test in the Ad-hoc backlog arm bullet of agents/skills/maintenance/decisions.md.

Origins:
- docs/history/backlog/2026-12-17-rejected-archive-readme-cites-removed-registry.md

Cause check: no trigger fired. The seen count for docs/history/plans/rejected/README.md is 0, excluding the origin row. The stale rule is one citation, not a recurring defect.

Evidence:
- scripts/doc_registry_validator.py is absent from the tree.
- An ADR update dated 2026-11-22 records that the ownership registry, its validator, and the row-append duties were removed.
- The rejection record for the global-deadline plan is in the archive commit message, commit 4ba1fed30.

Rejected alternatives:
- Restore scripts/doc_registry_validator.py. This reverses the 2026-11-22 removal. Machinery needs a witness and an admission decision first: docs/maintenance/adr/adr-0003-document-lifecycle-schema-and-convention.md
- Delete rule 2 with no replacement. The archive would then lose its rule for the decision record. The archive commit message already carries that record, as commit 4ba1fed30 shows.
- Leave the README unchanged. A later rejection would follow a rule that cannot run, as the origin row records: docs/history/backlog/2026-12-17-rejected-archive-readme-cites-removed-registry.md

Prompt:
Fix docs/history/plans/rejected/README.md, rule 2 only. Replace the sentence that names the ownership registry row and scripts/doc_registry_validator.py. The new rule says that the archive commit message carries the decision, the reason, and the evidence, and that the plan body stays verbatim. Do not restore the registry, the validator, or any script. Do not change any other rule. In the same change, delete the origin row after confirming it still sits at its recorded path. Run the public-hygiene scan and the em-dash scan over the changed files before landing. Land only if the ad-hoc arm's rules allow a panel-free landing; otherwise stop and report.
