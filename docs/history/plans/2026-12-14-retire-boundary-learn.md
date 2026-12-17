# Plan: Remove the default learn runs from workflow boundaries

Backlog origin: none
Driving force: efficiency + simplicity
Surface: agents/skills/execute-plan/implementation-loop.md, agents/skills/execute-plan/phase-3-review.md, agents/skills/review-loop/SKILL.md, agents/skills/done/SKILL.md, agents/skills/learn/SKILL.md, docs/AGENTS.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-14-session-rem-replaces-boundary-learn.md
Execution dependency: docs/history/plans/2026-12-14-session-rem-since-last-run.md (land first)
External gate: 2026-12-18
Plan review record: the review series .ai-playbook/reviews/2026-12-14-plan-review-retire-boundary-learn-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 4.5h total, largest task 1.5h
Executed: no

## Terms

- learn: the skill that files lessons into the corpus (backlog rows, lessons, rules).
- session-rem: the skill whose daily pass reads recent agent sessions and files the patterns it finds through learn.
- light boundary: the parent-owned step after each execute-plan task and review iteration (plain commit, then learn, then the record mirror, then the manifest row).
- boundary learn: the learn leg of a light boundary, a review-loop round, or the done closeout.
- done: the skill that closes a session (today: learn, commit, land).
- Compaction rule: the `docs/AGENTS.md` hard rule that says to run learn after each unit of work and before a compaction.
- learn counter: the hook script that counts tool calls and prints a reminder to run learn; learn deletes its counter file.
- shadow week: the seven daily session-rem runs after Part 1 lands, while boundary learn still runs.
- shadow window: the time range those seven runs cover.
- learn-filed item: one backlog row, lesson, or instruction-rule change that a learn run wrote during the shadow window.
- day folder: the output folder of one default session-rem window, `<output root>/session-rem/<window stem>/` (`digest.md`, `records.jsonl`, `coverage.json`, and the run summary). A replayed day also counts: a run with the landed reader that digests one whole UTC day, filed directly under `session-rem/` and marked consolidated, with its run summary naming the replay. A replayed day may predate Part 1's landing. Manual-run folders under `session-rem/manual/` are not day folders; of two folders with overlapping windows only the one with the greater window end counts.
- output root: the folder that holds the `session-rem/` folder, resolved from the `metrics_dir` facts key in the primary checkout (fallback `.ai-playbook/metrics`).
- on-demand learn: a learn run the operator asks for by name.
- shadow report: `docs/history/release-evidence/retire-boundary-learn/shadow-comparison.md`, the tracked report Task 1 writes; its first line is `Status: clear` or `Status: blocked`, and its second line is `History:` followed by the first lines of earlier reports, oldest first (empty on the first report). It names items by path, commit, agent, session id, and day folder by window stem, and quotes no transcript text or absolute path.
- card match: a session-rem day folder and card (agent, session id) whose content shows the pattern of a learn-filed item; an existing backlog row alone is not a card match.
- shadow question file: a question file `docs/history/questions/<date>-retire-boundary-learn-shadow-<reason>.md` (answer skill shape) that one operator stop writes. Each stop writes a new open file (empty `answer:`, this plan's path in `for:`, `cause_check.py lint-question` passing). Answered shadow question files are the only place a reason is accepted.
- operator stop: the run edits no plan task file, writes a new shadow question file with the reason, lands it to the primary checkout, reports the reason, and ends. While that file is open, the maintenance held read lists this plan, so the stop meets the needs-operator carve-out of `agents/skills/maintenance/failure-cap.md` (question-file arm) and earns no failure credit. The run writes no `.ai-playbook/last-stand-down.json`.

## Why

Learn runs at every task boundary, every review round, and every closeout, and the AGENTS.md rule asks for it again after each unit of work. Most of those runs find nothing, yet each one costs a full capture pass. After Part 1 (`docs/history/plans/2026-12-14-session-rem-since-last-run.md`) the daily session-rem pass reads every session since its last run, worker sessions included, so these default runs can go once a shadow week shows the daily pass finds what they found.

## Gist & Examples

TLDR: remove learn from every workflow boundary, done, and the Compaction rule, for efficiency (no per-step capture cost) and simplicity (one capture path), after a shadow week proves the daily pass covers it.

What changes:

1. Task 1 compares the shadow week: every learn-filed item needs a card match (a digest card that shows the same pattern) or a reason the operator accepted in an answered shadow question file. An unexplained miss writes `Status: blocked` in the shadow report and ends in an operator stop; Task 1 stays unticked, so the next run repeats it. Tasks 2 through 4 stop unless the report says `Status: clear`.
2. The light boundary becomes plain commit, then the record mirror, then the manifest row. Review-loop rounds lose their learn line.
3. done becomes commit and land; its Step 1 (learn) is retired.
4. The AGENTS.md Compaction rule and learn's counter-reset duty are removed; the hook docs stop naming the learn counter. Learn's caller wording (who invokes it, where a blocked result goes) names session-rem and the operator.
5. Learn keeps every filing rule and stays the skill session-rem files through. An operator can still ask for it by name.

Examples:

- Before: a four-task plan with two review rounds runs learn about seven times (four task boundaries, two review iterations, one closeout). After: zero times; the next daily session-rem run reads the parent session and its worker cards and files what they show.
- Before: done Step 1 runs learn, then commits. After: done Step 1 is retired, and done starts at its commit step.
- Shadow week finds a learn-filed rule fix whose only trace is a row learn wrote, and no card shows the pattern: Task 1 marks it unmatched, files a backlog row against session-rem, writes `Status: blocked`, and ends in an operator stop; no removal lands. After the session-rem fix lands and a new week of day folders exists, the next run of Task 1 writes a new report with the old first line in its `History:` line.
- A worktree run of Task 1 reads the day folders from the primary checkout's output root, not from its own empty `.ai-playbook/`.
- An operator says "learn" in a session: learn runs as today; a blocked learn result stops that learn run and is reported to the operator.

## Outcome

Aim: lesson capture runs once a day instead of at every workflow step.

- Execute-plan runs, review loops, and closeouts no longer pay for a capture pass.
- One capture path (the daily session-rem pass through learn) replaces six default call sites.
- The learn reminder hook has no remaining duty, so its wiring can be removed from the host config.

Gate delta: removes the learn leg of the light boundary (execute-plan Step 1.4 and Step 3.4) and its required-reads-before-learn rule and its learn and investigate receipts, the review-loop learn line, done Step 1 with done's "never skip learn" rule and its learn-blocked stop, the AGENTS.md Compaction rule, and learn's counter-reset duty and its completion-checklist item; adds two refusals, the Task 1 shadow-week operator stop and the Tasks 2 to 4 `Status: clear` precondition (both end in the needs-operator carve-out, so neither adds failure credit), priced by the operator decision `docs/history/questions/2026-12-14-session-rem-replaces-boundary-learn.md` (they guard the removals, which are their paying siblings).

Follow-up disposition: a shadow-week miss with a fixable cause becomes a backlog row against `agents/skills/session-rem/` with a ready-to-dispatch prompt, and this plan waits for that fix (Task 1 stays unticked and runs again after the fix lands); a miss the operator accepts as a known loss is recorded in the shadow report with the operator's decision quoted from the answered shadow question file.

## Assumptions

- assume learn's Step 6.6 user-corpus gate still runs inside every learn run; basis: the gate belongs to learn, not to done (`agents/skills/learn/step-6-instruction-updates.md`).
- assume worker logs under `{tmp_dir}/execute-plan/` keep their current deletion rule; basis: the worker sessions reach session-rem as cards (Part 1 Task 2), so no reader needs the logs after the run.
- assume learn's own commit ownership text stays (on-demand runs and session-rem filing still commit learn artifacts); basis: `agents/skills/release/SKILL.md` and `agents/skills/execute-plan/worktree-first.md` describe learn as a writer, not as a step.
- assume host hook wiring (`~/.claude/settings.json`, `~/.codex/config.toml`, `~/.agents/scripts/learn-counter*.sh`) is outside the repository; basis: none of these paths is tracked.
- assume the shadow comparison is a reading task; basis: matching a learn-filed item to a digest card needs judgment.
- assume session-rem's filing through learn keeps learn's own skill-gate marker recipe for corpus writes; basis: the recipe belongs to learn (`agents/skills/learn/SKILL.md`, Writing project lessons corpus), not to its callers.
- assume this plan's operator decision supersedes the 2026-11-23 operator answer that the maintenance learn entry cites (end-of-session lesson step kept in done) and the 2026-12-13 answer `docs/history/questions/answered/2026-12-13-compaction-rule-on-automatic-compaction.md` (the current Compaction wording); basis: `docs/history/questions/2026-12-14-session-rem-replaces-boundary-learn.md` moves that step to the daily pass and removes the rule.
- assume the External gate date is the date replays can first run; basis: Task 1 checks the seven whole-day folders itself and ends in an operator stop when they are not there yet.
Decision points requiring a grill: done Step 1: remove, learn on demand only (user, 2026-12-14, Task 3); cutover: shadow week first (user, 2026-12-14, Task 1 and the External gate line); worker coverage: digest child runs (user, 2026-12-14, Part 1); replayed whole days count as day folders, and the External gate moves to 2026-12-18 (user, 2026-12-18, Terms day folder, Task 1 week check, and the External gate line)

## Evaluation Criteria

**Quality dimensions:**
- coverage: the shadow report accounts for every learn-filed item in the shadow window, each with a card match or an accepted reason.
- simplicity: the net non-test line change on harness surfaces across Part 1 and this plan together is negative.
- consistency: no skill, instruction file, or script comment tells an agent to run learn as a default step; every remaining mention describes learn as a filing skill or an on-demand command.

**Done when:**
- The shadow report reads `Status: clear` and lists every learn-filed item of the shadow window with its card match or its accepted reason.
- The zero-match sweeps in Validation Commands pass.
- The required test suite passes.

**Ship when:**
- The operator removes the learn counter hook from `~/.claude/settings.json` (PostToolUse) and `~/.codex/config.toml` (`post_tool_use`), and deletes `~/.agents/scripts/learn-counter.sh` and `~/.agents/scripts/learn-counter-codex.sh`. [class: OPERATIONS_FOLLOW_UP] Evidence owner: the operator; closure: no `learn-counter` match in either config file. Until then the hook keeps printing its reminder, and with no counter-reset duty it no longer resets.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `docs/history/release-evidence/retire-boundary-learn/shadow-comparison.md` (Task 1) *(new)*
- `docs/history/questions/<date>-retire-boundary-learn-shadow-<reason>.md` (Task 1, one per operator stop) *(new)*
- `agents/skills/execute-plan/implementation-loop.md` (Task 2)
- `agents/skills/execute-plan/phase-3-review.md` (Task 2)
- `agents/skills/execute-plan/agent-logs.md` (Task 2)
- `agents/skills/execute-plan/invocation-and-orchestration.md` (Task 2)
- `agents/skills/execute-plan/launch-rules-and-gates.md` (Task 2)
- `agents/skills/execute-plan/recovery-and-integration.md` (Task 2)
- `agents/skills/execute-plan/runtime-contract.md` (Task 2)
- `agents/skills/execute-plan/subagent-prompts.md` (Task 2)
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 2)
- `agents/skills/review-loop/SKILL.md` (Task 2)
- `agents/skills/done/SKILL.md` (Task 3)
- `agents/skills/plans/handoff-and-done.md` (Task 3)
- `agents/skills/maintenance/SKILL.md` (Task 3)
- `agents/skills/release/SKILL.md` (Task 3)
- `agents/skills/maintenance/decisions.md` (Task 3)
- `scripts/done-lock.sh` (Task 3)
- `agents/skills/learn/SKILL.md` (Task 4)
- `agents/skills/learn/step-completion.md` (Task 4)
- `agents/skills/learn/step-6-instruction-updates.md` (Task 4)
- `agents/skills/learn/step-2-placement.md` (Task 4)
- `docs/AGENTS.md` (Task 4)
- `scripts/check-instruction-size.sh` (Task 4)
- `agents/hooks/lessons-recall/README.md` (Task 4)
- `agents/hooks/skill-gate/README.md` (Task 4)
- `agents/hooks/skill-gate/codex.sh` (Task 4)

**Tests:**
- `scripts/test_lessons_recovery_contract.py` (Task 3)
- `scripts/test_learn_router_dispatch.py` (Task 4, run only; its heading pin stays)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** a doc-closure sweep for stale boundary-learn wording is part of Task 4.

**Out of scope; reject unless plan-related:**
- `agents/skills/session-rem/`; Part 1 owns it, and a shadow-week miss routes there as a backlog row.
- learn's placement, dedupe, and gate rules (`agents/skills/learn/step-1-extract.md`, and the rule logic of `step-2-placement.md` and `step-6-instruction-updates.md`); unchanged. Only the caller wording in steps 2 and 6 changes.

## Validation Commands

```bash
! grep -rnE 'then learn|learn leg|before learn|before the learn invocation|learn invocation|learn runs at every boundary|boundary.s `?learn|Run `?learn`? over|Run Learn|running the learn workflow|A learn block|blocked` at learn|learn reports a blocked state|After learn completes|Always run learn|learn \+ commit|consumed by the per-boundary|Consumes `learn` skill|learn reads only|runs learn|lesson step is done Step 1' agents/skills/execute-plan agents/skills/review-loop agents/skills/done agents/skills/plans/handoff-and-done.md agents/skills/maintenance/SKILL.md
! grep -nE 'Compaction:\*\*' docs/AGENTS.md
! grep -rnE 'invoked by `done` Step 1|done Step 1 invokes|at every intermediate boundary|At intermediate boundaries the light boundary|lesson step is done Step 1|Consumer at every round boundary' agents/skills/learn
! grep -rn 'learn-counter' agents/skills agents/hooks docs/AGENTS.md
! grep -nE 'learn compaction|learn → docs-branch' scripts/check-instruction-size.sh scripts/done-lock.sh
! grep -n 'learn tail' agents/skills/maintenance/decisions.md
head -1 docs/history/release-evidence/retire-boundary-learn/shadow-comparison.md | grep -qx 'Status: clear'
scripts/py_guard.sh python3 scripts/test_lessons_recovery_contract.py
scripts/py_guard.sh python3 scripts/test_learn_router_dispatch.py
mise run test:required
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- docs/history/release-evidence/retire-boundary-learn agents/skills/execute-plan agents/skills/review-loop agents/skills/done agents/skills/plans/handoff-and-done.md agents/skills/maintenance agents/skills/release/SKILL.md agents/skills/learn docs/AGENTS.md scripts agents/hooks
```

### Task 1: Compare the shadow week

Context surface: the plan's Terms and this task.

Files:
- `docs/history/release-evidence/retire-boundary-learn/shadow-comparison.md` *(new)*

- [ ] Read the day folders from the output root of the primary checkout (resolve `metrics_dir` from the primary checkout's facts file; a worktree run reads that path, never its own `.ai-playbook/`). [class: REPOSITORY_TEST]
- [ ] Week check: count only whole-day folders (default runs or replays, one per UTC day, under `<output root>/session-rem/`, `manual/` skipped). Given fewer than seven distinct whole days, or no whole-day folder for 2026-12-16 and 2026-12-17, expects an operator stop with reason `shadow week incomplete` naming the folders found and a proposed later gate date, no shadow report written, and Task 1 unticked. The question asks the operator to confirm the date; when the answer gives one, the answer step edits this plan's `External gate` line to it, so the plan does not dispatch again before that date. [class: REPOSITORY_TEST]
- [ ] Witness: given that operator stop in a maintenance child, with the new question file open, listed for this plan, landed, and passing `lint-question`, expects the child recorded with `outcome_reason` `needs-operator` and `consecutive_failures` unchanged; given a second stop after the first file was answered, expects a new open file, not an extension of the answered one. [class: REPOSITORY_TEST]
- [ ] Build the learn-filed item list from three sources: the `committed:` receipts and `task_boundary:` manifest rows of execute-plan runs in the shadow window; the learn commits of done closeouts in the window; and every commit in the window whose touched paths include backlog rows, lesson corpora, or instruction files. When a commit bundles learn paths with task paths, list only the learn paths. Given a window whose only learn item rode inside a task commit, expects that item on the list. [class: REPOSITORY_TEST]
- [ ] For each item, record: the item path and commit; the session it came from (agent, session id); and either the card match (day folder and card from a window that starts before the item's commit) or the reason no card shows it. An item whose only session-rem trace is that session-rem met the row learn already wrote is unmatched. [class: REPOSITORY_TEST]
- [ ] Safety witness: given an unmatched item whose reason names a fixable reader gap, expects a backlog row against `agents/skills/session-rem/` per the receiving-review Backlog capture shape, the report's first line `Status: blocked`, the report committed, an operator stop with reason `shadow week blocked`, and Task 1 unticked. [class: REPOSITORY_TEST]
- [ ] Safety witness: given an unmatched item whose reason is not fixable and has no operator acceptance in an answered shadow question file, expects `Status: blocked`, a new shadow question file naming the item and asking to accept or reject the loss, no `Status: clear`, and Task 1 unticked. [class: REPOSITORY_TEST]
- [ ] Re-run witness: given an earlier `Status: blocked` report and, after the fix, a new complete week, expects the next run to replace the report, carry the earlier first line in its `History:` line, and reach `Status: clear` or `Status: blocked` with no plan edit. [class: REPOSITORY_TEST]
- [ ] Given every item card-matched, or explained by a reason the operator accepted in an answered shadow question file (quoted in the report), expects the report's first line `Status: clear`; only then are Task 1's checkboxes ticked. [class: REPOSITORY_TEST]
- [ ] Run the public hygiene scan (`public_hygiene_scan_script` from user facts) on the report; expects exit 0. [class: REPOSITORY_TEST]
- [ ] Commit: `evidence: shadow-week comparison of boundary learn and session-rem` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Remove learn from the light boundary and review-loop rounds

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/execute-plan/implementation-loop.md`
- `agents/skills/execute-plan/phase-3-review.md`
- `agents/skills/execute-plan/agent-logs.md`
- `agents/skills/execute-plan/invocation-and-orchestration.md`
- `agents/skills/execute-plan/launch-rules-and-gates.md`
- `agents/skills/execute-plan/recovery-and-integration.md`
- `agents/skills/execute-plan/runtime-contract.md`
- `agents/skills/execute-plan/subagent-prompts.md`
- `agents/skills/execute-plan/archive-and-cleanup.md`
- `agents/skills/review-loop/SKILL.md`

- [ ] Precondition: given the shadow report missing or its first line not `Status: clear`, expects an operator stop with reason `shadow report not clear` and no edit. [class: REPOSITORY_TEST]
- [ ] The light boundary reads: plain commit, then the record mirror, then the manifest row. The manifest row drops the learn and investigate receipts; the plain commit drops the "previous boundary's learn-authored corpus paths" input; the verification list drops the learn-read item (`implementation-loop.md`, the item that names the read before the learn invocation). Given the Step 1.4 and Step 3.4 text after the edit, expects no learn leg and no required read before learn (`phase-3-review.md` included). [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/execute-plan/agent-logs.md`: the "Light boundary: required reads before learn" section is removed; the log-deletion table's full-success reason names the run's end, not the per-boundary learn runs; the log-detail sentence keeps its purpose (resume and review) without naming learn. [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/execute-plan/recovery-and-integration.md`: the "Consumes `learn` skill (every intermediate boundary)" section is removed, and the done paragraph names done's new sequence (commit, close out). [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/review-loop/SKILL.md` step 4 reads: one iteration, one plain commit when fixes ran. [class: IMPLEMENTATION_REQUIRED]
- [ ] Lines the sweep does not match that also name learn as a default step are rewritten too: `invocation-and-orchestration.md` (the two lines near 127 and 133), `implementation-loop.md` (the "four legs" lead-in near 137, which becomes three legs, the `**Learn.**` leg near 140, and the line after it), `archive-and-cleanup.md` (the "resume/`learn` value" phrase near 62, which keeps resume value only), and `agent-logs.md` (near 19 and 189, "never before the closeout's `learn`"). [class: IMPLEMENTATION_REQUIRED]
- [ ] Given `grep -nwi learn` over the Task 2 files after the edit, expects every remaining hit to describe learn as a writer of artifacts or an on-demand command, never as a step this workflow runs; the first Validation Commands sweep passes for these files. [class: REPOSITORY_TEST]
- [ ] Commit: `skills: drop the learn leg from execute-plan and review-loop boundaries` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Retire learn from done

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/done/SKILL.md`
- `scripts/test_lessons_recovery_contract.py`
- `agents/skills/plans/handoff-and-done.md`
- `agents/skills/maintenance/SKILL.md`
- `agents/skills/release/SKILL.md`
- `agents/skills/maintenance/decisions.md`
- `scripts/done-lock.sh`

Primary class anchors:
- `_recovery_spans` in `scripts/test_lessons_recovery_contract.py`

- [ ] Precondition: given the shadow report missing or its first line not `Status: clear`, expects an operator stop with reason `shadow report not clear` and no edit. [class: REPOSITORY_TEST]
- [ ] `agents/skills/done/SKILL.md`: the description, the opening summary, and the sequence line name commit, land, side repos, report; Step 1 reads "Retired: lesson capture moved to the daily session-rem pass (`docs/history/questions/2026-12-14-session-rem-replaces-boundary-learn.md`)" and later steps keep their numbers; Step 1's blocked-state recovery text, the "A learn block (Step 1) stays with the user" clause, the "If `blocked` at learn" report line, and the "Always run learn before committing" rule are removed; the subagent sentence keeps "returns its learnings and issues to the parent session in its result", and the parent no longer captures them through learn. [class: IMPLEMENTATION_REQUIRED]
- [ ] `scripts/test_lessons_recovery_contract.py` delivers the learn-only recovery contract: given the done skill without a learn recovery span, expects the test to check the recovery recipe in the learn skill alone and pass; given the learn skill's recovery span with a branch marker removed, expects a failure naming that marker. [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given the done text after the edit, expects no step that stops the closeout on a learn result. [class: REPOSITORY_TEST]
- [ ] `agents/skills/done/SKILL.md` lines near 16, 48, and 50 that name learn as a done step are rewritten with the rest of the done text. The report line near 101 ("If `blocked` at learn or the lesson-scope audit") keeps the lesson-scope audit: it becomes "If `blocked` at the lesson-scope audit". [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/plans/handoff-and-done.md`: the announce line reads "(commit + close out)", the "learn + commit across repos" line names commit only, and the line near 24 ("`learn` captures any cross-repo lessons") says the daily session-rem pass captures them. [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/maintenance/SKILL.md` learn Integration Points entry: the end-of-session lesson step is the daily session-rem pass, not done Step 1; the entry cites `docs/history/questions/2026-12-14-session-rem-replaces-boundary-learn.md` as superseding the 2026-11-23 answer's kept-step condition. New wording in this entry and in done says "files through learn", never `then learn`, `runs learn`, or `before learn`. [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/maintenance/decisions.md`: the size-bounded selection unit list drops "a learn tail". [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/release/SKILL.md` commit-ownership sentence and the `scripts/done-lock.sh` header comment name done's new sequence without learn as a done step. [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: `scripts/test_lessons_recovery_contract.py` and the required suite. [class: REPOSITORY_TEST]
- [ ] Commit: `skills: done stops running learn; lessons come from the daily pass` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Retire the Compaction rule, the counter duty, and done-caller wording in learn

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/learn/SKILL.md`
- `agents/skills/learn/step-completion.md`
- `agents/skills/learn/step-6-instruction-updates.md`
- `agents/skills/learn/step-2-placement.md`
- `docs/AGENTS.md`
- `scripts/check-instruction-size.sh`
- `agents/hooks/lessons-recall/README.md`
- `agents/hooks/skill-gate/README.md`
- `agents/hooks/skill-gate/codex.sh`

- [ ] Precondition: given the shadow report missing or its first line not `Status: clear`, expects an operator stop with reason `shadow report not clear` and no edit. [class: REPOSITORY_TEST]
- [ ] `docs/AGENTS.md`: the Compaction hard rule is removed. [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/learn/SKILL.md`: Goal item 2 (counter reset) is removed; the commit-boundary paragraph no longer says learn runs at every intermediate boundary and in done Step 1; the When to Use list adds "when session-rem files a digest pattern, or when the operator asks"; the Integration Points entries for done, execute-plan, review-loop, and maintenance are reduced to one line each saying they no longer invoke learn; the session-rem entry names session-rem as the default caller. [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/learn/step-6-instruction-updates.md` Block propagation paragraph: a blocked learn returns `blocked` to its caller (session-rem or the operator), which stops that learn run and reports the validator categories; no done Step 1 wording remains. The paragraph keeps its `**Block propagation` lead-in, which `scripts/test_lessons_recovery_contract.py` slices on. The gate logic is unchanged. [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/learn/step-2-placement.md`: the parenthetical "(learn runs at every intermediate boundary and at the final closeout)" names the capture run generically (a learn run, whoever invokes it); the placement rule is unchanged. [class: IMPLEMENTATION_REQUIRED]
- [ ] `agents/skills/learn/step-completion.md`: the counter-file item is removed, and any done-caller wording names the caller generically. The multi-boundary re-probe item and the body of `### Capture-freshness re-probe mechanics` no longer name boundary learn runs (`committed:` receipts and `task_boundary:` rows); the heading stays, because `scripts/test_learn_router_dispatch.py` pins it. [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: `scripts/test_lessons_recovery_contract.py` and `scripts/test_learn_router_dispatch.py`. [class: REPOSITORY_TEST]
- [ ] `scripts/check-instruction-size.sh` messages say "compact the instruction file" without naming a learn step before done. [class: IMPLEMENTATION_REQUIRED]
- [ ] Hook docs (`agents/hooks/lessons-recall/README.md`, `agents/hooks/skill-gate/README.md`, the comment in `agents/hooks/skill-gate/codex.sh`) stop naming the learn counter script. [class: IMPLEMENTATION_REQUIRED]
- [ ] Doc-closure sweep: given a grep for default-learn wording across `agents/skills`, `agents/hooks`, `scripts`, and `docs/AGENTS.md`, expects only filing-skill or on-demand mentions; every Validation Commands sweep passes. [class: REPOSITORY_TEST]
- [ ] Given the net non-test line count on harness surfaces of Part 1's landed commits plus Tasks 2 through 4, expects a negative number, recorded in the commit message body. [class: REPOSITORY_TEST]
- [ ] Commit: `docs: retire the compaction learn rule and the learn counter duty` [class: IMPLEMENTATION_REQUIRED]
