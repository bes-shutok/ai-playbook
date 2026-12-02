# Plan: Bind investigate corpus and current-session invocation scopes

Backlog origin: docs/history/backlog/2026-11-27-investigate-no-anchor-invocation.md
Prompt entry (design input): docs/history/prompts/plan/2026-12-02-investigate-session-scope.md
Driving force: code-quality + simplicity
Surface: agents/skills/investigate/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/investigate/SKILL.md:10, agents/skills/investigate/SKILL.md:12, agents/skills/investigate/SKILL.md:25
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-investigate-session-scope-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (1b9e9de90d17415767bf77451fd8fa8e913cc520)

## Terms

- anchored invocation: an `investigate` run that receives one or more specific backlog item paths and runs Stages 0 through 4 for those items.
- Boundary paragraph: line 12 of `agents/skills/investigate/SKILL.md` (`**Boundary:**`), which states where `investigate` stops and how requests enter anchored versus session-scoped runs.
- Corpus-level invocation paragraph: line 10 of `agents/skills/investigate/SKILL.md` (`**Corpus-level invocation:**`), which governs backlog-wide Stage 0 roster sweeps.
- current-session request: an explicit request to investigate the current session (for example, "investigate the current session") that names no specific backlog item path.
- eligible backlog row: a top-level file under `docs/history/backlog/` whose `worth` is `yes` or `later`, not stale, and not already covered by an existing prompt entry or open plan.
- full-corpus request: an explicit request to sweep the whole open backlog (including maintenance's full-corpus dry-exit conversion).
- learn workflow: the `learn` skill (`agents/skills/learn/SKILL.md`), whose Step 1.8 and Step 1.9 capture new backlog rows or substantively update existing backlog rows from a session.
- prompt entry: a routed Markdown file emitted by `investigate` Stage 4 under `docs/history/prompts/plan/` (plan-worthy) or `docs/history/prompts/exec/` (ad-hoc-able).

## Why

When a user asks to investigate the current session without naming a backlog file, `agents/skills/investigate/SKILL.md` offers only anchored work and a corpus-wide sweep. That ambiguity forces the caller to either sweep unrelated backlog items or stop by undocumented judgment. Binding the Corpus-level invocation paragraph to explicit backlog-wide or full-corpus requests and defining the current-session request rule in the Boundary paragraph closes the gap using the existing `learn` capture and anchored paths, with zero added machinery.

## Gist & Examples

TLDR: bind `investigate` corpus sweeps to explicit backlog-wide or full-corpus requests and scope explicit current-session requests to eligible `learn`-captured or updated rows, closing the unanchored-invocation ambiguity (code-quality + simplicity).

Before: `**Corpus-level invocation:**` (`agents/skills/investigate/SKILL.md:10`) states no request guard, and `**Boundary:**` (line 12) defines no current-session request rule. On 2026-11-27 (zero new rows captured) and 2026-12-02 (one existing row updated with a recurrence witness), asking to investigate the current session mapped to neither documented path, leaving a risk of routing unrelated open backlog items.

After: `**Corpus-level invocation:**` opens with `runs only on an explicit backlog-wide or full-corpus request.`, keeping the Stage 0 roster, urgency-ordered bounded units, repository-truth coverage, fresh-census resume, and redaction rules intact. `**Boundary:**` keeps the autonomous prompt-entry routing contract and adds one sentence: `An explicit current-session request anchors only on eligible backlog rows captured or substantively updated from that session by \`learn\`; if none exist, report no eligible session item and finish without routing anything.`

Edge cases: an explicitly named backlog item keeps anchored Stages 0 through 4 unchanged; an explicitly requested corpus pass or maintenance dry-exit full-corpus conversion still runs the Stage 0 corpus workflow unchanged; a current-session request where `learn` created a fresh row or substantively updated an existing row with new evidence runs anchored investigation on those rows only; a current-session request with zero eligible captured or updated rows reports that outcome and finishes without entering Stage 0 or emitting unrelated entries; `learn` Step 1.9's automatic anchored invocation (`agents/skills/investigate/SKILL.md:83` and `agents/skills/learn/SKILL.md:66`) stays unchanged and consistent.

## Outcome

Explicit current-session `investigate` requests route only eligible backlog rows captured or substantively updated from that session by `learn`, and never fall back to a whole-backlog sweep.

- `agents/skills/investigate/SKILL.md` line 10 restricts corpus-level sweeps to explicit backlog-wide or full-corpus requests while keeping all Stage 0 census and redaction semantics intact.
- `agents/skills/investigate/SKILL.md` line 12 defines the explicit current-session request rule: anchor on eligible rows captured or substantively updated from that session by `learn`, or report no eligible session item and finish without routing anything.
- Net non-test harness line delta and net operative byte delta stay at or below zero, with no new section, script, validator, transcript scanner, or ledger.

Gate delta: none added; narrows the existing Corpus-level invocation paragraph to explicit backlog-wide or full-corpus requests and clarifies the existing Boundary paragraph for explicit current-session requests. No new refusal class, hard gate, fence, protocol layer, schema field, or blocking review-layer step is introduced.

## Assumptions

- `agents/skills/investigate/SKILL.md:83` (`### With learn skill`) and `agents/skills/learn/SKILL.md:66` (`### With investigate skill`) describe `learn` Step 1.9's automatic anchored invocation and contain no contradiction with the Boundary paragraph's current-session request wording; basis: verified on disk at `HEAD` (`103b17958`).
- `agents/skills/investigate/SKILL.md:80` (`### With maintenance skill`) explicitly names `full-corpus` for dry-exit conversion ("select one eligible uncovered full-corpus group under Stage 0/1"), so binding Corpus-level invocation to "an explicit backlog-wide or full-corpus request" preserves maintenance dry-exit conversion; basis: verified on disk at `HEAD` (`103b17958`).
- No script or test suite pins exact substrings of `agents/skills/investigate/SKILL.md` lines 10 or 12; basis: repo-wide `rg` over `scripts/` found only `scripts/skill_text_budget_caps.json:48` (cap 22203 bytes; file currently 20382 bytes) and `scripts/test_check_investigate_entries.py` (which uses the file path only as a sample citation).
- Shared-seam adjudication: zero open plans exist under `docs/history/plans/` at authoring time, and no live peer branch or worktree claims `agents/skills/investigate/SKILL.md` (verified via `ls docs/history/plans/*.md` and `git worktree list`), so no shared-seam overlap exists.
- The current-session clause references `learn` (rather than only Step 1.9) so sessions in the playbook repository itself (Step 1.8 skills-corpus capture) and consumer repositories (Step 1.9 project issue capture) both qualify without contradiction.

Decision points requiring a grill: none remain.

## Standing constraints

- Net non-test harness line delta (`scripts/cause_check.py lean-check`) and net operative byte delta on `agents/skills/investigate/SKILL.md` must each be `<= 0`, and `scripts/skill_text_budget.py --check` must exit 0.
- Zero em-dashes (U+2014) in added lines (`bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base main HEAD)"`) and `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh` must exit 0.
- Edit only lines 10 and 12 of `agents/skills/investigate/SKILL.md` (do not add a new section, script, validator, transcript reader, or record); leave `agents/skills/learn/SKILL.md` untouched unless a live contradiction is found during execution.
- All Python validation runs wrap in `scripts/py_guard.sh`.

## Evaluation Criteria

**Quality dimensions:**
- Scope clarity: `agents/skills/investigate/SKILL.md` cleanly separates anchored named-item requests, explicit backlog-wide or full-corpus requests, and explicit current-session requests, with zero ambiguity on the empty-capture case.
- Compatibility: explicitly named items, explicit corpus passes, maintenance's anchored and full-corpus dry-exit calls, and `learn` Step 1.9's automatic anchored invocation keep their existing semantics without contradiction.
- Lean budget: net non-test line delta `<= 0`, net operative byte delta `<= 0`, and zero blocking breaches from `scripts/skill_text_budget.py --check`.

**Done when:**
- `agents/skills/investigate/SKILL.md` line 10 binds `**Corpus-level invocation:**` to explicit backlog-wide or full-corpus requests while keeping Stage 0 roster, urgency-ordered one-group units, repository-truth coverage, fresh-census resume, and redaction intact.
- `agents/skills/investigate/SKILL.md` line 12 keeps the autonomous prompt-entry routing rules in `**Boundary:**` and adds the explicit current-session request rule (anchor only on eligible backlog rows captured or substantively updated from that session by `learn`; if none exist, report no eligible session item and finish without routing anything).
- Both `agents/skills/investigate/SKILL.md:83` and `agents/skills/learn/SKILL.md:66` are verified consistent with the updated Boundary wording.
- Four-scenario replay (explicitly named item, explicitly requested corpus pass, current session with fresh and deduplicated `learn` capture, and current session with no eligible capture) traces cleanly with zero unrelated entries on the empty-capture case and unchanged Stage 0 workflow on the explicit corpus case.
- All commands in `## Validation Commands` pass with exit 0.

**Ship when:**
- Routine repository-only merge completion (class: `none`); owner: executing agent; closure condition: squash-landed on `main` via `scripts/land_squash.sh` with archived plan and deleted origin backlog row; evidence source: Task 1 validation outputs and landed commit hash.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/investigate/SKILL.md` (Task 1)

**Tests:**
- `scripts/test_check_investigate_entries.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/learn/SKILL.md`; Step 1.9 automatic anchored invocation at line 66 is already consistent with the Boundary wording
- `agents/skills/maintenance/SKILL.md`; maintenance's full-corpus dry-exit wording already matches `explicit backlog-wide or full-corpus request`
- `scripts/check_investigate_entries.py`; no entry-format or checker rule changes

## Validation Commands

```bash
# Pre-commit working-tree checks (run at Task 1 Run -> expect GREEN):
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base main HEAD)"
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_investigate_entries.py -q
scripts/py_guard.sh python3 -c '
import pathlib, subprocess
rel = "agents/skills/investigate/SKILL.md"
base = subprocess.check_output(["git", "merge-base", "main", "HEAD"], text=True).strip()
old_bytes = subprocess.check_output(["git", "show", f"{base}:{rel}"])
new_bytes = pathlib.Path(rel).read_bytes()
byte_delta = len(new_bytes) - len(old_bytes)
assert byte_delta <= 0, f"net operative byte delta {byte_delta} > 0"
lines = new_bytes.decode("utf-8").splitlines()
corpus = next(l for l in lines if l.startswith("**Corpus-level invocation:**"))
boundary = next(l for l in lines if l.startswith("**Boundary:**"))
assert "explicit backlog-wide or full-corpus request" in corpus
assert "Stage 0 supplies the roster" in corpus
assert "explicit current-session request" in boundary
assert "captured or substantively updated from that session by `learn`" in boundary
assert "report no eligible session item and finish without routing anything" in boundary
print("VERIFIED: byte_delta=", byte_delta)
'

# Post-commit check (run after Task 1 Commit: because lean-check diffs committed refs):
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-12-02-investigate-session-scope.md
```

### Task 1: Replace Corpus-level invocation and Boundary wording in investigate SKILL.md

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/investigate/SKILL.md`

- [x] `**Corpus-level invocation:**` (line 10) and `**Boundary:**` (line 12) in `agents/skills/investigate/SKILL.md` deliver explicit scope separation: given an explicit backlog-wide or full-corpus request, corpus-level Stage 0 sweeps run unchanged; given an explicit current-session request, `investigate` anchors only on eligible backlog rows captured or substantively updated from that session by `learn`, and if none exist reports no eligible session item and finishes without routing anything [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an explicit current-session request when `learn` captured or updated zero eligible rows, expects zero Stage 0 corpus fallback and zero unrelated prompt entries routed [class: REPOSITORY_TEST]
- [x] Run -> expect RED: verify on `HEAD` before editing that `agents/skills/investigate/SKILL.md` lacks both `explicit backlog-wide or full-corpus request` on line 10 and `explicit current-session request` on line 12 [class: REPOSITORY_TEST]
- [x] Write minimal replacement on lines 10 and 12 of `agents/skills/investigate/SKILL.md`, keeping net line delta `<= 0` and net operative byte delta `<= 0`, and verify consistency with `agents/skills/investigate/SKILL.md:83` and `agents/skills/learn/SKILL.md:66` [class: IMPLEMENTATION_REQUIRED]
- [x] Replay all four scenarios (explicitly named item, explicitly requested corpus pass, current session with fresh and deduplicated `learn` capture, and current session with no eligible capture) against the updated prose [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: run the pre-commit working-tree checks in `## Validation Commands` and confirm exit 0 with `byte_delta <= 0` [class: REPOSITORY_TEST]
- [x] Commit: `investigate: bind corpus sweep and current-session request scopes` [class: IMPLEMENTATION_REQUIRED]
- [x] Run post-commit lean check: `scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-12-02-investigate-session-scope.md` and confirm exit 0 [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-27-investigate-no-anchor-invocation.md`: completed and deleted on 2026-12-02; implemented on `agents/skills/investigate/SKILL.md` lines 10 and 12 (verified by Phase 3 code review `.ai-playbook/reviews/2026-12-02-investigate-session-scope-code-review-r1.md`, 0 findings).

## Disposition of question file

- Resolution: lean (no question file; zero added machinery, net harness non-test lines <= 0).
