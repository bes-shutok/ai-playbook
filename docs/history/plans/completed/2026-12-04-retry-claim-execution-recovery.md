# Plan: Recover Interrupted Retry Claims

Follow-up to: `docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md`

Backlog origin: none
Driving force: automation
Surface: agents/skills/maintenance/state-file.md, agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md
Plan review record: the review series .ai-playbook/reviews/2026-12-04-plan-review-retry-claim-execution-recovery-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 3.0h total, largest task 1.5h
Executed: yes (7a2040c119203c56da4fc0f92477052e671bd349)
Execution dependency: docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md (land first; this plan consumes the retry marker and paired-payload contract introduced there)

## Terms

- retry intent: the keyed `carrier-retry-arm|` marker and its origin-keyed payload copy. A matching `pending_dispatch` may point to the same target.
- claimant: the in-session `children[]` row that owns a target while it runs.
- durable outcome evidence: recorded target state that proves work completed, stopped before work, or made partial progress.
- carrier plan: `docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md`. It owns retry generation and the initial parked marker and payload; it is still open and must land before this plan executes.
- session-identity plan: `docs/history/plans/completed/2026-12-04-fleet-cap-active-session-attribution.md`. It added runtime and session ids to child rows; its execution tip is `8ebe17d1e17c9400e5728946c2e9661e1626deaf`, and archive commit `892fb3d7079771a71d62ce9584a306f8ecb82b27` is in current `main` history.
- existing resume path: a target-specific continuation flow already defined by the repository. This plan adds no new continuation flow.

## Why

The retry claim can consume its intent before the target starts. An interruption at that point leaves no retry for a later survey to find. Keep the intent until a durable outcome exists.

## Gist & Examples

TLDR: keep parked retries recoverable through execution, because automation must finish bounded work without losing or duplicating it.

**Before (planned claim path):** a claim appends an in-session child row and marks the retry as armed. It clears a matching `pending_dispatch` and deletes the paired payload. Then it starts the target. An interruption after the edit can leave no retry to recover.

**After (this plan):** the retry marker and payload stay available while the claimant runs. A later survey checks the exact runtime and session ids. A live claimant holds the target. A terminal claimant with proven no work can retry the same intent. A completed target is finalized without replay.

**Edge cases:** partial progress uses an existing resume path when its evidence is exact. Missing, partial, or conflicting evidence keeps the retry held. An unrelated `pending_dispatch` stays unchanged.

## Outcome

An interrupted retry remains discoverable until its target has a durable outcome.

- A live claimant prevents a second dispatch.
- A terminal claimant with proven no work can retry the same intent once.
- Completed work is not replayed. Partial or unknown work stays held unless an existing resume path is proven.

Follow-up disposition: if execution finds a separate retry-loss path outside these cases, create a related backlog item with a ready-to-dispatch prompt. Record a rejected lead with its evidence.

Gate delta: add five outcome cases to the existing retry-discharge duty, priced by the answered 2026-11-28 work-conservation decision. Expected catches: interrupted in-session claims. False-positive cost: a delayed retry while evidence is checked. Review three months after landing. Add no state field, record class, or provider. Remove pre-execution clearing of the matching park and paired payload. Add no blocking review-layer step.

## Assumptions

- assume the claim consumes the retry too early; basis: the carrier plan clears its matching park and deletes its payload before target work starts.
- assume the existing marker, payload, and child identity are sufficient when they produce one exact target and claimant match. Any non-unique match stays held.
- simpler-design comparison: reuse the existing marker, payload, and child row. A separate claim record adds a writer and recovery path.
- the delete option was to remove automatic retry and require manual recovery. It conflicts with the approved work-conserving direction.
- backward check: the earlier detector covers death before the first turn. This plan covers interruption after an in-session claim and preserves that detector.
- partial progress uses an existing target-specific resume flow. If the flow or evidence is unclear, hold. Basis: the operator-approved existing-records design.
- landed seam: re-anchor on the completed session-identity plan above. Its shared-field changes supply exact runtime and session ids; this plan owns retry-intent preservation and recovery. No field-sourcing change is repeated here.
- pending seam: the carrier plan remains open and its marker and payload exist only in that plan on the current base. The execution dependency above ensures this plan starts from the landed producer contract; re-derive the shared source sections after that landing.
- cause pass: Family E, temporal and ordering invariants. The competing cause was invalid target discovery. The claim sequence refutes it because it clears intent before target reload.

Decision points requiring a grill: Reuse existing records; source: operator accepted the recommended option; date: 2026-12-04; affects: Task 1.

## Standing constraints

- Keep the retry marker and origin-keyed payload until the outcome is resolved.
- Clear `pending_dispatch` only when it still names the retry target. Preserve an unrelated park byte-for-byte.
- Match a claimant with exact runtime and session ids. Missing, mismatched, or non-unique evidence holds the affected retry.
- Do not add a state field, record class, provider, or new continuation flow.

## Evaluation Criteria

**Quality dimensions:**
- correctness: each claimant state has one observable disposition. No retry is lost or dispatched twice.
- simplicity: the existing marker, payload, and child row stay the source of truth. No new schema field or record class is added.
- observability: a held retry reports the exact evidence gap. Its marker and payload stay intact.

**Done when:**
- The claim, survey recovery, and closeout paths define live, terminal-no-work, completed, partial-progress, and unknown cases.
- An interruption witness covers the claim-to-work gap. It proves recovery with no loss or duplicate dispatch.
- The focused behavior checks and validation commands pass on the final touched files.

**Ship when:**
- [class: OPERATIONS_FOLLOW_UP] The carrier plan must land before implementation starts. Evidence owner: this plan's executor. Closure: its completed record shows `Executed: yes`, and the recorded execution tip and landing commit are reachable from `main`. Sources: the completed carrier plan and `git log` on `main`.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- none

**Tests:**
- no test path is preselected; execution selects existing behavior pins and supporting tests from repository evidence.

**Documentation:**
- `agents/skills/maintenance/state-file.md` (Task 1)
- `agents/skills/maintenance/survey-arms.md` (Task 1)
- `agents/skills/maintenance/template-authoring.md` (Task 1)
- `agents/skills/maintenance/template-execution.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. A finding is in scope when it implements a task, fixes a plan regression, closes implied wiring or docs, or contradicts an altered contract. Drop weak or speculative links with a reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/guards.md`; reason: the session-identity plan owns runtime-local cap admission.
- Other retry eligibility, retry generation, or carrier death behavior; reason: the carrier plan and its origins own those contracts.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh bash scripts/check-no-em-dash.sh touched
scripts/py_guard.sh bash scripts/scan-public-hygiene.sh
```

### Task 1: Preserve retry intent through execution

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/state-file.md`
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/template-authoring.md`
- `agents/skills/maintenance/template-execution.md`

- [x] Given a parked retry intent, expects the claim to retain its keyed marker and paired payload until resolution [class: IMPLEMENTATION_REQUIRED]
- [x] Given a matching `pending_dispatch`, expects it to stay set through the target run; clear it only after completion [class: IMPLEMENTATION_REQUIRED]
- [x] Given an unrelated park, expects it to remain byte-for-byte unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Given one child row with matching kind, target, runtime id, and session id, expects one exact claimant match [class: IMPLEMENTATION_REQUIRED]
- [x] Given multiple candidate rows, missing identity, or a mismatched status response, expects a hold with no second dispatch [class: IMPLEMENTATION_REQUIRED]
- [x] Given exact session status `live`, expects the survey to retain the retry and avoid another claim [class: IMPLEMENTATION_REQUIRED]
- [x] Given a terminal claimant and conclusive no-work evidence, expects one retry from the same key with no new retry generation [class: IMPLEMENTATION_REQUIRED]
- [x] Given completion evidence before closeout, expects finalization to clear only a matching `pending_dispatch` [class: IMPLEMENTATION_REQUIRED]
- [x] Given the same completion case, expects payload deletion only after the state edit survives; completed work is never replayed [class: IMPLEMENTATION_REQUIRED]
- [x] Given exact partial progress and an existing resume path, expects that path to resume from recorded state; otherwise hold [class: IMPLEMENTATION_REQUIRED]
- [x] Given missing, malformed, conflicting, or incomplete evidence, expects no clear and no dispatch; report the reason [class: IMPLEMENTATION_REQUIRED]
- [x] Given an unrelated eligible target, expects it to continue through its own guards while one retry is held [class: IMPLEMENTATION_REQUIRED]
- [x] Add or extend a behavior pin for interruption after claim and before target work; prove the old early-consume sequence fails [class: REPOSITORY_TEST]
- [x] Run → expect RED: the interruption pin fails on early consume and passes only when intent survives the claim boundary [class: REPOSITORY_TEST]
- [x] Write the minimal reader, claim, and closeout changes in the four listed skill files; keep existing target guards and failure rules [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: selected behavior pins cover live, terminal-no-work, complete, partial, unknown, and ambiguous evidence [class: REPOSITORY_TEST]
- [x] All Validation Commands exit 0 on the final touched files [class: REPOSITORY_TEST]
- [x] Commit: `fix: preserve parked retry intent through execution`
