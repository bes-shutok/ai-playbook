---
worth: yes
reason: a plan-authoring claim branch that stopped keeps its plan-lane prompt entry occupied, and an unlanded backlog closure sits on a work branch; no step lands, releases, or retires an unlanded task branch
where: agents/skills/maintenance/survey-arms.md (Branch-claim consult), agents/skills/plans/SKILL.md (branch claim), agents/skills/done/SKILL.md (closeout)
added: 2026-12-16
seen: 1
level: cause
---
# Unlanded task branches have no disposition owner

## Observed versus expected

Observed (2026-12-16):
- `plan/review-duty-keyed-to-workflow-name` holds four unmerged WIP checkpoint commits, dated 2026-12-09 to 2026-12-11 (`e8a25d2cf`, `e6df3ce06`, `a52bf2bed`, `fd630e3b5`). It has no worktree and no plan file. Its plan-lane prompt entry, `docs/history/prompts/plan/2026-12-09-review-duty-keyed-to-workflow-name.md`, is still present, so the item was never consumed.
- `work/close-answer-placement-row` holds one unmerged commit, `4f2bd2153` (2026-12-16), which closes a backlog row as covered. Nothing landed it. Its creator is not identified.

Expected: every unlanded task branch ends in a named disposition: landed, removed with its tip preserved in a verified archive, or kept with a named owner and reason.

## Why it keeps happening

The branch is the claim. The maintenance survey treats any matching `plan/*`, `work/*`, `exec/*`, `fix/*`, or `adhoc/*` branch as occupied (`agents/skills/maintenance/survey-arms.md`, Branch-claim consult). An approved stall-release arm exists (`docs/history/plans/completed/2026-12-07-claim-stall-release-arm.md`, extended by `docs/history/plans/completed/2026-12-08-entryless-claim-stall-release.md`). It releases a stalled claim only after its binding set classifies the claim as stalled. The survey rule states that an empty binding set is unknown, never vacuous. The review-duty claim is five days old and still occupied, so the arm either did not classify it or classified it unknown. The empty-binding rule is the first suspect. This is not yet verified. The scheduler state file records the review-duty prompt as claimed across several turns, with no child binding named in the entry.

## Scope and related rows

- `2026-12-14-ad-hoc-landing-leaves-worktree-and-branch` covers teardown after a successful landing. This row covers branches that never reach a landing.
- `2026-12-14-execution-child-closeout-and-unmerged-delete` covers force-deleting an unmerged tip. This row covers leaving an unmerged tip with no disposition.
- `2026-12-16-answer-recording-ignores-worktree-first-placement` covers answer recording in the primary checkout. It may explain the `work/close-answer-placement-row` commit, which this row has not confirmed.

## Witness

Witnessed 2026-12-16 in this repository, from `git branch --no-merged main` and `git log main..<branch>` on the two branches above.
