---
worth: yes
reason: the fixed 60-second per-script cap misprices host-load slowdown, but the r1 review condemned the baselines-cache design on seven blocking findings; the arm re-files with those findings as design constraints
where: scripts/run_required_test_suite.py
added: 2026-11-30
seen: 3
level: cause
plan: this row is the design home; its own plan re-enters through the admission protocol
---
# Backlog: duration-aware per-script caps for the required-suite runner (design re-file)

## Observed versus expected

Expected: the landing gate's red means the delta. Observed (2026-11-28, three refused landings in one morning on docs-only deltas): `test_land_squash.py` timed out at the fixed 60-second per-script cap while the same suite passed standalone in 27-29 seconds; the runner's own self-test failed 1 then 4 tests under the runner while passing 52/52 standalone twice at identical bytes; a shard recorded `accounting_error` with a green test set. Re-witnessed 2026-11-29 (the 4-failure signature under the runner, solo-green at the same bytes).

## Why it keeps happening

The per-script cap is a fixed constant (`DEFAULT_PER_SCRIPT_TIMEOUT`, scripts/run_required_test_suite.py:36) with no headroom over worker-induced slowdown, and the suite deadline binds it inside `source_deadline = min(started_at + self.per_script_timeout, ...)` (:1803). A duration-aware design was authored and CONDEMNED at review (the r1 record at .ai-playbook/reviews/2026-11-30-plan-review-required-suite-runner-load-flakes-r1.md): the baselines-cache design failed on seven blocking findings, recorded here as the constraints any redesign must answer:

- machinery admission: a cache the gate reads to derive refusal caps is gate-input machinery; a same-repository witness never qualifies - the sanctioned routes are an answered question file, a qualifying external-project witness, or a warning-only first landing (record baselines and derived caps in the report without applying them, promote after a true catch per the admission protocol).
- the bootstrap trap: timeout runs must record their baseline too (a rule that records nothing for timed-out runs means a script exceeding the cap only under load never arms the derivation - the exact trigger case).
- the self-hosting deadlock: fixture wall time added to the runner's own self-test exceeds the fixed per-script flag the mise task ships; the design must size fixtures or caps so the self-hosted run stays green.
- the landing-worktree interaction: a tracked cache written mid-gate dirties the worktree against land_squash's porcelain check; untracked or report-embedded recording is the cleaner home.
- the campaign consumer: the matched-worker campaign's resource check (:2466-2468) independently requires suite duration <= per_script_timeout; the derived cap must thread that check or the arm self-contradicts in campaign mode.
- the plumbing point: the derived cap must bind inside the suite deadline's min() (the suite-level deadline at :1803), not shards only, or the deadline double-fires.
- multiplier derivation debt and a reset path: any multiplier needs evidence (the one witnessed ratio is >2.2x), and min-observed semantics is one-directional - a legitimately grown script needs a re-arming path.

## Candidate directions

Warning-only first landing (report-only baselines and derived caps, promote on a true catch); a per-scheduling-class static table instead of measured baselines; a caller-provided cap override flag the landing command sets per fleet knowledge. Each must price the seven constraints above.
