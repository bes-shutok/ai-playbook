---
asked: 2026-12-18
for: []
answer: "B: add a per-landing waiver flag. Operator chat reply 2026-12-18: B is fine, after asking for a legitimate no-note case. The flag is --archive-no-note <plan-path>, repeatable, for one plan on one landing."
---

# Question: Should the landing script let an operator waive the no-note archive stop for one plan on one landing?

## Words used

- **Landing script:** the file "scripts/land_squash.sh". It merges a finished task branch onto main after the tests pass.
- **Archive gate:** the check in the landing script that stops an archive when the plan has no execution note.
- **Execution note:** the file "<date>-plan-review-<slug>-exec-r<N>.md" in the reviews folder. It proves that the plan review ran.
- **Waiver:** a per-landing flag that lets one named plan pass the archive gate. The landing then prints a warning line for that plan.
- **Hand-closed plan:** a plan whose work was finished and marked done by hand, without the review loop.
- **Restore:** a plan moved back into the completed folder after it was wrongly moved out.
- **F3:** finding 3 of the review. It says the archive gate has no way to let a legitimate no-note archive through.
- **c8ccb6a26:** the commit that the review checked.

## Options

Recommended: Option B, add a per-landing waiver flag.

Why: the gate stays blocking by default. Only a named plan on one landing can pass, and the landing still prints a warning for it.

1. **Keep the hard block, with no waiver.** A plan with no execution note cannot be archived by the landing script. Cost: a hand-closed plan, a plan archived before the note convention existed, or a restore can never land through the script. The only way round is to edit the script.
2. **Add a per-landing waiver flag (chosen).** The operator passes the flag with the plan path on one landing. Cost: one more flag to know about. The flag is an operator decision, so the skill text tells the agent to ask first.

## What happened

- On 2026-12-18 the archive gate blocked every archived plan with no non-empty execution note. The gate had no way to let a legitimate no-note archive through.
- The review of commit c8ccb6a26 recorded this as F3. The review record is ".ai-playbook/reviews/2026-12-18-commit-review-c8ccb6a26-r1.md" (gitignored).
- The operator asked for a legitimate case before choosing. The cases given were hand-closed plans, plans archived before the note convention existed, and restores.
- The operator chose option 2 in chat on 2026-12-18. The landing script now takes "--archive-no-note <plan-path>". It landed on main as "231e08984".

## Why it matters

Without a waiver, a real archive of a hand-closed plan has only two routes: edit the landing script, or leave the plan active. Either route lets the gate lose its meaning. With a waiver, the operator makes a visible choice for one plan on one landing, and the landing records it in its output.

## What I tried

The cause pass was not run here. This is an operator choice, not a cause question. Option 1 was judged against the three cases the operator named: each one is blocked with no route through the script. Option 2 was judged on scope: it names one plan and one landing, and the gate still blocks every other plan.

## Examples

Option 1, before: "land_squash.sh land <branch> ..." on a plan archive with no note stops with "land_squash: stopped: archive without an execution note". After: the same stop. A hand-closed plan cannot land through the script.

Option 2, before: the same stop for a hand-closed plan. After: the landing command with the flag lands. Its output prints "land_squash: warning: <plan>: no execution note, waived by --archive-no-note". Other plans in the same landing still stop.
