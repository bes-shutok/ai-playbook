---
worth: yes
reason: a landed plan carried an unrendered YYYY-MM-DD placeholder in its Plan review record header line and the readiness gate passed it anyway (the gate reads the reviews directory, not the plan's own pointer field), the executor repairing the pointer in the exec rider, so the coverage gap (no placeholder lint on plan header fields) is witnessed for the admission protocol's external-incident bar
where: scripts/plan_readiness.py (plan header field reads)
added: 2026-12-09
seen: 1
level: cause
---
# Plan readiness passes an unrendered template placeholder in a plan header

## Observed versus expected

Observed: a peer-authored plan landed with `Plan review record: .ai-playbook/reviews/YYYY-MM-DD-plan-review-...-r*.md` in its header, the date left as the authoring template's unrendered placeholder while the real r-series records existed under their dated path; plan_readiness passed the plan (its certification reads the reviews directory directly, not the plan's pointer field), and the executing session discovered the defect at pick time and repaired the pointer in its archive rider. Expected: a plan header field that names a path either holds a resolvable value or the certification surfaces the unresolvable placeholder as a plan defect at PRE-STEP, before dispatch.

## Why it keeps happening

The readiness gate certifies dispatchability through the review series' actual records, so a stale or placeholder pointer does not block it; nothing reads the pointer field for well-formedness. A placeholder lint (fail a header field whose value contains an unrendered template token such as an all-caps date) is a mechanical candidate, but machinery admission requires an incident from a project other than this repository or an answered question; this row records the in-repo witness and the candidate shape so the next external incident or operator answer can promote it under the admission protocol.
