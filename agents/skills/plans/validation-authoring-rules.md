<!-- Extracted verbatim from agents/skills/plans/SKILL.md ## Validation Commands (authoring rules); plan: docs/history/plans/2026-10-14-skill-monolith-module-extraction.md -->

Every plan must include a `## Validation Commands` fenced bash block (see plan template). Authoring rules:

1. **Scope-aligned checks:**
   Validation can grep or search for stale strings, paths, or renamed dependencies. When it does, cover every **explicit must-fix** path.
   Also cover every surface that the plan's contract changes can reasonably affect.
   Do not stop at one entry point when several artifacts carry the same contract.
   Breadth should match what plan-related review would still need to verify.

2. **Executable vs reference prose:**
   A task can change behavior that a runnable artifact documents. That artifact can be a script, a monolithic bash block, or a named file to run.
   When a task does this, validation must exercise the **canonical executable artifact**.
   That artifact is the block labeled as the script to run, or the invoked file path.
   Do not exercise an illustrative snippet elsewhere in the doc.
   A green grep over reference-only prose does not prove the wiring is correct.

3. **Contract-removal checks:**
   A task can remove or rename a dependency. The dependency can be a module, an env var, a path key, a CLI flag, or a workflow step.
   When it does, include at least one command that searches the explicit must-fix set. That command also searches the other surfaces where stale references would break plan goals.

4. **Validation minimality still applies:**
   Prefer the narrowest command that proves the task. Never go narrower than the two-tier Review Scope requires.
   A passing check that ignores plan-implied follow-on surfaces is a plan defect.
   Remove a redundant command only when another invocation covers the same check, paths, and failure mode. Retain commands that prove distinct obligations.

5. **Boolean mutator negative paths:**
   A task can add or change a public method. The method returns `boolean` / `Optional` success from a **multi-row SQL CTE or multi-statement write**.
   The write shapes include activate + supersede, claim + update, insert + promote, and compare-and-set.
   When a task adds such a method, the plan **must** include at least one RED→GREEN IT in `given/expects` form.
   That IT covers a call that **returns false / empty** (missing row, wrong status, stale id).
   It also asserts **no destructive side effects** on unrelated rows (for example prior ACTIVE not superseded; other keys untouched).
   Happy-path and concurrent-success ITs alone are not enough. execute-plan Phase 3 will still require a mutator failure-mode matrix.

6. **Zero-match assertions must negate the search command:**
   A validation command can expect zero matches. Its stated success condition is "no remaining hits" / "returns empty", or a stale-reference sweep with zero matches expected.
   When it does, the command itself must assert that explicitly (`! grep ...`, `grep -L`, or equivalent).
   A bare `grep`/`rg` search exits non-zero when there are zero matches. That exit is the **opposite** of what "no remaining hits" means as a pass condition.

7. **Dedicated greps per structural obligation (no context spillover):**
   Validation Commands can assert that several structural obligations exist. The obligations can be Hard Gates, anti-pattern rows, Recovery order, or named Step subsections.
   When they do, give each obligation its own dedicated search. That search fails when THAT obligation is absent.
   Do not rely on a wide `-A`/`-B` context window around a different anchor to "also cover" siblings.
   Context spillover is not a gate (see `development_lessons.md` #187).
   A multi-path invocation (one grep over several files) asserts the union, not each file.
   Any single matching file satisfies it, while an unwired sibling stays ungated.
   Gate per-file obligations with per-file invocations, or with loops that carry `test -f` pre-checks.

8. **Full chain for ordered sequences:**
   Validation Commands can assert an N-step order, for example marker → mark → Launch done.
   When they do, require the full chain (`a < b < c`), not only each step before the last (`a < c` and `b < c`).
   Pairwise-before-last checks stay green on a middle swap. After writing the check, simulate the swapped adjacent pair and confirm it fails (see `development_lessons.md` #188).

9. **Character order when phrases can share a line:**
   Validation Commands can assert a phrase order inside one step. Phrase A must precede phrase B.
   When they do, do not rely on presence-only greps or `a_ln <= b_ln`. A same-line inversion stays green under those checks.
   Assert character order inside the matched window, for example a `case` pattern `*A*B*`.
   Simulate same-line reverse order and two-sentence reverse order. Both must fail (see `development_lessons.md` #190).

10. **Explicit abort on every required check (fail-closed block):**
    A multi-check Validation Commands block must abort on a miss or a forbidden match.
    Wrap positive greps with `|| { echo …; exit 1; }`, or use `if ! { … }; then exit 1; fi`.
    For forbidden matches use `if grep …; then echo …; exit 1; fi`.
    Do not rely on bare grep exit status, on `test A && test B` alone, on `! grep`, or on `set -e`. Bash exempts `!` and non-final `&&` failures from `set -e`.
    A subprocess fatal error (for example `git diff` against a missing ref) emits empty output. A no-match check reads that empty output as a pass.
    Capture the subprocess exit status separately and abort non-zero.
    The hole inverts for forbidden-match sweeps. An `if grep ...; then fail` recipe treats every non-zero exit as clean.
    A pre-check `test -f` on every swept path is not enough.
    The recipe must capture the grep exit status. It must fail on rc >= 2 as a tool error (unreadable file, ELOOP, missing binary).
    Only rc 1 passes. rc 0 fails as a forbidden match. This is the same three-way split the `expect_rg_no_match` helper implements for rg.
    The same hole swallows a missing or erroring tool. The rg tool defines rc 0 = match, rc 1 = clean no-match, rc >= 2 = error. A missing tool is shell rc 127.
    Under if-then-fail polarity, every non-zero rc except a true match silently passes.
    Split the exit codes via a helper, for example `expect_rg_no_match <pattern> <paths>...`.
    In that helper rc 0 fails with the matches, rc 1 passes, and rc >= 2 aborts. The helper subsumes the `test -f` pre-check (see `development_lessons.md` #208).
    After writing, strip one required obligation or add a bypass phrase. Confirm the block exits non-zero before hygiene (see `development_lessons.md` #191).

11. **Polarity-aware policy greps:**
    A policy assertion can demand a FAIL-LOUD stop, a marker refresh, or similar policy behavior.
    When it does, grep for the positive obligation verbs inside a tight window.
    Abort on inverted phrases (`continue editing`, `without refreshing`, `skip.*marker`).
    Presence of leftover tokens (`unwritable`, `WRITE RECIPE`) is not polarity.
    Simulate inverted wording and confirm failure (see `development_lessons.md` #191).

12. **Evidence line for multi-field artifact obligations:**
    A Validation Command can verify a conjunction of fields over a generated artifact. The fields can be severity AND blocking AND a named input.
    The artifact's fields can live on separate lines, as in review staging docs.
    When it does, do not parse the document's section structure.
    Heading granularity varies by artifact. Block-scoped conjunctions false-pass: a non-blocking finding can ride a blocking sibling inside one section.
    Make the task record one dedicated ordered single-line marker instead.
    One example marker is `CANARY-EVIDENCE: input=... severity=... blocking=true finding=F<N>`. Grep that exact ordered line.
    Resolve WHICH artifact by identity suffix (`-r<N>`), not by mtime. A post-hoc edit to an older round makes newest-mtime stale.

13. **Anchor cwd-dependent scripts; define cwd and variables:**
    A validation command can invoke a script. That script can resolve its scan root from the invocation cwd (hygiene scanners, repo-root greppers).
    When it does, the command must anchor the script: `REPO="$(git rev-parse --show-toplevel)"; ( cd "$REPO" && ... )`.
    Run every command from the plan's documented working directory.
    Assign every referenced shell variable in the block. Its documented invocation context can explicitly supply a variable before use instead.
    `cd "$REPO"` with no `REPO` assignment is invalid.
    Unanchored, such a script can exit 0 while scanning nothing from a foreign cwd.
    That is the same environment-dependent silent-pass class that hermeticity checks exist to catch.

14. **Import-ban gate completeness:**
    A validation command can ban ALL references to a module across a set of files. That is an import ban, not just a patch idiom ban.
    When it does, first inventory the tests in that set that legitimately need the reference.
    One example is a retained entry-point/e2e test that drives the banned module.
    Relocate those tests outside the gated file set in the plan itself.
    Do not weaken the gate to an exclusion list. Do not let the plan contradict its own gate.

15. **Self-match immunity for embedded gates:**
    A Validation Command can embed a forbidden-pattern grep. The grep can sit inside an artifact that will itself be committed.
    The plan file is the canonical case. Once the artifact is tracked, the document's own command text satisfies the pattern. The gate then fails forever.
    Bracket-escape one literal character in the pattern, for example `artifact[.]yaml`, not `artifact.yaml`.
    Then the document's own escaped text cannot match, while genuine stale references still do.
    State beside the command that the escape is intentional, so a later editor does not "normalize" it.
    Exclude the embedding document from any sweep instructions. Its mentions are the checker literal, not stale references.
    Verify the gate against the TRACKED state, not the working tree alone. Intent-to-add the document, then run it.
    The same immunity extends to dynamic literals.
    A validation command can pass a probe value as a tool argument rather than a grep pattern. The tool's scan surface can include plan-carrying files.
    A probe stem quoted verbatim in the plan is then itself a hit. The embedding plan is a top-level plan during execution.
    A negative-control probe value that must match nothing is built at run time, for example a date-suffixed concatenation. Never quote it verbatim in the plan bytes.
    A positive-control value that must match MAY lean on the plan's own text deliberately. Add a comment naming that self-reference as the mechanism.

16. **Stage-scoped interim validation:**
    A plan task can run part of the final Validation Commands block early. One example is a mid-plan commit gate before later tasks create their artifacts.
    When it does, scope every path-dependent check to paths that exist at that stage.
    A search tool's error exit on a missing operand (rg exit 2) makes an `if <tool> …; then fail; fi` branch unreachable.
    That silently disables the check for the paths that DO exist in the same invocation.
    Either `test -f` pre-check each path, or leave the multi-path form to the final task (see `development_lessons.md` #206).

17. **Fold/migration probe inventory:**
    A task can delete an artifact and fold its content into surviving artifacts. The artifact can be a file, a command spec, or a section.
    When it does, derive the probe set from the deleted source, not from the destination's new prose.
    Inventory every enforceable obligation in the source before deletion, for example with `git show <rev>^:<path>`.
    Give each obligation a dedicated probe that fails when absent (rule 7).
    Make prose remnant sweeps case-insensitive (`grep -niE` with lowercased alternatives). An obligation named only in plan prose is unpinned (see `development_lessons.md` #207).

18. **Probe pattern distinctiveness and scope congruence:**
    A dedicated grep is dedicated only if deleting the guarded sentence breaks it.
    Quote a distinctive multi-word span verbatim from the normative rule line. Verify the span is unique in the file.
    A single common token that also appears in unrelated prose of the same file aliases to that other text. It stays green when the obligation is deleted.
    Match the probe's region to the obligation's region.
    When an obligation is scoped to a sub-region (frontmatter, one section), sweep exactly that region rather than the whole file.
    The term may legitimately appear elsewhere.
    Extract the region with a fail-closed assertion on an anchor line, for example `^name:`. Then a broken extractor cannot pass vacuously.
    Make forbidden-term sweeps of the region case-insensitive (see `development_lessons.md` #187).
    The converse also holds.
    When the obligation is whole-file presence of a string, do NOT couple the probe to an anchor window. The string can be a sentinel message or a guard phrase.
    One span-window example is `grep -A N` after a function definition.
    A behavior-preserving refactor legitimately relocates the string into a helper. That breaks the span while the obligation still holds.
    Probe presence file-wide. When the delegation itself matters, add a separate probe for the call site.
    Witness: a read-only drift probe assumed a conflict sentinel within 10 lines of its entry-point function. It false-flagged drift after the sentinel was extracted into a shared failure helper.

19. **Wrap-tolerant forbidden-phrase sweeps, proven RED today:**
    A multi-word prose phrase can be line-wrapped in the target document. A line-based grep can then NEVER match it. A "no remaining hits" sweep false-passes forever.
    Flatten before matching (`tr '\n' ' ' < file | tr -s ' ' | grep -q "<phrase>"`), or sweep a single-line fragment.
    The `tr -s ' '` squeeze is load-bearing when continuation lines carry leading indentation (wrapped docstrings/comments).
    The indentation leaves multi-space runs in the flattened text. A single-space fixed-string cannot match those runs.
    When the target text lives inside a comment block, strip the comment marker BEFORE flattening (`sed -e 's/^[[:space:]]*#[[:space:]]\{0,1\}//'` first).
    The `#` survives newline-flattening and splits the phrase.
    The same treatment applies to positive-presence pins over wrapped comments, not only to forbidden sweeps.
    Witness: a scratch-tree simulation of a task's prescribed comment text caught the plain-flatten pin failing on the correctly implemented tree.
    When the target document is Markdown, also strip emphasis and backtick formatting before the newline join (`tr -d '`*'` first).
    Bold markers and code spans sit inside the phrase the same way a comment marker does. A flattened span without the strip misses every formatted holder.
    Witnessed 2026-11-24: a wrong-path-pointer sweep matched three plain holders. It missed a fourth carrying bold and backticks, until the strip joined the flatten.
    At authoring time EXECUTE the sweep against the CURRENT content. Record that it fires.
    The gate must be RED-today, flipping GREEN exactly when the rewrite task lands.
    A reviewer's "verified empirically" claim is not proof. The next round re-executes it (see user-level lessons #220).
    There a vacuous sweep survived three review rounds plus a false empirical-verification claim.
    Project witness: homelab-llm lesson 36, where newline-only flattening still missed indented docstring wraps.
    A gate whose target files do not exist yet passes vacuously on the missing paths.
    When a plan creates the files it gates, execute the WHOLE validation block.
    Record the FIRST actually-failing gate (with its exit code) plus each vacuous pass.
    Never record a predicted gate number (see user-level lesson #337).

20. **Literal-pinning greps must tolerate the prescribed declaration form:**
    A Validation Command can assert an exact assignment literal. The literal is a constant name plus a value.
    The task can prescribe the declaration WITH a type annotation (`NAME: tuple[float, ...] = (...)`).
    A grep pinning `NAME = value` then cannot match the prescribed line. The final validation task fails against a correctly implemented plan.
    Pin the name loosely and the value exactly (`grep -q "NAME.*= (…)"`).
    Or simulate the grep against the task's own prescribed snippet before finalizing.
    This is the positive-presence mirror of rule 19's RED-today proof.
    Witness: a reviewer caught this as a blocking defect only at round 12. The annotation form had been introduced by an earlier fold.

21. **Interim task gates state their own tree state:**
    In multi-task RED-to-GREEN plans, every task's Run-expect line must describe the whole-suite outcome AT THAT TASK POINT.
    It names which checks fail, which pass, and what the exit code is. It must not inherit the previous task's expectation.
    A gate that says "expect GREEN" while a later task's fix is still pending is unsatisfiable. It invites pulling the later fix forward.
    When any sequencing defect surfaces in review, sweep every gate line and acceptance criterion in one pass. Do not patch them one round at a time.

22. **Mechanically re-verify exact-text contracts after every fold:**
    A plan can pin literal validation spans against prescribed task text. This is the pin/text contract of rules 18-20.
    Every fold that edits either side can silently break the other.
    After EVERY fold, run a mechanical audit.
    It extracts every pinned span and verifies it occurs exactly once in the plan's prescribed snippets.
    It executes every positive validation pattern against the task's prescribed post-task text.
    Use the gate's own grep or case pattern, never a span echo.
    A pattern whose expected literal the prescription never produces passes a span-occurrence check. It fails only at execution.
    Witnessed 2026-11-24: three reviewer rounds across one plan's history caught the same gate-literal class the span audit missed.
    Also run a shell syntax check (`bash -n`) over the Validation Commands block.
    Fix both sides of any mismatch in the same edit. Strip possessive apostrophes from pinned phrases.
    A literal apostrophe inside a single-quoted pattern is a shell syntax error.
    The same audit also runs at authoring time, before the first review round. It is part of the rule 29 pre-round execution record.
    Apply rule 36's mirror carve-out to the exactly-once comparison: a cross-surface mirror span is checked once per owning snippet.
    Pins can be declared as regression guards in the plan's Validation preamble. Check those pins against the target file's current bytes instead of a task snippet.
    Include the shell syntax check.
    Then a gate/insert mismatch costs a mechanical gate instead of a reviewer round.
    Rereading the plan is not verification (see user-level lesson #264).

23. **Witnesses for bounded tolerances overstep the bound dimension alone:**
    A task can bound a previously unbounded tolerance. Examples are whitespace runs, retry counts, caps, and timeouts.
    When it does, the negative witness is the canonical matching form overstepping ONLY that dimension.
    For a one-newline whitespace bound, the witness is a blank line inside an otherwise canonical sentence.
    A witness differing in other dimensions too passes under both the bound and the unbounded regression.
    One differing dimension is unrelated text in the gap. Such a witness discriminates nothing.
    Verify the bound numeric itself against its rationale. A bound like `\s{1,3}` still matches two newlines.
    Simulate the witness under the unbounded form once at authoring time. Record that it flips (see user-level lesson #263).

24. **Generate exact-string expectations by running the prescribed transform:**
    A task can embed an exact expected literal. The literal can be a command line, a rendered string, or a serialized form.
    The code's inputs can pass through a quoting, escaping, encoding, or formatting layer.
    When they do, NEVER hand-write the expectation.
    Execute the prescribed transformation on the sample input first (a one-line REPL/shell run).
    Paste its output. Note beside it which transform produced it.
    Hand-simulated literals encode a wrong mental model of the transform (`shlex.quote` leaves safe tokens bare).
    They make the RED test permanently unpassable against a faithful implementation. They pressure the implementer to corrupt the transform instead.
    Witness: a reviewer caught exactly this as a blocking plan defect (see project lesson: generated literal vs prescribed transform).
    The same rule binds every exact-content claim in the plan body, not only validation literals.
    A prose gloss of what code returns is generated by reading or running the real helper at authoring time.
    The gloss can be an envelope shape, a status pair, or a rendered example. Never generate it from a naming convention remembered from a sibling.
    Witnessed 2026-09-24: a task item glossed an abort outcome helper as returning success status. The helper returns the aborted status. A re-cert round caught the contradiction.

25. **Task-coupling sweep at authoring and after every fold:**
    A task's checklist may only call helpers, signatures, and flags. Only EARLIER tasks can have created them.
    A call needing a signature born in a later task belongs in that later task. Otherwise its own GREEN gate is unsatisfiable as written.
    Any fold that renumbers or moves tasks must update every textual step-number cross-reference in the SAME edit.
    The cross-references live in Review Scope, Gist, and other tasks. Sweep the whole plan for both coupling defects whenever a fold touches task boundaries.
    Do not sweep only the edited task. The project lesson says it: a task's GREEN gate must pass against the tree that task creates.

26. **Positive-control forbidden-match and count greps in the execution shell:**
    A validation grep can forbid a match or count lines. Its regex can carry anchors or embedded variables.
    Under a different grep implementation it can then match NOTHING while still reporting success.
    Its "guard fires today" zero is indistinguishable from a true no-match.
    Execute every such grep in the shell and grep implementation that runs it at gate time.
    Positive-control the pattern once against a known-present sibling of the target shape before trusting a zero.
    Prefer fixed-string matching (`grep -F`) for literal pin lines (see user-level lessons #287).

27. **Build prescribed fixtures literally before certifying (path arithmetic is a behavioral claim):**
    A task can prescribe test fixtures. The fixtures can carry literal paths, symlink targets, or relative references.
    When it does, construct the fixture EXACTLY as written.
    Run the prescribed assertions against that construction before certifying the plan.
    A symlink target resolves relative to the LINK's own directory, not the repo root. `../` segments stack from the link's parent.
    Path arithmetic written in prose is as mistake-prone as code.
    Validating the BEHAVIOR with an ad-hoc, differently-built fixture proves the mechanism but not the prescribed recipe.
    A wrong path string makes the GREEN gate unsatisfiable. The implementer can only improvise.
    Witness: symlink fixtures were certified on behavior probes built with different targets.
    Then a reviewer rebuilt them verbatim, and every target path was wrong.
    Carry the fixture text as copyable code lines. Those lines never begin with a fence marker.
    Never keep prose renderable by inserting invisible characters. A zero-width space before a fence run renders fine and copies corrupted.
    Describe a fence inline, for example "three-backtick-open", instead of embedding it in checklist prose.
    Witness: fixture bodies were drafted with zero-width spaces so the plan's Markdown would not break.
    The draft was caught at authoring. A copied fixture would have carried corrupted bytes.

28. **Scope never-allowed hygiene sweeps to authored content:**
    A Validation Command can forbid a pattern across files. The pattern can be an em-dash, a stale phrase, or a legacy token.
    The files' existing content can legitimately carry the pattern. The content can sit in frozen regions or historical prose.
    Such a sweep is unsatisfiable on arrival. It forces the executor to either violate the Review Scope freeze or fail the gate.
    Run a whole-file sweep only on the files this plan creates.
    For edited files, scope to the prescribed insertions. Drop the sweep when the introduced content is already fenced verbatim in the plan.
    Execute every forbidden-pattern command against today's tree at authoring to prove the scope.
    A gate that fires on content no task touches is mis-scoped, not effective.
    Witness: an em-dash sweep covered two validators. They carried 15 and 23 legacy hits in frozen regions.
    The sweep blocked an otherwise clean plan as a blocking r1 finding. Whole-file modes are for files the plan leaves whole-file clean.
    A validation gate may need to bind a file whose committed bytes carry known pre-existing violations in frozen spans.
    The maintenance skill before Task 1 is the standing example. That gate selects `added-lines --base REF` over the prescribed insertions.
    Authors inspect every task-declared edited file's committed baseline directly before picking a scan mode.
    An authoring-time `touched` scan over the new plan proves the plan's bytes only. It cannot establish whether task-edited files carry legacy matches.

29. **Run every pinned validation command over the plan bytes before the first review round:**
    The pinned commands live in the plan's own Validation Commands block.
    The mechanical-gate subset includes the no-em-dash scan (`bash scripts/check-no-em-dash.sh touched`, or `added-lines --base REF` for committed baselines).
    Never run it argless: argless prints usage and scans nothing.
    The subset also includes the public-hygiene scan. Fix any em dash by hand.
    The public-hygiene scan answers in the outcome contract's vocabulary (scripts/OUTCOME_CONTRACT.md).
    Findings (exit 1, `OUTCOME: fail`) block round 1.
    A tool error (exit 3) or a run with no final `OUTCOME:` line is failed-resolution evidence.
    Fix the invocation or the deployment in that case, never the plan's prose.
    After the scans, run the structural pre-round check: `( cd <repo-root> && python3 scripts/plan_readiness.py --pre-round docs/plans/<plan-file>.md )`.
    Exit 0 with `OUTCOME: pass` means the plan has a task heading and is not under `rejected/`.
    Exit 1 blocks round 1. Exit 3 is a tool error, so fix the invocation and re-run.
    Record in the plan's Validation preamble each pinned command's outcome and the pre-round outcome.
    A pinned read-only reporter is a check that prints findings and mutates nothing, such as the sentence-length check.
    Such a reporter can exit 1 on pre-existing findings outside the bytes this plan's tasks edit.
    That exit indicts the repository baseline, not the edit, so it does not block round 1 by itself.
    Run the reporter once over the branch-point bytes and once over the edited bytes at authoring.
    Record the outcome and the disposition in the Validation preamble.
    The disposition names the branch-point exit 1 as baseline, the post-edit expectation, and the reconciliation with any upstream pass demand.
    The alternative disposition extends the task so the whole-file gate genuinely passes.
    The mechanical gates keep their blocking clause unchanged; only the read-only-reporter class takes this arm.

30. **Derive mutation-probe failing sets empirically, not by prediction:**
    A task can prescribe a temporary mutation probe. The probe can come with an expected failing-test set.
    When it does, sweep the whole selector for every assertion that observes the mutated call.
    Include PRE-EXISTING witnesses in sibling tests. Or execute the probe once at authoring time and paste the observed set.
    A prediction that covers only the new test's assertions misses siblings the selector already runs.
    The probe's RED expectation is then wrong on arrival.
    Witness: a guard plan's probe predicted two failing tests.
    An unconditional probe call also tripped the policy-only sibling's pre-existing transport witness. The r1 reviewer found it by execution.

31. **Never pin volatile working-tree state in task gates:**
    An invariant can assert another session's mutable tree state.
    Examples are specific files still dirty or uncommitted, and a peer's in-flight doc.
    When parallel sessions share the branch, such an invariant is stale on arrival.
    Peers legitimately commit and rework their own files mid-execution and mid-review.
    Anchor scope-integrity checks to a base sha recorded before the first task commit.
    Verify `git log --name-only <base>..HEAD` against this plan's own declared file lists instead (see user-level lesson #305).

32. **List-set diffs must match namespace and collation on BOTH sides, proven by execution**.
    A Validation Command can compare a generated name set (grep over runner output) against an expected literal list.
    Each side must carry the same naming form.
    Strip the family prefix with `sed`, or include it in the literals. A `grep -oE 'family/...'` capture keeps the prefix.
    Each side must also carry the same collation.
    A `sort -u`-built file emits lexical order, so pipe the literal side through `sort` too.
    Pin-vs-prescription audits alone do not catch this.
    EXECUTE the diff once at authoring time against a simulated post-change set. That set is today's real output plus the declared additions.
    Record that the diff passes, and that stripping one declared addition flips it.
    Witness from one session: a preservation diff failed on ordering alone. It then failed on full-prefixed-vs-bare names after the ordering fix.

33. **Count criteria need count gates:**
    A criterion or gate can promise a span appears exactly N times at its site.
    When it does, the command must assert the count (`test "$(grep -oF 'pin' file | wc -l)" -eq N`), not presence.
    `grep -qF` cannot fail on a duplicated pin. A duplicated insertion therefore satisfies an exactly-once criterion.
    Witness: a review round caught Evaluation Criteria promising "present exactly once at its site".
    The gates were bare presence checks. The fold converted them to occurrence-count gates.

34. **No fence-sequence content inside fenced plan blocks:**
    A Validation Command or snippet may need to match a fenced-block boundary. One example is extracting code blocks with awk or sed.
    It must then never carry a literal triple-backtick sequence.
    Such a sequence closes the plan's own fenced block at that point. It corrupts the parsing of every later section.
    Reviewers and validators read a truncated block and a shifted fence state.
    Build the boundary literal at run time instead.
    One example is `BT="$(printf '\140\140\140')"` followed by `awk -v bt="$BT" '$0 == bt "bash" {f=1;next} $0 == bt {f=0} f'`.
    Re-verify the plan's fence parsing after the edit.
    The four-backtick outer-fence rule in the Writing section covers embedded exact-content artifacts. This rule covers command content that references fences.
    Witnessed 2026-09-19: an awk extraction pattern carrying the sequence closed its own Validation Commands block mid-plan.
    The truncated block failed `bash -n` only because the authoring-time mechanical gate executed it.

35. **Fixture recipes carry placement plus teardown:**
    A validation command or recipe can create state outside the per-test temp directory. The state can be scratch git repos or fixture files.
    When it does, the command runs inside `mktemp -d`.
    It ends with an explicit teardown command, for example `rm -rf "$tmp"` or `git worktree remove`.
    Treat the teardown with the same weight as the assertions.
    Review lenses check for BOTH placement and teardown wording.
    A recipe that can leak a scratch repo onto the host tree is a plan defect. It is a defect even when its assertions pass.
    Witness: leaked scratch fixtures persisted half a day as detached GUI-visible commits.

36. **Region-scope exact-count pins when a sanctioned edit can duplicate the phrase across surfaces**.
    One task's prescribed prose can insert a phrase that a sibling task's prescribed prose also inserts.
    Examples are a fold teaching one rule to two surfaces, or a subsection pointer plus a hard-gate amendment.
    A whole-file exact-count pin then reads the union and fails deterministically post-landing.
    Scope each count to the region whose single occurrence the obligation names.
    One region tool is awk between unique sibling headings, both verified to exist.
    Keep a separate whole-file pin for the second surface's own distinct span.
    Simulate the duplicate once at authoring time, so the region boundaries are proven.
    Witness: a Step 1.4 insert and a Hard Gate amendment both carried the same subsection pointer.
    The whole-file count-1 gate failed on the first execution task.
    The duplicate simulation also runs in the joint direction.
    A fold can add, move, or remove a count obligation on a file.
    When it does, re-simulate that file's complete remaining count-gate set.
    The set holds the gates that survive the fold, plus any new one.
    Simulate against a temp copy carrying ALL prescribed insertions and removals for that file.
    Verify every expected count simultaneously in the same mechanical-audit pass rule 22 mandates.
    The single-direction witness is not sufficient.
    Witness: a fold's new count-2 gate covered a strict superstring span.
    It left the pre-existing count-1 anchor gate deterministically unsatisfiable at three post-insertion occurrences.
    The failure surfaced one review round later.

37. **Shared-body gate exercise:**
    A task can prescribe literal insertions into a shared skill body. A shared-body forbidden-term gate can cover that body.
    When it does, Validation Commands runs that gate itself, not a presence grep.
    Here that gate is `scripts/check_review_agent_portability.py`.
    A gate the plan never executes can be broken by the insertion. It then stays unproven.

38. **Producer inventory for domain-door tasks:**
    A task can introduce or tighten a fail-closed domain door on a mutator.
    When it does, the plan must carry a producer inventory.
    The inventory lists every production caller and shared test helper that reaches the guarded mutator.
    Each entry carries a Files entry and a given/expects RED canary. The canary proves the door rejects that path.
    The plan can defer instead with an explicit out-of-scope deferral. That deferral names the backlog item that carries it.
    The task's Validation Commands or interim gate must run the owning integration class for the guarded module.
    It must run that class whenever the door can reject helper paths, not only the unit suite.
    A door task without a producer inventory is a blocking plan defect.

39. **Pins over live sources carry derivation provenance:**
    A gate can pin an expected value measured from a mutable upstream. The value can be a test count, a digest, or a listing.
    The pin measures a source outside the plan's own prescribed artifacts.
    When it does, record beside the pin how the value was derived and from what source state.
    The source state names the command, the derivation date, and the upstream commit or digest.
    It also names the per-module breakdown where one exists.
    Then an execution-time mismatch is provable as source drift by comparison in one step. The re-pin names exactly what moved.
    A bare number cannot distinguish upstream drift from a deployment defect. The gate's fail path then costs an investigation round.
    State the re-derivation step explicitly: re-digest and re-pin through a plan correction.
    Never edit the pinned target to chase the count.
    Witness: a deployment plan's suite-count gate pinned the total measured at authoring time.
    An upstream commit landed before execution and added three tests. No provenance or per-module breakdown was recorded.
    The blocked task then needed a read-only git-log dig to prove the pin stale before the sanctioned re-pin.

40. **Replacement-span boundary rule (name the tail, guarantee its survival):**
    A task can prescribe replacing a quoted span. The span can sit inside a live sentence or bullet.
    When it does, the prescription must do one of two things.
    It must quote the span ending at a sentence terminator.
    Or it must name the exact tail text that follows the quoted span.
    In the second case it must also assert verbatim that the tail survives the replacement.
    A replacement text that duplicates or paraphrases the quoted span's continuation clauses is invalid.
    A mid-sentence boundary can leave tail bytes outside both the replaced span and the verbatim guarantee.
    A literal reading can then silently drop real content.
    Standing witness: docs/history/plans/completed/2026-09-27-plans-authoring-loop-contract-gates.md.
    Three consecutive review rounds staged the same defect class, with one boundary flavor per round.
    The flavors are: prefix of a longer sentence, replacement duplicating the continuation, and mid-sentence tail drop.
    The rule has a mechanically enforceable pattern.
    The task's validation lines pin the pre-replacement span and its tail as ONE contiguous fixed string against the target file.
    The boundary reading is then forced by the gate instead of reviewer inference.
    The pin executes RED-today at authoring per rule 19.

41. **Execute every fold-added fail-closed gate in both polarities, and sweep external pin suites before rewording gated prose**.
    A fold can add or rewrite a validation command.
    When it does, run the command once against the state that must pass.
    Run it once against a scratch state carrying the defect it must catch.
    Syntax and pin-presence audits do not substitute.
    An inverted comparison direction or a wrong exit mapping is invisible to both audits.
    A negated sweep can contain files this plan sanctions as retention records in its scan surface.
    Such a sweep excludes them explicitly and proves the exclusion both ways.
    The sanctioned record present passes. A genuine defect elsewhere still fails.
    When any task edit rewords, renames, or deletes prose that an external pin suite gates, grep every such suite.
    Search each suite for touched literals.
    Reconcile each beside its provenance comment in the same edit.
    Pins gate full literals and exact counts, never prefixes or intents (user-level lessons #453 and #454).

42. **Retired:**
    Backlog items carry no `Class:` line.
    The authoring pass judges the option shape from the origin body. It records the judgment in the plan's Assumptions.

43. **System-under-test naming for wrapper-converted results:**
    A wrapper can transform a lower layer's result, or it can veto that result.
    A pure reducer is the contrast case. It does not post-process or downgrade the result.
    When a wrapper is present, every test item names its system under test.
    The wrapper's post-conversion outcome gets its own named assertion.
    Any reducer-level expectation that today's wrapper already satisfies is labeled a green-at-RED regression pin, not a RED target.

44. **Extract GREEN-simulation insertions from the plan's prescribed spans, never re-type them:**
    A count or content expectation can derive from a GREEN-polarity simulation.
    Sources are rule 36's temp-copy insertions and any hand-run insertion probe.
    When it does, the simulation's inserted bytes are extracted mechanically from the plan's own prescribed spans.
    The extraction programmatically copies each task's quoted insertion text from the plan file into the scratch tree.
    Never re-type the insertions from recall of the fold.
    A simulation whose inserted bytes are not byte-identical to a span the plan prescribes is void.
    Every expectation derived from it is unpinnable.
    A hand-rebuilt insertion diverges from the prescription silently. The gate then reads the divergence, not the plan.
    Witnessed 2026-09-30: an authoring-time count gate pinned the simulated 6, where a faithful landing reads 5.
    One unprescribed summary sentence had crept into the hand-rebuilt scratch tree.
    Five review workers re-derived the 5. The cost was a blocking round, a re-pin, and a re-simulation.
    A plan whose count or content pins derive from a simulation records the extraction beside it.
    The record names the command or one-liner that copied the prescribed spans into the scratch tree.
    Then the derivation chain is re-runnable at review time.
    The chain is: prescribed span, extracted insertion, simulated tree, expectation.
    A content list an item prescribes in prose is a prescribed insertion too.
    The prose can name facts or bullets the implementer will word.
    The simulation renders one faithful wording of it beside the fenced spans.
    Do this before any count gate is trusted (witness: docs/maintenance/development_lessons.md #535).

45. **Plan-specific validation and project-wide final validation are separate obligations:**
    A plan's `## Validation Commands` block owns plan-specific validation only.
    That means the commands this plan runs at the boundaries it prescribes.
    The target project's complete-suite obligation at its final boundary is a different owner.
    That obligation is the project-wide final validation.
    The target repository's suite policy owns it (`test_suite_policy` in `.ai-playbook/facts.md`), not any individual plan.
    The two are separate obligations, each with its own boundary. The two lists are never conflated.
    A plan never restates the project's final-boundary suite requirement as one of its own commands.
    A project policy never absorbs or replaces the plan's own command list.
    When a plan instruction conflicts with the target suite policy, route the exact conflict to the operator before certification.
    The conflict can be a whole-suite requirement for a `focused-never-full` repository, or the reverse.
    A routed conflict is never silently run and never silently dropped.

46. **Interpreter-per-extension:**
    Every Validation Command invokes a script with the interpreter its extension names.
    A `.sh` path runs with `bash`. A `.py` path runs with `python3`.
    Witnessed: a certified plan prescribed `python3` for `scripts/scan-public-hygiene.sh`, a bash script.
    The executing session hit the SyntaxError at Phase 3 and substituted the interpreter mid-run.
    A plan line whose interpreter mismatches the target script's extension refuses at authoring time.
    Fix the line before the first review round.
    A mismatch that survives to certification is a named finding for the consistency lens's validation-claims checks (see `agents/skills/review-agents/consistency.md`).
    Every plan authoring copies the same standing hygiene-scan invocation form: `bash scripts/scan-public-hygiene.sh`.
    That form is pinned in `agents/skills/plans/plan-quality-gate.md`'s pre-review text-policy sweep.

47. **Measured reservoir arithmetic for compression-pay commitments:**
    A plan can commit to same-change compression paying for an insertion into a file. That is self-finance.
    When it does, the plan's Validation Commands carry the measured reservoir arithmetic instead of the posture.
    The arithmetic names the target file's byte count measured at authoring time.
    It names the owning gate's blocking ceiling class and value.
    It names the committed residual bound kept after the change.
    The numbers carry rule 39's provenance form.
    Then an execution-time mismatch is provable as source drift.
    The re-pin runs through a plan correction. Never through an edit of the landed text to chase the count.

48. **Delta expectation for threshold checks on baseline-failing files:**
    A validation command can run a threshold checker against a file whose whole-file baseline already fails.
    A threshold checker is a validation command whose exit reports counted violations against a limit, for example `scripts/check_sentence_length.py`.
    The whole-file baseline is the checker's exit status on the untouched file at the base commit.
    The baseline fails when the checker exits nonzero on that untouched file.
    When it does, the validation block pins the delta expectation: net-new violations within the limit and zero added, never a bare exit-0.
    The authoring session probes the named file's baseline once at authoring time and records the probed baseline exit in the block.
    The boundary with rule 29: rule 29 owns the authoring-time reporter run over branch-point and edited bytes and the recorded disposition; rule 48 owns the pinned expectation form; rule 29's extend-the-task alternative applies only once the extension lifts the unsatisfiable-baseline predicate.
    A threshold-checker block whose file baseline passes keeps the bare exit-0 form.
    A zero-match stale-reference sweep keeps its no-remaining-hits success condition under the existing rules, not under this one.
    Witnessed adjudication: docs/history/backlog/2026-12-06-plans-validation-threshold-baseline-expectation.md.

49. **Probe file and runner premises (advisory):**
    When a plan names a file, confirm it is tracked with `git ls-files --error-unmatch` and not excluded with `git check-ignore --no-index`.
    When a witness needs a service or container, name a runner that can run it, and verify whether missing support skips or errors on that runner.
    The plan author runs the runner check before PR creation, never after.
    This reminder is advisory: it adds no readiness blocker. The review-plan worker framing carries the matching warning-only questions.
    Witness: the 2026-12-10 consumer-project incident (an untracked, locally excluded file and a container test that errored on a runner without the service).
    Review or remove by 2027-01-31.
