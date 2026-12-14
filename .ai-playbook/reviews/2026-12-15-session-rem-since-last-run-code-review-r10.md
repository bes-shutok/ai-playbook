# Code Review: session-rem since-last-run plan (r10)

## Metadata
- Type: Branch Review
- Date: 2026-12-15
- URL or Artifact: `docs/history/plans/2026-12-14-session-rem-since-last-run.md` (`main...HEAD`)
- Round: r10
- Panel: correctness-completeness, testing, design-simplicity, contract-docs, risk
- Findings: 4 (2 blocking)
- Source digest: a2cb97244c1bf1bea52a66767ac24b64afbe7d0234dece249b724005ae93385b
- Guideline pack: Python overlay `agents/skills/doing-code-review/python.md`; shared `~/Projects/.ai-playbook/python_guidelines.md` and `coding_guidelines.md`; `~/Projects/.ai-playbook/profile-pet.md`; repo `AGENTS.md` and `docs/AGENTS.md`. Company guidance is inapplicable; `docs/maintenance/project-guidelines.md` is absent. Exact applied sections and per-worker evidence are in `docs/tmp/execute-plan/session-rem-since-last-run/review-r10-*-early.md`.
- Base: `main` at review launch `cf7e3ed50f2633fa3399f3642759040d284c3b31`; merge base `c31502135ad6bafdff2a7e342380bb36098e3828`
- Head: `2b49d3c32210da47b75edb4c8f89a7fd5512cc03`
- Complete diff: 198182 bytes; SHA-256 `a2cb97244c1bf1bea52a66767ac24b64afbe7d0234dece249b724005ae93385b`
- Panel lenses: correctness-completeness (quality, implementation); testing; design-simplicity (architecture, simplification); contract-docs (documentation); risk (security, concurrency, premortem). No persona descendants.
- Scope summary: all explicit must-fix paths in the plan's Review Scope. Out of scope: `agents/skills/learn/` and all learn call sites (Part 2 owns them); `agents/skills/maintenance/scripts/friction_audit_quant.py` (its checkpoints already advance per run). No unrelated backlog origin applies.

## Panel

| Worker | Loaded lenses | Status | Worker log |
|---|---|---|---|
| correctness-completeness | quality, implementation | success | `docs/tmp/execute-plan/session-rem-since-last-run/review-r10-correctness-completeness-early.md` |
| testing | testing | success | `docs/tmp/execute-plan/session-rem-since-last-run/review-r10-testing-early.md` |
| design-simplicity | architecture, simplification | success | `docs/tmp/execute-plan/session-rem-since-last-run/review-r10-design-simplicity-early.md` |
| contract-docs | documentation | success | `docs/tmp/execute-plan/session-rem-since-last-run/review-r10-contract-docs-early.md` |
| risk | security, concurrency, premortem | success | `docs/tmp/execute-plan/session-rem-since-last-run/review-r10-risk-early.md` |

## Findings

### Critical
None.

### High
None.

### Medium

#### F1. Default windows ending in the same UTC second can overwrite earlier evidence
- **Severity**: Medium
- **Blocking**: true
- **Consequence**: Two default runs within one second can write the same timestamped folder while advancing the watermark, replacing the earlier window's evidence.
- **Anchor**: `agents/skills/session-rem/scripts/session_digest.py:1376`, `1732`, `2248`, `2323`; `agents/skills/session-rem/tests/test_session_digest.py` default-window cases.
- **Workers**: risk (`security`, `concurrency`, `premortem`)
- **Triage**: accepted; fixed by flooring default run time to UTC seconds and adding a sequential-run regression test.

#### Comment (posted as-is when approved)
Keep default window boundaries at the folder stem's second precision. Add a regression test that runs twice in one second and proves the second call cannot replace the first folder or advance the watermark.

#### Analysis (not posted)
`_utc_now()` preserves microseconds, watermark serialization preserves them, and `window_stem()` truncates to seconds. A short configured interval can produce separate nonempty windows with the same folder name; `_replace_files` then replaces the first digest while the watermark advances. Flooring the default clock to seconds makes a second call in that second an empty window; the next nonempty end has a different stem. This preserves existing folder names and avoids a new naming or coordination scheme. Fixed after review in the r10 fix commit.

#### F2. Consumer filing interval is not protected from a digest rewrite
- **Severity**: Medium
- **Blocking**: true
- **Consequence**: A later default run can rewrite a day folder while the skill is reading or filing it, allowing mixed evidence or a marker to certify newer content than the summary.
- **Anchor**: `agents/skills/session-rem/SKILL.md:67-103`; `agents/skills/session-rem/scripts/session_digest.py:1443-1475`, `1739-1745`, `2323-2365`.
- **Workers**: risk (`security`, `concurrency`, `premortem`)
- **Triage**: accepted; addressed by F1's second-precision default boundary. The watermark prevents a later default run in the same second from replacing a folder, and any later nonempty run receives a distinct end stem.

#### Comment (posted as-is when approved)
Prevent a later default run from replacing the folder during the skill's read-and-file interval, or bind consolidation to an immutable folder generation.

#### Analysis (not posted)
The reader releases its output lock before the skill reads and marks the written folder. A default writer starting after release reads the advanced watermark and writes a later window, but second-precision stems let a same-second end collide with the prior folder. Fixing F1 at the accepted folder precision removes that replacement path without extending a process lock across interactive filing or adding generation state. Fixed by the F1 change and verified by the sequential-window regression test.

### Low

#### F3. Empty folders cannot reach a consolidated state
- **Severity**: Low
- **Blocking**: false
- **Consequence**: A valid folder with no sessions is repeatedly selected because no summary is appropriate but the empty marker is never written.
- **Anchor**: `agents/skills/session-rem/SKILL.md:67`, `103`, `146`.
- **Workers**: contract-docs
- **Triage**: accepted; clarify that valid, complete empty coverage is successful processing: file nothing and write the marker; incomplete or failed coverage remains unmarked.

#### Comment (posted as-is when approved)
If valid coverage confirms that an empty window has no sessions and no unreadable or skipped data, file no summary but write its consolidated marker. Keep incomplete coverage unmarked for retry.

#### Analysis (not posted)
The Gather and Consolidate procedures require a summary before writing the marker, while the empty-window rule says no summary is created. Such a folder remains eligible forever. The successful-empty case needs an explicit marker path; failed or incomplete coverage must still retry.

#### F4. Failed scheduler updates omit the atomic-write requirement
- **Severity**: Low
- **Blocking**: false
- **Consequence**: Failure handling can leave a partial recurring-task state update even though the successful path requires atomic replacement.
- **Anchor**: `docs/maintenance/recurring-tasks/session-rem.md:25-31`.
- **Workers**: contract-docs
- **Triage**: accepted; state that failed or held updates use the same atomic read-modify-write discipline.

#### Comment (posted as-is when approved)
State that failure and held-run updates use the same atomic replacement/read-modify-write discipline as success, while preserving the explicit ownership of task fields and registry-owned `next_due`.

#### Analysis (not posted)
The successful path explicitly promises an atomic update, but the failure path only lists `last_result` and `consecutive_failures`. A failure during that update could leave a partial record. The failure path should name the same atomic discipline without changing which component owns `next_due`.

## Mutator failure-mode matrix

| Mutating entry point | Miss / wrong-status / stale-id | Concurrent overlap | Evidence |
|---|---|---|---|
| `digest --since-last-run` | same-second default end could replace a prior folder (F1) | lock refuses an active reader/writer; consumer interval race (F2) closed by distinct default end stems | F1 regression test; F2 analysis |
| `digest --start/--end` | output-root and folder behavior reviewed; no additional finding | output-root lock refusal covered; skill manual runs use fresh span roots | manual digest and lock tests |
| `distill` | output-root safety reviewed; no additional finding | shared output-root lock covers daily reads and monthly writes | distill contention test |

## Summary
The full branch diff received the required five-lens panel. Correctness-completeness, testing, and design-simplicity were clean. Contract-docs found two Low plan-related gaps in empty-folder consolidation and atomic failed-state updates. Risk found two Medium blocking races: same-second folder collisions and a consumer filing interval exposed to replacement. The same-second precision fix addresses both without extending the lock or adding generation machinery. All findings are fixed in the r10 fix commit; the source digest remains bound to the reviewed pre-fix head. Since source and test changes followed the panel, Phase 3 remains open pending a fresh full-diff review.

Finding-class note: `unbalanced-operative-text` — `agents/skills/session-rem/SKILL.md` grew by 878 bytes with no same-change deletion; the skill-text budget gate reports no blocking cap breach (its ratchet rows are advisory).
Verdict: ready=no
