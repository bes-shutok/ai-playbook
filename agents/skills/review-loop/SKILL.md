---
name: review-loop
description: >
  Orchestrate repeat review-fix cycles on the current branch with a fixed round cap: review, fix
  blocking findings, commit, repeat. Stop early when a round has no blocking finding. Then run one
  final pass. Use when the user asks to run a review loop, keep reviewing until clean, or repeat
  doing-code-review + receiving-review rounds.
  Trigger phrases: "review loop", "review-loop", "until clean", "keep reviewing until clean",
  "review fix done loop". Not for execute-plan Phase 3 (use execute-plan) or one-shot review
  (use doing-code-review only).
---

# Review loop

Run **review, fix (if needed), commit, repeat** on the **current branch**. The loop has a fixed cap. It stops early when a round has no blocking finding. It ends with one final pass.

## Boundary

| Use this skill | Use instead |
|----------------|-------------|
| Standalone "loop until clean" on current branch | `execute-plan` Phase 3 (plan-scoped only) |
| | `doing-code-review` (one-shot review, no loop) |
| | `receiving-review` (address existing PR threads) |

## Resolve scope (Step 0)

From the project git root:

```bash
HEAD_BRANCH=$(git branch --show-current)
BASE_BRANCH="${BASE_BRANCH:-}"   # user override, else detect below
```

Read `{reviews_dir}` and `{tmp_dir}` from `.ai-playbook/facts.md` (opening TOML block; see `using-skills` Step 0). When `reviews_dir` or the facts file is absent, stop and name the gap.

**Base branch** (first that applies):

1. The user named it (`against master`, PR base URL).
2. An open PR exists for `HEAD_BRANCH`: use its base (`gh pr view` / `github-pr-workflow`).
3. Otherwise use the repo default branch (`main` or `master` per project `AGENTS.md`). In an interactive session, ask the user to confirm it before round 1. In a sub-agent or unattended run, accept it and write it in the record's Metadata.

**Diff scope:** `git diff ${BASE_BRANCH}...HEAD` on committed `HEAD`. Commit fixes before the next round. Re-run `git diff --name-only ${BASE_BRANCH}...HEAD` at the start of every round. Fixes add and change files, so a cached list goes stale.

## Cap and exit

| Setting | Default |
|---------|---------|
| `max_review_rounds` | 3 |

1. Run round 1.
2. If a round has **no unresolved blocking finding**, stop the loop early. The round that had no blocking finding, after fixes, is the final pass. When round 1 is already clean, there are no fixes and no further pass.
3. If a round has blocking findings and the cap is not reached: fix them (step 3 below), commit, and start the next round.
4. When the cap is reached with blocking findings: fix them, commit, and run **one final pass** (a fresh review of committed `HEAD`). Fix or drop each blocking finding it reports. Do not start another round.
5. At exit, route every valid finding that you did not fix: a finding related to the reviewed change follows `receiving-review` **Backlog admission**. A finding not related to the change becomes one backlog item under `receiving-review` **Backlog capture**. List each held rule-backed finding in the exit report per `receiving-review` **Backlog admission**. State the final round, the fixed, dropped, and backlogged counts, and any blocking finding left, in the exit report. Also state whether committed `HEAD` is the head named in the Metadata of the last review record. When a fix, rebase, or squash followed that record, report "not ready to publish" and name the matched Risk-signal floor shape when there is one. In that case, when the diff matches the floor, advise the user to start a new review run on the committed head before any push. This loop starts no further round. This clause blocks nothing, and push stays an explicit user instruction under Rules item 5.

A fix round never certifies itself. The final pass is a separate fresh review of committed `HEAD`.

## One iteration

| Step | Skill | What happens |
|------|-------|--------------|
| 1 | `doing-code-review` | Branch review mode. Write the record before you report to the user. |
| 2 | Triage | Count findings with `Blocking: true` that are still `pending`. |
| 3 | `receiving-review` | Only if the count is above 0: fix or drop each finding per `receiving-review` **Backlog admission**, update the Triage lines, then commit. |
| 4 | Commit | One iteration, one plain commit when fixes ran. Run `learn` over the round's records if the boundary rules of `execute-plan` (Light boundary) apply. |

Do not merge step 3 fixes into the same round's step 1 verdict. Step 1 reports findings before fixes.

## Review record (every round)

Path:

```text
{reviews_dir}/YYYY-MM-DD-branch-review-<branch-slug>-r<N>.md
```

`<branch-slug>` is the branch name with `/` replaced by `-`, in lowercase. Write the record as plain Markdown per `review-staging`: Metadata (base and head SHAs, round), findings by severity with Comment and Analysis, a Summary, and the final line `Verdict: ready=yes` or `Verdict: ready=no`. Clear rounds also get a record. Add a `## Fixes applied (r<N>)` section with the commit SHA when step 3 ran. The round verdict is the verdict before fixes.

## Regression watchlist

When a fix is later reverted, or a finding is dropped or deferred after a fix commit landed, or the partner declines an implemented fix, add one line to the next round's record: round, finding, anchor, reason. Pass the open lines to the next review. Each one is either re-staged as a finding or reaffirmed with one line of reason. Do not treat an earlier softening as "already reviewed".

## Rules

1. **Sub-agents:** launch `doing-code-review` with the panel from `review-agents/review-panel-selection.md`. Do not replace it with inline grep.
2. **Targeted rounds:** after fixes, a focused round may run only the workers that owned a finding or whose area the fixes changed, plus `correctness-completeness`. The final pass uses the panel that `review-agents/review-panel-selection.md` selects for the full diff. The Risk-signal floor, read from the full `BASE...HEAD` diff, overrides this allowance on every round.
3. **Fix risk:** when fixes keep producing new findings in consecutive rounds, apply `receiving-review` **Fix-risk triage when fixes regenerate findings** before you fold more. If the same root issue recurs or records disagree, run `review-reconciliation` before the next round.
4. **Commits:** never use subjects like `Close review loop` before exit.
5. **Push:** requires explicit user instruction.
6. **PR mode:** when the user gave a PR URL, still write the records. Posting to the PR goes through `doing-code-review` Direct mode.
7. **Closeout:** a standalone loop runs the `done` skill once after exit. Under execute-plan, the final closeout owns it.
8. A review finding is evidence, not permission to widen scope. A finding outside the accepted scope that is not related to the change becomes a backlog item unless the user expands the scope.

## Anti-patterns

- Treating a post-fix check ("grep is clean") as a review round.
- Writing a stub record (a verdict line without findings, Comment, or Analysis).
- Reviewing the uncommitted working tree to call a round clean.
- Batching several iterations into one commit.
- Starting a new round after the final pass.
- Declaring a clear round from a relaunched worker while the first one may still finish. Cancel the first worker or wait until all launched workers end, then reconcile both outputs.

## Quick prompt (user-facing)

```text
review-loop on current branch vs <base>. Run up to 3 review rounds. Stop early when a round has no blocking finding. End with one final pass. Route findings that stay unfixed per receiving-review Backlog admission.
If no base is named, the loop asks you to confirm the comparison base before round 1 (silent in unattended runs; the choice is recorded).
```

## Integration Points

- **`doing-code-review`:** step 1 each round. The diff is committed `BASE...HEAD` only.
- **`receiving-review`:** step 3 when blocking findings remain, and **Backlog capture** at exit.
- **`review-staging`:** the record layout.
- **`review-reconciliation`:** rule 3 trigger. After any reconciliation, run the next normal round.
- **`done`:** called once at the standalone exit closeout.
- **`execute-plan-stack`:** its final stack review uses this skill with the full stack diff as the range.
- **`execute-plan` Phase 3:** plan-scoped loops use the Phase 3 cap, not this skill's.
