# Plan: fire-outcome session-store terminal cross-check

Backlog origin: docs/history/backlog/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md
Driving force: code-quality
Plan review record: the staging series .ai-playbook/reviews/2026-11-20-plan-review-automation-run-terminal-outcome-contradicts-session-store-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 3h total, largest task 1.5h
Executed: yes (b7988820e248c4ed66683a948893efa0032c975a)
Authoring claim: 2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md (session sess_e6556ad7-4916-40c1-a95d-d6e3fc3b182b)

## Terms

- fire ledger: the automation_runs table in the task-index store the adapter already reads (ZCODE_DATA_BASE_DIR then ~/.zcode/v2/tasks-index.sqlite), opened read-only.
- session store: the runtime session database (facts session_store_path key, home fallback ~/.zcode/cli/db/db.sqlite) holding the session table (id, last_outcome, time_created, time_updated) and the message table (content records keyed by session_id).
- terminal-evidence boundary: the point where read_fire_outcome classifies a ledger row's terminal outcome, before any consumer acts on it.
- cross-check: the consult this plan adds at that boundary: the linked session's last_outcome corroborates or contradicts the ledger outcome.
- corroboration map: ledger succeeded matches store completed; ledger failed matches store error.
- execution-class row: a ledger row whose payload ran, so a session exists to consult; the consult runs for every terminal-outcome row that dispatch_terminal_class does not classify dispatch-terminal (failed_to_dispatch, skipped), and dispatch-terminal rows skip the consult because their payload never ran; the dispatch_status value itself never gates the consult (a claimed-status terminal row consults).
- reuse-ambiguous: a ledger holding more than one retained run row joined to the same session id; the store's last_outcome is one value for the whole session, so per-run attribution is ambiguous by construction.
- armed-line id-form mismatch: armed memory lines name carriers in short-id form while ledger keys carry full ids, so the armed-target matcher cannot uniquely identify the target; the recorded block that keeps correction appends from landing.
- outcome note: the one-shot-fire-outcome| record shape in the scheduler state notes[] array (agents/skills/maintenance/state-file.md); terminal outcomes only.
- session-store reason tokens: the named unknown reasons the cross-check adds beside the existing ones: session-store-contradiction (the observed ledger and store values, or an out-of-map store token, carried as structured members), session-store-unavailable (the store missing or schema-divergent), session-store-missing-session (no resolvable session on either side), session-store-reuse-ambiguous (the session joins multiple retained run rows).

## Why

The post-fire verification arm trusts the fire ledger's outcome column verbatim, and the runtime writes wrong values there: two landed carriers on 2026-11-19 recorded failed with an empty error column and zero attempts. The session store holds the authoritative terminal state, so the read side consults it before any terminal fact becomes an outcome note or a census member.

## Gist & Examples

TLDR: fire outcomes cross-check the session store before any terminal fact is consumed, so contradicted ledger values stop feeding false notes; code-quality.

Before (today): the 2026-11-19 20:57 slot's exec carriers recorded ledger outcome failed (error empty, attempts 0) while their sessions completed with landings on main. Probed 2026-11-20 from disk: ledger row automation-82dd3cd8 (session sess_a328c9e5, last_outcome completed, 313 message records, landing 4b0e40d9d) and ledger row automation-d6f735d3 (session sess_5fdd7c56, last_outcome completed, 118 message records, landing 79411a88e) both read terminal failed; read-outcome returns a confident terminal fact, record-outcome writes an outcome=failed note, and the census counts the member eligible. The census first pass (commit d223789c5) wrote 30 such notes from uncorroborated values.

After (this plan): the same reads consult the session store at the terminal-evidence boundary. For automation-82dd3cd8 the linked session reads last_outcome completed, contradicting the ledger failed, so read-outcome returns status unknown with reason session-store-contradiction naming the observed pair and the session's message count, record-outcome writes nothing, and the census lists the member class unknown. A genuinely failed fire corroborates and stays terminal: automation-78c56ced at 01:18:54 (session sess_9be9d0da, last_outcome error) reads terminal failed exactly as today.

Edge cases: a dispatch-terminal row (failed_to_dispatch or skipped) skips the consult because its payload never ran; a missing or schema-divergent session store demotes with reason session-store-unavailable (the existing missing-table and missing-columns unknown shapes reused, carrying that reason and the offending table name as a structured member), the adapter's unavailable-source doctrine; a ledger row carrying no resolvable session (null id or an id absent from the store) demotes with reason session-store-missing-session; a session joined to multiple retained run rows (the sess_6cb2b511 reuse shape: ledger rows automation-46d13827 failed and automation-5e314d42 succeeded share it) demotes with reason session-store-reuse-ambiguous naming both rows; a store last_outcome value outside the corroboration map (the live vocabulary probes as completed, error, interrupted, and null) demotes with reason session-store-contradiction carrying the observed store token as a structured member, never silently corroborating.

## Outcome

Fire-outcome terminal facts are corroborated by the session store before any consumer acts, so a contradicted ledger value stops feeding false notes and corrections.

- read-outcome returns status unknown with a named reason for a contradicted terminal row, and stays byte-identical for a corroborated one.
- record-outcome writes nothing for a demoted result; the scheduler state notes[] array is untouched by contradictions.
- the census lists a contradicted member in its unknown class with the named reason; eligible counting and the unwired signal keep their semantics.
- the 30 retained uncorroborated notes receive a recorded read-only disposition: corrections stay blocked at the armed-line id-form mismatch boundary and no note is rewritten.

Gate delta: none (no gate, validator, fence, protocol layer, or schema field added or removed; a contradicted row routes through the existing unknown-no-write path, the false positive removed being the uncorroborated terminal fact; no blocking review-layer duty is added; the read-side unknown vocabulary extension rides the instrument's standing warning-only admission, review date 2027-02-20 if promoted beyond read-side).

## Assumptions

- assume the corroboration map is succeeded matching completed and failed matching error; basis: live store probe 2026-11-20 (sessions sess_a328c9e5 and sess_5fdd7c56 read completed, sess_9be9d0da reads error) and the origin row's session-store rows.
- assume session-store path resolution takes an explicit --session-db argument over the home fallback ~/.zcode/cli/db/db.sqlite; basis: the ledger's existing resolve_db_path pattern, and the session_store_path contract row with its home default in the maintenance SKILL.md configuration table (the host facts file carries no value today; the fallback store probed read-only 2026-11-20).
- assume the message table is the content-bearing-record probe surface; basis: probed schema 2026-11-20 (message keyed by session_id; session_entry carries only runtime/* and v4/* types, so it holds no content records).
- assume the 30 retained notes are never rewritten; basis: the note grammar records terminal outcomes only and origin scope arm (4) offers naming the block as the boundary when corrections cannot append.
- assume no new automation-run columns are required; basis: the witnessed rows already carry outcome, session_id, dispatch_status, and attempts (probed 2026-11-20).

Decision points requiring a grill: store-unavailable demotes to unknown via the adapter's own unavailable-source doctrine rather than a third keep-with-flag state (SourceUnavailable docstring and the origin Expected sentence, probed 2026-11-20, Gist edge cases); a contradiction demotes rather than flipping to the store's value because the store's terminal state is per-session while ledger outcomes are per-run (origin Expected sentence and the sess_6cb2b511 two-row probe, 2026-11-20, Gist edge cases); reuse demotes by the multi-row join rather than time-window attribution as the simpler auditable rule (sess_6cb2b511 and sess_29afe10b probes, 2026-11-20, Terms and Gist); the message count rides the reason payload rather than gating corroboration because the origin names the probe as part of reading terminal state, not a second key (origin Suggested direction, 2026-11-20, Task 1 witnesses).

## Standing constraints

- Every session-store and ledger read in this plan opens read-only (mode=ro) and closes on every path; no runtime store is ever written.
- The reason vocabulary extends only the read-side unknown reasons; the one-shot-fire-outcome| note grammar carries no new member and contradicted rows write nothing.
- survey-arms.md sits past its byte-budget ratchet cap, so the Task 3 prose edit is net-zero or net-negative on that file; any unavoidable growth deletes equivalent bytes in the same task.
- Every cross-check cell passes an explicit session-store fixture path; no consult reaches the home fallback inside the suite. Amendment 2026-11-21 (operator-directed intercession, row docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md): the suite-level live-surface guard no longer arms the session-store surface: its digest is a stat fingerprint and the store arm was dropped as unassertable under live-host writes; store write containment rides the suite's autouse hermetic-home fixture instead; the live store probed 2026-11-21 read-only carries message_session_sequence_idx covering (session_id, sequence, time_created, id), and the consult COUNT compiles to a covering-index SEARCH. A Phase 3 diff removing that arm implements this constraint, not a violation of it.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the contradiction and corroboration arms are pinned by census cells; a contradiction fixture returns unknown with the named reason and a corroboration fixture returns today's terminal shape.
- test coverage: cells cover store-unavailable, missing-session, reuse-ambiguous, and dispatch-terminal isolation alongside the two pinned arms.
- maintainability: the consult reads through one helper; read-only connections close on every path; the reason vocabulary lives beside the existing unknown reasons.
- observability: reasons carry only structured members (ids, timestamps, counts, outcome tokens), never raw payloads or error text.

**Done when:**
- the focused fire-outcomes suite passes with the new cells green.
- survey-arms.md carries the cross-check sentences with no byte-budget regression (the byte-budget gate check passes).
- the read-only census re-derivation over the retained notes (run with --since-ms 0) records their disposition, with the correction boundary and any aged-out row recorded in the task log beside the census output.

**Ship when:**
- none; the instrument is repository-internal and warning-only. Promotion beyond read-side routes only through the origin row's recorded review date 2027-02-20 path (prose, not a task).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- scripts/maintenance_fire_outcomes.py (Task 1)
- scripts/maintenance_fire_outcomes.py (Task 2)

**Tests:**
- scripts/test_maintenance_fire_outcomes.py (Task 1)
- scripts/test_maintenance_fire_outcomes.py (Task 2)

**Documentation:**
- agents/skills/maintenance/survey-arms.md (Task 3)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- agents/skills/maintenance/state-file.md; reason: the note grammar carries no new member and contradicted rows write nothing, so the field paragraph is unchanged.
- scripts/machinery_registry.json; reason: no gate joins or leaves, so no registry row is touched.
- the runtime stores' schemas (the task-index store and the session store); reason: runtime-owned and read-only for this instrument.

## Validation Commands

Authoring-time record (rule 29), 2026-11-20, over the authored plan bytes at the authoring worktree: em-dash fixer full mode 0 substitutions (OUTCOME: pass); check-no-em-dash.sh touched OUTCOME: pass; scan-public-hygiene.sh OUTCOME: pass; plan_readiness.py --pre-round OUTCOME: pass (structural clean, review record not consulted; the checkpoint-anchor warning resolved by the wip commit taken after the run); focused suite 83 passed (baseline green, no new cells yet); skill_text_budget.py --check OUTCOME: pass (0 ceiling breaches blocking; 5 advisory ratchet lines pre-existing, none new); rule 22 mechanical audit: bash -n over the Validation Commands block passes; as of the r1 fold batch the plan pins four exactly-once count needles between Task 3's prose deliverable and the gates, and each fold batch's rule 22 audit verifies their exact-once contract against the plan's prescribed sentence spans; rule 19 RED-today evidence: the plan prescribes no forbidden-phrase sweep, so none applies. Round-start state for r1: the wip commit carrying the final authored bytes is this plan's round_start_commit anchor, verified by path and byte digest before the first review round.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_maintenance_fire_outcomes.py -q || { echo "fire-outcomes suite failed"; exit 1; }
python3 scripts/skill_text_budget.py --check || { echo "byte-budget gate failed"; exit 1; }
bash scripts/check-no-em-dash.sh added-lines --base main || { echo "em-dash added-lines scan failed"; exit 1; }
bash scripts/scan-public-hygiene.sh || { echo "hygiene scan failed"; exit 1; }
# The session-store-token needles are Task 3's gates: the contradiction and unavailable needles were RED-today until Task 3 landed its sentences in survey-arms.md; the preservation needles must stay green from today. Each session-store reason token appears exactly once across the edited paragraph, named in the read sentence only; the re-derivation sentence refers to a contradicted terminal row without repeating the token.
test "$(grep -oF 'session-store-contradiction' agents/skills/maintenance/survey-arms.md | wc -l | tr -d ' ')" -eq 1 || { echo "needle: session-store-contradiction count != 1"; exit 1; }
test "$(grep -oF 'session-store-unavailable' agents/skills/maintenance/survey-arms.md | wc -l | tr -d ' ')" -eq 1 || { echo "needle: session-store-unavailable count != 1"; exit 1; }
test "$(grep -oF 'session-store-missing-session' agents/skills/maintenance/survey-arms.md | wc -l | tr -d ' ')" -eq 1 || { echo "needle: session-store-missing-session count != 1"; exit 1; }
test "$(grep -oF 'session-store-reuse-ambiguous' agents/skills/maintenance/survey-arms.md | wc -l | tr -d ' ')" -eq 1 || { echo "needle: session-store-reuse-ambiguous count != 1"; exit 1; }
test "$(grep -oF 'never runs pre-fire, never retries a fire, and never gates, blocks, prevents, cancels, or reschedules a dispatch' agents/skills/maintenance/survey-arms.md | wc -l | tr -d ' ')" -eq 1 || { echo "needle: post-fire spine clause count != 1"; exit 1; }
test "$(grep -oF 'pre-registered registry-removal row' agents/skills/maintenance/survey-arms.md | wc -l | tr -d ' ')" -eq 1 || { echo "needle: registry-removal clause count != 1"; exit 1; }
PRIMARY="$(git worktree list --porcelain | sed -n 's/^worktree //p' | head -1)"
python3 scripts/maintenance_fire_outcomes.py census --workspace-key "$PRIMARY" --state "$PRIMARY/.ai-playbook/scheduler-state.json" --since-ms 0 || { echo "read-only census re-derivation failed"; exit 1; }
```

### Task 1: Session-store cross-check in the read path

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- scripts/maintenance_fire_outcomes.py
- scripts/test_maintenance_fire_outcomes.py

Primary class anchors:
- `read_fire_outcome` in `scripts/maintenance_fire_outcomes.py`
- `dispatch_terminal_class` in `scripts/maintenance_fire_outcomes.py`
- `SourceUnavailable` in `scripts/maintenance_fire_outcomes.py`

- [x] Cross-check contradiction witness (system under test: `read_fire_outcome`): given a ledger fixture whose executed row reads outcome failed with an empty error column and zero attempts, and a session-store fixture whose session row reads last_outcome completed with message records present, expects status unknown with reason session-store-contradiction carrying the observed ledger outcome, the store last_outcome, and the session's message count as structured members [class: IMPLEMENTATION_REQUIRED]
- [x] Corroboration witness (system under test: `read_fire_outcome`): given the same ledger shape with the session row reading last_outcome error, expects status terminal outcome failed in today's result shape, unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Store-unavailable witness (system under test: `read_fire_outcome`): given a missing session-store file or a schema-divergent one (a missing or extra required column), expects status unknown with reason session-store-unavailable, the missing-table and missing-columns shapes reused with the offending table named as a member [class: IMPLEMENTATION_REQUIRED]
- [x] Demoted-payload shape witness (system under test: `read_fire_outcome`): given the contradiction fixture, expects the demoted result to carry the observed ledger outcome as a non-outcome member (the reader's observed_outcome precedent), never a top-level outcome field [class: IMPLEMENTATION_REQUIRED]
- [x] Missing-session witness (system under test: `read_fire_outcome`): given a ledger row whose session id is null or names no store row, expects status unknown with reason session-store-missing-session naming the absent side [class: IMPLEMENTATION_REQUIRED]
- [x] Reuse witness (system under test: `read_fire_outcome`): given the ledger holding two retained run rows joined to one session id, expects status unknown with reason session-store-reuse-ambiguous naming both run ids and their ledger outcomes, even when the store's last_outcome agrees with one row [class: IMPLEMENTATION_REQUIRED]
- [x] Dispatch-terminal isolation witness (system under test: `read_fire_outcome`): given a dispatch-terminal row (failed_to_dispatch with an empty outcome), expects today's dispatch verdict unchanged with no session consult [class: IMPLEMENTATION_REQUIRED]
- [x] Claimed-status witness (system under test: `read_fire_outcome`): given a terminal row whose dispatch_status reads the schema default claimed, expects the consult to run exactly as for a dispatched row, corroborating or demoting by the session store [class: IMPLEMENTATION_REQUIRED]
- [x] Hermeticity witness (system under test: the cross-check suite): given the suite run with a redirected HOME carrying no session store, expects every consult to use an explicit fixture path and no cell to reach the home fallback [class: REPOSITORY_TEST]
- [x] Read-only witness: given any cross-check invocation over either fixture, expects no write to either store and both connections closed on every path [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the new cross-check cells fail against today's reader, which returns a confident terminal for the contradiction fixture; the pre-existing suite cells still pass [class: REPOSITORY_TEST]
- [x] Write minimal implementation: the session-store consult at the terminal-evidence boundary (path resolution explicit argument over home fallback, read-only connection, the existing missing-table and missing-columns unknown shapes reused for the session store, one session row lookup, the corroboration map, the reuse probe over retained ledger rows joined by session id) [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the whole focused fire-outcomes suite passes [class: REPOSITORY_TEST]
- [x] Commit: `fix: cross-check fire-outcome terminals against the session store` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Census and record-outcome integration

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- scripts/maintenance_fire_outcomes.py
- scripts/test_maintenance_fire_outcomes.py

Primary class anchors:
- `census_members` in `scripts/maintenance_fire_outcomes.py`
- `record_outcome_note` in `scripts/maintenance_fire_outcomes.py`

- [x] Census contradiction witness (system under test: `census_members`): given a census fixture whose member's ledger terminal contradicts its session row, expects the member listed class unknown with unknown_reason session-store-contradiction and eligible false, and eligible_count excluding it [class: IMPLEMENTATION_REQUIRED]
- [x] Census corroboration witness (system under test: `census_members`): given a member whose ledger failed corroborates against the store, expects class eligible unchanged from today [class: IMPLEMENTATION_REQUIRED]
- [x] Record-outcome no-write witness (system under test: `record_outcome_note`): given a demoted read result, expects no write and the scheduler state notes[] array byte-identical, the existing non-terminal guard refusing the write for every demoted shape the Task 1 witnesses permit (the demoted payload carries no top-level outcome field) [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the new census cells fail against today's census, which counts the contradicted member eligible; the Task 1 cells still pass [class: REPOSITORY_TEST]
- [x] Write minimal implementation: the census consult reusing Task 1's helper per member (for every member the consult would run for at the read path: terminal-outcome rows that are not dispatch-terminal), the unknown_reason fields set from the same reason vocabulary; the census's own unknown arms keep precedence, an aged-out or ambiguous member keeping its existing unknown_reason with no consult result reported for it [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the whole focused fire-outcomes suite passes [class: REPOSITORY_TEST]
- [x] Commit: `fix: demote contradicted fire outcomes in the census member set` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Survey-arm sentences and the recorded-notes disposition

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- agents/skills/maintenance/survey-arms.md

- [x] Survey-arm read sentence carries the cross-check: given the post-fire arm's read step, expects its sentence to name the session-store consult at the terminal-evidence boundary, the corroboration-or-demotion rule, and the named reasons, edited in place with no net byte growth past the file's ratchet cap [class: IMPLEMENTATION_REQUIRED]
- [x] Re-derivation sentence carries the demotion: given the arm's per-survey re-derivation leg, expects its sentence to route a contradicted terminal row through the unknown-no-write path instead of re-confirming its recorded note [class: IMPLEMENTATION_REQUIRED]
- [x] Recorded-notes disposition audit: given the retained one-shot-fire-outcome| notes in the scheduler state, expects a read-only census re-derivation run with --since-ms 0 (every retained row enumerated, never the default 24h window) to record, per note key, the cross-checked classification from the observed census output [class: REPOSITORY_TEST]
- [x] Correction-boundary and aged-out record: given the same audit, expects a per-key task-log record for the correction boundary (the armed-line id-form mismatch keeps every append blocked; no note is rewritten) and for any note whose ledger row the runtime has aged out; the census output alone never witnesses either half [class: REPOSITORY_TEST]
- [x] Byte-budget witness: given the survey-arms.md edit, expects the byte-budget gate check to pass with no new ceiling breach and no growth of the file's advisory ratchet breach [class: REPOSITORY_TEST]
- [x] Commit: `docs: route the post-fire arm through the session-store cross-check` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- Origin row `docs/history/backlog/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md`: covered by this plan's execution (Executed: yes, tip b7988820e); deleted in the archive commit per the completion pass.
- Deferred residuals from the execution's Phase 3 rounds (r1/r2/r3): filed as `docs/history/backlog/2026-11-21-fire-outcome-review-residuals.md` (8 items, owner and trigger recorded); intentionally not executed by this run.
