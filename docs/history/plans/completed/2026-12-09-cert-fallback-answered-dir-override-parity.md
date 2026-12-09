# Plan: The cert leg's relocation fallback reads the shared answered-dir resolver

Backlog origins (scope of record):
- docs/history/backlog/2026-12-07-cert-fallback-answered-dir-override-parity.md

Driving force: automation
Surface: scripts/cause_check.py and scripts/test_cause_check.py.
Fix level: mechanism
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Cause evidence: the origin row and the dispatch entry docs/history/prompts/plan/2026-12-09-cert-fallback-answered-dir-override-parity.md. Seen 8 for the cert-check surface with the origin row excluded. The relocation fallback binds the built-in constant. The sibling answered-location surfaces resolve the facts override through one resolver. Under an operator-set override the relocation lands in the override folder, so the exact-path hold class recurs. The key is unset in this repository's facts, so the defect stays latent and fail-safe today. The failure direction is a hold, never a wrongful certification. The rebinding aligns the cert leg with the operator's override direction docs/history/plans/completed/2026-11-28-question-file-disposal-regrowth-stop.md.
Machinery admission: witness docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md. That standing default settles the small priced net growth ask. Expected catch frequency: each cert hold resolved under an operator-set answered-folder override. False-positive cost: one extra resolver call and pin case on the cert path. Review date 2027-03-08. No new machinery joins. The resolver, its containment validation, and its own pin set already exist. The cert leg starts calling them.
Gate delta: the cert leg's relocation fallback reads the same resolver the scan and digest surfaces read. Matching, precedence, and refusal wording stay byte-identical; with the facts key unset the resolver returns the built-in default, so the unset behavior is unchanged. No new gate, validator posture change, receipt, seal, pin surface, or ledger is added.
Plan review record: the review series .ai-playbook/reviews/2026-12-09-plan-review-cert-fallback-answered-dir-override-parity-r*.md. The highest rN is authoritative, including any residual-findings list.
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (5552e81d69c2b0539ae177093d6fe31d32ec9e33)
Growth payment: `scripts/cause_check.py` grows about 6 bytes (one resolver call). `scripts/test_cause_check.py` grows about 0.3 kB (one pin case). Neither file sits over a skill-text budget cap, so no deletion is owed.

## Terms

- Cert leg: the certification check that holds a plan when its question file moved.
- Relocation fallback: the cert leg's second lookup, which rebinds a missed exact question path to the answered folder by basename.
- Answered-dir resolver: `answered_dir(repo)` in scripts/cause_check.py, which reads the `questions_answered_dir` facts key and falls back to the built-in default.
- Containment-safe: the resolver's own validation. The resolved override stays inside the repository, never names the open questions folder, and resolves to an existing directory. Otherwise the built-in default governs.

## Why

The relocation fallback binds the built-in answered-folder constant. The sibling answered-location surfaces resolve the facts override through one resolver. Under an operator-set override the relocation lands in the override folder while the fallback probes only the built-in folder. The exact-path hold class then recurs for that configuration. The operator's 2026-11-28 override direction created the resolver; the cert leg predates it and never joined.

## Gist & Examples

TLDR: the cert leg's relocation fallback calls `answered_dir(repo)` instead of the built-in constant (driving force: automation). An operator-set answered-folder override now resolves on the cert path too. The exact-path hold class stops recurring under overrides.

Before: a question file relocated into an operator-configured answered folder never satisfies the cert leg; the hold recurs for every plan the file names.

After: the fallback resolves the override folder plus the basename with the resolver's containment-safe construction. The resolved path stays inside the resolver's containment bound: inside the repository, never the open questions folder. With the facts key unset the resolver returns the built-in default and the behavior is byte-identical.

Edge cases: an exact-path hit still takes precedence over the relocated copy. An override that escapes the repository, names the open questions folder, or misses an existing directory is ignored by the resolver. The built-in default then governs the fallback the same way it governs the scan and digest surfaces.

## Outcome

The cert leg holds and releases identically across the built-in and operator-configured answered-folder layouts, and the 2026-11-28 override direction covers every question-location surface uniformly.

## Assumptions

- Every old replacement literal in this plan is byte-exact and unique in its file at the authoring base 999a0565f.
- The existing DecisionProblemTests cases already pin the cert leg's exact-path precedence and relocation fallback, so the rebinding needs no rewrite of them.
- The resolver's override pins (facts-key override, escape refusals, default fallback) already exist in the same suite.

Decision points requiring a grill: none remain.

## Standing constraints

- With the `questions_answered_dir` facts key unset, every cert-leg behavior stays byte-identical (the resolver returns the built-in default).
- Exact-path precedence, containment refusal wording, and the refusal reason strings stay unchanged.
- The built-in `ANSWERED_DIR` constant and its other consumers stay unchanged.
- Never push to origin.

## Evaluation Criteria

**Quality dimensions:** exact line replacement and exact new-file content. The rebinding is one resolver call. The pins cover the override-configured relocation certifying and the existing cert-leg pin set staying green untouched.

**Done when:**

- The relocation fallback reads `answered_dir(repo)`.
- One new override-configured case pins a relocated answered copy certifying through the resolver.
- The existing cert-leg cases pass unchanged, and the validation set passes.

**Ship when:** none; every condition above is repository-verifiable at landing.

## Review Scope

- scripts/cause_check.py
- scripts/test_cause_check.py

## Tasks

### Task 1: the rebind (0.1h)

Replacement 1, `scripts/cause_check.py:694`, inside `decision_problem`, the relocation fallback:

- old: `        path = (Path(repo) / ANSWERED_DIR / Path(decision).name).resolve()`
- new: `        path = (Path(repo) / answered_dir(repo) / Path(decision).name).resolve()`

No other file changes in this task. The basename join carries no separators. The resolver bounds the folder inside the repository, away from the open questions folder, so the fallback path stays inside the same containment bound. `ANSWERED_DIR` keeps its other consumers (the module default, the resolver's own fallback return, and the scan and digest surfaces).

### Task 2: the override-configured pin (0.25h)

Insertion 1, `scripts/test_cause_check.py`, one case appended to `DecisionProblemTests` after `test_answered_copy_failing_the_content_checks_refuses_through_the_fallback`:

```python
    def test_override_configured_relocation_certifies_through_the_resolver(self):
        self.write(
            ".ai-playbook/facts.md",
            "```toml\nquestions_answered_dir = \"" + QDIR + "/answered-alt\"\n```\n",
        )
        self.write(QDIR + "/answered-alt/q.md", question('"yes"'))
        self.assertIsNone(self.decision_problem(str(self.repo.root), PLAN, QDIR + "/q.md"))
```

The exact-path leg still runs first, so an open twin would still decide over the relocated copy. That precedence is already pinned by the existing open-twin case and stays untouched. With the facts key unset every existing case runs against the built-in default exactly as before, which is the byte-identical claim.

## Validation Commands

- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_cause_check.py -q`
- `bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`
- `CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file docs/history/plans/2026-12-09-cert-fallback-answered-dir-override-parity.md`
- `python3 scripts/check_sentence_length.py docs/history/plans/2026-12-09-cert-fallback-answered-dir-override-parity.md`
- `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh`

Executed 2026-12-09 by sess_86951ed4-18f5-4b6a-89bf-45e0c8f7e172 (worktrees placement, branch exec/cert-fallback-answered-dir-override-parity-t1 off 8518a51b0). Tasks 1 and 2 landed 5552e81d6 (the one-line resolver rebind at scripts/cause_check.py:694 and the override-configured pin in DecisionProblemTests); the focused suite reads 127 passed plus 33 subtests, with the new pin RED-verified against the parent code before the patch. Focused code review r1 (record .ai-playbook/reviews/2026-12-09-code-review-cert-fallback-answered-dir-override-parity-r1.md): 0 blocking, C=0/H=0/M=0/L=1, L1 recorded-no-action (the resolver's pre-existing subfolder containment semantics; parity with the scan and digest surfaces is the change's point). The plan review of record is .ai-playbook/reviews/2026-12-09-plan-review-cert-fallback-answered-dir-override-parity-r1.md (ready=yes, 2 Lows folded). Learn: zero new lessons (the arc is covered by the existing corpus, including family-h2:209 for the sentence-gate word regex). The origin row docs/history/backlog/2026-12-07-cert-fallback-answered-dir-override-parity.md is deleted in this archive commit per the Commit guidelines.
