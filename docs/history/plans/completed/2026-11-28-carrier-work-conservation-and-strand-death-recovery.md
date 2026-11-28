# Plan: Work-conserving carrier mandates and silent strand-death recovery

Backlog origins (scope of record):
- docs/history/backlog/2026-11-28-carrier-mandate-unit-cap.md
- docs/history/backlog/2026-11-28-silent-wall-death-strand-unresumed.md
Driving force: automation + efficiency
Surface: agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/survey-arms.md, scripts/execute_plan_runtime.py, scripts/test_maintenance_d17_continuation_scenarios.py, scripts/test_quota_wall_doctrine.py, scripts/test_strand_liveness.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-28-indefinite-carrier-work-conservation.md
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-carrier-work-conservation-and-strand-death-recovery-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.5h total, largest task 1.5h
Executed: yes (bb7538f91)

## Terms

- work-conserving mandate: a carrier mandate that, after its stated unit (a landed plan, an execution task, or a decline set), after a skip, or after a stand-down, re-runs its lane's selection (the authoring lane's D2 selection; the execution lane's Exec-mode selection rule, urgency-first) and keeps taking units while every stop condition holds.
- unit: one lane pick executed start to stop under the blueprint's full pre-work gate set (an authoring plan, an execution task, a decline set).
- stop condition: one of the conservation stops: the eligible set empty; the quota probe at or above the stop bound or reporting a pause decision; a merge or rebase in progress or the done lock not free (any pre-work-gate stand-down whose target stays eligible and unwritten pauses conservation for the boundary, the hold reason recorded, the boundary exiting through the dispatch ladder's park-with-payload route by reference); an operator-gated refusal; the failure cap tripped.
- explicit operator cap: a unit cap the operator's own ask states; it stays a hard session boundary and exits under the landed D-18 one-unit handoff direction.
- reset-anchored successor: the one-shot resume carrier armed at the probe's reset time plus the standing arming margin (agents/skills/maintenance/zcode-scheduling-primitives.md, Reset-anchored successor).
- strand: one carrier session's in-flight execution, its claim (the exec branch and the recorded per-run worktree), and its dispatch record, read together; the consult's strand set is every `children[]` entry of kind execute whose outcome reads nonterminal (pending, progress, or in_progress; the state file's recorded nonterminal value set) and whose claim branch or recorded worktree still stands.
- strand-liveness consult: the survey's exec-lane read that cross-checks a standing strand's owning session against the session store before the standing worktree counts as alive.
- session store: the runtime session database the facts document's `session_store_path` key resolves, the store the zero-turn census already reads.
- fire-ledger join: the automation-id to session-id resolution through the task-index fire ledger that the zero-turn census performs in `scripts/execute_plan_runtime.py`.
- stranded resolution: a standing strand the strand-liveness operation reads `stranded` under the deadness predicate pinned in Task 2; the survey's Strand-liveness consult arm dispatches the resume-shaped recovery when the arm's guard set (no park record naming the strand, no standing or recent resume dispatch for it) holds.
- D17 suite: `scripts/test_maintenance_d17_continuation_scenarios.py`, the region-scoped scenario-pin suite.

## Why

Nightly one-shot carriers stop at their payload unit caps while quota and eligible work remain, and a provider wall that kills a carrier session outright leaves its strand undispatched for hours, because every landed continuation duty runs on the dying session's own path and the observer side reads liveness only indirectly. The operator directed indefinite operation and approved work-conserving mandates plus the observer-side detector in the answered question file.

## Gist & Examples

TLDR: carrier blueprints gain a work-conservation continuation duty and the survey gains an observer-side strand-liveness consult, so leftover quota converts to units and silently dead strands dispatch for recovery without operator re-arming; the plan's driving forces are automation and efficiency, per the operator's answered question.

Before: five one-shot carriers across the 2026-11-27/28 windows each converted a slot into at most one unit; the survey turns recorded four eligible plans with fresh quota probes and dispatched nothing; the session-rem strand (the session-rem execution carrier) sat dead from 04:04Z to 08:23Z until a manual probe resumed it.

After: the same authoring pass overlap-skips its sole entry, re-runs its selection, finds the lane dry or takes the next unit, and ends on a recorded boundary instead of burning the slot; a carrier that lands its unit with window left takes the next eligible unit; the next survey consult dispatches a walled strand's resume at the wall's reset anchor.

Edge cases: an ask that states a unit cap keeps the cap as a hard boundary and exits under the landed D-18 one-unit handoff direction; a probe that errors or reads unknown keeps the dead-probe posture and the boundary records unknown; a missing store, schema drift, or an ambiguous session join reports the strand unknown and dispatches nothing; a task row that never reads terminal while its session went quiet stays outside the stranded predicate (the priced residual); session content fresh within the grace window reads live even beside a terminal task row; an entry recorded `in_progress` consults like any nonterminal strand; the Armed-arm spacing guard, the fleet cap, and the D2 queued-idle scoped fallback stay untouched.

## Outcome

Carrier sessions convert leftover quota into lane units, and silently dead strands are detected and dispatched from the observer side.

- After a unit (a decline set included), a skip, or a stand-down, an uncapped carrier session re-runs its lane's selection (the authoring lane's D2 selection; the execution lane's Exec-mode selection rule, urgency-first) and keeps taking units while every stop condition holds, each unit passing the full pre-work gate set at its own start.
- A wall or pause boundary writes the standing park records and arms the reset-anchored successor at the probe's reset time plus the standing arming margin before the exit.
- A standing exec strand whose owning session reads dead per the strand-liveness operation's pinned predicate resolves as stranded, and the survey's Strand-liveness consult arm dispatches the landed resume-shaped recovery, the quota-pause resume-carrier pairing (the strand's standing lineage resuming in place, never a fresh dispatch into the still-held claim), reset-anchored when the strand's task row's error attribution names a wall, under the arm's guard set.

Gate delta: adds the continuation duty sentence set in the two carrier blueprints and the strand-liveness consult (one survey read plus one read-only CLI operation), priced by the operator's answered question docs/history/questions/2026-11-28-indefinite-carrier-work-conservation.md (live answer 2026-11-28 approving the net growth; expected catch every carrier slot with leftover quota and every silent strand death, both recurring nightly under the one-shot fleet; false-positive cost one redundant probe, or one duplicate resume discharge refused by the consult's dedup guard and the park-discharge guard set; sunset/review 2027-02-28; the survey-arms.md growth rides an advisory pilot-over watch row, the file already over its Part 4 pilot target before this change, never a blocking breach); adds the two suites' scenario rows and one new hermetic verdict test file; names every removal: none, the Armed-arm spacing guard, the fleet cap, the D2 queued-idle scoped fallback, the prompts-lane overlap-skip rule, and the scheduler state schema all stay unchanged; no new refusal class, gate, or state field; conditions that pause dispatch or later work are the existing stop set, unchanged.

## Assumptions

- assume the continuation duty's definition home is `agents/skills/maintenance/template-authoring.md` and the execution blueprint defers by reference; basis: the origin entry names that home, and the QUOTA-PAUSE RESUME-ARM DUTY paragraph is the landed defer-by-reference shape in `agents/skills/maintenance/template-execution.md`.
- assume the strand's owning session id is derived by the existing fire-ledger join rather than a new additive `session_id` field on the dispatch record; basis: the zero-turn census in `scripts/execute_plan_runtime.py` already resolves the owning session from the task-index fire ledger, `agents/skills/maintenance/state-file.md` sits 365 bytes over its ratchet cap so any growth there requires paid deletions in the same change, and the approved Option 1 names the observer-side cross-check, not the field mechanism. Simpler-design comparison recorded per the maintenance-selected arm: the derivable join serves the row's "claim record names the owning session" intent with zero schema growth.
- assume the strand-liveness consult joins the survey's consult family as a fail-open, report-into-survey-output read; basis: the Carrier-liveness consult arm is the landed pattern with the same guard and fail-open semantics.
- assume the stranded dispatch is the resume-shaped pairing alone, no distinct drain leg; basis: the answered Option 1 names only "a dispatch", no strand-drain arm exists in operative text (r1 review fold), and the park-discharge duty's resume-shaped discharge is the landed adoption shape; the decision receipts below carry the answered question's decision outcomes, the Task 2 receipt preserving the origin row's drain-or-resume wording (the question file itself names only the dispatch), kept as the origin's record.
- assume an ask whose payload is silent about unit counts authorizes conservation; basis: the operator's 2026-11-28 indefinite-operation direction ("until no tasks remain or the five-hour limit") and the answered question's Option 1, explicit operator caps staying hard boundaries only when stated.
- Decision receipts carried from the answered question file (operator, 2026-11-28): work-conserving mandates behind explicit operator caps (affects Task 1); observer-side session-store cross-check dispatching drain or resume (affects Task 2); scheduler-side-only conservation rejected (Option 2); status quo rejected (Option 3).
Decision points requiring a grill: mandate shape: work-conserving mandates behind explicit operator caps (operator answer, docs/history/questions/2026-11-28-indefinite-carrier-work-conservation.md, 2026-11-28, Task 1); strand detector: observer-side session-store cross-check with drain-or-resume dispatch (operator answer, docs/history/questions/2026-11-28-indefinite-carrier-work-conservation.md, 2026-11-28, Task 2)

## Standing constraints

- No new automation class: successors and resume carriers ride the existing one-shot shapes (the dispatch ladder's delayMinutes form, recurring false) and the existing arming recipes; no new gate, refusal class, or scheduler state schema field is added.
- Land the rule, not the story: the incident narrative lives in the answered question file and the two origin rows; operative text cites them at most once.
- Duty text stays within the skill-text budget: `agents/skills/maintenance/template-authoring.md`, `template-execution.md`, and `survey-arms.md` each hold ratchet headroom; `state-file.md` is out of scope and gains no bytes.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every new duty clause names its existing anchor (the Quota leg's probe, the pre-work gates, the standing park records, the Reset-anchored successor shape) and creates no new automation primitive.
- behavior preservation: an ask that states a unit cap keeps today's terminal exit semantics; conservation changes only the uncapped default.
- detectability: the strand consult is fail-open; a live or unknown verdict dispatches nothing and blocks nothing, under the pinned deadness predicate.

**Done when:**
- `agents/skills/maintenance/template-authoring.md` carries the WORK-CONSERVATION CONTINUATION DUTY paragraph and `agents/skills/maintenance/template-execution.md` carries the by-reference defer paragraph, with the new D17 suite scenario rows green and the suite's existing scenarios untouched and green.
- The reset-anchored successor leg of the duty is pinned green in `scripts/test_quota_wall_doctrine.py`.
- `scripts/execute_plan_runtime.py` exposes the read-only strand-liveness operation with live, stranded, and unknown verdicts covered by `scripts/test_strand_liveness.py` under the pinned deadness predicate, and the D17 suite's strand consult scenario rows pin the `agents/skills/maintenance/survey-arms.md` arm green.
- `python3 scripts/plan_readiness.py docs/history/plans/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md` exits 0 with `OUTCOME: pass`.

**Ship when:**
- None: the change is repository-internal machinery with no external release surface.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/template-authoring.md` (Task 1)
- `agents/skills/maintenance/template-execution.md` (Task 1)
- `agents/skills/maintenance/survey-arms.md` (Task 2)
- `scripts/execute_plan_runtime.py` (Task 2)

**Tests:**
- `scripts/test_maintenance_d17_continuation_scenarios.py` (Task 1, Task 2)
- `scripts/test_quota_wall_doctrine.py` (Task 1)
- `scripts/test_strand_liveness.py` (Task 2) *(new)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/state-file.md`; no schema change by design, the fire-ledger join needs none
- `docs/maintenance/operator-directives.md`; the D-18 one-unit handoff direction is operator-owned and unchanged
- `agents/skills/maintenance/decisions.md` and `agents/skills/maintenance/guards.md`; the Armed-arm spacing guard, the fleet cap, and the D2 queued-idle scoped fallback stay untouched per this plan's Edge cases and Gate delta; the question file's Option 2 rejection records why the survey-side holds are not the fix surface
- `docs/history/plans/completed/`; completed history is immutable
- `agents/skills/maintenance/zcode-dispatch-ladder.md`; the consult rides the survey arm, not a ladder rung, and the ladder's dispatch routes are unchanged

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py scripts/test_strand_liveness.py -q
# the two D-18-drift witness reds are deselected below: pre-existing on main (2026-11-28), their resolution is the execution lane's anchor repair, never this plan's surface; run the suite whole once that repair lands
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q --deselect scripts/test_quota_wall_doctrine.py::test_witness_every_record_is_textually_unchanged_against_baseline_or_anchor --deselect scripts/test_quota_wall_doctrine.py::test_witness_every_committed_rewrite_is_a_constant_join
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/template-authoring.md agents/skills/maintenance/template-execution.md agents/skills/maintenance/survey-arms.md
bash scripts/scan-public-hygiene.sh
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/plan_readiness.py docs/history/plans/2026-11-28-carrier-work-conservation-and-strand-death-recovery.md
```

### Task 1: Work-conservation continuation duty in the carrier blueprints

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/template-execution.md`
- `scripts/test_maintenance_d17_continuation_scenarios.py`
- `scripts/test_quota_wall_doctrine.py`

Primary class anchors:
- `WORK-CONSERVATION CONTINUATION DUTY` paragraph in `agents/skills/maintenance/template-authoring.md` (new; the paragraph prefix literal is the anchor)
- `QUOTA-PAUSE RESUME-ARM DUTY` paragraph in `agents/skills/maintenance/template-execution.md` (existing; the landed defer-by-reference shape the new defer paragraph mirrors)

- [x] The authoring blueprint carries the `WORK-CONSERVATION CONTINUATION DUTY` paragraph, appended immediately after the QUOTA-PAUSE RESUME-ARM DUTY paragraph, at the duty block's tail before the closing fence: given a session whose mandated unit landed, or whose pick skipped, declined, or stood down, expects the duty to re-run its lane's selection (the lane's landed selection rule) and keep taking units while every stop condition holds: the eligible set non-empty, the quota probe below the stop bound per the Quota leg's continue decision, no merge or rebase in progress and the done lock free (a pre-work-gate stand-down whose target stays eligible and unwritten pauses conservation for the boundary, the hold reason recorded, exiting through the dispatch ladder's park-with-payload route by reference), no operator-gated refusal, no failure cap tripped; each unit passing the full pre-work gate set at its own start. [class: IMPLEMENTATION_REQUIRED]
- [x] The duty states the cap rule with the literal "a hard session boundary only when the ask states one": given an ask that states a unit cap, expects the session to end at the cap under the landed D-18 one-unit handoff direction; given an ask without one, expects conservation to govern. [class: IMPLEMENTATION_REQUIRED]
- [x] The duty states the wall leg: given a wall or a pause boundary reached during conservation, expects the standing park records written (the resume park carrying the quota-pause-resume token, the Quota leg's stop-threshold park carrying the stop-before-exhaustion token) and the reset-anchored successor armed at the probe's reset time plus the standing arming margin before the exit. [class: IMPLEMENTATION_REQUIRED]
- [x] `agents/skills/maintenance/template-execution.md` carries the by-reference defer paragraph named `WORK-CONSERVATION CONTINUATION DUTY`, mirroring the QUOTA-PAUSE RESUME-ARM DUTY paragraph's shape: given an execution carrier finishing its task, expects the same continuation through that defer, with the lane mapping naming the execution lane's own D1 rule selection re-run and the successor-dispatch duty composing unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] The D17 suite gains the `work_conserving_continuation` scenario row and its sites (the authoring duty paragraph, the execution defer paragraph), registered in the suite's expected-sites mapping test, with tokens naming the duty's owning clauses: Run → expect RED while the duty text is absent. [class: REPOSITORY_TEST]
- [x] Write the duty paragraph and the defer paragraph with the required literals from the checkboxes above. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the new scenario rows pass and the suite's existing scenarios stay green; in `scripts/test_quota_wall_doctrine.py` the two standing D-18-drift witness reds (`test_witness_every_record_is_textually_unchanged_against_baseline_or_anchor`, `test_witness_every_committed_rewrite_is_a_constant_join`; pre-existing on main 2026-11-28, resolution owned by the execution lane's anchor repair, never this plan's surface) stay unchanged if still red, the suite whole green once that repair has landed. [class: REPOSITORY_TEST]
- [x] `scripts/test_quota_wall_doctrine.py` gains the reset-anchored successor pin for the duty's wall clause, reading `agents/skills/maintenance/template-authoring.md` as a text source: given the duty's wall leg text, expects the reset-plus-margin arming literals pinned and the suite green. [class: REPOSITORY_TEST]
- [x] Commit: `feat: work-conserving carrier mandates with reset-anchored wall successors` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Observer-side strand-liveness consult

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/survey-arms.md`
- `scripts/execute_plan_runtime.py`
- `scripts/test_maintenance_d17_continuation_scenarios.py`
- `scripts/test_strand_liveness.py` *(new)*

Primary class anchors:
- `Strand-liveness consult` arm bullet in `agents/skills/maintenance/survey-arms.md` (new; the bullet prefix literal is the anchor, placed after the Carrier-liveness consult arm)
- `_carrier_liveness_operation` in `scripts/execute_plan_runtime.py` (existing; the sibling read-only operation the new operation mirrors)

- [x] `scripts/execute_plan_runtime.py` exposes a read-only `strand-liveness` operation beside `carrier-liveness`: given the scheduler state file (read via the `state_path` payload key like the sibling operation), it selects every `children[]` entry of kind execute whose outcome reads nonterminal (pending, progress, or in_progress) and whose claim branch or recorded worktree still stands, resolves the owning session by the fire-ledger join, reads the session store, and returns per-strand verdicts `live`, `stranded`, or `unknown` with reasons; the deadness predicate is pinned: `stranded` requires the census's witnessed conjunction (the joined task-index row reads a terminal error status AND zero content-bearing assistant records since the strand's dispatch instant, per `_zero_turn_session_content_after`) AND the grace window elapsed since the strand's last recorded activity (mirroring `CARRIER_LIVENESS_GRACE_WINDOW_SECONDS`); a session with no terminal-status row reads `live` or `unknown`, never `stranded`; an absent session row reads `unknown`. [class: IMPLEMENTATION_REQUIRED]
- [x] The operation is fail-open with the demotion families the census and the post-fire verification arm already use: given a missing store, schema drift, no resolvable session, or a session joined to multiple retained rows, expects `unknown` with the named reason and no dispatch recommendation. [class: IMPLEMENTATION_REQUIRED]
- [x] `scripts/test_strand_liveness.py` covers the verdicts hermetically, every ambient input injected: given fixture stores (a live session with fresh content; a terminal-error task row whose session content went stale past the grace window, the silent-wall class; a terminal-error task row whose session content is fresh within the grace window; a terminal-error task row with no content since the dispatch instant whose dispatch instant sits inside the grace window, asserted not `stranded`; an absent session row; a store with drifted tables; a session joined to multiple retained rows; an entry with a null automation id), each case passing explicit `db_path`, `session_db_path`, `state_path`, and `now_epoch` payload keys and `--repo-root` (the missing-store case an explicit nonexistent tmp path, the facts/home fallback chain never reachable, following the sibling operation's documented injection keys), expects each verdict asserted with its specific reason, and non-execute-kind and terminal-outcome entries produce no verdict rows (negative controls); the fixture set carries both a task-index DB and a session store. [class: REPOSITORY_TEST]
- [x] `agents/skills/maintenance/survey-arms.md` carries the `Strand-liveness consult` arm: given a `stranded` verdict, expects the survey to dispatch the landed resume-shaped recovery, the quota-pause resume-carrier pairing (the reload-and-re-derive payload adopting the strand's standing lineage in place, never a fresh dispatch into the still-held claim; the park-discharge duty's resume-shaped discharge guard set applying with the strand substituted for the park: a probe-fresh boundary, no fresh activity in the strand's lineage since its last recorded activity (the fresh-activity baseline anchored to the same dispatch instant the deadness predicate uses, the landed activity definition applying: a nonterminal entry stamp or a claim-branch commit strictly after it), the target still valid on disk, never in the consult's own session), authorized for verified-dead strands by the operator's answered question (a stale-by-time or unknown claim still routes report-to-operator per the Branch arm's fence), reset-anchored when the strand's task row's error attribution names a wall and otherwise at the first probe-fresh boundary; the dedup guard counts the consult's own prior dispatches for the strand (a pending `children[]` entry, an ENABLED armed resume carrier, and a fired resume carrier whose lineage still shows activity or lacks terminal evidence; terminal evidence reads the fired carrier's own task row going terminal or the strand's entry going terminal, either releasing the guard so a re-stranded lineage re-enters detection through the pinned predicate, each attempt re-passing the grace window and bounding the rate to one dispatch per window), matching prior dispatches by the recognition shape (a carrier title carrying the strand's session id beside the lane marker, the payload carrying the repository root and the consult's own new strand-resume token, minted by this change), the dispatch recording its `children[]` entry through the survey's standing dispatch path; not ENABLED armed records alone; given `live` or `unknown`, expects no dispatch and no block; the consult records report-only in the survey output. [class: IMPLEMENTATION_REQUIRED]
- [x] The D17 suite gains the `strand_liveness_consult` scenario row and its sites (the survey arm), registered in the suite's expected-sites mapping test, with tokens naming the consult's owning clauses, including the re-consult-after-fired-resume case (a fired resume carrier whose lineage still shows activity dispatches no second resume) and the re-death case (a fired resume carrier whose task row reads terminal or whose entry went terminal releases the dedup guard, the re-stranded lineage re-dispatching through the pinned predicate): Run → expect RED while the arm text is absent. [class: REPOSITORY_TEST]
- [x] Write the survey arm and the operation; Run → expect GREEN: the new scenario rows, the verdict tests, and the suite's existing scenarios all pass. [class: REPOSITORY_TEST]
- [x] Commit: `feat: observer-side strand-liveness consult dispatches silent wall deaths` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

Resolution: operator. The operator's answer (2026-11-28, interactive, Option 1, recorded in docs/history/questions/2026-11-28-indefinite-carrier-work-conservation.md): indefinite operation approved; carrier mandates become work-conserving behind explicit operator caps, a wall arms the reset-anchored successor, and silent strand death gains the observer-side detector. The question file's for: list named only this plan; with the plan archived the list holds no live entries, and the file moves to docs/history/questions/answered/ by the keep arm (it approves machinery, so the remove arm never applies). Deciding record: the executed run's pre-squash tip bb7538f91; the archive lands with the run's squash landing commit.
