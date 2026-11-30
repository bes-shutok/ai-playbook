# Plan: Start Maintenance Dispatches Early and Work to the Wall
Backlog origin: docs/history/backlog/2026-11-30-post-reset-budget-rule-unsatisfiable-at-cadence.md
Driving force: efficiency + automation
Surface: agents/skills/maintenance/zcode-quota-effort.md, agents/skills/maintenance/quota-policy.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/guards.md, agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/scheduling.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-30-carrier-dispatch-threshold-work-to-wall.md
Plan review record: the review series .ai-playbook/reviews/2026-11-30-plan-review-dispatch-threshold-work-to-wall-r*.md
Execution budget: 2.5h total, largest task 1h
Executed: yes (e7545f6de85cf270b6c664325765288c37bf611d)

## Terms

- **Quota window:** The provider's 5-hour (300-minute) allowance window.
- **Dispatch-moment read:** The remaining window measured at the instant a dispatch decision runs.
- **Budget-fit deferral:** Refusing to start a pick because its declared budget exceeds the remaining window.
- **Work-to-wall:** Start at or above the start threshold, work until the stop threshold, park, and resume at the next window start.
- **Start threshold:** At least 10 percent of the window remaining (30 minutes of a 300-minute window).
- **Stop-threshold park:** The existing quota-policy Step 4 park at a primary-binding used_percent at or above 95.
- **Reset-anchored successor:** The existing carrier armed at the quota probe's reset time.
- **Integrity defers:** The probe pause decision and the governor's exhausted class; provider-enforced walls that defer regardless of directive.
- **Clocked dispatch:** A child dispatch scheduled for a specific fire time.

## Why

The full-window dispatch rule cannot be satisfied by the 2-hour cadence, and the budget-fit deferral idled lanes while fresh allowance sat unused: the 06:15Z scan measured 295 remaining against a 300 requirement, and the 02:15Z turn refused a 270-minute plan with 234 minutes left. The operator directed the opposite behavior: start early, work to the wall, and hand off at the window start.

## Gist & Examples

TLDR: Read quota at the dispatch moment, start work with 30 minutes of window left, and never defer only because the whole unit will not fit.

Before: the 06:15Z survey measured 295 minutes remaining and deferred a 300-minute plan, one minute short, and no later scan could read more; the parent fires about 4 minutes into every 300-minute window. The 02:15Z turn deferred a 270-minute plan against 234 remaining minutes and idled about 90 minutes of fresh allowance.

After: a dispatch decision reads the remaining window at the dispatch moment. At least 30 minutes remaining admits the pick. The session works it until the existing stop threshold parks it, and the existing reset-anchored successor resumes it at the next window start. A pick is never deferred solely because its declared budget exceeds the remaining window.

The provider-enforced walls stay intact: a probe pause decision and the governor's exhausted class still defer whatever the directive says, and the pricing off-peak preference stays a pricing rule.

## Outcome

Maintenance starts eligible picks whenever at least 30 minutes of window remain, works them to the wall, and resumes at the window start instead of idling.

- The quota leg's dispatch admissibility reads the dispatch moment instead of the full post-reset span; both witnessed deferrals dispatch under the rewritten text, and the dispatch family's operative restatements (the clocked-create ladder rung, the survey snapshot pin, the successor dispatch duty, the window distribution rule) carry the same read.
- A pick interrupted at the wall keeps its claim and recorded progress, and the resuming session continues from disk state.
- The stop-threshold park and the reset-anchored successor keep their names and homes, so every existing consumer reference holds.
- No new state field, validator, meter, or automation class exists after the change.

Gate delta: Removes one refusal class, the budget-fit deferral (the corpus wording this plan deletes: the Runtime-fit rule's fire-at-reset deferral in both its homes and the dispatch family's operative restatements, the lane-selection budget-fit sentences, and the Quota-aware lane decisions' near-reset branch with its live-directive carve-out); the unsatisfiable full-span at-least-300 rule was never corpus text but a directive-session dispatch rule recorded in the gitignored scheduler state notes, and it dissolves because the dispatch-moment read admits the previously barred case. Adds no gate, fence, protocol layer, schema field, or dispatch-pausing task condition, and no review round. Reuses the existing stop-threshold park and reset-anchored successor unchanged in name and home. Witness: the origin row's two measured deferrals of 2026-11-30 and the operator's verbatim answer recorded on the answered question, which is the explicit approval of net growth. Expected catch frequency: every dispatch decision near a window boundary. False-positive cost: a pick started with at least 30 minutes remaining may park mid-unit once per window and resume at the reset. Review date: 2027-02-28. For every touched operative file, delete at least as many bytes of existing operative text as the new operative text adds; keep the existing byte-budget gate for skill-file cap compliance.

## Assumptions

- The operator's verbatim answer owns every material threshold decision; basis: the answered question `docs/history/questions/2026-11-30-carrier-dispatch-threshold-work-to-wall.md`, whose answer field records the in-chat words verbatim, mirrored on the origin row.
- The quota dispatch surfaces are a recurrence (T1; at least 40 Seen over the plan's surfaces against a threshold of 3, measured 40 on 2026-11-30 and re-measured at 41 the same day as matching history rows landed, so execution re-derives the live count rather than trusting the pin); the answered question is the recurrence's disposition; basis: `scripts/cause_check.py seen` and the answered question file.
- The existing 95-percent-used stop-threshold park already encodes the operator's 4-5 percent stop leg; basis: `agents/skills/maintenance/quota-policy.md` Step 4, read 2026-11-30.
- The existing reset-anchored successor already encodes the resume-at-window-start leg; basis: the Reset-anchored successor bullet in `agents/skills/maintenance/zcode-scheduling-primitives.md` and its consumer, the QUOTA-PAUSE RESUME-ARM DUTY.
- The integrity defers stay unchanged, and the stop arm itself is the stop leg's dispatch-side expression; the Quota-aware lane decisions' near-reset branch is budget-fit class (its boundary is minutes to reset below the lane runtime upper bounds, 240 and 120 minutes of a 300-minute window, not the operator's 4-5 percent stop zone) and dissolves under the dispatch-moment read, its live-directive carve-out dissolving with it because every dispatch at or above the start threshold is admissible without an override, and the start threshold becomes the dispatch-side admission floor; basis: the near-reset branch and carve-out in `agents/skills/maintenance/decisions.md` and the answered question's recorded numbers.
- The change is skill text only, and the deletion pool is the budget-fit deferral sentences; the full-span at-least-300 rule was never corpus text but a directive-session dispatch rule recorded in the gitignored scheduler state notes, and it dissolves because the dispatch-moment read admits the previously barred case; basis: the origin row's suggested-fix class, the state note of 2026-11-30T06:18:12Z, and the repository anti-growth rules.
- Consumer coherence holds while the machinery names stay stable, and the dispatch family plus the override rule restate the rewritten vocabulary at sites this plan owns: the authoring and execution blueprints reference the quota leg's deferral vocabulary by name, the clocked-create ladder rung, the survey snapshot pin, the successor dispatch duty, and the window distribution rule restate the runtime-fit disposition, and the override rule's interactive ask leg cites the carve-out's evidence standard; basis: `agents/skills/maintenance/template-authoring.md` (the QUOTA-PAUSE RESUME-ARM DUTY and WORK-CONSERVATION CONTINUATION DUTY paragraphs), `agents/skills/maintenance/zcode-dispatch-ladder.md`, `agents/skills/maintenance/survey-arms.md`, `agents/skills/maintenance/template-execution.md`, `agents/skills/maintenance/scheduling.md`, and `agents/skills/maintenance/guards.md`, read 2026-11-30.

Decision points requiring a grill: none remain.

## Standing constraints

- Integrity defers stay intact: a probe pause decision and the governor's exhausted class defer whatever the directive says.
- The pricing off-peak preference is a pricing rule, not a budget-fit rule; it stays unchanged.
- Add no new state field, gate, validator, meter, or automation class; pay byte budgets with equivalent deletion in each touched file.

## Evaluation Criteria

**Quality dimensions:**
- Correctness (correctness): the rewritten text dispatches both witnessed deferral cases and never defers on budget fit alone.
- Conservation (maintainability): the start and stop thresholds resolve to the operator's recorded numbers through the existing machinery names.
- Coherence (maintainability): every existing consumer of the deferral vocabulary still resolves to a live name and home.
- Hygiene (correctness): the em-dash, hygiene, and byte-budget gates pass on the touched files.

**Done when:**
- Every touched operative file agrees on the dispatch-moment read, the 10 percent start threshold, the work-to-wall shape, and the unchanged integrity defers.
- Replaying the 02:15Z shape (budget 270, window 234) and the 06:15Z shape (295 measured against 300) dispatches both picks under the rewritten text.
- Each touched operative file removes at least as many operative bytes as it adds.
- The existing skill-text byte-budget, no-em-dash, and public-hygiene checks pass.

**Ship when:** None for class (routine repository completion). Evidence owner: Task 1 implementer. Closure: the Done-when cases are recorded in the task log. Evidence sources: the three named file edits and the replay case log.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid).

**Production code:** none; this plan changes workflow instructions only.

**Tests:** no test file is prescribed; execution selects any existing repository checks from evidence.

**Documentation and operative instructions:**
- `agents/skills/maintenance/zcode-quota-effort.md` (Task 1)
- `agents/skills/maintenance/quota-policy.md` (Task 2)
- `agents/skills/maintenance/decisions.md` (Task 2)
- `agents/skills/maintenance/guards.md` (Task 2)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 3)
- `agents/skills/maintenance/survey-arms.md` (Task 3)
- `agents/skills/maintenance/template-execution.md` (Task 3)
- `agents/skills/maintenance/scheduling.md` (Task 3)

**Plan-related extension:** A supporting file is in scope only when it is required to keep the dispatch vocabulary consistent with these three homes or to preserve a guard the changed text consumes.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-authoring.md`; its duties reference the vocabulary by name and stay valid while the names are stable.
- The quota pricing seed and off-peak preference text; pricing is not dispatch admissibility.
- New park thresholds, probe fields, or scheduling primitives.

## Validation Commands

Validation scope: `agents/skills/maintenance/zcode-quota-effort.md`, `agents/skills/maintenance/quota-policy.md`, `agents/skills/maintenance/decisions.md`, `agents/skills/maintenance/guards.md`, `agents/skills/maintenance/zcode-dispatch-ladder.md`, `agents/skills/maintenance/survey-arms.md`, `agents/skills/maintenance/template-execution.md`, `agents/skills/maintenance/scheduling.md`.

```bash
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh --files agents/skills/maintenance/zcode-quota-effort.md agents/skills/maintenance/quota-policy.md agents/skills/maintenance/decisions.md agents/skills/maintenance/guards.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/survey-arms.md agents/skills/maintenance/template-execution.md agents/skills/maintenance/scheduling.md
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
```

### Task 1: Rewrite the quota leg's dispatch admissibility

Context surface: the terms, this task, and Standing constraints.

Files:
- `agents/skills/maintenance/zcode-quota-effort.md`

- [x] Record how the current text decides the two witnessed 2026-11-30 cases (295 remaining against a 300 requirement; budget 270 against window 234) and confirm where each deferral grounds live: the budget-fit grounds in the corpus text this plan rewrites, and the >=300 full-span rule in the gitignored scheduler state notes as a directive-session rule, not corpus text. Expect per-case outcomes from the current corpus text: it defers the 234-remaining/270-budget case (234 sits below the 240-minute execution bound the near-reset branch and the Runtime-fit rule compare) and admits the 295-remaining/300-budget case (295 exceeds that bound; the >=300 bar lived in the state notes), so only the first deferral grounds in the corpus text this plan rewrites. [class: REPOSITORY_TEST]
- [x] Replace the budget-fit deferral wording in the Quota leg with the dispatch-moment read and the work-to-wall shape: the admissibility check reads the remaining window at the dispatch moment; at least 10 percent remaining admits the pick; the never-defer-solely-on-budget-fit rule is explicit; the stop leg names the existing stop-threshold park and the resume leg names the existing reset-anchored successor at the window start. Keep the probe-pause and exhausted-class integrity defers unchanged. Keep the off-peak pricing preference's pricing substance unchanged (its peak window, multipliers, straddle rule, and starvation-over-pricing precedence) while its runtime-fit cross-references join the Runtime-fit rewrite (the next checkbox), so no kept sentence orders the deleted defer-reset class; re-point the quota leg's two near-reset mentions and the decision-time snapshot pin's trailing stability clause (the branch read, the unchanged-rules enumeration that would go false for the rewritten runtime-fit and starvation rules, and the integrity-defers pointer) to the surviving vocabulary (the fresh-window branch, the start threshold, the stop arm, the integrity defers), keeping the stability clause true for the rule families that stay unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Rewrite the Quota leg's Runtime-fit rule bullet and the --fire-at mode contract's exit-3 clause to the dispatch-moment read: the fit check answers dispatch admission (a clocked dispatch may fire when at least 10 percent of the window remains at the dispatch moment) instead of deferring a fire whose lane bound does not fit; a defer-reset disposition dissolves and an unfit reading never moves the fire past the containing window's reset: at or above the start threshold the dispatch proceeds and the child takes the existing stop-threshold park and quota-pause resume arm at the wall, below the start threshold the start threshold itself withholds the pick; starvation still beats pricing and never overrides the start threshold or the integrity defers; keep the pricing verdicts and the mode's window constants unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify consumer coherence: run a repository search for references to the rewritten wording and record that every referencing surface resolves to a live name and home: the kept names (stop-threshold park, reset-anchored successor, integrity defers, runtime-fit) at their existing homes, and every consumer of a dissolved name (the near-reset branch, its live-directive carve-out, the `near-reset-directive-override` token, the defer-reset disposition) re-pointed to the surviving vocabulary. [class: REPOSITORY_TEST]

### Task 2: Align Step 4 and the decision arithmetic

Context surface: the terms, this task, Standing constraints, and Task 1's rewritten vocabulary.

Files:
- `agents/skills/maintenance/quota-policy.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/guards.md`

- [x] Verify the Step 4 stop arm's recorded threshold matches the operator's 4-5 percent stop leg (95 used) and align its wording with the dispatch-moment read; re-point the recorded number only on a measured mismatch; the integrity defers stay unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Rewrite the Step 4 Runtime-fit rule bullet (currently: when minutes_remaining at the planned fire time is less than the lane's expected runtime upper bound, execution 240 minutes and authoring 120 minutes, fire at reset_at_epoch instead) to the dispatch-moment read and the work-to-wall shape: a clocked dispatch may fire when at least 10 percent of the window remains at the dispatch moment, and a child that reaches the wall takes its existing quota-pause resume arm instead of a pre-emptive fire-at-reset deferral; keep the off-peak pricing preference's cross-reference to this rule coherent with the rewritten wording. [class: IMPLEMENTATION_REQUIRED]
- [x] Align the continue-loop condition's quota leg and the lane-selection deferral wording in `agents/skills/maintenance/decisions.md` so a budget-fit comparison alone never defers a dispatchable target; the integrity defers and the guards keep their blocking force. Dissolve the Quota-aware lane decisions' near-reset branch as a deferral class (its minutes-to-reset below the lane runtime upper bound test, its per-lane bias band, and its estimate-based fail-closed arms), and dissolve its live-directive carve-out with it (every dispatch at or above the start threshold is admissible without an override), re-pointing every near-reset name consumer in the file: the continue-loop condition's Quota-leg inheritance, the Exec-mode selection rule's inherited-gates naming, D1's occupied-defer retention label, the Occupied-lane chaining duty's typical-run fit test and 5h-wall arm's unfit-for-another-run condition (unfit reads as below the start threshold at the dispatch moment), and D2's carve-out-covered carrier leg with the `near-reset-directive-override` token; re-point the User-directed override rule's explicit interactive ask evidence leg in `agents/skills/maintenance/guards.md` (its Live-directive carve-out evidence-standard citation) to the start threshold at the dispatch moment. [class: IMPLEMENTATION_REQUIRED]
- [x] Remove at least equivalent bytes of existing operative text from every touched operative file for its new operative text, including below-cap results; keep the existing byte-budget gate for skill-file cap compliance. [class: IMPLEMENTATION_REQUIRED]

### Task 3: Re-point the dispatch family's operative restatements

Context surface: the terms, this task, Standing constraints, and Tasks 1 and 2.

Files:
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/scheduling.md`

- [x] Rewrite the dispatch ladder's clocked-create rung (the peak-window and runtime-fit check preceding the fire-time fix, including its spacing-exemption parenthetical's runtime-fit fixing-rule mention): the pricing legs stay (peak defers to the window's end), and the unfit leg changes from schedule-past-reset_at_epoch to the dispatch-moment read: at or above the start threshold (at least 10 percent of the window remaining at the planned fire time) the create fixes its fire time and the child works to the wall under the existing quota-pause resume arm; below the start threshold the create still schedules past reset_at_epoch, now under the start threshold (the dispatch-moment read withholds the pick), never under a fit deferral. [class: IMPLEMENTATION_REQUIRED]
- [x] Re-point the Step 1 survey snapshot's pin so it no longer asserts the runtime-fit rule stays fire-time-relative and computes its own minutes at the planned fire time: the snapshot stays the decision-time read it already is, and the runtime-fit rule reads the dispatch moment per its rewritten home, freshness single-homed at the quota leg. [class: IMPLEMENTATION_REQUIRED]
- [x] Align the execution template's successor dispatch duty restatement (the rules-apply list naming runtime-fit, the starvation exception sentence, and the deferred-time re-check) with the rewritten vocabulary: the applies-list names the start threshold at the dispatch moment beside the deferred-window, peak-pricing, and floor rules; starvation beats pricing and never the start threshold or the integrity defers; a pricing-deferred slot is taken when at least the start threshold remains at its dispatch moment, the wall arm governing the run's end instead of a fit re-check deferral. [class: IMPLEMENTATION_REQUIRED]
- [x] Re-point the window distribution rule's constraint list (the 5-minute floor, the runtime-fit rule, and pricing deferral) to the surviving vocabulary: the 5-minute floor, the start threshold at the dispatch moment, and pricing deferral. [class: IMPLEMENTATION_REQUIRED]

### Task 4: Replay the witnessed deferrals and run the gates

Context surface: the terms, this task, Standing constraints, and Tasks 1, 2, and 3.

Files:
- `agents/skills/maintenance/zcode-quota-effort.md` (review-only)
- `agents/skills/maintenance/quota-policy.md` (review-only)
- `agents/skills/maintenance/decisions.md` (review-only)

- [x] Replay the two recorded 2026-11-30 deferral shapes against the rewritten text and record the outcomes in the task log: given 234 minutes remaining and a 270-minute budget, expect a dispatch; given 295 minutes remaining and a 300-minute budget, expect the rewritten text to admit the dispatch, noting the old full-span rule lived outside the corpus and dissolves under the read. [class: REPOSITORY_TEST]
- [x] Record the negative cases in the task log: given a probe pause decision or an exhausted-class reading, expect the existing deferral unchanged; given fewer than 10 percent of the window remaining at the dispatch moment, expect the new start threshold itself, not the stop arm, to withhold a new pick start, while the stop arm governs an already-running pick at 95 percent used. [class: REPOSITORY_TEST]
- [x] Run the three validation commands fresh and report each output; pay any cap breach with equivalent deletion in the same touched file. [class: REPOSITORY_TEST]
