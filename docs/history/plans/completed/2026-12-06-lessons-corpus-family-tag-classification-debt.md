# Plan: lessons corpus family-tag classification debt (backfill, clusters, receipt re-key)

Backlog origin: docs/history/backlog/2026-12-06-project-lessons-family-tags-fail-index-validator.md
Driving force: correctness
Surface: docs/maintenance/lessons/family-unclassified.md, docs/maintenance/lessons/family-h1.md, docs/maintenance/lessons/family-h2.md, docs/maintenance/development_lessons.md (read-only validation), scripts/lessons_corpus.py (read-only context), scripts/lessons_classify.py (read-only context), scripts/land_squash.sh (read-only context)
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 yes
Resolution: lean
Lean claim: no machinery; harness non-test lines stay at zero; edits are corpus data files only.
Cause evidence: docs/history/backlog/2026-12-06-project-lessons-family-tags-fail-index-validator.md, docs/history/plans/completed/2026-12-03-lessons-corpus-family-shard-completed.md, scripts/lessons_corpus.py, 380b46fc8
Execution budget: 2h total, largest task 1h
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-lessons-corpus-family-tag-classification-debt-r*.md (the highest rN is authoritative, including any residual-findings list)
Executed: yes

## Terms

- Family tag: the `**Principle:** Family <token>` line a lesson entry carries. A valid token is one letter A-H or the extra value `unclassified`. The token grammar lives in `parse_tag_token` in `scripts/lessons_corpus.py`; `VALID_FAMILIES` is "ABCDEFGH" and `EXTRA_TAG_VALUES` is {"excluded", "unclassified"}.
- Token capture: the validator's `_TAG_RE` captures the token as the non-space run after `Family `. The token line must be period-free. `Family unclassified` is valid; `Family unclassified.` is invalid, because the period enters the token.
- The project-corpus validator: `python3 scripts/lessons.py index docs/maintenance` (the sharded invocation the learn gate names). At authoring it exits 1 with 138 findings: 117 `untagged` + 21 `invalid-family`.
- Cluster: a set of lessons stating one rule with no cross-citation, named (a)-(f) in the repetition row.
- Superseded marker: the in-place note form witnessed at #218, #323, #496, naming the surviving owner and the retirement record. The witnessed form keeps retired-machinery mentions in-body under the marker's scoping note.

## Why

The sharding migration moved the visible classification into shard placement. It left the per-lesson tag as the validator's only classification input. 380b46fc8 introduced the tag machinery; the 2026-12-03 shard plan completed the split. The unclassified shard's members predate the single-letter catalog. Result: the sanctioned project-corpus validator has stood red on 138 of 621 lessons since the migration. That trains every learn run to discount a strict gate. Two further content debts ride the same corpus sweep. First: six repetition clusters with no cross-citation (run 3 semantic pass). Second: #287 and #402 key the landing-reviews-home rule on machinery that lesson #99 records as retired 2026-11-22. One sweep reaches the validator-green, deduplicated end state once.

The header line carries the primary row only. Two companion origin rows join the same sweep: docs/history/backlog/2026-12-05-skill-review-lessons-repetition-clusters-run3.md and docs/history/backlog/2026-12-05-skill-review-landing-receipt-lessons-keyed-on-retired-machinery.md. The consumed authoring entry (docs/history/prompts/plan/2026-12-06-lessons-corpus-family-tag-classification-debt.md) is the design input for the task shape; it is cited here as design input, never as a backlog origin.

## Gist & Examples

TLDR: backfill and normalize 138 family tags from the recorded mapping table (30 letter assignments, 108 sanctioned `unclassified` stamps). Single-home the six repetition clusters with See-also lines. Re-key the landing-receipt rule onto the live landing helper with a Superseded marker on the retired-machinery copy. Leave `lessons.py index docs/maintenance` at exit 0 (driving force: correctness).

Before: the validator exits 1 with 117 untagged plus 21 invalid-family findings. All sit in `family-unclassified.md` except two. Lesson #607 sits in family-h1. Lesson #618 sits in family-h2. Six rule clusters carry no cross-citation. Entry #288 carries one Why block verbatim twice. Entries #287 and #402 instruct a session to look for `land-worktree` and the `check-archive` leg. Those no longer exist.

After: every lesson carries a valid tag. The six clusters each have one owner with See-also witness pointers. #288 holds one Why block with both witnesses. #287 owns the reviews-home rule. Its steps key to the live `land_squash.sh` evidence legs. #402 carries the Superseded marker naming #99's retirement. The validator exits 0.

Edge cases:
- The sanctioned shape classifier (`matches_family_vocab`) returns NONE on all 138 findings (probed at authoring; recorded below). Letter assignments therefore come from the lessons' own self-descriptions against the family files' documented principles. Everything else is residue that the `unclassified` extra value exists for.
- Tag edits and cluster edits touch the same entries (#288, #336, #346, #38, #608, #287, plus cluster pointers on #30, #335, #429, #432, #581). They are independent edit types (tag line vs body See-also/Why text) and compose. Execution applies both.
- #402 already carries a valid H tag; only its body gains the Superseded marker.
- The index (`development_lessons.md`) needs no edits: Superseded is in-place, no entry is renumbered or moved. The index is a read-only validation surface.
- Cluster line references (e.g. family-unclassified 618-627) are the row's line numbers at its writing. Execution re-locates entries by their `## N.` headings, never by line number.
- Sentence-splitting note for validators: a period followed directly by a `#NNN` reference does not end a sentence for the plain-language checker. Task text avoids placing such references directly after a period where practical.

## Outcome

After execution the project corpus validates clean, every repeated rule has one owner, and no surviving lesson keys operative steps on retired machinery.

- `lessons.py index docs/maintenance` exits 0; every lesson carries exactly one valid tag.
- The six clusters each name one owner with See-also witness pointers; #288 holds one Why block with both witnesses.
- #287 owns the reviews-home rule keyed to the live landing helper; #402 carries the Superseded marker citing #99's retirement.
- Decision of record (origin row 1's Expected): the per-lesson tag is the durable classification for future fork placements; shard placement organizes files. Write-time tagging stays a convention; no gate lands.

Gate delta: none. No machinery lands. Corpus data edits only: no refusal class, hard gate, fence, counter, protocol layer, or schema field changes. The validation posture of every existing gate is unchanged.

## Assumptions

- The mapping table below is the complete classification of record. The 30 letter assignments were made at authoring from each lesson's own Principle description against the documented family-header principles. Shard placement decides #607 and #618. The remaining 108 are stamped `unclassified`, the schema's designed residue value, consistent with their shard placement.
- The validator's 138-finding baseline (117 + 21) was reproduced at authoring in the plan worktree (exit 1, `docs/tmp/index-baseline.txt`). Execution re-runs it before editing and expects the same counts.
- The six clusters and their best owners are exactly as the repetition row names them. Execution verifies each cluster by reading the entries before editing. The row's line numbers may have drifted.
- `scripts/test_check_lesson_scope.py` is green at base and stays green (no script changes).

Decision points requiring a grill: none remain.

## Standing constraints

- Corpus content is never rewritten. Tag lines are added or have their token normalized in place. Cluster edits add See-also lines or merge duplicate Why text. No lesson body is otherwise reworded. No entry is moved between shards. No entry is deleted or renumbered.
- The `unclassified` stamps are truthful residue, not laziness. The classifier probe (NONE on all 138) and the per-lesson self-descriptions are recorded. The entry's rejected bulk-stamp alternative is distinguished by the recorded probe. Its premise, granularity at near-zero cost, fails empirically on this residue.
- Byte budget: `python3 scripts/skill_text_budget.py --check` exits 0 with 0 blocking breaches before and after (corpus data files are outside skill-text caps; the check is run as posture).
- Plain edits: every edit lands in the entry that already owns the content. The only added lines are tag lines, See-also lines, one merged Why block, and one Superseded marker.

## Evaluation Criteria

**Quality dimensions:** correctness (the validator exits 0 and every tag token is valid). Completeness (all 138 rows applied, six clusters owned, the receipt rule re-keyed). Immutability (no lesson body changes beyond the sanctioned line types).

**Done when:** `lessons.py index docs/maintenance` exits 0 with no findings. The anchored invalid-token sweep below returns no hits. Each cluster owner names its witnesses, and each non-owner names its owner. #288 holds exactly one `**Why:**` line with both witness dates. #287's operative steps name `land_squash.sh` and no longer name the retired machinery. #402 carries the Superseded marker naming #99 and #287. Every pinned gate is green.

**Ship when:** none. Repository-internal corpus maintenance only; no external surface changes.

Anchored invalid-token sweep (line-start anchored, so the quoted `Family X` literal inside family-a.md's prose never fires; includes `Python/scripting` for #258):

```
rg -n '^\*\*Principle:\*\* Family (J|I|X|1|17|Verification|Contract coherence|Measurement|efficiency|Python/scripting|-)' docs/maintenance/lessons/
```

Expectation: no hits after Task 1; 21 hits before (the 21 malformed lines, each at a line start).

## Review Scope

Must-fix: the three edited shard files (`family-unclassified.md`, `family-h1.md`, `family-h2.md`) mapped to tasks. Task 1 covers tag lines across all three. Task 2 covers the cluster See-alsos and the #288 Why merge, entries named by the repetition row. Task 3 covers the #287 re-key and the #402 marker, both named by the receipt row. Task 4 is validation only.

Out of scope, with reasons: the index file is a read-only validation surface (Superseded is in-place). `scripts/lessons_corpus.py`, `scripts/lessons_classify.py`, and `scripts/land_squash.sh` are read-only context; no enforcement change lands, and the rejected alternative that reinterprets the validator stays rejected. The user-corpus (`~/.ai-playbook` lessons, if any) is a different corpus tier this plan never touches. The 104 bare-residue lessons' bodies are untouched beyond their added tag line.

Conditional writes this plan sanctions: none. There is no backlog row and no new lesson. The Task 4 learn tail rides the standing execution-closeout machinery, not a plan sanction.

## Validation Commands

Authoring-time outcomes recorded (rule 29): `plan_readiness --pre-round` passed with `OUTCOME: pass`. The validator probe exited 1 with 117 + 21 findings (`docs/tmp/index-baseline.txt`). `skill_text_budget.py --check` reported 0 blocking. The em-dash gate is clean on the plan and all three shard files at base. `test_check_lesson_scope.py` collected and passed 50 tests via the `-m pytest` form. The hygiene scan exited 0 at base.

```
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-06-lessons-corpus-family-tag-classification-debt.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/lessons.py index docs/maintenance
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_lesson_scope.py -q
python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh file docs/maintenance/lessons/family-unclassified.md
bash scripts/scan-public-hygiene.sh
```

Command expectations: the readiness check is green at every round. The validator command exits 1 with 138 findings before Task 1. It exits 0 with no findings after Task 1 (Tasks 2 and 3 cannot change tag classification). The pytest suite stays green (rule 48 does not apply: the suite's baseline passes). The budget gate keeps 0 blocking throughout. The em-dash gate exits 0 per changed shard file. The hygiene scan exits 0 at the landing boundary.

### Task 1: Tag backfill and normalization (mapping table of record)

Apply the mapping table below. For each row: read the lesson's `**Principle:**` line. If its token is invalid, replace only the token with the mapped one. Keep the rest of that line byte-identical. An invalid `Family 1` prefix becomes `Family H`; the description after it stays. If the line has no `Family` token but describes the principle, prefix-map the same way. If the lesson has no Principle line, insert the mapped tag line as the first body line. Leave a blank line after the title. #607 and #618 sit in classified shards and have no Principle line at all. Their inserted line is `**Principle:** Family H` (period-free; see the Terms token-capture rule). The unclassified stamps get the literal line `**Principle:** Family unclassified` (period-free; a trailing period would enter the token and stay invalid).

Rationale of record: the shape classifier (`scripts/lessons_classify.py` `matches_family_vocab`) was run over all 138 findings at authoring and mapped none. Its phrase vocabulary does not reach the pre-catalog residue. The 30 letter assignments below were made by reading each lesson's own description against the family files' documented header principles. Those headers are: H = verify the real thing; D = recover/land through owning machinery against current state; F = bounded growth. Further: B = landing-rider ordering; C = shared-artifact contract coherence; E = temporal ordering invariants; G = data-loss observability. Lessons whose principle instantiates none of the eight are stamped `unclassified`. That is the schema's designed extra value, and it agrees with their shard placement. The entry's rejected bulk-stamp alternative is distinguished. Classification WAS attempted with the sanctioned tool, and its zero-mapping result is recorded. The stamps cover only what no signal maps.

| Lesson | Kind | Was | Tag |
|--------|------|-----|-----|
| #26 | untagged | none | unclassified |
| #27 | untagged | none | unclassified |
| #28 | untagged | none | unclassified |
| #29 | untagged | none | unclassified |
| #30 | untagged | none | unclassified |
| #31 | untagged | none | unclassified |
| #32 | untagged | none | unclassified |
| #36 | untagged | none | unclassified |
| #37 | untagged | none | unclassified |
| #38 | untagged | none | unclassified |
| #39 | untagged | none | unclassified |
| #73 | untagged | none | unclassified |
| #74 | untagged | none | unclassified |
| #77 | untagged | none | unclassified |
| #78 | untagged | none | unclassified |
| #96 | untagged | none | unclassified |
| #98 | untagged | none | unclassified |
| #99 | untagged | none | unclassified |
| #100 | untagged | none | unclassified |
| #101 | untagged | none | unclassified |
| #102 | untagged | none | unclassified |
| #103 | untagged | none | unclassified |
| #104 | untagged | none | unclassified |
| #106 | untagged | none | unclassified |
| #107 | untagged | none | unclassified |
| #108 | untagged | none | unclassified |
| #133 | untagged | none | unclassified |
| #179 | untagged | none | unclassified |
| #180 | untagged | none | unclassified |
| #181 | untagged | none | unclassified |
| #182 | untagged | none | unclassified |
| #183 | untagged | none | unclassified |
| #184 | untagged | none | unclassified |
| #201 | untagged | none | unclassified |
| #204 | untagged | none | unclassified |
| #220 | invalid | Family J | H |
| #221 | invalid | Family I | D |
| #241 | untagged | none | unclassified |
| #258 | invalid | Family Python/scripting | unclassified |
| #276 | untagged | none | unclassified |
| #279 | untagged | none | unclassified |
| #286 | untagged | self-describing Principle line | H |
| #287 | untagged | self-describing Principle line | H |
| #288 | untagged | self-describing Principle line | H |
| #316 | untagged | none | unclassified |
| #319 | untagged | none | unclassified |
| #323 | untagged | none | unclassified |
| #324 | untagged | none | unclassified |
| #325 | untagged | none | unclassified |
| #334 | untagged | none | unclassified |
| #335 | untagged | none | unclassified |
| #336 | invalid | Family 1 | F |
| #337 | invalid | Family 1 | H |
| #342 | invalid | Family 1 | H |
| #343 | invalid | Family 1 | H |
| #344 | invalid | Family 1 | D |
| #346 | invalid | Family X | H |
| #347 | invalid | Family X | H |
| #348 | invalid | Family X | H |
| #349 | invalid | Family X | G |
| #350 | invalid | Family X | E |
| #361 | untagged | none | unclassified |
| #367 | untagged | none | unclassified |
| #368 | untagged | none | unclassified |
| #369 | untagged | none | unclassified |
| #372 | untagged | none | unclassified |
| #374 | untagged | none | unclassified |
| #377 | untagged | none | unclassified |
| #379 | untagged | none | unclassified |
| #380 | untagged | none | unclassified |
| #381 | untagged | none | unclassified |
| #382 | untagged | none | unclassified |
| #392 | untagged | none | unclassified |
| #394 | untagged | none | unclassified |
| #413 | untagged | none | unclassified |
| #415 | untagged | none | unclassified |
| #416 | untagged | none | unclassified |
| #417 | untagged | none | unclassified |
| #424 | untagged | none | unclassified |
| #425 | untagged | none | unclassified |
| #426 | untagged | none | unclassified |
| #427 | untagged | none | unclassified |
| #428 | untagged | none | unclassified |
| #429 | untagged | none | unclassified |
| #430 | untagged | none | unclassified |
| #431 | untagged | none | unclassified |
| #432 | untagged | none | unclassified |
| #434 | untagged | none | unclassified |
| #435 | untagged | none | unclassified |
| #436 | untagged | none | unclassified |
| #437 | untagged | none | unclassified |
| #438 | untagged | none | unclassified |
| #439 | untagged | none | unclassified |
| #440 | untagged | none | unclassified |
| #441 | untagged | none | unclassified |
| #442 | untagged | none | unclassified |
| #459 | untagged | none | unclassified |
| #471 | untagged | none | unclassified |
| #473 | invalid | Family 17 | H |
| #474 | invalid | Family 17 adjacent | H |
| #477 | invalid | Family - | unclassified |
| #478 | invalid | Family - | unclassified |
| #479 | invalid | Family efficiency | H |
| #484 | untagged | none | unclassified |
| #485 | untagged | none | unclassified |
| #486 | untagged | none | unclassified |
| #487 | untagged | none | unclassified |
| #490 | untagged | none | unclassified |
| #524 | untagged | none | unclassified |
| #551 | untagged | none | unclassified |
| #561 | untagged | none | unclassified |
| #572 | untagged | self-describing Principle line | unclassified |
| #573 | untagged | none | unclassified |
| #574 | untagged | none | unclassified |
| #575 | untagged | none | unclassified |
| #576 | untagged | none | unclassified |
| #577 | untagged | none | unclassified |
| #578 | untagged | none | unclassified |
| #579 | untagged | none | unclassified |
| #580 | untagged | none | unclassified |
| #581 | untagged | none | unclassified |
| #593 | untagged | self-describing Principle line | H |
| #594 | untagged | self-describing Principle line | D |
| #595 | untagged | self-describing Principle line | H |
| #596 | untagged | self-describing Principle line | H |
| #597 | untagged | self-describing Principle line | H |
| #598 | untagged | self-describing Principle line | B |
| #599 | untagged | self-describing Principle line | F |
| #600 | untagged | none | unclassified |
| #607 | untagged | none | H |
| #608 | invalid | Family Verification | H |
| #609 | invalid | Family Contract coherence | C |
| #610 | invalid | Family Measurement | H |
| #613 | untagged | none | unclassified |
| #614 | untagged | none | unclassified |
| #617 | untagged | none | unclassified |
| #618 | untagged | none | H |
| #619 | untagged | none | unclassified |

Distribution: Bx1, Cx1, Dx3, Ex1, Fx2, Gx1, Hx21, unclassifiedx108. Total 138.

- [ ] Reproduce the red baseline: run the validator command and confirm exit 1 with 117 untagged + 21 invalid-family [class: REPOSITORY_TEST]
- [ ] Apply all 138 table rows per the row-form rules above. Token-only replacement for the 21 invalid lines. Prefix-map for the 11 self-describing lines. Period-free inserts for the 106 bare rows [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the validator command and expect GREEN: exit 0, no findings [class: REPOSITORY_TEST]
- [ ] Run the anchored invalid-token sweep and expect no hits [class: REPOSITORY_TEST]
- [ ] Commit: `docs: backfill and normalize 138 lesson family tags (mapping table of record)` [class: IMPLEMENTATION_REQUIRED]

Files: `docs/maintenance/lessons/family-unclassified.md`, `docs/maintenance/lessons/family-h1.md`, `docs/maintenance/lessons/family-h2.md`. Commit: one tag-backfill commit.

### Task 2: Six repetition-cluster repairs

Read each cluster entry before editing. The row's line numbers are stale-by-design pointers. Best owners per the row: (a) #124, (b) #30, (c) #429, (d) #336, (e) #38, (f) #288 special-cased below.

- [ ] Verify each cluster's members and the named owner by reading the entries before editing [class: REPOSITORY_TEST]
- [ ] (a) Add `See also: #533, #545 (witness copies)` to #124. Add a one-line `See also: #124 (owner)` pointer to #533 and to #545. Append on #533's existing See also line, which names only the unrelated #140 today [class: IMPLEMENTATION_REQUIRED]
- [ ] (b) #335 (cites #333/#35) and #346 (cites #187) each gain the owner pointer to #30. #30 gains `See also: #335, #346` [class: IMPLEMENTATION_REQUIRED]
- [ ] (c) #432 gains `See also: #429 (owner)`. #429 gains `See also: #432` [class: IMPLEMENTATION_REQUIRED]
- [ ] (d) #581 gains the owner pointer to #336. #336 gains `See also: #581` [class: IMPLEMENTATION_REQUIRED]
- [ ] (e) #608 (currently no See also at all) gains `See also: #38 (owner)`. #38 gains `See also: #608` [class: IMPLEMENTATION_REQUIRED]
- [ ] (f) Merge #288's duplicated verbatim Why blocks into one `**Why:**` block carrying both witnesses. Keep every factual sentence once [class: IMPLEMENTATION_REQUIRED]
- [ ] Appending rule for every pointer: append to the entry's existing See also line where one exists; the corpus holds one See also line per entry. New See also lines follow the corpus's existing `**See also:**` shape [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `docs: single-home six lesson repetition clusters with See-also witnesses` [class: IMPLEMENTATION_REQUIRED]

Files: `docs/maintenance/lessons/family-unclassified.md`, `docs/maintenance/lessons/family-h1.md`. Commit: one cluster-repair commit.

### Task 3: Landing-receipt rule re-key (retired machinery)

- [ ] #287 (family-unclassified.md) is the owner. Re-key its operative steps to the live landing helper (`scripts/land_squash.sh`) and its evidence legs as they exist at execution. Drop the retired `land-worktree` and reverse-squash-guard `check-archive` keying. Keep the rule's substance: the landing gate resolves the reviews home of the checkout it runs from. Mirror the exec receipt and review record into that home before retry. Keep its Task 1 tag [class: IMPLEMENTATION_REQUIRED]
- [ ] #402 (family-h1.md) carries the Superseded marker in the witnessed form (#218, #323, #496). The note names #287 as the owner. It cites lesson #99's 2026-11-22 retirement record as the reason. Its in-body retired-machinery mentions stay in body under the marker's scoping note, as the witnessed #218 form keeps retired-script references in body. The entry's valid H tag is untouched [class: IMPLEMENTATION_REQUIRED]
- [ ] Verify with an entry-scoped sweep: grep `land-worktree|check-archive` inside entries #287, #402, and #99 only. #287 must show no hits. #402's hits sit inside its marker-scoped entry. #99's hits sit inside its retirement narrative. Pre-existing hits in untouched historical entries are out of scope; the plan sanctions no edits there [class: REPOSITORY_TEST]
- [ ] Commit: `docs: re-key landing-receipt lesson onto the live landing helper (Superseded marker on the retired-machinery copy)` [class: IMPLEMENTATION_REQUIRED]

Files: `docs/maintenance/lessons/family-unclassified.md`, `docs/maintenance/lessons/family-h1.md`. Commit: one re-key commit (may ride Task 2's commit when both touch only these two files).

### Task 4: Validation sweep

- [ ] Run every Evaluation Criteria check; all green, including the validator at exit 0 and the anchored sweep with no hits [class: REPOSITORY_TEST]
- [ ] Spot-check ten backfilled tags by hand against the mapping table, including at least two of #607, #618, #336, #287 [class: REPOSITORY_TEST]
- [ ] Learn tail: capture a lesson only if execution surfaced a non-obvious mechanical fact. Otherwise record no-corpus-writes. A corpus write landed by this plan does not itself become a lesson unless execution hit a non-obvious mechanic [class: REPOSITORY_TEST]

Files: none (validation only).
