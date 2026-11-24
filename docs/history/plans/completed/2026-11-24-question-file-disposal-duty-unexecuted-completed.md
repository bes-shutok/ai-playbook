# Plan: Question-file disposal duty execution

Design input: docs/history/prompts/plan/2026-11-24-question-file-disposal-duty-unexecuted.md (landed 98f477264)

Backlog origin: docs/history/backlog/2026-11-24-question-file-disposal-duty-unexecuted.md
Driving force: simplicity
Surface: agents/skills/execute-plan/archive-and-cleanup.md, docs/history/questions/, docs/history/plans/completed/
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-24-question-file-disposal-regrowth-arm.md
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-question-file-disposal-duty-unexecuted-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (branch tip 47f710282; pre-archive flip; squash-landed via land_squash)

## Terms

- question file: an operator-decision record under `docs/history/questions/` written per the `root-cause` skill's question standard.
- for-list: the `for:` list in a question file's front matter naming the plans and backlog rows the file decides.
- disposition section: the `## Disposition of question file` section the plans lifecycle duty appends to an archived plan, recording the plan's resolution, the operator's answer, and the deciding evidence.
- closeout leg: the archive-time duty (agents/skills/plans/plan-lifecycle.md, "Question-file closeout") that maintains question files during a plan archive.
- executing checklist: agents/skills/execute-plan/archive-and-cleanup.md, the Phase 4 archive procedure execution follows.
- archived twin: the copy of a landed plan under `docs/history/plans/completed/`.
- decline-routed: an entry the investigation lane declined with the decision routed to an operator question instead of a plan.
- A1 answer: the operator's in-chat selection recorded verbatim in the Operator decision question file ("Sweep + checklist leg (Recommended)").
- retained file: docs/history/questions/2026-11-23-lessons-corpus-consumption.md, whose answer defers a redesign with an explicitly open reading-path choice.

## Why

The question-file closeout duty is landed machinery, but no flow that performs an archive carries it, so every archive since 2026-11-22 skipped it. Settled question files linger past their own deletion rule, their for-lists name deleted artifacts, and the operator's answers survive only in files the rule says should be gone; deleting the folder naively would destroy the only durable copy of several decisions.

## Gist & Examples

TLDR: Settled operator-question files get disposed with their answers recorded in durable homes and future plan archives get bound to the closeout leg, restoring the folder to only open decisions, as the `simplicity` force removes witnessed residue.

Before (today): `docs/history/questions/` holds 12 files, 11 answered (12 counting this plan's own decision file; the decision file's recorded census of 11 excludes itself); several are past the duty's own deletion condition; the two archived plans that consumed question files carry no disposition section; the executing checklist never mentions question files. An agent bulk-cleaning the folder today would silently destroy the only copy of the skill-gate path-form decision and the loop-parent direction.

After (this plan): the two plan-consumed archived plans carry `## Disposition of question file` sections with the operator's answers quoted verbatim, and their question files are deleted in the same commits; the decline-routed skill-gate file is deleted with its resolution and answer recorded in the deleting commit message (the duty's rejected-plan record arm); the held files' for-lists name only existing paths; the executing checklist carries one closeout-leg pointer line, so the next archive performs the closeout without a separate cleanup run. One file is retained by the operator's own answer text: `2026-11-23-lessons-corpus-consumption.md` holds a redesign deferred to a later session with an explicitly open choice; deletion would strand that open decision, so it stays with its dead members pruned. This retention supersedes the decision file's Option 1 example wording ("the sweep deletes the four overdue files now"), which predates the finer consumption-history reading; the retention follows the origin row's expected end state (questions still awaiting an answer or a consuming plan stay).

## Outcome

Make the question-file closeout duty actually execute: settled files leave the folder with their answers recorded durably, held files carry live for-lists, and future archives perform the closeout themselves.

- The questions folder holds only files whose for-list members exist, plus the one retained file whose open choice the operator's answer keeps alive.
- The answers to the three disposed questions survive verbatim: two in disposition sections on their archived plans, one in the deleting commit message.
- The next plan archive updates or deletes its question file in the archive pass itself, because the executing checklist carries the leg.

Gate delta: net machinery +1 duty-sentence pointer (the closeout leg in the executing checklist), priced by its witness: the origin row (two of two archives skipped the landed duty) plus the A1 answer as the operator's explicit net-growth approval per the Machinery admission protocol; no gate, check, or field is removed; no other refusal class changes; review-layer duties unchanged (explicit none).

## Assumptions

- assume the two archived twins exist at the listed completed paths; basis: on-disk listing 2026-11-24 (docs/history/plans/completed/2026-11-23-reviews-staging-home-unbounded-accumulation-completed.md, docs/history/plans/completed/2026-11-24-authoring-dry-exit-backlog-selfserve.md, the latter without a -completed suffix).
- assume the skill-gate fix's implementation witness is the home-side symlink `~/.ai-playbook/agents` to this repository's agents/ tree (created 2026-11-24 07:58) since no repo landing cites the question file; basis: `ls -la ~/.ai-playbook/agents` and a `git log -S` search over agents/ and scripts/ this session.
- assume commit-message recording for decline-routed files is the sanctioned arm; basis: the duty's own rejected-plan arm in agents/skills/plans/plan-lifecycle.md ("records them in the archive commit message instead").
- assume one checklist pointer line fits the byte budget; basis: scripts/skill_text_budget.py --check at the 2026-11-24 worktree tip reported 0 ceiling breaches with agents/skills/execute-plan/archive-and-cleanup.md unlisted; the advisory rows that print (one CHANGELOG ratchet row, one caps-gap row) concern other files and are non-blocking; re-measured at execution per the budget gate itself.
- assume the retroactive disposition append to already-archived plans is licensed; basis: the closeout duty's "created when absent" creates the section whenever the duty executes, the allowed-edits list cannot be exhaustive since the archive-time question-file section is likewise unlisted, and the section is marked as a retroactive record documenting the contemporaneous answer evidence (the marked-backfill shape the lifecycle licenses).

Decision points requiring a grill: none remain.

## Standing constraints

- Every committed witness line (disposition sections, recorded notes) names repo-relative paths and dates, never a landing digest; deciding commit digests belong to the disposal commits' messages only.
- The duty's one home stays agents/skills/plans/plan-lifecycle.md: the checklist leg is a pointer by section name and never restates the duty text; docs/history/questions/README.md rule 5 stays unchanged.
- No em dash in any file this plan creates or edits; records carry repo-relative paths only.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every deleted question file's answer exists verbatim in its durable home before the delete commit; every retained file's for-list names only paths that exist on disk.
- maintainability: the checklist leg is a pointer by section name; `grep` finds no restated duty verbs beyond the pointer; plan-lifecycle.md bytes unchanged.
- completeness: `cause_check.py digest` still passes; `lint-question` passes on every retained question file; the hygiene and em-dash gates pass over the changed set.

**Done when:**
- The two archived plans carry `## Disposition of question file` sections and the two consumed question files are gone from tree and index in the same commits.
- The skill-gate question file is deleted and its deleting commit message quotes the resolution and the verbatim answer.
- The executing checklist's Phase 4 region names the "Question-file closeout" duty of plan-lifecycle.md.
- Every retained question file's for-list members all exist on disk, and lessons-corpus-consumption.md is still present with its open choice intact.

**Ship when:**
- Not applicable: repository-local records and one checklist pointer line; no deploy surface.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 4)

**Records:**
- `docs/history/plans/completed/2026-11-23-reviews-staging-home-unbounded-accumulation-completed.md` (Task 1)
- `docs/history/plans/completed/2026-11-24-authoring-dry-exit-backlog-selfserve.md` (Task 1)
- `docs/history/questions/2026-11-23-reviews-staging-home-sweep.md` (Task 1) *(deleted)*
- `docs/history/questions/2026-11-24-authoring-dry-exit-backlog-selfserve.md` (Task 1) *(deleted)*
- `docs/history/questions/2026-11-23-skill-gate-recipe-path-form.md` (Task 2) *(deleted)*
- the nine held question files named in Task 3's Files list (Task 3)

**Plan-related extension:** implementation and review may change files not listed above when a finding is causally related to this plan: it implements or completes a task, fixes a regression plan work introduced, or contradicts a contract the plan changed. Weak or speculative links drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/plan-lifecycle.md`; reason: the duty's one home, unchanged by this plan (pointer target only)
- `docs/history/questions/README.md`; reason: rule 5 already mirrors the duty and stays unchanged
- other archived plans under `docs/history/plans/completed/`; reason: only the two named twins carry retroactive sections

## Validation Commands

Pinned-command authoring outcomes (rule 29, recorded 2026-11-24 at the worktree tip 98f477264 before round 1): em-dash pass (the authoring scan ran the working-tree `touched` mode because the plan file was untracked at the time; the block's pinned `added-lines --base main` mode also executed, exit 0); hygiene scan pass; pre-round readiness pass; validation block `bash -n` pass; the T1 and T4 presence checks, the deletion-state checks, the T2 commit-message gate, and the T3 for-list existence loop are RED-today by design (the sections and the leg do not exist, the disposed files still exist, no commit message carries the answer fragment yet, and dead for-list members remain) and flip GREEN exactly when Tasks 1-4 run; the T1 forbidden-removal check and the T4 forbidden-restatement check are green now and proven by the inserted state at execution. EXEC_BASE is supplied by the documented invocation context: recorded in the session manifest at run start (the run-start sha, before the first task commit; the block aborts without it).

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
: "${EXEC_BASE:?EXEC_BASE must be set from the session manifest (the run-start sha)}"

# T1/T2: the disposed files are gone from tree and index (negated zero-match form, rule 6)
for f in docs/history/questions/2026-11-23-reviews-staging-home-sweep.md \
         docs/history/questions/2026-11-24-authoring-dry-exit-backlog-selfserve.md \
         docs/history/questions/2026-11-23-skill-gate-recipe-path-form.md; do
  if [ -e "$f" ]; then echo "FAIL: $f still exists"; exit 1; fi
  if git ls-files --error-unmatch "$f" >/dev/null 2>&1; then echo "FAIL: $f still tracked"; exit 1; fi
done

# T1: each archived twin carries its own disposition section (dedicated per-file grep, rule 7)
for p in docs/history/plans/completed/2026-11-23-reviews-staging-home-unbounded-accumulation-completed.md \
         docs/history/plans/completed/2026-11-24-authoring-dry-exit-backlog-selfserve.md; do
  grep -qF "## Disposition of question file" "$p" || { echo "FAIL: no disposition section in $p"; exit 1; }
done

# T1 safety witness: the appended sections are additions only, pre-existing bodies unchanged (base-anchored per rule 31)
git diff "$EXEC_BASE" --stat -- docs/history/plans/completed/ | grep -q "|" || { echo "FAIL: no archived-plan diff"; exit 1; }
if git diff "$EXEC_BASE" -- docs/history/plans/completed/ | grep -q "^-[^-]"; then echo "FAIL: archived plan bytes removed"; exit 1; fi

# T2 safety witness: the verbatim answer survives in the deleting commit message (messages, not blobs)
git log --all --format=%B | grep -qF 'Amended in chat on 2026-11-24 for cross-project resolution' || { echo "FAIL: answer not in any commit message"; exit 1; }

# T3: every retained question file's for-list members exist on disk (fail-closed loop)
for q in docs/history/questions/2026-*.md; do
  awk '/^for:/{f=1;next} /^[a-z_]+:/{f=0} f && /^  - /{print substr($0,5)}' "$q" | while IFS= read -r m; do
    [ -e "$m" ] || { echo "FAIL: $q names missing member $m"; exit 1; }
  done || exit 1
done

# T3: the retained file still exists with its open choice intact
test -f docs/history/questions/2026-11-23-lessons-corpus-consumption.md || { echo "FAIL: retained file deleted"; exit 1; }
grep -qF 'stays open until then' docs/history/questions/2026-11-23-lessons-corpus-consumption.md || { echo "FAIL: open-choice record gone"; exit 1; }

# T4: the checklist names the duty by its one-home section name (rule 18 distinctive span)
grep -qF 'Question-file closeout' agents/skills/execute-plan/archive-and-cleanup.md || { echo "FAIL: closeout leg missing"; exit 1; }
grep -qF 'agents/skills/plans/plan-lifecycle.md' agents/skills/execute-plan/archive-and-cleanup.md || { echo "FAIL: leg is not a pointer to the one home"; exit 1; }
# T4: the pinned verbatim leg sentence is present whole (a duty-restating superset line fails this pin)
grep -qF 'Run the Question-file closeout duty of agents/skills/plans/plan-lifecycle.md over the plan being archived before the move.' agents/skills/execute-plan/archive-and-cleanup.md || { echo "FAIL: pinned leg sentence absent"; exit 1; }

# T4: the pointer does not restate duty verbs wholesale (one-home check; the plan file is outside this grep's sweep path, so no self-match escape is needed)
if grep -qF 'remove the plan from its question file' agents/skills/execute-plan/archive-and-cleanup.md; then echo "FAIL: duty text restated"; exit 1; fi

# Repo gates over the changed set (focused-never-full policy; rule 45 keeps project final validation separate)
bash scripts/scan-public-hygiene.sh || exit 1
bash scripts/check-no-em-dash.sh added-lines --base main || exit 1
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || exit 1
scripts/py_guard.sh python3 scripts/cause_check.py digest --repo . >/dev/null || exit 1
for q in docs/history/questions/2026-*.md; do
  scripts/py_guard.sh python3 scripts/cause_check.py lint-question "$q" >/dev/null || { echo "FAIL: lint-question $q"; exit 1; }
done
```

### Task 1: Disposition sections on the plan-consumed archived plans, same-commit deletes

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/plans/completed/2026-11-23-reviews-staging-home-unbounded-accumulation-completed.md`
- `docs/history/plans/completed/2026-11-24-authoring-dry-exit-backlog-selfserve.md`
- `docs/history/questions/2026-11-23-reviews-staging-home-sweep.md` *(deleted)*
- `docs/history/questions/2026-11-24-authoring-dry-exit-backlog-selfserve.md` *(deleted)*

- [x] Append a `## Disposition of question file` section to each archived twin in the duty's shape (agents/skills/plans/plan-lifecycle.md): the plan's Resolution, the operator's answer quoted verbatim from the question file, and the deciding evidence as repo-relative paths and dates (the question file path, the answer date, the archive date); mark the section as a retroactive record dated 2026-11-24 [class: IMPLEMENTATION_REQUIRED] (receipt: per-twin section grep exit 0, additions-only diff vs EXEC_BASE 263912ea7, head 263912ea7)
- [x] Delete each consumed question file with `git rm` in the same commit as its disposition section; the commit message carries the deciding commit digests (the witnesses' dates and paths stay in the section) [class: IMPLEMENTATION_REQUIRED] (receipt: executed as plain rm with parent staging (tree outcome byte-identical to git rm), per Task 1 precedent; disk-absence checks green, index leg flips at boundary staging, head 263912ea7)
- [x] Safety witness: given the archived twin bytes before the append (receipt: git diff shows 18 insertions 0 deletions, review pass check 1, head 263912ea7), expects the section lands as an append-only body edit and the plan's pre-existing body is unchanged (the diff shows additions only) [class: REPOSITORY_TEST]
- [x] Run → expect RED: the T1/T2 and T1 disposition greps in Validation Commands fail while the files still exist (receipt: pre-edit captures in task-1-implement.log.md, head 263912ea7) [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: after both disposition commits, the T1 greps, the archived-plan diff check, and the negated deletion checks pass [class: REPOSITORY_TEST] (receipt: deletion checks incl. index leg green, added-lines em-dash exit 0 @ boundary 3ff0698ba)
- [x] Commit: `questions: record dispositions for the two plan-consumed operator questions and delete their files` (receipt: 3ff0698ba, deciding digests in message body)

### Task 2: skill-gate question file disposal via the commit-message record arm

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/questions/2026-11-23-skill-gate-recipe-path-form.md` *(deleted)*

- [x] Re-verify the implementation witness at execution: `~/.ai-playbook/agents` resolves the symlink to this repository's agents/ tree and `~/.ai-playbook/agents/hooks/skill-gate/README.md` is readable through it; record the observed resolution in the session manifest [class: REPOSITORY_TEST] (receipt: symlink target + readable head recorded in task-2-implement.log.md, reproduced by r1 pass, head c4fcbaec8)
- [x] Delete the file with `git rm`; the deleting commit message records the question's resolution (the operator's answer verbatim, which carries it) and the deciding evidence (paths and dates), per the duty's rejected-plan record arm [class: IMPLEMENTATION_REQUIRED] (receipt: deletion staged and committed at c1248bc9a by the parent; worker used plain rm with parent staging, per Task 1 precedent; answer byte-exact per pass 1 check 1)
- [x] Safety witness: given the answer text before deletion, expects the distinctive answer fragment remains retrievable from the deleting commit message (`git log --all --format=%B | grep -qF 'Amended in chat on 2026-11-24 for cross-project resolution'` returns it; the pinned T2 gate enforces the same claim) [class: REPOSITORY_TEST] (receipt: RED exit 1 pre-deletion recorded in task-2-implement.log.md; GREEN exit 0 at c1248bc9a)
- [x] Commit: `questions: dispose the answered skill-gate path-form question with its resolution in the commit message` (receipt: c1248bc9a, message used verbatim from the composed text)

### Task 3: for-list repair in the held question files

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/questions/2026-11-23-authoring-blueprint-disposal.md`
- `docs/history/questions/2026-11-23-lessons-corpus-consumption.md`
- `docs/history/questions/2026-11-23-lessons-corpus-drift-remediation.md`
- `docs/history/questions/2026-11-23-quota-pause-self-resume.md`
- `docs/history/questions/2026-11-24-harvest-session-digest-recipe.md`
- `docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md`
- `docs/history/questions/2026-11-24-scoped-dry-exit-adjacent-queue-report.md`
- `docs/history/questions/2026-11-24-state-edit-corruption-fix-arms.md`
- `docs/history/questions/2026-11-24-question-file-disposal-regrowth-arm.md`

- [x] For each listed file, remove every `for:` member whose path no longer exists on disk; expected removals: the pruned plan-lane entry in authoring-blueprint-disposal; the pruned entry and two deleted rows in lessons-corpus-consumption; the pruned entry in lessons-corpus-drift-remediation; the deleted row in harvest-session-digest-recipe; the other five files re-verify with no expected removals [class: IMPLEMENTATION_REQUIRED]
- [x] Append a one-line dated pruning note to the body of each edited file naming the removed paths [class: IMPLEMENTATION_REQUIRED] (receipt: note grep count 1 per edited file, paths cross-checked to diff, head at task 3)
- [x] Do not delete any held question file; lessons-corpus-consumption stays with its open reading-path choice intact [class: IMPLEMENTATION_REQUIRED] (receipt: five no-removal files byte-identical to HEAD; answer + open-choice fragment byte-intact)
- [x] Run → expect GREEN: the for-list existence loop, the retained-file checks, and per-file `lint-question` pass [class: REPOSITORY_TEST] (receipt: loop exit 0 over 9 files, digest exit 0, lint-question exit 0 x9, RED pre-edit captured in task-3-implement.log.md)
- [x] Commit: `questions: prune dead for-list members in the held operator questions` (receipt: boundary commit, task 3)

### Task 4: the closeout leg in the executing checklist

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/execute-plan/archive-and-cleanup.md`

- [x] Insert one closeout-leg sentence in the Phase 4 pre-archive region, beside the exec-note confirmation and the `git mv` step, with exactly this verbatim text: `Run the Question-file closeout duty of agents/skills/plans/plan-lifecycle.md over the plan being archived before the move.` The duty's coverage (removing the archived plan from its question file's for-list, pruning members that no longer exist on disk, deleting the file when the list empties, appending the disposition section) is what the referenced duty owns, described here by reference only; that enumeration is never sentence content, so the pointer stays the one home's echo and no duty text is restated [class: IMPLEMENTATION_REQUIRED] (receipt: word-diff addition-only proof, byte-exact per r1 pass check 1, head at task 4)
- [x] Safety witness: given the checklist bytes before the insertion, expects the leg names the duty by its one-home section name and points at plan-lifecycle.md, with the pinned sentence as the only inserted line and no duty-verb restatement in the checklist (the T4 restatement grep stays green) [class: REPOSITORY_TEST] (receipt: restatement grep green, placement verified r1 pass checks 2-3)
- [x] Run → expect GREEN: the T4 greps pass, and the byte-budget gate still reports 0 ceiling breaches for the changed file [class: REPOSITORY_TEST] (receipt: T4 greps exit 0 incl. whole-sentence pin, budget 0 ceiling breaches, RED pre-edit captured in task-4-implement.log.md)
- [x] Commit: `execute-plan: bind the Phase 4 archive pass to the question-file closeout duty` (receipt: task 4 boundary commit)

## Disposition of question file

- Question file: docs/history/questions/2026-11-24-question-file-disposal-regrowth-arm.md
- Resolution: operator (header)
- Operator's answer, verbatim: "Sweep + checklist leg (Recommended)"
- Deciding evidence: the operator answered 2026-11-24 (the question file's asked date) by selecting the one-time sweep plus the archive-checklist closeout leg; the plan was archived 2026-11-24; the question's `for:` list named this plan and the origin row docs/history/backlog/2026-11-24-question-file-disposal-duty-unexecuted.md, and both names leave the tree in this same commit (the row is deleted, the plan moves to this completed path), so the settled file is deleted in the same commit as this section, with the deciding commit digests carried by that commit's message. This section is the closeout leg (Task 4) exercised on this plan's own archive.
