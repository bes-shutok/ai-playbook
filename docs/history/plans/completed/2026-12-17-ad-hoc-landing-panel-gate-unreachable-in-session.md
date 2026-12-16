# Plan: Release the lane when an in-session ad-hoc landing stops at the panel gate

Backlog origin: docs/history/backlog/2026-12-14-ad-hoc-landing-panel-gate-unreachable-in-session.md
Design input: docs/history/prompts/plan/2026-12-14-ad-hoc-landing-panel-gate-unreachable-in-session.md
Driving force: automation
Surface: agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/decisions.md:30 agents/skills/maintenance/guards.md:9 agents/skills/maintenance/failure-cap.md:22 agents/skills/maintenance/state-file.md:130
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-17-plan-review-ad-hoc-landing-panel-gate-unreachable-in-session-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (02dc7c8fdf4bf243bfff7f0a7065a8e2079c791b)

## Terms

- Ad-hoc arm: the bullet "Ad-hoc backlog arm" in `agents/skills/maintenance/decisions.md` (line 30). It states how an in-session ad-hoc run is selected, reviewed, and landed.
- Panel gate: the arm's rule that a doing-code-review panel over the run's full branch delta passes, with zero blocking findings, before any landing. The landing commit carries the receipt line `Ad-hoc-panel-pass: <review record path> <Source digest>`.
- In-session record: the `children[]` entry (kind `adhoc`, `(in-session)` suffix on the target) that an in-session run writes. The `G1e` lane guard holds the execution lane for it until the entry's outcome is written or the completion evidence exists, with a six-hour horizon as the backstop (`agents/skills/maintenance/guards.md`, line 9).
- Needs-operator end: the existing stop in `agents/skills/maintenance/failure-cap.md` (line 22). A run that ends by writing a question file records outcome `failed` with `outcome_reason` `needs-operator`; the failure cap does not count it and it earns no progress credit.
- Held read: `python3 scripts/cause_check.py held --repo .`. It lists each target that an empty-answer question file names in its `for:` list. The needs-operator end uses it as its machine test.
- Question closeout: the branch shape the `done` skill names for a needs-operator question file: the file is committed alone on its own `q/<slug>-<date>-<n>` branch and landed (`agents/skills/done/SKILL.md`, Step 3, the `needs-operator: lean-check` bullet, the only place that names it). This plan applies the same shape to the panel-gate stop, so the file reaches the primary checkout that the held read reads. The file is a question, not operative text, so it carries no panel or receipt.
- Spawn request: an explicit message in the live conversation that asks the session to start review agents.

## Why

On 2026-12-14 an in-session ad-hoc run finished its change but could not land it. The arm requires the review panel before any landing, an in-session run may start review agents only when the user asks, and the user had not asked. The run stopped with an in-session record at outcome `progress`, which held the execution lane until the six-hour horizon. The arm names no stop for this case, so the run chose none.

## Gist & Examples

TLDR: name one stop for an ad-hoc landing that cannot start its panel, using the existing needs-operator end, so the lane is released and the one decision is asked; driving force: automation.

**Before:** the Ad-hoc arm requires the panel and says nothing about how an in-session run starts it or what to do when it cannot. The run stops, the checking turn marks the record `progress` because the branch tip moved, and the execution lane stays held for six hours. A second witness (2026-12-14, `fix/skill-selection-examples`) shows the other failure: after approval the run improvised six agent prompts instead of the doing-code-review catalog.

**After:** the arm gains two sentences in its existing line. The panel runs the doing-code-review worker catalog with its lens assignments, never prompts written in-session, and an in-session run starts those workers only on a spawn request. A run with no spawn request stops before landing with the change committed, closes a question file out alone on its own `q/` branch (so the primary checkout sees it and the run's branch diff does not carry it), and records `failed` / `needs-operator` on its in-session record. The file's `for:` list names the run's target path, plus the origin backlog rows when the target is an exec entry, and its question is the spawn decision. That outcome write releases the `G1e` hold. An approving answer is taken in a live session that runs the panel on the kept branch; otherwise the stalled-takeover carve-out applies. The panel gate, the receipt rule, and the zero-blocking check are unchanged.

Examples:

- Run finishes, user never asked for agents: the run commits on its branch, closes the question file out on its `q/` branch, records `failed` / `needs-operator`. The next turn sees the lane free, and the held read lists the run's target, so the item is not picked again until the question is answered. The failure count does not move.
- User says "run the panel": the run starts the catalog workers, folds findings, lands with the receipt line, exactly as the arm says today.
- A landing that fails the hygiene scan or the pins suite after a passed panel: unchanged; it stands down with a recorded reason under the arm's existing text.

Rejected shapes, each with its evidence:

- Add a new outcome value or state field for the stop. The state schema already has `failed` with a needs-operator reason that the failure cap excludes, and the prompt entry forbids a new state field (`docs/history/prompts/plan/2026-12-14-ad-hoc-landing-panel-gate-unreachable-in-session.md`).
- Edit the `G1e` in-session clause in `guards.md`. It already releases an in-session entry on its outcome write (`agents/skills/maintenance/guards.md`, line 9; `agents/skills/maintenance/state-file.md`, line 130). The gap is that the arm names no outcome to write, so the prompt's second edit is not needed.
- Remove the panel for doc-only ad-hoc changes, let the run spawn the panel unasked, expire in-session records by time, or stop counting them toward the lane. The prompt entry rejects each with evidence, and this plan adopts those rulings unchanged.

## Outcome

Aim: an in-session ad-hoc run that cannot start its review panel stops in a state that frees the execution lane and asks one question.

- The Ad-hoc arm names the stop, the record to write, and the question file to leave, with the checkout that receives it.
- The arm requires the panel to run the doing-code-review catalog, so improvised worker prompts are no longer an allowed shape.
- No script, gate, timer, or state field is added, and the `G1e` guard text is unchanged.
- An approving answer has a stated route: a live session runs the panel on the kept branch, or the stalled-takeover carve-out applies.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing task condition, and removes none. It routes one new stop onto an existing outcome, so the net harness line delta is zero (measured, see Task 1).

## Assumptions

- assume `G1e` already releases an in-session entry on its outcome write; basis: `agents/skills/maintenance/guards.md` line 9 ("releases on its outcome write or completion evidence") and `agents/skills/maintenance/state-file.md` line 130 ("released by its own outcome write or the ad-hoc completion evidence"). The origin row's claim that no step releases the record earlier is inherited and not verified; the witness run's record stayed `progress` because the arm named no outcome to write.
- assume the needs-operator end covers this stop through its question-file arm only when the question file sits in the primary checkout: the held read runs against it (`agents/skills/maintenance/failure-cap.md`, line 22). Basis: a probe on 2026-12-17 in a scratch repository with a worktree: a question file committed only on the worktree branch was not listed by the held read of the primary checkout; after it landed on `main` the read listed the named backlog row. The arm therefore sends the file through the `q/` closeout shape, which lands it alone. The in-session execution variant records the same value with no `consecutive_failures` change (`agents/skills/maintenance/failure-cap.md`, line 22).
- assume the held filter maps a listed backlog row to an exec entry through the entry's `Origins:` rows, and a listed entry path matches the child's own target (`agents/skills/maintenance/survey-arms.md`, line 13); Task 1 re-reads that line and records it.
- assume a record at `failed` is not marked `progress` again by the checking turn; basis: the outcome check in `agents/skills/maintenance/failure-cap.md` (lines 6, 8, and 9) is scoped to entries that are still pending, and the progress predicate (line 17) is defined for a live entry; no line states it for an `adhoc` entry at `failed`, so Task 1 re-reads those lines before the edit lands and records the result. If they do not settle it, the arm sentence stays and the plan records the open reading in the origin row.
- assume an edit inside the arm's existing single line keeps the harness line net at zero; basis: `scripts/cause_check.py` counts net as added minus removed per harness file, and a dry patch on 2026-12-17 gave 1 added and 1 removed. The line count cannot see growth inside one long line, so the byte delta is recorded beside it: the dry patch adds 1266 bytes (79547 to 80813), under the blocking single-read ceiling of 100000 bytes in `scripts/skill_text_budget.py`. Task 1 re-measures it and runs the budget gate; a breach of the advisory per-file cap is reported and does not stop the task.
- assume the arm's text is pinned by no test; basis: a search of `scripts/` for the arm's phrases found only `scripts/check_adhoc_panel_receipts.py` and its test, which read commit history, not the arm text. Task 1 confirms with the pins suite.
- assume the second witness (improvised workers) is closed by the catalog clause; basis: the clause forbids prompts written in-session. The plan does not change `agents/skills/doing-code-review/SKILL.md`, which the arm bans from ad-hoc edits.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the edited arm names the stop, the outcome, and the question file in terms the failure cap and the held read accept.
- simplicity: one edited line, no new outcome value, field, script, or guard text.
- compatibility: the panel gate, the receipt rule, the zero-blocking check, and the containment check read as before.

**Done when:**
- The Ad-hoc arm holds the two new sentences and no other byte of `decisions.md` changed.
- `git diff --numstat` against the merge base shows net zero harness lines under `agents/`.
- The held read probe, run against the primary checkout, lists the target only after the question file has landed alone, and the run's branch diff holds no `docs/history/questions/` path.
- One grep finds `needs-operator`, `failed`, `G1e`, and `q/` together in the arm's line.
- The hygiene scan, the em-dash scan, and the pins suite pass.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1, the Ad-hoc arm only)

**Tests:**
- none: the change adds no test; the existing pins suite is the check.

**Docs:**
- none.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/guards.md`, `agents/skills/maintenance/state-file.md`, `agents/skills/maintenance/failure-cap.md`, and `agents/skills/maintenance/claude.md`; the release and the outcome already exist there.
- `agents/skills/doing-code-review/SKILL.md` and `scripts/check_adhoc_panel_receipts.py`; the panel of record and the receipt audit stay as they are.
- The related rows `2026-12-11-maintenance-stops-after-one-plan` and `2026-12-09-no-focused-panel-before-reporting-direct-implementation`; their mechanisms differ.

## Validation Commands

```bash
git diff --numstat "$(git merge-base HEAD main)" -- agents/skills/maintenance/decisions.md
git diff --numstat "$(git merge-base HEAD main)" -- agents/skills/maintenance/guards.md agents/skills/maintenance/state-file.md agents/skills/maintenance/failure-cap.md
git diff --name-only "$(git merge-base HEAD main)" -- docs/history/questions
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/maintenance/decisions.md
bash scripts/scan-public-hygiene.sh
mise run test:required
```

Expected: the first prints `1	1	agents/skills/maintenance/decisions.md`; the second and the question-path diff print nothing; the em-dash and hygiene scans exit 0; the fifth passes (a red caused by host load that passes standalone is retried once, as the done skill says).

### Task 1: Name the panel-gate stop in the Ad-hoc arm

Context surface: the plan's Terms, this task, and the Gist & Examples; referenced, never restated.

Files:
- `agents/skills/maintenance/decisions.md`

Primary class anchors:
- `Ad-hoc backlog arm` in `agents/skills/maintenance/decisions.md`, the bullet at line 30

- [x] Re-read the premises before editing; given `agents/skills/maintenance/guards.md` line 9, `agents/skills/maintenance/state-file.md` line 130, and `agents/skills/maintenance/failure-cap.md` lines 17 and 22, expects (a) the in-session release on an outcome write, (b) the needs-operator end for an in-session execution variant with no failure-count change, and (c) an outcome check and progress predicate (lines 6, 8, 9, and 17) that apply to entries not yet terminal. Record any one that fails and stop the task with the finding. [class: REPOSITORY_TEST]
- [x] In the Ad-hoc arm, directly after the sentence ending "the receipt digest comes from that final reviewed head.", insert: "The panel runs the doing-code-review worker catalog with its lens assignments, never worker prompts written in-session, and an in-session run starts those workers only on an explicit request in the live conversation to spawn review agents. A run with no such request stops before landing with the change committed on its branch, closes a question file out alone on its own `q/` branch (the branch shape of the `done` skill's needs-operator closeout; the file holds no operative text, so the panel rule does not apply to that landing, and the held read of the primary checkout sees it while the run's branch diff does not carry it) whose `for:` list names the run's target path without the `(in-session)` suffix, plus the item's origin backlog rows when the target is an exec entry, and whose question is the spawn decision (stated in the run's report too), and records outcome `failed` with `outcome_reason` `needs-operator` on its `(in-session)` `children[]` entry (the needs-operator end in `failure-cap.md`); that outcome write releases the `G1e` in-session hold. An answer that approves the spawn is taken in a live session that runs the panel on the kept branch and lands it; otherwise the claim consult's stalled-takeover carve-out applies to the kept branch." Edit inside the existing line; given the edit, expects the arm stays one line and no other line of `decisions.md` changes. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the edited file, expects `git diff --numstat` against the merge base to print `1	1` for `decisions.md` and nothing for the three other maintenance files, the byte delta of the file is recorded, and the panel gate sentence, the `Ad-hoc-panel-pass:` receipt sentence, and the zero-blocking check are byte-identical to the base. [class: REPOSITORY_TEST]
- [x] Probe the placement: in a scratch git repository under the run's tmp directory with a second worktree on a branch, commit an empty-answer question file (its `for:` list names one backlog path) only on the worktree branch and run `python3 scripts/cause_check.py held --repo <scratch primary>`; given the file, expects the path is not printed; then fast-forward the scratch `main` to that branch and run it again; expects the path is printed and each run ends with `OUTCOME: pass`. Repeat with an exec prompt entry whose `Origins:` row is the listed path and record how the survey's held filter (`agents/skills/maintenance/survey-arms.md`, line 13) reads it. [class: REPOSITORY_TEST]
- [x] Behavior witness: given the edited arm line, expects one grep finds `needs-operator`, `failed`, `G1e`, and `q/` in it together, and a reading of the `G1e` in-session clause (`agents/skills/maintenance/guards.md`, line 9) shows an `adhoc` `(in-session)` entry at `failed` is neither `pending` nor `progress`, so the clause releases it. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands; expects the results stated there. [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: name the panel-gate stop for in-session ad-hoc landings` [class: IMPLEMENTATION_REQUIRED]
