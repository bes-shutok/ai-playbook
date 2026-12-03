---
asked: 2026-12-04
for: []
answer: "Approve the wording change (Recommended)"
---
# Question: Should the cleanup duty be reworded to cover every place a run created state, get a mechanical sweep, or stay as it is?

## Words used

- **Cleanup duty**: the skill text that tells a run what it must delete and verify before it reports that it ended cleanly.
- **Run**: one plan execution or one authoring session.
- **Closeout**: the last steps of a run. The run archives its records there and removes what it created.
- **Scratch sandbox**: a temporary folder or a temporary repository that a run creates for one job, outside the repository checkout.
- **Worktree**: a second checkout of the repository in its own folder.
- **Creation-site wording**: text that says "verify every place the run created state" instead of naming a fixed list of places.
- **Mechanical sweep**: a script that looks for leftover files and reports them or deletes them.
- **Machinery**: a gate, check, receipt, seal, pin, ledger, record, or duty sentence.
- **Admission witness**: the repository rule for new machinery. It needs an incident from another project or your answer.
- **Lean**: a fix that adds no machinery and does not grow the repository's own scripts and skill text.
- **Recurrence rule**: the authoring walk's rule for a file that three or more rows and plans named in 60 days. It sends the decision to you instead of another fix.
- `agents/skills/execute-plan/archive-and-cleanup.md`: the skill file that holds the cleanup steps.
- `docs/history/backlog/2026-12-04-execute-plan-teardown-misses-temp-sandboxes.md`: the backlog row that recorded the missed scratch repository.
- `docs/history/prompts/plan/2026-12-04-execute-plan-teardown-misses-temp-sandboxes.md`: the plan-lane entry this question decides.
- `scripts/cause_check.py`: the repository tool that counts the rows and plans naming a file.

## Options

Recommended: Option 1, approve the wording change now.
Why: It fixes the cause, adds no machinery, and keeps the skill file from growing.

1. **Approve the wording change.** The success checklist, the worktree closeout paragraph, and the exit-path audit will say: verify every place the run created state. They will name worktrees, branches, and scratch sandboxes. No new script or gate. Cost: the rule still depends on the session obeying it. A few lines elsewhere in the same file must be tightened to pay for the added words.
2. **Add a mechanical sweep.** A new script scans the system temp directory and reports residue that a run owns. Cost: it is new machinery. The admission rule needs an incident from another project, and none exists. A wrong ownership key could also report files that are not ours.
3. **Keep the fixed list.** Change nothing now. Look in the temp directory by hand when a run creates a sandbox. Cost: the miss repeats for each new kind of place. Detection stays with your memory of what the run created.

## What happened

- On 2026-12-04 a landing fold ran a corpus migration inside a scratch repository in the system temp directory.
- The closeout verified that the worktree and the task branch were gone. It then reported that the teardown was clean.
- The scratch repository was still there. Your question about removed worktrees exposed it. The answer needed a sweep of the temp directory.
- The success checklist in `agents/skills/execute-plan/archive-and-cleanup.md` names the plan archive, the review records, the worktree, and the task branch. The exit-path audit looks only in the session's own tmp directory. No step names scratch repositories.
- The authoring walk counted the rows and plans that name this skill file with `scripts/cause_check.py`. The count is 8 for the last 60 days.

## Why it matters

A run can report a clean teardown while a scratch repository stays in the temp directory. The report is then wrong. Eight rows and plans named this skill file in 60 days. None of the recorded fixes widened the cleanup scope to state outside the repository.

## What I tried

The cause pass found the cause. The checklist names fixed places from memory of what a run usually creates. A run that creates a new kind of place gets no coverage. No step or script looks in the temp directory for residue that a run owns.

Earlier fixes on this file repaired the archive order, the disposal duty, and the inventory list, among other closeout steps. None of them widened the cleanup scope to state outside the repository.

Against the lean test, the wording change passes. It adds no machinery, and the added words are paid for in the same file. The mechanical sweep fails. It is new machinery with no witness from another project. The third option changes nothing, so the miss stays possible.

The recurrence rule applies. The skill file was named by more than three rows and plans in 60 days. So the walk writes this question instead of another fix.

## Examples

- Option 1: before, a run that made a scratch repository verified only its worktree and branch. After, the same run lists the scratch repository as a place it created and removes it before it reports.
- Option 2: before, as above. After, a script lists the residue in the temp directory and reports it at the closeout.
- Option 3: the scratch repository stays in the temp directory until someone looks for it.
