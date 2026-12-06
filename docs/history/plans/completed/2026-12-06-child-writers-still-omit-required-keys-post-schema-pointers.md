# Plan: enumerate required child-entry keys at the append sites

Backlog origin: docs/history/backlog/2026-12-06-child-writers-still-omit-required-keys-post-schema-pointers.md
Driving force: efficiency + code-quality
Surface: agents/skills/maintenance/state-file.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/scheduling.md, agents/skills/maintenance/zcode-dispatch-ladder.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 yes
Resolution: lean
Cause evidence: scripts/scheduler_state_verify.py:123
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-child-writers-still-omit-required-keys-post-schema-pointers-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (39a3c0b04)

## Terms

- Append site: a sentence in operative skill text that instructs a session to append a `children[]` entry to the scheduler state file.
- Pointer sentence: the append-site sentence that names the canonical 15-key child-entry example in `state-file.md`.
- Key enumeration: the comma-separated key names placed beside the pointer so a writer conforms without opening `state-file.md`.
- Canonical example: the schema JSON example in `agents/skills/maintenance/state-file.md` whose 15 keys the strict verifier requires.

## Why

Fresh `children[]` entries keep omitting required keys because the append-site pointer sentences name the canonical example without enumerating its keys, so a writer that never opens `state-file.md` improvises the shape and drifts. Enumerating the key names at each pointer closes the drift where the writer actually reads.

## Gist & Examples

TLDR: child-entry append sites enumerate the verifier's required key names in place, so writers conform without opening state-file.md, ending the repeated drift-correction loop (efficiency).

Before: a session reads its blueprint payload, sees only "Use the canonical 15-key child-entry example in state-file.md before recording this child", never opens the module, and appends an entry missing `outcome_checked_at` and `outcome_reason`; the strict verifier flags it and the entry is unrepairable by design.

After: the same payload sentence itself carries the 15 required key names plus the additive `runtime_id` and `session_id` members, so the writer conforms at the read site.

Edge cases: the verifier's required set stays the single source of truth; if it changes later, the enumerations follow it in the same change that touches the verifier.

## Outcome

Child-entry writers conform to the strict verifier's required key set without opening `state-file.md`.

- Every append-site pointer sentence carries the full required key list at the read site.
- The verifier stays read-only and strict; no new gate, validator, duty sentence, or schema field.
- The over-cap surfaces' byte growth (state-file.md, scheduling.md) is paid in the same commit, keeping the text budget honest.

Gate delta: none unchanged; the edits extend existing pointer sentences in place (no new refusal, gate, fence, protocol layer, schema field, or duty sentence); the state-file.md key-name line is paid in the same commit by a meaning-preserving in-region line merge (the line half) plus same-file byte deletion elsewhere (the byte half), and the scheduling.md enumeration is byte-paid the same way.

## Assumptions

- assume the verifier's `CHILDREN_REQUIRED_KEYS` is the authoritative required set; basis: `scripts/scheduler_state_verify.py:123` read from disk 2026-12-06.
- assume the enumeration carries the 15 required keys plus the additive `runtime_id` and `session_id` members; basis: state-file.md member paragraphs instruct "recording runtime_id and session_id per the state-file member definitions" at every append clause.
- assume in-place line extension keeps the lean-check net at 0; basis: `scripts/cause_check.py:721-735` counts added-minus-removed diff lines; the one new key-name line in state-file.md is paid by a one-line rewrap in the same file, so the surfaces read net 0.
- assume the live pointer sites are `scheduling.md` (Step 5 append clause), `zcode-dispatch-ladder.md` (Child dispatch bullet), and `template-execution.md` (successor-dispatch record sentence); basis: grep on HEAD bytes 2026-12-06; the origin row's `where:` names `template-authoring.md`, which carries no pointer sentence today, recorded as a where-correction and no new scope.

Decision points requiring a grill: direction selection: write-site enumeration (origin row direction 1) selected over the completion-update backfill duty (direction 2, rejected because it adds a duty sentence whose admission witness exceeds this row's bundle) with the read-only strict verifier (direction 3) adopted as invariant; source: origin row Candidate directions plus simpler-design comparison, 2026-12-06; affects Tasks and Gate delta.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the enumerated names match `CHILDREN_REQUIRED_KEYS` plus the additive members, verified by grep at each site.
- anti-growth: net added-minus-removed lines across the plan surfaces reads 0; `scripts/skill_text_budget.py --check` reports no new breach line and no ceiling breach (state-file.md and scheduling.md already print advisory ratchet breach lines before this plan); over-cap additions paid in the same commit.
- readability: Clear technical English; no em dashes in added lines.

**Done when:**
- every append-site pointer sentence carries the enumeration.
- the state-file.md canonical-example region carries the compact key-name line with its line-and-byte payment landed in the same commit, and the scheduling.md enumeration carries its byte payment the same way.
- `scripts/test_scheduler_state_verify.py` passes GREEN.
- the lean-check against the run diff exits 0.

**Ship when:**
- none; repository-verifiable only.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/state-file.md` (Task 1)
- `agents/skills/maintenance/template-execution.md` (Task 1)
- `agents/skills/maintenance/scheduling.md` (Task 1)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)

**Tests:**
- `scripts/test_scheduler_state_verify.py` (Task 2) *(review-only)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/scheduler_state_verify.py`; reason: the verifier stays read-only and strict by the selected design (origin row direction 3); findings there route to their own row.
- `docs/history/backlog/2026-12-06-child-writers-still-omit-required-keys-post-schema-pointers.md`; reason: the origin row is evidence, not a change surface; its disposition rides the landing closeout.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_verify.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
```

### Task 1: enumerate the key set at every append site

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/scheduling.md`
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/template-execution.md`
- `agents/skills/maintenance/state-file.md`

- [x] In `agents/skills/maintenance/scheduling.md`, extend the Step 5 append-clause pointer sentence in place so it enumerates the 15 required keys (`automation_id`, `kind`, `target`, `created_at`, `requested_at`, `fire_at`, `quota_status`, `outcome`, `outcome_checked_at`, `progress_mark`, `resume_count`, `outcome_reason`, `dispatch_plan_sha`, `quota_signal`, `worktree`) plus the additive `runtime_id` and `session_id` members; expect the sentence to stay one line; pay the enumeration's added bytes by deleting equivalent bytes in the same file in the same commit with meaning preserved (the file already prints an advisory ratchet breach line today) [class: IMPLEMENTATION_REQUIRED]
- [x] Apply the same in-place enumeration to the Child dispatch bullet in `agents/skills/maintenance/zcode-dispatch-ladder.md` [class: IMPLEMENTATION_REQUIRED]
- [x] Apply the same in-place enumeration to the successor-dispatch record sentence in `agents/skills/maintenance/template-execution.md` [class: IMPLEMENTATION_REQUIRED]
- [x] In `agents/skills/maintenance/state-file.md`, place one compact key-name line carrying the same 17 names beside the canonical example, and pay its added line by a meaning-preserving merge of physical lines in the canonical-example region in the same file in the same commit, and pay its added bytes by deleting equivalent bytes anywhere in the same file with meaning preserved (the file already prints an advisory ratchet breach line today); expect the file to contribute net 0 diff lines and `scripts/skill_text_budget.py --check` to report no new breach line and no ceiling breach [class: IMPLEMENTATION_REQUIRED]
- [x] Verify each of the four files carries the enumeration by grep, and `git diff --numstat` over the plan surfaces reads net added-minus-removed lines of 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs: enumerate required child-entry keys at the append sites`

### Task 2: verification battery

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/test_scheduler_state_verify.py` *(review-only)*

- [x] Run the Validation Commands battery; expect both commands GREEN with `OUTCOME: pass`; read the budget check as no new breach line and no ceiling breach (state-file.md and scheduling.md already print advisory ratchet breach lines before this plan) [class: REPOSITORY_TEST]
- [x] Run the lean-check against the run diff (`scripts/cause_check.py lean-check --repo <repo root> --base <the base ref this run started from> --head <the run head> --plan <this plan path>`); expect exit 0 [class: REPOSITORY_TEST]
- [x] Run `scripts/plan_readiness.py --pre-round <this plan path>`; expect exit 0 [class: REPOSITORY_TEST]

## Disposition of question file

No question file under `docs/history/questions/` names this plan (checked 2026-12-06 on the run branch); its `Resolution: lean` executed autonomously with the deciding commit 343be4119 (Task 1 enumeration + byte payment) and this archive commit.
