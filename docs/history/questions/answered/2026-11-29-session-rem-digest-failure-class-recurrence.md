---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-28-session-rem-zcode-failures-lose-lesson-match.md
  - docs/history/prompts/plan/2026-11-28-session-rem-lesson-use-failure-evidence.md
  - docs/history/plans/2026-11-29-session-rem-lesson-use-failure-evidence.md
answer: "Approve failure-class rework (Recommended). also we should not only look for new workflows and what to improve we in rem as much should look for what doesn't work and oly adds frictions and should be removed or refactored, whether it is a skript, guard or a skill prasing"
---
# Question: Should the session digest's failure records reuse the friction reader's error classes, or stay status-only?

## Options

1. **Approve the failure-class rework (recommended).** The digest replaces the status-only failure path with one that reuses the friction reader's existing error source where the data supports it, removes the redundant path, and keeps a bounded unknown fallback; recommended because today's digest collapsed all 177 same-day failures into one label and detached them from their sessions, while the companion report already separates error classes; the cost is another change to the digest script, which six queued items named in 60 days, so the recurrence rule routes the decision here instead of into a plan.
2. **Keep the digest status-only.** Nothing changes; session-to-lesson comparisons stay at the whole-label grain, and the lesson-use evidence stays too coarse to trust.
3. **Consolidate the digest script's shape first.** The six touching records get one owner pass over the digest's output contracts before any failure-class change; the cost is a larger redesign before the lesson-match evidence improves, and the redundant status path survives that long.

## What happened

- 2026-11-28: the day digest recorded 177 Edit-tool failures under one status label; the companion friction report distinguishes error classes, but its aggregation drops the session key, so neither source ties a class to the session that hit it.
- The plan-lane entry docs/history/prompts/plan/2026-11-28-session-rem-lesson-use-failure-evidence.md routed the fix: reuse the approved readers' existing error source, verify the classes associate with the correct session and window before choosing where to expose them, and keep raw error text and paths out of tracked output.
- 2026-11-29: this authoring walk measured 6 touching records in 60 days on the digest script agents/skills/session-rem/scripts/session_digest.py (scripts/cause_check.py seen), so the recurrence rule replaced the fix with this question. The entry and its origin row docs/history/backlog/2026-11-28-session-rem-zcode-failures-lose-lesson-match.md are removed in the same landing that adds this file; if you approve a fix, both come back from git history as design input.
- The friction-audit memory question docs/history/questions/2026-11-26-friction-audit-log-phase-memory-shape.md is answered and does not cover the failure-class decision.

## Why it matters

The digest is the evidence source for whether a lesson matched, was applied, and changed a recurrence. With one collapsed label per tool, the audit cannot separate a lesson that failed from one that was never applicable, so recurring work keeps re-litigating the same defects without trustworthy evidence.

## What I tried

The cause pass: symptom, failures lose their lesson match; mechanism, the transcript adapter drops failure reasons while the friction reader aggregates its separate error source by tool, so the two read paths never meet at the session grain; cause, one redundant status-only path collapses the class evidence. Level: cause. The proposed fix adds no machinery (it reuses an existing source and removes a redundant path), but the recurrence rule fired first (6 touching records in 60 days) and asked this question instead. Rejected alternatives: treating all Edit errors as evidence a lesson failed (the 2026-11-28 digest collapsed all 177 into the same label); per-tool aggregates as per-session proof (the aggregation drops the session key before rendering); a lesson-use gate or another audit record (the two readers already carry the candidate evidence); reopening the corpus redesign (the operator deferred that choice on 2026-11-23).

## Examples

- Before: the digest says one tool label with 177 hits; the audit cannot tell which of the candidate lessons, if any, that session should have matched.
- Option 1 after: the digest carries recognized error classes per session with an unknown fallback; the audit separates matched, applied, and recurrence-changed claims it can support.
- Option 2 after: the digest stays one label; the audit keeps its current caveat and re-checks by hand.
- Option 3 after: one consolidation pass lands first; the failure-class change follows on the consolidated shape.

## Words used

- session digest: the day output the session-rem skill builds per session from transcripts and store records.
- friction reader: the companion script agents/skills/maintenance/scripts/friction_audit_quant.py that aggregates tool errors across sessions.
- status-only: the digest's current failure record, which keeps the tool status label and drops the failure reason.
- error class: a recognized failure kind the friction side already normalizes, such as a stale read or a precondition refusal.
- session key: the identifier that ties a record to the one session that produced it.
- bounded unknown fallback: a fixed bucket for failures whose class no recognized kind matches, so unknown shapes stay visible without leaking raw text.
- recurrence rule: the rule that asks a question instead of landing another fix when a surface has three or more touching records in 60 days.
- touching records: the queued rows and plans that name a surface, counted over the last 60 days.
- lean: a fix at cause level that adds no machinery and does not grow harness files net.
