---
worth: yes
reason: Recovery step 5 depends on a Phase 0 continuation-ownership rule removed by the branch-claim change
where: agents/skills/self-heal/SKILL.md:24
added: 2026-11-30
seen: 14
level: cause
---

**Skill/step:** `agents/skills/self-heal/SKILL.md`, Recovery step 5; related consumer references are its Integration Points entry and `agents/skills/plans/integration-points.md:11`.

**Observed vs expected:** Commit `e7abdec40` replaced the Phase 0 authoring provenance procedure with a branch-as-claim rule. The current `agents/skills/plans/phase-0-placement.md:9` defines that claim and contains no `Authoring-run continuation ownership` rule. Self-heal Recovery step 5 still directs the reader to verify that removed rule's pass conditions and preserve the run pending an owner-recognized transfer. Both integration entries still call the removed rule authoritative. These references should resolve to the current ownership contract.

**Consequence:** A recovery session can wait for proof or a transfer path that the current authoring contract no longer defines, leaving a safe continuation unresolved.

**Suggested fix:** Remove or retarget the stale pass-condition and definition-of-record references in self-heal and plans integration points. Keep the general stop for genuinely ambiguous ownership or missing authority. Add no claim record or other machinery.

**Source reference:** `e7abdec40` and the current Phase 0, self-heal, and plans integration text. No open plan task covers these references; the open Phase 0 dispatch-description item covers a different consumer line.

**Why not fixed now:** The active plan changes maintenance's context-wall continuation routes; it does not change the authoring ownership contract or these integration entries. Its review and readiness gates are complete.

capture hygiene: scan not applicable (private owning repository)

**Why it keeps happening**: A cross-skill reference survives when its source rule is replaced without updating every consumer pointer.
