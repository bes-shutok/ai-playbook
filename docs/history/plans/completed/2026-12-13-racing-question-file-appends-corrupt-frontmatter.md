# Plan: Add entries to a question file with a checked command

Backlog origin: docs/history/backlog/2026-12-09-racing-question-file-appends-corrupt-frontmatter.md
Driving force: code-quality
Surface: scripts/cause_check.py, agents/skills/investigate/SKILL.md, agents/skills/root-cause/SKILL.md, agents/skills/root-cause/question-standard.md, agents/skills/plans/plan-quality-gate.md, scripts/OUTCOME_CONTRACT.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Plan review record: the review series .ai-playbook/reviews/2026-12-13-plan-review-racing-question-file-appends-corrupt-frontmatter-r*.md
Execution budget: 1h total, largest task 0.75h
Executed: yes (622dbe2dc)

## Terms

- Question file: a file under `docs/history/questions/` that records one question for the operator and the answer.
- Header block: the lines between the two `---` fences at the top of a question file.
- Target list: the `for:` list in the header block. It names the plans and backlog rows that the file decides.
- Valid header block: both `---` fences stand alone on their lines. There is exactly one `answer:` key, and its value is one quoted string, which may be empty (`""`, an open question), with nothing after the closing quote. There is one `for:` key. Its value is `[]`, nothing, or a list with one entry per line, and each entry is one word with no spaces and no colon. The word "nothing" means a bare `for:` line, which is an empty list. A file without a `for:` key is not valid for this command.
- Hand edit: an agent changes the file text itself, not through a script.
- Readiness check: the script that must pass before a plan is reviewed or run.

## Why

Agents add lines to the target list by hand edit. On 2026-12-09 one such edit dropped a line break and joined the answer to the last list line. Nothing checked the file after the edit, so later commits built on the broken header and the readiness check refused the plans that cite the file.

## Gist & Examples

TLDR: A command adds target-list entries and refuses to save a broken header block, for code quality.

Before: an agent edits the header block and the result is `- docs/history/plans/x.mdanswer: "..."`. The commit succeeds. A later plan is refused.

After: the agent runs `python3 scripts/cause_check.py add-for <question file> <path>`. The entry is added on its own line, the answer text is unchanged, and the file is read back before it replaces the old one.

Edge cases: an entry that is already listed is not added twice. An empty list written as `for: []` becomes a normal list. A file whose header block is not valid is refused with exit 1 and left unchanged. A missing file or a bad path argument is a tool error with exit 3.

The origin row guessed that two sessions wrote at the same time. The git history does not support this. Commit `2bbc6343e` is the first to join the two lines, and four later commits in one straight line of history each built on the broken text. This plan therefore adds no lock.

## Outcome

Adding an entry to a question file can no longer break its header block.

- An added entry leaves the answer and the earlier entries unchanged.
- An already broken file is reported at the next add, not by a later plan review.

Gate delta: adds one command that refuses to write to an invalid header block; removes nothing. It blocks no lane, landing or review. Witness: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`, class "small priced net growth". Expected catch frequency: rare, one witnessed break. False-positive cost: the agent reads the refusal and repairs the header block. Sunset review date: 2027-03-13.

## Assumptions

- The standing-default file approves this growth because the change is small: one command of about 40 lines and short edits in four instruction files. Basis: option 1 of that file states the class, and the `root-cause` skill binds that file for it.
- The command goes in `scripts/cause_check.py`, which already owns the header block reader `parse_front_matter`. A second script would give the format two owners.
- Removing entries at plan archive time stays a hand edit. The witnessed break was an add. The existing archive check already reads the list there. Replacing a stale entry with a new path also stays a hand edit.
- A read-only header check was weighed and rejected: it reports a break after the file is written, while the command prevents the add that causes it. Deleting the append duty was rejected because the readiness check needs the plan in the list.
- Two writers that add at the same moment can still lose one entry. No witness exists, so this plan accepts it.
- The deployed script is a link to the primary checkout. A worktree with an older copy has no `add-for`, so the instruction text says to run the deployed copy then.
- The command accepts any repo-relative path, because another repository can keep plans in a different folder.

Decision points requiring a grill: none remain.

## Standing constraints

- Scripts and skill text are public: no personal data and no machine-specific paths.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: after an add, the header block reads back with the same answer and the old entries plus the new ones.
- Simplicity: one command, no new file, no lock.

**Done when:**

- The new tests pass together with the existing tests of the script.
- The four places that tell an agent to add an entry name the command.

**Ship when:**

- No external condition.

## Review Scope

**Explicit must-fix:**

**Production code:**

- `scripts/cause_check.py` (Task 1)
- `agents/skills/investigate/SKILL.md` (Task 2)
- `agents/skills/root-cause/SKILL.md` (Task 2)
- `agents/skills/root-cause/question-standard.md` (Task 2)
- `agents/skills/plans/plan-quality-gate.md` (Task 2)
- `scripts/OUTCOME_CONTRACT.md` (Task 1)

**Tests:**

- `scripts/test_cause_check.py` (Task 1)

**Plan-related extension:** a finding is in scope when it is caused by this plan's changes.

**Out of scope; reject unless plan-related:**

- `agents/skills/plans/plan-lifecycle.md`; entry removal is not part of this plan.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/test_cause_check.py
```

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
```

```bash
bash scripts/scan-public-hygiene.sh
```

### Task 1: Add the `add-for` command

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:

- `scripts/cause_check.py`
- `scripts/test_cause_check.py`
- `scripts/OUTCOME_CONTRACT.md`

Primary class anchors:

- `build_parser` in `scripts/cause_check.py`, registers the command
- `parse_front_matter` in `scripts/cause_check.py`, reads the header block before and after

- [x] `add-for` adds entries: given an open question file (`answer: ""`) and an answered one, each with two entries, when one new path is added to each, expects a file equal byte for byte to the old one plus one new list line after the last entry [class: IMPLEMENTATION_REQUIRED]
- [x] `add-for` fills an empty list: given `for: []` or a bare `for:` line and two paths, expects a `for:` line followed by two entry lines, and all other bytes unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] `add-for` is repeat-safe: given one listed path and one new path, expects only the new one added; given only listed paths, expects exit 0 and unchanged bytes [class: IMPLEMENTATION_REQUIRED]
- [x] Path argument: given `./docs/history/plans/x.md`, expects it stored without `./`, and a second run with either form changes nothing; given an absolute path, a `..` part, a space, a colon, or a name not ending in `.md` or `/`, expects exit 3 and unchanged bytes; given a missing question file, expects exit 3 [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given each invalid header (answer joined to a list line, two entries on one line, missing closing fence, no `answer:` key, text after the closing quote of the answer, no `for:` key), expects exit 1, a message naming the file, and unchanged bytes [class: IMPLEMENTATION_REQUIRED]
- [x] The command writes a uniquely named temporary file in the same folder, keeps the file mode, renames it over the old one, and removes it on any failure [class: IMPLEMENTATION_REQUIRED]
- [x] The script's usage text and its row in `scripts/OUTCOME_CONTRACT.md` cover `add-for` [class: IMPLEMENTATION_REQUIRED]
- [x] Run the tests and see the new ones fail [class: REPOSITORY_TEST]
- [x] Write the minimal command: replace the file only after the new text reads back as expected [class: IMPLEMENTATION_REQUIRED]
- [x] Run the tests and see them pass [class: REPOSITORY_TEST]
- [x] Commit: `fix: add question-file entries through a checked command` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Point the four add sites at the command

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:

- `agents/skills/investigate/SKILL.md`
- `agents/skills/root-cause/SKILL.md`
- `agents/skills/root-cause/question-standard.md`
- `agents/skills/plans/plan-quality-gate.md`

- [x] Each sentence that tells an agent to add a plan path or backlog row to a `for:` list names `cause_check.py add-for`, using the existing script path rule, and says to run the deployed copy when the picked copy has no `add-for`; given a search for "add", "append" and "join" near `for:` in the four files, expects no hand-edit instruction left [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation commands [class: REPOSITORY_TEST]
- [x] Commit: `docs: name the checked command where question-file entries are added` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

Former backlog path: `docs/history/backlog/2026-12-09-racing-question-file-appends-corrupt-frontmatter.md`. This plan resolved it. The backlog file is deleted in the archive commit.

No rejected rulings.

## Disposition of question file

Question file: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`. The plan path and the origin backlog path were removed from its `for:` list. Its other entries stay, so the file stays in `answered/`.

Resolution: operator.
Operator answer: "Analyze all answers so far for the patterns where I always agree to see how we can reduce the frequency of asking and delegate using the less harmful decision by AI first. Create backlog and investigate it"
Deciding commit: 622dbe2dc (the landed implementation commit).
