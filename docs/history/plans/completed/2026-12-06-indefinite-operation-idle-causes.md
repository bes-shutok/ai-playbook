# Plan: indefinite-operation idle causes repair

Backlog origins (scope of record):
- docs/history/backlog/2026-12-06-parent-ceiling-reads-cumulative-transcript-loop-stands-down.md
- docs/history/backlog/2026-12-06-answered-questions-sit-unconsumed-no-consumption-duty.md
- docs/history/backlog/2026-12-06-idle-exits-surface-no-operator-input-debt-digest.md
- docs/history/backlog/2026-12-06-truncated-fleet-listing-defeats-parent-verification.md
- docs/history/backlog/2026-12-05-race-loser-idles-window-no-armed-follow-on.md

Driving force: automation
Surface: agents/skills/maintenance/zcode-recurring-recipe.md, agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/SKILL.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 yes, T4 yes
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-indefinite-operation-idle-causes-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 3.5h total, largest task 1h
Executed: yes (6df9a52da4b4de12071ec7b83259512d0ecf58fb)

## Terms

- Ceiling clause: a carrier payload rule bounding a session by its context measure; the reshaped parent form (Task 1) makes it a session boundary at a completed-pick boundary that never refuses a turn's service.
- Cumulative transcript: the sum of every persisted record of one session since it started. The sanctioned char-count proxy sums it and never drops when the session compacts.
- est_: a label marking a token estimate read at roughly four characters per token.
- Turn-serve refusal: a fired turn that ends without serving its scheduler duties because a pre-turn condition read as blocking.
- Session boundary: an exit that ends the session's service at a safe boundary; the next fire or carrier re-enters with fresh context.
- Completed-pick boundary: the end of one executed or authored unit, where the continue-loop condition re-decides.
- Consumption arm: a standing reader that finds a recorded operator answer, disposes the question file to the answered folder, and records the answer's work.
- Sanctioned-pending set: recorded operator approvals whose work no session has started.
- Operator-input digest: one consolidated state note line at a dry, stand-down, quota-pause, context-wall, or ceiling-boundary exit naming the operator input debt.
- State-attested liveness witness: a parent turn's own write into the scheduler state file inside one cadence period, accepted beside a listing as evidence the parent lives.
- Cadence period: two hours, the rearm-on-touch check's period.
- Follow-on arm: the authoring-blueprint arm at the all-claims-held boundary that orders one bounded follow-on carrier at the claim-release horizon when every pick target is claim-held (post-promotion semantics landed by Task 5).
- Lane-switch condition: the operator's answer condition that a session ordered into an impossible lane switches to the other maintenance duties.
- Create-ordering: the promoted posture in which the follow-on arm orders the carrier create instead of only recording a proposal.
- Loop carve-out: the payload rule that a session's own re-arm, successor, and quota-pause duties stay callable when other automation creates are banned.
- Reload-and-re-derive: the payload preamble that reloads lane skills and context, then re-derives plan, claim, and loop state from disk.
- Dry exit: a stop taken when the eligible candidate set reads empty after the full skip scan.
- Stand-down: a stop taken while dispatchable work exists but a hold binds.
- Disposition (question file): the keep arm moves an answered file to docs/history/questions/answered/; the remove arm deletes it under the plan-lifecycle rule.
- Warning-only posture: the follow-on arm's pre-promotion stance that records a proposal without ordering the create.
- Payload template: the recipe's canonical carrier prompt text in zcode-recurring-recipe.md that arming composes from.
- Arming path (parent re-arm flow): the recipe's parent re-arm and pending_rearm discharge flow that stamps the payload template into the parent carrier record; successor and one-shot child payloads compose their own payload shapes and stay outside it.
- Drift-sync: the in-place update that keeps a live parent carrier's prompt and cadence canonical.
- Verify-first re-arm: the re-arm discipline that consults the scheduler state file first and verifies a live parent before any mutating repair.
- Sanction ask: an operator question file that gates a plan's landing or execution until its answer is recorded.
- Claim-release horizon: the earliest fire time at which a held claim is expected to have released, priced by the Occupied-lane chaining duty's slot arithmetic.
- Rider commit: a targeted commit that lands a landing side duty (origin-row front matter, entry disposal, survey disposal) beside the work that produces it, on the authoring branch for landing riders.

## Why

The loop idled two nights at 1 to 12 percent quota while recorded operator direction stood ready. The parent carrier refused turns on a cumulative estimate, recorded answers sat undisposed and unrouted, exits left no consolidated debt view, the re-arm could not verify the live parent through a truncated listing, and race losers exited without handing off their unused windows. Each defect has a recorded witness from the night of 2026-12-05 to 2026-12-06.

## Gist & Examples

TLDR: five loop-reader and payload repairs make the maintenance loop serve recorded work instead of idling, because the automation force wants the loop to run itself.

Before: a parent turn reads est_ above the ceiling from its cumulative transcript and writes a stand-down note without serving the turn, while the primary window sits at 1 to 12 percent used. After: the same turn serves its compact state-first duties, records the boundary, and exits at the next completed-pick boundary; only a new unit pick is withheld.

Before: seven question files carry recorded answers committed 2026-12-05; no survey reads the directory, so the files sit undisposed and their approved work stays undone. After: the survey's consumption arm disposes each answered file to answered/ and records the answer's work in the sanctioned-pending set, which the next lane selection reads.

Before: the operator learns of an idle night only by asking, then re-derives the debt from the state file, question files, plans, and carrier notes. After: every dry, stand-down, quota-pause, context-wall, or ceiling-boundary exit appends one consolidated digest line naming the empty-answer asks, the work each one holds, and the sanctioned-pending set.

Before: a truncated fleet listing leaves the verify-first re-arm unable to decide, so drift-sync stays suppressed while the parent fires hourly. After: a parent turn's own state write inside one cadence period verifies liveness beside the listing, and the truncation is recorded in the bound.

Before: a race loser dry-exits at 1 percent quota with 292 minutes left. After: the promoted follow-on arm orders one bounded, fit-tested carrier at the claim-release horizon, and a session ordered into an impossible lane switches to the other maintenance duties.

Edge cases: a session whose toolset lacks automation create primitives still records the follow-on as a park with its payload copy (the reduced-toolset terminal rung); a question file whose answer approves machinery is disposed, never deleted; the three sanction asks with empty answers stay untouched and operator-only.

## Outcome

The maintenance loop serves recorded operator direction across consecutive turns without idling on a cumulative estimate, undisposed answers, an unverifiable parent, or an unpriced race loss.

- A parent turn at or above the ceiling still serves its duties and exits at a boundary; the turn supply no longer stops while quota is abundant.
- Recorded answers reach the lanes that own their work on the next survey after recording.
- One digest line answers the operator's "why did nothing run" question without re-derivation.
- Verify-first re-arm decides state-first when the listing cannot see the parent record.
- A race loser's window arms a real carrier or switches lanes instead of ending.

Gate delta: additions priced against the operator resolution recorded in docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md and docs/history/questions/2026-12-05-promote-occupied-pick-follow-on-arm.md (frontmatter answer), with per-task admission fields in Standing constraints. Additions: one survey reader arm (question-answer consumption, Task 2), one census naming duty (Task 2), one digest note duty in three closing-report homes (Task 3), one accepted-evidence widening in the verify-first re-arm (Task 4), one posture promotion from warning-only to ordering (Task 5). Removals and simplifications: the live record's pre-turn ceiling refusal semantics are superseded by the session-boundary semantics Task 1 adds to the template (the in-repo retirement surface is the Ship-when drift-sync follow-up; the template itself carried no clause to remove), the warning-only posture text leaves template-authoring.md (Task 5), the un-promoted mirror sentence leaves decisions.md (Task 5). New refusal classes: none; the digest and census duties are write duties, never gates. Blocking review-layer steps: the standing plan-review rounds only, existing machinery. Every machinery arm carries the admission fields and pays the byte-budget gate.

## Assumptions

- The five origins share one defect class, the loop idling despite abundant quota; basis: the entry roster, sixteen state stand-down notes from 18:01Z through 08:00Z, six hand-armed carriers, three held plans, seven unconsumed answers.
- The parent payload's repo text home is the payload template in zcode-recurring-recipe.md, which today carries no ceiling clause; the clause exists only in the live record automation-8714ad41's prompt (the aging copy origin 1 names), and updating that live record is an operator-side surface action with no in-repo primitive; Task 1 adds the corrected clause to the template so future parent re-arms carry it; basis: origin 1's where line naming the runtime record, and the recipe's arming path.
- Task 1 picks the fresh-session-per-turn shape; pricing basis: the current-context meter needs a runtime meter the char-count proxy cannot provide (operator runtime ask, origin 4); the fresh-session successor at the ceiling needs a create primitive repeatedly witnessed absent in saturated automation-born sessions; the fresh-session-per-turn shape needs only payload text, and the state file is already the disk-truth memory.
- The lane-switch condition reads the operator's verbatim answer: "sure we can promote, but if all plans are taken and there is nothing to execute the session should switch to authoring instead. The idea of maintenance be able to exec and auth was that it will consciously select what is more appropriate now. So even if operator ordered one thing it's ok for maintenance skill to switch to other duties if the ordered thing is not possible to process"; basis: docs/history/questions/2026-12-05-promote-occupied-pick-follow-on-arm.md frontmatter answer field.
- The sanction asks with empty answers (budget-pause lean-check, pre-review-sweep payment) stay untouched; basis: docs/history/plans/completed/2026-12-04-operator-question-frequency-standing-defaults.md records the operator-only decision class, and the entry's Prompt paragraph binds it.

Decision points requiring a grill: none remain.

## Standing constraints

- Admission fields for every machinery arm in this plan: witness, the operator's approving answered questions (docs/history/questions/answered/2026-12-04-indefinite-operation-carrier-composition.md, whose for: list names this plan and approves the loop-repair family, and docs/history/questions/2026-12-05-promote-occupied-pick-follow-on-arm.md approving the Task 5 arm specifically; the 2026-12-05/06 idle night in the roster is the motivating incident, not the sole witness, per the Machinery admission protocol); expected catch frequency, every night after the carrier's transcript passes the ceiling and every answer recorded outside a dedicated session; false-positive cost, one authoring plan plus one payload patch or reader arm per machinery arm; sunset or review date, 2027-03-06. Each task cites this block in one line; the narrative stays in the entry and the origin rows.
- Byte-budget payment: every file this plan grows past its cap deletes equivalent bytes in the same change per scripts/skill_text_budget.py; the gate's breach report is the record; no separate growth-debt note is added.
- Operator-only decisions stay operator-only: no arm in this plan answers an empty sanction ask, edits an answer's bytes, or disposes an unanswered file.
- Tool-agnostic wording: every edited skill text describes behaviors by intent, never a specific agent's tool names.
- Land the rule, not the story: operative text cites each witness in at most one line; the incident narrative stays in the origin rows and the entry.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: each edited reader or payload clause handles its given/expects witness without changing any unrelated guard's semantics.
- Consistency: the five repairs reference each other by term name only (sanctioned-pending set, operator-input digest), never restating a peer's mechanics.
- Simplicity: each addition names the section it extends; no new state field, automation primitive, or gate lands beyond the digest note line and the reader arm.
- Maintainability: operative text cites witnesses in at most one line per the standing constraint.

**Done when:**
- The payload template's ceiling clause states the session-boundary semantics and the pricing of the three shapes is recorded in the plan text.
- The survey consumption arm disposes an answered file in a targeted rider commit and records the sanctioned-pending set; the closing census names the set.
- Every dry, stand-down, quota-pause, context-wall, or ceiling-boundary exit path in the closing-report homes appends the digest line.
- The verify-first re-arm accepts the state-attested witness and records the fleet-listing primitive read ask in one line.
- The follow-on arm orders the create and carries the lane-switch condition; the warning-only posture text and the un-promoted mirror sentence are gone.
- The four validation commands exit 0 on the touched set.

**Ship when:**
- The live parent record automation-8714ad41 carries the reshaped clause; evidence owner: the operator or the next primitive-capable session through the drift-sync surface; closure condition: a listing or state-attested read shows the new wording in the live record. This is an operations follow-up, class OPERATIONS_FOLLOW_UP, evidence sources: the recipe's drift-sync section and the scheduler state file's parent fields.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code (skill and template text):**
- agents/skills/maintenance/zcode-recurring-recipe.md (Task 1, Task 4)
- agents/skills/maintenance/survey-arms.md (Task 2)
- agents/skills/maintenance/SKILL.md (Task 2, Task 3)
- agents/skills/maintenance/template-authoring.md (Task 2, Task 3, Task 5)
- agents/skills/maintenance/template-execution.md (Task 2, Task 3)
- agents/skills/maintenance/template-unblock.md (Task 3)
- agents/skills/maintenance/decisions.md (Task 5)

**Tests:**
- none named; docs and skill-text-only plan, grep and gate commands carry the verification evidence per the panel-selection boundary for docs-only diffs

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- the live automation record's prompt bytes; reason: runtime surface, no in-repo primitive, recorded as the Ship-when operations follow-up
- scripts/ code changes; reason: this plan edits operative skill text only, the byte-budget gate is run, not modified
- docs/history/backlog origin rows beyond the landing riders; reason: origin rows keep their bytes, the landing adds plan: front matter only

## Validation Commands

```bash
python3 scripts/plan_readiness.py docs/history/plans/2026-12-06-indefinite-operation-idle-causes.md
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/zcode-recurring-recipe.md agents/skills/maintenance/survey-arms.md agents/skills/maintenance/SKILL.md agents/skills/maintenance/template-authoring.md agents/skills/maintenance/template-execution.md agents/skills/maintenance/template-unblock.md agents/skills/maintenance/decisions.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py
```

### Task 1: the parent payload ceiling clause becomes a session boundary

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- agents/skills/maintenance/zcode-recurring-recipe.md

Primary class anchors:
- `Recurring automation recipe` in `agents/skills/maintenance/zcode-recurring-recipe.md`
- `Turn-start carrier re-arm` in `agents/skills/maintenance/zcode-recurring-recipe.md`

- [x] The payload template gains the session-boundary ceiling clause, scoped in its own opening words: "Context ceiling (scope: the recurring parent carrier payload; a session-scoped one-shot ask's ceiling keeps its hard session stop): the ask's ceiling token is a session boundary at a completed-pick boundary, never a turn-serve refusal. Measure per the Context measurement primitive at safe boundaries only. A cumulative estimate at or above the ceiling never refuses the turn: the fired session still serves the turn's compact state-first duties (context load, re-arm bookkeeping, survey, guards, lane decisions, state write) and records the boundary beside them. The estimate blocks only a new unit pick: at a completed-pick boundary whose reading sits at or above the ceiling, the session ends its service there, running the context-wall exit's walk (re-survey eligible work, then the fresh-context dispatch ladder, the reset-anchored successor, and the verified standing carrier in order) and recording the ceiling clause as the boundary reason beside the walk, in place of the walk's loop-exit:context-wall record; the loop-exit:context-wall token's trigger definition homes stay byte-intact. The next fire re-enters through reload-and-re-derive from the state file, which is the disk-truth memory, so no turn depends on the prior session's transcript. The ceiling boundary is a session boundary on the standing parent's cadence, a recorded D-18 exemption shape: the loop continues on the parent's next fire, the boundary reason records the ceiling clause, no loop-exit token records, and the closing loop-liveness line names the standing parent." [class: IMPLEMENTATION_REQUIRED]
- [x] The pricing of the three shapes is recorded in this plan and cited by the task in one line: the current-context meter rejected (needs a runtime meter the char-count proxy cannot provide; recorded as the operator runtime ask), the fresh-session successor at the ceiling rejected (the saturated session is automation-born and the create primitive is witnessed absent at that moment), the fresh-session-per-turn shape picked (cost: one fresh-context reload per turn; the state file is the disk-truth memory). [class: IMPLEMENTATION_REQUIRED]
- [x] The parent re-arm flow applies the clause: given the next parent re-arm or pending_rearm discharge, expects the composed parent payload carries the session-boundary wording from the template; successor and one-shot child payloads compose their own shapes and stay out of scope; and the live-record prompt update ask (the standing parent record automation-8714ad41's prompt, updated on the operator's runtime surface) is named in the recipe's drift-sync surface with the record id cited in one line. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a one-shot operator carrier (not the parent) whose payload carries the ceiling token, expects the reshaped template wording does not weaken the one-shot's own session stop; the template change names its scope as the recurring parent payload so a session-scoped ask's ceiling keeps its hard stop. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands; expect exit 0 on the touched file set. [class: REPOSITORY_TEST]
- Commit: `feat: ceiling clause becomes a session boundary in the parent payload template`

### Task 2: the question-answer consumption arm and the sanctioned-pending set

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- agents/skills/maintenance/survey-arms.md
- agents/skills/maintenance/SKILL.md
- agents/skills/maintenance/template-authoring.md
- agents/skills/maintenance/template-execution.md

Primary class anchors:
- `Step 1: survey` in `agents/skills/maintenance/survey-arms.md`
- `Cycle gate (durable pacing between cycles)` in `agents/skills/maintenance/SKILL.md`

- [x] A new survey reader arm runs once per survey: list the top-level question files under docs/history/questions/ (README files excluded; never the answered/ subdirectory); parse each file's frontmatter answer field; a set (non-empty) answer joins the consumption set; an empty answer joins the operator-input digest input (Task 3) with no disposal. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a top-level question file whose answer field is set, expects the arm disposes the file to docs/history/questions/answered/ in one targeted rider commit and records the answer's one-line work routing in the disposal commit message and the survey output's decision_reason summary strings, naming the lane that owns the approved work; the arm never edits the answer bytes and never dispatches the work itself. [class: IMPLEMENTATION_REQUIRED]
- [x] Each consumed answer's work is routed in the disposal rider commit: the arm emits one work-type-routed prompt entry per answer (the monitor's entry-file shape, the plan lane for machinery work; the emitted entry carries a Source line naming the consumed question file, which is the membership predicate) or names the live origin row or plan the answer unblocks; the sanctioned-pending set is disk-derivable at every read, its state path being the standing plan-lane entries carrying that Source line (or the named origins still open), drained by the existing entry duties when a session consumes the work; the survey output's decision_reason summary strings record the set's per-turn depth beside the queue-depth token (record-only, the class-token precedent); the closing census and the operator-input digest read the set fresh from disk at each exit, never from a prior turn's record; no new dispatch gate and no urgency-ranking edit lands. [class: IMPLEMENTATION_REQUIRED]
- [x] Given the dry-exit census duties in template-authoring.md (DRY-EXIT SELF-SERVE DUTY) and template-execution.md (SCOPED DRY-EXIT REPORT DUTY), expects every closing census names the sanctioned-pending set, an empty set named as empty, beside the existing census depths; the set's definition and the census naming sentence in SKILL.md stay the format home the two blueprint duties reference by term. [class: IMPLEMENTATION_REQUIRED]
- [x] Machinery admission sits in the arm text in one line citing the Standing constraints block; the arm's disposal commit is targeted (one file move plus the routing line), never a sweep. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands; expect exit 0 on the touched file set. [class: REPOSITORY_TEST]
- Commit: `feat: survey consumes recorded operator answers into the sanctioned-pending set`

### Task 3: the operator-input digest at every dry or stand-down exit

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- agents/skills/maintenance/SKILL.md
- agents/skills/maintenance/template-execution.md
- agents/skills/maintenance/template-authoring.md
- agents/skills/maintenance/template-unblock.md

Primary class anchors:
- `Step 7: weekly measurement rider` in `agents/skills/maintenance/SKILL.md`
- `FINAL STEP` in `agents/skills/maintenance/template-execution.md`
- `FINAL STEP` in `agents/skills/maintenance/template-authoring.md`
- `FINAL STEP` in `agents/skills/maintenance/template-unblock.md`

- [x] The digest duty states the line format once in SKILL.md beside the closing-report duties: `operator-input-digest|empty-asks=<comma-separated question file basenames or none>|held=<plan-or-row basename colon blocking ask basename pairs or none>|pending=<sanctioned-pending set basenames or none>`, appended to the notes[] array in the existing targeted-edit discipline at every dry, stand-down, quota-pause, context-wall, or ceiling-boundary exit, with the family's newest-30 retention cap per the array's existing per-family-cap shape. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a session exiting dry, standing down, or crossing the quota-pause, context-wall, or ceiling-boundary class, expects exactly one digest line lands in the scheduler state file's notes[] naming the empty-answer question files, the plans and rows each one blocks, and the sanctioned-pending set; a turn with no debt records the line with all three fields reading none. [class: IMPLEMENTATION_REQUIRED]
- [x] Each child blueprint's FINAL STEP closing-report contract (execution, authoring, unblock) gains the duty by reference (one line naming SKILL.md as the format home), never restating the format. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a quota-pause or context-wall exit, expects the digest lands with the exit's own records (the boundary write), so a wall never skips the debt view the operator reads the next morning. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands; expect exit 0 on the touched file set. [class: REPOSITORY_TEST]
- Commit: `feat: one consolidated operator-input digest line at dry, stand-down, wall, and ceiling exits`

### Task 4: the verify-first re-arm accepts a state-attested liveness witness

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- agents/skills/maintenance/zcode-recurring-recipe.md

Primary class anchors:
- `Recurring automation recipe` in `agents/skills/maintenance/zcode-recurring-recipe.md`

- [x] The verify-first re-arm's listing dependence widens: a parent turn's own write into the scheduler state file inside one cadence period (a carrier-liveness notes[] entry naming the parent's fire, or a next-turn write stamping next_turn_at for the parent's slot) is accepted beside the listing as listing-equivalent evidence for the verification step, and the drift-sync decision proceeds state-first; the witness attests liveness only: a truncated or unreadable live-record prompt still suppresses the drift-sync update per the recipe's existing truncated-prompt arm, never a blind write of the canonical prompt over an unreadable record. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a listing that ran but cannot decide (truncated before the parent record, unreadable), expects the bound records the truncation as a fourth pipe-delimited segment after the iso timestamp (parent-sync-unverified|<id>|<iso>|truncated-listing), keeping the structured first three fields the next touch's consumer parses byte-intact, and the state-attested witness decides the verification per the widened acceptance. [class: IMPLEMENTATION_REQUIRED]
- [x] Given no listing and no state-attested write inside the period, expects today's cannot-decide classification unchanged: no drift-sync mutation, the bound stands, the next touch re-observes. The live-bound suppression semantics stay byte-intact. [class: IMPLEMENTATION_REQUIRED]
- [x] The fleet-listing primitive read ask (a per-record read, a filter, or pagination on the fleet listing primitive) is named in one line in the recipe beside the widened acceptance, never as an in-repo work item. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands; expect exit 0 on the touched file set. [class: REPOSITORY_TEST]
- Commit: `feat: state-attested parent liveness witness beside the listing in verify-first re-arm`

### Task 5: the follow-on arm is promoted to create-ordering with the lane-switch condition

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- agents/skills/maintenance/template-authoring.md
- agents/skills/maintenance/decisions.md

Primary class anchors:
- `WORK-CONSERVATION CONTINUATION DUTY` in `agents/skills/maintenance/template-authoring.md`
- `Occupied-lane chaining` in `agents/skills/maintenance/decisions.md`

- [x] The occupied-pick follow-on arm in template-authoring.md orders the create: given the all-claims-held re-survey still reads all-claims-held and the quota probe reads continue, expects the duty arms one bounded, fit-tested follow-on one-shot at the claim-release horizon per the Occupied-lane chaining bullet's arm shape, slot arithmetic, coverage consult, and no-standing-retry guard, one arm per boundary; the create rides the loop carve-out in automation-born payloads. [class: IMPLEMENTATION_REQUIRED]
- [x] The mirror text flips to create-ordering in both directions in the same change: template-authoring.md's arm paragraph loses its warning-only posture sentence, and decisions.md's Occupied-lane chaining bullet's mirror sentence is rewritten to "the blueprint's all-claims-held leg carries this arm's child-side mirror as a create-ordering follow-on arm (agents/skills/maintenance/template-authoring.md, WORK-CONSERVATION CONTINUATION DUTY, the definition's one home); the duty's retry one-shot is taken at the blueprint all-claims-held boundary per that mirror" (the definition-home pointer stays; the until-promotion clause and the never-records-a-second-proposal clause are deleted, the no-second-arm guard living in the arm text itself); the promotion is this plan's landing. [class: IMPLEMENTATION_REQUIRED]
- [x] The lane-switch condition lands beside the promotion in the operator's verbatim words: a session ordered into an impossible lane (every pick target claim-held or operator-held, nothing executable) switches to the other maintenance duties, the mode machinery's starvation switch remaining the formal routing; the consciously-select intent is recorded in one line beside the promotion, never as a new selection algorithm. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a session whose toolset lacks the create primitive at the promoted boundary, expects the arm takes the reduced-toolset terminal rung (the park with its paired payload copy) exactly as today, so promotion never strands a window without a recorded carrier path. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a standing armed retry for the lane, expects no second arm; one arm per boundary; the fit test at the retry slot still binds exactly per the chaining bullet's branches (exit 0 arms inside the window; exit 3 with fits true and peak true arms firing at the retry slot; exit 2 arms at defer_to while defer_to stays inside the window; fits false, a defer_to past the window's reset, or a status-unknown or errored probe takes the park fallback). [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands; expect exit 0 on the touched file set, and the budget gate shows no unpriced growth past cap. [class: REPOSITORY_TEST]
- Commit: `feat: promote the occupied-pick follow-on arm to create-ordering with the lane-switch condition`
