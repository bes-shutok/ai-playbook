# Plan: Resolve the sanctioned answered/ relocation at the cert leg instead of holding the plan

Backlog origin: docs/history/backlog/2026-12-07-cert-holds-plans-on-answered-question-moved-path.md
Driving force: automation
Surface: scripts/cause_check.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-07-cert-holds-plans-on-answered-question-moved-path.md
Lean claim: no machinery added; the change adds one relocation-fallback arm inside the existing decision_problem check; every existing check stays: containment keeps its single run on the recorded path with the fallback path containment-safe by construction, and the for: list and answered checks run unchanged on the resolved file; no new gate, validator, or refusal class; harness non-test lines <= 0 (the arm's two added lines are paid by deleting the `_show` wrapper and inlining its single `_git` show expression at the two `lean_check` call sites)
Plan review record: the review series .ai-playbook/reviews/2026-12-07-plan-review-cert-holds-plans-on-answered-question-moved-path-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (551a28463)

## Terms

- Cert leg: the Resolution-operator check of plan certification; `scripts/plan_readiness.py` delegates it to `decision_problem` in `scripts/cause_check.py` through the existing module import.
- Sanctioned disposal move: the answer-disposal flow relocates an answered question file from `docs/history/questions/` into `docs/history/questions/answered/` at the same basename.
- Exact-path hold: the current `is_file()` refusal when the header's recorded question path misses, with no relocation fallback.

## Why

On 2026-12-07 the cert oracle held the ceiling-walk plan from 14:19Z to 16:46Z at 3 percent quota used, because its header named a question file that the sanctioned disposal move had relocated into `answered/`. The mechanism is exact: `decision_problem` refuses on the missing exact path (`is_file()` hold, function body read 2026-12-07) while the question lifecycle relocates answered files one level deeper at the same basename. The containment predates the disposal move and never gained a fallback. Seen over the two script surfaces counts 38 matches excluding the origin row (`cause_check.py seen`, run 2026-12-07). The repair is the loop's own lean candidate (a) from the origin row: resolve `answered/<basename>` when the exact path misses, containment holding by construction, and run the for: list and answered checks on the resolved file.

## Gist & Examples

TLDR: a plan whose header names an answered question certifies against the relocated file instead of holding, with the exact path keeping precedence (driving force: automation).

Before: the exact-path miss returns "question file does not exist"; every plan naming a question that later gets answered re-holds at the cert gate until a human re-points the header.

After: on the exact miss, `decision_problem` resolves `answered/<basename>` inside the questions tree and runs the for: list and answered checks on the resolved file, the fallback path being containment-safe by construction (containment keeps its single run on the recorded path); a path outside `docs/history/questions/` still refuses; an open twin at the exact path still wins.

Edge cases: the fallback path is containment-safe by construction, derived from the questions directory constant plus `answered/` plus the recorded basename (never from the recorded path's parent), so no second containment call runs; a missing answered copy keeps the existing refusal message, witnessed by the double-miss test case; an open twin at the exact path decides over an answered copy, witnessed by the precedence test case; `scripts/plan_readiness.py` is byte-unchanged and inherits the fix through its import.

## Outcome

Plans naming answered questions certify without manual header re-points; the gate's containment semantics are unchanged.

- `decision_problem` in `scripts/cause_check.py` gains the relocation-fallback arm with exact-path precedence, the fallback path built containment-safe from the questions directory constant and the recorded basename.
- `lean_check` in `scripts/cause_check.py` loses the `_show` wrapper: its two call sites inline the `_git` show expression, paying for the arm's added lines so net non-test harness lines land at 0.
- `scripts/test_cause_check.py` gains six focused `decision_problem` cases: exact hit unchanged, moved path resolved, outside tree refuses, double miss keeps the refusal message, open exact twin beats an answered copy, and a resolved answered copy that fails the content checks (a for: mismatch or a placeholder answer) still refuses.
- `scripts/test_plan_readiness.py` stays green byte-unchanged (the consumer inherits the fix through the import).

Gate delta: none; no gate, validator, or refusal class is added, and no existing check weakens.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The relocation shape is `answered/<basename>` under `docs/history/questions/`, with no renames (basis: the answered directory listing and its git probe, 2026-12-07; the disposal flow's documented shape; re-derive at execution).
- `scripts/plan_readiness.py` consumes the cert leg only through the `cause_check` import, with no local re-implementation (basis: the import read at line 43, 2026-12-07).
- No test currently covers `decision_problem` directly (basis: the test-tree grep for the symbol, 2026-12-07), so the six cases are new coverage, not edits.
- `_show` has exactly two call sites, both inside `lean_check`, and no consumer anywhere else in scripts, tests, agent docs, or lessons (basis: the repo-wide grep over scripts/, agents/, docs/, 2026-12-07), so the wrapper deletion is behavior-preserving.
- The `questions_answered_dir` facts-key override is out of the change's reach: it is operator-directed (docs/history/plans/completed/2026-11-28-question-file-disposal-regrowth-stop.md, "facts fallback directed by the operator") and stays byte-unchanged; the fallback binds the `ANSWERED_DIR` constant exactly as `decision_problem`'s existing containment check already does.

Decision points requiring a grill: none remain (the origin row prices the alternatives; the repair is the row's own lean candidate).

## Evaluation Criteria

- The six new test cases pass, the two focused suites stay green, and the lean-check command reports no failing measures under the validation commands.
- A plan header naming an answered, relocated question now certifies without an operator re-point; a path outside the questions tree still refuses; an exact miss with no answered copy keeps the existing refusal; an open exact twin decides over an answered copy.

## Review Scope

- The plan file and the `scripts/cause_check.py` change: the `decision_problem` relocation-fallback arm and the compensating `_show` inlining inside `lean_check`, plus the six test cases prescribed in `scripts/test_cause_check.py`.
- Out of scope: `scripts/plan_readiness.py` (byte-unchanged), the question disposal flow itself, the `answered`/`dispose`/`lint-question` subcommands, the `questions_answered_dir` facts-key override (operator-directed 2026-11-28, docs/history/plans/completed/2026-11-28-question-file-disposal-regrowth-stop.md), and every `cause_check.py` check other than `decision_problem` and the two `_show` call sites in `lean_check`.

## Validation Commands

```bash
# Run from the repository root.
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_cause_check.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_plan_readiness.py -q
bash scripts/check-no-em-dash.sh file scripts/cause_check.py scripts/test_cause_check.py
# Lean-check gate (the landing gate this plan must satisfy; run from the worktree against the branch tip):
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-12-07-cert-holds-plans-on-answered-question-moved-path.md
# Behavior pins (each run as its own command; run after landing):
git grep -c "ANSWERED_DIR" -- scripts/cause_check.py
git grep -c "def decision_problem" -- scripts/cause_check.py
```

### Task 1: add the relocation fallback to decision_problem with focused coverage

- [x] In `scripts/cause_check.py`, extend `decision_problem`: when the recorded question path passes the containment check but misses `is_file()`, rebind the path to `answered/<basename>` built from the existing `ANSWERED_DIR` constant and the recorded basename only (containment-safe by construction, no second containment call); keep the exact path's precedence when it exists; keep the existing refusal message when no answered copy exists; run the existing for: list and answered checks on whichever path resolved.
- [x] In `scripts/cause_check.py`, delete the `_show` wrapper and inline its single `_git` show expression at the two `lean_check` call sites, so the change's net non-test harness lines land at 0 (the landing lean check's gate, harness non-test lines <= 0).
- [x] In `scripts/test_cause_check.py`, add six focused `decision_problem` cases: the exact hit certifies unchanged; the relocated answered copy certifies through the fallback; a path outside the questions tree still refuses; an exact miss with no answered copy keeps the existing refusal message; an open exact twin alongside an answered copy decides the verdict (the exact twin's refusal, never certification through the answered copy); an answered copy that fails the content checks (its for: list missing the plan, or its answer a placeholder) still refuses through the fallback.
- [x] Run the two focused suites, the em-dash scan, and the lean-check command; land the change as one commit naming the origin row.

## Disposition of question file

None; this plan needs no question file (Resolution: lean; the repair is the origin row's own priced lean candidate, recorded operator will through the row's candidate directions).
