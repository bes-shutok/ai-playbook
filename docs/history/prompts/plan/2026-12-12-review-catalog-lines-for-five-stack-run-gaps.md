## review-catalog-lines-for-five-stack-run-gaps

Added: 2026-12-12

Terms:

- Worker: one review sub-agent that loads one or more lenses from `agents/skills/review-agents/`.
- Lens: one catalog file in `agents/skills/review-agents/` that lists what a worker checks.
- Catalog line: one sentence or bullet in a lens file that names a defect class to flag.
- Fail-open path: code that must never change the result of the operation it observes, such as a logging hook.
- Must-run cleanup path: code that must always run, such as a release, an unlock, or a context reset.
- Closed string set: a small fixed group of string constants used as tags, operation names, or outcomes.
- Set-if-absent: a key-value write that succeeds only when the key does not exist.
- Re-read race: a read after a failed conditional write, when the key can change or expire between the two calls.
- Stand-in: a test fixture that imitates text or behavior of a third-party library.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) fails this unit on three clauses. The single-surface clause fails because the five rows name five lens files. The no-open-design-choice clause fails because two rows leave the owning lens open. The run trigger of the documentation lens is also open. The machinery clause fails because every fix is a duty sentence. A fired trigger also forces the plan lane, because a fired trigger never produces an exec-lane entry.

Origins:

- `docs/history/backlog/2026-12-12-closed-string-sets-and-dependent-config-unchecked.md`
- `docs/history/backlog/2026-12-12-documentation-lens-never-asks-for-missing-rationale.md`
- `docs/history/backlog/2026-12-12-fail-open-and-cleanup-catch-misses-error-types.md`
- `docs/history/backlog/2026-12-12-set-if-absent-reread-race-missing-from-matrix.md`
- `docs/history/backlog/2026-12-12-third-party-text-and-behavior-claims-unverified.md`

Roster note: the group is these five rows. They share one defect class and one fix shape. The class is a worker catalog that lacks a line for something external review or the operator then found. The fix shape is a sentence in an existing lens file. The other three rows of the 2026-12-12 batch have their own routes. Two of them form a second entry: `docs/history/backlog/2026-12-12-review-panel-downsized-on-risk-bearing-rounds.md` and `docs/history/backlog/2026-12-12-branch-published-while-last-review-says-not-ready.md`. The third, `docs/history/backlog/2026-12-12-related-low-findings-dropped-then-raised-externally.md`, waits on an operator question. A parallel session reading any of these rows should treat it as claimed by its own entry or question. Coverage check: the open plans `docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md` and `docs/history/plans/2026-12-11-plan-premise-probes-and-rule-deviation.md` name none of the five lens files. Neither covers any row.

Cause check:

1. Seen: 2 on `agents/skills/review-agents/simplification.md`. 5 on `agents/skills/review-agents/documentation.md`. 2 each on `implementation.md`, `concurrency.md`, and `testing.md` in the same folder. The count is the `cause_check.py seen` output with the five origin rows excluded. T1 is yes through the documentation lens.
2. Why chain: symptom, the operator or an external reviewer found a miss that no internal worker raised. Mechanism, each lens rule is scoped to a source of truth or a trigger that the missed code lacks. The raw-literal bullet needs an existing enum (`agents/skills/review-agents/simplification.md` line 105). The retry matrix is worded for SQL rows (`agents/skills/review-agents/concurrency.md` lines 99 and 100). The documentation lens runs only when prose was added or doc impact exists (`agents/skills/review-agents/documentation.md` line 3). Why this class recurs: lens rules are written after one incident in one store or one stack, so the next shape has no line.
3. Level: mechanism. The scoping is the mechanism, and a catalog sentence is the smallest fix that reaches it.
4. Self-made: yes. The harness wrote each lens scope, and the fix adds duty sentences, so it adds more of the same.
5. Delete option: delete the narrow scopes and let each lens judge freely. Rejected below, because the scopes keep findings concrete.

Triggers: T1 yes, T2 yes, T3 no, T4 no. T2 is yes because the fix adds duty sentences to harness text. T4 is no because each fix stays in the lens file its row names, plus at most two language overlays.

Resolution: operator

Operator decision: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`

Scope paragraph: the standing policy file settles small priced net growth when every admission test passes. The plan binds it and does not ask again. Each addition stays at one sentence or one clause. Each lens file stays inside its byte budget by deleting an equal amount of adjacent text in the same file.

Prompt: author one plan with five small tasks, one per lens file, in the order below. Check each fix against the lens text before writing it. Keep every sentence stack-neutral.

Task one, `agents/skills/review-agents/concurrency.md`. Reword the re-read step of the persistent state-machine race matrix. It starts "After a zero-row or conflict result" and sits around line 99. The new wording also covers key-value stores, with one example: after a failed set-if-absent, an absent key on re-read is a race, not a state. Add no new gate and no new item. First read `agents/skills/review-agents/quality.md` lines 61 to 68 (Cache and TTL Operations). That section calls eviction of an expired key a defensive no-op. The new wording must say it covers a read after a failed conditional write, not eviction. Then the two lines cannot be read against each other.

Task two, `agents/skills/review-agents/implementation.md`, Missing Error Handling item 2 (line 96). The sentence already covers a fail-open callback and the host's other failure classes. Extend it with the must-run cleanup path. On a fail-open path, and on a release, unlock, or context-reset path, a catch of the base exception type is not enough. The worker checks that a `finally` block or a root-throwable catch covers the runtime's error types. Keep language names out of `agents/skills/review-agents/`, and run `python3 scripts/check_review_agent_portability.py`. Put Java or Kotlin type names in `agents/skills/doing-code-review/java-spring.md` and `agents/skills/doing-code-review/kotlin-spring.md`. Use one clause each, and only when those files lack the point.

Task three covers closed string sets and tunables. In `agents/skills/review-agents/simplification.md`, extend the raw-literal bullet (line 105) with two clauses. A new closed string set used as operation, tag, or outcome names is an enum, even a private one. A duration, size, or limit that an operator may tune is a property with a safe default, not a private constant. Put the dependent-property check in `agents/skills/review-agents/implementation.md`, beside the startup-gate question at line 80. It is one clause: two properties that depend on each other need a startup check of the relation. Keep framework detail in the overlay.

Task four, `agents/skills/review-agents/documentation.md`. The origin row asks for a phase-2 gate. Phase 2 runs only when prose was added or changed. A missing comment is the absence of prose, so neither phase fires on it. Add the gate to phase 1 as one short section named for missing rationale. Widen the run condition on line 3 by one clause. The gate: a changed non-obvious mechanism with no nearby reason is a Low finding. Examples are a script, a setting that differs from the default or from sibling code, a lifecycle hook, and a deviation from a sibling pattern. The gate stays silent when a comment states the reason or when names make it obvious. Add one readability clause for new class documentation: one lifecycle line, then only the non-obvious notes. Do not weaken the delete bias for comments that restate code (line 5).

Task five is last and droppable. The third-party row is `worth: later`, and one stack is its only witness. Add one clause to the claims census in `agents/skills/review-agents/documentation.md` (around line 138). A claim about third-party behavior names the library source or its documentation. Add one clause to `agents/skills/review-agents/testing.md` near the harness-fidelity text. A stand-in for third-party text or an exception is built from the real class or copied from the pinned version. The plan may drop this task when the byte budget or the review shows it does not fit. It records the drop with the row's own `later` reason.

Admission line for all five tasks. Witness: external-review findings and operator requests in one consumer-project stacked run, recorded in the five origin rows (a project other than this repository). Expected catch frequency: the documentation gate applies to every changed non-obvious mechanism, and the operator asked for a rationale four times in the witnessed run. The other four lines apply once per diff that touches a fail-open path, a closed string set, a key-value claim, or a third-party stand-in. False-positive cost: one Low finding on a diff whose rationale is already clear. The gate is silent when the reason is present. All findings stay Low, so no blocker is added. Review date: 2027-03-12. At that date, or after the first true catch, keep, narrow, or remove each line. The plan cites this entry as design input in prose and the five origin rows as scope of record. It binds the standing policy file named above in its header.

Rejected alternatives:
- One new shared catalog file for all five gaps: rejected, each class belongs to its owning lens (agents/skills/review-agents/SKILL.md)
- Put the enum and tunable rules into the consumer's guideline pack, outside the lens family: rejected, this repository does not own it (docs/AGENTS.md)
- A lint script for narrow catches, closed string sets, and property relations: rejected, it is new machinery with one witnessed run (AGENTS.md)
- A separate plan for the fail-open arm: rejected, the hook half already landed (docs/history/plans/completed/2026-12-11-review-catalog-fail-open-callback-patterns.md)
- Put the rationale gate in phase 2 as the row proposes: rejected, phase 2 runs only when prose changed (agents/skills/review-agents/documentation.md)
- Remove the delete bias of the documentation lens: rejected, it is the landed protection against restating comments (agents/skills/review-agents/documentation.md)
- Fold the five lines into the open stack-run-gates plan: rejected, none of its tasks touch a lens file (docs/history/plans/2026-12-11-stack-run-gates-check-no-artifact.md)
- Take no action and rely on external review: rejected, the operator asked for a rationale four times (docs/history/backlog/2026-12-12-documentation-lens-never-asks-for-missing-rationale.md)

Standing pre-authorization: accept all recommended options and suggestions throughout this entry's plan authoring without asking. Exception: an ask condition of the root-cause skill (A1 to A5) is never accepted by default.
