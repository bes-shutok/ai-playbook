## Investigation Quality Requirements

When a plan investigates "is X handled correctly?" or "does the system correctly handle Y?", code inspection alone is INSUFFICIENT. The investigation tasks must include ACTUAL data trace verification:

1. **Trace the user's specific case:** For the exact reported scenario, verify the full data flow. Trace it from source CSV/database to the final output. Do not rely on code inspection alone.
2. **Verify output matches source classification:** the source report can show "Loss" while the output shows "Gain". Then the investigation is incomplete. This holds regardless of whether code CAN handle negatives.
3. **Use grep/compare commands:** Include tasks like `grep "specific_value" source.csv` and comparison with actual output file content
4. **Cross-report validation for multi-source systems:** verify classifications match across ALL source reports before concluding correctness. This applies when data comes from multiple source reports. Document which report is authoritative when sources disagree.
5. **Failure consequence:** an investigation without data trace verification that concludes "no code changes needed" is INCOMPLETE. It must be redone.

**Task ordering:** use verification-first task ordering for investigation plans. Run code inspection, test execution, documentation review, and data trace verification BEFORE any implementation tasks. Skip implementation only after verification confirms correctness.

**Example:** a plan investigating whether the system correctly handles negative values must trace actual data. Find a specific entry in Source Report A (shows classification "Type X"). Compare it with the actual output cell value (shows conflicting classification "Type Y"). Identify why the discrepancy exists (for example, the system processes only Source Report B and ignores Report A). Code inspection alone cannot detect this mismatch.

## TDD Task Ordering

Plan tasks MUST be ordered so that failing tests come before implementation:
1. **RED tasks first**; write failing tests for the new behavior
2. **GREEN tasks after**; implement the minimal code to pass
3. **Refactor tasks last**; DDD extraction, naming, cleanup

Never place implementation tasks before their corresponding test tasks. Group related RED/GREEN pairs when tests and implementation are tightly coupled. In a stack plan (`plan-stack`), RED and GREEN are checklist items inside one task, never separate tasks or pull requests.
Order tasks so earlier tasks establish prerequisites for later ones in the same phase. This applies when a phase plan contains multiple code changes. For example, order retry semantics before activating new traffic paths.

**Pure-refactoring tasks (no new behavior):** use concise `- [ ]` action items instead of RED→GREEN cycles. However, the refactor can risk breaking unstated invariants (ordering, error attribution, mutable side effects, pre-condition checks). In that case add characterization test items in `given/expects` format. These run GREEN before the refactor and must remain GREEN after. Write them as `- [ ] Run → expect GREEN (characterization: captures existing behaviour before refactor)`, not RED→GREEN. Reference existing tests by class and method name where they cover the invariant. Add a new test only for invariants with no existing coverage.

**RED fixture validity:** RED checks are execution-selected. These obligations bind the checks execution selects, never plan-authored fixture inventory. When a plan pins a RED expectation, the pin is the observable witness. The selected fixture must be constructible against the real base shape. Build rows through the family's payload helpers; never index into a possibly-empty list. When the probe is expected to crash today, make the fixture exception-contained. Wrap it so the harness records a FAIL instead of aborting the run. Pin the fixture to a gate-unique assertion phrase so a pre-existing error cannot satisfy it (see user-level lessons #235).
The fixture can inject a mutation or an observation through a patched function. When it does, place the hook between the initial state read and the first check. Do this on BOTH the pre-fix and post-fix trees. Trace where the patched call runs after the planned fix, not only today. Otherwise the fixture can never turn GREEN (user-level lesson #258). **Twin sync tasks:** a twin sync task resolves the runtime twin's real path (the twin is the out-of-repo skill copy the agent loads at run time) before it prescribes or performs the write; when the real path lies inside the primary checkout (an aliased twin), the task writes nothing before the landing, the landing carries the bytes, and the task verifies the twin with `cmp` after the landing; a real-copy twin, or a link resolving outside the primary checkout and outside every other repository and run worktree, keeps the sanctioned sync write; a link resolving, or a real copy located, outside the primary checkout but inside another repository or a run worktree is not sanctioned; the task writes nothing and reports the unsanctioned target; a broken link performs no write and reports the unresolvable target.

## DDD Extraction

When a plan modifies domain types (value objects, entities, enums) in a large file (>1k lines), include an extraction-evaluation task. The task evaluates extraction to a dedicated domain module. Specifically:
- If the affected types form a cohesive aggregate, propose extracting them to a new module under `domain/` or `application/`. A cohesive aggregate means related domain types that work together.
- Place the extraction task AFTER the GREEN tasks (implementation works) but BEFORE the final validation task.
- The extraction task must verify no circular imports and update all import paths in tests and production code.

## Runtime deployment scope

`Investigation Quality Requirements` covers evidence tracing, `TDD Task Ordering` covers test sequence, and `DDD Extraction` covers domain-type extraction; none covers runtime deployment scope.

When a repository has an explicit runtime manifest and a task adds or splits a script imported by a deployed entry, include the manifest file and script path in the task's `Files:` list, ensure the manifest admits the script, and require the repository's deployer and import-closure verifier in validation.
