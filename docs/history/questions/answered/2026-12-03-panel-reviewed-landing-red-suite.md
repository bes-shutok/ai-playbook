---
asked: 2026-12-03
for:
  - docs/history/backlog/2026-11-26-panel-reviewed-landing-left-required-suite-red.md
answer: "ok"
---

# Question: Should we close the historical red-suite landing report now that the brittle check is gone, or keep it open?

## Options

Recommended: Close the historical report because the brittle test check is already removed.
Why: No record shows which test command ran at landing, and the brittle check is gone.

1. **Close the historical report.** Delete the backlog record and add no new check. Risk: a future landing skip will need a fresh report with its command captured.
2. **Keep the report open for fresh evidence.** Keep the backlog record until a new failing landing captures its exact command and output. Cost: one historical record stays open with no action.
3. **Require the full test suite on every documentation landing.** Run the full suite on documentation landings and record the command in the commit. Cost: slower landings, conflict with the focused test policy, and new machinery without an external witness.

## What happened

On 2026-11-26, commit `7bcb28eec` edited one bullet in `agents/skills/maintenance/SKILL.md`.
It carried an `Ad-hoc-panel-pass` receipt pointing to `.ai-playbook/reviews/2026-11-26-branch-review-cleanup-scope-reminder-r3.md`.
At that time, `scripts/test_maintenance_d17_continuation_scenarios.py` parsed that bullet at import time by exact wording.
The edit caused a `StopIteration` error during test collection.
As a result, `mise run test:required` failed on `main` for roughly four and a half hours.
Commit `22cbb2625` restored the pinned phrases the same day.
Then `docs/history/backlog/2026-11-26-panel-reviewed-landing-left-required-suite-red.md` recorded the event for a cause pass.
On 2026-12-01, commit `c6b44027d` completed `docs/history/plans/completed/2026-12-01-replace-brittle-skill-prose-and-body-grep-pins.md`.
That plan cited the 2026-11-26 import-time suite failure and deleted the Markdown extractor and prose-echo checks from `scripts/test_maintenance_d17_continuation_scenarios.py`.

## Why it matters

An open report without actionable next steps keeps returning to maintenance selection.
Adding a new landing check or forcing full-suite runs on documentation edits would slow routine work without proven need.

## What I tried

I ran the `root-cause` cause pass under `investigate` Stage 2 on `agents/skills/maintenance/SKILL.md`.
`scripts/cause_check.py seen` returned `seen: 43`, firing `T1` yes (`T2` no, `T3` no, `T4` no).
I checked two competing branches.
First, the import-time prose pin in `scripts/test_maintenance_d17_continuation_scenarios.py` turned a wording edit into a collection crash.
Commit `c6b44027d` removed that pin, and no test under `scripts/` now pins prose on `agents/skills/maintenance/SKILL.md`.
Second, neither `7bcb28eec` nor `.ai-playbook/reviews/2026-11-26-branch-review-cleanup-scope-reminder-r3.md` names which test command ran at landing.
Also, `.ai-playbook/facts.md` sets `test_suite_policy = "focused-never-full"`, so documentation landings run focused checks instead of `mise run test:required`.
Ask condition `A2` holds because no record proves whether `7bcb28eec` ran focused checks or bypassed a failure.
Ask condition `A1` also holds for Option 3 because new landing checks grow harness machinery without a consumer-project witness.

## Examples

- Option 1 before/after: the 2026-11-26 report stays open today. After Option 1, the report is deleted while wording edits stay green without prose pins.
- Option 2 before/after: the report stays open until a future red-main landing captures the missing command evidence.
- Option 3 before/after: documentation landings run focused checks today. After Option 3, every documentation landing runs `mise run test:required` and records its test command.

## Words used

- `22cbb2625`: commit that restored the pinned wording in `agents/skills/maintenance/SKILL.md` on 2026-11-26.
- `7bcb28eec`: commit on 2026-11-26 that reworded the self-heal bullet and broke collection in `scripts/test_maintenance_d17_continuation_scenarios.py`.
- `A1`: `root-cause` ask condition when no lean option fixes the cause without adding harness machinery.
- `A2`: `root-cause` ask condition when the cause pass cannot prove a cause from available evidence.
- `Ad-hoc-panel-pass`: commit-message receipt line recording a focused code-review panel pass for an ad-hoc landing.
- `StopIteration`: Python error raised when an iterator finds no matching item, here triggered during test import.
- `T1`: `root-cause` recurrence trigger (three or more touching records in 60 days).
- `T2`: `root-cause` machinery-on-machinery trigger.
- `T3`: `root-cause` shallow-fix trigger.
- `T4`: `root-cause` scope trigger.
- `.ai-playbook/facts.md`: repository facts file holding local workflow settings such as `test_suite_policy`.
- `.ai-playbook/reviews/2026-11-26-branch-review-cleanup-scope-reminder-r3.md`: final focused code-review record for the `7bcb28eec` change.
- `agents/skills/maintenance/SKILL.md`: maintenance skill router whose self-heal bullet `7bcb28eec` reworded.
- `c6b44027d`: commit that removed brittle skill-prose and source-body grep tests across five suites.
- `docs/history/backlog/2026-11-26-panel-reviewed-landing-left-required-suite-red.md`: open backlog row recording the 2026-11-26 red-suite landing incident.
- `docs/history/plans/completed/2026-12-01-replace-brittle-skill-prose-and-body-grep-pins.md`: completed plan that retired the import-time prose pins.
- `focused-never-full`: test policy value directing runs to execute focused tests instead of the entire repository test inventory.
- `investigate`: pre-authoring investigation skill (`agents/skills/investigate/SKILL.md`).
- `main`: default Git branch of this repository.
- `mise run test:required`: repository command that executes the required Python test suites.
- `root-cause`: cause-pass and question-standard skill (`agents/skills/root-cause/SKILL.md`).
- `scripts/`: repository directory holding automation scripts and their Python test suites.
- `scripts/cause_check.py seen`: command that counts touching records over a 60-day window.
- `scripts/test_maintenance_d17_continuation_scenarios.py`: maintenance scenario test suite that previously parsed skill Markdown at import time.
- `seen: 43`: 60-day touching-record count returned for `agents/skills/maintenance/SKILL.md`.
- `test_suite_policy`: setting in `.ai-playbook/facts.md` controlling focused versus full test-suite execution.
