# Backlog: Scope release locator parsing to FAIL: files block rows

Status: rejected (2026-11-22; low priority, no witness, no recurrence for 3+ weeks; 2026-11-22 triage sweep under the Machinery admission protocol)

Driving force: code-quality
Cluster: release privacy gate diagnostics

scripts/release-privacy-locators.py parses every stdout line, not only FAIL-block rows (helper line ~156). Identical behavior with the frozen scanner today, but a future stdout addition shaped path:digits: would yield a non-FAIL-row locator; the release plan Terms define locators as FAIL-row-derived. Gate the row parser to the FAIL: files block.
