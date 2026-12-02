# Plan: Extend monitor prompt pruning to orphaned exec prompt entries and delete closed entries

Backlog origin: docs/history/backlog/2026-12-02-orphaned-exec-prompts-unpruned-after-plan-close.md
Driving force: accuracy + maintainability
Surface: agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/decisions.md:42, agents/skills/plans/plan-lifecycle.md:3
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-orphaned-exec-prompts-pruning-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (298e8b7eb)

## Terms

- backlog_dir: the resolved backlog root directory (`docs/history/backlog/`).
- declared plan coverage: an origin backlog row is declared-covered only when either (a) the row's own `plan:` front matter names an existing plan under `plans_dir` (open) or `plans_completed_dir` (completed), or (b) an existing plan under `plans_dir` or `plans_completed_dir` names that origin in its `Backlog origin(s):` header or `## Disposition of migrated backlog items` section. Incidental prose, `Out of scope`, and follow-up citations never count as coverage, and `deferred/` and `rejected/` subdirectories are excluded.
- monitor duty (b): the pre-dispatch prune step inside `Prompt entry duties` (`agents/skills/maintenance/decisions.md`, line 42) that removes stale prompt entry files before any dispatch decision.
- multi-origin retention: the rule that a prompt entry naming multiple work-carrying backlog origins stays on disk until every work-carrying origin is closed or has declared plan coverage.
- orphaned exec entry: a file under `docs/history/prompts/exec/` whose work-carrying `Origins:` backlog files are all absent from `backlog_dir` (closed by plan archive, decline sweep, or prior fix) or covered by declared plan coverage under `plans_dir` or `plans_completed_dir`.
- plans_completed_dir: the resolved archived-plans directory (`docs/history/plans/completed/`), declared separately from `plans_dir` in `.ai-playbook/facts.md`.
- plans root: the resolved open-plans directory (`plans_dir`, `docs/history/plans/`), distinct from its archive subdirectories (`plans_completed_dir`, `deferred/`, `rejected/`).
- secondary class/meta citation: a backlog row cited on an entry's `Origins:` line that the entry's own text (`Added:` / `Prompt:`) explicitly identifies as a non-target class record or meta-context pointer (for example, `docs/history/backlog/2026-11-24-answered-question-dispatch-restoration.md` labeled `class record:` beside a closed subject origin) rather than as a live work target carried by that entry's `Prompt:`.
- single-homing: keeping all non-dispatch prompt entry pruning in `Prompt entry duties (b)` (`agents/skills/maintenance/decisions.md:42`), matching `agents/skills/plans/plan-lifecycle.md:3` and `agents/skills/maintenance/survey-arms.md:7`, so plan landings never delete unrelated prompt files as side effects.
- work-carrying origin: an `Origins:` backlog file whose defect or work scope is carried by the prompt entry's `Prompt:`. Fail-safe default: every `Origins:` row defaults to work-carrying unless the entry's own text (`Added:` / `Prompt:`) explicitly identifies it as a non-target class/meta citation, so ambiguous multi-origin entries retain rather than prune.

## Why

Six of the seven remaining files in `docs/history/prompts/exec/` point to origin backlog rows that were already closed by plan archives or meta-freeze sweeps, inflating maintenance survey counts and forcing execution sessions to re-verify stale prompts on every turn. `agents/skills/maintenance/decisions.md` (line 42, `Prompt entry duties (b)`) prunes only `docs/history/prompts/plan/` entries whose plan exists in the plans root and assigns `docs/history/prompts/exec/` deletion solely to ad-hoc fix commits, even though the same backlog origins close through plans or decline sweeps. Extending monitor duty `(b)` to prune orphaned exec entries under declared plan coverage and deleting the already-orphaned files in one change eliminates the zombie accumulation at its cause without adding any script, validator, or state field.

## Gist & Examples

TLDR: extend `Prompt entry duties (b)` in `agents/skills/maintenance/decisions.md` to prune `docs/history/prompts/exec/` entries whose work-carrying origins are all closed or declared-covered by an open/completed plan, and delete the already-orphaned exec entries on disk (accuracy + maintainability).

Before: `Prompt entry duties (b)` prunes only `docs/history/prompts/plan/` entries covered by a plans-root plan and says `"an exec entry file is deleted by the ad-hoc fix commit that completes its work"`. When a backlog origin closes through a plan archive (`719ade34a`, `1ea1e4c29`, `00eebb365`, `37c3f6d73`, `cf91f1061`) or a decline sweep (`d5a2d2145`), its `docs/history/prompts/exec/` entry has no deletion owner and lingers indefinitely (6 of 7 files orphaned on 2026-12-02).

After: `Prompt entry duties (b)` prunes any `docs/history/prompts/exec/` entry whose work-carrying `Origins:` backlog files are all absent from `backlog_dir` or covered by declared plan coverage under `plans_dir` or `plans_completed_dir` (`plan:` front matter, `Backlog origin(s):` header, or `## Disposition of migrated backlog items` section, excluding incidental prose mentions and `deferred/`/`rejected/`), while retaining multi-origin entries that still carry a live uncovered work origin (defaulting unmarked `Origins:` rows to work-carrying) and keeping ad-hoc fix commits deleting their own completed exec entry (duty `(h)`). The verified orphaned exec entries are removed from `docs/history/prompts/exec/`, retaining `2026-11-27-stale-consumer-pointer-repair.md` while its second work-carrying origin remains open and uncovered on `HEAD`.

Edge cases: a multi-origin exec entry with one closed origin and one live uncovered work-carrying origin (`2026-11-27-stale-consumer-pointer-repair.md`) is retained until all work-carrying origins close or receive declared plan coverage; an incidental prose, `Out of scope`, or follow-up citation of an open backlog filename inside an open or completed plan (including this plan's own mentions of `2026-11-20-agent-runtime-layout-retired-receiving-code-review-consumer.md` and `2026-11-24-answered-question-dispatch-restoration.md`) never counts as declared coverage and never prunes its exec entry; an exec entry whose sole work-carrying subject origin closed while an explicitly labeled secondary class-record citation remains open (`2026-11-24-lessons-corpus-drift-nine-row-amendment.md`) is pruned because no work-carrying origin remains live; unmarked multi-origin rows default to work-carrying (fail-safe retain); plan landings continue to delete only their own dispatch prompt entry per `agents/skills/plans/plan-lifecycle.md:3`, never pruning unrelated exec entries as a landing side effect; Task 2 re-verifies every file in `docs/history/prompts/exec/` against `HEAD` before deleting or retaining.

## Outcome

`Prompt entry duties` in `agents/skills/maintenance/decisions.md` owns pruning of orphaned `docs/history/prompts/exec/` entries alongside `docs/history/prompts/plan/` entries under declared plan coverage, and `docs/history/prompts/exec/` on `main` holds no already-orphaned entries.

- `agents/skills/maintenance/decisions.md:42` aligns the exec-entry eligibility predicate and extends monitor duty `(b)` to prune any `docs/history/prompts/exec/` entry whose work-carrying `Origins:` are all absent from `backlog_dir` or covered by declared plan coverage under `plans_dir` or `plans_completed_dir`, with explicit multi-origin retention, fail-safe work-carrying default, and explicitly labeled secondary class/meta citation handling.
- The verified orphaned files under `docs/history/prompts/exec/` are deleted after live `HEAD` re-verification, while any entry with a still-live uncovered work-carrying origin is retained.
- Net non-test harness line delta and net operative byte delta on `agents/skills/maintenance/decisions.md` stay at or below zero, with no new script, validator, gate, or state field.

Gate delta: none added; extends the existing pre-dispatch prune predicate in `agents/skills/maintenance/decisions.md:42` (`Prompt entry duties (b)`) to cover `docs/history/prompts/exec/` entries whose work-carrying origins have closed or received declared plan coverage, without adding any validator script, refusal class, receipt, ledger, or state field.

## Assumptions

- `agents/skills/plans/plan-lifecycle.md:3` (`"Any other removal routes through the maintenance monitor's prompt entry steps, never a landing side effect"`) and `agents/skills/maintenance/survey-arms.md:7` (`"Step 3 (Prompt entry duties in decisions.md) owns their pruning and dispatch"`) already single-home non-dispatch prompt removal in `decisions.md:42` and need no edits; basis: verified verbatim on disk at `a0ebfefbf`.
- `agents/skills/investigate/SKILL.md:62` describes normal consumer deletion at emission time and does not conflict with monitor duty `(b)` pruning out-of-band closures; basis: verified verbatim on disk at `a0ebfefbf`.
- No script or test suite pins exact substrings inside `agents/skills/maintenance/decisions.md:42`; basis: repo-wide `rg` over `scripts/` returned zero matches for `decisions.md:42` phrases.
- Shared-seam adjudication: no live peer branch or worktree claims `agents/skills/maintenance/decisions.md` or the six confirmed orphaned `docs/history/prompts/exec/` files (`plan/agent-runtime-layout-retired-receiving-code-review-consumer` claims the live second origin of the 7th entry `2026-11-27-stale-consumer-pointer-repair.md`, which Task 2 retains unless that origin has already closed or received declared plan coverage on `HEAD` by execution time).
- `agents/skills/maintenance/decisions.md` is 75,215 bytes against its 92,132-byte cap (16,917 bytes headroom), and line 42 (6,972 bytes) has redundant parentheticals whose tightening keeps net operative byte delta `<= 0` while preserving every normative rule.

Decision points requiring a grill: none remain.

## Standing constraints

- Net non-test harness line delta (`scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-12-02-orphaned-exec-prompts-pruning.md`) and net operative byte delta on `agents/skills/maintenance/decisions.md` must each be `<= 0`, and `scripts/skill_text_budget.py --check` must exit 0.
- Zero em-dashes (U+2014) in added lines (`bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base main HEAD)" -- agents/skills/maintenance/decisions.md`) and `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh` must exit 0.
- `scripts/py_guard.sh python3 scripts/check_investigate_entries.py --log docs/history/prompts/exec/` must exit 0.
- Edit only line 42 of `agents/skills/maintenance/decisions.md` on the skill surface and delete only verified orphaned files under `docs/history/prompts/exec/`; leave `plan-lifecycle.md`, `survey-arms.md`, `investigate/SKILL.md`, and all other sections untouched.

## Evaluation Criteria

**Quality dimensions:**
- Logical complementarity and coverage precision: the `unclaimed eligible` predicate and monitor duty `(b)` in `agents/skills/maintenance/decisions.md:42` agree on when an exec entry is live versus prunable, using declared plan coverage only (`plan:` front matter, `Backlog origin(s):` header, or `## Disposition of migrated backlog items` under `plans_dir` or `plans_completed_dir`, never raw filename grep or `deferred/`/`rejected/`), multi-origin retention, and the fail-safe work-carrying default.
- Single-homing preservation: `plan-lifecycle.md:3`'s landing fence (a plan landing deletes only its own dispatch prompt entry) and duty `(h)` (an ad-hoc fix landing deletes its own completed exec entry and matching plan entries) remain intact.
- Corpus hygiene and lean budget: all confirmed orphaned exec entries are gone, every remaining file in `docs/history/prompts/exec/` has a verified live uncovered work-carrying origin in `docs/history/backlog/`, net non-test line delta is `<= 0`, and net operative byte delta on `decisions.md` is `<= 0`.

**Done when:**
- `agents/skills/maintenance/decisions.md:42` aligns the exec-entry eligibility predicate (`at least one live uncovered work-carrying origin in backlog_dir`) and extends monitor duty `(b)` to prune any `docs/history/prompts/exec/` entry whose work-carrying `Origins:` backlog files are all absent from `backlog_dir` or covered by declared plan coverage under `plans_dir` or `plans_completed_dir` (`plan:` front matter, `Backlog origin(s):`, or `## Disposition of migrated backlog items`, excluding incidental prose mentions and `deferred/`/`rejected/`), retaining multi-origin entries while any work-carrying origin remains live and uncovered, defaulting every `Origins:` row to work-carrying unless the entry's own text explicitly labels it a non-target class/meta citation, and keeping net operative byte delta `<= 0`.
- All six verified orphaned files in `docs/history/prompts/exec/` (`2026-11-07-docs-branch-intermediate-symlink-fixture.md`, `2026-11-16-gate-liveness-ledger-recovered-rows-routing.md`, `2026-11-22-learn-counter-shasum-directory-argument.md`, `2026-11-22-rearm-on-touch-live-bound-skip.md`, `2026-11-24-lessons-corpus-drift-nine-row-amendment.md`, `2026-11-28-done-landing-removes-landed-run-worktree.md`) are re-verified against `HEAD` and deleted, and `2026-11-27-stale-consumer-pointer-repair.md` is retained if its live origin `docs/history/backlog/2026-11-20-agent-runtime-layout-retired-receiving-code-review-consumer.md` remains open without declared plan coverage on `HEAD` (or pruned if closed or declared-covered on `HEAD`).
- All commands in `## Validation Commands` pass with exit 0.

**Ship when:**
- Routine repository-only merge completion (class: `none`); owner: executing agent; closure condition: squash-landed on `main` via `scripts/land_squash.sh` with archived plan and deleted origin backlog row; evidence source: Task 1 and Task 2 validation outputs and landed commit hash.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1)
- `docs/history/prompts/exec/` (Task 2 deletions of verified orphaned entries)

**Tests:**
- `scripts/check_investigate_entries.py` (review-only verification runner)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/plan-lifecycle.md`; lines 3 and 7 already single-home non-dispatch prompt removal in the maintenance monitor's prompt entry steps
- `agents/skills/maintenance/survey-arms.md`; line 7 already defers prompt pruning and dispatch to `Prompt entry duties` in `decisions.md`
- `agents/skills/investigate/SKILL.md`; Stage 4 describes emission and normal consumer deletion without contradicting monitor pruning
- `docs/history/backlog/2026-11-24-answered-question-dispatch-restoration.md`; separate open backlog row targeting `agents/skills/maintenance/SKILL.md`

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/maintenance/decisions.md
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh python3 scripts/check_investigate_entries.py --log docs/history/prompts/exec/
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$BASE" --head HEAD --plan docs/history/plans/2026-12-02-orphaned-exec-prompts-pruning.md
scripts/py_guard.sh python3 -c '
import pathlib, re, subprocess
rel = "agents/skills/maintenance/decisions.md"
base = subprocess.check_output(["git", "merge-base", "main", "HEAD"], text=True).strip()
old_bytes = subprocess.check_output(["git", "show", f"{base}:{rel}"])
new_bytes = pathlib.Path(rel).read_bytes()
byte_delta = len(new_bytes) - len(old_bytes)
assert byte_delta <= 0, f"net operative byte delta {byte_delta} > 0"
lines = pathlib.Path(rel).read_text(encoding="utf-8").splitlines()
duty = next(l for l in lines if l.startswith("- Prompt entry duties:"))
preamble, rest = duty.split("Duties, in order:", 1)
duty_b = rest.split("(b) ", 1)[1].split("(c) ", 1)[0]
assert "live open `Origins:` for an exec entry" not in preamble
assert "an exec entry file is deleted by the ad-hoc fix commit that completes its work" not in duty_b
assert "work-carrying" in preamble
assert "work-carrying" in duty_b
assert "docs/history/prompts/exec/" in duty_b
assert "plans_completed_dir" in duty_b
assert "Backlog origin" in duty_b and "Disposition" in duty_b
assert "deferred/" in duty_b or "rejected/" in duty_b
assert "multi-origin" in duty_b or "any work-carrying origin remains" in duty_b
assert re.search(r"\b(?:class|meta)\b", duty_b)
orphaned = [
    "2026-11-07-docs-branch-intermediate-symlink-fixture.md",
    "2026-11-16-gate-liveness-ledger-recovered-rows-routing.md",
    "2026-11-22-learn-counter-shasum-directory-argument.md",
    "2026-11-22-rearm-on-touch-live-bound-skip.md",
    "2026-11-24-lessons-corpus-drift-nine-row-amendment.md",
    "2026-11-28-done-landing-removes-landed-run-worktree.md",
]
for name in orphaned:
    p = pathlib.Path("docs/history/prompts/exec") / name
    assert not p.exists(), f"orphaned exec entry still present: {p}"
def extract_origins_block(text):
    out = []
    in_block = False
    for line in text.splitlines():
        if line.startswith("Origins:"):
            in_block = True
            out.append(line)
        elif in_block:
            if line.startswith("- ") or line.startswith("  "):
                out.append(line)
            else:
                break
    return "\n".join(out)
for f in sorted(pathlib.Path("docs/history/prompts/exec").glob("*.md")):
    block = extract_origins_block(f.read_text(encoding="utf-8"))
    origins = re.findall(r"docs/history/backlog/[^\s,;)`\x27\"]+\.md", block)
    assert any(pathlib.Path(o).exists() for o in origins), f"remaining exec entry has no live backlog origin in Origins: {f}"
print("VERIFIED: decisions_byte_delta=", byte_delta, "remaining_exec_entries=", len(list(pathlib.Path("docs/history/prompts/exec").glob("*.md"))))
'
```

### Task 1: Extend Prompt entry duties (b) in decisions.md to prune orphaned exec prompt entries

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/decisions.md`

- [x] Re-verify line 42 (`Prompt entry duties`) in `agents/skills/maintenance/decisions.md` restricts duty `(b)` pruning to `docs/history/prompts/plan/` entries and assigns `docs/history/prompts/exec/` deletion solely to ad-hoc fix commits [class: REPOSITORY_TEST]
- [x] Update line 42 in place (zero net line growth; trim redundant parentheticals inside line 42 so net operative byte delta is `<= 0` while preserving every existing normative rule, including the landing-only-own-entry fence, the symmetric arm, and duty `(h)`) to: (a) align the `unclaimed eligible` predicate for exec entries (`at least one live uncovered work-carrying origin in backlog_dir`); and (b) extend duty `(b)` (`prune before any dispatch decision`) so the turn also deletes any `docs/history/prompts/exec/` entry whose work-carrying `Origins:` backlog files are all absent from `backlog_dir` (closed by plan archive, decline sweep, or prior fix) or covered by declared plan coverage (an origin row's `plan:` front matter pointing to an existing plan under `plans_dir` or `plans_completed_dir`, or such a plan's `Backlog origin(s):` header or `## Disposition of migrated backlog items` section, excluding incidental prose mentions and `deferred/`/`rejected/`), retaining multi-origin entries while any work-carrying origin remains live and uncovered, defaulting every `Origins:` row to work-carrying unless the entry's own text (`Added:` / `Prompt:`) explicitly labels it as a non-target class/meta citation, and keeping ad-hoc fix commits deleting their own completed exec entry (duty `(h)`) [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: trace four cases against updated line 42 and confirm: (1) sole-origin closed via plan archive (`2026-11-22-rearm-on-touch-live-bound-skip.md`) -> pruned by duty `(b)`; (2) all origins closed via decline/plan sweep (`2026-11-16-gate-liveness-ledger-recovered-rows-routing.md`) -> pruned by duty `(b)`; (3) sole work-carrying subject origin closed while an explicitly labeled secondary class-record citation remains open (`2026-11-24-lessons-corpus-drift-nine-row-amendment.md`) -> pruned by duty `(b)`; (4) open origin covered by declared plan coverage (`plan:` front matter or `Backlog origin(s):` / `## Disposition of migrated backlog items` under `plans_dir` or `plans_completed_dir`) -> pruned by duty `(b)` [class: REPOSITORY_TEST]
- [x] Safety witness: trace four cases against updated line 42 and confirm: (1) multi-origin exec entry with one closed origin and one live uncovered work-carrying origin (`2026-11-27-stale-consumer-pointer-repair.md`) -> retained (not pruned); (2) an open or completed plan mentioning an origin filename only in prose, `Out of scope`, or follow-up notes (including this plan itself while open or after archive mentioning `2026-11-20-agent-runtime-layout-retired-receiving-code-review-consumer.md`) -> does NOT count as declared coverage and does NOT prune its exec entry; (3) an ambiguous multi-origin entry whose `Origins:` row is not explicitly labeled as a non-target class/meta citation -> defaults to work-carrying and retains rather than prunes; (4) plan landing fence (`plan-lifecycle.md:3` and duty `(b)`) preserved so a plan landing deletes only its own dispatch prompt entry and routes unrelated prompt cleanup through monitor duty `(b)` [class: REPOSITORY_TEST]
- [x] Run `BASE="$(git merge-base main HEAD)"`, `bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/maintenance/decisions.md`, `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`, and verify net line delta `<= 0` and net operative byte delta `<= 0` on `agents/skills/maintenance/decisions.md` [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: extend Prompt entry duties (b) to prune orphaned exec entries` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Re-verify and delete the verified orphaned exec prompt entries

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `docs/history/prompts/exec/2026-11-07-docs-branch-intermediate-symlink-fixture.md` (delete)
- `docs/history/prompts/exec/2026-11-16-gate-liveness-ledger-recovered-rows-routing.md` (delete)
- `docs/history/prompts/exec/2026-11-22-learn-counter-shasum-directory-argument.md` (delete)
- `docs/history/prompts/exec/2026-11-22-rearm-on-touch-live-bound-skip.md` (delete)
- `docs/history/prompts/exec/2026-11-24-lessons-corpus-drift-nine-row-amendment.md` (delete)
- `docs/history/prompts/exec/2026-11-28-done-landing-removes-landed-run-worktree.md` (delete)
- `docs/history/prompts/exec/2026-11-27-stale-consumer-pointer-repair.md` (conditional delete only if its remaining origin `docs/history/backlog/2026-11-20-agent-runtime-layout-retired-receiving-code-review-consumer.md` is closed or has declared plan coverage on `HEAD`; otherwise retain)

- [x] Re-verify on disk against `HEAD` and `git log` that every work-carrying `Origins:` backlog file of each of the six listed `docs/history/prompts/exec/*.md` entries is absent from `docs/history/backlog/` (closed by prior plan archive or decline sweep) and check `docs/history/prompts/exec/2026-11-27-stale-consumer-pointer-repair.md` under declared plan coverage only (excluding incidental prose mentions such as this plan itself): if `docs/history/backlog/2026-11-20-agent-runtime-layout-retired-receiving-code-review-consumer.md` remains live without declared plan coverage on `HEAD`, retain the 7th entry; if it is closed or declared-covered on `HEAD`, include it in the prune set per updated duty `(b)` [class: REPOSITORY_TEST]
- [x] Delete the verified orphaned files under `docs/history/prompts/exec/` with `git rm` (the six listed above, plus `2026-11-27-stale-consumer-pointer-repair.md` only if checkbox 1 confirmed its remaining origin closed or declared-covered on `HEAD`), leaving `docs/history/backlog/2026-11-24-answered-question-dispatch-restoration.md` untouched [class: IMPLEMENTATION_REQUIRED]
- [x] Run every command in `## Validation Commands` and confirm exit 0 with net non-test harness line delta `<= 0` (`cause_check.py lean-check`), net operative byte delta `<= 0` on `agents/skills/maintenance/decisions.md`, and `check_investigate_entries.py --log docs/history/prompts/exec/` reporting 0 violations [class: REPOSITORY_TEST]
- [x] Commit with subject matching the pruned count (e.g., `prompts: prune six orphaned exec prompt entries with closed origins` or `prompts: prune seven orphaned exec prompt entries with closed origins`) [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-orphaned-exec-prompts-unpruned-after-plan-close.md`: completed and deleted in this archive commit on 2026-12-02 (`agents/skills/maintenance/decisions.md:42` updated with declared plan coverage pruning and 6 verified orphaned files deleted under `docs/history/prompts/exec/`).
