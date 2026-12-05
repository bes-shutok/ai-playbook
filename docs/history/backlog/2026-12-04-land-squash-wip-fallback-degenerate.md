---
worth: yes
reason: land_squash's wip: guard is one level deep; on an all-wip: plan branch (the plans skill's normal checkpoint shape) it lands a wip: subject on main
where: scripts/land_squash.sh (the tip-message selection guard)
added: 2026-12-04
seen: 2
level: cause
---
# Backlog: the land_squash wip: fallback degenerates on all-wip: plan branches

## Observed versus expected

Expected: a landing commit on main never carries a `wip:` subject; the commit-style convention (`<area>: <summary>`) holds for every landed tip.

Observed: the py-guard plan landing (6a1abe425, 2026-12-04) reached main with subject "wip: plan checkpoint py-guard-suite-ambient-env-launch-paths" and needed a post-landing amend on main (1f7b64a83) to carry its real message and receipt references. The script's guard replaces a `wip:` tip message with the range's first subject (`git log --reverse --format=%s fork..branch | head -1`) but never re-checks that fallback: the branch carried only `wip:` commits (the authoring session's checkpoints `11fa6b601`, `37a683104`, plus fold checkpoints), so the fallback returned the range's own first `wip:` subject. Plan-authoring branches are structurally all-`wip:` (wip: checkpoints are the plans skill's checkpoint shape), so for plan landings the degenerate path is the common case, not an edge case.

## Why it keeps happening

The guard prices only the common tip case (a real message sitting under a trailing wip: checkpoint); authoring practice makes whole ranges of wip: subjects, and nothing fails closed when no candidate subject qualifies.

## Candidate directions

Skip to the first non-`wip:` subject in the range, or fail closed requiring an explicit message when none qualifies. Either change is a script edit and needs the admission witness per the Machinery admission protocol; this row's single incident is in-repo only and does not qualify alone.

## Second witness (2026-12-05)

The Claude overlay child-dispatch plan landed on main as `2ac095f6d` with subject "wip: claude runtime child duty coverage plan draft". Observed: the authoring child reported that `land_squash.sh` kept the first checkpoint subject, and `git log` on main shows that subject. Nothing amended it; the archive commit `9eb1caace` landed after it with a proper subject. This is the all-`wip:` plan branch shape this row names, so the single in-repo witness is now two. Still below the recurrence threshold of 3.
