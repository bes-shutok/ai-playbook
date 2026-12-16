---
worth: yes
reason: the execution template never defines the claim slug, so a child briefed with the dated plan filename claims a name a parallel run's exact-name claim cannot see, and the two runs collide at landing
where: agents/skills/maintenance/template-execution.md
added: 2026-12-14
seen: 2
level: symptom
---

# Execution briefs derive the claim name from the dated plan filename

## Observed versus expected

Observed: the orchestrator briefed two execution children for plans whose filenames start with a date, and used the full dated basename as the slug (`exec/2026-12-13-racing-question-file-appends-corrupt-frontmatter-t1`). A parallel run had already claimed the same plan as `exec/racing-question-file-appends-corrupt-frontmatter-t1`. The exact-name check passed for the child, the two runs did not see each other, and the child's landing stopped on a rebase conflict after the plan had already landed.

Expected: the claim name follows the branch convention in use on disk (the date prefix dropped), and the claim check matches on the slug, so a peer's claim under the convention is seen before dispatch.

## Why it keeps happening

Symptom: the execution template writes `exec/<plan-slug>-t<N>` but never defines `<plan-slug>`. The orchestrator fills the placeholder from the plan filename, which carries the date prefix that the existing claims do not use.

## Possible remedies (for investigate)

- Define `<plan-slug>` in the template as the plan basename without its leading `YYYY-MM-DD-`.
- Have the claim check list `exec/*` and `plan/*` and match on the slug, not only on the exact name about to be created.
- Keep the template as is and rely on operator review of the brief (rejected: the defect recurred in the same run).

## Second witness (2026-12-14, a parallel exec run)

A second exec run took the same plan, `2026-12-13-racing-question-file-appends-corrupt-frontmatter`, within the same minute. Its claim branch was `exec/2026-12-13-racing-question-file-appends-corrupt-frontmatter-t1`, with the date prefix. A claim check that matches only exact names cannot see a claim with a different name. My own check of the undated name passed because no undated claim existed yet. Both runs wrote a full implementation of `cause_check.py add-for` on different branches, about 30 seconds apart. The claim did not prevent the duplicate because it was checked by exact name, once, at turn start, and not again right before the worktree was created. The first run to land won. The second run's landing stopped with "landed by parallel run". The dated branch and its worktree were removed afterwards.

The remedy list above still applies. A claim check must also match on the slug with any date prefix, and it must run again immediately before the claim branch is created.

## Witness: claim slug tied to the slug rule (2026-12-17)

Plan `docs/history/plans/2026-12-15-execution-brief-claim-slug-from-dated-plan.md`, Task 1 committed on `exec/execution-brief-claim-slug-from-dated-plan-t1` (commit recorded at landing). The task-branch entry in `agents/skills/execute-plan/worktree-first.md` (line 14, under Terms) now names `<plan-slug>` as `<PLAN_SLUG>` with the date-strip rule and the `run-setup.md` pointer. The claim sentence in `agents/skills/maintenance/template-execution.md` (line 24) points to that entry. The stale-claim parenthetical there now points to the Branch arm in `guards.md`, so the file shrinks from 44939 to 44905 bytes.

Claim names the edited text gives for the Gist examples: `2026-12-13-racing-question-file-appends-corrupt-frontmatter.md` gives `exec/racing-question-file-appends-corrupt-frontmatter-t1`; `foo.md` gives `exec/foo-t1`; `2026-12-13-foo/` gives `exec/foo-t1`; a takeover keeps `exec/<plan-slug>-t<N+1>`. The plan with a claim on disk, `2026-12-16-required-suite-global-deadline-pid-race.md`, gives `exec/required-suite-global-deadline-pid-race-t1`, which matches the branch on disk.

Result: the dated-name grep over `agents/` finds no match, and no `exec/` branch with a date prefix exists. The named suites (skill text budget, skill text duplication, execute-plan worktree bootstrap, harness policy contract, linked sync instruction contract, retry claim intent preservation) pass under the declared test venv, and the public hygiene scan and em-dash check exit 0.

Not added: a slug-matching claim check and a claim re-check before creation. The residual gap is a child run that builds a dated name before any survey read; a dated claim name that appears after this change is the witness that makes the check the next step.
