# Question standard

Load this file only when you write a question for the operator. The ask conditions are in
`SKILL.md`.

## Question file

Path: `docs/history/questions/<date>-<slug>.md`. One open file per surface. Later work on the same surface is added to the file's `for:` list while the file stands unanswered. A Gate-scope plan relying on a standing answered file under `docs/history/questions/answered/` also adds its plan path to `for:`. Add each entry with `python3 scripts/cause_check.py add-for <file> <path>` (repo copy first, then the deployed copy when the repo copy has no `add-for`), never by hand edit. The plan path is pruned back out at archive per `agents/skills/plans/plan-lifecycle.md`.

Front matter:

```yaml
---
asked: 2026-01-31
for:
  - docs/history/plans/2026-01-31-example.md
answer: ""
---
```

- `asked`: the date the question was written.
- `for`: a list of the repo-relative paths of the plans and backlog rows that the file decides. When an investigate emission routes a plan-lane entry this file decides, its anticipated plan path is added to `for:` at emission time with `cause_check.py add-for <file> <path>` (repo copy first, then the deployed copy when the repo copy has no `add-for`). The path follows `docs/history/plans/<emission-date>-<entry-slug>.md` and lands beside the origin row. The investigate skill's Stage 4 emission rule owns the composition duty. This file states the same requirement so the two homes do not drift. The listed targets are not deleted while `answer:` stands empty. A decline or other target-consuming deletion records the pending question and leaves the target's disposition to the answer.
- `answer`: empty until the operator answers. Then it holds the operator's answer recorded per `agents/skills/answer/SKILL.md` Stage 2, in double quotes.
  It may span lines. Recording the answer carries the Answer-recording disposition duty of
  `agents/skills/plans/plan-lifecycle.md` (prune dead entries; dispose when the list holds no
  entries). The presentation, the recording, the adjudication routing, and the disposal are owned
  by `agents/skills/answer/SKILL.md`.

**Answered** means all three of these are true:

- the question file exists;
- its `for:` list contains the path being checked;
- its `answer:` holds a quoted statement that is not empty and is not a placeholder (`""`, `~`,
  `null`, `none`, `TBD`, `TODO`, `n/a`).

In an interactive session, record the operator's answer in double quotes per
`agents/skills/answer/SKILL.md` Stage 2. An unattended run never fills `answer:`.

## Question standard

The file reads clearly to a person who did not follow the work. Follow the plain-English rule in
`AGENTS.md`. The file has these sections, in this order:

1. `# Question:` one plain sentence of 25 words or fewer that the operator can answer by choosing
   an option.
2. `## Words used`: the dictionary, read first, directly under the question line. A one-line plain
   definition of every term that is not everyday English: project terms, skill and script names,
   and identifiers such as T1, A1 or D2. Every later section reads with its terms already defined.
3. `## Options`: start with two leading lines before the numbered options.
   - `Recommended: <option choice>` names the recommended option.
   - `Why: <one plain sentence>` states the reason for that recommendation.
   - List two or three numbered options below those lines, with the recommended option first.
   - Each option states what happens, plus its cost or risk.
4. `## What happened`: the concrete event, with dates, file paths, and a short excerpt.
5. `## Why it matters`: the consequence in plain words.
6. `## What I tried`: the cause pass, the cause found or not found, and why each option failed the
   lean test. For ask condition A2, say whether no cause was found or the output did not fit one
   page. For ask condition A5, give the measured values from the landing lean check.
7. `## Examples`: a before and after for each option.

The question line and the options use no identifier and no abbreviation. Those go into the
`Words used` section at the top.

Before you leave the file, run `python3 scripts/cause_check.py lint-question <file>` (the path
rule for `cause_check.py` is the one given for `seen` in `SKILL.md`). It must print
`OUTCOME: pass`. It checks the section names and order, the question length, the option count,
identifiers in the question and options, and a `Words used` entry for each backticked term and
identifier. It warns (exit 0) when leading `Recommended:` or `Why:` lines are missing, empty, out
of order, or buried. Older archived files stay valid. Check the wording and confirm the
recommended option is first yourself.
`python3 scripts/cause_check.py digest --repo .` shows every open question and any answered residue in one view. When `scripts/check_sentence_length.py` is present, run `python3 scripts/check_sentence_length.py <file>` and tighten flagged prose before committing.
