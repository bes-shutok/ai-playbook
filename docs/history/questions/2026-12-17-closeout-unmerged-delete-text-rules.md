---
asked: 2026-12-17
for:
  - docs/history/backlog/2026-12-14-execution-child-closeout-and-unmerged-delete.md
  - docs/history/plans/2026-12-14-execution-child-closeout-and-unmerged-delete.md
answer: "Text-only rules (Recommended)"
---
# Question: Should the execution template gain two exit-report lines and a save-before-delete rule, although only this repository saw the problem?

## Words used

- **Execution child**: an unattended session that runs one plan task and then exits.
- **Closeout duties**: the `done` skill and the `learn` skill. A child runs both at a clean exit.
- **`done`**: the skill that commits the work and lands it on main.
- **`learn`**: the skill that captures lessons from the run into the docs.
- **Exit report**: the last message an execution child writes. The orchestrator reads it.
- **Orchestrator**: the session that launched the child and relays its result.
- **Unmerged branch**: a branch whose commits are not on the main branch.
- **Tip**: the last commit of a branch.
- **Recovery ref**: a git ref under `refs/recovery/` that keeps a tip alive after its branch is deleted.
- **`refs/recovery/<branch>`**: the name of a recovery ref. The branch name fills the part in angle brackets.
- **Machinery**: a new gate, check, receipt, or duty sentence. A new duty sentence counts.
- **Admission witness**: the rule in `AGENTS.md` that new machinery needs an incident from another project, or an answered question file that approves it.
- **Template**: the file `agents/skills/maintenance/template-execution.md`, which tells an execution child what to do.
- **Landing script**: `scripts/land_squash.sh`, which merges a task branch onto main and keeps the branch when it refuses.

## Options

Recommended: Option 1, add the text-only rules.

Why: The change is three sentences in one file and blocks nothing. The lost commits in this incident had no ref at all.

1. Add the text-only rules. The exit report must name the `done` record and the `learn` record by path, or mark each "not run". An unmerged branch is deleted only after its tip is saved under a recovery ref, and the orchestrator reports that ref. No gate, no script. Cost: three sentences nothing enforces, so a child can still skip them. Review date 2027-03-17.
2. Add nothing. Leave the duties as written. Cost: the same two defects can happen again with no sign in the exit report, and a hand-deleted branch loses its commits for good.
3. Add a closeout gate script that refuses the exit when a record is missing, and route branch deletion through it. Cost: a new guard with false-positive risk, a witness that is still one run, and more code to keep.

## What happened

On 2026-12-14 one run showed both defects.

1. A child under the primary placement closed out with a plain commit. It did not run the `done` skill or the `learn` skill, although the template names both for a clean exit.
2. A racing child's landing stopped on a rebase conflict. Its branch was then force-deleted as unmerged. Its two squash commits were left with no ref. The orchestrator relayed the outcome without saving the tip first.

The backlog row records it: "the only copy of its commits was left without a ref".

## Why it matters

A skipped closeout drops learned lessons and leaves work uncommitted. A branch deleted before its tip is saved can lose finished work that cannot be rebuilt. Both defects are silent: nothing in the exit report shows them.

## What I tried

The cause pass found the cause. Both duties are written in the template and in the `done` skill, but nothing at child exit checks that their records exist. The landing script already keeps a branch it refuses. A hand delete has no save-before-delete step. The level is symptom: the duty text exists, and the gap is the check at exit.

Lean test for each option:

- Option 2 (leave as written) fails: both defects came from one run, so operator review did not catch them.
- Option 3 (gate script) fails: it adds a guard whose only witness is this repository, and the landing script already keeps refused branches.
- Option 1 passes: it reuses the existing duties and the existing landing script, and adds one report line pair and one sentence.

The admission witness rule applies to option 1 because a duty sentence counts as machinery, and an incident inside this repository alone never qualifies. Your answer is the approval. Expected catch frequency: low, about once per many runs. False-positive cost: none, because nothing blocks.

## Examples

- Before, any option: the exit report says "done, landed" with no record paths. A deleted unmerged branch leaves no ref.
- After option 1: the exit report says "done record: <path>; learn record: <path or not run>". A deleted unmerged branch first gets `refs/recovery/<branch>`, and the report names it.
- After option 2: no change from today.
- After option 3: the exit is refused with a message when a record is missing. The branch delete goes through the script.
