---
worth: yes
reason: the authoring blueprint's disposal sentence contradicts the plans lifecycle; the operator answered the routed question authorizing the by-reference alignment, so the fix is dispatchable again
where: agents/skills/maintenance/template-authoring.md
added: 2026-11-23
---
# Backlog: the authoring blueprint's pre-landing rider deletes origin item files; the plans lifecycle keeps them with plan: front matter

- **Skill/step:** the authoring child blueprint's pre-landing rider (`agents/skills/maintenance/template-authoring.md`); the plans lifecycle landing closeout (`agents/skills/plans/plan-lifecycle.md`)

## Observed versus expected

Observed: the blueprint's pre-landing rider orders "delete the plan's origin item file and this landing's own dispatch entry file ... as rider commits on the authoring branch", while the plans lifecycle orders each origin item file to stay in place carrying the plan path in its `plan:` front matter, with the landing deleting only its own dispatch entry file. Both sentences were introduced by the same commit (the 2026-11-22 no-shared-files model change), so the model change landed contradictory disposal shapes in its two homes. The same night's landed authoring practice follows the lifecycle shape (origin rows standing as covered-pending-execution, dispatch entries pruned), and the authoring walk's covered/gone detection reads standing origin rows, so the blueprint clause contradicts the procedure of record, the witnessed practice, and the selection machinery that depends on it. Expected: one disposal shape at the authoring landing; the blueprint rider aligned to the lifecycle (origins stay and gain `plan:` front matter; only the landing's own dispatch entry file is deleted).

## Mechanism

Two homes state the origin-file disposal for the same landing boundary. An authoring session following the blueprint literally deletes rows the lifecycle keeps, breaking the `plan:` front-matter chain and the covered-state reads that the walk's availability checks and the pre-provision probes depend on.

## Expected

The authoring blueprint's rider states the lifecycle disposal: origin item files stay in place and carry the plan path in `plan:` front matter at the authoring landing; the landing deletes only its own dispatch entry file, with no receipt.

## Suggested correction

Amend the blueprint's pre-landing rider sentence in `agents/skills/maintenance/template-authoring.md` to the lifecycle shape, deferred by reference to `agents/skills/plans/plan-lifecycle.md` (never restated), so both homes state one disposal shape.

## Operator decision (recorded 2026-11-23)

The recurrence route (commit f6266bff9) carried this item to
`docs/history/questions/2026-11-23-authoring-blueprint-disposal.md`, and the operator answered:
"Author the alignment (Recommended): fix the sentence now, changing nothing else." The immediate
arm is authorized; the design-review-first and leave-both-homes arms were declined. The dispatch
artifacts (this row and its entry) were deleted by the decline commit while the question remained
open; the 2026-11-24 session-patterns harvest restored them so the answered authorization is
dispatchable again (class record:
`docs/history/backlog/2026-11-24-answered-question-dispatch-restoration.md`).

## Evidence

- The two conflicting sentences, byte-verified 2026-11-23 from the working tree and the branch tip (one hit each way): the blueprint rider ("delete the plan's origin item file ... as rider commits on the authoring branch") and the lifecycle closeout ("each origin item file stays in place and carries the plan path in its `plan:` front matter").
- Joint introduction: both sentences first appear in the same landing commit of the 2026-11-22 model change (verified with a pickaxe search over both paths; both counts 1 at the tip).
- The same night's landed practice: origin rows standing as covered-pending-execution with dispatch entries pruned (the scheduler state file's 2026-11-20 and 2026-11-22 turn notes).
- The selection machinery's dependency: the authoring covered/gone gate and the pre-provision actionability probe read standing origin rows and plans-root coverage.

## Second witness (2026-11-29, execution pick)

The alignment still stands unlanded and the conflict re-fired on the plans lane's own product: the
lessons-corpus scoping plan's authoring child pruned the plan's origin row at its authoring landing
(ea59a47e7, "riders deleted the origin row and the dispatch entry") although the plan's own
Disposition assigns the row deletion to the execution landing ("the exec lane closes the row in the
archive commit"). The dead row left the plan header's `Cause evidence:` token unresolvable, so the
exec pick's certification oracle refused `needs-operator: Cause evidence ... does not resolve` and
held the plan at survey time; the 05:00 WET exec carrier repaired the drift by restoring the row
verbatim from git history on the run branch (commit 64a816f0e) to keep the certified plan bytes
untouched, with the row's real deletion now riding the run's own archive commit as the plan orders.
Sharper consequence versus the first witness: beyond the covered-state reads, the premature deletion
now breaks the plan header's evidence tokens and converts the next dispatchable plan into a
needs-operator hold at pick time.
