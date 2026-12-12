# Plan: Narrow the Drop Outcome for Rule-Backed and Operator-Facing Findings

Backlog origin: `docs/history/backlog/2026-12-12-related-low-findings-dropped-then-raised-externally.md`
Driving force: code-quality
Surface: agents/skills/receiving-review/SKILL.md, agents/skills/review-agents/severity-calibration.md, AGENTS.md, agents/skills/review-loop/SKILL.md, agents/skills/review-plan/SKILL.md, agents/skills/doing-code-review/SKILL.md, agents/skills/execute-plan/phase-3-review.md, agents/skills/execute-plan/recovery-and-integration.md, agents/skills/execute-plan/invocation-and-orchestration.md, agents/skills/execute-plan/subagent-prompts.md, agents/skills/execute-plan/implementation-loop.md, agents/skills/execute-plan/archive-and-cleanup.md, agents/skills/execute-plan-stack/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/2026-12-12-related-findings-that-break-a-project-rule.md`
Plan review record: the review series `.ai-playbook/reviews/2026-12-12-plan-review-narrow-drop-for-rule-backed-and-operator-facing-findings-r*.md` (the highest rN is authoritative).
Execution budget: 3h total, largest task 1.5h
Executed: yes (10696d083)

## Terms

- Related finding: a valid review finding about a file, behavior, contract, or record that the current change creates or modifies, or a defect the change introduced.
- Drop: the triage outcome `not important now`. The finding stays in the review record only and no one fixes it.
- Backlog admission: the rule in `agents/skills/receiving-review/SKILL.md` that today gives a related finding exactly two outcomes, fix or drop.
- Guideline pack: the company and project rule documents that a review loads before it judges a change.
- Operator-facing contract: a metric, an alert, a flag, a config default, or an operations document that people outside the code rely on. An operations document is a document operators follow to run or monitor the service.
- Rule-backed finding: a related finding that cites a rule of the loaded guideline pack, or that touches an operator-facing contract (its subject is such a contract, or its fix would change one). These two tests define the class and nothing else does.
- Returned for ask: the existing record for a finding that is held `pending` until the operator decides (`agents/skills/receiving-review/SKILL.md`, Fix-risk triage). A held finding is one in this state. No new record format is added.
- Cannot fix: the fix of a rule-backed finding needs a design decision. That means two or more fixes with different contract or behavior consequences, or a rule whose reading is ambiguous. Each held entry names the decision and the options.
- Unattended run: a run with no operator present, such as a maintenance child, or an execute-plan, stacked, or review-loop run that a maintenance child started. A run with an operator present is not unattended.
- Loop exit: the point where a review loop or a Phase 3 run stops and reports. In an interactive run, all held rule-backed findings of one loop go to the operator in one question at that point.
- Home of a rule: a file that states the rule or a pointer to it. The pointers are the places that name the drop outcome.
- Canonical home: the Backlog admission paragraph in `agents/skills/receiving-review/SKILL.md`. Every other home points at it.

## Why

A stacked run dropped six related findings as `not important now`, and external reviewers then raised all six. The review had already loaded the rules those findings broke, but the drop outcome stayed open for every non-blocking related finding.

## Gist & Examples

TLDR: A related finding that cites a loaded rule or touches an operator-facing contract can no longer be dropped, so it is fixed first and held only when the fix needs a design decision; this removes a repeat of external review rounds, for the code-quality force.

Before: a related finding "the flag default breaks the project rule that new flags default to off" is Low and non-blocking, so the run drops it as `not important now`. External review raises it later.

After: the same finding is rule-backed. The run fixes the default. When the fix needs a design decision, the finding is held as returned for ask: an interactive run asks the operator once at loop exit; an unattended run records it, lists it in the exit report and in the PR description when it writes one, and continues. If the operator decides not to fix it, it is dropped with the reason "operator decision" and not raised again for the branch. A missing metric or a flag default that a loaded rule requires also rates at least Medium, one level above the Low default of the severity table; other rows of the table can still rate it higher.

Unchanged: a related finding that is not rule-backed (for example a prose nit about a line the change wrote) still has both outcomes, fix or drop. A not-related finding still becomes a backlog item. A related finding with `blocking: true` is still never dropped as `not important now`.

## Outcome

Review runs stop discarding findings that break a loaded rule or an operator-facing contract.

- A rule-backed related finding is fixed in the run. When the fix needs a design decision, an interactive run asks the operator once per loop exit, and an unattended run lists the finding in the exit report and the PR description and continues.
- A missing metric or a rule-required flag default rates at least Medium instead of Low, so it is less likely to be treated as minor.
- Every home of the drop outcome points at one canonical paragraph, and none of them says that every related finding can be dropped.

Gate delta: no new gate, validator, refusal class, hard gate, fence, stop, schema field, record format, or question file. The plan adds one duty sentence class (the narrowed outcome), approved by the operator's answer in the question file named above, which also approves the change and its growth. The operator decision (2026-12-12, chat) in Assumptions fixes the two unattended cases: fix first, else list the finding and continue; and drop with the reason "operator decision" when the operator declines. The listing in the exit report and the PR description is one clause in text that already exists. Admission witness: one stacked run in a consumer project; six related findings were dropped, left to a later task, or fixed with a doc line only, and external reviewers raised all six. Expected catch frequency: each review run that meets a related finding that cites a loaded rule or an operator-facing contract. False-positive cost: more fixes per run, at most one operator question per interactive loop exit when a run cannot fix, and returned for ask overrides the formal-hardening deferral of the project profile for this one class. Review date: 2027-03-12. Removed or demoted machinery: none; net text growth is bounded by the byte ceiling in Evaluation Criteria (the authoring dry run measured 2396 bytes), met by rewording in place (Task 3).

Follow-up disposition: arm (c) of the origin investigation, a carry-forward note for a finding deferred to a later stack task, is not taken here. It needs a new record format and the operator's answer excludes it. The origin row already records it as rejected, so no new backlog item is created.

## Assumptions

- Design input: the prompt entry `docs/history/prompts/plan/2026-12-12-narrow-drop-for-rule-backed-and-operator-facing-findings.md` sets the direction and the home list; the origin row above is the scope of record.
- The canonical home is the Backlog admission paragraph in `agents/skills/receiving-review/SKILL.md` (a section the prompt names). `AGENTS.md` carries only a pointer today and stays a pointer, as the one-canonical-home rule requires. Basis: `AGENTS.md` line 85 already ends with "Owner: `receiving-review` Backlog capture."
- Operator decision (2026-12-12, chat), on what a run does with a rule-backed related finding:
  1. Unattended runs (maintenance children, execute-plan, stacked runs, unattended review-loop): "Fix first, else list it". The run must attempt the fix of a rule-backed related finding. Only a finding whose fix needs a design decision is held: recorded as returned for ask in the review record, listed in the exit report and in the PR description (when the run writes one), and the run continues. No new stop, no new gate, no question file.
  2. When the operator decides not to fix a held rule-backed finding: "Drop with your reason". It is recorded as dropped with the reason "operator decision" naming the rule, which clears the hold; it is not raised again for that branch.
  Interactive runs keep: fix, or ask the operator (batched once per loop exit).
- Returned for ask already exists as a record (`agents/skills/receiving-review/SKILL.md`, Fix-risk triage). A held rule-backed finding uses it. No question file, backlog row, or count field is added; a backlog row would break Backlog admission, which says a related finding never becomes a backlog item. `phase-3-review.md` Step 3.5 and the `review-loop` Cap and exit step count unresolved blocking findings only, so a held non-blocking finding neither stops nor loops them; Step 3.5 rows 1 and 2 keep their conditions. Basis: those texts, read on main.
- PR-description home, verified on main: `execute-plan`, `maintenance`, `review-loop`, and `done` never write a PR description (`git grep -n -i -E "gh pr|pr description|pr body"` in them prints nothing, and maintenance children never push). Only `agents/skills/execute-plan-stack/SKILL.md` refreshes PR descriptions through `github-pr-workflow`. That file has two steps numbered 5. This plan calls the one at line 35 "Post-publish review-fix round, step 5". It runs only after the run closeout and skips the refresh for a review disposition that needs no code change, which would leave a held finding out. A held finding raised before the closeout (by a task's Phase 3 or by the stack-final fresh review in workflow step 8, when the draft PRs already exist) would have no route. Task 3 adds one exception clause at that step 5 and one clause at the stack-final review in workflow step 8, so a held finding goes into Notes for reviewers of the PR it concerns; `github-pr-workflow` is not edited. A run with no PR reports the finding in the completion report, whose tally sits in `agents/skills/execute-plan/archive-and-cleanup.md` (line 98; Task 3 adds one clause). The exit report listing lands in the canonical paragraph (Task 1), `review-loop` Cap and exit step 5, and `phase-3-review.md` Step 3.5 row 1.
- Besides Backlog admission, three routes can end a related finding in a drop: Fix-risk triage rules 2 and 3, the formal-hardening profile routing (`agents/skills/receiving-review/SKILL.md` line 220), and the two Phase 3 backlog-by-default classes (line 185). A rule-backed finding is returned for ask on all of them.
- The prompt's known-home list is a floor. The authoring sweep (`git grep -n "not important now"` and `git grep -n -i "backlog admission"` outside `docs/history/`) found more homes: `agents/skills/doing-code-review/SKILL.md` line 21, `agents/skills/receiving-review/SKILL.md` lines 212, 220, 519, and 521, and `agents/skills/execute-plan/implementation-loop.md` line 112 (the in-diff carve-out says a finding beyond the cap stays backlog-only, which contradicts Backlog admission for a related finding; Task 3 rewords it).
- The question file's `for:` list already names this plan's path, and the plan lands under its own date (2026-12-12). No `for:` edit is needed. If the question file has moved to `docs/history/questions/answered/` by execution time, cite the moved path.
- No test pins the changed phrases. Probe: `grep -rn "not important now\|Backlog admission\|Backlog capture" scripts/` found no match in any test; `scripts/test_harness_policy_contract.py` lists `agents/skills/review-plan/SKILL.md` among files for absence sweeps only (company-name and path-literal checks), and it passed on the base commit. `scripts/skill_text_budget.py --check --suite` has per-file byte caps that are advisory ratchets, so growth shows as an advisory line only. Because no test pins the wording, the witness is mechanical in the Validation Commands: a line-level `rule-backed` listing that prints nothing before the edit, and a second stale-phrase list of exact old fragments that must print nothing after. Before-values were measured on main: the `rule-backed` listing is empty, and the second list prints seven lines (`receiving-review` lines 515, 516, and 521, `implementation-loop.md` line 112, `phase-3-review.md` line 156, `review-loop` line 106, and `review-plan` line 109).
- Sibling plans overlap by file. `2026-12-12-review-loop-ignores-panel-floor-and-unreviewed-head` already declares `Execution dependency:` on this plan. It edits `agents/skills/review-loop/SKILL.md` Rules item 2 and adds one clause to Cap and exit step 5 (the exit report), the same numbered item whose drop sentence Task 3 rewords. `2026-12-12-review-catalog-lines-for-five-stack-run-gaps` and the branch `plan/review-duty-keyed-to-workflow-name` may touch `agents/skills/receiving-review/SKILL.md` and `agents/skills/review-loop/SKILL.md` Rules item 3. Seam disposition: in Cap and exit step 5 this plan rewords the drop sentence and puts its one pointer clause before the sentence "State the final round ... in the exit report."; the sibling's committed-head clause then lands after this plan's text. Execution re-reads the landed text of each file and re-anchors on any other sibling's landed form.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a rule-backed related finding has no drop path in the canonical home, in Fix-risk triage rules 2 and 3, or in any pointer home.
- Single source of truth: the class is stated once, in the canonical home. Each other home points at it and never restates the two tests. The severity clause names the class as a subset of the canonical class and does not define a second one.
- Minimality: net byte growth across all touched files, measured with `wc -c` against the commit before Task 1, is at most 3000 bytes (the authoring dry run of the prescribed edits measured 2396; it predates the r7 clauses in `archive-and-cleanup.md`, the stack-final review step, and the line 521 rewrite, so the Task 3 log records the real total), and no new record format, field, count, stop, or gate appears. An overage is allowed only when the Task 3 log records its reason; a required clause is never dropped to meet the ceiling.
- Severity consistency: the severity clause is one sentence in the Metrics row. It sets a floor of Medium and no ceiling, as an explicit override like the same-diff operator-doc row, and it never changes the blocking flag.
- Unattended safety: an unattended run attempts the fix first. Only a finding whose fix needs a design decision is held. The run then continues, and the finding is in the review record, the exit report, and the PR description when the run writes one.

**Done when:**
- The canonical paragraph names the rule-backed class by the two tests and gives it two outcomes, fix or returned for ask (when the fix needs a design decision), plus the interactive and unattended handling, the listing duty, and the `operator decision` drop.
- `git grep -n "not important now"` and `git grep -n -i "backlog admission"` outside `docs/history/` list only the canonical home and pointers that remain true for the narrowed class.
- The line-level `rule-backed` listing hits every file named in the Expect list, the listing-duty witness hits its five files, and both stale-phrase lists print nothing.
- The severity clause sits in the Metrics row, points at the guideline rule without copying it, and points at the canonical class.
- The validation commands below pass.

**Ship when:**
- No external condition. The landing is local; the operator pushes.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/receiving-review/SKILL.md` (Tasks 1 and 3: Backlog admission, lines 185, 212, 220, Fix-risk triage rules 2 and 3 and the text after them)
- `agents/skills/review-agents/severity-calibration.md` (Task 2)
- `AGENTS.md` (Task 3)
- `agents/skills/review-loop/SKILL.md` (Task 3: Cap and exit step 5 and the Quick prompt)
- `agents/skills/review-plan/SKILL.md` (Task 3)
- `agents/skills/doing-code-review/SKILL.md` (Task 3)
- `agents/skills/execute-plan/phase-3-review.md` (Task 3: line 93 and Step 3.5 rows 1 and 2)
- `agents/skills/execute-plan/recovery-and-integration.md` (Task 3)
- `agents/skills/execute-plan/invocation-and-orchestration.md` (Task 3)
- `agents/skills/execute-plan/subagent-prompts.md` (Task 3)
- `agents/skills/execute-plan/implementation-loop.md` (Task 3)
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 3: completion report tally, line 98)
- `agents/skills/execute-plan-stack/SKILL.md` (Task 3: "Post-publish review-fix round, step 5" description refresh, line 35, and the stack-final fresh review in workflow step 8)

**Tests:**
- `scripts/test_harness_policy_contract.py` (review-only; run, not edited, unless a changed phrase turns out to be pinned)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/execute-plan/subagent-prompts.md` line 403: it concerns not-related findings, which keep their drop-as-out-of-scope path. (Line 199 is in scope: Task 3 rewords its beyond-cap in-diff outcome.)
- Phrases about blocking findings only: `agents/skills/review-loop/SKILL.md` Cap and exit step 4 and One iteration step 3, and `agents/skills/execute-plan/phase-3-review.md` line 15. The narrowed outcome does not contradict them.
- Stack record checks (`docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md`): a different mechanism.
- `agents/skills/review-loop/SKILL.md` Rules items 2 and 3, and the committed-head clause of the Cap and exit step 5 exit report: owned by sibling plans.

## Validation Commands

Run from the placement root. `<pre-task-1-sha>` is the head commit that Task 1 records in its task log before its first edit.

```bash
python3 -m unittest scripts.test_harness_policy_contract
python3 scripts/skill_text_budget.py --check --suite
git grep -n "not important now" -- . ':!docs/history'
git grep -n -i "backlog admission" -- . ':!docs/history'
git grep -l "not important now" -- agents AGENTS.md
git grep -n -E "fix them or drop them|are fixed or dropped|or dropped as not important now|related (finding|one) is (fixed or )?dropped|dropped when related|is dropped with .not important now. in the record|fixed or dropped with" -- agents AGENTS.md
git grep -n -i -F -e "drop the rest with" -e "drop it with" -e "drop when related" -e "stay backlog-only" -e "fix or drop what it reports" -e "or drop them" -e "it applies the stop for user direction" -- agents/skills/receiving-review agents/skills/review-loop agents/skills/execute-plan agents/skills/review-plan agents/skills/doing-code-review
git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120
git grep -c -F "held rule-backed" -- agents/skills/receiving-review/SKILL.md agents/skills/review-loop/SKILL.md agents/skills/execute-plan/phase-3-review.md agents/skills/execute-plan/archive-and-cleanup.md agents/skills/execute-plan-stack/SKILL.md
git grep -n -F 'reason `operator decision`' -- agents AGENTS.md | cut -c1-120
git grep -l -i "backlog admission" -- agents AGENTS.md
for f in $(git diff --name-only <pre-task-1-sha> HEAD -- agents AGENTS.md); do echo $(( $(wc -c < "$f") - $(git show <pre-task-1-sha>:"$f" | wc -c) )); done | awk '{s+=$1} END{print s+0}'
python3 scripts/check_sentence_length.py agents/skills/receiving-review/SKILL.md agents/skills/review-agents/severity-calibration.md AGENTS.md agents/skills/review-loop/SKILL.md agents/skills/review-plan/SKILL.md agents/skills/doing-code-review/SKILL.md agents/skills/execute-plan/phase-3-review.md agents/skills/execute-plan/recovery-and-integration.md agents/skills/execute-plan/invocation-and-orchestration.md agents/skills/execute-plan/subagent-prompts.md agents/skills/execute-plan/implementation-loop.md agents/skills/execute-plan/archive-and-cleanup.md agents/skills/execute-plan-stack/SKILL.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
```

Expect (before-values measured on main `4354cd331`; after-values from an authoring dry run of the prescribed edits):
- The tests pass and the budget check exits 0.
- The two plain `git grep -n` lists are read by hand against Done when. The `not important now` file list has seven files on main (`AGENTS.md`, `invocation-and-orchestration.md`, `phase-3-review.md`, `recovery-and-integration.md`, `subagent-prompts.md`, `receiving-review/SKILL.md`, `review-loop/SKILL.md`) and names only `agents/skills/receiving-review/SKILL.md` and `agents/skills/execute-plan/subagent-prompts.md` after Task 3.
- The first stale-phrase grep prints nothing after Task 3 (eleven lines on main). The second stale-phrase list prints nothing after Task 3 (seven lines on main, measured again with the added fragment "it applies the stop for user direction"; that fragment hits `receiving-review` line 521, which the list already counted for "drop when related", so the count stays seven).
- The `rule-backed` listing prints nothing before Task 1. After Task 3 it has no hit in `AGENTS.md`, `review-plan/SKILL.md`, or `doing-code-review/SKILL.md`, and hits these ten files: `receiving-review/SKILL.md`, `severity-calibration.md`, `review-loop/SKILL.md`, `phase-3-review.md`, `subagent-prompts.md`, `implementation-loop.md`, `recovery-and-integration.md`, `invocation-and-orchestration.md`, `archive-and-cleanup.md`, and `execute-plan-stack/SKILL.md`.
- In `receiving-review/SKILL.md` the listing hits the canonical paragraph, the paragraph that begins "A **not-related**", the line that begins "A related finding never ends triage as", Fix-risk triage rules 2 and 3, and the paragraphs that begin "Report the classification" and "This section also bounds". The pointer lines 185, 212, and 220 do not hit; they say only that a related finding follows Backlog admission. In `subagent-prompts.md` it hits address-review step 7 and the `### Dropped` line of the Return format. In `implementation-loop.md` it hits line 112. In `archive-and-cleanup.md` it hits the completion report line.
- The listing-duty witness (`held rule-backed`) prints nothing on main. After Task 3 it counts at least 1 in each of `receiving-review/SKILL.md` (three on the dry run), `review-loop/SKILL.md`, `phase-3-review.md`, `archive-and-cleanup.md`, and `execute-plan-stack/SKILL.md` (two lines: the step 5 exception and the stack-final review clause). `archive-and-cleanup.md` is the only file the r7 clauses add to the witness list. The `reason` witness prints nothing on main and two lines after Task 3, both in `receiving-review/SKILL.md` (the canonical paragraph and the post-answer outcome list).
- The Backlog admission file list is the four current files (`AGENTS.md`, `implementation-loop.md`, `receiving-review/SKILL.md`, `review-plan/SKILL.md`) plus the homes Task 3 and Task 2 convert to a pointer that names it: `doing-code-review/SKILL.md`, `review-loop/SKILL.md`, `phase-3-review.md`, `recovery-and-integration.md`, `invocation-and-orchestration.md`, `subagent-prompts.md`, `severity-calibration.md`, `archive-and-cleanup.md` (its clause names Backlog admission), and `execute-plan-stack/SKILL.md`.
- The byte total is at most 3000 after the Task 3 commit (2396 on the dry run). The sentence-length report is advisory and its evidence lines are read for changed lines only. The last two scans exit 0.

## Tasks

### Task 1: State the narrowed outcome in the canonical home

Context surface: the plan's Terms, this task, and Standing constraints when present; referenced, never restated.

Files:
- `agents/skills/receiving-review/SKILL.md`

Evidence:
- Backlog admission (lines 383 to 388) gives a related finding exactly two outcomes and says a related finding "never becomes a backlog item". Line 390 already bars a drop for `blocking: true`. Line 394 already records a finding held for a user decision as returned-for-ask. Line 403 says every related finding is fixed or dropped.

- [x] Run `git rev-parse HEAD` before the first edit and record the sha in the task log as `<pre-task-1-sha>`; Task 3 measures the net byte growth against it. Run `git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120` once and record that it prints nothing. `[class: REPOSITORY_TEST]`
- [x] Rewrite the Backlog admission paragraph so a related finding keeps outcome 1 (fix) and outcome 2 (drop), and add one paragraph that defines the rule-backed class by the two tests in Terms and nothing more. The rule test is checked against the loaded rule document, cited by its rule number or name, and never against a worker's own wording. A rule-backed finding is not dropped as `not important now`, at any severity. The run fixes it. When it cannot (the fix needs a design decision), the run holds it `pending` as returned for ask; each held entry names the decision and the options. An interactive run puts all held findings of one loop to the operator in one question at loop exit. An unattended run does not stop: it records the finding as returned for ask in the review record, lists each held rule-backed finding in the exit report and in the PR description when the run writes one, and continues. A held finding is not an unresolved blocking finding and not a new finding for the round cap or the early exit. When the operator decides not to fix a held finding, record it `dropped` with the reason `operator decision` naming the rule; that clears the hold and later rounds on the branch do not raise it again. Triage matches a re-reported finding to an earlier record by rule and location, and does not re-hold, re-list, or re-raise a finding already dropped as `operator decision`. State here, once, that no other route drops it either: Fix-risk triage rules 2 and 3, the formal-hardening profile routing, and the two Phase 3 backlog-by-default classes all return it for ask. Keep the blocking-finding sentence and the tie-break unchanged. Update the header parenthetical to say the 2026-11-22 direction was narrowed on 2026-12-12 for this class. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Update line 403 so it no longer says every related finding is fixed or dropped: a related finding never ends triage as `deferred` and gets no backlog item; it is fixed, dropped with `not important now` when it is not rule-backed, or returned for ask when it is rule-backed. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Probe the wording against seven cases and record the result in the task log: (a) the origin's flag default that breaks a loaded rule (rule-backed, so fix first, held for ask only if the fix needs a design decision, no drop); (b) a related prose nit about a line the change wrote that cites no rule and touches no operator-facing contract (keeps fix or drop); (c) a related, rule-backed finding with `blocking: true` (still fix, re-evaluate, or stop; unchanged); (d) a rule-backed finding that falls in one of the two backlog-by-default classes or the formal-hardening route (returned for ask, not drop); (e) a finding in an operations document, such as a wrong alert name or a stale threshold (rule-backed, so fix or ask, never dropped); (f) the same case (a) in an unattended run when the fix needs a design decision (held, listed in the review record and the exit report and the PR description when written, the run continues, no stop; the held finding is not counted as a new finding for the round cap or the early exit); (g) the operator declines to fix a held finding (dropped with the reason `operator decision` naming the rule, the hold clears, a later round does not raise it again). Expect: each case has exactly the outcomes listed. `[class: REPOSITORY_TEST]`
- [x] Run `git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120` again and confirm it hits `agents/skills/receiving-review/SKILL.md`; record the file's net bytes against `<pre-task-1-sha>`. `[class: REPOSITORY_TEST]`

Done when: the canonical paragraph states the class once by the two tests, returned for ask uses the existing record, the interactive, unattended, listing, and `operator decision` rules are stated once, and line 403 is true for the narrowed class.

### Task 2: Raise severity for a missing metric or a rule-required flag default

Context surface: the plan's Terms, this task, and Standing constraints when present; referenced, never restated.

Files:
- `agents/skills/review-agents/severity-calibration.md`

Evidence:
- The Metrics / observability row (line 78) defaults to Low and promotes to Medium only when missing telemetry masks an active production problem. The Feature-flag gated bug row (line 85) says a flag does not reduce severity. Decision procedure steps 1 and 3 (lines 30 and 32) rate wrong user or data outcomes and crashes High or Critical. The Document calibration rule (line 107) says document inconsistency alone is Low. The file states that blocking is independent of severity. The Low tier definition (line 24) and decision procedure step 5 (line 34) put metrics at Low.

- [x] Add one sentence in the Metrics row: a rule-backed finding (`receiving-review` Backlog admission, the first test) that is a missing metric, or a flag default, that a loaded guideline rule requires rates at least Medium, a floor and not a cap, and the blocking flag is unchanged. The sentence points at Backlog admission and does not define the class again. It names the rule that makes the item required by citing it in the finding, copies no rule text, and is worded like the override in the same-diff operator-doc row. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Probe the sentence and record the result in the task log: a rule-required missing metric moves Low to Medium; a rule-required missing metric whose absence also hides a wrong user or data outcome still rates High by step 1, so the sentence does not cap High; a metric that no loaded rule requires keeps its row default; the Low tier definition, decision procedure step 5, and the Document calibration rule are each read and none contradicts the sentence. `[class: REPOSITORY_TEST]`
- [x] Run `git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120` and confirm it hits `agents/skills/review-agents/severity-calibration.md`. `[class: REPOSITORY_TEST]`

Done when: the sentence exists once in the Metrics row, cites the rule by pointer, points at the canonical class, and the probe shows no collision and no ceiling.

### Task 3: Convert every other home of the drop outcome in one pass

Context surface: the plan's Terms, this task, and Standing constraints when present; referenced, never restated.

Files:
- `agents/skills/receiving-review/SKILL.md`
- `AGENTS.md`
- `agents/skills/review-loop/SKILL.md`
- `agents/skills/review-plan/SKILL.md`
- `agents/skills/doing-code-review/SKILL.md`
- `agents/skills/execute-plan/phase-3-review.md`
- `agents/skills/execute-plan/recovery-and-integration.md`
- `agents/skills/execute-plan/invocation-and-orchestration.md`
- `agents/skills/execute-plan/subagent-prompts.md`
- `agents/skills/execute-plan/implementation-loop.md`
- `agents/skills/execute-plan/archive-and-cleanup.md`
- `agents/skills/execute-plan-stack/SKILL.md`

Evidence:
- Authoring sweep (`git grep -n "not important now"` and `git grep -n -i "backlog admission"` outside `docs/history/`) found the homes that say a related finding may be dropped: `AGENTS.md:85`; `agents/skills/receiving-review/SKILL.md` lines 185, 212, 220, 515 to 516 (Fix-risk triage rules 2 and 3), 519, 521; `agents/skills/review-loop/SKILL.md:54`; `agents/skills/review-plan/SKILL.md:109`; `agents/skills/doing-code-review/SKILL.md:21`; `agents/skills/execute-plan/phase-3-review.md:93`; `agents/skills/execute-plan/recovery-and-integration.md:41`; `agents/skills/execute-plan/invocation-and-orchestration.md:138`; `agents/skills/execute-plan/subagent-prompts.md` lines 416, 424, 432. The PR-description home is `agents/skills/execute-plan-stack/SKILL.md` "Post-publish review-fix round, step 5" (line 35), plus the stack-final fresh review in workflow step 8 for a held finding raised before the closeout (Assumptions, PR-description home). The no-PR report home is `agents/skills/execute-plan/archive-and-cleanup.md:98`, which sets the completion report as the Phase 3 fixed, dropped, and backlogged tally and has no held category. `agents/skills/execute-plan/implementation-loop.md:112` (in-diff carve-out: findings beyond the cap "stay backlog-only") and `agents/skills/execute-plan/subagent-prompts.md:199` (the matching worker rule) are re-read in this task; a related in-diff finding is never a backlog item, so the clause is reworded to follow Backlog admission.
- Some drop routes do not contain the phrase "not important now": `receiving-review` lines 515 and 516 ("drop the rest with", "drop it with"), line 521 ("drop when related"), and `implementation-loop.md` line 112 ("stay backlog-only"). The same list also holds the fragments of two live drop wordings that cover every finding: `phase-3-review.md` Step 3.5 row 2 ("fix or drop what it reports", line 156) and the `review-loop` Quick prompt ("or drop them", line 106); with `review-plan` line 109 it prints seven lines on main. The list also holds the fragment "it applies the stop for user direction" (`receiving-review` line 521, the old non-interactive stop sentence); that line is already one of the seven, so the count stays seven. The blocking-finding phrases (review-loop Cap and exit step 4, One iteration step 3, `phase-3-review.md` line 15) say nothing about a related non-blocking finding and are left unchanged.

- [x] Re-run `git grep -n "not important now" -- . ':!docs/history'` and `git grep -n -i "backlog admission" -- . ':!docs/history'` on the landed base, and compare with the Evidence list. Any home found now but not listed is added to this task; any listed home already gone is skipped. Record both greps and the second stale-phrase list in the task log. `[class: REPOSITORY_TEST]`
- [x] In `AGENTS.md` (Machinery admission protocol, Backlog admission bullet) make the bullet a short pointer to the canonical home that does not restate the class. `[class: IMPLEMENTATION_REQUIRED]`
- [x] In `agents/skills/receiving-review/SKILL.md` reword in place: line 394 (the returned-for-ask exception also covers a held rule-backed finding, one whose fix needs a design decision, not only a fix-risk hold); lines 185, 212, and 220 (a related finding follows Backlog admission, no "is dropped" claim); Fix-risk triage rules 2 and 3 at lines 515 and 516 (a rule-backed finding is returned for ask instead of dropped, by pointer to the canonical home; neither rule keeps the old fragments "drop the rest with" or "drop it with"; one clause says that returned for ask under rule 2 never reopens structural surgery on a regressing family, so the question offers the minimal additive fix or a decision); lines 519 and 521 (a finding dropped under rules 2 and 3 is never a rule-backed one; an interactive run relays at loop exit and an unattended run lists the finding in the exit report, per the canonical paragraph; the post-answer conversion list reads "fix, drop a related finding that is not rule-backed, drop a held rule-backed one with the reason `operator decision`, or backlog item when not related"). Line 521 also holds two sentences that contradict the unattended rule, so rewrite both in the same pass. First, the clause "relayed to the user when the loop stops" gets a carve-out: a held rule-backed finding is relayed through the exit report. Second, the sentence "when it is the top-level loop agent of a non-interactive run, it applies the stop for user direction stated later in this paragraph; until answered, the finding stays `pending` and is recorded as returned-for-ask" is rewritten: a held rule-backed finding is recorded returned-for-ask, listed in the exit report, and the run continues; only a finding that must stay blocking takes the stop for user direction. The rewritten line no longer contains the fragment "it applies the stop for user direction". `[class: IMPLEMENTATION_REQUIRED]`
- [x] In `agents/skills/review-loop/SKILL.md` change only Cap and exit step 5 and the Quick prompt. In step 5 reword the drop sentence so it points at `receiving-review` **Backlog admission** (naming it) and is true for the narrowed class, and add one clause, placed before the sentence "State the final round ... in the exit report.", that each held rule-backed finding is listed in the exit report. In the Quick prompt replace "Route findings that stay unfixed to the backlog or drop them." with a pointer to Backlog admission. Leave the committed-head clause for the sibling plan. `[class: IMPLEMENTATION_REQUIRED]`
- [x] In `agents/skills/review-plan/SKILL.md` (line 109) and `agents/skills/doing-code-review/SKILL.md` (line 21) reword "fix them or drop them" and "related ones are fixed or dropped" to a pointer to Backlog admission. Each file must name Backlog admission after the edit; neither clause is deleted. `[class: IMPLEMENTATION_REQUIRED]`
- [x] In `agents/skills/execute-plan/phase-3-review.md` replace the drop wording at line 93 with a pointer to Backlog admission. In `recovery-and-integration.md` (line 41) and `invocation-and-orchestration.md` (line 138) replace each "a related one is dropped or fixed with `not important now`" with a pointer that names Backlog admission and says a rule-backed one is fixed or returned for ask. In `phase-3-review.md` Step 3.5 row 1 add the clause that each held rule-backed finding is listed in the exit report, and reword row 2 ("fix or drop what it reports") to triage what the final pass reports per Backlog admission, with each held rule-backed finding it reports going into the exit report. Leave the stop rows, the round cap, and the exit conditions unchanged. `[class: IMPLEMENTATION_REQUIRED]`
- [x] In `agents/skills/execute-plan/subagent-prompts.md` update the address-review prompt step 7 and the Return format (lines 416 to 432): the drop reason `not important now` applies only to a related, non-blocking finding that is not rule-backed; a rule-backed finding that is not fixed is left `pending` in the review record, so the orchestrator reads it from the `Remaining (pending)` count and the record's Triage lines. Add no count and no new line to the return format. Remove or shorten adjacent words so the file does not grow. `[class: IMPLEMENTATION_REQUIRED]`
- [x] In `agents/skills/execute-plan/implementation-loop.md` (line 112) and `agents/skills/execute-plan/subagent-prompts.md` (line 199) reword the beyond-cap in-diff outcome so a related finding follows Backlog admission (a rule-backed one is returned for ask) and a not-related finding keeps its backlog item. The new text does not contain "stay backlog-only". `[class: IMPLEMENTATION_REQUIRED]`
- [x] In `agents/skills/execute-plan-stack/SKILL.md` make two edits, and name the first by its heading because the file has two steps numbered 5. (1) "Post-publish review-fix round", step 5 (Description refresh): add one exception to the skip sentence: a held rule-backed finding is listed in the PR description of the PR it concerns, so that refresh runs even when no push follows (`receiving-review` Backlog admission). (2) Workflow step 8, in the stack-final fresh review sentence that ends "new non-blocking findings follow the parent's backlog capture;": add one clause that a held rule-backed finding raised before the run closeout (by a task's Phase 3 or by this review) goes into Notes for reviewers of the PR it concerns. Both go through `github-pr-workflow`, which is not edited. `[class: IMPLEMENTATION_REQUIRED]`
- [x] In `agents/skills/execute-plan/archive-and-cleanup.md` (the completion report sentence, line 98) add one clause: each held rule-backed finding joins the Phase 3 fixed, dropped, and backlogged tally, with a pointer that names `receiving-review` Backlog admission. A run that writes no PR then still reports a held finding to the user. No new record, count, or category row is added. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Probe the landed text: run the `held rule-backed` witness and read the matched line in each of the five witness files, then record each reading. In `receiving-review/SKILL.md`, `review-loop/SKILL.md`, and `phase-3-review.md` the matched line must say the finding is listed in the exit report and the run continues. In `execute-plan-stack/SKILL.md` the two matched lines must put the finding in the PR description, one at "Post-publish review-fix round" step 5 even when no push follows and one at the stack-final review in workflow step 8. In `archive-and-cleanup.md` the matched line must add it to the completion report tally. Also read `receiving-review` line 521 and confirm it no longer says a non-interactive run applies the stop for a held rule-backed finding. Confirm that no landed text stops, refuses, or loops on a held non-blocking finding (it is not an unresolved blocking finding and not a new finding for the round cap or the early exit). If a landed text would stop or loop, state the exact text in the task log and return the question to the operator instead of adding a gate. `[class: REPOSITORY_TEST]`
- [x] Count net bytes over all touched files with `for f in $(git diff --name-only <pre-task-1-sha> HEAD -- agents AGENTS.md); do echo $(( $(wc -c < "$f") - $(git show <pre-task-1-sha>:"$f" | wc -c) )); done | awk '{s+=$1} END{print s+0}'` after the Task 3 commit. The ceiling is 3000 bytes; the authoring dry run of the prescribed edits measured 2396. Meet it by rewording in place and shortening adjacent text. An overage is allowed when this task's log records its reason; a required clause is never dropped to meet the ceiling. Run `python3 -m unittest scripts.test_harness_policy_contract`, `python3 scripts/skill_text_budget.py --check --suite`, and `python3 scripts/check_sentence_length.py agents/skills/receiving-review/SKILL.md agents/skills/review-agents/severity-calibration.md AGENTS.md agents/skills/review-loop/SKILL.md agents/skills/review-plan/SKILL.md agents/skills/doing-code-review/SKILL.md agents/skills/execute-plan/phase-3-review.md agents/skills/execute-plan/recovery-and-integration.md agents/skills/execute-plan/invocation-and-orchestration.md agents/skills/execute-plan/subagent-prompts.md agents/skills/execute-plan/implementation-loop.md agents/skills/execute-plan/archive-and-cleanup.md agents/skills/execute-plan-stack/SKILL.md` (advisory; read the evidence lines for changed lines only), then `bash scripts/check-no-em-dash.sh added-lines --base main` and `bash scripts/scan-public-hygiene.sh`. Record the numbers and name the test path checked (`scripts/test_harness_policy_contract.py`). A pinned phrase that moved gets its test updated in the same change; none is expected. `[class: REPOSITORY_TEST]`
- [x] Re-run `git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120`, `git grep -l -i "backlog admission" -- agents AGENTS.md`, `git grep -n -E "fix them or drop them|are fixed or dropped|or dropped as not important now|related (finding|one) is (fixed or )?dropped|dropped when related|is dropped with .not important now. in the record|fixed or dropped with" -- agents AGENTS.md`, and `git grep -n -i -F -e "drop the rest with" -e "drop it with" -e "drop when related" -e "stay backlog-only" -e "fix or drop what it reports" -e "or drop them" -e "it applies the stop for user direction" -- agents/skills/receiving-review agents/skills/review-loop agents/skills/execute-plan agents/skills/review-plan agents/skills/doing-code-review`, plus `git grep -l "not important now" -- agents AGENTS.md`, `git grep -c -F "held rule-backed" -- agents/skills/receiving-review/SKILL.md agents/skills/review-loop/SKILL.md agents/skills/execute-plan/phase-3-review.md agents/skills/execute-plan/archive-and-cleanup.md agents/skills/execute-plan-stack/SKILL.md`, and `git grep -n -F 'reason `operator decision`' -- agents AGENTS.md | cut -c1-120`. Check each against the Expect list of the Validation Commands: the listing hits the ten files and line anchors named there, the listing-duty witness hits its five files, the `reason` witness prints two lines in `receiving-review/SKILL.md`, the Backlog admission file list gains the homes named there, and both stale-phrase lists print nothing. Confirm every remaining `not important now` or Backlog admission mention outside `docs/history/` is the canonical home or a pointer true for the narrowed class. Read `implementation-loop.md` line 112, `subagent-prompts.md` lines 416 to 432, and `receiving-review` lines 519 and 521 by hand, because no list can see them, and record each reading. `[class: REPOSITORY_TEST]`

Done when: both stale-phrase lists print nothing; the `rule-backed` listing hits the ten files and anchors; the listing-duty witness hits its five files; every remaining `not important now` or Backlog admission mention outside `docs/history/` is the canonical home or a pointer; the net byte count is at most 3000; the pins suite passes.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-12-related-low-findings-dropped-then-raised-externally.md`: fixed by this plan (rule-backed related findings are fixed or held for the operator, never dropped; a rule-required metric or flag default rates at least Medium). The row is deleted in the archive commit.

## Disposition of question file

- Question file: `docs/history/questions/answered/2026-12-12-related-findings-that-break-a-project-rule.md` (moved to answered; kept as a standing policy answer).
- Resolution: operator.
- Operator answer: "Option 1: Narrow the drop outcome".
- Deciding commit: the archive landing of this plan on main (2026-12-12).
