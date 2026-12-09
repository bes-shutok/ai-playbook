---
worth: yes
reason: five investigate emission commits appending to one shared answered-question file on the same day interleaved inside its frontmatter block, merging the answer key into a for: entry line, both document fences into entry lines, and the two headings into entry lines, so the plans pre-review readiness gate refused every citing plan until a repair rider rebuilt the frontmatter with all entries and the verbatim answer restored
where: agents/skills/investigate/ (entry emission's for: append to a shared answered-question file)
added: 2026-12-09
seen: 1
level: cause
---
# Racing for: appends to a shared answered-question file corrupt its frontmatter

## Observed versus expected

Observed: the shared standing-defaults answered-question file that several plans name as their Operator decision lost its frontmatter shape on 2026-12-09 while multiple sessions appended citations concurrently. The committed bytes held the answer text inside a for: entry line, carried no fence on its own line, and merged the question and word-count headings into entry lines. The plans pre-review readiness gate then refused the citing plans with needs-operator, because the gate reads the answer field and the for: list from that frontmatter. A repair rider rebuilt the shape: all fourteen entries preserved in order, the operator answer verbatim in its own key, both fences and both headings restored; the gate then passed for every citing plan.

Expected: a for: append to a shared question file keeps the frontmatter shape valid under concurrency, so a citing plan never inherits a corrupted enforcement file and no repair rider is needed.

Inferred (this pass): the emission append is a read-modify-write on a shared file with no serialization across sessions; two racing cycles interleave inside the frontmatter block, and each commit lands with merged lines while its own local read looked well-formed.

## Why it keeps happening

The emission step treats the question file as private to the emitting session, but an answered standing-default file is a shared append surface cited by many plans across sessions. Nothing serializes the append against other emitters, and nothing validates the committed frontmatter shape after the append, so each racer's own view stays clean while the merged result corrupts.
