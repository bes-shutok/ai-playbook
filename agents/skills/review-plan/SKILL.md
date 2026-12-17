---
name: review-plan
description: >
  Review implementation plans for correctness, completeness, and risks. Orchestrates parallel
  sub-agents that analyze different quality dimensions of a plan document. Use when a plan is
  written or updated and needs validation before execution. Trigger phrases: "review the plan",
  "review plan", "check the plan", "validate the plan", "plan review".
---

# Plan Review

## Boundary

Use this skill to **review implementation plan documents** under `{plans_dir}/` (read path keys from `.ai-playbook/facts.md` per `using-skills` Step 0).

Do not use it for:
- code diffs (use `doing-code-review`)
- creating or editing plans (use `plans`)
- general premortem of ideas (use `premortem`)

## Readiness boundary

This skill decides implementation readiness, not implementation completeness. Block only when the plan has one of these:

- contradictory public behavior;
- an invariant with no owner or state path;
- duplicated security-sensitive ownership;
- observable behavior with no acceptance witness (a scenario with an observable outcome);
- an unsafe fallback, an ineffective safety or stop control, a known failing required-suite consumer, or an unbounded resource path;
- a declared driving force that contradicts the plan content;
- machinery (a gate, ledger, receipt, registry, or pin) added with no witness under the Machinery admission protocol in `AGENTS.md`;
- a trigger (T1 to T4) of the `root-cause` skill is `yes`, and the plan has neither `Resolution: lean` with `Cause evidence:` that the reviewer accepts, nor `Resolution: operator` with an answered `Operator decision:` file.

When that blocker is an unanswered operator question, report it once, do not fold it, run no further round for it, and end with `ready=no`: `scripts/plan_readiness.py` then reports `needs-operator:` until the operator answers. A reviewer who disputes the cause or the lean claim records a blocking finding with the pattern `architecture#symptom-vs-cause`. The fold (Step 5) is the one extra cause pass and adds no round. If the next round still disputes the same cause or lean claim, ask condition A4 of the `root-cause` skill applies: stop folding, change the plan to `Resolution: operator`, and write the question file. A plan in Gate scope with no `Triggers:` line is an ordinary declaration finding.

A plan with observable behavior witnesses is ready without test identities, path inventories, fixture details, or exact task commands. Their absence is never a finding on its own. Fixture mechanics, report mechanics, and rollout evidence are follow-ups, not blockers.

Declaration findings are ordinary (non-blocking) when the plan misses its driving-force line, its Gist summary, or its `Gate delta` line. A driving force that contradicts the plan content is blocking. Skill text that a change grows without a deletion is an ordinary finding; `scripts/skill_text_budget.py` is the instrument.

## Step 1: Load plan and context

1. Read the plan in full.
2. **Contract-consumer scope read:** start from the plan's named files (Review Scope, task file lists) on the pinned base (the shared base revision the plan and its landed dependencies sit on). For each material application, persistence, or operational contract change, follow it on that base to direct runtime entry points (including effective flag states for stop or fallback controls), exact-key, query, or format consumers, required tests, and live linked references (reusing `review-agents/documentation.md` Contract-impact closure), bounded to direct consumers rather than a full repository review.
3. **Modified-method audit:** for each existing method the plan changes, compute the new line count and nesting. Flag any method that would exceed repo complexity limits.
4. **Supersession map:** for each new class, enum, method, or table that overlaps existing code, check that the plan deletes the original or says why it stays.
5. **Closure check per task:** the task names its primary production classes and paths, states an observable witness for each behavior, names the invariants it keeps and the state transitions it adds, and holds any external release condition as Ship-when prose with a closure condition. Every task `Files:` path appears in the Review Scope inventory; apply `review-agents/testing.md` Evidence requirement to each decisive acceptance witness by naming an incorrect result that could still pass.
6. **Open decisions:** flag a task that implements one of several plausible designs with no recorded decision, and a cleanup plan with open ownership or history choices and no scope ledger.
7. **Tracker sources:** when the plan names a tracker issue, it records which sources were read. A deliverable that comes only from a linked ticket needs a recorded scope decision.
8. **Cause inputs:** read the origin backlog row, the investigate entry, the output of the `root-cause` skill's Seen command for the plan's surfaces (`python3 scripts/cause_check.py seen --repo . --until <plan date> <surface>...`; the Seen definition owns the counting semantics), the plan's `Cause evidence:`, and its question file when `Resolution: operator`, and pass them to the workers; the `design-simplicity` worker applies `architecture#symptom-vs-cause`.

## Step 2: Launch workers

Read `review-agents/review-panel-selection.md` for the panel. Launch the selected workers in parallel, in waves of at most three, each with a bounded wait (15 minutes). Retry a failed or timed-out worker once. A worker that still fails is recorded as failed. Then replace its lens or record degraded coverage. Never wait without a deadline. Launch the workers first on every runtime. Run the whole panel in-session, and record degraded coverage, only when the first launch wave and its retry both fail at session start, or when an answered question under `docs/history/questions/answered/` records that the runtime's launch fails at session start. Old review records never decide the path.

Each worker receives the full plan, relevant source excerpts, its lens catalogs, the project `CLAUDE.md`, and this framing: "You are reviewing an IMPLEMENTATION PLAN, not a code diff. Apply your pattern catalog to the changes the plan proposes." Repo-specific rules win over catalog defaults. Add two warning-only questions, never readiness blockers, each answerable in one line: "Are the plan's named files tracked and not ignored, and do its service or container witnesses name a runner with verified skip-or-error behavior before PR creation?" and "Does any plan decision contradict a stated repository rule; if so, is an operator decision recorded?" Report a conflict that has no recorded operator decision as a non-blocking Low finding; a conforming decision is not flagged. Output uses the shared fields of `review-agents/severity-calibration.md`. Workers launch no children and make no git changes in the reviewed repository. Each worker prompt spells every required catalog as its exact path (`review-agents/<catalog>.md`, severity calibration included); a catalog named by adjective alone invites a guessed filename.

| Worker | Lenses and plan focus |
|--------|-----------------------|
| `correctness-completeness` | `quality`, `implementation`: behavior, assumptions, wiring, compatibility |
| `testing` | `testing`: discriminating tests, negative paths, verification gaps |
| `design-simplicity` | `architecture`, `simplification`: dependency direction, replacement map, avoidable complexity |
| `contract-docs` | `documentation`, `consistency`: scope closure, contradictions, naming, stale references |
| `risk` | `security`, plus `concurrency` and `premortem` when signaled |

## Step 3: Synthesize

1. Merge duplicates. Keep distinct fixes. Name the contributing workers.
2. Set severity with `review-agents/severity-calibration.md`. `blocking` is separate from severity.
3. Drop findings the plan already addresses (reason `already-mitigated`).
4. A finding with no evidence or no concrete fix goes back to its worker once. Do not fill it in yourself.
5. When a finding quotes a literal from the plan, check that the plan holds that literal. Drop the finding when it does not.
6. When a finding turns on a runtime claim (an exception type, a return shape), run a one-line reproduction yourself before you accept it.

## Step 4: Write the record

Write one plain Markdown file per round per `review-staging` and `agent_workflow_guidelines.md` §45.10 (PR/review comment row):

`{reviews_dir}/YYYY-MM-DD-plan-review-<slug>-r<N>.md`

`<slug>` follows `review-staging`. Record Metadata, findings, and a Summary (recording checked direct consumer sources and each decisive witness expected failure). End with `Verdict: ready=yes` or `Verdict: ready=no` (`ready=yes` needs zero unresolved blocking findings).

Report to the user:

> Plan review r<N> complete: C critical, H high, M medium, L low.
> Review saved to `{reviews_dir}/<filename>-r<N>.md`.
> Ready for execution: Yes/No (requires zero unresolved blocking findings).

## Step 5: Amend the plan

1. Fold every accepted blocking finding into the plan before the next round.
2. Fold non-blocking Critical, High, and material Medium findings that show a concrete implementation risk. Treat non-blocking Low as optional.
3. Each folded behavior finding lands as an observable acceptance witness. Do not pin guessed commands or tests.
4. After each fold, check that every accepted fix actually landed in the plan text, that every task `Files:` path is in Review Scope, and that every Validation Command literal occurs in the task that prescribes it.
5. A finding in a completed history artifact is context: the fix points to the current source of truth and never edits the history.
6. Update the Triage line of each finding in the record.

## Round cap and exit

| Setting | Default |
|---------|---------|
| `max_review_rounds` | 3 |

1. Run round 1. A round with no unresolved blocking finding ends the loop early. If it follows a fold, that round is the final pass.
2. A round with blocking findings: fold them (Step 5), then run the next round, until the cap.
3. At the cap with blocking findings left: fold them, run **one final pass**, then stop. Do not start another round.
4. After the final pass, write each remaining blocking finding in the plan under `## Residual findings` with its consequence, or fix it. Report the residuals to the user. The user decides whether to execute.
5. When fixes keep producing new findings across consecutive rounds, or the same root issue recurs, run `review-reconciliation` before the next round.

Related findings follow `receiving-review` Backlog admission. Only findings not related to the plan become backlog items.

## Signal-to-noise rules

- Report problems only. No praise.
- No vague concerns. Name the component, data flow, or function.
- A plan claim that something is "inherited", "validated", or "already tested" is a claim, not proof. Re-check it against the real artifact.
- When a plan works on a real file, schema, or config, measure one property the code relies on (fence parity, key uniqueness, encoding, counts). Do not only restate the plan numbers.
- Evidence-gated: back correctness claims by reading the actual source file.
- No markdown formatting nitpicks on the plan itself.
- Apply the shared finding budget. A worker with no credible finding reports "No findings."

## Integration Points

### With `review-staging`
Defines the record layout and file naming. Read `{reviews_dir}` from `.ai-playbook/facts.md` (absent key or file: stop).

### With `plans`
`plans` provides the checklist inclusion rule to this skill. The `consistency` lens is its review home: an external prerequisite recorded as a task checkbox is a blocking defect. An owned one recorded under Ship-when with an evidence owner and closure condition is the accepted form. `plans` runs this skill in its Plan Quality Gate.

### With the plan readiness check (`scripts/plan_readiness.py`)
The check finds the latest round `*-plan-review-<slug>-r<N>.md` and reads its last `ready=` token. Use the file name from Step 4 so the round is found.

### With `review-reconciliation`
Run it at the Round cap and exit rule 5 trigger. This skill owns the follow-up review and does not accept the reconciliation result as a clean round.
