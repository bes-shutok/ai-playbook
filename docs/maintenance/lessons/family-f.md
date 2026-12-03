## 285. A Review Fold's Remediation Text Can Push a Plan Criterion Past the Readiness Byte Limit; Split the Criterion

**Principle:** Family F (bounded growth: a gate with a byte budget and a workflow that appends to the gated surface must check the budget at fold time).

**Trigger:** folding a review round's remediation or clarifying text into an existing plan evaluation criterion (an `[x]`/`[ ]` line) when the plan readiness gate enforces a per-criterion byte limit.

**Rule:** appending remediation prose to an existing criterion line is the fold shape most likely to breach a per-criterion byte limit, and the breach surfaces late - at the next readiness pass, potentially under the landing lock. When folding round findings into plan criteria, prefer splitting the grown criterion into two criteria (each carrying its own checkbox) over appending to one line, and re-check the byte budget immediately after the fold rather than at the next gate invocation. A readiness refusal naming a byte limit over a criterion the last fold grew is this exact shape, never a gate defect.

**Why:** witnessed 2026-10-28 (playbook repo, an exec run's r2 fold): the remediation text appended to Task 2's criterion grew it to 696 bytes against the readiness gate's 512-byte limit, and the mid-loop readiness pass refused; splitting the criterion into two checkbox lines resolved it. The gate's limit is by design; the lesson is the fold-time discipline, not a limit change.

**See also:** the plan-readiness certification family; the review-fold minimal-convergence doctrine.

## 455. Full Folds of Every Non-Blocking Finding Re-Oscillate a Certification Loop; the Convergent Scope Is Blocking-Only Folds With Backlog Routing

**Principle:** Family F (bounded growth: a fix pass that appends every accepted finding to the gated surface feeds the next round's finding stream).

**Trigger:** a review loop past its first fold where the round verdict is still not clean and the staged set mixes a few blocking groups with many non-blocking findings; especially under a certification-round cadence where delta rounds are cheap and the loop can re-round indefinitely.

**Rule:** at late delta rounds, scope each fix pass to the blocking groups plus byte-negative or honesty-restoring riders only, and route the non-blocking staged findings to the durable backlog capture at certification (the certification-stage routing), with a pre-committed park tripwire: when the open-blocking count stops decreasing across a fold transition, park for operator direction instead of running a further fold cycle. Folding every non-blocking finding while a fold is already forced re-grows the reviewed surface, and each fold's new clauses interact with adjacent surfaces to spawn fresh findings - the loop oscillates instead of converging, and blocking stays flat across the transition.

**Why:** witnessed 2026-11-14 (playbook repo, one authoring lane's r5 through r9): the r6 round folded all 23 staged findings (3 blocking, 20 non-blocking) and the next round returned 12 findings with 2 blocking; the r7 fold took all 12 and r8 returned 13 with blocking still at 2 - two full folds moved blocking zero steps while growing each fold's own defect share (fold_defect was the dominant primary class in both rounds). The r8 reconciliation switched scope to a minimal fold (2 blocking groups, one clause each, plus two byte-negative riders) with the ten non-blocking findings routed to the durable backlog and the tripwire pre-committed, and the r9 round certified clean on the first post-minimal-fold round (7 staged, 0 blocking). The pre-committed tripwire matters as much as the scope: it converts a would-be infinite fold-cycle into a bounded operator decision.

**See also:** #453 (fold-time byte budgets), #454 (a clean certification round stages nothing and overflow-routes), #285 (fold remediation text can breach the byte limit); the review-fold minimal-convergence doctrine in the review-loop skill text (this lesson is its corpus witness for the certification-round case).

