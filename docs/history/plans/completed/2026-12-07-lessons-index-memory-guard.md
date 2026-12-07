# Plan: route the lessons hub commands through the memory guard

Backlog origin: docs/history/backlog/2026-12-07-learn-user-lessons-index-bypasses-memory-guard.md
Driving force: code-quality
Surface: agents/skills/learn/step-6-instruction-updates.md, agents/skills/lessons-migrate/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 yes
Resolution: lean
Cause evidence: agents/skills/learn/step-6-instruction-updates.md:92
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-07-plan-review-lessons-index-memory-guard-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.75h total, largest task 0.25h
Executed: yes (6a01872aa)

## Terms

- Memory guard: the `scripts/py_guard.sh` wrapper every agent-run Python process must run under (repository instructions, Agent-Specific Runtime Safety).
- Lessons hub: `lessons.py`, the single CLI entry point that dispatches every lessons subcommand.
- Step 6.6 script gate: the user-level lessons corpus validation gate in `agents/skills/learn/step-6-instruction-updates.md`, Step 6.6.
- Bare invocation: a command line that starts the Python interpreter without the memory guard, whether through a `python`/`python3` token or by direct execution of the script.
- Runtime twin: the out-of-repo skill copy under `~/.agents/skills/` that agents load at run time.

## Why

The repository instructions require every agent-run Python process to run under `scripts/py_guard.sh`, but the learn user-corpus gate, its sharded dup-check alternative, and the lessons-migrate procedure and validation commands still prescribe bare invocations of `lessons.py`. An agent that follows the skill text bypasses the guard, as a Codex session reproduced on 2026-12-07. Routing each prescribed command through the guard at its source closes the bypass for every later run.

## Gist & Examples

TLDR: the learn corpus gate, its sharded dup-check alternative, and the lessons-migrate procedure and validation commands gain the `scripts/py_guard.sh python3` prefix in place, so following the skill text no longer bypasses the required memory guard (code-quality).

Before: a session follows Step 6.6, runs `"$script" index "$user_corpus"` bare, and the corpus validation runs outside the guard; rerunning the same command wrapped passes, which shows the recipe, not the tool, was the defect.

After: the same step reads `run scripts/py_guard.sh python3 "$script" index "$user_corpus"`, and every other prescribed lessons-hub invocation in the two files (the sharded dup-check alternative, the migrate dry-run, run, and validation commands) carries the same prefix; `lessons.py` stays the only hub entry point.

Edge cases: the `LESSONS_INDEX_SCRIPT` override stays local-testing only; the repository instructions' fallback resolution (the active project's `scripts/py_guard.sh` when present, otherwise `~/.ai-playbook/scripts/py_guard.sh`) governs runs made outside a repo that carries the wrapper; the gate's own validators and recovery recipes are unchanged.

## Outcome

Every prescribed lessons-hub index and migrate invocation in the two surfaces runs under the memory guard, with no change to gate behavior; the operator-driven `lessons.py adopt` recovery recipe (learn line 94) is unchanged.

- Step 6.6's Adopted (blocking) gate command and its description line name the guarded invocation.
- The sharded-corpus dup-check alternative names the guarded `lessons.py index docs/maintenance` form.
- The lessons-migrate procedure (dry-run and run) and post-migration validation commands carry the guard prefix in place.
- No wrapper script, validator, receipt, or gate is added; `lessons.py` remains the only CLI hub.

Gate delta: none unchanged; the edits extend existing command lines in place (no new refusal, gate, fence, protocol layer, schema field, or duty sentence).

## Assumptions

- assume the memory-guard rule governs skill-prescribed copyable commands, not only session-initiated runs; basis: the repository instructions' guard paragraph wraps every Python process, suite, or heredoc a session launches.
- assume the prescribed invocation names the repo-canonical `scripts/py_guard.sh` form and the runtime fallback stays owned by the instructions' own resolution; basis: the guard paragraph names both paths and assigns the fallback there, so the skill text repeats no fallback logic.
- assume the guarded bare-invocation sites are `agents/skills/learn/step-6-instruction-updates.md` lines 83, 92, and 101 and `agents/skills/lessons-migrate/SKILL.md` lines 223, 245, 303, and 307; basis: a full interpreter-start enumeration on HEAD bytes 2026-12-07 (r1 panel measurement). Line 94 `lessons.py adopt` stays bare: an operator-driven recovery recipe, unchanged by the Edge cases note. Learn line 103 `check_lesson_scope.py` stays bare: a separate advisory checker, not a lessons-hub invocation. Line 331 of lessons-migrate names the gate as a read-only resource pointer with no command grammar and takes no edit.
- assume `lessons.py` stays the hub and `LESSONS_INDEX_SCRIPT` keeps its local-testing-only role; basis: `agents/skills/lessons-migrate/SKILL.md` line 52 and the Step 6.6 script bullet.
- assume in-place line rewording keeps the lean-check net at 0 and the byte growth stays under the budget caps; basis: `scripts/skill_text_budget.py --check` exits pass with 0 ceiling breaches at authoring time 2026-12-07.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every prescribed lessons-hub invocation in the two surface files (the learn corpus gate, the dup-check alternative; the migrate dry-run, run, and validation commands) runs under `scripts/py_guard.sh python3`, verified by the fixed-string greps in Validation Commands.
- anti-growth: no machinery is added; net added-minus-removed lines across the surfaces reads 0; the budget check reports no new breach line and no ceiling breach.
- readability: Clear technical English; no em dashes in added lines.

**Done when:**
- the Step 6.6 run command and its description line carry the guard prefix.
- the dup-check alternative and the lessons-migrate dry-run, run, and validation commands carry the guard prefix.
- the forbidden-form sweeps over both files return zero matches.
- the runtime twins are byte-equal to the landed repo copies (`cmp`).
- the lean-check against the run diff exits 0.

**Ship when:**
- none; repository-verifiable only.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/learn/step-6-instruction-updates.md` (Task 1)
- `agents/skills/lessons-migrate/SKILL.md` (Task 2)

**Tests:**
- none; the surfaces are skill text, validated by the grep battery below.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `~/.ai-playbook/scripts/lessons.py` and the lessons libraries; reason: runtime scripts, read-only for this plan; the gate's behavior is unchanged.
- `~/.agents/skills/learn/step-6-instruction-updates.md` and `~/.agents/skills/lessons-migrate/SKILL.md`; reason: runtime twins are sync targets of Task 3, not review surfaces.
- `docs/history/backlog/2026-12-07-learn-user-lessons-index-bypasses-memory-guard.md`; reason: the origin row is evidence, not a change surface; its disposition rides the landing closeout.

## Validation Commands

Authoring-time record 2026-12-07 on the plan bytes (r1 measured the four-site battery; the r1 fold widened it to the seven sites and re-ran every gate): `bash scripts/check-no-em-dash.sh touched` exit 0; `bash scripts/scan-public-hygiene.sh` exit 0; `scripts/plan_readiness.py --pre-round` exit 0; the budget check exits pass with 0 ceiling breaches (4 advisory ratchet lines are pre-existing and name no plan surface). RED-today record: the learn forbidden sweeps hit line 92 (`run ...`), line 83 (`the gate runs ...`), and line 101 (`through \`lessons.py index docs/maintenance\``), the lessons-migrate forbidden sweeps hit lines 303 and 307 (`python ~/.ai-playbook/scripts/lessons`) and lines 223 and 245 (`python "$script" migrate`), and all seven presence pins fail (zero `py_guard` references in either file); they flip exactly when Tasks 1 and 2 land. A scratch-copy simulation applying the seven prescribed edits reads every grep green, each presence pin at exactly 1 hit, and net 0 added-minus-removed lines per file. The sweeps target the two skill files only, never this plan.

```bash
# Plan-specific validation. Run from the repository root.
expect_match() {
  pattern="$1"; file="$2"; rc=0
  grep -qF -- "$pattern" "$file"; rc=$?
  if [ "$rc" -eq 1 ]; then echo "required form missing in $file: $pattern"; exit 1; fi
  if [ "$rc" -ge 2 ]; then echo "grep tool error rc=$rc on $file"; exit 1; fi
}
expect_no_match() {
  pattern="$1"; file="$2"; rc=0
  grep -qF -- "$pattern" "$file"; rc=$?
  if [ "$rc" -eq 0 ]; then echo "forbidden form survives in $file: $pattern"; exit 1; fi
  if [ "$rc" -ge 2 ]; then echo "grep tool error rc=$rc on $file"; exit 1; fi
}
expect_match 'run `scripts/py_guard.sh python3 "$script" index "$user_corpus"`' agents/skills/learn/step-6-instruction-updates.md
expect_match 'the gate runs `scripts/py_guard.sh python3 "$script" index "$user_corpus"`' agents/skills/learn/step-6-instruction-updates.md
expect_no_match 'run `"$script" index "$user_corpus"`' agents/skills/learn/step-6-instruction-updates.md
expect_no_match 'the gate runs `"$script" index "$user_corpus"`' agents/skills/learn/step-6-instruction-updates.md
expect_match 'scripts/py_guard.sh python3 ~/.ai-playbook/scripts/lessons.py index docs/maintenance' agents/skills/learn/step-6-instruction-updates.md
expect_no_match 'through `lessons.py index docs/maintenance`' agents/skills/learn/step-6-instruction-updates.md
expect_match 'scripts/py_guard.sh python3 "$script" migrate --dry-run docs/maintenance/development_lessons.md' agents/skills/lessons-migrate/SKILL.md
expect_match 'scripts/py_guard.sh python3 "$script" migrate docs/maintenance/development_lessons.md' agents/skills/lessons-migrate/SKILL.md
expect_no_match 'python "$script" migrate' agents/skills/lessons-migrate/SKILL.md
expect_match 'scripts/py_guard.sh python3 ~/.ai-playbook/scripts/lessons.py index' agents/skills/lessons-migrate/SKILL.md
expect_match 'scripts/py_guard.sh python3 ~/.ai-playbook/scripts/lessons.py selftest index' agents/skills/lessons-migrate/SKILL.md
expect_no_match 'python ~/.ai-playbook/scripts/lessons' agents/skills/lessons-migrate/SKILL.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
```

### Task 1: guard the Step 6.6 gate command

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/learn/step-6-instruction-updates.md`

- [x] In the Step 6.6 guards list, reword the Adopted (blocking) step's command in place so the step reads run, backtick, `scripts/py_guard.sh python3 "$script" index "$user_corpus"`, backtick; the line count and the surrounding recovery recipe stay unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] In the same file's script bullet, reword the command description in place so the gate runs `scripts/py_guard.sh python3 "$script" index "$user_corpus"`, keeping the never-a-direct-module clause and the override note intact [class: IMPLEMENTATION_REQUIRED]
- [x] In the project-tier dup check paragraph, reword the sharded alternative in place so it reads through `scripts/py_guard.sh python3 ~/.ai-playbook/scripts/lessons.py index docs/maintenance`, keeping the concatenated-shard rationale and the never-against-the-index-file clause intact [class: IMPLEMENTATION_REQUIRED]
- [x] Verify all three edits by the learn greps in Validation Commands; `git diff --numstat` reads net 0 added-minus-removed lines for the file [class: REPOSITORY_TEST]
- [x] Commit: `docs: run the learn corpus gate under the memory guard`

### Task 2: guard the lessons-migrate procedure and validation commands

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/lessons-migrate/SKILL.md`

- [x] In the Procedure Step 1 fenced command, reword the dry-run in place so it reads `scripts/py_guard.sh python3 "$script" migrate --dry-run docs/maintenance/development_lessons.md`, keeping the hub-subcommand form and the override note intact [class: IMPLEMENTATION_REQUIRED]
- [x] In the Procedure Step 3 fenced command, reword the run command in place so it reads `scripts/py_guard.sh python3 "$script" migrate docs/maintenance/development_lessons.md` [class: IMPLEMENTATION_REQUIRED]
- [x] In the Validation section, reword the strict-gate command in place so it reads `scripts/py_guard.sh python3 ~/.ai-playbook/scripts/lessons.py index <user_corpus>` exits 0 [class: IMPLEMENTATION_REQUIRED]
- [x] In the same section, reword the selftest command in place so it reads `scripts/py_guard.sh python3 ~/.ai-playbook/scripts/lessons.py selftest index` exits 0, keeping the run-once-per-migration rationale intact [class: IMPLEMENTATION_REQUIRED]
- [x] Recheck the Additional resources gate pointer (the line naming `lessons.py index` as the gate): it is a read-only library pointer with no command grammar, takes no edit, and records no change [class: REPOSITORY_TEST]
- [x] Verify all four edits by the lessons-migrate greps in Validation Commands; `git diff --numstat` reads net 0 added-minus-removed lines for the file [class: REPOSITORY_TEST]
- [x] Commit: `docs: run the lessons-migrate validation commands under the memory guard`

### Task 3: verification battery and runtime twin sync

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/learn/step-6-instruction-updates.md` *(review-only)*
- `agents/skills/lessons-migrate/SKILL.md` *(review-only)*

- [x] Run the Validation Commands battery; expect every grep green and the budget check green with `OUTCOME: pass`, no new breach line, and no ceiling breach [class: REPOSITORY_TEST]
- [x] Run the lean-check against the run diff (`scripts/cause_check.py lean-check --repo <repo root> --base <the base ref this run started from> --head <the run head> --plan <this plan path>`); expect exit 0 [class: REPOSITORY_TEST]
- [x] Run `scripts/plan_readiness.py --pre-round <this plan path>`; expect exit 0 [class: REPOSITORY_TEST]
- [x] After this plan's landing, sync the runtime twins from the landed repo bytes: copy `agents/skills/learn/step-6-instruction-updates.md` to `~/.agents/skills/learn/step-6-instruction-updates.md` and `agents/skills/lessons-migrate/SKILL.md` to `~/.agents/skills/lessons-migrate/SKILL.md`, then verify each pair byte-equal with `cmp` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

No question file under `docs/history/questions/` names this plan (checked 2026-12-07 on the run branch); its `Resolution: lean` executes autonomously.
