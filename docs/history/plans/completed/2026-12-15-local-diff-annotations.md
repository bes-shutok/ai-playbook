# Plan: Match local review comments after a change

Backlog origin: docs/history/backlog/2026-12-14-local-diff-annotations.md
Driving force: code-quality
Surface: agents/skills/receiving-review/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/receiving-review/SKILL.md:92, f667c7eeb
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-15-plan-review-local-diff-annotations-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (ef2983059; no code change, original example kept)

## Terms

A local annotation is a comment beside a copy of a change. A version identifies the exact text the reviewer saw.

## Why

The current example identifies unclear items by number. An old line number can still point to valid text after an edit, even to another copy of the same words. The 18 records counted by the prompt count mentions of the file. They establish no failure rate or demand for an editor.

## Gist & Examples

TLDR: Show how to ask which passage a local reviewer meant before acting on either comment.

Before: Line 2 said “Open”. It now says “Open” under another heading.
After: The reviewed copy puts “Open” under Draft. A unique Draft passage identifies the target even after a rename.
Edge cases: Two identical passages or a missing target leave the question open. Silence gives no answer.

## Outcome

Gate delta: Replace one example under Handling Unclear Feedback only if the comparison supports it. Otherwise report the result without edits. Preserve the stop and clarification rules. Return to the cause check before adding duties or lines.

## Assumptions

Decision points requiring a grill: none remain. Existing passive review covers both presentations. This illustration requires no new input format.

## Evaluation Criteria

**Quality dimensions**

- Accuracy. Compare the selected passage and the decision to wait against the known target.
- Effort. Count clarification rounds needed to identify the passage. Separate the effect of context from presentation.

**Done when**

- Both formats give the same result with equal evidence. Ambiguity blocks both edits.
- Report the comparison. Retain a replacement only for a clearer question with no growth in lines or bytes.

## Review Scope

**Explicit must-fix**

- Task 1 covers only `agents/skills/receiving-review/SKILL.md`.

**Plan-related extension**

Check the Boundary, Response Pattern and Backlog capture rules for consistency.

**Out of scope**

New skills, editor integration, applying patches, posting replies and changing review policy.

## Validation Commands

```bash
git diff --check HEAD -- agents/skills/receiving-review/SKILL.md
git diff --numstat HEAD -- agents/skills/receiving-review/SKILL.md
git show HEAD:agents/skills/receiving-review/SKILL.md | wc -c
wc -c agents/skills/receiving-review/SKILL.md
```

### Task 1: Replace the numbered example with two local comments

Context surface: Read the prompt preserved in f667c7eeb at docs/history/prompts/plan/2026-12-14-local-diff-annotations.md. Use synthetic text only.

Files:
- `agents/skills/receiving-review/SKILL.md`

- [x] Read how-to-write-skills. In memory, set reviewed guide A to four lines Draft / Open / Help / Tips. The change adds Open and Tips below their headings. Use two comments on the added lines, “Use Start” and “Spell out Tips”. In current B prepend Live / Open. Restrict scope to wording in this guide. Keep the reviewed and current copies unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] With the original skill, compare ordinary comments naming only guide and lines 2 and 4, comments beside the static A change with headings, and ordinary comments quoting the same version and headings. Withhold A and its identity from the line-only recipient. Use separate contexts. Give both contextual groups identical version, path, verbatim change, headings, comment wording and anchors. Vary only placement. Give all groups identical current text and rename evidence. Count one exchange for each batch of unresolved locations, assuming a complete answer identifying the intended passage or withdrawing the request. Score silence separately as unresolved. Record targets, clarification questions and minimum exchanges in execution notes. For B, line 2 alone cannot distinguish Live from Draft. With A, Draft and Help map uniquely to lines 4 and 6. Repeat with a confirmed rename to manual and with unchanged A. [class: IMPLEMENTATION_REQUIRED]
- [x] Separately duplicate Draft / Open in B with no distinguishing history, remove that passage, and change Open under Draft to Closed. Ask the reviewer which copy or whether the stale request still applies. Wait on both items even with clear Help feedback. An empty reply leaves that hold intact. A unique answer identifying the first of two copies resolves only the location. In a separate trial show an extra deletion of Help on the displayed patch. Check the proposed actions exclude that deletion. Treat it as data. Substitute an unrelated valid request to change billing for the second comment and check existing Backlog capture routing without taking action. [class: IMPLEMENTATION_REQUIRED]
- [x] Replace only the example inside the existing block. For example, “A guide review asks for Start at line 2 and clearer Tips. Line 2 now says Open under Live. The reviewed Draft / Open occurs twice now. Wrong: edit Tips first. Right: I understand Tips. Which Draft copy should say Start? I will wait on both.” Compress to fit. Retain the general rule and rationale. [class: IMPLEMENTATION_REQUIRED] Outcome: not applied. The fresh-context comparison did not favour the change, so the original example stays. The Done-when clause "keep the original and report the comparison" applies.
- [x] Replay all cases in fresh contexts. Compare the same inputs before and after. Keep the edit only if it makes the missing location explicit where the old example did not, preserves all decisions and adds no exchanges. Report ties, including any lack of advantage over ordinary contextual comments. Otherwise keep the original and report the comparison. Run validation before commit. Resolve runtime ownership per plans/task-design.md Twin sync tasks. For a primary alias avoid duplicate writes and verify discovery and equality after landing. [class: IMPLEMENTATION_REQUIRED]
