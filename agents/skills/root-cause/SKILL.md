---
name: root-cause
description: >
  Find the cause of a recurring or self-made problem before a fix is framed. Use at every framing
  step (backlog capture, investigate, plan authoring, review) and on request. Records the cause
  check (five answers) and, when a trigger fires, runs the cause pass: fix history, a why table
  with competing branches, a self-made check, options with a delete option, and a backward check. Ends in a lean resolution or an operator question. Trigger phrases: "root
  cause", "why does this keep happening", "5 whys", "cause check", "symptom or cause".
---

# Root Cause

Every step that frames work checks the framing it received; this skill makes the step ask one more
thing: is this the right problem? A symptom-level fix leaves the cause, and the same files get
repaired again and again.

## Triggers (read this first)

A trigger starts a cause pass; it does not by itself ask the operator. With no trigger, use the
short path below and stop reading.

- **T1 recurrence:** Seen is 3 or more for any surface.
- **T2 machinery on machinery:** the harness built the failing thing, and the fix adds machinery.
- **T3 shallow fix:** Level is below the deepest link that the why chain names.
- **T4 scope:** fixing the cause needs work outside the item's scope.

T1 is computed. T2 to T4 are declared by the author and challenged by the reviewers.

- **Surface:** a repo path the work changes or the defect lives in. For a plan: the
  `Surface:` header plus every path in the tasks' `Files:` lines. For a backlog row: its `where:`
  path.
- **Seen:** the number of backlog rows and plans added under `docs/history/backlog/` or
  `docs/history/plans/` in the 60 days ending at the work's first commit date (today when it is
  not committed) whose first 12 lines name a surface as an exact path token. Deleted and completed
  items count. Pass the item being checked to `--exclude`, repeatable when several origins need separate exclusion. Question files are not counted.

  ```bash
  python3 scripts/cause_check.py seen --repo . [--until <date>] [--exclude <path>] <surface>...
  ```

  When `scripts/cause_check.py` is absent, use the copy under `~/.ai-playbook/scripts/`. The
  command prints `seen: N` (the largest number over the given surfaces) plus the matching items.
  Exit 3 means the history is incomplete (shallow clone) or git failed: report it, do not guess.
- **Level:** the link of the why chain that the fix touches: `symptom`, `mechanism`, or `cause`.
- **Machinery:** a gate, check, validator, receipt, seal, pin, ledger, or duty sentence.

## Short path and the cause check (no trigger)

Record only the five answers of the cause check, in 10 lines or fewer. Add nothing else: a backlog
row or an investigate entry has no `Triggers:` or `Resolution:` line (plan-header material). A plan in Gate scope still carries its header lines (see Plan header lines) and adds no
why table. The five answers:

1. **Seen:** the number from the command above.
2. **Why chain:** symptom, then mechanism, then why the mechanism produces this class of problem.
   One line. `none: mechanical change` is a valid Why chain.
3. **Level:** as defined above.
4. **Self-made:** did the harness build the failing thing, and does the fix add more of it? Cite
   one fact.
5. **Delete option:** what breaks if the mechanism is removed instead of hardened?

A single code defect with no trigger uses `systematic-debugging` alone. A backlog row records Seen,
Level and the Why chain (`seen:` and `level:` front matter, "Why it keeps happening" body); the
investigate entry and the plan header carry the answers too.

Everything below applies only when a trigger fired, or when the plan header lines are needed.

## Plan header lines

A plan in Gate scope carries these header lines. Gate scope: the repository has
`docs/history/questions/README.md`; the plan is top-level (not under `completed/`, `deferred/`, or
`rejected/`); and the plan was first committed on or after the README's `enabled:` date, or it
carries a `Triggers:` line. Older plans without the line are grandfathered.

- `Surface:` the surface paths, separated by commas.
- `Fix level:` the Level of the chosen fix.
- `Triggers: T1 <yes|no>, T2 <yes|no>, T3 <yes|no>, T4 <yes|no>`. All four are required; `yes` or
  `no` is each value's first token. The line records the values after the cause pass.
- `Resolution: lean` or `Resolution: operator`.
  - `lean` also needs `Cause evidence: <path:line or commit>` and
    `Lean claim: no machinery; harness non-test lines <= 0`. With no fired trigger, the value of
    `Cause evidence:` is `none: no trigger`.
  - `operator` also needs `Operator decision: <question file>`. When the operator answers an A5
    question, change the plan to `Resolution: operator` and name that question file; the landing
    lean check then does not run again.

## The cause pass

Run the six steps in order. The output fits on one page.

1. **Frame.** State the expected behavior, the observed behavior, and the surfaces.
2. **History.** Run `seen`. List the earlier fixes on each surface (from `git log` and the matched
   rows and plans); for each fix, say why it did not hold.
3. **Why table.** One row per link, with its evidence and a mark: `observed` (seen in a file, log,
   or commit, cited as `path:line` or a commit) or `inferred` (concluded from observed facts). A
   link that rests only on inferred facts is low confidence.
   - Make at least two branches; for each, write the observation that would disprove it, check
     it, and drop the branch it disproves.
   - A branch stops where behavior first differs from what was expected, and at a cause the
     repository can change.
   - There is no fixed count of five. At most 8 rows.
   - "The agent forgot" and "human error" are never a stop. Ask what made the error possible.
   - Name a root-cause family (A to H, see `generalize`) when one fits.
4. **Self-made check.** Did the harness build the failing thing? Does the fix add more of it?
5. **Options.** At least two. One of them deletes the mechanism. Give the Level of each. An option
   is a **lean option** when it passes all four tests. Harness surface: any path under `agents/`
   or `scripts/` (test files excluded), and `AGENTS.md`. Test file: a path whose file name matches
   `test_*.py`, `*_test.*`, or `*.test.*`, or a path under a `tests/` directory.
   - it fixes at cause level: `Fix level: cause`, and T3 is `no`;
   - it adds no machinery;
   - its net non-test line change on harness surfaces is zero or less;
   - it changes only the plan's surfaces (`Surface:` plus `Files:` paths). A direct caller that
     must change is listed in `Files:`.
6. **Backward check.** For each earlier occurrence from step 2, ask: would the chosen fix have
   prevented it? An option that fails this is not at cause level.

If an unattended run cannot finish within one page, treat the item as ask condition A2.

## Ask conditions

A lean option that fixes the cause goes ahead with `Resolution: lean`. The review panel checks the
cause claim; the landing lean check (`cause_check.py lean-check`) checks it against the real diff. A surface with Seen 3 or more (a repeat-offender surface) never asks by itself; a
passing lean fix goes ahead with `Resolution: lean`. The agent asks the operator only when a
genuine uncertainty or an operator-only decision stands: one of A1-A5 or the framing uncertainties
below:

- **A1:** no lean option fixes the cause (the fix must add machinery or grow the harness). For a
  Gate-scope plan, `T2 yes` always uses `Resolution: operator` backed by an answered question file
  under `docs/history/questions/` whose `for:` lists the plan (a consumer-project incident supports
  admission under `AGENTS.md` or in the question file, never bypassing `plan_readiness.py`);
  for small priced net growth (every admission test passes), the standing policy file
  `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`
  settles the ask, and A1 binds it instead of asking again; when the operator's ask or another
  standing answered file settles the decision, bind that file instead of asking again.
- **A2:** the cause pass found no cause with evidence, or its output did not fit one page; the
  question file's `## What I tried` names which.
- **A3:** the cause fix crosses the scope bound: it changes behavior that other projects see, or it
  deletes something that an answered question file or a consumer incident put in place.
- **A4:** a reviewer disputes the cause or the lean claim, and one more cause pass does not settle
  it.
- **A5:** the landing lean check fails.

Framing uncertainties (outside A1-A5):

- the ask is ambiguous on scope, automaticity, or a boundary the fix must respect;
- an irreversible or outward-facing step has no standing authorization;
- two authority surfaces (facts, lessons, answered questions) disagree on what to do.

Do not ask when the operator's ask already authorizes the work, a conventional default exists,
or the repository (files, history, facts) answers it (witness:
`docs/history/questions/answered/2026-12-01-weekly-upstream-skill-check.md`). So the agent may remove
machinery on its own, and asks before adding unapproved machinery.

**How to ask.** Read `question-standard.md` first. When an interactive chat ask already authorizes
the work, create a question file under `docs/history/questions/` as the admission witness. List any
governed work in `for:`, adding each entry with `cause_check.py add-for <file> <path>` (repo copy first, then the deployed copy when the repo copy has no `add-for`), and pass `cause_check.py lint-question`. Otherwise present the question per
`agents/skills/answer/SKILL.md`. Record `answer:` per `agents/skills/answer/SKILL.md` Stage 2 and
dispose the file per Stage 4. When a Gate-scope plan relies on
a standing answered question under `docs/history/questions/answered/`, add the plan path to that
file's `for:` list with `cause_check.py add-for <file> <path>` (repo copy first, then the deployed copy when the repo copy has no `add-for`) (pruned back out at archive per `agents/skills/plans/plan-lifecycle.md`) so
`cause_check.py` accepts it. In an unattended session, never fill `answer:` (agent-authored backlog
rows are not operator answers, and defaults are never substituted): write the question file with
`answer: ""`, run `python3 scripts/cause_check.py lint-question <file>`, hold the work, and go on
with other work.

## Integration Points

- **systematic-debugging:** when the bug's surface has Seen 3 or more, or the fix adds machinery,
  that skill runs this cause pass. A single code defect with no trigger uses `systematic-debugging`
  alone, and its backward trace supplies the rows of the why table.
- **receiving-review:** Backlog capture records `seen:`, `level:` and the Why chain on each item
  and applies its recurrence rule when Seen is 3 or more.
- **learn:** Steps 1.8 and 1.9 file items in that same shape, under the same recurrence rule.
- **execute-plan:** the Phase 4 follow-up conversion creates items in that same shape.
- **investigate:** Stage 2 runs this cause pass when a trigger fires, and the entry carries the
  cause check and the resolution. A fired trigger never produces an exec-lane entry: it produces
  a plan-lane entry with a lean resolution, or a question file and a skip reported as
  `needs-operator: <question file>`.
- **plans:** Phase 1 runs the problem framing (the cause check, and the cause pass on a trigger)
  before its scope-extension gate; Step 1.4 records the result. A lean cause fix is plan scope.
- **answer:** the answer skill owns the answer side: when a question file exists, the
  presentation, the answer recording, the adjudication routing, and the disposal are owned by
  `agents/skills/answer/SKILL.md`; this skill keeps the Question standard, the recurrence rule,
  and the mechanical checks.
- **review-plan:** Step 1 reads the cause inputs for the workers, a fired trigger with no accepted lean
  resolution and no answered operator decision is a readiness blocker, and a dispute of the cause or
  the lean claim that survives the fold is A4.
- **review-agents:** the architecture lens carries `architecture#symptom-vs-cause`, which owns a
  reviewer's questions.
- **doing-code-review:** when the diff closes a backlog row or executes a plan, the
  design-simplicity worker gets the same inputs and applies that pattern.
- **maintenance:** the survey removes held work (`cause_check.py held`, and plans whose readiness run
  prints `needs-operator:`) before lane selection and prints the `digest` view; D1 and D2 pick only
  from the filtered sets; a child that ends on a question file or a `needs-operator:` refusal records
  `failed` with `outcome_reason` `needs-operator` and earns no failure or progress credit. The
  authoring prompt never accepts an ask condition by default: it writes the question file, lands it
  on its own branch, and ends with no plan.
- **session-rem:** a pattern first seen in a session digest enters a cause pass as history evidence; its Seen count comes from `scripts/cause_check.py seen`, never from digest counts.

## Sources

The method follows known root-cause practice; the ideas below come from public skills. No text is
copied from them.

- The structured-root-cause-research skill by meiiie (MIT): observed and inferred evidence marks,
  competing branches each with a disproving observation, and the stop at the first divergence.
- The 5-whys skill (awesome-skills, MIT): the why table with evidence on every link, and the stop conditions.
- The case against a single 5 Whys chain: BMJ Quality and Safety (2016), "The problem with
  '5 whys'"; and "The infinite hows" (O'Reilly).

The history pass, the self-made check, the delete option, the triggers, and the ask conditions are
this repository's own.
