---
asked: 2026-12-06
answer: "Approve the net growth and land the branch as reviewed (Recommended)"
---
# Question: may the fired-carrier landing carry one net non-test harness line under its recorded admission?

## Words used

- **Lean check**: the landing gate that measures a plan branch's net non-test harness lines and refuses any positive net for a `Resolution: lean` plan.
- **Non-test harness lines**: code lines outside test files; docs and plan files do not count.
- **Delivery-continuity arm**: the duty bullet this plan added to `agents/skills/maintenance/zcode-scheduling-primitives.md` (one added line, plus one modified line and one deleted line in the same file, net +1).
- **Machinery admission**: the operator answer recorded in the 2026-12-05 delivery-continuity question (option 1, "Add continuity duty (Recommended)"), which the admission protocol counts as the explicit approval of net growth.
- **`Resolution: operator`**: the plan-header value the done workflow switches to after the operator answers, before the kept branch lands again.
- **`Resolution: lean`**: the plan-header value this plan carries; under it the lean check refuses any positive net of non-test harness lines.
- **`agents/skills/maintenance/zcode-scheduling-primitives.md`**: the skill file the delivery-continuity arm landed in, the plan's named home.
- **`scripts/cause_check.py`**: the gate source file; its lean-check function sums added minus removed non-test harness lines and refuses any positive net.
- **`exec/fired-carrier-delivery-leaves-slot-uncovered-t1`**: the kept run branch holding the executed, archived plan; it lands after this question is answered.
- **`Executed: yes`**: the plan-header execution record written on the archived plan, naming the reviewed branch tip 730b29283d3fa32a0a63768e54e271396c6f8da6.
- **Receipt**: the wc -c net-delta record in the commit body (15992 bytes on main + 1787 added - 58 tightened = 17721).
- **Fold**: a review finding's accepted fix, committed on the run branch before landing.

## Options

Recommended: Approve the one-line net growth and land the branch as reviewed.
Why: The one line is the duty sentence the operator already approved on 2026-12-05; both plan review (r1-r3) and execution review certified the exact bytes on the branch.

1. Approve the net growth and land the branch as reviewed (the branch is kept at `exec/fired-carrier-delivery-leaves-slot-uncovered-t1`, archive commit a98ba920d; switch the plan to `Resolution: operator` and land again).
2. Direct net-zero first: tighten one more full line of dated narrative in the same file so the branch diff measures net-zero lines under `Resolution: lean`, then re-run one focused review round over the touched bytes before landing.
3. Reject the arm: revert commit 730b29283; the slot-continuity gap stays uncovered and the witnessed re-armed-carrier race class persists.

## What happened

The plan claimed a lean landing whose net byte growth stands on the recorded machinery admission, paid by honest same-file tightening and a wc -c receipt. The work honored that: one duty bullet added (1787 bytes), 58 bytes of dated narrative tightened in the same file, all four Validation Commands green, byte-budget gate 0 blocking breaches. The landing lean check then measured `net non-test harness lines +1` and refused: the gate counts lines, not bytes, and its grammar has no input for a recorded admission, so the approval the plan cites is invisible to it.

## Why it matters

Without an answer the approved duty stays unlanded on the kept branch while peers move main forward, and every future fired-carrier slot keeps the uncovered race class the operator's 2026-12-05 answer paid to close. The decision also settles the grammar conflict for every later admission-approved growth: whether the line-net measure or the recorded admission governs a lean landing.

## What I tried

- Plan review r1-r3 (focused and delta rounds, two prior r3 attempts lost to the usage wall and relaunched): ready=yes, 0 blocking, all folds verified from disk.
- Execution panel r1 (correctness-completeness + span-fidelity lenses): ready=yes, 0 blocking, receipt arithmetic re-derived and exact.
- All four Validation Commands exit 0 re-run by the session and both lenses on the executed tree.
- Gate source read: the lean-check function in `scripts/cause_check.py` sums added minus removed non-test harness lines and refuses any positive net; no admission reference, decision file, or allowance token exists in its input grammar, so no rewording of the plan can satisfy it without changing the measured arithmetic.

## Examples

The refused landing output, verbatim:

```
needs-operator: lean-check docs/history/plans/2026-12-06-fired-carrier-delivery-leaves-slot-uncovered.md net non-test harness lines +1
land_squash: stopped: the lean check refused docs/history/plans/2026-12-06-fired-carrier-delivery-leaves-slot-uncovered.md; branch 'exec/fired-carrier-delivery-leaves-slot-uncovered-t1' is kept for the operator
```

The one added line that the measure counts, at line 21 of `agents/skills/maintenance/zcode-scheduling-primitives.md`, opens:

```
- Delivery-continuity arm (added 2026-12-06, the fired-carrier-delivery-leaves-slot-uncovered plan; machinery admission: the 2026-12-05 delivery-continuity question, option 1, "Add continuity duty (Recommended)", the approved net growth): when a session receives the fire of a record it armed itself ...
```
