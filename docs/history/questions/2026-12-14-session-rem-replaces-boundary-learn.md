---
asked: 2026-12-14
for:
  - docs/history/plans/2026-12-14-session-rem-since-last-run.md
  - docs/history/plans/2026-12-14-retire-boundary-learn.md
answer: "Yes. Make the daily session pass collect everything missed since its last run, including worker sessions, with a catch-up limit of 14 days, and run it every day. Run both paths for a shadow week first. Then remove the learn steps from the workflow boundaries, from the done skill, and from the compaction rule. Keep learn as the filing skill and as a command I can run on demand."
---

# Question: Should one daily session pass replace the lesson capture that now runs at every workflow step?

## Words used

- `learn`: the skill that files lessons into the corpus (backlog rows, lessons, rules).
- `session-rem`: the skill whose daily pass reads recent agent sessions and files the patterns it finds through `learn`.
- boundary: the point after each plan task, each review round, and each closeout where `learn` runs today.
- corpus: the tracked lessons, backlog rows, and instruction files.
- watermark: the saved end time of the last window a `session-rem` run covered.
- child run: a worker or subagent session that another session started.
- shadow week: seven daily `session-rem` runs while `learn` still runs at every boundary.
- recurring task: a file under `docs/maintenance/recurring-tasks/` that the maintenance loop runs on its cadence.
- `done`: the skill that closes a session (runs `learn`, commits, lands).
- `review-loop`: the skill that repeats review and fix rounds on a branch.
- `agents/skills/execute-plan/implementation-loop.md`: the file that holds the plan-task boundary steps.
- `docs/AGENTS.md`: the cross-project instruction file that holds the Compaction rule.
- T1: the root-cause trigger for a surface that 3 or more recent backlog rows or plans name.
- T2: the root-cause trigger for a fix that adds machinery to fix machinery the harness built.

## Options

Recommended: Replace boundary capture with the daily pass, after a shadow week.
Why: one daily pass costs less than many boundary runs and sees every session, including sessions that stopped early.

1. Replace boundary capture with the daily pass, after a shadow week. The daily pass gets a saved last-run time, worker session cards, and a daily task. After seven runs the boundary steps are removed. Cost: one small state file and one daily task; lessons reach the corpus up to one day later.
2. Keep boundary capture and add the saved last-run time only. Cost: every boundary still pays for a capture run.
3. Remove boundary capture at once, without a shadow week. Cost: a gap in the daily pass shows only after lessons are lost.

## What happened

On 2026-12-14 the operator asked whether `learn` must run after each action, since `session-rem` can read all sessions. Today `learn` runs at each task and review boundary (`agents/skills/execute-plan/implementation-loop.md`, light boundary step 2). It also runs at each `review-loop` round, in `done` Step 1, and before compaction (`docs/AGENTS.md`, Compaction rule). The `session-rem` pass reads a fixed sliding 24-hour window, keeps no last-run time, and only counts worker sessions.

## Why it matters

Every boundary pays for a capture run, even when it has no lesson. A day without a `session-rem` run loses that day's sessions, and worker sessions are never read.

## What I tried

Cause pass: Seen is 58 over the surfaces, so T1 fires. Why chain: each new workflow added its own `learn` call, so capture cost grows with steps instead of with lessons. Level: cause. Self-made: yes; the harness built the boundary calls, and the fix adds a state file and a daily task (T2). No lean option fixes the cause, because the daily pass needs the state file and the daily task to cover every session. The net harness line change is still negative after the removals.

## Examples

Before: a four-task plan with two review rounds runs `learn` about seven times. After option 1: it runs `learn` zero times, and the next daily pass files what those sessions showed. Option 2 keeps the seven runs. Option 3 has the after-state of option 1 on day one, with no comparison.
