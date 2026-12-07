---
worth: yes
reason: the Step 1.2b intermediate panel of the cert-holds execution (2026-12-07, two lenses converging: correctness-completeness and design-simplicity) found the new decision_problem relocation fallback binds the built-in ANSWERED_DIR constant while sibling answered-location surfaces (question_files feeding answered()/held_paths() at line 303, cmd_digest at line 483) honor the questions_answered_dir facts override through answered_dir(repo); under an operator-set override the sanctioned disposal relocation lands in the override folder while the cert leg's fallback probes only the built-in answered/, so the exact-path hold class this session's plan fixes recurs for that configuration
where: scripts/cause_check.py (decision_problem fallback arm, line ~680; answered_dir override resolver, lines 264-279)
added: 2026-12-07
seen: 1
level: mechanism
---
# The cert leg's answered-path fallback ignores the questions_answered_dir override

## Observed versus expected

The relocation fallback added by docs/history/plans/completed/2026-12-07-cert-holds-plans-on-answered-question-moved-path.md rebinds a missed exact question path to `(Path(repo) / ANSWERED_DIR / Path(decision).name)`, the built-in constant. The same file's `answered_dir(repo)` resolves the optional `questions_answered_dir` facts key and is what `question_files` (the engine behind `answered()` and `held_paths()`) and `cmd_digest` use. Expected: both surfaces resolve the answered folder through one mechanism, so an operator-configured answered folder satisfies the cert leg the same way it satisfies the scan and digest surfaces.

Currently latent and fail-safe: the key is unset in this repository's facts, the questions README documents disposal into the built-in path, and the failure direction is a hold (never a wrongful certification). The behavior is never worse than the pre-fix exact-path hold.

## Why it keeps happening

The plan's recorded Assumption deliberately scoped the override out: the override is operator-directed machinery (docs/history/plans/completed/2026-11-28-question-file-disposal-regrowth-stop.md, "facts fallback directed by the operator"), and the cert leg's containment has been constant-bound since its landing, so the fallback followed the constant to stay inside the reviewed change's authority and line budget.

## Candidate directions

(a) Bind the fallback to `answered_dir(repo)` with the same containment-safe construction (resolve the override dir + basename, verifying the resolved path stays inside the questions tree), reusing the override's own validation; the six fallback cases plus one override-configured case pin it. Needs the operator's consistency call because it reverses the reviewed plan's constant binding.
(b) Keep the constant and document the divergence on the facts key's docstring: zero behavior change, the divergence stays explicit. Reject as a silent debt note unless the operator declines (a).
(c) Drop the override entirely: contradicts the 2026-11-28 operator direction; rejected.
