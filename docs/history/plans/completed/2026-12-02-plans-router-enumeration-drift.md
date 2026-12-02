# Plan: Complete the plans Phase 0 router summary and add a module-edit summary re-check rule

Backlog origin: docs/history/backlog/2026-11-26-plans-dispatch-enumerates-removed-freeze-procedure.md
Driving force: code-quality
Surface: agents/skills/plans/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-01-plans-router-enumeration-drift.md
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-plans-router-enumeration-drift-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (9e7bde3114d06a408683db5a28bc24df1ca40bbc)

## Terms

- dispatch entry: one bullet under `## Module dispatch (the router contract)` in `agents/skills/plans/SKILL.md` that names and summarizes a module.
- `Executed:`: the plan header field showing whether execution landed (`no` while open; `yes (<recorded tip>)` after landing).
- Gate delta: the `## Outcome` summary line stating net changes to checks, gates, or duty sentences and their approval.
- hard gate: the `**Hard gate:**` paragraph in `agents/skills/plans/phase-0-placement.md:29` requiring fail-closed stand-down on placement setup failure.
- load-on-dispatch: the contract in `agents/skills/plans/SKILL.md:57` loading only the router plus the module named by the consuming step.
- Machinery admission protocol: the `AGENTS.md` rule requiring an external incident or answered question witness plus review metadata for new duties.
- module: a per-concern Markdown file beside `agents/skills/plans/SKILL.md`, such as `agents/skills/plans/phase-0-placement.md`.
- Phase 0 entry: line 59 (`Authoring placement setup (Phase 0)`) of `agents/skills/plans/SKILL.md`, summarizing `agents/skills/plans/phase-0-placement.md`.
- Question-file closeout: the `agents/skills/plans/plan-lifecycle.md:10-11` archive step that prunes `for:`, appends disposition, and moves machinery-approval questions to `answered/`.
- router: `agents/skills/plans/SKILL.md`, which dispatches authoring sessions to per-concern modules.
- router contract: line 57 under `## Module dispatch (the router contract)` in `agents/skills/plans/SKILL.md`, defining how modules and dispatch entries work.
- write-target keying rule: Step 0.3 in `agents/skills/plans/phase-0-placement.md:25-27`, binding plan writes and skill-gate markers to the placement root.

## Why

The Phase 0 entry in `agents/skills/plans/SKILL.md:59` omits two load-bearing items from `agents/skills/plans/phase-0-placement.md`. It omits the write-target keying rule (Step 0.3) and the placement hard gate. Router summaries are edited by hand without a re-check when a module changes. That drift has recurred across edits. Completing the Phase 0 entry and adding one re-check sentence in the router contract closes both gaps.

## Gist & Examples

TLDR: Complete `agents/skills/plans/SKILL.md:59` with the write-target keying rule and hard gate. Add one re-check sentence in `agents/skills/plans/SKILL.md:57` for module edits (code-quality).

Before:
- `agents/skills/plans/SKILL.md:57` defines load-on-dispatch with no duty to re-check a dispatch entry after module edits.
- `agents/skills/plans/SKILL.md:59` lists five Phase 0 items: affinity hold, branch claim, referral placement, setup with branch choice, and checkpoint rule. It omits Step 0.3 (write-target keying rule) and the hard gate.

After:
- `agents/skills/plans/SKILL.md:57` adds one plain sentence (`<= 20` words). It requires every module content edit to re-check that module's router summary.
- `agents/skills/plans/SKILL.md:59` adds one plain sentence (`It also holds the write-target keying rule and the placement hard gate.`). All seven Phase 0 items then appear in the router.

Edge cases:
- No rule text from `agents/skills/plans/phase-0-placement.md` is copied into the router. The Phase 0 entry stays a short summary pointer.
- Lines 1-56, line 58, and lines 60-68 remain byte-identical.
- Admission metadata (witness path, commit hash, review date) stays in this plan and the landing commit, never in skill text.

## Outcome

Authoring sessions reading `agents/skills/plans/SKILL.md` see every Phase 0 concern before loading `agents/skills/plans/phase-0-placement.md`. Future module edits carry an explicit duty to keep router summaries current.

- Line 57 of `agents/skills/plans/SKILL.md` requires every module content edit to re-check that module's router summary.
- Line 59 of `agents/skills/plans/SKILL.md` names both the write-target keying rule and the placement hard gate.
- Only lines 57 and 59 change (`68` lines total, `0` net lines). The file stays under its `25,247`-byte cap with `0 over 20 words, 0 over 25 words`.

Gate delta: adds one operator-approved duty sentence to `agents/skills/plans/SKILL.md:57` with no new blocking script or validator. Witness: `docs/history/questions/2026-12-01-plans-router-enumeration-drift.md` (`answer: "ok"`, commit `1f7f62eed`). Expected catch frequency: every edit to a module under `agents/skills/plans/`. False-positive cost: zero (prose re-check duty). Review date: `2027-03-02`. Net growth is operator-approved under the Machinery admission protocol.

## Assumptions

- **Operator decision (base `89026a409`):** `docs/history/questions/2026-12-01-plans-router-enumeration-drift.md` holds `answer: "ok"` (commit `1f7f62eed`). That approves Option 1: complete the Phase 0 summary and add a module-edit summary re-check sentence.
- **Origin row history (base `89026a409`):** `docs/history/backlog/2026-11-26-plans-dispatch-enumerates-removed-freeze-procedure.md` (`seen: 37`; current `seen` on `agents/skills/plans/SKILL.md` is `43`) cited an earlier completed plan (`docs/history/plans/completed/2026-11-24-run-placement-must-honor-project-policy.md`). That plan recorded this drift as non-blocking finding F3. Its `plan:` front matter re-binds to this plan at landing.
- **Module inventory (base `89026a409`):** `agents/skills/plans/phase-0-placement.md` (35 lines) holds seven items. The first four are the affinity hold (line 3), `plan/<slug>` claim (line 9), referral placement (line 11), and placement setup with branch choice (lines 13-23). The rest are Step 0.3 write-target keying (lines 25-27), the hard gate (line 29), and Step 0.4 checkpointing (lines 31-35). Line 59 currently omits Step 0.3 and the hard gate.
- **Baseline checks (base `89026a409`):** `agents/skills/plans/SKILL.md` has 68 lines, 17,979 bytes (cap `25,247` at `scripts/skill_text_budget_caps.json:58`), and `196 sentences, 0 over 20 words, 0 over 25 words`. Repo-wide `rg` over `scripts/` found zero test assertions pinning lines 57 or 59.
- **Overlap check (base `89026a409`):** no open plan or peer worktree edits `agents/skills/plans/SKILL.md`.

Decision points requiring a grill: none remain.

## Standing constraints

- Edit only lines 57 and 59 of `agents/skills/plans/SKILL.md`. Keep lines 1-56, 58, and 60-68 byte-identical, and leave `agents/skills/plans/phase-0-placement.md` unchanged.
- Preserve every existing rule in lines 57 and 59. Keep load-on-dispatch, no full pre-split load, no restated rules, all five Phase 0 items, and the `worktree-first.md` pointer.
- Keep `68` total lines (`0` net lines) and `0 over 20 words, 0 over 25 words` under `scripts/check_sentence_length.py`.
- Keep admission metadata (witness path, commit hash, `2027-03-02`) out of operative skill text. Record it only in this plan and the landing commit.
- Keep zero em dashes (`check-no-em-dash.sh`), clean `scan-public-hygiene.sh`, and exit 0 on `skill_text_budget.py --check`.
- Wrap every agent-initiated Python command in `scripts/py_guard.sh`.

## Documentation Impact Assessment

- Only `agents/skills/plans/SKILL.md` (lines 57 and 59) changes.
- `agents/skills/plans/phase-0-placement.md` already carries Step 0.3 and the hard gate and needs no edit.
- No skill name, path, catalog entry, or CLI flag changes, so `README.md` and `projects/.ai-playbook/agent-runtime-layout.md` stay unchanged.

## Evaluation Criteria

**Quality dimensions:**
- Router contract completeness: line 57 adds one plain sentence (`<= 20` words) requiring every module edit to re-check its router summary.
- Phase 0 summary completeness: line 59 names both the write-target keying rule and the placement hard gate without restating rules.
- Non-regression and plain English: other lines stay byte-identical; total lines stay `68`; `check_sentence_length.py` prints `0 over 20 words, 0 over 25 words`. All hygiene and budget gates pass with zero leaked admission metadata.

**Done when:**
- Lines 57 and 59 of `agents/skills/plans/SKILL.md` carry both additions and preserve all existing clauses.
- Every command in `## Validation Commands` exits 0 on the post-edit tree.

**Ship when:**
- Class: `none` (routine repository merge); owner: executing agent. Closure: squash-landed on `main` via `scripts/land_squash.sh` with archived plan (`Executed: yes`) and deleted origin backlog row. Question-file closeout prunes `for:` to `[]`, appends `## Disposition of question file`, and moves `docs/history/questions/2026-12-01-plans-router-enumeration-drift.md` to `docs/history/questions/answered/`.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/SKILL.md` (Task 1; lines 57 and 59 only)

**Tests:**
- none (no test file asserts substrings of `agents/skills/plans/SKILL.md` lines 57 or 59)

**Plan-related extension:** implementation and review may change files not listed above. A finding is in scope when causally related to this plan. That covers completing a task, fixing a regression, closing implied wiring or docs, or resolving a contract contradiction. Drop weak links as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/phase-0-placement.md`; already defines Step 0.3 and the hard gate with no contradiction
- `agents/skills/plans/SKILL.md` lines 1-56, 58, and 60-68; outside this plan's scope
- `docs/history/backlog/2026-11-26-plans-dispatch-enumerates-removed-freeze-procedure.md` and `docs/history/questions/2026-12-01-plans-router-enumeration-drift.md`; handled by landing riders and Question-file closeout, not task edits

## Validation Commands

```bash
set -euo pipefail
BASE="$(git merge-base main HEAD)"
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/plans/SKILL.md
bash scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
csl_out="$(scripts/py_guard.sh python3 scripts/check_sentence_length.py agents/skills/plans/SKILL.md)"
printf '%s\n' "$csl_out"
printf '%s\n' "$csl_out" | grep -qF "0 over 20 words, 0 over 25 words" || { echo "FAIL: sentence over 20 words"; exit 1; }
scripts/py_guard.sh python3 -c '
import pathlib, re, subprocess
rel = "agents/skills/plans/SKILL.md"
base = subprocess.check_output(["git", "merge-base", "main", "HEAD"], text=True).strip()
old_text = subprocess.check_output(["git", "show", f"{base}:{rel}"], text=True)
new_text = pathlib.Path(rel).read_text(encoding="utf-8")
old_lines = old_text.splitlines()
new_lines = new_text.splitlines()
assert len(new_lines) == len(old_lines), f"line count changed: {len(old_lines)} -> {len(new_lines)}"
for idx, (a, b) in enumerate(zip(old_lines, new_lines), 1):
    if idx not in (57, 59):
        assert a == b, f"unexpected change on line {idx}"
l57 = new_lines[56]
l59 = new_lines[58]
for needle in [
    "per-concern modules",
    "load-on-dispatch",
    "Never load the full pre-split body",
    "No rule is restated here",
]:
    assert needle in l57, f"missing required clause token in line 57: {needle}"
assert re.search(r"re-?check[^.]{0,60}summary", l57, re.IGNORECASE), "line 57 missing module-edit summary re-check rule"
assert re.search(r"module[^.]{0,60}edit|edit[^.]{0,60}module", l57, re.IGNORECASE), "line 57 missing module-edit trigger for summary re-check"
for needle in [
    "agents/skills/plans/phase-0-placement.md",
    "agent-type affinity",
    "plan/<slug>",
    "active-plan referral",
    "persisted-primary branch-choice",
    "authoring checkpoint",
    "worktree_policy",
    "agents/skills/execute-plan/worktree-first.md",
    "write-target",
    "hard gate",
]:
    assert needle in l59, f"missing required clause token in line 59: {needle}"
for forbidden in ["2027-03-02", "1f7f62eed", "2026-12-01-plans-router-enumeration-drift"]:
    assert forbidden not in l57 and forbidden not in l59, f"admission metadata leaked into skill text: {forbidden}"
delta = len(new_text.encode("utf-8")) - len(old_text.encode("utf-8"))
print(f"VERIFIED: lines 57 and 59 updated, 0 line delta, byte delta +{delta}")
'
```

## Tasks

### Task 1: Update the plans router contract and Phase 0 dispatch summary in agents/skills/plans/SKILL.md

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/plans/SKILL.md`

- [x] RED: confirm `agents/skills/plans/SKILL.md:57` lacks the re-check rule, line 59 omits `write-target` and `hard gate`, and the inline verifier fails with `AssertionError` [class: REPOSITORY_TEST]
- [x] GREEN: add one plain sentence (`<= 20` words) to line 57 requiring module edits to re-check their router summary. Add `It also holds the write-target keying rule and the placement hard gate.` to line 59. Keep all other lines unchanged, `68` total lines, `0` sentences over 20 words, zero em dashes, and zero leaked admission metadata [class: IMPLEMENTATION_REQUIRED]
- [x] Run every command in `## Validation Commands` and confirm exit 0 [class: REPOSITORY_TEST]
- [x] Commit: `plans: complete Phase 0 router summary and add module-edit re-check rule` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-26-plans-dispatch-enumerates-removed-freeze-procedure.md`: completed by Task 1 and deleted in this archive pass (2026-12-03).

## Disposition of question file

- Resolution: `operator`
- Question file: `docs/history/questions/2026-12-01-plans-router-enumeration-drift.md` moved to `docs/history/questions/answered/2026-12-01-plans-router-enumeration-drift.md` (machinery-approval witness; `for:` pruned to `[]`).
- Operator answer: "ok" (commit `1f7f62eed`).
- Deciding commit: `1d2b06148` (Task 1 implementation; checkbox commit `9e7bde311`, 2026-12-03).
