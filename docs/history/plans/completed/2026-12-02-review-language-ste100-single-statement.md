# Plan: Bind review text to ASD-STE100 in the canonical writing contract

Design input: docs/history/prompts/plan/2026-12-02-review-language-ste100-single-statement.md
Backlog origins (scope of record):
- docs/history/backlog/2026-12-02-review-language-contract-names-globish-not-ste100.md
- docs/history/backlog/2026-11-28-review-record-word-rule.md
Driving force: code-quality
Surface: projects/.ai-playbook/agent_workflow_guidelines.md, agents/skills/doing-code-review/SKILL.md, agents/skills/review-staging/SKILL.md, agents/skills/review-plan/SKILL.md, agents/skills/receiving-review/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: projects/.ai-playbook/agent_workflow_guidelines.md:714, projects/.ai-playbook/agent_workflow_guidelines.md:726, agents/skills/doing-code-review/SKILL.md:361, docs/AGENTS.md:68
Lean claim: no machinery; harness non-test line delta <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-review-language-ste100-single-statement-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (4ef54906e)

## Terms

- **Canonical writing contract:** section 45.10 of `projects/.ai-playbook/agent_workflow_guidelines.md`. It defines writing priorities and the per-surface table for human-facing text, and wins over skills on conflict.
- **Globish:** the name in section 45.10 priority 3 for short, common English words readable by non-native speakers.
- **Hard rule:** the "Clear technical English" bullet in `docs/AGENTS.md` (line 68). It names ASD-STE100 Simplified Technical English, Issue 9 as the authority for authored English prose.
- **Review Scope:** the plan section declaring explicit must-fix paths, plan-related extension rules, and out-of-scope paths.
- **Review text:** staged review records, posted review comments and replies, and chat summaries of a review.
- **Skill-text budget:** `scripts/skill_text_budget.py`, which enforces the blocking `100,000`-byte single-read ceiling and advisory per-file ratchet caps (`scripts/skill_text_budget_caps.json`).

## Why

The hard rule in `docs/AGENTS.md:68` requires ASD-STE100 for reviews "when it applies". Review skills either point to `agent_workflow_guidelines.md` §45.10 (which names only plain Globish at priority 3 and overrides skills on conflict) or omit a contract pointer for staged records and thread replies. In a 2026-12-02 company pull-request review, an agent using `doing-code-review` wrote idiomatic review prose ("Any one of these would pin the premise cheaply") and needed repeated operator corrections. Extending the `PR/review comment` row in §45.10 and aligning the review-skill pointers closes both origin backlog items at one canonical home.

## Gist & Examples

TLDR: extend the `PR/review comment` row in `projects/.ai-playbook/agent_workflow_guidelines.md` §45.10 to require ASD-STE100 per `docs/AGENTS.md` for all review text with no "when it applies" exception. Align the §45.10 intro/worked pair and add or widen concise §45.10 pointers in `doing-code-review`, `review-staging`, `review-plan`, and `receiving-review`, netting 0 lines and `-163` bytes on `agents/` (`-26` bytes across all five files).

**Before (today):** `projects/.ai-playbook/agent_workflow_guidelines.md` §45.10 names plain Globish at priority 3 and never mentions ASD-STE100 on the `PR/review comment` row (`line 726`), while its anchored worked pair (`line 746`) uses idiomatic `"does not read as"` and a 21-word sentence. `doing-code-review/SKILL.md:361` routes only `Comment prose` to §45.10. `review-staging/SKILL.md:79`, `review-plan/SKILL.md:76`, and `receiving-review/SKILL.md:343` carry no §45.10 pointer.

**After (this plan):** The `PR/review comment` row (`line 726`) requires ASD-STE100 per `docs/AGENTS.md` ("Clear technical English") for all review text (staged records, posted comments, review chat summaries) with no "when it applies" exception, superseding priority 3 for review text. Line `708` trims redundant heading repetition and splits a 34-word sentence; line `746` aligns its `After:` example with ASD-STE100. `doing-code-review/SKILL.md:361` widens to `Review text`, and `review-staging/SKILL.md:79`, `review-plan/SKILL.md:76,80`, and `receiving-review/SKILL.md:343` add concise §45.10 pointers while preserving all existing normative guards and contract pins.

**Witness and surface replays (measured before authoring):**
- **Witness sentence rejection (`"Any one of these would pin the premise cheaply"`):** the updated `PR/review comment` row binds all review text unconditionally to ASD-STE100 per `docs/AGENTS.md` (`Apply always with no "when it applies" exception; supersedes priority 3 for review text.`). Under `docs/AGENTS.md:68` (`Use approved words only when they preserve meaning`), idiomatic `pin`, unapproved `premise`, and idiomatic `cheaply` fail ASD-STE100 and are rejected in favor of plain wording (for example: "Any one of these checks confirms the claim with low effort").
- **Posted comment replay:** `doing-code-review/SKILL.md:361` (`posted comments`) and `receiving-review/SKILL.md:343` (`Follow agent_workflow_guidelines.md §45.10 (PR/review comment row)`) route posted comments and thread replies to the `PR/review comment` row, so ASD-STE100 applies unconditionally.
- **Staged review record replay:** `review-staging/SKILL.md:79`, `review-plan/SKILL.md:76`, and `doing-code-review/SKILL.md:361` (`staged records`) route staged records to the `PR/review comment` row, so ASD-STE100 applies unconditionally.
- **Chat summary of a review replay:** `doing-code-review/SKILL.md:361` (`chat summaries`) and line `726` (`review chat summaries`) bind review chat summaries to ASD-STE100 unconditionally.
- **Slack and Jira non-regression replay:** Priority 3 (`Use plain Globish...`), `Slack-like message`, and `Jira item` rows in §45.10 stay byte-identical. Line `726` scopes its priority-3 override strictly `for review text`, so Slack messages and Jira items still follow priority 3 only.
- **`docs/AGENTS.md` conflict check:** `docs/AGENTS.md:68` already names ASD-STE100 for reviews. Removing `"when it applies"` inside §45.10's `PR/review comment` row leaves zero conflict with `docs/AGENTS.md:68`, so `docs/AGENTS.md` stays unchanged.

**Edge cases:** `review-confluence-doc/SKILL.md` (already points to §45.10 at line 12 and `review-staging` at line 18) and `review-loop/SKILL.md` (already delegates to `doing-code-review` at line 62 and `review-staging` at line 77) stay untouched. Preserved guards and pins: `review-staging/SKILL.md:79` Comment-vs-Analysis content partition (`code, contract, or behavior only`; `finding IDs, follow-up tickets, and triage history` in Analysis), `review-plan/SKILL.md:80` Summary pin (`a Summary (recording checked direct consumer sources and each decisive witness expected failure)` from completed plan `2026-12-02-plan-review-boundary-evidence.md`), and `receiving-review/SKILL.md:343` meta-commentary and status-label guards (`ticket, PR, task, or internal-session meta-commentary`, `inventing a status label`).

## Outcome

One authoritative rule in `agent_workflow_guidelines.md` §45.10 binds all review text to ASD-STE100 with zero opt-out, and every review skill reaches that rule directly or via delegation.

- All review text (staged records, posted comments, review chat summaries) uses ASD-STE100 per `docs/AGENTS.md:68` via the `PR/review comment` row in §45.10, and the anchored worked pair (`line 746`) models the same standard.
- Priority 3, Slack messages, Jira items, and non-review Confluence comments (`Atlassian (Confluence) comment` row) stay unchanged; Confluence review records produced by `review-confluence-doc` reach ASD-STE100 through `review-staging`.
- `doing-code-review`, `review-staging`, `review-plan`, and `receiving-review` route review text to §45.10 with 0 net lines and `-163` net bytes across `agents/` (`-26` net bytes across all five edited files).

Gate delta: none; adds zero gates, scripts, validators, ledgers, receipts, refusal classes, or schema fields. Edits three existing lines in `projects/.ai-playbook/agent_workflow_guidelines.md` (`+0` lines, `+137` bytes) and five existing prose lines across four skills under `agents/skills/` (`+0` lines, `-163` bytes; five-file net `-26` bytes).

## Assumptions

- Six-skill audit verified on disk (HEAD `f0353daea`):
  - `agents/skills/doing-code-review/SKILL.md:361` points to §45.10 for `Comment prose` only -> widen to `Review text (staged records, posted comments, chat summaries)` (`-17` bytes, `0` lines).
  - `agents/skills/review-staging/SKILL.md:79` has no §45.10 pointer -> add pointer while keeping the Comment-vs-Analysis content partition (`-10` bytes, `0` lines).
  - `agents/skills/review-plan/SKILL.md:76,80` has no direct §45.10 pointer -> add pointer at line 76 and trim duplicated `review-staging` boilerplate at line 80 while keeping the Summary pin from completed plan `2026-12-02-plan-review-boundary-evidence.md` intact (`-70` bytes, `0` lines).
  - `agents/skills/receiving-review/SKILL.md:343` (`## Source Thread Replies`) has no §45.10 pointer (line 452 covers backlog draft rows only) -> add pointer while splitting the 39-word sentence and preserving `ticket, PR, task, or internal-session meta-commentary` and `inventing a status label` (`-66` bytes, `0` lines).
  - `agents/skills/review-confluence-doc/SKILL.md` already points to §45.10 (`line 12`) and `review-staging` (`line 18`) -> no edit needed.
  - `agents/skills/review-loop/SKILL.md` already delegates to `doing-code-review` (`line 62`) and `review-staging` (`line 77`) -> no edit needed.
- Shared-seam overlap adjudication at authoring (HEAD `f0353daea`): the single open plan (`docs/history/plans/2026-12-02-investigate-session-scope.md`) targets `agents/skills/investigate/SKILL.md`; active peer branches target unrelated surfaces with zero overlap against these five files.
- Measured line, byte, Skill-text budget, and sentence-length baselines at authoring (HEAD `f0353daea`; blocking `SINGLE_READ_CEILING = 100,000` bytes in `scripts/skill_text_budget.py`, advisory per-file caps in `scripts/skill_text_budget_caps.json`):
  - `projects/.ai-playbook/agent_workflow_guidelines.md`: 1155 lines / 105,676 bytes (outside `agents/skills/` budget set; simulated post-edit 1155 lines / 105,813 bytes, `+0` lines / `+137` bytes; `check_sentence_length.py`: `217->214` over 20, `142->140` over 25; line 708 `[15, 9, 10, 20]`, line 726 cell `[8, 17, 14]`, line 746 `After:` `[8, 11, 11]`).
  - `agents/skills/doing-code-review/SKILL.md`: 785 lines / 87,093 bytes (cap 100,000; simulated 785 lines / 87,076 bytes, `+0` lines / `-17` bytes; `check_sentence_length.py`: `191->191` over 20, `127->127` over 25; line 361 `[18]`).
  - `agents/skills/review-staging/SKILL.md`: 114 lines / 5,874 bytes (cap 14,066; simulated 114 lines / 5,864 bytes, `+0` lines / `-10` bytes; `check_sentence_length.py`: `3->2` over 20, `1->1` over 25; line 79 `[8, 10, 8, 13]`).
  - `agents/skills/review-plan/SKILL.md`: 133 lines / 11,552 bytes (cap 18,997; simulated 133 lines / 11,482 bytes, `+0` lines / `-70` bytes; `check_sentence_length.py`: `18->17` over 20, `13->12` over 25; line 76 `[17]`, line 80 `[3, 17, 11]`).
  - `agents/skills/receiving-review/SKILL.md`: 573 lines / 62,555 bytes (cap 72,627; simulated 573 lines / 62,489 bytes, `+0` lines / `-66` bytes; `check_sentence_length.py`: `158->157` over 20, `110->109` over 25; line 343 `[9, 14, 8, 8, 9]`).

Decision points requiring a grill: none remain.

## Standing constraints

- Zero new scripts, validators, gates, ledgers, receipts, refusal classes, or schema fields.
- Net harness non-test line delta <= 0 per touched file and across `agents/` (`0` net lines, `-163` net bytes across `agents/`; `-26` net bytes across all five files).
- Leave §45.10 Priority 3 (`Use plain Globish...`), all non-review table rows (`Slack-like message`, `Jira item`, `Atlassian (Confluence) comment`, `Plans, RFCs, contracts`, `Code comment`), and `docs/AGENTS.md` byte-identical.
- Preserve every existing contract test pin in `scripts/test_harness_policy_contract.py`, `scripts/test_linked_sync_instruction_contract.py`, `scripts/test_plain_english_rule_lines.py`, `agents/skills/review-staging/SKILL.md:79` (Comment-vs-Analysis content partition), `agents/skills/review-plan/SKILL.md:80` (Summary pin), and `agents/skills/receiving-review/SKILL.md:343` (`ticket, PR, task, or internal-session meta-commentary`, `inventing a status label`).
- Every edited prose line (`708`, `361`, `79`, `76`, `80`, `343`), the table cell at line `726`, and the `After:` example at line `746` stay <= 20 words per sentence under `scripts/check_sentence_length.py`, with zero em dashes and clean public hygiene.

## Evaluation Criteria

**Quality dimensions:**
- Single-statement authority: `projects/.ai-playbook/agent_workflow_guidelines.md` §45.10's `PR/review comment` row (`line 726`) binds all review text unconditionally to ASD-STE100 per `docs/AGENTS.md` with no "when it applies" exception, line `746` models the same rule, and Priority 3 plus non-review rows stay unchanged.
- Complete review-skill reach: every one of the six review skills links directly to §45.10 (`doing-code-review`, `review-staging`, `review-plan`, `receiving-review`, `review-confluence-doc`) or delegates through linked skills (`review-loop` via `doing-code-review` and `review-staging`).
- Lean text and sentence-length discipline: net line delta is `0` on every touched file (`-163` bytes on `agents/`, `-26` bytes across all five files), all edited prose lines plus line `726`'s table cell and line `746`'s `After:` example stay <= 20 words per sentence, all focused contract suites pass, Skill-text budget is green, zero em dashes, and public hygiene is green.

**Done when:**
- All eight verbatim replacements across the five target files in Task 1 are applied with no other lines changed.
- Every command in Validation Commands exits 0 on the post-edit tree.

**Ship when:**
- none (`class: none`); evidence owner: execution run validation log; closure condition: landed commit on `main` with all Done-when checks passing and two-stage backlog lifecycle disposal complete per `agents/skills/plans/plan-lifecycle.md`:
  - At **plan landing**: replace the stale `plan: none yet (batch 2 of the plain-English rewrite owns agents/skills/review-plan/)` front-matter line on `docs/history/backlog/2026-11-28-review-record-word-rule.md` with `plan: docs/history/plans/2026-12-02-review-language-ste100-single-statement.md`, add the same `plan:` line to `docs/history/backlog/2026-12-02-review-language-contract-names-globish-not-ste100.md`, and delete `docs/history/prompts/plan/2026-12-02-review-language-ste100-single-statement.md`.
  - At **execution completion**: delete both backlog origin files (`docs/history/backlog/2026-12-02-review-language-contract-names-globish-not-ste100.md` and `docs/history/backlog/2026-11-28-review-record-word-rule.md`) and archive this plan with `Executed: yes` and `## Disposition of migrated backlog items`.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `projects/.ai-playbook/agent_workflow_guidelines.md` (Task 1; lines 708, 726, and 746 only)
- `agents/skills/doing-code-review/SKILL.md` (Task 1; line 361 only)
- `agents/skills/review-staging/SKILL.md` (Task 1; line 79 only)
- `agents/skills/review-plan/SKILL.md` (Task 1; lines 76 and 80 only)
- `agents/skills/receiving-review/SKILL.md` (Task 1; line 343 only)

**Tests:**
- `scripts/test_harness_policy_contract.py` (review-only)
- `scripts/test_linked_sync_instruction_contract.py` (review-only)
- `scripts/test_plain_english_rule_lines.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/AGENTS.md`; replay confirmed zero conflict with line 68 ("Clear technical English").
- `agents/skills/review-confluence-doc/SKILL.md` and `agents/skills/review-loop/SKILL.md`; both already route to §45.10 or `doing-code-review`/`review-staging`.
- `docs/history/backlog/2026-11-28-chat-reply-word-rule.md` and `docs/history/backlog/2026-11-28-maintenance-report-word-rule.md`; distinct non-review surfaces explicitly excluded by the prompt entry.
- `docs/history/backlog/2026-12-02-review-language-contract-names-globish-not-ste100.md`, `docs/history/backlog/2026-11-28-review-record-word-rule.md`, and `docs/history/prompts/plan/2026-12-02-review-language-ste100-single-statement.md`; handled by the two-stage plan lifecycle riders documented in `Ship when`, not Task 1 edits.

## Validation Commands

Authoring-time mechanical record (HEAD `f0353daea`, 2026-12-02, post-r1 fold):
- Baseline sizes: `agent_workflow_guidelines.md` = 1155 lines / 105,676 bytes; `doing-code-review/SKILL.md` = 785 lines / 87,093 bytes (cap 100,000); `review-staging/SKILL.md` = 114 lines / 5,874 bytes (cap 14,066); `review-plan/SKILL.md` = 133 lines / 11,552 bytes (cap 18,997); `receiving-review/SKILL.md` = 573 lines / 62,555 bytes (cap 72,627).
- Pre-edit RED run on current tree: fails at F1a (exit 1; F1a through F6 and F12 fail pre-edit; F7 through F11 and F13 through F18 pass pre-edit, except F14 which also fails pre-edit on lines 708, 79, 80, and 343).
- Simulated post-edit GREEN run on scratch copies built mechanically from Task 1's eight replacements: F1a through F11 and F14 pass; `agents/` net delta is `0` lines / `-163` bytes (`-26` bytes across all five files); `scripts/check_sentence_length.py` confirms every edited prose line (`708`, `361`, `79`, `76`, `80`, `343`), the table cell at line `726` (`[8, 17, 14]`), and the `After:` example at line `746` (`[8, 11, 11]`) are <= 20 words per sentence, with file-level reductions on `agent_workflow_guidelines.md` (`217->214` over 20, `142->140` over 25), `review-staging` (`3->2` over 20), `review-plan` (`18->17` over 20, `13->12` over 25), and `receiving-review` (`158->157` over 20, `110->109` over 25).
- Pre-round checks on this plan file: `bash scripts/check-no-em-dash.sh file docs/history/plans/2026-12-02-review-language-ste100-single-statement.md`, `bash scripts/scan-public-hygiene.sh`, and `bash scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-02-review-language-ste100-single-statement.md` all pass.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO"
AWG="projects/.ai-playbook/agent_workflow_guidelines.md"
DCR="agents/skills/doing-code-review/SKILL.md"
RST="agents/skills/review-staging/SKILL.md"
RPL="agents/skills/review-plan/SKILL.md"
RCR="agents/skills/receiving-review/SKILL.md"
# 1. Exact updated contract lines and four skill pointers present once each.
test "$(grep -cF '45.10. **Canonical writing contract.** The single shared statement of writing priorities for human-facing text. Skills point here and keep only their surface-specific rules. When a skill and this contract disagree, this contract wins. Within section 45, 45.1 through 45.9 elaborate priorities 3 through 5, and this subsection wins on intra-section conflict.' "$AWG")" -eq 1 || { echo 'F1a 45.10 intro line pin missing'; exit 1; }
test "$(grep -cF '| PR/review comment | Complete, compressed, actionable; suggestion tone (worked pair below). All review text (staged records, posted comments, review chat summaries) uses ASD-STE100 per `docs/AGENTS.md` ("Clear technical English"). Apply always with no "when it applies" exception; supersedes priority 3 for review text. |' "$AWG")" -eq 1 || { echo 'F1b 45.10 PR/review comment row pin missing'; exit 1; }
test "$(grep -cF 'Review comment, before: "This is wrong, refactor the parsing so the delta semantics issue goes away." After: "The response shape can change fields between versions. Please consider formatting both values the same way before comparing them. Then a format-only difference does not appear as a real change."' "$AWG")" -eq 1 || { echo 'F1c 45.10 worked pair pin missing'; exit 1; }
test "$(grep -cF -- '- Review text (staged records, posted comments, chat summaries) follows `agent_workflow_guidelines.md` §45.10; other bullets here are surface rules.' "$DCR")" -eq 1 || { echo 'F2 doing-code-review pointer pin missing'; exit 1; }
test "$(grep -cF -- '- Each finding has a Comment and an Analysis. Review text follows `agent_workflow_guidelines.md` §45.10 (PR/review comment row). Keep Comment to code, contract, or behavior only. Keep finding IDs, follow-up tickets, and triage history in Analysis; never post it.' "$RST")" -eq 1 || { echo 'F3 review-staging pointer pin missing'; exit 1; }
test "$(grep -cF 'Write one plain Markdown file per round per `review-staging` and `agent_workflow_guidelines.md` §45.10 (PR/review comment row):' "$RPL")" -eq 1 || { echo 'F4 review-plan pointer pin missing'; exit 1; }
test "$(grep -cF '`<slug>` follows `review-staging`. Record Metadata, findings, and a Summary (recording checked direct consumer sources and each decisive witness expected failure). End with `Verdict: ready=yes` or `Verdict: ready=no` (`ready=yes` needs zero unresolved blocking findings).' "$RPL")" -eq 1 || { echo 'F5 review-plan Step 4 summary line pin missing'; exit 1; }
test "$(grep -cF -- '- Reviewer replies give technical answers, evidence, and current behavior. Omit ticket, PR, task, or internal-session meta-commentary unless needed to identify a code change. Omit partner-only prompts (`agent_workflow_guidelines.md` 37.4; Forbidden Responses). Follow `agent_workflow_guidelines.md` §45.10 (PR/review comment row). Use repository terms rather than inventing a status label.' "$RCR")" -eq 1 || { echo 'F6 receiving-review pointer pin missing'; exit 1; }
# 2. Priority 3, Slack/Jira rows, and preserved pins stay intact.
test "$(grep -cF '3. Use plain Globish (short common words, full sentences, readable by a non-native speaker).' "$AWG")" -eq 1 || { echo 'F7 priority 3 drifted'; exit 1; }
test "$(grep -cF '| Slack-like message | Short, outcome-first; conclusion in the first lines; no internal engineering refs unless the audience uses them (worked pair below) |' "$AWG")" -eq 1 || { echo 'F8 Slack row drifted'; exit 1; }
test "$(grep -cF '| Jira item | Compact and business-facing; respect the tracker'\''s field size limits; expand implementation terms for business readers |' "$AWG")" -eq 1 || { echo 'F9 Jira row drifted'; exit 1; }
test "$(grep -cF 'a Summary (recording checked direct consumer sources and each decisive witness expected failure)' "$RPL")" -eq 1 || { echo 'F10 review-plan summary pin drifted'; exit 1; }
test "$(grep -cF 'ticket, PR, task, or internal-session meta-commentary' "$RCR")" -eq 1 && test "$(grep -cF 'inventing a status label' "$RCR")" -eq 1 || { echo 'F11 receiving-review reply pins drifted'; exit 1; }
# 3. Lean line-count check (+3/-3 on AWG, +1/-1 on DCR/RST/RCR, +2/-2 on RPL; docs/AGENTS.md untouched).
BASE="$(git merge-base main HEAD 2>/dev/null || git merge-base origin/main HEAD)"
check_swap() {
  local f="$1" exp="$2"
  read -r a d _ <<< "$(git diff --numstat "$BASE" -- "$f")"
  test -n "$a" && test "$a" -eq "$exp" -a "$d" -eq "$exp" || { echo "F12 expected +$exp/-$exp in $f, got +${a:-0}/-${d:-0}"; exit 1; }
}
check_swap "$AWG" 3
check_swap "$DCR" 1
check_swap "$RST" 1
check_swap "$RPL" 2
check_swap "$RCR" 1
test -z "$(git diff --name-only "$BASE" -- docs/AGENTS.md)" || { echo 'F13 docs/AGENTS.md unexpectedly changed'; exit 1; }
# 4. Run check_sentence_length.py on every changed file, check prose lines (708,361,79,76,80,343),
#    check table cell 726 directly (check_sentence_length skips leading '|'), and check line 746 After: text.
bash scripts/py_guard.sh python3 - "$AWG" "$DCR" "$RST" "$RPL" "$RCR" <<'PY' || exit 1
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path("scripts").resolve()))
import check_sentence_length as csl

awg, dcr, rst, rpl, rcr = sys.argv[1:6]
prose_targets = {
    awg: {708},
    dcr: {361},
    rst: {79},
    rpl: {76, 80},
    rcr: {343},
}
res = subprocess.run(["python3", "scripts/check_sentence_length.py", awg, dcr, rst, rpl, rcr], capture_output=True, text=True)
if res.returncode == 3:
    print("F14 check_sentence_length.py tool error", res.stderr, file=sys.stderr)
    sys.exit(1)
hits = []
for line in res.stdout.splitlines():
    parts = line.split(":")
    if len(parts) >= 3 and parts[1].isdigit():
        path, lineno = parts[0], int(parts[1])
        if path in prose_targets and lineno in prose_targets[path]:
            hits.append(line)
if hits:
    print("F14 modified prose lines flagged over 20 words:\n" + "\n".join(hits), file=sys.stderr)
    sys.exit(1)
awg_lines = Path(awg).read_text(encoding="utf-8").splitlines()
cell_726 = awg_lines[725].split("|")[2].strip()
cell_726_lens = csl.sentence_lengths(cell_726)
if any(n > 20 for n in cell_726_lens):
    print(f"F14 line 726 cell exceeds 20 words: {cell_726_lens}", file=sys.stderr)
    sys.exit(1)
after_746 = awg_lines[745].split('After: "', 1)[1].rstrip('"')
after_746_lens = csl.sentence_lengths(after_746)
if any(n > 20 for n in after_746_lens):
    print(f"F14 line 746 After example exceeds 20 words: {after_746_lens}", file=sys.stderr)
    sys.exit(1)
PY
# 5. Focused contract suites and text policy gates (repo root pinned on hygiene).
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_harness_policy_contract.py scripts/test_linked_sync_instruction_contract.py scripts/test_plain_english_rule_lines.py -q || { echo 'F15 contract tests failed'; exit 1; }
bash scripts/check-no-em-dash.sh file "$AWG" "$DCR" "$RST" "$RPL" "$RCR" || { echo 'F16 em dash found'; exit 1; }
bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo 'F17 skill-text budget failed'; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash scripts/scan-public-hygiene.sh --files "$AWG" "$DCR" "$RST" "$RPL" "$RCR" || { echo 'F18 public hygiene failed'; exit 1; }
```

### Task 1: Bind review text to ASD-STE100 in §45.10 and align review-skill pointers

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `projects/.ai-playbook/agent_workflow_guidelines.md`
- `agents/skills/doing-code-review/SKILL.md`
- `agents/skills/review-staging/SKILL.md`
- `agents/skills/review-plan/SKILL.md`
- `agents/skills/receiving-review/SKILL.md`

Prescribed replacements (eight exact single-line swaps; all other lines in each file stay byte-identical):

1. In `projects/.ai-playbook/agent_workflow_guidelines.md` line 708 (`45.10. **Canonical writing contract.**`), replace:
   `45.10. **Canonical writing contract.** This subsection is the canonical writing contract: the single shared statement of writing priorities for human-facing text. Skills point here and keep only their surface-specific rules. When a skill and this contract disagree, this contract wins; within section 45, 45.1 through 45.9 remain the detailed elaboration of priorities 3 through 5, and this subsection wins on intra-section conflict.`
   with:
   `45.10. **Canonical writing contract.** The single shared statement of writing priorities for human-facing text. Skills point here and keep only their surface-specific rules. When a skill and this contract disagree, this contract wins. Within section 45, 45.1 through 45.9 elaborate priorities 3 through 5, and this subsection wins on intra-section conflict.`

2. In `projects/.ai-playbook/agent_workflow_guidelines.md` line 726 (`PR/review comment` row of section 45.10), replace:
   `| PR/review comment | Complete but compressed; suggestion tone; every finding actionable (worked pair below) |`
   with:
   `| PR/review comment | Complete, compressed, actionable; suggestion tone (worked pair below). All review text (staged records, posted comments, review chat summaries) uses ASD-STE100 per \`docs/AGENTS.md\` ("Clear technical English"). Apply always with no "when it applies" exception; supersedes priority 3 for review text. |`

3. In `projects/.ai-playbook/agent_workflow_guidelines.md` line 746 (`Review comment` worked pair), replace:
   `Review comment, before: "This is wrong, refactor the parsing so the delta semantics issue goes away." After: "The response shape here can change fields between versions. Please consider comparing values after formatting them the same way, so a formatting-only difference does not read as a real change."`
   with:
   `Review comment, before: "This is wrong, refactor the parsing so the delta semantics issue goes away." After: "The response shape can change fields between versions. Please consider formatting both values the same way before comparing them. Then a format-only difference does not appear as a real change."`

4. In `agents/skills/doing-code-review/SKILL.md` line 361 (`### 4.8 Tone Check`), replace:
   `- Comment prose follows the canonical writing contract (\`agent_workflow_guidelines.md\` §45, 45.10); the remaining bullets here are surface-specific constraints only.`
   with:
   `- Review text (staged records, posted comments, chat summaries) follows \`agent_workflow_guidelines.md\` §45.10; other bullets here are surface rules.`

5. In `agents/skills/review-staging/SKILL.md` line 79 (`## Layout` Rules), replace:
   `- Each finding has a Comment and an Analysis. The Comment is for the author: code, contract, or behavior only, in a suggestion tone, enough to act on without chat. The Analysis holds reviewer notes (other finding IDs, follow-up tickets, triage history). It is never posted.`
   with:
   `- Each finding has a Comment and an Analysis. Review text follows \`agent_workflow_guidelines.md\` §45.10 (PR/review comment row). Keep Comment to code, contract, or behavior only. Keep finding IDs, follow-up tickets, and triage history in Analysis; never post it.`

6. In `agents/skills/review-plan/SKILL.md` line 76 (`## Step 4: Write the record`), replace:
   `Write one plain Markdown file per round, per \`review-staging\`:`
   with:
   `Write one plain Markdown file per round per \`review-staging\` and \`agent_workflow_guidelines.md\` §45.10 (PR/review comment row):`

7. In `agents/skills/review-plan/SKILL.md` line 80 (`## Step 4: Write the record`), replace:
   `` `<slug>` is the plan file name without its date prefix, in lowercase. The record has Metadata, findings by severity with Comment and Analysis, a Summary (recording checked direct consumer sources and each decisive witness expected failure), and a last line `Verdict: ready=yes` or `Verdict: ready=no`. `ready=yes` needs zero unresolved blocking findings. There is no sidecar, digest, seal, or validator run. ``
   with:
   `` `<slug>` follows `review-staging`. Record Metadata, findings, and a Summary (recording checked direct consumer sources and each decisive witness expected failure). End with `Verdict: ready=yes` or `Verdict: ready=no` (`ready=yes` needs zero unresolved blocking findings). ``

8. In `agents/skills/receiving-review/SKILL.md` line 343 (`## Source Thread Replies`), replace:
   `- Reviewer replies contain the technical answer, evidence, and current behavior; omit ticket, PR, task, or internal-session meta-commentary unless needed to identify a code change, and omit partner-only questions and decision prompts (aligns with \`agent_workflow_guidelines.md\` 37.4; see "Forbidden Responses"). Keep avoiding performative agreement and gratitude (existing rules stay). Use the repository's terminology rather than inventing a status label.`
   with:
   `- Reviewer replies give technical answers, evidence, and current behavior. Omit ticket, PR, task, or internal-session meta-commentary unless needed to identify a code change. Omit partner-only prompts (\`agent_workflow_guidelines.md\` 37.4; Forbidden Responses). Follow \`agent_workflow_guidelines.md\` §45.10 (PR/review comment row). Use repository terms rather than inventing a status label.`

- [x] Run -> expect RED: run the Validation Commands block on the pre-edit tree and confirm F1a fails (exit 1) [class: REPOSITORY_TEST]
- [x] Apply all eight verbatim replacements across the five named files without changing any other line [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (witness sentence and three review surfaces): given the updated §45.10 `PR/review comment` row (`line 726`), worked pair (`line 746`), and four skill pointers, expects a reviewer checking the 2026-12-02 witness sentence ("Any one of these would pin the premise cheaply") across a posted comment, a staged review record, or a review chat summary to reject the unapproved idioms (`pin`, `premise`, `cheaply`) under ASD-STE100 per `docs/AGENTS.md:68` with no "when it applies" escape [class: REPOSITORY_TEST]
- [x] Safety and non-regression witness (non-review surfaces, preserved guards, and sentence limits): given the edited files, expects Slack messages and Jira items in §45.10 to keep priority 3 (`plain Globish`) unchanged, `docs/AGENTS.md` to stay untouched, Comment-vs-Analysis content partition (`review-staging:79`) and ticket/PR/task meta-commentary guard (`receiving-review:343`) to survive, net line delta to be `0` per file (`-163` bytes on `agents/`, `-26` bytes across all five files), all edited prose lines plus cell `726` and `After:` at `746` to stay <= 20 words per sentence, and all focused contract suites to pass [class: REPOSITORY_TEST]
- [x] Run -> expect GREEN: run the full Validation Commands block on the post-edit tree and confirm F1a through F18 exit 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs: bind review text to ASD-STE100 in writing contract and review skills` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-review-language-contract-names-globish-not-ste100.md`: deleted on 2026-12-02 upon completion of this plan.
- `docs/history/backlog/2026-11-28-review-record-word-rule.md`: deleted on 2026-12-02 upon completion of this plan.
