# Plan: Scope the lessons corpus readability fix to a distill-first pass

Backlog origin: docs/history/backlog/2026-11-28-lessons-corpus-single-file-read-ceiling.md
Driving force: efficiency
Surface: docs/maintenance/development_lessons.md, docs/history/
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/plans/2026-11-28-lessons-corpus-single-file-read-ceiling.md
Evidence note: the origin row this header originally cited was deleted by this plan's own landing rider; the row's facts (the 2026-11-27 read refusal, the byte counts, the UL 581 failure, the growth rate) are preserved verbatim in the Evidence detail line beside this header and in the review record at the primary reviews home.
Evidence detail: the row records the 2026-11-27 whole-file read refusal at the read tool's 256KB single-read ceiling, the corpus at 985,186 bytes across 547 lessons on 2026-11-28, the UL 581 counter-derivation failure that grep-only access produced, and the 59-commits-in-8-days growth rate; at this plan's authoring (2026-11-29) the corpus measures 1,012,684 bytes across 556 numbered lessons, so the ceiling is crossed with margin and growing
Executed: yes (f93227a85 pre-squash tip; rider flip before the archive move; recorded tip is the pre-flip branch tip)
Lean claim: the scoping decision is the fix's smallest arm. Task 1 of the entry's prompt (does the in-flight session-rem distill own corpus shrinkage?) is answered at authoring from the landed skill, and the answer is no: the session-rem distill pass gathers repeated work patterns from saved daily digests into skill candidates, leaves its inputs intact, and never touches docs/maintenance/development_lessons.md, so the shrink duty is unclaimed and this plan must choose. The chosen arm, distill-first, removes bytes while every existing read path survives: numbered anchors (#N) keep their numbers via tombstone headings, greps keep one file to search, the counter recipe keeps its prefix-sort subject, and the capture flow keeps its append shape. Family-shard, the alternative, would renumber or re-address every citation in one step (the tree cites development_lessons.md #N from AGENTS.md, guidelines, lessons See-also lines, and skill text), breaking consumers for the same bytes. It is recorded as the successor decision, not taken.

## Terms

- Corpus: `docs/maintenance/development_lessons.md`, the append-only numbered lesson file; 1,012,684 bytes and 556 numbered lessons at the 2026-11-29 tip (558 '^## ' headings including 2 section headings).
- Read ceiling: the read tool's 256KB single-read limit; a whole-file fresh read of the corpus has been refused since 2026-11-27.
- Tombstone fold: replacing a superseded lesson's body with its heading, its `**Principle:**` family tag line, and a one-line pointer to the successor lesson, keeping the number so every `#N` citation in the tree stays valid (the tag survives so the family convention stays readable).
- History move: relocating a lesson's dated incident narrative (the `Why:` block's pure-history sentences) to `docs/history/lessons-narratives.md`, leaving a one-line pointer at the lesson.
- Session-rem distill: the monthly pass of `agents/skills/session-rem` (skill candidates from saved daily digests); owns no corpus shrinkage, verified at authoring from the archived plan and the landed skill.
- Successor condition: the recorded state under which the family-shard decision re-opens (the corpus still measures above the read ceiling after this plan's tasks execute, with the distill-first relief measured).

## Why

The corpus crossed the read ceiling on 2026-11-27 and grows by capture (59 commits in 8 days), so every whole-file consumer is permanently broken and every grep-only workaround has already failed once measurably (UL 581: a prefix-sort max returned 99 against a 540-lesson corpus). The origin row's cause check fixed the resolution at lean with the scoping decision as the smallest arm. The two facts this plan had to establish before choosing: the session-rem distill does not own shrinkage (verified: its outputs are candidate proposals under the runtime output root, outside the tracked tree; its inputs are saved daily digests), and the citation surface for `#N` numbers is repo-wide (AGENTS.md, guideline files, lessons See-also lines, and skill text all cite the file by number), which makes family-shard a consumer-breaking migration rather than a relayout. The relief arithmetic was derivable at authoring and is recorded here honestly: the corpus's Why blocks total roughly 349KB across 536 lessons, so even moving every narrative byte leaves the corpus near 664KB, about 2.6 times the 256KB ceiling; distill-first buys partial relief and hands a near-determined shard decision to the successor with measured numbers, and this plan says so. Post-closeout capture growth (the corpus byte history measures roughly 400 to 600KB a month across the November windows) is unowned until the family-shard successor lands; that gap is a decision, not an oversight, and no machinery is added to police it.

## Gist & Examples

TLDR: The lessons corpus crossed the 256KB read ceiling (1.01MB, 556 numbered lessons, still growing); the scoping check finds the session-rem distill owns no shrinkage, so this plan chooses distill-first (tombstone-fold superseded lessons, move dated narratives to docs/history/) over family-shard, keeping every `#N` citation and grep path valid, and records the measured relief plus the condition that re-opens the shard decision.

**Before:** whole-file fresh reads are refused; consumers operate through greps; the counter derivation already failed once; bytes grow unboundedly by capture.

**After (this plan executes):** superseded lessons are tombstone-folded, dated narratives live in `docs/history/lessons-narratives.md` behind one-line pointers, the corpus measures measurably smaller with numbering intact, and the successor condition names exactly when the family-shard decision re-opens.

**Edge cases:**
- A lesson superseded by more than one successor: the tombstone points at the primary successor and lists the others.
- A narrative that is itself the lesson's rule witness (the incident is the only statement of the rule): the narrative stays; only pure-history text moves.
- A future lesson cites a tombstoned number: the tombstone resolves it; no break.
- The corpus still measuring above the ceiling after both tasks: that is the recorded successor condition, not a failure of this plan; the shard decision re-opens with measured numbers.

## Outcome

The corpus is materially smaller with numbering, anchors, and every read path intact; the shrink-duty ownership question is answered on the record; the family-shard option carries measured numbers into its successor decision.

- Superseded lessons are tombstone-folded: heading plus successor pointer, number preserved, `grep -c '^## '` count unchanged.
- Dated pure-history narratives moved to `docs/history/lessons-narratives.md` with per-number anchors; lessons keep one-line pointers.
- The measured corpus bytes and lesson count are recorded beside the successor condition in the closeout.
- No gate, validator, ledger, or duty sentence is added; the corpus file keeps its name and location.

Gate delta: none; two content operations and one new history file under `docs/history/`.

## Assumptions

- Assume tombstone-fold candidates are discoverable mechanically: lessons whose Rule is restated by a later lesson that cites them in a See-also line; the exec pass lists candidates in the run record before folding, and a borderline candidate stays unfolded. Basis: the corpus's See-also convention.
- Assume numbering must be preserved, never renumbered: the tree cites `#N` from tracked files outside the corpus. Basis: the citations visible in AGENTS.md and guideline files at the tip.
- Assume the 256KB ceiling is not promised as this plan's outcome: the first distill pass removes what supersession and history-move can remove; whether that lands below the ceiling is measured, not assumed, and feeds the successor condition. Basis: the origin row's evidence.
- Assume `docs/history/lessons-narratives.md` is the moved narratives' home: dated, append-style history belongs beside the other history records, and the file is new (no existing history file owns lesson narratives). Basis: the `docs/history/` layout at the tip.
- Cause check: T1 fired (cause_check reports 31 touching records in 60 days on the corpus, the count dominated by unrelated content rows; the direct ceiling witnesses are the 2026-11-27 refusal and the UL 581 failure); resolution lean per the origin row's five-answer check; no grill remains: the design choice this plan makes (distill-first over family-shard) is the scoping decision the entry routed here to make, evidenced by the ownership check and the citation-surface fact.

## Standing constraints

- The corpus file keeps its name, location, and numbering; no lesson number is removed or reassigned.
- No machinery: no gate, size check, validator, receipt, or duty sentence is added anywhere; the Machinery admission protocol's witness bar is unmet (the incidents are this repository's own learn runs).
- The capture flow stays append-first; nothing in this plan changes how new lessons land (the append-first discipline lives in the learn skill's capture text; no numbered corpus lesson owns it, and the entry's #431 pointer was verified misciting and dropped here).
- Every moved narrative leaves a pointer at its lesson; no content is deleted outright.
- The entry's remaining rejected alternatives are honored and recorded: enforcing whole-file fresh reads is rejected because the discipline is physically impossible past the ceiling the corpus crossed, and keeping grep-only access as the standing shape is rejected because it already failed measurably (UL 581).
- Run Python commands through `scripts/py_guard.sh`.

## Evaluation Criteria

**Quality dimensions:**
- Citation integrity: after execution, every `#N` reference in the tree resolves to a real heading (tombstones count).
- Honesty: the measured byte and lesson counts are recorded as measured, not rounded to a target.
- Scope: only superseded lessons fold and only pure-history narratives move; a borderline candidate stays.

**Done when:**
- The fold list and the moved-narrative list are recorded in the run record with their byte deltas.
- `grep -c '^## '` on the corpus returns the same count before and after.
- The successor condition is recorded with the measured numbers.
- The origin row is pruned by the landing (this plan covers it).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope.
- `docs/maintenance/development_lessons.md` (the fold and move targets)
- `docs/history/lessons-narratives.md` (the new history file)

**Plan-related extension:** implementation and review may change files not listed above only when the change is causally related, such as fixing a citation this plan's execution broke. Otherwise reject with a one-line reason.

**Out of scope; reject unless plan-related:**
- Family-shard work (the successor decision owns it).
- Any gate, size check, or capture-flow change.
- Rewriting operative lesson rules; only superseded bodies fold and only pure-history narratives move.

## Validation Commands

Run from the repository root after execution; the block computes BASE itself as the branch's merge base with main:

```bash
bash <<'BASH'
set -euo pipefail
BASE="$(git merge-base main HEAD)"
CORPUS="docs/maintenance/development_lessons.md"
HIST="docs/history/lessons-narratives.md"
BEFORE="$(git show "$BASE:$CORPUS" | wc -c | tr -d ' ')"
AFTER="$(wc -c < "$CORPUS" | tr -d ' ')"
echo "corpus bytes: before=$BEFORE after=$AFTER (delta recorded in the run record)"
test "$AFTER" -lt "$BEFORE" || { echo "FAIL: the corpus did not shrink" >&2; exit 1; }
B_HEADS="$(git show "$BASE:$CORPUS" | grep -c '^## ')"
A_HEADS="$(grep -c '^## ' "$CORPUS")"
test "$B_HEADS" -eq "$A_HEADS" || { echo "FAIL: lesson count changed from $B_HEADS to $A_HEADS" >&2; exit 1; }
test -f "$HIST" || { echo "FAIL: narratives file missing" >&2; exit 1; }
grep -Eq "^#+ (Lessons? )?#[0-9]+" "$HIST" || { echo "FAIL: narratives file carries no per-number anchors" >&2; exit 1; }
for ref in $(grep -rhoE 'development_lessons\.md`? #[0-9]+' --include='*.md' agents docs projects scripts AGENTS.md 2>/dev/null | grep -oE '[0-9]+$' | sort -u); do
  grep -q "^## $ref\." "$CORPUS" || { echo "FAIL: citation # $ref unresolved after folding" >&2; exit 1; }
done
echo "citation integrity: every explicit path-adjacent reference (both quoting forms, root AGENTS.md included) resolves"
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- docs/maintenance/development_lessons.md docs/history/lessons-narratives.md
bash scripts/scan-public-hygiene.sh --files docs/maintenance/development_lessons.md docs/history/lessons-narratives.md
echo "VALIDATION PASS"
BASH
```

### Task 1: Tombstone-fold superseded lessons

- [x] Record the candidate list in the run notes before folding. The discovery bases, in order: lessons carrying an inline `Superseded (date):` banner (the corpus's actual supersession idiom, rare), then See-also cross-references whose later lesson restates the Rule (the See-also lines mostly encode cross-reference, not supersession, so this base yields few candidates). The fold pool is expected small: the fold is corpus hygiene; the material byte relief is Task 2's narrative move. A borderline candidate stays unfolded. [class: REPOSITORY_TEST]
- [x] Fold each candidate to its heading, its `**Principle:**` family tag line, and a one-line successor pointer; keep the number; list more than one successor where several exist. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify `grep -c '^## '` unchanged and the byte delta recorded. [class: REPOSITORY_TEST]

### Task 2: Move dated narratives and record the successor condition

- [x] Move the pure-history `Why:` narratives of a bounded population to `docs/history/lessons-narratives.md` under a per-number anchor; leave a one-line pointer at the lesson; a narrative that is the rule's only statement stays. The population is: every lesson folded in Task 1, plus an explicit shortlist recorded in the run notes before any move (the same candidate-list-and-borderline-stays discipline Task 1 pins; there is no full-corpus Why sweep - every one of the roughly 536 Why blocks is out of scope unless shortlisted). [class: IMPLEMENTATION_REQUIRED]
- [x] Re-measure the corpus bytes and numbered-lesson count; record them beside the successor condition (the corpus still above the 256KB ceiling re-opens the family-shard decision with these numbers; the arithmetic bound above makes this outcome likely, and the re-opened decision's carrier is the closeout filing a family-shard backlog row carrying the measured numbers, so the condition cannot lapse into a record nobody re-reads). [class: REPOSITORY_TEST]
- [x] Commit the fold and the move as two plain commits; the archive commit prunes the origin row docs/history/backlog/2026-11-28-lessons-corpus-single-file-read-ceiling.md as the landing rider. [class: IMPLEMENTATION_REQUIRED]

## Disposition of backlog origin

- The origin row docs/history/backlog/2026-11-28-lessons-corpus-single-file-read-ceiling.md is deleted by this plan's landing commit (the landing covers it; the exec lane closes the row in the archive commit).
- The design-input entry docs/history/prompts/plan/2026-11-28-lessons-corpus-single-file-read-ceiling.md is pruned by this landing as a rider, with this section as its receipt.
- Rider sequencing per the corpus's dead-token lesson: the header tokens (Cause evidence anchors on the origin row this landing deletes) are re-derived against the rider deletion set before the readiness gate's final pass, and the two deletions are sequenced after header-and-validator closure, so no spent review round dies on a now-unresolvable token.
