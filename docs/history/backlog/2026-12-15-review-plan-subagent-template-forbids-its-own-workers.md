---
worth: later
reason: plan reviews keep running all five lenses in one session and record degraded coverage (14 records from 2026-12-12 to 2026-12-15), because the review-plan Step 2 in-session sentence is not limited to the runtime it was written for and the quality-gate template also says both to run the panel and to launch no nested agents
where: agents/skills/review-plan/SKILL.md
added: 2026-12-15
seen: 14
level: mechanism
---

# The review-plan sub-agent prompt template forbids the worker launches that review-plan Step 2 requires

## Observed versus expected

Observed: a plan-authoring run launched one `review-plan` sub-agent with the prompt template in the Plan Quality Gate section. The template tells that sub-agent to run the five-worker panel and also says "do not launch nested review agents". The sub-agent read the second sentence as a ban on launching the five workers. It ran all lenses itself in one session and wrote "Degraded coverage: workers were not launched as separate sub-agents" in the record, with the verdict `ready=yes`. The plan was certified on a single-reader review.

Expected: the sub-agent that runs `review-plan` is the orchestrator. Step 2 of `review-plan` tells it to launch the selected workers in parallel. Only the workers themselves are barred from launching further review agents (`review-panel-selection.md`, the worker rule). The template should keep that distinction.

## Why it keeps happening

Symptom: a certified plan with one reviewer instead of a panel.

Mechanism: the template sentence "do not launch nested review agents" is addressed to the orchestrating sub-agent, but the rule it copies is a rule for workers. The two roles share one prompt.

Why this class recurs: the record names the degraded coverage but no gate reads it, so a degraded `ready=yes` passes the readiness check like a full one.

## Candidate fix

Reword the template so the sub-agent is told to launch the panel workers and that those workers launch nothing further. Decide separately whether `plan_readiness.py` or the round loop should refuse a record that says degraded coverage. Single witness so far; keep `later` until a second one.

Source: one plan-authoring session on 2026-12-15, round 1. Not fixed now: one witness only.

## Correction 2026-12-15 (investigate pass)

The body above names the template wording as the cause. The investigate pass found a deeper one. `agents/skills/review-plan/SKILL.md` line 53 says the in-session path is the deliberate primary path while records carry degraded coverage, until an answer records a working launch. That sentence came from the operator answer `docs/history/questions/answered/2026-12-03-review-panel-headless-model-selection.md`, written for a runtime where worker launch failed at session start. The condition reads old review records and not the runtime, and the review record has no runtime field. So each degraded record keeps the condition true on every runtime. A count of `.ai-playbook/reviews/` shows 31 degraded plan review records, 14 of them from 2026-12-12 to 2026-12-15. The template contradiction in `agents/skills/plans/plan-quality-gate.md` lines 41 to 47 adds doubt and is the smaller cause. Narrowing the sentence changes a decision an answer put in place, so the fix waits on `docs/history/questions/2026-12-15-review-panel-in-session-path-never-expires.md`.
