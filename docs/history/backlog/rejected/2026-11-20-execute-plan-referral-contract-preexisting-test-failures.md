---
worth: no
reason: declined 2026-11-23 (stale): test_execute_plan_referral_contract.py passes on current main (57 passed with test_plan_readiness)
where: scripts/test_execute_plan_referral_contract.py
added: 2026-11-20
---
# Backlog: test_execute_plan_referral_contract.py carries 2 pre-existing failures on main

- **Skill/step:** `scripts/test_execute_plan_referral_contract.py` (2 failures reading `agents/skills/maintenance/template-authoring.md:15` payload surface; file untouched by the run)
- **Dedup probe:** searched open rows for `referral contract`, `template-authoring` test failures; no existing row owns this

## Observed versus expected

Observed 2026-11-20: `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_execute_plan_referral_contract.py -q` reports 2 failures on HEAD c0f0caf3, both asserting payload surface text of `template-authoring.md` line 15. Expected: suite green, or the assertions updated to the current payload text.

## Suggested correction

Re-derive the current payload-surface contract for `template-authoring.md` and update the two stale assertions (or the template line, if the assertions are right and the text drifted).
