---
asked: 2026-12-03
for:
  - docs/history/backlog/2026-11-28-lessons-corpus-family-shard-successor.md
  - docs/history/plans/2026-12-03-lessons-corpus-family-shard.md
answer: "ok"
---

# Question: Should we split the project lessons file into one file per principle family with a slim index?

## Options

Recommended: Split the lessons file into one file per principle family while keeping a slim numbered index at the current path.
Why: Every family file drops below the single-read size ceiling while keeping every existing lesson number easy to find.

1. **Split by principle family with a slim index.** Move lesson bodies into one file per principle family and keep a compact numbered index at the current path so old lesson numbers still resolve. Cost: one planned migration across lesson capture skills, pointers, and hooks.
2. **Keep one file and run periodic narrative pruning.** Leave all lessons in one file and repeat narrative moves on a schedule. Risk: even removing all narrative blocks leaves the file more than double the single-read ceiling, so whole-file reads stay impossible.
3. **Keep one file and rely on search-only access.** Accept that whole-file reads never work and read lessons only through targeted searches. Risk: search-only access already miscounted lesson numbers once and misses related rules during capture.

## What happened

On 2026-11-27, whole-file reads of `docs/maintenance/development_lessons.md` began failing at the 262,144-byte single-read ceiling.
A lean distill-first plan (`docs/history/plans/completed/2026-11-28-lessons-corpus-single-file-read-ceiling-completed.md`) executed on 2026-11-29: it tombstone-folded 2 superseded lessons and moved 18 pure-history narratives to `docs/history/lessons-narratives.md`, trimming the file from 1,012,684 bytes to 982,997 bytes (3.75 times the ceiling) and filing `docs/history/backlog/2026-11-28-lessons-corpus-family-shard-successor.md` as its successor.
As of 2026-12-03, capture growth pushed `docs/maintenance/development_lessons.md` to 1,026,267 bytes across 578 numbered lessons (`8,155` lines; 3.91 times the ceiling).
The largest principle family holds 149 lessons (`Family H`), followed by `Family D` (111), `Family A` (97), `Family B` (53), and `Family C` (23), so splitting by family brings individual shard files well below the single-read ceiling (and allows splitting any single oversized family later if needed).

## Why it matters

Every whole-file consumer of the lessons file is permanently blocked.
Agents must guess search patterns or read narrow slices, which already caused one measured counter-derivation failure (`UL 581`) and increases duplicate captures during learning passes.

## What I tried

Ran the `root-cause` cause pass under `investigate` Stage 2 on `docs/maintenance/development_lessons.md` (`seen: 45` via `scripts/cause_check.py seen`, firing `T1` yes; `T2` no, `T3` no, `T4` no).
Why chain: whole-file reads refuse (symptom); every lesson appends into one unbounded file (mechanism); the single-file layout has no sharding boundary while capture adds roughly 400 to 600 KB per month (cause).
The lean single-file distill option already executed and proved insufficient: the predecessor plan measured all `Why:` blocks at roughly 349 KB, leaving roughly 664 KB (2.6 times the ceiling) even if every narrative moved out.
Ask condition `A3` holds because replacing the single-file layout changes shared conventions consumed by `AGENTS.md`, `agents/skills/learn/`, `agents/skills/generalize/`, `agents/skills/lessons-migrate/`, and `#N` citations across the repository.

## Examples

- Option 1 before/after: reading `docs/maintenance/development_lessons.md` fails at 1,026 KB. After sharding, reading the slim index or one family shard (for example `Family B`, 53 lessons) succeeds in a single read, and the index maps each `#N` citation to its family file.
- Option 2 before/after: periodic pruning trims ~30 KB per pass while capture adds 400 to 600 KB per month, so whole-file reads keep failing above 660 KB.
- Option 3 before/after: no migration runs, and every consumer stays on partial search slices with ongoing risk of missed duplicates or misread lesson numbers.

## Words used

- `#N`: a numbered lesson citation such as `#423` pointing into `docs/maintenance/development_lessons.md`.
- `A3`: the `root-cause` ask condition that fires when a fix changes shared layout or behavior consumed across skills and projects.
- `AGENTS.md`: the repository guidelines file that cites lessons by number.
- `Family A`: principle family tag in `docs/maintenance/development_lessons.md` (97 lessons).
- `Family B`: principle family tag in `docs/maintenance/development_lessons.md` (53 lessons).
- `Family C`: principle family tag in `docs/maintenance/development_lessons.md` (23 lessons).
- `Family D`: principle family tag in `docs/maintenance/development_lessons.md` (111 lessons).
- `Family H`: principle family tag in `docs/maintenance/development_lessons.md` (149 lessons).
- `T1`: the `root-cause` recurrence trigger (three or more touching records in 60 days).
- `T2`: the `root-cause` machinery-on-machinery trigger.
- `T3`: the `root-cause` shallow-fix trigger.
- `T4`: the `root-cause` scope trigger.
- `UL 581`: the witnessed failure where grep-only prefix sorting returned lesson 99 instead of the true maximum above 540.
- `Why:`: the incident-narrative field inside a lesson entry.
- `agents/skills/generalize/`: the skill that defines the principle-based lesson template and family tags.
- `agents/skills/learn/`: the skill that captures and places new lessons into `docs/maintenance/development_lessons.md`.
- `agents/skills/lessons-migrate/`: the migration skill for two-layer lessons files.
- `docs/history/backlog/2026-11-28-lessons-corpus-family-shard-successor.md`: the open backlog row that recorded the successor condition after distill-first.
- `docs/history/lessons-narratives.md`: the history file holding moved pure-history lesson narratives.
- `docs/history/plans/completed/2026-11-28-lessons-corpus-single-file-read-ceiling-completed.md`: the completed distill-first plan whose successor condition re-opened this decision.
- `docs/maintenance/development_lessons.md`: the project lessons file (1,026,267 bytes across 578 lessons as of 2026-12-03).
- `investigate`: the pre-authoring investigation skill (`agents/skills/investigate/SKILL.md`).
- `root-cause`: the cause-pass and question-standard skill (`agents/skills/root-cause/SKILL.md`).
- `scripts/cause_check.py seen`: the command that counts touching records over a 60-day window.
- `seen: 45`: the 60-day touching-record count reported on `docs/maintenance/development_lessons.md`.
- `8,155`: the current line count of `docs/maintenance/development_lessons.md`.
