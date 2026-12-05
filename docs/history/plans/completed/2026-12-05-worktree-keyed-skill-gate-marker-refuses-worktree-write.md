# Plan: worktree-keyed skill-gate marker refuses worktree write

Backlog origin: docs/history/backlog/2026-12-05-worktree-keyed-skill-gate-marker-refuses-worktree-write.md
Driving force: code-quality
Surface: agents/hooks/skill-gate/README.md, agents/skills/plans/phase-0-placement.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/hooks/skill-gate/README.md:145
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-worktree-keyed-skill-gate-marker-refuses-worktree-write-r*.md (the highest rN is authoritative, including any residual-findings list; `worktree-keyed-skill-gate-marker-refuses-worktree-write` is the plan file name without its date prefix, in lowercase).
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (6d9311241)

## Terms

- Skill gate: the PreToolUse hook that refuses an edit to the lessons corpus or a plan file until the owning skill's marker exists.
- Marker: the short-lived file recording a skill invocation, keyed by project and session.
- Gate directory: the directory the runtime adapter passes to the gate core; the consult keys its marker lookup from it.
- Session workspace: the hook payload's workspace cwd; on ZCode it is the directory Bash tool calls reset to.
- Session-workspace runtime: a runtime whose adapter passes the session workspace as the gate directory and whose shell `cd` does not persist between tool calls.

## Why

The recipe and the plans skill instruct an ad-hoc-worktree session to key its marker to the worktree, but on ZCode the consult keys the session workspace, so the instructed marker never unlocks the write. The recipe already sanctions a session-keyed marker for one runtime; the same behavior needs naming for the whole class of runtimes that share its two traits.

## Gist & Examples

TLDR: the skill-gate recipe's exception clause becomes a two-trait runtime class and the plans Phase 0 marker step says the same, so the marker lands where the consult looks (driving force: code-quality).

Before (today): a plans authoring session runs in an ad-hoc worktree on ZCode, follows Phase 0 Step 0.3, and refreshes its marker with `--cwd` set to the worktree. Its first plan-file write is refused: the adapter passed the session workspace to the gate, the consult keys the workspace, and the worktree-keyed marker is invisible to it. The session recovers only by trial, hand-keying a second marker.

After (this plan): the same session reads a recipe clause that names its runtime class (adapter passes the session workspace; `cd` does not persist between tool calls; witnessed members Claude Code and ZCode). It writes its own marker keyed to the session workspace with `--cwd <session workspace>`, the consult keys the same directory, and the gated write is allowed on the first attempt. Phase 0 Step 0.3 states the same keying and no longer calls that marker a second marker for the primary checkout.

Edge cases: a runtime with only one trait (passes the workspace but persists `cd`, or the reverse) stays outside the class and keeps the write-target keying; the gate core, the adapters, and the marker grammar change nothing; Claude Code's sanctioned behavior is a named member of the class, not a narrowing of it.

## Outcome

Sanctioned corpus and plan writes in worktree sessions succeed on the first gated write on every session-workspace runtime.

- The recipe's exception clause covers the two-trait runtime class instead of one named runtime.
- Phase 0 Step 0.3 instructs the same keying and stops banning the sanctioned marker.
- No gate, adapter, or marker-grammar bytes change; both edits stay within existing lines.

Gate delta: none (no refusal class, hard gate, fence, protocol layer, schema field, or dispatch-pausing condition is added or removed; the gate code is untouched).

## Assumptions

- assume the ZCode adapter passes the session workspace as the gate directory; basis: agents/hooks/skill-gate/zcode.sh builds the core's `--cwd` from the payload workspace, and Bash cwd resets between tool calls were observed live in the authoring session of 2026-12-05.
- assume the consult keys its marker lookup from the directory it is passed; basis: the origin row's consult outputs (refusal with the worktree-keyed marker, allow after the workspace-keyed marker).
- assume the fix is recipe text only; basis: the origin row's rejected direction (adapter-side keying changes gate code and tests for a text misalignment) and the entry's lean claim.
- assume in-line replacements add no lines; basis: both edited files store paragraphs as single lines, so a within-line replacement moves no line boundary.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the prescriptive text and the observed consult behavior agree on every runtime the clause names.
- minimality: two files, in-line edits only, zero machinery bytes, zero line delta.
- verifiability: every obligation carries a fail-closed pinned check that fires on today's tree.

**Done when:**
- The exception clause names the two-trait class with Claude Code and ZCode as witnessed members.
- Phase 0 Step 0.3 carries the same class wording and its old ban sentence is gone.
- Line counts of both files equal their authoring-time counts (README 564, phase-0 35, measured 2026-12-05 at base 2fba2927a).
- phase-0-placement.md stays under its blocking cap (17005 bytes; 8722 measured at authoring, provenance scripts/skill_text_budget_caps.json row keyed agents/skills/plans/phase-0-placement.md, base 2fba2927a).
- Every pinned validation command passes against the post-task tree.

**Ship when:**
- nothing; all criteria are repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/hooks/skill-gate/README.md` (Task 1)
- `agents/skills/plans/phase-0-placement.md` (Task 2)

**Tests:**
- none; the change owns no test files.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/hooks/skill-gate/skill_gate.py` and every adapter script; reason: the prompt and the origin row keep the gate code unchanged.
- `~/.ai-playbook/scripts/skill_gate.py` (deployed copy); reason: runtime deployment, not this repository's tracked surface.

## Validation Commands

Pinned-command authoring outcomes, recorded 2026-12-05 against base 2fba2927a: the two presence pins fail today (RED-today, expected; each flips GREEN exactly when its task lands); the two forbidden sweeps fire today (each match exists once; each goes clean exactly when its task lands); `python3 scripts/skill_text_budget.py --check` exits 0 (OUTCOME: pass, 0 blocking breaches); `bash scripts/check-no-em-dash.sh touched` and `bash scripts/scan-public-hygiene.sh` pass over the plan bytes; `python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-05-worktree-keyed-skill-gate-marker-refuses-worktree-write.md` exits 0. Round 1 (focused panel, 2026-12-05) certified `ready=yes` with zero blocking; its two Low non-blocking findings fold per the D-8 watchlist rule: F1 folded here (the gate-code-untouched witness now diffs the recorded base instead of `main` and aborts on a git tool error), F2 (Step 0.3 replacement word order) recorded on the r1 record's watchlist unfixed.

```bash
REPO="$(git rev-parse --show-toplevel)"
fail() { echo "FAIL: $1" >&2; exit 1; }

# Task 1 pins: the README clause names the class (presence) and the old clause is gone (three-way sweep).
grep -F -q "Exception, session-workspace runtimes" "$REPO/agents/hooks/skill-gate/README.md" || fail "README exception clause not generalized"
rc=0; grep -F -q "Exception, Claude Code:" "$REPO/agents/hooks/skill-gate/README.md" || rc=$?
[ "$rc" -ge 2 ] && fail "tool error sweeping old README clause"
[ "$rc" -eq 0 ] && fail "stale README clause still present"

# Task 2 pins: Step 0.3 carries the class wording (presence) and the old ban sentence is gone (three-way sweep).
grep -F -q "On a session-workspace runtime" "$REPO/agents/skills/plans/phase-0-placement.md" || fail "Step 0.3 not aligned"
rc=0; grep -F -q "Never keep a second marker for the primary checkout." "$REPO/agents/skills/plans/phase-0-placement.md" || rc=$?
[ "$rc" -ge 2 ] && fail "tool error sweeping old Step 0.3 ban"
[ "$rc" -eq 0 ] && fail "stale Step 0.3 ban still present"

# Line-delta gates (zero): counts measured 2026-12-05 at base 2fba2927a; re-pin through a plan correction on drift.
[ "$(wc -l < "$REPO/agents/hooks/skill-gate/README.md")" -eq 564 ] || fail "README line count drifted from 564"
[ "$(wc -l < "$REPO/agents/skills/plans/phase-0-placement.md")" -eq 35 ] || fail "phase-0 line count drifted from 35"

# Byte-budget gate (blocking posture) and gate-code-untouched witness (base 2fba2927a re-pinned through a plan correction on drift).
( cd "$REPO" && python3 scripts/skill_text_budget.py --check ) || fail "byte-budget gate breached"
changed="$(cd "$REPO" && git diff --name-only 2fba2927a -- agents/hooks/skill-gate/)" || fail "tool error diffing gate surface"
echo "$changed" | grep -v "^agents/hooks/skill-gate/README.md$" | grep -q . && fail "gate code touched"

# Text-policy and structural gates.
( cd "$REPO" && bash scripts/check-no-em-dash.sh touched ) || fail "em dash in touched files"
( cd "$REPO" && bash scripts/scan-public-hygiene.sh ) || fail "public hygiene scan failed"
( cd "$REPO" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-05-worktree-keyed-skill-gate-marker-refuses-worktree-write.md ) || fail "pre-round readiness failed"
```

### Task 1: Generalize the README exception clause to session-workspace runtimes

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/hooks/skill-gate/README.md`

Primary class anchors:
- none; the task edits recipe prose only, no production class owns it.

- [x] Replace the span `Exception, Claude Code: the consult keys from the session cwd and a Bash \`cd\` does not persist, so a worktree authoring session writes its own marker keyed to the session cwd with \`--cwd <session cwd>\`; this is the one sanctioned case of a marker keyed away from the write target, and only for that session's own marker.` (line 145, ends at the sentence terminator and the line end) with `Exception, session-workspace runtimes: the consult keys from the session workspace on a runtime whose adapter passes the session workspace as the gate directory and whose shell \`cd\` does not persist between tool calls (witnessed members: Claude Code and ZCode), so a worktree authoring session writes its own marker keyed to the session workspace with \`--cwd <session workspace>\`; this is the one sanctioned case of a marker keyed away from the write target, and only for that session's own marker.` The replacement stays inside the existing line; no line is added or removed. [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given a worktree session on a two-trait runtime holding only a marker keyed to the session workspace, expects the gate consult keyed to the session workspace to allow a worktree-resident gated write; given a runtime outside the class (either trait absent), expects the write-target keying rule to keep applying unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 1 pins in the Validation Commands block; they are RED today and GREEN after this task. [class: REPOSITORY_TEST]
- [x] Commit: `fix: generalize the skill-gate marker exception to session-workspace runtimes`

### Task 2: Align Phase 0 Step 0.3 with the session-workspace class

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/plans/phase-0-placement.md`

Primary class anchors:
- none; the task edits skill prose only, no production class owns it.

- [x] Replace the span `In the worktree case, the session moves its working directory into the worktree before the first plan-file write. It refreshes the marker with \`--cwd\` set to that worktree. Then the consult keys the write-target derivation. Never keep a second marker for the primary checkout.` (Step 0.3, ends at the sentence terminator and the paragraph end) with `In the worktree case, the session moves its working directory into the worktree before the first plan-file write. It refreshes the marker with \`--cwd\` set to that worktree. Then the consult keys the write-target derivation. On a session-workspace runtime (the skill-gate recipe's exception class: the adapter passes the session workspace as the gate directory and a shell \`cd\` does not persist between tool calls), the consult keys the session workspace instead, so the session writes its own marker keyed to the session workspace with \`--cwd <session workspace>\`; that marker is this session's own, never a second marker for the primary checkout.` The replacement stays inside the existing line; no line is added or removed. [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given a ZCode worktree authoring session following Step 0.3, expects the instructed marker keying to equal the directory the consult uses, so the first plan-file write is allowed; given any other runtime, expects Step 0.3 to keep instructing the write-target keying unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 2 pins in the Validation Commands block; they are RED today and GREEN after this task. [class: REPOSITORY_TEST]
- [x] Commit: `fix: align Phase 0 Step 0.3 with the session-workspace marker class`
