---
worth: yes
reason: decline commits deleted the rows and entries carrying two operator-authorized fixes, so the answered authorizations sat outside every dispatch input set while authoring walks dry-exited on the empty queue
where: agents/skills/maintenance/SKILL.md
added: 2026-11-24
seen: 34
level: cause
plan: docs/history/plans/2026-12-03-answered-question-dispatch-restoration.md
---
# Backlog: an operator answer that authorizes a fix does not restore the dispatch artifacts the decline commit deleted

- **Skill/step:** the maintenance survey and authoring input set (`agents/skills/maintenance/SKILL.md`, the starvation-switch paragraph and the survey arms); the recurrence decline disposal (`agents/skills/maintenance/template-authoring.md` rider and the entry-deletion convention)

## Observed versus expected

Observed (2026-11-23 to 2026-11-24): two recurrence declines deleted both dispatch artifacts of the
items they routed to operator questions (commit f6266bff9 deleted the authoring-blueprint row and
entry; commit db81a8026 deleted the landing-mechanics-corpus-drift row and entry). The operator then
answered both questions, authorizing the fixes (the authoring-blueprint answer: "fix the sentence
now, changing nothing else"; the corpus-drift answer: "amend the nine rows now"; both recorded in
the question files, four more answered by commit c9830aebd). Nothing converted the answers back
into dispatchable artifacts: the authoring walks read `docs/history/prompts/plan/` (empty), the
exec lane reads ready entries and ad-hoc-eligible open rows (none carried these fixes), and the
twin 00:14 author carriers (automation-bc7d7ab2, automation-9ce476f4) both dry-exited 0/1 on the
empty queue while the two authorized fixes waited. A third witness of the same failure shape at
smaller scale: the meta-freeze sweep (commit d5a2d2145) deleted the plan-readiness
single-problem-reporting row as covered by the e7abdec40 simplification, while the checker's
first-failing-condition shape persists on disk (`scripts/plan_readiness.py` `check()`, "Return the
first failed condition"), so a declined-as-fixed row can also strand a live defect.

Expected: an operator answer that authorizes a fix leaves the fix dispatchable, in the same stream
that records the answer (the row restored, the entry re-emitted, or a survey record naming the
answer as the dispatch input).

## Suggested fix (this change)

Restoration performed by the 2026-11-24 session-patterns harvest: both deleted rows restored with
the operator decision recorded in-body, and exec-lane entries emitted for both authorized fixes
(`docs/history/prompts/exec/2026-11-24-template-authoring-rider-alignment.md`,
`docs/history/prompts/exec/2026-11-24-lessons-corpus-drift-nine-row-amendment.md`). The systemic
arm (teach the survey or authoring walk to read answered question files as a dispatch input) is a
skill-text change on a surface with seen 34 and is rejected here for the missing machinery-admission
witness: no incident outside this repository, and the recurrence-arbitration budget for the surface
is already spent. Re-open that arm only with a new witnessed incident of an answer stranding work
after this restoration convention exists.

Fourth witness (2026-11-25, the same shape after the restoration convention existed): the
decline commit 5f3e3804b deleted the harvest digest row and entry, and the 2026-11-24 question
prune had already emptied the question file's `for:` list. The operator answered
`docs/history/questions/2026-11-24-harvest-session-digest-recipe.md` on 2026-11-25 (recorded by
commit e7ed334f5), and the answer-recording turn did not restore the dispatch artifacts in the
same stream: it asked for the operator's go-ahead on the skill slug, so for several hours the
answer sat with no row and no entry. The same interactive session restored them after the
operator's confirmation (row `docs/history/backlog/2026-11-25-session-rem-skill-harvest-digest.md`,
plan-lane entry `docs/history/prompts/plan/2026-11-25-session-rem-skill.md`). The systemic arm
stays rejected: this is an in-repository incident, which the machinery admission protocol does
not count as a witness.

## Why it keeps happening

Why chain: the recurrence rule deletes dispatch artifacts at decline time (symptom); the question
file is the only home the answer lands in, and no step reads question files when selecting work
(mechanism); the decline-and-answer pair has no owner responsible for re-creating the artifacts,
so every answered recurrence strands its authorization until a harvest or the operator notices
(cause). The same shape lets a mass-decline sweep strand a live defect behind a misattributed
covering fix, because the decline rationale is not re-verified against disk at answer time.
