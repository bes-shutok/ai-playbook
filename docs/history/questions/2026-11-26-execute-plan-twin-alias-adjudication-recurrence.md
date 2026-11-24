---
asked: 2026-11-26
for:
  - docs/history/prompts/plan/2026-11-25-execute-plan-twin-aliased-dirt-adjudication.md
  - docs/history/backlog/2026-11-25-runtime-twin-symlink-reads-as-primary-dirt.md
answer: ""
---
# Question: Should the execution instructions name the folder-alias case so sanctioned syncs stop being reverted as foreign edits?

## Options

1. **Name the alias in both adjudication checks (recommended).** The two checks learn to recognize a sanctioned sync instead of reverting it, so the decision is written down where it happens; the cost is two naming clauses in agent-facing instruction files, which need your approval under the ask-first rule.
2. **Rely on the lessons-corpus entry alone.** Nothing changes in the checks; the cost is that each adjudication keeps deciding from scratch whenever the corpus entry is not recalled mid-run, which is exactly what happened twice on 2026-11-25.
3. **Drop the fix.** Same exposure as option 2, and the deleted proposal stays deleted unless a future run re-derives the need from history.

## What happened

- 2026-11-25: during a plan-execution run, two sanctioned syncs (copies from the run's worktree over the linked skills folder) were each adjudicated as foreign dirt by the primary-checkout cleanliness check and restored to the last commit, silently undoing the deployed copies; the run's own design review and intermediate reviewers caught both reverts.
- 2026-11-25: that run wrote the corrected rule into the lessons corpus, and a proposal file asked to name the aliasing class inside the two checks where the decision actually happens, so the next adjudication reads the rule instead of recalling a lesson.
- 2026-11-26: this authoring walk measured 21 touching records on the lifecycle instruction file and 7 on the loop instruction file in 60 days, so its recurrence rule applied: the proposal is deleted and this question replaces the fix. The proposal and its origin report are removed in the same landing that adds this file; if you approve a fix, both come back from git history as design input.
- Note for an approved fix: an open placement work order already claims the lifecycle instruction file, so the fix plan would need to coordinate with it or wait for it to land.

## Why it matters

A silent revert of a sanctioned sync leaves the deployed skill copies stale or undone mid-run, and so far only review steps have caught it. The cleanliness check keeps its protective value against genuinely foreign edits under every option; the question is only whether the sanctioned case gets named where the decision is made.

## What I tried

- The cause pass traced the failure to two texts written against different ideas of where the twin lives: the cleanliness discipline sees a dirty tracked path, while the sync constraint writes through that same path, and neither text names the aliasing, so every adjudication re-decides blind. The fix level is cause: name the class at the two decision points.
- The delete option was checked: removing the cleanliness check would stop the false reverts but also remove its protection against genuinely unowned edits, which earlier incidents showed it catches, so keep-and-narrow is the cheaper disposition. Replacing the linked folder with real copies was rejected because the single shared source is what prevents drift between copies.
- Because the recurrence rule fired (21 and 7 touching records), this walk asks you instead of landing the fix itself.

## Examples

- Option 1: a dirty path that aliases the linked skills folder with bytes equal to the run's branch version is recorded as a sanctioned in-flight sync; it stands during the worker phases and restores only at the landing step.
- Option 2: the checks stay as they are; the next run repeats the 2026-11-25 episode whenever the corpus entry is not recalled.
- Option 3: nothing changes; this question closes as declined.

## Words used

- execution instructions: `agents/skills/execute-plan/implementation-loop.md`, the step-by-step file a plan-execution session follows, whose verification step adjudicates unexpected dirt.
- lifecycle instruction file: `agents/skills/execute-plan/worktree-first.md`, the file that owns the worktree lifecycle including the landed-path dirty check.
- folder alias: the linked skills folder `~/.agents/skills`, which points into this repository's primary checkout, so writes through it appear as tracked dirt there.
- sanctioned sync: a copy from a run's worktree over the linked folder, performed under the vendored-sync rules to keep both copies equal.
- foreign dirt: an unexpected changed or untracked file in the primary checkout that no owned duty explains.
- cleanliness check: the primary-checkout status check inside the execution instructions, and the matching landed-path check inside the lifecycle file.
- lessons corpus: `docs/maintenance/development_lessons.md`, the numbered lessons file; the corrected rule from the 2026-11-25 run is its entry 530.
- recurrence rule: the authoring walk rule that asks you a question instead of landing another fix when a surface has 3 or more touching records in 60 days.
- touching records: backlog reports and plans from the last 60 days whose first lines name a surface, counted by the measuring script `scripts/cause_check.py`.
- placement work order: `docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md`, an open work order whose surface list includes the lifecycle file.
- proposal file: the deleted entry under `docs/history/prompts/plan/` that asked for the naming fix.
- origin report: `docs/history/backlog/2026-11-25-runtime-twin-symlink-reads-as-primary-dirt.md`, the bug report recording the two reverts.
