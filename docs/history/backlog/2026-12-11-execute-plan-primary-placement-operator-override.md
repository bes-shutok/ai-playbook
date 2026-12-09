---
seen: 2026-12-11
level: Low
where: agents/skills/execute-plan/run-setup.md (Step 0.1, Phase 0) and placement-primary.md (Held-root test)
driving_force: correctness
---

# Execute-plan has no recorded path for an operator placement override under primary placement

## Observed vs expected

Under the primary placement, a docs-only repository had no `base_branch` fact and its
primary tree held two unrelated modified files that the operator wanted to keep out of
every commit. Phase 0 requires a clean tree for the Held-root test and a confirmed
`base_branch` for the claim, so the run had to stand down. The operator chose to add the
fact and run on the current branch with pathspec-only commits. The skill defines no
step for this: the override, the skipped `exec/` claim and the dirty-tree exception had
to be written into the manifest by hand. Expected: a named operator-override outcome for
Phase 0 that records the chosen branch, the skipped claim and the paths excluded from
commits.

## Witness

Witnessed 2026-12-11 in a documentation repository under `worktree_policy = "primary"`.
The stand-down came from the missing `base_branch` key and the dirty primary tree. The
run continued after one operator question; the manifest `run_base` line carried the
override text.

## Suspected root area

Phase 0 and `placement-primary.md` define only wait or stand down for a held root, and
a bootstrap interview for a missing `base_branch`. An informed-override outcome that
writes a fixed manifest line would close the gap without new machinery.

## Why it keeps happening

The skill assumes the primary checkout is clean between runs. A user who keeps review
files uncommitted in the same checkout meets the stand-down on every run.
