# Plan: Record spelling-cleaned operator answers and confirm doubtful wording

Backlog origin: docs/history/backlog/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md
Prompt entry (design input): docs/history/prompts/plan/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md
Driving force: code-quality + efficiency
Surface: agents/skills/answer/SKILL.md, agents/skills/root-cause/SKILL.md, agents/skills/root-cause/question-standard.md, docs/history/questions/README.md, README.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-answer-recording-spelling-cleanup-and-confirmation-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (095ca5177360c6a13f50e90456df83617a979f9e)

Admission (per the repository guidelines' Machinery admission protocol): witness is `docs/history/questions/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md` (interactive operator direction on 2026-12-02 following commit `85ffb417a`). Expected catch frequency: every interactive `answer` recording where a reply contains clear typos or ambiguous phrasing. False-positive cost: at most one brief confirmation turn on genuine ambiguity, because obvious typos clean silently. Sunset and review date: 2027-03-02. Removals and simplifications: removes the `only at the operator's direction` and `word for word` restrictions at `agents/skills/answer/SKILL.md` Stage 2, removes the duplicated own-words recording sentence in `agents/skills/root-cause/SKILL.md` (`How to ask`, lines 153-158, while keeping the unique intake-side authorizing-ask duties) and `verbatim answer recording` in its `answer` Integration Points bullet (line 183), and simplifies duplicated Stage 2 recording prose in `agents/skills/root-cause/question-standard.md` (`answer:` bullet and post-`Answered` paragraph, lines 23 and 36-38) into pointers to `agents/skills/answer/SKILL.md` Stage 2, keeping combined net bytes across the three touched skill files at or below zero.

## Terms

- admission witness: an answered question file (or external-project incident) cited under the Machinery admission protocol to authorize a new rule or duty.
- answer field: the `answer:` YAML front-matter key in a question file under `docs/history/questions/`, holding the operator's recorded decision in double quotes.
- answer recording: Stage 2 of `agents/skills/answer/SKILL.md`, which writes the operator's interactive chat reply (or authorizing chat ask) into `answer:`.
- archive-copy verbatim rule: the rule in `agents/skills/plans/plan-lifecycle.md` and `docs/history/questions/README.md` requiring an already-recorded `answer:` value to stand verbatim inside an archived plan's disposition section when deleting a work-specific question file.
- confirm-on-doubt rule: the Stage 2 rule requiring the agent to ask the operator to approve adjusted wording before writing `answer:` whenever an edit could shift meaning or intent is unclear.
- faithful spelling cleanup: fixing clear spelling typos in an operator reply by default while keeping the operator's wording and decision intact, with no paraphrasing, summarizing, or default substitution.
- gate delta: the `## Outcome` summary stating what checks, gates, or duties a plan adds, removes, or simplifies.
- grill: a structured interactive interview used during plan authoring to resolve open design choices before drafting tasks.
- memory guard: `scripts/py_guard.sh`, the wrapper script capping process-group memory on agent-run Python commands.
- non-empty quoted rule: the requirement in `agents/skills/root-cause/question-standard.md` that a recorded `answer:` value is wrapped in double quotes and is neither empty nor a placeholder (`""`, `~`, `null`, `none`, `TBD`, `TODO`, `n/a`).
- question file: a Markdown file under `docs/history/questions/` formatted per `agents/skills/root-cause/question-standard.md`.
- question-file checks: the `lint-question` and `digest` subcommands of `scripts/cause_check.py`, which validate question-file structure and report open or answered files.
- repository landing checks: the standard repository verification and merge tools (`scripts/check-no-em-dash.sh`, `scan-public-hygiene.sh`, and `scripts/land_squash.sh`).
- routine merge completion (class: none): standard repository-only squash landing on `main` that needs no external deployment or post-merge release gate.
- skill-budget caps: the per-file byte limits enforced by `scripts/skill_text_budget.py` on files under `agents/skills/`.
- Stage 1: the question-presentation stage of `agents/skills/answer/SKILL.md`, frozen in this plan because the landed sibling plan `question-recommendation-and-rationale-visibility` owns it.
- Stage 2: the answer-recording stage (`## Stage 2: Record the answer`) of `agents/skills/answer/SKILL.md`, updated by this plan.
- unattended never-fill rule: the rule in `agents/skills/answer/SKILL.md` and `agents/skills/root-cause/question-standard.md` forbidding unattended sessions from writing `answer:`.

## Why

Answer recording currently copies operator replies word for word and forbids fixing typos unless explicitly requested. That rule puts obvious chat typos into durable policy files and wastes follow-up turns cleaning them up. Switching answer recording to faithful spelling cleanup with the confirm-on-doubt rule honors the operator's decision and keeps paraphrasing banned.

## Gist & Examples

TLDR: switch answer recording in `agents/skills/answer/SKILL.md` from raw verbatim copying to faithful spelling cleanup with the confirm-on-doubt rule, and align the four sibling documentation surfaces (code-quality + efficiency).

Before: `agents/skills/answer/SKILL.md` Stage 2 requires `word for word` copying and allows spelling fixes `only at the operator's direction`. `agents/skills/root-cause/SKILL.md` states `verbatim answer recording` in `## Integration Points` and duplicates the own-words sentence in `How to ask`. `agents/skills/root-cause/question-standard.md` restates copying replies into the file, `docs/history/questions/README.md` Lifecycle bullet 3 states only the raw own-words rule, and `README.md` Skill Catalog row for `answer` states `verbatim recording of the operator's reply in the answer field`. On 2026-12-02, commit `85ffb417a` preserved three clear typos (`outpit`, `recomended`, `backog`) directly in a durable question file.

After: `agents/skills/answer/SKILL.md` Stage 2 applies faithful spelling cleanup by default, keeps bans on paraphrasing, summarizing, and default substitution, and enforces the confirm-on-doubt rule before writing `answer:`. `agents/skills/root-cause/SKILL.md` keeps its four unique intake-side authorizing-ask duties (`docs/history/questions/`, `for:`, question-file checks, admission witness) while delegating recording mechanics to `agents/skills/answer/SKILL.md` Stage 2 and removing `verbatim answer recording`. `agents/skills/root-cause/question-standard.md`, `docs/history/questions/README.md` Lifecycle bullet 3, and `README.md` Skill Catalog align with Stage 2, while preserving the non-empty quoted rule, the unattended never-fill rule, and the archive-copy verbatim rule.

Edge cases: clear spelling typos (`outpit`, `recomended`, `backog`) are fixed silently before writing `answer:` without an extra confirmation turn. Ambiguous phrasing or an edit that could shift meaning triggers one confirmation turn before writing `answer:`. Paraphrasing, summarizing, and default substitution remain forbidden. Unattended runs still never fill `answer:`. Archive-copy verbatim rules in `agents/skills/plans/plan-lifecycle.md` and `docs/history/questions/README.md` Lifecycle bullet 5 stay unchanged because they copy an already-recorded `answer:` into an archived plan.

## Outcome

Interactive answer recording writes spelling-cleaned operator wording into the answer field by default, confirms doubtful wording before recording, and aligns all five question-recording surfaces without duplicating Stage 2 mechanics.

- `agents/skills/answer/SKILL.md` Stage 2 replaces `word for word` and `only at the operator's direction` with faithful spelling cleanup by default, retains the bans on paraphrasing, summarizing, and default substitution, and adds the confirm-on-doubt rule.
- `agents/skills/root-cause/SKILL.md` removes `verbatim answer recording` in `## Integration Points` and removes the duplicated own-words sentence in `How to ask` while keeping all intake-side authorizing-ask duties and pointing recording to `agents/skills/answer/SKILL.md` Stage 2.
- `agents/skills/root-cause/question-standard.md`, `docs/history/questions/README.md` Lifecycle bullet 3, and `README.md` Skill Catalog (`answer` row) remove verbatim-copy drift and point to `agents/skills/answer/SKILL.md` Stage 2.
- Combined net bytes across the three touched skill files stay at or below zero, all skill-budget caps pass, and `agents/skills/plans/plan-lifecycle.md` plus `docs/history/questions/README.md` Lifecycle bullet 5 stay untouched.

Gate delta: removes the `word for word` and `only at the operator's direction` restrictions at `agents/skills/answer/SKILL.md` Stage 2 and simplifies duplicated Stage 2 recording prose in `agents/skills/root-cause/SKILL.md` and `agents/skills/root-cause/question-standard.md`; adds the prose confirm-on-doubt rule in `agents/skills/answer/SKILL.md` Stage 2 (backed by operator witness `docs/history/questions/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md`, review date 2027-03-02). Adds no script, validator, hard gate, schema field, or blocking review-layer step.

## Assumptions

- `docs/history/questions/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md` is already answered on disk with the operator's 2026-12-02 decision and already lists `docs/history/plans/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md` in its `for:` list; basis: verified on disk at base commit `062eff5c7`.
- Coexistence with sibling plan: `docs/history/plans/2026-12-02-question-recommendation-and-rationale-visibility.md` (landed on `main` in commit `e15de75ce`) edits `agents/skills/answer/SKILL.md` Stage 1, `agents/skills/root-cause/question-standard.md` `## Options`, `docs/history/questions/README.md` `## Worked example`, and `scripts/cause_check.py`, and explicitly excludes Stage 2 and the `## Question file` post-`Answered` block; basis: verified via `git show e15de75ce:docs/history/plans/2026-12-02-question-recommendation-and-rationale-visibility.md`. Our plan stays strictly inside Stage 2, `root-cause/SKILL.md` (`How to ask` and `Integration Points`), `question-standard.md` (`answer:` bullet and post-`Answered` paragraph), `docs/history/questions/README.md` Lifecycle bullet 3, and `README.md` Skill Catalog (`answer` row), so edits are section-disjoint regardless of execution order.
- No script or test suite pins `verbatim answer recording` or `only at the operator's direction` across `scripts/`; basis: repo-wide `rg` for those phrases returned zero hits in `scripts/`, while `rg` for the skill file paths returned only `scripts/skill_text_budget_caps.json` cap rows (all three skill files have generous cap headroom, and delegating duplicated prose in `root-cause` keeps combined net skill bytes `<= 0`).
- `scripts/cause_check.py` needs no code change because the question-file checks validate structural quoting and non-empty placeholders, not spelling cleanup; basis: verified via `scripts/test_cause_check.py` and the origin prompt.

Decision points requiring a grill: none remain.

## Standing constraints

- Combined net byte delta across the three touched skill files (`agents/skills/answer/SKILL.md`, `agents/skills/root-cause/SKILL.md`, `agents/skills/root-cause/question-standard.md`) must be `<= 0` (paying for growth in the same change per `AGENTS.md`), and `scripts/skill_text_budget.py --check` must exit 0. (`README.md` and `docs/history/questions/README.md` sit outside `agents/skills/`.)
- Repository landing checks must pass: zero em-dashes in added lines (`bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base main HEAD)"`) and `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh` exit 0.
- Keep edits strictly within these section-anchored spans (base commit line numbers in parentheses): `agents/skills/answer/SKILL.md` `## Stage 2: Record the answer` (lines 28-30), `agents/skills/root-cause/SKILL.md` `**How to ask.**` opening sentences (lines 153-158) and `## Integration Points` `answer` bullet (line 183), `agents/skills/root-cause/question-standard.md` `answer:` bullet and post-`**Answered**` paragraph (lines 23 and 36-38), `docs/history/questions/README.md` `## Lifecycle` bullet 3 (line 15), and `README.md` `## Skill Catalog` `answer` row (line 60).
- Never modify frozen regions: `agents/skills/answer/SKILL.md` Stage 1, `agents/skills/root-cause/question-standard.md` `## Options`, `docs/history/questions/README.md` `## Lifecycle` bullet 5 and `## Worked example`, `agents/skills/plans/plan-lifecycle.md`, or `scripts/cause_check.py`.
- All Python validation runs wrap in the memory guard (`scripts/py_guard.sh`).

## Evaluation Criteria

**Quality dimensions:**
- Recording fidelity: `agents/skills/answer/SKILL.md` Stage 2 applies faithful spelling cleanup by default, bans paraphrasing, summarizing, and default substitution, and enforces the confirm-on-doubt rule before writing `answer:`.
- Cross-surface alignment: `agents/skills/root-cause/SKILL.md`, `agents/skills/root-cause/question-standard.md`, `docs/history/questions/README.md`, and `README.md` all align with `agents/skills/answer/SKILL.md` Stage 2 with zero `verbatim answer recording`, `verbatim recording`, or `only at the operator's direction` remnants, while preserving the intake-side authorizing-ask duties, non-empty quoted rule, unattended never-fill rule, and archive-copy verbatim rule.
- Anti-growth balance: combined net byte delta across the three touched skill files is `<= 0`, and all skill-budget caps pass with zero blocking breaches.

**Done when:**
- `agents/skills/answer/SKILL.md` Stage 2 replaces `word for word` and `only at the operator's direction` with faithful spelling cleanup by default, retains bans on paraphrasing, summarizing, and default substitution, and adds the confirm-on-doubt rule.
- `agents/skills/root-cause/SKILL.md` removes `verbatim answer recording` in `## Integration Points` (`answer` bullet) and removes the duplicated own-words recording sentence in `How to ask` (lines 153-158), pointing recording to `agents/skills/answer/SKILL.md` Stage 2 while keeping all four intake-side authorizing-ask duties (`docs/history/questions/`, `for:`, question-file checks, admission witness) and the unattended never-fill rule intact.
- `agents/skills/root-cause/question-standard.md` updates the `answer:` bullet and post-`**Answered**` paragraph to point to `agents/skills/answer/SKILL.md` Stage 2 while keeping the non-empty quoted rule and unattended never-fill rule intact.
- `docs/history/questions/README.md` updates `## Lifecycle` bullet 3 to point to `agents/skills/answer/SKILL.md` Stage 2 while leaving Lifecycle bullet 5's archive-copy verbatim rule and `## Worked example` unchanged.
- `README.md` updates the `## Skill Catalog` `answer` row from `verbatim recording` to spelling-cleaned recording with confirm-on-doubt.
- Frozen regions (`agents/skills/answer/SKILL.md` Stage 1, `agents/skills/root-cause/question-standard.md` `## Options`, `docs/history/questions/README.md` `## Worked example`, `agents/skills/plans/plan-lifecycle.md`, and `scripts/cause_check.py`) match the merge base byte for byte.
- All commands in `## Validation Commands` pass with exit 0, including skill-budget caps, `test_cause_check.py`, and the combined skill byte-delta check (`<= 0`).

**Ship when:**
- Routine merge completion (class: none); owner: executing agent; closure condition: squash-landed on `main` via `scripts/land_squash.sh` with archived plan, deleted origin backlog row, and `docs/history/questions/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md` disposed to `docs/history/questions/answered/` (standing policy approval); evidence source: Task 1 validation outputs and landed commit hash.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/answer/SKILL.md` (Task 1; `## Stage 2: Record the answer` only)
- `agents/skills/root-cause/SKILL.md` (Task 1; `**How to ask.**` opening sentences lines 153-158 and `## Integration Points` `answer` bullet line 183 only)
- `agents/skills/root-cause/question-standard.md` (Task 1; `answer:` bullet and post-`**Answered**` paragraph only)
- `docs/history/questions/README.md` (Task 1; `## Lifecycle` bullet 3 only)
- `README.md` (Task 1; `## Skill Catalog` `answer` row only)

**Tests:**
- `scripts/test_cause_check.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/answer/SKILL.md` Stage 1, `agents/skills/root-cause/question-standard.md` `## Options`, and `docs/history/questions/README.md` `## Worked example`; owned by sibling plan `question-recommendation-and-rationale-visibility` (landed `e15de75ce`)
- `agents/skills/plans/plan-lifecycle.md` and `docs/history/questions/README.md` Lifecycle bullet 5; archive-copy verbatim rules for already-recorded answers stay unchanged
- `scripts/cause_check.py`; structural quoting and placeholder checks do not change

## Validation Commands

```bash
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
cd "$REPO"

# Pre-commit working-tree checks (run at Task 1 Run -> expect GREEN):
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base main HEAD)"
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_cause_check.py -q
scripts/py_guard.sh python3 -c '
import pathlib, re, subprocess

base = subprocess.check_output(["git", "merge-base", "main", "HEAD"], text=True).strip()

def base_text(rel: str) -> str:
    return subprocess.check_output(["git", "show", f"{base}:{rel}"], text=True)

def cur_text(rel: str) -> str:
    return pathlib.Path(rel).read_text(encoding="utf-8")

def slice_between(text: str, start: str, end: str | None = None) -> str:
    i = text.index(start)
    if end is None:
        return text[i:]
    j = text.index(end, i + len(start))
    return text[i:j]

# 1. Anti-growth: combined net bytes across the three touched skill files <= 0
skill_files = [
    "agents/skills/answer/SKILL.md",
    "agents/skills/root-cause/SKILL.md",
    "agents/skills/root-cause/question-standard.md",
]
skill_byte_delta = sum(
    len(pathlib.Path(rel).read_bytes()) - len(subprocess.check_output(["git", "show", f"{base}:{rel}"]))
    for rel in skill_files
)
assert skill_byte_delta <= 0, f"combined net skill byte delta {skill_byte_delta} > 0"

# 2. agents/skills/answer/SKILL.md: Stage 2 updated; Stage 1 + unattended guard frozen
ans_cur = cur_text("agents/skills/answer/SKILL.md")
ans_base = base_text("agents/skills/answer/SKILL.md")
assert slice_between(ans_cur, "## Stage 1:", "## Stage 2:") == slice_between(ans_base, "## Stage 1:", "## Stage 2:"), "Stage 1 modified"
assert "never fills the answer field" in slice_between(ans_cur, "## When this skill runs", "## Stage 1:")
stage2 = slice_between(ans_cur, "## Stage 2: Record the answer", "## Stage 3:")
assert "only at the operator\x27s direction" not in stage2
assert "word for word" not in stage2
assert re.search(r"spelling[^\n.]*\bby default\b|\bdefault\b[^\n.]*spelling", stage2, re.I) and not re.search(r"(?:do not|never)[^\n.;,]*spelling", stage2, re.I), "missing default spelling cleanup polarity"
assert re.search(r"confirm[^\n.]*before writing|ask[^\n.]*confirm", stage2, re.I) and not re.search(r"(?:do not|never)[^\n.;,]*(?:ask[^\n.;,]*confirm|confirm[^\n.;,]*before writing)", stage2, re.I), "missing confirm-on-doubt rule"
assert re.search(r"(?:do not|never|ban|without)[^\n.]*paraphras", stage2, re.I), "missing paraphrase ban"
assert re.search(r"(?:do not|never|ban|without)[^\n.]*summariz", stage2, re.I), "missing summarize ban"
assert re.search(r"(?:do not|never|ban|without)[^\n.]*(?:substitute a default|default substitution)", stage2, re.I), "missing default-substitution ban"

# 3. agents/skills/root-cause/SKILL.md: How to ask delegates recording, keeps intake duties; Integration Points updated
rc_cur = cur_text("agents/skills/root-cause/SKILL.md")
how_to_ask = slice_between(rc_cur, "**How to ask.**", "## Integration Points")
assert "Only the operator\x27s own words fill `answer:`." not in how_to_ask
for duty in ("docs/history/questions/", "`for:`", "cause_check.py lint-question", "admission witness", "agents/skills/answer/SKILL.md", "Stage 2", "never fill `answer:`"):
    assert duty in how_to_ask, f"missing How to ask guard/pointer: {duty}"
ip_answer = slice_between(rc_cur, "- **answer:**", "- **review-plan:**")
assert "verbatim answer recording" not in ip_answer
assert "agents/skills/answer/SKILL.md" in ip_answer

# 4. agents/skills/root-cause/question-standard.md: answer bullet and post-Answered delegate to Stage 2; Options frozen
qs_cur = cur_text("agents/skills/root-cause/question-standard.md")
qs_base = base_text("agents/skills/root-cause/question-standard.md")
assert slice_between(qs_cur, "2. `## Options`:", "3. `## What happened`:") == slice_between(qs_base, "2. `## Options`:", "3. `## What happened`:"), "## Options modified"
ans_bullet = slice_between(qs_cur, "- `answer`:", "**Answered**")
assert "Stage 2" in ans_bullet and "agents/skills/answer/SKILL.md" in ans_bullet
post_ans = slice_between(qs_cur, "**Answered**", "## Question standard")
assert "copies the operator\x27s chat reply" not in post_ans
assert "Only the operator\x27s own words fill `answer:`" not in post_ans
assert "agents/skills/answer/SKILL.md" in post_ans and "Stage 2" in post_ans
assert "quoted statement that is not empty" in post_ans
assert "never fills `answer:`" in post_ans

# 5. docs/history/questions/README.md: Lifecycle bullet 3 delegates to Stage 2; bullet 5 + Worked example intact
rm_cur = cur_text("docs/history/questions/README.md")
rm_base = base_text("docs/history/questions/README.md")
assert slice_between(rm_cur, "## Worked example") == slice_between(rm_base, "## Worked example"), "## Worked example modified"
bullet3 = next(line for line in slice_between(rm_cur, "## Lifecycle", "## Worked example").splitlines() if line.startswith("3. "))
assert bullet3 != "3. Only the operator\x27s own words fill `answer:`, in double quotes."
assert "agents/skills/answer/SKILL.md" in bullet3 and "Stage 2" in bullet3
bullet5 = next(line for line in slice_between(rm_cur, "## Lifecycle", "## Worked example").splitlines() if line.startswith("5. "))
assert "answer already verbatim in the archived plan" in bullet5

# 6. README.md: Skill Catalog answer row aligned
root_readme = cur_text("README.md")
ans_row = next(line for line in root_readme.splitlines() if line.startswith("| `answer` |"))
assert "verbatim recording" not in ans_row
assert "spelling" in ans_row.lower() and "confirm" in ans_row.lower()

# 7. Frozen external files unchanged
for frozen in ("agents/skills/plans/plan-lifecycle.md", "scripts/cause_check.py"):
    assert cur_text(frozen) == base_text(frozen), f"frozen file modified: {frozen}"
assert "The answer must stand verbatim in this archived plan" in cur_text("agents/skills/plans/plan-lifecycle.md")

print("VERIFIED: skill_byte_delta=", skill_byte_delta)
'
```

### Task 1: Update Stage 2 answer recording and align the four sibling documentation surfaces

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/answer/SKILL.md`
- `agents/skills/root-cause/SKILL.md`
- `agents/skills/root-cause/question-standard.md`
- `docs/history/questions/README.md`
- `README.md`

- [x] `agents/skills/answer/SKILL.md` (`## Stage 2: Record the answer`) and its four sibling surfaces (`agents/skills/root-cause/SKILL.md` `**How to ask.**` opening sentences lines 153-158 and `## Integration Points` `answer` bullet line 183; `agents/skills/root-cause/question-standard.md` `answer:` bullet and post-`**Answered**` paragraph; `docs/history/questions/README.md` `## Lifecycle` bullet 3; `README.md` `## Skill Catalog` `answer` row) deliver faithful spelling cleanup by default with confirm-on-doubt: clear spelling typos are fixed silently while wording and decision stay faithful; paraphrasing, summarizing, and default substitution remain banned; doubtful edits trigger operator confirmation before writing `answer:`; the four intake-side authorizing-ask duties in `root-cause/SKILL.md` (`docs/history/questions/`, `for:`, `cause_check.py lint-question`, admission witness) remain intact; unattended runs still never fill `answer:`; and frozen regions (`answer/SKILL.md` Stage 1, `question-standard.md` `## Options`, `docs/history/questions/README.md` Lifecycle bullet 5 and `## Worked example`, `agents/skills/plans/plan-lifecycle.md`, `scripts/cause_check.py`) remain unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given an operator reply with ambiguous wording that could shift meaning, `agents/skills/answer/SKILL.md` Stage 2 requires asking the operator to confirm the adjusted wording before writing `answer:`, and given an unattended session, `agents/skills/root-cause/question-standard.md` and `agents/skills/answer/SKILL.md` still forbid filling `answer:` [class: REPOSITORY_TEST]
- [x] Run -> expect RED: run the Python assertion block from `## Validation Commands` on the unmodified base tree and verify that new-requirement assertions fail across all five target files (`answer/SKILL.md`, `root-cause/SKILL.md`, `question-standard.md`, `docs/history/questions/README.md`, `README.md`) while frozen-region checks pass [class: REPOSITORY_TEST]
- [x] Write minimal aligned edits across the five declared spans, removing duplicated Stage 2 recording prose in `root-cause/SKILL.md` (preserving the unique intake-side authorizing-ask duties in lines 154-158) and `question-standard.md` (lines 36-38) so combined net bytes across the three touched skill files stay `<= 0` [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect GREEN: run all commands in `## Validation Commands` and confirm exit 0 with `skill_byte_delta <= 0` [class: REPOSITORY_TEST]
- [x] Commit: `answer: clean clear spelling typos by default and confirm doubtful wording` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md`: completed by Task 1 and deleted in this archive pass (2026-12-02).

## Disposition of question file

- Resolution: `operator`
- Question file: `docs/history/questions/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md` moved to `docs/history/questions/answered/2026-12-02-answer-recording-spelling-cleanup-and-confirmation.md` (standing policy approval; `for:` pruned to `[]`).
- Operator answer: "We should also use in answer not verbatim but the adjusted answer with fixed spelling issues. If any doubts answer can ask operator to confirm the wording"
- Deciding commit: `1cbea7849` (Task 1 implementation; checkbox commit `095ca5177`, 2026-12-02).
