# Plan: Publish-Scope Checker Delta-Commits Review Agenda

Backlog origin: docs/history/backlog/2026-11-20-origin-main-rewind-after-release-publish-attribution.md

Driving force: efficiency
Plan review record: the staging series `.ai-playbook/reviews/2026-11-20-plan-review-origin-main-rewind-republish-decision-r*.md` (highest round for this source plan is authoritative)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (8bce6f1ad2f5fe63b1543406f8a3012318c0fb12)
Authoring claim: 2026-11-20-origin-main-rewind-after-release-publish-attribution (session sess_434e657b-9e62-4312-bc82-2945b5e24add)

## Terms

- **Publish delta:** the commit range `<remote>/main..main` that the next release would push.
- **Release rewrite:** `scripts/release-rewrite.sh`, the release flow that squashes the publish delta into grouped commits before pushing.
- **Carrier record:** an audit-home record whose adding commit is history but whose path is untracked again at the publish tip, so the net file list cannot see it.
- **Audit home:** the gitignored `.ai-playbook/` tree (review records, certification seals) whose files must not ride published commits.
- **Publish-scope checker:** `scripts/release_publish_scope_check.sh`, the warning-only net-file-list scan inside the release rewrite.
- **Registry row note:** the `note` string of the `script:release_publish_scope_check.sh` row in `scripts/machinery_registry.json`.
- **Origin row:** the backlog item `docs/history/backlog/2026-11-20-origin-main-rewind-after-release-publish-attribution.md` this plan covers.
- **Machinery registry:** `scripts/machinery_registry.json`, the machine-readable home of record for guard scripts, hooks, protocols, and their review dates.
- **Net file list:** the name-only file list of the publish delta, the only input the publish-scope checker scans.
- **Tip-level privacy scan:** the release's content scan over the publish tip's tracked bytes (deny patterns, locator list); it does not read intermediate history.
- **Delta-commit ancestry:** the commit-and-blob level of the publish delta's history, as distinct from its net file list.
- **Group commit:** one squashed commit the release rewrite emits for a group of delta commits.
- **Origin rewind:** the operator-ordered force-push of 2026-11-20 moving origin/main back to `284f89a7`.

## Why

The operator-ordered origin rewind and the same-day release resolved the rewrite-versus-acceptance decision in its planned form: the dated acceptance stands, and the executed release rewrite dropped the two carrier commits from main's ancestry while re-publishing their already-scanned blobs through one intermediate group tree. The one retained arm is recording the delta-commits scope question on the checker's pre-registered 2026-12-08 review, now backed by a witnessed instance.

## Gist & Examples

TLDR: Record the delta-commits review agenda on the publish-scope checker's registry row, because the 2026-11-20 release gave the net-file-list blind spot a witnessed instance.

Today the checker's 2026-12-08 review has a review date but no agenda, and the question whether its scope should extend from the net delta file list to delta-commit ancestry lives only in a closed backlog row. The 2026-11-20 release made the question concrete: the rewrite's intermediate group trees carried audit-home records that the net file list and the tip-level privacy scan both passed over, including the two 2026-11-02 carrier records (group commit `96d9e42a8`) and the unredacted certification-seal diagnostic bytes (`1e3936198`, `eb6ce30a9`). After this change the review reads its agenda from the registry row beside the review date, with the witnessed instance and verifiable commit ids in view.

## Outcome

The publish-scope checker's 2026-12-08 review carries its delta-commits agenda line with the witnessed carriage evidence, recorded on the machinery registry.

- The review-date question (net file list versus delta-commit ancestry scope) is durably recorded beside the review date instead of only inside a closed backlog row.
- The witnessed 2026-11-20 instance is named with commit ids that resolve on disk.
- No checker, script, or gate changes; the registry's on-disk serialization stays stable.

Gate delta: none - no refusal classes, hard gates, fences, protocol layers, schema fields, or paused dispatch conditions are added or removed; no blocking review duty is added; the change is one registry note extension.

## Assumptions

- The acceptance disposition (dated 2026-11-20, recorded on the origin row) is the operator decision of record; this plan does not re-open the rewrite-versus-acceptance decision; basis: the origin row's Status and Residual sections.
- The dispatch entry's arms 1-3 are executed and verified on disk 2026-11-20: the rewind pushed origin/main back to `284f89a7` with the pre-rewind tip preserved at `refs/release-backup/pre-origin-reset-2026-11-20`, the release rewrite squashed the delta into five group commits and pushed `f9235d1f0`, the two carrier commits (`0fd467947`, `8da90594b`) are no longer ancestors of main while their blobs ride the intermediate group tree `96d9e42a8` (content scanned clean per `a9c0c680e`), and the tip tree carries no tracked root-level `.ai-playbook/` audit-home paths; basis: git ancestry, tree, and reflog checks re-derived this session.
- The registry row note is the agenda surface because the review date it names is pre-registered in that same note; basis: `scripts/machinery_registry.json` row `script:release_publish_scope_check.sh`.
- The on-disk registry predates its serializer's key-sort contract (the row `duty:producer-exec-record-grammar-warning` sits unsorted); this plan makes a targeted in-place note edit, preserves the on-disk form, and does not reformat unrelated rows, because whole-file canonicalization rides no origin arm and is omitted here; basis: first-divergence check against `json.dumps(..., indent=2, sort_keys=True)` this session.
- The machinery inventory check is red at baseline from three unrelated regrowth findings (`scripts/stack_review_round.sh`, `agents/hooks/plan-review-gate/`, `agents/hooks/pr-skill-reminder/`); this plan neither causes nor pins that check green and validates through parse and content assertions instead; basis: `python3 scripts/machinery_inventory.py --check` run this session.
Decision points requiring a grill: none remain.

## Standing constraints

- No new gate, validator, lock, ledger, or checker change; the checker's scope decision belongs to the 2026-12-08 review.
- The registry edit keeps the file's on-disk serialization stable (2-space indent, existing key order); reformatting unrelated rows or re-sorting keys is out of scope.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the agenda line names the witnessed instance with commit ids that resolve on disk, and adds no machinery.
- Maintainability: the edit stays surgical (only the note line changes) and the registry still parses as JSON.
- Documentation integrity: the decision record lives in this plan; no duplicate document is created.

**Done when:**
- The registry row `script:release_publish_scope_check.sh` note carries the agenda line with the witnessed instance.
- The registry still parses as JSON with its structure and entry count unchanged.
- The plan's validation block (readiness pre-round, public hygiene) passes.

**Ship when:** No external deployment or human-owned condition.

## Documentation Impact Assessment

`scripts/machinery_registry.json` is the owning machine-readable home for the pre-registered review date and gains the agenda line beside it. The origin dossier (`docs/history/plans/completed/2026-11-08-release-publish-scope-hygiene-check.md`) is completed history and is not edited. No README or other document update is needed.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/machinery_registry.json` (Task 1)

**Tests:** none; the task validates through the listed commands (registry parse and content assertions).

**Plan-related extension:** implementation and review may touch the same registry row's sibling fields only when needed to keep the note edit surgical; any other finding needs a causal link to this plan.

**Out of scope; reject unless plan-related:**
- `scripts/release_publish_scope_check.sh` and `scripts/release-rewrite.sh`; the checker's scope decision belongs to the 2026-12-08 review, and this plan adds no machinery.
- Whole-file registry canonicalization (key re-sort, reformat); it rides no origin arm and stays out of scope.
- Remote-history rewrite surfaces; the 2026-10-18 disposition keeps them out of scope by design.

## Validation Commands

Authoring-time mechanical record (2026-11-20): `fix_plan_em_dashes.py` full mode ran over these plan bytes with no fix needed (`OUTCOME: pass`, 0 substitutions); `bash -n` over the Validation Commands block passes; each pinned agenda span occurs exactly once in the Task 1 content block; `plan_readiness.py --pre-round` passed (exit 0, `OUTCOME: pass`, structural checks clean); `bash scripts/scan-public-hygiene.sh` passed (exit 0, `OUTCOME: pass`); the registry agenda assertions are RED-today against the pre-task registry (verified this session: the agenda-missing assertion fires while the parse and tail assertions pass) and flip GREEN only when Task 1 lands. Round-start state for r1: plan bytes committed on the authoring branch (tip recorded in the authoring run record).

```bash
REPO="$(git rev-parse --show-toplevel)"; ( cd "$REPO" && python3 - <<'PY'
import json
raw = open('scripts/machinery_registry.json').read()
data = json.loads(raw)
rows = [e for e in data['entries'] if e['id'] == 'script:release_publish_scope_check.sh']
assert len(rows) == 1, 'expected exactly one publish-scope checker row'
note = rows[0]['note']
assert 'Review date 2026-12-08.' in note, 'existing review-date tail missing'
assert 'Review 2026-12-08 agenda:' in note, 'agenda line missing'
assert note.count('Review 2026-12-08 agenda:') == 1, 'agenda line duplicated'
assert 'delta-commit ancestry' in note, 'agenda does not name the delta-commits scope question'
assert '96d9e42a8' in note and '1e3936198' in note and 'eb6ce30a9' in note, 'witnessed instance commit ids missing'
assert data.get('schema_version') == 1 and isinstance(data.get('entries'), list), 'registry structure changed'
print('validation: registry parse ok, agenda present')
PY
) || { echo 'registry validation failed'; exit 1; }
( cd "$(git rev-parse --show-toplevel)" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-20-origin-main-rewind-republish-decision.md )
( cd "$(git rev-parse --show-toplevel)" && bash scripts/scan-public-hygiene.sh )
```

### Task 1: Record the delta-commits review agenda on the checker's registry row

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/machinery_registry.json`

Primary class anchors:
- `script:release_publish_scope_check.sh` in `scripts/machinery_registry.json`

- [x] Append exactly one agenda sentence to the `note` value of registry row `script:release_publish_scope_check.sh` in `scripts/machinery_registry.json`, immediately after the existing sentence ending `Review date 2026-12-08.`, using the verbatim sentence in this task's content block below and keeping the file's on-disk serialization (no reformat of other rows). [class: IMPLEMENTATION_REQUIRED]
- [x] The edit touches only that row's `note` value: given the task commit's diff over `scripts/machinery_registry.json`, expects only the note line changed with every other row byte-identical. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands block and record each outcome; the registry agenda assertions are RED against the pre-task registry and GREEN only after the edit. [class: REPOSITORY_TEST]
- [x] Commit: `machinery: record publish-scope checker delta-commits review agenda` [class: IMPLEMENTATION_REQUIRED]

Prescribed verbatim sentence (the insertion source for any mechanical extraction):

```text
Review 2026-12-08 agenda: decide whether the checker's scope should extend beyond the net delta file list to delta-commit ancestry at release time, witnessed 2026-11-20 when the release rewrite's intermediate group trees carried audit-home records that the net file list and the tip-level privacy scan both passed over (the two 2026-11-02 carrier records riding group commit 96d9e42a8; the unredacted certification-seal diagnostic bytes riding 1e3936198 and eb6ce30a9).
```
