# Plan: Check the Archive Duties That Only Exist as Prose

Backlog origins (scope of record):
- `docs/history/backlog/2026-12-13-question-file-closeout-prose-only-no-stale-for-check.md`
- `docs/history/backlog/2026-12-13-plan-archive-arm-accepts-unchecked-boxes.md`
Driving force: code-quality
Surface: scripts/cause_check.py, scripts/test_cause_check.py, agents/skills/plans/plan-lifecycle.md, agents/skills/execute-plan/archive-and-cleanup.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Plan review record: `.ai-playbook/reviews/2026-12-13-plan-review-archive-gates-prose-duties-no-check-r*.md`
Execution budget: 2.5h total, largest task 1h
Executed: yes (3e37ad3a4)

## Terms

- Archive arm: a lifecycle path that moves a finished plan into `docs/history/plans/completed/` (completed or superseded) or `docs/history/plans/rejected/` (rejected).
- Question file: a file under `docs/history/questions/` that holds an operator question and, once answered, the answer. Its `for:` list names the plans and backlog rows the answer governs.
- Closeout duty: the step in `agents/skills/plans/plan-lifecycle.md` that removes the plan from its question file's `for:` list and appends a `## Disposition of question file` section to the archived plan.
- Stale entry: a `for:` entry whose plan path no longer exists at that path because the plan was archived by a move.
- Digest: the `digest` command of `scripts/cause_check.py`, which the maintenance survey and the answer skill read.
- Unchecked-box waiver: a plan line, one per unchecked box, that lets a completed plan keep that box and points at the evidence for it. Its form is given in Task 1.
- Admission witness: the incident or operator answer that justifies new machinery under the Machinery admission protocol in `AGENTS.md`.
- Refusal class: one kind of problem that makes the archive step stop.

## Why

Two archive duties exist only as sentences, so an archive that never reads them passes every check: four archives skipped the question-file closeout, and one completed plan sits in `completed/` with all five task boxes unchecked.

## Gist & Examples

TLDR: Add one script command that checks the archive duties and one digest report line for stale `for:` entries, code-quality because a prose-only duty has already failed five times.

Before: a plan is archived with its path still in a question file's `for:` list, or with `- [ ]` boxes left, and nothing fails. After: the archive step runs `python3 scripts/cause_check.py archive-check --repo . --arm completed <plan-path>` before the archive move and stops on a non-zero exit. The command prints one line per problem, for example `archive-check: unchecked boxes: 5`. The digest also prints `stale for: entries: N`, so a skipped closeout shows up at the next survey. The stale entries that exist today (34 entries in 24 answered question files) are removed once, so the digest prints no stale line in normal use.

## Outcome

Archive duties that today live only as prose get one mechanical check at the place where the archive commit is made.

- A completed plan with an unchecked box and no waiver line for it is refused when the archive step runs the check.
- A plan archived while a question file still lists its path is refused by the check, and a moved-away entry shows up in the digest if the step was skipped.
- A completed or superseded plan without a `## Disposition of question file` section is refused when the archive step runs the check.
- A plan with an unclosed code fence is refused in every arm, because an open fence would hide later boxes and waivers.
- The unchecked-box and disposition checks depend on the archive step being followed; the digest line is the only independent backstop, and it covers stale entries only.

Gate delta: adds one `cause_check.py` subcommand (`archive-check`) with four refusal classes (unchecked box without a waiver, missing disposition section, plan still listed in a question file, unclosed code fence in every arm), one waiver line form, one digest report line, and five prose changes: one sentence in the closeout bullet of `plan-lifecycle.md`, and in `archive-and-cleanup.md` one replaced sentence, one receipt-paragraph clause, one resume clause and one reworded checklist item; a waiver line is one more allowed pre-move body edit of the archived plan, appended to its disposition section. Removes the execute-plan sentence "Stop if any task checkbox remains unchecked" and the "deferred items carrying their recorded disposition" wording, which the check now covers; adds no hook, schema field, ledger, second validator or dispatch pause. Blocking from day one is justified under the admission rule because the operator answer below approves net growth and the prose pointer added on 2026-11-24 already failed twice. The addition is small priced net growth.

Follow-up disposition: none expected. A viable lead found while executing (for example a third prose-only archive duty) is filed as a backlog row with a ready prompt; a rejected lead is recorded in the archived plan's disposition with its evidence.

## Assumptions

- The two origin rows share one mechanism, an archive duty written only as prose; basis: both rows and `agents/skills/plans/plan-lifecycle.md` lines 5 and 10.
- The investigate entry's `deferred/` target is dropped: a deferred plan is revivable and is not an archive arm, so a `for:` entry naming it is live; basis: `agents/skills/plans/plan-lifecycle.md` lists only the completed, superseded and rejected arms.
- A superseded or rejected plan may keep unchecked boxes, so the box check runs only for `--arm completed`; a rejected plan keeps its body verbatim, so the disposition check skips `--arm rejected`; basis: `agents/skills/plans/plan-lifecycle.md` lines 8, 9 and 12.
- A `for:` entry whose target is missing everywhere is not reported, because an unanswered question file may list an anticipated plan path; the check also ignores other plans' entries; basis: `agents/skills/plans/plan-lifecycle.md` line 10.
- The stale scan reads open and answered question files (`question_files`), because all 34 stale entries found by a read-only probe sit in answered files, across 24 files; entries already in archived form (`plans/completed/...`) are deliberate citations and stay, so the digest covers moved-away entries only; Task 2 clears them so the digest prints no stale line in normal use.
- The digest does not scan old archived plans for a missing disposition section: most of the roughly 900 completed plans predate the duty. Only `archive-check` reads that section, for the plan being archived.
- The argument must be a direct child of `docs/history/plans/`, a path the script hardcodes as it already does for the questions folder; an archived or deferred plan path is a tool error.
- Question files are text-scanned for the plan's paths in their front matter block, so a plan listed only in a malformed or wrapped list is still refused.
- The three checks live in `scripts/cause_check.py`, not `scripts/plan_readiness.py`: they share its question-file parsing, and `plan_readiness.py` judges readiness for execution, not archive.
- A completed plan keeping an unchecked box needs a waiver line, and the waiver replaces the "deferred items carrying their recorded disposition" wording in the Phase 4 success checklist; basis: `agents/skills/execute-plan/archive-and-cleanup.md` success checklist item 1.
- The root-cause gate applies: a fix of this kind was filed 10 times in 60 days across the four surfaces with both origins excluded (T1 yes), and a validator is machinery (T2 yes); basis: the `cause_check.py seen` command in Validation Commands and `agents/skills/root-cause/SKILL.md`.
- The standing decision file approves net growth and lists this plan in its `for:` list; basis: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`.
- Admission witnesses, per check: the closeout and stale-entry checks rest on four archives that skipped the closeout (paths in the first origin row); the box check rests on one archive with five unchecked boxes (the second origin row). Expected catch frequency: every archive that skips either duty; the 2026-11-24 prose pointer already failed on two later archives. False-positive cost: one printed line and, for a kept box, one waiver line. Review date 2027-01-31: count waiver lines and `archive-check` mentions in archive commit messages; delete the command if neither shows a catch.
- Downstream docs `agents/skills/plans/integration-points.md`, `agents/skills/answer/SKILL.md` and `docs/maintenance/glossary.md` describe the closeout duty, not how it is enforced, so they stay unchanged; the answer skill's digest view needs no new routing because a stale line is fixed by the closeout edit it names.
Decision points requiring a grill: none remain.

## Standing constraints

- Add no hook, no second validator script and no ledger. The check lives in `scripts/cause_check.py` beside `digest`.
- Keep each prose change to one sentence per site and delete the sentence the script replaces. Keep every skill file under its blocking byte cap (`scripts/skill_text_budget.py --check`).
- Print one line per problem, exit 1 on any problem and 0 otherwise, and end with the `OUTCOME:` line the other subcommands print (`scripts/OUTCOME_CONTRACT.md`).
- No flag or environment switch skips the check; a refusal other than the box check is fixed by the closeout edit its line names, then the check is re-run.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: each problem class is detected on a fixture and not on its clean twin, for every arm.
- Simplicity: one subcommand and one digest line, no new file besides tests.
- Maintainability: the prose sites name the command instead of restating its rules.

**Done when:**
- The new tests, the skill text budget check, the em-dash scan and the public-hygiene scan pass.
- Both archive paths name `archive-check` and the digest prints no stale line on the current tree.

**Ship when:**
- none.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/cause_check.py` (Task 1)
- `docs/history/questions/answered/*.md` (Task 2; only the files the digest lists)
- `agents/skills/plans/plan-lifecycle.md` (Task 3)
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 3)

**Tests:**
- `scripts/test_cause_check.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/integration-points.md`, `agents/skills/answer/SKILL.md`, `docs/maintenance/glossary.md` (review-only); they describe the duty, not its enforcement.
- Plans already in `completed/` that have unchecked boxes or no disposition section; the check runs at archive time only.
- A skill-gate hook that blocks `git mv` into `completed/`; a second enforcement layer is rejected in the origin investigation.

## Validation Commands

```bash
scripts/py_guard.sh python3 -m unittest scripts.test_cause_check
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
# guard: fails only between Task 1 and Task 2
out=$(scripts/py_guard.sh python3 scripts/cause_check.py digest --repo .) && printf '%s\n' "$out" | tail -1 | grep -qx 'OUTCOME: pass' && ! printf '%s\n' "$out" | grep -q '^stale for: entries'
grep -q 'cause_check.py archive-check' agents/skills/plans/plan-lifecycle.md
grep -q 'cause_check.py archive-check' agents/skills/execute-plan/archive-and-cleanup.md
grep -q 'Unchecked-box waiver: <box text>; exercised:' agents/skills/execute-plan/archive-and-cleanup.md
test -f agents/skills/execute-plan/archive-and-cleanup.md && ! grep -q 'Stop if any task checkbox remains unchecked' agents/skills/execute-plan/archive-and-cleanup.md
test -f agents/skills/execute-plan/archive-and-cleanup.md && ! grep -q 'deferred items carrying their recorded disposition' agents/skills/execute-plan/archive-and-cleanup.md
python3 -c "t=open('agents/skills/execute-plan/archive-and-cleanup.md').read(); a=t.index('cause_check.py archive-check'); assert t.index('Question-file closeout duty')<a<t.index('git mv', a)"
scripts/py_guard.sh python3 scripts/cause_check.py seen --repo . --until 2026-12-13 --exclude docs/history/backlog/2026-12-13-question-file-closeout-prose-only-no-stale-for-check.md --exclude docs/history/backlog/2026-12-13-plan-archive-arm-accepts-unchecked-boxes.md --exclude docs/history/plans/2026-12-13-archive-gates-prose-duties-no-check.md agents/skills/plans/plan-lifecycle.md agents/skills/execute-plan/archive-and-cleanup.md scripts/cause_check.py
```

### Task 1: Add `archive-check` and the stale-entry digest line

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/cause_check.py`
- `scripts/test_cause_check.py`

Primary class anchors:
- `cmd_digest` in `scripts/cause_check.py`
- `cmd_archive_check` in `scripts/cause_check.py` *(new)*

Rules the command follows:

- **Argument:** the live plan path, run before `git mv`. It is normalized against `--repo` and must be a direct child `.md` file of `docs/history/plans/`; anything else (outside the repo, missing, not `.md`, under `completed/`, `rejected/` or `deferred/`) is exit 3 with a message naming the cause and `OUTCOME: tool_error`. An unknown `--arm` is also exit 3. The command first checks that `--repo` is a git repository (`git rev-parse --git-dir`); a git or repo failure there is exit 3. After that check, any lookup that finds nothing waives nothing.
- **Matching:** the plan's live path and its `completed/` and `rejected/` forms are searched as text in the `for:` region of every question file, open or answered (the `for:` line and its continuation lines up to the next top-level key, within the front matter block or the first 60 lines when it never closes), so malformed or wrapped lists are covered while `answer:` and `asked:` text is ignored. The command scans through `_scan_folder`, not `question_files`, so files with broken front matter are included; only the digest uses `question_files`. A hit is `still listed in <question file>`. Other plans' entries, including anticipated paths, never match. The pre-archive check refuses the archived form of this plan because the closeout removes every entry of the plan; the digest keeps archived forms of plans already archived.
- **Box:** a list item marked `-`, `*` or `1.` with an empty box, at any indent, outside fenced code (three or more backticks or tildes) and outside `## Disposition` sections. Its text is the rest of the line with a trailing `[class: ...]` tag and spaces removed.
- **Waiver:** a line outside fenced code that starts at column 0 with `Unchecked-box waiver:`, split on the first `; exercised:`. The start field equals a box's text, or is a prefix of at least 12 characters that matches exactly one still-unwaived box; each waiver is used once, in order. The where-field is the whole trimmed remainder and must be either a repo-relative path (no absolute path, no `..`, no leading `-`) that is exactly equal to one entry of `git ls-files -z`, so a glob, a directory or a pathspec never matches, or a full match of `[0-9a-f]{7,40}` that `git rev-parse --verify --quiet <id>^{commit}` resolves (an ambiguous short id waives nothing). Git runs with an argument list, no shell, and without `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE`. Trailing text, an empty field, an angle-bracket stub, `n/a`, `none` or `tbd` waives nothing.
- **Output:** one line per problem, in the forms `archive-check: unchecked boxes: N`, `archive-check: missing disposition section` and `archive-check: still listed in <question file>`.
- **Digest:** the stale scan reads `question_files` (open and answered) and prints `stale for: entries: N` plus one line per entry only when N is above 0, like the digest's other optional sections; it still returns 0 with `OUTCOME: pass`. An entry is stale when its live path is missing and a `completed/` or `rejected/` copy exists; `deferred/` does not count.

- [x] `cmd_digest` delivers the stale line: given one question file in the open folder and one in `answered/`, each listing a moved-away plan (one with only a `completed/` copy, one with only a `rejected/` copy), and one file listing two stale entries, expects `stale for: entries: 4` and one line per entry; given entries that name a live plan, a plan with only a `deferred/` copy, a path missing everywhere, another plan, or an archived-form path, expects no stale line at all [class: IMPLEMENTATION_REQUIRED]
- [x] `cmd_archive_check` delivers the box check: given `--arm completed` and a plan with two unchecked boxes and no waiver, expects exit 1 and `unchecked boxes: 2`; given a waiver for one box, expects `unchecked boxes: 1`; given two boxes with a shared prefix and one waiver whose prefix matches both, expects that waiver waives nothing; given two identical waivers for two same-text boxes, expects exit 0; given a waiver with an empty field, a stub, `n/a`, a where-field naming nothing tracked, a gitignored file, a `../` path, a glob such as `docs/*`, a tracked directory, a leading-dash name, a tree id, an unknown 40-hex id, trailing text, a waiver inside a fence, or a bullet-prefixed quote of the form, expects no waiver; given a real commit id (temp git repo) or a tracked path, expects the waiver to count; given an 11-character unique prefix, expects no waiver, and given a 12-character unique prefix, expects a waiver; given a line with a second `; exercised:` in the where-field, expects no waiver; given a waiver inside a `## Disposition` section with a real where-field, expects it to waive; given boxes only inside a code fence or a disposition section, or a line that begins with a backtick, expects exit 0; given a nested, indented or numbered box, expects it counted; given `--arm superseded` or `--arm rejected` with unchecked boxes, expects exit 0 [class: IMPLEMENTATION_REQUIRED]
- [x] `cmd_archive_check` delivers the closeout witnesses: given `--arm completed` or `--arm superseded` and no `## Disposition of question file` section (or the heading only inside a fence), expects exit 1 and `missing disposition section`; given `--arm rejected`, expects no section requirement; given a question file, open or answered, that still lists the plan's live, `completed/` or `rejected/` form, expects exit 1 and `still listed in <question file>`; given a question file with broken front matter or a wrapped flow list that names the plan, expects the same refusal; given a question file whose `answer:` text quotes the plan's path but whose `for:` does not list it, expects exit 0; given an unanswered file that lists a different plan or an anticipated path, expects exit 0 [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an argument outside the repo, a missing file, a non-`.md` file, a path under `completed/` or `deferred/`, or an unknown `--arm`, expects exit 3, `OUTCOME: tool_error` and a message naming the cause and not argparse's `invalid choice`; a control fixture with a valid plan, a valid arm and no problems expects exit 0 [class: IMPLEMENTATION_REQUIRED]
- [x] Each test asserts the exact exit code, the final `OUTCOME:` line and the problem line text. Show RED against a stub handler that exits 0 with only the `OUTCOME:` line, so each refusal test fails on its missing line and each clean twin passes for the right reason; then GREEN after the change [class: REPOSITORY_TEST]
- [x] Add `archive-check` and the stale line to the module docstring of `scripts/cause_check.py` [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `scripts: check the archive duties that were prose only`

### Task 2: Clear the existing stale entries

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/history/questions/answered/*.md` (only the files the digest lists, 24 at planning time)

- [x] Remove the stale entries with a scratch script under `{tmp_dir}` (not committed) that takes the digest's list and rewrites only the `for:` lists, in block or flow form; keep every anticipated path, every entry of another plan and every archived-form entry. A list left empty is written as `for: []` and its file stays in `answered/` (the keep arm) [class: IMPLEMENTATION_REQUIRED]
- [x] Verify before committing: the parsed `for:` lists differ from the old ones by exactly the digest's stale entries, every other front matter value and every body byte is unchanged, `git diff` adds no line outside `for:` lines, and the digest line of Validation Commands now passes while its stale check failed right after Task 1 on the same tree [class: REPOSITORY_TEST]
- [x] Land this task promptly after rebasing, because other branches edit the same shared files [class: REPOSITORY_TEST]
- [x] Commit: `docs: remove stale for entries left by skipped closeouts`

### Task 3: Name the check at both archive paths

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/plan-lifecycle.md`
- `agents/skills/execute-plan/archive-and-cleanup.md`

- [x] In the question-file closeout bullet of `plan-lifecycle.md` (the one all three arms read), add one sentence: after the closeout edits are staged and before the archive move, run `python3 scripts/cause_check.py archive-check --repo . --arm <completed|superseded|rejected> <plan-path>` (repo copy first, then the deployed copy); exit 1 means fix the printed lines and re-run once; exit 3, a missing script or no final `OUTCOME:` line is a tool error that stops the archive with no pass; an unattended run parks with the printed lines after one re-run; a waiver line goes in the plan's disposition section before the move, as a third allowed body edit beside the two kinds the completion bullet lists [class: IMPLEMENTATION_REQUIRED]
- [x] In `archive-and-cleanup.md` Phase 4, replace "Stop if any task checkbox remains unchecked." with the same call placed right after the closeout sentence and before `git mv`; on re-entry with the plan already moved, run `git mv` back first; in the `pre_archive_receipt` paragraph add that a plan edit made after the receipt exists (a closeout fix, a waiver line or a fix after a failed check) re-captures its `plan_digest` before the commit is requested; in success checklist item 1 replace "deferred items carrying their recorded disposition" with "an unchecked box carrying its `Unchecked-box waiver: <box text>; exercised: <repo path or commit>` line" [class: IMPLEMENTATION_REQUIRED]
- [x] Run the per-file needles and the order check in Validation Commands and expect each RED before this task and GREEN after it; run the other validation commands and check each changed file [class: REPOSITORY_TEST]
- [x] Commit: `docs: name archive-check at both archive paths`

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-13-question-file-closeout-prose-only-no-stale-for-check.md`: fixed by Tasks 1, 2 and 3 (the `archive-check` still-listed refusal, the digest `stale for: entries` line, the one-time clearing of 34 stale entries in 24 answered question files, and the prose at both archive paths). The row is deleted in the archive commit.
- `docs/history/backlog/2026-12-13-plan-archive-arm-accepts-unchecked-boxes.md`: fixed by Tasks 1 and 3 (the `archive-check` unchecked-box refusal with its column-0 waiver line, and the archive prose that replaces "Stop if any task checkbox remains unchecked"). The row is deleted in the archive commit.
- Review round 1 closed one blocking test gap (the still-listed refusal under the superseded and rejected arms) and added a fourth refusal class (an unclosed code fence in every arm). Review round 2 had no blocking finding. Three non-blocking code edge cases were dropped as not important now: box markers `+`, `N)` and a blockquote, a closing fence with an info string, and a failing `git ls-files` shown as unchecked boxes.

## Disposition of question file

- Question file: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing policy answer; it stays in `answered/` because other plans and rows remain in its `for:` list). This plan and its two origin rows were removed from its `for:` list in the archive commit.
- Resolution: operator.
- Operator answer: the standing defaults in that file settle recommended options for small priced net growth; no new question was asked for this plan.
- Deciding commit: none; the file is cited, not decided, by this plan.
