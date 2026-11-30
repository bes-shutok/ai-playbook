---
asked: 2026-12-01
for:
  - docs/history/backlog/2026-11-26-plans-dispatch-enumerates-removed-freeze-procedure.md
answer: "ok"
---

# Question: Should the plans router's Phase 0 summary be completed now, and should router summaries be re-checked whenever their module changes?

## Options

1. Complete the summary now and add a one-sentence rule that every module-content edit re-checks the router's summary of that module. Recommended: it fixes both today's gap and the repeat class, at the cost of one new rule sentence you are approving.
2. Complete the summary now and accept that the same gap can reappear after a future module edit. Cost: none beyond the two added words today; risk: the same drift was already witnessed twice.
3. Keep the summary as is. Cost: the router keeps describing less than the module carries; a session deciding whether to load the module reads an incomplete list.

## What happened

On 2026-11-26 the row docs/history/backlog/2026-11-26-plans-dispatch-enumerates-removed-freeze-procedure.md captured that the plans router's Phase 0 entry (agents/skills/plans/SKILL.md, the Authoring placement setup bullet) described a "freeze and lock procedure" that agents/skills/plans/phase-0-placement.md no longer contains. That stale phrase is now gone (removed in commit 84b29bb66, cleaned in 613be75c4), but the entry still lists five of the seven content items the row's fix prescribes: it does not name the module's write-target rule (module Step 0.3) or its hard-gate paragraph.

## Why it matters

A session deciding whether to load the module reads the router's summary, not the module. An incomplete summary hides real content: today the placement hard gate (a fail-closed stand-down rule) is invisible at the router level. The same drift class was witnessed once already (the freeze phrase), so the gap tends to come back after future module edits.

## What I tried

The cause check on agents/skills/plans/SKILL.md counts 41 matching rows and plans in 60 days (trigger T1 fires). Why chain: the summary lists less than the module carries (symptom); the summary was reworded by hand without checking it against the module's own headings (mechanism); router entries are written and edited by hand, and no step re-derives the summary when the module changes (cause). Option "complete the two missing items" fixes only the symptom: it does not stop the next module edit from re-drifting the summary, so it fails the fix-level test (T3). Option "add the re-check rule" fixes the cause but adds a duty sentence, which is new machinery, so it fails the no-machinery lean test (T2) and needs your approval. Option "delete the summary" would stop the drift but breaks the router's own rule that each dispatch entry names what the module carries, so it was dropped.

## Examples

- Option 1: the entry gains the sentence "It also holds the write-target keying rule and the placement hard gate." today, and a future module edit ends with a check that the router's summary still matches.
- Option 2: the entry gains the same sentence today; after the next module edit the summary can silently fall behind again.
- Option 3: nothing changes; the hard-gate paragraph stays unnamed in the router.

## Words used

- `router`: the file `agents/skills/plans/SKILL.md`, whose dispatch entries tell a session which module file to load and what it carries.
- `module`: a skill part file such as `agents/skills/plans/phase-0-placement.md` that a dispatch entry points at.
- `dispatch entry`: one bullet in the router that names a module and lists what it contains.
- `T1`: the recurrence trigger of the root-cause skill (a surface touched 3 or more times in 60 days).
- `T2`: the trigger that fires when a fix adds machinery to the harness.
- `T3`: the trigger that fires when a fix stays above the deepest link of the why chain (a symptom fix).
- `lean test`: the root-cause skill's four checks a fix must pass to proceed without asking you.
