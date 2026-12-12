# Plan: Review Loop Follows the Panel Floor and Reports an Unreviewed Head

Backlog origins (scope of record):
- `docs/history/backlog/2026-12-12-review-panel-downsized-on-risk-bearing-rounds.md`
- `docs/history/backlog/2026-12-12-branch-published-while-last-review-says-not-ready.md`
Driving force: code-quality
Surface: agents/skills/review-loop/SKILL.md, agents/skills/review-agents/review-panel-selection.md, scripts/test_review_agent_normative_example_selection.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`
Execution dependency: docs/history/plans/2026-12-12-narrow-drop-for-rule-backed-and-operator-facing-findings.md (land first)
Execution dependency: docs/history/plans/2026-12-12-review-catalog-lines-for-five-stack-run-gaps.md (land first)
Plan review record: `.ai-playbook/reviews/2026-12-12-plan-review-review-loop-ignores-panel-floor-and-unreviewed-head-r*.md`
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (728eddcd6)

## Terms

- Review loop: the repeat review and fix cycle of `agents/skills/review-loop/SKILL.md`.
- Panel: the set of review workers that one round launches.
- Risk-signal floor: the `### Risk-signal floor` section of `agents/skills/review-agents/review-panel-selection.md`. When a diff has a risk signal, it sets a minimum panel and overrides a focused panel.
- Risk signal: a property of a diff, such as a public API change or a security boundary, that forces a wider panel.
- Targeted round: a round after fixes that runs only some workers (Rules item 2 of the loop).
- Final pass: the fresh review of the committed head that a loop runs before it exits.
- Unreviewed head: a branch head commit that is not the head named in the Metadata of the last review record.
- Exit report: the closing statement of a loop (Cap and exit step 5 of the loop): rounds, counts, and findings left.
- Added shapes: the four diff shapes that Task 2 adds to the floor as one risk signal: a concurrent or transactional mutation of shared state, a lock or claim, a fail-open path, and log redaction.
- Witnessed run: the single consumer-project stacked run that the two origin rows describe. It ran in a project other than this repository.

## Why

The loop tells its final pass to use a panel "selected for the change size". It never points at the Risk-signal floor, and the floor does not list the diff shapes that the witnessed run had. The loop also exits after a fix with no review of that fix, and its exit report does not say so.

## Gist & Examples

TLDR: Point Rules item 2 of the loop at the Risk-signal floor, add the missing diff shapes to the floor, and make the exit report say when the head is unreviewed, so a risky branch is not called clean (driving force: code-quality).

Before: Rules item 2 reads "The final pass uses the full panel selected for the change size". A diff that adds a fail-open path or changes log redaction can run with 4, 2, or 1 workers, because the floor list has no entry for those shapes. A loop that reaches the cap fixes its last findings and ends with a commit that no review names. Its exit report lists only blocking findings left.

After: Rules item 2 reads "The final pass uses the full panel that `review-agents/review-panel-selection.md` selects. Its Risk-signal floor, read from the full `BASE...HEAD` diff, overrides this allowance on every round." The final pass stays a fresh full-digest round, so its panel does not shrink. The floor list also gains the added shapes, which count as one signal together. A consumer diff with none of them adds no signal. The exit report adds one clause: whether committed `HEAD` is the head named in the Metadata of the last review record. When a commit follows that head, the report says "not ready to publish" and names the matched floor shape when there is one. A rebase or squash also changes the head, so it reports the same. When the diff matches the floor, the report advises the user to start a new review run on the committed head before any push. The advice goes in the exit report only. An unattended stack run does not read it. The current loop starts no further round (Cap and exit step 4 and its anti-pattern stay as they are). Push stays an explicit user instruction (Rules item 5). The clause blocks nothing.

Cost: a round on a diff with an added shape runs four workers instead of fewer. Each loop report gains one clause. The per-task effect is in Gate delta.

## Outcome

A review loop no longer calls a risky diff clean on a thin panel, and it tells the user when its last commit was never reviewed.

- Rules item 2 and the floor read as one policy: the loop points at the floor instead of a size-based phrase.
- The floor names the diff shapes that the witnessed run had, so those rounds run the floor worker set.
- The exit report states whether the head is reviewed, and says "not ready to publish" when it is not.

Gate delta: adds one report-only clause to Cap and exit step 5 and widens the floor's risk-signal list by one sentence. It adds no refusal, hard gate, fence, field, script, or blocker. It removes the size-based phrase in Rules item 2 and the duplicate "concurrency or transactional mutator marker" clause in the Tier H row, so the tier row and the floor read one list. Per-task effect on execute-plan Tier H selection: that tier reads "any risk signal", so a task that adds a fail-open path or log redaction moves from Tier M to Tier H (four workers instead of two). A task with a lock, a claim, or a concurrent or transactional mutation was already Tier H through the marker clause, so it is unchanged. The added shapes count as one signal, so they alone never reach the two-signal full panel. Net harness lines: zero in `agents/skills/review-loop/SKILL.md` and `agents/skills/review-agents/review-panel-selection.md` (rewording in place, no new lines). Bytes still grow by an estimated 350 in the loop file and 100 in the selection file; both stay far under their ratchet caps. Witness: the answered question `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` and the witnessed run in the two origin rows (a project other than this repository): three PRs reviewed with 4, 2, and 1 workers, external reviewers then found four issues in the omitted lenses, and one security-sensitive fix was published after a `ready=no` record and needed seven external rounds. Expected catch frequency: the floor clause applies to each loop round on a diff with an added shape; the exit clause applies to each loop that ends with a fix after its final pass, which exit rule 4 makes the normal case at the cap. False-positive cost: one or two extra workers on a flagged diff, and one report clause per loop. Review date: 2027-03-12. Both additions are report-only or panel-widening, so they add no blocker.

## Assumptions

- Premise check (origin prompt). The origin rows call the thin rounds "review-loop rounds". But one row counts ten rounds, and the default cap in the Cap and exit table of `agents/skills/review-loop/SKILL.md` is 3. One row also records that the run used a different agent runtime. The rows record no cap and no loop text. So this plan does not claim that the witnessed run followed the on-disk loop. It narrows to the fixes that read as true on disk, each read directly: Rules item 2 says "selected for the change size" and never names the floor; Cap and exit step 4 ends with a final pass and then "Fix or drop each blocking finding it reports", so the last fix is unreviewed by design; the floor list in `### Risk-signal floor` has no entry for a mutation of shared state, a lock or claim, a fail-open path, or log redaction. Two row details need no text change. The 1-worker "inline reviewer" round already breaks on-disk Rules item 1 (no inline replacement of the panel). The "first round on each PR is full" candidate already holds, because round 1 takes the panel from the selection file and the floor applies to it.
- The floor reads the full `BASE...HEAD` diff in a loop. Basis: loop Step 0 sets the diff scope to `git diff ${BASE_BRANCH}...HEAD` for every round, and the floor derives signals from "the current diff". Task 1 states this in Rules item 2, so a fix delta that touches only docs cannot hide a risk signal that the branch carries.
- The Tier H row keeps "or a public-contract change". Only the "concurrency or transactional mutator marker" clause is deleted, and it loses no coverage: the added floor clause names "a concurrent or transactional mutation of shared state" and "a lock or claim" as shapes of their own, so a concurrent or transactional mutator still matches a floor shape and stays Tier H. Basis: the floor names a public API, but a public-contract change is a wider idea, and the origin prompt asks only for the duplicate marker wording to go. The premortem rule that loads `premortem` for concurrency scope (the execute-plan override in the same file, and `agents/skills/execute-plan/launch-rules-and-gates.md`) is a different rule and stays unchanged.
- The Tier H row is pinned verbatim by `scripts/test_review_agent_normative_example_selection.py` (`TIER_ROW_SPANS`, third entry). Task 2 retargets that span in the same commit as the row edit. Probe: that test passes today (6 tests, OK) and fails on any edit to the row.
- Execution order, adjudicated from the sibling plan files. This plan executes after `2026-12-12-narrow-drop-for-rule-backed-and-operator-facing-findings` and after `2026-12-12-review-catalog-lines-for-five-stack-run-gaps`; the header declares both as `Execution dependency:` lines (first token is the producer plan path). Reason for the first: both plans edit Cap and exit step 5 of `agents/skills/review-loop/SKILL.md`. That sibling rewords the drop sentence and adds a clause for returned-for-ask findings; this plan adds its clause after them. Reason for the second: both plans edit `agents/skills/review-agents/review-panel-selection.md`. That sibling edits the `documentation` lens two-phase section; this plan edits the floor's signal sentence and the Tier H row. The sections differ, so no textual overlap is expected. Task 3 anchors on the sentence that ends "... in the exit report." and never on a line number. Execution re-reads the landed form of that list item and appends the new clause after its final sentence. A textual conflict at landing stops under the landing helper's retry-once-then-report rule. The sibling plans are not edited here.
- Head comparison source: the loop's own record paragraph (the paragraph after `Path:` in `agents/skills/review-loop/SKILL.md`, line 77 on main at 25ef0fb34) requires base and head SHAs in the record's Metadata. So the clause compares `HEAD` with that SHA and adds no record field. `review-staging` lists no head line, and this plan does not rely on it.
- Why the clause keys on the head comparison only: the same paragraph says the round verdict is the verdict before fixes. A clause keyed on `ready=no` would report every loop that fixed its round findings, including a loop whose fix commit a later record already names. A final pass that reports blocking findings and drops all of them leaves no commit after the record, and the exit report already states any blocking finding left.
- Scope of the advice: it lives in the exit report only. An unattended stack run (`agents/skills/execute-plan-stack/SKILL.md`) does not read a loop's exit report, so the advice does not reach it. A stack-publish gate is out of scope here. The neighbor plan `docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md` works in that skill and adds warning-only record checks, so it is the nearest home if a later plan adds one.
- Why the added shapes are narrow: an earlier draft listed a message consumer and any shared or persisted state. Those match most service diffs, so two signals would become the norm and targeted rounds would disappear. The clause lists only mutation, lock or claim, fail-open, and redaction shapes, and counts them as one signal. A consumer diff that mutates shared state under a lock or claim still matches. The existing floor already lists "a serializer or message converter".
- Neighbor, not duplicated: the entry `docs/history/prompts/plan/2026-12-09-review-duty-keyed-to-workflow-name.md` (branch `plan/review-duty-keyed-to-workflow-name`) also edits the loop, in Rules item 3 and the step 3 row of One iteration. This plan edits Rules item 2 and Cap and exit step 5 only. The plan authored second reads the landed text of the first.
- Coverage check, no overlap: the open plan `docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md` works inside `agents/skills/execute-plan-stack/SKILL.md` and adds warning-only record checks; it does not touch the loop, the floor, or a publish step. The open plan `docs/history/plans/2026-12-11-plan-premise-probes-and-rule-deviation.md` is about plan review.
- Twin sync: `~/.claude/skills` resolves to `agents/skills` in the primary checkout (an aliased twin), so no task writes a second copy; the landing carries the bytes.
- Design input: the entry `docs/history/prompts/plan/2026-12-12-review-loop-ignores-panel-floor-and-unreviewed-head.md`. Its standing pre-authorization applies: recommended options are accepted, and no root-cause ask condition (A1 to A5) fired.
- Rejected alternatives: a PR-creation gate that refuses on `ready=no` (a new blocker with one witnessed run); putting the exit status in `agents/skills/doing-code-review/SKILL.md` (the loop consumes that verdict, and the loop owns the exit report); folding both rows into the open stack-run-gates plan (no task there touches the loop or the floor); a full panel on every round (the targeted-round allowance is landed cost control, and the floor already covers risky diffs); extending only the floor list (rule 2 would still never point at it); taking no action because the floor exists (the origin row records thin rounds on risky diffs); a `ready` field that a script reads before any push (no witnessed incident shows a hook catching more than a report line).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Single policy home: Rules item 2 points at the floor and restates no panel rule; the floor holds the one signal list, and the Tier H row holds no second list.
- Correctness of the report clause: the head comparison uses the head SHA that the review record's Metadata already carries (the record paragraph of the loop file); no new record field, and the clause never keys on the record's `ready` field.
- Cost control: the targeted-round allowance stays for diffs with no risk signal.
- Net size: zero net lines in both skill files, and both stay under their ratchet caps in `scripts/skill_text_budget_caps.json`.

**Done when:**
- Rules item 2 in `agents/skills/review-loop/SKILL.md` no longer contains "selected for the change size" and names the Risk-signal floor and the full `BASE...HEAD` diff.
- The floor in `agents/skills/review-agents/review-panel-selection.md` names the added shapes as one signal, and the Tier H row no longer contains "concurrency or transactional mutator marker".
- `python3 -m unittest scripts.test_review_agent_normative_example_selection scripts.test_review_agent_doors` passes with the retargeted Tier H span.
- Cap and exit step 5 carries the head-status clause with "not ready to publish", the floor recommendation, and the statement that it blocks nothing. One `grep -c` per phrase in Validation Commands prints 0 before and at least 1 after.

**Ship when:**
- Review date 2027-03-12: count the loop runs that reported "not ready to publish" and the rounds that ran the floor set on an added shape; keep, narrow, or delete the clause by that count. This is a read-only check by the operator, not a checklist task. [class: OPERATIONS_FOLLOW_UP]; evidence owner: the operator; closure condition: the count is read from the review records of loops that ran after landing.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/review-loop/SKILL.md` (Task 1, Task 3)
- `agents/skills/review-agents/review-panel-selection.md` (Task 2)

**Tests:**
- `scripts/test_review_agent_normative_example_selection.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Frozen:** in `agents/skills/review-loop/SKILL.md`, all text other than Rules item 2 and Cap and exit step 5 is frozen against this plan's edits. In `agents/skills/review-agents/review-panel-selection.md`, this plan edits only the floor's signal sentence and the Tier H row. Text that a sibling plan landed first, such as the `documentation` lens two-phase section, is not this plan's, and a finding about it is out of scope. All other text is frozen. Reject any review finding that asks to change frozen text, and route it per the loop's own step 5 (backlog item when not related to the change).

**Out of scope; reject unless plan-related:**
- `agents/skills/doing-code-review/SKILL.md`; the loop consumes its verdict, and no exit-status duty goes there.
- `agents/skills/execute-plan-stack/SKILL.md`; owned by the open stack-run-gates plan.
- `agents/skills/execute-plan/launch-rules-and-gates.md`; the premortem-for-concurrency rule is a different rule.

## Validation Commands

```bash
python3 -m unittest scripts.test_review_agent_normative_example_selection scripts.test_review_agent_doors scripts.test_harness_policy_contract
python3 scripts/skill_text_budget.py --check
python3 scripts/check_sentence_length.py agents/skills/review-loop/SKILL.md agents/skills/review-agents/review-panel-selection.md
git diff --numstat "$(git log -1 --format=%H --grep='^fix: point review-loop Rules item 2')^" HEAD -- agents/skills/review-loop/SKILL.md agents/skills/review-agents/review-panel-selection.md
git diff --name-only "$(git log -1 --format=%H --grep='^fix: point review-loop Rules item 2')^" HEAD -- agents/skills/execute-plan-stack
grep -rn "selected for the change size\|concurrency or transactional mutator marker" agents scripts
grep -c "Risk-signal floor" agents/skills/review-loop/SKILL.md
grep -c "not ready to publish" agents/skills/review-loop/SKILL.md
grep -c "start a new review run on the committed head before any push" agents/skills/review-loop/SKILL.md
grep -c "This clause blocks nothing" agents/skills/review-loop/SKILL.md
grep -c "One more signal covers any of: a concurrent or transactional mutation of shared state, a lock or claim, a fail-open path, or log redaction" agents/skills/review-agents/review-panel-selection.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh --files agents/skills/review-loop/SKILL.md agents/skills/review-agents/review-panel-selection.md scripts/test_review_agent_normative_example_selection.py
```

The numstat command is scoped to this plan's own task commits (from the parent of the Task 1 commit), so lines that the sibling plans landed first do not count. It shows equal added and deleted counts on the two skill files (zero net lines). The name-only command prints nothing, because no task touches the stack skill. The first grep finds no match after Tasks 1 and 2. Each `grep -c` prints 0 before the edits (probed on the unedited files: 0 for each of the five) and at least 1 after them, so each count discriminates its own edit and none passes on the unedited files. The sentence-length report is advisory. The unedited files already list sentences over 25 words, so compare against that baseline: the edited lines (Rules item 2, Cap and exit step 5, the floor signal sentence) gain no sentence over 25 words. The focused unit tests are the suite for this plan (`test_suite_policy` is `focused-never-full`).

### Task 1: Point Rules item 2 of the loop at the Risk-signal floor

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/review-loop/SKILL.md`

Primary class anchors:
- Rules item 2 (**Targeted rounds**) of the `## Rules` list in `agents/skills/review-loop/SKILL.md`

- [ ] Rules item 2 delivers the floor pointer: given the loop file after the edit, expects Rules item 2 to keep its targeted-round allowance sentence unchanged, to contain no "selected for the change size", and to read "The final pass uses the full panel that `review-agents/review-panel-selection.md` selects. Its Risk-signal floor, read from the full `BASE...HEAD` diff, overrides this allowance on every round." [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a branch whose `BASE...HEAD` diff has a risk signal and whose fix commit changes only docs, expects Rules item 2 as edited to say that the floor, read from the full `BASE...HEAD` diff, overrides the targeted-round allowance (manual read of the edited Rules item 2 against this scenario; the `grep -c "Risk-signal floor"` count is its mechanical check) [class: IMPLEMENTATION_REQUIRED]
- [ ] Net-size witness: given the edit, expects `git diff --numstat "$(git log -1 --format=%H --grep='^fix: point review-loop Rules item 2')^" HEAD -- agents/skills/review-loop/SKILL.md` to show as many added as deleted lines (rewording in place) [class: REPOSITORY_TEST]
- [ ] Run `grep -rn "selected for the change size\|concurrency or transactional mutator marker" agents scripts` and `grep -c "Risk-signal floor" agents/skills/review-loop/SKILL.md` from Validation Commands, expect RED before the edit (one match for the first phrase, a zero count) and GREEN after (no match for it, a count of at least 1) [class: REPOSITORY_TEST]
- [ ] Write the rewording of Rules item 2 in place [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `fix: point review-loop Rules item 2 at the risk-signal floor instead of change size`

### Task 2: Add the missing diff shapes to the floor and retarget the Tier H pin

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Review tier: H

Files:
- `agents/skills/review-agents/review-panel-selection.md`
- `scripts/test_review_agent_normative_example_selection.py`

Primary class anchors:
- The `### Risk-signal floor` section and the Tier H row of the `### Per-task intermediate review selection` table in `agents/skills/review-agents/review-panel-selection.md`
- `TIER_ROW_SPANS` in `scripts/test_review_agent_normative_example_selection.py`

- [ ] Tier H row pin: given the Tier H row after the edit, expects the row to read "any risk signal or a public-contract change" (the marker clause deleted, the worker-set cell unchanged), and expects `TIER_ROW_SPANS` to carry that exact row, so the Tier H span test passes [class: REPOSITORY_TEST]
- [ ] Floor list delivers the added shapes: given the floor's signal sentence after the edit, expects the existing sentence to stay unchanged and expects a new sentence on the same line, "One more signal covers any of: a concurrent or transactional mutation of shared state, a lock or claim, a fail-open path, or log redaction."; the matching `grep -c` from Validation Commands prints 0 before the edit and 1 after it [class: IMPLEMENTATION_REQUIRED]
- [ ] Count witness: given a diff that adds only a lock and a fail-open path, expects exactly one risk signal, so the worker set is the four-worker floor set and not the full panel; given the same diff plus a public API change, expects two signals and the full five-worker panel (manual read of the edited floor against both diffs) [class: IMPLEMENTATION_REQUIRED]
- [ ] Narrowness witness: given a diff that adds a message consumer with no mutation of shared state, no lock or claim, no fail-open path, and no log redaction, expects no added-shape match and no new signal (manual read of the edited floor) [class: IMPLEMENTATION_REQUIRED]
- [ ] Docs-only boundary witness: given the file after the edit, expects the Boundary paragraph and the every-tier exception sentence to be byte-unchanged (the existing span tests for them stay GREEN), so docs-only focused panels stay valid [class: REPOSITORY_TEST]
- [ ] Tier H coverage witness: given a task that adds a concurrent or transactional mutation of shared state, or a lock or claim, expects it to match the added floor sentence and so to stay Tier H, not fall to Tier M; given a task that adds a fail-open path or log redaction, expects it to move from Tier M to Tier H (manual read of the edited floor sentence and Tier H row) [class: IMPLEMENTATION_REQUIRED]
- [ ] Run `python3 -m unittest scripts.test_review_agent_normative_example_selection scripts.test_review_agent_doors`, expect RED after retargeting the test span first and before the row edit [class: REPOSITORY_TEST]
- [ ] Edit the Tier H row and the floor sentence in place (no new line), then run the same command, expect GREEN [class: IMPLEMENTATION_REQUIRED]
- [ ] Run `grep -rn "selected for the change size\|concurrency or transactional mutator marker" agents scripts` and the `grep -c "One more signal covers any of: a concurrent or transactional mutation of shared state, a lock or claim, a fail-open path, or log redaction" agents/skills/review-agents/review-panel-selection.md` count from Validation Commands, expect no match for the first and a count of 1 for the second [class: REPOSITORY_TEST]
- [ ] Commit: `fix: add mutation, lock, fail-open, and redaction shapes to the risk-signal floor`

### Task 3: Report an unreviewed head at loop exit

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/review-loop/SKILL.md`

Primary class anchors:
- Cap and exit step 5 of the `## Cap and exit` list in `agents/skills/review-loop/SKILL.md`

- [ ] Head-status clause: given a loop that ends with a fix commit after its last review record, expects Cap and exit step 5 to tell the report to state whether committed `HEAD` is the head named in that record's Metadata, and to say "not ready to publish" and name the matched floor shape when there is one; given a rebase or squash after the record, expects the same statement; the `grep -c "not ready to publish" agents/skills/review-loop/SKILL.md` count prints 0 before the edit and at least 1 after it [class: IMPLEMENTATION_REQUIRED]
- [ ] Head-only key witness: given a last record whose Metadata head equals committed `HEAD`, expects the clause to add no "not ready to publish" statement, whatever the record's `ready` field says; the clause text never names `ready=no` (manual read of the edited step) [class: IMPLEMENTATION_REQUIRED]
- [ ] Recommendation witness: given a diff that matches the Risk-signal floor, expects the clause to advise the user to start a new review run on the committed head before any push and to state that this loop starts no further round, so Cap and exit step 4 and the anti-pattern "Starting a new round after the final pass" stay true; given a diff that does not match, expects no such advice; the `grep -c "start a new review run on the committed head before any push" agents/skills/review-loop/SKILL.md` count prints 0 before the edit and at least 1 after it [class: IMPLEMENTATION_REQUIRED]
- [ ] Report-only witness: given the clause after the edit, expects it to state that it blocks nothing and that push stays an explicit user instruction under Rules item 5, with no new gate, refusal, or record field; the `grep -c "This clause blocks nothing" agents/skills/review-loop/SKILL.md` count prints 0 before the edit and at least 1 after it [class: IMPLEMENTATION_REQUIRED]
- [ ] Exit-report-only witness: given the commit range of Tasks 1 to 3, expects `git diff --name-only "$(git log -1 --format=%H --grep='^fix: point review-loop Rules item 2')^" HEAD -- agents/skills/execute-plan-stack` to print nothing, so the advice reaches no stack-publish path [class: REPOSITORY_TEST]
- [ ] Anchor on the sentence that ends "... in the exit report." in the landed form of the file (on main: "State the final round, the fixed, dropped, and backlogged counts, and any blocking finding left, in the exit report."; the first sibling plan can extend the same list item), and append the clause after the final sentence of Cap and exit step 5, in the same list item, with no new line [class: IMPLEMENTATION_REQUIRED]
- [ ] Net-size witness: given Tasks 1 to 3 together, expects `git diff --numstat "$(git log -1 --format=%H --grep='^fix: point review-loop Rules item 2')^" HEAD -- agents/skills/review-loop/SKILL.md agents/skills/review-agents/review-panel-selection.md` to show equal added and deleted lines for each file [class: REPOSITORY_TEST]
- [ ] Run `python3 scripts/skill_text_budget.py --check`, expect no ceiling breach and no new advisory line for the two skill files [class: REPOSITORY_TEST]
- [ ] Run `python3 -m unittest scripts.test_review_agent_normative_example_selection scripts.test_review_agent_doors scripts.test_harness_policy_contract`, expect GREEN [class: REPOSITORY_TEST]
- [ ] Run `python3 scripts/check_sentence_length.py agents/skills/review-loop/SKILL.md agents/skills/review-agents/review-panel-selection.md` and compare with the baseline on main (advisory): the edited lines gain no sentence over 25 words [class: REPOSITORY_TEST]
- [ ] Run `bash scripts/check-no-em-dash.sh added-lines --base main` and `bash scripts/scan-public-hygiene.sh --files agents/skills/review-loop/SKILL.md agents/skills/review-agents/review-panel-selection.md scripts/test_review_agent_normative_example_selection.py`, expect both to pass [class: REPOSITORY_TEST]
- [ ] Commit: `fix: make the review-loop exit report say when the head was never reviewed`

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-12-review-panel-downsized-on-risk-bearing-rounds.md`: fixed by Tasks 1 and 2 (Rules item 2 points at the Risk-signal floor, and the floor names the mutation, lock or claim, fail-open, and log-redaction shapes as one signal). The row is deleted in the archive commit. Its inline-reviewer and first-round candidates needed no text change, as the plan Assumptions record.
- `docs/history/backlog/2026-12-12-branch-published-while-last-review-says-not-ready.md`: fixed by Task 3 (the exit report states whether committed `HEAD` is the reviewed head and says "not ready to publish" when it is not). The row is deleted in the archive commit.

## Disposition of question file

- Question file: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing policy answer; it stays in `answered/` because other plans and rows remain in its `for:` list). This plan was removed from its `for:` list in the archive commit.
- Resolution: operator.
- Operator answer: the standing defaults in that file settle recommended options for small priced net growth; no new question was asked for this plan.
- Deciding commit: none; the file is cited, not decided, by this plan.
