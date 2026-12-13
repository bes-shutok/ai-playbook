# Plan: Check where the pull request reminder link points

Backlog origin: docs/history/backlog/2026-12-12-deployed-pr-skill-reminder-stale-copy-names-dead-skill.md
Driving force: code-quality
Surface: scripts/hooks_probe.py, scripts/test_hooks_probe.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-14-deployed-prompt-hook-lean-overrun.md
Cause evidence: scripts/hooks_probe.py:455, scripts/test_hooks_probe.py:31
Plan review record: .ai-playbook/reviews/2026-12-13-plan-review-deployed-prompt-hook-drift-probe-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (dc4ce5ade)

## Terms

- A hook is a script that runs when the user submits a prompt.
- A symbolic link points to a file by path.
- The probe reports whether the hook is installed and registered.

## Why

The probe already rejects a regular copy. It accepts a link to any existing file. A correctly registered command can therefore run an outdated reminder.

## Gist & Examples

TLDR: Check that the installed reminder links to the repository script.

Before: A link to an unrelated script passes when the command is registered.
After: The existing reminder row reports the wrong target.
Edge cases: Relative links to the right file pass. Missing files and missing registration still fail.

## Outcome

Gate delta: Narrow the existing file check for the Claude reminder. Keep one read-only result and the existing exit rules.

## Assumptions

The installation follows the hook README. The deployed link already points to the right file on the observed machine. No machine edits are needed.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions**

- Correctness. A registered command cannot hide a link to the wrong file.
- Compatibility. The same installation passes from the main checkout and a linked worktree.

**Done when**

- A wrong target fails even when both files have identical text.
- The original registration tests still exercise registration with a valid target.

## Review Scope

**Explicit must-fix**

- Task 1 covers `scripts/hooks_probe.py` and `scripts/test_hooks_probe.py`.

**Plan-related extension**

Include fixtures that exercise the same probe row.

**Out of scope**

Changes to installed files, registration, reminder matching or other hooks.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_hooks_probe.py -q
scripts/py_guard.sh python3 scripts/hooks_probe.py --selftest
bash scripts/check-no-em-dash.sh added-lines -- scripts/hooks_probe.py scripts/test_hooks_probe.py
bash scripts/scan-public-hygiene.sh
```

### Task 1: Compare the reminder link with the installed repository's source

Context surface: Terms and Install pattern in agents/hooks/pr-skill-reminder/README.md.

Files:
- `scripts/hooks_probe.py`
- `scripts/test_hooks_probe.py`

- [x] Keep the existing arbitrary-target fixture as the failing case with correct registration. Use a valid source link for the passing and missing-registration cases. Confirm the old probe accepts the wrong target. [class: REPOSITORY_TEST]
- [x] Refine the existing file check in _probe_one for Claude pr-skill-reminder. Compare resolved paths with agents/hooks/pr-skill-reminder/pr-skill-reminder.sh under the primary checkout of the probe repository. Derive the checkout from the script location, independent of the current directory. Follow the primary-root lookup pattern in scripts/plan_readiness.py. Do not import the plan checker. If the source cannot be established, report FAIL on that row. Keep existing failure reasons for missing, dangling, regular and directory paths. Preserve registration checks. Replace existing logic within the lean line limit. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the real --all command through a temporary installation link from an unrelated directory. Use an isolated home and the documented probe link layout. Resolve the probe script before the bounded Git lookup. The probe checks its own repository. A target in a separate clone fails even with matching bytes. Assert the reminder row and exit 1 for the wrong link. For the correct link, verify the row passes and the exit reflects all rows. [class: REPOSITORY_TEST]
- [x] Test absolute and relative correct links, a wrong link with identical content, missing source and a linked worktree with a primary installation. Check a registered regular copy, a missing path, a dangling link and a directory. Expect FAIL for each invalid target. Keep the missing-registration detail for a correct link. Run the validation commands. [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

Former backlog path: `docs/history/backlog/2026-12-12-deployed-pr-skill-reminder-stale-copy-names-dead-skill.md`. This plan resolved it. The backlog file is deleted in the archive commit.

No rejected rulings.

## Disposition of question file

Question file: `docs/history/questions/answered/2026-12-14-deployed-prompt-hook-lean-overrun.md`. The plan path was removed from its `for:` list. The file stays in `answered/`.

Resolution: operator.
Operator answer: "Accept as operator resolution (Recommended)"
Deciding commit: dc4ce5ade (the landed implementation commit).
