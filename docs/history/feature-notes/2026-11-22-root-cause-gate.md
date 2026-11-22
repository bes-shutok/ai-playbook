# Feature note: root-cause gate and meta freeze (2026-11-22)

Plan: `docs/history/plans/2026-11-22-root-cause-gate.md`. Origin: the 2026-11-22 eagle-view analysis and the simple-concurrency-model plan (landed as `e7abdec40`), which fixed the concurrency symptom and left the treadmill.

## Problem

The eagle view named four causes of the treadmill:
1. A closed review loop on the harness's own diffs.
2. No signal from outside the harness.
3. Every residual finding becomes a backlog row.
4. Shared mutable files on `main`.

The concurrency plan fixed only (4). Nobody asked the operator "fix the conflicts only, or the treadmill?". The agent chose the narrow scope by itself.

The day it landed, the same pattern continued: 17 `backlog:` commits, 17 `plans:` commits, and lesson 503. One example: `2026-11-22-oneshot-automation-silent-pre-fire-drop`.
- **Cause, per the row's own forensics:** an agent's deconfliction sweep deleted automations that other agents had armed.
- **Routed fix:** "a dropped-carrier disposition arm, twin mutual-id recording, and a bookkeeping clearance sentence". That adds machinery to guard machinery.

## Why the workflow produces symptom fixes

Three read-only audits of the current skills (2026-11-22):

| Point | Gap | Where |
|---|---|---|
| Backlog | The item asks for problem, consequence and fix. It has no cause field and no "why does this keep happening". Of the 12 newest rows, 2 fix a symptom, 7 go one level down, and 3 reach a systemic cause. | `receiving-review` Backlog capture; `learn` step 1.8 and 1.9 |
| Backlog | Close-by-delete hides recurrence. Dedupe searches open rows only. | same |
| Plan | investigate Stage 2 asks why a mechanism exists, not why the failure class recurs. | `investigate` Stage 2-3 |
| Plan | The goal is "as given in the ticket ... not as broadened by the agent". On the maintenance path a deeper cause is an `omit-extension`, dropped with no record. | `plans/phase-1-requirements.md` scope-extension gate |
| Plan | Unattended runs answer framing doubts with "the best-supported in-scope option" and "accept all recommended options ... without asking me". | phase-1 maintenance arm; `maintenance/template-authoring.md`; `maintenance/decisions.md` |
| Review | No lens asks "symptom or cause?" or "was this fixed before?". Workers do not get the origin row or the surface's history. No readiness blocker can say "treats a symptom". | `review-plan`; `review-agents/architecture.md` |

**Common mechanism:** every step checks fidelity to the framing it received. No step owns "is this the right problem?". In unattended mode only the operator may widen scope, and the operator is excluded. So the narrowest fix always wins.

`AGENTS.md` already has a Machinery admission protocol ("No incident, no blocking gate"). It did not stop the growth because the harness supplies its own incidents without limit.

## Measured recurrence

Count of backlog rows and plans added in the last 60 days (deleted and completed ones included) that name a surface in their first 12 lines:

| Surface | Count |
|---|---|
| `agents/skills/done/SKILL.md` | 50 |
| `scripts/plan_readiness.py` | 44 |
| `scripts/check_maintenance_pins.sh` | 36 |
| `agents/skills/maintenance/zcode.md` | 29 |
| `scripts/land_squash.sh` | 13 |
| `agents/skills/self-heal/SKILL.md` | 13 |
| `agents/skills/doc-hierarchy/SKILL.md` | 2 |
| `agents/skills/tdd-guide/SKILL.md` | 0 |

A header-only match separates the treadmill surfaces from the skills that serve other projects. A whole-file match does not: it gives 155 to 344 for the harness surfaces, and 4 for `tdd-guide`.

## Design

### Cause check (one home: the `root-cause` skill; see the 2026-11-23 update)

The same five answers at every point where work is framed (backlog capture, investigate, plan authoring, review):

1. **Seen:** `python3 scripts/cause_check.py seen <surface-path>...` gives the number of rows and plans added in the last 60 days that name the surface in their header.
2. **Why chain:** symptom, then mechanism, then why the mechanism produces this class. Name the generalize family (A-H) when one fits.
3. **Level:** the link the fix touches: `symptom`, `mechanism` or `cause`.
4. **Self-made:** did the harness build the failing thing, and does the fix add more of it?
5. **Delete option:** what breaks if the mechanism is removed instead of hardened?

### Triggers (an operator decision is required when any is true)

- **T1 recurrence:** Seen is 3 or more (operator decision 2026-11-22).
- **T2 machinery on machinery:** Self-made is yes and the fix adds machinery: a gate, check, validator, receipt, seal, pin, ledger, or duty sentence.
- **T3 shallow fix:** Level is below the deepest link the why chain names.
- **T4 scope:** fixing the cause needs work outside the item's scope.

T1 is computed by a script. T2-T4 are declared by the author and challenged by the reviewers.

### Operator questions

- One file per surface: `docs/history/questions/<date>-<slug>.md` (operator decision 2026-11-22), whose `for:` list names the plans and rows it decides. It holds:
  - the cause check
  - 2-3 options with a recommendation
  - an `answer:` field that only the operator's words fill
- **Interactive session:** ask in chat, then record the answer in the file, quoted.
- **Unattended session:** write the file with an empty answer, hold the item or plan, and go on with other work. Never fill the answer with a default.
- The file is deleted in the commit that completes the work it decided.

### Hard stop

The gate covers plans only. Work with a fired trigger never goes to the ad-hoc exec lane. The rule is enabled per repository by `docs/history/questions/README.md` and its `enabled:` date. Plans committed earlier are grandfathered unless they opt in. Held work (named in the `for:` list of an unanswered question file) is filtered out of the maintenance survey before lane selection and is never counted as a failure.

`scripts/plan_readiness.py` refuses a plan in two cases. This is blocking from day one: the operator approved the net growth on 2026-11-22, and the concurrency plan is the true catch.
- The plan has no `Surface:`, `Fix level:`, `Triggers:` and `Operator decision:` header lines.
- A trigger fired (T1 computed, T2-T4 declared) and `Operator decision:` does not name a question file with a non-empty `answer:`.

### Meta freeze (tightens AGENTS.md Machinery admission protocol)

- A new gate, check, validator, receipt, seal, pin, ledger or duty sentence is admitted only with one of these witnesses (operator decision 2026-11-22):
  - an incident from a project other than this repository
  - an answered operator question that approves it
- An incident inside the harness alone never qualifies.
- **Delete before hardening:** a fix to harness machinery first records the delete option. Hardening is chosen only when the operator answer or a consumer incident requires it.

### Review

- review-plan and doing-code-review (when the diff closes a backlog row or executes a plan) pass these to the workers: the origin row, the investigate entry, and the `cause_check.py seen` output.
- The architecture lens asks:
  - "cause or symptom?"
  - "fixed before?"
  - "adds machinery to fix machinery?"
  - "which family?"
- A new readiness blocker: "a trigger fires and there is no operator decision".

### Maintenance

- "Framing decision when a cause trigger fires" joins the user-only decisions.
- The survey skips items and plans that have an unanswered question file.
- The turn output lists the open questions.
- Everything else stays autonomous.

## Expected effect and cost

- Most work on harness-core surfaces will stop for an operator answer. That is the intent: those surfaces are the treadmill.
- Skills that serve other projects stay below the trigger.
- With the freeze, the expected answer for most harness-internal hardening is "drop" or "delete the mechanism".
- **Cost:**
  - one small script with a test
  - one rule in an existing validator
  - text in seven skill files and AGENTS.md
  - more operator questions per day at first

## Update (2026-11-22, operator direction): cause pass first, then ask

The first draft asked the operator whenever a trigger fired. On harness-core surfaces that would ask on almost every item and leave little autonomy. The operator directed: the agent tries to find the cause itself and asks only when it cannot find a leaner solution.

- **A trigger starts a cause pass:**
  - the agent reads the surface's history and why earlier fixes did not hold
  - it traces the cause with evidence (`path:line` or a commit)
  - it lists at least two options, one of which deletes the mechanism
- **Lean option:** it adds no machinery, its net non-test line change on harness surfaces is zero or less, and it stays inside the item's surfaces and their direct callers. A lean option that fixes the cause proceeds without asking (`Resolution: lean`).
- **Ask conditions:**
  - A1: no lean option exists
  - A2: no cause was found with evidence
  - A3: the scope bound is crossed (behavior that other projects see, or the deletion of something that the operator or a consumer incident put in place)
  - A4: a reviewer disputes the cause twice
  - A5: the landing lean check fails
- **Backstops:**
  - The review panel checks the cause claim.
  - `land_squash.sh` runs `cause_check.py lean-check` on the real diff of a lean plan. If the diff breaks the lean claim, the landing is refused and a question is filed.
- **Asymmetry:** agents may remove machinery on their own, but they ask before they add it.

## Update (2026-11-22, operator direction): Question standard

Questions must be clear and short, use few special words, define every special word, and give detailed context with examples. Every question file has these sections, in order:
1. one plain question line of 25 words or fewer
2. two or three options, the recommended one first with its reason
3. what happened
4. why it matters
5. what I tried
6. examples
7. words used (a one-line definition of every special word)

The question line and the options carry no identifiers. `cause_check.py lint-question` checks the structure. `cause_check.py digest` shows all open questions in one view. The plan's own question file is the first worked example.

## Update (2026-11-23, operator direction): a dedicated root-cause skill

The operator asked for root-cause analysis to live in its own skill and to use known methods such as 5 Whys, reusing public work where it fits.

**Survey of public skills (2026-11-23):**

| Skill | Method | Evidence per why | Several causes | Checks earlier fixes |
|---|---|---|---|---|
| cc-thingz `root-cause-investigator` | fixed five levels | weak | no | no |
| meiiie `structured-root-cause-research-skill` (MIT) | typed evidence list, first divergence, competing hypotheses, cause roles | strong | yes | no |
| awesome-skills `5-whys-skill` (MIT) | why table with evidence, stop conditions, backward check | good | yes | no |
| markpitt `root-cause-analysis` | chooses 5 Whys, fishbone, Pareto, or fault tree | in resource files | by method | no |
| NeoLabHQ `why` (GPL-3.0) | plain 5 Whys | no | yes | no |

`systematic-debugging` (already in this repository) covers a single code defect well: it requires a root cause before a fix, and it traces back to the origin.

**Finding:** no public skill asks why the earlier fixes on the same surface did not hold. That is the treadmill failure, so no skill fits as a vendored copy.

**Method choice:** plain 5 Whys is not used alone. It follows one chain, so it gives a narrow view, and different people reach different root causes from the same facts. Practitioners use it on the best-supported branch after a wider search. Sources: BMJ Quality & Safety (2016, "The problem with '5 whys'"); O'Reilly, "The infinite hows".

**Design:** the `root-cause` skill is written fresh and holds the cause check, the triggers, the cause pass, and the ask conditions. The Question standard is in a second file of the skill, which the agent loads only when it writes a question. The triggers come first in the skill, so a reader with no trigger stops early. The cause pass runs six steps:
1. frame
2. history of earlier fixes and why each did not hold
3. why table: at least two branches, each link with its evidence marked observed or inferred, each branch with the observation that would disprove it, and a stop at the earliest divergence and at a cause the repository can change; at most 8 rows
4. self-made check
5. options, with a delete option, the lean tests, and the Level of each
6. backward check against every earlier occurrence

The output fits on one page. An unattended run that cannot finish within it holds the item as "no cause with evidence" rather than guessing. With no trigger, the agent records only the five answers, with a one-line Why chain, and a single code defect uses `systematic-debugging` alone. So the cost falls only on recurrent, self-made, shallow, or scope-crossing work. `generalize` keeps the families A-H, and the why table names one when it fits.

