# Plan: Family-shard the lessons corpus behind a slim numbered index

Backlog origin: docs/history/backlog/2026-11-28-lessons-corpus-family-shard-successor.md
Driving force: efficiency
Surface: docs/maintenance/development_lessons.md, docs/maintenance/lessons/, scripts/lessons_corpus.py, scripts/lessons_index.py, scripts/lessons_recall.py, scripts/lessons.py, scripts/lessons_adopt.py, scripts/lessons_shard.py, scripts/skill_gate.py, agents/hooks/lessons-recall/cursor.sh, agents/hooks/lessons-recall/README.md, agents/skills/learn/step-1-extract.md, agents/skills/learn/step-2-placement.md, agents/skills/learn/step-6-instruction-updates.md, agents/skills/done/SKILL.md, agents/skills/generalize/SKILL.md, agents/skills/lessons-migrate/SKILL.md, projects/.ai-playbook/coding_guidelines.md, AGENTS.md, docs/AGENTS.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-03-lessons-corpus-family-shard.md
Cause evidence: docs/history/backlog/2026-11-28-lessons-corpus-family-shard-successor.md docs/history/questions/2026-12-03-lessons-corpus-family-shard.md docs/maintenance/development_lessons.md f8ec761bf
Lean claim: no new gates or validators; new code stays inside the existing lessons tool family plus one one-shot migration runner; every existing #N citation keeps its form and its path
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-lessons-corpus-family-shard-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 4h total, largest task 1.5h
Executed: yes

## Terms

- Corpus: `docs/maintenance/development_lessons.md` at its current path. At the authoring base it measures 1,046,804 bytes across 590 numbered lessons (#6 through #596, no duplicate numbers).
- Index: the slim numbered index the corpus path keeps after this plan. Shape: the existing preamble, then one line per lesson, `#N: <title> (<shard file>)`. One grep on the current path still resolves any #N citation, and the parenthetical names the file holding the body. Parsing rule: the shard reference is the line's rightmost parenthetical.
- Shard: one file per principle family under `docs/maintenance/lessons/`, named `family-<key>.md` in lowercase, holding lesson bodies verbatim with their original `## N. <Title>` headings. Family keys normalize case-insensitively (tag `Family H`, file `family-h.md`). Every shard file ends with a newline so concatenated reads never glue a body line onto the next heading.
- Sub-shard: the `family-<key><part>.md` form (`family-h1.md`, `family-h2.md`) used when one family exceeds the single-read ceiling. Greedy fill splits at the first lesson boundary where accumulated bytes stay under the ceiling; parts follow lesson order with no gaps, and the loader orders parts numerically (`h10` after `h9`). Index pointers name the exact part.
- Unclassified shard: `family-unclassified.md`. It holds every lesson whose tag is missing or outside the legal family vocabulary. Tag lines move verbatim; the migration never rewrites a lesson's own text. Expected size at the base: roughly 125 lessons, roughly 184 KB (107 tagless plus 18 out-of-vocabulary), still under the ceiling.
- Single-read ceiling: 262,144 bytes, the read tool's whole-file limit. Witness: UL 581, the measured miscount when only prefix-sorted search access existed.
- Fence-aware collector: `iter_lessons` in `scripts/lessons_corpus.py`, the heading and lesson parser that ignores headings and family tags inside fenced code blocks and serves as the authoritative lesson count and body extractor.
- Family tag: the `**Principle:** Family <X> (<free-text reason>)` line. The legal vocabulary is A-H plus `excluded` and `unclassified`, owned by `scripts/lessons_corpus.py` (`VALID_FAMILIES`, `EXTRA_TAG_VALUES`); the catalog authority stays `projects/.ai-playbook/coding_guidelines.md` #17-#25.
- Loader API: the reader functions this plan adds to `scripts/lessons_corpus.py`: `read_index(root)`, `load_lesson(root, number)`, `load_family(root, family)`, `load_all(root)`. Shards resolve under the lessons directory beside the corpus path. Both-layout tolerance: when the lessons directory is absent, every loader call falls back to the legacy single-file corpus, so consumers re-point before the data flip without behavior change.
- Lessons tool family: `scripts/lessons.py` (hub) plus `lessons_corpus`, `lessons_index`, `lessons_recall`, `lessons_adopt`, `lessons_classify`, `lessons_migrate`, `scripts/skill_gate.py` (the learn-class write gate), and the `agents/hooks/lessons-recall/` hook.
- Gate: the lessons-index gate, dispatched through the hub as `python3 scripts/lessons.py index <path-or-root>` (the standalone `scripts/lessons_index.py` module has no main dispatch; the hub is the only entry). Measured baseline at the authoring base on the project corpus: exit 1 with 125 violations (107 `untagged`, 18 `invalid-family`; out-of-vocabulary tokens `1` x5, `X` x5, `17` x2, `-` x2, `J`, `I`, `Python/scripting`, `efficiency`). The gate is the tag and numbering drift authority. The migration criterion is violation-set equivalence: the post-image violation set must equal the pre-image set (same lesson numbers, same categories), which verbatim byte movement guarantees; the plan does not make the gate green and adds no gate duty.

## Why

Whole-file reads of the corpus have failed since 2026-11-27 at the ceiling. The distill-first pass executed 2026-11-29 and proved insufficient: it trimmed the file to 982,997 bytes while all `Why:` blocks alone measured roughly 349 KB, so no pruning schedule reaches the ceiling. Capture adds roughly 400-600 KB per month, and the corpus measured 1,046,804 bytes at this plan's authoring base. Grep-only access already miscounted the maximum lesson number once (UL 581) and misses related rules during capture.

Measured family distribution at the authoring base (plain-text census; the fence-aware collector is the authority, and the runner re-derives exact counts): Family H 153 lessons and 267,722 bytes (over the ceiling), Family D 111 and 218,910, Family A 97 and 180,703, Family B 55 and 97,798, Family C 25 and 43,251, Family E 12 and 18,969, Family G 10 and 17,957, and all remaining tags at 6 lessons or fewer; the unclassified bucket holds roughly 125 lessons and roughly 184 KB. The index estimate is roughly 49 KB at 83 bytes per line, safely readable as one file. Every family except H shards below the ceiling directly; H splits by the sub-shard rule.

The operator took the deferred decision with these numbers: answer "ok" on the shard question, approving Option 1 (split by family, slim numbered index at the current path), recorded in f8ec761bf.

## Gist & Examples

TLDR: Move lesson bodies into one file per principle family, keep a one-grep numbered index at the current path, and re-point the lessons tool family through one loader, for efficiency.

Before: `docs/maintenance/development_lessons.md` is a 1,046,804-byte single file, 3.99 times the ceiling. Whole-file consumers fail; capture appends into one unbounded file; search-only access already produced one measured miscount.

After: the corpus path is a roughly 49 KB index whose `#N:` lines map every existing citation to its family shard under `docs/maintenance/lessons/`; each shard (after the H split) reads whole in a single read; capture writes the body to the family shard plus the index line; the gate's violation set is byte-identical across the flip.

Edge cases: the over-ceiling family H pre-splits into `family-h1.md` and `family-h2.md` at a lesson boundary; lessons without a legal family tag move to `family-unclassified.md` with their tag lines verbatim; fake family tags quoted inside lesson text or code fences never route a lesson (the fence-aware collector decides); the corpus path never moves, so no citation needs a rewrite; the gate verdict changes form (violation-set equivalence) rather than color because the pre-image is not green.

## Outcome

The project lessons corpus reads whole per family under the single-read ceiling while every existing `#N` citation keeps resolving at the current path.

- Every existing #N citation resolves at the current path with one grep, and the same grep names the shard holding the body.
- Every shard and the index read whole in a single read; the H family survives only as sub-shards under the ceiling.
- Capture has one documented write contract: body to the family shard, index line appended, numbering derived from the index maximum; legacy single-file bootstrap repos keep their existing append form.
- The gate stays the only tag and numbering authority, now validating the concatenated shard stream with its violation set equivalent to the pre-image set.

Gate delta: none; no gate, validator, fence, protocol layer, or state field is added and none is removed (existing `lessons_index` and `skill_gate` rules re-point to the sharded layout approved by the operator answer in `docs/history/questions/2026-12-03-lessons-corpus-family-shard.md`, commit f8ec761bf).

Admission citation (machinery admission protocol): the answered question `docs/history/questions/2026-12-03-lessons-corpus-family-shard.md`, answer "ok", commit f8ec761bf. Expected catch: every whole-file corpus read. False-positive cost: one extra file open per single-lesson lookup. Review date: 2027-03-03.

Follow-up disposition rule:
- Future family growth past the ceiling re-runs the sub-shard rule at a lesson boundary.
- A new family letter enters through the existing catalog protocol (catalog first, then `VALID_FAMILIES`), surfaced by the gate as `invalid-family`.
- Turning the recorded 125-violation baseline green routes through `lessons.py adopt --tag-unclassified` and a tag-normalization decision as its own plan, never through this migration.
- A recurrence of whole-file failure after this layout lands routes through the normal investigate flow as new evidence.

## Assumptions

- assume the fence-aware collector is the count authority and the gate is the tag and numbering drift authority; basis: the plain-text census above approximates over quoted and fenced text, and the measured hub-form gate verdict at the base is exit 1 with 125 violations, recorded here as the pre-image of record.
- assume lesson bodies move verbatim with zero content edits at migration; basis: the corpus carries zero em-dashes at the authoring base, so the touched-file text gates have no repair pile behind the move, and the violation-set equivalence criterion needs no tag or text rewriting.
- assume `projects/.ai-playbook/coding_guidelines.md` #17-#25 remains the family catalog authority and `VALID_FAMILIES` handling is unchanged; basis: the sharding changes where lessons live, not which families exist.
- assume the `lessons-migrate` two-layer engine stays dormant and unadapted; basis: its direction (user corpus versus project file) is a different layout from this approved split, and its SKILL.md gains only a dormancy pointer sentence.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: after the migration, `load_lesson` on sampled numbers returns the pre-image titles; the gate's post-image violation set equals the pre-image set; per-shard and index sizes stay under the ceiling; every pre-image lesson number appears exactly once across the shards.
- simplicity: one loader API and one one-shot runner; no new gate; consumers re-point through existing shared primitives instead of new per-consumer parsers.
- maintainability: the write contract reads at the step that captures (learn placement); a family over the ceiling has a mechanical pre-declared split rule; the catalog protocol for new families is unchanged.

**Done when:**
- The corpus path carries the index; `docs/maintenance/lessons/` carries the shards; the gate's post-image violation set equals the recorded pre-image set.
- Every task box in this plan is checked and the review series certifies ready.
- The validation commands below exit 0, except the lessons-index gate command, whose expected result is the recorded violation-set equality per the Gate dispatch note.

**Ship when:**
- none (repository-local work).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/lessons_corpus.py` (Task 1)
- `scripts/lessons_shard.py` (Task 2, new file)
- `scripts/lessons_index.py`, `scripts/lessons_recall.py`, `scripts/lessons.py`, `scripts/lessons_adopt.py`, `scripts/skill_gate.py` (Task 3)
- `agents/hooks/lessons-recall/cursor.sh` (Task 3)
- `agents/skills/learn/step-1-extract.md`, `agents/skills/learn/step-2-placement.md`, `agents/skills/learn/step-6-instruction-updates.md` (Task 3)
- `agents/skills/done/SKILL.md` (Task 3)

**Data:**
- `docs/maintenance/development_lessons.md` (Task 4: becomes the index)
- `docs/maintenance/lessons/**` (Task 4: new shards)

**Tests:**
- the module selftests (`lessons.py selftest --all`) extended for the loader (Task 1)
- `scripts/test_check_lesson_scope.py` extended for corpus reading changes; the loader and runner gain their own test coverage in the module selftests and the migration equivalence check (Task 1, Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** `agents/skills/generalize/SKILL.md`, `agents/skills/lessons-migrate/SKILL.md`, `agents/hooks/lessons-recall/README.md`, `projects/.ai-playbook/coding_guidelines.md`, `AGENTS.md`, and `docs/AGENTS.md` are touched only where their prose describes the corpus layout (Task 3); the two named docs/AGENTS.md targets are its grep-access sentence (#98) and its corpus-topology paragraph (#144); #N citations themselves never change form. The plan-related addition of this plan's path to the shard question's `for:` list is an authoring-time rider, not a Task.

**Out of scope; reject unless plan-related:**
- `scripts/lessons_migrate.py` internals; reason: the two-layer engine is dormant and a different layout (Terms: assumptions).
- `scripts/lessons_classify.py`; reason: stateless prompt classifier, unaffected by where lessons live.
- `docs/history/lessons-narratives.md` and anything under `docs/history/**` except the authoring-time `for:` rider; reason: pure-history bytes stay where they are.
- the user-level (UL) corpus layer and `agents/skills/lessons-migrate/` engine behavior; reason: this plan re-layouts the project corpus only.

## Validation Commands

```bash
python3 scripts/plan_readiness.py docs/history/plans/2026-12-03-lessons-corpus-family-shard.md
python3 scripts/lessons.py index docs/maintenance/development_lessons.md
python3 scripts/lessons.py selftest --all
python3 scripts/skill_gate.py --selftest
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_lesson_scope.py -q
bash scripts/check-no-em-dash.sh file docs/maintenance/development_lessons.md docs/maintenance/lessons/*.md scripts/lessons_corpus.py scripts/lessons_shard.py scripts/lessons_index.py scripts/lessons_recall.py scripts/lessons.py scripts/lessons_adopt.py scripts/skill_gate.py agents/hooks/lessons-recall/cursor.sh agents/skills/learn/step-1-extract.md agents/skills/learn/step-2-placement.md agents/skills/learn/step-6-instruction-updates.md agents/skills/done/SKILL.md agents/skills/generalize/SKILL.md agents/skills/lessons-migrate/SKILL.md agents/hooks/lessons-recall/README.md projects/.ai-playbook/coding_guidelines.md AGENTS.md docs/AGENTS.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

Gate dispatch: before Task 3 lands, `python3 scripts/lessons.py index docs/maintenance/development_lessons.md` runs in its current file form (exit 1 with the recorded 125-violation pre-image set; the recorded set, not exit 0, is the expected result). After Task 3, the same hub command accepts the corpus root (`python3 scripts/lessons.py index docs/maintenance`) and the file argument resolves to the root when the lessons directory exists beside it; the root form refuses loud when the lessons directory is absent, so running it before the flip is a setup error, never a pass. Each other command expects exit 0.

### Task 1: Loader API and index contract in the shared module

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `scripts/lessons_corpus.py`
- `scripts/lessons.py` (hub registration of the new module selftest)

Primary class anchors:
- `Lesson` in `scripts/lessons_corpus.py`, with `iter_lessons` and the Loader API functions

- [x] Add the Loader API to `scripts/lessons_corpus.py`: `read_index(root)`, `load_lesson(root, number)`, `load_family(root, family)`, `load_all(root)`; the lessons directory resolves beside the corpus path; the index line parses as `#N: <title> (<shard>)` with the shard reference as the rightmost parenthetical; family keys normalize case-insensitively; sub-shard parts order numerically [class: IMPLEMENTATION_REQUIRED]
- [x] Register the new module selftest in the `lessons.py` hub module order so `selftest --all` runs it [class: IMPLEMENTATION_REQUIRED]
- [x] Both-layout tolerance: when the lessons directory is absent, every loader call reads the legacy single-file corpus, so Task 3 re-points land before the Task 4 flip without behavior change [class: IMPLEMENTATION_REQUIRED]
- [x] Encode the sub-shard rule: any shard over the ceiling splits via greedy fill at the first lesson boundary keeping accumulated bytes under the ceiling, with no gaps, and `load_family` on a split family reads its parts in numeric order [class: IMPLEMENTATION_REQUIRED]
- [x] Missing index line, missing shard, or a number absent from both fails loud with a named error; no silent empty result [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the module selftest for: index-only read, single-lesson read, family read, sub-shard disambiguation, loud-failure cases, legacy single-file fallback, index-pointer-versus-shard-content consistency (a pointer naming a shard that lacks the lesson, and a number in two shards, both fail), and out-of-vocabulary routing into the unclassified shard [class: REPOSITORY_TEST]
- [x] Given `python3 scripts/lessons.py selftest --all` after the change, expects the aggregate OK verdict [class: REPOSITORY_TEST]

### Task 2: One-shot migration runner

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `scripts/lessons_shard.py` *(new)*

Primary class anchors:
- `main` in `scripts/lessons_shard.py`, one-shot migration runner entry

- [x] Build the runner: read the corpus through `iter_lessons` using a line-offset helper (or an extended Lesson carrying offsets), key each lesson by its tag (legal letter as-is; missing or out-of-vocabulary tag to `unclassified`; tag lines verbatim), emit index lines in lesson order, and emit shard files from the original lesson byte spans [class: IMPLEMENTATION_REQUIRED]
- [x] Equivalence check before any write: the concatenated shard stream must reproduce the pre-image lesson list (same numbers, same `body_lines` tuples) through `iter_lessons`, and the hub-form gate's post-image violation set must equal the recorded pre-image set; any mismatch aborts with both surfaces untouched [class: REPOSITORY_TEST]
- [x] Atomic write order and preconditions: build all outputs in memory, write shards before the index, refuse on a dirty tree over the write scope, and print a no-concurrency affirmation requiring no active learn run [class: IMPLEMENTATION_REQUIRED]
- [x] Recovery procedure on mid-write failure (citing `lessons_migrate` recovery discipline): restore the corpus with `git checkout -- docs/maintenance/development_lessons.md`, then remove the untracked `docs/maintenance/lessons` contents [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness for dirty-tree refusal: given a scratch git repo with an uncommitted change inside the write scope, expects the runner to abort loud leaving both the corpus and the lessons directory untouched [class: REPOSITORY_TEST]
- [x] The runner prints its measured before and after record: total bytes, lesson count, per-shard bytes, the ceiling verdict per file, and the pre- and post-image violation counts [class: IMPLEMENTATION_REQUIRED]

### Task 3: Consumer re-points (before the data flip)

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `scripts/lessons_index.py`, `scripts/lessons_recall.py`, `scripts/lessons.py`, `scripts/lessons_adopt.py`, `scripts/skill_gate.py`
- `agents/hooks/lessons-recall/cursor.sh`, `agents/hooks/lessons-recall/README.md`
- `agents/skills/learn/step-1-extract.md`, `agents/skills/learn/step-2-placement.md`, `agents/skills/learn/step-6-instruction-updates.md`
- `agents/skills/done/SKILL.md`
- `agents/skills/generalize/SKILL.md`, `agents/skills/lessons-migrate/SKILL.md`
- `projects/.ai-playbook/coding_guidelines.md`, `AGENTS.md`, `docs/AGENTS.md`

Primary class anchors:
- `run` in `scripts/lessons_index.py`, corpus-root validation entry
- `_learn_path_matcher` in `scripts/skill_gate.py`, learn-class write-gate matcher

- [x] `lessons_index.run` accepts the corpus root and validates the concatenated stream; the failure line format stays byte-identical; the hub command accepts the root form and resolves a corpus file argument to its root when the lessons directory exists beside it [class: IMPLEMENTATION_REQUIRED]
- [x] `lessons_recall` family reads go through `load_family`; the dedup store and ranking logic unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] `cursor.sh` builds its project-corpus families through the loader (the legacy fallback covers the window before the flip; after the flip the index file is the read source); the user-corpus arm keeps its existing `iter_lessons` read; the per-family lowest-number menu survives; update the README prose that documents the inline corpus read [class: IMPLEMENTATION_REQUIRED]
- [x] Capture round-trip test on a fixture root: given the re-pointed placement over a synthetic fixture root with an index and one shard, expects an append to land the body in the fixture shard plus the index line, `load_lesson` to return it, and the fixture gate violation set to shift only by the new lesson [class: REPOSITORY_TEST]
- [x] `lessons.py` subcommands that read or append lessons re-point through the loader; an append writes the body to the family shard and appends the index line [class: IMPLEMENTATION_REQUIRED]
- [x] `lessons_adopt` re-points through the loader so `adopt --tag-unclassified` rewrites the owning shard plus the index line instead of the index file; a test covers the shard-scoped rewrite [class: IMPLEMENTATION_REQUIRED]
- [x] `skill_gate.py` learn matcher extends its project-corpus path match to the lessons directory so shard edits stay inside the learn-class gate; extend its selftests and verify `python3 scripts/skill_gate.py --selftest` exits 0 [class: IMPLEMENTATION_REQUIRED]
- [x] `done` Step 2's corpus audit and `learn` Step 6's duplicate check re-point to the changed shard (or the concatenated stream) so post-flip audits parse real lessons, not a zero-heading index [class: IMPLEMENTATION_REQUIRED]
- [x] `learn` numbering and sharded placement: derive the next number from the index maximum; when the lessons directory exists beside the corpus path, write the body to the family shard and append the index line [class: IMPLEMENTATION_REQUIRED]
- [x] `learn` legacy fallback and contracts: when the lessons directory is absent (non-playbook bootstrap repos), keep the existing single-file append form; keep the fails-loud contract and the playbook-repo special case byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] `agents/skills/generalize/SKILL.md` gains a pointer sentence only where it names the corpus path and the family grep form, priced per the skill text anti-growth rules [class: IMPLEMENTATION_REQUIRED]
- [x] `projects/.ai-playbook/coding_guidelines.md` #17-#25: verify the catalog text against the new layout; update only sentences describing the file layout, never the family definitions [class: IMPLEMENTATION_REQUIRED]
- [x] `agents/skills/lessons-migrate/SKILL.md` gains one dormancy pointer sentence (the two-layer engine reads the pre-shard layout and is not adapted here) [class: IMPLEMENTATION_REQUIRED]
- [x] `AGENTS.md` and `docs/AGENTS.md`: verify sampled #N citations resolve against the index; edit only prose that describes the corpus as one file, including the docs/AGENTS.md grep-access sentence (#98) and its corpus-topology paragraph (#144) [class: IMPLEMENTATION_REQUIRED]

### Task 4: Execute the migration (data flip)

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `docs/maintenance/development_lessons.md`
- `docs/maintenance/lessons/**`

- [x] Run the hub-form gate on the current corpus and record its violation set as the pre-image of record (125 violations at the authoring base; re-derive at execution) [class: REPOSITORY_TEST]
- [x] Run the runner (no concurrent learn run; the runner refuses on a dirty tree over the write scope and prints the no-concurrency affirmation) and commit its output on the task branch [class: IMPLEMENTATION_REQUIRED]
- [x] Given `load_lesson` on three sampled numbers (one near each H sub-shard boundary, one unclassified), expects each returned title to match the pre-image heading [class: REPOSITORY_TEST]
- [x] Given `wc -c` over the index and every shard, expects each file under 262,144 bytes [class: REPOSITORY_TEST]
- [x] Given the per-shard lesson-heading counts summed, expects exactly the pre-image lesson count with no number missing or duplicated [class: REPOSITORY_TEST]
- [x] Given the hub-form gate on the new corpus root, expects its violation set to equal the recorded pre-image set [class: REPOSITORY_TEST]

### Task 5: Hygiene and budget

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- every path this plan touches

- [x] Given `bash scripts/check-no-em-dash.sh file` over the Validation Commands' operand list, expects exit 0 [class: REPOSITORY_TEST]
- [x] Given `bash scripts/scan-public-hygiene.sh`, expects exit 0 [class: REPOSITORY_TEST]
- [x] Given `python3 scripts/skill_text_budget.py --check`, expects exit 0 [class: REPOSITORY_TEST]

## Disposition of question file

- Question file: `docs/history/questions/2026-12-03-lessons-corpus-family-shard.md`, disposed to `docs/history/questions/answered/` by this archive commit (keep arm: the file approves machinery; the sharded layout is this plan's admission citation).
- Resolution: operator
- Operator's answer: "ok", approving Option 1 (split by principle family with a slim numbered index at the current path).
- Deciding commit: f8ec761bf
- The `for:` list held two entries, both terminal with this archive: the origin backlog row `docs/history/backlog/2026-11-28-lessons-corpus-family-shard-successor.md` (deleted by this commit) and this plan (moved to `docs/history/plans/completed/`). No live entries remain.
