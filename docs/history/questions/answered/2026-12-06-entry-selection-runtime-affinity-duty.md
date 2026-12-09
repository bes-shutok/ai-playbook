---
asked: 2026-12-06
for:
  - docs/history/backlog/2026-12-06-entry-selection-ignores-runtime-affinity.md
  - docs/history/plans/2026-12-09-entry-selection-ignores-runtime-affinity.md
answer: "ok"
---
# Question: may the runtime-affinity selection rule land as small priced net growth across the three maintenance files and the entry format?

## Words used

- **Affinity-held skip**: a recorded skip at selection time: the picking session's runtime does not match the runtime surface the entry's or plan's work names, so the unit is left for a session that owns the named primitives; the skip names the runtime, like a claim-held skip names the holder.
- **Runtime surface**: the runtime-specific primitive a unit's work binds to; the maintenance overlay files name them (the claude overlay names the claude context checkpoint tool, the codex overlay names codex-side tools).
- **Step 3 Urgency ordering**: the single home for work selection across author, exec, and dual modes in `agents/skills/maintenance/decisions.md`; it ranks candidates by blockers, urgency, origin class, recurrence, and age tie-breaks, and never consults runtime capability.
- **Selection sentence**: the lean arm this question prices: one clause in the Step 3 Urgency ordering and its authoring and executing mirrors, making a runtime-bound unit affinity-held for a session whose runtime does not match the named surface.
- **Affinity line**: an optional prompt-entry format field (runtime: claude, zcode, codex, or any) that an emitting run writes when the work binds to a runtime surface; selection reads the field first and prose tool names second.
- **Authoring corollary**: the authoring blueprint clause that a plan whose execution binds to another runtime's primitives names the intended executing runtime in its Assumptions block.
- **Small priced net growth**: the standing default recorded 2026-12-04: such growth proceeds without a per-case ask when every admission test passes.
- **Standing policy file**: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`; it settles the small priced net growth class and keeps the operator-only classes asking.
- **Machinery admission protocol**: the repository guidelines rule that new machinery needs a witness: an incident from a project other than this repository, or an answered question file that approves it; an incident inside this repository alone never qualifies.
- **Witness**: that approving record. The only witnessed instance of this failure class is inside this repository (the 2026-12-06 walk and the operator's stop directive), so the witness test cannot pass without an operator answer.
- **`agents/skills/maintenance/decisions.md`**: the file holding the Step 3 Urgency ordering; the selection sentence's primary home.
- **`agents/skills/maintenance/template-authoring.md`**: the authoring blueprint; the authoring corollary's home.
- **`agents/skills/maintenance/template-execution.md`**: the execution blueprint; the executing-side skip clause's home.
- **`agents/skills/maintenance/guards.md`**: the guard file option 2 would extend; it holds no runtime check today.
- **`docs/history/prompts/plan/`**: the plan prompt directory; the entry format's surface and the Affinity line's reading point.
- **`runtime_id`**: the field the state file's children entries have carried since the 2026-09-10 runtime-agnostic execution stream; the data half of affinity, still unwired into selection.
- **`scripts/cause_check.py seen`**: the counting command for repeat-offender surfaces; its counting semantics live in the root-cause skill.
- **Repeat-offender surface**: a surface named by three or more rows and plans in 60 days; `agents/skills/maintenance/decisions.md` is one, with 65 matching records counted by `scripts/cause_check.py seen`.
- **A1**: the root-cause ask condition that applies when no lean option fixes the cause because the fix must add machinery or grow the harness.
- **`Resolution: operator`**: the plan-header value a landed fix carries when an operator answer backs its growth; the value the future plan cites this question for.

## Options

Recommended: Option 1, approve the selection sentence package as small priced net growth.
Why: it is the smallest arm that fixes the witnessed cause; the entry field and the corollary make the signal readable at selection time instead of buried in prose; all three arms price their admission fields in one change.

1. **Approve the net growth.** The selection sentence lands in the Step 3 Urgency ordering and its authoring and executing mirrors, the Affinity line joins the prompt-entry format, and the authoring corollary joins `agents/skills/maintenance/template-authoring.md`; byte growth paid by same-file tightening; the future plan carries `Resolution: operator` citing this question, with the admission fields recorded in it: witness this answer, expected catch every cross-runtime selection of a runtime-bound unit, false-positive cost one recorded skip line per runtime-neutral unit, review 2027-03-06.
2. **The heavier machinery arm.** An affinity guard in `agents/skills/maintenance/guards.md` beside the existing guards, wiring `runtime_id` into selection. Same witness requirement, higher cost and surface count; priced only if option 1's sentence proves insufficient in review.
3. **Record-only, no text change.** The row stays as documentation; nothing is wired. The class persists: the next runtime-bound entry or plan is picked by whichever session walks the directory, and the witnessed authoring-then-stop cycle can repeat.

## What happened

The investigate pass on the row found: the Step 3 Urgency ordering (introduced 2026-12-01 as the single home for work selection) ranks by urgency and claim state only; the prompt-entry format records runtime bindings as prose tool names; `runtime_id` has sat unwired since September. On 2026-12-06 a ZCode maintenance session selected the claude-overlay context-meter entry by the standing order, authored its full plan through two review rounds with four ready=yes worker verdicts, and was stopped by the operator: the entry's witness work binds to the claude context checkpoint tool, which only a Claude-runtime session owns. Seen on the selection surface: 65. No open plan prescribes the remedy. Every fixing arm adds a duty sentence or a record field to harness text, so no lean option exists, and the standing default for small priced net growth cannot apply because its admission tests include the witness and the only witnessed instance is inside this repository. That is ask condition A1, so the decision is yours.

## Why it matters

Without an answer the row parks with the class live: any session of any runtime can pick a runtime-bound entry, author it secondhand, and hand the plan to the next picker with the same blindness. With option 1 the selection rule asks the runtime question once, at the same place it already asks the claim question, and the skip is one recorded line naming the runtime.

## What I tried

- Stage 0 sweep of the open backlog: no uncovered sibling shares the mechanism; single-origin scope.
- Archaeology: the ordering's introduction record (5a5e9bac3, 2026-12-01) shows runtime capability was never in its scope; the runtime registry stream (80cc535db, 2026-09-10) predates it and was still not consulted into it.
- Seen computed by `scripts/cause_check.py seen` over the three surfaces: 65 matching records.
- Coverage search over the open plans root: no plan task prescribes the remedy.
- Alternatives priced: no lean option exists (all fixing arms grow harness text); the guard arm rejected as the heavier family; record-only rejected as non-fixing.

## Examples

The witnessed walk: the session picked the claude-overlay entry by the oldest-basename tie-break, authored the plan with no-primitive fallback clauses, and carried four ready=yes verdicts before the operator stopped it; the probe tool is named in the claude overlay header the entry itself cites. The skip the selection sentence adds would have read: affinity-held, named surface claude, left for a Claude-runtime session.
