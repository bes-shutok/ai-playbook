# Plan: Interactive ad-hoc focused-review-panel mandate

Backlog origin: docs/history/backlog/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md
Driving force: code-quality + external (operator direction 2026-11-21, origin row Filed line)
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-interactive-adhoc-landing-no-panel-mandate-p763c4b25-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (a8250f245)
Authoring claim: 2026-11-21-interactive-adhoc-landing-no-panel-mandate.md (session sess_bcebffcd-f494-4e07-a26a-1677dc836039)

## Terms

- Interactive operator-directed ad-hoc change: a same-session change ordered by the operator outside the exec lane's Ad-hoc backlog arm run (no EXEC-PROMPTS entry, no arm flow).
- Machinery: enforcement surfaces an agent run executes or routes through: gates, validators, scripts, hooks.
- Operative text: tracked text that steers agent work: skill files, guidelines, maintenance modules.
- Ad-hoc backlog arm: the exec lane's ad-hoc path bullet in `agents/skills/maintenance/decisions.md`, owning the panel semantics and receipt shape this plan references.
- `Ad-hoc-panel-pass` receipt: the arm's machine-checkable landing receipt line naming the review record path and the reviewed bytes' source digest.
- Focused doing-code-review panel: the panel of record over a change delta that writes its staging record and folds blocking findings before the work claims done.
- Machinery admission protocol: the AGENTS.md section owning the admission fields every blocking addition cites.

## Why

The 2026-11-21 interactive operator-directed ad-hoc memory-guard landing shipped gates but no review panel; the post-hoc panel found two real blocking defects. The exec lane's ad-hoc path already mandates that panel; the interactive path inherits no duty. One guidelines bullet extends the same duty to the interactive path before its work claims done.

## Gist & Examples

TLDR: One AGENTS.md bullet mandates the focused review panel for interactive operator-directed ad-hoc changes to machinery or operative text, closing the witnessed no-panel landing gap.

Before: the 2026-11-21 memory-guard landing (24e89c826) ran its gates but no panel; the operator challenged after the fact, and the post-hoc panel's two blocking findings were both real defects fixed post-landing (edb98cfb6).
After: the next interactive operator-directed ad-hoc change to machinery or operative text runs the focused doing-code-review panel over the full change delta with blocking findings folded first before the work claims done, and its landing commit carries the arm's `Ad-hoc-panel-pass` receipt.

## Outcome

An interactive operator-directed ad-hoc change to machinery or operative text can no longer claim done without the focused review panel the exec lane already mandates.

- The mandate lives as one bullet in AGENTS.md's Machinery admission protocol section with its admission fields, so the duty and its admission sit adjacent.
- Landing commits on the interactive path carry the arm's `Ad-hoc-panel-pass` receipt shape, so the reviewed bytes stay linked to the landing.
- Trivial docs fixes with no machinery or operative-text content stay outside the mandate, so the blast radius stays bounded.

Gate delta: adds one prose-only blocking review-layer duty (a focused panel before done on the interactive operator-directed ad-hoc path; declared per the review-layer duty rule, not one of the five counted classes) and adds no script, gate engine, fence, refusal class, protocol field, or schema field; removed refusals, checks, or fields: none. Duty witness: the memory-guard incident row's `## Disposition` section (`docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md`), recording the 2026-11-21 operator challenge, the post-hoc three-lens panel over the unpanelled landing, and its two real blocking findings fixed post-landing in edb98cfb6. Admission fields ride the inserted bullet itself (incident row `docs/history/backlog/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md`, expected catch frequency, false-positive cost, review 2027-02-21). Guard liveness ledger at authoring time: catches=30, incidents=49 (the `TOTAL` row of `python3 scripts/gate_liveness_ledger.py show`, 2026-11-21). Follow-up disposition: enforcement beyond this text mandate is not planned; a future witnessed no-panel interactive ad-hoc landing routes through a new machinery admission origin row with its own admission fields, never an extension of this plan.

## Assumptions

- assume the plan edits only `AGENTS.md`; basis: the dispatch entry's scope arms (1)-(5) name one repository-guidelines bullet and no other surface.
- assume no enforcement script or checker is added; basis: entry scope arm (5) and the entry's rejected alternative rejecting a second panel surface.
- assume the panel of record is the doing-code-review focused panel referenced by path; basis: the Ad-hoc backlog arm bullet in `agents/skills/maintenance/decisions.md` and the entry's rejected alternative keeping a duplicate surface out.
- assume trivial docs fixes stay outside the mandate; basis: entry scope arm (3).
- assume the origin row stays in place during authoring; basis: the plans skill Plan Lifecycle places the covered flip and deletion at the execution completion pass.
Decision points requiring a grill: panel-mandate placement: AGENTS.md `## Machinery admission protocol` section selected over the `## Commit & Pull Request Guidelines` ad-hoc bullet, maintenance-selected receipt recorded 2026-11-21 in the requirements buffer (the mandate is itself a blocking ceremony whose admission fields that section requires adjacent, and the memory-guard Disposition cites that protocol's explicit-approval clause as the operator-directed authorization form), affects Task 1

## Standing constraints

- Skill-text anti-growth: the incident is cited in at most one line (the admission-fields line); no narrative lands in operative text; no skill file is edited.
- The mandate references the arm's panel semantics by path (`agents/skills/maintenance/decisions.md`); never restate them.
- Introduce no em-dash into `AGENTS.md` (the file is em-dash-clean at authoring time, 2026-11-21).

## Evaluation Criteria

**Quality dimensions:**
- correctness: every mandate obligation (trigger, panel duty by reference, receipt, blast-radius scope, admission fields) present in the Machinery admission protocol section, pinned by the validation block
- minimal-growth: the run's diff touches only `AGENTS.md` and inserts exactly one bullet
- maintainability: panel semantics referenced by path, never restated; the incident cited in one line

**Done when:**
- the validation block exits 0: section extractor green, all obligation pins green, review-date count gate green, both gate scripts exit 0
- `AGENTS.md` stays whole-file em-dash clean
- the public hygiene scan exits 0

**Ship when:**
- adoption is witnessed by the next interactive operator-directed ad-hoc machinery or operative-text change running the panel and landing with the receipt (human-owned usage; no deploy condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `AGENTS.md` (Task 1)

**Tests:**

(none; the change is guidelines text and its verification is the validation block)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/**`; reason: the panel semantics are referenced by path, never edited (no skill text changes)
- `scripts/**`; reason: enforcement beyond the text mandate is rejected by the origin (entry scope arm 5)
- `docs/history/backlog/**`; reason: authoring-lane surfaces; the origin row's covered flip and deletion belong to the execution completion pass, not a task

## Validation Commands

```bash
# Plan-specific validation (repo-local scripts; interpreter per extension).
# Pins are region-scoped to the Machinery admission protocol section; each
# span had zero hits there at authoring time (2026-11-21), so each fails
# today and flips green exactly when Task 1 lands (RED-today recorded in the
# Validation preamble below).
cd "$(git rev-parse --show-toplevel)" || { echo "FAIL: not a repo root"; exit 3; }
test -f AGENTS.md || { echo "FAIL: AGENTS.md missing"; exit 1; }
SEC="$(awk '/^## Machinery admission protocol$/{f=1;next} /^## /{f=0} f' AGENTS.md)"
test -n "$SEC" || { echo "FAIL: Machinery admission protocol section not found"; exit 1; }
for span in \
  "Interactive operator-directed ad-hoc changes" \
  "blocking findings folded first" \
  "Ad-hoc-panel-pass" \
  "agents/skills/maintenance/decisions.md" \
  "2026-11-21-interactive-adhoc-landing-no-panel-mandate.md" \
  "trivial docs fixes"; do
  printf '%s' "$SEC" | grep -qF "$span" || { echo "FAIL: obligation span missing from section: $span"; exit 1; }
done
DATE_COUNT="$(printf '%s' "$SEC" | grep -oF '2027-02-21' | wc -l | tr -d ' ')"
test "$DATE_COUNT" -eq 1 || { echo "FAIL: review-date admission count in section: $DATE_COUNT (want 1)"; exit 1; }
# Verbatim-exactness pin: the section's last bullet is byte-identical to the
# plan's own prescribed artifact (the plan file is the canonical carrier; the
# self-reference is intentional). Fence literals are built at run time.
BT="$(printf '\140\140\140')"
PLAN_ART="$(awk -v bt="$BT" -v open="${BT}markdown" '$0 == open {f=1;next} $0 == bt {if(f){exit}} f' docs/history/plans/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md | head -1)"
SEC_LAST="$(printf '%s' "$SEC" | grep '^- ' | tail -1)"
test -n "$PLAN_ART" || { echo "FAIL: prescribed artifact extraction empty"; exit 1; }
test "$SEC_LAST" = "$PLAN_ART" || { echo "FAIL: inserted bullet not byte-identical to the plan's prescribed artifact"; exit 1; }
bash scripts/check-no-em-dash.sh file AGENTS.md || { echo "FAIL: em-dash gate on AGENTS.md"; exit 1; }
bash scripts/scan-public-hygiene.sh || { echo "FAIL: public hygiene scan"; exit 1; }
echo "VALIDATION PASS"
```

### Task 1: Mandate the focused review panel for interactive operator-directed ad-hoc changes

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `AGENTS.md`

- [ ] Insert as the final bullet of the `## Machinery admission protocol` section of `AGENTS.md` exactly the one-bullet mandate prescribed verbatim in this task's fenced artifact below, with no other line added to or removed from the section [class: IMPLEMENTATION_REQUIRED]
- [ ] Scope witness: the inserted bullet names the trigger (interactive operator-directed ad-hoc changes to machinery or operative text), the panel duty by reference to the Ad-hoc backlog arm, the `Ad-hoc-panel-pass` receipt on landing commits, the trivial-docs-fix exclusion, and the four admission fields, all within the one bullet [class: IMPLEMENTATION_REQUIRED]
- [ ] Containment witness: the run's diff touches no path other than `AGENTS.md`, and no new script or checker file exists [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the plan's Validation Commands block: expect the section extractor green, all six span pins green, the review-date count green, the verbatim-exactness pin green, and both gate scripts exit 0 [class: REPOSITORY_TEST]
- [ ] Commit: `guidelines: mandate focused review panel for interactive operator-directed ad-hoc changes` [class: IMPLEMENTATION_REQUIRED]

The prescribed bullet (exact bytes; insert as one bullet line, em-dash-free):

```markdown
- Interactive operator-directed ad-hoc changes (a same-session change ordered by the operator outside the exec lane's Ad-hoc backlog arm) to machinery or operative text (gates, validators, scripts, hooks; skill files, guidelines, maintenance modules) claim done only after a focused doing-code-review panel over the full change delta with blocking findings folded first, per that arm's panel semantics (`agents/skills/maintenance/decisions.md`), never restated here, and where the interactive path lands commits each landing commit carries the arm's `Ad-hoc-panel-pass` receipt line in the arm's shape; trivial docs fixes (pure typo, wording, or formatting with no machinery or operative-text content) stay outside. Admission (2026-11-21, operator direction "We should never do ad-hoc changes without focused review panel"): incident row `docs/history/backlog/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md`, expected catch frequency every interactive machinery or operative-text ad-hoc landing (rare but load-bearing), false-positive cost one panel round on a small change bounded by the blast-radius scope, review 2027-02-21.
```

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md`: covered by this plan. The one-bullet mandate landed in AGENTS.md's Machinery admission protocol section (landing commit a8250f245); the row is deleted in this completion pass per the covered-row lifecycle.
