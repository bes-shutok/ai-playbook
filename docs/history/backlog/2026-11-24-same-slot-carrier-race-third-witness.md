---
worth: yes
reason: re-triaged 2026-11-25: operator answered the same-slot race question (e7ed334f5: lookup-before-arming plus a select-next condition sanctioned); the carrier-arming preference skill-text amendment is still owed
where: agents/skills/maintenance/scheduling.md
added: 2026-11-24
seen: 5
level: cause
---
# Backlog: same-slot twin carriers raced the author walk a third time; a decline decided minutes earlier nearly executed against the winner's live claim

- **Skill/step:** the scheduling lane that arms and fires authoring carriers (`agents/skills/maintenance/scheduling.md`, one-child-per-lane and clocked-child rules); the authoring walk's Pass 1 decline and Pass 2 availability rules as delivered in the authoring payload

## Observed versus expected

Expected: two same-slot author carriers share one queue safely because the branch-is-claim rule and the availability pass make a claimed entry unavailable. Observed 2026-11-24 at 22:00 WET: the repository's author carrier and its same-slot twin fired together (carriers are armed without a duplicate-lookup pass per the standing operator preference). Both sessions walked the queue's single entry. The twin's session claimed it at 22:05 (a `plan/<slug>` branch plus an authoring worktree, facts transfer-in done, no plan bytes yet), while the second session had already completed its Pass 1 evaluation and prepared a decline that would have deleted the entry file and its five origin rows. A disk re-check immediately before acting found the fresh claim; the session skipped instead and the walk ended 0/1 with no decline, no question file, and no rows deleted.

## Why it keeps happening

seen: 5 (the scheduling surface by the repository counter). The arming-side cause is on record and operator-owned: schedule asks arm fresh carriers without a duplicate-lookup pass by standing preference, so same-slot twins recur by design. The lessons corpus records the two earlier races (2026-10-18 and 2026-11-16) and notes both resolved through work-time disk re-derivation; this third instance adds the near-miss shape where a destructive disposition (the decline) was already decided when the claim appeared, and only the action-time re-check prevented it.
