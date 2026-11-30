# Plan: Align AGENTS Test Guidance with Project Suite Policy

Backlog origin: docs/history/backlog/2026-11-30-agent-test-policy-conflict.md
Driving force: simplicity + code-quality
Surface: AGENTS.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: AGENTS.md:65
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-11-30-plan-review-agent-test-policy-conflict-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (3b6d31a6e pre-squash branch tip)

## Terms

- **Suite policy (`test_suite_policy`)**: the repository key in `.ai-playbook/facts.md` that declares whether execution validation runs focused checks (`focused-never-full`) or adds a complete-suite run at the final boundary (`full-before-final`).
- **Full required inventory**: the whole-repository test run invoked by `mise run test:required`.
- **Focused runner**: a per-suite command targeting one `scripts/test_<name>.py` file under `scripts/py_guard.sh`.
- **Rule 45**: the validation-authoring rule in `agents/skills/plans/validation-authoring-rules.md` that keeps whole-suite obligations out of plan validation lists and routes real policy conflicts to the operator.

## Why

`AGENTS.md:65` tells every session to run the full required inventory (`mise run test:required`) and limits focused runs to partial diagnosis, while `.ai-playbook/facts.md:18` and `projects/.ai-playbook/coding_guidelines.md:706` declare `test_suite_policy = "focused-never-full"` for this repository. Removing the unconditional full-suite requirement from `AGENTS.md:65` restores one source of truth for suite scope without changing the repository's configured policy or adding any validator.

## Gist & Examples

TLDR: replace the unconditional full-suite sentence in `AGENTS.md:65` with policy-qualified test guidance, eliminating the suite-scope contradiction for simplicity and code-quality.

**Before (`AGENTS.md:65`):**
- Always-loaded guidance says: "Run the full required inventory with `mise run test:required`; it caps each source suite at 60 seconds and the full run at 300 seconds. Focused runner arguments are for partial diagnosis only."
- Project facts (`.ai-playbook/facts.md:18`) say `test_suite_policy = "focused-never-full"`, and `projects/.ai-playbook/coding_guidelines.md:706` says a `focused-never-full` repository never runs the full inventory.
- Plan authoring and execution hit a direct contradiction between two authoritative documents.

**After (`AGENTS.md:65`):**
- `AGENTS.md:65` defers suite scope to `test_suite_policy` in `.ai-playbook/facts.md`: `focused-never-full` runs focused suites and named gates and never runs the full inventory, while `full-before-final` runs the full inventory at the final boundary (where `mise run test:required` caps each source suite at 60s and the full run at 300s).
- The focused `scripts/` runner examples (pytest via `scripts/py_guard.sh` and unittest discovery for class-style suites) remain intact.
- `.ai-playbook/facts.md`, `projects/.ai-playbook/coding_guidelines.md`, and Rule 45 remain unchanged.

## Outcome

`AGENTS.md` and `.ai-playbook/facts.md` agree on suite-scope authority for both `focused-never-full` and `full-before-final` repositories.

- Sessions in this repository follow `focused-never-full` without encountering a conflicting full-inventory command in `AGENTS.md`.
- Repositories declaring `full-before-final` retain the policy-qualified final-boundary reference and `mise run test:required` timeout note.
- No new validator, gate, or configuration change is introduced, and net non-test harness line change is zero.

Gate delta: none (replaces one existing bullet line in `AGENTS.md` with one policy-qualified bullet line; adds no gate, validator, check, receipt, or duty machinery).

## Assumptions

- Existing policy consumers (`agents/skills/execute-plan/run-setup.md`, `agents/skills/execute-plan/implementation-loop.md`, `agents/skills/execute-plan/runtime-contract.md`, `agents/skills/execute-plan-stack/SKILL.md`, and `agents/skills/plans/validation-authoring-rules.md` Rule 45) already implement both `focused-never-full` and `full-before-final` semantics, verified by repo-wide grep at authoring time.
- `.ai-playbook/facts.md` remains `test_suite_policy = "focused-never-full"` and is not modified by this plan.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Policy consistency: `AGENTS.md:65` no longer prescribes an unconditional `mise run test:required` run or restricts focused runners to partial diagnosis only; it defers suite scope to `test_suite_policy` in `.ai-playbook/facts.md`.
- Preservation of both policy values: the replacement sentence explicitly covers `focused-never-full` (never runs the full inventory) and `full-before-final` (runs the full inventory at the final boundary) while keeping the focused `scripts/` runner instructions intact.
- Lean compliance: only `AGENTS.md` changes in the harness surface, net non-test harness line delta is `<= 0`, and `.ai-playbook/facts.md` is untouched.

**Done when:**
- `AGENTS.md:65` is updated as specified and passes the em-dash, hygiene, byte-budget, and lean checks.
- Regression verification confirms `AGENTS.md` contains no unconditional full-inventory mandate and `.ai-playbook/facts.md` still declares `test_suite_policy = "focused-never-full"`.

**Ship when:**
- The plan is executed and landed on `main` via `scripts/land_squash.sh`.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `AGENTS.md` (Task 1)

**Tests:**
- none (prose-only instruction fix verified by targeted grep, hygiene, byte-budget, and lean checks)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `.ai-playbook/facts.md`; the repository's `test_suite_policy = "focused-never-full"` configuration is authoritative and must not be changed to satisfy a generic instruction.
- `agents/skills/execute-plan/` and `agents/skills/plans/validation-authoring-rules.md`; verified at authoring time to already cover both policy values and Rule 45's operator route.

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py
python3 scripts/cause_check.py lean-check --repo . --base main --plan docs/history/plans/2026-11-30-agent-test-policy-conflict.md
```

## Tasks

### Task 1: Replace unconditional full-suite instruction in AGENTS.md with policy-qualified guidance

**Owner:** plan executor (single-surface edit to `AGENTS.md`).

**Files:**
- `AGENTS.md`

**Steps:**
- [x] Read `AGENTS.md:57-66` and verify `.ai-playbook/facts.md:18` still declares `test_suite_policy = "focused-never-full"`.
- [x] Replace `AGENTS.md:65` on the same single line so it defers suite scope to `test_suite_policy` in `.ai-playbook/facts.md` (`focused-never-full` runs focused suites and named gates and never runs the full inventory; `full-before-final` runs the full inventory at the final boundary, where `mise run test:required` caps each source suite at 60 seconds and the full run at 300 seconds), while keeping the existing focused `scripts/` runner examples (pytest via `scripts/py_guard.sh`, unittest discovery for class-style suites, and the collected-count runner-mismatch note).
- [x] Verify that `AGENTS.md` no longer contains `Focused runner arguments are for partial diagnosis only` or an unconditional `Run the full required inventory with` instruction, and that `.ai-playbook/facts.md` is unmodified (`git diff -- .ai-playbook/facts.md` is empty).
- [x] Verify that `agents/skills/execute-plan/run-setup.md`, `agents/skills/execute-plan/implementation-loop.md`, and `agents/skills/plans/validation-authoring-rules.md` (Rule 45) remain aligned with both policy values and require no cross-surface edit.
- [x] Run the Validation Commands above and confirm all pass with exit 0.

**Acceptance criteria:**
- `AGENTS.md:65` defers suite scope to `test_suite_policy` in `.ai-playbook/facts.md` for both `focused-never-full` and `full-before-final`.
- Focused `scripts/` runner guidance is preserved without restricting focused runs to partial diagnosis.
- `.ai-playbook/facts.md` is unchanged (`test_suite_policy = "focused-never-full"`).
- Net non-test harness line delta on `AGENTS.md` is `<= 0` and all validation commands exit 0.
