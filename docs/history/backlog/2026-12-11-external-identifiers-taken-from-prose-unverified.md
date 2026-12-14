---
worth: later
reason: a ticket id was wrong in several artifacts of one run, and a reviewer given by display name had no verified login; both were found late and by the operator
where: agents/skills/plan-stack/SKILL.md
added: 2026-12-11
seen: 2
level: symptom
plan: docs/history/plans/2026-12-15-resolve-ticket-id-before-it-names-artifacts.md
---

# Ticket ids and reviewer names are copied from prose and never checked against the source

## Observed versus expected

Observed: one piece of work carried the wrong ticket id in branch names, commit subjects, and PR text until the operator noticed. A later request named a reviewer by display name; the agent found three plausible logins and had to stop and ask.

Expected: an id or login that goes into a branch, commit, or review request is resolved once against the tracker or the host, and the result is recorded for the run.

## Why it keeps happening

Symptom: wrong or ambiguous external identifiers in many artifacts.

Mechanism: plans and requests name tickets and people in prose. No step resolves them. Once the wrong id is in the plan, every later artifact copies it.

Why this class recurs: copying is cheaper than checking, and the first wrong copy is not visible in any diff.

## Candidate fix

Investigate a single "resolve identifiers" step in the plan and stack skills: read the ticket title from the tracker and compare it with the plan title; map each named reviewer to a verified login and record the mapping in repo facts. Single witness so far; keep `later` until a second one.

Source: generalized account of one session. Not fixed now: one witness only. capture hygiene: scan-public-hygiene --files pass.
