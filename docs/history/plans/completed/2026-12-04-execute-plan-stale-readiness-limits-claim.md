# Plan: Point the criteria-limits attribution at the limits home

Backlog origin: docs/history/backlog/2026-12-03-execute-plan-stale-readiness-limits-claim.md
Driving force: code-quality
Surface: agents/skills/execute-plan/invocation-and-orchestration.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-execute-plan-stale-readiness-limits-claim.md agents/skills/execute-plan/invocation-and-orchestration.md:168 e7abdec40 scripts/execute_plan_runtime.py:23 scripts/execute_plan_runtime.py:88 scripts/runtime_capabilities.py:180
Lean claim: no machinery; an in-place replacement of two sentences inside the surface line; both scripts stay byte-identical; net non-test harness lines across the landing <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-04-plan-review-execute-plan-stale-readiness-limits-claim-r*.md (the highest rN is authoritative)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes
Execution receipt: Task 1 landed bacc088d5 on main 2026-12-04 (surface bytes sha16 77ee932fdda1b2c4); execution review r1 0 blocking, 1 non-blocking quoting-record observation; origin row deleted this commit.

## Terms

- Stale attribution: prose naming Plan readiness as the measurer of `scripts/runtime_capabilities.py` criteria limits, with a refusal instruction keyed to a readiness report, after commit e7abdec40 removed that check from `scripts/plan_readiness.py`.
- Limits home: `scripts/runtime_capabilities.py`, which owns the item-byte, aggregate-byte, and item-count limits in `evidence_criterion_ids` (line 180). No live code path enforces them: `scripts/execute_plan_runtime.py` imports the module (line 23), but the reads of `required_criteria` sit inside `_named_evidence_limit_error` (line 88), which has no callers in the tree (verified at review round 1 against the branch-point bytes).
- Single site: the sweep found the stale attribution at exactly one location repo-wide.

## Why

Commit e7abdec40 removed the readiness parser from `scripts/plan_readiness.py`, but the closing sentences of the prerequisite paragraph at `invocation-and-orchestration.md:168` still tell the author that readiness measures criteria against the shared limits and to split when readiness reports a refusal. The refusal cannot fire: readiness no longer measures, and the runtime's limit checks have no live callers, so neither script enforces what the paragraph attributes to them. The origin row's Expected line names `scripts/execute_plan_runtime.py` as the enforcer, but that remedy rests on grep-hit evidence; round 1 verified the path dead, so naming the runtime would repeat the defect this row witnesses. The fix states the authoring duty against the limits home and keys the split guidance to the author's own measurement.

## Gist & Examples

TLDR: the stale criteria-limits sentences in the execute-plan prerequisite paragraph are replaced in place by a duty sentence naming the limits home plus a split instruction keyed to the author's own measurement, so the text asserts no enforcement that no live path performs, for code-quality.

Before: the paragraph instructs splitting criteria when "readiness reports an item-byte, aggregate-byte, or item-count refusal", a refusal the readiness script can no longer produce and the runtime cannot produce either.

After: two within-cap sentences replace the stale pair: a duty sentence naming `scripts/runtime_capabilities.py` as the limits home, and the split-or-consolidate instruction keyed to a criterion growing toward those limits; the replacement stays inside the existing line, so the file's line count and the landing's harness line count do not move.

## Outcome

- Two sentences inside line 168 are replaced in place; no other byte of the file changes.
- Both scripts stay byte-identical; zero machinery is added.
- The replacement attributes enforcement to no script and names the limits home.
- The sweep confirms zero remaining stale attributions repo-wide.

Gate delta: documentation-only in-line rewording; adds no gate, validator, fence, protocol layer, or state field, and removes none; net non-test harness lines zero; priced by the origin row's seen 3 recurrence and the witnessed reader misdirection (the author tunes criteria for a refusal that cannot fire).

Follow-up disposition rule: no follow-up leads are anticipated. A recurrence routes through the normal investigate flow as new evidence, never as a revival of this plan.

## Assumptions

- assume the replacement drops the readiness-refusal trigger and attributes enforcement to no script, basis: the refusal class no longer exists after e7abdec40, and round 1 verified `_named_evidence_limit_error` in `scripts/execute_plan_runtime.py` has no callers, so naming the runtime as enforcer would repeat the defect (decided in-session 2026-12-04 under the maintenance-selected arm's standing pre-authorization, receipt in this bullet; diverges from the origin row's Expected line, reason in the Why section).
- assume the dependency is satisfied, basis: the seam dependency named in the prompt entry (`2026-12-03-primary-resolution-landing-checkout.md`) landed and archived at 17a1a83b2 before this plan's branch point.
- assume the byte budget holds, basis: the replacement measures 199 bytes against the replaced span's 301 (delta -102, measured at the branch point) and the budget gate reads 0 blocking breaches at the branch point.

Decision points requiring a grill: replacement-shape: resolved in-session 2026-12-04 under the maintenance-selected arm's standing pre-authorization; v1 named the runtime as enforcer, round 1 proved that path dead and the v1 sentence over cap, and v2 lands the limits-home duty shape; receipt in Assumptions bullet 1

## Standing constraints

- `scripts/plan_readiness.py` and `scripts/execute_plan_runtime.py` stay byte-identical.
- The edited file gains no line and loses none: every edit is inside existing lines.
- The net non-test harness line delta across the landing is zero or less, measured by the pinned lean-check command.
- The byte delta on the edited file is zero or negative against the merge-base, per the origin row's prompt.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the sentences name only the limits home and assert no refusal a live path cannot produce.
- simplicity: two in-line sentence replacements; no machinery; the budget gate exits 0.
- maintainability: the paragraph reads as the same prerequisite, shortened.

**Done when:**
- Line 168 carries the two replacement sentences and `git diff` against the base shows no other change on the file.
- The repo-wide sweep finds zero stale attributions.
- The pinned validation commands exit as the preamble records, including the lean-check at zero and the byte-delta check.

**Ship when:**
- none (repository-local work).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/invocation-and-orchestration.md` (Task 1)

**Tests:**
- none; the plan adds no test or harness surface.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** the must-fix path is a documentation surface; the plan changes no production code.

**Out of scope; reject unless plan-related:**
- both scripts and every other execute-plan file; reason: the standing constraint fixes the change to the two sentences.
- the directory-shape paragraph around line 168 beyond the replaced sentences; reason: the plan's change is the attribution pair only.
- reintroducing an enforcement attribution (readiness or runtime); reason: round 1 verified no live path enforces the limits, so any such sentence would be false.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-04-execute-plan-stale-readiness-limits-claim.md
python3 scripts/plan_readiness.py docs/history/plans/2026-12-04-execute-plan-stale-readiness-limits-claim.md
python3 scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-12-04-execute-plan-stale-readiness-limits-claim.md
bash scripts/check-no-em-dash.sh file agents/skills/execute-plan/invocation-and-orchestration.md docs/history/plans/2026-12-04-execute-plan-stale-readiness-limits-claim.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
python3 scripts/check_sentence_length.py agents/skills/execute-plan/invocation-and-orchestration.md
test "$(git diff "$(git merge-base main HEAD)" --numstat -- scripts/plan_readiness.py scripts/execute_plan_runtime.py | wc -l | tr -d ' ')" -eq 0
test "$(git show "$(git merge-base main HEAD)":agents/skills/execute-plan/invocation-and-orchestration.md | wc -c | tr -d ' ')" -ge "$(wc -c < agents/skills/execute-plan/invocation-and-orchestration.md | tr -d ' ')"
```

### Validation preamble

Working directory for every command above: the repository root. Outcomes recorded at authoring time, branch point 58b1c18cd (merge-base with main; the pre-round commit touches the plan file only), worktree plan/execute-plan-stale-readiness-limits-claim:

- `python3 scripts/cause_check.py lean-check ...`: exit 0 at the branch point (net non-test harness lines 0); post-edit expectation: exit 0 (in-line replacement, no line delta). The base is the merge-base with main per the drift lesson the r4 fleet-cap review recorded.
- `bash scripts/check-no-em-dash.sh file <target> <plan>`: exit 0 at the branch point; post-edit expectation: exit 0.
- `bash scripts/scan-public-hygiene.sh`: run at the pre-review sweep; expectation exit 0.
- `python3 scripts/skill_text_budget.py --check`: exit 0 at the branch point; post-edit expectation: exit 0.
- `python3 scripts/check_sentence_length.py agents/skills/execute-plan/invocation-and-orchestration.md`: exit 1 at the branch point on pre-existing out-of-span sentences; branch-point baseline: 21 sentences over the 25-word cap, measured at 58b1c18cd. Disposition per the rule 29 read-only-reporter arm: this exit indicts the repository baseline, not this plan's edit. Post-edit expectation: the over-cap count equals 21 exactly; the replaced sentences measure 19 and 18 words (within cap, checker-verified) and the replacements measure 9 and 16 words (within cap, checker-verified), so no counted sentence crosses or leaves the cap. Reconciliation with any upstream pass demand: the mechanical editors' whole-file pass demand is met by the no-new-violations reading; the count, not exit 0, is the recorded gate result for this reporter.
- `test "$(git diff "$(git merge-base main HEAD)" --numstat -- scripts/plan_readiness.py scripts/execute_plan_runtime.py | wc -l | tr -d ' ')" -eq 0`: exit 0 at the branch point; post-edit expectation: exit 0 (both scripts byte-identical); the base is pinned to the merge-base so upstream drift cannot masquerade as this landing's delta.
- `test "$(git show "$(git merge-base main HEAD)":agents/skills/execute-plan/invocation-and-orchestration.md | wc -c | tr -d ' ')" -ge "$(wc -c < agents/skills/execute-plan/invocation-and-orchestration.md | tr -d ' ')"`: exit 0 post-edit (the file does not grow against the merge-base; the replacement measures 102 bytes shorter than the replaced span).
- `python3 scripts/plan_readiness.py --pre-round <plan>`: exit 0 with the `ready:` line and `OUTCOME: pass`, recorded at the pre-review sweep.
- `python3 scripts/plan_readiness.py <plan>` (positional): exit 1 at the authoring-time bytes until the home's latest review record carries the final verdict, then exit 0 with `OUTCOME: pass`; the reviews home is untracked and per-checkout, so the worktree provisions `.ai-playbook/reviews/` by copying the round records from the primary checkout.

### Task 1: Replace the stale criteria-limits sentences in the prerequisite paragraph

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/execute-plan/invocation-and-orchestration.md`

- [ ] Inside line 168, replace the two-sentence span from "Plan readiness measures criteria in UTF-8 bytes" through "while preserving complete acceptance coverage." with this text, keeping the line's surrounding bytes untouched [class: IMPLEMENTATION_REQUIRED]:

```text
Keep criteria well below the shared limits in `scripts/runtime_capabilities.py`. If a criterion grows toward those limits, split or consolidate criteria while preserving complete acceptance coverage.
```

- [ ] Sweep: `grep -rn 'Plan readiness measures criteria' agents/skills/ --include='*.md'` returns nothing [class: REPOSITORY_TEST]
- [ ] Run → expect GREEN: `python3 scripts/skill_text_budget.py --check` exits 0; the sentence-length over-25 count over the file is at most 21; the byte-size test exits 0; the scripts-numstat test exits 0; the pinned lean-check exits 0 [class: REPOSITORY_TEST]
- [ ] Commit: `docs(execute-plan): criteria sentences name the limits home` [class: IMPLEMENTATION_REQUIRED]
- [ ] Land the task branch with `bash scripts/land_squash.sh land plan/execute-plan-stale-readiness-limits-claim --test-cmd "scripts/py_guard.sh python3 scripts/skill_text_budget.py --check" --base main` [class: IMPLEMENTATION_REQUIRED]

### Rollout

The landing runs the lean-check measure and the budget gate as the test command; the sentence-length disposition above governs the read-only reporter.
