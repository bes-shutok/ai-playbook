---
asked: 2026-12-07
for:
  - docs/history/backlog/2026-12-06-lane-scoped-g2-queued-execution-starvation-interplay.md
answer: "ok"
---
# Question: Should the starved-work alarm stay and learn about lane freezes, be removed, or stay unchanged for now?

## Words used

- **Survey**: The periodic check that each scheduler turn runs over the work queues and running work.
- **Starved-work alarm**: The survey rule that raises a turn error when a finished plan entry waits through three surveys.
- **Turn error**: A recorded problem line in the scheduler state file that notes a survey saw something wrong.
- **Lane freeze**: A stand-down that stops one work lane only, for example the execution lane, while other lanes keep working.
- **Widen**: Three stored turn errors trip a tripwire that turns a one-lane freeze into a fleet-wide freeze.
- **Freeze-exemption list**: The list of cases where the survey must still dispatch even while an alert stands. It lives in the decisions module.
- **Self-clear**: The alarm step that clears its stored turn errors by itself when the waiting entry finally gets dispatched.
- **Stray-close wave**: The wrong closes of tracked items in October 2026, after which this alarm was built.
- **Repeat offender**: A surface that work has touched three or more times in sixty days.
- **Lean fix**: A fix at the cause level that adds no new rules and does not grow the harness text.
- **seen count**: The measured number of backlog rows and plans that name a surface in the last sixty days.

## Options

Recommended: Option 1
Why: It keeps the protection the incidents built and closes the wrong-fire case with wording edits alone.

1. Keep the alarm and teach it about lane freezes. Two wording edits add a lane-frozen stand-down to the freeze-exemption list and fix two stale phrases. Cost: another touch of files that changed over fifty times in sixty days. The wrong-fire case is a reviewer inference that nobody has seen live yet.
2. Remove the alarm, the small alert class that feeds it, and its self-clear step. The wrong-fire case disappears because the alarm is gone. Cost: a starved queue no longer raises any alarm, so the protection built after the stray-close wave is lost.
3. Change nothing for now. The freeze-exemption list stays silent about lane freezes. Cost: the next long lane freeze can fire the alarm three times and widen the freeze to all lanes. That wider freeze needs a human to clear.

## What happened

On 2026-12-06 the final review round of the lane-freeze plan docs/history/plans/completed/2026-12-06-g2-freeze-scope-lane-scoped.md found an interplay. While a lane freeze stops the execution lane, the authoring lane keeps landing plans. Their entries then wait in the scheduler state file's queue without a dispatch. The starved-work alarm in agents/skills/maintenance/survey-arms.md fires a turn error when such an entry waits through three surveys. Three stored turn errors widen the freeze to all lanes. The freeze-exemption list lives in the execution decision bullet of agents/skills/maintenance/decisions.md. Its first case is named only as a guard hold, and it never names a lane-frozen stand-down. A reader cannot tell whether a lane-scoped stand-down counts as exempt. The backlog row docs/history/backlog/2026-12-06-lane-scoped-g2-queued-execution-starvation-interplay.md carried the full investigation and a lean fix proposal. The plan-prompts walk declined the entry on 2026-12-07 under the standing recurrence rule. The seen count is 52 over the row's three paths and 74 over the fix surfaces in sixty days. That rule asks for this question instead of a fix.

## Why it matters

A wrong fire is not just a logged line. Three stored turn errors widen a one-lane freeze into a fleet-wide freeze. A fleet-wide freeze stops all maintenance work until a human clears it. The one list that should exempt a lane-frozen stand-down does not say so. The safe behavior depends on a reading that nobody wrote down.

## What I tried

The cause pass placed the cause at the level of the written rule. The exemption list is read by reference, and its first case is named only as a guard hold. A lane-frozen stand-down is unnamed there. That silence is observed in agents/skills/maintenance/decisions.md. The claim that a lane-scoped stand-down records a guard reason is inferred, not observed. The lane scope landed recently, and no alert has stood since. The proposed fix is a lean fix: two wording edits, no new rules, and no harness text growth. The delete option was priced and fails the lean test. Incidents put the alarm in place, so its removal is an operator decision. The walk declined the entry anyway because the surfaces are repeat offenders under the standing rule. That rule asks for this question instead of a fix.

## Examples

Option 1, before: the exemption list's first case is named only as a guard hold. Nothing in it mentions a lane-frozen stand-down. After: the list also names a lane-frozen stand-down for the waiting entry's own lane. The survey keeps dispatching in the other lanes, and the frozen lane's wait never counts against the alarm.

Option 2, before: the alarm watches every survey and raises a turn error after three starved surveys. After: the alarm and its alert class are gone. The state file never records the starved turn error. A starved queue waits silently until a person notices.

Option 3, before: the list is silent about lane freezes. After: no change. The same silent list stands, and the wrong-fire risk stays exactly as it is today.
