<!-- Focused suite-policy module: loaded ONLY after `run-setup.md` resolves `focused-never-full`. Never requires `suite-policy-full-before-final.md`. -->

# Suite Policy: `focused-never-full`

`run-setup.md` owns policy resolution and unresolvable stops. Shared per-task validation and intermediate stack-task rules stay in `implementation-loop.md` and `runtime-contract.md`.

## Final-boundary validation (Phase 2 and final stack-task)

At Phase 2 and a stack plan's final stack-task boundary, run only this scoped validation set:

- Run the plan's validation commands with fresh output.
- Run the relevant focused regression suites for the changed scope.
- Run the named repository gates resolved from the same authoritative test-guidance documents as the policy.
- Never run the full test inventory.

## Whole-inventory conflict surfacing

- Surface any plan command invoking the whole test inventory to the operator before running it.
- That covers any whole-test-directory run or whole-suite command at Phase 2, a final stack-task boundary, or whichever boundary first reaches it.
- Wait for operator direction before executing a whole-inventory command at that boundary.
