# Plan: A restrict-worded carrier switches lanes at a starved boundary instead of standing down

Backlog origin: docs/history/backlog/2026-12-07-starved-carrier-lane-switch-no-standdown.md
Driving force: automation
Surface: agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/SKILL.md, agents/skills/maintenance/templates-CHANGELOG.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md
Cause evidence: docs/history/backlog/2026-12-07-starved-carrier-lane-switch-no-standdown.md
Machinery admission: no new gate, validator, or refusal class; the change composes the existing starvation switch into payload composition, witnessed by the operator's answered question docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md, expected catch frequency every restrict-worded carrier firing into a starved ordered lane while the other lane holds work, false-positive cost one extra lane-selection pass bounded by the switch's existing guard set, sunset and review 2027-03-07.
Plan review record: the review series .ai-playbook/reviews/2026-12-07-plan-review-starved-carrier-lane-switch-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (3cefa8d33)

## Terms

- Restrict-worded carrier: a fired session whose payload carries operator wording limiting the work surface, such as "Plans only" (the arming composition's plans-first preference family). A payload restricting the run to a named target or an explicit target set is a different class: decisions.md D1's ask-scope arm holds its full stand-down, and this plan never touches it.
- Starved boundary: an occupancy or starvation boundary where the ordered lane's selection rule returns no dispatchable work while the other lane holds work under its own predicates.
- Starvation switch: the Loop modes paragraph in agents/skills/maintenance/SKILL.md that lifts a bound-mode lane exclusion at its own predicate boundary and records `mode-starved-bypass:<lane>`.
- Arming composition: the schedule-ask composition duty in agents/skills/maintenance/zcode-dispatch-ladder.md that classifies a schedule ask's stop clauses into the composed payload.
- Lane switch: the carrier running the other lane's selection rule under the full guard set; it fires when the ordered lane has no dispatchable work and the switched lane does.
- Explicit full-stop order family: ordinal stop orders and continuation-refusal wording; they are session boundaries the switch never overrides.

## Why

At 09:00 WET on 2026-12-07 a restrict-worded one-shot exec carrier read 0 eligible of 2 open plans (both claim-held by stalled holders), while the authoring lane held two unclaimed entries; the carrier stood down and idled a fresh window (the origin row records the arc). The mode machinery already contains the sanctioned answer: decisions.md's Exec-mode selection rule composes an empty plans segment (`exec-plans-segment-exhausted`) into the starvation switch (`mode-starved-bypass:<lane>`, consulted before any terminal exit), and the operator's answered question orders the switch ("if all plans are taken and there is nothing to execute the session should switch to authoring instead"). Two restrict-wording surfaces disagree, and the fired payload resolves the disagreement against the switch: the dispatch-ladder composition reads "Plans only" as plans-first preference with segment fall-through, while the EXECUTION CLAIM paragraph in template-execution.md reads a payload carrying the operator's own restrict wording as a hard stand-down. The arming composition answer classifies stop clauses and automation prohibitions but never composes restrict wording against the starvation switch. The repair composes the switch in three places so the operator-answered rule wins at a starved boundary; the reconciliation is class-scoped (the plans-first preference family switches, while the named-target and explicit-target-set class keeps its decisions.md D1 ask-scope stand-down), and the explicit full-stop order family stays mechanical.

## Gist & Examples

TLDR: a restrict-worded carrier whose ordered lane has no dispatchable work runs the other lane's selection rule under the full guard set, recording `mode-starved-bypass` beside the operator's original words in the exit report, instead of standing down (driving force: automation).

Before: "Plans only" composes to segment fall-through with no starved-boundary terminal behavior; the EXECUTION CLAIM restrict-wording clause keeps a hard stand-down; a dry-stop clause composes without naming a switch arm; the Starvation switch paragraph holds no outrank clause, so a fired session resolves the conflict against the switch.

After: the plans-first mapping names the starved-boundary behavior (the switch composes after `exec-plans-segment-exhausted`); the EXECUTION CLAIM clause carves the starved boundary out of the stand-down; the composed stop-clause block names the lane-switch arm beside the dry-stop clause; the Starvation switch paragraph states the switch outranks plans-scoped payload restrict wording at a starved boundary. The named-target and explicit-target-set class keeps its ask-scope stand-down; an ordinal stop or continuation-refusal still ends the session.

Edge cases: within the plans-first family, restrict wording keeps its hard stand-down for the lane's own retargeting choice (the carve is boundary-scoped, never a scope removal); the named-target and explicit-target-set class keeps its ask-scope stand-down everywhere; the switch never fires while any segment holds work (its own predicates govern); a hard stop order binds mechanically; payloads with no restrict wording are unchanged; the switched target re-runs every gate exactly as on a cold start.

## Outcome

The three surfaces compose one rule: the operator-answered lane switch wins at a starved boundary.

- zcode-dispatch-ladder.md: the plans-first preference mapping names the starved-boundary behavior, and the normalization marking's stop-clause block names the lane-switch arm beside a dry-stop clause.
- template-execution.md: the EXECUTION CLAIM operator-restrict-wording arm carries the starved-boundary carve and names the record homes; the named-target and explicit-target-set arm keeps its full stand-down.
- SKILL.md: the Starvation switch paragraph states the outrank rule for the plans-first preference family and the mechanical full-stop limit, citing the witness in one line.
- templates-CHANGELOG.md: one appended entry records the EXECUTION CLAIM carve (dated, naming this plan), superseding the prior entry's uncarved paraphrase of the same clause.

Gate delta: none; no gate, validator, or refusal class is added; the starvation switch and the selection rule are existing machinery and stay the enforcement. The skill-text budget gate stays pass (0 blocking) after the edits; the additions cost a few hundred bytes per file inside the existing caps.

Follow-up disposition rule: none; the composition is self-contained and leaves no candidate leads.

## Assumptions

- The two restrict-wording surfaces read as stated, and no third surface restricts the switch (basis: the full-paragraph reads of zcode-dispatch-ladder.md line 11, template-execution.md line 24, and SKILL.md lines 30 and 32 at main `19dfde120`, 2026-12-07; re-derive from disk at execution).
- decisions.md's Exec-mode selection rule already composes the starved path for plans-scoped asks (`exec-plans-segment-exhausted`, then the starvation switch with `mode-starved-bypass:<lane>` consulted before any terminal exit), and D1's ask-scope arm holds the full stand-down for the named-target and explicit-target-set class, so the repair scopes the outrank to the plans-first family and composes existing machinery, never a second mechanism (basis: the line 27 full read, 2026-12-07).
- The skill-text budget gate passes after the additions (basis: the `--check` run at the authoring tip read 0 blocking breaches, 2026-12-07; none of the three target files sits over an advisory ratchet row).
- The backing question's for-list already carries this plan's path, so the landing verifies the join instead of writing it (basis: docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md line 5, read 2026-12-07).

Decision points requiring a grill: none remain (the operator's answered question settles the rule and its boundary).

## Evaluation Criteria

- The three edits compose one consistent rule: reading the three surfaces in order resolves a plans-scoped starved boundary to the lane switch in every composition path (plans-first mapping, EXECUTION CLAIM operator-arm carve, Starvation switch outrank), and no edit weakens an explicit full-stop order or the named-target ask-scope stand-down.
- The budget gate stays pass, the em-dash scan stays clean on the three files, and the validation pins hold on the landed tree.

## Review Scope

- The plan file and the operative-text edits it prescribes in agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/SKILL.md, and the one templates-CHANGELOG.md entry (Task 1).
- Out of scope: decisions.md (its starved composition is the record home this plan cites, byte-unchanged), the verb contract text (AGENTS.md), every template paragraph outside the EXECUTION CLAIM sentence, every Loop modes paragraph outside Starvation switch, and the starvation switch's own predicates.

## Validation Commands

```bash
# Run from the repository root.
# Skill-text budget gate (0 blocking breaches required):
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
# Em-dash scan on the three edited files (exit 0 required):
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/SKILL.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/template-execution.md
# Presence pins (run each as its own command; each must exit 0. A multi-path grep hides
# zero-match files and exits 0 on any single match, so per-file pins are the contract):
git grep -c "starved boundary" -- agents/skills/maintenance/zcode-dispatch-ladder.md
git grep -c "starved boundary" -- agents/skills/maintenance/template-execution.md
git grep -c "starved boundary" -- agents/skills/maintenance/SKILL.md
git grep -c "mode-starved-bypass:<lane>" -- agents/skills/maintenance/zcode-dispatch-ladder.md
git grep -c "mode-starved-bypass:<lane>" -- agents/skills/maintenance/template-execution.md
git grep -c "outranks plans-scoped payload restrict wording" -- agents/skills/maintenance/SKILL.md
git grep -c "lane-switch arm" -- agents/skills/maintenance/zcode-dispatch-ladder.md
git grep -c "starved-carrier-lane-switch" -- agents/skills/maintenance/templates-CHANGELOG.md
# Hard-core presence pins (the reconciled clauses keep their stand-down cores; run each as its own command):
git grep -c "explicit full-stop order" -- agents/skills/maintenance/zcode-dispatch-ladder.md
git grep -c "keeps the stand-down" -- agents/skills/maintenance/template-execution.md
git grep -c "Starvation switch" -- agents/skills/maintenance/SKILL.md
```

### Task 1: reconcile the two restrict-wording surfaces at the starved boundary

- [x] In agents/skills/maintenance/zcode-dispatch-ladder.md, extend the plans-first preference mapping in the arming-time composition duty: after the `exec-plans-segment-first` fall-through mapping, state that when the fall-through exhausts the plans segment (`exec-plans-segment-exhausted`), the plans-first restriction does not stand the session down at a starved boundary; the starvation switch composes after the fall-through, with decisions.md's Exec-mode selection rule starved clause and the Starvation switch paragraph owning the switch's mechanics and its `mode-starved-bypass:<lane>` recording (composition vocabulary and citations here, no restated mechanics); the explicit full-stop order family still ends the session and the switch never overrides a hard stop.
- [x] In agents/skills/maintenance/template-execution.md, extend only the "as does a payload carrying the operator's own restrict wording" arm of the EXECUTION CLAIM clause: within that arm, restrict wording that lands as the plans-first preference family keeps the stand-down for the lane's own retargeting choice and yields to the starvation switch at a starved boundary, citing the Starvation switch paragraph and decisions.md's starved clause as the record homes with the `mode-starved-bypass:<lane>` token named; the named-target and explicit-target-set arm of the same clause keeps its full stand-down byte-unchanged, and the switch never overrides an explicit full-stop order.
- [x] Append one entry to agents/skills/maintenance/templates-CHANGELOG.md (the declared live deviation record), in its existing bulleted entry shape: a subject naming the EXECUTION CLAIM starved-boundary carve, dated 2026-12-07 and citing this plan's path, recording that the operator-restrict-wording arm yields to the starvation switch at a starved boundary while the named-target and explicit-target-set arm keeps its full stand-down (paraphrased, never quoted); the entry supersedes the prior entry's uncarved paraphrase of the same clause.
- [x] Run the budget gate and the em-dash scan; land the two edits and the changelog entry as one commit naming this plan's origin row.

### Task 2: name the lane-switch arm in the composed stop-clause block

- [x] In agents/skills/maintenance/zcode-dispatch-ladder.md, extend the normalization marking duty: a dry-stop clause in the stop-clause block names the lane-switch arm beside it (the starvation switch, `mode-starved-bypass:<lane>`, per decisions.md's Exec-mode selection rule and the Starvation switch paragraph), so a fired session at a starved boundary reads the switch from the payload, never by inference.
- [x] Run the budget gate and the em-dash scan; land the edit as one commit naming this plan's origin row.

### Task 3: state the outrank rule in the Starvation switch paragraph

- [x] In agents/skills/maintenance/SKILL.md, extend the Starvation switch paragraph: the switch outranks plans-scoped payload restrict wording at a starved boundary (use that exact phrase); a payload whose transmitted text carries the plans-first preference family's restrict wording ("Plans only" included) does not hold the stand-down at the switch's own predicate boundary; a payload restricting the run to a named target or an explicit target set is a different class and keeps the decisions.md D1 ask-scope stand-down (the switch's composition never reaches it); the explicit full-stop order family (an ordinal stop or continuation-refusal) still ends the session, never overridden; cite the operator's answered question docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md as the witness in one line.
- [x] Run the budget gate, the em-dash scan, and the validation pins; land the edit as one commit naming this plan's origin row.
- [x] Verify the backing question docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md lists this plan's path in its for-list (already joined; no mutation owed) and record the verification in the landing report.

## Disposition of question file

Resolution: operator. The operator's answer, recorded verbatim in docs/history/questions/answered/2026-12-05-promote-occupied-pick-follow-on-arm.md (asked 2026-12-05, answered, landed at that answered/ path 2026-12-07): "sure we can promote, but if all plans are taken and there is nothing to execute the session should switch to authoring instead. The idea of maintenance be able to exec and auth was that it will consciously select what is more appropriate now. So even if operator ordered one thing it's ok for maintenance skill to switch to other duties if the ordered thing is not possible to process". Deciding record: this plan's own archive landing (2026-12-07), which executes the answered promotion; the question file stays in answered/ (it approves machinery) with this plan's entry removed at this archive and the live race-loser row entry kept.

## Disposition of migrated backlog items

Former backlog origin: docs/history/backlog/2026-12-07-starved-carrier-lane-switch-no-standdown.md (deleted in this archive commit; the plan above is the record of its repair). Rejected rulings: none.
