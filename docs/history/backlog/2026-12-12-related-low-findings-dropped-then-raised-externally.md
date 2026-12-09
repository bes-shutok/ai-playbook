---
worth: yes
reason: about seven findings that the internal review raised and dropped as not important now or owned by a later task were raised again by external reviewers and then fixed
where: agents/skills/receiving-review/SKILL.md
added: 2026-12-12
seen: 16
level: cause
---

# Related Low findings are dropped even when they break a repo rule or a later stack task never picks them up

## Observed versus expected

Observed: the internal review raised six points. They were an unvalidated TTL, a flag with no reader, a flag default against the repo rule, a counter that mixed three cases, a missing latency metric, and a logger reset before start. Each was dropped as "not important now" or "a later task owns it", or fixed with a doc line only. External reviewers raised the same points, and each was then fixed in code.

Expected: a finding that breaks a rule in the attached guideline pack, or that touches an operator-facing contract (metric, alert, flag, config default, ops doc), is fixed and not dropped. A finding deferred to a later task in the same stack is carried to that task and checked when it runs.

## Why it keeps happening

Symptom: external review repeats findings the internal review already had.

Mechanism: Backlog admission lets a related non-blocking finding be dropped with "not important now". `severity-calibration.md` rates missing metrics and documentation as Low by default, even when a project guideline makes metrics mandatory. In a stack, "the next task owns it" has no record that the next task reads.

Why this class recurs: the drop path is cheap, and severity is calibrated without the guideline pack that the same review already loaded.

## Candidate fix

Investigate three arms. (a) In `receiving-review`, a finding that cites a guideline-pack rule or an operator-facing contract is fixed or asked about, never dropped. (b) In `severity-calibration.md`, a missing metric or flag-default finding rises one level when a loaded guideline requires it. (c) In `execute-plan-stack`, a finding deferred to a later task gets a carry-forward note that the later review checks. Prefer (a) and (b); (c) may fold into the existing stack run-gates plan.

Source: generalized account of one stacked run and its external review. Not fixed now: touches the admission rule, which needs a plan. capture hygiene: scan-public-hygiene --files pass.
