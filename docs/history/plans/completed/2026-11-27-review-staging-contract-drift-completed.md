# Plan: Reconcile review-staging contract drift in worker prompts and record naming

Backlog origins (scope of record):
- docs/history/backlog/2026-11-27-doing-code-review-stale-review-staging-enum-reference.md
- docs/history/backlog/2026-11-26-review-staging-selector-glob-drift.md

Driving force: code-quality
Surface: agents/skills/doing-code-review/SKILL.md, agents/skills/review-staging/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40, agents/skills/doing-code-review/SKILL.md:225, agents/skills/review-staging/SKILL.md:23, scripts/plan_readiness.py:63
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-27-plan-review-review-staging-contract-drift-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (22ad22acca5ed9b366a311d58ab69443401c75fd)

## Terms

- bounded selector: the exact filename form `scripts/plan_readiness.py` compiles for finding the latest plan-review round; ends `-plan-review-<slug>`, optional `-p` segment of 8 lowercase hex digits, then `-r<N>.md`.
- closed enum: a field whose value must come from a fixed declared set; today the sets for `confidence`, `reachability`, and `blast_radius` live in `review-agents/severity-calibration.md`.
- lens: one review concern (for example `quality`, `testing`) whose catalog lives under `agents/skills/review-agents/`; lens catalogs name the concrete patterns a finding can carry.
- orchestrator: the session that launches review workers and stages their findings into the review record.
- staged record: the plain Markdown review file under the reviews directory that carries findings and their `Triage` lines.
- triage values: `pending`, `fixed`, `dropped`, `deferred`, declared by `agents/skills/review-staging/SKILL.md`.
- worker prompt: the instruction block the orchestrator sends to one review worker; doing-code-review Step 3 item 8 defines its output-format clause.

## Why

The harness changed the review-record contract in `e7abdec40` without completing the consumer update: `agents/skills/doing-code-review/SKILL.md` still directs the orchestrator to paste a `Closed enums` line that no longer exists, and `agents/skills/review-staging/SKILL.md` still describes a wildcard round glob the readiness matcher never implemented. A reader following today's text is told to copy a section that is not there, and a caller staging a record cannot tell which filename shapes resolve. This plan reconciles both consumers with their current canonical sources; it changes no selector, no enum owner, and no staging schema.

## Gist & Examples

TLDR: worker prompts and record-naming prose re-pointed at their live sources, so review instructions match what the contract actually provides (driving force: code-quality).

**Before (today):** an orchestrator assembling a plan-review panel reads `agents/skills/doing-code-review/SKILL.md` Step 3 item 8 and is instructed to paste review-staging's `Closed enums` line into every worker prompt so `confidence`, `reachability`, `blast_radius`, the `pattern` owner, and `triage` take only those values, with a refresh duty in a review-staging `Enum authority` bullet. Neither section exists in `agents/skills/review-staging/SKILL.md`, so the instructed paste is impossible: the worker contract hangs on a missing source, and `triage` sits in a worker value list although staging declares triage an orchestrator-owned record field. In the same contract, the review-staging file-naming bullet says the readiness script finds the latest round with the glob `*-plan-review-<slug>*-r*.md`, while `scripts/plan_readiness.py` compiles the bounded form that requires the filename to end `-plan-review-<slug>` with only an optional `-p` segment of 8 lowercase hex digits before `-r<N>.md`; the prose admits infix shapes the matcher rejects.

**After (this plan):** the same orchestrator reads item 8 and finds executable instructions: `confidence`, `reachability`, and `blast_radius` take only the enum values defined in `review-agents/severity-calibration.md`; `pattern` takes the `<lens>#<kebab-slug>` form item 13 defines with an owner from its declared shared set; `triage` is stated as not a worker-return field, updated by the orchestrator on the staged record per review-staging's triage values. The review-staging bullet describes the bounded selector in its documented form `*-plan-review-<slug>[-p<8-lowercase-hex>]-r<N>.md` and says other infixes do not match, so a caller staging a legacy `-p` record knows exactly which names resolve.

**Edge cases:** the optional legacy `-p<8-lowercase-hex>` continuation segment is named explicitly so the corrected prose does not widen or narrow the accepted set; the wildcard description is removed rather than kept beside the bounded one, because keeping both would reintroduce the drift; historical prose under `docs/history/` keeps its mentions of the removed sections and the old glob, frozen history that this plan does not touch.

## Outcome

Both review-contract consumers point at sources that exist, so worker prompts are executable end to end and record naming matches the implemented matcher.

- Orchestrator prompts carry value sources that resolve: enum fields cite `review-agents/severity-calibration.md`, pattern cites the item 13 grammar, triage is orchestrator-owned on the staged record.
- Round-selection prose matches the compiled bounded selector, legacy `-p` records included, with no widening to arbitrary infixes.
- Both edits replace spans inside existing single bullet lines, so the net line delta across the two files is zero and skill-text budget headroom is preserved.
- Follow-up disposition: none anticipated; a residual stale mention found outside the two edited files stays out of scope (frozen history or a separate surface), reported as a review finding with the path, never silently absorbed here.

Gate delta: none (no gate, refusal, fence, protocol layer, or schema field changes; two prose span replacements inside existing lines, net zero lines).

## Assumptions

- assume the item 8 first clause (the shared finding fields list) survives verbatim; basis: the origin prompt scopes the replacement to the removed pointers and value sources, not the output-field list
- assume `review-agents/severity-calibration.md` is the single authority for `confidence`, `reachability`, and `blast_radius` values; basis: severity-calibration.md line 12 defines all three value sets, and doing-code-review line 690 already cites it for ordering
- assume the pattern grammar stays `<lens>#<kebab-slug>` owned by item 13 of the same file; basis: doing-code-review line 230 declares the grammar and the owner set, and review-panel-selection.md line 21 documents the lens-prefix rule with the concurrency and premortem exception
- assume triage values remain `pending`, `fixed`, `dropped`, `deferred`, owned by review-staging, and triage is stated as an orchestrator record update; basis: review-staging line 81 declares the values, and the origin row records line 81 as the current home
- assume the `scripts/plan_readiness.py` matcher is unchanged and its documented filename form is the canonical description; basis: scripts/plan_readiness.py line 63 compiles the bounded regex and line 16 documents the same form the new prose uses

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: each prescribed old span matches the target file exactly once before replacement (boundary pins), and each new span matches exactly once after
- consistency: no removed-section name and no wildcard selector prose remains in either edited file after execution
- minimality: net line delta over the two edited files is zero; no third tracked file changes

**Done when:**
- both new spans present exactly once in their files; both old spans absent (negated sweeps, rc-aware)
- `bash scripts/check-no-em-dash.sh file` exit 0 over both edited files and this plan
- `bash scripts/scan-public-hygiene.sh` exit 0
- net `git diff --numstat` line delta over the two edited files sums to zero
- `python3 scripts/plan_readiness.py docs/history/plans/2026-11-27-review-staging-contract-drift.md` exit 0 with `OUTCOME: pass`

**Ship when:**
- none; repository-internal contract text with no release condition.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/doing-code-review/SKILL.md` (Task 1)
- `agents/skills/review-staging/SKILL.md` (Task 2)

**Tests:**
- none; the plan adds no test file, verification rides the Validation Commands greps

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/plan_readiness.py`; reason: the selector is the implemented source of record and the origin forbids widening or changing it
- `agents/skills/review-agents/` files; reason: the lens catalogs and severity-calibration are the read-only citation targets, restoring authority there is the rejected alternative
- `docs/history/` paths including `docs/maintenance/development_lessons.md`; reason: frozen history keeps its mentions of the removed sections and the old glob
- `README.md`; reason: no catalog or usage row changes

## Validation Commands

```bash
REPO="$(git rev-parse --show-toplevel)" || exit 1
cd "$REPO" || exit 1

# Pre-replacement boundary pins (run BEFORE Task 1 and Task 2 edits; each old span
# must occur exactly once so the replacement boundary is forced, not inferred).
test -f agents/skills/doing-code-review/SKILL.md || exit 1
test -f agents/skills/review-staging/SKILL.md || exit 1
OLD1="$(cat <<'SPAN'
paste review-staging's `Closed enums` line into the prompt verbatim so `confidence`, `reachability`, `blast_radius`, the `pattern` owner, and `triage` take only those values; the refresh duty lives in review-staging's Enum authority bullet beside that line.
SPAN
)"
test "$(grep -cF "$OLD1" agents/skills/doing-code-review/SKILL.md)" -eq 1 || { echo 'FAIL: Task 1 old span not found exactly once'; exit 1; }
OLD2="$(cat <<'SPAN'
`scripts/plan_readiness.py` finds the latest round with the glob `*-plan-review-<slug>*-r*.md`.
SPAN
)"
test "$(grep -cF "$OLD2" agents/skills/review-staging/SKILL.md)" -eq 1 || { echo 'FAIL: Task 2 old span not found exactly once'; exit 1; }

# Post-state gates (run AFTER both tasks).
sweep_absent() {
  pat="$1"; shift
  for f in "$@"; do
    grep -nF "$pat" "$f" >/dev/null
    rc=$?
    if [ "$rc" -eq 0 ]; then echo "FAIL: forbidden span present in $f: $pat"; exit 1
    elif [ "$rc" -ge 2 ]; then echo "TOOL ERROR: grep rc $rc on $f"; exit 1
    fi
  done
}
sweep_absent 'Closed enums' agents/skills/doing-code-review/SKILL.md agents/skills/review-staging/SKILL.md
sweep_absent 'Enum authority' agents/skills/doing-code-review/SKILL.md agents/skills/review-staging/SKILL.md
sweep_absent 'finds the latest round with the glob' agents/skills/review-staging/SKILL.md

test "$(grep -cF 'take only the enum values defined in `review-agents/severity-calibration.md`' agents/skills/doing-code-review/SKILL.md)" -eq 1 || { echo 'FAIL: severity-calibration pointer missing'; exit 1; }
test "$(grep -cF '`triage` is not a worker-return field' agents/skills/doing-code-review/SKILL.md)" -eq 1 || { echo 'FAIL: triage ownership clause missing'; exit 1; }
test "$(grep -cF '`<lens>#<kebab-slug>` form item 13 defines' agents/skills/doing-code-review/SKILL.md)" -eq 1 || { echo 'FAIL: pattern grammar pointer missing'; exit 1; }
test "$(grep -cF '`*-plan-review-<slug>[-p<8-lowercase-hex>]-r<N>.md`' agents/skills/review-staging/SKILL.md)" -eq 1 || { echo 'FAIL: bounded selector form missing'; exit 1; }
test "$(grep -cF '`descendant_launches`; `confidence`' agents/skills/doing-code-review/SKILL.md)" -eq 1 || { echo 'FAIL: Task 1 junction doubled or missing'; exit 1; }
test "$(grep -cF '`scripts/plan_readiness.py` matches plan-review records whose file name ends `*-plan-review-<slug>[-p<8-lowercase-hex>]-r<N>.md`; the bracketed segment is the optional bounded legacy continuation form, and other infixes do not match.' agents/skills/review-staging/SKILL.md)" -eq 1 || { echo 'FAIL: Task 2 full resulting sentence missing'; exit 1; }
sweep_absent '`scripts/plan_readiness.py` `scripts/plan_readiness.py`' agents/skills/review-staging/SKILL.md

# Regression pin: the implemented matcher stays in place (green today, must stay green).
grep -qF '(?:-p[0-9a-f]{8})?' scripts/plan_readiness.py || { echo 'FAIL: readiness matcher moved'; exit 1; }

# Minimality: net line delta over the two edited files is zero.
BASE="$(git merge-base main HEAD)" || exit 1
NET="$(git diff --numstat "$BASE" -- agents/skills/doing-code-review/SKILL.md agents/skills/review-staging/SKILL.md | awk '{a+=$1; d+=$2} END {print a-d}')"
test "$NET" -eq 0 || { echo "FAIL: net line delta $NET nonzero"; exit 1; }

# Text policy over the files this plan owns (both skill files are em-dash clean at
# the 1332e4d2b baseline, so whole-file mode is satisfiable).
bash scripts/check-no-em-dash.sh file agents/skills/doing-code-review/SKILL.md agents/skills/review-staging/SKILL.md docs/history/plans/2026-11-27-review-staging-contract-drift.md || exit 1
bash scripts/scan-public-hygiene.sh || exit 1
```

Authoring-time execution record (2026-11-27, worktree at main 1332e4d2b, no task landed): the block passes `bash -n`; both boundary pins hold (each old span occurs exactly once in its file); the three forbidden sweeps fire today as required (`Closed enums` at doing-code-review line 225, `Enum authority` in the same line, the glob phrase at review-staging line 23), so they are RED-today and flip GREEN exactly when the replacements land; the six positive pins fail today (new spans absent), flipping GREEN after the tasks; the matcher regression pin is green; the net-line gate reads 0 on the clean tree; `bash scripts/check-no-em-dash.sh file` over the three files exits 0; `bash scripts/scan-public-hygiene.sh` exits 0 with `OUTCOME: pass` (tracked hits outside agents/skills and projects report only); `python3 scripts/plan_readiness.py --pre-round` exits 0 with `OUTCOME: pass`. Post-fold audits: after the r1 folds (F1 junction, F2 span alignment) the added pins executed GREEN against a scratch simulation of the prescribed post-task lines built by replacing each OLD span with the plan's own prescribed replacement literal, the simulation tied to the plan bytes by grepping each replacement literal verbatim in this file; after the r2 folds (pin-count corrections, the duplicated-subject negative pin) the negative pin was exercised both ways: GREEN on the correct post-task simulation and RED on a scratch line carrying the duplicated-subject variant.

## Task 1: Re-point doing-code-review item 8 at current value sources

Context surface: the plan's Terms, this task, and the Assumptions receipts above.

Files:
- `agents/skills/doing-code-review/SKILL.md`

- [x] In `agents/skills/doing-code-review/SKILL.md` Step 3 item 8 (the line beginning `8. Output format:`), replace exactly the span from `paste review-staging's` through the end of that line with: `` `confidence`, `reachability`, and `blast_radius` take only the enum values defined in `review-agents/severity-calibration.md`; `pattern` takes the `<lens>#<kebab-slug>` form item 13 defines, with an owner from that item's declared shared set; `triage` is not a worker-return field, the orchestrator updates it on the staged record per review-staging's triage values.`` The `; ` that precedes the replaced span (after `descendant_launches`) is the junction separator: it is not part of the replaced span and is not repeated by the replacement. The item's first clause (the shared finding fields list ending `descendant_launches`) survives verbatim, the replacement stays one bullet line, and no other line in the file changes [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the boundary pin from Validation Commands held before the edit (old span exactly once) and the post-state gates for this file pass after it: both removed-section sweeps clean, the four positive pins for this file (the three source pins and the junction pin) at count 1 [class: REPOSITORY_TEST]
- [x] Commit: `fix: re-point doing-code-review worker enum sources at severity-calibration and orchestrator triage`

## Task 2: Describe the bounded plan-review selector in review-staging

Context surface: the plan's Terms, this task, and the Assumptions receipts above.

Files:
- `agents/skills/review-staging/SKILL.md`

- [x] In `agents/skills/review-staging/SKILL.md` the file-naming bullet (the line beginning `- `<artifact-slug>` is the caller slug`), replace exactly the full last sentence (the span `` `scripts/plan_readiness.py` finds the latest round with the glob `*-plan-review-<slug>*-r*.md`. `` through the end of that line, the same span the OLD2 boundary pin pins) with: `` `scripts/plan_readiness.py` matches plan-review records whose file name ends `*-plan-review-<slug>[-p<8-lowercase-hex>]-r<N>.md`; the bracketed segment is the optional bounded legacy continuation form, and other infixes do not match.`` The first two sentences of the bullet survive verbatim, the replacement stays one bullet line, and no other line in the file changes [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the boundary pin held before the edit and the post-state gates for this file pass after it: the glob-phrase sweep and the duplicated-subject sweep clean, the bounded-selector pin and the full-resulting-sentence pin at count 1, and the matcher regression pin still green [class: REPOSITORY_TEST]
- [x] Commit: `fix: describe the bounded plan-review selector in review-staging record naming`

## Disposition of question file

No question file named this plan (docs/history/questions/ contains no `for:` entry for it). Resolution: lean (plan header); deciding commit: the landing commit of docs/history/plans/2026-11-27-review-staging-contract-drift.md.
