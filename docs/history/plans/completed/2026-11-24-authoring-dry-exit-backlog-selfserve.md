# Plan: authoring dry-exit backlog self-serve

Backlog origin: docs/history/backlog/2026-11-24-authoring-dry-exit-backlog-selfserve.md
Driving force: automation
Surface: agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-24-authoring-dry-exit-backlog-selfserve.md
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-authoring-dry-exit-backlog-selfserve-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (branch tip c6b9fff1d; pre-archive flip; squash-landed via land_squash)

## Terms

- authoring child: a session dispatched to author one plan through the plans skill under the maintenance loop; its payload template is the block in `agents/skills/maintenance/template-authoring.md`.
- dry exit: a session ending its lane because its scoped candidate set was empty; distinct from the repository being out of work.
- entry queue: the prepared-work directories `docs/history/prompts/plan/` and `docs/history/prompts/exec/`.
- uncovered row: a backlog item no prompt entry cites and no existing plan covers.
- self-serve duty: the child-case obligation added by this plan: on a dry scoped source under usable allowance, report the census depth and run one bounded investigate conversion in-session.
- starvation switch: the maintenance skill paragraph that lets a starved turn convert lanes; currently scheduler-turn machinery.
- same-session boundary: the investigate rule that a freshly emitted prompt entry waits for a later plans session instead of being authored by the session that emitted it.
- usable allowance: the quota probe's `pause_decision: continue` reading; the 5h limit is not low.

## Why

Maintenance sessions holding hours of unused allowance stop when their scoped source directory is empty, while uncovered backlog work waits one directory away. The discovery rules that would convert a dry exit were written for scheduler turns, and the scheduler parent has been dark since 2026-11-23T04:55Z, so in a child-only fleet nothing owns the conversion. The operator answered the routed question by directing backlog self-serve: find uncovered rows, prepare them, and author from entries already waiting.

## Gist & Examples

TLDR: a dry authoring child reports the uncovered-backlog depth and runs one bounded investigate conversion instead of stopping blind, so allowance converts to prepared work without manual direction, per the automation force.

Before: on 2026-11-24 both 00:14Z authoring children found the entry queue empty and stood down while roughly 27 actionable rows (15 uncovered by any entry or plan) waited; the refilled entries waited for an authoring carrier that did not exist, and the operator personally directed the next authoring in chat.

After: the next dry authoring child reports the source-queue depth, the adjacent queue depths, and the uncovered census, runs the Stage 0/1 conversion over one bounded group, lands every routed entry or records an investigate-defined skip, authors from any entry already waiting before the session started, and reports the arc. A freshly emitted entry keeps the next-turn boundary.

## Outcome

An authoring session whose scoped source is dry converts its remaining allowance into prepared or authored work instead of standing down blind.

- The dry-exit report names the adjacent queue depths and the uncovered census, so the fleet-arming actor can lane the next fleet from the report alone.
- One bounded investigate conversion runs in-session per dry exit, moving at least one uncovered group to a committed entry or a recorded skip.
- Entries already waiting before the session started are authored in-session; freshly emitted entries keep the investigate next-turn boundary.

Gate delta: additions priced: one child-case duty paragraph in the authoring blueprint (a prose-only requirement carrying one bounded conversion arm) and one by-reference pointer line in the starvation switch. Machinery admission citation: witness, the answered operator question docs/history/questions/2026-11-24-authoring-dry-exit-backlog-selfserve.md plus the 2026-11-24 twin dry exits (allowance idle, 27 actionable rows waiting, manual operator direction required); expected catch frequency, every dry authoring walk in a child-only fleet, currently the only fleet shape running; false-positive cost, one backlog census plus one bounded investigate conversion per dry exit, both bounded and self-reporting; sunset/review, review 2027-02-21 alongside the other 2026-11 admission reviews. Removals: the blueprint's FINAL STEP queue-empty conversion arm is folded into the new duty paragraph rather than duplicated, bounding the net growth (the fold is also the byte-budget paying sibling); the fold carries the arm's "unless monitor already investigated" carve-out and its "otherwise D-18 blocked-retry, never queue-empty" failure routing verbatim into the duty paragraph, so no semantics strand. Blocking review-layer duties added: none.

## Assumptions

- assume the child-case conversion stays bounded to one group per dry exit; basis: the blueprint FINAL STEP arm's existing one-group shape and the investigate skill's bounded one-group unit.
- assume freshly emitted entries keep the investigate next-turn boundary; basis: the question file's option 1 text ("prepares an uncovered item for later planning, and authors from any entry already waiting"), whose self-serve shape the operator's answer directs, plus the investigate boundary's authoring-hygiene rationale; the next-turn carve-out for freshly emitted entries is this plan's implementation of that option text.
- assume the duty keys on usable allowance, not a fixed quota threshold; basis: D-6's "5h limit is low" stop condition (active under D-17) and the FINAL STEP arm's "if quota and directive permit".
- assume payload wording that orders a stop after the scoped walk is honored only where it is an explicit current operator stop; a standing payload without one inherits the blueprint duty; basis: D-17's preserved explicit-stop clause, D-17 being the live continuation home (D-6's continuation wording is superseded by D-17; its primary 5h-pause clauses remain active under D-17).

Decision points requiring a grill: same-session authoring of a freshly emitted entry: resolved by this plan's boundary implemented from the operator's answer (verbatim in docs/history/questions/2026-11-24-authoring-dry-exit-backlog-selfserve.md, answered 2026-11-24: find uncovered items and create a plan to fix those) together with that file's option 1 text the answer directs (prepare for later planning, author from already-waiting entries); affected: Task 1 duty paragraph and Task 2 pointer line; none remain.

## Standing constraints

- Skill-text anti-growth rules (AGENTS.md): land the rule, not the story; operative text cites the incident in at most one line; the byte-budget gate (`scripts/skill_text_budget.py`) is the enforcing instrument and a cap breach is paid by same-change deletions.
- Name the home or the absence: the child-case duty's home is the blueprint paragraph; the scheduler-turn starvation switch only points at it (by reference, never a restatement).
- Insertion-point pin: the duty paragraph replaces the FINAL STEP conversion arm in place at the fenced block's tail; never insert lines above the payload paragraph, whose positional index the pinned suite `scripts/test_execute_plan_referral_contract.py` reads (template-authoring.md lines 12 and 14).

## Evaluation Criteria

**Quality dimensions:**
- correctness: the duty fires exactly on a dry scoped source under usable allowance; the report names source depth, adjacent depths, and census; the scheduler-turn dispositions are unchanged outside the pointer line; the folded FINAL STEP arm's "unless monitor already investigated" carve-out and "otherwise D-18 blocked-retry, never queue-empty" routing are carried by the duty paragraph verbatim.
- simplicity: the blueprint carries one conversion paragraph, not two overlapping arms; the folded arm leaves no stranded references and no silently dropped clause; no rule text is restated across files.

**Done when:**
- `agents/skills/maintenance/template-authoring.md` carries the child-case dry-exit self-serve duty with the census-report, one-group-conversion, already-waiting-authoring, and next-turn-boundary obligations.
- `agents/skills/maintenance/SKILL.md`'s starvation switch paragraph carries the child-case pointer by reference.
- The byte-budget gate, em-dash gate, and public hygiene scan pass on the touched files.

**Ship when:**
- none; repository-internal change.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/template-authoring.md` (Task 1)
- `agents/skills/maintenance/SKILL.md` (Task 2)

**Tests:**
- none; prose-only change validated by the repository gates in Validation Commands.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when a change is substantively required to keep docs aligned with the feature; not every path needs listing upfront. A doc-closure task should include search/grep for stale references, not only pre-listed paths.

**Out of scope; reject unless plan-related:**
- `agents/skills/investigate/SKILL.md`; frozen: its Integration Points text already documents the dry-exit conversion form, and this plan only points at it.
- `docs/maintenance/operator-directives.md`; frozen: D-6/D-17 already own the continuation and stop semantics this duty defers to.

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh touched
python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: blueprint child-case dry-exit self-serve duty

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/template-authoring.md`

Primary class anchors:
- `Authoring child (plans skill)` in `agents/skills/maintenance/template-authoring.md`

- [x] The blueprint's FINAL STEP queue-empty conversion arm is folded into one child-case dry-exit self-serve duty that replaces it in place: given an authoring child whose scoped source is dry and whose quota probe reads continue, expects the session to (1) report the source-queue depth, the adjacent prompt-directory depths, and the uncovered-backlog census depth, (2) run investigate Stage 0/1 over one bounded uncovered group in-session, committing every routed entry or recording an investigate-defined skip, and (3) author from any plan-lane entry already waiting before the session started; the duty paragraph carries the folded arm's "unless monitor already investigated" carve-out and its "otherwise D-18 blocked-retry, never queue-empty" failure routing verbatim, and the FINAL STEP retains its D-17 application sentence without the conversion arm [class: IMPLEMENTATION_REQUIRED]
- [x] Freshly emitted entries keep the next-turn boundary: given an entry the session itself emitted in the conversion step, expects the duty to route it to `docs/history/prompts/plan/` for a later plans session, never same-session authoring [class: IMPLEMENTATION_REQUIRED]
- [x] Explicit stops still win: given an explicit current operator stop or a low 5h reading at the dry boundary, expects the duty to yield to the stop while the census report still lands in the stand-down report [class: IMPLEMENTATION_REQUIRED]
- [x] Gates stay green after the edit: given the file growth from the duty paragraph, expects the byte-budget, em-dash, and hygiene commands in Validation Commands to pass, the pinned positional lines of `scripts/test_execute_plan_referral_contract.py` to stay intact under the insertion-point pin (Standing constraints), and any byte cap breach paid by same-change deletions in the blueprint [class: REPOSITORY_TEST]

### Task 2: starvation-switch child-case pointer

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/SKILL.md`

Primary class anchors:
- `Starvation switch` in `agents/skills/maintenance/SKILL.md`

- [x] The starvation switch paragraph carries the child-case pointer by reference: given a reader of the paragraph, expects one added line naming the blueprint duty as the child-case home, with no rule restated [class: IMPLEMENTATION_REQUIRED]
- [x] Scheduler-turn dispositions unchanged: given the paragraph's existing scheduler-turn text, expects zero semantic edits outside the added pointer line [class: REPOSITORY_TEST]

## Disposition of question file

Retroactive record dated 2026-11-24: the question-file closeout duty (agents/skills/plans/plan-lifecycle.md, "Question-file closeout") landed after this plan's archive, so the section is appended now; every pre-existing byte above is unchanged.

- Question file: docs/history/questions/2026-11-24-authoring-dry-exit-backlog-selfserve.md
- Resolution: operator (header)
- Operator's answer, verbatim: "We jhave dozens of backlog items, so instead of stopping you should find ones that are not covered yet and create a plan to fix those"
- Deciding evidence: the operator answered 2026-11-24 (the question file's asked date) by directing backlog self-serve; the plan was archived 2026-11-24; the question's `for:` list named this plan and its deleted backlog origin, so the settled file is deleted in the same commit as this section, with the deciding commit digests carried by that commit's message.
