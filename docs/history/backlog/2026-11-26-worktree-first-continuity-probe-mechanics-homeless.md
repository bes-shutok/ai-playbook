---
worth: later
reason: the per-boundary continuity probe has no definition paragraph anywhere in the corpus since the closeout-baseline machinery retirement; the unknown that would settle it is where the probe's mechanics home belongs (a retired-surface successor paragraph vs a contract section rewrite)
where: agents/skills/execute-plan/run-setup.md
added: 2026-11-26
seen: 5
level: cause
---

## Problem

The execute-plan per-boundary continuity probe has no operative definition home: its "owned by the Worktree-first standard's continuity-probe paragraph" attribution in agents/skills/execute-plan/run-setup.md:143 named a paragraph that does not exist (worktree-first.md carries zero continuity mentions), and the closeout-baseline machinery that paragraph once served was retired. Only references and the check script survive corpus-wide.

## Evidence

- agents/skills/execute-plan/run-setup.md:143 orders the per-boundary continuity probe at every green task boundary; its parenthetical attributed ownership to a nonexistent Worktree-first-standard paragraph (the false attribution removed by this run's r1 F9 line fix, which now cites the surviving anchors).
- Surviving anchors: scripts/check_run_continuity.py (the check itself) and the continuity-probe reference clause in agents/skills/execute-plan/runtime-contract.md's Stack-task entry point section (around :79, "pass the continuity probe against that exact branch").
- The probe's original definition paragraph lived with the closeout-baseline machinery, which was retired; the retirement removed the definition while leaving its reference sites and the script in place.

## Consequence

A run executing the boundary duty reads an order with no mechanics anywhere: what the probe checks, when it fails, and what a failure means are all undefined in the current corpus, so implementations drift or the duty degrades to a no-op while the text still names it as part of resumable checkpoint state.

## Suggested direction

Re-home the probe's definition paragraph (one short section: what the probe verifies, its failure semantics, and its anchor script), either beside the surviving reference in runtime-contract.md's contract text or in the Worktree-first standard where the attribution used to point; then leave the reference sites citing that one home by path.

## Source reference

Code review record .ai-playbook/reviews/2026-11-26-run-placement-must-honor-project-policy-code-review-r1.md, round r1, finding F9 (the line fixes landed in-run; the row records the not-related, pre-existing homelessness debt). capture hygiene: scan not applicable (private owning repository).

## Why it keeps happening

Why chain: the retirement pass deleted the machinery and its definition paragraph but swept neither the reference sites that point at the deleted home nor the check script that implements the deleted duty. Mechanism: removal passes verify "no code references the removed surface" over tracked imports and call sites, while prose attributions ("owned by the X paragraph") and standalone scripts are not import edges, so they survive removal silently and every later reader inherits a homeless order.
