# Plan: Report malformed question files in the question digest

Backlog origin: docs/history/backlog/2026-12-01-question-file-without-front-matter-invisible-to-census.md
Driving force: efficiency
Surface: scripts/cause_check.py, scripts/test_cause_check.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-01-question-census-malformed-file-visibility.md
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-question-census-malformed-file-visibility-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (48e48111a pre-squash tip)

## Terms

- Question digest: the output printed by `scripts/cause_check.py digest`, listing open operator questions, answered residue, and malformed question files in the open question folder.
- Open question folder: `docs/history/questions/`, where active unanswered question files live before moving to the answered archive folder.
- Answered archive folder: `docs/history/questions/answered/` (or the repository's configured `questions_answered_dir` override), where resolved question files live outside the open question folder.
- Malformed question file: a top-level Markdown file in the open question folder (excluding `README.md`) whose opening YAML front matter is missing or unclosed.
- Answered residue: an answered question file still standing in the open question folder rather than moved to the answered archive folder.
- `OUTCOME: pass`: the final stdout status line printed by `scripts/cause_check.py` on a clean exit 0 run under `scripts/OUTCOME_CONTRACT.md`.

## Why

A question file committed without valid YAML front matter (`edb4df5eb`) was silently skipped by the question-folder scanner when front-matter parsing returned no metadata. As a result, the question digest reported `no open questions` while an unanswered ask stalled a landing until someone noticed it manually.

## Gist & Examples

TLDR: Report top-level question files with missing or unclosed front matter inside `cause_check.py digest` so malformed asks surface during routine surveys instead of stalling landings, improving efficiency.

- Before: A top-level Markdown file in the open question folder with no `---` header or an unclosed `---` fence is silently dropped, so the question digest prints `digest: no open questions` and hides the file; a subdirectory named `*.md` crashes the scanner with a directory-read error.
- After: The question digest still exits `0` (`OUTCOME: pass`) and prints a `malformed question files: <N>` section naming each malformed top-level path in sorted order, right after any answered residue section.
- Edge cases: `docs/history/questions/README.md`, non-`.md` files, subdirectories (even if named `*.md`), and files under the answered archive folder are skipped cleanly without crashing or reporting as malformed. Clean repos with zero malformed files print no `malformed question files:` section. Files with valid front-matter fences remain in the normal open or answered residue views without duplication.

## Outcome

Surveying sessions see every malformed question file standing in the open question folder on the next question digest run, without introducing any new commit or filing blocker.

- The question digest surfaces top-level Markdown files in the open question folder whose front matter is missing or unclosed, naming each file path under `malformed question files: <N>` while exiting `0` (`OUTCOME: pass`).
- Repositories with no malformed files keep unchanged digest output, and `README.md`, subdirectories, non-`.md` files, and answered archive folder files are skipped cleanly.
- Existing `held` and `answered` subcommands keep their current outputs and exit codes unchanged when malformed files or `*.md` directories are present.

Gate delta: none. Extends existing `scripts/cause_check.py digest` reporting per operator Option 1 (`docs/history/questions/2026-12-01-question-census-malformed-file-visibility.md`); adds no gate, commit blocker, refusal, caller duty, or state field.

## Assumptions

- The question digest continues printing `digest: no open questions` when no parsed open questions exist even if malformed files exist, mirroring how answered residue already prints below `digest: no open questions`; basis: direct inspection of `scripts/cause_check.py:424-440` and live repo digest output.
- Only top-level regular `.md` files in the open question folder (excluding `README.md`) are scanned for malformed front matter; files under the answered archive folder stay excluded just as the digest excludes them from its standing view (`scripts/cause_check.py:419-421`).
- Extracting one shared folder-scanning helper that skips `README.md` and non-regular files fixes the `*.md/` directory-read crash consistently across the digest, `held`, and `answered` subcommands, preserves the parsed-question tuple return contract for existing callers, and avoids reading open question files twice during a digest run; basis: direct inspection of `scripts/cause_check.py:273-305,416-440`.

Decision points requiring a grill: reporting shape and no filing blocker: Option 1 approved ("ok"), source docs/history/questions/2026-12-01-question-census-malformed-file-visibility.md, date 2026-12-01, affected sections Outcome, Assumptions, Task 1; shared folder-scanning helper versus duplicate folder walkers: shared helper selected (simpler-design comparison: fixes the bad.md directory crash consistently, preserves the parsed-question tuple contract for existing callers, and scans the open question folder once per digest), source r1 F1 and F2 review and direct inspection of scripts/cause_check.py:273-305,416-440 under standing maintenance authorization, date 2026-12-01, affected sections Assumptions and Task 1.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: the question digest lists every top-level regular `.md` file in the open question folder (excluding `README.md`) whose front matter is missing or unclosed, sorted by repo-relative POSIX path, and exits `0` with `OUTCOME: pass`.
- Compatibility: clean repositories emit no `malformed question files:` lines; `README.md`, subdirectories, non-`.md` files, and answered archive folder files are ignored without error; the `held` and `answered` subcommands keep existing behavior.

**Done when:**

- Focused `pytest scripts/test_cause_check.py` passes with new CLI tests covering multi-file missing/unclosed front matter and sort order, combined open + residue + malformed output, exclusions (including `bad.md/`), and `held`/`answered` behavior with valid sibling questions.
- Live `scripts/cause_check.py digest --repo .` exits `0` with `OUTCOME: pass` and reports no false malformed hits on the current repository.

**Ship when:**

- The patch lands on the local repository base. No external rollout is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/cause_check.py` (Task 1)

**Tests:**
- `scripts/test_cause_check.py` (Task 1)

**Plan-related extension:** include a caller or doc only if validation shows the additive digest section breaks an existing consumer.

**Out of scope; reject unless plan-related:**
- Commit hooks, filing-side `lint-question` blockers, or nonzero digest exit codes; explicitly excluded by operator Option 1 (`docs/history/questions/2026-12-01-question-census-malformed-file-visibility.md`).
- `docs/history/questions/README.md` and skill prose files under `agents/skills/`; kept untouched to stay within the two declared surfaces (the script's own `digest` CLI docstring is updated in Task 1).

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_cause_check.py -q
scripts/py_guard.sh python3 scripts/cause_check.py digest --repo .
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- scripts/cause_check.py scripts/test_cause_check.py
bash scripts/scan-public-hygiene.sh
git diff --check "$BASE"
```

### Task 1: Report malformed top-level question files in `cause_check.py digest`

Context surface: Terms, `## Assumptions`, and `question_files` / `cmd_digest` in `scripts/cause_check.py`.

Files:
- `scripts/cause_check.py`
- `scripts/test_cause_check.py`

Primary class anchors:
- `question_files` in `scripts/cause_check.py`
- `cmd_digest` in `scripts/cause_check.py`
- `DigestTests` in `scripts/test_cause_check.py`

- [x] Given two malformed top-level files created in unsorted filename order under `docs/history/questions/` (`z-missing.md` with missing opening `---` and `a-unclosed.md` with an unclosed opening `---`) and no open parsed questions, expects `scripts/cause_check.py digest --repo <repo>` to exit `0` with `OUTCOME: pass`, print `digest: no open questions`, and print `malformed question files: 2` followed by `  docs/history/questions/a-unclosed.md` strictly before `  docs/history/questions/z-missing.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Given a repository containing an open question, an answered residue file, and a malformed top-level question file at once, expects `digest` to exit `0` with `OUTCOME: pass` and emit all three sections in order (open question block, `answered residue: 1`, `malformed question files: 1`) without duplicating parsed files into the malformed section [class: IMPLEMENTATION_REQUIRED]
- [x] Given `docs/history/questions/README.md`, a subdirectory named `docs/history/questions/bad.md/`, a non-`.md` file, and a malformed `.md` file inside `docs/history/questions/answered/`, expects `digest` to exit `0` with `OUTCOME: pass` and omit `malformed question files:` entirely; and given a fixture containing one valid open question (`for: [PLAN]`), one valid answered question (`for: [OTHER]`), and one malformed top-level `.md` file (plus `bad.md/`), expects `held` to print `PLAN` at exit `0` (`OUTCOME: pass`), `answered <OTHER>` to print `answered: yes` at exit `0` (`OUTCOME: pass`), and `answered <PLAN>` to print `answered: no` at exit `1` (`OUTCOME: fail`) [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect RED: add the CLI test cases above to `DigestTests` in `scripts/test_cause_check.py` and verify the malformed-file digest cases and the `bad.md/` exclusion case (failing at exit `3` `ToolError` before `path.is_file()` is added) fail before editing `scripts/cause_check.py` [class: REPOSITORY_TEST]
- [x] Extract one shared `_scan_folder(repo, folder)` helper in `scripts/cause_check.py` (returns `[]` when `not folder.is_dir()`, iterates `sorted(folder.glob("*.md"))`, skips `path.name == "README.md" or not path.is_file()`, and yields `(path.relative_to(Path(repo)).as_posix(), parse_front_matter(text), text)`): have `question_files(repo)` call `_scan_folder` over `open_dir` and `answered` (when distinct) filtering `data is not None` so its `(path, data, text)` return tuple stays unchanged for `answered()` and `held_paths()`; have `cmd_digest` call `_scan_folder(args.repo, Path(args.repo) / QUESTIONS_DIR)` once, partition into `open_files`, `residue`, and `malformed`, and print `malformed question files: <N>` with indented sorted paths when non-empty; update the `digest --repo DIR` description in `scripts/cause_check.py` lines 18-21 to include malformed question files [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect GREEN: execute the full `## Validation Commands` block cleanly with exit `0` and confirm live `scripts/cause_check.py digest --repo .` reports zero false malformed hits on the current repository [class: REPOSITORY_TEST]
- [x] Commit: `cause-check: report malformed question files in digest` [class: IMPLEMENTATION_REQUIRED]
