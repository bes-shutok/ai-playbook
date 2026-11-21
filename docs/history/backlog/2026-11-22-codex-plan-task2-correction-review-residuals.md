# Backlog: Codex plan Task 2 correction record review residuals

- **Filed:** 2026-11-22, plans authoring closeout (plan 2026-11-22-codex-provider-verdict-record-residuals, r3 certification round)
- **Status:** open
- **Workflow:** backlog
- **Priority:** low
- **Class:** fix-class (docs precision)
- **Origin class:** certification residual routing
- **Witness:** the r3 review record `.ai-playbook/reviews/2026-11-22-plan-review-codex-provider-verdict-record-residuals-p35b5aaf1-r3.md` (gitignored reviews home; this row is the durable copy per the terminal certification duties)
- **Dedup probe:** backlog and PLAN-PROMPTS grep found no open row naming the correction record's validation anchoring or its registry glossary referent; the covering plan certifies without folding these two non-blocking findings, so no covering plan names this surface.

## Problem

Two non-blocking findings from the certification round, consequence-bearing residuals routed here per the certification-residual duties (the certification round folds blocking findings only; its non-blocking findings never force a re-round or a plan fold):

1. The plan's twin byte-identity Validation line resolves its pathspec cwd-relative, so run from a repository subdirectory it diffs nothing and exits 0 into its guard as a silent pass (verified empirically); validation-authoring-rules rule 13 mandates the in-block anchored form for cwd-dependent checks, and the completed twin's own Validation block anchors with `REPO="$(git rev-parse --show-toplevel)"` plus `cd "$REPO"`.
2. "the registry's amendment route" (Why first paragraph and the Assumptions comparison) names the plan registry authority without a Terms entry, leaving the dictionary-coverage referent of the plan's core design decision unresolved for a reader auditing the rejected-alternative comparison.

## Expected

A future edit of the correction-record plan (or its execution run) anchors the byte-identity line with the rule-13 in-block anchor form and adds a Terms bullet naming the registry authority the two prose uses mean; the certified plan bytes stay frozen (the findings are non-blocking residuals, never a re-round or fold).

## Suggested fix

Two small edits on `docs/history/plans/2026-11-22-codex-provider-verdict-record-residuals.md` (or its completed twin after execution): add the rule-13 `REPO`/`cd` anchor lines at the top of the Validation Commands block; add a one-line Terms bullet defining the plan registry and its user-approved audit-note amendment route. No machinery.
