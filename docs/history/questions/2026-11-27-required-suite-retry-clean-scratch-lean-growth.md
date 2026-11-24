---
asked: 2026-11-27
for:
  - docs/history/plans/2026-11-27-required-suite-retry-clean-scratch.md
  - docs/history/backlog/2026-11-27-required-suite-retry-stale-report-scratch.md
answer: ""
---

# Question: May the test-suite runner grow by a few lines to delete its previous report when a run starts, or should the cleanup live elsewhere?

## Options

- Recommended: approve the runner-side cleanup: every run deletes the previous report file as its first action, which adds about six lines to the runner script, because it covers every invocation of the runner no matter how it was started; the cost is a small permanent addition to a harness script with no witnessed incident outside this repository.
- Put the cleanup in the task recipe that pins the runner: the recipe deletes the pinned report path once before each invocation, which keeps the runner script unchanged; the cost is that only invocations through that recipe are covered, so a retry started by hand or by the contract tests keeps the stale-report window.
- Do nothing: keep today's behavior and rely on manually deleting the old report before a trusted retry; the cost is that the misread risk on kept branches stays open and recurs on every stopped attempt.

## What happened

On 2026-11-27 the authoring session for the required-suite retry entry drafted a plan whose fix is a start-of-run removal of the runner's previous report. The pre-round readiness gate refused the draft: the recurrence trigger fires because three recorded items from the last 60 days name the runner as their surface (the origin row, the 2026-11-23 self-test plan, and the completed 2026-11-14 five-minute-residual plan), and a fired trigger makes the landing lean check enforce its no-growth rule over the real diff. The runner-side cleanup adds about six non-test lines to `scripts/run_required_test_suite.py`, so the draft cannot pass that check.

## Why it matters

Without an answer the entry cannot produce a landable plan: a draft certified as lean would be refused at landing by the mechanical check, and harness growth is exactly what the admission protocol reserves for an operator decision. The defect the entry witnessed, a retry misreading a stopped attempt's outcomes as its own evidence, stays open meanwhile.

## What I tried

The cause pass on the surface: the runner writes its report to the caller-pinned path and never removes an existing file at run start, so a stopped attempt's report outlives its run and retry diagnosis reads stale bytes as current evidence (the origin row's why chain, re-derived at the tip). The trigger check fired at three recorded items. The lean test fails on its net-lines measure: the smallest honest implementation is one cleanup call at run start plus a small helper that mirrors the existing report-path resolution, a net addition on a harness surface. Relocating the cleanup into the task recipe was priced and rejected in the origin entry's alternatives as a second surface for one runner's private output path, and it leaves every non-recipe invocation uncovered. Deleting equivalent unrelated lines in the runner to pay for the addition was rejected as scope-external cleanup. Removing the report write entirely was rejected in the origin entry because the report is the cancellation and per-attempt diagnosis artifact the runner was built to record.

## Examples

Before: a stopped attempt leaves its report at the pinned path; the next run in the same worktree fails one test and its operator reads the old outcomes as current evidence until the stale file is found and deleted by hand.
After the recommended option: every run, however it was started, deletes the previous report first; a read between run start and the final write sees absence, which is unambiguous, and the final write lands the only report that belongs to the run.
After the task-recipe option: only the recipe-pinned invocation cleans; a retry started by hand still inherits the previous attempt's bytes.
After the do-nothing option: unchanged behavior; the manual deletion step remains the only guard.

## Words used

- `scripts/run_required_test_suite.py`: the required-suite runner script whose report file outlives stopped attempts.
- harness: the paths the lean test measures growth on (files under `agents/` and `scripts/` plus `AGENTS.md`, test files excluded).
- lean test: the root-cause skill's four-part test for a self-financed fix; its net-lines part requires zero or fewer added non-test lines across harness files.
- lean check: the landing-time mechanical re-check that refuses a plan whose real diff breaks the lean claim recorded in its header.
- T1: the recurrence trigger, three or more backlog rows and plans naming the same surface within 60 days.
- task recipe: the `test:required` entry in `mise.toml`, which pins the runner invocation and the report path `docs/tmp/test-suite-fast-feedback-runner-report.json`.
