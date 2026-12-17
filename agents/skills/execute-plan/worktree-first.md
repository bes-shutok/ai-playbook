<!-- Worktree-first standard: the choice-neutral placement resolver. Consumers reference it; they do not restate it. -->

Every plan-authoring and plan-execution run resolves its placement from the project facts' persisted `worktree_policy` key under the Project worktree policy below.

Every other run that writes or creates tracked files (investigate entries, backlog capture, learn artifacts, plan checkpoints, a new untracked skill) resolves its placement the same way before the first write, and discloses edit locations per its loaded placement module.

This file is the choice-neutral resolver. It carries no placement-specific procedure: after resolving, load ONLY the one placement module the dispatch table below names.

Under the worktrees resolution, a run never moves the primary checkout off the base branch and never commits in it; the only sanctioned primary mutation is a scripts/land_squash.sh landing, and a run that moved the primary off the base branch for a sanctioned reason returns it to the base branch before exit. Under the primary resolution, the placement root's own closeout contract governs.

## Terms

- **Primary checkout**: the repository root checkout; under the worktrees resolution it sits on the base branch between runs, and under the primary resolution it stays on the ended run's task branch between runs, until the next claim checks out that run's own new branch.
- **Task branch**: the run's own branch. Execution: `exec/<plan-slug>-t<N>` (`<plan-slug>` is `<PLAN_SLUG>`, the canonical session slug of `run-setup.md`: the plan file name without `.md` and without its leading `YYYY-MM-DD-`; `2026-12-13-foo.md` claims `exec/foo-t1`). Authoring: `plan/<slug>`. Other runs: a short unique name such as `work/<slug>`.
- **Claim**: the task branch itself. `git branch <name> <base>` is the claim. Git refuses when the branch exists, and a refused run stands down and writes nothing, except when the existing branch is a survey-recorded stalled claim (the Branch-claim consult's classification, `agents/skills/maintenance/survey-arms.md`; the consult's strand-resume suspension keeping the stand-down while it stands): the run claims the takeover name per its owning claim step's refusal carve-out (`agents/skills/maintenance/template-execution.md` for exec claims, `agents/skills/maintenance/template-authoring.md` for authoring and fix claims; never the stalled branch's exact name) instead of standing down.

## Project worktree policy

The persisted project facts key `worktree_policy` selects the placement resolution.

- `"worktrees"`: the run's worktree is the placement root on its own branch. Load ONLY `agents/skills/execute-plan/placement-worktrees.md`.
- `"primary"`: the primary checkout is the placement root on the run's task branch, with no run worktree. One run holds the placement root at a time. Load ONLY `agents/skills/execute-plan/placement-primary.md`.
- An absent key keeps the documented consumer defaults: ordinary work in the primary checkout, plan lanes in worktrees. Load the placement module the kept default resolves to.

When user location wording is ambiguous, clarify before writing, even if one interpretation matches `worktree_policy`. Explain that a task worktree can land on the base branch, while writing in the primary checkout under the worktrees policy leaves it checked out on the task branch. When wording conflicts with policy, apply the Informed overrides rule in `AGENTS.md` before writing, then honor the operator's informed placement choice within its stated scope.

The facts keys `base_branch` and `worktree_root` keep their meanings under every resolution.

Moved sections and their one-hop homes:

| Moved section | Home module |
|---|---|
| `Lifecycle`, `Provisioned-worktree adoption`, `Transfer-in implementation`, `Transfer-out-and-deletion implementation` | `agents/skills/execute-plan/placement-worktrees.md` |
| the `worktree_root` location rule; the fallback location rule | `agents/skills/execute-plan/placement-worktrees.md` |
| `Held-root test`, `Kept-branch selection`, `commit-and-report closeout`, `Persisted-primary branch choice` | `agents/skills/execute-plan/placement-primary.md` |

Direct-to-base writers (investigate entry files, backlog capture, learn, and plan checkpoint commits) follow the same resolution.

Under the worktrees resolution they land through the placement module's landing and transfer steps. Under the primary resolution they end with the commit-and-report closeout on their own task branch.

No class of edit is exempt.

## Shared run-input remedies (both placements)

When the readiness gate reports a missing plan, the plan bytes are on an unlanded authoring branch: cherry-pick only the plan-authoring commit onto the run branch, drop sibling plan files from it, and run the gate again. When no single `plan/<slug>` branch or worktree matches, report and stop for the operator.

An operator-provided input that a plan declares is delivered by the operator to `{tmp_dir}/execute-plan/<PLAN_SLUG>/` in the primary checkout before the consuming task. The run reads it there, records fields it cannot verify as unavailable, and keeps the plan's own stop response when the input is absent.

## Branch naming

Authoring: `plan/<slug>`. Execution: `exec/<plan-slug>-t<N>`. Other runs: `work/<slug>`.

## Base-branch resolution rule

The base branch is the confirmed `base_branch` fact (TOML key in `.ai-playbook/facts.md`) or the owning skill configuration's equivalent. Never hardcode a repository name in shared prose and never derive it from a project class or root. The confirmed base governs worktree creation and every landing, whatever the operator's checkout state is. When the value cannot be resolved, stand the run down like a creation failure and route the missing fact through the `bootstrap-ai-playbook` profile interview. The run resumes only after the fact exists. The maintenance payloads pin the default branch.

## Stand-downs (fail closed)

- A placement setup failure stands the run down before any plan-scoped write.
- A refused branch claim stands the run down and writes nothing, except for the stalled-claim takeover carve-out in Terms.
- An unresolvable `base_branch` stands the run down like a creation failure, per the Base-branch resolution rule.
- Each placement module carries its own resolution-specific stand-downs. Load them with the module.

## Reference contract

The plans skill's authoring placement setup, the done skill's landing step, and the maintenance child payloads run under this standard and do not restate its steps. Each carries only its payload-critical literals. When this section changes, update the consumers by reference.
