# Plan: Measure plain technical English and rewrite the plans skill as a pilot

Backlog origins (scope of record):
- docs/history/backlog/2026-11-28-explain-simply-reach-census-operator-facing-jargon.md
- docs/history/backlog/2026-11-28-phase-1-pre-plan-artifacts-skip-terms-dictionary.md
Driving force: external (primary; source: the two backlog origins above and the operator's chat request of 2026-11-28 to rewrite every instruction and skill) + code-quality (secondary)
Surface: docs/AGENTS.md, agents/skills/plans/SKILL.md, agents/skills/plans/phase-0-placement.md, agents/skills/plans/phase-1-requirements.md, agents/skills/plans/plan-format.md, agents/skills/plans/validation-authoring-rules.md, agents/skills/plans/plan-quality-gate.md, agents/skills/plans/task-design.md, agents/skills/plans/plan-lifecycle.md, agents/skills/plans/universal-patterns.md, agents/skills/plans/handoff-and-done.md, agents/skills/plans/integration-points.md, agents/skills/plans/budget-gate.md, agents/skills/review-agents/documentation.md, agents/skills/how-to-write-skills/SKILL.md, scripts/check_sentence_length.py, scripts/test_check_sentence_length.py, scripts/test_plain_english_rule_lines.py, docs/maintenance/glossary.md, docs/maintenance/clear-technical-english-analysis-2026-11-28.md, docs/history/prompts/plan/2026-11-28-plain-english-rewrite-batches.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-28-plain-english-checks-net-growth.md
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-clear-technical-english-reach-r*.md
Execution dependency: docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md; docs/history/plans/2026-11-28-question-file-disposal-regrowth-stop.md (landings; shared-file seam rule: both open plans change rules in pilot files that Tasks 4 to 8 rewrite, so this plan's execution waits on their landed branches through the parked-dependency machinery)
Execution budget: 9.75h total, largest task 1.5h
Executed: yes
Force justification: the primary force is not one of the five driving principles. The plan is implemented because a hard rule is violated and the operator asked for it. The maintenance loop does not set it aside, for the same two reasons.

## Terms

- **ASD-STE100**: the writing standard that the hard rule requires. Its rule 5.1 limits an instruction sentence to 20 words. Its rule 6.3 limits a description sentence to 25 words.
- **Hard rule**: the rule "Clear technical English" in `docs/AGENTS.md`. It is always in force.
- **Instruction sentence**: a sentence that tells the reader to do something. A **description sentence** tells how something is.
- **Done-check**: the rule that a file must pass before we call it rewritten. It has two parts: the sentence report and the word review.
- **Sentence report**: the output of `scripts/check_sentence_length.py` for one file. It lists each sentence over 20 words.
- **Word review**: the review of the words in a rewritten file by the reviewers. A word that is not everyday English must be a name, a glossary entry, or a word defined in the same file.
- **Rule review**: the review that compares old and new text rule by rule.
- **House word**: a word that this repository gave a special meaning. Examples: `closeout`, `duty`, `arm`, `lane`.
- **Plain words first**: the rule of the operator for house words. Replace a house word with a plain word when a plain word says the same thing. Keep it only when it names a file, a script, a field, or a check.
- **Kept word**: a house word that stays, because it names something.
- **Glossary**: `docs/maintenance/glossary.md`. It defines the project terms of this repository.
- **Plans chat**: the questions and the confirmation block that the `plans` skill writes in chat before a plan file exists.
- **Requirements buffer**: the file `{tmp_dir}/plan-requirements-<slug>.md`. It stores the decisions made before the plan is written.
- **Step 1.4 block**: the confirmation block of the `plans` skill that shows the validated requirements.
- **Frozen text**: text that must stay word for word. A test or a script can read it. A rule in another file can cite it by name. It can be a named literal of the output contract of a skill.
- **Output contract**: the text that a skill tells its user to write, word for word.
- **Reader**: the test, the script, or the file that needs a literal word for word.
- **Freeze list**: the list of the frozen text of the pilot files. Part 5 of the findings record holds it, with the reader of each literal.
- **Pinned-phrase test**: a test that requires a phrase word for word in a skill file.
- **Pilot files**: the 12 Markdown files of `agents/skills/plans/`. Their rewrite is the **pilot**, the first small rewrite.
- **Batch**: one group of files that a later plan rewrites and merges together.
- **Skill text**: the instruction files under `agents/skills/`. The **pilot files** are the skill text of one skill.
- **Outside-source skill**: one of the 6 skills that come from an outside repository.
- **Instruction file**: `docs/AGENTS.md`, `AGENTS.md`, or `README.md`. A **hook read-me file** is a `README.md` under `agents/hooks/`.
- **Maintenance docs**: the files under `docs/maintenance/`. The **lessons file** is `docs/maintenance/development_lessons.md`. The **shared guidelines** are the files under `projects/.ai-playbook/`.
- **Findings record**: `docs/maintenance/clear-technical-english-analysis-2026-11-28.md`.
- **Place**: a kind of text that agents write and the operator reads. A chat reply is a place. A plan file is a place.
- **Record**: a file that stores what happened or what was decided. `docs/history/` holds records.
- **Question file**: a file in `docs/history/questions/` that holds a question to the operator and the answer.
- **Prompt entry**: a file in `docs/history/prompts/plan/` that describes one job. The maintenance loop writes a plan from it.
- **Skill-change review**: the review of the exact diff of changed skill files that `AGENTS.md` requires before a commit.
- **Byte cap**: the maximum size of a skill file, stored in `scripts/skill_text_budget_caps.json`.
- **Required suite**: the complete test run that `AGENTS.md` names (`mise run test:required`).
- **Operator**: the person who owns this repository. The operator asks for a plan and answers its questions.
- **Session**: one run of an agent, from its first message to its last.
- **Load**: the runtime reads an instruction file or a skill into the context of a session.
- **First-party skill**: a skill that this repository wrote. The other skills come from an outside source. Task 3 counts both groups when it runs.
- **Skill-change log**: the `CHANGELOG.md` file of a skill.
- **Gate**: a check that stops a run when its condition fails. The **budget gate** pauses a run when the usage window is nearly empty. The **review gate** is the set of review steps that a plan passes before execution.
- **Hook**: a small script that the runtime calls before or after a tool call.
- **Runner**: the program that runs the tests. The **focused run** of a test file runs that file alone.
- **Backlog row**: a file under `docs/history/backlog/` that records one finding for a later plan.
- **Maintenance loop**: the scheduled `maintenance` runs. They write plans from prompt entries and execute them.
- **Router**: the part of `agents/skills/plans/SKILL.md` that sends each step to its module.
- **Module**: one Markdown file of the `plans` skill other than `SKILL.md`. The **pilot files** are the router and 11 modules.
- **Pilot task**: one of Tasks 4 to 8. Each one rewrites a group of pilot files.
- **Review record**: the file that a plan review writes under `.ai-playbook/reviews/`.
- **Plans review**: the review of a plan file by the `review-plan` skill.
- **Lens**: one catalog of patterns that a reviewer reads. The **documentation lens** is `agents/skills/review-agents/documentation.md`.
- **Blocking finding**: a review finding that the plan must fix before execution.
- **Witness**: one test case that shows one stated behavior. For new machinery, a witness is the proof of approval: an answered question file, or an incident from another repository (`AGENTS.md`, Machinery admission protocol).
- **Grill**: a question round with the operator that removes doubt before a plan is written. A **grilled point** is one decision made in that round.
- **RED**: a test fails. **GREEN**: a test passes. A test is RED before the code exists and GREEN after it.
- **Characterization test**: a test that records the behavior of the old text before a rewrite.
- **Baseline**: the measurement before a change.
- **One-off probe**: a script that serves one measurement and is not kept.
- **Diff**: the changed lines between the old text and the new text.
- **Wall time**: the clock time from the start of a task to its end.
- **Paying sibling**: a blocker that a change removes to pay for a blocker that it adds (`AGENTS.md`, Machinery admission protocol).
- **Gate delta**: the line of a plan that lists the gates and the other machinery that a change adds or removes. A **refusal class**, a **hard gate**, a **fence**, a **protocol layer**, a **schema field**, and a **pausing condition** are the kinds of machinery that the line names.
- **Promotion**: the step that moves a check from a report to a blocker. Promotion needs a true catch: one real defect that the check found.
- **Fork**: a local copy of a skill from an outside source that no longer takes the updates of its source.
- **Rule line**: one line of skill text that states a rule. A **pointer line** names the home of a rule.

## Why

The hard rule "Clear technical English" is in force, and agents do not follow it. Three earlier fixes checked that the rule loads, and none measured the text. The skill text that a session loads uses house words and long sentences, and the session copies that style into the plans chat.

## Gist & Examples

TLDR: This plan finds why the hard rule is not followed, sets a measured target for plain technical English, rewrites the `plans` skill as a pilot, and makes the plans chat show a dictionary first, because the operator asked for it.

**Before (today).** A plans session writes the Step 1.4 block. The block uses the phrase "census adjudication legs", and no dictionary explains it. The operator asks for a dictionary. The session had the hard rule loaded. It also loaded the `plans` skill, where 54% of the sentences have more than 20 words. No script measures a file, and no review checks the words.

**After (this plan).** The requirements buffer opens with a `## Dictionary` section. The Step 1.4 block shows that dictionary before the goal. The plans review checks that each plan term is in the buffer dictionary. The pilot files pass the done-check, and each of their rules keeps its meaning. `scripts/check_sentence_length.py` reports every long sentence of a Markdown file.

Examples:

- Sentence report: given a file with one sentence of 30 words, expects a line with the file path, the line number, and the word count, and a last line `OUTCOME: fail`.
- House word in prose: given the phrase "After the landing, the closeout follows the Worktree-first standard" in `agents/skills/plans/handoff-and-done.md`, expects a plain phrase such as "After the landing, the last steps of the run follow the Worktree-first standard".
- House word in a name: given the label `Landing closeout` in `agents/skills/plans/plan-lifecycle.md`, a kept word that names a check and that two files cite in prose, expects the label to stay, the literal in the freeze list, and `closeout` in the glossary.
- Frozen text: given the heading `## Phase 0: Authoring Placement Setup (Run at Every Authoring Session Start)` in `agents/skills/plans/phase-0-placement.md`, which `scripts/test_execute_plan_referral_contract.py` reads, expects the same heading after the rewrite.

Edge cases that led to decisions:

- A sentence with 21 to 25 words passes the script. The reviewers apply the 20-word limit to instruction sentences, because the script cannot tell an instruction from a description.
- Front matter, code blocks, code spans, headings, tables, and block quotes are not prose. The script does not count them, and a code span counts as one word.
- A house word that names a file, a script, a field, a check, or a label that another file cites stays. It becomes a kept word with a glossary entry. Four such names are known today (Standing constraint 2).
- Two open plans change rules in five pilot files. This plan executes after both have landed, so that it rewrites their final text (see `Execution dependency` in the header).
- A pinned-phrase test changes with the rewrite. Frozen text does not change.
- A rewritten file must stay below its byte cap. Repeated text goes first. An incident story inside a rule may move to the findings record. A pilot task that still cannot fit a file stops and asks the operator.
- Records stay as written. New records follow the hard rule.

## Outcome

The `plans` skill reads in plain technical English, a script measures long sentences, and the plans chat shows a dictionary before any special word.

- `scripts/check_sentence_length.py` reports the long sentences of any Markdown file, and no gate, hook, or test runner calls it.
- The pilot files pass the done-check, and their rules keep their meaning.
- The plans chat shows a dictionary first, and the plans review checks it.
- The findings record holds the cause, the decision for each place, the inventory for the later batches, and the cost of the pilot.

Follow-up disposition: the later batches are not orphans. Task 10 writes one prompt entry that asks for five batch plans, in the order of Standing constraint 12, and names the lessons file as the plan that comes after them. A place that part 2 of the findings record shows without any rule today becomes one backlog row in Task 10. Three candidates are rejected with their evidence in the prompt entry: a rewrite of the outside-source skills (a permanent fork of each, for text with 5% long sentences), a rewrite of records (immutable history), and a blocker for the script (promotion needs a true catch, per `AGENTS.md`).

Gate delta: no new refusal class, hard gate, fence, protocol layer, schema field, or pausing condition, and none removed. Added, with the approval of the operator in the question file: one report script that no gate, hook, or runner calls; two rule lines, two pointer lines, and one template line in the `plans` skill; one blocking review duty in the documentation lens (witness: the same question file and the incident of 2026-11-28). No paying sibling applies, because the additions do not block a run.

## Assumptions

- assume the findings record is `docs/maintenance/clear-technical-english-analysis-2026-11-28.md`; basis: three dated analysis documents already live in `docs/maintenance/`.
- assume the glossary is the one home for the kept words; basis: `agents/skills/domain-modeling/SKILL.md` Step 0 names it for this repository.
- assume the done-check has one home: the pointer bullet at `agents/skills/how-to-write-skills/SKILL.md:80` gains the script command and the word rule (insertion D1 of Task 9); basis: the hard rule names that skill as the authoring skill and refuses a new skill.
- assume the script skips front matter, code blocks, code spans (one word each), headings, tables, and block quotes, reports every sentence over 20 words, and exits with code 1 when a sentence has more than 25 words; basis: the operator's answer to question 1, the limits of rules 5.1 and 6.3, and `scripts/OUTCOME_CONTRACT.md`.
- assume the reviewers apply the 20-word limit to instruction sentences, because the script cannot tell an instruction sentence from a description sentence; basis: the operator's answer to question 1.
- assume a pinned-phrase test changes in the same change as the phrase it requires; basis: the operator's answer "Update the test (Recommended)".
- assume the byte caps stay. The pilot files use 183,932 bytes of 355,193 allowed (48% free); the tightest files are `agents/skills/plans/phase-1-requirements.md` (19% free) and `agents/skills/plans/plan-format.md` (22% free); basis: the operator's answer "Stay below the cap (Recommended)" and `scripts/skill_text_budget_caps.json` (measured 2026-11-28 at `17db3c779`).
- assume no gate, hook, or runner configuration calls the script; basis: the operator's answer "Report only (Recommended)" and the machinery admission rule in `AGENTS.md`.
- assume Task 3 repeats the inventory of pinned phrases for the pilot files before the first edit; basis: the inventory of 2026-11-28 found 23 candidate phrases in 8 test files and can have missed some.
- assume the later batches follow the order of Standing constraint 12; basis: the operator's answer "Few pins first (Recommended)".
- assume records stay as written, and new records follow the hard rule; basis: the operator's answer "Records stay as written (Recommended)".
- assume the batch plans come from one prompt entry in `docs/history/prompts/plan/`; basis: the operator's answer "Pilot first, then batches (Recommended)", and `scripts/check_investigate_entries.py` checks that folder.
- assume the lessons file gets its own plan after the batches, and the outside-source skills are not rewritten; basis: the two answers of the operator on 2026-11-28.
- assume the repository copies no text and no dictionary from ASD-STE100; basis: the copyright notice in the official Issue 9 document, and the completed plan `docs/history/plans/completed/2026-11-16-asd-ste100-codex-shared-corpus.md`.
- assume the required suite runs at the final boundary of the run, as `AGENTS.md` requires, and is not a command of this plan; basis: `test_suite_policy = "focused-never-full"` in `.ai-playbook/facts.md`, rule 44 of `projects/.ai-playbook/coding_guidelines.md`, and rule 45 of `agents/skills/plans/validation-authoring-rules.md`.
- assume an incident story inside a rule is not part of the rule, and may move to the findings record when a rewritten file cannot stay below its byte cap; basis: the rule "Land the rule, not the story" in `AGENTS.md`, the operator's decision that the caps stay, and the operator's answer "Yes, stories may move" of 2026-11-28.
- assume this plan executes after `docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md` and `docs/history/plans/2026-11-28-question-file-disposal-regrowth-stop.md`; both plans are open and change rules in five pilot files (`agents/skills/plans/phase-0-placement.md`, `agents/skills/plans/SKILL.md`, `agents/skills/plans/integration-points.md`, `agents/skills/plans/handoff-and-done.md`, and `agents/skills/plans/plan-lifecycle.md`); basis: the seam rule in `agents/skills/plans/plan-format.md`, and on 2026-11-28 the latest review record of each plan reads `ready=yes` while each plan file still reads `Executed: no`. When the operator runs this plan first, each of the two plans re-anchors its task text on the new words before it runs.
- assume a house word stays inside a frozen name, and gate 4 of the Validation Commands frees only a literal of the freeze list that has two or more words; basis: the approved success criterion "the review finds no undefined house word in them", validation rule 28 in `agents/skills/plans/validation-authoring-rules.md` (a forbidden-pattern sweep must not cover frozen text), and the four names that Standing constraint 2 lists.
- assume no script reads the three named literals of the Step 1.4 block from `agents/skills/plans/phase-1-requirements.md` today, and no test reads the heading `## Module dispatch (the router contract)` of `agents/skills/plans/SKILL.md`; basis: a search of `scripts/` and `agents/hooks/` on 2026-11-28, where `scripts/test_learn_router_dispatch.py` reads only the copy in `agents/skills/learn/SKILL.md`. Both stay as frozen text for the reasons in Standing constraint 2.

Decision points requiring a grill: done-check has two parts, a sentence report and a word review (operator, chat, 2026-11-28; affects Evaluation Criteria and Tasks); house words follow plain words first, and kept words go to the glossary (operator, chat, 2026-11-28; affects Outcome and Tasks); plan shape is a pilot first and then one plan per batch (operator, chat, 2026-11-28; affects Outcome and Tasks); records stay as written (operator, chat, 2026-11-28; affects Outcome and Review Scope); the lessons file gets its own plan later (operator, chat, 2026-11-28; affects Outcome); the outside-source skills stay as they are (operator, chat, 2026-11-28; affects Outcome and Review Scope); pinned-phrase tests change with the rewrite (operator, chat, 2026-11-28; affects Tasks); the script is a report only (operator, chat, 2026-11-28; affects Evaluation Criteria and Gate delta); the plans chat lines are all approved (operator, chat, 2026-11-28; affects Tasks); the byte caps stay (operator, chat, 2026-11-28; affects Evaluation Criteria); the batch order is few pins first (operator, chat, 2026-11-28; affects the findings record); an incident story may move to the findings record when a pilot file cannot fit its byte cap (operator, chat, 2026-11-28; affects Standing constraints and Tasks)

## Standing constraints

1. Meaning of a rule. Each rule in a rewritten file keeps its force (`must`, `never`, `only`), its conditions, its limits, its numbers, and its named literals.
2. Frozen text stays byte for byte. Task 3 writes the freeze list. Known today:
   - `agents/skills/plans/phase-0-placement.md` holds the heading `## Phase 0: Authoring Placement Setup (Run at Every Authoring Session Start)`. `scripts/test_execute_plan_referral_contract.py` reads the heading and the phrases under it. The router cites the heading.
   - `agents/skills/plans/integration-points.md` holds the heading `` ### With `execute-plan` skill ``. The same test reads the heading and the phrases under it.
   - `agents/skills/plans/SKILL.md` holds the heading `## Module dispatch (the router contract)`. Six files of five skills share this heading name. No test reads the copy of the `plans` skill. It stays, so that the routers keep one name.
   - `agents/skills/plans/phase-1-requirements.md` holds three named literals of the Step 1.4 block: `Decision points requiring a grill: none remain.`, `Scope extensions (grilled): none proposed.`, and `Sources inspected: not a tracker-linked request.` Each plan file renders these lines. No script reads them from the skill file today. They stay as part of the output contract of the skill.
   - Four names hold a house word of gate 4 and stay. The field names `indeterminate-recording duty` and `disclosure duty` are in `agents/skills/plans/phase-1-requirements.md`, and `agents/skills/execute-plan/implementation-loop.md` names the four fields of the declaration. The labels `Landing closeout` and `Question-file closeout` are in `agents/skills/plans/plan-lifecycle.md`. `agents/skills/execute-plan/archive-and-cleanup.md` cites the `Question-file closeout` duty by name. It names the landing closeout in prose only. Both labels stay: each names a check, and gate 4 frees them through the freeze list.
   - Each module heading that the router names stays.
   - The phrases that the test of Task 2 requires are frozen text from that task on. Four witnesses of that test read pilot files: `agents/skills/plans/phase-1-requirements.md` and `agents/skills/plans/plan-format.md`. Their phrases are rows of the freeze list. The other two witnesses read `agents/skills/review-agents/documentation.md` and `agents/skills/how-to-write-skills/SKILL.md`. No pilot task rewrites these two files, so their phrases have no row. The test of Task 2 reads them.
3. The `plans` skill keeps its workflow, its checks, and its output contract. A task changes words and sentences, not steps. Each module heading that `agents/skills/plans/SKILL.md` names stays as it is.
4. Plain words first. Replace a house word with a plain word when a plain word says the same thing. Keep a word only when it names a file, a script, a field, a check, or a label that another file cites by name. Each kept word goes to the glossary in Task 9.
5. Sentence length. An instruction sentence has at most 20 words. A description sentence has at most 25 words.
6. Byte cap. Each rewritten file stays below its byte cap. Repeated text goes before a rule changes. When a file still does not fit, an incident story inside a rule moves to the findings record with its rule number. A rule is never dropped. When a file still does not fit, the pilot task stops there and asks the operator (`AGENTS.md`, Bounded repair). The task goes on only with the answer of the operator. When the answer keeps the old text of a file, the run amends this plan first. Gate 3 and gate 4 must then agree with the answer. Task 10 records the question and the answer in part 6.
7. Text hygiene. No em dash in a changed file. The `description` line of each `SKILL.md` stays at most 1024 characters. The repository copies no text and no dictionary from ASD-STE100.
8. Pinned-phrase tests. A test that requires an old phrase changes in the same change as the phrase. The meaning of the test does not change.
9. Review before each skill commit. The skill-change review runs before each commit of files under `agents/skills/`. It has two more duties in this plan: the word review and the rule review.
10. The script stays a report. No gate, hook, or runner configuration calls `scripts/check_sentence_length.py`.
11. Records. Files under `docs/history/` and the two skill change logs stay as written, with two exceptions: the prompt entry and the backlog row of Task 10.
12. Batch order for the later plans. Batch 2 is the other first-party skills with few pinned-phrase tests. Batch 3 is the instruction files and the hook read-me files. Batch 4 is `docs/maintenance/` without the lessons file. Batch 5 is the shared guidelines. Batch 6 is the skills with many pinned-phrase tests: `maintenance`, `execute-plan`, `review-agents`, `learn`, and `done`. The lessons file comes after batch 6, in its own plan.
13. Decisions for each place. Each place gets plain words first. A chat message, a question file, and a prompt entry also show a dictionary before any special word. The script is a report for each place where the text is a stored file.

## Evaluation Criteria

**Quality dimensions:**
- Measured: the sentence report of the 12 pilot files ends with `OUTCOME: pass`.
- Words: the word review of each pilot task finds no house word that has a plain equivalent in the files of the task. A house word that stays is inside a literal of the freeze list and has a glossary entry.
- Meaning: the rule review of each pilot task confirms that each rule keeps its force, its conditions, its limits, its numbers, and its literals.
- Tests: the two new test files pass, and each pinned-phrase test that changed passes with the same meaning.
- Size: each pilot file is below its byte cap.
- Hygiene: no em dash in a changed file, and the public hygiene scan passes.
- Review skills: the two checks of `AGENTS.md` for `agents/skills/review-agents/` pass, because one line is added there.
- Repository suite: the required suite passes at the final boundary of the run, as `AGENTS.md` requires. It is not a command of this plan.

**Done when:**
- The Validation Commands block ends with `ALL PLAN CHECKS PASS` and exits 0.
- The review record of each pilot task states two results: the word review found no house word with a plain equivalent, and the rule review found no change of meaning.
- The prompt entry exists and passes `scripts/check_investigate_entries.py`.
- The findings record has its six parts, and part 6 has one row for each pilot file.

**Ship when:**
- none.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code and documents:**
- `scripts/check_sentence_length.py` (Task 1) *(new)*
- `agents/skills/plans/phase-1-requirements.md` (Task 2, Task 5)
- `agents/skills/plans/plan-format.md` (Task 2, Task 6)
- `agents/skills/review-agents/documentation.md` (Task 2)
- `docs/maintenance/clear-technical-english-analysis-2026-11-28.md` (Task 3, Task 10) *(new)*
- `agents/skills/plans/SKILL.md` (Task 4)
- `agents/skills/plans/phase-0-placement.md` (Task 4)
- `agents/skills/plans/plan-lifecycle.md` (Task 4)
- `agents/skills/plans/handoff-and-done.md` (Task 4)
- `agents/skills/plans/universal-patterns.md` (Task 4)
- `agents/skills/plans/task-design.md` (Task 4)
- `agents/skills/plans/integration-points.md` (Task 4)
- `agents/skills/plans/validation-authoring-rules.md` (Task 7)
- `agents/skills/plans/plan-quality-gate.md` (Task 8)
- `agents/skills/plans/budget-gate.md` (Task 8)
- `docs/maintenance/glossary.md` (Task 9)
- `agents/skills/how-to-write-skills/SKILL.md` (Task 2 reads it; Task 9 changes it)
- `docs/history/prompts/plan/2026-11-28-plain-english-rewrite-batches.md` (Task 10) *(new)*
- `docs/history/questions/2026-11-28-plain-english-checks-net-growth.md` (review-only). No task edits it. Gate 11 lints it, and gate 13 scans it.

**Tests:**
- `scripts/test_check_sentence_length.py` (Task 1) *(new)*
- `scripts/test_plain_english_rule_lines.py` (Task 2, Task 9) *(new)*
- `scripts/test_execute_plan_referral_contract.py` (Task 4; it reads `agents/skills/plans/phase-0-placement.md` and `agents/skills/plans/integration-points.md`; gate 5c runs it)
- Other pinned-phrase tests of the pilot files: Task 3 lists them per file, the pilot task of that file changes them, and gate 5c runs each one that the freeze list names

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop it as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when a change is needed to keep docs aligned with this plan; not every path needs listing upfront.

**Out of scope; reject unless plan-related:**
- `docs/AGENTS.md`; it is the home of the hard rule and the defect, and this plan does not edit it (review-only).
- `agents/skills/review-plan/`; the one review line lives in the documentation lens.
- `agents/skills/execute-plan/`; it cites four frozen names of two pilot files, and this plan reads it and edits none of it.
- The two plans of the `Execution dependency` line; this plan executes after them and edits neither.
- `docs/history/` and the two skill change logs, apart from the prompt entry and the backlog row of Task 10; records stay as written.
- `docs/maintenance/development_lessons.md`; it gets its own plan after the batches.
- The 6 outside-source skills; they stay as they are.
- Every other skill file, the instruction files, the hook read-me files, the maintenance docs, and the shared guidelines; they belong to the later batches.
- `scripts/skill_text_budget_caps.json`; the caps stay.
- `mise.toml` and every runner configuration; no gate calls the script.

## Validation Commands

Authoring record (2026-11-28, before review round 1; the pilot files at `17db3c779`):

- `bash scripts/check-no-em-dash.sh paths` on this plan and on the question file: exit 0.
- `bash scripts/scan-public-hygiene.sh`: `OUTCOME: pass`, exit 0.
- `scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round` on this plan: `OUTCOME: pass`, exit 0.
- This block, run as written on that tree: `bash -n` passes, and the run stops at the file pre-check with `TOOL ERROR: missing file docs/maintenance/clear-technical-english-analysis-2026-11-28.md`, exit 1. That is the first gate that fails.
- Each gate ran alone on that tree, without the file pre-check. Gate 1 and gate 2 exit 1, because the two test files do not exist. Gate 3 exits 1, because the script does not exist. Gate 4 exits 1 on `agents/skills/plans/SKILL.md`. Today 10 of the 12 pilot files hold one of the three words. Gate 5 passes 5a with its 4 literals and stops at 5b, because the findings record does not exist. Gates 6 to 8 exit 1 for the same reason. Gate 9 passes. Gate 10 passes. Gate 11 passes. Gate 12 exits 1, because the prompt entry does not exist. Gate 13 exits 1, because the findings record and the prompt entry are missing, and exits 0 on the 16 files that exist. Gate 14 passes.
- Gates 4 and 5 ran in a scratch repository on ten states, with the text of this block. Today's files fail at gate 4. A simulated rewrite passes gates 4 and 5 when the freeze list holds the four names, and the referral test passes on it. Each of these states fails with the message of its gate: one file left as today, a kept name that is not in the freeze list, a reworded frozen label, a path that is not a pilot file, a list without a test reader, and a literal of one word. An empty list fails at gate 4 when a file keeps a name, and at gate 5b when no file keeps a name.
- The first draft of this block named a fifth frozen literal in `agents/skills/plans/SKILL.md`. That literal is not in that file. The correction removed it before round 1.
- The first draft of gate 4 freed no name, so it could not pass while the four names stayed. The first draft of gate 5 named two wrong readers: `scripts/test_learn_router_dispatch.py` reads the `learn` router, and `scripts/plan_readiness.py` does not read the three named literals. Both drafts were corrected before round 1. Gate 4 then dropped one Bash substitution, because Bash 3.2 does not return from it on two literals.
- Review round 1 found two blocking defects in the plan text and one stale count. The fold before round 2 changed no gate. It scoped the freeze list to the four witnesses of Task 2 that read pilot files. It replaced the keep-old-text rule of Standing constraint 6 with a stop and a question to the operator. It removed the skill count from the Terms, because the branch base holds 51 skill folders and the primary checkout holds 52 (`session-rem`).
- Review round 2 found no blocking defect and one low finding. The fold corrected the claim about who reads the `Landing closeout` label: `agents/skills/execute-plan/archive-and-cleanup.md` cites the `Question-file closeout` duty by name, and names the landing closeout in prose only. No gate changed.

```bash
REPO="$(git rev-parse --show-toplevel)"
VENV_BIN="$HOME/.agents/venvs/ai-playbook-test/bin"
RECORD="docs/maintenance/clear-technical-english-analysis-2026-11-28.md"
QUESTION="docs/history/questions/2026-11-28-plain-english-checks-net-growth.md"
ENTRY="docs/history/prompts/plan/2026-11-28-plain-english-rewrite-batches.md"
PILOT=(agents/skills/plans/SKILL.md agents/skills/plans/phase-0-placement.md agents/skills/plans/phase-1-requirements.md agents/skills/plans/plan-format.md agents/skills/plans/validation-authoring-rules.md agents/skills/plans/plan-quality-gate.md agents/skills/plans/task-design.md agents/skills/plans/plan-lifecycle.md agents/skills/plans/universal-patterns.md agents/skills/plans/handoff-and-done.md agents/skills/plans/integration-points.md agents/skills/plans/budget-gate.md)
# The text of one file on one line, without Markdown marks and without line breaks.
flattext() { tr -d '`*' < "$1" | tr '\t\n' '  ' | tr -s ' '; }
# The freeze list (part 5 of the findings record) as rows: the file path, the literal, and the reader, separated by tab characters. A pipe inside a literal is written as \| in the record and is a plain pipe here.
freeze_rows() {
  awk -v ph="$(printf '\001')" '/^## Pilot freeze list/{p=1;next} /^## /{p=0} p { line=$0; gsub(/\\\|/, ph, line); if (!match(line, /^\| `/)) next; n=split(line, c, "|"); if (n < 4) next; gsub(ph, "|", c[3]); for (i=2; i<=4; i++) { gsub(/\t/, " ", c[i]); gsub(/^[ \t]+|[ \t]+$/, "", c[i]) } print c[2] "\t" c[3] "\t" c[4] }' "$RECORD"
}
# The frozen literals of one pilot file ($1), one per line, without Markdown marks.
frozen() { freeze_rows | awk -F'\t' -v f="$1" 'index($1, f) {print $2}' | tr -d '`*' | tr -s ' ' | sed 's/^ //; s/ $//'; }
# stdin without each occurrence of one literal ($1). The match is plain text, not a pattern.
drop_lit() { lit="$1" awk 'BEGIN{l=ENVIRON["lit"]; RS="\001"} {s=$0; while (l != "" && (i=index(s, l))>0) s=substr(s,1,i-1) substr(s,i+length(l)); printf "%s", s}'; }
cd "$REPO" || { echo "TOOL ERROR: no repository root"; exit 1; }
for f in "${PILOT[@]}" "$RECORD" "$QUESTION" "$ENTRY"; do
  test -f "$f" && test -r "$f" || { echo "TOOL ERROR: missing file $f"; exit 1; }
done
# 1. Tests of the sentence-length script.
PATH="$VENV_BIN:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_sentence_length.py -q || { echo "FAIL 1: sentence-length script tests"; exit 1; }
# 2. Tests of the rule lines.
PATH="$VENV_BIN:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_plain_english_rule_lines.py -q || { echo "FAIL 2: rule-line tests"; exit 1; }
# 3. Done-check, part one: no sentence over 25 words in the 12 pilot files.
scripts/py_guard.sh python3 scripts/check_sentence_length.py "${PILOT[@]}" || { echo "FAIL 3: a pilot file has a sentence over 25 words"; exit 1; }
# 4. Three house words that name nothing are gone from the pilot files. RED on 2026-11-28: 10 of the 12 files had a hit.
#    A house word stays only inside a frozen literal of two or more words (part 5 of the findings record).
for f in "${PILOT[@]}"; do
  flat="$(flattext "$f")"
  while IFS= read -r lit; do
    case "$lit" in *" "*) flat="$(printf '%s' "$flat" | drop_lit "$lit")" ;; esac
  done < <(frozen "$f")
  printf '%s' "$flat" | grep -qiE '\b(closeout|duty|prune)\b'; rc=$?
  if [ "$rc" -eq 0 ]; then echo "FAIL 4: a house word that is not a name is left in $f"; exit 1; fi
  if [ "$rc" -ge 2 ]; then echo "TOOL ERROR 4: grep exit $rc on $f"; exit 1; fi
done
# 5. Frozen text stays byte for byte.
# 5a. Four literals known at authoring.
grep -qF '## Module dispatch (the router contract)' agents/skills/plans/SKILL.md || { echo "FAIL 5: frozen literal 1 changed"; exit 1; }
grep -qF 'Decision points requiring a grill: none remain.' agents/skills/plans/phase-1-requirements.md || { echo "FAIL 5: frozen literal 2 changed"; exit 1; }
grep -qF 'Scope extensions (grilled): none proposed.' agents/skills/plans/phase-1-requirements.md || { echo "FAIL 5: frozen literal 3 changed"; exit 1; }
grep -qF 'Sources inspected: not a tracker-linked request.' agents/skills/plans/phase-1-requirements.md || { echo "FAIL 5: frozen literal 4 changed"; exit 1; }
# 5b. The freeze list has rows, names only pilot files, and each of its literals is in its file (Markdown marks and line breaks are not compared).
rows="$(freeze_rows | wc -l | tr -d ' ')"
[ "$rows" -gt 0 ] || { echo "FAIL 5: the freeze list has no row"; exit 1; }
stray="$(freeze_rows | cut -f1 | tr -d '`' | grep -vxF -f <(printf '%s\n' "${PILOT[@]}"))"; rc=$?
if [ "$rc" -eq 0 ]; then echo "FAIL 5: the freeze list names a file that is not a pilot file: $stray"; exit 1; fi
if [ "$rc" -ge 2 ]; then echo "TOOL ERROR 5: grep exit $rc on the freeze list"; exit 1; fi
for f in "${PILOT[@]}"; do
  flat="$(flattext "$f")"
  while IFS= read -r lit; do
    [ -n "$lit" ] || continue
    case "$flat" in *"$lit"*) ;; *) echo "FAIL 5: a frozen literal is not in $f: $lit"; exit 1 ;; esac
  done < <(frozen "$f")
done
# 5c. Each test that the freeze list names as a reader passes.
readers="$(freeze_rows | cut -f3 | tr -d '`' | grep -E '^scripts/test_[A-Za-z0-9_]+\.py$' | sort -u)"
[ -n "$readers" ] || { echo "FAIL 5: the freeze list names no test reader"; exit 1; }
PATH="$VENV_BIN:$PATH" scripts/py_guard.sh python3 -m pytest $readers -q || { echo "FAIL 5: a test that reads frozen text fails"; exit 1; }
# 6. The findings record has its six parts.
for part in 'Why the rule is not followed' 'Places where agents write text, with one decision each' 'House words' 'Inventory for the later batches' 'Pilot freeze list' 'Pilot cost'; do
  grep -qxF "## $part" "$RECORD" || { echo "FAIL 6: the findings record lacks the part: $part"; exit 1; }
done
# 7. Part 2 has 12 numbered rows, one per place.
rows="$(awk '/^## Places where agents write text/{f=1;next} /^## /{f=0} f && /^\| [0-9]+ \|/' "$RECORD" | wc -l | tr -d ' ')"
test "$rows" -eq 12 || { echo "FAIL 7: part 2 has $rows numbered rows, expected 12"; exit 1; }
# 8. Part 6 has 12 rows, one per pilot file.
rows="$(awk '/^## Pilot cost/{f=1;next} /^## /{f=0} f && /^\| `agents\/skills\/plans\//' "$RECORD" | wc -l | tr -d ' ')"
test "$rows" -eq 12 || { echo "FAIL 8: part 6 has $rows pilot rows, expected 12"; exit 1; }
# 9. Each pilot file is below its byte cap.
budget="$(scripts/py_guard.sh python3 scripts/skill_text_budget.py --check)"; rc=$?
test "$rc" -eq 0 || { echo "FAIL 9: byte budget check exit $rc"; exit 1; }
if printf '%s\n' "$budget" | grep -qF 'agents/skills/plans/'; then echo "FAIL 9: a pilot file is over its byte cap"; exit 1; fi
# 10. The review-skill checks, because one line is added under agents/skills/review-agents/.
scripts/py_guard.sh python3 scripts/check_review_agent_portability.py || { echo "FAIL 10: review-agent portability"; exit 1; }
scripts/py_guard.sh python3 scripts/test_review_agent_doors.py || { echo "FAIL 10: review-agent doors"; exit 1; }
# 11. The question file passes its lint.
scripts/py_guard.sh python3 scripts/cause_check.py lint-question "$QUESTION" || { echo "FAIL 11: question file lint"; exit 1; }
# 12. The prompt entry passes its checker.
scripts/py_guard.sh python3 scripts/check_investigate_entries.py --log "$ENTRY" || { echo "FAIL 12: prompt entry"; exit 1; }
# 13. No em dash in the Markdown files this plan creates or rewrites.
bash scripts/check-no-em-dash.sh paths "${PILOT[@]}" "$RECORD" "$QUESTION" "$ENTRY" docs/maintenance/glossary.md agents/skills/how-to-write-skills/SKILL.md agents/skills/review-agents/documentation.md || { echo "FAIL 13: em dash found"; exit 1; }
# 14. Public hygiene scan.
bash scripts/scan-public-hygiene.sh || { echo "FAIL 14: public hygiene"; exit 1; }
echo "ALL PLAN CHECKS PASS"
```

### Task 1: The sentence-length script

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/check_sentence_length.py` *(new)*
- `scripts/test_check_sentence_length.py` *(new)*

Primary class anchors:
- `prose_lines` in `scripts/check_sentence_length.py`
- `sentence_lengths` in `scripts/check_sentence_length.py`
- `main` in `scripts/check_sentence_length.py`

The script reads Markdown files and never writes a file. `prose_lines` yields the prose lines: no front matter, no code block, no heading, no table row, no block quote. `sentence_lengths` counts the words of each sentence. A word is a run of letters, digits, apostrophes, or hyphens. A code span is one word. A sentence ends at a period, a question mark, or an exclamation mark that is followed by whitespace and then an upper-case letter, a quote, a bracket, or a backtick. `main` prints one line per sentence over 20 words (`<path>:<line>: <N> words`), one summary line per file (`<path>: <S> sentences, <O> over 20 words, <F> over 25 words`), and the last line `OUTCOME: pass` or `OUTCOME: fail`.

- [x] `prose_lines` delivers prose selection: given a Markdown file with front matter, a code block, a heading, a table row, a block quote, and one prose line, expects only the prose line to reach the sentence count [class: REPOSITORY_TEST]
- [x] `sentence_lengths` delivers word counting: given a prose sentence of 26 words with two code spans inside, expects the count 26 [class: REPOSITORY_TEST]
- [x] `sentence_lengths` delivers sentence splitting: given one prose line with a sentence of 10 words and a sentence of 30 words, expects the lengths 10 and 30 [class: REPOSITORY_TEST]
- [x] `sentence_lengths` delivers the boundaries: given sentences of exactly 20, 21, 25, and 26 words, expects evidence lines for 21, 25, and 26 only, and a summary of 4 sentences, 3 over 20 words, and 1 over 25 words [class: REPOSITORY_TEST]
- [x] `main` delivers the report: given a file with one sentence of 30 words and one of 22 words, expects one evidence line per sentence with its line number and its word count, and the last line `OUTCOME: fail` with exit code 1 [class: REPOSITORY_TEST]
- [x] `main` delivers the clean pass: given a file with no sentence over 25 words, expects the last line `OUTCOME: pass` with exit code 0 [class: REPOSITORY_TEST]
- [x] Safety witness: given a path that does not exist, expects exit code 3, the last line `OUTCOME: tool_error`, and no file written [class: REPOSITORY_TEST]
- [x] Run → expect RED: the focused run of `scripts/test_check_sentence_length.py` fails at the first witness, because `scripts/check_sentence_length.py` does not exist, and no other file changes [class: REPOSITORY_TEST]
- [x] Write the minimal implementation under `scripts/OUTCOME_CONTRACT.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the focused run of `scripts/test_check_sentence_length.py` passes, and the script on the pilot files exits 1 today, because they have long sentences (this report is the baseline for Task 10) [class: REPOSITORY_TEST]
- [x] Commit: `feat: add a sentence-length report script` [class: IMPLEMENTATION_REQUIRED]

### Task 2: The plans chat shows a dictionary first

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/phase-1-requirements.md`
- `agents/skills/plans/plan-format.md`
- `agents/skills/review-agents/documentation.md`
- `agents/skills/how-to-write-skills/SKILL.md`
- `scripts/test_plain_english_rule_lines.py` *(new)*

The test file reads the skill text and requires the phrases below word for word. `agents/skills/how-to-write-skills/SKILL.md` is read by the test here, and it changes in Task 9.

- [x] The test delivers the buffer dictionary: given `agents/skills/plans/phase-1-requirements.md`, expects the phrases `## Dictionary` and `shows this dictionary first` [class: REPOSITORY_TEST]
- [x] The test delivers the dictionary first in the block: given the same file, expects the line that starts with `**Dictionary:**` to come before the line that starts with `**Goal:**` [class: REPOSITORY_TEST]
- [x] The test delivers the two pointer lines: given `agents/skills/plans/phase-1-requirements.md` and `agents/skills/plans/plan-format.md`, expects the phrase `Clear technical English` in each file [class: REPOSITORY_TEST]
- [x] The test delivers the terms seed: given `agents/skills/plans/plan-format.md`, expects the phrase `starts its `## Terms` from the dictionary of the requirements buffer` [class: REPOSITORY_TEST]
- [x] The test delivers the review line: given `agents/skills/review-agents/documentation.md`, expects the phrase `must be in the buffer's `## Dictionary`` [class: REPOSITORY_TEST]
- [x] The test delivers the home of the done-check: given `agents/skills/how-to-write-skills/SKILL.md`, expects the phrase `scripts/check_sentence_length.py` (this witness turns GREEN in Task 9) [class: REPOSITORY_TEST]
- [x] Run → expect RED: the focused run of `scripts/test_plain_english_rule_lines.py` fails on the six witnesses, because the phrases of the witnesses are absent today [class: REPOSITORY_TEST]
- [x] Add insertion A1 to `agents/skills/plans/phase-1-requirements.md` as a new paragraph directly after the paragraph that ends with `This becomes input for the `## Gist & Examples` section.` [class: IMPLEMENTATION_REQUIRED]

```markdown
Open the requirements buffer with a `## Dictionary` section. Define there each word that is not everyday English. Add one line each time a grilled point introduces a new word. The Step 1.4 block shows this dictionary first.
```

- [x] Add insertion A2 to the Step 1.4 block of the same file, directly after the line `## Validated Requirements` and its blank line, before the line that starts with `**Goal:**` [class: IMPLEMENTATION_REQUIRED]

```markdown
**Dictionary:** <one line for each word in this block that is not everyday English>
```

- [x] Add insertion A3 to the same file as a new paragraph directly before the heading `### Step 1.1: Discover the real goal` [class: IMPLEMENTATION_REQUIRED]

```markdown
Write the requirements buffer and the Step 1.4 block under the hard rule "Clear technical English" (`docs/AGENTS.md`).
```

- [x] Add insertion B1 to `agents/skills/plans/plan-format.md` as two new bullets directly after the bullet that starts with `- Every plan carries the readability contract` [class: IMPLEMENTATION_REQUIRED]

```markdown
- Every plan starts its `## Terms` from the dictionary of the requirements buffer (`{tmp_dir}/plan-requirements-<slug>.md`). A term added later goes into both.
- Plan prose follows the hard rule "Clear technical English" (`docs/AGENTS.md`).
```

- [x] Add insertion C1 to `agents/skills/review-agents/documentation.md` as one new bullet directly after the bullet that starts with `- **Dictionary coverage over the rule range:**` [class: IMPLEMENTATION_REQUIRED]

```markdown
- **Buffer dictionary first:** at the first review round of an authored plan, read the requirements buffer beside the plan (`{tmp_dir}/plan-requirements-<slug>.md`). Each term in `## Terms` must be in the buffer's `## Dictionary`. A missing term is a blocking finding. A later round does not repeat this check.
```

- [x] Run → expect GREEN except one witness: the focused run of `scripts/test_plain_english_rule_lines.py` passes five witnesses and fails only the home of the done-check, which Task 9 turns GREEN [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `scripts/py_guard.sh python3 scripts/check_review_agent_portability.py` and `scripts/py_guard.sh python3 scripts/test_review_agent_doors.py` pass after insertion C1 [class: REPOSITORY_TEST]
- [x] Commit: `docs: show the dictionary first in the plans chat` [class: IMPLEMENTATION_REQUIRED]

### Task 3: The findings record, parts 1 to 5

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/maintenance/clear-technical-english-analysis-2026-11-28.md` *(new)*

The record has six parts as six `## ` headings. Their names are the six names that gate 6 of the Validation Commands requires. This task writes parts 1 to 5. Task 10 writes part 6. Write the record in short sentences, with a dictionary at the top for each word that is not everyday English.

- [x] Part 1 states why the hard rule is not followed, with file and commit evidence: the rewrite of 2026-11-17 (`f64484e5a`, `f31b1c447`, `2cbd0eb9d`, `8b60f8ea2`, `5e4c2157b`, `e8fe488c4`; 33 lines in 10 of 170 skill files), the two checks that the rule loads (the completed plans of 2026-11-17 and 2026-11-19), and the two incidents of 2026-11-25 and 2026-11-28 [class: IMPLEMENTATION_REQUIRED]
- [x] Part 2 has one numbered row for each of the 12 places, and the row states the decision of Standing constraint 13, the rule that exists today, and whether a fix row is needed [class: IMPLEMENTATION_REQUIRED]
- [x] Part 2 uses these 12 places: chat replies; the requirements buffer and the Step 1.4 block; plan files; backlog rows; question files; prompt entries; review records; new entries in the lessons file; the reports of the `maintenance` skill; the skill text of the first-party skills; the instruction files and the hook read-me files; the maintenance docs and the shared guidelines [class: IMPLEMENTATION_REQUIRED]
- [x] Part 3 lists each house word of the pilot files with its number of uses, its meaning today, and its replacement or its status as a kept word [class: IMPLEMENTATION_REQUIRED]
- [x] Part 4 has one row per skill folder and per area of the later batches, with the file count, the sentence count from the script, the sentences over 20 words, the count of pinned-phrase tests from a one-off probe, the scripts that read the text, and the batch number; no new script is written for the probe [class: IMPLEMENTATION_REQUIRED]
- [x] Part 5 is the freeze list, one table with three columns: the pilot file path in backticks, the literal as it is in the file, and its reader. One row per literal. A literal runs on one line. A pipe character inside a literal is written as `\|`. The reader column names the test, the script, or the file that needs the literal word for word, or gives the reason in a few words when no file reads it. Its first rows have this shape [class: IMPLEMENTATION_REQUIRED]

```markdown
| File | Literal | Reader |
|---|---|---|
| `agents/skills/plans/phase-0-placement.md` | `## Phase 0: Authoring Placement Setup (Run at Every Authoring Session Start)` | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/plan-lifecycle.md` | `**Landing closeout:**` | kept word; two files cite it in prose |
| `agents/skills/plans/phase-1-requirements.md` | `Decision points requiring a grill: none remain.` | output contract |
```

- [x] Part 5 lists, for each pilot file, each frozen literal: each literal that a test, a script, a hook, or another file needs word for word; each module heading that the router names; the four literals of gate 5a; the four names of Standing constraint 2 that hold a house word; the phrases that `scripts/test_execute_plan_referral_contract.py` reads; and the phrases of the four witnesses of the test of Task 2 that read pilot files (Standing constraint 2). A phrase in a file that is not a pilot file has no row [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the four frozen literals of gate 5a are rows of part 5 [class: REPOSITORY_TEST]
- [x] Commit: `docs: record why the hard rule is not followed` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Pilot A, the router and six small modules

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/SKILL.md`
- `agents/skills/plans/phase-0-placement.md`
- `agents/skills/plans/plan-lifecycle.md`
- `agents/skills/plans/handoff-and-done.md`
- `agents/skills/plans/universal-patterns.md`
- `agents/skills/plans/task-design.md`
- `agents/skills/plans/integration-points.md`
- `scripts/test_execute_plan_referral_contract.py`

- [x] Run → expect GREEN (characterization, before the rewrite): the tests that part 5 of the findings record lists for the files of this task pass on the old text [class: REPOSITORY_TEST]
- [x] Rewrite each file of this task under the Standing constraints: given the old text, expects each rule in the new text with the same force, conditions, limits, numbers, and literals [class: IMPLEMENTATION_REQUIRED]
- [x] Change each pinned-phrase test of these files in the same change: given a test that requires an old phrase, expects the test to require the new phrase with the same meaning; `scripts/test_execute_plan_referral_contract.py` requires phrases of `agents/skills/plans/phase-0-placement.md` and of `agents/skills/plans/integration-points.md` today [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect PASS: the sentence report of the files of this task ends with `OUTCOME: pass` [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the changed tests pass, and `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` lists no file of this task [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `bash scripts/check-no-em-dash.sh` on the files of this task reports nothing [class: REPOSITORY_TEST]
- [x] Commit: `docs: rewrite the plans router and six small modules in plain technical English` [class: IMPLEMENTATION_REQUIRED]

### Task 5: Pilot B, the requirements module

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/phase-1-requirements.md`

- [x] Run → expect GREEN (characterization, before the rewrite): the tests that part 5 of the findings record lists for this file pass on the old text [class: REPOSITORY_TEST]
- [x] Rewrite the file under the Standing constraints: given the old text, expects each rule in the new text with the same force, conditions, limits, numbers, and literals; the three literal lines of the Step 1.4 block and insertion A2 stay [class: IMPLEMENTATION_REQUIRED]
- [x] Change each pinned-phrase test of this file in the same change, when part 5 lists one [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect PASS: the sentence report of this file ends with `OUTCOME: pass` [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` does not list this file, and `bash scripts/check-no-em-dash.sh` on this file reports nothing [class: REPOSITORY_TEST]
- [x] Commit: `docs: rewrite the plans requirements module in plain technical English` [class: IMPLEMENTATION_REQUIRED]

### Task 6: Pilot C, the format module

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/plan-format.md`

- [x] Run → expect GREEN (characterization, before the rewrite): the focused run of `scripts/test_plain_english_rule_lines.py` passes its witnesses for this file on the old text [class: REPOSITORY_TEST]
- [x] Rewrite the file under the Standing constraints: given the old text, expects each rule in the new text with the same force, conditions, limits, numbers, and literals; the plan template keeps its section names and its literal lines [class: IMPLEMENTATION_REQUIRED]
- [x] Change each pinned-phrase test of this file in the same change, when part 5 lists one [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect PASS: the sentence report of this file ends with `OUTCOME: pass` [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` does not list this file, and `bash scripts/check-no-em-dash.sh` on this file reports nothing [class: REPOSITORY_TEST]
- [x] Commit: `docs: rewrite the plans format module in plain technical English` [class: IMPLEMENTATION_REQUIRED]

### Task 7: Pilot D, the validation rules

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/validation-authoring-rules.md`

- [x] Run → expect GREEN (characterization, before the rewrite): the tests that part 5 of the findings record lists for this file pass on the old text [class: REPOSITORY_TEST]
- [x] Rewrite the file rule by rule under the Standing constraints: given each of the 47 rules, expects the same rule in the new text with the same force, conditions, limits, numbers, and cited paths [class: IMPLEMENTATION_REQUIRED]
- [x] Move an incident story from a rule to part 6 of the findings record only when Standing constraint 6 requires it, and record each move with its rule number [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect PASS: the sentence report of this file ends with `OUTCOME: pass` [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` does not list this file, and `bash scripts/check-no-em-dash.sh` on this file reports nothing [class: REPOSITORY_TEST]
- [x] Commit: `docs: rewrite the plans validation rules in plain technical English` [class: IMPLEMENTATION_REQUIRED]

### Task 8: Pilot E, the review gate and the budget gate

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/plan-quality-gate.md`
- `agents/skills/plans/budget-gate.md`

- [x] Run → expect GREEN (characterization, before the rewrite): the tests that part 5 of the findings record lists for the files of this task pass on the old text [class: REPOSITORY_TEST]
- [x] Rewrite each file under the Standing constraints: given the old text, expects each rule in the new text with the same force, conditions, limits, numbers, and literals [class: IMPLEMENTATION_REQUIRED]
- [x] Change each pinned-phrase test of these files in the same change, when part 5 lists one [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect PASS: the sentence report of the files of this task ends with `OUTCOME: pass` [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` lists no file of this task, and `bash scripts/check-no-em-dash.sh` on the files of this task reports nothing [class: REPOSITORY_TEST]
- [x] Commit: `docs: rewrite the plans review gate and budget modules in plain technical English` [class: IMPLEMENTATION_REQUIRED]

### Task 9: The kept words and the home of the done-check

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/maintenance/glossary.md`
- `agents/skills/how-to-write-skills/SKILL.md`
- `scripts/test_plain_english_rule_lines.py`

- [x] Add each kept word of Tasks 4 to 8 to `docs/maintenance/glossary.md` in the glossary format of `agents/skills/domain-modeling/glossary-format.md`: one or two sentences, and an `_Avoid_` line with the words that are not used [class: IMPLEMENTATION_REQUIRED]
- [x] Replace in `agents/skills/how-to-write-skills/SKILL.md` the one bullet that starts with `- Follow the shared ASD-STE100 Issue 9 policy in` with insertion D1, whole for whole; no text follows that bullet on its line [class: IMPLEMENTATION_REQUIRED]

```markdown
- Follow the shared ASD-STE100 Issue 9 policy in [docs/AGENTS.md](../../../docs/AGENTS.md); keep the full policy there. Check each file before you finish: run `python3 scripts/check_sentence_length.py <file>` and make its report pass. Then check the words. A word that is not everyday English must have a home. The home is a name (a file, a command, a tool), an entry in `docs/maintenance/glossary.md`, or a term section of the same file.
```

- [x] Run → expect GREEN: the focused run of `scripts/test_plain_english_rule_lines.py` passes all six witnesses [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `scripts/py_guard.sh python3 scripts/check_skill_description_length.py` passes, and `bash scripts/check-no-em-dash.sh` on the two changed Markdown files reports nothing [class: REPOSITORY_TEST]
- [x] Commit: `docs: define the words that stay and the home of the done-check` [class: IMPLEMENTATION_REQUIRED]

### Task 10: The pilot cost and the prompt entry

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/maintenance/clear-technical-english-analysis-2026-11-28.md`
- `docs/history/prompts/plan/2026-11-28-plain-english-rewrite-batches.md` *(new)*

- [x] Write part 6 of the findings record with one row per pilot file, and the first cell of the row is the file path in backticks; the row states the sentences before and after, the sentences over 20 words before and after, the bytes before and after, and the tests changed [class: IMPLEMENTATION_REQUIRED]
- [x] When a pilot task stopped at Standing constraint 6, part 6 also holds the question to the operator and its answer; when no task stopped, part 6 says so in one line [class: IMPLEMENTATION_REQUIRED]
- [x] Add to part 6 the number of review rounds and the wall time of each task [class: IMPLEMENTATION_REQUIRED]
- [x] Write the prompt entry in the shape of the entries in `docs/history/prompts/plan/`: its prompt asks for five plans, one for each batch 2 to 6 of Standing constraint 12, each plan under the done-check, plain words first, the byte caps, and Standing constraint 8; it names the lessons file as the plan that comes after batch 6; its rejected alternatives carry the three rejected candidates of the Outcome section, each with its evidence [class: IMPLEMENTATION_REQUIRED]
- [x] When part 2 of the findings record names a place without any rule today, file one backlog row for that place in the shape that `agents/skills/receiving-review/SKILL.md` defines for backlog capture; when part 2 names no such place, write in part 2 that no fix row is needed [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: `scripts/py_guard.sh python3 scripts/check_investigate_entries.py --log docs/history/prompts/plan/2026-11-28-plain-english-rewrite-batches.md` passes [class: REPOSITORY_TEST]
- [x] Commit: `docs: record the pilot cost and ask for the batch plans` [class: IMPLEMENTATION_REQUIRED]

### Task 11: Validation

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/test_check_sentence_length.py`
- `scripts/test_plain_english_rule_lines.py`

- [x] Run the Validation Commands block: expects the last line `ALL PLAN CHECKS PASS` and exit code 0 [class: REPOSITORY_TEST]
- [x] Run the skill-change review on the exact diff of all changed skill files: expects a review record with no blocking finding [class: REPOSITORY_TEST]
- [x] Run `bash scripts/check-no-em-dash.sh touched` and `bash scripts/scan-public-hygiene.sh`: expects exit code 0 from each [class: REPOSITORY_TEST]
- [x] Commit the fixes of the review, when there are any: `test: close the review of the plain technical English pilot` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

The plan's `Resolution:` is `operator`. The operator's answer stands verbatim in the operator decision file: "Two checks (Recommended). Approve all lines (Recommended)." The decision file is `docs/history/questions/answered/2026-11-28-plain-english-checks-net-growth.md`. The question file approves machinery (the report-only sentence script and the two rule lines), so the remove arm never applies to it. Its `for:` list empties with this archive and the deletion of the two origin rows in the same commit. The keep arm moves it to `docs/history/questions/answered/` in that commit. The deciding commit is this archive landing; its digest lives in the commit message, never in this section.
