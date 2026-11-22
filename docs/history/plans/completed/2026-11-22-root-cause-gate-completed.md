# Plan: root-cause gate and meta freeze

Design note: docs/history/feature-notes/2026-11-22-root-cause-gate.md
Driving force: code-quality (stop symptom-level fixes at the framing steps); justification: the force is the framing defect the eagle view witnessed, and the meta freeze that rides with it limits future machinery growth
Executed: yes (a637b4ac1 Tasks 1-8, peer landing; sweep f2651e5e5)
Format: lightweight (operator decision 2026-11-22, an exemption from the plan-format template): Terms, Overview, Context, Execution rules, Tasks with Files and checkboxes, Review Scope, Post-Completion.
Gate delta: adds one blocking validator rule (in `scripts/plan_readiness.py`), one landing check (the lean check in `scripts/land_squash.sh`), one script (`scripts/cause_check.py`, with the read-only helpers `lint-question` and `digest`), one skill (`root-cause`: the method home, holding the cause check text that the first design put in a generalize section, plus the analysis method that replaces the bare why chain), one user-only maintenance decision, and one held state in the maintenance survey (no failure credit). It removes the maintenance and plans defaults that answer framing decisions without the operator, and replaces the duplicated witness definitions in review-plan, investigate and plan-format with pointers to AGENTS.md. Net growth approved by the operator on 2026-11-22; true catch: the simple-concurrency-model plan. Review date: 2026-12-22 (see Post-Completion).
Surface: scripts/plan_readiness.py, AGENTS.md, agents/skills/root-cause/SKILL.md, agents/skills/root-cause/question-standard.md, agents/skills/receiving-review/SKILL.md, agents/skills/plans/phase-1-requirements.md, agents/skills/review-plan/SKILL.md, agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-22-root-cause-gate.md
Plan review: .ai-playbook/reviews/2026-11-22-plan-review-root-cause-gate-r1.md to -r9.md (r4 ready=yes on the first design; r5-r8 ready=no on the cause-pass, lean-check, and question-standard update; r9 ready=yes, F1 folded; r10 ready=no on the dedicated root-cause skill update of 2026-11-23, folded: six-step pass with a size limit, no ledger term, structural sample-run criteria; r11 ready=yes, N1-N4 folded, N5 accepted)

## Terms

- **Cause check**: five answers that every framing step records: Seen, Why chain, Level, Self-made, Delete option. Its one home is the `root-cause` skill.
- **Root-cause method**: the six steps of the cause pass in the `root-cause` skill: frame, history, why table, self-made check, options, backward check. It replaces the single why chain, because one chain gives a narrow view and different runs reach different causes.
- **Why table**: the analysis text of the cause pass, never a separate file. Each row is one link, with its evidence and a mark: `observed` (seen in a file, log, or commit, cited as `path:line` or a commit) or `inferred` (concluded from observed facts). A link that rests only on inferred facts is low confidence. The table has at least two branches, each with the observation that would disprove it, and the agent checks that observation and drops each branch it disproves. A branch stops at the earliest point where behavior differs from what was expected and at a cause the repository can change. The table has at most 8 rows.
- **Surface**: a repo path that the work changes or that the defect lives in.
  - For a plan: the union of the `Surface:` header and every path in the tasks' `Files:` lines.
  - For a backlog row: its `where:` path.
- **Seen**: the number of backlog rows and plans added under `docs/history/backlog/` or `docs/history/plans/` whose first 12 lines name a surface as an exact path token.
  - The window is 60 days ending at the plan's own first commit date, or today when the plan is not committed yet.
  - Deleted and completed items count.
  - The plan being checked and its question files are excluded.
  - `scripts/cause_check.py seen` prints the number and holds the threshold constant.
- **Level**: the link of the why chain that a fix touches: `symptom`, `mechanism`, or `cause`.
- **Trigger**: any one of these:
  - T1: Seen is 3 or more for any surface (computed).
  - T2: the harness built the failing thing and the fix adds machinery.
  - T3: Level is below the deepest link that the why chain names.
  - T4: fixing the cause needs work outside the item's scope.
  - A trigger starts a cause pass. It does not by itself ask the operator.
- **Triggers line**: `Triggers: T1 <yes|no>, T2 <yes|no>, T3 <yes|no>, T4 <yes|no>`. All four are required, and `yes` or `no` is the first token of each. The line records the values after the cause pass.
- **Machinery**: a gate, check, validator, receipt, seal, pin, ledger, or duty sentence.
- **Harness surface**: any path under `agents/` or `scripts/` (test files excluded), and `AGENTS.md`.
- **Cause pass**: the agent's own bounded investigation when a trigger fires; it runs the Root-cause method, whose why table holds the why chain as its branches. It does at least these three things:
  - it reads the surface's history and says why the earlier fixes did not hold
  - it traces the why chain to a cause and cites evidence: a `path:line` or a commit
  - it lists at least two options, one of which deletes the mechanism
- **Lean option**: an option that passes all four of these tests:
  - it fixes at cause level: `Fix level: cause` and T3 `no`
  - it adds no machinery
  - its net non-test line change on harness surfaces is zero or less
  - it changes only the plan's surfaces (`Surface:` plus `Files:` paths); a direct caller that must change is listed in `Files:`
  - `lean-check` measures the last three tests on the real diff; the first comes from the plan header
- **Test file**: a path whose file name matches `test_*.py`, `*_test.*`, or `*.test.*`, or a path under a `tests/` directory.
- **Ask condition**: the agent asks the operator only when one of these is true:
  - A1: no lean option fixes the cause (the fix must add machinery or grow the harness)
  - A2: the cause pass found no cause with evidence, or its output did not fit the one-page size limit; the question file's `## What I tried` names which
  - A3: the cause fix crosses the scope bound: it changes behavior that other projects see, or it deletes something that an answered question file or a consumer incident put in place
  - A4: a reviewer disputes the cause or the lean claim, and one more cause pass does not settle it
  - A5: the landing lean check fails
- **Resolution line**: `Resolution: lean` or `Resolution: operator`.
  - A plan with `Resolution: lean` also carries:
    - `Cause evidence: <path:line or commit>`
    - `Lean claim: no machinery; harness non-test lines <= 0`
  - A plan with `Resolution: operator` carries `Operator decision: <question file>`.
  - When the operator answers an A5 question, the agent changes the plan to `Resolution: operator`, naming that question file. The landing lean check then does not run again.
- **Question file**: `docs/history/questions/<date>-<slug>.md`. Its front matter keys:
  - `asked`
  - `for`: a list of the repo-relative paths of the plans and backlog rows that the file decides; one open file per surface, with later work added to its `for:` list
  - `answer`
  - Its body follows the Question standard.
- **Question standard**: the file reads clearly to a person who did not follow the work. It has these sections, in this order:
  1. `# Question:`: one plain sentence of 25 words or fewer that the operator can answer by choosing an option.
  2. `## Options`: two or three options.
     - Each option is one sentence that says what happens, plus its cost or risk.
     - The recommended option is first, with one sentence that says why.
  3. `## What happened`: the concrete event, with dates, file paths, and a short excerpt.
  4. `## Why it matters`: the consequence in plain words.
  5. `## What I tried`: the cause pass, the cause found or not found, and why each option failed the lean test.
  6. `## Examples`: a before and after for each option.
  7. `## Words used`: a one-line plain definition of every term that is not everyday English: project terms, skill and script names, and identifiers such as T1, A1 or D2.
  - The writing follows the AGENTS.md plain-English rule.
  - The question line and the options use no identifier and no abbreviation; those go into the sections below them.
- **Answered**: all three of these are true:
  - the question file exists
  - its `for:` list contains the path being checked
  - its `answer:` holds a quoted operator statement that is not empty and is not a placeholder (`""`, `~`, `null`, `none`, `TBD`, `TODO`, `n/a`)
- **Held**: maintenance never selects held work and never counts it as a failure. Either of these makes work held:
  - a plan or backlog row named in the `for:` list of an unanswered question file
  - a plan whose readiness run printed `needs-operator:`
- **Single implementation**: `cause_check.py answered`, `held`, `lint-question`, `digest`, and `lean-check` hold this logic. `plan_readiness.py`, `land_squash.sh`, and the maintenance survey call them and never parse question files or diffs themselves.
- **Gate scope**: the readiness rule and the lean check apply when all of these are true:
  - the repository contains `docs/history/questions/README.md`
  - the plan is top-level (not under `completed/`, `deferred/`, or `rejected/`)
  - the plan was first committed on or after the README's `enabled:` date, or it carries a `Triggers:` line
  - Older plans without the line are grandfathered.

## Overview

Every framing step records the cause check: backlog capture, investigate, plan authoring, and review. A trigger does not stop the work. It makes the agent run a cause pass first:
- **A lean option fixes the cause:** the agent records the evidence and goes on by itself. The review panel checks the cause claim, and the landing lean check checks the lean claim against the real diff.
- **An ask condition holds:** the agent asks. In an interactive session it asks in chat. In an unattended session it writes a question file that follows the Question standard, and the work is held.

So the agent may remove machinery on its own, but it must ask before it adds machinery.

`plan_readiness.py` refuses a plan in scope whose trigger fired unless it has one of these:
- a lean resolution with cause evidence
- an answered question file

The refusal uses a stable `needs-operator:` message. `land_squash.sh` refuses to land a lean plan whose diff breaks the lean claim.

Work with a fired trigger never goes to the ad-hoc exec lane. The maintenance survey removes held work before lane selection, and `cause_check.py digest` shows every open question in one view.

The AGENTS.md Machinery admission protocol becomes the single home of the meta freeze: new machinery needs an incident from a consumer project or an answered question file.

## Context

- The concurrency plan fixed the conflicts and left the treadmill, and nobody asked the operator. The day it landed, 17 `backlog:` and 17 `plans:` commits followed.
- Header-only Seen counts separate the harness-core surfaces (13-50) from the skills that serve other projects (0-2). The design note has the table.
- Operator directions, 2026-11-22:
  - the readiness rule is blocking now
  - the witness is a consumer incident or an answered question
  - question files live under `docs/history/questions/`
  - the T1 threshold is 3 in 60 days
  - after the first draft: the agent must try to find the cause itself and ask only when it cannot find a leaner solution
  - questions must be clear and short, use few special words, define every special word, and give detailed context with examples
- Operator direction, 2026-11-23: put root-cause analysis in its own skill, using known methods such as 5 Whys, and reuse public work where it fits.
  - A survey of public skills (cc-thingz root-cause-investigator, meiiie structured-root-cause-research-skill, awesome-skills 5-whys-skill, markpitt root-cause-analysis, NeoLabHQ why) found none that checks the history of earlier fixes on the same surface, which is the failure here. None fits as a vendored skill.
  - The `root-cause` skill is written fresh. It takes the observed or inferred evidence marks, the disprovable competing branches, and the first-divergence stop from the meiiie skill (MIT), and the evidence-per-link why table and stop conditions from the 5-whys skill (MIT), and credits both. Its own parts are the history pass, the self-made check, the delete option, and the gate text.
  - Plain 5 Whys is not used alone: it follows one chain and its result depends on who runs it.
- Existing pieces that this plan reuses:
  - the investigate skip header
  - the maintenance user-only decision list and lane decisions D1 and D2 (`agents/skills/maintenance/decisions.md`)
  - the failure cap (`agents/skills/maintenance/failure-cap.md`)
  - the AGENTS.md Machinery admission protocol and plain-English rule
  - the runtime deploy list (`scripts/runtime-scripts.list`)
  - `scripts/land_squash.sh`
- **Residual risks, accepted:**
  - An interactive agent could write a false `answer:`. The root-cause skill rule (only the operator's words fill `answer`, and an unattended run never writes it) and the Task 7 review blocker limit this.
  - A cause claim could be wrong while its evidence exists. The Task 7 review check limits this: a reviewer who disputes it sends it back for one more cause pass, then to the operator.
  - The lean measure can be gamed in three ways: deletions that offset an addition, moving rules into non-harness paths such as `docs/`, or splitting one change across plans. The Task 7 reviewer question "does the lean option really avoid growth?" and the 2026-12-22 review are the checks; no further machinery is added for this.

## Execution rules

- Use one worktree on `exec/root-cause-gate` and make one commit per task. Squash-land Tasks 1-8 together at the end; Tasks 3 and 4 must land in that squash.
- After that landing, run Task 9 on its own branch `exec/root-cause-gate-sweep`, so its diff holds only plan headers and question files. Archive this plan and run `done` only after the sweep lands.
- Before committing any change under `agents/skills/`, run the focused doing-code-review panel (selected per `agents/skills/review-agents/review-panel-selection.md`) over that task's skill diff. Fold blocking findings in the same task, with a review loop cap of 2.
- For each task, run these before the commit:
  - `python3 scripts/run_required_test_suite.py`
  - `bash scripts/check-no-em-dash.sh staged`
  - `python3 scripts/skill_text_budget.py --check`
  - the public hygiene scan
- Make text edits surgical: add the named rule, remove or repoint the named sentence, and touch nothing else.
- Write each consumer's root-cause Integration Points entry in the same task that adds that consumer's pointer.
- Editing a plan under `docs/history/plans/` needs a fresh plans skill-gate marker (Task 9).

## Tasks

### Task 1: The root-cause skill and the helper script

**Files:**
- Create: `agents/skills/root-cause/SKILL.md`, `agents/skills/root-cause/question-standard.md`, `agents/skills/root-cause/LICENSE.txt` (MIT, copied from `agents/skills/plans/LICENSE.txt`)
- Modify: `README.md` (one catalog row for `root-cause`)
- Modify: `agents/skills/generalize/SKILL.md` (one pointer sentence: the root-cause why table names a family A-H when one fits)
- Modify: `scripts/skill_text_budget_caps.json` (caps seeded for the new skill files)
- Modify: `agents/skills/systematic-debugging/SKILL.md` (one pointer: when the bug's surface has Seen 3 or more, or the fix adds machinery, run the `root-cause` cause pass)
- Create: `scripts/cause_check.py`, `scripts/test_cause_check.py`
- Modify: `scripts/runtime-scripts.list`, `scripts/test_deploy_runtime_helpers.py`, `scripts/test_sync_runtime_scripts.py` (deploy `cause_check.py` beside `plan_readiness.py`)
- Modify: `scripts/OUTCOME_CONTRACT.md` (a `cause_check.py` row)

- [x] write `root-cause/SKILL.md` with these parts:
  - front matter: name `root-cause`; triggers such as "root cause", "why does this keep happening", "5 whys", "cause check", "symptom or cause"
  - when to use: every framing step (backlog capture, investigate, plan authoring, review), and on direct request
  - first in the file, before any method text: the triggers T1-T4, so that a reader with no trigger stops there
  - the short path: with no trigger, the agent records only the five answers of the cause check, and the Why chain is one line; `none: mechanical change` is a valid Why chain. A single code defect with no trigger uses `systematic-debugging` alone
  - the Triggers line grammar and the Resolution line
  - the cause pass, which runs the root-cause method in this order:
    1. frame: expected versus observed behavior, and the surfaces
    2. history: `cause_check.py seen`, the earlier fixes on each surface (from `git log` and the matched rows and plans), and for each fix why it did not hold
    3. why table (see Terms); no fixed count of five; "the agent forgot" or "human error" is never a stop, the next why asks what made the error possible; for a single code defect, the backward trace in `systematic-debugging` supplies the rows
    4. self-made check
    5. options: at least two, one of which deletes the mechanism; the lean option tests; the Level of each option
    6. backward check: for each earlier occurrence found in step 2, would the chosen fix have prevented it? An option that fails this is not at cause level
  - the size limit: the cause pass output fits on one page; an unattended run that cannot finish within it treats the item as ask condition A2 (no cause with evidence), so the item is held rather than guessed
  - the ask conditions A1-A5 and the rule that only the operator's words fill `answer` and that an unattended run never writes it
  - the cause record: the fixed block of fields that backlog rows, investigate entries, and plan headers carry
  - Integration Points: one entry per skill whose method text this plan changes to call the cause check: receiving-review, learn, execute-plan, investigate, plans, maintenance, review-plan, review-agents, doing-code-review, systematic-debugging. `generalize`, `grill-with-docs`, and `done` get a pointer or an aligned restatement only, with no entry
  - Sources: credit the meiiie structured-root-cause-research-skill (MIT) and the 5-whys-skill (MIT) for the ideas taken; copy no text from them
- [x] write `root-cause/question-standard.md`: the question file format, the Question standard, and the Answered definition, loaded only when the agent writes a question
- [x] keep `SKILL.md` within the `skill_text_budget.py` single-read ceiling, and seed the caps for the new files with the script's seeding mode
- [x] write `cause_check.py seen --repo <dir> [--until <date>] [--exclude <path>]... <path>...`:
  - one `git -C <repo> log --diff-filter=A -p` pass over the backlog and plans directories
  - a header window of 12 lines, with exact path-token matching
  - prints `seen: N` (the maximum over the given paths) and the matching names
  - exit 0 on success; exit 3 on a git failure or a shallow clone
- [x] write `cause_check.py answered --repo <dir> <path>`: exit 0 when an answered question file lists the path, and exit 1 otherwise.
  - Parse the front matter with a small YAML subset: `for:` is a list, and `answer:` is one double-quoted scalar that may span lines.
  - Apply the placeholder rejection from Terms.
- [x] write `cause_check.py held --repo <dir>`: print every path named in the `for:` list of an unanswered question file, one per line.
- [x] write `cause_check.py lint-question <file>`. It exits 1 with one message per failure, in these cases:
  - a Question standard section is missing or out of order
  - the question line has more than 25 words
  - there are fewer than two or more than three options
  - a backticked term, or an identifier that matches `\b[A-Z]{1,3}[0-9]+\b`, appears with no `## Words used` entry
  - an identifier appears in the question line or the options
- [x] write `cause_check.py digest --repo <dir>`: for each unanswered question file, print the question line, the recommended option, the age in days, and the `for:` count. The output is never committed.
- [x] write `cause_check.py lean-check --repo <dir> --base <ref> --head <ref> --plan <path>`:
  - `--plan` is the base-side path. lean-check resolves a rename itself with `git diff -M --name-status -z <base> <head>`, and reads the header from the head-side file when one exists. It reads from `<base>` only for a pure delete; a delete plus add below the rename similarity counts as a delete. The header and Gate scope parsing live in `cause_check.py` only. It judges Gate scope on the base-side path, so a plan that the same landing moves to `completed/` is still checked.
  - It skips with exit 0 and prints `lean-check: skipped (<reason>)` when the plan is out of Gate scope, has no trigger `yes`, or does not say `Resolution: lean`.
  - Otherwise it exits 1 with the failing measure when any of these is true:
    - the diff adds a non-test file under `scripts/` or `agents/hooks/`
    - the net non-test added minus removed line count on harness surfaces is above zero
    - the diff changes a harness path that is not in the plan's `Surface:` or `Files:` lines
  - It exits 3 on a tool error.
- [x] write RED then GREEN tests on a temp `git init` repo with a configured identity and backdated commits (`GIT_COMMITTER_DATE`):
  - **`seen`:**
    - a header mention counts, and a body-only mention does not
    - a deleted row counts
    - an item outside the window does not count
    - an excluded path does not count
    - a prefix collision (`x.py` vs `x.pyc`) does not count
    - an unrelated path gives `seen: 0`
    - a shallow clone (made with `git clone --depth 1 file://...`) gives exit 3
  - **`answered`:** each placeholder fails, a quoted multi-line answer passes, and a path missing from `for:` fails
  - **`held`:** it lists exactly the paths of unanswered files
  - **`lint-question`:**
    - the README worked example passes
    - each failure case above fails with its message
  - **`lean-check`:**
    - a net-negative diff passes
    - a diff with one new non-test script fails
    - a net-positive skill diff fails
    - test-file growth alone passes
    - a harness path outside the plan's surfaces fails
    - an untriggered plan, an operator-resolved plan, and an out-of-scope plan each skip
- [x] Verify:
  - on this repo, `cause_check.py seen --repo . scripts/plan_readiness.py` prints a number of 3 or more that equals a manual `git log` plus header grep
  - `cause_check.py seen --repo . agents/skills/tdd-guide/SKILL.md` prints a number below 3
  - a realistic sample run (not committed; the record goes under `{tmp_dir}`), by a fresh subagent that gets only the skill and the input: the backlog row `docs/history/backlog/2026-11-22-oneshot-automation-silent-pre-fire-drop.md` as of commit `acfed3d11` (`git show acfed3d11:<path>`), with the repository history up to that commit. The criteria are structural and name no expected cause. The run passes when its output has all of these:
    - the earlier fixes on the row's surfaces, each with a reason it did not hold
    - a why table with at least two branches, each with its disproving observation and the result of checking it
    - every link marked observed or inferred; the row's own per-id mapping (4 of 19 carriers vanished, matched by count and timing to enumerate-then-delete sweeps) stays marked inferred, as the row labels it
    - a self-made answer with a cited fact
    - a delete option
    - a backward check against at least one earlier fix
  - a second fresh subagent, which has not seen the skill edits, reads the first run's output and the routed fix (a dropped-carrier disposition arm, twin id recording, a clearance sentence) and records whether the chosen option is at a deeper level than the routed fix
  - when a criterion fails, change the skill text once and run again; if it still fails, report the result to the operator rather than tuning the text further
  - a negative control: a short-path run on a one-surface `tdd-guide` change with Seen 0 records only the five answers, in 10 lines or fewer

### Task 2: Meta freeze in the Machinery admission protocol

**Files:**
- Modify: `AGENTS.md` (the "Machinery admission protocol" section)
- Modify: `agents/skills/review-plan/SKILL.md` (the readiness bullet "machinery ... added with no witness"), `agents/skills/investigate/SKILL.md` (the Stage 3 machinery admission line), `agents/skills/plans/plan-format.md` (the witness clause of the `simplicity` force tag)

- [x] rewrite the incident, warning-only, and fewer-blockers bullets into one consistent rule:
  - new machinery needs a witness: an incident from a project other than this repository, or an answered question file that approves it
  - an incident inside the harness alone never qualifies
  - the operator's answer counts as the explicit approval of net growth
  - existing machinery is grandfathered
- [x] add "Delete before hardening": a fix to harness machinery runs the cause pass and prefers a lean option; it adds machinery only when an operator answer or a consumer incident requires it
- [x] add one pointer: the cause check, the cause pass, and the Question standard live in the `root-cause` skill
- [x] in the three peer files, replace their own witness definition with a pointer to AGENTS.md
- [x] Verify:
  - the sentence "No incident, no blocking gate" is gone from `AGENTS.md`
  - the new witness rule is inside the section
  - each of the three peer bullets carries the pointer and no witness list of its own

### Task 3: Question files and the readiness rule

**Files:**
- Create: `docs/history/questions/README.md`:
  - an `enabled:` date set to the landing date
  - a format pointer to the `root-cause` skill
  - the lifecycle
  - one worked example that passes `lint-question`
- Keep: `docs/history/questions/2026-11-22-root-cause-gate.md` (already written to the Question standard during authoring; `lint-question` must pass on it)
- Modify: `scripts/plan_readiness.py` (docstring and rule), `scripts/test_plan_readiness.py`, `scripts/test_execute_plan_worktree_bootstrap.py`
- Modify: `agents/skills/plans/plan-format.md`:
  - the header template gets `Surface:`, `Fix level:`, `Triggers:`, `Resolution:`, and the resolution's own lines
  - the metadata-retrofit sentence names Task 9 as the one sanctioned sweep
- Modify: `agents/skills/plans/plan-lifecycle.md` (every existing archive arm does three things):
  - removes the plan from its question file's `for:` list
  - deletes the file when the list is empty
  - records the resolution, the answer, and the deciding commit in the archived plan

- [x] migrate the shared test PLAN fixtures:
  - all four Triggers `no`
  - a Surface that matches no history
  - the fixture repo is a temp `git init`
  - every existing test stays green
- [x] write RED then GREEN tests for each refusal, in this check order: Gate scope, then the header lines (read from the plan charter), then the Triggers grammar, then the computed T1, then the resolution. All of these run before the review-record stage, so an unreviewed plan whose trigger fired and that has no valid resolution reports `needs-operator:`, not "no plan review round".
  - **Header refusals:**
    - a missing header line
    - a malformed Triggers or Resolution line
  - **Trigger refusals:**
    - the computed T1 fires while `Triggers:` says `T1 no`
    - T1 is computed over `Surface:` plus the `Files:` paths, so a path that appears only in `Files:` counts
  - **Lean refusals:** `Resolution: lean` with any of these:
    - T2 `yes`
    - no `Cause evidence:` line
    - a `Cause evidence:` path that does not exist, or a commit that does not resolve
    - no `Lean claim:` line
  - **Operator refusals:**
    - `Resolution: operator` with no decision file, or with a file that does not exist
    - a `for:` list that lacks the plan
    - each placeholder answer
  - **Passes:**
    - a valid lean resolution passes
    - an answered file passes (readiness calls `cause_check.answered`)
    - a plan with no fired trigger passes with `Resolution: lean` and the `Cause evidence:` value `none: no trigger`
    - a grandfathered plan passes without headers: first committed before `enabled:` and with no `Triggers:` line
    - a plan committed before `enabled:` that carries a `Triggers:` line is checked
    - a repo without the README passes
    - a plan that passed stays passing on resume after new rows are added (T1 uses `--until`)
- [x] every resolution refusal prints `not ready: needs-operator: <question file or reason>` and exits 1, with the last line `OUTCOME: fail`; a `cause_check` tool error gives exit 3
- [x] `--pre-round` also runs the rule
- [x] `plan_readiness.py` imports the header and Gate scope parser from `cause_check.py` (its functions `plan_header` and `in_gate_scope`); it holds no parser of its own
- [x] Verify:
  - `python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-22-root-cause-gate.md` passes
  - a temp copy of this plan and its question file, differing only in `answer: ""`, fails with exactly `needs-operator:` and the question file path
  - `cause_check.py lint-question docs/history/questions/2026-11-22-root-cause-gate.md` passes

### Task 4: Landing lean check

**Files:**
- Modify: `scripts/land_squash.sh`, `scripts/test_land_squash.py`
- Modify: `scripts/OUTCOME_CONTRACT.md` (the new `land_squash.sh` refusal)
- Modify: `agents/skills/done/SKILL.md` (its landing step calls `land_squash.sh`; it gets the A5 duty below)

- [x] after the squash, the rebase, and the tests, and before the fast-forward:
  - set `<base>` to `git -C "$WT" merge-base "$BASE" HEAD` (the script's `--base` branch, default `main`) and `<head>` to the squashed tip
  - list plans with `git -C "$WT" diff --name-status -M -z <base> <head> -- docs/history/plans/`; keep each top-level plan path that is added, changed, deleted, or renamed, and use the base-side path of a rename
  - before the loop, refuse with `usage_error` (exit 3) when `$SCRIPT_DIR/cause_check.py` does not exist, where `$SCRIPT_DIR` is the directory of `land_squash.sh`
  - compute `<base>` again on each rebase retry
  - for each plan, capture the exit code explicitly (the script runs without `-e`) and run `python3 "$SCRIPT_DIR/cause_check.py" lean-check --repo "$WT" --base <base> --head <head> --plan <path>`; Gate scope reads `docs/history/questions/README.md` from `<head>`
- [x] map the exit codes:
  - 0: land as before
  - 1: print `needs-operator: lean-check <plan> <measure>`, keep the branch, do not merge, and exit 1 through `stop()`, so exactly one `OUTCOME: fail` line is printed
  - 3, or any other code (for example 2 or 127): refuse the landing through `usage_error` (exit 3), not through the exit-1 `stop()` helper
  - neither refusal enters the rebase retry
  - `land_squash.sh` writes no files
- [x] A5 duty, in the calling skill:
  - on `needs-operator: lean-check`, the agent writes or extends the surface's question file under ask condition A5, with the measured values in `## What I tried`
  - it runs `lint-question` on the file
  - it lands the file alone on a `q/<slug>-<date>-<n>` branch through `land_squash.sh`, with a fresh `<n>` for each attempt; that branch carries no plan, so the lean check skips
  - after the operator answers, it switches the plan to `Resolution: operator` and lands again
- [x] RED then GREEN tests:
  - a lean plan with a net-negative diff lands
  - a lean plan with a new script is refused, and the branch stays
  - an operator-resolved plan with growth lands
  - a branch with no plan lands as before
  - a `cause_check.py` tool error refuses with exit 3 and no retry
  - a lean plan that the same landing moves to `completed/` is still checked and refused when its diff grows the harness
  - a deleted plan is read from the base side
  - a plan moved to `completed/` whose header also changed in the move is judged by its head-side header
  - a missing `cause_check.py` refuses with exit 3 before any merge
- [x] Verify: these tests pass, and the existing `test_land_squash.py` cases stay green

### Task 5: Backlog capture records the cause check

**Files:**
- Modify: `agents/skills/receiving-review/SKILL.md` (Backlog capture: item front matter and body)
- Modify: `agents/skills/learn/step-1-extract.md` (steps 1.8 and 1.9 and the recurrence route point to receiving-review)
- Modify: `agents/skills/execute-plan/archive-and-cleanup.md` (the follow-up conversion points to the same item shape)

- [x] change the item shape:
  - front matter adds `seen:` and `level:`
  - the body adds "Why it keeps happening" (the why chain)
  - `reason:` names the deciding fact
  - `where:` stays in the header, so later Seen counts find the row
- [x] when Seen is 3 or more, do not file a new symptom row: append a dated Recurrence entry to the open row for that surface, or file one row at cause level when there is no open row. Investigate's cause pass decides later whether the operator must be asked.
- [x] Verify: the rule text exists once, in receiving-review, and learn and execute-plan point to it

### Task 6: Investigate and plan authoring run the cause pass

**Files:**
- Modify: `agents/skills/investigate/SKILL.md`:
  - Stage 2 runs the cause pass when a trigger fires
  - the entry carries the cause check and the resolution
  - a fired trigger never produces an exec-lane entry: it produces a plan-lane entry with a lean resolution, or a question file plus a `needs-operator` skip under an ask condition
- Modify: `agents/skills/plans/phase-1-requirements.md`:
  - add a "Problem framing" paragraph before the scope-extension hard gate: run the cause check, then the cause pass when a trigger fires, and choose the lean option or ask
  - add a Cause check and Resolution slot to the Step 1.4 confirmation block
  - repoint the omit-extension and best-supported-option sentences: a cause-level finding is never an `omit-extension`, a lean cause fix within the scope bound is in scope, and the maintenance arm never defaults an ask condition
- Modify: `agents/skills/plans/integration-points.md`, `agents/skills/grill-with-docs/SKILL.md` (align their restatements of the maintenance default arm)
- Modify: `agents/skills/maintenance/template-authoring.md`:
  - exclude ask conditions from "accept all recommended options"
  - an ask condition in an unattended authoring run writes the question file, runs `lint-question` on it, adds the item to its `for:` list, and ends the run with no plan

- [x] add Problem framing and the cause pass as named above. Interactive asks in chat also follow the Question standard, so the chat question reads the same as a question file.
- [x] change the scope-extension gate: a lean cause fix becomes plan scope, and a cause fix outside the scope bound becomes an operator question
- [x] change the maintenance arm and its restatements as named above, and keep the default arm for decisions that are not ask conditions
- [x] Verify:
  - pinned new sentences exist in each file
  - each remaining "best-supported in-scope option" sentence excludes ask conditions

### Task 7: Review checks cause versus symptom

**Files:**
- Modify: `agents/skills/review-plan/SKILL.md`:
  - Step 1 inputs: the origin row, the investigate entry, the `cause_check.py seen` output, the cause evidence, and the question file
  - new readiness blocker: "a trigger fired, and the plan has neither a lean resolution that the reviewer accepts nor an answered operator decision"
  - dispute rule: a reviewer who disputes the cause or the lean claim sends the plan back for one more cause pass; a second dispute is ask condition A4
- Modify: `agents/skills/review-agents/architecture.md` (pattern `architecture#symptom-vs-cause`). The reviewer asks:
  - Is this the cause or a symptom?
  - Was this fixed before?
  - Does it add machinery to fix machinery?
  - Does the cause evidence support the chain?
  - Does the lean option really avoid growth?
  - Which family?
- Modify: `agents/skills/doing-code-review/SKILL.md` (when the diff closes a backlog row or executes a plan, pass the same inputs to the design-simplicity worker)

- [x] add the inputs, the pattern, the blocker, and the dispute rule; add no new worker
- [x] Verify: `rg -n 'symptom-vs-cause' agents/skills` shows the pattern and its two consumers

### Task 8: Maintenance holds only real questions and keeps the rest autonomous

**Files:**
- Modify: `agents/skills/maintenance/survey-arms.md`:
  - a new held filter, before the coverage arm, removes held plans and rows from the candidate sets, using `cause_check.py held`
  - the certification arm also removes every plan whose readiness run printed `needs-operator:`, so D1 cannot pick it again
  - the turn output includes the `cause_check.py digest` view
- Modify: `agents/skills/maintenance/decisions.md`:
  - the user-only list adds "an ask condition from the cause pass"
  - D1 and D2 select only from the filtered candidate sets
  - lean-resolved work stays autonomous
- Modify: `agents/skills/maintenance/failure-cap.md` and `agents/skills/maintenance/state-file.md`:
  - A child that ends by writing or extending a question file records `outcome_reason: needs-operator`.
  - Its `outcome` uses the existing enum value of the covered stand-down.
  - The failure-cap counting rule names `needs-operator` beside the covered stand-down, so the child gets no failure credit and no progress credit.
- Modify: `agents/skills/execute-plan/run-setup.md` (the `--pre-round` readiness step) and `agents/skills/plans/plan-quality-gate.md` (the readiness check): on `needs-operator:`, stop and report the question file; never start a review round to clear it.
- Modify: `agents/skills/maintenance/template-execution.md`: a `needs-operator:` refusal in the PRE-STEP or at landing stands down the same way and runs no review round.
- Modify: `scripts/test_maintenance_d17_continuation_scenarios.py`, `scripts/test_execute_plan_referral_contract.py` (update any text pins that the edits move)

- [x] add the held filter, the certification removal, the digest, the user-only entry, the D1 and D2 note, the `outcome_reason`, and the stand-down
- [x] add a scenario that runs five turns with one lean-resolved plan, one plan held by an unanswered question file, and one plan held only by a `needs-operator:` refusal that no question file names:
  - D1 never picks either held plan
  - `consecutive_failures` stays 0
  - the lean-resolved plan is dispatched
- [x] Verify:
  - the scenario passes
  - `rg -n 'needs-operator' agents/skills/maintenance` shows survey-arms, decisions, failure-cap, and template-execution

### Task 9: Apply the gate to open plans

**Files:**
- Modify: each top-level plan under `docs/history/plans/` that meets all of these, except this plan:
  - it has `Executed: no`
  - it has at least one unticked checkbox
  - it has no `exec/<slug>` or `plan/<slug>` branch (slug = the file stem without its date)
  - Add the header lines; this opts the plan into the gate.
- Create or extend: one question file per surface where an ask condition holds

- [x] list the in-scope plans at execution time and record the list in the task commit message; leave the other plans grandfathered and untouched
- [x] for each listed plan:
  - run the cause check, and the cause pass when a trigger fires
  - add the header lines with a lean resolution when a lean option exists
  - otherwise, add the plan to the surface's question file and run `lint-question` on it
- [x] tell the operator how many plans resolved lean and how many question files are open, with the `digest` view
- [x] Verify: for each listed plan, `python3 scripts/plan_readiness.py --pre-round <plan>` either passes or fails with `needs-operator:`, and the counts match the list in the commit message

## Review Scope

- **Tier 1 (blocking):**
  - `scripts/cause_check.py`, `scripts/plan_readiness.py`, `scripts/land_squash.sh`, and every test file named in Tasks 1, 3, 4 and 8
  - `scripts/runtime-scripts.list`, `scripts/OUTCOME_CONTRACT.md`, and `scripts/skill_text_budget_caps.json`
  - `AGENTS.md`, the Machinery admission protocol section
  - the `root-cause` skill (`SKILL.md`, `question-standard.md`, and `LICENSE.txt`)
  - `docs/history/questions/README.md` and this plan's question file
  - the maintenance changes in `survey-arms.md`, `decisions.md`, `failure-cap.md`, `state-file.md`, `template-execution.md`, and `template-authoring.md`
- **Tier 2 (consistency):**
  - every other `agents/skills/` file named in a task's `Files:` line: generalize, systematic-debugging, done, receiving-review, learn, execute-plan (`archive-and-cleanup.md`, `run-setup.md`), investigate, plans (`plan-format.md`, `plan-lifecycle.md`, `phase-1-requirements.md`, `integration-points.md`, `plan-quality-gate.md`), grill-with-docs, review-plan, review-agents, and doing-code-review
  - the Task 9 header additions and question files
  - the `README.md` catalog row

## Post-Completion

- The operator answers the open question files from Task 9, using the `digest` view. Maintenance resumes held work only after an answer.
- On 2026-12-22, review the effect:
  - Compare the weekly `backlog:` and `plans:` commit counts and the open row count with this week's.
  - Count the lean resolutions, the questions, and the landing lean-check refusals.
  - If the inflow did not fall, re-open the eagle-view levers: an inflow cap and an outward metric.
  - If the readiness rule caught nothing real, demote it to warning-only.
  - If questions are more than about two a day, tighten the cause pass before loosening the ask conditions.

## Disposition of question file

- Question file: docs/history/questions/2026-11-22-root-cause-gate.md
- Resolution: lean (header); the operator's answer approved the machinery admission and the meta freeze ("Approved: plan the root-cause gate with the meta freeze. Blocking now; Consumer or operator; docs/history/questions/; 3 in 60 days.")
- Deciding commit: a637b4ac1 (the plan landed with the approved gate); the `for:` list held only this plan, and the file is deleted in this archive commit.
