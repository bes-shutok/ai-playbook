# Plan: Move the session-rem evidence bar into the monthly pass

Backlog origin: docs/history/backlog/2026-12-13-session-rem-daily-pass-no-filing-threshold.md
Driving force: code-quality
Surface: agents/skills/session-rem/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/session-rem/SKILL.md:40 agents/skills/session-rem/SKILL.md:115 agents/skills/session-rem/scripts/session_digest.py:1840
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/YYYY-MM-DD-plan-review-session-rem-daily-pass-filing-threshold-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (landed 2026-12-18 on main)

## Terms

- Daily pass: the session-rem run over the recent window. It reads the digest and files what the digest shows through the learn and investigate skills. Its steps are Orient, Gather, Consolidate, and Prune and index in `agents/skills/session-rem/SKILL.md`.
- Monthly pass: the session-rem `distill` run. It lists candidates and stops for the operator's approval. Its steps sit under the `## Monthly distill pass` heading.
- Shared Terms list: the `## Terms` section of the session-rem skill. Both passes read it.
- Candidate: a repeated pattern that the `distill` command lists with its count, sessions, days, agents and source quotes.
- Evidence bar: the rule that a candidate shows 3 distinct sessions on 2 distinct days. The `distill` command applies it (`EVIDENCE_MIN_SESSIONS` and `EVIDENCE_MIN_DAYS` in `agents/skills/session-rem/scripts/session_digest.py`).
- Origin row: the backlog row `docs/history/backlog/2026-12-13-session-rem-daily-pass-no-filing-threshold.md`. It records one daily run that applied the evidence bar to a single-session pattern.
- Dispatch entry: the plan-lane prompt entry `docs/history/prompts/plan/2026-12-13-session-rem-daily-pass-filing-threshold.md` that asked for this plan.
- T1: the recurrence trigger of the root-cause skill. It fires when the Seen count for a surface is high.
- Duty sentence: a sentence in a skill that adds a required action to a run. The Machinery admission protocol in `AGENTS.md` counts it as machinery.
- Admission witness: the evidence the Machinery admission protocol requires for new machinery. It is an incident from another project or an answered question file. An incident in this repository alone never qualifies.

## Why

The evidence bar sits in the shared Terms list, inside the entry for a candidate. One daily run is inferred to have read it as a daily filing rule: it left a valid single-session pattern unfiled as "below the evidence bar", and filed it only after the operator asked why. The bar belongs where only the monthly pass reads it.

## Gist & Examples

TLDR: Move the evidence bar from the shared Terms list to the Monthly distill step that applies it, so the daily pass has no threshold to borrow (driving force: code-quality).

- Title: Move the session-rem evidence bar into the monthly pass.
- TLDR: The candidate entry keeps what a candidate is. The Monthly distill step states the bar where the `distill` command runs.
- Before: The shared Terms list carries the 3-session, 2-day bar. One daily run is inferred to have taken it as a daily rule and skipped one valid pattern as "below the evidence bar".
- After: The shared Terms list holds no threshold. The Monthly distill Gather step holds the bar, with the same numbers. The daily pass states no threshold, and the learn skill's capture steps decide what it files.
- Edge cases: The numbers stay equal to the `distill` command's constants. No daily sentence is added. The origin row's candidate repair, a daily filing rule, is not taken (see Rejected alternatives).

## Outcome

The daily pass has no threshold text to borrow, and the monthly pass states its bar where its command runs.

- A daily run finds no evidence bar in the shared Terms list, so it cannot apply the bar to a single-session pattern.
- The monthly pass still states 3 distinct sessions on 2 distinct days, in its own Gather step.
- The skill gets no new line.

Gate delta: none. The change moves one existing clause from the shared Terms list to the Monthly distill step. It adds no duty sentence, refusal, check, field, fence or blocking step.

Rejected alternatives:
- A daily filing rule in the Consolidate step (the origin row's candidate repair and the dispatch entry's prompt): rejected. It is a new duty sentence. The admission witness rule accepts only an incident from another project or an answered question file, and the only incident is the origin row, in this repository. It would also restate the learn skill's Step 1.8 and Step 1.9 rules for dedupe, routing and classification, a second home for rules learn owns.
- A checker or a required "not filed" receipt in the daily summary: rejected. It is new machinery with the same single witness.
- Deleting the evidence bar: rejected. The `distill` command applies it and its tests pin its boundary.
- Leaving the Terms list as it is: rejected. That is the status quo, and a run misread it.

If a daily run again applies a threshold after this move, the recurrence goes on a new row with its own evidence. A daily filing rule then needs an admission witness first.

## Assumptions

- The Seen trigger T1 fires. `python3 scripts/cause_check.py seen --repo . --until 2026-12-18 agents/skills/session-rem/SKILL.md` printed 12 on the base, with the origin row as one match. Every other match is a plan or row about another step of the skill. Basis: command output. The count shows a busy file, not a repeat of this defect.
- Cause: the shared Terms list holds a threshold that only one pass uses, so the other pass can read it. Self-made: yes, the skill text is this repository's own. Delete option: the repair deletes the threshold from the shared list and states it once where it is applied. A full delete breaks the monthly pass. Basis: read of `agents/skills/session-rem/SKILL.md` and of `scripts/session_digest.py` (`EVIDENCE_MIN_SESSIONS = 3`, `EVIDENCE_MIN_DAYS = 2`, around line 1840) on 2026-12-18.
- The dispatch entry cites lines 35 and 80, and the skill text has since moved. The candidate Terms entry is now at line 40, and the Monthly distill Gather step starts at line 115. The words "evidence bar" and "3 distinct" appear only in the candidate entry. Basis: grep on 2026-12-18. The task cites headings and term names, not line numbers.
- The Consolidate step and the filing sequence in Gather state no threshold and defer to the learn and investigate skills "under those skills' rules". The learn text holds no count threshold for filing. Basis: read of `agents/skills/session-rem/SKILL.md` and `agents/skills/learn/step-1-extract.md` (Steps 1.8 and 1.9). So removing the shared-list bar leaves the daily pass governed by learn alone, with no daily text to add.
- The origin row proposes a daily filing rule. This plan takes the delete-first option instead, because a new duty sentence has no admission witness. Basis: the Machinery admission protocol in `AGENTS.md`, and the plans skill rule that origin acceptance contradicting a current rule is rewritten, not inherited.
- The open plan `docs/history/plans/2026-12-14-retire-boundary-learn.md` has a shadow week that reads the daily pass's filing. This change adds no daily text, so daily filing behavior stays as it is. Basis: read of that plan's text on 2026-12-18. Recheck on the execution base.
- The cause is inferred from one run, as the origin row says. The move removes the text a daily run could borrow. It cannot stop a run from inventing its own threshold, and the recurrence stance above covers that case.
- The skill keeps a hand-written copy of the numbers beside the script constants. The copy exists today at the candidate entry, and the move keeps it in a new place. Replacing the numbers with a pointer to the script was considered and rejected: a monthly reader would have to open the script to learn the bar. Only the script side is pinned, by the skill folder tests (`tests/test_distill.py`), so the byte-equal rule in Standing constraints is a manual check.
- The reader tests run only after a change to `scripts/session_digest.py` or on an unrecognized shape, per the skill's Reader tests section. This plan changes prose only, so they are not a validation command.
- The skill file has a byte ceiling of 21046 in `scripts/skill_text_budget_caps.json` and is 20263 bytes on the base. The move changes the size by about ten bytes. Basis: `wc -c` and the caps table.
- No open plan edits the skill file. The earlier session-rem plans are under `docs/history/plans/completed/`. Basis: listing of `docs/history/plans/` on 2026-12-18.
- Prose edits need no test suite. The checks are the validation commands below.

Decision points requiring a grill: none remain.

## Standing constraints

- Add no duty sentence, test, script, gate, receipt or summary field. Delete no duty.
- Add no new line to the skill file. Insert the bar into an existing Monthly distill sentence or paragraph.
- Keep "3 distinct sessions on 2 distinct days" byte-equal and equal to the `distill` command's constants.
- Leave the Daily remember pass section, the `Skills:` lines, the learn skill and the `distill` script unchanged.
- Cite headings and term names, never line numbers, in skill text.

## Evaluation Criteria

**Quality dimensions:**
- One statement: after the edit the skill states the evidence bar once, inside the Monthly distill pass, with the numbers of the `distill` command's constants. The Terms list states none.
- Accuracy: the numbers match the `distill` command's constants, and the daily pass has no threshold text.

**Done when:**
- A grep of the skill for "evidence bar" prints one hit, and it sits after the `## Monthly distill pass` heading.
- The candidate Terms entry still says what a candidate is and carries no threshold.
- The validation commands pass and the skill file has no more lines than on the base.

**Ship when:**
- Focused review of the two edited spans finds no blocking issue.

## Review Scope

**Explicit must-fix:**
- A threshold left in the shared Terms list, a changed number, a clause added to the Daily remember pass section, or a new line in the skill file.

**Production code:**
- `agents/skills/session-rem/SKILL.md` (Task 1)

**Tests:**
- none; prose change

**Plan-related extension:** Follow direct references if the `distill` constants or the Monthly distill Gather heading are renamed on the execution base.

**Out of scope; reject unless plan-related:**
- `agents/skills/session-rem/scripts/session_digest.py` and its tests, the learn skill, `docs/maintenance/recurring-tasks/session-rem.md`: owned by other work.

## Validation Commands

Run on the committed task branch before landing.

```bash
git diff --check main...HEAD
git diff --stat main...HEAD
python3 scripts/skill_text_budget.py --check
test "$(wc -l < agents/skills/session-rem/SKILL.md)" -le "$(git show main:agents/skills/session-rem/SKILL.md | wc -l)"
test "$(grep -n 'evidence bar' agents/skills/session-rem/SKILL.md | head -1 | cut -d: -f1)" -gt "$(grep -n '^## Monthly distill pass' agents/skills/session-rem/SKILL.md | cut -d: -f1)"
test "$(sed -n '/^## Terms/,/^## Configuration/p' agents/skills/session-rem/SKILL.md | grep -ciE 'distinct|evidence bar')" -eq 0
grep -c "evidence bar" agents/skills/session-rem/SKILL.md
grep -n "3 distinct sessions on 2 distinct days" agents/skills/session-rem/SKILL.md
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/session-rem/SKILL.md
bash scripts/scan-public-hygiene.sh
```

Expect clean checks. The stat shows this plan file and the one skill file. The two `test` lines are the placement witnesses: both fail on the base (the first hit is at the Terms entry, and the Terms list holds the numbers) and both pass after the edit. The `evidence bar` count is 1 on the base and after, so the count alone does not show the move. The numbers phrase has one hit, after the `## Monthly distill pass` heading. The size line is informational.

### Task 1: Move the evidence bar to the Monthly distill step

Context surface: the plan's Terms, this task, and Standing constraints.

Files:
- `agents/skills/session-rem/SKILL.md`

- [x] On the execution base, read the candidate Terms entry and the Monthly distill Gather step. If the shared Terms list already holds no threshold and the Monthly distill pass already states the bar, record that in the execution report and stop. Otherwise continue. [class: IMPLEMENTATION_REQUIRED]
- [x] In the candidate Terms entry, remove the clause that states the evidence bar and keep what a candidate is. In the Monthly distill Gather step, insert one clause inside the sentence that starts "When the due rule holds, run the `distill` command", before its closing colon, so the code fence below it is untouched. The clause says the command's computed candidates each show 3 distinct sessions on 2 distinct days, the evidence bar. Scope it to the computed candidates, because the Propose step judges a fourth class that the command does not list. The clause adds no line to the file. Add no text to the Daily remember pass section. [class: IMPLEMENTATION_REQUIRED]
- [x] Given the edited file, expects both placement tests in Validation Commands to pass, the numbers phrase byte-equal with one hit, the candidate Terms entry free of any threshold, and a diff with hunks only in the Terms list and the Monthly distill Gather step. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation commands and read both edited spans once for wording that contradicts the `distill` constants or reads as a daily rule. If the line count cannot stay at or below the base without deleting a duty, stop and report the counts. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `session-rem: move the evidence bar into the monthly pass`

## Disposition of question file

Resolution: lean. No question file names this plan. Its origin row is `docs/history/backlog/2026-12-13-session-rem-daily-pass-no-filing-threshold.md`, deleted in this archive commit. Deciding commit: 2aa263a33 on main. Phase 3 round 1 (staging `.ai-playbook/reviews/2026-12-18-session-rem-daily-pass-filing-threshold-code-review-r1.md`): zero blocking findings, two Low findings deferred with reasons. Execution note: `.ai-playbook/reviews/2026-12-18-plan-review-session-rem-daily-pass-filing-threshold-exec-r1.md`.
