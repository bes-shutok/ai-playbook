# Plan: Repair the dangling See-also lesson-number citations in the lessons corpus

Backlog origin: docs/history/backlog/2026-11-29-lessons-corpus-seealso-dangling-number-citations.md
Driving force: code-quality + maintainability
Surface: docs/maintenance/development_lessons.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/maintenance/development_lessons.md:6318
Lean claim: no machinery; corpus citation repair only; harness non-test lines changed = 0; the diff touches one docs/ corpus file
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-lessons-corpus-seealso-dangling-number-citations-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (036dbef65 pre-squash tip)

## Terms

- See-also citation: a `**See also:**` clause in the corpus citing sibling lessons, in hash form (`#N`) or word form (`Lesson N`).
- in-prose parenthetical citation: a body-text `(#N)` pointer to a lesson number outside a See-also clause.
- numbered-anchor recall path: the corpus's discovery mechanism of resolving `#N` against the `## N.` heading set by grep.
- dangler: a cited number with no matching `## N.` heading in the corpus.
- tombstone: a marker left at an old lesson slot pointing to where its content went.
- successor: the live lesson that now carries a removed lesson's content.
- renumber dangler: a dangler whose heading existed historically and was removed by a renumbering or supersession commit.
- fabricated referent: a dangler whose number never existed as a heading in this file's history; the citation entered the corpus from a non-corpus numbering.
- re-point: replacing a dangler with the number of the live lesson carrying the intended content.
- disposition: the per-number record (re-pointed to N, or removed because the content is gone) the commit message carries.

## Why

The corpus carries thirteen See-also citations with no matching heading: #4, #5, #2581, #2685, #2925, #3770, #3793, #4151, #4348, #4913, #5007, #5519, #7238 (probe at authoring time: all thirteen cite lines present, all thirteen headings absent). The origin row measured ten; lessons landed on 2026-11-29 after its measurement added three fresh danglers: #4348 and #7238 in lesson #567's See-also, #3770 in lesson #568's See-also. They form two sub-classes. Renumber danglers: headings `## 4.` and `## 5.` existed historically and were removed by renumbering commits (git log -S hits c4cac4594, cb6adcb6f), leaving the citations pointing at nothing. Fabricated referents: the eleven large numbers (#2581, #2685, #2925, #3770, #3793, #4151, #4348, #4913, #5007, #5519, #7238) have no heading history at all in this file (git log -S returns nothing), so they never matched this corpus's numbering; each citation's parenthetical describes real corpus content living under other numbers today. The 2026-11-24 skill-review audit row (docs/history/backlog/2026-11-24-skill-review-lessons-cross-reference-debt.md, item c) already identified approximate targets for five of them (#2581 to about #394, #5007 to about #327/#365, #2685 to about #55, #2925 to about #478, #4913 to about #304). The numbered-anchor recall path is the corpus's primary discovery mechanism, so each dangler is a silent recall hole: following the pointer lands on nothing. One citation-shaped number is outside this class and excluded by the probe: `UL#584`, a cross-corpus pointer into projects/.ai-playbook/development_lessons.md citing that document's own numbering, not this corpus's headings; recorded here as an observation, not a repair target.

## Gist & Examples

TLDR: resolve each of the thirteen dangling See-also lesson numbers against corpus history and content, re-pointing to the live lesson that carries the cited content or removing the citation when the content is gone, with the per-number disposition in the commit message (code-quality + maintainability).

Before: lesson #432's See-also reads "#4 (re-derive digests from disk)" and no `## 4.` heading exists; the same dead-pointer shape repeats across thirteen dangling numbers and sixteen sites, including word-form `Lesson 4`/`Lesson 5` cites in lessons #8 and #7 and an in-prose `(#3770)` in lesson #568.

After: every one of the sixteen sites either names a number whose `## N.` heading exists, or is gone with its removal reason recorded; zero dangling lesson-number citations remain in the corpus in any of the three witnessed forms.

Edge cases: no heading is renamed and no lesson is renumbered; the diff touches only the sixteen citation sites (plus nothing else in the corpus file); citation parentheticals are preserved on re-point; the compound `#5/#6` token re-points as one disposition covering #5, leaving the resolving #6 intact; a removal that empties a See-also line deletes the stub line entirely; a citation whose parenthetical content cannot be located anywhere in the corpus is removed with the reason, never re-pointed to a guess.

## Outcome

The thirteen danglers are resolved or removed, the recall path resolves every See-also number again, and the corpus carries no new machinery.

- Each of the thirteen numbers gets an explicit disposition: re-pointed (target verified to carry the cited content) or removed (content absent from the corpus), applied at every site citing that number.
- The corpus file's non-citation bytes are unchanged; no gate, script, or skill file changes.

Gate delta: zero machinery; corpus-only citation repair; no new gate, validator, schema field, or blocking review step.

## Assumptions

- assume each citation's parenthetical reliably identifies the intended content; basis: every parenthetical names a concrete corpus practice that exists today under some number, and the 2026-11-24 audit row independently matched five of the eleven fabricated referents to approximate targets by the same method.
- assume the history procedure (git log -S on the heading, then a content search for the parenthetical's distinctive phrase) recovers or dismisses every target; basis: the same procedure resolved the renumber danglers' existence at authoring time.
- assume no gate should catch this class going forward; basis: the origin row records the machinery-admission bar unmet for a standing citation validator (catch frequency one sweep, no recurrence mechanism since citations are written by hand).

Decision points requiring a grill: re-point versus remove per number: the corpus's own convention decides (a located content target re-points to its live number; a target gone with a tombstone or successor line re-points to that successor; a target gone without either removes with the reason recorded); affects Task 1.

## Standing constraints

- Clear technical English per docs/AGENTS.md; new lines carry no em dash.
- Only docs/maintenance/development_lessons.md changes inside the corpus; no heading rename, no renumbering, no edits outside the sixteen citation sites.
- Every Python gate or test invocation runs under scripts/py_guard.sh.
- The commit message body records the thirteen per-number dispositions.

## Evaluation Criteria

**Quality dimensions:**
- accuracy: the probe over the final corpus returns zero danglers in all three forms; every re-pointed number's heading exists and its lesson carries the cited content, bound by a per-re-point grep of the target lesson block for the parenthetical's distinctive phrase.
- precision: `git diff -U0` over the corpus shows every hunk header falling on the sixteen enumerated sites.
- plain-English compliance: bash scripts/check-no-em-dash.sh touched exits 0; scan-public-hygiene.sh exits 0.
- compatibility: mise run test:required exits 0.

**Done when:**
- All thirteen numbers carry recorded dispositions and every validation command exits 0.

**Ship when:**
- None; repository local. Corpus readers resolve every See-also pointer again.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Documentation:**
- docs/maintenance/development_lessons.md, the sixteen citation sites only (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- docs/history/backlog/2026-11-24-skill-review-lessons-cross-reference-debt.md items (a) and (b): missing mutual citations and restatement cross-references are a different defect class (absent links, not dangling ones) and stay with that open row; its item (c) overlaps five of this plan's thirteen numbers and is satisfied by this plan's repairs, which that row's own plan will verify when it runs.
- Any citation validator or corpus tooling change: the machinery-admission bar is unmet (the row's own disposition records it).
- Lesson renumbering or heading normalization beyond the thirteen lines.

## Validation Commands

```bash
scripts/py_guard.sh python3 - <<'EOF'
import re, sys
text = open("docs/maintenance/development_lessons.md").read()
lines = text.splitlines()
heads = set(int(m) for m in re.findall(r"^## (\d+)\. ", text, re.M))
danglers = set()
i = 0
while i < len(lines):
    if "**See also:**" in lines[i]:
        j = i; block = []
        while j < len(lines) and lines[j].strip():
            block.append(lines[j]); j += 1
        clause = re.sub(r"\*\*See also:\*\*", "", " ".join(block))
        for tok in re.findall(r"(?<!UL)#(\d+)", clause):
            if int(tok) not in heads: danglers.add(("hash-seealso", int(tok)))
        for tok in re.findall(r"\b[Ll]esson (\d+)", clause):
            if int(tok) not in heads: danglers.add(("word-seealso", int(tok)))
        i = j
    else:
        i += 1
for line in lines:
    if "**See also:**" in line or line.startswith("## "):
        continue
    for tok in re.findall(r"\(#(\d+)\)", line):
        if int(tok) not in heads: danglers.add(("prose", int(tok)))
print("danglers:", sorted(danglers))
sys.exit(1 if danglers else 0)
EOF
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
mise run test:required
```

### Task 1: Resolve the thirteen dangling numbers across the sixteen citation sites

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- docs/maintenance/development_lessons.md

Primary class anchors:
- The sixteen citation sites: hash-form See-also lines 4824, 5486, 5679, 5878, 6318, 6709, 6796, 7005, 7201, 7618, 7938 (two danglers), 7950; word-form See-also lines 98 and 123; the in-prose parenthetical on line 7946 (authoring-time positions; re-locate by the cited number at execution time)

- [x] Confirm RED: run the probe from `## Validation Commands` and observe the pinned authoring-time output: thirteen hash-seealso entries, word-seealso entries for 4 and 5, and the prose entry for 3770 [class: REPOSITORY_TEST]
- [x] For each of the thirteen numbers, resolve the disposition: run git log -S over the heading form in the corpus file; when the heading existed, identify its content at the last carrying commit; search the current corpus for the parenthetical's distinctive phrase to find the live carrier; re-point to that number (verified by opening the target lesson and grepping its block for the parenthetical's distinctive phrase) or, when no carrier exists, remove the citation and record the reason; apply each disposition at every site citing that number (#4 at its hash and word-form sites, #5 likewise via the compound `#5/#6` token as one disposition, #3770 at its See-also and in-prose sites). Authoring-time candidates to verify, never to trust blindly: #4 to the digest-re-derivation lesson (about #423), #5 to the stale-base landing family, #2581 to about #394, #2685 to about #55, #2925 to the checkers-scope lesson per the 2026-11-24 audit row, #3770 to the keep-last-20 trim-slicing lesson, #3793 to the worker-shaped rate-limit evidence lesson, #4151 to the git-mv staging-order lesson, #4348 to the lift-every-literal-from-the-live-artifact lesson, #4913 to about #304, #5007 to the bytes-at-verification-point lesson, #5519 to the one-pass locate-and-read lesson, #7238 to the jq stage-pipe species lesson, the `Lesson 4` word-form site to the skill-prose-versus-machine-contract-precedence lesson, the `Lesson 5` word-form site per its own parenthetical: given the edited file, expects every citation number in all three forms to resolve to an existing `## N.` heading or the citation to be gone, with the sixteen sites the only changed lines [class: IMPLEMENTATION_REQUIRED]
- [x] Confirm GREEN: run all commands in `## Validation Commands` (probe exits 0, em-dash gate pass, hygiene pass, required suite pass) and verify `git diff -U0` shows every hunk header falling on the sixteen enumerated sites [class: REPOSITORY_TEST]
- [x] Commit: `docs: repair the dangling lesson citations` with the thirteen per-number dispositions in the commit body [class: REPOSITORY_TEST]
