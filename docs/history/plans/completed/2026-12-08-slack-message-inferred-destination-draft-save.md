# Plan: Require destination confirmation before saving inferred Slack drafts

Backlog origin: docs/history/backlog/2026-12-08-slack-message-inferred-destination-draft-save.md
Driving force: code-quality
Surface: agents/skills/slack-message/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/slack-message/SKILL.md:14, agents/skills/slack-message/SKILL.md:89, 085705608
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-08-plan-review-slack-message-inferred-destination-draft-save-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (bcf803912bbebd4e354f91029968ee1e1285ccf7)

## Terms

- **User-supplied destination**: a Slack channel name, channel URL, or thread URL given directly by the user.
- **Inferred destination**: a Slack channel or thread picked from prior chat context instead of named by the user.
- **Discovered thread**: an active Slack thread found by search when the user did not supply a destination.
- **Orphan draft**: a saved Slack draft left in the wrong channel or thread that the user must delete manually.
- **Draft-save integration**: the Slack tool that saves a message to Slack Drafts without sending it.
- **Connector status**: the session's list of connected tools checked once to see whether a Slack server exists.
- **Preview fence**: the single outer fenced code block in chat containing the full postable message.
- **Lean resolution**: a cause-level fix adding no machinery and zero or fewer net non-test harness lines.
- **Missing-connector fallback**: the standing rule (`11bdff6f1`) for skipping draft-save when no Slack integration is connected.
- **Draft-revision sibling**: the open backlog item `docs/history/backlog/2026-12-08-slack-draft-revision-state.md` covering edits to saved drafts.
- **Delivery anchors**: the two sections in the Slack skill (`Core workflow` step 5 and `Saving the draft`) that guard draft-save calls.
- **Non-test harness lines**: line changes across skill files, non-test scripts, and `AGENTS.md` measured by the lean check.
- **Byte cap**: the per-file advisory ratchet size limit or the blocking single-read ceiling checked on skill files.

## Why

The Slack skill's Destination discovery rule directs searching for an active thread when no destination is given. Core workflow steps 3 to 5 never state that an inferred or discovered thread is not user-supplied. Agents then call draft-save on a guessed thread too early, leaving an orphan draft in the wrong channel.

## Gist & Examples

TLDR: tighten destination confirmation in the Slack skill with zero net line growth, preventing orphan drafts; the driving force is code-quality.

**Before:** A user asks for a Slack draft reply without naming a channel or thread URL. The agent infers an older thread from chat context and treats it as provided under Core workflow step 3. It calls draft-save immediately. The user wanted another active thread with an open question and must discard the orphan draft manually.

**After:** When the user gives a channel, channel URL, or thread URL, the agent still saves to Slack Drafts by default. It shows the preview fence too. When no destination is user-supplied, the agent searches dedicated channels and active threads for open questions. It shows the full preview fence naming the proposed channel and thread. Then it waits for confirmation before calling draft-save.

**Edge cases:**
- Inferred context thread vs discovered active thread: neither counts as user-supplied. Both wait for confirmation on the named preview fence.
- Missing Slack connector: both delivery anchors keep the missing-connector fallback (`11bdff6f1`). They check connector status once and skip draft-save. They show the full preview fence and state plainly that no draft was saved and why. They explain how to connect Slack and never claim a saved draft.
- Open draft-revision sibling: lines 131 to 133 in Saving the draft stay frozen so the draft-revision sibling applies cleanly.

## Outcome

A session asked for a Slack draft without a user-supplied channel or thread URL confirms the proposed thread before saving.

- Inferred and discovered threads never trigger automatic draft-save, stopping orphan drafts in the wrong channel.
- Explicit user-supplied channels, channel URLs, and thread URLs keep immediate draft-save by default.
- Both delivery anchors preserve the missing-connector fallback and draft-only policy invariants while reducing total file bytes with zero net line growth.

Gate delta: none

## Assumptions

- Assume the defect sits in `agents/skills/slack-message/SKILL.md` at Core workflow steps 3 to 5, Destination discovery, and Saving the draft. Basis: commit `085705608` added Destination discovery without binding it to step 4's confirmation rule. The origin backlog file names those exact sections.
- Assume the missing-connector fallback (`11bdff6f1`) stays in both delivery anchors (Core workflow step 5 and Saving the draft). Basis: completed plan `docs/history/plans/completed/2026-11-29-slack-message-no-draft-integration-fallback.md` placed it at both anchors.
- Assume the draft-revision sibling stays conflict-free by freezing lines 131 to 133. Basis: its prompt `docs/history/prompts/exec/2026-12-08-slack-draft-revision-state.md` owns only the draft-revision bullets there. This plan edits only line 127's lead paragraph in that section.
- Assume no new documentation files under `docs/` are needed. Basis: `agents/skills/slack-message/SKILL.md` is the sole owner of Slack drafting rules.
- Assume lean resolution holds without an operator question. Basis: the skill had three prior commits, which triggers the cause pass, and no other cause trigger fired. Replacing five lines with five shorter lines produces zero net non-test harness lines and no new machinery.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: Core workflow steps 3 to 5, Destination discovery, and Saving the draft agree on destination confirmation. Only a user-supplied or confirmed destination triggers draft-save. Inferred or discovered threads wait for confirmation on a named preview fence.
- Preservation: all four draft-only fragments and send-ban rules in `scripts/test_harness_policy_contract.py` remain intact. The `11bdff6f1` missing-connector fallback stays in both delivery anchors. Lines 131 to 133 remain untouched.
- Lean budget: `agents/skills/slack-message/SKILL.md` keeps zero or negative net non-test harness lines (`cause_check.py lean-check` exits 0). It stays below its byte cap (`skill_text_budget.py --check` exits 0) and does not exceed merge-base bytes. Edited lines add zero em dashes and zero sentences over 25 words.

**Done when:**
- All five prescribed line replacements land in `agents/skills/slack-message/SKILL.md` (lines 14, 15, 16, 89, and 127). Lines 131 to 133 remain untouched.
- Every check in `## Validation Commands` exits 0 on the committed execution branch.

**Ship when:**
- Class: none (repository-only skill wording update; no external release gate or operations follow-up). Evidence owner: the executing session. Closure condition: `## Validation Commands` pass on the landed commit.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/slack-message/SKILL.md` (Task 1), partially in scope: Core workflow steps 3 to 5 (lines 14 to 16). Also Destination discovery (line 89) and the Saving the draft lead (line 127). All other lines are frozen, including lines 131 to 133 owned by `docs/history/backlog/2026-12-08-slack-draft-revision-state.md`. Reject any review finding that touches frozen lines.

**Tests:**
- `scripts/test_harness_policy_contract.py` (review-only)

**Plan-related extension:** implementation and review may change unlisted files when causally related to this plan. That covers completing a plan task, fixing a regression from plan work, closing implied wiring or docs, or fixing a contract contradiction. Drop weak or speculative links as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may enter scope under plan-related extension when needed to stay aligned with this change.

**Out of scope; reject unless plan-related:**
- `docs/history/backlog/2026-12-08-slack-draft-revision-state.md` and lines 131 to 133 of `agents/skills/slack-message/SKILL.md`: separate draft-revision sibling owning draft revision state.
- `docs/AGENTS.md`: shared draft-only contract is referenced, not changed by this plan.
- Any other skill file or script: single-surface lean fix per origin scope.

## Validation Commands

Validation preamble (authoring-time baselines measured at HEAD `564499f2f`, 2026-12-08):
- Measured reservoir arithmetic (Rule 47): `agents/skills/slack-message/SKILL.md` measures `136` lines and `21,254` bytes at `564499f2f`. Its advisory per-file ratchet cap in `scripts/skill_text_budget_caps.json` is `28,050` bytes (`6,796` bytes headroom). The blocking single-read ceiling (`SINGLE_READ_CEILING`) is `100,000` bytes. The prescribed replacement measures `136` lines (`net 0`) and `21,180` bytes (`delta -74` bytes). Check 5 enforces `<=` merge-base bytes dynamically so it stays valid if the draft-revision sibling lands first.
- Baseline `scripts/plan_readiness.py --pre-round` (Rule 29): PASS (`OUTCOME: pass`, exit 0).
- Baseline `scripts/check-no-em-dash.sh file agents/skills/slack-message/SKILL.md`: PASS (exit 0).
- Baseline `scripts/scan-public-hygiene.sh`: PASS (exit 0).
- Baseline `scripts/skill_text_budget.py --check`: PASS (exit 0, 0 ceiling breaches).
- Baseline `scripts/test_harness_policy_contract.py`: PASS (9 passed).
- Baseline `scripts/check_sentence_length.py agents/skills/slack-message/SKILL.md` (Rule 48): FAIL (exit 1; `174 sentences, 59 over 20 words, 29 over 25 words`). Untouched lines fail the baseline, so no whole-file exit-0 gate is pinned. Task 1 adds zero hits on edited lines (lines 14, 15, 16, 89, 127). Whole-file counts drop to `52` over 20 and `26` over 25, and check 5 asserts `<=` merge-base over-25 count.
- Polarity simulation (Rules 19, 22, 41, 44): all ten new positive pins verified RED (`0`) on `564499f2f`. A scratch copy built by programmatic Python extraction of Task 1's five backtick replacement lines passes all ten pins at count 1. Preserved fallback, frozen-tail equality, sentence-length delta, and policy checks pass, and `bash -n` exits 0.

```bash
REPO="$(git rev-parse --show-toplevel)"
(
  cd "$REPO"
  SKILL="agents/skills/slack-message/SKILL.md"
  test -f "$SKILL" || { echo "missing $SKILL" >&2; exit 1; }
  BASE_BRANCH="$(scripts/py_guard.sh python3 scripts/facts_paths.py resolve base_branch "$REPO")"
  [ -n "$BASE_BRANCH" ] || { echo "could not resolve base_branch from facts.md" >&2; exit 1; }
  BASE_SHA="$(git merge-base "$BASE_BRANCH" HEAD)" \
    || { echo "merge-base $BASE_BRANCH HEAD failed" >&2; exit 1; }

  # 1. Exact-count positive pins for each prescribed obligation across all five edited lines
  for pin in \
    "save to **Slack Drafts** by default. Show the full preview fence too." \
    "An inferred or discovered destination is not user-supplied." \
    "When no destination is user-supplied, check related active threads for open questions." \
    "Show the full preview fence naming the proposed channel and thread." \
    "Ask the user to confirm before calling draft-save." \
    "After confirmation, or with a user-supplied destination, save to **Slack Drafts** via the **draft-save** integration only." \
    "search dedicated channels and active threads for open questions before proposing a DM." \
    "A discovered thread is not user-supplied; wait for confirmation on the named preview before draft-save." \
    "prefer one thread with separated owner sections over parallel DMs or unrelated threads." \
    "Use the **draft-save** Slack integration only for a user-supplied or confirmed destination, passing the channel ID and approved text."
  do
    CNT="$(grep -oF "$pin" "$SKILL" | wc -l | tr -d ' ')"
    [ "$CNT" -eq 1 ] || { echo "expected count 1 for pin [$pin], got $CNT" >&2; exit 1; }
  done

  # 2. Preserved missing-connector fallback (11bdff6f1) in both delivery anchors and frozen tail check
  awk '/^## Core workflow$/,/^## Showing the draft/' "$SKILL" \
    | grep -qF "If connector status lists no Slack server (check once per request), call no draft-save tool." \
    || { echo "missing-connector fallback absent from Core workflow step 5" >&2; exit 1; }
  awk '/^## Saving the draft/,0' "$SKILL" \
    | grep -qF "With no Slack integration in connector status (checked once per request), call no draft-save tool." \
    || { echo "missing-connector fallback absent from Saving the draft" >&2; exit 1; }
  CNT_PLAIN="$(grep -oF "Show the full preview fence and state plainly that no draft was saved and why." "$SKILL" | wc -l | tr -d ' ')"
  [ "$CNT_PLAIN" -eq 2 ] || { echo "expected 2 fallback plain-statement occurrences, got $CNT_PLAIN" >&2; exit 1; }
  CNT_CONNECT="$(grep -oF "Explain how to connect Slack, and never claim a saved draft." "$SKILL" | wc -l | tr -d ' ')"
  [ "$CNT_CONNECT" -eq 2 ] || { echo "expected 2 fallback connect-Slack occurrences, got $CNT_CONNECT" >&2; exit 1; }
  TAIL_BASE="$(git show "$BASE_SHA:$SKILL" | awk '/^- Before draft-save, scan the message body:/,0')"
  TAIL_CUR="$(awk '/^- Before draft-save, scan the message body:/,0' "$SKILL")"
  [ -n "$TAIL_BASE" ] && [ "$TAIL_BASE" = "$TAIL_CUR" ] \
    || { echo "frozen Saving-the-draft tail (including lines 131-133) changed vs merge-base" >&2; exit 1; }

  # 3. Draft-only policy contract suite
  PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" \
    scripts/py_guard.sh python3 -m pytest scripts/test_harness_policy_contract.py -q \
    || { echo "policy contract suite failed" >&2; exit 1; }

  # 4. Lean-check (net non-test harness lines <= 0) against merge-base (matches land_squash.sh)
  scripts/py_guard.sh python3 scripts/cause_check.py lean-check \
    --repo "$REPO" --base "$BASE_SHA" --head HEAD \
    --plan docs/history/plans/2026-12-08-slack-message-inferred-destination-draft-save.md \
    || { echo "cause_check lean-check failed" >&2; exit 1; }

  # 5. Skill-text byte budget gate, merge-base byte non-growth, and merge-base sentence-length delta
  scripts/py_guard.sh python3 scripts/skill_text_budget.py --check \
    || { echo "skill_text_budget failed" >&2; exit 1; }
  BASE_BYTES="$(git show "$BASE_SHA:$SKILL" | wc -c | tr -d ' ')"
  BYTES="$(wc -c < "$SKILL" | tr -d ' ')"
  [ "$BYTES" -le "$BASE_BYTES" ] \
    || { echo "SKILL.md grew past merge-base $BASE_BYTES bytes: $BYTES" >&2; exit 1; }
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "$TMP_DIR"' EXIT
  git show "$BASE_SHA:$SKILL" > "$TMP_DIR/SKILL.md"
  BASE_OVER25="$(scripts/py_guard.sh python3 scripts/check_sentence_length.py "$TMP_DIR/SKILL.md" | sed -n 's/.*, \([0-9][0-9]*\) over 25 words.*/\1/p')"
  CUR_OVER25="$(scripts/py_guard.sh python3 scripts/check_sentence_length.py "$SKILL" | sed -n 's/.*, \([0-9][0-9]*\) over 25 words.*/\1/p')"
  [ -n "$BASE_OVER25" ] && [ -n "$CUR_OVER25" ] && [ "$CUR_OVER25" -le "$BASE_OVER25" ] \
    || { echo "over-25 sentence count grew (base=${BASE_OVER25:-unset}, cur=${CUR_OVER25:-unset})" >&2; exit 1; }

  # 6. Em-dash whole-file check and public hygiene scan
  bash scripts/check-no-em-dash.sh file "$SKILL" \
    || { echo "em-dash check failed" >&2; exit 1; }
  bash scripts/scan-public-hygiene.sh \
    || { echo "public hygiene scan failed" >&2; exit 1; }
)
```

### Task 1: Clarify inferred-destination confirmation across Slack workflow and delivery rules

Context surface: the plan's Terms and this task.
Review tier: L

Files:
- `agents/skills/slack-message/SKILL.md`

Primary class anchors:
- `Core workflow` in `agents/skills/slack-message/SKILL.md`
- `Destination discovery` in `agents/skills/slack-message/SKILL.md`
- `Saving the draft (required delivery method)` in `agents/skills/slack-message/SKILL.md`

Exact prescribed line replacements in `agents/skills/slack-message/SKILL.md` (five lines replaced in place; all other lines including 131 to 133 stay unchanged):

- Replace Core workflow step 3 (line 14) with:
  `3. When the user supplies a Slack channel, channel URL, or thread URL, save to **Slack Drafts** by default. Show the full preview fence too. An inferred or discovered destination is not user-supplied.`
- Replace Core workflow step 4 (line 15) with:
  `4. When no destination is user-supplied, check related active threads for open questions. Show the full preview fence naming the proposed channel and thread. Ask the user to confirm before calling draft-save.`
- Replace Core workflow step 5 (line 16) with:
  `5. After confirmation, or with a user-supplied destination, save to **Slack Drafts** via the **draft-save** integration only. Tell the user to open Slack → **Drafts & Sent** and click **Send**. If connector status lists no Slack server (check once per request), call no draft-save tool. Show the full preview fence and state plainly that no draft was saved and why. Explain how to connect Slack, and never claim a saved draft.`
- Replace Destination discovery (line 89) with:
  `- **Destination discovery.** When no destination is user-supplied, search dedicated channels and active threads for open questions before proposing a DM. A discovered thread is not user-supplied; wait for confirmation on the named preview before draft-save. For multi-owner cross-team topics, prefer one thread with separated owner sections over parallel DMs or unrelated threads.`
- Replace the Saving the draft lead paragraph (line 127) with:
  `Use the **draft-save** Slack integration only for a user-supplied or confirmed destination, passing the channel ID and approved text. Return any draft or channel link provided. With no Slack integration in connector status (checked once per request), call no draft-save tool. Show the full preview fence and state plainly that no draft was saved and why. Explain how to connect Slack, and never claim a saved draft.`

- [x] `Core workflow` step 3 keeps immediate save for explicit destinations [class: IMPLEMENTATION_REQUIRED]
  Given a user-supplied channel, channel URL, or thread URL, expects immediate draft-save to Slack Drafts and the full preview fence.
- [x] `Core workflow` step 4 requires confirmation for unprovided destinations [class: IMPLEMENTATION_REQUIRED]
  Given no user-supplied destination, expects searching related active threads for open questions and showing the named preview fence. Expects waiting for confirmation before calling draft-save.
- [x] `Destination discovery` binds discovered threads to confirmation [class: IMPLEMENTATION_REQUIRED]
  Given no user-supplied destination, expects searching dedicated channels and active threads for open questions before proposing a DM. Expects treating any discovered thread as not user-supplied and waiting for confirmation before draft-save. Preserves single-thread preference for multi-owner topics over parallel DMs or unrelated threads.
- [x] Safety witness (`Core workflow` step 5 and `Saving the draft`) guards draft-save calls [class: IMPLEMENTATION_REQUIRED]
  Given an inferred or unconfirmed destination, expects zero draft-save calls. Given no Slack server in connector status (checked once), expects zero draft-save calls and the full preview fence. Also expects a plain explanation, connection steps, and no saved-draft claim. Keeps lines 131 to 133 untouched.
- [x] Run → expect RED before editing `agents/skills/slack-message/SKILL.md` [class: REPOSITORY_TEST]
  Run check 1 of `## Validation Commands` and confirm it exits non-zero on the first missing pin.
- [x] Apply the five prescribed line replacements in `agents/skills/slack-message/SKILL.md` [class: IMPLEMENTATION_REQUIRED]
  Keep net line delta at 0 and byte size at or below merge-base bytes (authoring baseline at `564499f2f`: 136 lines, 21,254 bytes).
- [x] Commit and run `## Validation Commands` → expect GREEN [class: REPOSITORY_TEST]
  Commit (`fix: require destination confirmation for inferred Slack drafts`), then run the full block and verify exit 0 across all six checks.

## Disposition of question file

- Resolution: lean
- Question files: no file under `docs/history/questions/` references this plan or its origin backlog row; no `for:` entries to remove.
- Deciding commit: this archive commit (the origin-flip archive of this plan).
