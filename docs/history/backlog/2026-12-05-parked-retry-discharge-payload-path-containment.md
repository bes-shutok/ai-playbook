---
worth: yes
reason: a parked-retry discharge trusts the marker's payload_path as an unconstrained path string, so a drifted, hand-edited, or writer-buggy marker turns the consume leg into an unlink of an arbitrary readable file outside the payload root; probe-verified by two independent review lenses, dropped twice at triage on reachability, never fixed
where: scripts/maintenance_fire_outcomes.py (claim_parked_retry_discharge payload-pair check and consume-after-survival unlink)
added: 2026-12-05
seen: 2
level: cause
plan: docs/history/plans/completed/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md
---
# Backlog: parked-retry discharge follows an absolute or parent-traversing payload_path outside the payload root

## Observed versus expected

Expected: the discharge validates the marker's paired payload as the exact origin-keyed relative file under the payload root before any consume (the plan Terms pin `payload_path` as a relative path-or-null; the module docstring pins the fail-closed unknown-evidence posture). Observed: the payload join discards the root when the marker's token is absolute and traverses on a parent-relative token; the probe passed the existence-only pair check with a token pointing outside the root, recorded the discharge as claimed, and unlinked the outside file. Two review lenses flagged it independently (an early security-lens pass and a late correctness-lens pass, both probe-verified on scratch copies); both triages kept it non-blocking on bounded reachability (sanctioned writers compose relative session-scoped paths, so only a drifted or hand-edited marker reaches the shape), and the second drop was also priced by the final-round cap: the fix is production code a panel can no longer re-review.

## Why it keeps happening

The only guard on the payload pair is existence, not location, and nothing anchors the token to the origin key. The state file is the mutator's input, so a stale or tampered marker converts a bounded discharge into an arbitrary unlink with no operator-visible signal short of the missing file.

## Candidate directions

Validate at parse or claim time: reject an absolute token or one whose resolved path is not contained in the resolved payload root, returning the existing payload-pair-missing arm or a dedicated unknown reason; one guarded helper at the single join site. Existing discharge tests keep passing (their fixtures use relative paths); a pin test for the absolute and traversing shapes rides the fix. The full fix sketch is preserved in the round-3 review record (finding R3-M2, primary reviews home). Keep-as-is is the rejected baseline: it prices an arbitrary unlink per drifted marker, silent until the target file is noticed missing.
