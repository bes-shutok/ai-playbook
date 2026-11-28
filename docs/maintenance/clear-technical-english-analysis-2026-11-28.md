# Findings record: clear technical English, 2026-11-28

This record serves the plan `docs/history/plans/2026-11-28-clear-technical-english-reach.md`. It holds parts 1 to 5. Task 10 of that plan adds part 6, `## Pilot cost`. Tasks 4 to 8 read parts 1 to 5 before they rewrite the pilot files.

## Dictionary

- **ASD-STE100:** the writing standard that the hard rule names, Issue 9. This record cites it by name and copies no text from it.
- **hard rule:** the rule "Clear technical English" in `docs/AGENTS.md`. It is always in force.
- **house word:** a word that this repository gave a special meaning.
- **kept word:** a house word that stays. It names a file, a script, a field, a check, or a label that another file cites.
- **freeze list:** part 5 below. The text of the pilot files that must stay word for word, each with its reader.
- **reader:** the test, the script, or the file that needs a literal word for word.
- **pinned-phrase test:** a test that requires a phrase word for word in a skill file.
- **output contract:** the text that a skill tells its user to write, word for word.
- **router:** the part of `agents/skills/plans/SKILL.md` that sends each step to its module.
- **one-off probe:** a search that serves one measurement and is not kept.
- **baseline:** the measurement before a change.
- **batch:** one group of files that a later plan rewrites and merges together.
- **requirements buffer:** the file `{tmp_dir}/plan-requirements-<slug>.md`.
- **Step 1.4 block:** the confirmation block of the `plans` skill that shows the validated requirements.
- **lens:** one catalog of patterns that a reviewer reads.
- **backlog row:** a file under `docs/history/backlog/` that records one finding for a later plan.
- **prompt entry:** a file in `docs/history/prompts/plan/` that describes one job.
- **pointer:** a line that names the home of a rule.
- **load:** the runtime reads an instruction file or a skill into the context of a session.
- **probe:** one prompt given to a session, and the answer it returns.
- **disposition:** the recorded outcome of a check or of an incident.
- **corpus:** the whole set of skill files of this repository.
- **residue sweep:** an automated cleanup that deletes served records.
- **witness:** one test case that shows one stated behavior. For new machinery it is also the proof of approval.

## Why the rule is not followed

The hard rule sits in `docs/AGENTS.md` (Hard rules, first bullet). It names instructions, skills, plans, reviews, summaries, and user responses. Every session loads it: the user-level instruction files import `docs/AGENTS.md`. Load is not application. Five gaps break the path from the loaded rule to the written text.

1. One spot pass, not a rewrite. On 2026-11-17 six commits applied the rule to the skill corpus: `f64484e5a`, `f31b1c447`, `2cbd0eb9d`, `8b60f8ea2`, `5e4c2157b`, `e8fe488c4`. The six commits changed 33 lines in 10 skill files. The tree held 170 skill Markdown files at that commit. The pass reached 10 of 170 files. It edited lines; it did not shorten sentences. This run re-derived the counts with `git show --numstat` and `git ls-tree`. The review record `.ai-playbook/reviews/2026-11-28-plan-review-clear-technical-english-reach-r2.md` derived the same counts before execution.
2. The two checks that followed verified the load, not the writing. The completed plans `docs/history/plans/completed/2026-11-17-asd-ste100-claude-runtime.md` and `docs/history/plans/completed/2026-11-19-asd-ste100-zcode-runtime.md` each ran prompt probes in fresh sessions. Each recorded the disposition "no gap". Presence of the rule was the pass bar. Neither check measured the corpus against the rule.
3. One pointer carried the rule into skill text. Before this run, only `agents/skills/how-to-write-skills/SKILL.md` line 80 named it. The modules of the `plans` skill that author operator-facing prose carried none. Task 2 of this plan added the first pointers there.
4. No mechanical check reads words. `scripts/check-no-em-dash.sh` checks one character. `scripts/scan-public-hygiene.sh` checks secrets and paths. `scripts/skill_text_budget.py` checks bytes. No script measured sentence length before Task 1 of this plan landed one.
5. No review lens names the rule. Before this run, `agents/skills/review-plan/SKILL.md` and `agents/skills/review-agents/SKILL.md` carried zero ASD-STE100 mentions. Task 2 added one review line to the documentation lens.

Two incidents show the result:

- 2026-11-25. The question file `docs/history/questions/2026-11-24-investigate-emission-alignment.md` needed a plain-language rephrase before the operator answered it. Its receipt reads "Answered interactively 2026-11-25 on the plain-language rephrasing of this question". The residue sweep deleted the file in commit `38ae03016` on 2026-11-28. The phase 1 origin row keeps the witness chain.
- 2026-11-28. A plans session showed the Step 1.4 block and the requirements buffer. The text used coined shorthand, such as "census adjudication legs", with no dictionary. The operator demanded a dictionary and named ASD-STE100. Two origin rows record it: `docs/history/backlog/2026-11-28-explain-simply-reach-census-operator-facing-jargon.md` and `docs/history/backlog/2026-11-28-phase-1-pre-plan-artifacts-skip-terms-dictionary.md`.

The 2026-11-28 violation happened with the hard rule loaded in the session. The cause is the missing path from the loaded rule to the draft. That path lacks an authoring trigger, a measurement, a word review, and a lens. This plan builds that path for the pilot files and sets the order of the later batches.

## Places where agents write text, with one decision each

A place "has a rule today" when a loaded instruction names the place and binds its words. A place standard or a checker step also counts. The standing hard rule alone does not count, or no place would ever lack one. "Fix row" means one backlog row, per the plan's Task 10.

| # | Place | Decision | Rule today | Fix row needed |
|---|---|---|---|---|
| 1 | Chat replies | Plain words first. A dictionary before any special word. No script: chat is not a stored file. | The hard rule names user responses. Task 2 added the rule for the plans chat buffer and block. No step or check binds a chat reply outside the plans chat. | Yes |
| 2 | The requirements buffer and the Step 1.4 block | Plain words first. A dictionary before any special word. The script is a report for the buffer file. | Task 2 landed the rule: the buffer opens with a `## Dictionary` section, and the block shows that dictionary first. | No |
| 3 | Plan files | Plain words first. The plan seeds `## Terms` from the buffer dictionary. The script is a report. | The `## Terms` readability contract in `agents/skills/plans/plan-format.md`, plus the Task 2 pointer lines. | No |
| 4 | Backlog rows | Plain words first. The script is a report. | The capture shape lives in `agents/skills/receiving-review/SKILL.md`. No rule binds words, and the hard rule does not name records. | Yes |
| 5 | Question files | Plain words first. A dictionary before any special word. The script is a report. | `agents/skills/root-cause/question-standard.md`: a plain-English rule and the `## Words used` section. | No |
| 6 | Prompt entries | Plain words first. A dictionary before any special word. The script is a report. | `scripts/check_investigate_entries.py` checks fields, not words. No word rule exists. | Yes |
| 7 | Review records | Plain words first. The script is a report. | The hard rule names reviews. `agents/skills/review-plan/SKILL.md` requires one plain Markdown file. No word rule or check exists. | Yes |
| 8 | New entries in the lessons file | Plain words first. The script is a report. | No rule binds words today. The operator gave the lessons file its own plan, after batch 6; that scheduled plan is the fix, so this place takes no new row. | No (see the rule cell) |
| 9 | The reports of the `maintenance` skill | Plain words first. A dictionary before any special word: the reports are chat messages. | The skill dictates report content: title, gist, budget. No rule binds words. | Yes |
| 10 | The skill text of the first-party skills | Plain words first. The script is a report. | One pointer line at `agents/skills/how-to-write-skills/SKILL.md` line 80. Task 9 turns it into the done-check. Batches 2 and 6 rewrite the text. | No |
| 11 | The instruction files and the hook read-me files | Plain words first. The script is a report. | These files carry the hard rule itself. No authoring step names them. Batch 3 rewrites them. | No |
| 12 | The maintenance docs and the shared guidelines | Plain words first. The script is a report. | The glossary defines project terms. No authoring step binds words. Batches 4 and 5 rewrite them. | No |

Part 2 marks five places whose fix is one new backlog row each. They are: chat replies outside the plans chat, backlog rows, prompt entries, review records, and the maintenance reports. Task 10 files one backlog row for each of the five. Row 8 (the lessons file) also lacks a word rule today. Its fix is the scheduled lessons-file plan, so it takes no new row.

## House words

The counts are case-insensitive whole-word counts over the 12 pilot files, measured on 2026-11-28. The decision follows the plan's plain-words-first rule (Standing constraint 4).

| Word | Uses | Meaning today | Decision |
|---|---|---|---|
| closeout | 15 | The fixed last steps of a run or of a plan archive. | Plain words in prose, such as "the last steps". The two labels stay as kept words (part 5). |
| duty | 16 | A step that an agent must do. | Plain words in prose, such as "step" or "must". The census counted singular duty only. The one plural survivor at `agents/skills/plans/plan-format.md` is fixed in this batch. Two more plural uses live inside the file name duties-core, a sanctioned home. The two field names stay as kept words (part 5). |
| lane | 12 | One scheduled maintenance work stream. | Plain words, such as "work stream" or "the run". No frozen form in the pilot files. |
| arm | 36 | One named choice inside a rule, such as the maintenance-selected arm. Family: arm 26, arms 6, armed 2, arming 2. | Replace generic uses with "option" or "path". The kept set has four names. The maintenance-selected arm stays (`agents/skills/maintenance/SKILL.md` and `agents/skills/grill-with-docs/SKILL.md` cite it; a batch 6 plan re-checks the citers before it edits). The 5h-wall arm, the mid-run wall arm, and the guard-flag verbs arm and armed stay. Each kept name has a glossary entry. Three uses sit inside frozen labels (part 5). The other kept names have no reader that needs them word for word. Part 5 admits only those literals, so the entry alone sanctions these names. The Words criterion's freeze conjunct covers reader-pinned literals. The Answer-recording disposition label stays as a kept name. Its bytes are pinned by the disposal plan record, so it holds a freeze row (part 5). |
| grill | 51 | A question round with the operator that removes doubt. Family: grill 37, grilled 8, grilling 6. | Plain words in prose, such as "question round". The skill names and the two Step 1.4 literals stay (part 5). |
| leg | 5 | One part of a route or of a probe, such as a quota leg. | Plain words, such as "part" or "step". The Quota leg stays as a kept name. Its glossary entry places it in the maintenance continue-loop condition. It has no reader that needs it word for word, so the entry alone sanctions it (part 5). |
| prune | 1 | Delete files that a run no longer needs. | The plain word "delete". No frozen form. Gone from the pilot files in Tasks 4 to 8. |
| carrier | 4 | An armed scheduled automation that carries a payload. | Plain words, such as "scheduled automation". No frozen form in the pilot files. |
| parked | 2 | Held for later by a record. | Plain words, such as "held for later". No frozen form. |

Some words were checked and not classed as house words. "Fence" in the pilot files means a Markdown code fence. "Digest" means a hash of the plan bytes. The referral test freezes the digest phrases. "Readiness" is an everyday word. Its verdict literal `ready=yes` is frozen by the referral test. Gate 4 of the plan bans only `closeout`, `duty`, and `prune` outside the frozen literals of part 5. Grill also survives as plan-prescribed bytes, all inside the named carriers. They are the A1 insertion's "grilled point", the Step 1.4 lines beside the frozen stems, and the meta-rule comment.

## Inventory for the later batches

Method. Sentence counts come from `scripts/check_sentence_length.py` over every Markdown file of the area. The run measured this tree on 2026-11-28. Per-area numbers sum the per-file report lines. Headings, tables, code blocks, code spans, block quotes, and front matter do not count. The pinned-phrase probe is a one-off `rg` over `scripts/` and `agents/hooks/` for each area's file paths. No new script was written. Every skill area also has the byte-cap reader: `scripts/skill_text_budget.py` with `scripts/skill_text_budget_caps.json`. The reader cells name readers beyond it. A probe match names a path. Each batch plan re-checks its named readers before it edits. The counter's prose_lines has CommonMark divergences: it reads 4-space indented code as prose, and a leading --- as front matter. A 3-backtick line can also close a 4-backtick fence early. No divergence is reachable in the pilot files today. The line-anchored counter fuses two wrap shapes across lines: a bold-follower line, and a colon-lead-in or unpunctuated command line. A third blind shape exists: a line-joining probe can merge two true sentences across a period inside closing bold markers. Each true sentence stays within the caps in the pilot files today.

| Area | Files | Sentences | Over 20 | Pinned-phrase tests | Reader scripts | Batch |
|---|---|---|---|---|---|---|
| `agents/skills/plans/` | 12 | 708 | 388 | 2 | `scripts/test_execute_plan_referral_contract.py`, `scripts/test_plain_english_rule_lines.py`; one hook names the folder in a comment | 1 |
| `agents/skills/agterm/` | 12 | 3649 | 35 | 0 | caps file only | 2 |
| `agents/skills/bootstrap-ai-playbook/` | 1 | 114 | 26 | 0 | caps file only | 2 |
| `agents/skills/confluence-page-sync/` | 1 | 112 | 36 | 0 | caps file only | 2 |
| `agents/skills/cursor-agent-diagnose/` | 1 | 60 | 1 | 0 | caps file only | 2 |
| `agents/skills/doc-hierarchy/` | 5 | 186 | 28 | 0 | caps file only | 2 |
| `agents/skills/doc-hierarchy-migrate/` | 1 | 103 | 14 | 0 | caps file only | 2 |
| `agents/skills/doc-hierarchy-upkeep/` | 1 | 56 | 18 | 0 | caps file only | 2 |
| `agents/skills/docs-branch/` | 1 | 83 | 22 | 0 | caps file only | 2 |
| `agents/skills/doing-code-review/` | 5 | 933 | 217 | 0 | caps file only | 2 |
| `agents/skills/execute-plan-stack/` | 1 | 80 | 32 | 0 | caps file only | 2 |
| `agents/skills/generalize/` | 1 | 232 | 4 | 0 | caps file only | 2 |
| `agents/skills/github-pr-workflow/` | 1 | 258 | 59 | 0 | caps file only | 2 |
| `agents/skills/graphify/` | 9 | 370 | 62 | 0 | caps file only | 2 |
| `agents/skills/how-to-write-skills/` | 7 | 1046 | 123 | 1 | `scripts/test_plain_english_rule_lines.py` (witness 6); `scripts/scan-public-hygiene.sh` | 2 |
| `agents/skills/investigate/` | 1 | 77 | 45 | 1 | `scripts/test_check_investigate_entries.py` | 2 |
| `agents/skills/jira-workflow/` | 1 | 232 | 31 | 0 | caps file only | 2 |
| `agents/skills/lessons-migrate/` | 1 | 269 | 0 | 0 | caps file only | 2 |
| `agents/skills/pdf/` | 1 | 77 | 14 | 0 | `scripts/scan-public-hygiene.sh` | 2 |
| `agents/skills/plan-stack/` | 1 | 35 | 9 | 0 | caps file only | 2 |
| `agents/skills/premortem/` | 1 | 84 | 0 | 0 | caps file only | 2 |
| `agents/skills/receiving-review/` | 1 | 423 | 154 | 0 | caps file only | 2 |
| `agents/skills/release/` | 1 | 291 | 2 | 0 | `scripts/release-authoring.sh`, `scripts/release-rewrite.sh` | 2 |
| `agents/skills/review-confluence-doc/` | 1 | 226 | 30 | 0 | caps file only | 2 |
| `agents/skills/review-loop/` | 1 | 81 | 8 | 0 | caps file only | 2 |
| `agents/skills/review-plan/` | 1 | 129 | 14 | 1 | `scripts/test_harness_policy_contract.py` | 2 |
| `agents/skills/review-reconciliation/` | 1 | 86 | 16 | 0 | caps file only | 2 |
| `agents/skills/review-staging/` | 1 | 54 | 3 | 1 | `scripts/test_harness_policy_contract.py` | 2 |
| `agents/skills/rfc-design/` | 4 | 877 | 126 | 0 | caps file only | 2 |
| `agents/skills/root-cause/` | 2 | 247 | 3 | 0 | `scripts/cause_check.py`, `scripts/plan_readiness.py` | 2 |
| `agents/skills/rootly-retrospective/` | 1 | 86 | 15 | 0 | caps file only | 2 |
| `agents/skills/self-heal/` | 1 | 88 | 42 | 1 | `scripts/test_authoring_continuation_ownership.py` | 2 |
| `agents/skills/session-rem/` | 1 | 77 | 35 | 0 | caps file only | 2 |
| `agents/skills/slack-message/` | 1 | 164 | 58 | 1 | `scripts/test_harness_policy_contract.py` | 2 |
| `agents/skills/systematic-debugging/` | 1 | 167 | 4 | 1 | `scripts/test_debugging_lesson_recall.py` | 2 |
| `agents/skills/tdd-design/` | 1 | 703 | 11 | 0 | caps file only | 2 |
| `agents/skills/tdd-guide/` | 3 | 104 | 1 | 0 | caps file only | 2 |
| `agents/skills/transcription-cross-check/` | 1 | 33 | 19 | 0 | caps file only | 2 |
| `agents/skills/unit-test-runner/` | 2 | 62 | 9 | 0 | caps file only | 2 |
| `agents/skills/update-stacked-branches/` | 1 | 96 | 19 | 0 | `scripts/stack_review_round.sh` | 2 |
| `agents/skills/using-skills/` | 1 | 38 | 17 | 0 | caps file only | 2 |
| Instruction files (`docs/AGENTS.md`, `AGENTS.md`, `README.md`) and hook read-me files (`agents/hooks/*/README.md`) | 11 | 1748 | 106 | 8 | `scripts/test_harness_policy_contract.py` pins phrases in `docs/AGENTS.md` (5 gate phrases, the draft-only rule, and 3 bullet markers); 7 of the 8 hooks are named by test files (`budget-guard` 2, `codex-budget-reset-guard` 1, `codex-model-guard` 2, `plan-readiness` 1, `plan-review-gate` 1, `pr-skill-reminder` 1, `skill-gate` 1); `scripts/scan-public-hygiene.sh` scans `docs/AGENTS.md` | 3 |
| `docs/maintenance/` without the lessons file | 18 | 1217 | 545 | 3 | Tests: `test_done_router_dispatch.py` and `test_learn_router_dispatch.py` scan `docs/maintenance` for router headings; `test_quota_wall_doctrine.py`, `test_check_adhoc_panel_receipts.py`, `test_maintenance_d17_continuation_scenarios.py` name paths here. Scripts: `lessons_recall.py`, `lessons_migrate.py`, `skill_text_budget.py`, `skill_gate.py`, `check_backlog_inbox_location.py`, `confluence-mirror-hygiene.sh`, `check_adhoc_panel_receipts.py`, `skill_text_duplication.py`; the `skill-gate` hook read-me names paths here | 4 |
| `projects/.ai-playbook/` (the shared guidelines) | 9 | 11239 | 4706 | 2 | `scripts/test_runtime_capabilities.py`, `scripts/test_framework_callback_readability_session.sh`; scripts `lessons_migrate.py`, `facts_paths.py`, `runtime_capabilities.py`, `check_adhoc_panel_receipts.py` | 5 |
| `agents/skills/maintenance/` | 24 | 1515 | 1131 | 5 | Tests: `test_rearm_on_touch.py`, `test_execute_plan_referral_contract.py`, `test_quota_wall_doctrine.py`, `test_scheduler_state_verify.py`, `test_maintenance_d17_continuation_scenarios.py`. Scripts: `scheduler_state_verify.py`, `rearm_on_touch.py` | 6 |
| `agents/skills/execute-plan/` | 13 | 1233 | 407 | 5 | Tests: `test_quota_wall_doctrine.py`, `test_execute_plan_worktree_bootstrap.py`, `test_execute_plan_referral_contract.py`, `test_runtime_capabilities.py`, `test_harness_policy_contract.py`; 3 hook read-me files name paths here | 6 |
| `agents/skills/review-agents/` | 13 | 1534 | 260 | 2 | `scripts/test_harness_policy_contract.py`, `scripts/test_plain_english_rule_lines.py`; `scripts/check_review_agent_portability.py` | 6 |
| `agents/skills/learn/` | 5 | 650 | 229 | 2 | `scripts/test_learn_router_dispatch.py`, `scripts/test_lessons_recovery_contract.py` | 6 |
| `agents/skills/done/` | 1 | 114 | 25 | 3 | `scripts/test_done_router_dispatch.py`, `scripts/test_harness_policy_contract.py`, `scripts/test_lessons_recovery_contract.py`; `scripts/scan-public-hygiene.sh` | 6 |

Notes. The pilot row cites the Task 1 baseline. Task 1 measured it before Task 2 added its lines. It is the Task 10 baseline. The batch 4 row excludes this record itself. A fresh count over all 19 files of `docs/maintenance/` adds 1 file and 184 sentences. The shared-guidelines area holds its own lessons copy: `projects/.ai-playbook/development_lessons.md`. That file is tracked separately. It holds 7816 sentences, with 4315 over 20 words. It dominates that row's count. The Terms' lessons file is `docs/maintenance/development_lessons.md`. It stays out of the batch 4 row. It gets its own plan after batch 6. Out of inventory: the six outside-source skills are not rewritten. They are `agents-best-practices`, `domain-modeling`, `grill-with-docs`, `grilling`, `handoff`, and `i-have-adhd`. The prompt entry of Task 10 records that rejection with its evidence. The outside-source census measured nine files on 2026-11-28. The files: six SKILL.md files, the agents-best-practices README, and two domain-modeling modules. They held 520 sentences, with 64 over 20 words and 36 over 25 words. The prompt entry cites these numbers. The tree holds 52 skill folders on 2026-11-28. The count is 1 pilot, 40 batch 2, 5 batch 6, and 6 outside-source skills.

## Pilot freeze list

One row per literal. The literal runs on one line and carries the case of its file. A pipe inside a literal would be written as `\|`; no literal in this list holds a pipe today. A literal with an inner backtick stands without the outer code marks.

| File | Literal | Reader |
|---|---|---|
| `agents/skills/plans/phase-0-placement.md` | `## Phase 0: Authoring Placement Setup (Run at Every Authoring Session Start)` | `scripts/test_execute_plan_referral_contract.py`; the router cites the heading |
| `agents/skills/plans/plan-lifecycle.md` | `**Landing closeout:**` | kept word; `agents/skills/execute-plan/archive-and-cleanup.md` cites it in prose |
| `agents/skills/plans/phase-1-requirements.md` | `Decision points requiring a grill: none remain.` | output contract |
| `agents/skills/plans/phase-1-requirements.md` | `Decision points requiring a grill` | subsection name; `agents/skills/plans/plan-format.md` trailer contract and `agents/skills/grill-with-docs/SKILL.md` cite it by name |
| `agents/skills/plans/plan-format.md` | `Decision points requiring a grill:` | Assumptions trailer contract |
| `agents/skills/plans/plan-lifecycle.md` | `**Question-file closeout (every archive arm above: completed, superseded, rejected):**` | kept word; `agents/skills/execute-plan/archive-and-cleanup.md` cites it by name |
| `agents/skills/plans/plan-lifecycle.md` | `**Answer-recording disposition (ask-side arm):**` | kept word; the disposal plan record `docs/history/plans/2026-11-28-question-file-disposal-regrowth-stop.md` pins the bytes in its grep check |
| `agents/skills/plans/phase-1-requirements.md` | `Scope extensions (grilled): none proposed.` | output contract |
| `agents/skills/plans/phase-1-requirements.md` | `Sources inspected: not a tracker-linked request.` | output contract |
| `agents/skills/plans/phase-1-requirements.md` | `indeterminate-recording duty` | field name; `agents/skills/execute-plan/implementation-loop.md` names the four declaration fields |
| `agents/skills/plans/phase-1-requirements.md` | `disclosure duty` | field name; same file as the row above |
| `agents/skills/plans/phase-1-requirements.md` | `maintenance-selected arm` | kept word; `agents/skills/maintenance/SKILL.md` and `agents/skills/grill-with-docs/SKILL.md` cite it in prose |
| `agents/skills/plans/SKILL.md` | `## Module dispatch (the router contract)` | router name; six files of five skills share it; no test reads this copy |
| `agents/skills/plans/phase-1-requirements.md` | `## Phase 1: Requirements Discovery & Validation (Run Once at Plan Creation Start)` | router dispatch list |
| `agents/skills/plans/plan-format.md` | `## Plan Format` | router dispatch list |
| `agents/skills/plans/plan-format.md` | `## Documentation Impact Assessment` | router dispatch list |
| `agents/skills/plans/plan-format.md` | `## Review Scope` | router dispatch list |
| `agents/skills/plans/plan-format.md` | `## Validation Commands (authoring rules)` | router dispatch list |
| `agents/skills/plans/budget-gate.md` | `## Budget gate (plan-authoring pause and resume)` | router dispatch list |
| `agents/skills/plans/plan-quality-gate.md` | `## Plan Quality Gate` | router dispatch list |
| `agents/skills/plans/task-design.md` | `## Investigation Quality Requirements` | router dispatch list |
| `agents/skills/plans/task-design.md` | `## TDD Task Ordering` | router dispatch list |
| `agents/skills/plans/task-design.md` | `## DDD Extraction` | router dispatch list |
| `agents/skills/plans/plan-lifecycle.md` | `## Plan Lifecycle` | router dispatch list |
| `agents/skills/plans/universal-patterns.md` | `## Universal Patterns` | router dispatch list |
| `agents/skills/plans/handoff-and-done.md` | `## Execution Handoff` | router dispatch list |
| `agents/skills/plans/handoff-and-done.md` | ## Final Step: Run `done` | router dispatch list |
| `agents/skills/plans/integration-points.md` | `## Integration Points` | router dispatch list |
| `agents/skills/plans/integration-points.md` | ### With `execute-plan` skill | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-0-placement.md` | Any identity mismatch or digest drift | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-0-placement.md` | unchanged plan bytes follow execute-plan's existing recovery behavior | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-0-placement.md` | fresh plan review records `ready=yes` | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-0-placement.md` | new digest is recorded in the same run's manifest | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-0-placement.md` | digest immediately before editing | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-0-placement.md` | leaves the referral pending | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-0-placement.md` | pre-implementation readiness | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-0-placement.md` | Do not create a second worktree or branch | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/integration-points.md` | active-plan referral contract | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/integration-points.md` | Phase 0 | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/integration-points.md` | completion-claims evidence | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/integration-points.md` | maintenance-template claim-deletion procedure | `scripts/test_execute_plan_referral_contract.py` |
| `agents/skills/plans/phase-1-requirements.md` | `## Dictionary` | `scripts/test_plain_english_rule_lines.py` |
| `agents/skills/plans/phase-1-requirements.md` | shows this dictionary first | `scripts/test_plain_english_rule_lines.py` |
| `agents/skills/plans/phase-1-requirements.md` | `**Dictionary:**` | `scripts/test_plain_english_rule_lines.py`; the line must come before the `**Goal:**` line |
| `agents/skills/plans/phase-1-requirements.md` | `**Goal:**` | `scripts/test_plain_english_rule_lines.py`; ordering witness |
| `agents/skills/plans/phase-1-requirements.md` | Clear technical English | `scripts/test_plain_english_rule_lines.py` |
| `agents/skills/plans/plan-format.md` | Clear technical English | `scripts/test_plain_english_rule_lines.py` |
| `agents/skills/plans/plan-format.md` | starts its `## Terms` from the dictionary of the requirements buffer | `scripts/test_plain_english_rule_lines.py` |

Notes. The referral test compares lower-cased text. The rows above carry the case of each file. Some witness phrases of that test sit inside the longer rows above. They are "fresh plan review", `ready=yes`, "unchanged plan bytes", and "new digest is recorded in the same run". The referral test also requires an order in `agents/skills/plans/phase-0-placement.md`. "Fresh plan review records ready=yes" must come before "new digest is recorded in the same run's manifest". The same test requires that `wait-acquire` stays absent from that file. An absence has no row here. Phrases that the Task 2 test reads in files outside the pilot set have no row, per Standing constraint 2. Those files are `agents/skills/review-agents/documentation.md` and `agents/skills/how-to-write-skills/SKILL.md`. The gate 5b comparison strips backticks and asterisks. Of the five asterisk literals, the `**Dictionary:**` and `**Goal:**` stems have the rule-lines test as backstop. The three label rows have no test reader.

## Pilot cost

The pilot rewrote the 12 files of `agents/skills/plans/` in Tasks 4 to 8. The first table holds one row per file. The "before" sentence counts come from the Task 1 baseline. Task 1 measured them before Task 2 added its lines. They are the honest pre-rewrite counts of the pilot text. The "after" sentence counts come from a fresh run of `scripts/check_sentence_length.py` on this tree on 2026-11-28. Every file reports 0 sentences over 20 words and 0 over 25.

The "before" bytes sit at the commit just before the task that first rewrote each file. The seven Task 4 files use commit 8c7cad1f5. `phase-1-requirements.md` uses f02d07f03, `plan-format.md` uses 60e89c33b, and `validation-authoring-rules.md` uses 8f9c45e3e. `plan-quality-gate.md` and `budget-gate.md` use 06dbaa9a1. The "after" bytes come from this working tree. No test changed with any rewrite. Every pinned-phrase test kept its phrases byte for byte, so each row reads none. The Task 2 test is new, not a change. The referral test stayed green unchanged.

| File | Sentences before | Sentences after | Over 20 before | Over 20 after | Bytes before | Bytes after | Tests changed |
|---|---|---|---|---|---|---|---|
| `agents/skills/plans/SKILL.md` | 61 | 198 | 39 | 0 | 17367 | 18100 | none |
| `agents/skills/plans/phase-0-placement.md` | 30 | 108 | 21 | 0 | 8544 | 8813 | none |
| `agents/skills/plans/phase-1-requirements.md` | 121 | 314 | 67 | 0 | 30018 | 30861 | none |
| `agents/skills/plans/plan-format.md` | 56 | 93 | 20 | 0 | 34623 | 35331 | none |
| `agents/skills/plans/validation-authoring-rules.md` | 126 | 579 | 95 | 0 | 39987 | 43870 | none |
| `agents/skills/plans/plan-quality-gate.md` | 107 | 229 | 34 | 0 | 14838 | 15655 | none |
| `agents/skills/plans/task-design.md` | 32 | 58 | 13 | 0 | 4730 | 4876 | none |
| `agents/skills/plans/plan-lifecycle.md` | 25 | 104 | 16 | 0 | 6524 | 7929 | none |
| `agents/skills/plans/universal-patterns.md` | 25 | 64 | 17 | 0 | 4897 | 5059 | none |
| `agents/skills/plans/handoff-and-done.md` | 41 | 100 | 17 | 0 | 7706 | 8114 | none |
| `agents/skills/plans/integration-points.md` | 44 | 112 | 28 | 0 | 9793 | 10228 | none |
| `agents/skills/plans/budget-gate.md` | 40 | 113 | 21 | 0 | 8145 | 8994 | none |

The 12 files grew by 10658 bytes in total, from 187172 to 197830. All 12 files stayed below their byte caps. The sentence count rose from 708 to 2072, because the rewrite split long sentences. The 388 sentences over 20 words dropped to 0. The 315 sentences over 25 words dropped to 0.

No pilot task stopped at Standing constraint 6.

The run record holds the review rounds and the worker time of each pilot task. The wall times are approximate worker-time figures, read from the timestamps of the run record. Task 8 needed two rounds: the first round found a blocking finding, and a second round checked the fix.

| Task | Files | Review rounds | Wall time |
|---|---|---|---|
| 4 | 7 | 1 | about 30 min |
| 5 | 1 | 1 | about 13 min |
| 6 | 1 | 1 | about 11 min |
| 7 | 1 | 1 | about 19 min |
| 8 | 2 | 2 | about 19 min, plus about 5 to 12 min for each review round |
