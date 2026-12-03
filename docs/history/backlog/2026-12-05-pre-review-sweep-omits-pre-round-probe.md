---
worth: yes
reason: a mechanical header defect survived two full review rounds because the corpus-directed pre-round structural probe is not part of the sweep the authoring boundary actually orders
where: agents/skills/plans/plan-quality-gate.md
added: 2026-12-05
seen: 1
level: cause
---
# Pre-review sweep omits the ordered pre-round structural probe

## Observed versus expected

Expected: an authoring run catches mechanical plan-shape defects before the first review round; lesson 386 (family-a.md) directs `python3 scripts/plan_readiness.py --pre-round <plan>` alongside the text-policy sweep and after every fold batch. Observed: 2026-12-05 authoring run. The plan's `Cause evidence:` header carried prose tokens the readiness oracle's grammar cannot resolve; the defect survived r1 (ready=no on other findings) and r2 (ready=yes), and the full oracle refused certification with `needs-operator:` only after the review loop had closed. The repair was a mechanical format commit on the certified bytes. The sweep section orders the em-dash gate, the hygiene scan, and the pins suite, and mentions `--pre-round` only as an optional "may run" in its readiness section; nothing at the boundary orders the probe the corpus lesson directs.

## Why it keeps happening

The sweep's composition list and lesson 386 live in different homes. The module carries the tool mention with permissive wording, so a session following the module text skips the probe and re-learns the lesson at certification time.

## Suggested direction

Order the probe in the Pre-review text-policy sweep (rule (a) of lesson 386) and after every fold batch (rule (b)), gating the round launch on its exit code the way the sweep already gates on the em-dash and hygiene exits.
