Status: open
Priority: high
Class: fix-class
Origin class: session witness (22:39 WET authoring carrier pre-review pins sweep; 2026-11-20)

## Step 1.2 pre-prompt task-scope digest pin lags the landed paragraph rewrite

Skill and step: `scripts/check_maintenance_pins.sh` pin "Step 1.2 pre-prompt task-scope
digest record (region-scoped)" over `agents/skills/execute-plan/implementation-loop.md`.

Observed: landing 84b29bb66 (2026-11-20 20:50 WET, the maintenance-loop hardening stream)
rewrote the Step 1.2 pre-prompt paragraph in the execute-plan module split (the old
"Task-scope digest record (before the prompt)" paragraph became "Pre-prompt scope and
effect record: before dispatch, the parent records `task_scope_digest` ..."), and the
region-scoped pin still greps the pre-rewrite sentence ("before a new worker receives
its prompt, the parent records that task"), so the pin fails on main and fails every
authoring pre-review pins sweep.

Expected: the pin's grep operand re-points to the landed canonical phrase (the pin's
obligation, record the task-scope digest before dispatch, is preserved verbatim by the
new paragraph), or the landing's owning lane rewords the paragraph back; one of the two
in the same change, with the pins suite green.

Evidence: `bash scripts/check_maintenance_pins.sh` exits 1 with this single line on
main (verified 2026-11-20 ~23:15 WET); the sibling FINAL STEP prefix pin from the same
landing was text-repaired in the regreen commit riding this session (the pinned phrase
was collateral, the certified plan never names it); this pin's paragraph rewrite is
deliberate (it carries the capture-effect-evidence machinery), so the text-restore
direction does not apply.

Environment: playbook repo, 2026-11-20, vendored copy equals the repo copy at edit time.
