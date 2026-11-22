## Plan Quality Gate

**Plan-created, before-first-review report:** After the plan file is created and before launching its first `review-plan` round, report the plan title, the five-line gist, and its declared execution budget. The five lines are `Title`, `TLDR`, `Before`, `After`, and `Edge cases`: use the plan title; the required `TLDR:` line in `Gist & Examples`; matching `Before`/`After` entries there (or `none stated` if absent); and explicitly named edge cases or named-boundary handling (or `none stated`). Copy or summarize without adding claims. Report the declared execution budget verbatim, or `undeclared` when the plan has no execution budget declaration. Repeat the same gist and budget in the in-session authoring closeout report. This material is advisory only: it never blocks a lane or stops the loop (directive D-6 remains intact).

**Pre-review text-policy sweep:** after the last plan-file write and before launching the first `review-plan` round, run from the placement root: `bash scripts/check-no-em-dash.sh added-lines --base <the branch point this run started from>` (the plan file is normally already checkpoint-committed, so bare `added-lines` would scan nothing), and `bash scripts/scan-public-hygiene.sh`, then gate the first review launch on their exit codes (refusal is fixed as a plain pre-review edit, never discovered post-certification; composition of existing scripts at an earlier boundary, no new gate).

**Budget gate:** run the Budget gate here per the Budget gate section before launching each review-plan round; on a pause the run stops at this boundary; on a continue with a trusted binding reset epoch, schedule the same standing resume watcher per the Budget gate section (known-binding-only branch).


Before finalizing a new or updated plan, run the `review-plan` skill as a sub-agent.

**Execution:** launch a sub-agent with the `review-plan` instructions. It runs the five-worker panel from `review-agents/review-panel-selection.md`. Workers load several lenses and launch no nested review agents.

**Sub-agent prompt template:**
```
You are running the review-plan skill. Review the following implementation plan with the five-worker
panel from review-panel-selection.md. Apply severity-calibration.md and do not launch nested review agents.

Read the source files the plan references to verify assumptions about data types, function signatures,
pipeline order, and return contracts. The plan file is READ-ONLY for you: record findings only in the
review record, never edit the plan.

Runtime discipline: emit a tool call or progress message at least every 2-3 minutes; read files in chunks
of at most 400 lines; never run one command for longer than 60 seconds; on a rate-limit error from your own
tool call, retry that call once. Git discipline: no commits, branches, refs, stashes, or worktree
operations in the reviewed repository.

Classify every finding as Critical, High, Medium, or Low, with a separate blocking flag.

Write the review to `{reviews_dir}/YYYY-MM-DD-plan-review-<slug>-r<N>.md` (use -r1, -r2, ... for each
round). `<slug>` is the plan file name without its date prefix, in lowercase. The record is plain
Markdown per review-staging: Metadata, findings with Comment and Analysis, and a `## Summary` with the
counts, every blocking finding by id, and a last line `Verdict: ready=yes` or `Verdict: ready=no`.
The check reads the file, not the chat reply.

<plan content here>
```

**Review severity:** use `review-agents/severity-calibration.md`. Document inconsistency alone is Low. Blocking is independent from severity.

**If the sub-agent has not finished within 15 minutes**, do an inline spot-check with the same severity and blocking contract, and use the delegated result when it arrives.

**Round cap with early exit and one final pass:** the cap is 3 rounds (`review-plan` Round cap and exit). A round with no unresolved blocking finding ends the loop early. At the cap, fold the blocking findings and run one final pass, then stop. Do not run a second clean full panel on the same plan bytes.

**After the sub-agent finishes**, take the findings from the record. Do not re-run plan analysis inline. These rules govern plan reviews only.

1. Fold every accepted finding with `blocking: true`. Fold other material findings by consequence. A fold that changes a contract term must search the whole plan for the old term (use the noun phrase, not a phrase with the verb) and fix every match before the next round.
2. After each fold, check that every accepted fix landed in the plan text. A claimed fold that did not land is an error: record it and redo it.
3. After a fold that changes the plan, the next round runs the workers that own the folded findings plus the blind `correctness-completeness` probe. The final pass uses the blind probe plus the workers that raised a Medium or higher finding in the prior round.
4. If a round says `ready=yes` and a later round says `ready=no`, stop launching probe rounds. Check the fold-induced dependency graph (each moved symbol, fixture, or state field: where created, where removed, who needs it), fix every violation in one fold, then run the final pass.
5. The review runs on the plan bytes at hand. A reviewer never edits the plan. If the plan changed outside the process during a round, review again.
6. Plan headers refer to review records by file name prefix or glob (`...-r1.md` and so on), never an enumerated final round count.
7. When a fold adds or tightens a cross-field rule, the next round probes both failure directions: a bypass fixture and an over-blocking witness against every ordinary valid flow the rule touches.
8. When the plan's test list grows by more than 50 percent across rounds, answer "are these cases testing the design or testing the pins?" before the next fold.
9. When fixes keep producing new findings, or the same root issue recurs, run `review-reconciliation` before the next panel. A cap alone does not trigger it.

**Ready for execution** means the latest review record says `ready=yes` with zero unresolved blocking findings, or the user has accepted the residual findings written in the plan under `## Residual findings`. An open material grill question or unresolved scope-extension decision is not ready, whatever the verdict says. Open the record and read the verdict. Do not rely on the chat summary.

**Drafting mode:** conversational Plan Mode is a drafting mode, not a finished plan. When the conversation cannot save, review, and finalize the plan artifact, say that review and finalization are pending.

Then verify these structural failure modes and fix them in the plan:

- **Current ownership:** if a prior phase extracted or renamed the owner of behavior, put new work in the final owner, not the old location. Avoid "implement in A, then move to B" churn unless the refactor itself is the goal.
- **Coherent commits:** each task ending in a commit must leave the code compiling. Do not split one required model/signature propagation across multiple commits when the intermediate state cannot compile.
- **Constructor-signature-change audit:** when a task adds, removes, or reorders a constructor parameter on an existing class, grep the whole repo for `new ClassName(` before finalizing the task and list every direct construction site explicitly (production and test). A compatibility method overload preserves *behavior* for existing callers but does not preserve *construction* call sites, which still need the new argument to compile. For each listed site, state whether it exercises the changed method (needs a configured stub proving the new behavior) or not (an unconfigured mock is enough); do not describe a test as "unaffected" without checking whether it stubs/verifies the method the constructor change feeds into.
- **Right-layer tests:** place failing tests at the layer that can observe the behavior. A mocked downstream collaborator cannot verify logic owned by that collaborator.
- **Side-effect safety:** when adding a guard around an irreversible side effect, specify failure semantics explicitly (claim/confirm/release, fail-open/fail-closed, TTL) so retries do not skip work that never succeeded.
- **Existing constants and config:** verify whether metrics, properties, flags, or key prefixes already exist before planning new ones. Reuse existing names unless the RFC requires a new external contract.
- **Validation minimality:** avoid redundant validation commands. Prefer the narrowest command that proves the task, and a final scoped `verify` when it subsumes compile/test; but never narrower than the two-tier Review Scope (see **Validation Commands (authoring rules)**).
- **Review scope completeness:** explicit must-fix covers all task `Files:`; plan-related extension policy is stated; validation breadth matches contract changes the plan introduces.
- **Claim-to-task ownership sweep (the reverse direction):** every behavior or design claim in `## Gist & Examples`, `## Design Invariants (CR Guard)`, `## Evaluation Criteria`, and the Assumptions decision receipts traces to an owning task checkbox; before the first review round, sweep those four claim sections against the task list. The same pre-review boundary carries the cross-task trace sweep beside the claims sweep, four named trace dimensions: the outcome trace, where each user-visible outcome names its producer path, its emission point before the consuming decision (the word none when there is no timing dependence), its implementing file and section, and a scoped verification pin; the Ship-when trace, where a Ship-when condition the author classifies as a release gate or operations follow-up names its accepted class (EXTERNAL_RELEASE_GATE or OPERATIONS_FOLLOW_UP), its evidence owner, a measurable closure condition, and evidence sources that each trace to an explicit task output, while a routine completion condition states none for the class and keeps the evidence-owner and closure checks; the validation trace, where every scoped changed file (a file listed in a task's `Files:` block or the Review Scope must-fix list) appears in the validation battery, with an explicit em-dash scan and a public-hygiene scan (files mode, repository root set) for each scoped non-Markdown path; the shared-state trace, where the fold contract-term rule above (a fold that changes a contract term greps the whole plan for the superseded term and re-derives every matching bullet) is applied at this sweep boundary to every shared lifecycle state term across all task sections, per task phase for a legitimate multi-state cutover, so a correction to one task cannot leave another task describing a different state. The review-side closure matrix runs task-to-artifact; a claim with no owning task survives every per-task gate silently and surfaces only as a mid-loop blocking finding (witnessed at r1).
- **Language-specific testing traps:** before finalizing test tasks, link to the language guidelines for this project (e.g. `kotlin_guidelines.md`, `python_guidelines.md`) in the plan header so the implementer has the relevant silent-failure patterns at hand. For metrics coverage, also link to the applicable company or project guidelines.
- **Branch count verification:** when specifying helper extraction from a branching function, count all conditional branches in the function body before writing the task. An incomplete branch list silently omits emission paths.
- **Symbol-move patch audit:** when a task moves symbols between modules, grep the whole test tree for EVERY patch idiom on the moved names: `monkeypatch.setattr(<module>, "<name>", ...)` AND string-form `unittest.mock.patch("<module>.<name>")`. List each site in the task and require same-commit retargeting to the new owning module; un-retargeted string-form patches fail loudly at import, while un-retargeted `setattr` patches fail SILENTLY (the attribute still exists as a leftover or the patch simply stops intercepting), letting real loaders run inside a characterization net.
- **Recovery-claim feasibility:** when a task specifies a fallback, partial re-scan, or partial-recovery mechanism, trace the new fixture's given/expects through the SPECIFIED mechanism against the real code before finalizing; a fixture expectation the mechanism cannot deliver (for example recovery of content lying inside the malformed region a reset re-scan provably skips) is a spec defect the implementer can only satisfy by improvising a different mechanism. State what the mechanism does NOT recover when today's behavior already loses it, and place a straddling item's load-bearing state before the fallback boundary. (Witness: a plan review caught a seeding contract promising recovery of post-boundary bullets the heading-reset re-scan skips; only reviewer simulation of the real parser state machine exposed it.)
- **Shared-seam overlap:** given a plan whose `Files:` paths overlap a sibling open plan's `Files:` paths on the same file section, the authoring session adjudicates the seam before finalizing and records the disposition in `## Assumptions` naming the sibling plan. The three dispositions: re-anchor on the sibling's landed form when the sibling already executed; declare the header execution dependency under the Seam rule when both plans are open; drop the duplicated span as already covered when the sibling's landed form already delivers the edit. The posture is advisory: the adjudication adds no gate, validator, or refusal; an unadjudicated seam is a review finding, never a mechanical stop.

**Pre-finalization self-check:** before you call a plan ready, answer:

1. Was `review-plan` run for this plan?
2. Does the latest review record exist?
3. Does it say `ready=yes`, or does the plan carry accepted `## Residual findings`?
4. Are there zero unresolved blocking findings?
5. Does any material grill question or scope-extension decision remain open (any `open:` receipt in the decision-points trailer)?

**Readiness check:** before you say the plan is delivered, run `python3 scripts/plan_readiness.py <plan-path>`. Exit 0 with `OUTCOME: pass` means the plan has a task heading, is not under `rejected/`, meets the cause-gate rule when it is in Gate scope (see the `root-cause` skill), and its latest round says `ready=yes`. Exit 1 names the failed condition: report it by name and do not call the plan delivered. On `needs-operator:`, stop and report the `needs-operator:` text as printed (a question file path or a reason; resolve it through the `root-cause` skill); never start a review round to clear it. Exit 3 is a tool error, never a verdict. `python3 scripts/plan_readiness.py --pre-round <plan-path>` checks the plan shape only and may run before the first round. `execute-plan` and `done` call the same check. A plan that exists only in conversation is not ready.
