---
asked: 2026-12-15
for:
  - docs/history/backlog/2026-12-15-review-plan-subagent-template-forbids-its-own-workers.md
  - docs/history/plans/2026-12-16-review-plan-in-session-path-runtime-scope.md
answer: "Launch workers where it works (Recommended)"
---

# Question: On a runtime that can launch review workers, should plan reviews launch them even while old records say degraded?

## Words used

- Review worker: one sub-agent that reads a plan through one set of checks and reports findings.
- Panel: the group of five review workers that the plan review skill names.
- In-session path: one reviewer runs all five sets of checks alone, inside its own session.
- Degraded coverage: the label a review record carries when the in-session path was used instead of five workers.
- Review record: the file a plan review writes with its findings and its coverage label.
- Step 2: the paragraph of the plan review skill that says how workers are launched.
- Runtime: the coding tool that runs the session, for example Claude Code or ZCode.
- .ai-playbook/reviews/: the local folder that holds the review records.
- A3: the root-cause rule that says to ask you before a fix changes something your earlier answer put in place.
- agents/skills/review-plan/SKILL.md:53: line 53 of the plan review skill file, which holds the Step 2 launch paragraph.

## Options

Recommended: Launch the five workers wherever launching works, and keep the in-session path only where launching fails.
Why: your 2026-12-03 answer fixed a failure on one runtime, but the rule now applies to every runtime because old records keep it true.

1. Launch the five workers wherever launching works. Keep the in-session path only for a runtime where launching fails at session start. Cost: a plan review takes longer and uses more tokens, because five sessions run in place of one. The change edits one sentence that your 2026-12-03 answer put in place.
2. Keep the rule as it is: in-session by default while any record says degraded. Cost: every plan review stays a single reader. The label can never clear, because each new degraded record keeps the condition true.
3. Launch the workers only when the request asks for a full panel. Cost: you must remember to ask, and a full panel becomes opt-in.

## What happened

The plan review skill, Step 2, has one sentence on the in-session path. It says the in-session path is the deliberate primary path while records carry degraded coverage, until an answer records a working launch. It landed on 2026-12-03 from your answer in `docs/history/questions/answered/2026-12-03-review-panel-headless-model-selection.md`. On that day the ZCode runtime could not start a worker session, so the in-session path was the right fallback.

The condition reads old review records, not the runtime. A count of the records in `.ai-playbook/reviews/` shows 31 plan review records with degraded coverage. Of these, 14 date from 2026-12-12 to 2026-12-15. One of them is round 1 of the review for the ticket key plan, run today in Claude Code. Its record says the workers were not launched as separate sub-agents. The review record carries no runtime name, so I cannot say how many of the 14 ran where launching works.

The prompt template in the plan quality gate also tells the review sub-agent both "run the five-worker panel" and "do not launch nested review agents". That adds doubt, but it is not the main cause.

## Why it matters

A plan that passes review on one reader's pass has not had the independent checks the five-worker panel exists to give. The record says so in one line, and nothing reads that line. The label also never clears on its own, so the weaker review stays the default on every runtime.

## What I tried

I ran the cause pass of the root-cause skill.

- History: the in-session sentence landed on 2026-12-03 (commit 335f9da0d). The template sentence "do not launch nested review agents" dates from 2026-07-27 and was kept on 2026-11-20. No earlier fix addressed the condition's reach.
- Why table. Observed: Step 2 makes the in-session path the primary path while records carry degraded coverage (`agents/skills/review-plan/SKILL.md:53`). Observed: 14 degraded plan review records in four days. Observed: the review record has no runtime field. Inferred: the condition is not limited to the runtime it was written for, so a record from any runtime keeps it true. Inferred: reviewers on a runtime that can launch workers read the sentence and skip the launch.
- Branch checked and dropped: "the sub-agent misread the template". The record states the in-session path as a deliberate choice, which the template alone does not explain.
- Self-made check: yes. The harness wrote the sentence and the records that feed it. The fix narrows the sentence and adds no machinery.
- Options and the lean test. Option 1 fixes the cause, adds no machinery, and keeps lines at zero or fewer by rewording one sentence. It fails the scope test on one point: it narrows a decision that your answer put in place. That is ask condition A3, so I ask.
- Backward check: Option 1 would have launched workers for the runs that happened on a runtime where launching works.

## Examples

- Option 1, before: a Claude Code review reads that records carry degraded coverage, runs all five lenses alone, and records degraded coverage. After: it launches the five workers, and a record that says degraded appears only when a launch fails at session start.
- Option 2, before and after: unchanged. The next plan review runs in-session and adds one more degraded record.
- Option 3, before: the review runs in-session. After: it runs in-session unless the request says "full panel", and then it launches five workers.
