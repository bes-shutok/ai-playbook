---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-29-plan-readiness-worktree-facts-resolution.md
  - docs/history/plans/2026-11-29-plan-readiness-worktree-facts-resolution.md
answer: "1"
---

# Question: Should the plan readiness gate, run inside a worktree, read its configuration from the main checkout when the worktree has none?

## Options

1. Fall back to the main checkout's configuration when the worktree owns none. The gate certifies without extra flags, and every future authoring run skips the diagnosis. Cost: a few added lines in the gate script, which is permanent harness growth and needs this answer to stand. Recommended, because it removes the recurring stop at the smallest change that reaches the cause, and it mirrors how the same gap was already fixed for the session-finalize scan.
2. Keep the gate unchanged and only rewrite the refusal message to name the missing configuration file and the override flag. Cost: nothing grows, but every worktree run still passes the flag by hand and re-derives the cause from the refusal.
3. Stop reading the directory from the configuration file and hardcode the default location in the gate. Cost: any checkout that configures a non-default location breaks, and every sibling script with the same resolution would want the same hardcode.

## What happened

On 2026-11-29 an interactive authoring session landed three plans, each authored in its own worktree. Certification runs of `scripts/plan_readiness.py` inside fresh worktrees refused:

    readiness FAILED: reviews_dir is missing or not a directory

An earlier worktree run the same day had passed, but only because a review agent had left a copy of `.ai-playbook/facts.md` behind in that worktree. That file is gitignored (`.gitignore` ignores the whole `.ai-playbook/` home), so a fresh worktree never has it. The shared resolver (`scripts/facts_paths.py`) reads only the start checkout's copy of that file, and the gate resolves the reviews directory through it, so the key resolves to nothing and the gate refuses. The workaround was passing the main checkout's reviews directory explicitly on every later worktree-side call, the landing test commands included.

## Why it matters

Every worktree-side certification run pays the same diagnosis round before finding the flag workaround. The knowledge currently lives in one corpus witness and session memory, so the next run re-derives it from the refusal text. This gate is the repository's certification oracle, so authoring landings stall on it routinely.

## What I tried

The cause pass ran with the recurrence trigger (Seen 5 on the two surfaces over the last 60 days). Earlier fixes: the no-shared-files simplification of 2026-11-22 (`e7abdec40`) moved coordination state into repository-scoped configuration keys; the 2026-10-07 repair fixed the resolver's quote parsing, a different defect; the twin shape in the session-finalize scan was fixed by rooting that scan at the main checkout (`2a08b3756`) without generalizing to this gate. Why chain: a fresh worktree owns no configuration file (observed), so the start-checkout-scoped key resolves to nothing (observed), so the gate refuses on the missing key (observed). Fix levels: option 1 reaches the cause; option 2 treats the symptom; option 3 reaches the cause with a wide blast radius. Lean test failures: option 2 does not reach the cause; option 1 adds a small number of non-test harness lines, which the lean bound forbids without an answer; option 3 changes behavior outside this gate's surface and breaks configured layouts. So the ask fires because no lean option fixes the cause.

## Examples

Option 1 - before: a fresh worktree run stops with the refusal above and the run spends a round diagnosing it; after: the same run reads the reviews directory from the main checkout and certifies with no extra flag.

Option 2 - before: the same stop; after: the refusal names the missing configuration file and the `--reviews-dir` flag, and the run still passes the flag by hand.

## Words used

- `scripts/plan_readiness.py`: the repository's plan certification gate, the readiness oracle.
- `scripts/facts_paths.py`: the shared helper that resolves repository configuration keys.
- `.ai-playbook/facts.md`: the gitignored per-repository configuration document holding path keys.
- `.ai-playbook/`: the gitignored runtime home directory that configuration document lives in.
- `reviews_dir`: the configuration key naming the reviews corpus home.
- `--reviews-dir`: the gate's explicit flag that overrides the resolved reviews directory.
- `.gitignore`: the repository's ignore rules file.
- `e7abdec40`: commit: the no-shared-files simplification that moved coordination state into configuration keys.
- `2a08b3756`: commit: the session-finalize scan fix that rooted its reads at the main checkout.
- Seen 5: the recurrence counter: repository rows and plans in the last 60 days naming a surface; five crossed the trigger.
- cause / symptom: fix levels; cause changes why the failure happens, symptom changes only the message or the pain.
- lean: a fix that reaches the cause, adds no machinery, adds no net non-test harness lines, and touches only the item's surfaces.
- worktree: a second checkout of this repository on its own branch.
