```toml
id = "memory-index-audit"
cadence_days = 7
kind = "audit"
```

# Recurring task: memory-index-audit lane

You are running the `recurring task memory-index-audit lane` in the repository at <REPO_ROOT> (the resolved repository root; this body runs verbatim in a fresh session with only that root). The registry consult owns this task's due-read and dispatch; this file is the run's procedure of record. The lane gives the per-project memory index a periodic reader: it measures, checks, classifies, and reports through its state record and the filing rule; those legs never rewrite the index, the lane's one sanctioned index mutation arm being the Retirement pass member below.

## Store locator

The measured store is the per-project memory directory the executing session's own runtime context names beside its loaded `MEMORY.md` index (the runtime derives the per-project path; for this repository it resolves under the user-level store, recorded in tilde form, never an absolute path in committed files or reports). The audit measures that directory's store: the `MEMORY.md` index file beside its topic files.

## Measure and check

- Load budget: the runtime loads a byte-bounded slice of the index per session (witnessed cut near 25 KB); the binding check is the whole-load witness, a fresh session's runtime context carrying the index's final line with no truncation notice, its outcome recorded in the state record; byte and line counts are proxies only; beyond the budget the runtime truncates the index and recorded state (do-not-redo markers included) can be absent from context, which is a redo risk, not noise.
- Pointer integrity: an index pointer is any line carrying a Markdown link whose target ends in `.md`, wherever the link sits in the line (the shape covers legacy multi-line blob entries too); a pointer resolves when the target topic file exists relative to `MEMORY.md`'s own directory, subdirectory targets resolving along their relative path. Report every dangling pointer in the state record.
- Report the measured values (line count, pointer count, dangling pointers, topic-file count, indexed fraction) in the state record.

## Classify

Classify unindexed topic files durable versus conversation-scoped under index-rather-than-prune: durable means the content outlives the conversation that wrote it (a do-not-redo marker, a standing preference, or project state); conversation-scoped records session or lane state and is not durable memory. A mixed note classifies by its dominant signal. In doubt, index rather than prune: a topic file in doubt gets an index pointer recommendation, never a deletion. The classification pass is bounded to the run's recorded token budget: when the unindexed set exceeds what the budget covers, classify a prefix of the directory listing in sorted order, record the covered fraction, and drain the remainder across runs.

## Retirement pass member

The lane's one sanctioned index mutation arm. It fires only when the measured index byte count exceeds the 20,000-byte proxy target (headroom below the 25,166-byte witnessed cut; the whole-load witness stays the binding budget check, byte count only the trigger). It retires only terminal records: a completed-run record (landed, executed, or fired with its outcome recorded on disk or in the fire ledger) or a superseded record whose successor already carries the durable signal. It never retires a live marker (a pending re-arm or pending dispatch record, a paused run, an in-flight claim, any pending-carrier line) or conversation-scoped lane state; in-doubt entries stay (index-rather-than-prune). At most one pass per run.

- Drop precondition: an index line carrying a live do-not-redo marker drops only when the marker's durable signal keeps a reachable home (the successor or per-mandate summary line, the surviving index, or a git-tracked durable surface, per the convention paragraph's Live-marker refusal rule in `agents/skills/maintenance/zcode-context-audit.md` and the Survival audit below); a signal surviving only in the untracked topic file fails the audit and the row refuses.
- Mechanics: the fold retires the oldest eligible rows first and stops once the post-pass measurement reads at or under the 20,000-byte proxy target; when every eligible row retires and the target is still unmet, the run records the residual in the state record and the Filing rule carries the follow-up; the run is not classified failed by the unmet target alone. Every per-row disposition is recorded in the run's state record.
- Survival audit: name each touched marker's reachable home (the surviving index or a git-tracked durable surface) for every do-not-redo marker whose index line the pass retired or rewrote and every marker in a topic file newly unindexed by that retirement or rewrite; a marker with no reachable home fails the audit and is reported in the lane state record.
- Rollback posture: before any mutation, copy the memory index file into a dated sibling backup directory outside the loaded memory directory and verify the backup matches the source by digest, halting before any store mutation when the copy is unreadable or fails the digest check; a post-abort restore is never applied blindly over a drifted-forward index.
- Index-write drift check: before each index write, re-read the index and compare it against the prepared read; on the first drift, re-derive and retry once; on the second drift, abort the pass for this run, record fold not applied with the landed-write count in the lane state record, and defer any re-attempt to the next scheduled run (routing repeated drift aborts to `## Filing rule`).
- Post-write verification: after each index replace, re-read and confirm the written content is exactly present, reporting any unaccounted tail beyond its byte length; on a mismatch abort further mutations, restore lost lines from the pre-write read or record a reconciliation line, and report in the lane state record.
- Atomic store writes: every index write uses the temp-file-plus-atomic-replace shape `## State record` prescribes below. Any mid-run abort or status update to the lane state record uses the same atomic replace as a read-modify-write off the current record that preserves the lane's scheduling fields.

## State record

Write ONE atomic state-record update per run (default path `.ai-playbook/maintenance/memory-index-audit.json`): measured values, pointer findings, classification progress, `last_run_at`, and the advanced `next_due` together, through a temp file plus atomic replace, so a death mid-run leaves either the prior record or a complete one.

## Filing rule

On an over-budget finding (or any finding needing operator decision), file the compress-and-index remediation request through the filing rule as a NEW backlog item: check the existing top-level item files first (a dated evidence line on an existing item beats a duplicate), compose per receiving-review's Backlog capture item shape, and name a lane-quiet window for the requested pass (a period in which no maintenance branch or worktree is active; other writers are handled by the index-write drift check). The row carries the operator-decision framing and never self-authorizes plan work: a consolidation pass (compress and index, then the reviewed prune) runs ad hoc only, per the operator's recorded rescope. The filed recommendation cites the retirement rule, the standing complement to the append-first convention whose home is the memory-write convention paragraph in `agents/skills/maintenance/zcode-context-audit.md`, as the standing half of the fix, so the lane's filings reference one home. Rewrite scope: no audit or remediation run rewrites the index outside the Retirement pass member or an operator-approved ad hoc consolidation run. Bulk deletion: never bulk-delete topic files. Topic-file safety: a topic file whose live do-not-redo marker a lane still depends on is deleted only inside an operator-approved consolidation run where the marker's durable signal is captured by the index or a git-tracked durable surface.

## Operator-approved consolidation run (ad hoc)

Completed (plan `docs/history/plans/completed/2026-11-02-memory-index-load-budget-consolidation.md`, `Executed: yes (fbf8c53ba4de166d40d59e8a8dd21451bba996ae)`). The archived plan retains the full one-time consolidation terms and charter record; any future ad hoc consolidation requires a fresh operator-approved filing under `## Filing rule`.

## Failure arm and caps

A failed run records a one-line `last_result`, advances `next_due` by one day through the consult's failure advance, and increments `consecutive_failures` (a completed run resets it). Caps: at most 2 sub-agents, a recorded token budget (recorded by the first completed run), idle/off-peak preferred.
