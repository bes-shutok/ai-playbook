> Rejected 2026-11-23 before execution, operator decision: the answer on the question file docs/history/questions/2026-11-23-record-gate-slug-grammar-divergence.md (closed with this archive, its for: list empty) is "Archive the plan as rejected"; every script this plan edits was deleted on 2026-11-22 (e7abdec40), so there is nothing left to unify. The plan and its backlog row closed in the landing commit 304ba6247, whose message carries the same record. Revival is a new decision through the normal lifecycle.

# Plan: Record-gate slug grammar divergence (one canonical form per artifact class)
Surface: scripts/review_plan_identity.py, scripts/produce_exec_review_record.py
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 yes, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-23-record-gate-slug-grammar-divergence.md

Backlog origin: docs/history/backlog/2026-11-20-record-gate-slug-grammar-divergence.md
Driving force: automation
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-record-gate-slug-grammar-divergence-p05c30a0d-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 2h total, largest task 0.5h
Executed: no
Authoring claim: 2026-11-20-record-gate-slug-grammar-divergence.md (session sess_eb2f8296-158f-485e-be3e-2fabb1cfa053)

## Terms

- plan stem: a plans-root file's basename minus its `.md` extension (for `2026-11-20-foo.md`, the stem is `2026-11-20-foo`).
- dated form: the plan stem as-is, carrying its leading `YYYY-MM-DD-` prefix.
- bare form (canonical plan slug): the plan stem minus its leading `YYYY-MM-DD-` prefix (`foo`), kebab-normalized. The strip is shape-based (the literal digit pattern), matching every live matcher's existing semantics; it does not calendar-validate.
- artifact classes: the three record identities the row owns: completion receipts (plan-review records and `-exec` completion receipts under the reviews homes), seal artifact references (the certification seal's `artifact:` field plus the seal filename under `.ai-playbook/review-certs/`), and egress evidence references (the reverse-squash guard's archive-egress evidence leg).
- match semantics: the per-matcher comparison mechanics (substring, anchored segment, strict equality). Frozen by this plan: the migration normalizes the slug FORM each matcher derives and compares, never the comparison mechanics.
- producers' seam: `scripts/review_plan_identity.py`, the shared source-plan identity helper module already imported by both record producers and the staging/readiness gates; the helper home.
- byte-naming binding: the seal's strict-equality `artifact:` comparison (`scripts/corrections_record.py`) that names exactly the bytes a seal certifies; never loosened or slug-normalized.
- record-name shape: `<date>-plan-review-<slug>-r<N>.md`, with the completion receipt composing the series token as `<slug>-exec` before `-r<N>`; the `<slug>` segment is what every record-name matcher keys on.

## Why

The same identity, a plan's slug, must match different canonical forms at different gates, and producers keep guessing wrong: three witnessed refusal and re-mint cycles in one 24h window (the archive-egress evidence leg's date-stripped form, the seal's full-relpath `artifact:` field, the landing gate's bare-slug record match), each surfacing late at a landing, seal, or archive boundary and resolved by trial. The divergence is now also live inside the producer itself: the mint's default artifact slug derives from the full dated stem (`_default_artifact_slug`, `scripts/produce_exec_review_record.py`) while the mint's own acceptance probe and every gate matcher key the bare form, so a default mint emits the form the gates refuse. One stated contract per artifact class, one shared normalization helper in the producers' seam, and matchers that cite the contract remove the guessing; the 2026-11-16 reconciler-slug-normalization row already proved the shared-helper shape on the consumer side.

## Gist & Examples

TLDR: one canonical plan-slug contract (bare form per artifact class, full relpath for the seal's `artifact:` field) lands as the docstring of a new helper in `scripts/review_plan_identity.py`; every named matcher derives its slug through that helper; the mint default emits the canonical form and the mint-time warning arm extends to plan-family mints; match semantics frozen; no new gate or lint.

Before (today): a producer minting a completion receipt for `2026-11-20-foo.md` without an explicit `--artifact-slug` emits the dated form (`2026-11-20-foo`); the landing gate's record leg keys the bare form, so the receipt fails at the boundary and is re-minted by trial. The seal producer requires the full relpath in `artifact:` while its filename slug is bare; a producer guessing one form for both fields pays a refusal cycle. Four sites each carry a private date-strip regex or none at all.

After (this plan): the seam module carries `canonical_plan_slug` and `kebab_slug` plus a three-paragraph contract (one per artifact class); the mint default composes `kebab_slug(canonical_plan_slug(stem))` and emits `foo` the first time; a wrong-form explicit emission warns at mint time (the warning arm extended to plan-family mints, warning-only) instead of refusing at the gate; the done lib and the reverse-squash guard call the helper instead of their private regexes, the seal-side call sites cite the contract and pin the bare-filename behavior, each gate in its own commit with its own test cells. The seal's `artifact:` strict equality stays byte-intact.

Edge cases: a plan file without a date prefix canonicalizes to its unchanged stem, and default mint and matchers agree. A directory egress derives its slug from the directory name (date-stripped), the guard's existing directory-operand rule, preserved verbatim. An explicit slug that matches no canonical plan slug warns at mint time and keeps the gates' existing per-class behavior (no new refusal). Historical receipts already minted in the dated form get no retroactive re-mint duty: the done lib's substring match keeps accepting them exactly as today, and the guard's anchored match keeps refusing them exactly as today.

## Outcome

The canonical slug contract is stated once in the producers' seam, every named matcher derives its slug through the shared helper (one gate per commit), the mint emits the canonical form by default, and a wrong-form emission warns at mint time, so the witnessed trial-and-error re-mint cycles lose their cause instead of being documented per gate.

- `scripts/review_plan_identity.py` carries `canonical_plan_slug`, `kebab_slug`, and the three-paragraph per-class contract docstring; the four private strip sites (`_PLAN_DATE_PREFIX_RE` and `_canonical_plan_slug` in the mint, `ARCHIVE_SLUG_DATE_PREFIX_RE` in the done lib, `PLAN_SLUG_DATE_RE` in the guard) are deleted in favor of the helper.
- the mint default emits the bare form for dated plans; the mint-time canonical-form warning arm covers plan-family mints, warning-only and fail-open, with the code-family arm's behavior unchanged.
- the seal-side call sites cite the seam contract and pin the bare-filename behavior with the `artifact:` strict-equality comparison byte-untouched.
- match semantics frozen everywhere: the done lib keeps its substring record match, the guard keeps its anchored segment match, the seal keeps strict equality; suites stay green with no refusal-class change.

Gate delta: none (no gate, validator, fence, refusal class, protocol layer, or schema field is added, removed, or modified; the mint warning arm extends within its existing warning-only posture; no blocking review-layer duty is added; helper delegation plus contract docs).

## Matcher inventory (accepted forms and witnessed producer forms)

Recorded from disk 2026-11-21 (Scope arm 1; line cites into the worktree checkout):

- Mint default, `scripts/produce_exec_review_record.py` `_default_artifact_slug` (sole caller at the plan-family slug assignment): kebab of the FULL dated stem, so the default emission is the dated form. This is the producer form the witnesses saw fail (the 00:39 run's exec-completion receipt re-mint).
- Mint acceptance probe, same file `_matching_plan_slug`: exact equality of the emitted slug against the bare canonical slug of every plans-root file; warning-only, fail-open; armed today only for range-mode (code-family) mints, so plan-family mints get no mint-time signal.
- Seal `artifact:` comparison, `scripts/corrections_record.py` (the verification path's strict-equality refusal): full artifact relpath only; the witnessed amendment-run refusal of the bare slug. Binding: the seal names exactly the certified bytes.
- Seal filename, same file `seal_relpath`: explicit slug argument (bare kebab in every live call site); the stem fallback (dated for plan artifacts) has no live plan-artifact caller; shape-gated by `SEAL_SLUG_RE`.
- Done-lib record leg, `scripts/done_sweep_gates_lib.py` `_plan_slug` plus `_has_exec_review_record`: bare slug derived by a private strip regex, matched as a bare substring over record names (the substring hole the guard's docstring names); semantics frozen here, form migration only.
- Guard evidence leg, `scripts/reverse_squash_guard.py` `plan_slug` plus `exec_review_record_matches` and `find_evidence_record`: bare slug, anchored `<...>-plan-review-<slug>-exec-r<N>` segment match plus the content leg binding the egress bytes' sha256; directory operand re-derives from the directory name.
- Shape precedent: `docs/history/backlog/2026-11-16-execute-plan-reconciler-slug-normalization.md` (consumer-side shared normalizer) and the executed producer-exec-record-grammar plan (the mint-time warning arm's landing, 2026-11-19).

## Canonical contract (the three paragraphs that land in the helper docstring)

- Completion receipts: the record filename is `<date>-plan-review-<slug>[-exec]-r<N>.md` and its `<slug>` segment is the canonical plan slug (the bare form). The record's own leading date carries the dating; the segment stays date-stripped because every record-name matcher derives the bare form from the archived plan path (the done lib as a substring, the guard anchored; both frozen).
- Seal artifact references: the `artifact:` field carries the full repo-relative plan path and is compared by strict equality (the byte-naming binding, never loosened); the seal filename is `.ai-playbook/review-certs/<slug>.md` with `<slug>` the canonical plan slug in kebab shape. The corpus is keyed by slug; the certified bytes are named by the field.
- Egress evidence references: the evidence record-name leg keys the canonical plan slug (bare form) through the guard's anchored segment match plus the content leg binding the egress bytes' sha256; a directory egress derives its slug from the directory name, date-stripped.

## Assumptions

- assume the helper homes in `scripts/review_plan_identity.py` rather than a new module; basis: the module is the existing shared source-plan identity seam imported by both producers and the staging/readiness gates, probed 2026-11-21, and a new module would duplicate an import surface that already exists.
- assume all four live matcher sites accept the bare form today and no site accepts only the dated form; basis: the disk reads recorded in the matcher inventory, 2026-11-21.
- assume changing the mint default alters only default emission for plan-family mints of date-prefixed plans; basis: `_default_artifact_slug` has exactly one caller (the plan-family slug assignment) and explicit `--artifact-slug` invocations bypass it, probed 2026-11-21.
- assume no skill text pins the dated form for receipt names; basis: the receipt-shape mentions (`agents/skills/done/SKILL.md`, `agents/skills/execute-plan/agent-logs.md`) use the form-agnostic `<plan-slug>`/`<name>` placeholders, grepped 2026-11-21.
- assume the done-lib substring hole stays open; basis: the row's acceptance normalizes form, not match strictness, and tightening the substring match would add a refusal class with no witnessed incident behind it (the guard's docstring already names the hole).

Decision points requiring a grill: the helper home is the existing seam module rather than a new `plan_slug_grammar` module (one import surface, anti-growth, 2026-11-21); match semantics frozen while forms migrate (the row's rejected alternative bars loosening, and no incident witnesses a tightening, 2026-11-21); the mint default changes emission rather than staying dated under warning-only (the row's Expected names emitting the right form the first time, 2026-11-21); the docs mirror is one clause at the existing receipt-shape mention plus the `--artifact-slug` help line (name-the-home rule; no new doc surface, 2026-11-21).

## Standing constraints

- the seal's `artifact:` strict-equality comparison and the `SEAL_SLUG_RE` shape gate stay byte-intact (the byte-naming binding; origin-row rejected alternative 2).
- no new gate, lint, validator, or refusal class; match semantics frozen per matcher (substring stays substring, anchored stays anchored, strict stays strict); the migration is form normalization only.
- the mint-time warning arm stays warning-only and fail-open in every extension (no blocking behavior added); fail-open means the probe never raises, with a resolution failure deciding no-match, which fires the warning.
- one gate per change with its own test cells (Scope arm 3 ordering: seam, then mint, then seal, then done lib, then guard).
- suites stay green; skill-text edits obey the anti-growth rules (the one-clause docs mirror adds no section and no new surface); the hygiene scan passes before any skill-text commit.
- the plan stays branch-agnostic; no origin push.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every named matcher derives its slug through the helper and produces byte-identical match inputs to its pre-migration values on dated files, dated directories, and bare operands.
- maintainability: exactly one strip regex and one kebab normalizer remain in the seam; the four private copies are deleted, not wrapped.
- verifiability: each task pins the helper delegation and the frozen semantics with named test cells; the mint default and warning arms have their own cells.
- safety: the seal's `artifact:` equality, the shape gate, and every match mechanic stay byte-intact; the warning arm stays fail-open.

**Done when:**
- the seam module carries the contract docstring and both helpers, the four private strip sites are gone, the mint default emits the bare form, the warning arm covers plan-family mints, the docs mirror cites the contract, and the focused suites plus `mise run test:required` are green.

## Review Scope

The reviewed surface is this plan plus the files it names as touched: `scripts/review_plan_identity.py`, `scripts/produce_exec_review_record.py`, `scripts/corrections_record.py`, `scripts/done_sweep_gates_lib.py`, `scripts/reverse_squash_guard.py`, the new `scripts/test_review_plan_identity.py`, the touched suites (`scripts/test_produce_exec_review_record.py`, `scripts/test_corrections_record.py`, `scripts/test_done_sweep_gates_lib.py`, `scripts/test_reverse_squash_guard.py`), and the one-clause docs mirror in `agents/skills/done/SKILL.md`. Focused panel lenses: correctness-completeness and contract-docs.

## Validation Commands

```
# Focused suites (new seam suite plus every touched suite).
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_review_plan_identity.py scripts/test_produce_exec_review_record.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_corrections_record.py scripts/test_reverse_squash_guard.py scripts/test_done_sweep_gates_lib.py -q

# Full required inventory (300s cap) after the last code change.
mise run test:required

# The mint help names the canonical bare form; a scratch default mint emits it.
bash scripts/produce_exec_review_record.py --help 2>&1 | grep -A2 "artifact-slug"

# Hygiene scan after the done/SKILL.md clause (public_hygiene_scan_script in facts.md), exit 0 required.
```

## Tasks

### Task 1: seam helper and contract, test-first

- [ ] New suite `scripts/test_review_plan_identity.py` (unittest class-style) pins, before any implementation exists: a dated stem strips exactly one leading `YYYY-MM-DD-` prefix; a bare stem passes through unchanged; the strip is shape-based, not calendar-validating (`2026-13-45-foo` strips to `foo`, matching every live matcher's existing semantics); a directory name operand (no `.md`) strips the same way [class: REPOSITORY_TEST]
- [ ] The same suite pins `kebab_slug`: lowercases, maps non-alnum runs to single hyphens, trims edge hyphens, and returns `review` for an empty result [class: REPOSITORY_TEST]
- [ ] Run → expect RED: the suite fails because the seam module carries no `canonical_plan_slug` or `kebab_slug` [class: REPOSITORY_TEST]
- [ ] Commit: `test: pin the shared plan-slug grammar helpers RED` [class: REPOSITORY_TEST]
- [ ] `scripts/review_plan_identity.py` gains `PLAN_DATE_PREFIX_RE`, `canonical_plan_slug(name)`, `kebab_slug(text)`, and the three-paragraph canonical contract docstring (completion receipts, seal artifact references, egress evidence references) with the byte-naming binding named in the seal paragraph; stdlib-only imports so every existing importer stays import-cycle-free [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the new suite passes [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `feat: land the plan-slug grammar contract in the producers' seam` [class: IMPLEMENTATION_REQUIRED]

### Task 2: mint emits the canonical form

- [ ] `scripts/produce_exec_review_record.py` deletes `_PLAN_DATE_PREFIX_RE`, `_canonical_plan_slug`, and `_kebab_slug`; `_matching_plan_slug` and `_default_artifact_slug` import `canonical_plan_slug`/`kebab_slug` from the seam, and `_default_artifact_slug` composes `kebab_slug(canonical_plan_slug(plan_path.stem))` [class: IMPLEMENTATION_REQUIRED]
- [ ] Cells in `scripts/test_produce_exec_review_record.py`: the default slug for `x/2026-11-20-foo.md` is `foo`; the default for an undated `foo.md` stays `foo`; the acceptance probe still matches the helper's canonical form (probe equivalence cell) [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the mint suite passes [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `feat: mint the record slug in the canonical bare form` [class: IMPLEMENTATION_REQUIRED]

### Task 3: mint-time warning covers plan-family mints

- [ ] The canonical-form warning probe (the existing `_matching_plan_slug` decision, fail-open, computed once on the success path) also arms for plan-family mints (plan-review and exec-completion), reusing the code-family arm's warning-only stderr shape; the code-family behavior stays byte-identical [class: IMPLEMENTATION_REQUIRED]
- [ ] Cells: a plan-family mint with an explicit non-canonical slug emits exactly one warning line; a plan-family mint with the canonical slug emits none; an unreadable plans root emits exactly one warning line (the probe's resolution-failure decision is no-match, which fires the warning; the probe never raises) [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the mint suite passes with the new cells [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `feat: extend the mint-time canonical-form warning to plan-family records` [class: IMPLEMENTATION_REQUIRED]

### Task 4: seal-side contract citation and pins

- [ ] `scripts/corrections_record.py`: the `seal_relpath` call sites cite the seam contract's seal filename class paragraph and import `canonical_plan_slug` for the dated-operand pin (every live call site receives a caller-supplied slug; the stem fallback stays untouched); `validate_slug_shape`/`SEAL_SLUG_RE` untouched; the `artifact:` strict-equality comparison untouched [class: IMPLEMENTATION_REQUIRED]
- [ ] Cells in `scripts/test_corrections_record.py`: the seal filename for a dated plan path equals the bare-slug name; the `artifact:` comparison still refuses a slug-form field (the binding pinned, not loosened) [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the corrections suite passes [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `refactor: derive the seal filename slug through the shared grammar helper` [class: IMPLEMENTATION_REQUIRED]

### Task 5: landing-gate migrations, one gate per commit

- [ ] `scripts/done_sweep_gates_lib.py` `_plan_slug` delegates to `canonical_plan_slug` (`ARCHIVE_SLUG_DATE_PREFIX_RE` deleted; the directory-operand charter re-derivation stays local); `_has_exec_review_record` keeps its substring match untouched [class: IMPLEMENTATION_REQUIRED]
- [ ] Cells in `scripts/test_done_sweep_gates_lib.py`: `_plan_slug` output on a dated file, a dated directory, and a bare operand equals the pinned pre-migration strings [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the done-lib suite passes [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `refactor: done-lib archive slug derives through the shared grammar helper` [class: IMPLEMENTATION_REQUIRED]
- [ ] `scripts/reverse_squash_guard.py` `plan_slug` delegates to `canonical_plan_slug` (`PLAN_SLUG_DATE_RE` deleted; the directory-operand rule stays local); `exec_review_record_matches` keeps its anchored semantics untouched [class: IMPLEMENTATION_REQUIRED]
- [ ] Cells in `scripts/test_reverse_squash_guard.py`: the same three-operand output-identity pins, plus one anchored-match cell proving the dated-form record name still fails exactly as pre-migration [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the guard suite passes [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `refactor: egress evidence slug derives through the shared grammar helper` [class: IMPLEMENTATION_REQUIRED]

### Task 6: docs mirror cites the contract

- [ ] `agents/skills/done/SKILL.md`'s Phase 4 receipt-shape mention names `<plan-slug>` the date-stripped canonical form in one clause citing the seam contract (no new section, no new surface) [class: IMPLEMENTATION_REQUIRED]
- [ ] `scripts/produce_exec_review_record.py`'s `--artifact-slug` help text names the canonical bare form in one line [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the hygiene scan (public_hygiene_scan_script in facts.md) exits 0 after the skill-text clause [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `docs: cite the slug-grammar contract at the receipt-shape mention` [class: IMPLEMENTATION_REQUIRED]

### Task 7: full validation

- [ ] Run → expect GREEN: both focused-suite commands and `mise run test:required` from the Validation Commands section [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the mint help line names the canonical bare form (grep from the Validation Commands section) [class: IMPLEMENTATION_REQUIRED]
- [ ] No commit (validation only); deviations, if any, recorded in the execution receipt [class: IMPLEMENTATION_REQUIRED]
