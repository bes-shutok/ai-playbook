---
worth: yes
reason: AGENTS.md requires the full inventory while this repository's explicit policy is focused-never-full
where: AGENTS.md:65
added: 2026-11-30
seen: 21
level: cause
---
# Backlog: make AGENTS test guidance follow project suite policy

## Observed

`AGENTS.md:65` universally requires `mise run test:required` and says focused test arguments are for partial diagnosis. The repository's `.ai-playbook/facts.md` declares `test_suite_policy = "focused-never-full"`, and `projects/.ai-playbook/coding_guidelines.md` says this policy never runs the complete suite. The contradiction blocked certification of the current stack-review plan until the operator directed this run to use focused checks. The suite-policy contract was established in `docs/history/plans/completed/2026-11-06-execute-plan-project-test-policy-scope.md`; commit `24e89c82652cf00b415a2a37b449a4788c5ebf35` later added the unconditional AGENTS command with the memory-guard change.

Expected: shared test guidance follows the project's `test_suite_policy`, so a focused-never-full project never runs the full inventory and a full-before-final project runs it at its final boundary.

## Why it keeps happening

Why chain: validation guidance prescribes a full inventory despite the project's focused policy (symptom); the always-loaded AGENTS instruction and the project policy both claim authority over suite scope (mechanism); the one-repository full-suite run used to validate the memory guard was promoted to an unconditional instruction instead of being scoped to the repository's declared policy (cause).

## Suggested direction

Investigate removing the unconditional full-suite requirement while retaining the focused-runner examples. Verify that existing `test_suite_policy` consumers cover both policy values; use a short policy pointer only if needed. The current operator direction chooses focused checks for this run; defer the persistent instruction change until its scope and owner are reviewed.

Source: plan review F3 in `.ai-playbook/reviews/2026-11-30-plan-review-stack-review-round-helper-follow-ups-r1.md` and the repository policy sources above. Capture hygiene: scan not applicable (private owning repository).
