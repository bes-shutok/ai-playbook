---
worth: yes
reason: a manual exec turn with landed work and only claim-held or gate-held plans left no D-18 exit token and no liveness line; no defined token covers this mixed outcome
where: agents/skills/maintenance/decisions.md (D-18 exit tokens), agents/skills/maintenance/state-file.md (decision_reason)
added: 2026-12-14
seen: 1
level: cause
---
# Manual exec turn has no D-18 exit token for held work

## Observed versus expected

Observed: On 2026-12-14, a manual `/maintenance exec` turn found both open plans held: one by a live peer claim, one by a dependency and an external gate. The turn landed one ad-hoc entry and wrote `stop_reason` to the scheduler state. It recorded no `loop-exit:<class>` token and no `loop-liveness:` line, and it armed no successor. The maintenance exit rule requires one of those for every exit.

Expected: Every exit records a D-18 token, or the arm names the token that fits a manual run whose only remaining work is held.

## Why it keeps happening

Inference, not yet checked: each D-18 token assumes a condition this run did not meet. `queue-empty` needs an enabled scheduled task with a future fire time. `blocked-retry` needs an armed repair successor. The defer phrase `all-claims-held defers as occupied` (`agents/skills/maintenance/SKILL.md`, Loop modes) records no token, so it does not cover a turn that landed work first. The label `scoped-empty:<scope>` (same file) rides beside a non-`queue-empty` token and needs one. No token names the mixed outcome.

## Scope and related rows

Related: `2026-12-11-maintenance-stops-after-one-plan` (turn stop). Decide the token shape in an investigate entry.

Witness: scheduler state write at 2026-12-14T20:16:17Z, `stop_reason` `exec-landed-adhoc-skill-selection-examples`, with no token recorded.
