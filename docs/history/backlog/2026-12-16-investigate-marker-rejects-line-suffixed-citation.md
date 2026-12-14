---
worth: yes
reason: the entry checker rejects a valid evidence citation that ends in a line number, so a correct entry fails its first write and needs a rewrite
where: scripts/check_investigate_entries.py (_span_names_file_evidence and _has_path_marker)
added: 2026-12-16
seen: 3
level: mechanism
---
# The investigate entry checker rejects a citation that ends in a line number

## Observed versus expected

Observed: an entry disposition ended with `Evidence: agents/skills/plans/task-design.md:11`. The checker reported the line as lacking an evidence-basis marker. The same citation without `:11` passed. The first write of two entries failed for this reason only.

Expected: a path followed by a line number, such as `path.md:11`, counts as a file citation at the line's end, because the checker's own docstring asks for citations of that form to be accepted.

## Why it keeps happening

`_span_names_file_evidence` tests the matched path text with `endswith(".md")` and `os.path.isfile`. The matched span keeps the `:11` suffix, so neither test passes, and `_has_path_marker` skips the span. The checker strips citation punctuation but not a trailing `:line` or `:line-line` suffix.

## Scope and related rows

Related: `2026-12-16-plan-restates-rule-text-in-gist-examples-assumptions` (both rows came from one entry-emission session). The checker's docstring defines the marker floor, so a fix there must keep that floor.
