---
worth: yes
reason: a stack run skipped the stack-task path (manifest probes, per-task intermediate review, full suite at the final boundary) and no step noticed, and CI found failures the task-scoped run missed
where: agents/skills/execute-plan-stack/SKILL.md:21
added: 2026-12-10
seen: 10
level: cause
plan: docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md
---

# A stack run that skips the stack-task path passes every check by absence

## Observed versus expected

Observed: after context compaction, the parent skipped the manifest and continuity checks and used ordinary workers instead of `execute-plan --stack-task`. It ran only task-scoped tests. The configured `full-before-final` policy required the complete suite. CI found failures outside the tests that ran.

Expected: skipping the path is either impossible or visible, and the complete-suite evidence is read from the run's records.

## Why it keeps happening

Symptom: PRs published with task-scoped tests only.

Mechanism: step 5 and step 8 consume "returned evidence" and `inter_review` lines. When the stack-task path never ran, there is no evidence and no `inter_review` line. Step 8's duty to "list every recorded `unverified-runtime:` claim" and to resolve "every deferred candidate on the `inter_review` lines" is then an empty list and passes. The `full-before-final` check says the returned evidence "names the complete-suite commands", which fails only if the parent looks for it. Nothing requires the parent to find, for each task, a `stack_branch_transition:` row, an `inter_review` line, and a commit-bound validation record before it creates the PR.

Why this class recurs: the contract is complete, but each check is conditional on an artifact existing. A missing artifact reads as "nothing to review". The skill has no re-orientation duty after compaction either.

This is a contract deviation by the parent first. It becomes a skill defect because the deviation is unobservable to every later gate.

## Candidate fix

Investigate a positive presence check before each PR creation and before the run closeout. Per task, require the `stack_branch_transition:` row, the `inter_review` line (or the plan header `Intermediate reviews: off`), and the commit-bound validation record. For the final boundary under `full-before-final`, require the complete-suite command results. Absence blocks. Also consider a compaction re-read duty that names the manifest as the resume anchor. Keep the checks in `execute-plan-stack` by reference to the existing evidence terms.

Source: generalized account of a plan execution. Not fixed now: needs a choice between a script check and prose.
