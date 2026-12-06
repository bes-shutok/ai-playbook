# Plan: session-rem reader merges copied history that carries a fresh session ID

Backlog origin: docs/history/backlog/2026-12-06-session-rem-claude-shared-history-different-session-id.md
Driving force: code-quality
Surface: agents/skills/session-rem/scripts/session_digest.py, agents/skills/session-rem/tests/test_claude_code_adapter.py, agents/skills/session-rem/SKILL.md, docs/maintenance/recurring-tasks/friction-audit.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-06-session-rem-copy-merge-grows-reader.md
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-session-rem-cross-file-record-dedupe-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.5h total, largest task 1.5h
Executed: yes (9a3ec1b7b)

## Terms

- First-record session ID: the `sessionId` of a transcript's first record that carries one; the key the reader merges transcript files by today.
- Copied history: the records a resumed or forked transcript file copies from its source session.
- Record identity: the per-record `uuid` and the `tool_result` item's `tool_use_id` in a Claude Code transcript; a copy keeps them unchanged. The reader collects them only to link files.
- Identity link: two transcript files link when their record identities share at least one id; linked files merge into one record.
- Merged record: the one record the reader lists for the files of one session ID, now also for identity-linked files.
- Earlier endings: the endings of a merged record's files other than the latest one, kept on the record (landed 2026-12-06).
- Failure entry: one failed tool call, carried as its tool call id plus the error text; the friction tally counts each once per session.
- Coverage count: the "sessions listed" number the digest prints for a store.
- Friction tally: the per-tool failure counts in the digest section "Friction signals".
- Harness: files under `agents/` or `scripts/`, test files excluded.

## Why

One resumed or forked Claude Code transcript can carry a fresh first-record session ID while copying the earlier records. The reader merges only by that session ID, so the copy lists as a second session and its shared failure entries count twice. A 2026-12-06 store probe found one such pair: two files sharing 99 record ids and 15 tool call ids, with one shared failure entry counted twice.

## Gist & Examples

TLDR: the reader merges Claude Code transcript files that share record identity across different first-record session IDs, so copied history counts once (code-quality).

Before: two transcript files share their earlier records but carry different first-record session IDs. The digest lists two sessions, and the shared failure entry counts twice.

After: the same two files give one record. The coverage count lists one session. The shared failure entry counts once. The record's outcome is the latest ending of its linked files; the other files' endings stay on the record under "earlier endings" (the landed latest-end rule, unchanged).

Before: two files with different first-record session IDs and no shared record identity list as two sessions. After: unchanged; they still list as two sessions, because nothing links them.

## Outcome

The Claude Code reader counts copied history once, even when the copy starts under a fresh first-record session ID.

- Two files that share record identity list as one session.
- A failure entry shared by linked files counts once in the friction tally.
- Files that share no record identity still list separately.
- Saved records keep their exact today shape; identity never reaches the records or the digest.

Gate delta: adds one identity-link step in the existing Claude Code merge (identity collected during the transcript scan, kept internal to the reader pass, never serialized or printed; held as per-file id sets for the merge pass only, parsed records, no text, input-proportional like the existing asks and failures retention); no new gate, refusal, check, protocol layer, or persisted field. The reader grows by roughly fifteen to twenty-five harness lines, priced by the operator answer in the question file named in `Operator decision` (the growth is the change the operator approved). It removes nothing.

Follow-up disposition: an identity-linked duplicate witnessed in the Codex or ZCode stores gets its own backlog row with a ready prompt (their adapters collect no identity until such a witness exists). Copies whose record ids prove unstable across files get the canonicalized content key as its own row naming the hashed fields. A copy whose files fall on different days still lists per day; that limit is inherited unchanged from the landed merge, and a mismatch found later gets its own backlog row. A transcript line over the per-record ceiling is skipped and contributes no identity, so a copy whose shared records all sit over the ceiling does not link; a witnessed mismatch there gets its own backlog row.

## Assumptions

- assume record identity is stable across copied files; basis: the 2026-12-06 store probes (disposable local artifacts once under docs/tmp; their findings are recorded in the question file) found the witnessed pair sharing 99 uuids and 15 tool call ids with identity unchanged.
- assume a shared record id or tool call id means copied history, not two independent sessions writing the same id; basis: the ids are generated once per record or per tool call, and the whole-store scan found no other cross-session id sharing.
- assume the Codex and ZCode adapters stay unchanged; basis: no witnessed duplicate in those stores (the landed merge plan's follow-up disposition), and the operator answer requires agent-specific parts to be marked as such.
- assume the persisted record shape stays unchanged; basis: `to_json_dict` emits the record keys plus `earlier_endings` only, and the entry scope says no new report field.
Decision points requiring a grill: dedupe key record identity over canonicalized content: operator answer Option 1, docs/history/questions/2026-12-06-session-rem-copy-merge-grows-reader.md (recorded 2026-12-06), affects Task 1; agent scope, identity collection stays the Claude Code store's own part while the link stays generic, other adapters unchanged until witnessed: operator answer caveat, same question file, affects Task 1 and Task 2; reader growth of about fifteen to twenty-five harness lines approved: operator answer Option 1, same question file, affects Gate delta and Resolution

## Evaluation Criteria

**Quality dimensions:**
- Correctness of counts: the witnessed pair shape lists one session and its shared failure entry counts once in the friction tally.
- No false merges: files with disjoint record identity stay separate; inputs without identity fields behave exactly as today.
- Compatibility: no new persisted key; Codex and ZCode records unchanged; the monthly distill reader still reads every saved record.
- Plain docs: the skill text and the data map describe the identity link in the same words the code uses, with the agent-specific part marked.

**Done when:**
- The session-rem suite passes under the memory guard, including the new different-id shared-history cases.
- The two-file fixture matches the After example: one record, one shared failure count, the linked files' non-latest endings kept under earlier endings.
- `bash scripts/check-no-em-dash.sh touched` and the hygiene scan pass on the touched files.

**Ship when:**
- none: the change is repository-owned and needs no release step.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/session-rem/scripts/session_digest.py` (Task 1)

**Tests:**
- `agents/skills/session-rem/tests/test_claude_code_adapter.py` (Task 1, identity-link cases)

**Documentation:**
- `agents/skills/session-rem/SKILL.md` (Task 2)
- `docs/maintenance/recurring-tasks/friction-audit.md` (Task 2)
- `docs/history/questions/2026-12-06-session-rem-copy-merge-grows-reader.md` (Task 2, `for:` append only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- the Codex and ZCode adapters in `agents/skills/session-rem/scripts/session_digest.py`; no witnessed duplicate, frozen by this plan
- the monthly distill functions in `agents/skills/session-rem/scripts/session_digest.py`; they read the saved records unchanged, frozen by this plan

## Validation Commands

```bash
cd agents/skills/session-rem && ../../../scripts/py_guard.sh python3 -m unittest discover -s tests
cd ../../.. && bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh --files agents/skills/session-rem/scripts/session_digest.py agents/skills/session-rem/tests/test_claude_code_adapter.py agents/skills/session-rem/SKILL.md docs/maintenance/recurring-tasks/friction-audit.md docs/history/questions/2026-12-06-session-rem-copy-merge-grows-reader.md
```

### Task 1: Link transcript files that share record identity

Context surface: the plan's Terms and this task; referenced, never restated.

Files:
- `agents/skills/session-rem/scripts/session_digest.py`
- `agents/skills/session-rem/tests/test_claude_code_adapter.py` (identity-link cases; the file that holds the landed merge fixtures `TranscriptBuilder` and `MergeTests`)

Primary class anchors:
- `_claude_session_record` in `agents/skills/session-rem/scripts/session_digest.py`, the transcript scan that collects each file's record identity
- `_merge_claude_sessions` in `agents/skills/session-rem/scripts/session_digest.py`, the grouping step that gains the identity link
- `SessionRecord` in `agents/skills/session-rem/scripts/session_digest.py`, the record that carries the collected identity internally and never serializes it

Merge rules the task implements (the session-id merge runs first and is unchanged; the link joins groups afterward):

- The transcript scan collects each file's record identity: the `uuid` of every record that carries one, and the `tool_use_id` of every `tool_result` item. Identity stays internal to the reader pass; it is never serialized, never printed, and never persisted.
- Identity retention holds only per-file id sets (no message text), lives through grouping and merging, and is never serialized; a singleton group's record passes through unchanged and its never-serialized sets end with the reader pass. The bounded-text witnesses (`BoundedChain`, the accumulation cap) are unchanged.
- After the session-ID grouping, groups whose files share at least one record id or tool call id link into one group (linking is transitive). The linked group merges through the existing group merge, so the landed rules for start, end, project dir, turn count, asks, commands, failures, endings, and order apply unchanged.
- The merged record's first-record session ID is the earliest-start file's, the existing first-of-walk rule.
- Records with no collected identity never link by identity; the session-ID merge alone decides for them.
- The Codex and ZCode adapters collect no identity and stay unchanged; the identity collection is the Claude Code store's own part, marked as such in the docs.

- [x] `_merge_claude_sessions` delivers the identity link: given two files with different first-record session IDs whose records share copied uuids and one `tool_use_id` carrying an error result, expects 1 record, the shared failure entry counted once, and the linked files' non-latest endings kept under earlier endings while the latest end stays the record's outcome [class: IMPLEMENTATION_REQUIRED]
- [x] Transitive link: given three files where the first shares identity with the second and the second with the third while the first and third share none, expects one merged record [class: REPOSITORY_TEST]
- [x] No false link: given two files with different first-record session IDs and disjoint record identity, expects 2 records [class: REPOSITORY_TEST]
- [x] Identity-free inputs unchanged: given files whose records carry no `uuid` fields, expects the same merge behavior and record bytes as today [class: REPOSITORY_TEST]
- [x] Identity stays internal: given any merged record, expects its JSON form to carry exactly the record keys plus `earlier_endings` when set, and no identity key [class: REPOSITORY_TEST]
- [x] Safety witness (the landed merge keeps working): the existing `MergeTests` one-session-ID multi-file cases stay green unchanged beside the new identity-link cases placed in the same class [class: REPOSITORY_TEST]
- [x] Run → expect RED: the identity-link cases fail because the reader lists two sessions [class: REPOSITORY_TEST]
- [x] Write minimal implementation: identity collection in the scan, the link between groups, and the internal carry on the record [class: IMPLEMENTATION_REQUIRED]
- [x] The reader's docstrings that state the merge contract say in the same commit that a copied file can carry a fresh first-record session ID and that files sharing record identity merge: `read_claude_code`, `_merge_claude_group`, and `_merge_claude_sessions`, plus the store comment beside them [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the session-rem suite passes under the memory guard [class: REPOSITORY_TEST]
- [x] Commit: `fix: merge Claude Code transcript files that share record identity`

### Task 2: Describe the identity link where the reader's shape is described

Context surface: the plan's Terms and this task; referenced, never restated.

Files:
- `agents/skills/session-rem/SKILL.md`
- `docs/maintenance/recurring-tasks/friction-audit.md`
- `docs/history/questions/2026-12-06-session-rem-copy-merge-grows-reader.md`

- [x] `SKILL.md` Terms define the record identity and the identity link in this plan's words, and the merged-record term covers files linked by shared identity [class: IMPLEMENTATION_REQUIRED]
- [x] `SKILL.md` Configuration row for `claude_projects_dir` says files sharing record identity merge across session IDs, and marks the identity collection as the Claude Code store's own part [class: IMPLEMENTATION_REQUIRED]
- [x] The data map's Claude Code paragraph in `friction-audit.md` says a copied file can carry a fresh first-record session ID and that the reader links files sharing record identity, naming the fields the link keys on (`uuid`, `tool_use_id`) [class: IMPLEMENTATION_REQUIRED]
- [x] The question file's `for:` list names this plan (appended at authoring on this branch; execution verifies it survived the landing, and the archive prunes it back out per plan-lifecycle.md) [class: REPOSITORY_TEST]
- [x] Stale-reference sweep: search `agents/skills/session-rem/SKILL.md` and `docs/maintenance/recurring-tasks/friction-audit.md` for merge wording that says files merge only by one session ID, and rewrite each hit that misstates the linkage [class: REPOSITORY_TEST]
- [x] Commit: `docs: describe the Claude Code identity-linked merge`

## Disposition of question file

- Resolution: operator
- Operator answer (verbatim, docs/history/questions/2026-12-06-session-rem-copy-merge-grows-reader.md): "Option 1 is fine but we should separate agent specific details and checks from generic. Make sure it works for all agents (ZCode, Codex, Claude) and if not we must make the part which works only for one agent mark as to be used for that agent only."
- Deciding commit: the archive commit of this plan on exec/session-rem-cross-file-record-dedupe-t1 (squash-landed to main; see the landing commit for the archived path). The question file moves to docs/history/questions/answered/ in the same commit (keep arm: standing approval of the reader growth the landed change prices).
