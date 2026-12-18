---
name: review-staging
description: >
  Gold-source spec for review records: file naming under {reviews_dir} and
  the plain Markdown layout.
---

# Review Staging (Gold Source)

A review record is one plain Markdown file. No script validates the record file itself (the ad-hoc landing checker audits landing messages against the receipts that cite records, never the record bytes). A record that documents reviewed bytes for a receipt-bearing landing carries exactly one canonical digest line, `Source digest: <sha256>` - the sha256 of the exact reviewed bytes, for example the diff a landing receipt cites, recomputable from the record's stated base and tree; no sidecar, seal, or ledger accompanies the record. The reader of a record is a person or the next review round.

## Documentation paths

Read `{reviews_dir}` from the opening TOML block in `.ai-playbook/facts.md` (see `using-skills` Step 0). When the key or file is absent, stop and name the gap. Never guess a location. Create `{reviews_dir}` if it does not exist.

Do not use `docs/tmp/` for the review record. Use `{tmp_dir}` only for scratch files.

## File naming

`{reviews_dir}/YYYY-MM-DD-<review-kind>-<artifact-slug>-<mode_or_round>.md`

- `<review-kind>` is a short stable token, for example `confluence-review`, `rfc-review`, `plan-review`, `branch-review`, `code-review`.
- `<artifact-slug>` is the caller slug. For a plan review it is the plan file name without its date prefix, in lowercase. `scripts/plan_readiness.py` matches plan-review records whose file name ends `*-plan-review-<slug>[-p<8-lowercase-hex>]-r<N>.md`; the bracketed segment is the optional bounded legacy continuation form, and other infixes do not match.
- `<mode_or_round>` is `r1`, `r2`, and so on, or `light`, `full`, `review-local`. It must not collide with another file of the same day.

One review pass writes one file. A new round writes a new file with the next `r<N>`. Read the earlier rounds before you write a new one. Do not copy a round into a sibling file for another lens.

## Layout

```markdown
# <Review Type>: <artifact title> (r1)

## Metadata
- Type: Plan Review
- Date: 2026-11-22
- URL or Artifact: <path or URL>
- Round: r1
- Panel: <worker ids, or "solo">
- Findings: 2 (1 blocking)

## Findings

### Critical
None.

### High

#### F1. <short title>
- **Severity**: High
- **Blocking**: true
- **Consequence**: <the harm that follows>
- **Anchor**: <section, file and line, or quoted text>
- **Workers**: <worker ids that reported it>
- **Triage**: pending

#### Comment (posted as-is when approved)
<Self-contained text for the author. Say what to change.>

#### Analysis (not posted)
<How you checked it and why the severity is right.>

### Medium
None.

### Low
None.

## Summary
<Two to five lines: what was reviewed, what blocks, what was dropped.>

Verdict: ready=no
```

Rules:

- Severity groups appear in the order Critical, High, Medium, Low. Within a group, order by ascending finding ID. Do not reorder after triage; move a finding only when its severity changes.
- `Blocking` is independent of severity. A round is clean when no unresolved finding has `Blocking: true`.
- The last line of `## Summary` is exactly `Verdict: ready=yes` or `Verdict: ready=no`. `ready=yes` means zero unresolved blocking findings. `scripts/plan_readiness.py` reads the last `ready=` token in the file.
- Each finding has a Comment and an Analysis. Review text follows `agent_workflow_guidelines.md` §45.10 (PR/review comment row). Keep Comment to code, contract, or behavior only. Keep finding IDs, follow-up tickets, and triage history in Analysis; never post it.
- Use inline backticks for short snippets. Keep a fenced snippet free of heading-like lines.
- Triage values: `pending`, `fixed`, `dropped`, `deferred`. Update the Triage line in place. Record a dropped or deferred finding with one line of reason in its Analysis. `deferred` is valid only for a finding that is not related to the reviewed change (see `receiving-review`, Backlog admission); its Analysis line starts with `not related:` and names why. A related valid finding is `fixed`; `dropped` with reason `not important now` when it is not rule-backed and not blocking (a related blocking finding is fixed, re-evaluated for blocking, or sent to the user, per `receiving-review`); `dropped` with reason `operator decision` after the operator declines it; or held `pending` when it is rule-backed and its fix needs a design decision.
- Add optional lines only when they help the next reader: `Depth`, `Domains`, `Last fix commit`, `Reviewed PR base identity`, `Reviewed PR head identity`, `Source` tag (`[Prose]`, `[Premortem]`, `[Code]`).

## Inputs from the caller skill

1. `review_type` (for example `Plan Review`, `RFC Review`, `Branch Review`, `PR Review`, `Confluence Review`) and the artifact title.
2. The artifact slug and the mode or round.
3. A list of findings with severity (`Critical`, `High`, `Medium`, `Low`), blocking flag, consequence, anchor, comment, and analysis.

## Severity

All callers use `review-agents/severity-calibration.md`. Severity is the harm if the issue ships. Do not raise severity to make a finding blocking.

## Discarded findings

Keep a short list under `## Summary` of raw findings you did not stage, with one reason each: `duplicate`, `already-mitigated`, `false-positive`, `out-of-scope`, `prior-review`, `insufficient-evidence`, `noise`, `invalid-anchor`, `agent-failed`. A dropped finding that the same round raised twice names the staged finding it merged into.

## Output discipline

The record is the deliverable. Write it before you report results or post comments. If a caller posts comments right away, the record is still written first.

## Integration Points

| Consumer skill | Record path | Notes |
|----------------|-------------|-------|
| `review-plan` | `{reviews_dir}/YYYY-MM-DD-plan-review-<slug>-r<N>.md` | Final line is the verdict line. `scripts/plan_readiness.py` reads it. |
| `plans` (Plan Quality Gate) | same | Folds findings, then runs the next round. |
| `doing-code-review` | `{reviews_dir}/YYYY-MM-DD-PR-*` or `{reviews_dir}/YYYY-MM-DD-<plan-slug>-code-review-r<N>.md` | One file per round. |
| `review-loop` | same as `doing-code-review` with `-r<N>` | Each round writes its own file. |
| `receiving-review` | Updates the existing record | Updates the Triage line of each finding. |
| `review-reconciliation` | Supplements the record or the caller note | Adds recurrence evidence; never rewrites a round. |
| `rfc-design` | `{reviews_dir}/YYYY-MM-DD-rfc-review-<slug>-<mode>.md` | Same layout. |
| `review-confluence-doc` | `{reviews_dir}/YYYY-MM-DD-confluence-review-<slug>.md` | Same layout; set the `Source` tag. |
| `execute-plan` Phase 3 | `{reviews_dir}/YYYY-MM-DD-<plan-slug>-code-review-r<N>.md` | Not `-plan-review-r`. |
