---
worth: later
reason: the rejected-plan archive README still states a rule that needs the ownership registry and its validator. ADR-0003 removed both on 2026-11-22. A later rejection would follow a rule that cannot run.
where: docs/history/plans/rejected/README.md
added: 2026-12-17
seen: 1
level: symptom
driving_force: reliability
---

# Rejected-plan archive README cites a removed validator and registry row

## Observed versus expected

Observed: the README's second rule says to record decision metadata in the ownership-registry row and names `scripts/doc_registry_validator.py` as the gate that reports a HARD finding. That script is absent from the repository. The ADR-0003 update dated 2026-11-22 removed the registry, its validator, and the row-append duties.

Observed during the rejection of `2026-12-16-required-suite-global-deadline-pid-race.md`: the plan was archived with the body unchanged, and the registry step had no target. The closeout commit recorded the decision metadata in its message instead.

Expected: the README states the current rejection record, with no reference to a removed gate.

## Why it keeps happening

When a gate is removed, the docs that cite it are not swept in the same change. Related lessons cover this shape in the playbook corpus (family D, citing a deleted row or path).

## Trigger to revisit

Next rejection of a plan that follows the README literally, or any other doc that names `doc_registry_validator.py`.

## Suggested fix

Replace rule 2 in the README with the current rejection record: the archive commit message carries the decision, reason, and evidence. Keep the body verbatim.
