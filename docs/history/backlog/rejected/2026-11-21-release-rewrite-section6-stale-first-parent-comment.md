# Backlog: release-rewrite.sh section 6 stale first-parent comment

Status: rejected (2026-11-22; non-blocking review or certification residual with no witnessed incident; 2026-11-22 triage sweep under the Machinery admission protocol)
- Priority: low
- Class: fix-class
- Origin class: review-finding
- Driving force: simplicity
- Cluster: release-intermediate-tree-excluded-path-audit

The section 6 comment in `scripts/release-rewrite.sh` (the recovery tiling enumeration, in section 6's body between the section 6 heading and section 7) describes the first-parent range walk as including a base filter that is a harmless no-op (`A..B` already excludes the base under `--first-parent`). Witnessed during the excluded-path audit wiring review (plan `docs/history/plans/2026-11-20-release-intermediate-tree-excluded-path-audit.md` Task 3 intermediate review, 2026-11-21); out of that diff's scope. Fix is a comment-only correction.
