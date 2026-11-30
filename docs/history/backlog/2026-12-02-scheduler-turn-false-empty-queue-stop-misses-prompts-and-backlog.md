---
worth: yes
reason: recurring dual-mode scheduler turn declared EMPTY-QUEUE STOP with 83 minutes of quota left while 1 unclaimed plan prompt, 4+ live exec prompts, and 21 uncited worth=yes/later backlog rows existed at HEAD
where: agents/skills/maintenance/survey-arms.md
added: 2026-12-02
seen: 48
level: cause
---
# Backlog: scheduler turn false EMPTY-QUEUE STOP misses unclaimed prompt entries and uncited backlog rows

## Problem

A recurring `dual`-mode maintenance scheduler turn can declare `decision: dry-exit` (`loop-exit: queue-empty`) with abundant five-hour quota remaining even when unclaimed prompt entries and uncited open backlog rows exist at `HEAD`:

1. `agents/skills/maintenance/decisions.md:42` (`Prompt entry duties (e) investigate duty`) triggers backlog investigation `"when neither directory has a ready entry"`. Because `"ready"` is easily conflated with `"non-empty"` when an occupied entry (`plan/session-rem-isolate-manual-windows`) sits in `docs/history/prompts/plan/`, an occupied entry can suppress the investigate duty while leaving the authoring lane dry.
2. `agents/skills/maintenance/survey-arms.md` spreads corpus freshness and queue discovery across long prose paragraphs without a single concise pre-`EMPTY-QUEUE STOP` enumeration requirement across all four work sources at `HEAD` (`docs/history/plans/`, `docs/history/prompts/plan/`, `docs/history/prompts/exec/`, and uncited `worth: yes|later` rows under `docs/history/backlog/`). A scheduler turn carrying forward prior turn state (`"nothing re-opened since the 00:15Z stop"`) can therefore falsely declare the whole repository empty and idle until the next two-hour tick.

## Evidence

- Observed 2026-12-02T06:16:38Z in `.ai-playbook/scheduler-state.json` (recurring parent `automation-8714ad41-6760-42b8-855e-d124dd417586`, `mode: dual`, `21%` primary quota used, `83` minutes remaining): recorded `decision: dry-exit`, `loop-exit: queue-empty`, claiming `D1: ZERO open plans ... zero unclaimed dispatchable entries, zero census-dispatchable targets` and `D2: the prompt lanes hold session-rem-isolate (occupied ~44h, under stale bar, reported) only - zero unclaimed authoring inputs`.
- Verified from `HEAD` git history and filesystem at that timestamp:
  - `docs/history/prompts/plan/2026-12-02-plan-review-boundary-evidence.md` was already committed at `2026-12-02 00:59:53Z` (`38275e8e1`), more than five hours before `06:16:38Z`, with no live `plan/` claim branch.
  - `docs/history/prompts/exec/` held 9 files at `06:16:38Z` (after `9ddcf457d` at `04:44:37Z` and `06b57ce8f` at `05:16:18Z`), including live-origin unclaimed entries such as `2026-11-29-scheduler-state-write-lock-bare-call-guard.md` (subsequently picked by a peer at `07:42:02Z`).
  - `docs/history/backlog/` held 43 open top-level rows, 21 of which were uncited by any prompt entry, carried no `plan:` front matter, and had `worth: yes` or `worth: later`.

## Suggested fix

Tighten both surfaces with zero or fewer net non-test harness lines and no new validator or state field:
- In `agents/skills/maintenance/decisions.md:42` (`Prompt entry duties (e)`), replace `"when neither directory has a ready entry"` with `"when neither directory has an unclaimed eligible entry"`, so occupied or claim-held entries never block the investigate duty.
- In `agents/skills/maintenance/survey-arms.md`, tighten the Step 1 queue-empty precondition to name one explicit four-surface `HEAD` listing (`docs/history/plans/`, `docs/history/prompts/plan/`, `docs/history/prompts/exec/`, and uncited `worth: yes|later` `docs/history/backlog/` rows) as the sole admissible basis for `EMPTY-QUEUE STOP` (`loop-exit: queue-empty`), deleting redundant prose in the same section to stay byte- and line-neutral.

## Why not fixed now

Filed during an interactive root-cause analysis and investigation pass; edits to maintenance skill surfaces require a dedicated plan and review panel.

## Why it keeps happening

Symptom: the dual-mode scheduler turn records `EMPTY-QUEUE STOP` and idles for two hours while unclaimed plan prompts, exec prompts, and uncited backlog rows sit at `HEAD`. Mechanism: `decisions.md:42` gates investigate on `"neither directory has a ready entry"` without excluding occupied entries, and `survey-arms.md` has no concise four-surface `HEAD` zero-count precondition before `queue-empty`. Cause: survey discovery rules grew across separate paragraphs for plans, prompt directories, and backlog items without a single consolidated empty-queue predicate.
