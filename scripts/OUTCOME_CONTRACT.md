# Script outcome contract

Decision-making scripts (scripts that classify or gate agent work: staging,
commits, restoration, cleanup, archival, review closure, landing, or other
workflow transitions) report exactly one of four outcomes:

- **pass** (exit 0): evidence satisfies the script's stated condition.
- **fail** (exit 1): evidence establishes a modeled violation; the offending
  evidence is identified in the script's output.
- **indeterminate** (exit 2): available evidence is insufficient,
  contradictory, partially parsed, or outside the modeled cases; the script
  reports what it observed and what it could not determine and leaves the
  decision to the agent.
- **tool error** (exit 3): the script could not perform its check reliably
  (missing inputs, unsupported data, internal failure, or an unheld
  operating-context assumption). A tool error is never represented as a pass
  or as a domain finding.

## The convention

The exit code and a final stdout line `OUTCOME: <pass|fail|indeterminate|tool_error>`
carry the outcome together; human-readable evidence lines precede the final
line. Callers parse the final `OUTCOME:` line and the exit code together, and
must not infer an outcome from anything else. For a migrated script, a run
that emits no final `OUTCOME:` line (a crash, an interruption, a truncated
capture) is not a pass: treat it as tool error, stop the dependent action,
and re-derive the state from disk. Help and version metadata exits (`--help`, `--version`) emit
no `OUTCOME:` line and sit outside the contract; callers must not invoke
scripts in metadata mode inside gated flows. When a single run classifies
multiple inputs and both regressed and indeterminate paths are observed, the
run reports `indeterminate` (exit 2) and still names every regressed path in
its evidence lines: uncertainty dominates, and the caller stops and
re-derives rather than acting on the definitive subset.

## Caller obligation

An agent must not treat `indeterminate` or `tool error` as pass or fail, and
must not continue a dependent destructive or landing action on such a result:
report the script's observed/could-not-determine or error lines and re-derive
the state from disk before proceeding. Known cases keep deterministic
behavior; escalation is for uncertainty, never a substitute for implementing
expected cases.

## Operating-context assumptions (per script)

An unheld assumption classifies as tool error (environment or invocation
unheld) or indeterminate (input outside the modeled cases), never as a domain
pass or fail.

| Script | Assumptions declared | Status |
| --- | --- | --- |
| `land_squash.sh` | invocation inside a git repository; `land <task-branch> --test-cmd <cmd> [--operator-ack]` names an existing branch and a test command; the primary checkout (default: the first `git worktree list` entry, or `--primary`) is a git checkout and the merge lock is reachable through the sibling `done-lock.sh`; exit 0 landed (pass; the output can also list `land_squash: warning: ...` lines, printed once after the merge commits, when the landing archives a failing `archive-check`, an `archive-check` that could not run, or no resolvable reviews home, warning-only and never changing the exit code; a landing that archives a plan with no execution note never reaches pass, and it stops (exit 1) before the merge, naming the plan; and under `--operator-ack` the landed output carries the check's `lean-check: ...` lines printed once after the merge commits: the ack consumption line, a skip note; a stopped landing (exit 1) prints no lean-check lines and no post-merge warnings, but a no-note stop prints the archive-check warnings collected before the stop line; the contract `OUTCOME:` line never duplicates), exit 1 stopped (fail: rebase conflict after the one retry, failing test, an archived plan with no execution note (checked just before the merge, so after the tests), primary not on the base branch, merge lock not acquired, `git merge --ff-only` refused after the one retry, a hanging test suspected (the same suite listed in `timed_out` of the runner summary line on two exit-76 runs in a row, printing `hanging test suspected: <suites>`), or the landing lean check refused a `Resolution: lean` plan whose diff breaks its claim, printing `needs-operator: lean-check <plan> <measure>`; the branch is kept), exit 3 usage error (tool error; includes a `cause_check.py` missing beside the script or failing with a tool error, neither of which enters the retry) | born-conformant; rewritten as rebase, test, fast-forward (simple-concurrency-model plan, Task 5) |
| `plan_readiness.py` | a readable plan operand; a resolvable `reviews_dir` (the facts key or `--reviews-dir`) for a full run; an unreadable plan or a missing reviews_dir is tool error, never a readiness fail; the plan has a `### Task N` heading, is not under `rejected/`, meets the cause-gate rule when it is in Gate scope (a trigger or resolution refusal prints `not ready: needs-operator: <reason>`; a missing or malformed header line is a plain `not ready:` refusal; a `cause_check.py` tool error such as a shallow clone is tool error), and its latest review round file says `ready=yes` | migrated (batch 2, 2026-10-04); reduced to the plain plan-shape and verdict check by the simple-concurrency-model plan, Task 6 |
| `cause_check.py` | a `--repo` directory that is a git checkout with complete history (a missing directory, a non-repo, a shallow clone for `seen`, an unresolvable `--base` or `--head` ref, an unreadable question file, and a usage error are tool error, never a finding); `seen`, `held`, `digest`, and `lint-question` pass at exit 0 and are read-only (`lint-question` may print `lint-question: warning:` lines on exit 0 for warning-only recommendation/reason checks); `answered` exits 1 for no and `lint-question` exits 1 with one line per failed hard Question standard rule; `add-for` exits 0 when it adds the path or finds it already listed, exits 1 with the file unchanged when the header block is refused, and exits 3 for a bad path or an unreadable file; `archive-check` exits 0 clean, exits 1 per printed problem line, and exits 3 for a bad arm, a plan that is not a direct child of `docs/history/plans/` (or, for the completed arm, of `docs/history/plans/completed/`), a non-repo or a failing `git rev-parse` (a failing `git ls-files` or commit lookup in the waiver check is not a tool error and leaves the waiver unaccepted); `lean-check` exits 1 with the failing measure for a `Resolution: lean` plan whose diff adds machinery or grows the harness, exits 0 with `lean-check: skipped (<reason>)` for a plan out of Gate scope, with no fired trigger, or not resolved lean, and exits 0 with the `lean-check: ack consumed: <plan> net +<N> of <M>` line (`<M>` is the effective bound, the entry's max_net_lines capped at 10) only when `--operator-ack` consumes a positive net-growth measure via a qualifying entry in the operator-owned ack file and no other measure fails (read-only; keyed by the repository's resolved primary checkout joined with the plan path or its rename-resolved head path; consumes only the net-growth measure up to the entry bound, hard-capped at 10; the surfaces and new-file measures never yield to an ack; skipped and non-growing plans never read the ack file); on such a positive net-growth check a missing, malformed, or unreadable ack file with the flag set reads as no qualifying entry and refuses fail-closed with the `net non-test harness lines +N` measure at exit 1, never the tool-error exit 3 | new (root-cause-gate plan, Task 1) |
| `done-lock.sh` | invocation inside a git repository (the merge family keys on a resolvable git common dir); lock metadata readable and in the supported record shape (unsupported lock data is tool error); the holder's state classifiable from live evidence (a verified-live holder or a dead holder inside the grace window fails with holder evidence; a meta-less lock past the incomplete age or an unverifiable holder identity is indeterminate); the acquire subcommands' stdout stays eval-consumed exports only, so their final `OUTCOME:` line is on stderr (the declared placement deviation) | migrated (batch 1, 2026-10-03) |
| `review_thread_gate.py` | a readable, shape-conforming marker when present; a gh installation authenticated for `--live`; an unreadable or shape-violating marker or inventory is tool error | migrated (batch 2, 2026-10-04) |
| `revert_set_classifier.py` | invocation inside a git repository with a resolvable `--repo` and resolvable revs; git answering outside its 0/1 vocabulary is indeterminate | migrated (batch 2, 2026-10-04) |
| `check_cleanup_scope_baseline.py` | invocation inside a git repository (a non-repo root is tool error); a `--base` operand resolving to a commit (an unresolvable base ref is tool error); invocation with a `--base` operand (its absence is a usage tool error through the argparse override); git plumbing over the resolved inputs answering outside its vocabulary is indeterminate; `--selftest` is a metadata-mode diagnostic (no OUTCOME line) | migrated (batch 2, 2026-10-04) |
| `rearm_on_touch.py` | a readable scheduler state file at the resolved path; an unparseable state file is tool error; the verdict JSON is the decision payload and every classified verdict passes on the exit channel | migrated (batch 2, 2026-10-04) |
| public-hygiene scan (`scan-public-hygiene.sh`) | invocation from a readable repository root (`PUBLIC_HYGIENE_REPO_ROOT` or the working directory); a readable shared deny-patterns file (a missing file is tool error); readable named inputs in `--files` mode (an unreadable or invalid path argument is tool error); no indeterminate class exists (the scan's inputs are readable bytes or the run is a tool error); the runtime-home twin is a verified symlink into the canonical scripts directory, so it tracks the canonical bytes and inherits the migration at landing; `--selftest` is a metadata-mode diagnostic (no OUTCOME line) | migrated (batch 2, 2026-10-04) |
| `check_run_continuity.py` | an existing `--repo` directory carrying a `.git` entry (a nonexistent `--repo` path and a path with no `.git` entry, a path that is not a checkout at all, are tool error naming the path); git answering over that checkout; the recorded `--branch`; the default inputs readable or their absence the modeled check fail line, never tool error (`--facts` defaulting to `.ai-playbook/facts.md` under `--repo`, the reviews directory resolved from the facts file's TOML-fenced `reviews_dir` key through `facts_paths.resolve_toml_key_raw` or a `--reviews` override); `--skip-worktree-checks` (the primary placement) reports the three worktree checks as `skipped` while the facts and reviews checks stay enforced; the full outcome mapping of the `check` subcommand: five per-check lines (`<name>: pass <evidence>` or `<name>: fail <observed evidence>`), all passing or skipped reaching exit 0 with the final `OUTCOME: pass` line, any fail line exit 1 with every check line still reported before `OUTCOME: fail`, a git plumbing failure over an existing checkout (a pruned registration whose `.git` gitfile remains, a corrupt gitfile) the one indeterminate class at exit 2, its evidence naming the invalid gitfile and the per-check lines suppressed, and usage errors through the argparse override, a nonexistent or non-checkout `--repo`, plus any unexpected internal failure the tool-error class at exit 3 (message on stderr, the final `OUTCOME: tool_error` line on stdout, so every classified run still ends with exactly one final `OUTCOME:` line); `--help` stays a metadata exit | born-conformant (the worktree-continuity-probe plan, 2026-10-06) |
| `scheduler_state_verify.py` | a readable scheduler-state path operand (the default operand resolves relative to the repo anchor, the git toplevel; an unresolvable repo anchor, an unreadable file, or malformed JSON (including non-standard constants such as NaN and Infinity) is tool error, never a finding); read-only over the checked path (no write, no temp file, no atomic replace); the schema-4 check inventory mirrors at authoring from `agents/skills/maintenance/state-file.md` (the required top-level fields, the schema field's recorded value, the children entry keys, the optional `children[].note` string validation, and the newest-30 prefix-scoped caps for the `carrier-exit|` and `carrier-retry-arm|` notes classes) and `agents/skills/maintenance/survey-arms.md` (the carrier-liveness notes newest-30 prefix-scoped cap), with a same-change sync duty from the state-file module's post-write verification leg; notes entries tolerate object and plain-string shapes and flag any entry that is neither; a usage error such as an unknown flag is tool error, as in the sibling born-conformant rows; `--help` stays a metadata exit; a parseable document is either shape-conforming or carries findings naming the violated contract term, so the outcome mapping is exit 0 pass, exit 1 fail, exit 3 tool error, and no indeterminate class exists | born-conformant (the state-edit-corruption-inline-recovery-gap plan, 2026-11-24) |
| `check_sentence_length.py` | one or more readable UTF-8 Markdown file operands (a missing, unreadable, or undecodable operand is tool error, never a report line); read-only over every operand (no write, no temp file); prose selection, word tokens, and sentence breaks follow the module docstring (front matter, fences, headings, table rows, block quotes, and blank lines are skipped; a code span is one word); one operand or many, the mapping holds: every readable operand is reported, a tool error on any operand dominates the outcome, exit 1 needs a sentence over 25 words, a usage error through the argparse override is tool error, and `--help` is a metadata exit; no indeterminate class exists | born-conformant (the clear-technical-english-reach plan, 2026-11-28) |
| `stack_review_round.sh` | a git repository operand (`require_git_repo`; invocation outside a repository is tool error), a clean starting index and worktree for `restack` (a dirty state refuses before mutation with the caller's changes preserved), the stack run record's ordered chain and one current recorded base per descendant (`--base branch:sha`; a missing or unknown recorded base, an unresolvable base or old tip, a wrong chain order, and an old tip that is not the first descendant's recorded base refuse before any backup reference or rewrite); Method C replay semantics (backup refs before any rewrite, per-link checkout plus `git rebase --onto` with parentage and commit-count verification, conflict abort-and-restore); restoration restores every rewritten branch ref, the checked-out index/worktree, and the caller's original checkout target, and a restoration failure names the failed path and is tool error; per-branch push evidence with a mixed severity mapping (fail and indeterminate both reported); `--help` is a metadata exit | born-conformant (the stack-review-round-helper-follow-ups plan, 2026-11-30) |

The ranking orders the table by the consequence of a wrong classification
(landing and closeout gates above advisory checks) and by assumption
volatility. The table is the migration register, not a claim of complete
coverage: a decision script absent from it is still outside the contract
until its own row lands. Assumptions are declared at each migration's
authoring, never pre-registered here. Scripts still on legacy semantics keep
their documented exit meanings (several use exit 2 as tool failure) until
their own migration lands; the contract's readings (exit-2-means-
indeterminate and the no-final-OUTCOME-line rule) apply only to migrated and
born-conformant scripts. A born-conformant script is held to the migrated
script's readings: the final `OUTCOME:` line, the four exit codes, and the
declared assumptions.

## Compatibility note

Batch 1 (2026-10-03, the landing and closeout gates) migrated
`done-lock.sh`. The guard-family
contract (0 pass, 1 refuse, 2 tool failure) is retired on the python
gates and their former exit-2 readings are gone: plumbing failures over
resolved revs are indeterminate (exit 2), while usage, argparse (overridden),
unresolvable-input, and unreadable-input failures are tool error (exit 3);
modeled refusals stay exit 1. done-lock remapped its held and max-wait
exhaustion arms from exit 2 to exit 1 (fail with holder evidence), classifies
ambiguous-holder and incomplete-too-new stale-clean shapes as indeterminate
(they already exited 2 and keep the code), and moved usage, not-a-git-repo,
and release-refusal arms to exit 3; its acquire subcommands emit the final
`OUTCOME:` line on stderr because their stdout is eval-consumed exports (the
declared placement deviation). The done-sweep pair moved its usage-error and
missing-lib arms from exit 2 to exit 3 (tool error on stdout), captures a
raising gate helper as an indeterminate run. One declared preservation
exception introduces a new modeled arm: the prestage type-change case
(previously a stale refuse or a bogus byte-equality pass) classifies
indeterminate, with indeterminate dominating refuse in a multi-path run while
every regressed path stays named. The sweep pair this batch also migrated has since been deleted.

Batch 2 (2026-10-04, the review and maintenance advisory tier) migrated
`plan_readiness.py`, `review_thread_gate.py`,
`revert_set_classifier.py`,
`rearm_on_touch.py`, `check_cleanup_scope_baseline.py`, and the
public-hygiene scan (`scan-public-hygiene.sh`), completing the register's
migrated rows. The
guard-family "tool failure" stderr prefix retires on the revert-set
classifier. The former exit-2 readings are gone on the python CLIs
whose usage errors were argparse exits (plan_readiness, review_thread_gate, revert_set_classifier, rearm_on_touch):
argparse is overridden so a usage violation is a tool error (exit 3) with
the final `OUTCOME: tool_error` row on stderr, and `--help` stays a
metadata exit. The named remapped arms are tool error now: the
review-thread gate's six read
and fetch arms (formerly exit 1 beside the unclosed-threads verdict; the
missing-marker skip stays a modeled pass at exit 0, and a malformed
inventory JSON joins the tool-error class), the rearm-on-touch
malformed-state and unexpected-exception arms (formerly exit 2; every
classified verdict keeps exit 0 with the verdict JSON still the parseable
payload and the OUTCOME line following it), the hygiene scan's own-error
class (formerly exit 2; clean 0 and findings 1 are unchanged), and the
release-rewrite privacy gate's `invoke_scanner` branch, re-keyed from the
scanner's old exit 2 to its new exit 3 with the findings fall-through kept
and scanner stdout still discarded, so the OUTCOME-line check is
inapplicable there. The witnessed indeterminate classes are the classifier
pair's plumbing-failure arms: a git plumbing failure over already-resolved
inputs is indeterminate (exit 2) on `revert_set_classifier.py` and on the
cleanup-scope checker, whose legacy internal-error class split accordingly
(the `cleanup-scope: internal error` prefix retires into the split arms).
The declared deviations: the two embedded selftest harnesses (`check_cleanup_scope_baseline.py --selftest` and the hygiene scan's `--selftest`) are metadata-mode diagnostics emitting no OUTCOME line (their verdicts ride their own assertions and exit codes).

