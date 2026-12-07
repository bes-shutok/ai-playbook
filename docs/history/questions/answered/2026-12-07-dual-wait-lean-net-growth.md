---
asked: 2026-12-07
for: []
answer: "Option 1 is fine, but we also have plans to reduce the file by extracting adr decisions to different files, yes?"
---

# Question: The landing lean check refused the dual-wait plan over one added operative line: sanction the growth, re-scope with a byte payment, or drop the plan?

## Words used

- Lean check: the landing gate that runs against the real diff of every changed plan whose header says `Resolution: lean`; it stops the landing with exit 1 and keeps the branch when the diff adds net non-test harness lines.
- land_squash.sh: the landing helper script (`scripts/land_squash.sh`) that squashes the task branch onto main.
- Operative (harness) line: a non-test, non-plan line in surfaces such as `agents/` skill text that the lean check counts.
- net non-test harness lines: the lean-check measure counting operative lines added minus operative lines removed.
- Byte payment: deleting an equivalent amount of operative text in the same change so the net line count stays at or below zero.
- The bullet: the single added duty sentence (the `Wait-window authoring interleave` clause), which is this plan's entire payload.
- decisions.md: the maintenance skill's operative lane-decision file, `agents/skills/maintenance/decisions.md`.
- Park record: the `.ai-playbook/scheduler-state.json` `children[]` entry that held the executed branch for this decision since 2026-12-06.
- children[]: the scheduler-state array recording each session's dispatch, claim, and park entries.
- Resolution: the plan header field choosing how the plan is decided (`Resolution: lean` or `Resolution: operator`).
- Lean claim: the plan header sentence claiming the fix adds no machinery and no net operative lines.
- Operator decision: the plan header line naming the question file that decides an operator-resolution plan.
- Executed: the plan header field flipped to yes at archive when the plan's tasks are done.
- 24ee9bdf9: the executed branch tip that carries the duty bullet and the ticked plan.
- ready=yes: a review verdict meaning certified with no unresolved blocking findings.
- dual-wait-window-authoring-interleave-t1: the kept exec branch and worktree name.
- project-decisions.md: the project ADR log (`docs/maintenance/project-decisions.md`), now a 12-line one-per-ADR index after the landed file-per-ADR migration.
- docs/maintenance/adr/: the one-file-per-ADR tree that the landed domain-modeling migration created.
- 2026-11-29-session-rem-digest-reader-honesty-and-boundedness.md: the archived precedent plan (`docs/history/plans/completed/2026-11-29-session-rem-digest-reader-honesty-and-boundedness.md`) that records the sanctioned operator-resolution flip with the gate untouched.

## Options

Recommended: Option 1, sanction the growth and land.
Why: the work is complete and doubly review-certified, the bullet is the single-home remedy for a witnessed defect, and `decisions.md` stands at 77124 measured bytes against the 100000-byte blocking ceiling.

1. Sanction the +1 and land: record this answer, flip the plan header to `Resolution: operator` with this file as the `Operator decision` record (the digest-reader precedent of 2026-11-29), land the branch, archive the plan, and tear down. Cost: about 1.2 KB of permanent net operative growth in `decisions.md` with no byte payment, and a citable precedent for future lean plans asking the same.
2. Re-scope with a byte payment: amend the plan to delete an equivalent amount of operative text in the same change, re-run review, then land. Cost: another authoring and review round, a genuinely retireable sentence must exist, and the remedy stays parked meanwhile.
3. Drop the plan: delete the branch and worktree, close the plan as rejected, dispose the origin row. Cost: the witnessed idle-wait-window defect stays uncovered and certified work is discarded.

## What happened

On 2026-12-06 16:23 WET the executing session finished the plan on branch `exec/dual-wait-window-authoring-interleave-t1` (tip `24ee9bdf9`): the duty bullet inserted in `agents/skills/maintenance/decisions.md` Step 3, 3 of 4 task boxes ticked, plan review r2 `ready=yes` and exec review r1 `ready=yes`. The landing via `scripts/land_squash.sh` was then refused:

```
lean-check: fail: net non-test harness lines +1
needs-operator: lean-check docs/history/plans/2026-12-06-dual-wait-window-authoring-interleave.md net non-test harness lines +1
```

The session parked the claim needs-operator in the scheduler state (the `children[]` entry, outcome parked, 16:36 WET) and did not edit the gate (bounded-repair rule). The plan header declared `Resolution: lean` with a `Lean claim` of no machinery, and the gate holds a lean plan to net non-positive harness lines; this plan's whole payload is one operative line, so the measure reads +1 by construction. The refusal was re-verified against the same tip on 2026-12-07 with the same result (exit 1).

## Why it matters

The duty bullet is the single-home fix for the witnessed defect: an in-session execution idled the authoring lane through nine minutes of suite-load wait windows while eligible entries waited, with the quota window at 67 to 83 percent used. Until this file is answered, main carries no interleave duty, the plan stays `Executed: no`, and the kept branch holds the only certified copy.

## What I tried

The cause pass found the cause is the plan's own claim shape, not the gate: a plan whose payload is one operative bullet cannot honestly claim net zero, so under `Resolution: lean` the refusal is by construction. Re-scoping (option 2) was priced and postponed: the executing session identified no byte-payment target, and a fold round would re-open a twice-certified plan. The digest-reader precedent (`docs/history/plans/completed/2026-11-29-session-rem-digest-reader-honesty-and-boundedness.md`) shows the sanctioned path this file records: flip the header to `Resolution: operator`, keep the gate untouched. Measured lean-check values: `net non-test harness lines +1`, exit 1, at the 2026-12-06 landing attempt and again on the 2026-12-07 re-verification. The operator's aside about ADR extraction is answered in the archived plan's disposition: the landed file-per-ADR extraction covers `docs/maintenance/project-decisions.md` (now a 12-line index over the `docs/maintenance/adr/` tree), not `agents/skills/maintenance/decisions.md`, so it does not offset the +1.

## Examples

Option 1: the bullet lands in `decisions.md` Step 3, an executing dual-mode session serves authoring work inside its validation waits, and the file stands at about 77.4 KB of its 100 KB ceiling. Option 2: a later plan retires an equivalent Step 3 sentence and re-lands, with the remedy waiting on that round. Option 3: the next dual-mode execution idles its authoring lane through the same witnessed wait windows.
