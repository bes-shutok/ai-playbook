# Plan: Explain sandbox limits before marker and reminder writes

Backlog origins (scope of record):
- docs/history/backlog/2026-12-11-skill-gate-marker-write-blocked-in-sandbox.md

Driving force: efficiency
Surface: agents/hooks/skill-gate/README.md, agents/skills/learn/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/hooks/skill-gate/README.md:119, agents/skills/learn/SKILL.md:30
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-11-plan-review-skill-gate-marker-sandbox-write-note-r*.md
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (dc40a0661fe2c1e2e0d42a183fc427ab9cf0308c pre-squash task boundary tip)

## Terms

- **Marker:** the small file the hook reads before allowing a plan or lessons write.
- **Sandbox allowlist:** the paths a restricted shell can write to.
- **Learn counter:** the temporary reminder file that the learn skill deletes before work.
- **Seen:** the number of earlier matching backlog rows and plans.
- **T1:** the recurrence trigger, met when Seen is at least three.
- **T2:** the trigger for a harness that builds the failing mechanism and then adds machinery to fix it.
- **T3:** the trigger for a fix below the deepest cause in the why chain.
- **T4:** the trigger for a cause fix that crosses the scope boundary.
- **Fix level:** the depth the fix reaches: symptom, mechanism, or cause.
- **Cause evidence:** source facts that support the proposed root cause.
- **Resolution:** the chosen path to resolve the cause.
- **Lean resolution:** a cause-level fix with no new machinery and no net growth on harness files.
- **Cause pass:** the history and evidence review used to find why the problem occurred.
- **Self-made check:** the check for whether the harness made the failure and whether the fix adds machinery.
- **Backward check:** the check that the proposed fix would prevent earlier occurrences.

## Why

The marker write and learn-counter deletion both failed in a sandbox and worked outside it. Their instructions omit that the runtime paths may be outside the sandbox allowlist.

## Gist & Examples

TLDR: Explain sandbox limits before marker and reminder writes, so a permission error does not cost another attempt.

Before: A marker write or learn-counter deletion can fail in a sandbox, then needs another call outside the sandbox.

After: The marker recipe and learn step explain the path limit before either operation and preserve fail-loud behavior.

Edge cases: Probes must confirm both path behaviors before generalizing them; agents never widen their own sandbox.

## Outcome

Readers understand why marker writes and learn-counter deletion can fail in a sandbox and how to continue safely.

- The plans and learn recipes keep using the same marker location and atomic write; the counter keeps its current path.
- The marker stays fail-loud when its directory is unwritable.
- Any allowlist change remains an operator choice.

Gate delta: none; no refusal class, hard gate, check, validator, fence, protocol layer, schema field, or dispatch-pausing condition is added or removed.

## Assumptions

- assume the hook README owns marker-path guidance and the learn skill owns counter-step guidance; basis: both are the direct instructions used by the failing operations.
- assume the default sandbox blocks the marker directory and `/tmp`; basis: the origin records failures for both paths and successful unsandboxed retries. Task 1 rechecks both before stating a general rule.
- The alternative is to move runtime state into sandbox-writable directories. That changes shared runtime paths and consumers, so keep both paths and clarify their environment requirements.

Decision points requiring a grill: none remain.

### Validated requirements

**Dictionary:** marker, sandbox allowlist, learn counter, T1, cause evidence, and lean resolution are defined in Terms.

**Goal:** explain the sandbox limits before marker and learn-counter operations.

**Driving force (declared):** efficiency.

**Gist opening line:** Explain sandbox limits before marker and reminder writes, so a permission error does not cost another attempt.

**Scope boundaries:**
- IN: clarify the marker path in the plans-class Marker WRITE RECIPE and the counter path in `agents/skills/learn/SKILL.md`.
- OUT: moving either runtime path; changing the gate or adapters; changing sandbox settings; adding a check, refusal, or permission.

**Success criterion:** before either operation, a reader knows its path may be outside the default allowlist and that the agent must not change its own sandbox.

**Key invariants:** the marker path, atomic write, race behavior, learn-counter path, and fail-loud results remain unchanged.

**Assumptions (high-confidence, not grilled):**
- assume both runtime paths are outside the default sandbox allowlist; basis: the origin records permission failures for both, then successful unsandboxed retries, to be rechecked in Task 1.
- assume the existing `claude.md` sentence is a suitable wording precedent; basis: `agents/skills/maintenance/claude.md:63` names a sandbox limit and its one-call remedy.

Decision points requiring a grill: none remain.

**Cause check and Resolution:** Seen 7 across `agents/hooks/skill-gate/README.md`, `scripts/skill_gate.py`, and `agents/skills/learn/SKILL.md`, excluding the origin row and this plan; Fix level cause; T1 yes, T2 no, T3 no, T4 no; Resolution lean, Cause evidence `agents/hooks/skill-gate/README.md:119` and `agents/skills/learn/SKILL.md:30`, Lean claim `no machinery; harness non-test lines <= 0`. Why chain: symptom, marker write and counter deletion fail in a sandbox; mechanism, both paths are outside the default allowlist and the instructions omit this; cause, the instructions do not explain this environment boundary before the operations. Self-made: yes, the harness chose both paths and instructions. Delete option: removing the marker gate loses plan and lessons invocation checks; removing the counter loses the compaction reminder.

**Cause pass:** The 2026-12-05 worktree-keyed fix corrected which project root a marker names; it did not address sandbox permissions. The 2026-11-26 learn-counter fix corrected hashing of `$PWD` but kept the counter in `/tmp`; it did not address sandbox access. Branch 1: the core mishandles filesystem errors. The origin records a visible permission error, and `scripts/skill_gate.py:590` lets directory-creation failure surface. A swallowed-error observation would support this branch; the visible failure disproves and drops it. Branch 2: the instructions already name the sandbox limit. The marker recipe covers path setup, atomicity, and fail-loud behavior but omits sandbox access; the learn goal names `/tmp` but omits the access limit. A sentence naming both access limits would support this branch; inspection found none, so drop it. The separate worktree note in `agents/skills/maintenance/claude.md:63` concerns another path. The earlier worktree-keying fix would not prevent either permission failure. Options: recommended, cause-level and lean, explain both path limits before their operations; rejected, mechanism-level, move both runtime paths and update their consumers; rejected, mechanism-deletion level, remove the marker gate and reminder counter, losing their existing protections. Backward check: the marker-only draft would not prevent the learn-counter failure; the expanded wording covers both reported operations.

**Scope extensions (grilled):** The related learn-counter witness from the origin row is included because it has the same documented root class and retry symptom. No new runtime behavior is proposed.

**Sources inspected:** not a tracker-linked request.

**Evaluation criteria:**
- Correctness: the notes distinguish environment permission failures from marker or counter implementation faults.
- Minimality: no change to the path, code, adapters, or gate behavior; no increase in harness non-test lines.
- Safety: the agent never widens its own sandbox and the fail-loud path remains.

**Done when:** Task 1's probes match the origin evidence; both instruction paths explain their sandbox limits; focused sentence, whitespace, and public-hygiene checks pass. If this environment cannot run the default-sandbox probes, stop before editing and report the evidence gap for a sandbox-capable execution environment.

**Ship when:** none; all work is repository-verifiable.

## Tasks

### Task 1: Explain the sandbox boundary for marker and reminder paths

Context surface: `## Terms`, `## Assumptions`, and this task; all shared invariants live here.

Files:
- agents/hooks/skill-gate/README.md
- agents/skills/learn/SKILL.md

Evidence:
- The recipe states the marker path, atomic write, and fail-loud behavior in one canonical section (`agents/hooks/skill-gate/README.md:119`).
- The origin records two sandbox `PermissionError` failures followed by successful unsandboxed retries (`docs/history/backlog/2026-12-11-skill-gate-marker-write-blocked-in-sandbox.md`).
- The same origin records a learn-counter deletion failure on `/tmp` and identifies it as the same root class (`docs/history/backlog/2026-12-11-skill-gate-marker-write-blocked-in-sandbox.md`).
- The learn goal deletes the counter at `agents/skills/learn/SKILL.md:30`.
- A separate sandbox note names a one-call remedy in `agents/skills/maintenance/claude.md:63`.
- The completed worktree-keying plan addressed project identity, not write permission (`docs/history/plans/completed/2026-12-05-worktree-keyed-skill-gate-marker-refuses-worktree-write.md`).

- [x] Before editing either instruction file, try creating and removing unique throwaway files in the marker directory and `/tmp`, once in the default sandbox and once outside it. If this environment cannot run inside a default sandbox, report the probes unavailable and do not claim a general rule. If observed results differ from the origin, stop and resolve the discrepancy. [class: REPOSITORY_TEST]
- [x] Clarify the marker-path sandbox limit in the existing plans-class recipe and the learn-counter limit beside Goal step 2. State that only the operator can change sandbox access and the agent never widens its own sandbox. Preserve the marker missing-directory, atomic-write, race, and fail-loud behavior, plus the counter path and reminder purpose. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep both edited files' line counts unchanged or lower; retain unrelated recipe and learn guidance. [class: IMPLEMENTATION_REQUIRED]
- [x] Run changed-file sentence checks, `bash scripts/check-no-em-dash.sh added-lines --base 43b0cf52e38d6bb22942c6fd4c7bbe0fec72e6a8`, `bash scripts/scan-public-hygiene.sh --files agents/hooks/skill-gate/README.md agents/skills/learn/SKILL.md`, and `git diff --check`. [class: REPOSITORY_TEST]
- [x] Commit both instruction edits together. [class: IMPLEMENTATION_REQUIRED]

## Evaluation Criteria

**Quality dimensions:**
- Correctness: readers understand both sandbox limits before the operations.
- Safety: only the operator can change sandbox access; the fail-loud contract remains.
- Maintainability: clarifications replace existing text without adding a gate or growing line counts.

**Done when:** both path probes match the origin evidence, both instruction clarifications are present, and the task checks pass. If the probes cannot run in the default sandbox, stop before editing and report that the origin scenario remains unverified.

**Ship when:** none.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Instruction files:**
- `agents/hooks/skill-gate/README.md` (Task 1)
- `agents/skills/learn/SKILL.md` (Task 1)

**Tests:**
- none; the plan changes no test file.

**Plan-related extension:** implementation and review may change files not listed above when a finding directly implements Task 1, repairs a regression it introduces, or keeps the marker recipe accurate. Drop weak or speculative links with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/skill_gate.py` and every adapter; the plan keeps marker behavior and runtime wiring unchanged.
- sandbox configuration; only the operator may change it.

## Validation Commands

- The Task 1 throwaway probes establish both path behaviors before the instructions make a general statement.
- `bash scripts/check-no-em-dash.sh added-lines --base 43b0cf52e38d6bb22942c6fd4c7bbe0fec72e6a8` checks new punctuation against the plan base.
- `bash scripts/scan-public-hygiene.sh --files agents/hooks/skill-gate/README.md agents/skills/learn/SKILL.md` checks both changed instruction files.
- `python3 scripts/check_sentence_length.py agents/hooks/skill-gate/README.md agents/skills/learn/SKILL.md` checks prose in both edited instruction files.
- `git diff --check` checks the final patch.


## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-11-skill-gate-marker-write-blocked-in-sandbox.md`: completed by this plan; deleted in the archive commit.

## Disposition of question file

None; no question file under `docs/history/questions/` names this plan or its origin. Resolution: lean. Deciding commit: this run's archive landing on 2026-12-12.
