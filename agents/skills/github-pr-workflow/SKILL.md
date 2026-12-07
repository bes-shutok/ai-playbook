---
name: github-pr-workflow
description: >
  GitHub PR workflow and shared GitHub PR operations: use as the common GitHub PR URL protocol for active review and passive review skills, and as the primary skill for PR descriptions, PR stats, splitting a branch diff into PR chunks, creating GitHub PR branches, rebasing a child after parent squash-merge, and creating one-off `-squashed` PR branches (not open-stack restack squash). For an unspecified-strategy refresh of an open stack when trunk gains commits, use update-stacked-branches for its merge-based restack. For an explicit open-stack `git rebase`, use update-stacked-branches Method C, which retains child commits by default unless the user separately requests a squash. Trigger phrases: "GitHub PR URL", "create PR", "open a PR", "open a pull request", "gh pr create", "gh pr edit", "write the PR description", "PR stats", "split PR", "PR chunks", "split branch", "split the diff", "create PRs", "create the branches", "rebase pr after squash-merge", "rebase --onto", "squashed branch", "one-off squash", "squashed PR", "GitHub PR workflow".
---

# GitHub PR Workflow

**Writing:** Follow the canonical writing contract (`agent_workflow_guidelines.md` §45, 45.10); this skill keeps only its PR-specific rules.

Rules for PR description/stats authoring, splitting a branch diff into appropriately sized PR chunks, creating the actual GitHub PR branches, reparenting a child after parent squash-merge, and shared GitHub PR operations used by review skills.

**Prerequisite:** GitHub CLI (`gh`) installed and authenticated. Commands below use `gh` syntax.

## Project-scope and remote-operation gate

Before running any command that reads or changes a remote (including `git fetch`/`pull`, `gh` queries, PR operations, pushes, merges, or remote-branch deletion), resolve the project scope from the facts document for the repository being operated on. In a shared skill checkout, use the reviewed PR's target repository facts, not the repository where this skill is installed. If those facts are not in the current checkout, locate the target repository's local checkout or worktree and read its facts before deciding whether remote access is allowed. If the target repository or its facts cannot be resolved, continue with local inspection and report the missing input before remote access.

- **Personal or pet project:** keep remote writes operator-only. An explicit user request in this session to recover stale refs for an active PR review authorizes only read-only queries for that PR and fetching needed base/head refs into temporary local refs. This exception does not apply to passive review (`receiving-review`) and never authorizes pushing, creating or merging a PR, or deleting a remote branch. Without that request, stay local-only.
- **Company project:** follow that project's ownership and authorization rules before remote access.
- **Unknown scope:** do not infer that remote access is allowed. Continue locally if possible and ask for the missing scope information before a remote operation.

A stack executor may consume this gate after resolving the facts-defined project scope. Team reviewer configuration does not alter the gate. For ordinary local work on a personal or pet project, use the checked-out base; an authorized freshness fetch writes only temporary refs, never `origin/<base>` or a local branch. The user-level `AGENTS.md` project-scope rule is authoritative for all consumers, including `doing-code-review` and `receiving-review`.

## Routing Boundary

This skill owns **GitHub PR mechanics** and reusable GitHub API details.

Use these routing rules before acting:

| User intent | Primary skill | This skill provides |
|---|---|---|
| Fresh review, e.g. "let's review <PR URL>" | `doing-code-review` | Fetch PR metadata, files, diff, existing comments, and post review |
| Existing feedback, e.g. "address comments in <PR URL>" | `receiving-review` | Fetch review threads, reply to threads, resolve bot threads |
| Trunk moved; refresh stacked chain `A → B → C` without a specified Git strategy | `update-stacked-branches` (merge-based restack) | Not primary; optional follow-up if PR bases still wrong after restack |
| Explicit `git rebase` request for an open stack | `update-stacked-branches` (Method C: bottom-up rebase, retaining child commits by default unless squash is separately requested) | Not primary; this skill owns post-squash-merge `rebase --onto` |
| Parent already squash-merged; reparent child with `rebase --onto` | `github-pr-workflow` | Owns the full task |
| PR administration, e.g. description, stats, split, create, squashed branch | `github-pr-workflow` | Owns the full task |

Do not use this skill alone to judge review feedback or produce review findings. Delegate judgment to `doing-code-review` for active review and `receiving-review` for passive review feedback.

## Doc migration PR descriptions

When the PR is a doc-hierarchy migration or doc-only Layer 1/2/3 update on a company service repo:

1. Use the [documentation impact checklist](../doc-hierarchy/company-decisions.md#pr-checklist-team-proposal-accepted) only; do not expand into a layout inventory unless the reviewer asks.
2. Follow [PR description rules](../doc-hierarchy/company-decisions.md#pr-description-rules): no duplicate unchecked verify-gate TODOs when the session already ran `verify-doc-hierarchy.sh full` from the skill install; never imply a repo-local verify script.
3. `done` skill applies the same rules when updating PR bodies after implementation.

## Shared GitHub PR Operations

Use these primitives from review skills instead of duplicating GitHub details there.

### Resolve PR context
```bash
# Current branch PR
gh pr list --head $(git branch --show-current) --json number,title,url,baseRefName,headRefName,baseRefOid,headRefOid

# PR URL or number
gh pr view <PR_URL_OR_NUMBER> --json number,title,url,baseRefName,headRefName,author,state,mergeable,baseRefOid,headRefOid
```

#### Capture and recheck PR scope

This extends **Resolve PR context**: its query identifies the PR before review, while this check re-resolves identity after review and immediately before posting.

Before workers start, compare local diff OIDs with PR `baseRefOid` and `headRefOid`. On mismatch, after resolving the target repository's project-scope gate, fetch `refs/heads/<baseRefName>` and `refs/pull/<PR>/head` into temporary review refs without changing the checked-out branch, HEAD, index, or working tree; re-resolve PR context and recompute the diff once from those refs. Confirm the refreshed OIDs equal the newly resolved PR OIDs before launching workers. Launch workers on a matching refreshed pair; otherwise start Task 2 successor recovery automatically, without waiting for operator approval.

When both OID pairs match, capture the pair, each OID's resolution time, and the existing `Source digest` for the reviewed scope. Staged reviews write that baseline to Metadata before posting. Direct Mode retains it in run state until it writes the same baseline to the staging record after submission.

Immediately before every PR post, re-resolve both OIDs, recompute the digest, and compare Staged Mode Metadata when present. On mismatch, use the same fetch and re-resolution above once, then route to Task 2 successor recovery. Submit the captured `headRefOid` as the review API's `commit_id`; do not rely on its default to bind the review to the latest commit. Verify the returned review `commit_id` equals the captured head, then re-resolve both PR OIDs after submission. Return a `current` disposition only when the response binding and both post-submission OIDs match the captured baseline; otherwise return `stale` and enter Task 2 successor recovery. The consumer records the disposition, keeps findings pending on `stale`, and uses the `STALE (scope moved after submission; successor required)` status. A later base or head move is a subsequent scope change. This check is a required procedure, not an automated gate.

`doing-code-review` uses this procedure before workers and at each posting call; it owns mode selection, findings, and staging-record updates.

### Fetch changed files and diff
```bash
gh pr view <PR_URL_OR_NUMBER> --json files --jq '.files[].path'
gh pr diff <PR_URL_OR_NUMBER>
```

For local branch work, use:
```bash
git diff --name-only <base>...<work>
git diff <base>...<work>
```

### Fetch existing review comments before active review
Use this before posting new active-review findings so duplicate findings can be dropped:
```bash
gh api repos/{owner}/{repo}/pulls/{pr}/comments --paginate
```

### Post active review comments
Use this after `doing-code-review` has produced assessed, deduplicated findings:
```bash
gh api repos/{owner}/{repo}/pulls/{pr}/reviews \
  --method POST \
  --input review.json
```

`review.json` shape:
```json
{
  "commit_id": "<captured headRefOid>",
  "event": "COMMENT",
  "body": "",
  "comments": [
    {
      "path": "src/File.java",
      "line": 123,
      "side": "RIGHT",
      "body": "Finding text"
    }
  ]
}
```

Use `path`, `line`, and `side: "RIGHT"` on the PR head commit. Do not parse the unified diff for legacy `position` values. Read each staging finding's Comment text per block; do not bulk-extract with shell or regex across the whole file.

Post with `event: "COMMENT"` unless `doing-code-review` marks a Critical or High severity issue with clear production risk.

### Fetch review threads for passive review feedback
Use this when `receiving-review` triages existing feedback. Fetch every page of the thread inventory and each thread's comments before classifying. Read parent and replies in `createdAt` order; `isResolved` alone is not a disposition. Keep thread/comment IDs, author, body, path, line, outdated state, total count, and pagination cursors.

```graphql
query {
  repository(owner: "OWNER", name: "REPO") {
    pullRequest(number: PR_NUMBER) {
      reviewThreads(first: 100) {
        nodes { id isResolved comments(first: 100) {
          nodes { id author { login } body path line outdated createdAt }
          totalCount pageInfo { hasNextPage endCursor }
        } }
        pageInfo { hasNextPage endCursor }
      }
    }
  }
}
```

Replace the placeholders. When a connection has `hasNextPage`, repeat it with `after` set to its returned `endCursor`; paginate the thread inventory and each comment connection separately until complete. For a thread with another comment page, continue that thread by its own ID and cursor:

```graphql
query {
  node(id: "PRRT_THREAD_ID") {
    ... on PullRequestReviewThread {
      comments(first: 100, after: "THREAD_END_CURSOR") {
        nodes { id author { login } body path line outdated createdAt }
        totalCount
        pageInfo { hasNextPage endCursor }
      }
    }
  }
}
```

Do not triage partial results. Fetch top-level Conversation comments separately with `gh api repos/{owner}/{repo}/issues/{pr}/comments --paginate` before passive-review triage.

### Reply to review threads
Reply in the thread, not as a top-level PR comment:
```bash
gh api graphql -f query='mutation {
  addPullRequestReviewThreadReply(input: {
    pullRequestReviewThreadId: "PRRT_...",
    body: "Fixed: <one-sentence description of the change made, or why no change was needed>"
  }) { comment { id } }
}'
```

Reply guidelines:
- Write in plain, direct language.
- Do not use bullet points, numbered lists, em dashes, or AI-typical phrasing in reply text.
- For fixes: describe what changed and reference the file/line if useful.
- For false positives: explain why the code is correct, citing API signatures, versions, or guidelines as evidence.
- For PR-description-only updates: state that the description was updated to match the implementation.
- **Reviewer-facing only:** do not ask your human partner questions in the reply (cherry-pick onto another branch, confirm push, choose options). Those belong in chat; the PR reply stays a closed technical statement for the reviewer.
- After posting, run the mandatory `verify_thread_attachment` check ("Verify thread attachment" below) and stop on any mismatch.

### Verify thread attachment

Operation name: `verify_thread_attachment` (a shared GitHub PR operation; call it from review skills instead of duplicating the check).

Mandatory post-reply check after every `addPullRequestReviewThreadReply`. Input: the new reply's comment ID (from the mutation response) plus the intended parent thread ID.

Query the target thread by its `PRRT_` ID directly: a single-thread node query, not the `reviewThreads(first: 100)` inventory, so pagination cannot produce a false mismatch. Fetch the most recent comments (`last: 50`, paginating when `totalCount` exceeds the page) so a just-posted reply is visible even in long threads:

```bash
gh api graphql -f query='query {
  node(id: "PRRT_...") {
    ... on PullRequestReviewThread {
      id
      comments(last: 50) {
        nodes { id author { login } body path line }
        totalCount
      }
    }
  }
}'
```

Then verify:
- The new reply's comment ID appears among the thread's `comments` nodes (reply comments carry no path or line of their own; those attributes live on the parent comment).
- The thread's parent comment (first node) author, file path, and line match the intended target.
- The new reply's body matches the text that was posted.

Fail loudly on any mismatch: report the expected versus actual attachment state as an error; do not smooth over, retry silently, or post another reply until the target is re-resolved from current API data.

### Reply to top-level PR Conversation comments

A top-level PR Conversation comment is an issue comment, not an inline review thread. The REST and GraphQL mutations used for inline review-thread replies do not attach a child reply to an issue comment. When GitHub's web UI exposes a Reply control for the Conversation comment, use that control so the response remains directly associated with the feedback. Do not create an unrelated top-level comment when a direct UI reply is available.

If UI control is unavailable in the current environment, do not delete or repost existing responses to simulate a reply. Leave reviewer feedback unchanged and report the capability gap to the user. A quoted top-level comment is only a fallback when the user explicitly accepts that presentation.

Never delete reviewer comments. Deleting the agent's own response is allowed only when the user explicitly requests comment cleanup and the exact comment IDs have been verified, or when the agent's own misplaced inline review-thread reply is corrected under the "Misplaced reply correction" protocol in `receiving-review` (inline review threads only; reviewer comments are never deleted). The top-level Conversation-comment no-delete-and-repost rule is unchanged.

### Resolve review threads
Resolve only bot or automated threads after replying:
```bash
gh api graphql -f query='mutation {
  resolveReviewThread(input: { threadId: "PRRT_..." }) {
    thread { isResolved }
  }
}'
```

Never resolve threads opened by human reviewers. The author resolves their own threads. Never silently resolve any thread; every resolved bot thread must have a reply first.

To get all unresolved thread IDs at once:
```bash
gh api graphql -f query='{ repository(owner:"OWNER", name:"REPO") { pullRequest(number:N) { reviewThreads(first:100) { nodes { id isResolved } } } } }' \
  --jq '.data.repository.pullRequest.reviewThreads.nodes | map(select(.isResolved==false)) | .[].id'
```

## Creating a Squashed PR Branch

Use when the user asks to squash a multi-commit feature branch into a single clean commit for PR review (e.g. with a `-squashed` postfix).

**Open-stack guard:** if trunk advanced and the parent PR is still open, do **not** soft-reset here first. Run `update-stacked-branches` (absorb trunk / parent), then create a `-squashed` branch only if still needed. Soft-reset without absorb reverts trunk commits.

**Parent tip after a local-only restack:** if `update-stacked-branches` just rewrote `<parent>` locally and has not pushed yet, soft-reset / absorb checks must use the **local** `<parent>` tip (or `parent_tip` from that skill), not a stale `origin/<parent>`. Prefer pushing the restacked parent first, or pass the local parent SHA explicitly.

**Scope:** squash only commits ahead of the chosen base (`<base>..HEAD`). On the current branch, require `git merge-base --is-ancestor <base> HEAD` before `git reset --soft <base>`, then one commit. Do not rewrite the entire repository history with `git checkout --orphan` unless the user explicitly asks for a full history squash.

### Steps
1. Resolve `<base>` (trunk or immediate parent feature branch). For a personal or pet project, use only the checked-out local `<base>` and stop if it is unavailable; leave remote refresh to the operator. For other project scopes, fetch remotes, then prefer the **local** tip when a just-restacked parent has not been pushed yet; otherwise use `origin/<base>`. Confirm `git merge-base --is-ancestor <base> HEAD` before soft-reset.
   - **Stacked PRs:** soft-reset parent must be the **immediate parent feature branch** (the branch the story PR will target), not trunk alone when the PR targets a parent. Before committing, verify scope: `git diff --stat <base>..HEAD` matches the current story only (file count/order-of-magnitude lines), not sibling work from another stacked branch.
   - If `git reset --hard` is blocked by workspace policy, reparent with `git commit-tree <tree> -p <base>` instead.
2. Classify each candidate file from its **final tree diff against `<base>`**, not from the commit that touched it. Treat the whitespace-insensitive diff as a filter, not proof: inspect the full per-file diff and verify that behavior, types, contracts, and callers are unchanged before labeling a file format-only. If formatting and semantic edits are mixed, keep semantic changes in the feature PR and transfer only formatting that can be separated without changing behavior to the designated follow-up PR. Rebuild and test each resulting PR branch after splitting. GitHub's “Files changed” count is based on the final PR diff; squashing commits changes history, not that count.

   ```bash
   git diff -w --ignore-blank-lines <base>..HEAD -- <file>
   # Empty output is only a candidate for formatting-only; inspect the full diff.
   ```

3. Exclude verified format-only files from the feature commit. When the split goal is to move formatting, transfer those changes to the designated follow-up PR; otherwise, discard them intentionally:
4. Identify gitignored LLM artifacts (`docs/`, `AGENTS.md`, `CLAUDE.md`, `.claude/`): must NOT be committed; restore to working tree after branch creation.
5. Create the new branch from the base: `git checkout -b <new-branch> <base>`.
6. Cherry-pick only real-change files: `git checkout <source-branch> -- <file1> <file2> ...`.
7. Apply any `.gitignore` updates (e.g. add `### LLM Agent Artifacts ###` block) and stage them.
8. Commit everything in a single squashed commit with a clean, feature-focused message.
9. Push and open a PR against the base branch with `gh pr create --base <base>` (use the branch name, not a raw SHA).
10. When the user names teammates for a PR, default to **`gh pr edit --add-reviewer`** (or `--reviewer` on create). Use `--assignee` only when they explicitly say assignee/owner.

### Gitignore block for LLM artifacts
```
### LLM Agent Artifacts ###
/docs/
/AGENTS.md
/CLAUDE.md
.claude/
```

## Rebasing a Stacked Child PR After Parent Squash-Merge
When the parent PR has been squash-merged into the target branch, use `git rebase --onto <target> <parent-branch>`, NOT `git rebase <target>`, to exclude already-squashed parent commits and replay only the child's own commits.

If conflicts remain (squash diff ≠ cumulative individual diffs), resolve by taking HEAD (`git checkout --ours`): the squash already contains the correct final state. For `modify/delete` conflicts on files deleted by the squash, `git rm` them. Empty commits (whose changes are fully covered by the squash) are dropped automatically by git and can be ignored.

When trunk merely advanced and the parent PR is **still open**, do not use this section. Use `update-stacked-branches` (see that skill's Phase 1). Soft-reset without absorbing parent first reverts trunk commits.

## Project-Specific PR Templates That Gate Automation

Some repos use PR templates whose fields are parsed by downstream CI to decide whether to take additional automated actions (redeploy, restart, notify). Custom PR descriptions that skip the template can silently disable that automation: the field defaults to "off" and the PR merges with no downstream effect, while the author assumes the action took place.

Before writing a custom description against an unfamiliar repo:

1. Check `.github/pull_request_template.md` and any default body the new-PR page pre-populates.
2. Identify which fields drive automation (typically a "Restart Required?" checkbox and a machine-readable metadata block at the bottom of the body).
3. Follow the template bullet under `PR Descriptions and Stats`. The machine-readable metadata block is the canonical input the pipeline parses; the visible checkbox is the fallback.

For company work repositories, see `company_projects_root/.ai-playbook/redeploy_and_restart_workflow.md` (path in `~/.ai-playbook/facts.md`) for the full mechanism: `config-repo-prod` PR template fields, the `configRedeployPipeline` Jenkins flow, Argo CD reconciliation semantics, and the failure modes (custom description silently bypassing the pipeline; manual autodeploy-misc UI returning success without committing yaml; squash-merge with a cleaned commit body stripping the template metadata).

### Warn at PR creation and at merge time

For PRs against repos with PR-metadata-driven CI (notably `config-repo-prod`), the pipeline reads the template fields from the **merge commit body**, not the PR description via API. A squash-merge with a cleaned commit body silently disables the automation even when the PR template was filled correctly. The assistant must:

1. At PR creation: when you create or recommend opening a PR against `config-repo-prod` (or any repo where the user has indicated the merge commit body drives CI), tell the user in plain text: **do not squash-merge with a cleaned commit message body**. Either use a regular merge, or in the squash-merge dialog leave the body intact so the metadata block survives.
2. At merge time: if the user signals they are about to merge such a PR ("I'll merge now", "merging this", asking for the merge URL, etc.), repeat the warning before they click. The warning is load-bearing for users who squash-merge by habit; it is not optional.

## PR Descriptions and Stats
- Include five labeled sections in every PR description: What, Why, How, Testing, and Notes for reviewers. Write What, Why, and How in plain prose, not bullet lists; keep the one-line end-to-end flow in How (for example `trigger → fetch phone → format → send`). Use simple language and avoid jargon.
- These rules apply to every `gh pr create` and to every `gh pr edit` that changes the body or title (not a `--base` retarget), including a bare "create PR" request and a PR opened from another skill.
- When the repo has a PR template (root, `docs/`, `.github/`, a `PULL_REQUEST_TEMPLATE/` directory, or a pre-populated default; with several templates, use the one the repo docs name, else ask the user), keep every template section and metadata block. `gh pr create --body` or `--body-file` does not apply the template, so read the chosen file and include its sections in the body. Put the five sections under the template's description section; if the template has none, put them above the template content. Answer each checkbox or field from the diff (for example "Database changes: No"). If a field cannot be answered from the diff, say so in Notes for reviewers; if it drives automation, ask the user before `gh pr create` and do not keep a pre-set default. When no user can answer (unattended or scheduled run), do not guess: stop before `gh pr create` and record the unanswered field or template choice for the operator.
- On a body refresh, start from the current body (`gh pr view --json body`), keep template sections, the metadata block and confirmed answers, and update only the five sections and head-bound claims.
- In Testing, state the verification actually run, or state that no verification was run. Keep additional verification details out unless asked. If any section cannot be completed honestly, say so in that section rather than omitting it.
- Keep each verification claim head-bound: it names the head it applies to, or states only what was run in the form "last run on `<short sha>`", or is omitted.
- After every push of a PR, refresh its description so claims match the new head before reporting the push done.
- Only use bullet lists for enumerated specifics (files changed, config keys added, API endpoints). Do not use bullets for the main description.
- For PR descriptions against a non-default base branch (for example stacked PRs), describe only the delta visible from that base; do not frame changes as restorations or mention work that exists only below the base branch. This delta rule limits the content of the five sections; template sections stay.
- When a user asks for PR stats, prefer concise branch-vs-base counts (for example commits plus doc/non-doc file counts) over full file-change or insertion/deletion totals unless the user explicitly asks for churn metrics.
- Never reference gitignored files (e.g. `AGENTS.md`, `CLAUDE.md`, `docs/`) in PR descriptions, commit messages, or review replies; they do not appear in the diff and cause spurious review comments. Only mention files that are tracked and visible in the PR.
- Commit messages follow coding_guidelines.md section 40: the subject leads with a compressed why after any required prefix; when the subject cannot carry the reason, the body opens with the short why.
- **Title stays in sync with scope:** when you push commits or edit the body of an open PR and the change set is no longer what the current title claims (added regions, modules, or deliverables; narrowed scope; retitled ticket), run `gh pr edit <n> --title "..."` in the same turn as the body/files update. Readers judge the PR from the title first; a stale title after a body refresh looks unfinished.

## PR size policy
Resolve the target repository's applicable company and repository guidance before reading its facts settings or using the portable fallback. Apply every applicable restriction even when facts omit a numeric value; when guidance differs, keep the stricter constraints. Facts may refine a rule only when they do not weaken it. Preserve each source's boundary inclusivity and exception prerequisites, and never self-authorize an exception.

The optional facts keys are `pr_size_target_lines` (positive integer), `pr_size_hard_max_lines` (positive integer or absent), and `pr_size_exclude_paths` (path classifications or patterns). The effective normal target is the strictest of 450 changed production lines, the configured target, and the applicable policy target. For exclusions, exclude a path only when applicable guidance permits it; facts may narrow the excluded set but cannot add exclusions that weaken guidance. When sources disagree on a path classification, resolve it rather than assuming the path is excluded. Use the strictest applicable maximum, and never let facts raise a maximum set by guidance. Without configured exclusions, exclude tests and documentation. A hard maximum exists only when applicable guidance or facts defines one. When no applicable guidance exists, use facts and the portable fallback. If applicable guidance exists but its required input is missing, contradictory, or too ambiguous to classify a changed path, resolve it before creating a PR rather than assuming an unrestricted fallback.

Measure additions plus deletions in the final tree diff against the caller-supplied PR base, counting only paths included by the resolved classifications. Do not measure from trunk when the PR targets a stacked predecessor. Apply one disposition to each measured slice:

- At or below the normal target: proceed with the ordinary PR description.
- Above the normal target: split further where clean boundaries exist, or explain in Notes for reviewers why the slice cannot be split and meet any policy rationale or exception requirements.
- Above a defined hard maximum: split before creating the PR.

The portable fallback is a 450-line normal target excluding tests and documentation, with no hard maximum. Do not put organization-specific values or path classifications in shared skill text.

## PR Chunk Splitting
When asked to split a branch diff against a base branch (for example `master`) into multiple PRs:

### Sizing Rules
- Apply the PR size policy above to every chunk; do not use file counts or even distribution as a proxy for review size.
- Documentation-only files should be assigned to the chunk that owns the behavior they document. A documentation-only first or last PR is allowed when it has disjoint file ownership and an honest description; preserve ordinary review and validation duties.

### Grouping Rules
- Each chunk must have a single clear change reason (feature addition, refactor, infra/config, dependency upgrade, etc.).
- Minimize file overlap between chunks; no file should appear in two chunks.
- Identify "ride-along" changes (infrastructure, refactoring, dependency upgrades not tied to a specific feature) and group them into their own dedicated chunk.
- When a core feature set cannot be split cleanly within the hard maximum, reduce or restructure its scope before creating a PR.

### Output Format
When presenting a split plan:
1. List each chunk with: chunk number, change reason, measured changed lines, policy disposition, and file list.
2. If chunks form a dependency order (stacked PRs targeting each other rather than the base), state the recommended merge order explicitly.
3. Flag any files that could reasonably fit in multiple chunks and explain the placement choice.

## PR Branch Creation
When the user asks to actually create the PR branches (not just plan them):

### Pre-flight Checklist
- Run `git diff --name-only <base>...<work>` and build a complete file inventory. Every file, including `README.md` and other root-level tracked files, must be assigned to exactly one chunk. Do not skip files simply because they are documentation or because the plan omitted them.
- Identify deleted files separately: `git diff --diff-filter=D --name-only <base>...<work>`. `git checkout <branch> -- <files>` aborts on the first deleted file and silently skips all remaining files in the list; deleted files must be staged via `git rm` in a separate step.
- Check for compile-time dependencies between chunks: if a file in chunk N+1 references types generated from a file in chunk N+1's plan but that generator lives in chunk N, move the generator to chunk N. Verify this by running the project's compile command after checking out each chunk's files.
- Verify GitHub CLI authentication before starting: `gh auth status`. If not authenticated, surface this immediately rather than discovering it at PR creation time.

### Execution Steps (per chunk)
1. Create the branch from its base (`git checkout -b <branch> <base>`).
2. Check out non-deleted files: `git checkout <work> -- <file1> <file2> ...`.
3. Stage deleted files: `git rm <deleted-file>` for each file deleted in the work branch.
4. Compile: run the project's compile command. Fix dependency issues before proceeding.
5. Run fast unit tests to validate.
6. Commit and push.

### Completion Gate
- All K PR branches must be pushed AND all K GitHub PRs must be created before the task is reported complete.
- After creating PRs, verify `git diff <base>...<work> -- .` shows no remaining unaccounted files.

## Integration Points

### With `execute-plan-stack`

The stack executor owns serial task order, predecessor bases, evidence-to-head verification, and advancement. It delegates PR creation and verification mechanics here, after applying this skill's project-scope and authorization gate.


### With `update-stacked-branches`
Owns refreshing an open stacked chain when trunk advances. During that restack it owns PR base retarget (`gh pr edit --base`). This skill keeps post-squash-merge `rebase --onto`, one-off `-squashed` branch creation, and other PR admin. See `../update-stacked-branches/SKILL.md`.

### With `receiving-review`
Consumer of the shared GitHub PR operations for passive review feedback: complete thread and reply inventory, `verify_thread_attachment`, reply/resolution mechanics, and the deletion rules this skill owns. This skill references `receiving-review`'s "Misplaced reply correction" protocol as the only sanctioned delete-and-repost path for the agent's own misplaced inline-thread reply. See `../receiving-review/SKILL.md`.

### With `doing-code-review`
Consumer of the shared GitHub PR operations for active review: its review flow inherits the Project-scope and remote-operation gate. It owns orchestration and captured-baseline lifecycle; this skill supplies the PR OID and digest capture/recheck procedure before worker launch and at each posting call.
