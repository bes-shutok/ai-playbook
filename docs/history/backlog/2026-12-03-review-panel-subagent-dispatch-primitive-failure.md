---
worth: yes
reason: the review-panel worker dispatch primitive fails at session start on this runtime, so every panel degrades to single-reviewer in-session coverage until the primitive or its fallback contract is fixed
where: agents/skills/review-plan/SKILL.md (worker dispatch and dead-leg rules)
added: 2026-12-03
seen: 1
level: minor
---
# Backlog: review-panel sub-agent dispatch primitive fails at session model selection

## Observed versus expected

Expected: the review-panel worker dispatch primitives (the in-session sub-agent dispatch tool, or the headless CLI fallback for a focused panel) launch the panel's workers, so a plan review records independent two-worker coverage. Observed (2026-12-03, playbook repo, plan review r1 of the answer-recording placement plan): the runtime exposed no in-session sub-agent dispatch tool, and the headless CLI primitive failed at session start with "Select a model before sending a message" on every attempt, including a trivial-prompt retry probe (three attempts total). Both workers were recorded failed per the dead-leg rules with no partial disk effects, and the orchestrator executed both focused lens passes in-session, recorded as degraded single-reviewer coverage in the record's Metadata. The r2 round, dispatched with an explicit warning naming the witnessed failure, skipped the primitive and ran its lenses in-session directly.

## Why it keeps happening

The headless CLI session start requires a model selection the documented invocation does not supply, and fixing that touches operator-owned CLI configuration agents never edit. So every panel dispatch in this runtime repeats the same dead leg (two failed launches, retry burn, degraded coverage) unless the in-session lens fallback becomes the deliberate primary path for this runtime or the session-start contract gains an explicit model argument.

## Suspected root area

The worker dispatch step's environment assumption (the headless primitive's session-start contract) versus this runtime's actual session-start requirements; the review-panel selection text still names worker dispatch as the default shape without a runtime-conditional shortcut.
