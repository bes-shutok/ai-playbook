# Plan: Name the landing stop's holder and return stranded primary checkouts to base

Backlog origins (scope of record):
- docs/history/backlog/2026-12-08-primary-checkout-branch-strand-blocks-landings.md

Driving force: automation
Surface: scripts/land_squash.sh, agents/skills/execute-plan/worktree-first.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/survey-arms.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Cause evidence: docs/history/backlog/2026-12-08-primary-checkout-branch-strand-blocks-landings.md
Machinery admission: witness docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md (the operator's standing approval of small priced net growth; each admission test passes per the origin row); expected catch frequency each landing stopped on an off-base primary or each strand, witnessed twice across 2026-12-07 and 2026-12-08; false-positive cost one stop message carrying holder facts, one duty sentence consulted at authoring time, and one warning line per survey; review date 2027-03-08. The landing report names that witness file.
Gate delta: none. The survey line is warning-only, the duty sentences are prose, and the stop enrichment is message text; no gate, validator, receipt, seal, pin, ledger, or blocking check is added or removed.
Plan review record: the review series .ai-playbook/reviews/2026-12-09-plan-review-primary-checkout-strand-remedies-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1h total, largest task 0.4h
Executed: yes (14cc91a32007e4118eea18206b6aabe49f240325)

## Terms

- Strand: the primary checkout left on a branch other than the base branch after a run ends, under the worktrees resolution.
- Holder: the branch the primary checkout sits on while stranded.
- Warning-only: a signal that reports and never blocks.
- Duty sentence: an imperative rule placed in operative skill text.
- Base branch: the resolved default branch (`main` for this repository, per the facts document's `base_branch`).
- Placement resolution: the `worktree_policy` mapping the Worktree-first standard resolves (`worktrees` or `primary`).

## Why

A run that checks out or commits in the primary checkout outside a sanctioned landing strands the primary off the base branch. The strand silently blocked a peer landing and four scheduler state writes on 2026-12-07, and the shape recurred on 2026-12-08 (origin row). The landing stop names the condition but no holder branch, tip, or age, so the victim misjudged the strand as legitimate parking. No operative sentence forbids checkout or commit in the primary under the worktrees resolution, and no duty returns a touched primary to base. The survey never warns when the primary sits off base.

## Gist & Examples

TLDR: enrich the `scripts/land_squash.sh` primary-off-base stop with holder branch, tip, and strand age, add the worktrees-scoped never-checkout-or-commit-in-primary duty paragraph to the execute-plan placement resolver and both maintenance placement sections, and add a worktrees-only warning survey line for an off-base primary (driving force: automation).

Before: `merge_locked()` stops with `primary checkout is not on $BASE` and names no holder facts. `worktree-first.md` describes placement but places no duty on the run. The maintenance execution and authoring placement sections carry no duty sentence. The turn-start survey has no primary-off-base detection.

After: the stop message keeps the literal phrase `primary checkout is not on main` and appends the holder branch, its tip, and the strand age derived from the newest reflog checkout moving HEAD onto the holder (`checkout: moving from .* to <holder>`; each slot falls back to its unknown form, and an unknown holder branch also reports `age unknown`). Stop behavior and the kept-branch report stay unchanged. `worktree-first.md` gains the scoped duty paragraph: under the worktrees resolution a run never moves the primary checkout off the base branch and never commits in it, the only sanctioned primary mutation is a `scripts/land_squash.sh` landing, and a run that moved the primary off the base branch for a sanctioned reason returns it to the base branch before exit; under the primary resolution the placement root's own closeout contract governs. `template-execution.md` and `template-authoring.md` gain the same duty paragraph in their body-side placement sections. `survey-arms.md` gains a warning-only turn-start survey line, armed only under the worktrees resolution, reporting an off-base primary and naming the holder branch and tip (the branch slot renders unknown when the holder is detached); it never blocks a lane, a landing, or a state write.

Edge cases: the holder branch is detached or unreadable (message reports the tip only, branch unknown, and the age slot reports unknown because there is no holder to match); the primary HEAD reflog is missing, empty, or carries no checkout onto the holder (age reports unknown); mixed unknowns render slot-by-slot with the separators kept; a landing on an off-base primary still stops exactly as today, only with a richer message; under the primary resolution the survey warning stays silent because the off-base primary is that mode's design; under the worktrees resolution the survey warning fires on every turn while a strand stands, which is the intended visibility cost.

## Outcome

A landing stopped on an off-base primary names its holder and the strand's age, so the next reader repairs instead of blessing the strand. Duty sentences prevent new strands at authoring time under the worktrees resolution. The survey warning makes an existing strand visible every turn without adding a blocker, and stays silent where off-base is the documented mode.

## Assumptions

- The base branch resolves from the facts document's `base_branch` key; `land_squash.sh` already carries `$BASE`.
- `scripts/test_land_squash.py` asserts `not on main` in the stop output; the enriched message keeps that literal phrase so the existing case stays green, and the new case asserts the holder branch, the tip, and the age slot's rendered shape.
- The byte-budget gate (`scripts/skill_text_budget.py --check`) may report advisory ratchet rows; blocking breaches are repaired in the same change by deleting equivalent bytes.
- The contract tests over the touched skill modules (`scripts/test_execute_plan_referral_contract.py` line-index reads included) stay green because the duty text appends inline at existing paragraph ends; no test edits are planned outside `scripts/test_land_squash.py`.

Decision points requiring a grill: none remain.

## Standing constraints

- Never push to origin.
- The stop behavior of `scripts/land_squash.sh` (exit 1, kept-branch report) is unchanged; only the message text grows.
- The descriptive placement sentence at `worktree-first.md` line 3 stays unchanged.
- No new gate, validator, receipt, seal, pin, ledger, or blocking check: the survey line is warning-only, the duty sentences are prose, and the stop enrichment is message text.

## Evaluation Criteria

**Quality dimensions:** the stop message's holder facts are truthful (age measures the strand, not HEAD churn); the duty paragraph matches the placement resolution it governs; the survey warning is scoped to the resolution where off-base is a defect.

**Done when:**

- A stranded primary produces a stop message naming holder branch, tip, and the strand age (or the slot's unknown form), and still contains `primary checkout is not on main`.
- A clean run's landing behavior, including exit codes and the kept-branch report, is identical in behavior to today.
- The scoped duty paragraph exists verbatim in the three homes and agrees in wording.
- The survey warning line exists, is armed only under the worktrees resolution, names holder branch and tip, records to the survey output, and blocks nothing.
- The validation commands pass, and the new test case asserts the holder branch, the tip, and the age slot (fresh strand and stripped-reflog arms).

**Ship when:** none; every condition above is repository-verifiable at landing.

## Review Scope

- `scripts/land_squash.sh` (`merge_locked()` stop path and the `stop()` helper)
- `agents/skills/execute-plan/worktree-first.md` (duty paragraph placement)
- `agents/skills/maintenance/template-execution.md` (body-side PER-EXECUTION WORKTREE paragraph)
- `agents/skills/maintenance/template-authoring.md` (body-side placement paragraph)
- `agents/skills/maintenance/survey-arms.md` (turn-start survey warning bullet)
- `scripts/test_land_squash.py` (new holder-facts case with age-slot arms)

## Tasks

### Task 1: enrich the landing stop with holder facts (0.4h)

In `scripts/land_squash.sh`, in `merge_locked()`, when the primary checkout is not on `$BASE`, derive holder facts before calling `stop`:

- Holder branch: `git -C "$PRIMARY" symbolic-ref -q HEAD`, stripped to the short name; a nonzero exit or empty output means detached or unreadable, reporting `branch unknown`.
- Holder tip: `git -C "$PRIMARY" rev-parse --short HEAD`; when unreadable, report `tip unknown`.
- Strand age: minutes between now and the newest primary HEAD reflog entry that moved HEAD onto the current holder. Scan `git -C "$PRIMARY" reflog --format='%ct %gs' HEAD` newest-first for the first subject matching `checkout: moving from .* to <holder>$` (real git subjects read `checkout: moving from <from> to <to>`); the unknown branch fires on empty output as well as a nonzero exit, and no matching checkout entry also reports `age unknown`. When the holder branch slot is unknown (detached or unreadable HEAD) there is no holder to match, so the age slot reports `age unknown` too.

The stop message keeps the literal phrase `primary checkout is not on main` (the `$BASE` spelling resolves to `main` for this repository) and appends holder facts shaped `(holder <branch> at <tip>, off base for <N>m / age unknown)`: render each slot in place, keep the separators, and fill each unknown independently per the rules above. `stop()` still prints `branch '$BRANCH' is kept for the operator` and exits 1; no behavior change.

Extend `scripts/test_land_squash.py` with one case carrying two arms: (a) strand the primary off main inside the suite's repo fixture and assert the stop output names the holder branch, the tip, and a rendered age slot (`off base for 0m` for a fresh strand) while keeping rc 1 and the kept-branch report; (b) with the primary's HEAD reflog stripped or disabled, assert the age slot renders `age unknown`. Keep the existing `not on main` assertion untouched.

### Task 2: add the scoped duty paragraph (0.3h)

Add this duty text, verbatim in all three homes:

> Under the worktrees resolution, a run never moves the primary checkout off the base branch and never commits in it; the only sanctioned primary mutation is a scripts/land_squash.sh landing, and a run that moved the primary off the base branch for a sanctioned reason returns it to the base branch before exit. Under the primary resolution, the placement root's own closeout contract governs.

- `agents/skills/execute-plan/worktree-first.md`: place it as a duty paragraph after the resolver intro, before the Terms section; the descriptive line 3 stays unchanged.
- `agents/skills/maintenance/template-execution.md`: append it inline at the end of the body-side PER-EXECUTION WORKTREE paragraph (the paragraph in the execution placement section, not the payload mirror inside the Execute dispatch template, which defers by reference).
- `agents/skills/maintenance/template-authoring.md`: append it inline at the end of the body-side placement paragraph (the paragraph resolving the placement root), no new paragraph and no reordering, so the contract tests' reads of the file stay intact.

Each touched skill file already sits over its advisory ratchet cap: delete at least an equivalent number of bytes in the same change (verbose citation prose is the first candidate) and record the deletion in the commit message; a blocking ceiling breach on any touched file is repaired the same way and never left standing.

### Task 3: add the worktrees-only warning survey line (0.3h)

In `agents/skills/maintenance/survey-arms.md`, add one bullet to the Step 1 survey list (after the Top-level presence probe bullet), armed only when the resolved placement resolution reads `worktrees`: at every survey, when the primary checkout's symbolic ref does not resolve to the base branch, record one warning-only survey line naming the holder branch and tip in the survey output beside the queue-depth token's record home; when the holder branch is detached or unreadable, the line renders the tip with the branch slot unknown. Under the primary resolution the off-base primary is the mode's design, so the bullet records no warning there. The warning never blocks a lane, a landing, or a state write, changes no state schema, and composes with the Corpus freshness rule's own default-branch checkout-state report, which stands unchanged; this bullet adds only the strand warning under the worktrees resolution. Cite the machinery admission witness line (the operator standing-defaults question) in the bullet once.

## Validation Commands

- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_land_squash.py -q`
- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_execute_plan_referral_contract.py scripts/test_harness_policy_contract.py -q`
- `python3 scripts/skill_text_budget.py --check`
- `bash scripts/check-no-em-dash.sh file docs/history/plans/2026-12-09-primary-checkout-strand-remedies.md agents/skills/execute-plan/worktree-first.md agents/skills/maintenance/template-execution.md agents/skills/maintenance/template-authoring.md agents/skills/maintenance/survey-arms.md`
- `bash scripts/scan-public-hygiene.sh`

## Disposition of migrated backlog items

- docs/history/backlog/2026-12-08-primary-checkout-branch-strand-blocks-landings.md stays in place; this authoring branch carries the row's `plan:` front-matter binding naming this plan (landed with the fold commit on this branch, before the landing squash). Deletion rides this plan's execution completion per the Commit guidelines.

Executed 2026-12-09 by sess_66202aeb-65c6-49a2-a15f-3c993c8e2813 (worktrees placement, branch exec/primary-checkout-strand-remedies-t1 off ed7b5c553; the run operator-paused at the Task 1 fix boundary and resumed 09:00 via one-shot carrier automation-542f0cec-1bfd-4f1b-a0ac-ce4d3a4cc84e). Task 1 landed 30f3cb9f1 (rebase rewrite of 7f454989a): holder_facts names the off-base primary's holder (branch, tip, and the newest reflog arrival entry's own timestamp as the strand age, with fail-closed unknown forms) in the landing stop; suite cases cover the detached-holder and missing-reflog arms. Step 1.2b Tier M round 1 blocked on the %ct reflog scan reading the tip commit's committer date; fixed to the %gd selector parse under --date=unix and re-verified in round 2. Tasks 2 and 3 landed 2ba1a0668 (duty paragraph verbatim in three homes with byte payments) and f6978961d (survey-arms warning bullet with byte payment); their 1.2b contract-docs reviews were clean. Phase 3 r1 (focused Tier M) wave 1 died at the provider 5-hour usage wall with zero output and relaunched as a dead-leg in-round re-entry after the window refreshed: 0 blocking, 5 Low (4 related drops, 1 comment-only comment fix b8a20c857). Exit-coverage hybrid r3 (design-simplicity + contract-docs, cause inputs attached): 0 blocking, 5 drops recorded as dispositions; records .ai-playbook/reviews/2026-12-09-primary-checkout-strand-remedies-code-review-r1.md and -r3.md, exit note -exec-r1.md. Learn: lessons #649 (reflog walk timestamps; renumbered from 647 at the landing rebase against main's own 647/648) and #650 (worker waves must fit the window share the budget gate reports). The prompt-lane entry for this plan was pruned by peer commit 53456f165 on main; the origin row is deleted in this archive commit per the plan's disposition clause.
