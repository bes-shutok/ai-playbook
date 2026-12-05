# Plan: Twin Sync Tasks Resolve the Twin's Real Path Before Writing

Backlog origin: docs/history/backlog/2026-12-05-symlinked-twin-sync-task-writes-primary-checkout.md
Driving force: simplicity
Surface: agents/skills/plans/task-design.md, agents/skills/plans/SKILL.md, agents/skills/execute-plan/worktree-first.md, agents/skills/execute-plan/implementation-loop.md, docs/maintenance/lessons/family-d.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-05-symlinked-twin-sync-task-writes-primary-checkout.md, docs/maintenance/lessons/family-d.md:1980, docs/history/plans/completed/2026-12-04-skill-gate-zcode-host-adapter.md, 73794ed3c
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-symlinked-twin-sync-task-writes-primary-checkout-r*.md (the highest rN is authoritative, including any residual-findings list; `<slug>` is the plan file name without its date prefix, in lowercase)
Execution budget: 1h total, largest task 0.5h
Executed: yes (7be26575271e682649976afef40e8fafbfbfa4ea)

## Terms

- Runtime twin: a copy of a skill directory outside the repository that an agent loads at run time.
- Aliased twin: a runtime twin whose path resolves through a symlink into the primary checkout.
- Real-copy twin: a runtime twin that is a real directory copy, not a symlink.
- Twin sync task: a plan task that copies landed skill bytes into the runtime twin.
- Pre-landing write: the twin sync task's copy step that runs before the run's landing.
- Dirt classification sentence: the after-the-fact adjudication text that reads equal-bytes dirt as a sanctioned sync (worktree-first.md step 4; implementation-loop.md step 3).

## Why

A sanctioned twin sync task copied skill bytes through `~/.agents/skills`, a symlink into the primary checkout, and the operator read the resulting tracked dirt as an uncommitted skill change. Lesson 530 classified such dirt after the write, and the write recurred on 2026-12-05. The fix belongs at the authoring source: a twin sync task must resolve the twin's real path before it prescribes or performs the write.

## Gist & Examples

TLDR: Twin sync tasks resolve the twin's real path before writing; an aliased twin gets post-landing verification instead of a pre-landing write, and the after-the-fact dirt classification retires, because prevention is simpler than adjudication.

**Before (today):** A plan lands a skill-text change and its twin sync task copies the bytes to `~/.agents/skills`, calling the twin "outside the repo". On this host that path is a symlink into the primary checkout, so the copy lands as tracked dirt beside the run. The operator reads uncommitted skill changes and must ask what they are. The two after-the-fact classification sentences (worktree-first.md step 4; implementation-loop.md step 3) adjudicate the mess only after it exists. Seen 41 times on the plans surface at the origin row's computation (the instrument re-run on 2026-12-05 returned 42); last seen 2026-12-05.

**After (this plan):** The plans skill requires every twin sync task to resolve the twin's real path first. When the real path lies inside the primary checkout, the task writes nothing before the landing: the landing to the default branch already carries the bytes to the aliased twin, and the task only verifies the twin with `cmp` after the landing. A real-copy twin keeps its sanctioned sync write. The two classification sentences retire because the prevention removes their population.

Edge cases: a symlink that resolves outside the primary checkout keeps the write (a real twin location); a broken link performs no write and the task reports the unresolvable target instead of writing blindly.

## Outcome

Plan authoring prevents twin sync writes from landing as primary-checkout dirt by resolving the twin's real path before the write.

- Twin sync tasks aimed at aliased twins prescribe no pre-landing write; the landing carries the bytes and the task verifies with `cmp` after it.
- The two after-the-fact dirt classification sentences no longer exist; the authoring duty removes the population for new plans.
- A real-copy twin keeps its sanctioned sync write unchanged.
- Lesson 530 matches the post-retirement world: narrowed where it asserts the sanction, or confirmed accurate with recorded evidence.

Gate delta: one prose authoring requirement added (plans task-design.md twin sync duty sentence); two prose classification sentences retired (worktree-first.md step 4 span, implementation-loop.md step 3 span); net prose requirements minus one; no refusal classes, hard gates, fences, protocol layers, or schema fields added or removed; the byte budget is paid by the retirements plus tightening in the same files.

Follow-up disposition: the Task 3 decision closes with either the narrowing edit or the recorded no-narrowing evidence; no other leads; an unrelated finding routes to receiving-review Backlog capture, never into this plan.

## Assumptions

- assume the duty sentence home is `agents/skills/plans/task-design.md`; basis: it owns task-shaping guidance (plans SKILL.md dispatch entry), and no plans-surface file mentions twin sync (grep 2026-12-05).
- assume an aliased twin receives landed bytes automatically on a default-branch landing; basis: `~/.agents/skills` resolves to the primary checkout's `agents/skills` (symlink listing 2026-12-05).
- assume lesson 530 lives at `docs/maintenance/development_lessons.md:570` (ledger line) and `docs/maintenance/lessons/family-d.md:1980` (family text); basis: read 2026-12-05.

Decision points requiring a grill: duty-sentence home = task-design.md (source evidence, 2026-12-05, Task 1); lesson 530 narrowing decided in-task from the full family text with recorded evidence (entry Prompt, 2026-12-05, Task 3)

## Standing constraints

- Byte budget: every added skill-text line is paid by deletions or tightening in the same change; the byte-budget gate (`--check`) exits 0 at each task boundary, and the run record's byte accounting (deleted bytes versus added bytes) witnesses the at-or-below-zero net, which the gate's per-file caps do not compute.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the duty sentence names the exact rule (resolve the real path; an aliased twin takes no pre-landing write plus a post-landing `cmp`; a real-copy twin keeps the write) and matches the witnessed failure mode.
- simplicity: net skill-text bytes at or below zero across the change; both classification spans fully removed with no stubs left.
- maintainability: the duty sentence sits beside the task-shaping guidance it extends; no retirement span wording survives duplicated elsewhere.

**Done when:**
- `grep -n "real path" agents/skills/plans/task-design.md` shows the twin sync duty in the task-shaping guidance.
- Both retirement spans are absent: the "attributed copy" classification text no longer appears in worktree-first.md or implementation-loop.md.
- The kept sentences survive: "dirty-path refusal" greps to 1 in worktree-first.md, and "stays rooted in the placement root" greps to 1 in implementation-loop.md.
- `bash scripts/check-no-em-dash.sh touched`, the public hygiene scan (`bash scripts/scan-public-hygiene.sh`), and the byte-budget gate (`python3 scripts/skill_text_budget.py --check`) each exit 0.
- Lesson 530 is either narrowed in `docs/maintenance/lessons/family-d.md` or the no-narrowing decision is recorded with quoted evidence in the run record.

**Ship when:**
- none; the change is fully repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/task-design.md` (Task 1)
- `agents/skills/execute-plan/worktree-first.md` (Task 2)
- `agents/skills/execute-plan/implementation-loop.md` (Task 2)
- `docs/maintenance/lessons/family-d.md` (Task 3)
- `docs/maintenance/development_lessons.md` (Task 3, review-only; the ledger line changes only if the narrowing retitles the lesson)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/land_squash.sh`; reason: the landing helper's dirty-path refusal is unchanged machinery.
- `agents/skills/execute-plan/worktree-first.md` adoption and transfer-in sections beyond the step 4 classification span; reason: this plan retires one sentence span, not the worktree lifecycle text.

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
grep -n "real path" agents/skills/plans/task-design.md
grep -c "attributed copy" agents/skills/execute-plan/worktree-first.md agents/skills/execute-plan/implementation-loop.md
```

### Task 1: Add the authoring-time twin sync duty to the plans task-shaping guidance

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/task-design.md`

- [x] Add one duty requirement to the task-shaping guidance: a twin sync task resolves the runtime twin's real path before it prescribes or performs the write; when the real path lies inside the primary checkout (an aliased twin), the task writes nothing before the landing, the landing carries the bytes, and the task verifies the twin with `cmp` after the landing; a real-copy twin, or a link resolving outside the primary checkout, keeps the sanctioned sync write; a broken link performs no write and reports the unresolvable target. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: `grep -n "real path" agents/skills/plans/task-design.md` matches the new duty, and the byte-budget gate reports no uncovered growth after Task 2's payments land. [class: REPOSITORY_TEST]
- [x] Commit: `feat: twin sync tasks resolve the twin real path before writing (plans task guidance)`

### Task 2: Retire the after-the-fact dirt classification sentences

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/execute-plan/implementation-loop.md`

- [x] Delete the classification span in worktree-first.md lifecycle step 4 as two sub-spans that leave the refusal sentence standing between them: the text from "A dirty primary path reached through a linked location" through "preserved through the worker phases.", and the text from "An authorized in-lock reconciliation" through "keep the existing foreign-dirt adjudication."; the sentence "The helper's dirty-path refusal still stands at landing." and the landing mechanics stay intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Delete the classification span in implementation-loop.md step 3 as two sub-spans that leave the status-check sentence standing between them: the text from "A tracked primary change already observed at the boundary" through "Preserve it through the worker phases.", and the text from "Bytes that differ, an unrelated path, or an unresolved link" through "keep the existing foreign-dirt adjudication."; the sentence "The task's own status check stays rooted in the placement root's worktree." and the record-mirror copy and `cmp` verification legs stay intact. [class: IMPLEMENTATION_REQUIRED]
- [x] Rebalance the byte budget in the same files: the two deletions pay Task 1's addition; apply tightening only where a sentence grows redundant because the classification is gone. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: both spans absent (`grep -c "attributed copy"` prints zero for both files), every stub pin prints zero (`grep -c "sanctioned in-flight sync"`, `grep -c "in-lock reconciliation"`, and `grep -c "foreign-dirt adjudication"` in worktree-first.md; `grep -c "tracked primary change already observed"` and `grep -c "foreign-dirt adjudication"` in implementation-loop.md), and both kept sentences survive (`grep -c "dirty-path refusal"` prints 1 in worktree-first.md; `grep -c "stays rooted in the placement root"` prints 1 in implementation-loop.md); the em-dash, hygiene, and byte-budget gates each exit 0. [class: REPOSITORY_TEST]
- [x] Commit: `feat: retire the after-the-fact twin sync dirt classification (prevention replaces adjudication)`

### Task 3: Align lesson 530 with the post-retirement world

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/maintenance/lessons/family-d.md`
- `docs/maintenance/development_lessons.md`

- [x] Read the full lesson 530 family text (`docs/maintenance/lessons/family-d.md`, section `## 530`); decide whether the text narrows to the real-copy case now that the aliased-twin sanction retires: when a sentence asserts the sanctioned-sync classification survives this plan, narrow that sentence to the real-copy case while the aliased-twin attribution stays in the lesson as adjudication history for plans authored before the duty lands; when the text already reads as restore adjudication history, land no edit and record the no-narrowing decision with the quoted line in the run record. Refresh the learn-class skill-gate marker before any corpus write. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: either the narrowed text sits in family-d.md with the ledger line at `docs/maintenance/development_lessons.md:570` still resolving to it, or the run record carries the quoted no-narrowing evidence. [class: REPOSITORY_TEST]
- [x] Commit: `docs: align lesson 530 with the twin sync prevention (narrowing decision)`
