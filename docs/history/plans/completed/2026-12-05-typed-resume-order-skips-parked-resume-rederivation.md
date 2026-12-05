# Plan: Typed resume order re-derives the mandate disposition before resuming

Backlog origin: docs/history/backlog/2026-12-05-typed-resume-order-skips-parked-resume-rederivation.md
Driving force: efficiency
Surface: agents/skills/maintenance/survey-arms.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-typed-resume-order-skips-parked-resume-rederivation-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (a56339f743701ada9fd2f2209527742940c17189)

## Terms

- Park: the durable scheduler-state record, with its payload copy, that a paused run leaves for a later resume (`pending_rearm` or `pending_dispatch`).
- Discharge: the act of taking a park and resuming the run it records, per the Parked-intent discharge duty.
- Typed resume order: a resume instruction the operator writes into the session that paused.
- Mandate disposition: the paused run's work state on disk: the park fields, the `children[]` notes, and the unit's landing state.
- Parked-intent discharge duty: the `agents/skills/maintenance/survey-arms.md` bullet that any session reading scheduler state runs before ending.

## Why

A typed resume order reads as a fresh walk today, so the resuming session repeats a mandate another session already finished. Lesson 213 (docs/maintenance/lessons/family-d.md) witnessed this three times in six weeks; the discharge duty lacks one arm on the typed path.

## Gist & Examples

TLDR: the Parked-intent discharge duty gains one arm that re-derives the mandate's disposition from the state file before a typed resume order takes any step, ending repeat walks of already-finished mandates, for efficiency.

Before: the operator types "resume" into the session that paused; the session probes quota and starts a fresh walk; a sibling session had discharged the park hours earlier, so the walk repeats landed work.

After: the same typed order first re-derives the disposition from the state file; a cleared park field, a `children[]` note naming the discharge, or a unit landed by another session stands the resume down with a report.

## Outcome

A typed resume order re-derives the paused mandate's disposition (the state file's park fields and `children[]` notes plus the unit's landing state on disk) before any step of that resume runs.

- A resume whose park field is already cleared stops with a report instead of repeating the mandate.
- A resume whose mandate another session discharged (a `children[]` note naming the discharge) stops with a report.
- A resume whose unit another session landed stops with a report.
- A typed resume whose re-derivation finds the park still set proceeds in the writer session as the operator-directed discharge of that park: the typed order is the override that authorizes the writer's own session, after the same re-derivation, and every other discharge guard keeps its written scope.
- The discharge duty's existing parked-field and tokened paths keep every guard and step they have today. The typed path reads exactly the three stand-down signals recorded here; the duty sentence names them exhaustively, so lesson 213's fourth signal (a removed worktree) stays on the lesson's own surface set and does not extend this arm.

Gate delta: adds one duty sentence (protocol depth) on the typed-resume resume path inside the Parked-intent discharge bullet; priced by the operator's standing answer on question frequency (docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md, whose `for:` list already names this plan, verified at authoring; the answer approves small priced net growth when the admission tests pass); removes nothing; every other refusal class, gate, and field unchanged. Admission tests recorded at execution (r1 fold): expected catch frequency every typed resume order into a session whose park a sibling already discharged (the lesson 213 repeat class); false-positive cost one delayed resume while the state-file re-derivation runs; review date 2027-03-05.

## Assumptions

- assume the three stand-down signals are exhaustive for the typed path: a cleared park field, a `children[]` note naming the discharge, and the unit landed by another session; basis: the origin prompts entry (docs/history/prompts/plan/2026-12-05-typed-resume-order-skips-parked-resume-rederivation.md) names exactly these three in its `Prompt:` section and its cause check records no fourth witness.
- assume the Parked-intent discharge bullet is the single home for the sentence; basis: the origin prompts entry's `Prompt:` section names that bullet.
- assume lesson 213 (docs/maintenance/lessons/family-d.md) stays history evidence cited once; basis: the origin prompts entry's `Admission:` section records the standing policy file, not the lesson, as the witness.
- assume the byte-budget gate is the paying instrument and the sentence is paid with tightening in the same file; basis: the origin prompts entry's `Prompt:` section and the repository guidelines' Skill text anti-growth rules.
- assume the standing policy file's `for:` list already names this plan; basis: direct read at authoring (docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md, `for:` entries name the backlog row and this plan path).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the re-derivation runs before any resume step; each of the three signals stands the resume down with a report naming the signal.
- simplicity: one sentence completes the duty; no new field, gate, or validator.

**Done when:**
- the Parked-intent discharge bullet names the typed resume order as a discharge path and orders the state-file re-derivation before any step of that resume.
- the three stand-down signals hold as written.
- `python3 scripts/skill_text_budget.py` exits 0 after the edit.
- the em-dash and public-hygiene gates exit 0 on the touched files.

**Ship when:**
- none; the change is operative on landing.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/survey-arms.md` (Task 1)

**Docs:**
- `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (review-only; the authoring read verified its `for:` list already names this plan)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/state-file.md`; reason: the park field paragraphs already carry the records the three signals read, and no schema change is in scope.

## Validation Commands

```bash
python3 scripts/skill_text_budget.py
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: Add the typed-resume re-derivation arm to the Parked-intent discharge duty

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/survey-arms.md`

Primary class anchors:
- `Parked-intent discharge` duty bullet in `agents/skills/maintenance/survey-arms.md`

- [x] The duty bullet names the typed resume order as a discharge path: given an operator resume instruction typed into the session that paused, expects the session to re-derive the mandate's disposition (the state file's park fields and `children[]` notes plus the unit's landing state on disk) before any step of that resume, the sentence naming the three stand-down signals exhaustively [class: IMPLEMENTATION_REQUIRED]
- [x] The three stand-down signals hold as written: given a cleared park field, a `children[]` note naming the discharge, or the unit landed by another session, expects the resume to stand down with a report naming the signal [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a typed resume order whose park a sibling session already consumed, expects no second walk of the mandate and one stand-down report [class: REPOSITORY_TEST]
- [x] The added sentence is paid by tightening in the same file: `python3 scripts/skill_text_budget.py` exits 0 after the edit [class: REPOSITORY_TEST]
- [x] Run → expect RED: the duty bullet carries no typed-resume re-derivation arm (read the bullet; no sentence names the typed resume order) [class: REPOSITORY_TEST]
- [x] Write minimal implementation: append one duty sentence to the Parked-intent discharge bullet, pinning every existing clause byte-unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the bullet names the typed resume order, the state-file re-derivation, and the three signals [class: REPOSITORY_TEST]
- [x] Commit: `feat: typed resume order re-derives mandate disposition before resuming` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- docs/history/backlog/2026-12-05-typed-resume-order-skips-parked-resume-rederivation.md: promoted by this plan (Backlog origin, scope of record); executed 2026-12-05, row deleted in this archive commit.

## Disposition of question file

- Resolution: operator; the operator decision of record is the standing answer docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md (answered 2026-12-04; it stays in answered/ as standing policy and its for: list named this plan's row and path).
- Operator answer: the standing default on question frequency, carried verbatim in the answered file; it approves small priced net growth when the admission tests pass, recorded for this addition in the Gate delta (execution r1 fold).
- Deciding commit: this plan's archive commit, 2026-12-05.
