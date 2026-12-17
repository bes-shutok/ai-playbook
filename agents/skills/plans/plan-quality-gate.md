## Plan Quality Gate

**Plan-created, before-first-review report:**
Report the plan title, the five-line gist, and its declared execution budget.
Run this report after the plan file is created and before its first `review-plan` round.
The five lines are `Title`, `TLDR`, `Before`, `After`, and `Edge cases`.
Use the plan title for `Title`.
Use the required `TLDR:` line in `Gist & Examples`.
Use matching `Before`/`After` entries there, or `none stated` when they are absent.
Use explicitly named edge cases or named-boundary handling, or `none stated`.
Copy or summarize without adding claims.
Report the declared execution budget verbatim, or `undeclared` when the plan has no execution budget declaration.
Repeat the same gist and budget in the final report of the authoring session.
This material is advisory only: it never blocks the run or stops the loop.
Directive D-6 remains intact.

**Pre-review text-policy sweep:**
After the last plan-file write and before the first `review-plan` round, run from the placement root:
`bash scripts/check-no-em-dash.sh added-lines --base <the branch point this run started from>`.
The plan file is normally checkpoint-committed, so bare `added-lines` scans nothing.
Also run `bash scripts/scan-public-hygiene.sh`.
Also run `python3 scripts/plan_readiness.py --pre-round <the plan path>`; lesson 386 rule (a) is the order's home.
Gate the first review launch on the exit codes of all three checks.
Also read each completed plan header field for unresolved template tokens such as `<slug>`, replace a literal `YYYY-MM-DD` with its concrete date (plan-format.md tolerates it but prefers the date), and keep the field-defined `r*` series glob in `Plan review record:` (origin: docs/history/backlog/2026-12-09-plan-readiness-unrendered-placeholder-gap.md).
After every fold batch, re-run the probe before the next round or the certification attempt; lesson 386 rule (b) is the rule's home.
The structural failure modes below include the move audit (file and symbol moves).
A refusal is fixed as a plain pre-review edit, never discovered post-certification.
When the plan's decision names a question file, add the new plan's path to that file's `for:` list with `cause_check.py add-for <file> <path>` (repo copy first, then the deployed copy when the repo copy has no `add-for`). Witness: the answered approval docs/history/questions/2026-11-29-plans-authoring-backfill-duty-line.md (option 1, 2026-11-29); the four witnessed bites are recorded on corpus lesson 528; review date 2027-02-27.
This step composes existing scripts and one header read at an earlier boundary; it adds no new gate.

**Budget gate:**
Run the Budget gate here per the Budget gate section before each `review-plan` round launch.
On a pause the run stops at this boundary.
On a continue with a trusted binding reset epoch, schedule the same standing resume watcher per the Budget gate section.
That branch is the known-binding-only branch.

Before finalizing a new or updated plan, run the `review-plan` skill as a sub-agent.

**Execution:**
Launch a sub-agent with the `review-plan` instructions.
It runs the five-worker panel from `review-agents/review-panel-selection.md`.
Workers load several lenses and launch no nested review agents of their own.

**Sub-agent prompt template:**
```
You are running the review-plan skill. Review the following implementation plan with the five-worker
panel from review-panel-selection.md. Apply severity-calibration.md and tell each worker to launch no nested review agents.

Follow review-plan Step 1 for source and direct-consumer reads. The plan file is READ-ONLY for you:
record findings only in the review record, never edit the plan.

Runtime discipline: emit a tool call or progress message at least every 2-3 minutes; read files in chunks
of at most 400 lines; never run one command for longer than 60 seconds; on a rate-limit error from your own
tool call, retry that call once. Git discipline: no commits, branches, refs, stashes, or worktree
operations in the reviewed repository.

Classify every finding as Critical, High, Medium, or Low, with a separate blocking flag.

Write the plain-Markdown review record per review-plan Step 4 and review-staging (including `## Summary`
and the final `Verdict: ready=yes` or `Verdict: ready=no`). The check reads the file, not the chat reply.

<plan content here>
```

**Review severity:**
Use `review-agents/severity-calibration.md`.
Document inconsistency alone is Low.
Blocking is independent from severity.

**If the sub-agent has not finished within 15 minutes**, run an inline spot-check.
Use the same severity and blocking contract for it.
Use the delegated result when it arrives.

**Round cap with early exit and one final pass:**
The cap is 3 rounds (`review-plan` Round cap and exit).
A round with no unresolved blocking finding ends the loop early.
At the cap, fold the blocking findings and run one final pass, then stop.
Do not run a second clean full panel on the same plan bytes.

**After the sub-agent finishes**, take the findings from the record.
Do not re-run plan analysis inline.
These rules govern plan reviews only.

1.   Fold every accepted finding with `blocking: true`.
     Fold other material findings by consequence.
     A fold that changes a contract term must search the whole plan for the old term.
     Use the noun phrase, not a phrase with the verb.
     Fix every match before the next round.
2.   After each fold, check that every accepted fix landed in the plan text.
     A claimed fold that did not land is an error: record it and redo it.
3.   After a fold that changes the plan, the next round runs the workers that own the folded findings.
     It adds the blind `correctness-completeness` probe.
     The final pass uses the blind probe.
     It adds the prior round's workers that raised a Medium or higher finding.
4.   If a round says `ready=yes` and a later round says `ready=no`, stop launching probe rounds.
     Check the fold-induced dependency graph.
     For each moved symbol, fixture, or state field, find where it is created and removed, and who needs it.
     Fix every violation in one fold, then run the final pass.
5.   The review runs on the plan bytes at hand.
     A reviewer never edits the plan.
     If the plan changed outside the process during a round, review again.
6.   Plan headers refer to review records by file name prefix or glob (`...-r1.md` and so on).
     Never use an enumerated final round count.
7.   When a fold adds or tightens a cross-field rule, the next round probes both failure directions.
     One direction is a bypass fixture.
     The other is an over-blocking witness against every ordinary valid flow the rule touches.
8.   When the plan's test list grows by more than 50 percent across rounds, answer one question
     before the next fold. The question: are these cases testing the design or testing the pins?
9.   When fixes keep producing new findings, or the same root issue recurs, run `review-reconciliation` before the next panel.
     A cap alone does not trigger it.

**Ready for execution** means one of two things.
The latest review record says `ready=yes` with zero unresolved blocking findings.
Or the user has accepted the residual findings written in the plan under `## Residual findings`.
An open material question-round question or an unresolved scope-extension decision is not ready, whatever the verdict says.
Open the record and read the verdict.
Do not rely on the chat summary.

**Drafting mode:**

Conversational Plan Mode is a drafting mode, not a finished plan.
When the conversation cannot save, review, and finalize the plan artifact, say that review and finalization are pending.

Then verify these structural failure modes and fix them in the plan:

- **Current ownership:**
  If a prior phase extracted or renamed the owner of behavior, put new work in the final owner.
  Do not put it in the old location.
  Avoid "implement in A, then move to B" churn unless the refactor itself is the goal.
- **Coherent commits:**
  Each task ending in a commit must leave the code compiling.
  Do not split one required model/signature propagation across multiple commits when the intermediate state cannot compile.
- **Constructor-signature-change audit:**
  When a task adds, removes, or reorders a constructor parameter on an existing class, grep the whole repo for `new ClassName(`.
  Do this before you finalize the task.
  List every direct construction site explicitly, in production and in test.
  A compatibility method overload preserves *behavior* for existing callers.
  It does not preserve *construction* call sites.
  Those call sites still need the new argument to compile.
  For each listed site, state whether it exercises the changed method.
  A site that exercises it needs a configured stub proving the new behavior.
  A site that does not needs only an unconfigured mock.
  Before you call a test "unaffected", check whether it stubs or verifies the method the constructor change feeds into.
- **Right-layer tests:**
  Place failing tests at the layer that can observe the behavior.
  A mocked downstream collaborator cannot verify logic owned by that collaborator.
- **Side-effect safety:**
  When you add a guard around an irreversible side effect, specify failure semantics explicitly.
  Cover claim/confirm/release, fail-open/fail-closed, and TTL.
  The semantics must keep retries from skipping work that never succeeded.
- **Existing constants and config:**
  Verify whether metrics, properties, flags, or key prefixes already exist before planning new ones.
  Reuse existing names unless the RFC requires a new external contract.
- **Validation minimality:**
  Avoid redundant validation commands.
  Prefer the narrowest command that proves the task.
  Prefer a final scoped `verify` when it subsumes compile/test.
  But never narrower than the two-tier Review Scope (see **Validation Commands (authoring rules)**).
- **Review scope completeness:**
  Explicit must-fix covers all task `Files:` entries.
  The plan-related extension policy is stated.
  Validation breadth matches the contract changes the plan introduces.
- **Claim-to-task ownership sweep (the reverse direction):**
  The four claim sections are `## Gist & Examples`, `## Design Invariants (CR Guard)`, `## Evaluation Criteria`, and the Assumptions decision receipts.
  Every behavior or design claim in those sections traces to an owning task checkbox.
  Before the first review round, sweep those sections against the task list.
  The same pre-review boundary carries the cross-task trace sweep beside the claims sweep.
  The trace sweep has four named dimensions.
  The outcome trace: each user-visible outcome names its producer path and its emission point.
  The emission point sits before the consuming decision.
  Write the word `none` when there is no timing dependence.
  Each outcome also names its implementing file and section, and gives a scoped verification pin.
  The Ship-when trace: a condition the author classifies as a release gate or an operations follow-up names its accepted class.
  The class is `EXTERNAL_RELEASE_GATE` or `OPERATIONS_FOLLOW_UP`.
  It also names its evidence owner, a measurable closure condition, and its evidence sources.
  Each evidence source traces to an explicit task output.
  A routine completion condition states none for the class.
  It keeps the evidence-owner and closure checks.
  The validation trace: every scoped changed file appears in the validation battery.
  A scoped changed file is a file in a task's `Files:` block or in the Review Scope must-fix list.
  For each scoped non-Markdown path, run an explicit em-dash scan and a public-hygiene scan.
  Run the hygiene scan in files mode with the repository root set.
  The shared-state trace: apply the fold contract-term rule above at this sweep boundary.
  Apply it to every shared lifecycle state term across all task sections.
  For a legitimate multi-state cutover, apply it per task phase.
  No correction to one task may leave another task describing a different state.
  The review-side closure matrix runs task-to-artifact.
  A claim with no owning task survives every per-task gate silently.
  It surfaces only as a mid-loop blocking finding (witnessed at r1).
- **Language-specific testing traps:**
  Before you finalize test tasks, link to the language guidelines for this project in the plan header.
  Use the project's files, for example `kotlin_guidelines.md` and `python_guidelines.md`.
  The implementer then has the relevant silent-failure patterns at hand.
  For metrics coverage, also link to the applicable company or project guidelines.
- **Branch count verification:**
  When you specify helper extraction from a branching function, count all conditional branches in the function body.
  Do this before you write the task.
  An incomplete branch list silently omits emission paths.
- **Move audit (file and symbol moves):**
  When a task moves symbols between modules, grep the whole test tree for every patch idiom on the moved names:
  `monkeypatch.setattr(<module>, "<name>", ...)` and string-form `unittest.mock.patch("<module>.<name>")`.
  List each site; require same-commit retargeting to the new owning module.
  When the target checkout owns the missing-parent rule (`docs/maintenance/development_lessons.md` lesson 495; this repo does), also audit a prescribed file move to an absent parent, symbols or not: the task creates the destination first, unless it exists in the implementing checkout or an earlier task committed a file below it.
- **Recovery-claim feasibility:**
  When a task specifies a fallback, partial re-scan, or partial-recovery mechanism, apply this check.
  Trace the new fixture's given/expects through the SPECIFIED mechanism.
  Trace it against the real code before you finalize the task.
  A fixture expectation the mechanism cannot deliver is a spec defect.
  One example: recovery of content lying inside the malformed region a reset re-scan provably skips.
  The implementer can satisfy such a defect only by improvising a different mechanism.
  State what the mechanism does NOT recover when today's behavior already loses it.
  Place a straddling item's load-bearing state before the fallback boundary.
  Witness: a plan review caught a seeding contract promising recovery of post-boundary bullets.
  The heading-reset re-scan skips those bullets.
  Only reviewer simulation of the real parser state machine exposed the defect.
- **Shared-seam overlap:**
  A plan can overlap a sibling or named parallel plan on the same file section, shared methods, fixtures, or assertions.
  When both fixed revisions are available, compare those shared methods, fixtures, and assertions against their common base.
  Adjudicate the seam before you finalize.
  When the sibling revision is unavailable, record that the check waits and do not block review.
  Record the disposition in `## Assumptions`, naming the sibling plan.
  Re-anchor on the sibling's landed form when the sibling already executed.
  Declare the header execution dependency under the Seam rule when both plans are open.
  Drop the duplicated span as already covered when the sibling's landed form already delivers the edit.
  The posture is advisory.
  The adjudication adds no gate, validator, or refusal.
  An unadjudicated available seam is a review finding, never a mechanical stop.

**Pre-finalization self-check:**
Answer these questions before you call a plan ready:

1. Was `review-plan` run for this plan?
2. Does the latest review record exist?
3. Does it say `ready=yes`, or does the plan carry accepted `## Residual findings`?
4. Are there zero unresolved blocking findings?
5. Does any material question-round question or scope-extension decision remain open (any `open:` receipt in the decision-points trailer)?

**Readiness check:**
Run `python3 scripts/plan_readiness.py <plan-path>` before you say the plan is delivered.
Exit 0 with `OUTCOME: pass` means all of these hold.
The plan has a task heading.
It is not under `rejected/`.
It meets the cause-gate rule when it is in Gate scope (see the `root-cause` skill).
Its latest round says `ready=yes`.
Exit 1 names the failed condition.
Report that condition by name, and do not call the plan delivered.
On `needs-operator:`, stop and report the `needs-operator:` text as printed.
The text is a question file path or a reason.
Resolve it through the `root-cause` skill.
Never start a review round to clear it.
Exit 3 is a tool error, never a verdict.
`python3 scripts/plan_readiness.py --pre-round <plan-path>` runs at the pre-review text-policy sweep above.
`execute-plan` and `done` call the same check.
A plan that exists only in conversation is not ready.
