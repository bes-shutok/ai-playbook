---
worth: yes
reason: after the stack was linked on the host, every stacked PR build failed in the CI merge-with-target step, and only a close and reopen of each PR produced a good build
where: agents/skills/execute-plan-stack/SKILL.md
added: 2026-12-11
seen: 12
level: mechanism
plan: docs/history/plans/2026-12-11-stack-link-ci-first-build-check.md
---

# A linked host stack can break CI merge-with-target and the stack skill does not say so

## Observed versus expected

Observed: a three-PR stack was linked with the host's stack feature. The CI job for each stacked PR failed in its merge-with-target step, because the job was handed the host's stack merge commit and not the PR head. The PRs were unlinked and the first PR was retargeted to trunk. Each PR then needed a close and reopen to start a fresh build. Several review and fix cycles ran on red builds before the cause was found.

Expected: the skill warns that linking can change what CI checks out, and it gives a cheap first check and a recovery step.

## Why it keeps happening

Symptom: red CI on stacked PRs with no code cause.

Mechanism: the stack skill treats "draft PR with the predecessor as base" as complete. It has no step that reads the first CI result and compares it with an unstacked baseline. The host link step changes the ref CI builds, and this is invisible in the diff.

Why this class recurs: CI behavior is repository-specific, and no file records it. The first stack run on a repository pays the diagnosis cost again.

## Candidate fix

Investigate (a) one prose line in `execute-plan-stack` and `github-pr-workflow`: after the first PR build, if the merge-with-target step fails on a stacked PR, suspect the host stack link; (b) the recovery: unlink or retarget, then close and reopen to force a new build; (c) an optional facts key that records "stack link is safe for this CI". Prefer (a) and (b); (c) only if the operator wants a per-repo switch.

Source: generalized account of a stack run. Not fixed now: the skill text needs an operator choice on (c). capture hygiene: scan-public-hygiene --files pass.
