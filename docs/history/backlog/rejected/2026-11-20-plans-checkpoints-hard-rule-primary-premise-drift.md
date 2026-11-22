---
worth: no
reason: declined 2026-11-23 (stale): docs/AGENTS.md:73 now names the primary-placement arm and drops the squash premise
where: docs/AGENTS.md
added: 2026-11-20
---
# Backlog: docs/AGENTS.md Plans-checkpoints line's squash premise is unsound for the primary-placement arm it authorizes

- **Skill/step:** `docs/AGENTS.md:73` (Plans checkpoints line); `agents/skills/plans/phase-0-placement.md` Step 0.2 branch-choice protocol; the worktree-first policy paragraph (primary resolution: no landing)
- **Dedup probe:** searched open rows for `Plans checkpoints`, `keep-base`; no existing row

## Observed versus expected

Observed: conforming sessions stay governed by Step 0.2 + the policy paragraph, but a session reading only the hard-rules block can treat "current branch" as whatever is checked out, and the squash-away premise in the decision receipt does not hold under primary placement. Expected: the line (or Step 0.2) names the tie to the branch-choice protocol, and the receipt's premise is scoped to the worktree arm.

## Suggested correction

One-line scope tie in docs/AGENTS.md ("per the plans skill's branch-choice step") plus a premise qualifier in the plan's decision receipt for the primary-placement arm; alternatively restrict the primary arm of the line to recorded task branches only.
