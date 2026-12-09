---
worth: yes
reason: a plan assumed a test would skip when infrastructure was unavailable and treated an untracked file as tracked
where: agents/skills/plans/validation-authoring-rules.md
added: 2026-12-10
seen: 9
level: cause
plan: docs/history/plans/2026-12-11-plan-premise-probes-and-rule-deviation.md
---

# Plan premises about CI infrastructure and file tracking are not probed

## Observed versus expected

Observed, generalized:

1. The plan assumed a container-based test would skip when the runner lacked container support. The test failed in CI, and the only planned verification came after pull request creation.
2. The plan named a tracked configuration file. The file was untracked and locally excluded. Neither plan authoring nor plan review checked the path.

Expected: a witness that needs infrastructure names where it can run (agent, local, CI), what "skipped" and "error" mean there, and a check that runs before the PR exists. A referenced file is confirmed tracked when the plan says it is.

## Why it keeps happening

Symptom: a plan witness or file premise fails at delivery or at CI.

Mechanism: `plans` already says "behavioral claims need a probe, not an absence-grep" and `validation-authoring-rules.md` verifies gates against the tracked state. Both apply to claims about code behavior and to the plan's own gates. Premises about the runner (Docker present, skip versus error) and about the repo (path tracked, not excluded) fall outside that rule, so authoring and `review-plan` have no step that probes them. The testing lens already says a skipped test is not evidence, but only for the changed diff, after the plan has fixed the witness.

## Candidate fix

Investigate one short premise-probe rule for plan authoring and `review-plan`. For each named file: `git ls-files --error-unmatch` plus a check that it is not excluded. For each witness that needs a service or container: record the runner that can run it and the skip-or-error behavior there, and put the check before PR creation. Test the wording against both witnessed cases. Avoid a new gate on gates: keep it one rule line plus one reviewer question.

Project-specific static checks are outside the scope of this shared change.

Source: generalized account of a plan execution. Not fixed now: wording design needed.
