---
worth: later
reason: confirm whether a local annotated diff saves a review exchange over ordinary feedback
where: agents/skills/receiving-review/SKILL.md
added: 2026-12-14
seen: 18
level: cause
---
# Evaluate local review annotations before adding an editor integration

## Observed versus expected

Review reception accepts existing feedback. A local reviewer may want to mark several lines at once. The existing boundary does not specify how to tell comments from changes to the displayed patch. No failed review or demand for an editor is assumed.

## Why it keeps happening

Comments attached only to displayed line numbers can move after a new edit. The missing context is the reviewed version and the surrounding change.

## Scope and verification

Compare a static annotated sample with ordinary review comments. Include a stale change, duplicate text, a renamed file, an empty reply and a request outside scope. Keep the source untouched. Consider an explicit skill only if the comparison shows a distinct need.

Source: interactive workflow comparison, 2026-12-14. Local skill sources at 8d18a70b0. Design reference: cc-thingz review/git-review, revision f83cf96019de147da752c42f09cfdd4dde4ea5dc. No upstream code required.

Capture hygiene: scan-public-hygiene --files pass.
