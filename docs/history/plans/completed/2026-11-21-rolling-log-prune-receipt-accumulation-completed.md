# Plan: rolling-log prune receipt relocation to per-log receipt ledgers

Backlog origin: docs/history/backlog/2026-11-19-rolling-log-prune-receipt-accumulation.md (deleted at this plan's completion pass; disposition below)
Authoring claim: 2026-11-19-rolling-log-prune-receipt-accumulation.md (session sess_2218f376-ecbb-4214-a616-845ab149dfea)
Driving force: efficiency
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-rolling-log-prune-receipt-accumulation-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list; a series in which no round carries a source-plan identity resolves to its highest rN lexically)
Execution budget: 2h total, largest task 1h
Executed: yes (e8dcb26ac)

## Terms

- Rolling log: one of `docs/history/backlog/PLAN-PROMPTS.md` and `docs/history/backlog/EXEC-PROMPTS.md`, the tracked ready-prompt logs whose Standing rules blocks own the shared write contract.
- Receipt line: one `PLAN-PROMPTS-PRUNE:` / `EXEC-PROMPTS-PRUNE:` line (the Standing rules' Prune-rule receipt forms, including the in-commit `landing`-token form) that witnesses a removed entry.
- Receipt ledger: the per-log append-only file beside each rolling log, `docs/history/backlog/PLAN-PROMPTS-receipts.md` and `docs/history/backlog/EXEC-PROMPTS-receipts.md`, holding receipt lines; the receipt home of record after this plan (new receipts append here, never into the log body). Distinct from the checker's existing "ledger receipt" vocabulary, which names the in-log receipt region and the in-commit receipt form (`LEDGER_RECEIPT_LINE_RE`, the "log ledger receipt" label); the file receipt ledger is the sibling FILE, and Task 2 must not wire it into the in-log grammar seams by name match (r1-F7).
- Retention window: 0 days for in-log receipts (the value the origin row requires the plan to pin): every in-log receipt relocates at the log's next write, and new receipts never enter the log. Basis: the r1 panel measured 85 receipts (109381 bytes) landing on 2026-11-20 alone, so any nonzero in-log window re-crosses the 262144-byte cap on the next burst night (r1-F1).
- In-log receipt region: the receipt lines today's rolling logs carry; emptied by the initial migration (Task 3).
- Migration duty: the Standing-rules duty a rolling-log-writing session performs during a log write: relocate every in-log receipt (the 0-day window: no age computation) to that log's receipt ledger in the same write.
- Prune audit: `python3 scripts/check_prompt_log_origins.py --prune-audit` and the sibling receipt-repair and collateral-discovery modes of the same checker.
- Receipt-loss class: the prune audit's refusal class that flags a receipt line removed without its witness surviving (the landing closeout's flagged class per the Standing rules' Prune rule).
- Write boundary rule: the Standing rules block's contract for primary rolling-log writes (primary done lock, ref-bound captured-tree transaction, expected post-edit blob pin).

## Why

The receipt append duty keeps every historical landing receipt inside the rolling log files. `docs/history/backlog/EXEC-PROMPTS.md` measured 326538 bytes at authoring time, past the 262144-byte tool-output hard cap, and five window sessions paid oversize re-reads (largest single read 309.8KB). The receipts are the prune audit's durable witnesses, so their existence cannot change; only their location can.

## Gist & Examples

TLDR: Receipts move out of the rolling logs into one append-only receipt ledger per log (new receipts write straight to the ledger), and the prune audit resolves and guards receipts in both files, so the logs stop growing past the tool-output caps (efficiency).

**Before (today):** a landing appends its `EXEC-PROMPTS-PRUNE:` receipt line into `docs/history/backlog/EXEC-PROMPTS.md` and it stays there forever. Each receipt is small but none ever leaves, so the log only grows: the exec log crossed the 262144-byte tool-output cap, and a session that reads the log pays an oversize advisory, then a second turn re-reading at a narrower range. Five sessions in one 24-hour window paid that tax.

**After (this plan):** the same landing writes its receipt into the log's receipt ledger, `docs/history/backlog/EXEC-PROMPTS-receipts.md`, instead of the log body, and the log carries no receipt lines from then on. The initial migration moves every existing receipt into the ledgers byte-identically in one commit; the prune audit resolves each removal witness and guards receipt deletions from the ledgers, and a full read of the log fits the tool cap again.

**Edge cases:** every in-log receipt relocates regardless of age (the retention window is 0 days for in-log receipts; a receipt whose introducing commit is unresolvable relocates the same way). A receipt whose witness is a landing commit digest (the ad-hoc-superseded class) relocates byte-identically like any other receipt line. A migration edit that removes receipt lines from a log in the same change that appends them to the ledger must not trip the receipt-loss class: the receipts resolve from the ledger in the same change, and Task 2's fixtures pin that. After relocation, a receipt deleted from its ledger home without its witness surviving trips the receipt-loss class exactly as an in-log deletion did today (r1-F2). The receipt-repair mode restores a receipt into the receipt ledger (the receipt home), never into the log.

## Outcome

One plain sentence: prune receipts keep their durability and audit role while the rolling logs' receipt regions stop growing without bound.

- Landing receipts continue to be written at landing time, now into that log's receipt ledger; the prune audit resolves each removal witness from the ledger and from any legacy in-log receipts until they relocate.
- Both rolling logs carry no receipt lines after the initial migration; `EXEC-PROMPTS.md` reads under the 262144-byte tool-output cap (the r1 measurement prices the win: only 20588 receipt bytes were older than 14 days while 109381 bytes landed on 2026-11-20 alone, so keeping any in-log tail would re-cross the cap on the next burst night).
- Historical receipts stay machine-checkable after relocation: the initial migration moves them in one commit, byte-identical, and the audit keeps resolving and guarding them.

Gate delta: no gate, fence, refusal class, validator, lock, or schema field is added or removed. The prune audit's receipt surfaces gain the per-log receipt ledger file as an input: witness resolution and the receipt-deletion detection classes (the receipt-loss `RECEIPT-LINE-REMOVED-WITHOUT-WITNESS` class, the pending scan, the collateral-receipt arm) consult both sources, so relocated receipts stay guarded; without that extension the r1 panel's probe witnessed a ledger-home receipt deletion auditing as pass (the r1 staging record is the witness), and the same change removes the unbounded in-log receipt accumulation, the net checked-surface decrease that pays the input growth. The receipt-loss refusal semantics keep their vocabulary unchanged. The rolling-log transaction in `scripts/done_run.sh` admits each log's sibling receipt ledger beside its log in the declared staged set: a false-positive removal (the guard refused the legitimate same-write ledger bytes the migration duty must stage; r1-F3's probe is the witness), not a new gate. The Standing rules amendment adds prose duty text on existing log writes; no blocking review-layer duty is added.

Follow-up disposition: the oversize-advisory known-red classification on `docs/history/backlog/2026-11-10-known-red-gates-retriage-tax.md` is expected to retire once `EXEC-PROMPTS.md` fits the cap again. This plan does not edit that row; the disposition rides the execution run's report, and a later monitor pass re-derives the log sizes from disk before retiring that classification.

## Assumptions

- assume one receipt ledger per rolling log (two files, not one combined ledger); basis: the origin row's suggested direction names the per-log receipts file as the smallest arm, and the checker's receipt grammar is already scoped per rolling log, so a combined ledger would add a log key to every line and complicate the sibling-log no-cross-witness rule (simpler-design comparison recorded 2026-11-21 from `docs/history/backlog/2026-11-19-rolling-log-prune-receipt-accumulation.md`).
- assume the prune audit reads the sibling receipt ledger by convention (the ledger path derived from the log path), not through a new `-ledger` CLI operand; basis: existing callers pass log paths, and a derived sibling path keeps every existing audit invocation and the landing closeout's audit calls unchanged (the origin row offers both shapes; simpler-design comparison recorded 2026-11-21).
- assume receipts append to the receipt ledger at landing time (the write path moves); basis: the r1 panel's measurement over the real tree reverses the authoring-time comparison: 85 receipts (109381 bytes) landed on 2026-11-20 alone and only 20588 receipt bytes were older than 14 days, so every nonzero in-log retention window re-crosses the 262144-byte cap on the next burst night, and the origin row's Expected names full relocation to the dedicated ledger as its first acceptable shape (simpler-design comparison updated 2026-11-21 at fold r1-F1).
- assume the retention window is pinned at 0 days for in-log receipts: every in-log receipt relocates at the log's next write and relocation needs no age computation; basis: the same burst measurement (this is the parameter the origin row requires the plan to pin; the value is forced by the witnessed burst rate).
- assume the migration duty is performed by sessions already performing primary rolling-log writes under the Standing rules block; basis: no new duty owner, schedule surface, or gate is added, matching the origin row's machinery admission line (no new gate; the relocation extends an existing checker's inputs in the same change).
- assume the Standing rules amendment lands in `docs/history/backlog/PLAN-PROMPTS.md`'s shared Standing rules block; basis: the r1 panel verified EXEC-PROMPTS.md carries no Standing rules block of its own and its receipt vocabulary paragraph references the logs' shared rules without naming a file (r1-F6), and the block's own preamble places it outside every entry range as the contract's canonical home (the r2 panel corrected the overstated naming premise, r2-F5).

Decision points requiring a grill: none remain.

## Standing constraints

- Every edit this plan makes to a rolling log or its receipt ledger passes the Write boundary rule shape its route requires: the initial migration (Task 3) is composed on the authoring branch as a landing rider commit (the branch-rider shape the existing landing prune riders use, isolated under the merge-lock guard), while a recurring migration in the primary checkout stages each log beside its sibling receipt ledger through the Write boundary rule's ref-bound transaction, whose declared staged set Task 2 extends to admit the ledger paths (r1-F3: today's guard refuses them).
- No entry-body format change; the freeze rule is untouched (origin row scope arm 4 and the entry prompt).
- The prune audit must keep resolving historical receipts after the migration (origin row requirement); no fixture or caller may rely on a receipt existing in the log file specifically once it has relocated to the ledger.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the prune audit resolves each removal receipt from the ledger (and from any legacy in-log receipts until they relocate); the receipt-loss class still refuses when a receipt resolves from neither source and when a receipt line is removed from its ledger home without its witness surviving (no loosening).
- performance: after the initial migration, `wc -c` over `docs/history/backlog/EXEC-PROMPTS.md` reads under the 262144-byte tool-output cap; the audit's added ledger read is one small sequential file read.
- maintainability: one receipt-line grammar with one home (the ledger) beside a decaying legacy in-log region, the contract named in the shared Standing rules block, fixtures covering both sources.

**Done when:**
- The checker suite and the runner transaction suites pass including the new receipt-ledger fixtures and the repaired Standing-rules block-span walker (both sources resolve; receipt-loss still fires on a neither-source removal and on an unwitnessed ledger-home deletion; repair targets the receipt home; the rolling-log declared set admits the sibling ledger in both enforcing guards).
- `python3 scripts/check_prompt_log_origins.py --prune-audit --base <merge-base>` exits 0 over the post-migration logs with historical receipts resolving from the ledgers.
- Both logs carry no in-log receipt lines after the migration; both ledgers carry the relocated receipts byte-identically; the migration landed in one commit.
- The shared Standing rules block names both receipt ledgers, the 0-day relocation rule, the receipt home for new receipts, and the extended owned staged set.

**Ship when:**
- none (repository-internal change; no deployed, cross-team, or human-owned condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/check_prompt_log_origins.py` (Task 2)
- `scripts/done_run.sh` (Task 2)

**Tests:**
- `scripts/test_check_prompt_log_origins.py` (Task 2)
- `scripts/test_done_run_wrapper_commit.py` (Task 2)

**Documentation/rules and data files:**
- `docs/history/backlog/PLAN-PROMPTS.md` (Task 1)
- `docs/history/backlog/PLAN-PROMPTS.md` (Task 3)
- `docs/history/backlog/EXEC-PROMPTS.md` (Task 3)
- `docs/history/backlog/PLAN-PROMPTS-receipts.md` (Task 1) *(new)*
- `docs/history/backlog/PLAN-PROMPTS-receipts.md` (Task 3)
- `docs/history/backlog/EXEC-PROMPTS-receipts.md` (Task 1) *(new)*
- `docs/history/backlog/EXEC-PROMPTS-receipts.md` (Task 3)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/development_lessons.md`; reason: no lessons-corpus change belongs to this relocation.
- The rolling logs' entry bodies and the freeze rule; reason: origin scope arm 4 forbids entry-format change and the entry prompt forbids touching the freeze rule.
- `docs/history/backlog/2026-11-10-known-red-gates-retriage-tax.md`; reason: the known-red retirement is the declared follow-up disposition, not this plan's edit.

## Validation Commands

Validation preamble (authoring-time record, per the plans skill's rule 29; recorded 2026-11-21, authoring worktree bytes):

- Em-dash touched scan over the plan bytes: pass (0 findings, rc 0; fixer full mode reported 0 substitutions, preserve-tasks mode pass on every later edit).
- Public-hygiene scan: `=== PASS (public hygiene) ===`, final `OUTCOME: pass`.
- Readiness pre-round: first run failed on classification tags (three commit items and one bare Run-expect item); fixed by wip fix-edits (commits 189b17a01, f1c41702d, 240ada428), then FILES-COVERAGE malformed-ownership warnings fixed by splitting multi-task annotations into per-task `(Task N)` bullets; final pre-round run: structural checks clean, final `OUTCOME: pass` (review record not consulted).
- Rule 19 RED-today evidence (executed at authoring against the current tree): command 3 fails today (EXEC-PROMPTS.md measured 326538 bytes, over the 262144 cap; flips GREEN when Task 3 lands); command 4's two Standing-rules pins each fail today (flips GREEN when Task 1 lands); command 1 and command 2 pass today and are regression guards over existing behavior.
- Rule 22 mechanical audit: `bash -n` over the Validation Commands block passes; the plan pins no literal validation spans against prescribed task text, so the audit reduces to the syntax check.
- r2 fold correction (2026-11-21): the rule-19 row above originally claimed command 1 and command 2 green-today; the r2 panel falsified the command 1 claim by execution (1 failed, 125 passed: `TestPromptLogStandingRulesPreamble::test_label_set_in_preamble_block`, a stale block-span walker false-failing the real wrapped Standing-rules bullets on main; the only delta since main cannot reach the preamble block). Command 1 is RED today on that named pre-existing failure and flips GREEN when Task 2's walker repair lands; command 2 and command 5 were verified green by the r2 panel's execution (12/12 heading counts, audit clean); command 6's pinned pytest form collected zero tests from the class-style suite ("no tests ran", r2-F1) and was replaced with the unittest discovery forms, the second selector reaching the pair-carrying rolling-log guard family (r2-F4). Commands 3 and 4 stand RED today as recorded above.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1

# 1. Checker suite including the new receipt-ledger fixtures (focused suite; this repo is focused-never-full).
#    RED today on one pre-existing failure (r2-F1): TestPromptLogStandingRulesPreamble::test_label_set_in_preamble_block
#    fails on the real committed log because the suite's block-span walker ends at the first wrapped Standing-rules
#    continuation line (a stale walker, false-failing the real block shape); Task 2 repairs the walker, and this
#    command flips GREEN when Task 2 lands. The only delta since main (the entry-keyed Frozen line) cannot reach
#    the preamble block, so the failure is main's, not this plan's.
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_check_prompt_log_origins.py -q || { echo "checker suite failed"; exit 1; }

# 2. Prune audit over the current bytes (read-only; base is the landing merge-base resolved at run time)
BASE="$(git merge-base main HEAD)" && python3 scripts/check_prompt_log_origins.py --prune-audit --base "$BASE" || { echo "prune audit failed"; exit 1; }

# 3. Size bound after the migration: EXEC log reads under the tool-output cap (fail-closed; authoring measurement
#    326538 bytes over the cap at 2026-11-21, main 1fabe8465; the r1 panel measured 20588 receipt bytes older than
#    14 days and 109381 bytes landing on 2026-11-20 alone, which is why Task 3 moves every receipt, not a bounded
#    tail; a post-migration over-cap read is a real failure)
test "$(wc -c < docs/history/backlog/EXEC-PROMPTS.md)" -lt 262144 || { echo "EXEC-PROMPTS.md still over the 262144-byte cap"; exit 1; }

# 4. The shared Standing rules block names both receipt ledgers, the 0-day relocation rule, and the receipt home
#    (EXEC-PROMPTS.md carries no Standing rules block of its own, r1-F6; fail-closed)
grep -q "PLAN-PROMPTS-receipts.md" docs/history/backlog/PLAN-PROMPTS.md || { echo "Standing rules missing the PLAN receipt ledger"; exit 1; }
grep -q "EXEC-PROMPTS-receipts.md" docs/history/backlog/PLAN-PROMPTS.md || { echo "Standing rules missing the EXEC receipt ledger"; exit 1; }
grep -q "0 days" docs/history/backlog/PLAN-PROMPTS.md || { echo "Standing rules missing the 0-day relocation rule"; exit 1; }

# 5. No entry-body format change: each log's level-2 heading count matches its merge-base count (fail-closed,
#    both logs; receipts are non-heading lines, so the migration must not move this count)
BASE="$(git merge-base main HEAD)"
for LOG in docs/history/backlog/PLAN-PROMPTS.md docs/history/backlog/EXEC-PROMPTS.md; do
  B="$(git show "$BASE:$LOG" | grep -c '^## ')" || B=0
  C="$(grep -c '^## ' "$LOG")" || C=0
  test "$B" -eq "$C" || { echo "entry-heading count changed for $LOG: $B -> $C"; exit 1; }
done

# 6. Runner transaction suites cover the extended declared set (unittest discovery forms: class-style suites
#    collect zero tests under pytest, r2-F1; the second selector reaches the pair-carrying rolling-log guard
#    family DoneRunRollingLogRefBoundCommitTest in the wrapper suite, r2-F4)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m unittest discover -s scripts -p "test_done_run_wrapper_commit.py" || { echo "runner commit-mode suite failed"; exit 1; }
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m unittest discover -s scripts -p "test_done_run_wrapper.py" || { echo "runner wrapper suite failed"; exit 1; }
```

### Task 1: Receipt-ledger home and shared Standing rules amendment

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/backlog/PLAN-PROMPTS-receipts.md` *(new)*
- `docs/history/backlog/EXEC-PROMPTS-receipts.md` *(new)*
- `docs/history/backlog/PLAN-PROMPTS.md`

- [x] Create each log's receipt ledger beside its log with a fixed short header naming the file as that log's receipt ledger (append-only, one receipt line per line, byte grammar identical to the in-log receipt form) [class: IMPLEMENTATION_REQUIRED]
- [x] Amend the shared Standing rules block in `docs/history/backlog/PLAN-PROMPTS.md` (the contract's canonical home; EXEC-PROMPTS.md carries no Standing rules block of its own, r1-F6/r2-F5) so the Prune rule names both per-log receipt ledgers as the receipt home of record: from this change a landing appends its receipt line to the removed entry's log's receipt ledger, never the log body [class: IMPLEMENTATION_REQUIRED]
- [x] The same amendment relocates any in-log receipt line (a pre-amendment rider or manual write) to that log's ledger at the log's next write: the retention window for in-log receipts is 0 days, relocation needs no age computation, and relocation appends the receipt byte-identically to the ledger and removes it from the log in the same write [class: IMPLEMENTATION_REQUIRED]
- [x] The amendment states that the Write boundary rule's owned staged set for a rolling-log write includes that log's sibling receipt ledger (admitting the same-write relocation on the primary route, r1-F3), that the prune audit consults both files for witness resolution and receipt-deletion detection (r1-F2), and that entry bodies and the freeze rule are untouched [class: IMPLEMENTATION_REQUIRED]
- [x] Witness: given the amended shared Standing rules block, expects it to name both ledger files, the 0-day relocation rule, the ledger as the receipt home for new receipts, and the extended owned staged set; given a new landing receipt, expects the amended Prune rule to direct it to the receipt ledger, never the log body [class: REPOSITORY_TEST]
- [x] Commit: `feat: name per-log receipt ledgers as the rolling logs' receipt home` (backfilled 2026-11-21, archive-correction exception) [class: IMPLEMENTATION_REQUIRED]

### Task 2: Prune-audit and rolling-log transaction resolve and guard receipts in the receipt ledgers

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/check_prompt_log_origins.py`
- `scripts/done_run.sh`
- `scripts/test_check_prompt_log_origins.py`
- `scripts/test_done_run_wrapper_commit.py`

Primary class anchors:
- `RECEIPT_LINE_RE` in `scripts/check_prompt_log_origins.py`
- `receipt_compare_slug` in `scripts/check_prompt_log_origins.py`
- `LEDGER_RECEIPT_LINE_RE` in `scripts/check_prompt_log_origins.py`

- [x] Run -> expect RED: the receipt-resolution surface over a fixture whose removal receipt lives only in the log's sibling receipt ledger fails to resolve the witness today (the ledger file is not an audit input), with the failing check selected at execution from repository evidence [class: REPOSITORY_TEST]
- [x] Extend the audit's receipt discovery to read the log's sibling receipt ledger beside the log file: a receipt line in either source resolves the removal witness; the ledger path derives from the log path by convention (no new CLI operand); receipt discovery for the prune-audit, repair, and tip-recognition modes consults both sources [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the audit's receipt-deletion detection to the ledger source: the receipt-loss class (`RECEIPT-LINE-REMOVED-WITHOUT-WITNESS`), the pending index/worktree receipt scan, and the collateral-receipt arm consult receipt lines in both sources, so a receipt removed from its ledger home without its witness surviving refuses exactly as an in-log removal did (r1-F2); the receipt-without-removal arm's scoping consults both sources under the same rule (r2-F3) [class: IMPLEMENTATION_REQUIRED]
- [x] Repair the suite's Standing-rules block-span walker so wrapped Standing-rules bullets parse to the block's true end: today the walker ends at the first wrapped continuation line and false-fails the real committed log's label-set test (`TestPromptLogStandingRulesPreamble::test_label_set_in_preamble_block`, red on main, r2-F1); the block ends at a receipt line, an entry heading, or an equivalent terminator, never at a continuation line [class: IMPLEMENTATION_REQUIRED]
- [x] Extend `scripts/done_run.sh`'s primary rolling-log transaction's declared staged set to admit each log's sibling receipt ledger beside its log in BOTH guards that enforce it: the stage-path admission check (r1-F3) and the pre-stage residue guard with its foreign staged-path enumeration (today scoped to the two log pathspecs only, r2-F2), with test coverage in the runner's test files [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect GREEN [class: REPOSITORY_TEST]
- [x] Witness: given an entry removal whose receipt exists only in the per-log receipt ledger, expects the prune audit to resolve the witness and pass; given a receipt resolvable from neither the log nor the ledger, expects the existing receipt-loss refusal unchanged (safety witness: the audit does not loosen) [class: REPOSITORY_TEST]
- [x] Witness: given the receipt-repair mode over a relocated receipt, expects the restored line to land in the receipt ledger (the receipt home), not the log [class: REPOSITORY_TEST]
- [x] Witness: given a migration edit that removes receipt lines from a log in the same change that appends them to the ledger, expects the receipt-loss class not to fire; given a receipt deleted from its ledger home without its witness surviving, expects the receipt-loss refusal [class: REPOSITORY_TEST]
- [x] Witness: given a primary rolling-log transaction staging a log beside its sibling receipt ledger, expects the declared-set guard to admit both paths; given a staged path outside the four admitted paths (two logs, two ledgers), expects the guard's refusal unchanged (safety witness: the declared-set fence does not widen past the sibling ledgers) [class: REPOSITORY_TEST]
- [x] Witness: given a pre-existing staged delta on a sibling receipt-ledger path when a rolling-log transaction starts, expects the pre-stage residue refusal naming the Write boundary rule's remedy route, never a silent ride-along into the commit (r2-F2) [class: REPOSITORY_TEST]
- [x] Witness: given the real committed rolling log's wrapped Standing-rules bullets, expects the repaired block-span walker to span the whole block so the preamble label-set test passes over the real bytes (r2-F1) [class: REPOSITORY_TEST]
- [x] Extend the receipt-reading fixture families (the prune-audit receipt-loss class, the repair mode, the collateral-receipt arm, the headless-body detector) so both sources are covered [class: REPOSITORY_TEST]
- [x] Commit: `feat: prune audit and rolling-log transaction resolve and guard receipts in the receipt ledgers` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Initial receipt migration (one commit, both logs)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/backlog/PLAN-PROMPTS.md`
- `docs/history/backlog/EXEC-PROMPTS.md`
- `docs/history/backlog/PLAN-PROMPTS-receipts.md`
- `docs/history/backlog/EXEC-PROMPTS-receipts.md`

- [x] Run -> expect GREEN (characterization: the prune audit over the pre-migration logs passes with every in-log receipt resolving today, captured before the move) [class: REPOSITORY_TEST]
- [x] Relocate every in-log receipt line from both logs into their per-log receipt ledgers (the 0-day window: age plays no part; a receipt whose introducing commit is unresolvable relocates the same way), byte-identical lines, in one commit composed on the authoring branch as a landing rider; the recurring primary-checkout route for later migrations stages each log beside its ledger through the Write boundary rule's extended declared set [class: IMPLEMENTATION_REQUIRED]
- [x] Witness: given the post-migration logs, expects each log to carry no in-log receipt lines, each ledger to carry the relocated receipts byte-identically, and `wc -c` over `docs/history/backlog/EXEC-PROMPTS.md` to read under the 262144-byte tool-output cap [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: the prune audit over the post-migration bytes passes with every historical receipt resolving from the ledgers [class: REPOSITORY_TEST]
- [x] Commit: `feat: migrate rolling-log receipts to the per-log receipt ledgers` [class: IMPLEMENTATION_REQUIRED]


## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-19-rolling-log-prune-receipt-accumulation.md` (the origin row): covered by this plan's execution, landed 81e15c422 (Executed: yes (e8dcb26ac)); deleted in this completion pass per the covered-row rule. Residual polish from the review loop lives in `docs/history/backlog/2026-11-21-receipt-ledger-follow-ups.md` (items 1-27, open).

## Backfill completion record (explicitly marked, 2026-11-21)

Task 1's commit checklist box was left unchecked in the archived bytes. The work it records is contemporaneous and verified from the corpus: the receipt ledgers exist at `docs/history/backlog/PLAN-PROMPTS-receipts.md` and `docs/history/backlog/EXEC-PROMPTS-receipts.md` (created by the execution landing of 2026-11-21), the shared Standing rules block in `docs/history/backlog/PLAN-PROMPTS.md` carries the receipt-ledger amendment (the ledgers as the receipt home of record, the 0-day in-log relocation window, and the extended owned staged set), and the plan header's execution flip records the run that landed them. This record substitutes that evidence for the missing contemporaneous checkbox tick, per the plans skill's archive-correction exception. No plan body text outside this record and the marked checkbox changed.
