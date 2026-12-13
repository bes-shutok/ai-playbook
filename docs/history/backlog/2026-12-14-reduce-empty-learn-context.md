---
worth: yes
reason: a clean pass still loads four modules including all placement guidance
where: agents/skills/learn/SKILL.md
added: 2026-12-14
seen: 8
level: cause
---
# Reduce reading on an empty lesson pass

## Observed versus expected

At this revision the four step files total 576 lines and 85,882 bytes. The router specifies all four even when extraction produces no candidate. This measures source size only. Actual savings depend on caching.

## Why it keeps happening

The split limits how much text is open at once. Placement still loads before the run knows whether there is anything to place unless dispatch explicitly uses the extraction result.

## Scope and verification

Compare an empty run with a correction, a repeated witness, a pending capture and a failed corpus check. Keep extraction, reminder reset, required checks, freshness and the full capture path. Measure bytes read and outcomes. Reject any path that loses an issue.

Source: interactive workflow comparison, 2026-12-14. Local skill sources at 8d18a70b0. Design reference: cc-thingz workflow/learn, revision f83cf96019de147da752c42f09cfdd4dde4ea5dc. No upstream code required.

Capture hygiene: scan-public-hygiene --files pass.
