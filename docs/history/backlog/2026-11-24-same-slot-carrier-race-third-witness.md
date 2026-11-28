---
worth: yes
reason: re-triaged 2026-11-25: operator answered the same-slot race question (e7ed334f5: lookup-before-arming plus a select-next condition sanctioned); the carrier-arming preference skill-text amendment is still owed
where: agents/skills/maintenance/scheduling.md
added: 2026-11-24
seen: 6
level: cause
---
# Backlog: same-slot twin carriers raced the author walk a third time; a decline decided minutes earlier nearly executed against the winner's live claim

- **Skill/step:** the scheduling lane that arms and fires authoring carriers (`agents/skills/maintenance/scheduling.md`, one-child-per-lane and clocked-child rules); the authoring walk's Pass 1 decline and Pass 2 availability rules as delivered in the authoring payload

## Observed versus expected

Expected: two same-slot author carriers share one queue safely because the branch-is-claim rule and the availability pass make a claimed entry unavailable. Observed 2026-11-24 at 22:00 WET: the repository's author carrier and its same-slot twin fired together (carriers are armed without a duplicate-lookup pass per the standing operator preference). Both sessions walked the queue's single entry. The twin's session claimed it at 22:05 (a `plan/<slug>` branch plus an authoring worktree, facts transfer-in done, no plan bytes yet), while the second session had already completed its Pass 1 evaluation and prepared a decline that would have deleted the entry file and its five origin rows. A disk re-check immediately before acting found the fresh claim; the session skipped instead and the walk ended 0/1 with no decline, no question file, and no rows deleted.

## Why it keeps happening

seen: 6 (the scheduling surface by the repository counter). The arming-side cause is on record and operator-owned: schedule asks arm fresh carriers without a duplicate-lookup pass by standing preference, so same-slot twins recur by design. The lessons corpus records the two earlier races (2026-10-18 and 2026-11-16) and notes both resolved through work-time disk re-derivation; this third instance adds the near-miss shape where a destructive disposition (the decline) was already decided when the claim appeared, and only the action-time re-check prevented it.

Witnesses 2026-11-29 (session-rem day folder 2026-11-29; zcode sessions sess_553fee08, sess_ab98298d, sess_c1ac55d8, sess_c9ebbe11): the sanctioned lookup-before-arming pass is now practiced and still does not close the twin window for batched asks. A parallel batch of scheduling sessions (2026-11-28 18:22 to 18:26 WET) armed two 01:00 WET exec twins for 2026-11-29 (automation-06a91ce8, automation-4cbfaa77) and two 04:00 WET exec twins (automation-395ae863, automation-e4ebe5b3); each session ran the pre-arm listing first, but the listing ran before its sibling's create existed, so no listing could see the twin. The 01:00 pair raced at fire time and the loser was refused the branch claim and stood down (work-time re-derivation held; one arming session named the twins to the operator and no carrier was deleted). The still-owed carrier-arming amendment must price this parallel-create race window, which a serial duplicate-lookup cannot cover; the batch also stacked nine same-night exec and author carriers whose later fires mostly stand down on an empty dispatchable set.
