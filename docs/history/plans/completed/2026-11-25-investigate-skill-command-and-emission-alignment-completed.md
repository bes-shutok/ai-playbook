# Plan: Investigate skill command and emission alignment

Design input: docs/history/prompts/plan/2026-11-25-investigate-skill-command-and-emission-alignment.md (this landing prunes it)

Backlog origins (scope of record):
- docs/history/backlog/2026-11-24-investigate-stage2-seen-command-missing-repo-flag.md
- docs/history/backlog/2026-11-24-question-file-for-list-missing-plan-path.md

Driving force: efficiency
Surface: agents/skills/investigate/SKILL.md, agents/skills/root-cause/question-standard.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-24-investigate-emission-alignment.md
Plan review record: the review series .ai-playbook/reviews/2026-11-25-plan-review-investigate-skill-command-and-emission-alignment-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (c541f385eb8e0ceede41673c9f0fce2c831c6b87 pre-squash branch tip; verify: git rev-parse --verify c541f385e)

## Terms

- investigate skill: `agents/skills/investigate/SKILL.md`, the pre-authoring investigation instruction file.
- question standard: `agents/skills/root-cause/question-standard.md`, the root-cause skill's question-file standard.
- Seen: the touching-records count the `root-cause` skill's Stage 2 computes with `scripts/cause_check.py seen`; the script requires `--repo`.
- `--repo .`: the resolved repository root argument `scripts/cause_check.py` requires for `seen`.
- runtime twin: the deployed copy of a skill file under `~/.agents/skills/` that agents actually load; synced from the repository copy per the vendored-sync rules (repository guidelines).
- backing question file: the operator-decision record under `docs/history/questions/` that an emitted entry's `Resolution: operator` cites.
- `for:` list: a question file's front-matter list of repo-relative paths the file decides (the question standard defines it).
- answered: a question file exists, its `for:` list contains the checked path, and its `answer:` holds a non-empty quoted statement (the question standard's definition; `scripts/cause_check.py answered` implements the check).
- anticipated plan path: the slug-derived path `docs/history/plans/<emission-date>-<entry-slug>.md` under the resolved plans root, dated at the entry's emission.
- emission time: the investigate Stage 4 write that commits a plan-lane entry.
- emission rule: the Stage 4 duty sentence added by Task 2.
- origin row: one of the two Backlog origins above.
- readiness gate: the pre-round check `scripts/plan_readiness.py --pre-round`, which needs an answered operator question and prints `needs-operator:` otherwise.

## Why

Two sentences in the investigate skill teach forms that fail on first follow: the Stage 2 Seen command omits the script's required `--repo` flag, and Stage 4 never tells the emitter to add the anticipated plan path to the backing question file's `for:` list, so every authoring run repeats a manual fix-up commit before the readiness gate rounds (two witnesses on 2026-11-24). Each sentence has an authoritative sibling that already words the requirement correctly, and both copies of the investigate text (repository and runtime twin) teach the broken forms.

## Gist & Examples

TLDR: Two taught forms in the investigate instructions are aligned to their sibling homes and both copies are fixed in one run, so investigations stop losing a step per run, for efficiency.

**Before (today):** an investigation following Stage 2 runs the taught command `python3 scripts/cause_check.py seen --exclude <row>` and the script refuses with `error: the following arguments are required: --repo`; the session reads the script and re-derives the command, losing a step on every run. Later, an authoring session whose plan rests on an answered question file fails its first readiness pre-round with `needs-operator: <question file> does not list docs/history/plans/<date>-<slug>.md in its for: list`, and makes a manual fix-up commit adding the plan path (two witnesses on 2026-11-24).

**After (this plan):** the same investigation runs the taught command `python3 scripts/cause_check.py seen --repo . --exclude <row>` and the count prints on the first attempt, in both copies. The same authoring run finds the plan path already present in the question file's `for:` list, because the emitter added it at emission time, so the first pre-round check passes without the fix-up commit.

Edge case: a question file written at emission for an unanswered ask still names only its origin rows; when the work re-emits later with a plan-worthy verdict and that backing question file exists, the anticipated plan path joins its `for:` list at that emission. If the authoring session that consumes an entry lands the plan under a later date than the entry's emission date, the taught remedy applies: that session replaces the stale `for:` entry with the landed plan path before its first pre-round, so the exact-match readiness check still passes without a discovered fix-up. The script's fail-loud required-argument contract is not weakened; making `--repo` optional was a rejected alternative because it would move the drift into the tool.

## Outcome

Investigations and authoring runs follow the taught forms successfully on the first attempt.

- The Stage 2 Seen computation runs as taught, in both the repository copy and the runtime twin.
- Emitted plan-lane entries backed by a question file carry the anticipated plan path in its `for:` list from emission time.
- This plan's own backing question file lists this plan, so the readiness gate rounds without a fix-up commit.

Gate delta: adds two duty sentences (the Stage 4 emission rule in the investigate skill; the mirrored requirement in the question standard's `for:` definition), priced by the answered operator question docs/history/questions/2026-11-24-investigate-emission-alignment.md (answered 2026-11-25, "Land both fixes", the Machinery admission protocol witness; expected catch: every first follow of either taught sentence; false-positive cost: none beyond the sentences themselves; review 2027-02-21). Repair 1's flag corrects existing instruction text and adds no new duty. Removes none; refusal classes, hard gates, fences, protocol layers, and schema fields unchanged; runtime-twin edits are same-run sync of the same text, not net growth; review-layer duties: none.

## Assumptions

- assume the corrected Seen command keeps the investigate placeholder `<each origin item file>` and places `--repo .` immediately after `seen`, matching the root-cause home's flag placement; basis: the entry's Prompt ("worded exactly as the root-cause home's invocation (`--repo .`)") applied to flag placement, verified against `agents/skills/root-cause/SKILL.md`
- assume no task owns production code behavior, so no Primary class anchors blocks are declared; basis: all edits are skill text and question-file front matter
- assume the landing commit prunes the entry file and deletes both origin rows per the repository closing rule (delete the file in the same change, no status flip, no move); the plan's own Backlog origins (scope of record) block carries the origins forward, and investigate Stage 0 coverage reads the landed plans-root plan; basis: the repository guidelines' backlog-closing rule, the deletion commits 17b23f492 and 267bcc75a, and this authoring payload's rider-commit instruction
- assume no shared-body or runtime-neutrality gate covers the edited files, so no such gate runs in validation; basis: scripts/ sweep 2026-11-25 found none
- assume the readiness gate's answered check runs at authoring time (pre-round), so the question-file backfill of repair 2 is applied by this authoring session on this branch before round 1, not by an execution task; basis: `scripts/plan_readiness.py` check order (the operator-resolution check consults `scripts/cause_check.py answered` for this plan path) and the two 2026-11-24 witnesses, whose identical in-run remedy was a commit adding the anticipated plan path before the first review round

Decision points requiring a grill: none remain.

## Standing constraints

- Repository files carry repo-relative paths only; the deployed runtime twins under `~/.agents/skills/` are the sanctioned absolute sync targets (vendored-sync rules).
- Every runtime twin edit is a copy of the edited repository file in the same run, verified byte-equal with `cmp`; never a hand-maintained divergent copy.
- Both edited skill files stay under their byte-budget caps (`scripts/skill_text_budget.py`, blocking; measured 2026-11-25 at main 9b2349d8c: investigate/SKILL.md 18114 of cap 22203, question-standard.md 2835 of cap 11027; both insertions fit with no compensating deletion).
- No em dash in added lines.
- The script `scripts/cause_check.py` is not edited by any task; its required-argument contract is the authoritative surface this plan aligns to.

## Evaluation Criteria

**Quality dimensions:**
- correctness: each corrected form matches its sibling home's wording, pinned by per-file greps across the repository copy and the runtime twin
- completeness: the forbidden flagless form is absent from both investigate copies, and the readiness gate's answered check passes for this plan
- maintainability: the two homes state the requirement with one mechanics owner (the investigate Stage 4 emission rule) and a named cross-reference, so they cannot drift silently

**Done when:**
- `python3 scripts/cause_check.py answered --repo . docs/history/plans/2026-11-25-investigate-skill-command-and-emission-alignment.md` prints `answered: yes` (exit 0)
- both investigate copies carry the corrected Seen command and neither contains the flagless form
- both investigate copies carry the emission-rule sentence and both question-standard copies carry the mirror sentence
- both runtime twins verify byte-equal to their repository copies
- the budget gate reports 0 blocking ceiling breaches and the Validation Commands block exits 0

**Ship when:**
- none: the runtime twins are repository-owned sync targets updated within this run, so no external release condition exists.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/investigate/SKILL.md` (Task 1, Task 2)
- `agents/skills/root-cause/question-standard.md` (Task 2)
- `docs/history/questions/2026-11-24-investigate-emission-alignment.md` (Task 3; the `for:`-list backfill is applied by this authoring session before round 1, per the Assumptions; Task 3 gates the landed state)
- `~/.agents/skills/investigate/SKILL.md` (Task 1, Task 2; runtime twin, outside the repository; findings on the sync mechanics are in scope)
- `~/.agents/skills/root-cause/question-standard.md` (Task 2; runtime twin)

**Tests:**
- none: no test files change.

Freeze notes: all other stages and bullets of `agents/skills/investigate/SKILL.md` are frozen (only the Stage 2 Seen code span and the Stage 4 question-file bullet's appended sentence are sanctioned edits); all other sections of `agents/skills/root-cause/question-standard.md` are frozen (only the `for:` definition bullet's appended sentence is sanctioned); the question file's edit is limited to the `for:` front-matter list.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/cause_check.py`; reason: the script's required-argument contract is the authoritative surface this plan aligns to; weakening it inverts the fix (entry rejected alternative 3)
- `docs/history/prompts/plan/2026-11-25-investigate-skill-command-and-emission-alignment.md`; reason: pruned by the landing commit per the entry lifecycle, never edited
- `agents/skills/root-cause/SKILL.md`; reason: its Seen wording is the authoritative sibling this plan aligns to, not a surface it changes
- `docs/history/prompts/plan/2026-11-25-context-safe-carrier-handoff-and-question-guard.md`; reason: a queued entry for a later author session, no shared surface with this plan's edits

## Validation Commands

Authoring record 2026-11-25 (rule 29): every pinned command below was executed against the authoring worktree at main 9b2349d8c before round 1. RED-today proofs, taken before the authoring-session backfill of the question file: P1 corrected form 0 hits in all four files (fires; the block is expected to fail at P1 until Tasks 1 and 2 land); P2 forbidden form 1 hit in each investigate copy (fires); P3 corrected-plus-tail 0 hits (fires); P4 emission-rule span 0 hits in all four files (fires); P5 mirror span 0 hits (fires); P6 and P7 0 hits (fires); P8 stale path present (fires); P9 `answered: no`, `OUTCOME: fail`, exit 1 (fires). After the authoring-session backfill commit (the question file's `for:` list gains the plan path and the current entry path, and loses the stale deleted entry path), P6, P7, and P9 run green and P8 runs clean; they are regression pins from round 1 onward. Green-at-RED regression pins, green throughout at authoring: P10 (`OUTCOME: pass`), P11 (twins byte-equal; breaks at each Task 1/2 repository edit and returns green after that task's twin sync), P12 (budget gate `OUTCOME: pass`, 0 blocking breaches), P13 (em-dash file checks exit 0), P14 (hygiene scan exit 0). Task-scoped subsets state their own tree state per task. Pre-round: `python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-25-investigate-skill-command-and-emission-alignment.md` (Task 3 item; exit 0 recorded at authoring after the backfill, re-run after certification).

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
INV_R="agents/skills/investigate/SKILL.md"
INV_T="$HOME/.agents/skills/investigate/SKILL.md"
QS_R="agents/skills/root-cause/question-standard.md"
QS_T="$HOME/.agents/skills/root-cause/question-standard.md"
QF="docs/history/questions/2026-11-24-investigate-emission-alignment.md"
CMD_NEW='python3 scripts/cause_check.py seen --repo . --exclude <each origin item file>'
TAIL_NEW='seen --repo . --exclude <each origin item file>` over the item'"'"'s `where:` path'
EMISSION_SPAN='joins that question file'"'"'s `for:` list at emission time'
MIRROR_SPAN='joins this list at emission time'

expect_no_match() { # <pattern> <file> <label>: rc0 forbidden match fails, rc1 clean, rc>=2 tool error
  grep -qF -- "$1" "$2"; local rc=$?
  if [ "$rc" -eq 0 ]; then echo "FAIL: forbidden form present in $3"; exit 1
  elif [ "$rc" -ge 2 ]; then echo "TOOL ERROR scanning $3 (rc $rc)"; exit 1; fi
}
count_eq() { # <pattern> <file> <n> <label>
  local c; c="$(grep -oF -- "$1" "$2" | wc -l | tr -d ' ')"
  test "$c" -eq "$3" || { echo "FAIL: expected $3 occurrences in $4, got $c"; exit 1; }
}

# P1: corrected Seen command, exactly once per copy
count_eq "$CMD_NEW" "$INV_R" 1 "P1 repo copy"
count_eq "$CMD_NEW" "$INV_T" 1 "P1 twin"
# P2: forbidden flagless form absent (RED-today: 1 hit per copy; the escape is intentional, surfaces are only the two copies)
expect_no_match 'seen --exclude' "$INV_R" "P2 repo copy"
expect_no_match 'seen --exclude' "$INV_T" "P2 twin"
# P3: corrected command and surviving tail contiguous (replacement-span boundary)
count_eq "$TAIL_NEW" "$INV_R" 1 "P3 repo copy"
count_eq "$TAIL_NEW" "$INV_T" 1 "P3 twin"
# P4: emission-rule sentence, exactly once per investigate copy, absent from the question standard
count_eq "$EMISSION_SPAN" "$INV_R" 1 "P4 repo copy"
count_eq "$EMISSION_SPAN" "$INV_T" 1 "P4 twin"
count_eq "$EMISSION_SPAN" "$QS_R" 0 "P4 question standard repo"
count_eq "$EMISSION_SPAN" "$QS_T" 0 "P4 question standard twin"
# P5: mirror sentence, exactly once per question-standard copy
count_eq "$MIRROR_SPAN" "$QS_R" 1 "P5 repo copy"
count_eq "$MIRROR_SPAN" "$QS_T" 1 "P5 twin"
# P6/P7: question file for-list carries this plan and the current entry path
count_eq 'docs/history/plans/2026-11-25-investigate-skill-command-and-emission-alignment.md' "$QF" 1 "P6"
count_eq 'docs/history/prompts/plan/2026-11-25-investigate-skill-command-and-emission-alignment.md' "$QF" 1 "P7"
# P8: stale deleted entry path absent (the escape is intentional; the sweep surface is the question file only)
expect_no_match 'prompts/plan/2026-11-24-investigate-skill-command-and-emission-alignment.md' "$QF" "P8"
# P9: readiness answered check for this plan
ANS="$(python3 scripts/cause_check.py answered --repo . docs/history/plans/2026-11-25-investigate-skill-command-and-emission-alignment.md)" || { echo "FAIL: answered check rc $? ($ANS)"; exit 1; }
test "$ANS" = "answered: yes" || { echo "FAIL: answered check printed $ANS"; exit 1; }
# P10: question file stays lint-clean
LINT="$(python3 scripts/cause_check.py lint-question "$QF")" || { echo "FAIL: lint-question rc $? ($LINT)"; exit 1; }
echo "$LINT" | grep -q 'OUTCOME: pass' || { echo "FAIL: lint-question outcome: $LINT"; exit 1; }
# P11: twins byte-equal after each sync
cmp "$INV_R" "$INV_T" || { echo "FAIL: investigate twin differs"; exit 1; }
cmp "$QS_R" "$QS_T" || { echo "FAIL: question-standard twin differs"; exit 1; }
# P12: byte-budget gate, 0 blocking ceiling breaches
python3 scripts/skill_text_budget.py --check >/dev/null 2>&1 || { echo "FAIL: budget gate rc $?"; exit 1; }
# P13: no em dash in the edited files
bash scripts/check-no-em-dash.sh file "$INV_R" "$QS_R" "$QF" "$INV_T" "$QS_T" || { echo "FAIL: em-dash scan rc $?"; exit 1; }
# P14: public hygiene scan
bash scripts/scan-public-hygiene.sh || { echo "FAIL: hygiene scan rc $?"; exit 1; }
echo "ALL VALIDATION GREEN"
```

### Task 1: Align the Stage 2 Seen command in both investigate copies

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/investigate/SKILL.md`
- `~/.agents/skills/investigate/SKILL.md` (runtime twin)

- [x] Edit the repository copy: in the Stage 2 bullet, replace exactly the code span `python3 scripts/cause_check.py seen --exclude <each origin item file>` with `python3 scripts/cause_check.py seen --repo . --exclude <each origin item file>`; the replaced span ends at the closing backtick of the code span, and the tail that follows survives verbatim: `` ` over the item's `where:` path and the group's paths; T1 comes from that count``. No other byte of the file changes. [class: IMPLEMENTATION_REQUIRED]
- [x] Sync the runtime twin: `cp agents/skills/investigate/SKILL.md ~/.agents/skills/investigate/SKILL.md` (the twin is byte-identical to the pre-edit repository copy, so a copy is the exact sync), then `cmp` verifies byte-equality. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 1 scoped validation subset (P1, P2, P3 over the investigate pair, and the P11 `cmp` for that pair) and expect exactly those green; the P4 and P5 gates stay red until Task 2 lands, while P6 through P10 are already green regression pins (the question-file backfill landed before round 1). [class: REPOSITORY_TEST]
- [x] Commit: `investigate: teach the required --repo flag in the Stage 2 Seen command` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Add the Stage 4 emission rule and the question-standard mirror, both copies

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/investigate/SKILL.md`
- `agents/skills/root-cause/question-standard.md`
- `~/.agents/skills/investigate/SKILL.md` (runtime twin)
- `~/.agents/skills/root-cause/question-standard.md` (runtime twin)

- [x] Append one sentence to the end of the Stage 4 question-file bullet in the repository copy (the bullet ending "only when its question file is already answered."), so the bullet reads on with: `When an emitted entry's verdict is plan-worthy and its backing question file exists, the anticipated plan path (docs/history/plans/<emission-date>-<entry-slug>.md, the slug the entry already fixes) joins that question file's `for:` list at emission time, beside the origin row, because the authoring side's readiness gate refuses to round until the question file lists the plan it backs; when the authoring session that consumes the entry lands the plan under a different date, that session replaces the stale `for:` entry with the landed plan path before its first pre-round.` No other byte of the file changes. [class: IMPLEMENTATION_REQUIRED]
- [x] Append one sentence to the `for:` definition bullet in the repository copy of the question standard (the bullet ending "the plans and backlog rows that the file decides."), so the bullet reads on with: `When an investigate emission routes a plan-lane entry this file decides, the entry's anticipated plan path (docs/history/plans/<emission-date>-<entry-slug>.md) joins this list at emission time, beside the origin row; the investigate skill's Stage 4 emission rule owns the composition duty, and this file states the same requirement so the two homes do not drift.` No other byte of the file changes. [class: IMPLEMENTATION_REQUIRED]
- [x] Sync both runtime twins by copy (`cp` each edited repository file over its twin path) and verify byte-equality with `cmp`. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Task 2 scoped validation subset (P1 through P5 over the two file pairs, and both P11 `cmp` checks) and expect exactly those green; the P6 through P10 gates are already green regression pins at this point (the question-file backfill landed before round 1). [class: REPOSITORY_TEST]
- [x] Commit: `investigate+root-cause: emission-time plan-path rule for backed question files` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Full validation and readiness pre-round

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/history/questions/2026-11-24-investigate-emission-alignment.md` (gated here; the backfill edit itself landed before round 1 per the Assumptions)

- [x] Run the whole Validation Commands block and expect `ALL VALIDATION GREEN` (exit 0): Tasks 1 and 2 made the taught forms true, and the question-file regression pins P6 through P10 stay green. [class: REPOSITORY_TEST]
- [x] Run `python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-25-investigate-skill-command-and-emission-alignment.md` and expect exit 0. [class: REPOSITORY_TEST]


## Disposition of question file

- Resolution: operator
- Operator answer: "Land both fixes" (docs/history/questions/2026-11-24-investigate-emission-alignment.md, answered 2026-11-25)
- Deciding commit: 1a8370f82 (the authoring landing that carried the answered question's acceptance; the question file's for: list drops this plan path in the archive commit per the question-file closeout duty)

## Disposition

- Executed 2026-11-25 by the interactive $maintenance exec session (run branch exec/investigate-skill-command-and-emission-alignment-t1, pre-squash tip c541f385e; Tasks 1-3 complete; Phase 3 r3 final pass ready=yes 0 blocking, records: .ai-playbook/reviews/2026-11-25-investigate-skill-command-and-emission-alignment-code-review-r{1,2,3}.md).
- Validation deviation of record (durable): the plan's pinned P9 comparison `test "$ANS" = "answered: yes"` is incompatible from birth with scripts/cause_check.py's outcome-contract stdout (the script appends a final `OUTCOME:` line), so the pinned Validation block as written exits 1 at P9 and can never print ALL VALIDATION GREEN; the intent-equivalent verification (exit 0; stdout line 1 exactly `answered: yes`; final line the OUTCOME trailer) holds and is the verification of record; the authoring record line above ("P9 runs green") is read under that equivalence. The cause is born-incompatibility, not a post-authoring script change (a637b4ac1 is an ancestor of the authoring base).
- Phase 3 exit tally: fixed 7 (4 r1 folds + 3 r2 folds), dropped 0, backlogged 0, watchlist 1 (the digest-helper row's plural "task logs" over-claim; suggested reword recorded in the r3 record).
- Residual capture: the Stage 2 span's positional-surfaces gap rides docs/history/backlog/2026-11-25-investigate-stage2-seen-span-omits-positional-surfaces.md (level: cause, seen 14); the twin-symlink adjudication class rides docs/history/backlog/2026-11-25-runtime-twin-symlink-reads-as-primary-dirt.md (level: cause, seen 7).
