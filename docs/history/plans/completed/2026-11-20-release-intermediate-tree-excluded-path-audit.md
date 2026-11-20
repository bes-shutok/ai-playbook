# Plan: Release intermediate-tree excluded-path audit

Backlog origin: docs/history/backlog/2026-11-20-release-intermediate-tree-excluded-path-audit.md
Driving force: efficiency
Plan review record: the staging series .ai-playbook/reviews/2026-11-20-plan-review-release-intermediate-tree-excluded-path-audit-p0dbf00ac-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 2.25h total, largest task 1h
Executed: yes (bd8a39421ab)

Authoring claim: 2026-11-20-release-intermediate-tree-excluded-path-audit.md (session sess_31318cb7-320e-4f7f-878a-9467d8eedf7e)

## Terms

- Publish delta: the commit range a release rewrites and publishes (ordinary mode `refs/remotes/<remote>/main..refs/heads/main`; recovery mode the recorded pre-rewrite base..refs/heads/main).
- Group-end tree: the tree of the last original commit of one feature group; after the rewrite it is the tree of that group's squash commit, which is what intermediate squash publishes carry.
- Chunk-end commit: the pre-rewrite original commit whose tree equals a group-end tree; the audit walks chunk-end commits.
- Excluded-path class: a path class that must not publish: the root `.ai-playbook/` audit home, dated rows under `docs/history/backlog/completed/`, and the publish-scope checker's charter-empty directory set.
- Charter-empty directory: a directory whose dated item files are charter-forbidden; the constant's rule home is `docs/history/backlog/completed/README.md`, mirrored by `scripts/release_publish_scope_check.sh`.
- Warning-only: the arm reports findings to stderr and exits 0 whenever it ran; it never aborts the rewrite.
- Backup ref: the `refs/release-backup/pre-release-<date>` ref `scripts/release-rewrite.sh` creates at the pre-rewrite tip before any mutation.
- EXCLUDED-PATH AUDIT banner: the stderr report lines the audit arm prints, one per carrying group-end tree.

## Why

The 2026-11-20 release published root `.ai-playbook/` records inside intermediate squash trees: the files were force-added inside the publish delta and removed by later commits, so the final tip tree was clean and both existing pre-publish checks stayed silent. The operator rejected the release and ordered a replay without the files (lessons 488 and 489 in `docs/maintenance/development_lessons.md`). A cheap path-listing pass over the group-end trees names this churn before the rewrite spends the release budget.

## Gist & Examples

TLDR: a warning-only group-end-tree excluded-path audit joins the release rewrite flow before the backup ref, so intra-delta force-added churn the tip gates never see is named before publish, at the witnessed rejection-replay cost (efficiency).

**Before (today):** the operator runs a release whose delta carries a file force-added under root `.ai-playbook/` mid-pile and deleted before the tip. The publish-scope checker (release-rewrite.sh section 4b) reads the net delta file list, which contains the path as added-then-deleted, and reports nothing; the privacy gate scans the final tip tree, which is clean. The rewrite publishes; the intermediate squash commits carry the records; the operator rejects the release and orders a full replay without them.

**After (this plan):** the same release run reaches new section 4c before the backup ref. The audit chunks the delta by the groups file, lists each chunk-end tree's paths, and prints one `EXCLUDED-PATH AUDIT` stderr line per group-end tree carrying a declared class, naming the tree and the class. The rewrite continues unchanged (warning-only), and the operator sees the carrying trees before spending the publish. The release skill's Step 1 names the duty so a manual replay cannot skip awareness of it.

**Edge cases that shaped the design:**
- A file added and removed inside one group never reaches its chunk-end tree: no warning, because the squash commit never carries it.
- A file added in group 2 and removed in group 3 warns at group 2's chunk-end tree, exactly the intermediate squash commit that would publish it.
- The charter README itself and deleted rows under the completed directory never match (component-boundary matching, mirroring the checker).
- Groups unreadable or counts not summing at 4c: one skip line; section 6 remains the authoritative refusal before any mutation.
- Helper missing or failing as a tool: one skip or warning line, mirroring section 4b's degraded arms.

## Outcome

A release rewrite names excluded-path churn carried by its group-end trees before publish, instead of the operator discovering it in the published result.

- A delta whose group-end trees carry a declared class produces `EXCLUDED-PATH AUDIT` lines naming those trees before the backup ref; the run continues (warning-only).
- A clean delta produces no audit lines and adds no cost beyond one path listing per group.
- The release skill's Step 1 carries the duty sentence, so a manual replay cannot skip the audit's awareness.
- The promotion question (warning to blocking) sits on the publish-scope checker's 2026-12-08 review agenda; no new machinery row is created.

Gate delta: +1 warning-only check arm (the group-end excluded-path listing: report-only stderr banner, never a refusal; no refusal class, hard gate, fence, protocol layer, or schema field added or removed); the publish-scope checker's charter is unchanged; priced by the witnessed 2026-11-20 release rejection and ordered replay (lessons 488 and 489 in `docs/maintenance/development_lessons.md`); guard-liveness ledger ratio at authoring 30:49 (`python3 scripts/gate_liveness_ledger.py show`, 2026-11-20).

## Assumptions

- assume the arm sits at release-rewrite.sh section 4c, after 4b and before the backup ref (section 5), mirroring 4b's skip and warning arms; basis: the dispatch entry's scope arm wording ("before the backup ref") and the 4b precedent recorded in the checker's registry note.
- assume the groups file is read leniently at 4c and any derivation failure prints one skip line; section 6's validation remains the authoritative refusal; basis: the groups file is validated at section 6, which runs after the backup ref, so the pre-backup placement cannot depend on validated counts.
- assume the class list is a local constant inside the helper citing the checker's constant home and the registry note; basis: the entry's scope arm keeps the checker untouched, and a two-entry constant is cheaper than a new checker interface.
- assume path presence via ls-tree --name-only per chunk-end tree, never blob content scans; basis: the entry's rejected alternative prices blob scans out on cost and class mismatch; the witnessed defect is path presence.
- assume the witnessed carriers are verified by ls-tree presence at the four cited group-end squash commits (each tree carries root `.ai-playbook/` entries; the published tip 84b29bb66 and current main carry none); basis: on-disk probe over 284f89a72..f9235d1f0 with refs/release-backup/pre-replay-2026-11-20 at f9235d1f0, where the diff-filter form names the same four commits when the range precedes the pathspec separator (the r1 panel re-measurement; the plan relies on the ls-tree form).
- assume origin Class: fence-class; body re-derivation: the body expects the arm to "refuse or warn"; the landed posture is warning-only per the entry's machinery admission, promotion to blocking only after the arm's own true catch; the fence-class bar is met because the origin cites its completed failure (the operator rejection, lessons 488-489); basis: the origin row's Class line, body, and the dispatch entry's machinery admission.
- assume recovery mode enumerates the recorded pre-rewrite base..refs/heads/main and ordinary mode upstream..refs/heads/main, mirroring section 4b's ranges; basis: 4b's existing enumeration.
- assume one stderr banner line per carrying group-end tree naming short sha, 1-based group position, and matched classes; basis: the machinery admission's banner shape ("naming the group-end trees carrying excluded-path classes").

Decision points requiring a grill: none remain.

## Standing constraints

- Warning-only: no audit path may abort, refuse, or exit nonzero on findings; exit 0 whenever the audit ran, nonzero only for tool misuse.
- The publish-scope checker `scripts/release_publish_scope_check.sh` is frozen: no edit to its bytes, charter, or CLI.
- No new machinery: no gate, validator, lock, ledger, or new registry row; the only registry edits are the helper's path joining the existing checker entry's `paths` list and the agenda line on that entry's note.

## Evaluation Criteria

**Quality dimensions:**
- correctness: given a fixture delta with a force-add removed across a group boundary, the audit warns at the earlier chunk-end tree; the same add and remove inside one chunk stays silent
- warning-only contract: every finding, skip, and degraded path exits 0; only usage misuse exits nonzero
- degraded reporting: missing helper, failing helper, unreadable groups each produce exactly one stderr line and no abort
- regression safety: the existing release suites and the machinery inventory suite stay green; the checker bytes are untouched

**Done when:**
- `scripts/test_release_excluded_path_audit.py` passes
- `scripts/test_release_publish_scope_check.py` and `scripts/test_release_skill_selftest.py` pass; `scripts/test_machinery_inventory.py`'s regrowth arm stops naming `scripts/release_excluded_path_audit.sh` after Task 4, while the suite's three pre-existing unrelated red rows (`scripts/stack_review_round.sh`, `agents/hooks/plan-review-gate/`, `agents/hooks/pr-skill-reminder/`; measured 2026-11-20) stay recorded as pre-existing and out of this plan's scope
- `bash -n` is clean on both changed scripts
- structural pins hold: 4c wiring in release-rewrite.sh, the Step 1 sentence and Privacy gate paragraph in the release skill, the agenda line in the registry note

**Ship when:**
- the next release run's rewrite log shows the audit banner lines (or their clean-run absence) as run evidence
- the 2026-12-08 publish-scope checker review carries the promotion agenda line

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/release_excluded_path_audit.sh` (Task 2) *(new)*
- `scripts/release-rewrite.sh` (Task 3)
- `agents/skills/release/SKILL.md` (Task 4)
- `scripts/machinery_registry.json` (Task 4)

**Tests:**
- `scripts/test_release_excluded_path_audit.py` (Task 1) *(new)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/release_publish_scope_check.sh`; the checker's charter is frozen by this plan's Standing constraints (review-only)
- `docs/maintenance/development_lessons.md`; lessons 488-489 are cited witnesses, never edit targets

## Validation Commands

Authoring-time outcomes (rule 29 record, 2026-11-20): the em-dash touched scan over the plan bytes exits 0 (`OUTCOME: pass` shape: no hits); the public-hygiene scan exits 0; the readiness pre-round validator over this plan exits 0 (`OUTCOME: pass`); each command below ran over the authored bytes with its outcome recorded beside it in the round-start report; the RED-today evidence: before Task 2 lands, the first command's suite exits nonzero (module missing), which is the pinned RED state.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_release_excluded_path_audit.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_release_publish_scope_check.py scripts/test_release_skill_selftest.py scripts/test_machinery_inventory.py -q
bash -n scripts/release_excluded_path_audit.sh && bash -n scripts/release-rewrite.sh && echo "bash -n ok"
grep -q 'EXCLUDED-PATH AUDI[T]' scripts/release_excluded_path_audit.sh || { echo "banner literal missing from helper"; exit 1; }
grep -q 'run_excluded_path_audi[t]' scripts/release-rewrite.sh || { echo "4c wiring missing"; exit 1; }
grep -qF -- '--first-parent' scripts/release_excluded_path_audit.sh || { echo "first-parent chunk walk missing from helper"; exit 1; }
grep -q 'excluded-path audi[t]' agents/skills/release/SKILL.md || { echo "Step 1 sentence missing"; exit 1; }
python3 -c "
import json, sys
reg = json.load(open('scripts/machinery_registry.json'))
entries = reg.get('entries', reg if isinstance(reg, list) else [])
agenda = [e for e in entries if 'publish-scope' in json.dumps(e)[:2000] and '2026-12-08 promotion agenda:' in json.dumps(e)]
paths = [e for e in entries if 'release_excluded_path_audit' in json.dumps(e.get('paths', []))]
print('registry agenda+paths pins:', len(agenda), len(paths))
sys.exit(0 if agenda and paths else 1)
" || { echo "registry registration or agenda line missing"; exit 1; }
bash scripts/scan-public-hygiene.sh
```

(The bracket escapes `AUDI[T]`, `audi[t]` are intentional self-match immunity: the plan's own tracked bytes must not satisfy the greps that gate the target files.)

### Task 1: Focused suite pins the audit arm (RED)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_release_excluded_path_audit.py` *(new)*

- [x] Fixture helper builds a scratch git repo under `mktemp -d` with a multi-group delta and a groups file, torn down at suite end [class: REPOSITORY_TEST]
- [x] given a delta whose chunk-end tree carries root `.ai-playbook/`, expects one `EXCLUDED-PATH AUDIT` stderr line naming that tree and exit 0 [class: REPOSITORY_TEST]
- [x] given a file added and removed inside one chunk, expects no audit line for it [class: REPOSITORY_TEST]
- [x] given a file added in chunk 2 and removed in chunk 3, expects the warning at chunk 2's tree only [class: REPOSITORY_TEST]
- [x] given the charter README path or a deleted row under `docs/history/backlog/completed/`, expects no match [class: REPOSITORY_TEST]
- [x] given an unreadable groups file, expects one skip line on stderr and exit 0 [class: REPOSITORY_TEST]
- [x] given a recovery-style range containing a merge side branch, expects the chunk walk over first-parent commit order only and the banner naming only first-parent chunk-end trees [class: REPOSITORY_TEST]
- [x] given a path under `docs/history/backlog/completed-spring/` (a component-boundary non-match), expects no match [class: REPOSITORY_TEST]
- [x] Run → expect RED: the suite fails because the helper script does not exist yet [class: REPOSITORY_TEST]
- [x] Commit: `test: pin the group-end excluded-path audit arm RED` [class: REPOSITORY_TEST]

### Task 2: Implement the audit helper (GREEN)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/release_excluded_path_audit.sh` *(new)*

Primary class anchors:
- `audit_range` in `scripts/release_excluded_path_audit.sh`

- [x] `audit_range` delivers the chunk-end class listing: given a commit range and a groups file, expects the banner contract Task 1 pinned, with the declared class list matched at component boundaries [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given any finding, skip, or degraded input, expects exit 0 and report lines only, never an abort of the caller [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Task 1 suite passes [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: `bash -n scripts/release_excluded_path_audit.sh` [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: add the warning-only group-end excluded-path audit helper` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Wire section 4c into the rewrite flow

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/release-rewrite.sh`

Primary class anchors:
- `run_excluded_path_audit` in `scripts/release-rewrite.sh`

- [x] `run_excluded_path_audit` delivers the pre-backup invocation: given the ordinary delta range, expects the helper invoked with that range and the groups file between section 4b and section 5's backup ref [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a missing helper or a helper tool failure, expects one skip or warning line and the rewrite continues unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] given the recovery path, expects the chunk walk enumerated as `git rev-list --reverse --first-parent` over the recovery range (the same first-parent commit order section 9 tiles with the groups counts), never the section 4b diff list [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Task 1 suite and the existing release suites stay green [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: run the excluded-path audit before the release backup ref` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Mirror the duty in the release skill and book the review agenda

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/release/SKILL.md`
- `scripts/machinery_registry.json`

- [x] The release skill's Step 1 carries one sentence naming the group-end excluded-path audit and its `EXCLUDED-PATH AUDIT` banner, so a manual replay cannot skip awareness of it [class: IMPLEMENTATION_REQUIRED]
- [x] The release skill's Step 2 pre-backup sentence naming the publish-scope checker also names the group-end excluded-path audit, so the documented pre-backup behavior stays aligned with the rewrite flow [class: IMPLEMENTATION_REQUIRED]
- [x] The Privacy gate's "Intermediate squash trees" paragraph records that the deferral's witness arrived and the minimal path-listing arm landed at release-rewrite.sh section 4c; the blob-scan arm stays deferred [class: IMPLEMENTATION_REQUIRED]
- [x] The publish-scope checker's registry entry gains `scripts/release_excluded_path_audit.sh` in its `paths` list (the machinery inventory regrowth arm requires every tracked non-test script to be registered by an entry's `paths`, never by note text) and its note carries a line opening with the literal `2026-12-08 promotion agenda:` for this arm, naming the arm's files and the true-catch promotion bar [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the release suites stay green, and the machinery inventory suite's regrowth arm stops naming `scripts/release_excluded_path_audit.sh` (the suite's three pre-existing unrelated red rows are out of scope, per Done when) [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: mirror the excluded-path audit duty and book its review agenda` [class: IMPLEMENTATION_REQUIRED]
