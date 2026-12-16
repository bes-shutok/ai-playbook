---
worth: yes
reason: the answer skill left placement unnamed, so a run under the worktrees policy branched and committed in the primary checkout; the earlier row was closed as stale although the same failure recurred, and a generic branch-first rule gives no placement
where: agents/skills/answer/SKILL.md (Stage 2: Record the answer); agents/skills/execute-plan/worktree-first.md (placement resolver); AGENTS.md generic "branch first" rule
added: 2026-12-17
seen: 2
level: cause
---
# Answer placement recurred after the row was closed as stale

## Observed versus expected

Observed (2026-12-17): the operator said "Move all 11" for answered question files. The run created branch `question-answers-disposal` in the primary checkout with `git checkout -b`, committed there (`5c218141c`), and left the primary checkout off `main`. The facts file sets `worktree_policy = "worktrees"`, which forbids this. The run had not read the facts file or the placement resolver before its first write.

Expected: Stage 2 resolves placement from `worktree_policy` before the first write, loads only the matching placement module, writes in a worktree on the run's own branch, and lands through the module's landing step. The primary checkout stays on `main`. Commits go through the `done` skill, which owns all git commits.

Earlier row: `docs/history/backlog/completed/2026-12-16-answer-recording-ignores-worktree-first-placement.md` reported the same failure and was closed as "covered" because the placement wording had existed since 2026-12-03. That closure checked that the text existed, not that it prevented the failure. The text named "the resolved placement root" but not the resolver, so it did not prevent the failure.

## Why it keeps happening

- The answer skill named a placement root without naming the resolver, the facts key, or the worktree step.
- The global rule "If on the default branch, branch first" reads as in-place branching. It does not say that the branch belongs in a worktree under the project's policy.
- The run did not read `.ai-playbook/facts.md` before its first write, so it never saw `worktree_policy`.
- The run committed directly instead of routing through `done`.
- The prior closure judged the row by whether the wording existed, not by whether the wording would have stopped the failure.

Families: D (single source of truth: the generic branch rule and the worktree policy disagree, and nothing ties them together) and H (verify the real thing: the facts file was not read).

## Scope and related rows

- Fixed in the same change: Stage 2 of the answer skill now names the resolver, the facts key, the worktree step, and the `done` owner.
- Not audited: other direct-to-base writers (learn, backlog capture, investigate) may follow the same generic branch-first rule. Audit before closing this row.
- Related: `2026-12-14-ad-hoc-landing-leaves-worktree-and-branch` (teardown after landing).
- Witnesses: `9b6a7ecb0` (2026-12-16, prior recurrence) and `5c218141c` (2026-12-17, landed on `main` by squash).
