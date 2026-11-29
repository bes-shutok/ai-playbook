# Plan: A claim-refused fired carrier selects the next dispatchable target while eligible work remains

Backlog origin: docs/history/backlog/2026-11-24-same-slot-carrier-race-third-witness.md
Driving force: reliability
Surface: agents/skills/maintenance/template-execution.md, agents/skills/maintenance/scheduling.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-24-same-slot-carrier-stacking.md
Cause evidence: docs/history/questions/2026-11-24-same-slot-carrier-stacking.md (the operator's answer sanctions the select-next condition; the witness narrative of record is docs/history/backlog/2026-11-24-same-slot-carrier-race-third-witness.md, where the 2026-11-29 twin pairs automation-06a91ce8/automation-4cbfaa77 and automation-395ae863/automation-e4ebe5b3 were refused the branch claim at work time and stood down while other plans sat unclaimed all night; the landing rider deletes that row, and this header survives on the living question file)
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-carrier-select-next-parallel-create-window-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 1h
Executed: yes (6bdb5f200bdfaf73b1b6a837e19557254561431b)

## Terms

- **Fired carrier:** a one-shot session a scheduling ask armed, whose payload carries the one-plan mandate (the "max 1, stop after 1st" shape).
- **Mandate cap:** the payload's cap of one executed plan per fired carrier. It stays a cap on executions, never a target scope.
- **Claim refusal:** `git branch exec/<plan-slug>-t<N> main` refusing because the exact name exists; another run holds the task.
- **Eligible work:** a target the lane's own selection rules keep dispatchable after the standard skips: the availability pass, the branch-claim arms (`agents/skills/maintenance/guards.md` G1e), the D1 skip classes (dependency-blocked, externally gated, branch-claimed, held filter, parked dependencies, agent-type affinity, in `agents/skills/maintenance/decisions.md`), and the covered/gone gate's pick-time disposition. No new availability vocabulary is created.
- **Select-next:** at a claim refusal on the payload's primary target, the fired session re-runs the execution lane's own Exec-mode selection rule (D1's ordering, `agents/skills/maintenance/decisions.md`) over the open plans root plus the state file, and executes the next eligible target under the same mandate, instead of standing down; this is the one selection pass the work-conservation continuation duty already owns, triggered here at the claim boundary.

## Why

The operator sanctioned lookup-before-arming for schedule asks and, on the stated condition, the select-next behavior: a duplicate at work time never forces a stand-down while other eligible work remains (`docs/history/questions/2026-11-24-same-slot-carrier-stacking.md`, answered 2026-11-25). The authoring walk's claim rule already carries the mirrored shape (template-authoring.md records raced-(b) and continues the walk to the next available entry). The execution blueprint's claim rule does not: its refusal sentence reads stand-down-on-refusal, so a fired execution twin whose sibling won the claim ends its run 0/1 while dispatchable plans sit unclaimed until the next parent fire. The 2026-11-29 witnesses lost exactly this way.

The parallel-create race window cannot be closed on the arming side: the operator's 2026-11-25 answer sanctioned lookup-before-arming, and the practiced serial pre-arm listing still runs before a sibling session's create exists, so no listing can see the twin; the origin row's witness paragraph records batched arming continuing in practice. The work-time claim refusal is the only reliable twin detector, which is why the condition lives at work time.

## Gist & Examples

TLDR: a claim-refused fired execution carrier skips to its payload's next dispatchable target under the same mandate and stands down only when no eligible work remains.

**Before:** a fired twin loses the branch-claim race and stands down 0/1 for the night while other plans stay unclaimed.

**After:** the refusal records a raced claim, the session re-runs its payload's selection over remaining eligible work, executes the next eligible target under the same one-execution cap, and stands down only when that selection comes back empty; single-target payloads and the stale-claim fence are unchanged.

**Edge cases:** a payload whose wording names exactly one target still stands down on refusal (no other target is in scope); a resume run's claim refusal keeps its existing disposition; a stale or unknown claim is still reported to the operator and never taken over; a select-next candidate that turns out covered or gone at pick time keeps the existing raced-pick stand-down disposition with the served arms verified (eligible work is the selection-time candidate set; a plan whose work is landed is no longer open and drops out at selection); select-next never re-arms, re-spaces, or widens the fire window.

## Outcome

The execution carrier skill text selects the next dispatchable target at a work-time claim refusal instead of standing down, so a same-slot twin loss no longer idles a fired carrier while dispatchable work remains.

- The execution blueprint's claim rule carries the select-next condition: the refusal sentence keys on decisions.md's target-scope vocabulary (an ask scopes the run to one target only when its wording names that target; a count cap is a mandate cap never a target scope), names the Exec-mode selection rule as the re-run mechanism with the cold-start gate re-run on the selected target, records the disposition in the session's exit report (no children[] mutation is owed; the recorded entry's completion evidence resolves through the winning sibling's landing of the same plan), and composes with the work-conservation continuation duty as its one selection pass; the authoring walk's existing raced-(b) shape is the wording mirror, unchanged.
- The scheduling lane's fill-to-cap rule states the mandate bound for the fired-carrier actor: select-next consumes the carrier's same one-execution cap on the selected next target, never a new allowance, and runs at work time inside the already-held fire window with no new arming or spacing input.
- A claim refusal under a payload whose wording names exactly one target still stands down exactly as today; a resume run's claim refusal keeps its existing disposition; the stale-claim report-and-never-take-over fence is byte-untouched.

Gate delta: narrow one existing stand-down rule in the execution blueprint's claim rule and add two bound sentences (the mandate bound in the scheduling lane's fill-to-cap rule and the one-line lookup limitation in the claim amendment); no new gate, check, validator, receipt, seal, pin, ledger, lookup, or duty owner is created, no existing refusal is removed (single-target-naming payloads, resume refusals, and stale claims keep their exact dispositions), and the amendment adds no machinery beyond duty text to harness-internal surfaces. Witness (admission protocol): the answered question file `docs/history/questions/2026-11-24-same-slot-carrier-stacking.md` approves the net growth (the operator's 2026-11-25 answer sanctions select-next on the stated condition); expected catch frequency: every same-slot twin race at fire time (recurring nightly under the one-shot fleet, six witnesses on the scheduling surface); false-positive cost: one extra lane-selection pass in a fired session whose primary target was genuinely claimed; sunset/review: 2027-02-28.

## Assumptions

- assume the operator's answer owns the direction and the condition's wording follows its sentence: a duplicate at work time never forces a stand-down while other eligible work remains; basis: the answered question file.
- assume batched arming remains in practice under the answered-lookup regime; the answer retired the no-lookup preference and mandated lookup-before-arming, and the origin row's witness paragraph records batched arming continuing; the amendment prices that practice rather than re-litigating it; basis: the origin row's witness paragraph and the answered question.
- assume the authoring walk's raced-(b) clause needs no edit; basis: it already implements the sanctioned condition and its recent runs resolve claims correctly.
- assume an increased select-next rate cannot starve a winning twin; the winner holds the branch claim and select-next reads only unclaimed targets; basis: the branch-is-claim rule.
- assume the select-next selection pass is the work-conservation continuation duty's own rule re-run at the claim boundary, never a second selection mechanism; basis: the duty's landed text (template-authoring.md, applied to this lane by reference in template-execution.md).

Decision points requiring a grill: none open; the warning-versus-stand-down question is settled by the operator's answer, and the eligible-work definition reuses standing vocabulary recorded in the evidence-backed maintenance-selected choice for this entry.

## Standing constraints

- Keep the branch-is-claim rule, the stale-claim fence, the covered/gone gate, and the duplicate-parent tripwire unchanged; each task narrows one stand-down disposition or adds one bound sentence.
- Keep the incident narrative out of skill text: the origin row holds it until the landing rider deletes that row (the narrative survives in git history); changed skill text cites the answered question in at most one line and must not repeat the story.
- Keep operative skill text within the existing byte-budget gate; if a changed skill file exceeds its cap, delete equivalent bytes of unpinned text in that same file.

## Evaluation Criteria

**Quality dimensions:**
- Conservation: a fired carrier whose primary target is claimed continues while eligible work remains and ends only on a genuinely empty reachable set.
- Cap fidelity: the one-execution mandate binds across select-next; a loser never executes two plans.
- Safety: single-target payloads, stale claims, and covered/gone targets keep their exact existing dispositions.
- Consistency: the execution blueprint and the scheduling lane state one condition, and the eligible-work definition names the existing vocabulary it reuses.

**Done when:**
- Given a twin pair armed for one window where the sibling won the claim, the loser names the raced claim, re-runs the Exec-mode selection rule, and executes the next eligible target under the same mandate instead of standing down.
- Given no eligible work after the selection skips, the loser stands down and reports, exactly as today.
- Given a payload whose wording names exactly one target, a claim refusal stands down exactly as today; a resume run's refusal keeps its existing disposition.
- Given a stale or unknown claim, the session reports it to the operator and never takes it over.
- Given a select-next candidate that turns out covered or gone at pick time, the existing raced-pick stand-down disposition applies with the served arms verified.
- Given a select-next execution, the session's exit report names the raced claim and the executed select-next target; the recorded children[] entry needs no mutation (its completion evidence resolves through the winning sibling's landing of the same plan, and the horizon and terminal-row release arms govern where no landing comes).
- The scheduling text states select-next consumes the fired carrier's existing mandate cap and introduces no new arming, fire time, or spacing input.

**Ship when:**
- None. This is a repository-internal skill-text change with no deployment or external owner.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope when valid.

**Production code:** none; the plan changes workflow instructions only.

**Tests:** none are authored by this plan; Task 1's realistic-case exercise is a manual tabletop trace, and focused checks are selected at execution from repository evidence.

**Documentation:**
- `agents/skills/maintenance/template-execution.md` (Task 1)
- `agents/skills/maintenance/scheduling.md` (Task 1)

**Plan-related extension:** execution and review may include the authoring walk's claim paragraph in `agents/skills/maintenance/template-authoring.md` when the causal link is verified in the source (the raced-(b) wording is this condition's mirror); the unblock template consumes the EXECUTION CLAIM paragraph by reference and its single-target payload keeps the stand-down (verify the scoping phrase excludes it at execution review); the guards' branch arms and decisions.md's D1 skip enumeration are reference vocabulary, not edit surfaces. Keep arming-side changes, duplicate-lookup passes, and unrelated execution-policy edits out of scope.

**Out of scope; reject unless plan-related:**
- any arming-side duplicate-lookup machinery; reason: the operator answered that batched arming stays sanctioned and the serial lookup cannot see the twin.
- `docs/maintenance/development_lessons.md`; reason: the lesson corpus records the earlier races as history, not as this amendment's surface.
- `scripts/`; reason: no validator or counter is added.

## Validation Commands

Run from the repository root. Execute-plan selects relevant focused regression tests from the changed skill scope under the repository's declared `focused-never-full` policy. The named hygiene, budget, and text checks are:

```bash
bash scripts/scan-public-hygiene.sh || { echo "FAIL: public hygiene"; exit 1; }
python3 scripts/skill_text_budget.py --check || { echo "FAIL: skill text budget"; exit 1; }
bash scripts/check-no-em-dash.sh touched || { echo "FAIL: em-dash check"; exit 1; }
```

### Task 1: Land the sanctioned select-next condition in the execution carrier text

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/scheduling.md`

- [x] Amend the execution blueprint's EXECUTION CLAIM paragraph: the claim-refusal sentence itself is amended (the narrowing the gate delta names; it keeps its report-the-branch-name content) to state the select-next condition keyed on decisions.md's target-scope vocabulary (select-next applies unless the payload's wording names exactly one target; a count cap is a mandate cap never a target scope): the refusal names the raced claim in the session's exit report, and the session re-runs the execution lane's own Exec-mode selection rule (D1's ordering by reference) over the open plans root plus the state file - the same one selection pass the work-conservation continuation duty owns, triggered at this claim boundary, never a second mechanism - and executes the next eligible target under the same mandate, standing down only when that selection returns empty; the selected target re-runs every gate per unit exactly as on a cold start (fresh branch claim, per-execution worktree placement, pre-work checks and boundary probe, PRE-STEP readiness gate); no children[] entry mutation is owed - the recorded entry's completion evidence (its target plan archived) is satisfiable through the winning sibling's landing of the same plan in the twin race, and the horizon and terminal-row release arms govern where no landing comes, so state-file.md stays out of scope; a payload whose wording names exactly one target keeps the stand-down; a resume run's claim refusal keeps its existing disposition; the stale-claim sentence keeps its exact text. Mirror the authoring walk's raced-(b) wording shape without editing template-authoring.md. [class: IMPLEMENTATION_REQUIRED]
- [x] Add to the scheduling lane's fill-to-cap rule the mandate bound for the fired-carrier actor: when a fired carrier's select-next executes a further target, that execution consumes the carrier's existing one-plan mandate cap on the newly selected target (never a new allowance and never a fleet-cap change), and select-next runs at work time inside the carrier's already-held fire window, creating no new arming, fire time, or spacing input; the window-distribution rule's armed-fire read-set is unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] State in the execution blueprint's claim amendment, in one line, that a serial pre-arm lookup cannot see a sibling session's create made in the same batch window, citing the answered question file as the condition's sanction. [class: IMPLEMENTATION_REQUIRED]
- [x] Exercise realistic cases: twin pair, one window, sibling wins, loser names the raced claim, re-runs the Exec-mode selection, and executes the next eligible target under the same mandate with the full cold-start gate re-run on the executed target; loser with an empty reachable set stands down as today; single-target-naming payload stands down on refusal as today; resume-run refusal keeps its disposition; stale claim reported and never taken over; covered or gone select-next candidate resolved by the existing raced-pick stand-down with the served arms verified; select-next producing no new arming or spacing input. [class: REPOSITORY_TEST]
- [x] Run the plan's Validation Commands and confirm operative text stays within each file's existing byte cap, paying for any cap-exceeding growth with equivalent same-file deletion from unpinned text. Do not add a validator, schema field, or growth-debt note. [class: REPOSITORY_TEST]
- [x] Landing rider: delete docs/history/backlog/2026-11-24-same-slot-carrier-race-third-witness.md in the same change and update the answered question file's for: list (drop the deleted row's entry; the anticipated plan path entry stays as the completion record); the row's narrative survives in git history and this plan's header Cause evidence anchors on the living answered question file, so the rider leaves no dead token. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `maintenance: select the next dispatchable target at a claim refusal` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

- Resolution: operator.
- Operator's answer (docs/history/questions/2026-11-24-same-slot-carrier-stacking.md, answered interactively 2026-11-25): list before arming - every scheduling ask pays a lookup covering at least the live claim branches and worktrees and the automation listing, retiring the standing no-lookup preference; on the stated condition that a duplicate at work time never forces a stand-down while other eligible work remains, the fired session skips the claimed task and selects the next available one, and a stand-down stays correct only when no eligible work remains at all. This plan landed that work-time condition.
- Disposition: with this archive the question file's `for:` list empties, so the file disposes by the keep arm to docs/history/questions/answered/ (it approves machinery and is cited by surviving text), moved in the same archive commit. The deciding commit is this run's landing squash of exec/carrier-select-next-parallel-create-window-t1 (the executed branch's recorded tip carries the full change).
- Origin row docs/history/backlog/2026-11-24-same-slot-carrier-race-third-witness.md: covered by this plan's execution; deleted in the task boundary commit (8f509ce0a) per the landing rider, its narrative surviving in git history and the header's Cause evidence anchored on the living answered question file.

