# Plan: Name the em-dash scan command before commit

Backlog origin: docs/history/backlog/2026-12-09-em-dash-gate-invocation-undocumented.md
Driving force: efficiency
Surface: docs/AGENTS.md, agents/skills/done/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/AGENTS.md:76
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-10-plan-review-em-dash-gate-names-subcommand-r*.md
Execution budget: 1h total, largest task 0.25h
Executed: yes (7efac54fabe7a226a02f5ee826eff1b4389fc226)

## Terms

- Subcommand: the argument after the script name that selects a scan.
- Added lines: lines inserted since the current commit.

## Why

The instructions name a script that requires an argument. Running it as written stops with a usage error.

## Gist & Examples

TLDR: Show the command to run before commit, saving the time spent recovering from a usage error.

Before: The rule gives the script name alone.

After: The rule gives a command with a changed-file argument. The closeout checklist points to that rule.

Edge cases: Newly created files must be staged before scanning their added lines. An older line outside the change falls outside this scan.

## Outcome

A reader can run the required scan from the repository root using the command in the rule.

Gate delta: none. This replaces wording in two existing instructions. The script and gate behavior stay as they are.

## Assumptions

- The documented deployed script path remains the default. Basis: the current rule names it.
- The current commit is the scan base. Basis: the script's usage describes the default.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:** The command can be copied directly and scans only inserted lines.

**Done when:**

- The hard rule gives a command with one or more changed-file arguments. It tells readers to stage the intended files and keep their staged and working versions aligned.
- The closeout checklist points to that rule while retaining its other hygiene checks.
- The script is unchanged and the two edited passages add zero net lines.

**Ship when:** none. The command can be checked locally.

## Review Scope

**Explicit must-fix:**

- docs/AGENTS.md (Task 1)
- agents/skills/done/SKILL.md (Task 1)

## Tasks

### Task 1: Put the runnable command in the hard rule

Files:

- docs/AGENTS.md
- agents/skills/done/SKILL.md

Evidence:

- The investigation entry records the failed invocation and the relevant subcommands.
- The usage block explains that added-lines scans the working-tree diff against HEAD. Untracked files are outside that diff.

Plan-owned decisions: Use the existing added-lines subcommand and keep the hard rule as the only instruction that gives the exact invocation.

- [x] Replace the bare script name in the Em dashes rule with an example using `bash ~/.ai-playbook/scripts/check-no-em-dash.sh added-lines -- docs/AGENTS.md`. Run from the repository root and pass each added or edited path. Stage the intended files first. Ensure those paths have no unstaged changes. [class: IMPLEMENTATION_REQUIRED]
- [x] Point the done checklist to the Em dashes rule in docs/AGENTS.md. Keep its other hygiene checks, including any independently required staged or touched scan. [class: IMPLEMENTATION_REQUIRED]
- [x] Verify that the command accepts clean inserted text and rejects an inserted em dash. Check that the script is unchanged and net harness lines do not increase. [class: IMPLEMENTATION_REQUIRED]

## Validation Commands

- `bash ~/.ai-playbook/scripts/check-no-em-dash.sh added-lines -- docs/AGENTS.md agents/skills/done/SKILL.md` before committing the task.
- `git diff --check` before committing the task.

## Disposition of migrated backlog items

- docs/history/backlog/2026-12-09-em-dash-gate-invocation-undocumented.md was resolved by documenting the exact scan and its input paths.

## Disposition of question file

- Resolution: lean.
- No question file was created for this plan.
