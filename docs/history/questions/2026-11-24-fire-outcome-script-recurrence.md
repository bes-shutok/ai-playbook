---
asked: 2026-11-24
for:
  - docs/history/backlog/2026-11-06-fire-outcomes-pin-and-guard-accuracy.md
  - docs/history/backlog/2026-11-06-fire-outcomes-robustness-residuals.md
  - docs/history/backlog/2026-11-14-post-fire-verification-arm-zero-executions.md
  - docs/history/backlog/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
  - docs/history/backlog/2026-11-20-census-robustness-follow-ups.md
  - docs/history/backlog/2026-11-21-fire-outcome-review-residuals.md
answer: "Fix now + 30-day redesign trigger (2026-11-25, interactive): the pending targeted fix - the keyed read separates a still-running carrier from a truly missing record before any lost-run verdict, and the shared cross-record session link is demoted to ambiguous - is approved to land as a plan; the declined 2026-11-24 entry and origin row return from git history as its design input. The 30-day trigger is approved with it: a seventh defect row on scripts/maintenance_fire_outcomes.py landing within 30 days of the fix starts the read-layer redesign without a new question. Answered interactively 2026-11-25."
---
# Question: Should the fire-outcome reporting script get another targeted fix now, a read-layer redesign first, or a freeze on new fix work?

## Options

1. **Approve the pending targeted fix with a 30-day redesign trigger (recommended).** The fix
   separates a still-running carrier from a truly missing record before any lost-run note is
   written, demotes a session link shared across automation records to ambiguous, and ships with
   focused tests; if another defect row on this script lands within 30 days of the fix, the
   read-layer redesign starts without a new question. Why recommended: it closes the witnessed
   defect now with the smallest change, and the trigger converts the next recurrence into the
   redesign instead of a seventh piecemeal fix. Cost: the script stays a patchwork until either a
   quiet period or the next defect settles its direction.
2. **Redesign the read layer first.** One shared lookup serves both report views, the
   running-versus-missing distinction and the shared-session demotion land inside it, and the six
   open defect rows on this script are re-triaged against the new layer. Cost: a bigger change
   lands before the witnessed defect closes, so the false lost-run risk survives until it does.
3. **Freeze new fix work on the script.** Nothing changes until you revisit; the six open defect
   rows and the witnessed defect wait. Cost: surveys keep misreading a live run as a lost one
   unless every survey runs the optional cross-check first.

## What happened

On 2026-11-24 a scheduler turn's post-fire verification read the run record for a clocked child
that had fired about eighteen minutes earlier and got back missing-event, the script's report that
no record exists at that key, while the script's other report view showed the same key with the
outcome "running". A missing-event read is the write precondition for the dropped-carrier
disposition, the arm that records a fired carrier as silently lost and files a memory correction;
only the cross-check read, which that survey happened to run, prevented a live carrier from being
recorded as lost. The origin row
docs/history/backlog/2026-11-24-fire-outcome-read-misses-running-census-row.md carried the
two-command reproduction, and the prompt entry
docs/history/prompts/plan/2026-11-24-fire-outcome-read-running-row-misreport.md proposed the
targeted fix as a lean plan. The author lane's recurrence guard instead declined the entry on
2026-11-24: the repository's counter shows six defect rows naming this script in the last 60 days
(2026-11-06 guard accuracy, 2026-11-06 robustness residuals, 2026-11-14 zero-executions arm,
2026-11-20 terminal-versus-store contradiction, 2026-11-20 census follow-ups, 2026-11-21 review
residuals), each landed with its own sound-looking fix, and this file replaces both the entry and
the row.

## Why it matters

The script is the fleet's only record of which scheduled carriers actually fired, so a false
lost-run note can make the loop mis-report or re-dispatch work that is in fact running. Six defect
rows in about seven weeks also means piecemeal repair is not converging: each fix held for its own
defect class while new classes kept arriving in the same read path.

## What I tried

The recurrence trigger T1 fired (seen: 6 by the repository's counter, excluding the declined row
itself), so the cause pass ran. For the newest class the deepest why is one conflated reason
token: the keyed read reports missing-event both when a row exists but is not terminal and when no
row exists at all, so the dropped-carrier disposition's trigger cannot tell those apart. The
pending fix lands exactly there and would close this class. The backward check is what declines
it: that fix would not have prevented the earlier rows (guard accuracy, robustness residuals, the
zero-executions arm, the terminal-versus-store contradiction, the census follow-ups), each of
which already carried its own sound-looking fix, so the author lane's recurrence guard routes a
surface with three or more fixes in 60 days to the operator instead of authoring another one. No
delete option removes the script outright: its ledger is the fleet's fire record and the survey's
post-fire verification reads it.

## Examples

- Option 1: the next survey reads a mid-flight carrier as still running and writes nothing; a
  genuinely vanished carrier still reads as lost; a seventh defect row before 2026-12-24 starts
  the redesign automatically.
- Option 2: both report views share one lookup, so a row cannot exist in one view and be missing
  in the other; the six held rows are re-triaged against the new layer once it lands.
- Option 3: nothing changes; every survey either runs the optional cross-check before trusting a
  lost-run read or risks recording a live carrier as lost, as almost happened on 2026-11-24.

## Words used

- **fire-outcome script**: scripts/maintenance_fire_outcomes.py, which keeps the ledger of
  scheduled-carrier fires and reports on it.
- **ledger**: the per-record store of automation fire outcomes the script maintains.
- **census**: the script's full-table report view; the other view is the single-key lookup.
- **read-outcome**: the script's single-key lookup command.
- **missing-event**: the reason token the keyed read reports when it finds no terminal row at the
  key.
- **dropped-carrier disposition**: the survey arm that records a fired carrier as silently lost
  when its fire time has passed and its keyed read reports missing-event.
- **post-fire verification**: the survey duty that reads each fired carrier's outcome after its
  fire time.
- **cross-check**: the survey's optional full-table read used to confirm what the keyed read
  reports.
- **T1**: the root-cause recurrence trigger: a surface seen three or more times in 60 days starts
  the cause pass.
- **seen**: the repository's counter for how many defect rows and plans name a surface in 60 days
  (scripts/cause_check.py).
- **cause pass**: the structured root-cause procedure (history, why table, self-made check,
  options, backward check) that runs when a trigger fires.
- **author lane's recurrence guard**: the authoring prompt rule that declines an entry whose
  surface was touched three or more times in 60 days and asks this question instead.
- **prompt entry**: a filed work proposal under docs/history/prompts/plan/.
- **origin row**: the backlog row a prompt entry was filed from.
