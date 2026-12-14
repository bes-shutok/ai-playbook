## learn-standalone-corpus-write-handoff-gap

Added: 2026-12-16

Terms:
- Standalone learn run: a learn invocation outside `done` and outside an execute-plan boundary. Nothing closes it out.
- Tracked corpus hunk: an edit learn writes to a git-tracked file, such as `projects/.ai-playbook/development_lessons.md`.
- Commit-or-record floor: the rule that a run's tracked writes are either committed or named with a blob id in its report.

Work-type verdict: plan-worthy. The fix changes the learn commit rule and the learn-to-done handoff. The arm choice (commit, record, or detect) is an open design question. The item therefore fails the ad-hoc eligibility test in `agents/skills/maintenance/decisions.md`, which excludes items with an open design choice.

Origins:
- docs/history/backlog/2026-12-16-learn-standalone-corpus-write-handoff-gap.md

Roster: the one origin above. Related rows were weighed and not duplicated. `docs/history/backlog/rejected/2026-11-20-learn-corpus-writes-stranded-uncommitted-primary.md` is the same family and was declined on 2026-11-23. `docs/history/backlog/2026-11-26-learn-tail-strand-no-post-stop-harvest.md` is open but covers stop-path tails only.

Cause check: `cause_check.py seen` reports 63 matches across the learn and done skill files, so the cause-pass trigger fired. Resolution: lean.
Cause evidence: `agents/skills/done/SKILL.md` says learn's project artifacts "stay as working-tree changes on the task branch and go in Step 2." That deferral works inside `done`. A standalone run has no Step 2. The stop-path arm in `agents/skills/learn/step-1-extract.md` covers only stops.
Lean claim: the deferral has a receiver only when `done` runs. A standalone run needs its own commit-or-record floor.

Prompt:
Plan a change to the learn commit rule and the learn-to-done handoff. Do not change guards or validators.

Target: a standalone learn run ends in one of two states. Either its tracked corpus hunks are committed on its placement's task branch. Or its final report names each uncommitted tracked path with its blob id (`git hash-object -w <path>`).

Under the worktrees resolution, the run must not commit in the primary checkout. Reuse the stop-path arm's mechanics for the record branch.

Add one check at the end of a standalone run. It runs `git status --short` over the tracked paths the run wrote, and it fails the report if a path is uncommitted and unrecorded.

Done when a fixture standalone run in a temporary repo leaves no unrecorded tracked hunk. A run that writes and reports must list each path with its blob id.

Rejected alternatives:
- Commit every learn run's project hunks in the primary checkout. Rejected: the worktrees resolution forbids commits in the primary checkout. Evidence: agents/skills/learn/step-1-extract.md
- Remove the deferral so learn always commits. Rejected: it breaks the Step 2 design in which `done` owns closeout commits. Evidence: agents/skills/done/SKILL.md
- Add a warning-only primary-dirt detector at run end. Rejected: the same family holds its detector arm pending a separate machinery decision. Evidence: docs/history/backlog/rejected/2026-11-20-learn-corpus-writes-stranded-uncommitted-primary.md
- Reopen the declined 2026-11-20 row unchanged. Rejected: it was declined for lacking a second project's witness, and this run adds one in the same repository. Evidence: docs/history/backlog/rejected/2026-11-20-learn-corpus-writes-stranded-uncommitted-primary.md
- Rely on the operator to notice uncommitted writes. Rejected: both witnesses surfaced only after the operator asked. Evidence: docs/history/backlog/2026-12-16-learn-standalone-corpus-write-handoff-gap.md
