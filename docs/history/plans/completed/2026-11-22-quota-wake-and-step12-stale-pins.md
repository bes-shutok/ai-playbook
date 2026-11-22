# Plan: Refresh stale maintenance pin assertions
Backlog origins (scope of record):
- `docs/history/backlog/2026-11-22-quota-wake-pin-red-unrecorded.md`
- `docs/history/backlog/2026-11-20-pins-red-step12-digest-probe.md`

Driving force: code-quality
Plan review record: .ai-playbook/reviews/2026-11-22-plan-review-quota-wake-and-step12-stale-pins-pdb01f681-r5.md
Execution budget: 1.5h total, largest task 1.0h
Executed: no
Authoring claim: 2026-11-22-quota-wake-pin-red-unrecorded.md (session 01a1fd3c-761e-70a0-a856-28a001a013cc)

## Terms

- **Maintenance pin:** an existing `scripts/check_maintenance_pins.sh` assertion that keeps a named source contract from drifting.
- **Reset wake:** the existing Codex continuation wake for a verified quota reset.
- **Pre-prompt scope/effect record:** the parent's pre-dispatch record of the complete task-section `task_scope_digest` and `effect_baseline` for each declared `Files:` path.
- **Served prompt entry:** a `PLAN-PROMPTS.md` entry whose every origin is served by repository history and its covering archived plan.
- **Prompt receipt ledger:** `PLAN-PROMPTS-receipts.md`, the sibling file that records prompt-log removal receipts.
- **Receipt-ledger migration:** the change that moved the prune-audit rule from `PLAN-PROMPTS.md` to its sibling receipt ledger.
- **Log-local prune-audit pin:** the maintenance-pin assertion that expected the prune-audit invocation to appear inside `PLAN-PROMPTS.md`.
- **One-sided fixture injection:** a fixture that changes only maintenance text and checks that investigate pins do not fire.
- **Investigation Stage 0:** the investigate skill's backlog-wide cluster survey.
- **Cascading stale pin:** an outdated assertion reached by the full pin suite only after an earlier failure is repaired.

## Why

The two planned stale pins expose eight more failures in the same suite: two served prompt entries remain in `PLAN-PROMPTS.md`, an obsolete log-local audit pin survived the receipt-ledger migration, and investigate pins still expect prose removed by the maintenance-loop hardening landing. Repairing those failures lets the suite reach five more stale assertions: the D1 selection-ordering pin, the ad-hoc-superseded receipt-witness pin, and three review-plan wording pins. The full-suite gate cannot pass until these cascading stale pins are aligned with their current sources too.

## Gist & Examples

TLDR: update the stale pin expectations reached by the complete suite, then prune two already-served prompt entries with their receipt records so the existing pin suite passes.

Before: after the two planned pins are refreshed, `bash scripts/check_maintenance_pins.sh` still reports eight failures: two served prompt entries, one stale prune-rule wording pin, two stale investigate wording pins, and four fixture/self-test failures caused by those outdated investigate needles. After those are corrected, the full suite reaches five more stale assertions in D1 selection ordering, the prompt-receipt witness, and review-plan wording.

After: the Codex and Step 1.2 pins match current source text; the obsolete log-local audit pin is removed while the current audit pins remain; investigate, D1 selection-ordering, prompt-receipt witness, and review-plan pins match current wording; the two served prompt entries are removed with ledger receipts; and the pre-commit checks and parent-owned post-commit audit pass.

## Outcome

No implementation remains on this branch. Current main removed `scripts/check_maintenance_pins.sh` and the shared prompt-log files this plan targeted. After rebasing, all edits to those deleted files were dropped; the original pin and receipt changes are no longer applicable.

The two origin items are closed by supersession. The quota-wake origin targeted the removed Codex wake pin, and the Step 1.2 origin targeted the removed task-scope pin. No implementation was produced by the rebased branch, so `Executed: no` remains accurate.

Gate delta: this branch introduces no gates, validators, state, or runtime behavior.

## Assumptions

- assume the current investigate wording is the intended contract; basis: the source changed in commit `84b29bb66`, and the completed plan's work is already landed.
- assume the two prompt entries are safe to remove; basis: the guarded prompt-origin checker reports every origin served and each completed plan records the exact origins.
- assume the cascading stale assertions should match their current source owners; basis: once the earlier failures are repaired, the required full-suite command reports those stale needles before it can pass.
- assume no runtime behavior change is needed; the failures are stale pin text and two served log entries.
Decision points requiring a grill: none remain.

## Standing constraints

- Preserve pin identities, source regions, and assertion behavior except for the specifically named obsolete log-local prune-audit pin, which this task retires after verifying the receipt-ledger migration; update only affected assertions and nearby descriptions.
- Also correct exactly the five cascading stale assertions named in Why: D1 selection ordering, the ad-hoc-superseded receipt witness, and the three review-plan wording pins. Preserve every other pin and all unrelated assertion behavior.
- Remove only the two named served prompt entries and append their corresponding receipt lines; preserve the standing rules, all other entries, and every unrelated receipt.
- Do not change source skills, runtime behavior, unrelated pins, or the `simple-concurrency-model` plan and worktree.
- Add no baseline exception, gate, or other machinery.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: each changed pin still witnesses its intended current contract in the existing source region, and the prompt-origin checker confirms no stale entries remain.
- Maintainability: the diff changes only the affected pin assertions and descriptions plus the two served entries and their receipts.

**Done when:** all listed pre-commit validation commands and the parent-owned post-commit audit pass, and only the three declared task files change.

**Ship when:** the execution branch passes its existing landing gates and lands on the current default branch.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope:

**Production code:**
- None; this plan changes no runtime behavior.

**Tests and records:**
- `scripts/check_maintenance_pins.sh` (Task 1)
- `docs/history/backlog/PLAN-PROMPTS.md` and `docs/history/backlog/PLAN-PROMPTS-receipts.md` (Task 1)

**Plan-related extension:** treat a finding as in scope when it concerns one of the eight originally recorded pin-suite failures, the five cascading stale assertions named in Why, the two authorized prompt-entry prunes, their receipts, or shows a changed assertion can pass without witnessing its intended source contract.

**Out of scope; reject unless plan-related:**
- Source skill text, including `agents/skills/investigate/SKILL.md`; update the pins to the already-landed wording.
- Runtime scheduler or execute-plan behavior.
- Other prompt entries, other prompt-log rules and receipts, pins beyond the five cascading stale assertions named in Why, or the pin suite's general runner.
- The `simple-concurrency-model` plan and its worktree.

## Validation Commands

```bash
bash scripts/check_maintenance_pins.sh || { echo 'maintenance pin suite failed' >&2; exit 1; }
scripts/py_guard.sh -- python3 scripts/check_prompt_log_origins.py docs/history/backlog/PLAN-PROMPTS.md || { echo 'prompt-origin check failed' >&2; exit 1; }
test "$(grep -Fxc 'PLAN-PROMPTS-PRUNE: maintenance-continuous-through-queue-or-quota -> docs/history/plans/completed/2026-11-21-maintenance-continuous-through-queue-or-quota.md (served entry removed at landing)' docs/history/backlog/PLAN-PROMPTS-receipts.md)" -eq 1 || { echo 'missing or duplicate continuous-through-quota receipt' >&2; exit 1; }
test "$(grep -Fxc 'PLAN-PROMPTS-PRUNE: maintenance-codex-false-stop -> docs/history/plans/completed/2026-11-21-maintenance-codex-false-stop.md (served entry removed at landing)' docs/history/backlog/PLAN-PROMPTS-receipts.md)" -eq 1 || { echo 'missing or duplicate codex-false-stop receipt' >&2; exit 1; }
test "$(grep -Ec '^PLAN-PROMPTS-PRUNE:[[:space:]]+maintenance-continuous-through-queue-or-quota[[:space:]]+->' docs/history/backlog/PLAN-PROMPTS-receipts.md)" -eq 1 || { echo 'continuous-through-quota receipt count is not one' >&2; exit 1; }
test "$(grep -Ec '^PLAN-PROMPTS-PRUNE:[[:space:]]+maintenance-codex-false-stop[[:space:]]+->' docs/history/backlog/PLAN-PROMPTS-receipts.md)" -eq 1 || { echo 'codex-false-stop receipt count is not one' >&2; exit 1; }
```

Run all six commands before the task boundary commit. For each slug, the exact-line check requires its completed-plan witness and landing marker; the paired prefix-count check rejects every additional receipt row.

### Task 1: Repair the exposed maintenance pin failures

Context surface: Terms, this task, and Standing constraints above.

Files:
- `scripts/check_maintenance_pins.sh`
- `docs/history/backlog/PLAN-PROMPTS.md`
- `docs/history/backlog/PLAN-PROMPTS-receipts.md`

Primary class anchors:
- `pin` in `scripts/check_maintenance_pins.sh`

- [ ] Re-run the pin suite and confirm the recorded eight residual failures remain after the Codex and Step 1.2 task pins pass; capture the full output. [class: REPOSITORY_TEST]
- [ ] Keep the Codex pin scoped to its current replacement-wake sentence: first unique minute when future or bounded `now + 60` floor when due. [class: IMPLEMENTATION_REQUIRED]
- [ ] Make the Step 1.2 pin assert ordered actions, not just names: record normalized full-section `task_scope_digest` before prompt composition, then invoke `capture-effect-evidence` for every declared `Files:` path and store the complete `effect_baseline` before dispatch. [class: IMPLEMENTATION_REQUIRED]
- [ ] Remove the obsolete log-local prune-audit invocation pin after verifying the receipt-ledger migration moved that rule; preserve the plan-lifecycle, authoring, and survey audit pins. [class: IMPLEMENTATION_REQUIRED]
- [ ] Re-key the investigate opener and privacy pins to current Stage 0 wording; the clean fixture and one-sided injection checks still pass. [class: IMPLEMENTATION_REQUIRED]
- [ ] Verify each origin of the two served entries against its completed plan, remove only those entries, and append exactly the two receipt lines checked in Validation Commands to the receipt ledger. [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the prompt-origin checker listed in Validation Commands; expect exit 0 with no stale entries. [class: REPOSITORY_TEST]
- [ ] Run `bash scripts/check_maintenance_pins.sh`; expect the complete suite to pass. [class: REPOSITORY_TEST]
- [ ] Given the final diff, expect only the three declared task files to change. [class: REPOSITORY_TEST]
- [ ] Commit: `maintenance: repair stale pin suite evidence` [class: IMPLEMENTATION_REQUIRED]

Parent-owned post-commit validation: after the Task 1 boundary commit, run `scripts/py_guard.sh -- python3 scripts/check_prompt_log_origins.py --prune-audit --base "$(git merge-base main HEAD)" --head "$(git rev-parse HEAD)" docs/history/backlog/PLAN-PROMPTS.md`. Require exit 0 and confirm the audit covers both named removals; the boundary does not pass until this check succeeds.

## Documentation Impact Assessment

The two prompt-log entries and their durable prune receipts are updated as part of Task 1. The Codex, Step 1.2, and investigate source contracts remain unchanged.

## Supersession disposition

Superseded on 2026-11-22 by `docs/history/plans/2026-11-22-simple-concurrency-model.md`. Current main uses the coordination model described there: work claims live in task branches, backlog records are per-item files, and prompt entries live under `docs/history/prompts/{plan,exec}/`. Its landing removed `scripts/check_maintenance_pins.sh` and the old shared prompt logs. The rebased branch therefore retains no implementation changes.

The superseded origin items are deleted in this archive commit: `docs/history/backlog/2026-11-22-quota-wake-pin-red-unrecorded.md` and `docs/history/backlog/2026-11-20-pins-red-step12-digest-probe.md`. Their sole target pins no longer exist in the active source tree.
