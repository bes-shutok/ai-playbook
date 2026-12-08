---
worth: yes
reason: an incident report needs to explain why decisive telemetry is missing without using that gap as the cause of the customer impact
where: agents/skills/rootly-retrospective/SKILL.md
added: 2026-12-08
seen: 0
level: cause
---

# Backlog: record the cause of a material diagnostics gap

## Observed versus expected

An incident report lacked client events for a replay sequence. A deployment file named a client logger, but the upgraded client used a different logging implementation. The session identified the mismatch only after tracing the dependency and the configuration history. The code change date was known. The production rollout and last successful collection were unknown.

Expected: when a diagnostics gap materially limits the incident conclusion, the report records why the evidence is missing, what was verified, and how to prove a proposed fix in the central log store. It keeps this explanation separate from the cause of the incident.

## Why it keeps happening

The shared retrospective skill asks for careful attribution and evidence gaps. It gives no explicit way to report the difference between a configured logger, an active client logger, and events that actually reach the log store. A report can stop at an empty query or treat a file and its commit date as runtime evidence.

Why chain: missing diagnostic evidence remains unexplained because a configuration record is easy to mistake for proof of collection.
Self-made: the report workflow leaves this distinction implicit. The service integration caused the logging mismatch.
Delete option: removing the evidence-gap guidance would also discard the current safeguards against unsupported claims.

## Candidate fix

Add one conditional reporting and review cue to the existing retrospective skill. Use it only when a missing signal changes what the investigation can prove. Require proof of the actual logging path and collection where available. Distinguish source history, deployment, and observed events.
