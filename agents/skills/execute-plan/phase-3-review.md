## Phase 3: Review / Fix Loop

**Mandatory, not optional:** All tasks `[x]` and green Phase 2 validation do **not** complete execute-plan. Phase 3 must run before Phase 4 archive unless the user **explicitly aborts** after Phase 2 with documented acceptance of skipping review (preserve tmp logs; do not run Phase 5 cleanup).

Run after all tasks are implemented and final validation passes.

**One review iteration** = Steps 3.1 -> 3.2 -> (3.3 if needed) -> 3.4 (light boundary) -> **3.5** exit check.

**Round cap with early exit and one final pass:**

| Rule | Value |
|------|-------|
| `max_review_rounds` | 3 (full-panel and focused rounds both count) |
| Early exit | A round with zero unresolved blocking findings ends the loop. If fixes preceded it, that round is the final pass. |
| At the cap | Fix the blocking findings, run **one final pass** (a fresh review of the current head), fix or drop each blocking finding it reports per **Backlog admission**, and stop. No further round. |
| Escalation | At most one escalation worker in the run. A second one stops for user direction. |
| Residuals | A blocking finding left after the final pass is written in the exit report with its consequence. The user decides whether to land. |

Track in `manifest.md`: review-round number, scope summary, escalation and re-entry counts, last fix commit, and the exit tally (fixed, dropped, backlogged).

- `launch-wave`; the launch ledger line (the Quota-wall dispatch doctrine's visibility receipt), one line per dispatch wave per worker role in `manifest.md`'s free-text lines: `launch-wave: <n> <launched|transient|usage-wall> died-at <ISO timestamp|active>`, where `<n>` is that role's 1-based launch sequence at the boundary, equal to that role's existing per-path pass number for single-role waves; a multi-role wave writes one line per role as `launch-wave: <role> <n> <launched|transient|usage-wall> died-at <ISO timestamp|active>` so the lines never collide across roles (the per-role ordinals may repeat); a refused attempt consumes no ordinal and writes no wave line, the `transient` class line being written at the retry's outcome (`died-at active` when the retry launches), and when a usage-wall probe hardens, the probe's single ledger line is written beside the `pre_restart:`/`pre_restart_paths:` pair after the probe's outcome, never a second copy of the wave's line; the ledger rides the existing per-path pass numbering so the manifest alone reconstructs every wave's outcome

- `dispatch_failed`; the typed pre-start dispatch-failure record, one line per pre-start dispatch failure in `manifest.md`'s free-text lines: `dispatch_failed: <ISO timestamp> <worker role> <reason code> pre-start`, its closed reason-code set, the two-line `pre_restart:`/`pre_restart_paths:` state pair, and the bounded-retry budget owned by the Sub-Agent Launch Rules paragraph (the Quota-wall dispatch doctrine block beside it), never restated here

**Dispatch-blocked panel fallback:** when the bounded retry budget is spent and every worker dispatch in a round is still refused by the provider, run the planned lenses inline in the parent. Record the round as a focused panel that names the dispatch block in its selection reason. The panel list in the record names only the lenses that actually ran.

**Provisional vs accepted findings:** dropped false positives do not block. Any accepted fix that changes code needs a fresh review round (or, at the cap, the final pass). A comment-only fix needs no round: the next review covers it.

### Verify-fix vs fresh review

After Step 3.3 changes code, the **next** Step 3.1 is a **fresh adversarial review**, not a confirmation pass.

| Pass type | When | Prompt framing |
|-----------|------|----------------|
| **Verify-fix** (optional, inline in address-review) | Inside Step 3.3 after fixes | Confirm each fixed finding's artifact; re-run validation commands |
| **Fresh review** (every Step 3.1) | Initial pass or post-fix targeted panel per `review-agents/review-panel-selection.md` | Current full branch diff; prior findings are context, not a filter |

A Step 3.1 launched after an accepted fix states in its worker prompt: "Prior findings are context, not a review filter; re-derive findings from a fresh read of the full diff." Do not use verification-only framing in Step 3.1 prompts. A verify-fix pass never replaces a fresh round.

### Step 3.1: Parent-orchestrated code review (default)

**Budget gate at this wave boundary:** run the Budget gate and record its decision in `manifest.md` before launching the panel. A pause decision stops the wave.

**Before launching:** read the counters from `manifest.md`. Run `review-reconciliation` first when the same root issue recurred in consecutive rounds. A second escalation stops at Step 3.5 for user direction.

**Scope summary (per round):** assemble the must-fix versus out-of-scope list from the plan's scope declarations, recorded user decisions, and the backlog items the plan cites for deferred work. Record it in `manifest.md` and pass it unchanged to every lens worker as `<SCOPE_SUMMARY>`. A round with no deferred content records an empty summary.

**Default:** the execute-plan **parent** is the `doing-code-review` orchestrator. Do **not** wrap Phase 3 in a nested sub-agent that launches its own panel.

1. Read `~/.agents/skills/doing-code-review/SKILL.md` and run it in **branch review** mode (PR mode only when the user supplied a PR URL).
2. Pick the worker set from `review-agents/review-panel-selection.md`:
   - Initial pass: per the selection file. A focused panel is allowed when all tasks are small and there is no risk signal (docs-only or test-only).
   - After fixes: blind `correctness-completeness` plus every worker that owned an accepted finding or whose area the fixes changed. The final pass uses the panel that `review-agents/review-panel-selection.md` selects for the full diff. When the Risk-signal floor triggers, it, read from the full diff, overrides the focused-panel allowance above.
   - Derive risk signals from the plan's must-fix paths and the current diff.
   - When concurrency signals exist, load premortem and concurrency inside `risk`. Do not launch persona children.
   - For plans covered by a language overlay, follow the `doing-code-review` Step 2.5 guideline evidence rules for that overlay.
3. Launch **lens worker** sub-agents in parallel, within the host launch limit, with the **Review lens worker** template from [subagent-prompts.md](subagent-prompts.md). Workers analyze. The parent writes the record.
4. Diff scope is **`git diff <BASE_BRANCH>...HEAD`** (all commits on the feature branch for this plan), not the latest commit alone. Apply the plan's **two-tier Review Scope**: findings on explicit must-fix paths are always in scope; for other paths keep findings that are plan-related or that break a contract, a safety property, or a behavior witness.
5. **Doc and skill-only plans:** when must-fix paths are Markdown, skills, or guidelines and the Validation Commands are grep or hygiene commands, the `testing` worker treats those commands as the primary evidence. Do not invent mutation tests.

**Partial panel:** if a required lens cannot start, record the launched and missing lenses in the review log. Retry within the bounded allowance. Do not synthesize its findings or call an incomplete panel clean.

**Heartbeat (before waiting on workers):** create or append `<REVIEW_LOG_PATH>` at once with Pass status `in_progress`: worker list, base and head, launch time, review round. See [agent-logs.md](agent-logs.md) Heartbeat.

**Timeout:** wall-clock from Step 3.1 start. If **20 minutes** pass without both a non-empty record at `{reviews_dir}/...-code-review-r<N>.md` and a non-empty `<REVIEW_LOG_PATH>`, stop the stalled worker, keep its log, and relaunch a focused panel or recover inline. Do not ask for routine restart confirmation.

**Mutator failure-mode matrix (in the record):** list every new or changed public mutating API on must-fix paths, with a failure-mode check for each. For doc or skill-only plans write `N/A: no mutating APIs in this plan`.

Review output: `{reviews_dir}/YYYY-MM-DD-<plan-slug>-code-review-r<N>.md` (increment `N` each round; `-code-review-r` keeps it apart from the plan reviews at `…-plan-review-r<N>.md`). It is a plain Markdown record per `review-staging`. Write it before you cite its path anywhere. In a round that dispatched lens workers, the record is synthesized only from those workers' authoritative returned JSON; interim or chat-level verdicts never source findings. A parent-executed fallback or recovery round records the parent's inline analysis. A return arriving after the landing adjudicates under Step 3.2 and lands as a record addendum, never by re-opening the run; a valid blocking finding owns a correction-landing vehicle (design input: `docs/history/plans/completed/2026-12-06-execute-plan-review-record-authoritative-returns.md`).

**Diff snapshots (optional):** diff files for parallel workers live only under `{tmp_dir}/execute-plan/<PLAN_SLUG>/` as `diff-r<R>.patch` and `src-diff-r<R>.patch`. Phase 5 cleanup removes them.

**Recovery only (parent cannot launch workers in parallel):** use the **Code Review (recovery)** template from [subagent-prompts.md](subagent-prompts.md). It needs a **Session handoff** block (head, commits, validation status, known run state).

**Step 3.1 verification gate (orchestrator, before Step 3.2):**

1. The record exists at the exact `{reviews_dir}/...-code-review-r<N>.md` path and is non-empty. A chat summary does not count.
2. `<REVIEW_LOG_PATH>` exists, is non-empty, and its final Pass block has Status `success` or `blocked`, never `in_progress`.
3. The record has findings with Severity, Blocking, and Triage lines, each with Comment and Analysis, and ends with the verdict line.
4. The record has `## Mutator failure-mode matrix` (or the explicit `N/A` line). An incomplete matrix means relaunch Step 3.1.
5. When concurrency signals exist, the `risk` row records `concurrency` and `premortem` as loaded lenses unless the user skipped premortem.
6. **Panel actually ran:** a full-panel pass has rows for `correctness-completeness`, `testing`, `design-simplicity`, `contract-docs`, and `risk`. A focused follow-up states why it is focused. An incomplete panel is not clean.

If a check fails, relaunch the missing workers or rewrite the record. Do **not** enter Step 3.2 or launch address-review.

### Step 3.2: Triage input (doing-code-review)

Read the record at the verified path. Count unresolved findings with `Blocking: true`.

| Finding | Action |
|---------|--------|
| `Blocking: true` and unresolved | Launch Step 3.3 (`receiving-review`) |
| `Blocking: false` | Triage by consequence. It does not block by itself. A valid one not fixed here follows `receiving-review` **Backlog capture**: a related one follows **Backlog admission**; only a not-related one becomes a durable backlog item. |

Do not use Step 3.2 counts for loop exit. They only decide whether Step 3.3 runs.

If a finding repeats a prior round and was already fixed, drop it as a duplicate.

When Step 3.2 shows no blocking findings and Step 3.3 is skipped, still route non-blocking residuals through a `receiving-review` pass (it may run inline).

A finding whose subject the round's scope summary marks out of scope is triaged as `dropped`.

**Recurrence:** group each unresolved blocking finding by root cause (see `review-reconciliation`). When the same root recurs in two consecutive rounds, or fixes regenerate findings, run `review-reconciliation` before the next panel.

### Step 3.3: Address review findings sequentially

When Step 3.2 leaves unresolved blocking findings, launch one address-review worker for the current finding set under the `receiving-review` contract. Pass the finding data, canonical affected paths, round context, and log destination. Do not fan out address workers.

Exception: the parent may fix inline the blocking findings of a round, but only when every unresolved blocking finding qualifies; otherwise the address worker handles the whole set and the parent edits nothing inline. A finding qualifies when the parent has verified it as `receiving-review` requires and it proposes a concrete change. The parent applies only that change, to text the run's base-to-head diff added. The finding must not be a recurring root under Step 3.2 Recurrence. The inline changed lines must stay within the carve-out cap of Step 1.2b, counted per Phase 3 round. This is a separate arm from the non-blocking carve-out and borrows only its number. The inline fix counts as the address pass for Step 3.4 and is never comment-only. The parent writes the round's `review-r<R>-receiving-review.log.md` itself as a terminal Pass block with `Status: success` that records the changed-line count and the validation result; when a validation fails, the parent reverts the inline edits and the address worker takes the whole set. It also sets each fixed finding to `done` in the round's review record, as step 7 of the address template requires. It keeps `receiving-review` handling for every non-blocking finding and runs the plan's Validation Commands for the touched paths. The next Step 3.1 is the fresh review (or the final pass at the cap).

Use bounded retry only after verifying the prior worker is terminal. If its status is unknown, make no edits from it and launch no duplicate. When Step 3.2 leaves no blocking findings, skip the worker and continue to Step 3.4.

### Step 3.4: Evaluate and run the light boundary

**Clear round:** a round is clear when it has no unresolved blocking finding and no code fix followed it. Drops (false positives) and deferrals do not mutate code. Backlog items, manifest updates, and notes are bookkeeping, not code changes.

| An address pass ran with accepted code fixes? | Result |
|---------------|--------|
| No | Clear when zero unresolved blocking findings and the quality bar passes |
| Yes | Not clear. The next round (or the final pass at the cap) is a fresh review. |

**Clear-round quality bar:**

1. The Mutator failure-mode matrix is complete. Each mutator row has test evidence, a finding, or `checked: yes` with a concrete pointer.
2. A round whose raw findings were all discarded as `noise`, `already-mitigated`, or `prior-review` still shows in its Analysis that the matrix was filled.
3. Required conditional risk lenses were loaded.
4. For Java/Spring, Kotlin/Spring, or Python plans, the record names the overlay guideline paths and the applied rule hints (`doing-code-review` Step 2.5).
5. The reviewed head includes the last accepted-fix commit (`git merge-base --is-ancestor <last_fix_commit> <round-head>`).
6. When the plan assigns a boundary to later work, the record lists each deferred boundary with its missing capability and owner.

Record the head SHA and panel counters in `manifest.md`.

**Launch validation (before the boundary):** for every log path this boundary reads, verify the file exists at its exact path and its final Pass block is not `in_progress`. A missing or heartbeat-only log stops the boundary.

Run the light boundary of Step 1.4 for this iteration. The parent runs it itself. The boundary's `learn` leg reads the round's preceding-step logs only:

- `<REVIEW_LOG_PATH>` from Step 3.1 (required)
- `<ADDRESS_LOG_PATH>` from Step 3.3 (only if the address worker ran or the parent applied an inline fix)

The plain commit carries this iteration's accepted fix paths and captured backlog items.

**Do not return to Step 3.5 until the light boundary completes.** Then run Step 3.5 in the same run. The boundary is an iteration checkpoint, not a terminal state.

**Boundary verification gate (before Step 3.5):**

1. The boundary's learn read preceding-step logs only.
2. The boundary returned a commit SHA, or an explicit justified `nothing to commit`.
3. `git log -1 --oneline` shows that commit when one was expected.
4. `git status` shows no unstaged files from this iteration's fix scope.

### Step 3.5: Continue or exit loop

Update `manifest.md` with `review_round`, `escalation_count`, `re_entry_count` (reset each round), and the head SHA.

| Condition | Action |
|-----------|--------|
| A round with zero unresolved blocking findings and the quality bar passed (early exit, or the final pass) | Proceed to Phase 4. Route every valid finding not fixed per `receiving-review` **Backlog capture**. List each held rule-backed finding in the exit report per `receiving-review` **Backlog admission**. Write the exit tally. |
| `review_round` reached `max_review_rounds` and the last round had blocking findings | Run Step 3.3 on them, then run one final pass (Step 3.1 on the new head). After it, triage what it reports and list each held rule-backed finding in the exit report, both per **Backlog admission**, and proceed to Phase 4 with any remaining blocking finding written in the exit report. |
| A second escalation is required | Stop. Report unresolved blocking findings and ask the user. |
| Fix-risk stop conditions met (a must-stay-blocking finding with no additive path, per `receiving-review` **Fix-risk triage when fixes regenerate findings**) | Stop. Ask the user for direction. |
| Otherwise | Return to Step 3.1 with the targeted worker set. |

Before the loop hands off, write one dated note under `{reviews_dir}` named `<date>-plan-review-<plan-slug>-exec-r<N>.md`: a plain Markdown file with the final head SHA, the paths of the run's `-code-review-r<N>` records, and the exit tally. A continue decision writes no note.

Every launch of a Step 3.1 panel increments `review_round`, except a re-entry that re-checks or re-synthesizes the same round's record without re-running workers. `review_round` starts at 0, so the initial review is round 1. A re-entry that re-runs workers within the same round advances `review_round`, increments `re_entry_count`, and continues the same `-r<N>` record as an appended pass. An uncounted re-entry still increments `re_entry_count`. When `re_entry_count` reaches 3 within a round, stop and ask the user before another re-entry.

Any stop for user direction relays outstanding returned-for-ask questions beside the other ask content.

**Budget gate:** run the Budget gate here per the Budget gate section; on a pause the run stops at this boundary.
