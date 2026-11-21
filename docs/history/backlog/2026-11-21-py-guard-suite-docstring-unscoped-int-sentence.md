# Backlog: test_py_guard.py docstring's signal sentence stays unscoped and mis-describes the pins

- **Filed:** 2026-11-21, guard-header-int-claim-overbroad authoring closeout (r1-F1 residue capture via the certification-residual routing; filed as the covering plan's closeout rider)
- **Status:** open
- **Workflow:** backlog
- **Priority:** low
- **Class:** fix-class (documentation-in-code; one docstring sentence, body-named single surface with no open design choice, so ad-hoc-able by the eligibility test)
- **Origin class:** witnessed defect (r1 of the covering plan's review: the docstring's only INT wording is the unscoped "SIGTERM and SIGINT each kill the whole group before exiting", naming a SIGINT pin the suite does not carry - one signal test, SIGTERM-only; the SIGINT parametrization was reverted per the R1 receipt's finding 4)
- **Skill/step:** `scripts/test_py_guard.py` module docstring, the signal-trap parenthetical
- **Cluster:** docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md (the guard's dossier; this row owns the suite docstring's signal sentence, not the guard's behavior; sibling row 2026-11-21-guard-header-int-claim-overbroad.md owns the guard header's clause)

## Observed versus expected

Observed: the docstring's signal sentence reads "the signal trap (SIGTERM and SIGINT each kill the whole group before exiting; the pinned child's spawned grandchild makes a pid-only kill red...)" - an unscoped INT claim naming a pin that does not exist (the suite has one signal test, SIGTERM-only; a backgrounded wrapper inherits SIGINT ignored and survives an INT entirely, UL#572). Expected: the docstring scopes INT to the pinned foreground launch (the suite drives the wrapper in the foreground, where the trap fires) and names the backgrounded-INT no-op beside the untrappable-SIGKILL residual, matching the guard header's corrected sentence.

## Suggested direction

One docstring sentence: "the signal trap (SIGTERM kills the whole group in the pinned foreground launch; a backgrounded wrapper inherits SIGINT ignored and survives an INT entirely - UL#572 residual beside the untrappable-SIGKILL residual)". Comment bytes only; no pin or test change. The covering plan (docs/history/plans/2026-11-21-guard-header-int-claim-overbroad.md) deliberately leaves this surface out: suite-file edits sit outside its entry's scope arms (arm 2), so this row carries the residue.

**Dedup probe:** Searched open backlog filenames and bodies for `py_guard docstring`, `suite docstring signal`, `SIGINT pin`, and `backgrounded INT`. Nearest matches: docs/history/backlog/2026-11-21-guard-header-int-claim-overbroad.md (the guard header's clause - a different surface, same falsity class) and docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md (the guard's behavior dossier). No row owns the suite docstring's sentence; retain separately.
