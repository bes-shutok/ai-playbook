# Plan: Reconcile constrained governor verdicts with work continuation

Backlog origin: docs/history/backlog/2026-11-25-governor-constrained-defer-blocks-indefinite-operation.md
Driving force: efficiency + simplicity
Surface: agents/skills/maintenance/decisions.md, agents/skills/maintenance/quota-policy.md, agents/skills/maintenance/survey-arms.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/plans/completed/2026-11-24-turn-level-work-conservation-quota-idle.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-11-26-plan-review-governor-constrained-defer-doctrine-conflict-r*.md
Execution budget: 1.5h total, largest task 1.5h
Executed: no

## Terms

- **Non-exhausted governor class:** `tightening` or `constrained`; it records pressure but does not stop eligible lane work.
- **Registry in-session fallback:** the audit or retriage dispatch path used when idle-time dispatch is unavailable and its stated probe and session conditions hold.

## Why

The governor's tightening and constrained classes can defer eligible work while the per-window probe and continuation doctrine permit it. The registry's in-session audit fallback also inherits that work-lane defer despite having its own probe and session conditions. This plan aligns both readers with the existing work-continuation policy while preserving independent safety stops.

Root-cause family: Family D (single source of truth): older governor floor language and the later continuation doctrine leave two competing quota authorities for the same work decision. The existing `Why` section owns this cause explanation.

## Gist & Examples

TLDR: make non-exhausted governor classes telemetry and let the existing probe conditions govern eligible work, for efficiency and simplicity.

Before: a usable probe says continue, but a `constrained` verdict defers authoring or execution; a due registry audit is also held by that class.

After: the class remains recorded as pressure telemetry, while the existing probe pause, primary 95 percent stop, rate pressure, near-reset rule, and exhausted integrity class keep their current effects. Registry fallback follows its enumerated probe and session conditions.

## Outcome

Eligible work continues when the existing probe and lane conditions permit it, regardless of `tightening` or `constrained` governor classes.

- Governor pressure remains recorded as `pressure_class` with its producer output unchanged.
- The existing exhausted, probe, rate-pressure, and stop-before-exhaustion rules retain their independent stopping effects.
- A registry audit or retriage can use its in-session fallback when its own listed conditions hold.

Gate delta: remove the existing lane-stopping defer effect of `tightening` and `constrained`; add no gate, check, fence, protocol layer, schema field, or dispatch condition; no blocking review duties are added.

## Assumptions

- `pressure_class` remains useful telemetry and `exhausted` remains an integrity defer; basis: the origin and the completed 2026-09-28 governor plan.
- The completed sibling plan's occupied-defer retention behavior remains intact; basis: `docs/history/plans/completed/2026-11-25-near-reset-deferred-execution-retention.md` and current `decisions.md` text.
- Existing D-17 continuation scenarios and the skill byte-budget gate are the validation homes; basis: current repository gates.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: `tightening` and `constrained` do not defer eligible lane work; exhausted and independent stop conditions retain their existing semantics.
- Scope: registry audit and retriage fallback use their enumerated probe/session criteria, including the pending-dispatch reader.
- Minimality: no new machinery or state, no governor producer change, and any added text is paid by deletion in the same file.
- Preservation: the completed sibling plan's occupied-defer retention behavior remains intact.

**Done when:**

- The three source files express the intended rules without changing independent stop conditions.
- The existing D-17 continuation scenario suite, scoped assertions, byte-budget check, and hygiene scan pass.
- The sibling retention behavior remains present and unchanged in meaning.

**Ship when:** none; this plan changes repository files only.

## Documentation Impact Assessment

Update the three maintenance skill source files in this plan. No README or runtime folder mapping change is needed because names and paths do not change. Check whether the source changes require an upkeep update to the maintenance skill's Layer 1/Layer 2 documentation; document the result in the implementation review.

## Review Scope

**Explicit must-fix:**

**Operative skill text:**
- `agents/skills/maintenance/quota-policy.md` (account governor policy)
- `agents/skills/maintenance/decisions.md` (continue-loop quota leg; preserve adjacent retention semantics)
- `agents/skills/maintenance/survey-arms.md` (registry audit/retriage in-session fallback and pending-dispatch reader)

**Out of scope; reject unless plan-related:**
- `scripts/quota_governor.py` output shape and implementation.
- Probe thresholds, stop-before-exhaustion behavior, rate-pressure policy, and unrelated registry dispatch rules.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q
python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

Also verify scoped source assertions for both doctrine statements and confirm the completed sibling retention wording remains intact against the pre-change source.

### Task 1: Demote non-exhausted governor verdicts and clarify registry fallback

Context surface: the plan's Terms, Why, Outcome, and Standing constraints.

Files:
- `agents/skills/maintenance/quota-policy.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/survey-arms.md`

Primary class anchors:
- Account governor policy paragraph in `agents/skills/maintenance/quota-policy.md`
- Continue-loop quota leg in `agents/skills/maintenance/decisions.md`
- Registry consult audit/retriage fallback and pending-dispatch reader in `agents/skills/maintenance/survey-arms.md`

- [ ] Amend the account governor policy so `tightening` and `constrained` record `pressure_class` as telemetry and never defer otherwise eligible work; retain the `exhausted` integrity defer and producer output shape. [class: IMPLEMENTATION_REQUIRED]
- [ ] Align the continue-loop quota leg with that rule while preserving the probe pause, rate pressure, primary-binding 95 percent stop, near-reset/live-directive behavior, and reset-anchored successor behavior. [class: IMPLEMENTATION_REQUIRED]
- [ ] Clarify that registry audit/retriage in-session fallback and its pending-dispatch reader are governed by their enumerated probe, max-percent, pause-decision, and session-capacity conditions, not by non-exhausted work-lane governor verdicts. [class: IMPLEMENTATION_REQUIRED]
- [ ] Preserve the completed sibling plan's occupied-defer retention behavior in `decisions.md`; verify against the current landed text before editing. [class: IMPLEMENTATION_REQUIRED]
- [ ] Keep all three changed files within their blocking byte budgets, paying for every file's text growth with deletion in that same file; add no machinery, state fields, or dispatch conditions. [class: IMPLEMENTATION_REQUIRED]
- [ ] Verify scoped source assertions for both the demoted-verdict rule and the registry fallback criteria; retain no em dashes in added operative text. [class: MANUAL_REVIEW]
- [ ] Run the D-17 continuation scenario suite, `scripts/skill_text_budget.py --check`, and the public hygiene scan. [class: REPOSITORY_TEST]
- [ ] Commit: `fix: keep constrained governor advisory`
