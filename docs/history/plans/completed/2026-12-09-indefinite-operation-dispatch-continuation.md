# Plan: Verify the ceiling-boundary walk, price size-bounded picks, and read progress into the occupied census

Backlog origins (scope of record):
- docs/history/backlog/2026-12-09-ceiling-boundary-walk-outcome-unverified.md
- docs/history/backlog/2026-12-09-no-size-bounded-unit-pick-under-partial-headroom.md
- docs/history/backlog/2026-12-09-occupied-claim-census-lacks-progress-evidence.md

Driving force: automation
Surface: agents/skills/maintenance/zcode-recurring-recipe.md and agents/skills/maintenance/zcode-dispatch-ladder.md. Also agents/skills/maintenance/decisions.md and agents/skills/maintenance/survey-arms.md. Also agents/skills/maintenance/template-execution.md. Also scripts/scheduler_state_verify.py and scripts/test_scheduler_state_verify.py.
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-09-indefinite-operation-dispatch-continuation.md
Cause evidence: the three origin rows above
Machinery admission: witness docs/history/questions/answered/2026-12-09-indefinite-operation-dispatch-continuation.md. The operator's verbatim direction approves the continuation remedies and the row family's net growth. Expected catch frequency: every ceiling-boundary or occupied-deferral turn holding dispatchable work with abundant quota. Witnessed on three consecutive nights (2026-12-07 through 2026-12-09). False-positive cost: one plan plus one reader or payload arm per machinery arm. The byte-budget gate bounds that cost. Review date 2027-03-09. The landing report names the witness file.
Gate delta: none. The walk-outcome note and the verifier flag are report-only state checks. The size-bounded selection and pricing arm are decision inputs. The stall-suspect classification only schedules a re-decision. Takeover fences stay untouched. No gate, validator posture change, receipt, seal, pin, or ledger is added or promoted to blocking.
Plan review record: the review series .ai-playbook/reviews/2026-12-09-plan-review-indefinite-operation-dispatch-continuation-r*.md. The highest rN is authoritative, including any residual-findings list.
Execution budget: 1.5h total, largest task 0.6h
Executed: yes (53b8b8be0e985b3bc7f5121be2e5476839975823)

## Terms

- Ceiling boundary: the completed-pick boundary at or above the session's context ceiling. New unit picks are withheld there.
- Boundary walk: the ceiling-boundary exit walk (re-survey eligible work, the fresh-context dispatch ladder, the reset-anchored successor, the verified standing carrier).
- Walk-leg outcome: the state-note record of one walk leg's result. The recorded slots: the surveyed set, the create attempt or refusal, the successor id, or the operator-park route.
- Pick capability: a carrier's capacity to select and start a new unit in its own session. Firing alone is not pick capability.
- Size-bounded unit: a unit whose estimated parent-context cost fits the session's remaining headroom.
- Parent-context cost: the parent-session context a unit consumes (task dispatches, verification reads, review payload synthesis, archive and landing reads). It prices from run telemetry already on disk.
- Occupied claim: a plan branch claim another session holds that the census classes live.
- Progress signal: evidence of holder work beside claim freshness (task commits on the claim branch, a boundary record, or session telemetry recency).
- Stall-suspect: an occupied hold with no progress signal past a bounded window, carrying a recorded re-decision time.
- Parked dispatch: a pending dispatch record deferred with a park reason and a discharge duty.

## Why

Three witnessed idle classes left dispatchable work unpicked while the primary quota stayed abundant. First, on 2026-12-09 every parent fire from 05:04Z through 07:24Z recorded the compact-served-ceiling-boundary note with both lanes noop (origin row 1). One open plan sat unclaimed through that whole window. Nothing verifies the boundary walk ran. The verified standing carrier leg accepts the pick-blocked parent itself, whose persistent transcript never shrinks (run count 395 at 07:31Z). Liveness masks pick-incapacity. Second, selection is all-or-nothing. The 2026-12-08 22:41Z context-wall exit held nineteen uncovered rows and two unclaimed entries with 18 percent quota used. It picked nothing because no full unit fit the remaining headroom (origin row 2). No survey arm prices a candidate's parent-context cost. Third, the debugging-reuse claim sat from 00:46Z past 07:37Z with zero task commits. Freshness alone kept every picker off the plan. A parked dispatch decided 03:16:40Z rode undischarged past 07:31Z with no aging bound (origin row 3). Claim freshness alone cannot distinguish an alive-slow holder from a dead one.

## Gist & Examples

TLDR: verify the ceiling-boundary walk outcome, with a pick-capability bar on the standing-carrier leg and a verifier flag. Add size-bounded unit selection under partial headroom, with candidate cost pricing. Read progress signals into the occupied-claim census, with a bounded re-decision age for parked dispatches (driving force: automation).

Before: a ceiling-boundary turn can record the boundary note and skip every walk leg. No state-checkable trace catches that. The verified standing carrier leg accepts a carrier whose own transcript permanently sits at or above the ceiling. Lane selection picks a candidate only when a full unit fits. No arm prices a candidate's parent-context cost. The occupied census reads claim freshness as holder liveness. A parked dispatch rides undischarged indefinitely.

After: the ceiling clause walk records each leg's outcome in the state note. The recorded slots: the surveyed set, the create attempt or refusal, the successor id or the operator-park route. The verified standing carrier leg accepts only a carrier whose fresh-context estimate sits below the ceiling. `scripts/scheduler_state_verify.py` flags a ceiling-boundary turn note naming neither a verified handoff nor an operator-park record. When no full unit fits the remaining headroom, selection picks the largest unit that fits. That unit is a single-row investigate emission, a learn tail, or a one-task plan slice. The exit census names the priced candidates it declined. The occupied census reads progress signals beside claim freshness. A hold with no progress past a bounded window records stall-suspect with a re-decision time. A parked dispatch ages to a named re-decision instead of riding indefinitely. Takeover stays fenced by the foreign-claim fence and the D-9 verifiable-holder-death bar. The census only prices risk and schedules the re-check.

Edge cases: a walk leg refuses or cannot decide (the note records the refusal or unknown leg, and the operator-park route is the recorded disposition). The standing carrier's fresh-context estimate is unreadable (the leg records estimate-unavailable, cannot verify, and the verifier flags the boundary). Every candidate prices over the remaining headroom (the census names the priced set; the loop exits only when nothing dispatchable fits or nothing remains). A holder shows stale telemetry but fresh commits, or fresh telemetry but zero commits. The signal set is conjunctive. Either live signal keeps the hold within the bounded window. A stall-suspect holder resumes (fresh progress clears the classification at the next read). A parked dispatch is discharged or invalidated before its re-decision age (the existing discharge and invalidation arms keep ownership).

## Outcome

A ceiling-boundary turn either verifies a handoff or records the operator-park route. A permanently pick-blocked standing carrier can no longer verify itself. A session with partial headroom picks the largest unit that fits instead of exiting. The closing census names what was declined and why. Occupied holds carry progress evidence beside freshness, so an alive-slow holder keeps the lane. A dead holder becomes visible and re-decided on a bound. Parked dispatches age to a named re-decision instead of riding indefinitely.

## Assumptions

- The canonical ceiling clause lives inside the carrier prompt template block in zcode-recurring-recipe.md. Landing this plan legitimately changes the canonical template. The next listing-capable touch's drift sync updates the armed parent (the drift-sync duty owns that path).
- The state verifier stays report-only (schema unchanged). The new flag is a finding class, never a gate.
- The pricing arm derives cost classes from run telemetry already on disk (context checkpoint records and manifest updated stamps). No new telemetry surface is created.
- The byte-budget gate reports advisory ratchet rows for survey-arms.md and template-execution.md among the touched modules. The decisions.md row is advisory only (Part 4 pilot target). A change that tips any touched file past its cap or an advisory row deletes equivalent bytes in the same change.
- Content-matching contract tests stay green when additions append at the named paragraph ends. The readers: the bullet-marker prefix and substring assertions in `scripts/test_retry_claim_intent_preservation.py`, and the pinned content constants in `scripts/test_quota_wall_doctrine.py`. Each task names its insertion points.

Decision points requiring a grill: none remain.

## Standing constraints

- Never push to origin.
- Takeover semantics unchanged: the foreign-claim fence and the D-9 verifiable-holder-death bar bind, and the census classification never grants takeover by itself.
- No new gate, validator posture change, receipt, seal, pin, or ledger: every arm is report-only or a decision input.
- Stop semantics unchanged. The ceiling clause keeps its session-boundary role. The empty-queue and quota-pause stops are untouched. Size-bounded selection only chooses among units for a session that still holds pick capability.
- New arm wording stays tool-agnostic: runtime-specific primitive names appear only where the touched clause already uses them.

## Evaluation Criteria

**Quality dimensions:** walk-leg outcomes are truthful state records, not prose. The pick-capability bar reads the same cumulative-estimate primitive the ceiling clause uses. Pricing classes derive only from telemetry already on disk. Progress signals are conjunctive and bounded. Every arm names its insertion points.

**Done when:**

- A ceiling-boundary turn note records each walk leg's outcome. A boundary note naming neither a verified handoff nor an operator-park record produces a scheduler_state_verify.py finding with a focused-suite case.
- The verified standing carrier leg carries the pick-capability bar text. A carrier at or above the ceiling cannot satisfy the leg.
- The lane selection rules carry the size-bounded arm. The survey pricing arm names the cost classes and the declined set for the exit census.
- The occupied census reads the progress-signal set beside claim freshness. A no-progress hold past the bounded window records stall-suspect with a re-decision time. A parked dispatch carries the bounded re-decision age text in template-execution.md.
- The byte-budget gate passes with no blocking breach, and the validation commands pass.

**Ship when:** none; every condition above is repository-verifiable at landing.

## Review Scope

- agents/skills/maintenance/zcode-recurring-recipe.md (the ceiling clause walk in the carrier prompt template block)
- agents/skills/maintenance/zcode-dispatch-ladder.md (the verified standing carrier leg of the Child dispatch ladder)
- agents/skills/maintenance/decisions.md (the lane selection rules; the Occupied-lane chaining duty)
- agents/skills/maintenance/survey-arms.md (the survey census arms; the Branch-claim consult and the strand-liveness consult)
- agents/skills/maintenance/template-execution.md (the pending dispatch discharge duty)
- scripts/scheduler_state_verify.py (the ceiling-boundary flag)
- scripts/test_scheduler_state_verify.py (the focused cases)

## Tasks

### Task 1: verify the ceiling-boundary walk outcome and bar the standing carrier's pick capability (0.6h)

In `agents/skills/maintenance/zcode-recurring-recipe.md`, extend the ceiling clause walk inside the carrier prompt template block. Add the walk-outcome verification duty after the walk legs. Each walk leg's outcome lands in the boundary's state note (the surveyed set, the create attempt or refusal, the successor id, or the operator-park route). A boundary note therefore names either a verified handoff or the operator-park route. A leg that refuses or cannot decide records the refusal or unknown leg beside the route.

In `agents/skills/maintenance/zcode-dispatch-ladder.md`, add the pick-capability bar to the verified standing carrier leg. The leg accepts only a carrier whose fresh-context estimate sits below the ceiling, using the same cumulative-estimate primitive the ceiling clause uses. A carrier at or above the ceiling, or with an unreadable estimate, cannot satisfy the leg, and the leg records estimate-unavailable in that case. Leave the two pre-existing duplicate Ceiling-boundary re-bind leg bullets beside that leg byte-identical and untouched. The bar targets only the Context-wall successor walk bullet's verified standing carrier leg.

In `scripts/scheduler_state_verify.py`, add one finding class. A ceiling-boundary turn note is a note carrying the ceiling-boundary or compact-served-ceiling-boundary marker. A note naming neither a verified handoff nor an operator-park record produces a finding. Extend `scripts/test_scheduler_state_verify.py` with cases for the compliant note (both dispositions) and the flagged note.

Neither touched skill file sits over a cap today (zcode-recurring-recipe.md holds 59 bytes of headroom; zcode-dispatch-ladder.md sits under its cap). A change that tips either past its cap or an advisory row deletes equivalent bytes in the same change. The commit message records the deletion. A blocking breach is repaired the same way and never left standing.

### Task 2: add size-bounded unit selection with candidate cost pricing (0.5h)

In `agents/skills/maintenance/decisions.md`, extend the Step 3 lane selection rules (the D1 rule and the Exec-mode selection rule). When no full unit fits the session's remaining headroom, selection picks the largest unit that fits instead of exiting. That unit is a single-row investigate emission, a learn tail, or a one-task plan slice. The pick runs through the full guard set per unit. The arm composes with the starvation switch and never restarts a session the ceiling clause ended.

In `agents/skills/maintenance/survey-arms.md`, add the candidate cost pricing arm. Each candidate's parent-context cost is priced from run telemetry already on disk. The inputs: context checkpoint records and manifest updated stamps. The classes price fit against the remaining headroom. The exit census names the priced candidates it declined. No new telemetry surface is created.

survey-arms.md sits over its advisory ratchet cap and decisions.md over its advisory Part 4 pilot target. Delete at least an equivalent number of bytes in the same change (verbose citation prose is the first candidate). The commit message records the deletion. A blocking breach is repaired the same way and never left standing.

### Task 3: read progress signals into the occupied census and age parked dispatches (0.4h)

In `agents/skills/maintenance/survey-arms.md`, extend the occupied census (the Branch-claim consult and the strand and carrier liveness reads). Beside claim freshness, read the progress-signal set (task commits on the claim branch, a boundary record, or session telemetry recency). A hold with no progress signal past a bounded window (one cadence period, 2 hours) classifies stall-suspect with a recorded re-decision time. Fresh progress clears the classification at the next read. In `agents/skills/maintenance/decisions.md`, mirror the classification beside the Occupied-lane chaining duty so the re-decision time feeds the retry arm's detection shape. Takeover stays fenced by the foreign-claim fence and the D-9 verifiable-holder-death bar. The census only prices risk and schedules the re-check.

In `agents/skills/maintenance/template-execution.md`, extend the pending dispatch discharge duty. A parked dispatch ages to a named re-decision instead of riding indefinitely, the age being the bounded window above. The existing discharge and invalidation arms keep ownership of a target discharged or invalidated before the age.

Two of the three touched skill files sit over their advisory ratchet caps (survey-arms.md, template-execution.md). The third (decisions.md) sits over its advisory Part 4 pilot target. Delete at least an equivalent number of bytes in the same change for each (verbose citation prose is the first candidate). The commit message records the deletion. A blocking breach is repaired the same way and never left standing.

## Validation Commands

- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_verify.py -q` (focused state verifier suite, 59 existing cases plus the new ceiling-boundary cases)
- `python3 scripts/skill_text_budget.py --check` (byte-budget gate, blocking posture; advisory ratchet rows pre-existing)
- `bash scripts/check-no-em-dash.sh file <each touched .md>` (whole-file em-dash scan)
- `python3 scripts/check_sentence_length.py docs/history/plans/2026-12-09-indefinite-operation-dispatch-continuation.md` (the entry's sentence gate, pinned expectation: 0 sentences over 25 words)
- `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh` (exit 0 required)
