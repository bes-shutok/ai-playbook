---
worth: yes
reason: the lean-check counter consumes no operator input, so an operator's in-chat sanction of net growth cannot mechanically pass the gate, and a sanctioned landing parks without a tracked unblock path
where: scripts/cause_check.py
added: 2026-12-06
for:
  - docs/history/questions/2026-12-07-lean-check-growth-approval.md
seen: 1
level: cause
plan: docs/history/plans/2026-12-07-lean-check-operator-approval-input.md
---

# Backlog: lean-check has no operator-ack surface for in-chat net-growth sanctions

**Skill/step:** `scripts/cause_check.py lean-check`, the anti-growth landing gate (its counter and flag surface).

## Observed versus expected

Observed 2026-12-06: the operator approved a one-line net growth in chat for a parked landing whose plan surfaces read net plus-one; the lean-check counter sums added-minus-removed diff lines only and exposes no ack flag and no ack file, so the approval had no mechanical input path, the gate stayed unedited under the bounded-repair rule, and the landing parked pending byte payment or a new mechanism. Expected: a sanctioned growth is consumable by the gate that blocks it, either through an explicit operator-ack input (flag plus operator-owned ack file, mirroring the memory guard's admission pattern) or through a documented byte-payment-only rule that names the ack surface as out of scope.

## Candidate directions

1. Add `--operator-ack` plus an operator-owned ack file to lean-check, mirroring the memory guard's operator-ack admission pattern. Admission witness: this incident plus the recorded verbatim operator answer; the same-repo incident alone never qualifies, so the ack mechanism's plan must carry an answered question file.
2. Keep byte-payment as the only sanctioned path and document it in the lean-check help text; no new machinery.
3. No change; operators route per-case approvals through plans with `Resolution: operator`.

## Why it keeps happening

Gates grow counters before they grow consumption surfaces for approvals, and the bounded-repair rule rightly forbids mid-lane gate edits, so the first in-chat sanction meets a gate with no input path and the lane must park.
