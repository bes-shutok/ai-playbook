---
worth: yes
reason: seven operator answers recorded and committed on 2026-12-05 sat unconsumed for ten to eighteen hours while the night fleet idled at 1-12 percent quota; no survey or dry-exit surface reads the questions directory for recorded answers
where: docs/history/questions/; agents/skills/maintenance/survey-arms.md (Step 1 reader set); agents/skills/maintenance/SKILL.md (dry-exit census)
added: 2026-12-06
seen: 1
level: cause
plan: docs/history/plans/2026-12-06-indefinite-operation-idle-causes.md
---
# Recorded operator answers need a standing consumption arm in the loop

## Observed versus expected

Seven question files under docs/history/questions/ carry non-empty frontmatter answers recorded and committed 2026-12-05 between 14:34 and 22:25: the G2 freeze scope (lane-scoped), the narrow children-record repair admission, the occupied-pick follow-on arm promotion, the memory-index consolidation pass, the fired-carrier delivery-continuity duty, and two session-rem dispositions. Every carrier of the following night surveyed and none consumed them: those approvals unblock real work (the G2 rescope, the state-repair admission, the arm promotion), and the work stayed undone while six carriers reported dry or stood down. The files also never disposed to answered/. The recording leg is already fixed (4000edc35 anchors answer recording to the run's own landing path; the 2026-12-03 split-commit row covered the disposal split), so this row covers the next leg: consumption.

Expected: the survey, the dry-exit census, or both scan docs/history/questions/*.md for a set answer field, dispose the file to answered/, and route each answer's work into the lane that owns it - or at minimum name the sanctioned-pending set in every closing census so the next primitive-capable session picks it up without a dedicated operator-prompted session.
