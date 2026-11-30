# Plan: Recognize canonical guidelines citations in investigation entries

Backlog origin: docs/history/backlog/2026-12-01-investigate-entry-evidence-marker-path-prefixes.md
Driving force: efficiency
Surface: scripts/check_investigate_entries.py, scripts/test_check_investigate_entries.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/check_investigate_entries.py:73, 61e868979, docs/history/backlog/2026-12-01-investigate-entry-evidence-marker-path-prefixes.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-entry-evidence-marker-path-prefixes-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (5a7d03ff7da4ccdbd569e26b49398d6a28eac037)

## Terms

- Disposition line: a rejected alternative and its reason on one line.
- Evidence marker: syntax the validator recognizes as a citation or evidence token.
- Legacy path form: a citation using the docs, agents, or scripts roots.

## Why

The validator rejected a citation to the canonical guidelines because its root list omits the directory that holds them. The file was already in that directory when `61e868979` introduced the list. The author had to cite a less direct source to submit the entry.

## Gist & Examples

TLDR: Accept valid Markdown citations across repository roots so investigation authors can cite the direct source, improving efficiency.

- Before: A disposition line ending in `projects/.ai-playbook/agent_workflow_guidelines.md` fails.
- After: Existing Markdown files qualify using the supported path syntax without requiring one of the three legacy roots. A root-level `README.md` citation also qualifies.
- Edge cases: The new Markdown form requires an existing regular file inside the repository and a citation at the end of the line. An existing file outside the workspace or prose followed by a separate parenthetical does not qualify through this form. Legacy path forms and the other evidence markers still work.

## Outcome

An investigation author can cite the canonical file in the disposition line.

- Existing Markdown files cited at the end of the line qualify in any repository directory or at the repository root.
- Other evidence markers and the CLI contract retain their existing behavior.

Gate delta: none. This extends an existing classifier's accepted citations. No additional gate, refusal, caller duty, or state.

## Assumptions

- The validator's module documentation explicitly accepts an `.md` suffix in the legacy form and an existing non-Markdown file under those roots. Keep the legacy marker path intact for historical and live entries, including its suffix and line-end behavior. Apply the stricter file and citation-end checks only to the new Markdown form.
- Adding only `projects/` is shorter today but repeats the same root-list maintenance after another document move. Extend existing file evidence with a Markdown branch that has no root-name list. Consolidate the duplicate path-rule documentation to keep the non-test line count flat.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: both the canonical guidelines file and root-level `README.md` qualify, while a missing or wrong-workspace file beyond the legacy roots does not.
- Compatibility: both live prompt directories keep their base validation outcomes, except the repaired path shape can now pass.

**Done when:**

- The CLI tests distinguish present, missing, and legacy paths and the focused suite passes.
- The edited validator stays at or below its base non-test line count.

**Ship when:**

- The patch lands on the local repository base. No external rollout is required.

## Review Scope

**Explicit must-fix:**

- `scripts/check_investigate_entries.py` (Task 1)
- `scripts/test_check_investigate_entries.py` (Task 1)

**Plan-related extension:** include a caller only if validation shows the path-marker change introduces a regression there.

**Out of scope:** new evidence kinds or filing checks.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_investigate_entries.py -q
scripts/py_guard.sh python3 scripts/check_investigate_entries.py --log docs/history/prompts/plan
scripts/py_guard.sh python3 scripts/check_investigate_entries.py --log docs/history/prompts/exec
git diff --check
```

Record the two live-directory outcomes before edits. Compare entry-level violations after edits if the base already has a violation.

### Task 1: Accept existing Markdown citations beyond the legacy roots

Context surface: Terms, the backlog witness, and the path-marker branch in the validator.

Files:
- `scripts/check_investigate_entries.py`
- `scripts/test_check_investigate_entries.py`

Primary class anchors:
- `_has_path_marker` in `scripts/check_investigate_entries.py`

- [x] Given a disposition ending with the existing canonical guidelines citation, expects the real CLI to exit 0. Given a separate disposition ending with the root-level `README.md`, expects exit 0 as well.
- [x] Given a new-form Markdown citation to an absent file, a directory, or an existing file in a different workspace, expects exit 1 and the named evidence-basis violation. Given prose and a separate parenthetical after an otherwise qualifying new-form citation, expects the same violation. Each case has no other evidence marker.
- [x] Given a legacy Markdown suffix citation or existing legacy non-Markdown file, expects its existing acceptance. Keep its matching behavior and the non-path branches. For the new form, evaluate the complete repo-relative candidate using the validator's repository-root invocation and tie the final closing punctuation to that citation.
- [x] Add the distinct CLI cases. Verify both positive cases fail before the patch and the legacy cases retain their base behavior.
- [x] Update marker recognition, its module documentation, and the CLI's accepted-marker explanation. Keep the existing violation identity and exit behavior. Reuse the file check and require the resolved new file to be inside the repository. Consolidate duplicate explanation lines so non-test lines do not grow.
- [x] Run the focused suite and both prompt-directory checks. Record base and patch result and the validator's line delta.
- [x] Commit: `investigate: recognize canonical guideline citations`.
