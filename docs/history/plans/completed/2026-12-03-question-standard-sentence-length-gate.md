# Plan: question standard names the sentence-length check

Backlog origin: docs/history/backlog/2026-12-03-question-standard-omits-sentence-length-gate.md
Driving force: efficiency
Surface: agents/skills/root-cause/question-standard.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-question-standard-omits-sentence-length-gate.md
Lean claim: no machinery; one naming line for existing grandfathered machinery plus in-line tightening of the file's three pre-existing over-length sentences; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-question-standard-sentence-length-gate-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (aa704af9e)

## Terms

- before-you-leave paragraph: the pre-leave check list in `agents/skills/root-cause/question-standard.md`, the paragraph beginning "Before you leave the file".
- sentence-length gate: `scripts/check_sentence_length.py`, the read-only reporter flagging Markdown sentences over 20 and 25 words.
- sibling shape: the naming form three surfaces already carry (`agents/skills/investigate/SKILL.md`, `agents/skills/receiving-review/SKILL.md`, `agents/skills/how-to-write-skills/SKILL.md`): run the sentence check on the authored file and tighten flagged prose before committing.

## Why

Question files pass every check the before-you-leave paragraph names, then fail the repository's sentence gate at landing with over-long sentences. Each prose gate reached the authoring surfaces one plan at a time, so the question standard never learned the sentence check. The check already exists and is read-only; the paragraph needs one naming line in the sibling shape. The standard's own file fails the same check today: three pre-existing over-25-word sentences at lines 8 and 22 sit outside the before-you-leave paragraph, and the standing skill-file done-check demands the report pass on every edited skill file, whole file, so Task 1 also tightens those three sentences inside their existing lines.

## Gist & Examples

TLDR: the question standard names the existing sentence check before leave and its own file exits that check clean, so flagged prose tightens before landing, not at the gate (efficiency).

Before: a question file passes `cause_check.py lint-question` cleanly and still fails the landing sentence gate with over-long sentences; the rewrite happens at landing, one gate round later; the standard's own file carries three pre-existing over-length sentences at lines 8 and 22.

After: the same file gets the sentence check named in the before-you-leave paragraph; the author tightens flagged prose before committing, and the landing gate passes first try; the standard's own file passes the check whole file.

Edge cases: the sentence appends inside an existing paragraph line, so net lines stay flat; the three tightened sentences split inside their existing lines, so net lines stay flat there too; the file stays under its 11027-byte cap; `lint-question`'s contract and its rule list are untouched; the check is read-only reporting, not a new gate.

## Outcome

Question files stop failing the landing sentence gate on prose that one pre-leave check would have caught.

- The before-you-leave paragraph names the exact command and the tighten action, in the siblings' form.
- The file's own three pre-existing over-25-word sentences (lines 8 and 22) tighten inside their existing lines; the whole-file check exits 0 on the post-edit bytes.
- No new machinery: the paragraph names the existing read-only reporter.

Gate delta: none; no refusal class, hard gate, fence, protocol layer, schema field, or dispatch-pausing condition is added or removed. The paragraph names existing machinery at one surface; `lint-question`'s contract stays byte-unchanged. Net machinery unchanged.

Follow-up disposition rule: the origin entry's recurrence mechanism (no rule forces a prose-gate addition to sweep every authoring surface its file class covers) stays recorded there as the candidate lead; this plan files no sweep-rule row because that direction is new machinery needing its own witness under the admission protocol. The rejected validator-coupling and exemption directions stay recorded in the origin entry.

## Assumptions

- assume the sentence appends to the paragraph's existing final line, matching the siblings' append-inside-the-line form; basis: `agents/skills/investigate/SKILL.md` carries the sentence at the end of an existing bullet, and appending inside an existing line keeps the lean claim's net lines at or below 0
- assume the command names a `<file>` placeholder like the siblings; basis: the sibling shape
- assume the three pre-existing flagged sentences tighten by splitting inside their existing lines, preserving meaning and adding no em-dash; basis: lines 8 and 22 are ordinary prose lines and the standing skill-file done-check demands the whole-file report pass on every edited skill file

Decision points requiring a grill: append-inside-existing-line form and the in-line tightening of the line 8 and 22 sentences (receipt 2026-12-03, maintenance-selected arm, Task 1).

## Evaluation Criteria

**Quality dimensions:**
- correctness: the named command runs read-only and its report matches the siblings' usage
- simplicity: one naming sentence plus three in-line tightened sentences; no machinery; the byte cap holds
- maintainability: the wording mirrors the three sibling surfaces

**Done when:**
- the before-you-leave paragraph names `scripts/check_sentence_length.py` with the tighten action
- `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` exits 0
- `python3 scripts/check_sentence_length.py agents/skills/root-cause/question-standard.md` exits 0 on the post-edit bytes: no flagged sentences anywhere in the file
- the em-dash added-lines gate and the public hygiene scan exit 0
- the pinned lean-check command exits 0

**Ship when:**
- none

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/root-cause/question-standard.md` (Task 1)

**Tests:**
- none; the gates in Validation Commands are the verification surface

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/cause_check.py`; lint-question's contract stays untouched (rejected in the origin entry)
- `agents/skills/investigate/SKILL.md`, `agents/skills/receiving-review/SKILL.md`, `agents/skills/how-to-write-skills/SKILL.md`; read-only shape references

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
python3 scripts/check_sentence_length.py agents/skills/root-cause/question-standard.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-12-03-question-standard-sentence-length-gate.md
```

Pinned-command outcomes: recorded 2026-12-03 on the authored bytes at branch point eb3e175bb; the sweep commands are re-run and recorded after the last plan write before the first review round. Working directory for every command above: the repository root. Recorded exception for the sentence check: `python3 scripts/check_sentence_length.py agents/skills/root-cause/question-standard.md` exits 1 on the branch-point bytes (`OUTCOME: fail`; three pre-existing over-25-word sentences at lines 8 and 22, outside the target paragraph). Task 1 tightens those three sentences, so the post-edit expectation for this command is exit 0; the branch-point exit 1 is the recorded baseline, not a Task 1 failure.

Reservoir arithmetic for the Task 1 self-finance commitment: question-standard.md measured 4369 bytes at authoring time (`wc -c`, 2026-12-03, branch point eb3e175bb); the owning gate `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` carries the blocking ceiling at 11027 bytes (`scripts/skill_text_budget_caps.json`); the edit adds one sentence inside an existing paragraph line, so the lean-check net-lines claim holds with no new line.

### Task 1: Name the sentence check in the before-you-leave paragraph

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/root-cause/question-standard.md`

Primary class anchors:
- `Before you leave the file` in `agents/skills/root-cause/question-standard.md` (the paragraph owning the pre-leave check list)

- [x] The before-you-leave paragraph names the sentence check in the sibling shape: given the paragraph's bytes, expects a sentence instructing `python3 scripts/check_sentence_length.py <file>` with the tighten-flagged-prose action, appended inside an existing line [class: IMPLEMENTATION_REQUIRED]
- [x] The file's three pre-existing over-25-word sentences (line 8, 43 words; line 22, 57 and 28 words) tighten by splitting inside their existing lines, preserving meaning, adding no em-dash, and adding no new line [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a question file carrying a 27-word sentence, expects the named check to flag it as a pre-leave action, before any landing gate sees it [class: IMPLEMENTATION_REQUIRED]
- [x] The lint-question description sentences and rule list (the paragraph's lines naming what the check covers) stay byte-unchanged; the new sentence appends beside them on the paragraph's existing final line, never merged into the rule list [class: IMPLEMENTATION_REQUIRED]
- [x] The file stays under its 11027-byte cap; `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` exits 0 [class: REPOSITORY_TEST]
- [x] `git diff main -- agents/skills/root-cause/question-standard.md` touches only the tightened lines 8 and 22 and the append-target final line of the before-you-leave paragraph [class: REPOSITORY_TEST]
- [x] `python3 scripts/check_sentence_length.py agents/skills/root-cause/question-standard.md` exits 0 on the post-edit bytes; no flagged sentences anywhere in the file [class: REPOSITORY_TEST]
- [x] Net non-test harness lines at or below 0: the sentence appends inside an existing line; the pinned lean-check command exits 0 [class: REPOSITORY_TEST]
- [x] Run the remaining pinned commands (em-dash added-lines, public hygiene) and expect exit 0 [class: REPOSITORY_TEST]
- [x] Commit: `feat: question standard names the sentence-length check`
