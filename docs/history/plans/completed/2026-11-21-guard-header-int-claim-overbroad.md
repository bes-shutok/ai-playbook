# Plan: py_guard.sh header INT trap claim scoped to foreground wrappers

Backlog origin: docs/history/backlog/2026-11-21-guard-header-int-claim-overbroad.md
Authoring claim: 2026-11-21-guard-header-int-claim-overbroad.md (session sess_b4a11ae5-2620-4c41-80c9-a68e2268057d)
Driving force: code-quality
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-guard-header-int-claim-overbroad-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list; a series in which no round carries a source-plan identity resolves to its highest rN lexically)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (branch tip 09be14799, squash-landed via land_squash)

## Terms

- py_guard.sh header: the leading `#` comment block of `scripts/py_guard.sh`, through the Machinery admission paragraph.
- Mechanics signal sentence: the header's `Signals:` sentence inside the Mechanics paragraph; the surface this plan amends.
- Backgrounded wrapper: the deployment shape where a launcher starts py_guard.sh as a background job (an agent shell call or a spawned process sent to the background); the verified trigger is the background-job SIG_IGN inheritance: bash starts it with SIGINT ignored (inherited across fork and exec), so the script's INT trap never fires (UL#572, projects/.ai-playbook/development_lessons.md; a foreground launch, including a Python subprocess that awaits the child, traps INT fine).
- Foreground-effective: an arm of the signal sentence that holds only when the wrapper runs in the foreground, where SIGINT is not ignored on entry and the trap can fire.
- Suite docstring: the leading docstring of `scripts/test_py_guard.py`; its signal sentence ("SIGTERM and SIGINT each kill the whole group before exiting") is the named remaining over-claim surface: it describes an INT pin the suite does not carry (one signal test, SIGTERM-only), and editing it is outside this plan's declared scope arms (r1-F1 residue; filed row).
- Untrappable-SIGKILL residual: the acknowledged header residual that a bare SIGKILL of the wrapper alone leaves the group running unguarded.

## Why

The header's signal sentence says INT/TERM/HUP reaching the wrapper kill the group as well. For a backgrounded wrapper, the common deployment shape, bash inherits SIG_IGN for SIGINT and the trap cannot fire, so the wrapper survives an INT entirely (no orphan: the hazard needs the wrapper dead). The truthful residual is documented in the R1 panel receipt (its finding 4 records the SIGINT parametrization revert) and UL#572; the header, the first surface a reader checks, still over-claims and contradicts them. The suite docstring's own signal sentence stays unscoped and mis-describes the pins (it names a SIGINT pin the suite does not carry); this plan records that sentence as a named remaining surface rather than claiming an agreement, because suite-file edits sit outside the entry's scope arms (r1-F1).

## Gist & Examples

TLDR: the guard header's signal sentence scopes its INT arm to foreground wrappers and names the backgrounded-INT no-op beside the untrappable-SIGKILL residual, so the first surface a reader checks stops over-claiming the INT trap (code-quality).

**Before (today):** a reader of `scripts/py_guard.sh` sees "Signals: INT/TERM/HUP reaching the wrapper kill the group as well" and trusts the INT arm for a backgrounded launch (an agent shell call or a spawned process sent to the background). A SIGINT sent to that backgrounded wrapper leaves the wrapper and its group alive; the documented truth lives only in the R1 receipt and UL#572 (the suite docstring's own signal sentence is itself unscoped).

**After (this plan):** the same sentence claims SIGTERM for every launch context, SIGHUP with the ignored-on-entry exception (nohup), scopes INT to foreground wrappers, and states the backgrounded behavior: the wrapper inherits SIGINT ignored, cannot trap it, and survives an INT entirely; SIGKILL stays untrappable. One comment clause changes; no executable byte moves.

**Edge cases:** the pins suite is untouched: its single signal test drives the wrapper in the foreground, where the INT trap really fires, so the pins match their launch context (the suite docstring's unscoped signal sentence is the named remaining surface, r1-F1; a follow-up row files the residue). The cross-project twin `~/.ai-playbook/scripts/py_guard.sh` is a symlink to this file; the file neither moves nor renames, so the twin stays valid with no action. The current sentence's em-dash is rewritten away as part of the clause (the new sentence uses plain punctuation).

## Outcome

One plain sentence: the guard header states the INT trap's true efficacy boundary instead of over-claiming it.

- A reader of `scripts/py_guard.sh` sees the INT arm scoped to foreground wrappers, with the backgrounded-INT no-op named beside the untrappable-SIGKILL residual.
- The header agrees with the R1 panel receipt and UL#572 on the backgrounded-INT residual; the suite docstring's unscoped INT sentence is recorded as a named remaining surface (out-of-scope residue with a filed row), so the plan claims no agreement that does not exist.
- Behavior is unchanged: the guard's executable bytes are identical before and after (comment-only change), and the pins suite stays green.

Gate delta: none; no gate, fence, refusal class, validator, lock, ledger, schema field, or prose duty is added or removed; the change is one comment clause in an existing header.

## Assumptions

- assume the fix is one clause in the Mechanics paragraph's signal sentence and nothing else in the file; basis: the origin row's Suggested direction and entry scope arm 1 (simpler-design comparison recorded 2026-11-21: a header rewrite or a docstring-mirror restructure was priced against the one-clause fix and rejected as growth without a witness).
- assume no suite edit: the pins already match their launch context (the suite's single signal test drives the wrapper in the foreground, where the INT trap fires); the suite docstring's signal sentence stays unscoped and mis-describes the pins; basis: the `scripts/test_py_guard.py` signal test (SIGTERM-only, r1-verified), the R1 receipt's SIGINT parametrization finding, and entry scope arm 2.
- assume UL#572's semantics applied verbatim: bash cannot trap a signal ignored on entry; a backgrounded wrapper inherits SIG_IGN for SIGINT and survives an INT entirely (no orphan: the hazard needs the wrapper dead); SIGTERM stays effective in every launch context and SIGHUP everywhere except launchers that ignore it on entry (r1-F4 probed nohup execs with SIGHUP at SIG_IGN); basis: UL#572 in projects/.ai-playbook/development_lessons.md, the guard-suite panel session's direct probe (the origin row's Origin class), and the r1 risk worker's nohup probe.
- assume the origin row's Suggested direction over-attributes the residual to the suite docstring alongside the R1 receipt; the plan corrects the attribution per r1-F1 (the docstring's only INT wording is the unscoped sentence) and keeps the row's one-clause, comment-only, no-suite-edit shape intact (declared disagreement recorded per the filing-class consumption rule).

Decision points requiring a grill: none remain.

## Standing constraints

- Comment-only change: the edit touches only `#` comment lines of `scripts/py_guard.sh`; no executable byte may move (entry scope arm 2).
- No new machinery (entry scope arm 3): no gate, validator, suite case, lock, or ceremony is added.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the amended sentence states exactly the verified signal semantics (INT foreground-effective only; a backgrounded wrapper inherits SIGINT ignored, cannot trap it, survives an INT entirely, no orphan; SIGTERM effective in every launch context with SIGHUP carrying the ignored-on-entry exception; the untrappable-SIGKILL residual preserved with its rationale).
- consistency: the header no longer contradicts the R1 receipt or UL#572 on the INT residual; the suite docstring's unscoped sentence is recorded as the named remaining surface (a filed residue row), not claimed as agreement.
- minimality: one sentence replaced; no other line of the file changes.

**Done when:**
- `scripts/py_guard.sh`'s signal sentence scopes the INT arm to foreground wrappers, claims SIGTERM for every launch context with the SIGHUP ignored-on-entry exception named, and keeps the backgrounded-INT no-op beside the untrappable-SIGKILL residual.
- The diff of `scripts/py_guard.sh` against main contains only comment-line changes.
- The pins suite passes (13 tests, green on main at authoring).

**Ship when:**
- none (repository-internal documentation-in-code change; no deployed, cross-team, or human-owned condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/py_guard.sh` (Task 1)

**Tests:**
- `scripts/test_py_guard.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/test_py_guard.py` edits (including its docstring's unscoped signal sentence); reason: suite-file edits sit outside the entry's scope arms (arm 2); the docstring residue is the named remaining surface with a filed follow-up row (r1-F1).
- `projects/.ai-playbook/development_lessons.md` (UL#572); reason: the lesson is the verified source the clause cites, not a surface this plan edits.
- `docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md` (the dossier row); reason: the row owns the guard's behavior dossier; this plan owns only the header's INT claim (the origin row's Cluster note).

## Validation Commands

Validation preamble (authoring-time record, per the plans skill's rule 29; recorded 2026-11-21, authoring worktree bytes):

- Em-dash scan over the plan bytes: the plan carries no em-dashes (fixer full mode reported 0 substitutions at authoring).
- Public-hygiene scan: pass at authoring.
- Baseline: `scripts/test_py_guard.py` collected 13 tests, all passing on main at authoring (guard-wrapped run).
- r1 fold (2026-11-21): checks 3 and 4 rewritten wrap-tolerant over the newline-and-comment-marker-flattened text (r1-F2: the old sentence wraps across comment lines 25-26, so the line-oriented grep was vacuous); both polarities probed at the fold: red on current bytes (check 4's forbidden literal matches flattened; check 3's new phrases absent), green over a simulated wrapped replacement, and the bypass polarity (old sentence retained beside the new clause) still fires check 4. Rule 29 RED-today record after the fold: check 4 red on current bytes (flips GREEN at execution), check 3 red by design (its new-clause phrases exist only after execution), check 1 green (13 passed), check 2 red by design (no guard diff exists at authoring).

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1

# 1. Pins suite stays green over the comment-only change (regression guard; green on main at authoring)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_py_guard.py -q || { echo "pins suite failed"; exit 1; }

# 2. Comment-only: every changed line of the guard is a comment line (fail-closed; no executable byte moved)
DIFF="$(git diff main -- scripts/py_guard.sh | grep -E '^[+-]' | grep -vE '^(\+\+\+|---)')"
if [ -z "$DIFF" ]; then echo "no diff found against main for scripts/py_guard.sh"; exit 1; fi
if printf '%s\n' "$DIFF" | grep -vE '^[+-][[:space:]]*#' >/dev/null; then
  echo "non-comment line changed:"; printf '%s\n' "$DIFF" | grep -vE '^[+-][[:space:]]*#'; exit 1;
fi

# 3. The amended sentence scopes INT to foreground, names the backgrounded no-op, the HUP ignored-on-entry
#    exception, and the SIGKILL residual (fail-closed; wrap-tolerant: the header wraps comments near 76 chars,
#    so every phrase pin matches over the newline-and-comment-marker-flattened text, r1-F2)
FLAT="$(tr '\n' ' ' < scripts/py_guard.sh | sed -e 's/# / /g' -e 's/  */ /g')"
for PHRASE in "INT is foreground-effective only" "inherits SIGINT ignored" "survives an INT entirely" "SIGHUP ignored" "untrappable"; do
  case "$FLAT" in *"$PHRASE"*) : ;; *) echo "header missing required phrase: $PHRASE"; exit 1;; esac
done

# 4. The over-claim is gone (fail-closed; wrap-tolerant flattened form, r1-F2: the old sentence wraps across
#    comment lines 25-26 so the line-oriented grep was vacuous; the flattened literal matches the current
#    bytes, so this check is genuinely red-before and green-after)
case "$FLAT" in
  *"Signals: INT/TERM/HUP reaching the wrapper kill the group as well"*) echo "old over-claiming sentence still present"; exit 1;;
esac
```

### Task 1: Scope the guard header's INT arm to foreground wrappers

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/py_guard.sh`

- [x] Replace the Mechanics paragraph's signal sentence so INT is foreground-effective only: a backgrounded wrapper inherits SIGINT ignored, bash cannot trap it, and the wrapper survives an INT entirely (no orphan: the hazard needs the wrapper dead) [class: IMPLEMENTATION_REQUIRED]
- [x] In the same replacement, claim SIGTERM for every launch context, name the SIGHUP ignored-on-entry exception (nohup execs with SIGHUP ignored, so a nohup-launched wrapper cannot trap it), and preserve the bare-SIGKILL residual with its no-setpgid rationale, rewritten with plain punctuation per the Edge cases (r1-F3) [class: IMPLEMENTATION_REQUIRED]
- [x] Witness: given the amended header, expects the INT arm scoped to foreground wrappers with the backgrounded no-op named beside the untrappable-SIGKILL residual, SIGTERM claimed for every launch context, and the SIGHUP ignored-on-entry exception named (r1-F4) [class: REPOSITORY_TEST]
- [x] Witness: given the diff against main, expects the old unscoped sentence "Signals: INT/TERM/HUP reaching the wrapper kill the group as well" to appear nowhere in the header (r1-F2: the flattened check is the honest red-before form) [class: REPOSITORY_TEST]
- [x] Witness: given the diff of `scripts/py_guard.sh` against main, expects every changed line to be a comment line (safety witness: no executable byte moves) [class: REPOSITORY_TEST]
- [x] Run the pins suite over the edited file; expect GREEN (13 tests, green on main at authoring) [class: REPOSITORY_TEST]
- [x] Commit: `docs: scope py_guard INT trap claim to foreground wrappers` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- Former backlog item: docs/history/backlog/2026-11-21-guard-header-int-claim-overbroad.md (deleted in the same completion commit; executed as planned, one comment clause in scripts/py_guard.sh, all four validation checks green, pins suite 13 passed).
- Residue: the suite docstring's unscoped INT sentence stays out of scope per r1-F1, filed as docs/history/backlog/2026-11-21-py-guard-suite-docstring-unscoped-int-sentence.md (still open at completion).
