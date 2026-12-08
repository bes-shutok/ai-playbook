---
plan: docs/history/plans/2026-12-08-debugging-reuse-telemetry-path.md
worth: yes
reason: a second logging path passed locally but failed at collection, while the existing application path worked
where: agents/skills/systematic-debugging/SKILL.md
added: 2026-12-08
seen: 4
level: cause
---

# Backlog: compare the existing telemetry path before adding a second path

## Observed versus expected

A library upgrade separated client logs from the application logger. The first design added a separate diagnostic file. A file conflict required a new filename. A local test wrote DEBUG, but the deployed startup event did not reach the central log store. A reviewer then proposed a bridge that sends library events to the application logger. A local test proved the direction of the bridge. A test deployment confirmed DEBUG and offset records in the central log store.

Expected: before choosing a separate path, trace both the active library provider and an application event that already reaches the log store. Compare restoring the old route, adapting the library to the existing route, and adding a separate route. Check the dependency versions, the active provider, the logging level, and the handling of sensitive content. Use a known event to verify the chosen route through collection.

## Why it keeps happening

Why chain: the design solved local writing first. The current debugging guidance prompts new instrumentation at component boundaries. Its comparison step does not tie the working route to the design choice before a parallel path is selected.
Self-made: the debugging skill's early direction favors adding instrumentation. The visible record does not establish whether the author consulted that direction.
Delete option: removing boundary tracing loses the means to locate the failure. Replace the add-first wording inside that step.

## Candidate fix

Replace the existing add-first wording in the debugging skill. Make the earliest design comparison use an existing end-to-end witness where one is available. If adapting the existing path is viable, test it before creating another path. Preserve the option of a separate path when compatibility, data handling, or isolation requires it. Use the existing architecture and simplification review roles if review is already in scope.
