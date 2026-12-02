---
worth: yes
reason: the integrity pause reads the token-budget percent while the operator dispatch doctrine keys the start floor on window time; at 96-98 percent used with 69-101 window minutes left, two ready carriers idled by rule while the operator saw plentiful allowance
where: scripts/quota_window_probe.py, agents/skills/maintenance/quota-policy.md
plan: docs/history/plans/2026-12-03-quota-pause-start-floor-vs-token-percent.md
added: 2026-12-03
seen: 2
level: cause
---
# Backlog: quota pause reads token percent while the start floor reads window time

## Observed versus expected

Expected: a carrier starts work when the window has at least the doctrine's start floor left (at least 10 percent of the 5h window, 30 minutes), and parks with a reset-anchored resume only when it does not. Observed (2026-12-03 night): the 01:30 exec carrier read 96.0 percent used with about 101 window minutes left (reset 03:11:03Z) and stood down 0/1; the 02:00 exec carrier read 98.0 percent with 69 minutes left and stood down 0/1 the same way. Both open plans were ready, unclaimed, and certification-clean (plan_readiness pass both). The operator reports plentiful 5h allowance was visible on the provider dashboard during the same stretch. The two readings disagree because used_percent tracks the token budget while minutes_remaining tracks the window clock; the pause arm (used_percent at or above 90) fires on the first while the doctrine floor evaluates the second.

## Why it keeps happening

The quota leg treats the token percent as the sole near-exhaustion signal. Nothing reconciles it against the window clock, and the pause path never consults the quota signal precedence rule that already puts a user report above a probe reading; integrity defers are declared non-overridable, so the disagreement resolves one way by construction. Earlier witnesses in the same class: the 2026-11-24 05:15 carrier deferred a pick at the 97 percent wall, and the operator doctrine of 2026-11-30 (work to 4-5 percent, start at the 30-minute floor) was written to stop exactly this idle shape, but it keys on window time and never met the token percent arm head-on.

## Candidate directions

Compose the near-reset rule in the quota leg text: a pause reading with at least 30 window minutes left either starts work-to-wall per the operator doctrine or, on the operator's 2026-12-03 direction, arms the reset-anchored successor as its immediate next slot (schedule right after the 5h wall) so no pause boundary leaves the post-reset window uncovered. Pair it with a probe health cross-check (percent against minutes consistency, and the reading against observed fleet consumption) that downgrades a suspect reading to report-only. Keep-as-is is the rejected baseline; it prices the witnessed idle at one to two carrier slots per exhausted window plus the operator-visible allowance mismatch.
