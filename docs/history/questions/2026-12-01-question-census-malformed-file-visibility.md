---
asked: 2026-12-01
for:
  - docs/history/backlog/2026-12-01-question-file-without-front-matter-invisible-to-census.md
  - docs/history/plans/2026-12-01-question-census-malformed-file-visibility.md
answer: "ok"
---

# Question: Should the question digest report files with missing headers, also block commits that fail the check, or keep skipping them?

## Options

1. Report malformed question files inside the question digest without adding a filing blocker, because one missed ask already stalled a landing while keeping the change a small repair; cost: the check script grows by a few lines on a file touched four times in sixty days.
2. Report malformed files in the digest and also block commits that fail the question check; cost: adds a new blocking check to the workflow with no incident from another project.
3. Keep skipping files without valid headers in the digest; cost: future malformed question files stay invisible to the survey and may wait for a manual session to surface.

## What happened

On 2026-11-30 a landing-blocked question file was committed in `edb4df5eb` without YAML header lines and with non-standard section names. The repository question survey (`scripts/cause_check.py` with `digest`) reported `no open questions` while that question stood open and unanswered, and `lint-question` failed on it with six missing-section errors. The walk function `question_files` (added in `a637b4ac1`) keeps only files where `parse_front_matter` returns parsed header data (`if data is not None:`), so `cmd_digest` silently omits any malformed file. The backlog row `docs/history/backlog/2026-12-01-question-file-without-front-matter-invisible-to-census.md` and plan entry `docs/history/prompts/plan/2026-12-01-question-census-malformed-file-visibility.md` recorded the incident after the operator answered the ask manually in an interactive session.

## Why it matters

Surveying sessions rely on the question digest to surface open operator decisions. When a malformed file silently drops from the digest, an unanswered ask can hold up a landing without appearing in any survey report until someone notices it by hand.

## What I tried

The cause pass traced the blindness to `question_files` in `scripts/cause_check.py`, which drops every file under `docs/history/questions/` whose header does not parse, while the filing-side lint reminder in `agents/skills/done/SKILL.md` is advisory prose that was skipped. Recomputing recurrence with `seen` on `scripts/cause_check.py` returned four matching rows and plans in the last sixty days, firing trigger `T1`. No lean option fixes the cause: removing the header format breaks every consumer that reads `for` lists and answers, removing the digest removes the open-question survey, and adding malformed-file reporting to `scripts/cause_check.py` increases non-test script lines above zero (ask condition `A1`). Because both `T1` and `A1` fired, this walk writes this question instead of authoring a plan.

## Examples

Option 1: before, committing a question file with missing headers makes `digest` print `no open questions` and hide the file; after, `digest` still runs and prints a line naming the malformed file path so the next survey surfaces it. Option 2: before, a malformed question file can be committed and then hidden; after, the commit check refuses the file at commit time and `digest` also flags any malformed file already on disk. Option 3: before and after stay the same, so any question file committed without valid headers remains silent in `digest` until found manually.

## Words used

- `T1`: the recurrence trigger that fires when a file is named by three or more rows or plans in sixty days.
- `A1`: the ask condition that fires when no zero-growth option can fix the cause without adding script lines or checks.
- `scripts/cause_check.py`: the repository script that counts recurrence, lints question files, and prints the open-question digest.
- `question_files`: the helper function in `scripts/cause_check.py` that scans `docs/history/questions/` and drops files without parsed headers.
- `cmd_digest`: the digest command implementation in `scripts/cause_check.py` that prints open questions and answered residue.
- `parse_front_matter`: the header parser in `scripts/cause_check.py` that reads the opening YAML block of a question file.
- `lint-question`: the command in `scripts/cause_check.py` that validates a question file's sections, wording, and definitions.
- `seen`: the command in `scripts/cause_check.py` that counts rows and plans naming a file in the last sixty days.
- `digest`: the command in `scripts/cause_check.py` that summarizes open questions and answered residue.
- `for`: the header field in a question file that lists the backlog rows, entries, or plans decided by that question.
- `no open questions`: the message `cmd_digest` prints when no parsed unanswered question file is found.
- `if data is not None:`: the filter line in `question_files` that drops files whose header failed to parse.
- `edb4df5eb`: the 2026-11-30 commit that added the malformed question file witnessed in this incident.
- `a637b4ac1`: the 2026-11-23 commit that introduced `scripts/cause_check.py` and the question digest.
- `docs/history/questions/`: the folder holding open operator question files.
- `docs/history/backlog/2026-12-01-question-file-without-front-matter-invisible-to-census.md`: the backlog row recording the invisible malformed question file.
- `docs/history/prompts/plan/2026-12-01-question-census-malformed-file-visibility.md`: the plan-lane prompt entry this question decides.
- `agents/skills/done/SKILL.md`: the skill file holding the advisory instruction to lint question files during landing.
