# Plan: Use a Useful Subject for All-WIP Landings

Backlog origin: docs/history/backlog/2026-12-04-land-squash-wip-fallback-degenerate.md
Driving force: code-quality
Surface: scripts/land_squash.sh, scripts/test_land_squash.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/land_squash.sh:79, 6a1abe425ff9932ef14d5c3511b1b202a768c901, 2ac095f6dca590a1fd2a51b9782bb9e1e9f2e6b0
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-08-plan-review-land-squash-wip-subject-fallback-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (c8e560a9f00768edc8eaaa3a0f0f36de3801beb4)

## Terms

- `wip:` checkpoint: a temporary commit subject used while authoring a plan or executing a task.
- All-WIP range: a squash range where every commit subject begins with `wip:`.
- Squash subject: the subject of the single commit produced by the landing script.

## Why

When a task branch contains only `wip:` checkpoints, the landing script chooses another `wip:` subject for its squash commit. This has happened on two plan landings, so the existing fallback needs to cover the all-WIP range.

## Gist & Examples

TLDR: choose the newest usable commit subject or a branch-derived subject, improving landing commit quality without adding machinery.

**Before (today):** Given a branch named `plan/feature-summary` with one `wip:` commit, the landing script skips the squash block and keeps that subject. With multiple `wip:` commits, its fallback chooses the range's first subject. Either branch can land with a `wip:` subject.

**After (this plan):** Given either branch shape, the landing script finds no usable commit subject and derives a readable `plan: feature-summary` subject from the branch name. If the range has a non-`wip:` subject, the newest one is used. A single-commit `wip:` branch goes through the same subject normalization before it lands.

Edge case: a task branch with no slash still receives a deterministic `land:` subject derived from its name.

## Outcome

The landing script creates a useful squash subject when a task branch contains only checkpoint commits.

- Single-commit and multi-commit all-WIP ranges produce a readable subject that does not start with `wip:`.
- Ranges with a non-`wip:` subject retain the newest such subject.
- Existing squash, rebase, test, and merge behavior stays intact.

Gate delta: none; this replaces existing subject selection and adds no gate, refusal, protocol layer, receipt, registry, or state.

## Assumptions

- assume task branch names use `<area>/<summary>` when the squash subject must be derived; basis: current authoring and execution branches use `plan/<slug>` and `exec/<slug>`.
- assume a branch without `/` can use `land: <branch-name>`; basis: the fallback must be total without adding a refusal path.

Decision points requiring a grill: none remain.

## Evaluation Criteria

- Correctness: regression witnesses cover one-commit and multi-commit all-WIP ranges, plus a range with usable subjects, and check the resulting landing subject.
- Maintainability: the subject selection remains one local decision in the existing `prepare` flow, with no new interface or landing gate.

**Done when:**
- The one-commit and multi-commit all-WIP witnesses fail against today's behavior and pass after the fallback change.
- The focused landing-script suite passes.
- The non-test line count on harness surfaces does not increase.

**Ship when:** none; this plan changes repository-local landing behavior only.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/land_squash.sh` (Task 1)

**Tests:**
- `scripts/test_land_squash.py` (Task 1)

**Out of scope; reject unless plan-related:**
- Other landing mechanics, such as lock handling or rebase retries; reason: the recorded defect is confined to squash subject selection.

## Validation Commands

```bash
scripts/py_guard.sh python3 -m pytest scripts/test_land_squash.py -q
```

### Task 1: Select a usable squash subject

Context surface: the plan's Terms and this task.

Files:
- `scripts/land_squash.sh`
- `scripts/test_land_squash.py`

Primary class anchors:
- `prepare` in `scripts/land_squash.sh`

- [x] Add regression witnesses for one-commit and multi-commit all-WIP branches and a range with usable subjects; given either all-WIP shape, expects the final landed subject to be readable and not start with `wip:`; given non-WIP subjects, expects the newest usable subject to be preserved. `[class: REPOSITORY_TEST]`
- [x] Pin `LAND_SQUASH_LOCK_WAIT_SECS` in the existing test fixture to the landing script's documented default so ambient settings cannot change lock timing. `[class: REPOSITORY_TEST]`
- [x] Run the one-commit and multi-commit all-WIP witnesses and expect RED against today's behavior. `[class: REPOSITORY_TEST]`
- [x] Replace the one-level fallback with selection of the newest non-WIP subject and a deterministic subject derived from the task branch name when no usable subject exists; ensure a one-commit WIP branch uses that same selection before landing. Preserve the non-WIP tip subject and existing landing flow. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Run both all-WIP witnesses and the focused landing-script suite; expect GREEN, with no landed subject beginning with `wip:` for either all-WIP shape. `[class: REPOSITORY_TEST]`
- [x] Confirm the change adds no non-test lines on harness surfaces and changes no path outside the declared surface unless a plan-related regression requires it. `[class: REPOSITORY_TEST]`
- [x] Commit: `fix: derive a useful subject for all-wip landings` `[class: IMPLEMENTATION_REQUIRED]`

## Disposition of migrated backlog items

Deleted `docs/history/backlog/2026-12-04-land-squash-wip-fallback-degenerate.md`; this plan completed its work.

## Disposition of question file

None; no question file names this plan or its backlog origin (Resolution: lean). Deciding commit: this run's archive landing squash of `exec/land-squash-wip-subject-fallback-t1`, whose pre-squash tip is `c8e560a9f00768edc8eaaa3a0f0f36de3801beb4`.
