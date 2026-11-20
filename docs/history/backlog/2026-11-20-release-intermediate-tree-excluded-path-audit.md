Status: covered (docs/history/plans/2026-11-20-release-intermediate-tree-excluded-path-audit.md)
Priority: high
Class: fence-class
Origin class: session witness (2026-11-20 release replay; operator-directed)

## Release intermediate trees carry excluded-path classes the end-state gates never see

Skill and step: `agents/skills/release/SKILL.md`, Privacy gate section ("Intermediate
squash trees" paragraph, the deferred per-group scan arm) plus the Step 2 rewrite flow
(`scripts/release-rewrite.sh` group loop; the publish-scope checker's delta file list).

Observed: the 2026-11-20 release published root `.ai-playbook/` records inside
intermediate squash trees. The files were force-added inside the delta and untracked by
later commits, so the tip tree was clean, the privacy gate (tip tree plus groups file)
passed, and the publish-scope checker (net base..tip file list) stayed silent. The
operator rejected the release for exactly this and ordered a replay without the files.

Expected: a pre-publish check refuses or warns when any group-end tree of the rewritten
range carries an excluded-path class (ignored audit homes, charter-empty record dirs);
the deferred per-group scan arm's witness now exists.

Reproduction evidence: `git log --diff-filter=A -- .ai-playbook/` over the published
range names adds at four group-end trees; ls-tree at those commits lists the records;
the tip tree lists none.

Environment: playbook repo, 2026-11-20, vendored copy equals the repo copy at edit time.

Suspected root area: the release skill's deferred per-group scan arm plus the
publish-scope checker's net-diff scope. Machinery admission fields for the check arm:
incident = this row; catch frequency = releases whose delta carries force-add churn of
excluded classes; false-positive cost = one listing pass per group-end tree; sunset =
review at the next release-machinery plan.
