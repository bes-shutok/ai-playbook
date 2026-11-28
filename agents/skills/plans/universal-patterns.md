## Universal Patterns

Core plan quality principles applicable across all projects and languages:

- **Gist & Examples section**: Every plan must include a human-readable "Gist & Examples" section. Put it directly after `## Why` and before `## Outcome`. The section explains what changes (plain language) and why the change is needed (problem statement or context). It shows concrete input/output examples of before and after behavior. It lists the edge cases that motivated design decisions. This serves as the on-ramp for both implementers and reviewers who need context before diving into tasks. The Gist is the main user-readable part of the plan. Walk at least the happy path as a concrete scenario. Use clearly separated **Before (today)** and **After (this plan)** paragraphs. Both paragraphs name the same trigger and show the different outcome. A terse one-sentence before/after pair is not enough (user correction 2026-09-05).

- **Evaluation Criteria section**: every plan must include an "Evaluation Criteria" section. It defines how quality will be assessed for the final product. List quality dimensions (correctness, performance, maintainability, security, test coverage, observability) with specific checks or metrics for each. Include **Done when** criteria for repository implementation. Include **Ship when** conditions for deployed, cross-team, or human-owned evidence. Criteria must be precise and verifiable. Do not write vague statements like "it should work". Write concrete tests, commands, metrics, or named release conditions.

- **Core concepts**: Edge cases are boundary conditions requiring explicit handling. Negative requirements state what must NOT be done. Acceptance criteria give the definition of done. Validation sequence is the ordered steps in which processing must occur.

- **Pattern-specific specifications**: Use exact pattern matching with start/end anchors (not `startswith()` or broad regex). Include examples of what NOT to match. State explicitly what is out of scope.

- **Data classification specifications**: define the source of truth, list explicit exclusions with reasons, and specify fallback behavior. Handle edge cases (collisions, ambiguous values).

- **Error handling specifications**: state what exception type to raise. State what cleanup must occur before re-raising. State what must NOT happen (silent continuation, partial output).

- **Pre-computation bug pattern checks**: before finalizing tasks that process data, verify each pattern below. Check unit verification (correct units). Check temporal gating: earlier events cannot consume later state. Check empty string handling (aggregation min/max filters). Check boundary values (tests at the exact threshold). Check zero-cost propagation (flagged with review reason). Check fee/completeness (all components included). Check error scope (row-level parse errors caught per-row).

- **Stateful helper contracts:** a helper can mutate shared state (dict, set, deque passed by reference). In that case list ALL mutated parameters in the signature spec. Include parameters mutated as side effects that do not appear in the return type. A helper signature that omits a mutated parameter is an incomplete contract and will produce incorrect extraction.

- **Observable witness format**: every behavior or safety claim a task owns uses the `given/expects` witness format. The format is: given <scenario/inputs>, expects <observable outcome>. Include the happy path and negative outcomes (what must NOT happen). Include edge case outcomes (boundary conditions) and error path outcomes (exception handling and cleanup). The witness names observable behavior, never test identities. Execution selects the verifying tests, fixtures, and commands from repository evidence. A plan that guesses them carries inventory review finds without improving the witness. The plan must be readable without opening any test file.

- **Boolean / Optional multi-row mutators:** a port or adapter method can return success/failure from a CTE or multi-statement write. In that case always add a negative `given/expects` IT. The IT covers a failing call (wrong id, wrong status, stale token) and unchanged persisted state for other rows. See **Validation Commands (authoring rules)** item 5. Incident reference: `promoteToActive` superseded ACTIVE while returning `false` on a missing BUILDING target.

- **Integration testing requirements**: for multi-step pipelines, include integration tests that exercise the full flow. Do not stop at unit tests for individual components.

- **Boundary test checklist**: When implementing threshold-based logic (>=, <=, >, <), always include tests at the exact boundary value. Off-by-one errors at boundaries are common sources of incorrect behavior.

Projects with detailed plan quality guidelines should document them in `{guidelines_path}` or a named architecture/maintenance doc. Do not use `docs/domain/` or `docs/<module>/` on migration-complete company services. The generic skill provides only the universal patterns above.
