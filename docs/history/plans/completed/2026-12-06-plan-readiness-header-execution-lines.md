# Plan: Re-derive plan header execution lines at their acting boundaries

Backlog origin: docs/history/backlog/2026-12-05-plan-readiness-oracle-misses-header-execution-dependency.md
Design input: docs/history/prompts/plan/2026-12-06-plan-readiness-header-execution-lines.md
Driving force: reliability
Surface: agents/skills/maintenance/decisions.md, agents/skills/execute-plan/archive-and-cleanup.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-05-plan-readiness-oracle-misses-header-execution-dependency.md, docs/maintenance/development_lessons.md:663, docs/maintenance/development_lessons.md:665
Lean claim: no new machinery. The fix teaches two existing readers to re-derive the header lines they already parse: the D1 dependency-blocked skip read (decisions.md) reads the header `Execution dependency:` token against the fresh plans survey, and the execute-plan archive duty (archive-and-cleanup.md) states that a header line naming a backlog row keeps that row on disk until the archive commit. Payment is same-file reference-tightening dedup, measured against the exec-time pre-edit byte census recorded before the first edit, with the Standing-constraints lean-claim-stop arm covering a stranded duty or a ceiling breach; `scripts/plan_readiness.py` is untouched and its refusal vocabulary unchanged (the certification-time evaluation alternative is rejected on the admission witness bar).
Execution budget: 1h30m total, largest task 45m
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-plan-readiness-header-execution-lines-r*.md
Executed: yes

## Terms

- **Header execution line**: a plan header line naming execution-time tree state: `Execution dependency:` (a producer plan to land first) or `Cause evidence:`/`Backlog origin:` (a backlog row the plan evidence cites).
- **Token grammar**: the line value is read as tokens, not prose: the first whitespace-delimited token of an `Execution dependency:` value is the producer plan path (lesson #625); trailing text such as `(land first)` is decoration.
- **Producer plan**: the plan named by an `Execution dependency:` line; blocked while it sits open at the plans root, eligible again once it leaves the root (the shared self-heal).
- **Landing rider**: a pre-landing deletion of a row a plan header line names; the defect the archive duty forbids.
- **Archive commit**: the commit that moves the plan to the completed archive; the only commit that may delete its named rows.

## Why

Two readers act on header execution lines and neither re-derives the tree state those lines name at its own boundary. The certification oracle already resolves `Cause evidence:` at certification time. The `Execution dependency:` token has no reader at any execution boundary (corpus-wide zero hits), the D1 skip reads memory-index marks only, and the archive flow lets a rider delete a named row before the plan lands. Two witnessed instances (2026-12-05, 2026-12-06) cost one near-miss dispatch and one refused landing. The readers already parse the header block; the fix is to evaluate the tokens they already hold.

## Gist & Examples

TLDR: The D1 skip read evaluates a plan own `Execution dependency:` line against the fresh plans survey, and the archive duty pins header-named rows to the archive commit.

**Before:** a plan declaring `Execution dependency: <producer> (land first)` reaches selection as eligible while the producer is open, because no memory mark exists; a pre-landing rider deletes a `Cause evidence:` row and the landing test-cmd refuses on the dangling name.

**After:** the D1 read treats a header-named producer still open at the plans root as dependency-blocked, with the existing self-heal (producer leaves the root, plan is eligible again); the archive duty states the row-until-archive-commit rule, so a rider deletion is a visible violation instead of a dangling refusal.

**Edge cases:** a plan with no `Execution dependency:` line is unaffected; an unresolvable or deferred-namespaced producer token reads as still-open (blocked, fail-closed); a satisfied dependency self-heals without human action; the oracle stays byte-identical.

## Outcome

A dispatch decision can no longer admit a plan whose own header names an open producer, and an archive flow can no longer strand a landing on a pre-landing row deletion.

**Outcome trace:**
- The selection-time refusal is produced by the D1 bullet dependency-blocked skip in `agents/skills/maintenance/decisions.md` (no new skip class; the existing class gains a second input).
- The archive-time rule is produced by the Phase 4 archive steps in `agents/skills/execute-plan/archive-and-cleanup.md`, beside the existing same-commit disposition sentence.
- The strict result stays `scripts/plan_readiness.py` unchanged; no refusal vocabulary changes.

Follow-up disposition: none. Both surfaces are operative text; the certification gate is deliberately untouched.

Gate delta: none. No gate, validator, receipt, or duty sentence beyond the two reader clauses; the D1 clause reuses the existing dependency-blocked skip class and its sanctioned reasons, and the archive clause restates the origin-flip invariant already owned by the archive flow.

## Assumptions

- The `Execution dependency:` line follows the #625 token grammar: first token is the producer plan path; a missing line means no dependency; several lines each name one producer and all are evaluated.
- The fresh plans survey is the same top-level read the survey arm runs; a producer under `completed/` or absent from the root reads as landed (self-heal); a producer under `deferred/` keeps the plan blocked (mirrors the memory-mark self-heal deferred carve-out).
- The archive rule binds the executing run and any rider it composes; a foreign actor deletion stays governed by the existing decayed-state directions.
- The row-until-archive-commit rule covers `Backlog origin:` and `Cause evidence:` header lines; body-text mentions never block deletion.

## Standing constraints

- `scripts/plan_readiness.py` stays byte-identical; no refusal vocabulary changes.
- The D1 clause adds no new skip class, exemption reason, or turn_error: a line-derived skip records the existing `dependency-blocked` reason beside its line-derived source.
- Payment: each edited file pays its clause through duty-preserving reference-tightening dedup in the same file (Task 1: the held-filter parenthetical collapse; Task 2: the terminal-receipt mirror-tail trim), with the byte delta measured against the pre-edit census recorded into the run log before the first edit; the blocking growth bar is the budget gate ceiling, never a per-change net-shrink demand no gate verifies.
- Lean-claim stop (exec-time payment arm): when no safe duty-preserving dedup remains and a payment collapse would strand a duty the collapsed sentence performed, or the measured residual would breach the file's budget ceiling, stop the task and file the operator question on the shortfall; the run claims no landing under an unclosed payment or a ceiling breach.
- No new memory-index mark, no new state field, no new gate.

## Evaluation Criteria

- **Correctness**: a plan naming an open producer is skipped as dependency-blocked at selection and becomes eligible when the producer leaves the root, without human action; a rider deleting a header-named row before the archive commit violates a stated rule instead of surfacing as a landing refusal.
- **Oracle invariance**: `scripts/plan_readiness.py` output identical before and after on the same inputs.
- **Byte payment**: each edited file carries its named same-file dedup; the measured byte delta is recorded at closeout against the pre-edit census; the budget gate ceiling stays unbreached.

**Done when:** both clauses landed with their payment edits; the budget, hygiene, and em-dash gates pass; the oracle is byte-identical (`git diff --stat` names no script change).

**Ship when:** none. Repository-internal selection and archive behavior only.

## Review Scope

**Explicit must-fix:** findings on the two edited surfaces are always in scope.

**Production code:** none changed.

**Documentation:**
- `agents/skills/maintenance/decisions.md` (Task 1)
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 2)

**Review-only contracts and tooling:**
- `scripts/plan_readiness.py` (must stay byte-identical)
- `docs/history/prompts/plan/2026-12-06-plan-readiness-header-execution-lines.md` (design input, read-only)

**Tests:** none added.

**Plan-related extension:** a finding is in scope when it is causally related to the two clauses (a consumer of the D1 skip or the archive duty whose behavior the clause changes); weak or speculative links drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- Any change to `scripts/plan_readiness.py`, the memory-index mark format, or the survey arm.
- New skip classes, exemption vocabulary, or operator questions.

## Validation Commands

Run from the authoring worktree before the first review round and at closeout.

```bash
REPO="$(git rev-parse --show-toplevel)" || exit 1
wc -c "$REPO/agents/skills/maintenance/decisions.md" "$REPO/agents/skills/execute-plan/archive-and-cleanup.md" || exit 1
rg -q -F 'the skip also reads the plan header' "$REPO/agents/skills/maintenance/decisions.md" || { echo "missing D1 header-line clause" >&2; exit 1; }
rg -q -F 'keeps that row on disk until this commit' "$REPO/agents/skills/execute-plan/archive-and-cleanup.md" || { echo "missing archive row-retention rule" >&2; exit 1; }
git diff --stat HEAD -- scripts/plan_readiness.py | grep -q . && { echo "oracle must stay byte-identical" >&2; exit 1; }
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file "$REPO/agents/skills/maintenance/decisions.md" "$REPO/agents/skills/execute-plan/archive-and-cleanup.md" || exit 1
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files agents/skills/maintenance/decisions.md agents/skills/execute-plan/archive-and-cleanup.md || exit 1
python3 "$REPO/scripts/skill_text_budget.py" --check || exit 1
```

The pre-edit byte census is recorded before the first edit, not by a gate: the executing run transcribes `wc -c` counts for both task files into the run log before its first edit (the census line sits first in the block above so even a failing pre-edit run prints the counts). The closeout run's counts against the recorded census are the payment record (the budget gate checks ceiling posture, not per-change net bytes; the ceiling is the blocking bar).

### Task 1: D1 skip read evaluates the header dependency token

Context surface: the plan Terms and Standing constraints; referenced, never restated.

Files:
- `agents/skills/maintenance/decisions.md`

- [x] Before the first edit, record the pre-edit byte census: `wc -c` on both task files, counts transcribed into the run log. [class: REPOSITORY_TEST]
- [x] Extend the D1 dependency-blocked skip clause (the sentence beginning "skipping plans the memory index marks dependency-blocked when selecting"): the skip also reads the plan header own `Execution dependency:` line (token grammar: first token names the producer plan path; several lines each evaluate) against the fresh plans survey, treating a named producer still open at the plans root as dependency-blocked with the same self-heal and deferred carve-out as a memory-mark block, recording the line-derived source beside the existing reason. No new skip class or exemption vocabulary. [class: IMPLEMENTATION_REQUIRED]
- [x] Pay for the added bytes in the same file by reference-tightening dedup: collapse the D1 held-filter parenthetical to reference the survey Held filter bullet as the held definition home. Do not move or collapse the D1 ask-scope sentence: it is the only operative home of the count-cap semantic (Trigger verbs delegates to D1; a two-way pointer strands the duty). Preserve every duty the kept sentences perform. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation block; all gates pass. [class: REPOSITORY_TEST]
- [x] Commit: `docs: d1 skip reads header execution dependency lines` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Archive duty pins header-named rows to the archive commit

Context surface: the plan Terms and Standing constraints; referenced, never restated.

Files:
- `agents/skills/execute-plan/archive-and-cleanup.md`

- [x] Extend the Phase 4 same-commit sentence ("Include any `plans`-lifecycle promoted backlog disposition in the same commit.") with the row-retention rule: a plan header line naming a backlog row (`Backlog origin:`, `Cause evidence:`) keeps that row on disk until this commit; the row deletion is the archive commit own edit (the origin-flip invariant), never a pre-landing rider (lesson #623). [class: IMPLEMENTATION_REQUIRED]
- [x] Pay for the added bytes in the same file by reference-tightening dedup: trim the terminal-receipt mirror sentence trailing restatement of the archive-commit-before-terminal-receipt condition already stated at its head. Do not collapse the non-finding field-remap enumeration: receiving-review's Backlog capture is finding-shaped and delegates non-finding composition back to execute-plan, so the collapsed sentence is the mapping home. Preserve every duty the kept sentences perform. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation block; all gates pass. [class: REPOSITORY_TEST]
- [x] Commit: `docs: archive duty keeps header-named rows until the archive commit` [class: IMPLEMENTATION_REQUIRED]

## Rejected alternatives

- Rejected: teach `scripts/plan_readiness.py` to evaluate `Execution dependency:` at certification time. That changes a certification gate, and the admission witness bar needs an incident from another project or an answered operator question; this row two in-repo instances do not qualify alone. The selection-time read closes the same gap without touching the gate. Evidence: docs/history/backlog/2026-12-05-plan-readiness-oracle-misses-header-execution-dependency.md
- Rejected: do nothing beyond corpus lesson #623. Lesson #623 records the archive-side instance; the 2026-12-05 dispatch instance still admits a plan against an unlanded producer at selection. Evidence: docs/history/backlog/2026-12-05-plan-readiness-oracle-misses-header-execution-dependency.md
- Rejected: delete or narrow the header lines themselves. Landed plans keep them as the lean-claim citation of record, and lesson #625 pins the token grammar as the reading contract. Evidence: docs/history/plans/completed/2026-12-06-plans-validation-threshold-baseline-expectation.md
- Rejected: add a memory-index mark whenever a plan is authored with a dependency line. That adds a writer class and a mark lifecycle to solve a read the header itself already answers. Evidence: docs/history/prompts/plan/2026-12-06-plan-readiness-header-execution-lines.md
- Rejected (r1 review fold): paying Task 1 by pointing the D1 ask-scope sentence at the Trigger verbs rule, or Task 2 by collapsing the non-finding field-remap enumeration into the receiving-review Backlog capture shape. The ask-scope sentence is the only operative home of the count-cap semantic (Trigger verbs delegates to D1, so a two-way pointer strands it), and receiving-review's Backlog capture is finding-shaped, delegating non-finding composition back to execute-plan's Phase 4 conversion, so the collapsed sentence is the mapping home. Evidence: .ai-playbook/reviews/2026-12-06-plan-review-plan-readiness-header-execution-lines-r1.md
