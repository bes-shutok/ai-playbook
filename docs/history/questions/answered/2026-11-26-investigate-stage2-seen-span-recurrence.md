---
asked: 2026-11-26
for:
answer: "it's a clear sign that both skills have shared concerns instead of separating it to follow single SOT principle. Analyze shall we instead merge one into another or make a clean separation. Decision after the analysis (2026-11-28): Clean separation (Recommended); Complete: three consumers (Recommended)"
---
# Question: Should the investigate instructions teach the full measuring-command form that the sibling instructions already use?

## Options

1. **Copy the full command form into both copies (recommended).** The taught command becomes complete, so the first literal follow stops failing; the cost is one extra placeholder inside an agent-facing instruction line, which needs your approval under the ask-first rule.
2. **Run a wider wording pass over both instruction files first.** Every taught command would be compared against its authoritative source before anything lands; the cost is that this one-line repair waits behind a bigger review while runs keep hitting the failure.
3. **Drop the fix.** Nothing changes; the cost is that every future literal follow of the command fails once, and the agent has to rebuild the command by hand from the script.

## What happened

- 2026-11-24: the investigate instructions taught the measuring command without the required repository option, so it failed every time it was followed literally. You approved fixing that, and the fix landed on 2026-11-25 with a deliberately narrower scope: it added the missing option but left the file list inside the command text unchanged (the completed work order records that choice).
- 2026-11-25: replaying the taught command verbatim still fails once, because the measuring script also requires the file list as direct arguments, and the instructions carry the list only in the surrounding prose. The sibling instructions word the same command completely.
- 2026-11-25: a work record proposed finishing the alignment. It measured 14 touching records on the investigate instructions in 60 days, so this authoring walk's recurrence rule applied: the record is deleted and this question replaces the fix. The record and its origin report are removed in the same landing that adds this file; if you pick a fix option, both come back from git history as the fix plan's design input.

## Why it matters

Each run that follows the taught command literally loses one step to the refusal and has to read the script to rebuild the command. The count of touching records on this instruction file has climbed from 11 on 2026-11-24 to 14 today, which is why the walk asks you instead of patching the wording again.

## What I tried

- The cause pass traced the failure to how the two instruction files were aligned: each missing token was added only after it was observed failing, never by adopting the complete sibling wording as the baseline, so the next missing token surfaces on the next first follow. The fix level is cause: adopt the sibling wording as the baseline so completeness, not failure reports, governs the taught form.
- The delete option was checked: making the measuring script's file list optional would change a guard script's contract to paper over a teaching gap, while the sibling file shows the teaching fix is available and cheaper. Removing the sibling's complete wording was not considered, because nothing in it fails.
- Because the recurrence rule fired (14 touching records), this walk asks you instead of landing the fix itself.

## Examples

- Option 1: the taught line inside the command block becomes the sibling's complete form, with the surfaces written as direct arguments; replaying it verbatim succeeds on the first follow.
- Option 2: the taught line stays as it is until the wider pass lands; runs keep hitting the one-step failure in the meantime.
- Option 3: the taught line stays as it is; this question closes as declined.

## Words used

- investigate instructions: `agents/skills/investigate/SKILL.md`, the instruction file an agent follows when turning a bug report into a work order, plus its deployed twin copy.
- sibling instructions: `agents/skills/root-cause/SKILL.md`, the instruction file whose wording of the same command is already complete.
- measuring script: `scripts/cause_check.py`, the tool whose counting subcommand counts touching records and requires both a repository option and a surfaces list.
- touching records: backlog reports and plans from the last 60 days whose first lines name a surface, counted by the measuring script.
- deployed twin: the copy of the skills folder at `~/.agents/skills` that links into this repository, so both copies change together in one landing.
- recurrence rule: the authoring walk rule that asks you a question instead of landing another fix when a surface has 3 or more touching records in 60 days.
- work record: the deleted proposal file under `docs/history/prompts/plan/` that named the fix and its origin report.
- origin report: `docs/history/backlog/2026-11-25-investigate-stage2-seen-span-omits-positional-surfaces.md`, the bug report that first recorded the failure.
- cause: the fix level that changes why the failure happens (the alignment baseline), not just this one symptom.
