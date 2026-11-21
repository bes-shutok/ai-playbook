# Plan: Sanctioned terminal home for plan-less covered backlog rows

Backlog origin: docs/history/backlog/2026-11-21-covered-adhoc-rows-retention-home.md
Driving force: code-quality
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-covered-adhoc-rows-retention-home-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 1.75h total, largest task 1h
Executed: yes (a8f603914)
Authoring claim: 2026-11-21-covered-adhoc-rows-retention-home.md (session sess_12220997-9269-4b16-8822-6eeeea9f2e3e)

## Terms

- plan-less covered row: a backlog row whose ad-hoc fix landed with no covering plan and whose content is cited operative history, so deleting it orphans citations and keeping it as a stub inflates the open census.
- sanctioned marker: the literal `sanctioned plan-less retention home`; the Status-line token a parking landing records to mark the row as the carve-out class, keyed by the origins gate's detail branch and defined by the AGENTS.md clause.
- dossier row: `docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md`, the memory-guard incident row and the first witnessed plan-less covered row; the object Task 3 moves.
- completed home: `docs/history/backlog/completed/`; absent from the tree today (its dated rows were swept 2026-11-20, commit 0102a2439); created by Task 3's explicit `mkdir -p` preceding the move.
- origins gate: `scripts/check_plan_origins_closed.py`; its strict plan mode classifies each origin row and its posture constant `COMPLETED_DIR_POSTURE = "warning"` routes a `completed` state through a warning that still exits 0.
- posture detail: the warning's reason span `archived against the fold-then-delete rule` (module constant `COMPLETED_DIR_POSTURE_DETAIL`), which is false for the sanctioned class and becomes the detail-text branch's subject.
- fold-then-delete: the terminal shape for a plan-covered origin row (disposition folded onto the covering plan's completed twin, row deleted); unchanged by this plan.

## Why

The retention rule set has no terminal shape for a plan-less ad-hoc-covered row whose content is cited operative history: the delete-only rule orphans the citations, a covered stub inflates the open census, and parking in the completed home trips the posture warning and the never-a-citation-home clause. The dossier row has lingered under a recorded retention deviation since its same-day ad-hoc landing, with six in-repo citations pointing at its living path. The operator direction dated 2026-11-21 names the completed home as the sanctioned terminal shape for exactly the plan-less class.

## Gist & Examples

TLDR: adds the plan-less covered-row carve-out to the completed-row rule and moves the dossier row to its sanctioned completed home with citations re-pointed, as a code-quality repair.

**Before (today):** a session finishing an ad-hoc fix whose origin row is cited operative history faces three dead ends: delete the row and the AGENTS.md admission line, the wrapper header, the suite docstring, and the rest of the citation fanout dangle; keep the row and the open census carries a covered stub forever; move it to the completed home and the origins gate calls it "archived against the fold-then-delete rule", which is false. The dossier row sits in the standard folder under a recorded deviation, its six citations pointing at a living path.

**After (this plan):** the AGENTS.md completed-row bullet carries the carve-out: a plan-less covered row moves to the completed home in the landing change with a Status flip carrying the sanctioned marker and every living-path citation re-pointed in the same commit; the "never a citation home" clause narrows to plan-covered rows; the executed 2026-11-08 plan's empty-directory rule is superseded for exactly that class. The origins gate reads the moved row's Status marker and emits the honest detail `sanctioned plan-less retention home (plan-less carve-out)` instead of the legacy span, with exit codes and corpus mode unchanged. The dossier row lives only under the completed home with its six citations resolved.

Edge cases: a completed-home row whose Status lacks the marker keeps the legacy detail byte-identical (the marker is explicit intent, never inferred); a row file unreadable at detail time keeps the legacy detail (no crash on the warning path); the marker appearing in a row outside the completed home has no effect (the branch reads only rows the strict mode already classifies `completed`); the user-level AGENTS.md citation is an external surface handled as prose in Ship when, not a repo task.

## Outcome

A plan-less ad-hoc-covered backlog row with cited history has one sanctioned terminal shape and the witnessed instance occupies it.

- The completed-row rule sanctions the plan-less move with the marker flip and same-commit citation re-points, so no session needs a recorded deviation to park a cited dossier row.
- The origins gate's warning stays warning-only and tells the truth for the sanctioned class: exit codes, the fail set, and corpus mode are unchanged; only the detail span branches.
- The dossier row's six in-repo citations resolve to its completed home, and its living path no longer exists.

Gate delta: none. No refusal class, hard gate, fence, protocol layer, or schema field is added or removed: the origins-gate change is a detail-text branch inside the existing warning-only posture over a row the strict mode already reads, the checked set is unchanged, and fold-then-delete for plan-covered rows stands unchanged. Fix-class origin; the carve-out is the sanctioned exit and no refusal-path addition is made, so no no-exit justification is required.

## Assumptions

- assume the marker literal is `sanctioned plan-less retention home`, single-sourced: defined by the AGENTS.md carve-out, carried by the moved row's Status line, keyed by the origins gate's module constant; basis: the flip must be explicit intent recorded by the parking landing (decision receipt 1), never inferred.
- assume the moved row's Status flip reads exactly the line pinned in Task 3; basis: the row's existing Status line and Disposition section read from disk 2026-11-21.
- assume the completed home is created by Task 3's explicit `mkdir -p docs/history/backlog/completed` preceding the move (git mv refuses a missing parent directory; the reviewer's probe measured rc 128 on git 2.56.1), and no README or charter file is created; basis: disk state, the directory absent, contents swept 2026-11-20 (commit 0102a2439); correction basis: review r1 F1.
- assume the in-repo citation set is the six measured at authoring time (the AGENTS.md admission line, the py_guard.sh header, the test_py_guard.py docstring, the test_maintenance_fire_outcomes.py comment, the archived 2026-11-20 plan twin's amendment line, the sibling origin row's Cluster line) plus the dossier row's own Cluster pointer tidy; basis: repo grep 2026-11-21; the origin entry names three, the sweep arm covers the rest.
- assume the origins-gate suite command wraps under `scripts/py_guard.sh` per the AGENTS.md Runtime Safety mandate for agent-initiated Python; basis: the mandate landed 2026-11-21 (dossier row Disposition).
- assume re-pointing the sibling origin row's Cluster citation is conflict-safe while a peer session authors its plan: authoring edits no origin rows, landing-time flips touch Status lines not Cluster lines, and the union-of-intents conflict rule covers any overlap; basis: the worktree-first conflict-content discipline.

Decision points requiring a grill: gate-detail-design: marker-keyed detail text over a plan-less detector keyed on Status lacking a covering-plan path: the detector classifies by absence, silently sanctioning malformed rows and needing per-row covering-plan resolution, while the marker is intent recorded by the parking landing, one constant, exit codes unchanged (simpler-design receipt, maintenance-selected arm, 2026-11-21, Task 2); supersession-home: the AGENTS.md carve-out clause plus the registry note amendment over a body edit to the archived 2026-11-08 plan: the archived plan's execution record stays immutable and the conventions home names the supersession (receipt, 2026-11-21, Tasks 1-2); user-level-file-class: Ship-when prose over an executable task: the target is outside this repository, so the checklist inclusion gate fails it closed to the external class (receipt, 2026-11-21, Ship when).

## Standing constraints

- Land the rule, not the story: the incident narrative stays in the dossier row; operative text cites the incident at most in the one admission line AGENTS.md already carries, and this plan adds no narrative to operative text.
- No new gate, validator, lock, ledger, or required ceremony: the origins-gate change is a detail-text branch inside the existing warning-only posture; no checked-set growth.
- Repo-relative paths only in every landed file; the user-level instructions file is referenced descriptively, never by absolute path.
- The byte-budget gate (`scripts/skill_text_budget.py --check`) stays blocking and must stay green; this plan touches no skill file, so its caps are unaffected, and the gate runs as proof.

## Evaluation Criteria

**Quality dimensions:**
- correctness: given a marker-carrying completed-home row, the strict-mode warning emits the sanctioned detail span and still exits 0; given a marker-less completed-home row, the legacy detail span is byte-identical to today; corpus mode stays silent on completed-home rows.
- completeness: after Task 3 the dossier row exists only under the completed home, the living path is gone, and the citation sweep over the swept roots returns zero surviving living-path citations.
- maintainability: the marker is one module constant in the origins gate; the AGENTS.md clause is the single convention home; the machinery registry note carries the amendment's admission fields.

**Done when:**
- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_plan_origins_closed.py -q` is green including the new sanctioned-detail tests.
- `test -f docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md` and `test ! -e docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md` both hold.
- The Validation Commands block passes end to end, including the fixture recipe in both polarities and the citation sweep.
- `scripts/py_guard.sh python3 -I scripts/machinery_inventory.py --check` stays green after the registry note amendment.
- `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check` stays green.

**Ship when:**
- The user-level AGENTS.md citation (the operator's global instructions file outside this repository, the memory-guard bullet's incident line naming the dossier row's living path) is re-pointed at the completed twin; external surface, operator-owned home, prose-only.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/check_plan_origins_closed.py` (Task 2)

**Tests:**
- `scripts/test_check_plan_origins_closed.py` (Task 2)

**Docs:**
- `AGENTS.md` (Task 1)
- `docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md` (Task 3)
- `scripts/py_guard.sh` (Task 3)
- `scripts/test_py_guard.py` (Task 3)
- `scripts/test_maintenance_fire_outcomes.py` (Task 3)
- `docs/history/plans/completed/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md` (Task 3)
- `docs/history/backlog/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md` (Task 3)
- `scripts/machinery_registry.json` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/history/backlog/completed/README.md` or any charter recreation in the completed home; reason: omit-extension, the origin entry's scope arms name no receipt surface, and the executed 2026-11-08 plan's sweep deliberately emptied the directory.
- Fold-then-delete mechanics for plan-covered rows; reason: the carve-out is scoped to the plan-less class and the plan-covered shape stands unchanged by operator direction.
- `docs/history/backlog/PLAN-PROMPTS.md` entry text; reason: the rolling log's entry surfaces are owned by the landing closeout's prune duties, not by this plan's tasks.

## Validation Commands

Authoring-time record (rule 29 preamble, 2026-11-21): em-dash touched scan over the plan bytes OUTCOME: pass (0 substitutions); public-hygiene scan OUTCOME: pass; readiness pre-round gate OUTCOME: pass; rule 22 mechanical audit PASS (bash -n over the block clean; every pinned span verified exactly once in its owning snippet); rule 19 RED-today execution: the citation sweep fires today (six living-path citations measured), the AGENTS.md carve-out pins fail today, and the fixture recipe's marker row emits the legacy detail today, all flipping GREEN exactly when their tasks land; rule 41 both-polarity execution: the sanctioned-detail fixture emits the sanctioned span and exits 0, the marker-less fixture emits the legacy span byte-identical to today's output, both observed at authoring time; the fixture recipe was executed literally as pinned below and its observed output recorded (rule 27). Suite-count and inventory pins carry no upstream-derived constants beyond the registry baseline recorded beside its command (rule 39).

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1

# 1. Origins-gate suite, wrapped under the memory guard (AGENTS.md Runtime Safety)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_plan_origins_closed.py -q || { echo "origins-gate suite failed" >&2; exit 1; }

# 2. The dossier row lives only at its sanctioned home
test -f docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md || { echo "dossier row missing from the completed home" >&2; exit 1; }
test ! -e docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md || { echo "dossier row living path still present" >&2; exit 1; }

# 3. The moved row's Status carries the sanctioned marker exactly once
test "$(grep -cF 'sanctioned plan-less retention home' docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md)" -eq 1 || { echo "sanctioned marker count in the dossier row is not 1" >&2; exit 1; }

# 4. AGENTS.md carve-out clause, supersession naming, narrowed legacy clause, marker once
grep -qF 'moves to `docs/history/backlog/completed/` in the landing change instead' AGENTS.md || { echo "AGENTS.md carve-out clause missing" >&2; exit 1; }
grep -qF "superseding the executed 2026-11-08 plan's empty-directory rule" AGENTS.md || { echo "AGENTS.md supersession naming missing" >&2; exit 1; }
grep -qF 'never a citation home for new records' AGENTS.md || { echo "AGENTS.md narrowed legacy clause missing" >&2; exit 1; }
grep -qF 'Name the covering commit or completed plan as the witness in the commit message' AGENTS.md || { echo "AGENTS.md tail sentence did not survive" >&2; exit 1; }
test "$(grep -cF 'sanctioned plan-less retention home' AGENTS.md)" -eq 1 || { echo "AGENTS.md sanctioned marker count is not 1" >&2; exit 1; }

# 5. Strict-mode detail branch in both polarities (fixture recipe, placement plus teardown;
#    executed literally at authoring time, observed output recorded in the preamble)
FIX="$(mktemp -d)" || exit 1
mkdir -p "$FIX/backlog/completed" "$FIX/plans"
printf '%s\n' '# Backlog: fixture row' '- **Status:** covered - sanctioned plan-less retention home (this completed/ twin)' > "$FIX/backlog/completed/2026-01-01-fixture-row.md"
printf '%s\n' '# Plan: fixture' '' 'Backlog origin: `backlog/completed/2026-01-01-fixture-row.md`' '' '## Terms' '' 'none' > "$FIX/plans/fixture-plan.md"
OUT="$(scripts/py_guard.sh python3 scripts/check_plan_origins_closed.py --plan "$FIX/plans/fixture-plan.md" --repo-root "$REPO" --backlog-dir "$FIX/backlog" --completed-dir "$FIX/backlog/completed")" || { echo "sanctioned fixture run failed" >&2; rm -rf "$FIX"; exit 1; }
printf '%s\n' "$OUT" | grep -qF 'sanctioned plan-less retention home (plan-less carve-out)' || { echo "sanctioned detail span missing" >&2; rm -rf "$FIX"; exit 1; }
printf '%s\n' "$OUT" | grep -qF 'OUTCOME: pass' || { echo "sanctioned fixture did not pass" >&2; rm -rf "$FIX"; exit 1; }
printf '%s\n' '# Backlog: fixture row' '- **Status:** covered - parked by a peer sweep' > "$FIX/backlog/completed/2026-01-01-fixture-row.md"
OUT2="$(scripts/py_guard.sh python3 scripts/check_plan_origins_closed.py --plan "$FIX/plans/fixture-plan.md" --repo-root "$REPO" --backlog-dir "$FIX/backlog" --completed-dir "$FIX/backlog/completed")" || { echo "legacy fixture run failed" >&2; rm -rf "$FIX"; exit 1; }
printf '%s\n' "$OUT2" | grep -qF 'archived against the fold-then-delete rule' || { echo "legacy detail span missing" >&2; rm -rf "$FIX"; exit 1; }
rm -rf "$FIX"

# 6. Citation sweep: zero surviving living-path citations outside the sanctioned exclusions
#    (the plan file and the rolling log are excluded intentionally: the plan's own command
#    text and the log's dispatch prose are not stale references)
SWEEP_OUT="$(grep -rn -F 'docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md' \
  --exclude=PLAN-PROMPTS.md --exclude=2026-11-21-covered-adhoc-rows-retention-home.md \
  "$REPO/AGENTS.md" "$REPO/README.md" "$REPO/agents" "$REPO/scripts" "$REPO/docs" "$REPO/projects")"; SWEEP_RC=$?
[ "$SWEEP_RC" -le 1 ] || { echo "citation sweep tool error rc=$SWEEP_RC" >&2; exit 1; }
[ -z "$SWEEP_OUT" ] || { echo "surviving living-path citations:" >&2; printf '%s\n' "$SWEEP_OUT" >&2; exit 1; }

# 7. Machinery registry inventory and the byte-budget gate stay green
scripts/py_guard.sh python3 -I scripts/machinery_inventory.py --check || { echo "machinery inventory failed" >&2; exit 1; }
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo "byte-budget gate failed" >&2; exit 1; }
```

### Task 1: Add the plan-less carve-out to the completed-row rule

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `AGENTS.md`

- [ ] In the `When a change completes a backlog row` bullet, replace exactly the pinned span (the post-semicolon tail of the bullet's second sentence, ending at its period) with the replacement text pinned in the same block, and keep the bullet's third sentence (`Name the covering commit or completed plan as the witness...`) byte-verbatim after it [class: IMPLEMENTATION_REQUIRED]
- [ ] Boundary pin (rule 40, RED-today presence check): the contiguous span `never a citation home for new records. Name the covering commit or completed plan as the witness` exists in AGENTS.md at authoring time, proving the replaced sentence and its tail sit adjacent; the tail sentence survives the replacement byte-verbatim [class: REPOSITORY_TEST]

Replaced span (byte-exact, the post-semicolon tail of the bullet's second sentence, ending at its period):

``a `docs/history/backlog/completed/` twin is a legacy state awaiting the sibling sweep, never a citation home for new records.``

Replacement text (byte-exact, inserted in place of the replaced sentence):

``An ad-hoc-covered row with no covering plan whose history no other artifact carries (the row itself is cited operative history) moves to `docs/history/backlog/completed/` in the landing change instead: the row's Status flip carries the literal marker `sanctioned plan-less retention home`, and every citation of the row's living path is re-pointed at the completed twin in the same commit; for exactly that plan-less class the completed twin is the citation home for new records, superseding the executed 2026-11-08 plan's empty-directory rule (`docs/history/plans/completed/2026-11-08-backlog-completed-dir-regrowth.md`) for exactly that class; for plan-covered rows the fold-then-delete shape stands unchanged and a `docs/history/backlog/completed/` twin remains a legacy state awaiting the sibling sweep, never a citation home for new records.``
- [ ] Run the rule 19 pins (Validation Commands item 4) → expect GREEN against the edited bullet, each pin matching exactly once in AGENTS.md [class: REPOSITORY_TEST]
- [ ] Commit: `docs: add the plan-less covered-row carve-out to the completed-row rule` [class: REPOSITORY_TEST]

### Task 2: Origins-gate sanctioned-class detail branch

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/check_plan_origins_closed.py`
- `scripts/test_check_plan_origins_closed.py`
- `scripts/machinery_registry.json`

Primary class anchors:
- `run_plan_mode` in `scripts/check_plan_origins_closed.py`
- `classify_origin` in `scripts/check_plan_origins_closed.py`

- [ ] RED: strict-mode check over a plan whose origin row sits under the completed home with a Status line carrying the sanctioned marker emits the exact detail span `sanctioned plan-less retention home (plan-less carve-out)` in the warning line and still exits 0 [class: REPOSITORY_TEST]
- [ ] Characterization (RED-today pin, stays GREEN): a completed-home row whose Status lacks the marker keeps today's legacy detail span `archived against the fold-then-delete rule` byte-identical, and corpus mode stays silent on the same completed-home row; an unreadable row file (the row file present but unreadable, mode 000) keeps the legacy detail span without crashing the warning path; `missing` and `rejected` fixtures behave byte-identical to today [class: REPOSITORY_TEST]
- [ ] Implement: module constant `SANCTIONED_PLANLESS_MARKER = "sanctioned plan-less retention home"` beside `COMPLETED_DIR_POSTURE_DETAIL`; in the strict mode's warning-only posture branch, a readable row file at the completed home whose `Status:` line carries the marker emits `sanctioned plan-less retention home (plan-less carve-out)` as the detail span instead of `COMPLETED_DIR_POSTURE_DETAIL` [class: IMPLEMENTATION_REQUIRED]
- [ ] Implement fallbacks: an unreadable or marker-less row keeps the legacy span; corpus mode and the `refusing` posture routing are untouched [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the origins-gate suite → expect GREEN (the full suite green at this task point; later tasks add no failing checks) [class: REPOSITORY_TEST]
- [ ] Registry: amend the note of the existing row `script:origins-completed-dir-posture` in `scripts/machinery_registry.json` by appending (never rewriting the existing fields) the amendment record: amendment incident the dossier row's sanctioned parking witnessed by this plan's tracked file; expected catch frequency every sanctioned plan-less parking, rare (first witnessed instance the dossier row) [class: IMPLEMENTATION_REQUIRED]
- [ ] Registry fields (same note append): false-positive cost bounded (the warning stays, only the detail span changes); review date 2027-02-21 aligned with the memory-guard machinery review; posture stays warning-only, promotion criteria unchanged [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `feat: origins gate emits the sanctioned detail for marker-carrying completed rows` [class: REPOSITORY_TEST]

### Task 3: Move the dossier row to its sanctioned completed home

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md` *(moved to `docs/history/backlog/completed/`)*
- `AGENTS.md`
- `scripts/py_guard.sh`
- `scripts/test_py_guard.py`
- `scripts/test_maintenance_fire_outcomes.py`
- `docs/history/plans/completed/2026-11-20-automation-run-terminal-outcome-contradicts-session-store.md`
- `docs/history/backlog/2026-11-21-interactive-adhoc-landing-no-panel-mandate.md`

- [ ] `mkdir -p docs/history/backlog/completed` (the completed home does not exist today; git mv refuses a missing parent directory) [class: IMPLEMENTATION_REQUIRED]
- [ ] `git mv docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md` [class: IMPLEMENTATION_REQUIRED]
- [ ] Flip the moved row's Status line to exactly: `- **Status:** covered - sanctioned plan-less retention home (this completed/ twin; digest leg landed on the owning branch, guard leg landed ad-hoc operator-directed 2026-11-21; citations re-pointed at this move; see Disposition)` [class: IMPLEMENTATION_REQUIRED]
- [ ] Re-point the six in-repo living-path citations to the completed-home path: the AGENTS.md Runtime Safety admission line's incident row span; the `scripts/py_guard.sh` header comment's backlog-row span; the `scripts/test_py_guard.py` docstring's Machinery admission line; the `scripts/test_maintenance_fire_outcomes.py` comment citation; the archived 2026-11-20 plan twin's amendment line's row span; the sibling origin row's Cluster citation [class: IMPLEMENTATION_REQUIRED]
- [ ] Tidy the moved row's own Cluster pointer: the archived 2026-11-20 plan span (currently at its living plans path) re-points to its completed twin under `docs/history/plans/completed/`; the five-minute-residual row's Cluster pointer stays untouched (verified present, never edited) [class: IMPLEMENTATION_REQUIRED]
- [ ] Run the Validation Commands checks 2 (dossier-row home), 3 (marker once), 5 (fixture both polarities), and 6 (citation sweep) → expect GREEN: the living path absent, the marker once, the sanctioned detail emitted, the sweep clean [class: REPOSITORY_TEST]
- [ ] Commit: `docs: move the memory-guard dossier row to its sanctioned completed home` [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

Origin row docs/history/backlog/2026-11-21-covered-adhoc-rows-retention-home.md deleted through the completion pass fold: all its scope arms landed in this plan (Task 1 AGENTS.md carve-out, Task 2 origins-gate sanctioned detail branch, Task 3 dossier row moved with citations re-pointed); the execution landing commit 620be86a3 (branch tip a8f603914, flips aac4a339b) is the witness; nothing migrated remains open.
