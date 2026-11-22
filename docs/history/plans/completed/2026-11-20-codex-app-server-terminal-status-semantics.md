# Plan: Codex app-server terminal-status semantics (fail-closed mapping and re-evaluation protocol)

Backlog origin: docs/history/backlog/2026-11-19-codex-app-server-terminal-status-semantics.md
Driving force: automation
Plan review record: the staging series .ai-playbook/reviews/2026-11-20-plan-review-codex-app-server-terminal-status-semantics-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (deee3e00b6f9dd58a49efb43463fe09927aaa237)
Authoring claim: 2026-11-19-codex-app-server-terminal-status-semantics.md (session sess_eb2f8296-158f-485e-be3e-2fabb1cfa053)

## Terms

- provider contract: `query_session_status` in `scripts/session_status.py`; a provider must exit 0 and emit one JSON object with an exact string `session_id` echo and `status` in `terminal|live|paused|unresolved` (the `STATUSES` tuple); only `terminal` proceeds past the gateway's terminal check.
- app-server `thread/read`: the Codex app-server's read-only JSON-RPC method for an exact thread ID; its observed thread status union is `notLoaded`, `idle`, `systemError`, and `active`, which is not the provider vocabulary.
- evidence record: `docs/history/release-evidence/session-status-provider/codex.md`, the reachability-verdict home the provider contract cites; the single file this plan edits.
- independent corroboration: for a `terminal` claim, an upstream status value or terminal event read for the exact queried ID and cross-checked against a second, independent surface or event, where neither leg is process absence, file presence, file recency, or task completion alone.
- prohibited inference: any reasoning step that treats a `task_complete` transcript event, `notLoaded`, thread unavailability, file presence or recency, task completion, or the absence of a live process as evidence of terminal state.
- re-evaluation protocol: the ordered re-probe steps this plan records in the evidence record; a future probe follows it verbatim and records its outcome in the same record.
- dead-run claim conversion: the execution-claim gateway arm that converts a dead run's claim; blocked today because no surface proves terminal state, and the consumer this plan's evidence work unblocks later.

## Why

The Codex dead-run claim conversion lane stays blocked because no inspected surface can prove a session's terminal state: the app-server echoes the exact ID but its `notLoaded` status cannot distinguish a terminal session from a paused one. The 2026-11-19 probe is already recorded; what is missing is the fail-closed mapping of the upstream vocabulary and the protocol that re-evaluates the surface after an upstream change, so the next capability landing is judged against written criteria instead of re-derivation.

## Gist & Examples

TLDR: the app-server status vocabulary gets a fail-closed mapping and a re-evaluation protocol in the evidence record, so a future upstream capability is adoptable only with corroborated terminal evidence; automation.

Before (today): the evidence record ends at the 2026-11-19 verdict (unsupported; the probe reproduced the unconfigured-provider refusal). A reader asking "what would change the verdict?" or "which app-server status may be trusted as terminal?" finds no recorded answer; a future probe re-derives the acceptance bar from conversation memory, and the answer drifts.

After (this plan): the same record carries a vocabulary-mapping section and a re-evaluation protocol section below the untouched verdict lines. Reading them, `notLoaded` resolves to `unresolved`, never `terminal`; a future probe re-derives the exact test session ID from the retained manifest, re-runs the probe legs in the recorded order, and accepts a provider only under the recorded acceptance criteria. The provider query still refuses today exactly as recorded.

Edge cases: an upstream release adds a new thread status value not in the observed union; the mapping section's fail-closed rule assigns it `unresolved` by default until a protocol run maps it with corroborated evidence. An upstream release adds a terminal event; the acceptance criteria still require independent corroboration before `terminal`. The mapped union itself changes shape between probes; the protocol's record-update duty rewrites the mapping table in the same edit that records the new probe outcome, never leaving a stale table beside a newer verdict.

## Outcome

The session-status evidence record carries the fail-closed vocabulary mapping and the re-evaluation protocol, so terminal-state judgments about the Codex app-server are made against written criteria and the dead-run conversion prerequisite is tracked without code changes.

- the mapping section resolves every observed app-server status to `unresolved` today and names the prohibited terminal inferences explicitly.
- the protocol section gives the ordered re-probe steps, the provider-acceptance criteria, and the re-probe triggers, each probe recording its outcome in the same record.
- the recorded 2026-11-19 verdict lines and the refusal posture stay byte-identical; the provider query keeps refusing.

Gate delta: none (no gate, validator, fence, refusal class, protocol layer, or schema field is added, removed, or modified; the existing provider refusal posture stays byte-intact; no blocking review-layer duty is added; documentation only).

## Assumptions

- assume the evidence record is the single home for the mapping and protocol; basis: the PLAN-PROMPTS entry's Orientation names it and the provider contract cites it as the verdict home.
- assume every observed app-server status (`notLoaded`, `idle`, `systemError`, `active`) maps to `unresolved` today; basis: the evidence record's 2026-11-19 verdict, re-verified on disk 2026-11-20.
- assume no adapter or facts binding ships in this plan; basis: the origin row's Suggested fix ("keep the current fail-closed refusal until then").
- assume the provider vocabulary stays `terminal|live|paused|unresolved` with only `terminal` proceeding; basis: `STATUSES` in `scripts/session_status.py`, probed 2026-11-20.

Decision points requiring a grill: the evidence record is extended in place rather than a new document created (one-home rule and the entry Orientation citation, 2026-11-20, Task Files); the re-probe stays a recorded manual protocol rather than a new probe script (the PLAN-PROMPTS entry `codex-app-server-terminal-status-semantics`'s Machinery admission paragraph recommends no new validator, and the 2026-11-19 probe ran as worker-executed steps against a live app-server, 2026-11-20, Task 2); no new test cells pin the mapping because the mapping binds a future adapter, not today's refusal posture, whose cells already exist in `scripts/test_execution_claim.py` (probed 2026-11-20, Validation Commands).

## Evaluation Criteria

**Quality dimensions:**
- correctness: the mapping resolves every status of the observed union explicitly and the prohibited-inference list matches the origin row's prohibition sentence with no gap.
- maintainability: both sections live in the one evidence record beside the verdict they qualify; no second home, no code change.
- verifiability: the protocol's steps and acceptance criteria are concrete enough that a future probe either passes them or records a named gap.
- safety: the fail-closed rule is stated so that unknown future status values default to `unresolved`, never `terminal`.

**Done when:**
- the evidence record carries the vocabulary-mapping and re-evaluation-protocol sections with the recorded 2026-11-19 verdict lines untouched.
- the provider query reproduction exits non-zero with stdout `OUTCOME: fail` and the recorded unconfigured-provider refusal line.
- the focused gateway suite (`scripts/test_execution_claim.py`) passes.

**Ship when:**
- none; the deliverable is repository-internal evidence documentation. Provider adoption waits on the upstream capability and routes through the origin row's review date 2027-02-19 re-probe (prose, not a task).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Documentation:**
- docs/history/release-evidence/session-status-provider/codex.md (Task 1)
- docs/history/release-evidence/session-status-provider/codex.md (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/session_status.py`; reason: the provider contract's vocabulary and refusal posture are unchanged by this plan, so no code line is touched.
- `.ai-playbook/facts.md`; reason: no `session_status_command` binding ships (assumption above).
- `scripts/test_execution_claim.py`; reason: no new test cells (decision receipt); the suite is a validation command, not an edit target.

## Validation Commands

Authoring-time record (rule 29), 2026-11-20, over the authored plan bytes at the authoring worktree: em-dash fixer full mode 0 substitutions (OUTCOME: pass); check-no-em-dash.sh touched OUTCOME: pass; scan-public-hygiene.sh OUTCOME: pass; plan_readiness.py --pre-round OUTCOME: pass (structural clean; review record not consulted); focused gateway suite green at authoring (baseline, no new cells); rule 22 mechanical audit: bash -n over the Validation Commands block passes; rule 19 RED-today evidence: this plan prescribes no forbidden-phrase sweep, so none applies. Round-start state for r1: the wip commit carrying the final authored bytes is this plan's round_start_commit anchor, verified by path and byte digest before the first review round.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
# The refusal-posture reproduction: the recorded 2026-11-19 command, still refusing today.
python3 scripts/session_status.py .ai-playbook/facts.md 01a1f00b-aa83-7302-beb4-04360f9747d5 > /tmp/ss-out.txt 2> /tmp/ss-err.txt; RC=$?
[ "$RC" -ne 0 ] || { echo "provider query must keep refusing"; exit 1; }
grep -q "OUTCOME: fail" /tmp/ss-out.txt || { echo "stdout must read OUTCOME: fail"; exit 1; }
grep -q "session_status_command not configured" /tmp/ss-err.txt || { echo "refusal line drifted"; exit 1; }
# The mapping and protocol sections landed exactly once each.
test "$(grep -c 'App-server status vocabulary mapping' docs/history/release-evidence/session-status-provider/codex.md)" -eq 1 || { echo "needle: mapping heading count != 1"; exit 1; }
test "$(grep -c 'Re-evaluation protocol' docs/history/release-evidence/session-status-provider/codex.md)" -ge 1 || { echo "needle: protocol heading missing"; exit 1; }
# The focused gateway suite keeps the refusal cells green.
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_execution_claim.py -q || { echo "gateway suite failed"; exit 1; }
```

### Task 1: Fail-closed vocabulary mapping in the evidence record

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared); referenced, never restated.

Files:
- docs/history/release-evidence/session-status-provider/codex.md

- [x] Mapping-section witness: given the evidence record after the edit, expects a new `App-server status vocabulary mapping` section placed below the existing verdict and posture sections, containing one explicit disposition line per status of the observed union (`notLoaded`, `idle`, `systemError`, `active`), each resolving to `unresolved` today [class: IMPLEMENTATION_REQUIRED]
- [x] Prohibited-inference witness: given the mapping section, expects an explicit prohibited-inference list naming each forbidden terminal evidence class (`task_complete` transcript events, `notLoaded`, thread unavailability, file presence or recency, task completion, absence of a live process), each with a one-line reason, covering the origin row's prohibition sentence with no gap [class: IMPLEMENTATION_REQUIRED]
- [x] Corroboration-definition witness: given the mapping section, expects the independent-corroboration definition from Terms restated operationally: what counts as a first leg (an upstream status value or terminal event read for the exact queried ID), what counts as a second leg, and the rule that neither leg alone may be process absence, file recency, or task completion [class: IMPLEMENTATION_REQUIRED]
- [x] Fail-closed-default witness: given a hypothetical upstream release adding a status value outside the observed union, expects the mapping section's default rule to assign it `unresolved` until a protocol run maps it with corroborated evidence [class: IMPLEMENTATION_REQUIRED]
- [x] Verdict-untouched witness: given the edited record, expects every pre-existing verdict, posture, and refusal-quote line byte-identical to the 2026-11-20 authoring-time bytes (verified by diff: the edit only adds sections below the recorded verdict), no recorded line edited or reflowed [class: REPOSITORY_TEST]
- [x] Commit: `docs: record the fail-closed app-server status vocabulary mapping` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Re-evaluation protocol and provider-acceptance criteria

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared); referenced, never restated.

Files:
- docs/history/release-evidence/session-status-provider/codex.md

- [x] Protocol-section witness: given the evidence record after the edit, expects a `Re-evaluation protocol` section with the ordered probe steps re-deriving the exact test session ID from the retained primary manifest's `run_session_id` field, re-probing `thread/read` for that exact ID, re-running the corroboration legs, and recording the probe timestamp, Codex CLI version, and verdict in this record, matching the recorded 2026-11-19 probe's shape [class: IMPLEMENTATION_REQUIRED]
- [x] Acceptance-criteria witness: given the protocol section, expects the provider-acceptance criteria stated as a single decision rule: accept a provider only when the exact-ID surface echoes the queried ID and emits a contract-vocabulary status whose `terminal` value is independently corroborated; every other result keeps the unsupported verdict and the refusal posture [class: IMPLEMENTATION_REQUIRED]
- [x] Trigger witness: given the protocol section, expects the re-probe triggers named with their record-update duty, the duty rewriting the vocabulary-mapping table in the same recorded edit when the observed union changed shape so no stale table sits beside a newer verdict: an upstream Codex CLI change exposing new thread status values or terminal events, and the standing review date 2027-02-19 from the origin row [class: IMPLEMENTATION_REQUIRED]
- [x] Refusal-reproduction witness: given the Validation Commands block run at execution, expects the provider query to exit non-zero with stdout `OUTCOME: fail` and the recorded unconfigured-provider refusal line on stderr, byte-identical to the recorded posture [class: REPOSITORY_TEST]
- [x] Commit: `docs: record the app-server status re-evaluation protocol` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-19-codex-app-server-terminal-status-semantics.md`: executed by this plan; the evidence record now maps every observed app-server status to `unresolved` and records the exact-ID re-evaluation and corroboration protocol. The operator explicitly waived the failing maintenance-pins validation for this plan's continuation; the pin gate remained failed and was not represented as passed. The separate pin-owner item `docs/history/backlog/2026-11-20-pins-red-step12-digest-probe.md` remains open and unresolved.
