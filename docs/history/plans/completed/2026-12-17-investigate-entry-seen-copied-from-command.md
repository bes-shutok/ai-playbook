# Plan: Ask the investigate entry's Seen answer to carry the Seen command's own line

Backlog origin: docs/history/backlog/2026-12-15-investigate-entry-seen-count-written-by-hand.md
Driving force: reliability
Surface: agents/skills/investigate/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/investigate/SKILL.md:43 fd9b19149
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-17-plan-review-investigate-entry-seen-copied-from-command-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes

## Terms

- Seen command: `python3 scripts/cause_check.py seen --repo . --exclude <origin file> <surface>...`. It prints `seen: N` on its first line, then one `match:` line per matching item, then `OUTCOME: pass`.
- Seen answer: answer 1 of the cause check that an investigate entry carries under `Cause check:`.
- Hand count: a Seen answer that the author typed from memory or from the run's own records, so it is not the command's number.
- Stage 2 sentence: the one long bullet in `agents/skills/investigate/SKILL.md` (line 43) that tells the investigator to compute Seen with the command and to read T1 from it.
- Anchor: the exact text `T1 comes from that count, and T2 to T4 are judged`, which occurs once in that file today.
- Probe: a command run on the real tree before the plan states a fact, with its output cited in Gist & Examples.
- Dry patch: the planned edit applied to the real file, measured, and then undone with `git checkout --`.
- Budget gate: `scripts/skill_text_budget.py --check`. A ceiling breach blocks; a ratchet row is advisory.
- Admission witness rule: the `AGENTS.md` rule that new machinery needs a witness from another project or an answered question file.
- Checker arm: a new check in `scripts/check_investigate_entries.py`. This plan rejects it.
- Plan-side recompute: the step where the plan author runs the Seen command again when the plan is authored. It stays as the backstop.

## Why

An investigate entry decides at investigate time whether trigger T1 fired, and a fired trigger never routes the entry to the exec lane. Three entries wrote a Seen number taken from their own run, `Seen: 1`, and answered `T1 no`. The command gave 41 for the claim slug entry (the origin row) and 43 for the closeout entry (probe 1 below). The Stage 2 sentence names the command but says nothing about where its output goes in the entry, and the entry checker reads no Seen value. So the number is authored, and nothing before plan authoring compares it with the command.

## Gist & Examples

TLDR: tighten the one Stage 2 sentence so the entry's Seen answer opens with the command's own `seen: N` line, copied and not recounted, inside the existing line and with no new line or checker; driving force: reliability.

**Before:** the Stage 2 sentence ends its Seen duty with "T1 comes from that count". Probe 1 (2026-12-17): the open entry `docs/history/prompts/plan/2026-12-14-execution-child-closeout-and-unmerged-delete.md` has the answer `Seen: 1` with the note that the count comes from the run's own records. The command over its surface `agents/skills/maintenance/template-execution.md` prints `seen: 43`. A reader cannot tell from the entry which of the two numbers is the computed one.

**After:** the sentence also says that the entry's Seen answer opens with the command's own `seen: N` line, copied and never recounted, and that a count from the run's own records is not a Seen answer. A hand count then shows itself, because it has no `seen:` line from the command. The plan-side recompute stays as the backstop.

The edit, exact (the anchor is replaced by the new text, nothing else on the line changes):

- Anchor: `T1 comes from that count, and T2 to T4 are judged`
- New text: ``T1 comes from that count, and the entry's Seen answer opens with the command's own `seen: N` line, copied and never recounted (a count from the run's own records is not a Seen answer); T2 to T4 are judged``

Examples (probes of 2026-12-17 on the unedited tree, run in the worktree outside the sandbox):

- Probe 1, the command's shape: over `agents/skills/investigate/SKILL.md` with the origin row excluded it prints `seen: 18` first before this plan file existed (19 once the plan file names the skill in its first lines), then `match:` lines, then `OUTCOME: pass`. Over `agents/skills/maintenance/template-execution.md` it prints `seen: 43`.
- Probe 2, a dry patch of the edit on the real file: the anchor occurs once; `git diff --numstat` shows `1 1` (one line added, one removed, net 0); the skill-text budget gate reports 0 ceiling breaches and the same 7 advisory ratchet rows before and after, with no row for the investigate skill. The file was restored with `git checkout --`.
- Probe 3, the suites the edit could touch: `scripts/test_check_investigate_entries.py`, `scripts/test_cause_check.py`, and `scripts/test_skill_text_budget.py` give 193 passed, 110 subtests passed on the unedited tree. No test or script reads the Stage 2 sentence: a search of `agents`, `scripts`, `docs/maintenance`, and `AGENTS.md` finds the phrase only in the skill and the Seen output shape in `agents/skills/root-cause/SKILL.md:42` and `scripts/cause_check.py:8`.

Rejected shapes, each with its evidence:

- Add a checker arm to `scripts/check_investigate_entries.py` that fails an entry whose Seen line lacks the `seen: N` shape. Rejected: a typed number passes a shape check, and a value check needs a git read in a script that has none today (`rg -i seen scripts/check_investigate_entries.py` finds nothing). The witnesses are three entries in this repository and no wrong plan came from a late catch, so the admission witness rule (`AGENTS.md`, Machinery admission protocol) would not admit the arm. The origin row prices it the same way.
- Remove the Seen answer from the entry and leave T1 to the plan author. Rejected: T1 decides at investigate time whether the entry may route to the exec lane, and Stage 4 of the skill says a fired trigger never routes there (`agents/skills/investigate/SKILL.md:64`).
- Keep the plan-side recompute as the only control. Rejected as the whole answer: three entries carried a wrong T1 into the queue, and a plan author who trusts the entry skips the cause pass. The recompute stays as the backstop (`docs/history/plans/2026-12-15-execution-brief-claim-slug-from-dated-plan.md` recomputed 41 and ran lean).

## Outcome

Aim: the Seen answer in an investigate entry is visibly the command's number.

- The Stage 2 sentence tells the investigator to open the Seen answer with the command's own `seen: N` line, copied and never recounted.
- The same sentence says that a count from the run's own records is not a Seen answer.
- The edit is inside the existing line: no new line, no new section, no script change.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing condition. It adds one clause to a sentence that already orders the Seen command.

Follow-up disposition: the two open entries that carry a hand count (`2026-12-14-lean-claim-unmeasured-before-certification.md` and `2026-12-14-execution-child-closeout-and-unmerged-delete.md` under `docs/history/prompts/plan/`) are not edited here; their plan authors recompute Seen with the command. If a fourth hand count appears in a new entry after this plan lands, the next step is a witness-backed checker arm with its admission fields. This plan does not build or schedule that arm.

## Assumptions

- assume the clause is the output form of an existing duty and not a new duty; basis: the duty's home is `agents/skills/root-cause/SKILL.md:53`, which already says the Seen answer is "the number from the command above", and Stage 2 only restates it at the point of use. The Stage 2 sentence already orders "Compute Seen with the `root-cause` skill's Seen command" and "T1 comes from that count". The edit adds where that number is written and what does not count, in the same sentence, and the net line change is zero (probe 2). The strongest counter-reading is that the clause is a duty sentence, which the admission witness rule counts as machinery, and the only witnesses are in this repository. The answer is the delete option: removing the Seen answer is rejected above, and the remaining lean choice is to leave the sentence as it is, which three entries show does not hold. The reviewers challenge T2.
- assume the fix is at cause level; backward check: in each of the three earlier entries the author read a Stage 2 sentence that named the command but gave the number no slot, and typed the run's own count. With the clause the author reads that the answer opens with the command's `seen: N` line and that a self-counted number is not a Seen answer, so the typed `Seen: 1` with its "run's own records" note contradicts the rule on its face to the author and to any reviewer. The clause lowers the chance and does not remove it (next assumption), so the plan-side recompute stays. The origin row says `level: symptom` for the missing check; the cause this plan fixes is the one fact with two sources, the number.
- assume the command's first output line is stable; basis: probe 1 and `scripts/cause_check.py:8`, and `agents/skills/root-cause/SKILL.md:42` states that the command prints `seen: N`.
- assume no test pins the sentence's wording; basis: probe 3 (the three suites pass unedited, and a search finds no pin).
- assume an author can still type `seen: 1` by hand; basis: the entry checker reads no Seen value. The clause makes a hand count visible and does not stop it. This is the accepted limit, and the plan-side recompute covers it.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- clarity: a reader of the Stage 2 sentence knows where the command's number goes in the entry and that a self-counted number is not a Seen answer.
- simplicity: net non-test harness lines at zero or below; no new line, script, field, or test.
- safety: the three suites and the skill-text budget gate give the same results as before the edit.

**Done when:**
- The anchor was replaced once and the new clause occurs once in `agents/skills/investigate/SKILL.md`.
- `git diff --numstat` against the merge base shows equal added and removed counts for that file.
- The three suites pass and the budget gate reports 0 ceiling breaches.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- none

**Tests:**
- none

**Docs:**
- `agents/skills/investigate/SKILL.md` (Task 1, the Stage 2 sentence only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/check_investigate_entries.py` and `scripts/cause_check.py`.
- The two open entries that carry a hand count, and any other prompt entry.
- Other sentences of the investigate skill.

## Validation Commands

```bash
sed -n 43p agents/skills/investigate/SKILL.md | grep -c "never recounted"
git diff --numstat "$(git merge-base HEAD main)" -- agents/skills/investigate/SKILL.md
$HOME/.agents/venvs/ai-playbook-test/bin/python3 -m pytest scripts/test_check_investigate_entries.py scripts/test_cause_check.py scripts/test_skill_text_budget.py -q
python3 scripts/skill_text_budget.py --check --suite
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/investigate/SKILL.md
```

Expected: the first prints 1; the second prints equal added and removed counts; the third passes; the fourth prints 0 ceiling breaches; the fifth exits 0.

### Task 1: Put the command's own line into the Stage 2 sentence

Context surface: the plan's Terms, this task, and Gist & Examples; referenced, never restated.

Files:
- `agents/skills/investigate/SKILL.md`

- [x] Re-run the dry patch of probe 2 on the unedited file, outside the sandbox: given the anchor, expects it occurs once, `git diff --numstat` shows `1 1`, and the budget gate shows 0 ceiling breaches. Restore the file with `git checkout --`. Any other result stops the task and corrects the plan. [class: REPOSITORY_TEST]
- [x] Replace the anchor with the new text from Gist & Examples, in place on the same physical line, with the Edit tool (no new line, no helper). Given the edit, expects the first Validation Command (the grep anchored on line 43) to print 1 and the numstat to show equal added and removed counts. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands: given the edit, expects the results stated there. A positive net line count or a budget breach stops the task and goes to the operator. [class: REPOSITORY_TEST]
- [x] Commit: `investigate: ask the entry's Seen answer to open with the command's own line` [class: IMPLEMENTATION_REQUIRED]

## Disposition

Executed 2026-12-18. The Stage 2 sentence now carries the clause in place. Result: the clause occurs once on line 43, numstat is 1/1 (net 0), the three suites pass (197 passed, 110 subtests), the budget gate shows 0 ceiling breaches, and the em-dash and hygiene scans exit 0. The two open entries with a hand count were not edited, as the plan states.

## Disposition of question file

None: the plan names no question file.
