# Plan: Document the readiness gate post-round-edit certification limit

Backlog origin: docs/history/backlog/2026-12-03-plan-readiness-certifies-verdict-not-bytes.md
Driving force: code-quality
Surface: scripts/plan_readiness.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-04-plan-readiness-certification-recurrence.md
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-plan-readiness-round-bytes-pinning-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (184e03b06)

## Terms

- Certification gate: `scripts/plan_readiness.py`, the check that reports whether a plan may land.
- Help text: the `--help` description of `scripts/plan_readiness.py`; before Task 1 it is a hardcoded one-line literal, and Task 1 wires it to render the module docstring.
- Round record: the review file a plan's `Plan review record:` line names by its r-series.
- Fold: a plan edit made after the last round record, applying non-blocking review findings.
- Post-round edit: any plan-file change made after the last round record was written; a fold is one kind.
- Limit sentence: the one sentence this plan adds to the help text, quoted verbatim in Task 1.

## Why

The gate reads a plan's shape, its gate results, and the verdict of the highest round record. It does not read the plan bytes a verdict certified. A plan edited after the last round record passes exactly like a reviewed plan, so a reader can take a pass as a promise about plan content when it is only a promise about review verdicts. The operator answered this: document the limit; add no digest check.

## Gist & Examples

TLDR: the certification gate's help text states that a pass covers review verdicts, not post-round edits, and a focused test holds that statement, because the operator's answered decision prices the recorded no-digest design for code-quality.

Before: the module docstring says "There is no sidecar, digest, seal, or schema check.", but `--help` renders only a hardcoded one-line description, so a reader of the command never sees even that disclaimer; and no text anywhere says that a pass covers verdicts rather than bytes. A reader can still take a pass as a promise that the certified bytes are the reviewed bytes; the 2026-12-03 witness landed three plans whose folded bytes no round record covered.

After: one explicit sentence names the post-round-edit limit in the module docstring, `main` wires that docstring into `--help` (the hardcoded one-line description literal is replaced), and one test fails if the sentence is removed or the wiring reverts. Gate behavior is unchanged: every existing pass and refusal keeps its result, and the sanctioned fold path keeps passing.

## Outcome

A reader of the certification gate knows exactly what a pass promises.

- The help text names the post-round-edit limit in one explicit sentence.
- One focused test holds the sentence against silent removal or rewording.
- No check, digest, refusal, or exit code changes; the sanctioned fold path keeps passing.

Gate delta: none; no refusal class, check, fence, protocol layer, or schema field is added, removed, or tightened.

Follow-up disposition: none; the plan leaves no candidate leads. The declined receipt and digest options stay recorded in the answered question file and the origin row.

## Assumptions

- assume the fix is documentation only (the help-text wiring plus one docstring sentence and one focused test), per the operator's answered decision Option 1 ("Document the limit (Recommended)"); basis: docs/history/questions/2026-12-04-plan-readiness-certification-recurrence.md, answer recorded 2026-12-04 in commit 651fafed0.
- assume the test home is `scripts/test_plan_readiness.py`; basis: the file's own docstring names `scripts/plan_readiness.py` as its subject.
- assume the test pins the sentence at docstring level with whitespace flattened, and asserts the help render carries the sentence only under a pinned wide `COLUMNS` value inside the test, never the ambient terminal width; basis: argparse wraps help text at terminal width, so an output-level exact-substring match at ambient width is wrap-brittle (validation authoring rule 19).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the help text states the limit exactly as quoted in Task 1; no code path changes.
- regression safety: the focused suite passes, and the new test fails when the sentence is removed or reworded.

**Done when:**
- `python3 scripts/test_plan_readiness.py` passes with the new test green.
- The limit sentence appears in `scripts/plan_readiness.py` exactly once, inside the module docstring.

**Ship when:**
- none: repository-local documentation change with no external release condition.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/plan_readiness.py` (Task 1)

**Tests:**
- `scripts/test_plan_readiness.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/cause_check.py`; reason: the answered decision names only the readiness gate's help text and one test.
- digest, receipt, or amendment-trailer conventions anywhere; reason: the operator declined that class (question Option 2).

## Validation Commands

Plan-specific validation only; the project-wide final-boundary obligation stays owned by the suite policy (`test_suite_policy` = focused-never-full), not this block (validation authoring rule 45).

Working directory: the repository root.

Pinned-command record (validation authoring rule 29, authoring run 2026-12-05, base main at 2a7744ae0; re-run after the r1 fold with the same results):
- em-dash added-lines scan vs main: exit 0, no findings, run 2026-12-05 over the checkpointed plan bytes.
- public hygiene scan: exit 0, `OUTCOME: pass`, run 2026-12-05 from the repository root.
- pre-round readiness check: exit 0, `OUTCOME: pass`, run 2026-12-05 after the last plan write.

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/test_plan_readiness.py -q
```

### Task 1: State the certification limit in the help text and hold it with a test

Context surface: the plan's Terms, this task.

Files:
- `scripts/plan_readiness.py`
- `scripts/test_plan_readiness.py`

Primary class anchors:
- `_Parser` in `scripts/plan_readiness.py`, the argparse parser class whose `--help` description Task 1 wires to the module docstring that carries the limit sentence

- [x] Add one focused test to `scripts/test_plan_readiness.py` that reads `scripts/plan_readiness.py` and asserts both: (a) the module docstring, with whitespace runs flattened to single spaces, contains the limit sentence exactly once (a count assertion); and (b) running the script with `--help` under `COLUMNS=4000` set inside the test renders a description containing the limit sentence. The pin value 4000 carries its derivation: the flattened post-implementation help description measures 1873 characters in the authoring simulation (wired docstring plus the sentence, 2026-12-05), so 4000 sits far above any wrap threshold the formatter can apply. The test fails when the sentence is removed, reworded, or when the `description=__doc__` wiring is reverted. [class: REPOSITORY_TEST]
- [x] Run → expect RED: before any implementation edit, the suite fails with exactly the new test failing (the sentence is absent from the docstring and the hardcoded description) and every pre-existing test keeping its current result. [class: REPOSITORY_TEST]
- [x] Write the minimal implementation: two edits and nothing else. In `main`, replace the line `parser = _Parser(description="Plan readiness check")` with `parser = _Parser(description=__doc__)`. In the module docstring, add the limit sentence immediately after the sentence "There is no sidecar, digest, seal, or schema check." (committed wrapped across two lines; insert after the sentence, not after a physical line). The new sentence reads exactly: "A pass covers the review verdicts, not edits made after the last round record." The sentence that follows the anchor in the same paragraph, the one beginning "{reviews_dir} resolves", survives unchanged after the inserted sentence. No import and no function change, and no gate-behavior change: every check's pass and refusal results stay identical; only the `--help` rendering changes. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the whole suite passes, including the new test. [class: REPOSITORY_TEST]
- [x] Commit: `docs: state the readiness gate post-round-edit limit in the help text` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

- Resolution: operator.
- Operator's answer: "Document the limit (Recommended)" (docs/history/questions/2026-12-04-plan-readiness-certification-recurrence.md, answer recorded 2026-12-04).
- Deciding commit: 651fafed0 (the answer-recording commit).
