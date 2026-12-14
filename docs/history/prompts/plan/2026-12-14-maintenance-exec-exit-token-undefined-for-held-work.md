## maintenance-exec-exit-token-undefined-for-held-work

Added: 2026-12-14

Terms: A D-18 exit token is a `loop-exit:<class>` value that a maintenance turn records when it stops. A held plan is an open plan that a live claim or an unmet gate blocks. A landed-then-held turn is a turn that lands work first and then finds only held plans left.

Work-type verdict: plan-worthy. The eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) excludes this item. The fix changes the exit token rules of the maintenance skill, a guard-bearing path. The fix also has an open design choice: which existing token or label fits the landed-then-held outcome. The entry routes to `docs/history/prompts/plan/`.

Origins:
- `docs/history/backlog/2026-12-14-maintenance-exec-exit-token-undefined-for-held-work.md`

Roster: one origin. The related row `docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md` covers a different mechanism (the turn stops after one plan), so it is not grouped.

Cause check:
1. Seen: `cause_check.py seen` printed 74 over `agents/skills/maintenance/decisions.md` and `agents/skills/maintenance/state-file.md`, origin excluded. This run did not reread the root-cause skill, so the count's meaning is not judged here. Triggers are not evaluated in this entry. The authoring session runs the cause pass before it frames a fix.
2. Why chain: the existing tokens each assume a condition this turn did not meet. `loop-exit:queue-empty` needs an enabled scheduled task with a future fire time (`agents/skills/maintenance/claude.md`). `loop-exit:blocked-retry` needs an armed repair successor (same file). The defer phrase `all-claims-held defers as occupied` records no token (`agents/skills/maintenance/SKILL.md`, Loop modes). The label `scoped-empty:<scope>` rides beside a non-`queue-empty` token and needs one. No existing token fits a turn that landed work and then found only held plans.
3. Level: cause. The token set has no class for the landed-then-held outcome.
4. Self-made: yes. The maintenance skill owns the token set and its rules.
5. Delete option: drop the rule that every exit records a token. Rejected, because the no-dark-exit rule protects against silent stops, and the stop row `docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md` records one.

Prompt: Author a plan that decides how a landed-then-held exit is recorded. Choose one: ride the existing `scoped-empty:<scope>` label beside a non-`queue-empty` token, or name another existing token. Do not add a new token class, a new gate, or a new state field. Name the record shape in `decision_reason` and state which D-18 text carries it. Edit only the maintenance skill text that defines the tokens. Verify by grep that the chosen token appears in the new rule, and that the state-file schema is unchanged. Then run `bash scripts/scan-public-hygiene.sh` and the em-dash check on the changed files.

Rejected alternatives:
- Add a new loop-exit class such as `landed-then-held`. Rejected, because it adds a token to a fixed D-18 set on one witness. The admission protocol needs a witnessed count and a review date that this item does not yet have. Evidence: `agents/skills/maintenance/SKILL.md` (Loop modes, the `scoped-empty:<scope>` rule).
- Record `loop-exit:blocked-retry` with a repair successor. Rejected, because a repair successor would re-run the same gate that holds the work. Evidence: `agents/skills/maintenance/claude.md`.
- Keep the turn silent, with no token. Rejected, because the no-dark-exit rule requires a token or an armed carrier. Evidence: `docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md`.

Admission: the recommended resolution adds no gate, validator, lock, or ledger, so the admission fields do not apply.
