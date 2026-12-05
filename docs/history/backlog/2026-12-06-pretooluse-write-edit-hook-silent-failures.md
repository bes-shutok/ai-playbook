---
worth: yes
reason: a configured PreToolUse guard hook (config.PreToolUse.3.0, matcher Write|Edit) fails silently in 7-13 ms across many sessions, so the guard it exists to run is not running; 49 failure events on 2026-12-05 alone, and a sibling probe-hook error class (missing /tmp/zcode-skillgate-probe.* payload file) appears on Agent and AskUserQuestion calls
where: user-level ZCode hook configuration (outside this repository; the hook registry entry config.PreToolUse.3.0 and its command)
added: 2026-12-06
seen: 2
level: cause
---
# PreToolUse Write|Edit guard hook fails silently at high frequency

## Observed versus expected

The friction-audit week aggregate (audit run completed 2026-12-06T12:37Z, digest chunks/2026-11-30) shows hook.run.failed spiking to 49 events on 2026-12-05, with more on 12-01 through 12-04. Sampled lines carry hookEventName PreToolUse, hookIndex 3, matcher Write|Edit, source config.PreToolUse.3.0, outcome failed, duration 7-13 ms - too fast for a real content scan, consistent with the hook process failing at startup rather than evaluating a write. A second hook-error class in the same week: pretooluse hook errors naming /tmp/zcode-skillgate-probe.*/hook_payload_probe.py missing (errno 2) fired on Agent and AskUserQuestion calls.

Expected: a configured guard hook either runs (allow/block decided) or surfaces a loud, actionable configuration error once; it must not fail event-by-event silently dozens of times per day while sessions proceed as if the guard ran.
