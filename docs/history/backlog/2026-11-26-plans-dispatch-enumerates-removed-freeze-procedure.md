---
worth: yes
reason: the plans module-dispatch entry enumerates a "freeze and lock procedure" the phase module no longer contains, so the load-on-dispatch contract describes module content that does not exist
where: agents/skills/plans/SKILL.md:41
added: 2026-11-26
seen: 37
level: cause
plan: docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md
---

The `agents/skills/plans/SKILL.md` module-dispatch description for phase-0-placement (the line Task 3's box 6 retitled to the persisted-primary branch choice) still enumerates "the freeze and lock procedure", but `agents/skills/plans/phase-0-placement.md` (34 lines) contains no freeze or lock content: the module's "Entry freeze" machinery was removed in commit e7abdec40 ("simplify: replace coordination machinery with a no-shared-files model") and the enumeration survived the removal. Consequence: a session deciding whether to load the module reads a description of content that does not exist, and the router's load-on-dispatch contract (each dispatch entry names what the module carries) misdescribes its own target.

Suggested fix: re-enumerate the dispatch entry from the module's actual headings (placement setup, authoring claim, referral placement, persisted-primary branch choice, write-target keying, hard gate, checkpoint duty); one-line rewrite in the router entry.

Source reference: execute-plan Step 1.2b intermediate review, task 3 round 1 finding F3 (recorded in the run manifest's inter_review task 3 line); Low, non-blocking, plan-related no (pre-existing drift on a line the task retargeted but no box requires the enumeration to be re-derived; judged backlog, not in-task). capture hygiene: scan not applicable (private owning repository).

Why not fixed now: not related to the plan's feature (the placement resolution); the admission rule sends it to a durable item, and fixing enumeration content beyond the boxes would be unauthorized work in the task's boundary.

**Why it keeps happening**: router entries enumerate module content by hand at authoring time; module-content removals (e7abdec40) edit the module without sweeping the router's enumeration of it.
