# Plan: Codex provider verdict record residuals

Backlog origin: docs/history/backlog/2026-11-19-codex-provider-verdict-record-residuals.md
Driving force: code-quality
Plan review record: .ai-playbook/reviews/2026-11-22-plan-review-codex-provider-verdict-record-residuals-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (049e43eb487bce2855bad8fe7de290f64fcdea12)
Authoring claim: 2026-11-19-codex-provider-verdict-record-residuals.md (session sess_1771bffd-090e-49e5-95e4-b1b056f4c464)

## Terms

- **The corrected plan:** the executed, archived plan `docs/history/plans/completed/2026-11-19-codex-incomplete-run-owner-status-unavailable.md` (pre-archive path `docs/history/plans/2026-11-19-codex-incomplete-run-owner-status-unavailable.md`, `Executed: c226f8acc093f8f4011e1afb97a0a3ad2bfbfa04`), whose Task 2 acceptance text carries the two certification residuals; the executed plan's landing restructured the authoring-time Task 1 into the probe and verdict tasks, and the residual rows were filed under that pre-execution numbering as Task 1.
- **Correction record:** the durable tracked record this plan adds at `docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md`; it states the corrected reading of the two Task 2 acceptance items and never modifies the corrected plan's bytes.
- **Certification residuals:** the two Low non-blocking findings of the corrected plan's r2 certification round (grouped-status attribution; unsupported-arm field enumeration), routed to the origin row by the certification-residual duties. The r2 review record is session-local (gitignored reviews home), so this plan and the correction record carry the findings' substance.
- **Supported arm / unsupported arm:** the corrected plan's two verdict shapes for the session-status provider: `supported` (a contract-valid exact-ID provider is bound and smoke-verified) or `unsupported` (no inspected surface qualifies; the existing refusal stands as the documented posture). The executed run took the unsupported arm; `docs/history/release-evidence/session-status-provider/codex.md` is its evidence record of record.
- **Refusal bundle:** the provider query's recorded refusal output (command, exit status, full stdout and stderr, and the no-JSON-response note), as the evidence record's refusal reproduction section records it.
- **Byte gate:** `scripts/check-no-em-dash.sh`, the repository byte policy gate whose scan this plan's Standing constraints cite.

## Why

Two r2 Low certification residuals left the archived plan's Task 2 acceptance text reading two ways: its grouped-status exclusion cites a reason the deleted origin row never carried, and its pinned-field enumeration reads as literally unsatisfiable in the unsupported arm. Archived task checklists stay byte-identical after archive, and the registry's amendment route needs a user-approved audit note this unattended lane cannot mint, so the corrections land as a durable record beside the provider evidence instead of a plan-text edit.

## Gist & Examples

TLDR: a durable correction record resolves the archived plan's two Task 2 wording ambiguities, keeping the executed archive byte-identical, because the residuals are wording defects in executed history (code-quality).

Before: a reader of the completed plan's Task 2 Grouped-status exclusion checkbox finds "with the origin row's reason", but the cited origin row never mentioned grouped status (the row is deleted; its disposition lives on the completed plan). The Evidence record checkbox pins "the configured executable path with its SHA-256" and "exit status and full JSON response" unconditionally, while the executed unsupported record recorded the provider-identity and provider-response values as absent, and did: "Configured executable path: absent", "JSON response: none", with the refusal bundle verbatim including its exit status of 1.

After: `docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md` states that the grouped-status rejection's citation of record is the corrected plan's own Terms entry ("rejected here: a grouped UI status, not the exact-ID JSON response the contract requires"), and that the provider-identity and provider-response values (the configured executable path with its SHA-256; the provider JSON response) are supported-arm-only, recorded as absent in the unsupported arm while the refusal bundle is recorded verbatim including its exit status, the unsupported Done-when bullet being the completion bar. The archived plan bytes are unchanged.

Edge cases: a future supported-arm execution reads the record and binds the fields normally; a future unsupported-arm execution reads the record and judges completeness by the unsupported shape; a reader auditing the archive against the certification round finds the residuals' corrected readings without any claim that the executed text changed.

## Outcome

The archived plan's two Task 2 certification residuals get a durable, self-contained corrected reading without touching executed history.

- The correction record exists, carries both corrected readings in full, and states that the archived plan's bytes are unchanged.
- The grouped-status rejection cites one authority everywhere: the corrected plan's own Terms entry.
- An unsupported-arm reader has an explicitly satisfiable completeness bar: the provider-identity and provider-response values recorded as absent, the refusal bundle verbatim including its exit status.

Gate delta: none (no gate, fence, refusal class, protocol layer, schema field, or dispatch-pausing condition is added or removed; a prose-only documentation record).

Follow-up disposition: none; the corrections are terminal documentation with no anticipated leads.

## Assumptions

- The archived plan stays byte-identical. Simpler-design comparison, evidence-based: an in-place two-sentence amendment of the completed twin was rejected because the lifecycle archive rules restrict post-archive body edits to the disposition section and marked backfill records, and the registry's amendment route needs a user-approved audit note no unattended lane can mint; a lessons-corpus entry was rejected because that corpus is for lessons, not corrections of record; the correction record beside the provider evidence record needs no registry row (evidence docs carry none, precedent: `codex.md` itself) and no approval gate.
- The executed run already satisfies the corrected reading: `docs/history/release-evidence/session-status-provider/codex.md` records the unsupported shape with the provider-identity and provider-response values absent (the configured executable path, its SHA-256, and the provider JSON response), the refusal bundle verbatim including its observed exit status of 1, so the record changes no recorded behavior.
- The origin row `docs/history/backlog/2026-11-19-codex-provider-verdict-record-residuals.md` is the residuals' durable routing record; after this plan's execution landing its disposition lives on this plan's completed twin, and the correction record cites the row only as historical routing provenance.

Decision points requiring a grill: none remain.

## Standing constraints

- The corrected plan's archive twin `docs/history/plans/completed/2026-11-19-codex-incomplete-run-owner-status-unavailable.md` must remain byte-identical for the whole run; no task edits it.
- Plan and record bytes carry no em-dash characters (the byte gate's policy, U+2014).

## Evaluation Criteria

**Quality dimensions:**
- correctness: every corrected reading matches the certification findings' substance and the completed plan's actual Terms text, verified by direct read at execution, not memory
- self-containedness: the correction record resolves both ambiguities without requiring the gitignored certification review record

**Done when:**
- the correction record exists at the pinned path, carries both corrections in full, and states the archive-unchanged fact
- the archived twin is byte-identical to main at closeout
- the em-dash scan and the public hygiene scan exit 0 over the new file

**Ship when:**
- none; repository-internal documentation record

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Documentation:**
- `docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md` (Task 1) *(new)*

**Tests:**
- none; verification runs through the Validation Commands block (Task 1)

**Out of scope; reject unless plan-related:**
- `docs/history/plans/completed/2026-11-19-codex-incomplete-run-owner-status-unavailable.md`; protected: the corrected archive twin stays byte-identical per Standing constraints
- `docs/history/release-evidence/session-status-provider/codex.md`; the executed evidence record of record, unaffected
- `scripts/` and `agents/`; wording-only residuals add no machinery

## Validation Commands

```bash
test -f docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md || { echo "correction record missing" >&2; exit 1; }
grep -q "rejected here: a grouped UI status, not the exact-ID JSON response the contract requires" docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md || { echo "grouped-status citation missing" >&2; exit 1; }
grep -q "supported-arm-only" docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md || { echo "supported-arm-only qualifier missing" >&2; exit 1; }
grep -q "Exit status: 1" docs/history/release-evidence/session-status-provider/codex.md || { echo "exit-status evidence missing" >&2; exit 1; }
grep -q "Configured executable path: absent" docs/history/release-evidence/session-status-provider/codex.md || { echo "absent-path evidence missing" >&2; exit 1; }
grep -q "bytes are unchanged" docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md || { echo "archive-unchanged statement missing from record" >&2; exit 1; }
grep -q "residual checkboxes under Task 2" docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md || { echo "task-renumbering statement missing from record" >&2; exit 1; }
grep -q "Exit status: 1" docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md || { echo "record exit-status statement missing" >&2; exit 1; }
grep -q "Configured executable path: absent" docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md || { echo "record absent-path statement missing" >&2; exit 1; }
git diff --exit-code main -- docs/history/plans/completed/2026-11-19-codex-incomplete-run-owner-status-unavailable.md || { echo "archived twin bytes drifted from main" >&2; exit 1; }
bash scripts/check-no-em-dash.sh file docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md || { echo "em dash found in record" >&2; exit 1; }
bash scripts/scan-public-hygiene.sh || { echo "public hygiene scan failed" >&2; exit 1; }
```

### Task 1: Land the correction record

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md` *(new)*

- [x] The correction record exists at the pinned path and opens with a header naming the corrected plan in both path forms, the certification-residual provenance, a statement of the task renumbering (the executed archive carries the two residual checkboxes under Task 2; the residual rows were filed as Task 1 under the pre-execution numbering), and a line stating the archived plan's bytes are unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Correction 1 (grouped-status attribution) is present in full: the rejected grouped agent-center surface's citation of record is the corrected plan's own Terms entry ("rejected here: a grouped UI status, not the exact-ID JSON response the contract requires"); the deleted origin row never carried a grouped-status reason [class: IMPLEMENTATION_REQUIRED]
- [x] Correction 2 (pinned-field shape) is present in full: the provider-identity and provider-response values (the configured executable path with its SHA-256; the provider JSON response) are supported-arm-only and recorded as absent in the unsupported arm, while the refusal bundle is recorded verbatim including its observed exit status, the unsupported Done-when bullet being the completion bar [class: IMPLEMENTATION_REQUIRED]
- [x] The record states the executed run already complies with the corrected reading (the evidence record's unsupported shape recorded the provider-identity and provider-response values as absent, `Configured executable path: absent`, and the refusal bundle verbatim, including `Exit status: 1`), so no recorded behavior changes [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands block from the repository root, expecting every line to exit 0; Commit: `docs: add codex plan Task 2 correction record` [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

Former origin: `docs/history/backlog/2026-11-19-codex-provider-verdict-record-residuals.md` (deleted in this completion pass; its two certification-residual items are this plan's executed scope, delivered as the durable correction record `docs/history/release-evidence/session-status-provider/codex-plan-task2-corrections.md` beside the provider evidence record, per the plan's Outcome; the origin row is cited as historical routing provenance only, and its durable citation home is this completed twin).
