# Plan: Live recurring parent prompt sync and post-reset wake continuity

Backlog origin: docs/history/backlog/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity-gap.md
Driving force: automation + efficiency
Surface: agents/skills/maintenance/zcode-recurring-recipe.md, agents/skills/maintenance/duties-core.md, agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/template-unblock.md, agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/state-file.md, agents/skills/maintenance/SKILL.md, scripts/rearm_on_touch.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-live-parent-prompt-drift-and-reset-wake-continuity-gap-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.75h total, largest task 1h
Executed: yes (dc2b73beb)

## Terms

- `able-session predicate`: the `agents/skills/maintenance/survey-arms.md` check verifying that a session holds working automation create/update primitives before mutating automations.
- `automation-born create cap`: the ZCode runtime limit that refuses `CronCreate` inside a session spawned by or bound to a scheduled automation; `CronUpdate` is not gated by this limit.
- `backbone carrier`: the standing recurring scheduler automation that fires maintenance scheduler turns for this repository.
- `below-start-threshold withhold`: the quota-leg admission stop triggered when less than 10 percent (30 minutes) of the primary five-hour window remains at the dispatch moment.
- `CADENCE` / `CARRIER_LIVENESS_GRACE_WINDOW_SECONDS`: the 2-hour constants in `scripts/rearm_on_touch.py` (`timedelta(hours=2)`) and `scripts/execute_plan_runtime.py` (`7200` seconds) that define the operational cadence period.
- `CronCreate`: the ZCode tool that creates a new scheduled automation record.
- `CronList`: the ZCode tool that lists scheduled automations in the current workspace.
- `CronUpdate`: the ZCode tool that edits an existing scheduled automation record in place while preserving its id and run history; it requires `title` and cannot change `enabled`.
- `D-3`: the standing operator directive in `docs/maintenance/operator-directives.md` pinning a daily `0 11 * * *` loop carrier cadence, superseded on the backbone carrier by the operator's 2026-12-02 Option 1 approval.
- `D-19` / `D-20`: standing operator directives in `docs/maintenance/operator-directives.md` governing 2-hour decay floors for foreign staged log residue and checkout record state.
- `decision_reason`: the per-lane summary map in `.ai-playbook/scheduler-state.json` recording why each scheduler lane dispatched, deferred, or synced.
- `Duplicate-parent tripwire`: the Step 2 guard that stands the turn down when more than one enabled automation matches this repository's scheduler prompt opening.
- `fill-to-cap`: the standing maintenance dispatch policy (`zcode-recurring-recipe.md:9`) allowing concurrent child dispatches up to the fleet cap instead of capping at one per lane.
- `G2`: the maintenance failure-cap guard (`agents/skills/maintenance/failure-cap.md`) that trips a human-gated alert after three consecutive `turn_error` turns or three consecutive no-progress child failures.
- `HOST CAVEAT`: the listing-confirmed verification rule treating any `CronUpdate` whose echo and post-update confirming listing do not verifiably confirm the intended enabled recurring state, prompt, canonical cadence, and future `nextRunAt` as unverified.
- `launchd`: the macOS background scheduler used as the out-of-session resume fallback when no verified covering post-reset carrier stands.
- `LIVE_BOUND_TOKENS`: the frozenset of defect tokens in `scripts/rearm_on_touch.py` whose structured `rearm_note` entries trigger state-first listing confirmation within `2 * CADENCE` and are preserved across armed-again listings for one operational cadence period (`CADENCE`).
- `live-bound refusal token`: a structured first-line token in `rearm_note` (`<token>|<automation_id>|<iso>`) registered in `LIVE_BOUND_TOKENS` so armed-again listings preserve it for one operational cadence period (2 hours) and suppress repeated failing retries.
- `loop-liveness:`: the required closing report line (directive D-18) naming the exit token or standing-carrier exemption together with the armed carrier id and fire time.
- `loop-parent-missing`: the repo-keyed persistent memory note written when the standing loop parent is dark and requires restoration by a later capable session.
- `maintenance-selected arm`: the `plans` skill workflow arm invoked by maintenance authoring turns under standing pre-authorization for the selected backlog item.
- `next_turn_at`: the scheduler state field recording the armed loop carrier's next scheduled fire time.
- `operational cadence period`: the standing 2-hour (`CADENCE = 2h`) safety horizon used by `scripts/rearm_on_touch.py`, carrier and strand liveness grace windows, probe freshness, attempt bounds, and D-19/D-20 decay floors, kept separate from the recurring poll interval.
- `ownership allowlist`: the rule restricting automation mutations to ids recorded in this repository lineage's own scheduler state file.
- `parent_absent_since`: the scheduler state field recording the earliest timestamp when a listing showed no enabled recognition-matched parent.
- `parent_automation_form`: the scheduler state field recording whether the armed parent carrier is `recurring`, `one-shot`, or `null`.
- `parent_automation_id`: the scheduler state field recording the standing loop carrier automation's id.
- `parent-prompt-synced`: the turn output and `decision_reason` token recorded when an in-place `CronUpdate` successfully reconciles live-parent prompt or cadence drift.
- `parent-sync-refused` / `parent-sync-unverified`: the two structured `rearm_note` live-bound refusal tokens recorded when a live-parent `CronUpdate` call errors or fails listing-confirmed HOST CAVEAT verification.
- `park-path pairing rule`: the requirement that a `pending_dispatch` or `pending_rearm` intent record and its on-disk payload copy are written together as one paired write.
- `pending_dispatch`: the scheduler state field holding a parked dispatch or resume intent paired with an on-disk payload copy under the park-path pairing rule.
- `pending_rearm`: the scheduler state field holding a parked carrier-restoration intent paired with an on-disk payload copy under the park-path pairing rule.
- `quota-pause-resume` / `stop-before-exhaustion`: structured tokens in `pending_dispatch.note` distinguishing mid-mandate quota-wall resume parks from start-threshold stop parks.
- `rearm_note`: the scheduler state field storing refusal or bound records from re-arm and sync paths.
- `recognition rule`: the match test identifying this repository's scheduler parent by title (`Maintenance scheduler turn`), prompt opening (`You are the maintenance scheduler for the repository at`), and resolved repository root path.
- `reduced toolset`: an automation-born session that exposes only listing and self-pause primitives and lacks `CronUpdate`, `CronCreate`, and `CronDelete`.
- `SANCTIONED_LANDING_SHAS`: the allowlist constant in `scripts/test_quota_wall_doctrine.py` recording operator-sanctioned commit hashes that amend existing directive records in `docs/maintenance/operator-directives.md`.
- `scheduleRule`: the ZCode automation record object (`{unit, interval}`) paired with a compatible display `cronExpr` when every-N-unit recurrence is created or updated with `intervalUnit` and `interval`.
- `scheduler_state_write_lock`: the shared advisory lock helper in `scripts/scheduler_state_lock.py` that serializes fresh read, mutation, and atomic replacement of `.ai-playbook/scheduler-state.json`.
- `span match`: an automation listing entry whose prompt opens with the scheduler prompt template opening and contains the resolved repository root.
- `standing-parent carve-out`: the dispatch-ladder fence forbidding any dispatch leg from deleting the live recurring parent or reshaping it into a child one-shot.
- `verify-first re-arm`: the turn-start check that confirms an enabled standing backbone carrier exists before taking any create, delete, or update action.
- `verify-reuse-first`: the `scheduling.md` Step 5 Post-reset coverage rule requiring a session to verify and reuse an already-armed covering post-reset carrier before arming a new wake.

## Why

The standing recurring scheduler parent can run an obsolete prompt indefinitely because verify-first re-arm checks only title, opening phrase, and repository path and never reconciles body or schedule drift. At the same time, its two-hour polling schedule (`15 */2 * * *`) combined with the automation-born create cap and reduced-toolset parent turns leaves up to 119 minutes of fresh five-hour quota idle after a reset or early exit. The operator approved Option 1 in `docs/history/questions/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md` (`answer: "ok"`): reconcile drifted standing parents in place with `CronUpdate` and tighten post-reset wake timing.

## Gist & Examples

TLDR: reconcile live recurring parent prompt and cadence drift in place via listing-confirmed `CronUpdate`, tighten the backbone schedule from every two hours to every 20 minutes, and wire verified bound-session post-reset wake reuse and reduced-toolset park discharge end to end, driving automation and efficiency.

Before: on 2026-12-02, the live recurring parent (`automation-8714ad41`, 80 runs) still carried the pre-2026-11-24 single-child wording (`"schedule at most one execution and one authoring child per the skill"`) instead of the current fill-to-cap template in `zcode-recurring-recipe.md`. After the 07:40:17 UTC five-hour reset and earlier 02:40 UTC / 06:16 UTC dry exits, 35 to 119 minutes of fresh allowance sat idle waiting for the next `15 */2 * * *` tick because parent-bound sessions could not call `CronCreate` and reduced-toolset parent turns could not discharge parked `quota-pause-resume` intents.

After:
- Example 1 (in-place drift sync): a `CronUpdate`-capable turn observes the sole enabled recognition-matched parent carrying stale prompt wording or legacy `15 */2 * * *` cadence. It verifies the full prompt is visible, checks no live `parent-sync-refused` or `parent-sync-unverified` bound is active, calls `CronUpdate` once targeting `parent_automation_id` with `title`, assembled canonical prompt, 20-minute cadence (`cron: "*/20 * * * *"` with `intervalUnit`/`interval` omitted, or `intervalUnit: "minute"`, `interval: 20` with a compatible `cron`), and `recurring: true`, confirms the landed record via one post-update `CronList` under the HOST CAVEAT, records `parent_automation_id`, `parent_automation_form: recurring`, `next_turn_at`, and `parent_absent_since: null`, clears expired/prior sync-refusal `rearm_note`, and records `parent-prompt-synced`.
- Example 2 (reduced-toolset, refusal, or darkened-update safety): a reduced-toolset session lacking `CronUpdate` emits no update and logs a report-only drift notice. When a `CronUpdate` call errors, or fails verification while the confirming listing shows the parent still live (`enabled: true` with future `nextRunAt`), or the confirming `CronList` itself errors or returns a truncated prompt (cannot-decide), the turn never deletes or recreates the parent and writes `parent-sync-refused|<id>|<iso>` or `parent-sync-unverified|<id>|<iso>` to `rearm_note` (preserved for 2 hours by `LIVE_BOUND_TOKENS` and surfaced state-first within `2 * CADENCE` by `scripts/rearm_on_touch.py`). Only when a readable confirming listing or echo affirmatively observes the parent darkened (`enabled: false`, non-active lifecycle, absent record, or no future `nextRunAt`) does the turn record `parent-sync-unverified|<id>|<iso>` and immediately enter the recipe's dark-parent recovery path (`parent_absent_since`, dark-parent create/reactivate or `pending_rearm` plus paired payload copy and `loop-parent-missing` note) so the loop never ends dark.
- Example 3 (bound-session post-reset wake and unified lock-claimed discharge): a parent-bound session (reduced-toolset or cap-refused on `CronCreate`) hits a five-hour wall (`quota-pause-resume`, `stop-before-exhaustion`) or below-start-threshold withhold. It verifies the standing recurring parent is enabled with active `lifecycleStatus`, a future `nextRunAt`, canonical prompt, and canonical 20-minute cadence, parks `pending_dispatch` with its paired payload copy, reuses the verified standing parent without installing `launchd` (reconciled across `zcode-dispatch-ladder.md`, `template-authoring.md`, and `decisions.md`), and names that carrier and its first post-reset slot on `loop-liveness:`. Empty-queue self-pause refuses while the park stands across `zcode-recurring-recipe.md:18`, `template-authoring.md:20`, and `template-execution.md:158`. When a probe-fresh waking turn (or closing child across `template-authoring.md:18`, `template-execution.md:150`, and `template-unblock.md:73-83`) observes a valid `quota-pause-resume` park (execute or author), after Step 2 fixed-order guards (`G2`, `G3`, `Duplicate-parent tripwire`, `Fleet cap`, `survey_only`) pass and before Step 3 new-target selection (`survey-arms.md:33,36`), any discharging session (able-session, primitive-free, or parent-fired alike) atomically claims the park under `scheduler_state_write_lock` (appending its `(in-session)` `children[]` entry and clearing `pending_dispatch` before deleting the payload copy after survival) and runs reload-and-re-derivation in-session within 20 minutes of reset (averaging 10 minutes).

Edge cases:
- Truncated or hidden prompt in `CronList`: treated as unreadable; no `CronUpdate` is emitted so a session never overwrites a prompt it could not inspect.
- Multiple enabled span matches: deferred to the Duplicate-parent tripwire; drift sync runs only on a sole enabled recognition match.
- Equivalent 20-minute representations: both `scheduleRule: {unit: "minute", interval: 20}` (with any legal compatible `cronExpr`) and calendar `cronExpr` in `{*/20 * * * *, 0,20,40 * * * *}` (with no conflicting `scheduleRule`) read as canonical so ZCode tool-schema normalization never causes repeated sync loops or false verify-reuse rejections.
- Unverified, dark, paused, or legacy-cadence parent at wall time (for example in a reduced-toolset session that cannot sync `15 */2 * * *`): verify-reuse does not hold, so the existing `launchd` resume-carrier pairing plus `pending_dispatch` fallback stays mandatory.
- Operational 2-hour horizon untouched: `CADENCE = timedelta(hours=2)` in `scripts/rearm_on_touch.py`, `CARRIER_LIVENESS_GRACE_WINDOW_SECONDS = 7200`, probe freshness, attempt bounds, and D-19/D-20 decay floors remain 2 hours.

## Outcome

The standing recurring scheduler stays aligned with the current template prompt and resumes parked work within 20 minutes of every five-hour reset or early exit without darkening the live parent, contradicting sibling contracts, or stranding reduced-toolset sessions.

- Any `CronUpdate`-capable turn heals live recurring parent prompt and cadence drift in place under ownership, visibility, and listing-confirmed HOST CAVEAT guards, while routing any update-darkened parent straight into dark-parent recovery.
- Worst-case post-reset and early-exit dead zones shrink from 119 minutes (`15 */2 * * *`) to 20 minutes (averaging 10 minutes), with bound-session verify-reuse, empty-queue park protection, and reduced-toolset `quota-pause-resume` discharge wired across all owning modules.
- Failed or unverified sync attempts back off cleanly for one 2-hour operational cadence period via `LIVE_BOUND_TOKENS` in `scripts/rearm_on_touch.py` (and trigger state-first listing confirmation within `2 * CADENCE` per `SKILL.md:72`) rather than retrying every 20 minutes.

Gate delta: adds one listing-confirmed in-place `CronUpdate` drift-sync duty on the standing recurring parent (prechecked, non-blocking, never deletes a live parent, routes confirmed darkened updates into dark-parent recovery while treating unreadable confirming listings as non-mutating unverified), adds one empty-queue pause-refusal conjunct for standing valid `pending_dispatch` / `pending_rearm` parks (single-sourced across `zcode-recurring-recipe.md`, `template-authoring.md`, and `template-execution.md`), adds two `rearm_note` live-bound backoff tokens (`parent-sync-refused`, `parent-sync-unverified`) to `LIVE_BOUND_TOKENS` plus `classify_state_first` 2-cadence parity with `SKILL.md:72`, tightens the canonical recurring backbone schedule from `15 */2 * * *` to every 20 minutes, and wires bound-session verify-reuse post-reset wake coverage plus unified post-Step-2 / pre-Step-3 lock-claimed `quota-pause-resume` discharge across `zcode-dispatch-ladder.md`, `template-authoring.md`, `template-execution.md`, `template-unblock.md`, `decisions.md`, and `survey-arms.md`; removes the stale `15 */2 * * *` backbone cadence, the retired `"both child conjuncts"` two-conjunct blueprint wording, the race-prone `"a decision_reason note naming the park"` dual-claim protocol on `survey-arms.md:36`, the stale `stopping/stops without mutating the live parent` clauses, the stale `CronUpdate` only-consumer claim, and the unconditional `launchd` conflict on verified 20-minute standing parents; no new refusal class, hard gate, schema field, or blocking review-layer step; accepted 6x trade-offs (3-turn escalation windows compressing from 4-6 hours to 40 minutes and 6x idle/peak turn volume) are priced under the operator's answered question `docs/history/questions/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md` (`answer: "ok"`, Option 1), expected catch frequency every template/cadence edit and every bound-session five-hour reset, false-positive cost bounded by full-prompt visibility check, `scheduleRule`/`cronExpr` equivalence, and 2-hour `LIVE_BOUND_TOKENS` backoff, review date `2027-03-02`.

## Assumptions

- assume Option 1 of `docs/history/questions/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md` (`answer: "ok"`, 2026-12-02) authorizes both the in-place `CronUpdate` prompt/cadence sync duty and tightening the recurring backbone cadence, superseding `D-3`'s daily `0 11 * * *` cadence on the backbone carrier (with operator formal supersession of `D-3` in `docs/maintenance/operator-directives.md` tracked under `## Ship when`); basis: verbatim operator answer recorded in that question file.
- assume every-20-minute fixed cadence (`*/20 * * * *`, recognizing `0,20,40 * * * *` and ZCode `scheduleRule: {unit: "minute", interval: 20}` as canonical equivalents) is preferred over dynamic wall-time `CronUpdate` cron shifting and over `*/30 * * * *`; basis: simpler-design comparison -- fixed 20-minute cadence averages 10 minutes post-reset (matching the standing 10-minute arming margin), works with zero wall-time mutations in reduced-toolset sessions, avoids any conflict with canonical cadence drift sync, and avoids 24-hour missed-fire traps if a shifted one-time fire fails. Accepted 6x trade-off: moving from 12 turns/day to 72 turns/day compresses 3-turn escalation windows (`G2` `consecutive_turn_errors >= 3` in `failure-cap.md:26` and three-survey queued-execution starvation alerts in `survey-arms.md:10`) from 4-6 hours to 40 minutes and raises no-op/peak/exhausted turn volume 6x; both are monitored at the `2027-03-02` review gate.
- assume the 2-hour operational cadence period (`CADENCE = timedelta(hours=2)` in `scripts/rearm_on_touch.py`, `CARRIER_LIVENESS_GRACE_WINDOW_SECONDS = 7200` in `scripts/execute_plan_runtime.py`, probe freshness, attempt bounds, and D-19/D-20 decay floors) stays unchanged and decoupled from the 20-minute recurring poll interval; basis: 12 maintenance files, 2 scripts, and D-19/D-20 pin 2 hours as a safety, darkness, and decay horizon rather than a poll frequency.
- assume historical 2026-11-22 live-probe witnesses in `agents/skills/maintenance/zcode-primitive-verification.md:6` and `agents/skills/maintenance/zcode-scheduling-primitives.md:8` stay untouched; basis: those lines record what the 2026-11-22 probe actually ran, not the operative backbone cadence.
- assume shared-seam overlap with active sibling work is clear; basis: live sibling claims checked on 2026-12-02 (`exec/plan-review-boundary-evidence-t1`, `exec/retired-authoring-referents-t1`, `plan/agent-runtime-layout-retired-receiving-code-review-consumer`, `plan/investigate-session-scope`, `plan/py-guard-suite-ambient-env-launch-paths`, `plan/session-rem-isolate-manual-windows`) are file-disjoint from this plan's twelve scoped files, and sibling plan `docs/history/plans/completed/2026-12-02-duties-core-carveout-locator-retarget-completed.md` (landed in `f3919fdf1`) touched only the one-recorded-mutation carve-out locator phrase on `duties-core.md:5`, disjoint from Task 1's steps (2) and (3) edits.

Decision points requiring a grill: live-parent drift sync and tighter post-reset wake timing: accepted Option 1 per operator answer "ok" in docs/history/questions/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md, 2026-12-02, Tasks 1-3; fixed 20-minute cadence vs dynamic wall-time cron shifting: selected fixed 20-minute cadence per maintenance-selected arm simpler-design check (reduced-toolset compatibility, zero drift-vs-shift conflict, zero 24h missed-fire risk, 10-minute average post-reset wake, accepting 6x polling volume and 40-minute 3-turn escalation window), 2026-12-02, Tasks 1-2; operational 2-hour horizon decoupling: retained 2-hour darkness/grace/decay horizon per repo evidence across 12 maintenance docs and D-19/D-20, 2026-12-02, Tasks 1 and 3; bound-session `quota-pause-resume` discharge on reduced-toolset waking parent turns: extended `survey-arms.md:36` for in-session reload-and-re-derivation discharge rather than keeping mandatory `launchd`, aligning with Option 1 and `scheduling.md:9` verify-reuse-first, 2026-12-02, Task 2.

## Standing constraints

- Runtime overlay files carry byte-verbatim module contracts: keep edits inside the named bullets and never move clauses between contracts.
- Measured byte-budget commitments (derived at `a0ebfefbf`, 2026-12-02, via `scripts/skill_text_budget.py --check` and `wc -c`, blocking ceiling 100,000 bytes):
  - `agents/skills/maintenance/zcode-recurring-recipe.md`: baseline 21,059 bytes, advisory ratchet cap 21,721 bytes (662 bytes headroom; lines 3, 15, 16, and 18 carry 4,913 bytes of parentheticals combined); keep final size <= 21,721 bytes by referencing same-file/state-file mechanics concisely and condensing redundant historical/restatement parentheticals across lines 3, 15, 16, and 18 without removing any operative rule.
  - `agents/skills/maintenance/state-file.md`: baseline 64,721 bytes, advisory ratchet cap 63,252 bytes (already 1,469 bytes above advisory ratchet); keep net byte delta <= 0 (final size <= 64,721 bytes) by tightening redundant parentheticals in lines 14, 73, and 81 in the same change.
  - `agents/skills/maintenance/zcode-dispatch-ladder.md` (55,637B / 67,278B), `agents/skills/maintenance/template-authoring.md` (36,939B / 42,066B), `agents/skills/maintenance/template-execution.md` (35,895B / 42,451B), `agents/skills/maintenance/template-unblock.md` (8,440B / 16,632B), `agents/skills/maintenance/survey-arms.md` (70,815B / 85,706B), `agents/skills/maintenance/decisions.md` (75,215B / 92,132B), `agents/skills/maintenance/SKILL.md` (35,566B / 44,178B), and `agents/skills/maintenance/duties-core.md` (12,812B / 16,599B): pair prose additions with targeted trimming of superseded or redundant parentheticals in the edited bullets per `AGENTS.md` Skill text anti-growth rules.
- No new scheduler state-file fields and no schema-version change (`rearm_note`, `pending_dispatch`, `pending_rearm`, `next_turn_at`, `parent_automation_id`, `parent_automation_form`, and `parent_absent_since` are existing schema-4 fields).
- Follow `projects/.ai-playbook/python_guidelines.md` for all Python edits and tests (`scripts/rearm_on_touch.py`, `scripts/test_rearm_on_touch.py`).
- All modified files stay em-dash-free and pass `scripts/scan-public-hygiene.sh`.
- Existing frozen-span test pins (`scripts/test_quota_wall_doctrine.py`, `scripts/test_maintenance_d17_continuation_scenarios.py`, `scripts/test_rearm_on_touch.py`, `scripts/test_scheduler_state_verify.py`) stay green without weakening assertions (in particular, `template-authoring.md:28` `WORK-CONSERVATION CONTINUATION DUTY` and `zcode-dispatch-ladder.md:38` `Dispatch discipline and loop stand-down` stay untouched).

## Evaluation Criteria

**Quality dimensions:**
- **Correctness:** `zcode-recurring-recipe.md` defines the canonical 20-minute cadence across both `cronExpr` (`*/20 * * * *`, `0,20,40 * * * *`) and ZCode `scheduleRule` (`{unit: "minute", interval: 20}`), decouples it from the 2-hour operational cadence period, specifies listing-confirmed `In-place live-parent drift sync` (with full verify-adopt state updates, non-mutating unreadable-listing fallback, and confirmed darkened-parent recovery split), and blocks empty-queue self-pause while any valid `pending_dispatch` or `pending_rearm` park stands (single-sourced with `template-authoring.md:20` and `template-execution.md:158`); `duties-core.md` delegates steps (2) and (3) cleanly in tool-agnostic prose; `zcode-dispatch-ladder.md`, `template-authoring.md`, `template-execution.md`, `template-unblock.md`, `decisions.md`, and `survey-arms.md` align bound-session post-reset wake reuse (requiring active `lifecycleStatus` and future `nextRunAt`), `launchd` carve-out, and unified post-Step-2 / pre-Step-3 lock-claimed `quota-pause-resume` discharge end to end.
- **Test coverage:** `scripts/test_rearm_on_touch.py` exercises both `parent-sync-refused` and `parent-sync-unverified` on armed-again listings (retained inside 2-hour `CADENCE`, cleared after 2-hour expiry, cleared on mismatched parent id) AND state-first `classify_state_first` `2 * CADENCE` `listing-required` (`reason="live-bound-rearm-note"`, including differing-id migration bounds) vs aged, future-dated, empty-id, unknown-token, or unstructured `parent-ok`, and passes alongside all existing regression suites.
- **Budget and hygiene:** `scripts/skill_text_budget.py --check` exits 0 with `zcode-recurring-recipe.md` <= 21,721 bytes and `state-file.md` <= 64,721 bytes; zero em-dashes across all twelve scoped files; public hygiene scans exit 0.

**Done when:**
- Every Task 1-3 checkbox is verified complete and all dedicated per-file pins, negative sweeps, and fail-closed gates in `## Validation Commands` pass.
- `scripts/test_rearm_on_touch.py`, `scripts/test_maintenance_d17_continuation_scenarios.py`, `scripts/test_quota_wall_doctrine.py`, and `scripts/test_scheduler_state_verify.py` all pass under `scripts/py_guard.sh`.
- `scripts/skill_text_budget.py --check`, `scripts/check-no-em-dash.sh`, and `scripts/scan-public-hygiene.sh` all exit 0, and byte bounds hold for `zcode-recurring-recipe.md` and `state-file.md`.

**Ship when:**
- Supersede active directive `D-3` (`0 11 * * *`) in `docs/maintenance/operator-directives.md` citing `docs/history/questions/answered/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md` and this landing plan under `operator-directives.md:12`'s durable-text supersession shape, adding that commit's SHA to `SANCTIONED_LANDING_SHAS` in `scripts/test_quota_wall_doctrine.py` `[class: OPERATIONS_FOLLOW_UP]` (evidence owner: operator; closure condition: `docs/maintenance/operator-directives.md` shows `D-3` with `status: superseded` and `test_quota_wall_doctrine.py` passes; evidence sources: `docs/maintenance/operator-directives.md` and pytest output after Tasks 1-3 land).
- Unpause or re-enable live `automation-8714ad41-6760-42b8-855e-d124dd417586` (observed paused on 2026-12-02) and verify the first `CronUpdate`-capable turn (or direct operator update) syncs its prompt to the fill-to-cap template and its cadence to every 20 minutes `[class: OPERATIONS_FOLLOW_UP]` (evidence owner: operator; closure condition: `CronList` shows the repo's standing recurring parent `enabled: true`, `recurring: true`, canonical fill-to-cap prompt, canonical 20-minute cadence via `cronExpr` or `scheduleRule`, future `nextRunAt`; evidence sources: live `CronList` output after Tasks 1-3 land).
- Machinery admission review on `2027-03-02` `[class: OPERATIONS_FOLLOW_UP]` (evidence owner: operator; closure condition: review catch frequency, bound-session post-reset wake reuse outcomes, false-`G2`-trip rate under the 40-minute 3-turn escalation window, 6x no-op/peak turn volume, and false-positive cost against `docs/history/questions/answered/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md`; evidence sources: scheduler state notes, `G2` alert history, and task-index fire outcomes after Tasks 1-3 land).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/zcode-recurring-recipe.md` (Task 1; lines 3, 15, 16, 18)
- `agents/skills/maintenance/duties-core.md` (Task 1; line 5 steps (2) and (3); step (1) migration-compat untouched)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 2; lines 21, 30, 32, 39; line 38 frozen)
- `agents/skills/maintenance/template-authoring.md` (Task 2; lines 18 `CLOSING PARK DISCHARGE DUTY`, 20 `FINAL STEP`, and 26 `QUOTA-PAUSE RESUME-ARM DUTY` only; line 28 frozen)
- `agents/skills/maintenance/template-execution.md` (Task 2; lines 150 `CLOSING PARK DISCHARGE DUTY` and 158 `FINAL STEP` only; all other paragraphs frozen)
- `agents/skills/maintenance/template-unblock.md` (Task 2; lines 73-83 `CLOSING PARK DISCHARGE DUTY` only; all other paragraphs frozen)
- `agents/skills/maintenance/survey-arms.md` (Task 2; lines 33 `Pending dispatch` and 36 `Parked-intent discharge` only; all other bullets frozen)
- `agents/skills/maintenance/decisions.md` (Task 2; line 34 `Occupied-lane chaining` 5h-wall arm only; all other bullets frozen)
- `scripts/rearm_on_touch.py` (Task 3)
- `agents/skills/maintenance/state-file.md` (Task 3; lines 14, 73, and 81 only; all other paragraphs frozen)
- `agents/skills/maintenance/SKILL.md` (Task 3; Step 0 `rearm-on-touch check` Consultation sub-bullet line 72 only; all other paragraphs frozen)

**Tests:**
- `scripts/test_rearm_on_touch.py` (Task 3)
- `scripts/test_maintenance_d17_continuation_scenarios.py` (review-only)
- `scripts/test_quota_wall_doctrine.py` (review-only)
- `scripts/test_scheduler_state_verify.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/operator-directives.md`; operator-owned directive home, referenced only (`D-3` supersession tracked under `Ship when`).
- `agents/skills/maintenance/zcode-primitive-verification.md` and `agents/skills/maintenance/zcode-scheduling-primitives.md`; their `15 */2` mentions are immutable 2026-11-22 live-probe historical witnesses, not the operative backbone cadence.
- `scripts/execute_plan_runtime.py`; its 2-hour `CARRIER_LIVENESS_GRACE_WINDOW_SECONDS` is part of the decoupled operational cadence horizon and stays unchanged.
- `agents/skills/maintenance/CHANGELOG.md` and `agents/skills/maintenance/templates-CHANGELOG.md`; no operative rule text lives there.

## Validation Commands

Authoring-time validation preamble (derived at `a0ebfefbf`, 2026-12-02, inside the authoring worktree):
- Measured reservoir baselines (rule 47): `agents/skills/maintenance/zcode-recurring-recipe.md` = 21,059 bytes (advisory ratchet cap 21,721, blocking ceiling 100,000; lines 3, 15, 16, and 18 carry 4,913 bytes of parentheticals combined; committed post-change bound <= 21,721 bytes); `agents/skills/maintenance/state-file.md` = 64,721 bytes (advisory ratchet cap 63,252, blocking ceiling 100,000; committed post-change bound <= 64,721 bytes, net delta <= 0).
- Pre-round baseline checks (re-verified 2026-12-02 against `a0ebfefbf` after Round 3 fold): `check-no-em-dash.sh` clean (0 hits across all 12 target files and the plan), `scan-public-hygiene.sh` exit 0 (`OUTCOME: pass`), `cause_check.py lint-question` exit 0 (`OUTCOME: pass`), `plan_readiness.py --pre-round` exit 0 (`OUTCOME: pass`), `skill_text_budget.py --check` exit 0 (`OUTCOME: pass`), `bash -n` over the Validation Commands block exit 0, focused pytest baseline 105 passed. Every new Task 1-3 positive pin, exact-count pin, and bracket-escaped negative sweep executed RED (`rc=1`) against `a0ebfefbf`; the `CADENCE = timedelta(hours=2)` line is declared as a regression guard (`rc=0` today, must stay `rc=0`); `expect_no_match` verified in all three polarities (match -> `rc=1`, clean absence -> `rc=0`, unreadable/missing operand -> `rc=1`).

```bash
REPO="$(git rev-parse --show-toplevel)" || exit 1
cd "$REPO" || exit 1

expect_no_match() {
  local pat="$1"
  shift
  local rc=0
  grep -nE "$pat" "$@" >/dev/null 2>&1 || rc=$?
  if [ "$rc" -eq 0 ]; then
    echo "FAIL: forbidden pattern matched: $pat in $*" >&2
    exit 1
  elif [ "$rc" -ge 2 ]; then
    echo "FAIL: grep tool error (rc=$rc) for pattern $pat in $*" >&2
    exit 1
  fi
}

# Task 1: 20-minute backbone cadence, scheduleRule equivalence, operational-horizon decoupling, listing-confirmed drift sync, and empty-queue park guard
# Bracket-escaped regexes avoid self-match if swept; assert legacy 2h cron and old no-mutation clauses are gone.
expect_no_match '15 [*]/2 [*] [*] [*]' agents/skills/maintenance/zcode-recurring-recipe.md
grep -qF '*/20 * * * *' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: canonical 20-minute cadence missing in zcode-recurring-recipe.md" >&2; exit 1; }
grep -qF '0,20,40 * * * *' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: equivalent canonical cron form missing in zcode-recurring-recipe.md" >&2; exit 1; }
grep -qF 'scheduleRule' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: ZCode scheduleRule equivalence missing in zcode-recurring-recipe.md" >&2; exit 1; }
grep -qF 'Operational-horizon decoupling' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: 2-hour operational horizon decoupling missing in zcode-recurring-recipe.md" >&2; exit 1; }
grep -qF 'In-place live-parent drift sync' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: in-place drift sync clause missing in zcode-recurring-recipe.md" >&2; exit 1; }
grep -qF 'parent-sync-refused' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: parent-sync-refused token missing in zcode-recurring-recipe.md" >&2; exit 1; }
grep -qF 'parent-sync-unverified' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: parent-sync-unverified token missing in zcode-recurring-recipe.md" >&2; exit 1; }
grep -qF 'parent-prompt-synced' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: parent-prompt-synced token missing in zcode-recurring-recipe.md" >&2; exit 1; }
tr -d '`' < agents/skills/maintenance/zcode-recurring-recipe.md | grep -qF 'no standing valid pending_dispatch or pending_rearm park' || { echo "FAIL: empty-queue park-refusal conjunct missing in zcode-recurring-recipe.md" >&2; exit 1; }
grep -qF 'all pause-refusal conjuncts' agents/skills/maintenance/zcode-recurring-recipe.md || { echo "FAIL: all pause-refusal conjuncts missing in zcode-recurring-recipe.md" >&2; exit 1; }
expect_no_match 'stop without mutating the live [p]arent' agents/skills/maintenance/duties-core.md
test "$(grep -oF 'live-parent drift sync' agents/skills/maintenance/duties-core.md | wc -l)" -eq 2 || { echo "FAIL: expected 2 live-parent drift sync delegations in duties-core.md" >&2; exit 1; }

# Task 2: bound-session post-reset wake coverage, launchd carve-out, blueprint FINAL STEP/closing parity, and unified post-Step-2 / pre-Step-3 lock-claimed quota-pause-resume discharge
grep -E '^- Ladder precheck' agents/skills/maintenance/zcode-dispatch-ladder.md | tr -d '`' | grep -qF 'live-parent drift sync' || { echo "FAIL: Ladder precheck live-parent drift sync consumer missing in zcode-dispatch-ladder.md" >&2; exit 1; }
grep -E '^  2\. Automation-born turns' agents/skills/maintenance/zcode-dispatch-ladder.md | tr -d '`' | grep -qF 'live-parent drift sync' || { echo "FAIL: step 2 in-place drift sync permission missing in zcode-dispatch-ladder.md" >&2; exit 1; }
grep -E '^  2\. Automation-born turns' agents/skills/maintenance/zcode-dispatch-ladder.md | grep -qF 'Bound-session post-reset wake coverage' || { echo "FAIL: step 2 bound-session wake coverage missing in zcode-dispatch-ladder.md" >&2; exit 1; }
grep -E '^  2\. Automation-born turns' agents/skills/maintenance/zcode-dispatch-ladder.md | tr -d '`' | grep -qF 'active lifecycleStatus, and a future nextRunAt' || { echo "FAIL: step 2 active lifecycleStatus and future nextRunAt verification missing in zcode-dispatch-ladder.md" >&2; exit 1; }
grep -E '^  4\. Reduced-toolset terminal' agents/skills/maintenance/zcode-dispatch-ladder.md | grep -qF 'Bound-session post-reset wake coverage' || { echo "FAIL: rung 4 bound-session wake pointer missing in zcode-dispatch-ladder.md" >&2; exit 1; }
grep -E '^- Launchd resume carrier' agents/skills/maintenance/zcode-dispatch-ladder.md | grep -qF 'Bound-session post-reset wake coverage' || { echo "FAIL: launchd carve-out missing in zcode-dispatch-ladder.md" >&2; exit 1; }
tr -d '`' < agents/skills/maintenance/zcode-dispatch-ladder.md | grep -qF 'canonical cadence in agents/skills/maintenance/zcode-recurring-recipe.md' || { echo "FAIL: single-source canonical cadence pointer missing in zcode-dispatch-ladder.md" >&2; exit 1; }
expect_no_match 'step 2 optimization leg is its only [c]onsumer' agents/skills/maintenance/zcode-dispatch-ladder.md
expect_no_match 'both child [c]onjuncts' \
  agents/skills/maintenance/zcode-recurring-recipe.md \
  agents/skills/maintenance/template-authoring.md \
  agents/skills/maintenance/template-execution.md
grep -E '^CLOSING PARK DISCHARGE DUTY' agents/skills/maintenance/template-authoring.md | tr -d '`' | grep -qF 'primitive-free or parent-fired session' || { echo "FAIL: closing park discharge primitive-free quota-pause-resume arm missing in template-authoring.md" >&2; exit 1; }
grep -E '^FINAL STEP' agents/skills/maintenance/template-authoring.md | grep -qF 'all pause-refusal conjuncts' || { echo "FAIL: FINAL STEP all pause-refusal conjuncts missing in template-authoring.md" >&2; exit 1; }
grep -E '^QUOTA-PAUSE RESUME-ARM DUTY' agents/skills/maintenance/template-authoring.md | grep -qF 'Bound-session post-reset wake coverage' || { echo "FAIL: bound-session wake delegation missing in template-authoring.md" >&2; exit 1; }
grep -E '^CLOSING PARK DISCHARGE DUTY' agents/skills/maintenance/template-execution.md | tr -d '`' | grep -qF 'primitive-free or parent-fired session' || { echo "FAIL: closing park discharge primitive-free quota-pause-resume arm missing in template-execution.md" >&2; exit 1; }
grep -E '^FINAL STEP' agents/skills/maintenance/template-execution.md | grep -qF 'all pause-refusal conjuncts' || { echo "FAIL: FINAL STEP all pause-refusal conjuncts missing in template-execution.md" >&2; exit 1; }
awk '/^CLOSING PARK DISCHARGE DUTY/,/^$/' agents/skills/maintenance/template-unblock.md | tr '\n' ' ' | tr -d '`' | grep -qF 'primitive-free or parent-fired session' || { echo "FAIL: closing park discharge primitive-free quota-pause-resume arm missing in template-unblock.md" >&2; exit 1; }
grep -E '^- Occupied-lane chaining' agents/skills/maintenance/decisions.md | grep -qF 'Bound-session post-reset wake coverage' || { echo "FAIL: bound-session wake pointer missing in decisions.md" >&2; exit 1; }
grep -E '^- Pending dispatch:' agents/skills/maintenance/survey-arms.md | tr -d '`' | grep -qF 'after Step 2' || { echo "FAIL: Step 1 quota-pause-resume post-Step-2 guard anchor missing in survey-arms.md" >&2; exit 1; }
grep -E '^- Pending dispatch:' agents/skills/maintenance/survey-arms.md | tr -d '`' | grep -qF 'before Step 3' || { echo "FAIL: Step 1 quota-pause-resume pre-Step-3 discharge pointer missing in survey-arms.md" >&2; exit 1; }
grep -E '^- Parked-intent discharge' agents/skills/maintenance/survey-arms.md | tr -d '`' | grep -qF 'after Step 2' || { echo "FAIL: Parked-intent discharge post-Step-2 guard anchor missing in survey-arms.md" >&2; exit 1; }
grep -E '^- Parked-intent discharge' agents/skills/maintenance/survey-arms.md | tr -d '`' | grep -qF 'primitive-free or parent-fired session' || { echo "FAIL: primitive-free quota-pause-resume discharge missing in survey-arms.md" >&2; exit 1; }
grep -E '^- Parked-intent discharge' agents/skills/maintenance/survey-arms.md | tr -d '`' | grep -qF 'scheduler_state_write_lock' || { echo "FAIL: atomic scheduler_state_write_lock pre-work claim missing in survey-arms.md" >&2; exit 1; }
expect_no_match 'a decision_reason note naming the [p]ark' agents/skills/maintenance/survey-arms.md

# Task 3: LIVE_BOUND_TOKENS, classify_state_first 2-cadence parity, state-file.md, SKILL.md parity, and 2-hour CADENCE preserved
grep -qF '"parent-sync-refused"' scripts/rearm_on_touch.py || { echo "FAIL: parent-sync-refused missing from LIVE_BOUND_TOKENS" >&2; exit 1; }
grep -qF '"parent-sync-unverified"' scripts/rearm_on_touch.py || { echo "FAIL: parent-sync-unverified missing from LIVE_BOUND_TOKENS" >&2; exit 1; }
grep -qF 'live-bound-rearm-note' scripts/rearm_on_touch.py || { echo "FAIL: classify_state_first live-bound-rearm-note check missing in rearm_on_touch.py" >&2; exit 1; }
grep -qF 'CADENCE = timedelta(hours=2)' scripts/rearm_on_touch.py || { echo "FAIL: 2-hour CADENCE constant altered in rearm_on_touch.py" >&2; exit 1; }
grep -qF 'parent-sync-refused' agents/skills/maintenance/state-file.md || { echo "FAIL: parent-sync-refused missing in state-file.md" >&2; exit 1; }
grep -qF 'parent-sync-unverified' agents/skills/maintenance/state-file.md || { echo "FAIL: parent-sync-unverified missing in state-file.md" >&2; exit 1; }
expect_no_match '(stopping|stops) without mutating the live [p]arent' agents/skills/maintenance/state-file.md
grep -qF 'live-parent drift-sync refusal bounds' agents/skills/maintenance/SKILL.md || { echo "FAIL: live-parent drift-sync refusal bounds missing in SKILL.md" >&2; exit 1; }

# Measured reservoir byte-budget assertions (provenance: a0ebfefbf, 2026-12-02)
test "$(wc -c < agents/skills/maintenance/zcode-recurring-recipe.md)" -le 21721 || { echo "FAIL: zcode-recurring-recipe.md exceeded 21721-byte cap" >&2; exit 1; }
test "$(wc -c < agents/skills/maintenance/state-file.md)" -le 64721 || { echo "FAIL: state-file.md grew past 64721-byte baseline" >&2; exit 1; }

# Focused suites (plan-specific validation; focused-never-full policy)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest \
  scripts/test_rearm_on_touch.py \
  scripts/test_maintenance_d17_continuation_scenarios.py \
  scripts/test_quota_wall_doctrine.py \
  scripts/test_scheduler_state_verify.py -q || { echo "FAIL: focused pytest suites failed" >&2; exit 1; }

# Budget, em-dash (all 12 scoped files including non-Markdown), and hygiene gates
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo "FAIL: skill_text_budget check failed" >&2; exit 1; }
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file \
  agents/skills/maintenance/zcode-recurring-recipe.md \
  agents/skills/maintenance/duties-core.md \
  agents/skills/maintenance/zcode-dispatch-ladder.md \
  agents/skills/maintenance/template-authoring.md \
  agents/skills/maintenance/template-execution.md \
  agents/skills/maintenance/template-unblock.md \
  agents/skills/maintenance/survey-arms.md \
  agents/skills/maintenance/decisions.md \
  agents/skills/maintenance/state-file.md \
  agents/skills/maintenance/SKILL.md \
  scripts/rearm_on_touch.py \
  scripts/test_rearm_on_touch.py || { echo "FAIL: em-dash check failed" >&2; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files \
  scripts/rearm_on_touch.py \
  scripts/test_rearm_on_touch.py || { echo "FAIL: public hygiene --files check failed" >&2; exit 1; }
bash scripts/scan-public-hygiene.sh || { echo "FAIL: public hygiene scan failed" >&2; exit 1; }
```

### Task 1: Canonical 20-minute backbone cadence, listing-confirmed drift sync, and empty-queue park protection

Context surface: the plan's Terms, this task, `## Standing constraints`, and `docs/history/questions/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md` (read-only).

Files:
- `agents/skills/maintenance/zcode-recurring-recipe.md`
- `agents/skills/maintenance/duties-core.md`

Primary class anchors: none (prose-only amendment to skill text; no production class).

Specification:
1. In `agents/skills/maintenance/zcode-recurring-recipe.md` line 3 (`Cadence` bullet):
   - Replace the fallback cadence `15 */2 * * *` (and drop the stale `"token-frugal"` parenthetical) with canonical 20-minute cadence `*/20 * * * *` (recognizing `0,20,40 * * * *` with no conflicting `scheduleRule`, and ZCode `scheduleRule` `{unit: "minute", interval: 20}` paired with a compatible display `cronExpr`, as canonical equivalents; note the operator's 2026-12-02 Option 1 approval supersedes `D-3`'s daily cadence on the backbone carrier), keeping the no-dark-arming-path rule intact.
   - Add an explicit `Operational-horizon decoupling:` sentence stating that the 20-minute recurring poll interval does not change the standing 2-hour operational cadence period used for darkness classification, staleness escapes, attempt bounds, carrier/strand liveness grace windows, probe freshness, or D-19/D-20 decay floors.
2. In `agents/skills/maintenance/zcode-recurring-recipe.md` line 16 (`Turn-start carrier re-arm duty`):
   - Extend the verified live ENABLED recognition-match branch with `In-place live-parent drift sync:` (referencing same-file/state-file rules by name instead of restating them inline):
     - Guard 1 (sole match and full prompt visibility): run drift comparison only when there is exactly one ENABLED recognition match (multiple ENABLED span matches defer to the Duplicate-parent tripwire) and its full prompt is visible in the listing (truncated/hidden prompt: emit no update and report unreadable).
     - Guard 2 (comparison): compare whitespace-normalized listed `prompt` against the assembled canonical template (line 9 with `{REPO_ROOT}` resolved) and verify canonical 20-minute cadence equivalence (`scheduleRule.unit == "minute"` and `scheduleRule.interval == 20`, OR `cronExpr` in `{*/20 * * * *, 0,20,40 * * * *}` with no conflicting `scheduleRule`). When both match, stop without mutating the live parent.
     - Guard 3 (live-bound suppression): check `rearm_note`; if a live `parent-sync-refused` or `parent-sync-unverified` bound for this `parent_automation_id` sits within the 2-hour operational cadence period, suppress the update for this touch and leave the live parent running.
     - Guard 4 (primitive precheck): assert `CronUpdate` is present before mutating; when absent (reduced toolset), emit no update, keep the live parent running, and record a report-only drift notice naming the discharge actors.
     - Mutation (Ownership allowlist + listing-confirmed HOST CAVEAT): call `CronUpdate` once targeting only the state-recorded or just-adopted `parent_automation_id` with `id`, required `title` (`Maintenance scheduler turn`), assembled canonical `prompt`, `recurring: true`, and canonical 20-minute schedule (either `cron: "*/20 * * * *"` with `intervalUnit`/`interval` omitted, or `intervalUnit: "minute"` + `interval: 20` paired with compatible `cron`, per the runtime's tool contract; `CronUpdate` cannot modify `enabled`). Confirm the landed record via one post-update confirming `CronList` verifying `enabled: true`, `recurring: true`, canonical prompt and canonical 20-minute cadence, and a future `nextRunAt`.
     - Outcomes (preserving full verify-adopt state updates):
       - Verified sync: in one targeted state edit record `parent_automation_id` (when adopted), `parent_automation_form: recurring`, updated `next_turn_at`, `parent_absent_since: null`, and clear expired or prior sync-refusal `rearm_note` (preserving unrelated active live bounds); emit `parent-prompt-synced` in turn output / `decision_reason`.
       - Refused, unverified while parent confirmed still live (`enabled: true` with future `nextRunAt` in echo/confirming listing), OR unreadable/errored confirming `CronList` (tool error or truncated prompt, cannot-decide): never delete or recreate the parent (avoiding duplicate-parent tripwire creation on an unreadable listing); record adopted `parent_automation_id`, `parent_automation_form: recurring`, listed `next_turn_at` (when readable), `parent_absent_since: null` (when confirmed still live), and structured first-line `rearm_note` (`parent-sync-refused|<id>|<iso>` on refusal, `parent-sync-unverified|<id>|<iso>` on unverified echo/listing or unreadable confirming listing so the next touch's listing via `live-bound-rearm-note` confirms liveness), and continue.
       - Confirmed darkened by update (strictly when a readable confirming listing or echo affirmatively observes `enabled: false`, non-active `lifecycleStatus`, absent record, or no future `nextRunAt`): record `parent-sync-unverified|<id>|<iso>` and immediately route into the recipe's dark-parent recovery path (`parent_absent_since`, dark-parent create/reactivate or `pending_rearm` plus paired payload copy and `loop-parent-missing` note) so the turn never ends dark.
3. In `agents/skills/maintenance/zcode-recurring-recipe.md` line 18 (`Empty-queue termination`):
   - Add a third pause-refusal conjunct (`no standing valid pending_dispatch or pending_rearm park`, updating `"both child conjuncts"` to `"all pause-refusal conjuncts"`) so a dry parent turn never self-pauses while a verified-reuse wake or re-arm park awaits discharge.
4. Byte-budget reservoir in `agents/skills/maintenance/zcode-recurring-recipe.md` (lines 3, 15, 16, and 18):
   - Condense redundant historical/provenance parentheticals and duplicated restatements across lines 3, 15 (`Re-arm hygiene`), 16 (such as duplicated retired-one-shot and state-edit restatements of lines 3 and 15), and 18 without removing any operative rule so final file size stays <= 21,721 bytes.
5. In `agents/skills/maintenance/duties-core.md` line 5 (`FIRST ACTION` steps (2) and (3); step (1) stays untouched as pre-2026-09-21 migration-compat):
   - Replace both occurrences of `stop without mutating the live parent` with a one-clause tool-agnostic pointer delegating to the recipe's `live-parent drift sync` when the update primitive is present (avoiding ZCode tool names in this runtime-agnostic module), while keeping the rule that the duty never deletes or recreates a verified standing parent.

Checklist:
- [x] `zcode-recurring-recipe.md` defines canonical 20-minute cadence (`*/20 * * * *`, `0,20,40 * * * *`, and ZCode `scheduleRule` equivalence), operational-horizon decoupling, listing-confirmed `In-place live-parent drift sync` with full verify-adopt state updates, and the empty-queue pause-refusal conjunct (`no standing valid pending_dispatch or pending_rearm park`, `"all pause-refusal conjuncts"`): given a live enabled recognition-matched parent carrying stale prompt text or legacy `15 */2 * * *` cadence in a `CronUpdate`-capable session with full prompt visible and no active 2-hour bound, expects one in-place `CronUpdate` confirmed by one post-update listing and recorded as `parent-prompt-synced` [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness for `zcode-recurring-recipe.md` and `duties-core.md`: given a reduced-toolset session, truncated listing prompt, multiple enabled span matches, active 2-hour `parent-sync-refused`/`parent-sync-unverified` bound, a refused/unverified `CronUpdate` leaving the parent still live, OR an errored/truncated post-update confirming `CronList` (cannot-decide), expects zero deletions or recreations of the live parent and structured `parent-sync-refused`/`parent-sync-unverified` `rearm_note` on mutation or confirming-listing failure; given a readable confirming listing/echo affirmatively observing the parent darkened (`enabled: false`, non-active lifecycle, absent record, or no future `nextRunAt`), expects immediate routing into dark-parent recovery; given a standing valid `pending_dispatch`/`pending_rearm` park at a dry boundary, expects empty-queue self-pause refusal [class: IMPLEMENTATION_REQUIRED]
- [x] Verify Task 1 pins, legacy `15 */2 * * *` and `"both child conjuncts"` absence in `zcode-recurring-recipe.md`, dual-site replacement in `duties-core.md` (`stop without mutating the live parent` count 0, `live-parent drift sync` count 2), byte cap <= 21,721 bytes, em-dash clean, and focused suites green [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: add listing-confirmed live-parent drift sync, 20-minute cadence, and park pause guard` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Bound-session post-reset wake reuse, sibling blueprint parity, and unified post-Step-2 lock-claimed park discharge

Context surface: the plan's Terms, this task, `## Standing constraints`, and `agents/skills/maintenance/scheduling.md` Step 5 `Post-reset coverage` (read-only).

Files:
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/template-unblock.md`
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/decisions.md`

Primary class anchors: none (prose-only amendment to skill text; no production class).

Specification:
1. In `agents/skills/maintenance/zcode-dispatch-ladder.md` (lines 21, 30, 32, and 39; line 38 frozen):
   - Line 21 (`Ladder precheck`): replace the stale `"the step 2 optimization leg is its only consumer..."` parenthetical with a concise statement that `CronUpdate` is used only by non-blocking recipe duties (`live-parent drift sync` and `lingered-spawner reactivation re-arm`), so its absence alone never blocks child dispatch.
   - Line 30 (`Child dispatch ladder`, step 2, `Standing-parent carve-out`):
     - Clarify that no dispatch leg deletes or reshapes a confirmed standing recurring parent into a child one-shot, while in-place reconciliation via `CronUpdate` follows `live-parent drift sync` in `agents/skills/maintenance/zcode-recurring-recipe.md`.
     - Add `Bound-session post-reset wake coverage:` inside step 2 beside the standing-parent carve-out:
       - Trigger: when a session bound to the standing recurring parent reaches a verified five-hour wall (`quota-pause-resume`, `stop-before-exhaustion`) or a below-start-threshold withhold and `CronCreate` is unavailable (reduced toolset) or cap-refused against the standing parent, verify the standing parent from the listing first (applying `live-parent drift sync` when `CronUpdate` is present and drift is observed).
       - Verified reuse: when the standing parent is verified ENABLED, `recurring: true`, `active lifecycleStatus, and a future nextRunAt`, carrying the canonical prompt and the `canonical cadence in agents/skills/maintenance/zcode-recurring-recipe.md` (no duplicate cron literals here; matching Task 1 HOST CAVEAT and `scheduling.md:9` timing verification), its first post-reset fire lands within 20 minutes of `reset_at_epoch` (averaging 10 minutes) and satisfies `verify-reuse-first` in `agents/skills/maintenance/scheduling.md` Step 5 (`Post-reset coverage`). The bound session parks `pending_dispatch` with its paired payload copy per the park-path pairing rule, reuses that verified standing parent without deleting it, creating a second wake, or installing `launchd`, and names the parent's `automationId` and first post-reset fire slot on `loop-liveness:`.
       - Safety fallback: when the standing parent is dark, paused, unreadable, carries a missing or past `nextRunAt` or non-active `lifecycleStatus`, or is still on a slower legacy cadence without `CronUpdate`, verified reuse does not hold and the `launchd` resume-carrier pairing plus `pending_dispatch` park fallback remains mandatory.
     - Trim redundant historical parentheticals in lines 21, 30, and 39 to offset prose growth.
   - Line 32 (`Reduced-toolset terminal`, rung 4): add a one-clause pointer so a reduced-toolset wall or below-start-threshold `pending_dispatch` park checks step 2's `Bound-session post-reset wake coverage` before arming `launchd`.
   - Line 39 (`Launchd resume carrier`): add a one-clause carve-out yielding (skipping `launchd` install) when step 2's `Bound-session post-reset wake coverage` confirms a verified standing parent on the canonical cadence, keeping `launchd` mandatory for every other park requiring an out-of-session wake.
2. In `agents/skills/maintenance/template-authoring.md` (lines 18, 20, and 26; line 28 frozen; keep runtime-agnostic vocabulary with zero `Cron*` names):
   - Line 18 (`CLOSING PARK DISCHARGE DUTY`): align with `agents/skills/maintenance/survey-arms.md` (`Parked-intent discharge`) so every closing `quota-pause-resume` discharge (able-session or `primitive-free or parent-fired session` alike) at a probe-fresh boundary checks the pre-claim guards (`G2` no standing alert, `G3` no merge or rebase in progress, `Duplicate-parent tripwire`, `survey_only` not set, and `Fleet cap` corroborated live workers below 3; retaining `pending_dispatch` and its payload copy untouched if any guard trips) and runs that arm's unified atomic `scheduler_state_write_lock` pre-work claim before reload-and-re-derivation, while `pending_rearm` and clocked automation-create dispatches keep the `able-session precheck`, post-dispatch clearing, and park-standing-on-primitive-absence behavior; trim redundant parenthetical wording in line 18 to offset growth.
   - Line 20 (`FINAL STEP`): replace the duplicated two-conjunct list `and both child conjuncts hold (no live pending children[] entry, no armed child in the checked child sets; the checked sets and the pause-refusal conditions per the recipe's empty-queue termination bullet in agents/skills/maintenance/zcode.md, "Recurring automation recipe")` with the single-source pointer `and all pause-refusal conjuncts hold (per the recipe's empty-queue termination bullet in agents/skills/maintenance/zcode.md, "Recurring automation recipe")`.
   - Line 26 (`QUOTA-PAUSE RESUME-ARM DUTY`; inherited by `template-execution.md:152` and `template-unblock.md:71`): clarify beside `"the standing parent matching the recognition shape is not this verification"` that this exclusion scopes only the arming-create already-exists check, and delegate the `launchd`-vs-verified-parent-reuse choice on refused/reduced-toolset parks to `agents/skills/maintenance/zcode-dispatch-ladder.md` (`Bound-session post-reset wake coverage` and `Launchd resume carrier`), trimming redundant restatement wording in line 26 to offset growth.
3. In `agents/skills/maintenance/template-execution.md` (lines 150 and 158 only; keep runtime-agnostic vocabulary with zero `Cron*` names):
   - Line 150 (`CLOSING PARK DISCHARGE DUTY`): apply the same unified `quota-pause-resume` pointer as `template-authoring.md:18` so every closing `quota-pause-resume` discharge (able-session or `primitive-free or parent-fired session`) runs `agents/skills/maintenance/survey-arms.md` (`Parked-intent discharge` pre-claim guards and atomic `scheduler_state_write_lock` pre-work claim), keeping the `able-session precheck` and post-dispatch clearing strictly for `pending_rearm` and clocked automation-create dispatches; trim redundant parenthetical wording in line 150 to offset growth.
   - Line 158 (`FINAL STEP`): apply the same single-source replacement as `template-authoring.md:20`, replacing `both child conjuncts hold (...)` with `all pause-refusal conjuncts hold (per the recipe's empty-queue termination bullet in agents/skills/maintenance/zcode.md, "Recurring automation recipe")`.
4. In `agents/skills/maintenance/template-unblock.md` (lines 73-83 `CLOSING PARK DISCHARGE DUTY` only; keep runtime-agnostic vocabulary with zero `Cron*` names):
   - Align `CLOSING PARK DISCHARGE DUTY` with `template-authoring.md:18`, `template-execution.md:150`, and `agents/skills/maintenance/survey-arms.md` (`Parked-intent discharge`): route every closing `quota-pause-resume` discharge (able-session or `primitive-free or parent-fired session`) at a probe-fresh boundary through that arm's pre-claim guards and unified atomic `scheduler_state_write_lock` pre-work claim, while keeping `able-session precheck`, post-dispatch clearing, and park-standing-on-primitive-absence strictly for `pending_rearm` and clocked automation-create dispatches.
5. In `agents/skills/maintenance/decisions.md` line 34 (`Occupied-lane chaining`, 5h-wall arm; keep runtime-agnostic with zero `Cron*` or cadence literals):
   - Add a one-clause pointer noting that when the runtime overlay's `Bound-session post-reset wake coverage` (`agents/skills/maintenance/zcode-dispatch-ladder.md`) confirms a verified standing recurring parent covers the post-reset window, bound sessions reuse that standing parent without arming a second one-shot, trimming redundant wording in the same clause to offset growth.
6. In `agents/skills/maintenance/survey-arms.md` (lines 33 and 36 only; keep tool-agnostic vocabulary with zero `Cron*` names):
   - Line 33 (`Pending dispatch`): update the `quota-pause-resume` bypass clause so a retained `quota-pause-resume` entry bypasses normal Step 5 dispatch on this path and routes to `Parked-intent discharge` `after Step 2` fixed-order guards (`G2`, `G3`, `Duplicate-parent tripwire`, `Fleet cap`) and `Project-class guard` / `survey_only` pass and `before Step 3` new-target selection, while invalidation clears still apply.
   - Line 36 (`Parked-intent discharge`):
     - Timing and pre-claim guards: for scheduler turns, evaluate and claim a valid probe-fresh `quota-pause-resume` park `after Step 2` fixed-order guards (`G2` no standing alert, `G3` no merge or rebase in progress, `Duplicate-parent tripwire`, `Fleet cap` corroborated live workers below 3) and `Project-class guard` / `survey_only` pass (preserving the pause-semantics carve-out that the paused lineage's own standing branch/worktree does not block its own resume, never reordering Step 2 per `SKILL.md:58`) and `before Step 3` new-target selection; for closing child discharges that do not run Step 2, check those same pre-claim guards directly before claiming. When any guard trips, retain `pending_dispatch` and its paired payload copy untouched (no lock claim, no clear, no payload delete) and record the tripping guard in `decision_reason` (or the closing report).
     - Unified atomic pre-work claim (retiring the legacy `decision_reason` note protocol): explicitly retire and replace `"a resume-shaped discharge records its intent before re-derivation (a decision_reason note naming the park) and a second session finding that note yields without resuming"` with one unified atomic `scheduler_state_write_lock` pre-work claim governing every `quota-pause-resume` discharge (able-session, child, interactive, and `primitive-free or parent-fired session` alike, for both `execute` and `author` kinds, under all existing validity, no-fresh-activity, no-standing-wall, no-same-session, mode-exclusion, rate-pressure, `authoring_cycle_gate`, and landing guards; keeping the `able-session predicate` and post-dispatch `"then clears the discharged field in one targeted state edit"` strictly for `pending_rearm` and clocked automation-create dispatches): read the paired payload copy from disk, then inside one `scheduler_state_write_lock`-guarded targeted state edit (`scripts/scheduler_state_lock.py`, verified per `state-file.md:23` under the existing writer classes in `state-file.md:13-14`) re-verify `pending_dispatch` still matches (yielding if already cleared or changed), append this session's `(in-session)` `children[]` entry (`created_at` strictly after `decided_at`, `outcome: "pending"`, keep-last-20 trim, immediately visible to `guards.md:16` fleet-cap counting and the no-fresh-activity guard, and carried forward by Step 6 per `state-file.md:21`), and clear `pending_dispatch` to `null`; delete the paired payload copy only after the state edit survives per consume-after-survival, then run reload-and-re-derivation and record the `(in-session)` `children[]` entry's completion outcome. Trim redundant parenthetical wording in lines 33 and 36 to offset growth.

Checklist:
- [x] `zcode-dispatch-ladder.md` (lines 21, 30, 32, 39), `template-authoring.md` (lines 18, 20, 26), `template-execution.md` (lines 150, 158), `template-unblock.md` (lines 73-83), `decisions.md` (line 34), and `survey-arms.md` (lines 33, 36) wire bound-session post-reset wake reuse end to end: given a parent-bound session (reduced-toolset or cap-refused) at a five-hour wall or below-start-threshold stop whose standing parent is verified enabled with active `lifecycleStatus`, a `future nextRunAt`, canonical prompt, and canonical cadence, expects `pending_dispatch` + payload copy parked, `launchd` skipped, the standing parent named on `loop-liveness:`, blueprint `FINAL STEP` refusing self-pause while the park stands, and the waking probe-fresh turn (or closing child, able-session or primitive-free/parent-fired alike) verifying pre-claim guards (`after Step 2` and `before Step 3` in scheduler turns), atomically claiming `quota-pause-resume` under `scheduler_state_write_lock` (`(in-session)` `children[]` append + `pending_dispatch` clear + consume-after-survival payload delete), and discharging it (execute or author) in-session [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness across Task 2 files: given a dark, paused, unreadable, missing/past-`nextRunAt`, non-active-`lifecycleStatus`, or legacy-cadence standing parent without `CronUpdate`, expects verified reuse to decline and `launchd` resume-carrier pairing + `pending_dispatch` park fallback to apply unchanged; given any tripping guard (`G2` alert, `G3` merge/rebase in progress, `Duplicate-parent tripwire`, `survey_only`, or `Fleet cap` at 3), expects `pending_dispatch` and its payload copy retained untouched (no claim, clear, or payload delete); given a second 20-minute tick arriving while ANY session (able-session or reduced-toolset) runs an in-session `quota-pause-resume` resume, expects the already-cleared `pending_dispatch` and pending `(in-session)` `children[]` entry (surviving Step 6 carry-forward and counted by `guards.md:16`) to prevent any double-resume; `pending_rearm` and clocked automation-create discharges still require the `able-session predicate`; no dispatch leg ever deletes or reshapes the standing parent into a child one-shot [class: IMPLEMENTATION_REQUIRED]
- [x] Verify Task 2 bullet-scoped pins (including lines 21/30/32/39 on `zcode-dispatch-ladder.md`, `after Step 2` + `before Step 3` on `survey-arms.md`, multi-line closing discharge on `template-unblock.md`), `"both child conjuncts"` absence across `zcode-recurring-recipe.md`, `template-authoring.md`, and `template-execution.md`, `"a decision_reason note naming the park"` absence in `survey-arms.md`, stale `CronUpdate` only-consumer absence in `zcode-dispatch-ladder.md`, `test_quota_wall_doctrine.py`, em-dash clean, and budget gate pass [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: wire bound-session post-reset wake reuse and unified lock-claimed park discharge` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Live-bound sync refusal token parity in `rearm_on_touch.py`, `state-file.md`, and `SKILL.md`

Context surface: the plan's Terms, this task, `## Standing constraints`, and `projects/.ai-playbook/python_guidelines.md` (read-only).

Files:
- `scripts/rearm_on_touch.py`
- `scripts/test_rearm_on_touch.py`
- `agents/skills/maintenance/state-file.md`
- `agents/skills/maintenance/SKILL.md`

Primary class anchors:
- `LIVE_BOUND_TOKENS` and `classify_state_first` in `scripts/rearm_on_touch.py`, live-bound refusal token registry and state-first classifier consulted by `is_live_bound_rearm_note` and `run_check`

Specification:
1. In `scripts/rearm_on_touch.py`:
   - Add `"parent-sync-refused"` and `"parent-sync-unverified"` to `LIVE_BOUND_TOKENS` (keeping `CADENCE = timedelta(hours=2)` unchanged).
   - Extract a small private structured-line helper shared with `is_live_bound_rearm_note` that validates `len(parts) >= 3`, `parts[0] in LIVE_BOUND_TOKENS`, non-empty automation id (`bool(parts[1])`), and valid ISO timestamp `recorded_at`, and update `classify_state_first`: when `recorded` is non-empty and `absent_since is None`, if the helper parses a valid `LIVE_BOUND_TOKENS` line whose `recorded_at` satisfies `timedelta(0) <= (now - recorded_at) <= 2 * CADENCE` (id-agnostic across `LIVE_BOUND_TOKENS`, matching `SKILL.md:72`'s 2-cadence cannot-decide rule so Duplicate-parent migration bounds targeting an old-form id and differing-id sync bounds trigger listing confirmation and cleanup, and 20-minute state `mtime` refreshes do not hide recently expired bounds from interactive state-first touches), return `build_verdict(CLASS_LISTING_REQUIRED, reason="live-bound-rearm-note", notes=notes)`.
2. In `scripts/test_rearm_on_touch.py`:
   - Add parametrized RED-to-GREEN tests covering both `"parent-sync-refused"` and `"parent-sync-unverified"`:
     - Armed-again listing: inside the 2-hour `CADENCE` window with matching live parent id -> `rearm_note` retained untouched (`bookkeeping is None`, `class == "parent-ok"`); past `CADENCE` (2h 5m old) -> cleared to `None`; inside `CADENCE` with mismatched parent id -> cleared to `None`.
     - State-first (no `--listing-json`, fresh state `mtime`): inside `CADENCE` (30m old), in the second cadence window (2h 30m old, inside `2 * CADENCE`), and a differing-id migration-arm bound (`refused-delete-leg|old-form-2|<30m ago>` beside `parent_automation_id="parent-live-1"`) -> `class == "listing-required"`, `reason == "live-bound-rearm-note"`; past `2 * CADENCE` (4h 5m old), future-dated, empty automation id (`parent-sync-refused||<30m ago>`), unknown token, or unstructured `rearm_note` -> `class == "parent-ok"`.
3. In `agents/skills/maintenance/state-file.md` (lines 14, 73, and 81):
   - Line 73 (`rearm_note` paragraph): add the live-parent drift-sync refusal bounds (`parent-sync-refused` and `parent-sync-unverified`, structured first line with the synced parent id) to the structured writers list and add verified live-parent drift-sync success to the clearers list.
   - Lines 14 and 81 (`A child's re-arm FIRST ACTION` and `next_turn_at` Writers): replace `stopping without mutating the live parent` (line 14) and `that stops without mutating the live parent` (line 81) with concise clauses referencing in-place drift sync per the recipe without deleting or reshaping the live parent.
   - Tighten redundant parenthetical wording across lines 14, 73, and 81 in the same edit so `state-file.md` final byte size is <= 64,721 bytes (net byte delta <= 0).
4. In `agents/skills/maintenance/SKILL.md` line 72 (Step 0 `rearm-on-touch check` Consultation sub-bullet):
   - Add `and the live-parent drift-sync refusal bounds` beside `the lingered-spawner reactivation re-arm's failure bounds` in the structured-writers enumeration and trim an equivalent redundant parenthetical clause in line 72 to offset growth.

Checklist:
- [x] `LIVE_BOUND_TOKENS` and `classify_state_first` in `scripts/rearm_on_touch.py` retain `parent-sync-refused|<id>|<ts>` and `parent-sync-unverified|<id>|<ts>` on armed-again listings within `CADENCE`, clear them on expiry or mismatched parent id, and return `listing-required` (`reason="live-bound-rearm-note"`) state-first for any valid non-empty-id `LIVE_BOUND_TOKENS` line within `2 * CADENCE` (including differing-id migration bounds), while `CADENCE` remains `timedelta(hours=2)` [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: state-first returns `parent-ok` (no spurious listing) for an unknown token, future timestamp, past `2 * CADENCE`, empty automation id (`token||<iso>`), or unstructured `rearm_note`, while returning `listing-required` (`reason="live-bound-rearm-note"`) for a valid differing-id `LIVE_BOUND_TOKENS` line within `2 * CADENCE` so stale mismatched bounds reach listing verification; on an armed-again listing (`--listing-json`), a `parent-sync-refused` or `parent-sync-unverified` bound targeting a different automation id clears `rearm_note` to `None` rather than suppressing unrelated repairs [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect RED: new parametrized `parent-sync-refused` / `parent-sync-unverified` listing-retention and state-first `2 * CADENCE` tests (including empty-id and differing-id migration-arm cases) in `scripts/test_rearm_on_touch.py` fail on current `rearm_on_touch.py` [class: REPOSITORY_TEST]
- [x] Update `scripts/rearm_on_touch.py`, `agents/skills/maintenance/state-file.md` (lines 14, 73, 81; net bytes <= 0), and `agents/skills/maintenance/SKILL.md` (line 72) [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect GREEN: full `## Validation Commands` block passes (all pins, negative sweeps, fail-closed guards, byte bounds <= 21,721 and <= 64,721, four focused pytest suites, `skill_text_budget.py --check`, em-dash across all 12 files, and public hygiene scans) [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: register live-parent drift-sync refusal bounds and state-first 2-cadence parity` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity-gap.md`: completed and deleted on 2026-12-02 when this plan executed and archived.

## Disposition of question file

- `docs/history/questions/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md`: moved to `docs/history/questions/answered/2026-12-02-live-parent-prompt-drift-and-reset-wake-continuity.md` with `for: []` on 2026-12-02 (standing Option 1 approval cited by `## Ship when`).
