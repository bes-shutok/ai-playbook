---
asked: 2026-11-28
for:
answer: "All three (Recommended)"
---
# Question: May the plan add the three helper mechanisms beside the dead-member prune, so answered question files stop lingering for good?

## Options

1. **All three (recommended).** The plan adds the disposal arm at answer recording, the report's answered-residue view, and the surface-rule scoping, beside the dead-entry prune. Cost: more duty text to maintain. Why recommended: each mechanism closes one witnessed leak that the prune alone cannot close.
2. **Prune only.** The plan adds only the dead-entry prune. Cost: files whose answers were recorded outside a plan archive keep dead entries forever, and the folder-wide report stays blind to them.
3. **Prune and report only.** The plan adds the prune and the report view, but not the disposal arm or the scoping. Cost: the report shows the pile-up while nothing removes it, and later work keeps re-arming answered files.

## What happened

On 2026-11-28 the plans lane `question-file-disposal-regrowth-stop` authored the fix for two backlog rows filed the same day: `docs/history/backlog/2026-11-28-question-file-disposal-condition-never-fires.md` (the closeout rule's delete-when-empty test is unreachable; seen count 5) and `docs/history/backlog/2026-11-28-answered-question-residue-census-adjudication.md` (14 of 20 question files stood answered; six fully served). Commit 5894df8c1 is the mechanism witness: it ran the closeout duty faithfully and still left dead for-list entries, so the answered file stood. The prune alone closes only the dead-entry leak; three leaks remain: answered files whose value was consumed outside a plan archive are never revisited; the `cause_check.py digest` report shows only unanswered files; the surface rule adds later work to answered files and re-arms them. Ask condition A1 applies: the fix adds machinery.

## Why it matters

Before the operator-directed sweep on 2026-11-28, six answered question files stood 2 to 4 days past their value in `docs/history/questions/`, and one still carried six dead entries. Without these mechanisms the folder refills the same way after every answered question.

## What I tried

Cause pass: fix level cause; triggers T1 yes (seen count 5 on the duty home `agents/skills/plans/plan-lifecycle.md`), T2 yes (machinery on machinery), T3 no, T4 no. Lean options: the prune alone fails because the delete-when-empty test stays unreachable for files whose list members die outside a plan archive (the 5894df8c1 witness); the report command already exists, so the answered-residue view is one output section rather than a new tool; the surface-rule scoping deletes text rather than adding it. No lean option closes all three witnessed leaks, so the ask condition applies and the operator decides.

## Examples

- Option 1: after an answer is recorded and the for list holds no live entries, the file moves to the answered folder the same day; the report lists any answered file still standing in the open folder; later work on the same surface no longer re-arms an answered file.
- Option 2: an answered file waits for its plan's archive; when no archive ever runs, the file stands forever and the report does not show it.
- Option 3: the report lists the pile-up, but only a plan archive clears a file, and every later touch of the same surface re-arms answered files.

## Words used

- **dead-entry prune**: removing for-list lines that point at documents that no longer exist on disk.
- **`for:` list**: the list in a question file naming the documents that still need the answer.
- **disposal arm**: the duty step that disposes a served question file when its for list holds no live entries (under this lane's disposition rule: move to the answered folder, delete the work-specific ones).
- **answered-residue view**: one output section of `cause_check.py digest` listing answered question files still standing in the open folder.
- **surface rule**: the rule that adds later work touching the same files to an existing question file's for list; scoping it to unanswered files stops it re-arming answered files.
- **open folder**: `docs/history/questions/` itself, where live question files stand.
- **answered folder**: `docs/history/questions/answered/`, the record home this lane plans for served questions.
- **`cause_check.py digest`**: the report command under `scripts/cause_check.py` listing which question files still need attention.
- **`agents/skills/plans/plan-lifecycle.md`**: the closeout rule's single home.
- **A1**: the ask condition that a fix adding machinery needs the operator's explicit approval.
- **T1**: the recurrence trigger, fired when the same failure is seen three or more times.
- **T2**: the machinery-on-machinery trigger, fired when a fix adds machinery to machinery.
- **5894df8c1**: the commit whose faithful closeout left dead for-list entries behind; the mechanism witness.
- **seen count 5**: the output of `cause_check.py seen` on the duty home, counting prior surface matches.
- **T3**: the shallow-fix trigger, fired when a fix treats only the symptom; this fix is cause level, so it does not fire.
- **T4**: the scope trigger, fired when the failure sits outside the lane's scope; it does not fire here.
- **`docs/history/questions/`**: the open folder where live question files stand.
- **`docs/history/backlog/2026-11-28-question-file-disposal-condition-never-fires.md`**: the fix row for the unreachable delete-when-empty test.
- **`docs/history/backlog/2026-11-28-answered-question-residue-census-adjudication.md`**: the folder review row whose per-file decisions this plan lands.
- **`question-file-disposal-regrowth-stop`**: this lane's plan slug.
