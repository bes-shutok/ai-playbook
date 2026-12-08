<!-- Full-suite policy module: loaded ONLY after `run-setup.md` resolves `full-before-final`. Never requires `suite-policy-focused-never-full.md`. -->

# Suite Policy: `full-before-final`

This module adds only `full-before-final` final-boundary rules on top of `run-setup.md`, `implementation-loop.md`, and `runtime-contract.md`.

## Final-boundary validation (Phase 2 and final stack-task)

- Run the complete repository-standard suite once at Phase 2 before entering Phase 3.
- In stack-task mode, run the complete repository-standard suite once at the final stack-task boundary before closeout.
- Never run the complete suite at intermediate task or stack-task boundaries.
- Resolve suite commands and any timeout caps from the target repository's test guidance or README.
- Record every executed suite command and its fresh result for the boundary.

## Incomplete boundary conditions

- Missing test guidance, an incomplete suite inventory, unavailable commands, or any suite failure leaves the boundary `incomplete`.
- Do not enter Phase 3 or close out a stack run while the boundary stays `incomplete`.
- After repair, rerun the boundary's required validation with fresh results.
