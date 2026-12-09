# Plan: Narrow the Drop Outcome for Rule-Backed and Operator-Facing Findings

Backlog origin: `docs/history/backlog/2026-12-12-related-low-findings-dropped-then-raised-externally.md`
Driving force: code-quality
Surface: agents/skills/receiving-review/SKILL.md, agents/skills/review-agents/severity-calibration.md, AGENTS.md, agents/skills/review-loop/SKILL.md, agents/skills/review-plan/SKILL.md, agents/skills/doing-code-review/SKILL.md, agents/skills/execute-plan/phase-3-review.md, agents/skills/execute-plan/recovery-and-integration.md, agents/skills/execute-plan/invocation-and-orchestration.md, agents/skills/execute-plan/subagent-prompts.md, agents/skills/execute-plan/implementation-loop.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/2026-12-12-related-findings-that-break-a-project-rule.md`
Plan review record: the review series `.ai-playbook/reviews/2026-12-12-plan-review-narrow-drop-for-rule-backed-and-operator-facing-findings-r*.md` (the highest rN is authoritative).
Execution budget: 3h total, largest task 1.5h
Executed: no

## Terms

- Related finding: a valid review finding about a file, behavior, contract, or record that the current change creates or modifies, or a defect the change introduced.
- Drop: the triage outcome `not important now`. The finding stays in the review record only and no one fixes it.
- Backlog admission: the rule in `agents/skills/receiving-review/SKILL.md` that today gives a related finding exactly two outcomes, fix or drop.
- Guideline pack: the company and project rule documents that a review loads before it judges a change.
- Operator-facing contract: a metric, an alert, a flag, a config default, or an operations document that people outside the code rely on. An operations document is a document operators follow to run or monitor the service.
- Rule-backed finding: a related finding that cites a rule of the loaded guideline pack, or that touches an operator-facing contract (its subject is such a contract, or its fix would change one). These two tests define the class and nothing else does.
- Returned for ask: the existing record for a finding that is held `pending` until the operator decides (`agents/skills/receiving-review/SKILL.md`, Fix-risk triage). No new record format is added.
- Loop exit: the point where a review loop or a Phase 3 run stops and reports. All held rule-backed findings of one loop go to the operator in one question at that point.
- Home of a rule: a file that states the rule or a pointer to it. The pointers are the places that name the drop outcome.
- Canonical home: the Backlog admission paragraph in `agents/skills/receiving-review/SKILL.md`. Every other home points at it.

## Why

A stacked run dropped six related findings as `not important now`, and external reviewers then raised all six. The review had already loaded the rules those findings broke, but the drop outcome stayed open for every non-blocking related finding.

## Gist & Examples

TLDR: A related finding that cites a loaded rule or touches an operator-facing contract can no longer be dropped, so it is fixed or put to the operator; this removes a repeat of external review rounds, for the code-quality force.

Before: a related finding "the flag default breaks the project rule that new flags default to off" is Low and non-blocking, so the run drops it as `not important now`. External review raises it later.

After: the same finding is rule-backed. The run fixes the default, or, when it cannot, returns the finding for ask and the operator decides. In a non-interactive run the loop takes the existing stop for user direction, so the held finding does not vanish with the session. A missing metric or a flag default that a loaded rule requires also rates at least Medium, one level above the Low default of the severity table; other rows of the table can still rate it higher.

Unchanged: a related finding that is not rule-backed (for example a prose nit about a line the change wrote) still has both outcomes, fix or drop. A not-related finding still becomes a backlog item. A related finding with `blocking: true` is still never dropped as `not important now`.

## Outcome

Review runs stop discarding findings that break a loaded rule or an operator-facing contract.

- A rule-backed related finding is fixed in the run or reaches the operator in one question per loop exit; a non-interactive run takes the existing stop for user direction.
- A missing metric or a rule-required flag default rates at least Medium instead of Low, so it is less likely to be treated as minor.
- Every home of the drop outcome points at one canonical paragraph, and none of them says that every related finding can be dropped.

Gate delta: no new gate, validator, refusal class, hard gate, fence, schema field, or record format. One condition is added to the existing Step 3.5 stop for user direction (a held rule-backed finding at loop exit); that stop already exists and relays returned-for-ask questions. The plan adds one duty sentence class (the narrowed outcome), approved by the operator's answer in the question file named above, which also approves the change and its growth. Admission witness: one stacked run in a consumer project; six related findings were dropped, left to a later task, or fixed with a doc line only, and external reviewers raised all six. Expected catch frequency: each review run that meets a related finding that cites a loaded rule or an operator-facing contract. False-positive cost: more fixes per run, at most one operator question per loop exit when a run cannot fix, and returned for ask overrides the formal-hardening deferral of the project profile for this one class. Review date: 2027-03-12. Removed or demoted machinery: none; net text growth is bounded by the byte ceiling in Evaluation Criteria, met by rewording in place (Task 3).

Follow-up disposition: arm (c) of the origin investigation, a carry-forward note for a finding deferred to a later stack task, is not taken here. It needs a new record format and the operator's answer excludes it. The origin row already records it as rejected, so no new backlog item is created.

## Assumptions

- Design input: the prompt entry `docs/history/prompts/plan/2026-12-12-narrow-drop-for-rule-backed-and-operator-facing-findings.md` sets the direction and the home list; the origin row above is the scope of record.
- The canonical home is the Backlog admission paragraph in `agents/skills/receiving-review/SKILL.md` (a section the prompt names). `AGENTS.md` carries only a pointer today and stays a pointer, as the one-canonical-home rule requires. Basis: `AGENTS.md` line 85 already ends with "Owner: `receiving-review` Backlog capture."
- Returned for ask already exists as a record. `agents/skills/execute-plan/phase-3-review.md` line 165 relays it on any stop for user direction, and the last paragraph of Fix-risk triage already stops a non-interactive loop for user direction rather than exiting. A held rule-backed finding takes that stop: Task 3 adds one condition to the Step 3.5 stop row. No question file, backlog row, exit-report clause, or count field is added; a backlog row would break Backlog admission, which says a related finding never becomes a backlog item. Basis: Step 3.5, the `review-loop` Cap and exit step, and Fix-risk triage, read on main.
- Besides Backlog admission, three routes can end a related finding in a drop: Fix-risk triage rules 2 and 3, the formal-hardening profile routing (`agents/skills/receiving-review/SKILL.md` line 220), and the two Phase 3 backlog-by-default classes (line 185). A rule-backed finding is returned for ask on all of them.
- The prompt's known-home list is a floor. The authoring sweep (`git grep -n "not important now"` and `git grep -n -i "backlog admission"` outside `docs/history/`) found more homes: `agents/skills/doing-code-review/SKILL.md` line 21, `agents/skills/receiving-review/SKILL.md` lines 212, 220, 519, and 521, and `agents/skills/execute-plan/implementation-loop.md` line 112 (the in-diff carve-out says a finding beyond the cap stays backlog-only, which contradicts Backlog admission for a related finding; Task 3 rewords it).
- The question file's `for:` list already names this plan's path, and the plan lands under its own date (2026-12-12). No `for:` edit is needed. If the question file has moved to `docs/history/questions/answered/` by execution time, cite the moved path.
- No test pins the changed phrases. Probe: `grep -rn "not important now\|Backlog admission\|Backlog capture" scripts/` found no match in any test; `scripts/test_harness_policy_contract.py` lists `agents/skills/review-plan/SKILL.md` among files for absence sweeps only (company-name and path-literal checks), and it passed on the base commit. `scripts/skill_text_budget.py --check --suite` has per-file byte caps that are advisory ratchets, so growth shows as an advisory line only. Because no test pins the wording, the witness is mechanical in the Validation Commands: a line-level `rule-backed` listing that prints nothing before the edit, and a second stale-phrase list of exact old fragments that must print nothing after. Before-values were measured on main: the `rule-backed` listing is empty, and the second list prints four lines (`receiving-review` lines 515, 516, and 521, and `implementation-loop.md` line 112).
- Sibling plans overlap by file. `2026-12-12-review-loop-ignores-panel-floor-and-unreviewed-head` already declares `Execution dependency:` on this plan. It edits `agents/skills/review-loop/SKILL.md` Rules item 2 and adds one clause to Cap and exit step 5 (the exit report), the same numbered item whose drop sentence Task 3 rewords. `2026-12-12-review-catalog-lines-for-five-stack-run-gaps` and the branch `plan/review-duty-keyed-to-workflow-name` may touch `agents/skills/receiving-review/SKILL.md` and `agents/skills/review-loop/SKILL.md` Rules item 3. Seam disposition: in Cap and exit step 5 this plan rewords the drop sentence and puts its one pointer clause before the sentence "State the final round ... in the exit report."; the sibling's committed-head clause then lands after this plan's text. Execution re-reads the landed text of each file and re-anchors on any other sibling's landed form.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a rule-backed related finding has no drop path in the canonical home, in Fix-risk triage rules 2 and 3, or in any pointer home.
- Single source of truth: the class is stated once, in the canonical home. Each other home points at it and never restates the two tests. The severity clause names the class as a subset of the canonical class and does not define a second one.
- Minimality: net byte growth across all touched files, measured with `wc -c` against the commit before Task 1, is at most 3000 bytes, and no new record format, field, count, or gate appears.
- Severity consistency: the severity clause is one sentence in the Metrics row. It sets a floor of Medium and no ceiling, as an explicit override like the same-diff operator-doc row, and it never changes the blocking flag.
- Unattended safety: in a non-interactive run a held rule-backed finding takes the existing stop for user direction instead of a clean exit.

**Done when:**
- The canonical paragraph names the rule-backed class by the two tests and gives it two outcomes, fix or returned for ask, plus the stop for user direction in a non-interactive run.
- `git grep -n "not important now"` and `git grep -n -i "backlog admission"` outside `docs/history/` list only the canonical home and pointers that remain true for the narrowed class.
- The line-level `rule-backed` listing hits every home named in Task 3, and both stale-phrase lists print nothing.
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
- `agents/skills/review-loop/SKILL.md` (Task 3: Cap and exit step 5)
- `agents/skills/review-plan/SKILL.md` (Task 3)
- `agents/skills/doing-code-review/SKILL.md` (Task 3)
- `agents/skills/execute-plan/phase-3-review.md` (Task 3: line 93 and the Step 3.5 stop row)
- `agents/skills/execute-plan/recovery-and-integration.md` (Task 3)
- `agents/skills/execute-plan/invocation-and-orchestration.md` (Task 3)
- `agents/skills/execute-plan/subagent-prompts.md` (Task 3)
- `agents/skills/execute-plan/implementation-loop.md` (Task 3)

**Tests:**
- `scripts/test_harness_policy_contract.py` (review-only; run, not edited, unless a changed phrase turns out to be pinned)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/execute-plan/subagent-prompts.md` line 403: it concerns not-related findings, which keep their drop-as-out-of-scope path. (Line 199 is in scope: Task 3 rewords its beyond-cap in-diff outcome.)
- Phrases about blocking findings only: `agents/skills/review-loop/SKILL.md` Cap and exit step 4, One iteration step 3, and the Quick prompt, and `agents/skills/execute-plan/phase-3-review.md` line 15 and Step 3.5 row 2. The narrowed outcome does not contradict them.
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
git grep -n -i -F -e "drop the rest with" -e "drop it with" -e "drop when related" -e "stay backlog-only" -- agents/skills/receiving-review agents/skills/review-loop agents/skills/execute-plan agents/skills/review-plan agents/skills/doing-code-review
git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120
git grep -l -i "backlog admission" -- agents AGENTS.md
for f in $(git diff --name-only <pre-task-1-sha> HEAD -- agents AGENTS.md); do echo $(( $(wc -c < "$f") - $(git show <pre-task-1-sha>:"$f" | wc -c) )); done | awk '{s+=$1} END{print s+0}'
python3 scripts/check_sentence_length.py agents/skills/receiving-review/SKILL.md agents/skills/review-agents/severity-calibration.md AGENTS.md agents/skills/review-loop/SKILL.md agents/skills/review-plan/SKILL.md agents/skills/doing-code-review/SKILL.md agents/skills/execute-plan/phase-3-review.md agents/skills/execute-plan/recovery-and-integration.md agents/skills/execute-plan/invocation-and-orchestration.md agents/skills/execute-plan/subagent-prompts.md agents/skills/execute-plan/implementation-loop.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
```

Expect:
- The tests pass and the budget check exits 0.
- The two plain `git grep -n` lists are read by hand against Done when. The `not important now` file list names only `agents/skills/receiving-review/SKILL.md` and `agents/skills/execute-plan/subagent-prompts.md`.
- The first stale-phrase grep prints nothing after Task 3 (eleven lines on main). The second stale-phrase list prints nothing after Task 3 (four lines on main).
- The `rule-backed` listing prints nothing before Task 1. After Task 3 it has no hit in `AGENTS.md` and hits at least these eight files: `receiving-review/SKILL.md`, `severity-calibration.md`, `review-loop/SKILL.md`, `phase-3-review.md`, `subagent-prompts.md`, `implementation-loop.md`, `recovery-and-integration.md`, and `invocation-and-orchestration.md`.
- In `receiving-review/SKILL.md` the listing hits the canonical paragraph, the lines that begin "During execute-plan Phase 3, two classes", "Findings excluded under a SKIP condition", and "Routing: a formal finding", Fix-risk triage rules 2 and 3, and the paragraphs that begin "Report the classification" and "This section also bounds". In `subagent-prompts.md` it hits address-review step 7 and line 199. In `implementation-loop.md` it hits line 112.
- The Backlog admission file list is the four current files (`AGENTS.md`, `implementation-loop.md`, `receiving-review/SKILL.md`, `review-plan/SKILL.md`) plus the five homes Task 3 converts to a pointer that names it: `doing-code-review/SKILL.md`, `review-loop/SKILL.md`, `phase-3-review.md`, `recovery-and-integration.md`, and `invocation-and-orchestration.md`.
- The byte total is at most 3000 after the Task 3 commit. The sentence-length report is advisory and its evidence lines are read for changed lines only. The last two scans exit 0.

## Tasks

### Task 1: State the narrowed outcome in the canonical home

Context surface: the plan's Terms, this task, and Standing constraints when present; referenced, never restated.

Files:
- `agents/skills/receiving-review/SKILL.md`

Evidence:
- Backlog admission (lines 383 to 388) gives a related finding exactly two outcomes and says a related finding "never becomes a backlog item". Line 390 already bars a drop for `blocking: true`. Line 394 already records a finding held for a user decision as returned-for-ask. Line 403 says every related finding is fixed or dropped.

- [ ] Run `git rev-parse HEAD` before the first edit and record the sha in the task log as `<pre-task-1-sha>`; Task 3 measures the net byte growth against it. Run `git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120` once and record that it prints nothing. `[class: REPOSITORY_TEST]`
- [ ] Rewrite the Backlog admission paragraph so a related finding keeps outcome 1 (fix) and outcome 2 (drop), and add one paragraph that defines the rule-backed class by the two tests in Terms and nothing more. The rule test is checked against the loaded rule document, cited by its rule number or name, and never against a worker's own wording. A rule-backed finding is not dropped as `not important now`, at any severity. The run fixes it, or, when the run cannot fix it, holds it `pending` as returned for ask so the operator decides. Held findings of one loop go to the operator in one question at loop exit; in a non-interactive run the loop takes the stop for user direction that the last paragraph of Fix-risk triage already states. State here, once, that no other route drops it either: Fix-risk triage rules 2 and 3, the formal-hardening profile routing, and the two Phase 3 backlog-by-default classes all return it for ask. Keep the blocking-finding sentence and the tie-break unchanged. Update the header parenthetical to say the 2026-11-22 direction was narrowed on 2026-12-12 for this class. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] Update line 403 so it no longer says every related finding is fixed or dropped: a related finding never ends triage as `deferred` and gets no backlog item; it is fixed, dropped with `not important now` when it is not rule-backed, or returned for ask when it is rule-backed. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] Probe the wording against six cases and record the result in the task log: (a) the origin's flag default that breaks a loaded rule (rule-backed, so fix or ask, no drop); (b) a related prose nit about a line the change wrote that cites no rule and touches no operator-facing contract (keeps fix or drop); (c) a related, rule-backed finding with `blocking: true` (still fix, re-evaluate, or stop; unchanged); (d) a rule-backed finding that falls in one of the two backlog-by-default classes or the formal-hardening route (returned for ask, not drop); (e) a finding in an operations document, such as a wrong alert name or a stale threshold (rule-backed, so fix or ask, never dropped); (f) the same case (a) in a non-interactive run (fixed, or the loop takes the stop for user direction; the held finding is not counted as a new finding for the round cap or the early exit). Expect: each case has exactly the outcomes listed. `[class: REPOSITORY_TEST]`
- [ ] Run `git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120` again and confirm it hits `agents/skills/receiving-review/SKILL.md`; record the file's net bytes against `<pre-task-1-sha>`. `[class: REPOSITORY_TEST]`

Done when: the canonical paragraph states the class once by the two tests, returned for ask uses the existing record, the stop in a non-interactive run is stated once by pointer, and line 403 is true for the narrowed class.

### Task 2: Raise severity for a missing metric or a rule-required flag default

Context surface: the plan's Terms, this task, and Standing constraints when present; referenced, never restated.

Files:
- `agents/skills/review-agents/severity-calibration.md`

Evidence:
- The Metrics / observability row (line 78) defaults to Low and promotes to Medium only when missing telemetry masks an active production problem. The Feature-flag gated bug row (line 85) says a flag does not reduce severity. Decision procedure steps 1 and 3 (lines 30 and 32) rate wrong user or data outcomes and crashes High or Critical. The Document calibration rule (line 107) says document inconsistency alone is Low. The file states that blocking is independent of severity. The Low tier definition (line 24) and decision procedure step 5 (line 34) put metrics at Low.

- [ ] Add one sentence in the Metrics row: a rule-backed finding (`receiving-review` Backlog admission, the first test) that is a missing metric, or a flag default, that a loaded guideline rule requires rates at least Medium, a floor and not a cap, and the blocking flag is unchanged. The sentence points at Backlog admission and does not define the class again. It names the rule that makes the item required by citing it in the finding, copies no rule text, and is worded like the override in the same-diff operator-doc row. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] Probe the sentence and record the result in the task log: a rule-required missing metric moves Low to Medium; a rule-required missing metric whose absence also hides a wrong user or data outcome still rates High by step 1, so the sentence does not cap High; a metric that no loaded rule requires keeps its row default; the Low tier definition, decision procedure step 5, and the Document calibration rule are each read and none contradicts the sentence. `[class: REPOSITORY_TEST]`
- [ ] Run `git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120` and confirm it hits `agents/skills/review-agents/severity-calibration.md`. `[class: REPOSITORY_TEST]`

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

Evidence:
- Authoring sweep (`git grep -n "not important now"` and `git grep -n -i "backlog admission"` outside `docs/history/`) found the homes that say a related finding may be dropped: `AGENTS.md:85`; `agents/skills/receiving-review/SKILL.md` lines 185, 212, 220, 515 to 516 (Fix-risk triage rules 2 and 3), 519, 521; `agents/skills/review-loop/SKILL.md:54`; `agents/skills/review-plan/SKILL.md:109`; `agents/skills/doing-code-review/SKILL.md:21`; `agents/skills/execute-plan/phase-3-review.md:93`; `agents/skills/execute-plan/recovery-and-integration.md:41`; `agents/skills/execute-plan/invocation-and-orchestration.md:138`; `agents/skills/execute-plan/subagent-prompts.md` lines 416, 424, 432. `agents/skills/execute-plan/implementation-loop.md:112` (in-diff carve-out: findings beyond the cap "stay backlog-only") and `agents/skills/execute-plan/subagent-prompts.md:199` (the matching worker rule) are re-read in this task; a related in-diff finding is never a backlog item, so the clause is reworded to follow Backlog admission.
- Some drop routes do not contain the phrase "not important now": `receiving-review` lines 515 and 516 ("drop the rest with", "drop it with"), line 521 ("drop when related"), and `implementation-loop.md` line 112 ("stay backlog-only"). The second stale-phrase list in the Validation Commands holds these exact fragments; on main it prints four lines. The blocking-finding phrases (review-loop Cap and exit step 4, One iteration step 3, the Quick prompt, `phase-3-review.md` line 15 and Step 3.5 row 2) say nothing about a related non-blocking finding and are left unchanged.

- [ ] Re-run `git grep -n "not important now" -- . ':!docs/history'` and `git grep -n -i "backlog admission" -- . ':!docs/history'` on the landed base, and compare with the Evidence list. Any home found now but not listed is added to this task; any listed home already gone is skipped. Record both greps and the second stale-phrase list in the task log. `[class: REPOSITORY_TEST]`
- [ ] In `AGENTS.md` (Machinery admission protocol, Backlog admission bullet) make the bullet a short pointer to the canonical home that does not restate the class. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] In `agents/skills/receiving-review/SKILL.md` reword in place: line 394 (the returned-for-ask exception also covers a rule-backed finding the run cannot fix, not only a fix-risk hold); lines 185, 212, and 220 (a related finding follows Backlog admission, no "is dropped" claim); Fix-risk triage rules 2 and 3 at lines 515 and 516 (a rule-backed finding is returned for ask instead of dropped, by pointer to the canonical home; neither rule keeps the old fragments "drop the rest with" or "drop it with"; one clause says that returned for ask under rule 2 never reopens structural surgery on a regressing family, so the question offers the minimal additive fix or a decision); lines 519 and 521 (a finding dropped under rules 2 and 3 is never a rule-backed one; the relay happens at loop exit or stop, matching Step 3.5; the post-answer conversion reads "fix, drop a related finding that is not rule-backed, or backlog item when not related"). `[class: IMPLEMENTATION_REQUIRED]`
- [ ] In `agents/skills/review-loop/SKILL.md` change only Cap and exit step 5. Reword the drop sentence so it points at `receiving-review` **Backlog admission** (naming it) and is true for the narrowed class. Add one pointer clause, placed before the sentence "State the final round ... in the exit report.", that a rule-backed finding held for ask stops the loop for user direction per Backlog admission. Leave the committed-head clause for the sibling plan. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] In `agents/skills/review-plan/SKILL.md` (line 109) and `agents/skills/doing-code-review/SKILL.md` (line 21) reword "fix them or drop them" and "related ones are fixed or dropped" to a pointer to Backlog admission. Each file must name Backlog admission after the edit; neither clause is deleted. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] In `agents/skills/execute-plan/phase-3-review.md` replace the drop wording at line 93 with a pointer to Backlog admission. In `recovery-and-integration.md` (line 41) and `invocation-and-orchestration.md` (line 138) replace each "a related one is dropped or fixed with `not important now`" with a pointer that names Backlog admission and says a rule-backed one is fixed or returned for ask. In `phase-3-review.md` Step 3.5 add one condition to the existing stop row ("Fix-risk stop conditions met ..."): or the loop would exit with a rule-backed finding held for ask (`receiving-review` Backlog admission). Add no other row, clause, or count. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] In `agents/skills/execute-plan/subagent-prompts.md` update the address-review prompt step 7 and the Return format (lines 416 to 432): the drop reason `not important now` applies only to a related, non-blocking finding that is not rule-backed; a rule-backed finding that is not fixed is left `pending` in the review record, so the orchestrator reads it from the `Remaining (pending)` count and the record's Triage lines. Add no count and no new line to the return format. Remove or shorten adjacent words so the file does not grow. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] In `agents/skills/execute-plan/implementation-loop.md` (line 112) and `agents/skills/execute-plan/subagent-prompts.md` (line 199) reword the beyond-cap in-diff outcome so a related finding follows Backlog admission (a rule-backed one is returned for ask) and a not-related finding keeps its backlog item. The new text does not contain "stay backlog-only". `[class: IMPLEMENTATION_REQUIRED]`
- [ ] Probe the stop against the landed text: confirm the Step 3.5 stop row lists a held rule-backed finding at loop exit, that `review-loop` Cap and exit step 5 points at Backlog admission, and that a held non-blocking finding is not counted as an unresolved blocking finding or a new finding for the round cap or the early exit. If the landed text would refuse or loop instead of stopping, state the exact refusal in the task log and return the question to the operator instead of adding a gate. `[class: REPOSITORY_TEST]`
- [ ] Count net bytes over all touched files with `for f in $(git diff --name-only <pre-task-1-sha> HEAD -- agents AGENTS.md); do echo $(( $(wc -c < "$f") - $(git show <pre-task-1-sha>:"$f" | wc -c) )); done | awk '{s+=$1} END{print s+0}'` after the Task 3 commit. The ceiling is 3000 bytes. Meet it by rewording in place and shortening adjacent text; the ceiling has no overage clause, and a required clause is never dropped to meet it. Run `python3 -m unittest scripts.test_harness_policy_contract`, `python3 scripts/skill_text_budget.py --check --suite`, and `python3 scripts/check_sentence_length.py agents/skills/receiving-review/SKILL.md agents/skills/review-agents/severity-calibration.md AGENTS.md agents/skills/review-loop/SKILL.md agents/skills/review-plan/SKILL.md agents/skills/doing-code-review/SKILL.md agents/skills/execute-plan/phase-3-review.md agents/skills/execute-plan/recovery-and-integration.md agents/skills/execute-plan/invocation-and-orchestration.md agents/skills/execute-plan/subagent-prompts.md agents/skills/execute-plan/implementation-loop.md` (advisory; read the evidence lines for changed lines only), then `bash scripts/check-no-em-dash.sh added-lines --base main` and `bash scripts/scan-public-hygiene.sh`. Record the numbers and name the test path checked (`scripts/test_harness_policy_contract.py`). A pinned phrase that moved gets its test updated in the same change; none is expected. `[class: REPOSITORY_TEST]`
- [ ] Re-run `git grep -n -i "rule-backed" -- agents AGENTS.md | cut -c1-120`, `git grep -l -i "backlog admission" -- agents AGENTS.md`, `git grep -n -E "fix them or drop them|are fixed or dropped|or dropped as not important now|related (finding|one) is (fixed or )?dropped|dropped when related|is dropped with .not important now. in the record|fixed or dropped with" -- agents AGENTS.md`, and `git grep -n -i -F -e "drop the rest with" -e "drop it with" -e "drop when related" -e "stay backlog-only" -- agents/skills/receiving-review agents/skills/review-loop agents/skills/execute-plan agents/skills/review-plan agents/skills/doing-code-review`, plus `git grep -l "not important now" -- agents AGENTS.md`. Check each against the Expect list of the Validation Commands: the listing hits the eight files and line anchors named there, the Backlog admission file list gains the five named homes, and both stale-phrase lists print nothing. Confirm every remaining `not important now` or Backlog admission mention outside `docs/history/` is the canonical home or a pointer true for the narrowed class. Read `implementation-loop.md` line 112, `subagent-prompts.md` lines 416 to 432, and `receiving-review` lines 519 and 521 by hand, because no list can see them, and record each reading. `[class: REPOSITORY_TEST]`

Done when: both stale-phrase lists print nothing; the `rule-backed` listing hits the eight files and anchors; every remaining `not important now` or Backlog admission mention outside `docs/history/` is the canonical home or a pointer; the net byte count is at most 3000; the pins suite passes.
