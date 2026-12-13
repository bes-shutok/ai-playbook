# Plan: Let a Claude Code maintenance run continue past a full context

Backlog origin: docs/history/backlog/2026-12-13-context-wall-ignores-runtime-compaction.md
Driving force: efficiency
Surface: agents/skills/maintenance/claude.md, agents/skills/maintenance/decisions.md, scripts/test_quota_wall_doctrine.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/decisions.md:23
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-13-plan-review-context-wall-ignores-runtime-compaction-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (949faa7db)

## Terms

- Context wall: the maintenance loop's stop for a full context window.
- Compaction: the host replaces old conversation with a summary.
- Overlay: the per-runtime notes file of the maintenance skill, for example `claude.md`.
- Pick: one unit of work the loop takes from the queue.
- Successor: a scheduled later session that resumes the loop.
- Compaction works: the `get_usage` read for the run's own session reports `autoCompactsAtPercent`, and no compaction has failed in this session.

## Why

A Claude Code maintenance run stopped at 72 percent of context and offered to schedule a successor. That host compacts by itself and keeps the session, so the stop and the offer were wasted.

## Gist & Examples

TLDR: the Claude overlay says that context alone is no wall while automatic compaction works, so the loop stops losing time to needless successors (efficiency).

Before: at a finished pick with high context, the run records `loop-exit:context-wall` and offers a scheduled session.

After: the run writes its state to disk and takes the next pick. After a summary it re-reads that state from disk.

Unchanged: ZCode still gets a fresh session per pick. Codex keeps its own rule. Quota pauses, blocked stops and a closed app still use successors. If compaction does not work or cannot be read, Claude uses the shared wall rule.

## Outcome

Claude Code maintenance runs continue through high context in the same session.

- A finished pick on Claude no longer ends the run for context alone.
- The shared rule says where each runtime states what high context means.

Gate delta: one stop is narrowed on one runtime; no gate, check, field or exit class is added.

## Assumptions

- Claude Code compacts automatically near the limit and continues. Basis: https://code.claude.com/docs/en/how-claude-code-works and the `get_usage` field `autoCompactsAtPercent`, read on 2026-12-13.
- Operator directives D-17 and D-18 need no edit. Basis: D-18 records `loop-exit:context-wall` only when the meter alone blocks another pick. The overlay states that on Claude it does not. D-17 names strategies for ZCode and Codex and forbids none for Claude.
- Codex keeps its current rule. Basis: its host was not checked, and `agents/skills/maintenance/codex.md` already states its own behavior.
- The operator directed on 2026-12-13 that continuation options depend on the agent and its capabilities.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a reader of the two files gets one answer for Claude, ZCode and Codex when context is high.
- Simplicity: the two edited skill files gain no line. The new text extends existing paragraphs.

**Done when:**
- The Claude overlay states the continue rule, its trigger and its fallback.
- The shared wall sentence points at the overlay.
- The new test pins fail on the old text and pass on the new text.
- The landing lean check passes.

**Ship when:**
- A later long Claude maintenance run crosses a finished pick at high context and continues. No checklist item.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/claude.md` (Task 1)
- `agents/skills/maintenance/decisions.md` (Task 1)

**Tests:**
- `scripts/test_quota_wall_doctrine.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. A finding is in scope when it is causally related to this plan.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/operator-directives.md`; sealed record, see Assumptions.
- `agents/skills/maintenance/codex.md`; behavior unchanged.
- `agents/skills/maintenance/zcode-dispatch-ladder.md`; behavior unchanged.

## Validation Commands

```bash
~/.agents/venvs/ai-playbook-test/bin/python -m pytest scripts/test_quota_wall_doctrine.py -q
```

### Task 1: State what high context means on Claude Code

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/maintenance/claude.md`
- `agents/skills/maintenance/decisions.md`
- `scripts/test_quota_wall_doctrine.py`

- [x] Add failing pins to the doctrine suite, using its maintenance-policy reader for `claude` and `decisions`. The pins cover the five witnesses below and the first-paragraph sentence. Expects them to fail on the current text. [class: REPOSITORY_TEST]
- [x] Continue rule, in the `## Arm binding` paragraph of `claude.md`: given high context while compaction works, expects the run to keep state on disk and take the next pick. It records no `loop-exit:context-wall`, and arms or offers no successor for context alone. [class: IMPLEMENTATION_REQUIRED]
- [x] Same paragraph: given a summary replaced earlier conversation, expects the run to re-read operator directives, scheduler state and plan state from disk before it acts. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness, same paragraph: given `autoCompactsAtPercent` is absent or unreadable, or a compaction failed, expects the shared context-wall rule and its D-18 route. [class: IMPLEMENTATION_REQUIRED]
- [x] Same paragraph: given an execute-plan checkpoint above 85 percent while compaction works, expects automatic compaction to be the Claude operation for that rung. The run records the reading with telemetry action `shed` and does not count the checkpoint as capped. [class: IMPLEMENTATION_REQUIRED]
- [x] In the context-wall boundary sentence of `decisions.md`, add in the same line that the loaded runtime overlay says whether high context can block a pick. Given an overlay that says nothing, expects today's behavior. [class: IMPLEMENTATION_REQUIRED]
- [x] In the first paragraph of `claude.md`, say that this overlay states whether high context can block a pick, and that the D-18 arms stay unchanged. Add no line to either skill file. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation command: expects the suite to pass. [class: REPOSITORY_TEST]
- [x] Commit: `fix: let Claude maintenance runs continue past high context`

## Disposition of migrated backlog items

Former backlog path: `docs/history/backlog/2026-12-13-context-wall-ignores-runtime-compaction.md`. This plan resolved it. The backlog file is deleted in the archive commit.

No rejected rulings.

## Disposition of question file

Question file: `docs/history/questions/answered/2026-12-13-compaction-rule-on-automatic-compaction.md`. It is answered and its `for:` list is empty, so no entry is removed. The file is kept.

Resolution: lean.
Deciding commit: 949faa7db (the landed implementation commit).
