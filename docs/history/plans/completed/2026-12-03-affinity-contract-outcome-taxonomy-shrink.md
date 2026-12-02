# Plan: Shrink restated affinity-contract outcome taxonomies and enforcement narrative across four files

Backlog origin: `docs/history/backlog/2026-10-30-affinity-contract-outcome-taxonomy-restated-at-consumers.md`
Surface: `projects/.ai-playbook/agent-runtime-layout.md`, `agents/skills/maintenance/decisions.md`, `agents/skills/plans/phase-0-placement.md`, `agents/skills/execute-plan/run-setup.md`
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: `docs/history/backlog/2026-10-30-affinity-contract-outcome-taxonomy-restated-at-consumers.md`, `projects/.ai-playbook/agent-runtime-layout.md:109-119`, `agents/skills/maintenance/decisions.md:25`, `agents/skills/plans/phase-0-placement.md:3`, `agents/skills/execute-plan/run-setup.md:3`
Lean claim: no machinery; harness non-test lines <= 0
Driving force: token-usage
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-affinity-contract-outcome-taxonomy-shrink-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (ee90c205bfbec7ff2f5648274d33932248c352f3)

## Terms

- **Affinity contract:** the single authoritative compatibility specification in `projects/.ai-playbook/agent-runtime-layout.md` (`## Agent-type affinity contract`) defining normalization, mismatch holds, unrecognized-target holds, absent/unknown-identity holds, and runtime-neutral eligibility.
- **Consumer surface:** a workflow entry file that applies the affinity contract by reference (`agents/skills/maintenance/decisions.md`, `agents/skills/plans/phase-0-placement.md`, and `agents/skills/execute-plan/run-setup.md`).
- **D1:** the maintenance execution-lane selection arm in `agents/skills/maintenance/decisions.md`.
- **D2:** the maintenance authoring-lane selection arm in `agents/skills/maintenance/decisions.md`, which delegates its affinity rule to D1.
- **Em-dash check:** the repository script `scripts/check-no-em-dash.sh` that rejects U+2014 em dashes in tracked files.
- **Enforcement mode:** the bullet inside the affinity contract stating that mismatches run as blocking holds across every consumer surface alongside binding holds for unrecognized targets and absent or unknown identities.
- **Gate delta:** the required `## Outcome` summary line stating net changes to checks, gates, or fields.
- **Memory guard:** the wrapper script `scripts/py_guard.sh` that caps agent-initiated Python process-group memory usage.
- **Must-dispatch exemption reason:** the sanctioned `decision_reason` token (`agent-type-affinity`) recorded in maintenance selection when a plan is held open by the affinity contract.
- **Outcome taxonomy:** the affinity contract's set of branch outcomes (mismatch hold, unrecognized-target hold, absent/unknown-identity hold, and runtime-neutral eligibility).
- **Propagation rule:** the authoring-entry requirement to copy an origin's `Required agent type: <id>` line into the authored plan's metadata block.
- **Public hygiene scan:** the repository script `scripts/scan-public-hygiene.sh` that rejects personal paths and sensitive strings.
- **Review Scope:** the plan section declaring explicit must-fix paths, plan-related extension rules, and out-of-scope paths.
- **Skill-text budget:** the repository byte-budget check (`scripts/skill_text_budget.py`) enforcing the blocking `100,000`-byte single-read ceiling and advisory per-file ratchet caps.
- **Validation Commands:** the plan section containing executable commands that prove the plan's task obligations.

## Why

Three workflow consumer surfaces still re-enumerate the affinity contract's full outcome taxonomy right after declaring that they reference the contract and never restate it, and the contract's own Enforcement mode bullet still carries a five-line witness narrative citing a pre-archive plan path. That duplication wastes operative prompt tokens on every load and creates four synchronization points whenever the contract changes. Shrinking each consumer surface to a pointer plus its local specifics and tightening Enforcement mode to the rule plus a one-line completed-plan citation restores single-homing with zero behavior change.

## Gist & Examples

TLDR: Improve **token-usage** and simplicity by deleting restated outcome-taxonomy branches across three consumer surfaces and trimming the five-line witness narrative inside Enforcement mode into a single completed-plan citation, shrinking all four files with zero behavior change or new machinery.

- Before (consumer restatement): each consumer surface states that it references the affinity contract and never restates it, then immediately re-lists mismatch reporting, unrecognized declared target holds, absent or unknown active identity holds, and runtime-neutral eligibility.
- After (pointer plus local specifics): each consumer surface points once to the affinity contract and keeps only its local timing, local hold scope, must-dispatch exemption reason (in D1), or propagation rule (in authoring placement).
- Before (Enforcement mode witness narrative): the contract's Enforcement mode bullet spends five lines narrating the 2026-10-27 Codex incident and links a pre-archive plan path.
- After (rule plus one-line pointer): Enforcement mode states the blocking mismatch hold and binding unresolvable-identity holds in five compact lines citing the completed plan path once.

## Outcome

The affinity contract's outcome taxonomy lives in one authoritative place, while each consumer surface keeps only its local timing, hold scope, exemption token, or metadata propagation rule.

- Every consumer surface references the affinity contract without re-enumerating mismatch, unrecognized-target, absent-identity, or runtime-neutral branches.
- Enforcement mode carries only the operative blocking-hold rule and a single citation to the completed promotion plan, with no witness story or stale pre-archive link.
- All four operative files shrink in byte size with zero changes to compatibility behavior, writer rules, gates, or tests.

Gate delta: deletes restated outcome-taxonomy clauses across three consumer surfaces and trims the Enforcement mode witness narrative in the affinity contract home (net negative bytes and zero added harness lines across all four files); zero new gates, zero modified checks, zero new fields, and zero behavior changes.

## Assumptions

- `agents/skills/maintenance/decisions.md` (`D2`) already delegates its affinity rule to `D1` in one sentence without restating outcome branches, and `D1`'s idle-defect parenthetical already cites only the `agent-type-affinity` exemption and contract path; both remain untouched.
- `docs/history/plans/completed/2026-10-27-agent-type-affinity-before-plan-work.md` is the live on-disk archived path for the promotion plan previously linked at its pre-archive path in Enforcement mode.
- No existing test in `scripts/` pins any of the deleted restatement or witness-narrative substrings (verified by repository-wide `rg` at `370eacc61`).
- At execution archive time (`Executed: yes`), closeout deletes `docs/history/backlog/2026-10-30-affinity-contract-outcome-taxonomy-restated-at-consumers.md` per standard plan lifecycle rules.

Decision points requiring a grill: none remain.

## Standing constraints

- Edit only the four targeted spans across `projects/.ai-playbook/agent-runtime-layout.md` (`Enforcement mode` bullet), `agents/skills/maintenance/decisions.md` (`D1` affinity clause), `agents/skills/plans/phase-0-placement.md` (`line 3`), and `agents/skills/execute-plan/run-setup.md` (`line 3`), leaving every other line and every untouched intra-line clause byte-identical.
- Keep net byte delta strictly negative (`< 0` bytes) on every one of the four edited files and keep harness non-test line delta `<= 0` (supporting `Lean claim: no machinery; harness non-test lines <= 0`).
- Preserve every consumer's local specifics: timing, local hold scope, `Required agent type: <id>` propagation in authoring placement, and the `agent-type-affinity` must-dispatch exemption reason in `D1`.
- Keep zero U+2014 em dashes across all four edited files, pass the skill-text budget check and public hygiene scan, and keep focused maintenance tests green under the memory guard.

## Evaluation Criteria

**Quality dimensions:**
- **Single-homing fidelity:** Each of the three consumer surfaces (`agents/skills/maintenance/decisions.md` D1, `agents/skills/plans/phase-0-placement.md` line 3, `agents/skills/execute-plan/run-setup.md` line 3) points to `projects/.ai-playbook/agent-runtime-layout.md` (`Agent-type affinity contract`), drops restated outcome branches (`unrecognized declared target`, `absent or unknown active identity`, `stays runtime-neutral`), and preserves all local specifics (timing, hold scope, `agent-type-affinity` exemption token, and `Required agent type: <id>` propagation).
- **Contract home conciseness:** `projects/.ai-playbook/agent-runtime-layout.md` (`Enforcement mode`) preserves the blocking mismatch hold and binding unrecognized-target / absent-or-unknown-identity holds, removes the five-line witness narrative (`2026-10-26-session-channel-zcode-runtime-derivation-empty.md`, `2026-10-27 Codex session`), and cites `docs/history/plans/completed/2026-10-27-agent-type-affinity-before-plan-work.md` (verified existing on disk).
- **Strict shrink and scope isolation:** All four edited files shrink strictly (`now < base` bytes), every untouched line and untouched intra-line clause matches the base revision byte-for-byte, and no other non-`docs/` file is modified or untracked.

**Done when:**
- All `## Validation Commands` (`F0` through `F5`) exit 0 after Task 1, including `scripts/skill_text_budget.py --check`, `scripts/check-no-em-dash.sh file`, `scripts/scan-public-hygiene.sh --files`, and focused pytest verification under the memory guard.

**Ship when:**
- Execution archive closeout deletes `docs/history/backlog/2026-10-30-affinity-contract-outcome-taxonomy-restated-at-consumers.md` and archives this plan with `Executed: yes`.

## Review Scope

- **Explicit must-fix:**
  - `projects/.ai-playbook/agent-runtime-layout.md` (Task 1)
  - `agents/skills/maintenance/decisions.md` (Task 1)
  - `agents/skills/plans/phase-0-placement.md` (Task 1)
  - `agents/skills/execute-plan/run-setup.md` (Task 1)
- **Plan-related extension rule:** any review finding directly caused by the edits to these four files (for example, a lost local specific, a broken citation path, or a broken focused test) is fixed in the same run.
- **Out-of-scope paths and frozen lines:** every line outside the four exact target spans (including `projects/.ai-playbook/agent-runtime-layout.md` lines 1-108 and 120 onward, `agents/skills/maintenance/decisions.md` D2 and idle-defect parenthetical and every line outside D1's affinity clause, `agents/skills/plans/phase-0-placement.md` lines 1-2 and 4 onward, `agents/skills/execute-plan/run-setup.md` lines 1-2 and 4 onward) and all other repository files outside `docs/` closeout metadata.

## Validation Commands

Authoring-time measurement provenance (Rules 29, 39, 47; measured `2026-12-03` on `main` commit `370eacc61` via `wc -c projects/.ai-playbook/agent-runtime-layout.md agents/skills/maintenance/decisions.md agents/skills/plans/phase-0-placement.md agents/skills/execute-plan/run-setup.md`; re-derive at execution with the same `wc -c` command):
- Baselines at `370eacc61`: `projects/.ai-playbook/agent-runtime-layout.md` = `25,160` bytes; `agents/skills/maintenance/decisions.md` = `74,625` bytes (advisory cap `92,132`B, blocking ceiling `100,000`B); `agents/skills/plans/phase-0-placement.md` = `8,816` bytes (advisory cap `17,005`B, blocking ceiling `100,000`B); `agents/skills/execute-plan/run-setup.md` = `34,447` bytes (advisory cap `40,936`B, blocking ceiling `100,000`B).
- Simulated Task 1 outcomes: pre-edit RED fails F1 (Enforcement mode witness narrative present) and F2 (consumer outcome-taxonomy restatements present); post-edit GREEN passes F0-F5 cleanly from both root and subdirectory cwds (`agent-runtime-layout.md`: `25,160 -> 24,745`B, `-415`B / `-6` lines; `decisions.md`: `74,625 -> 74,264`B, `-361`B / `0` lines; `phase-0-placement.md`: `8,816 -> 8,443`B, `-373`B / `0` lines; `run-setup.md`: `34,447 -> 34,132`B, `-315`B / `0` lines; total `-1,464`B / `-6` lines).
- Pre-round plan checks: `scripts/plan_task_span.py --task 1 --spans-only` exits 0; `scripts/check-no-em-dash.sh file` exits 0; `scripts/scan-public-hygiene.sh --files` exits 0; `scripts/plan_readiness.py` clears all header, trigger, `Cause evidence:`, and `Lean claim:` checks (gated only on the review record).

```bash
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
cd "$REPO"
ARL="projects/.ai-playbook/agent-runtime-layout.md"
DEC="agents/skills/maintenance/decisions.md"
P0P="agents/skills/plans/phase-0-placement.md"
RS="agents/skills/execute-plan/run-setup.md"

if [[ -n "${PLAN_BASE_REF:-}" ]]; then
  BASE_REF="$PLAN_BASE_REF"
else
  BASE_REF="$(git merge-base HEAD main 2>/dev/null || git rev-parse HEAD~1)"
  if [[ "$BASE_REF" == "$(git rev-parse HEAD)" ]] && git diff --quiet HEAD -- "$ARL" "$DEC" "$P0P" "$RS"; then
    BASE_REF="$(git rev-parse HEAD~1)"
  fi
fi

# F0: all four target files and the cited completed plan exist on disk
test -f "$ARL" && test -f "$DEC" && test -f "$P0P" && test -f "$RS"
test -f "docs/history/plans/completed/2026-10-27-agent-type-affinity-before-plan-work.md"

# F1: Enforcement mode shrunk to concise rule + completed-plan citation, witness narrative removed
"$REPO/scripts/py_guard.sh" python3 - <<'PY'
import pathlib
text = pathlib.Path("projects/.ai-playbook/agent-runtime-layout.md").read_text(encoding="utf-8")
start = text.index("- **Enforcement mode:**")
end = text.index("\n## Verified Runtime Sources", start)
block = text[start:end].strip()
assert "mismatch runs as a blocking hold at every consumer" in block, "F1 missing blocking hold rule"
assert "docs/history/plans/completed/2026-10-27-agent-type-affinity-before-plan-work.md" in block, "F1 missing completed plan citation"
assert "unrecognized-target and absent/unknown-identity holds remain binding." in block, "F1 missing binding unresolvable holds"
assert "2026-10-26-session-channel-zcode-runtime-derivation-empty.md" not in block, "F1 witness narrative still present"
assert "2026-10-27 Codex session" not in block, "F1 witness session narrative still present"
assert "docs/history/plans/2026-10-27-agent-type-affinity-before-plan-work.md" not in block, "F1 stale pre-archive plan path still present"
assert len(block.splitlines()) == 5, f"F1 expected 5-line Enforcement mode bullet, got {len(block.splitlines())}"
print("F1_PASS")
PY

# F2: all three consumer surfaces drop restated branches and preserve every local specific
"$REPO/scripts/py_guard.sh" python3 - <<'PY'
import pathlib

dec_lines = pathlib.Path("agents/skills/maintenance/decisions.md").read_text(encoding="utf-8").splitlines()
d1 = next(l for l in dec_lines if l.startswith("- `D1 (execute)`:"))
assert "Agent-type affinity (added 2026-10-30): before dispatch, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract; referenced, never restated) to the plan's `Required agent type` and the session's active identity; any contract hold outcome leaves that plan open and records the sanctioned must-dispatch exemption reason `agent-type-affinity` in `decision_reason`." in d1, "F2 missing concise D1 affinity clause"
for banned in ("an unrecognized declared target or an absent or unknown active identity", "and a plan without the line stays runtime-neutral", "a mismatch is reported naming both identities before setup"):
    assert banned not in d1, f"F2 D1 still restates taxonomy: {banned}"

p0p_lines = pathlib.Path("agents/skills/plans/phase-0-placement.md").read_text(encoding="utf-8").splitlines()
p3 = p0p_lines[2]
assert p3 == "**Agent-type affinity (authoring entry; blocking hold per the contract):** before any placement setup or plan work, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract; referenced, never restated) to the backlog origin or target plan and the invoking agent's active identity; any hold outcome leaves only this authoring work open with its contract-required identity report, and an origin's declared `Required agent type: <id>` line propagates into the authored plan's metadata block.", "F2 phase-0-placement.md line 3 mismatch"

rs_lines = pathlib.Path("agents/skills/execute-plan/run-setup.md").read_text(encoding="utf-8").splitlines()
r3 = rs_lines[2]
assert r3 == "**Agent-type affinity (entry check; blocking hold per the contract):** before placement setup and any plan-scoped work, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract; referenced, never restated) to the plan's `Required agent type` and the invoking agent's active identity; any hold outcome leaves only this run open with its contract-required identity report.", "F2 run-setup.md line 3 mismatch"
print("F2_PASS")
PY

# F3: strict byte shrink (< 0) on every edited file and line count <= base (lean claim)
BASE_REF="$BASE_REF" "$REPO/scripts/py_guard.sh" python3 - <<'PY'
import os, pathlib, subprocess
base = os.environ["BASE_REF"]
targets = [
    "projects/.ai-playbook/agent-runtime-layout.md",
    "agents/skills/maintenance/decisions.md",
    "agents/skills/plans/phase-0-placement.md",
    "agents/skills/execute-plan/run-setup.md",
]
total_delta = 0
for rel in targets:
    old_bytes = subprocess.check_output(["git", "show", f"{base}:{rel}"])
    new_bytes = pathlib.Path(rel).read_bytes()
    delta = len(new_bytes) - len(old_bytes)
    assert delta < 0, f"F3 expected strict byte shrink on {rel}, got delta={delta}"
    assert len(new_bytes.splitlines()) <= len(old_bytes.splitlines()), f"F3 line count grew on {rel}"
    total_delta += delta
    print(f"F3_FILE {rel}: {len(old_bytes)} -> {len(new_bytes)} ({delta:+d}B, lines {len(old_bytes.splitlines())} -> {len(new_bytes.splitlines())})")
print(f"F3_PASS total_delta={total_delta:+d}B")
PY

# F4: exact line-level & intra-line scope isolation across all four files + repo-wide non-docs/ file guard
BASE_REF="$BASE_REF" "$REPO/scripts/py_guard.sh" python3 - <<'PY'
import os, pathlib, subprocess
base = os.environ["BASE_REF"]

def git_show(rel):
    return subprocess.check_output(["git", "show", f"{base}:{rel}"], text=True)

# 1. agent-runtime-layout.md
arl_old = git_show("projects/.ai-playbook/agent-runtime-layout.md")
arl_new = pathlib.Path("projects/.ai-playbook/agent-runtime-layout.md").read_text(encoding="utf-8")
old_em = """- **Enforcement mode:** the mismatch outcome runs as a blocking hold at
  every consumer surface: the surface reports the mismatch naming both
  identities and holds the targeted origin or plan open before any setup or
  authoring work, never dispatching it to another runtime; Task 2 of
  `docs/history/plans/2026-10-27-agent-type-affinity-before-plan-work.md`
  promoted it from warning-only after this check's first true catch. The catch evidence is the witnessed origin
  `docs/history/backlog/2026-10-26-session-channel-zcode-runtime-derivation-empty.md`
  (labeled `Required agent type: zcode`) against the 2026-10-27 Codex session
  that selected it; the hold-and-report outcomes for an unrecognized target
  and an absent or unknown identity are binding and unchanged by that
  promotion."""
new_em = """- **Enforcement mode:** mismatch runs as a blocking hold at every consumer
  surface (report both identities and leave the origin or plan open before
  setup or authoring, never auto-dispatching across runtimes; promoted in
  `docs/history/plans/completed/2026-10-27-agent-type-affinity-before-plan-work.md`);
  unrecognized-target and absent/unknown-identity holds remain binding."""
assert arl_old.count(old_em) == 1
assert arl_new == arl_old.replace(old_em, new_em, 1), "F4 agent-runtime-layout.md drifted outside Enforcement mode"

# 2. decisions.md
dec_old = git_show("agents/skills/maintenance/decisions.md")
dec_new = pathlib.Path("agents/skills/maintenance/decisions.md").read_text(encoding="utf-8")
old_d1 = "Agent-type affinity (added 2026-10-30, the agent-type-affinity-before-plan-work plan): before dispatch, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, the Agent-type affinity contract section, the rule's one home) between the plan's `Required agent type` and the session's active identity; a mismatch is reported naming both identities before setup and the plan is held open for a compatible session, never dispatched to another runtime (blocking hold per the contract), an unrecognized declared target or an absent or unknown active identity holds that plan open with the identity reported (the sanctioned must-dispatch exemption reason `agent-type-affinity`, recorded in `decision_reason`), and a plan without the line stays runtime-neutral."
new_d1 = "Agent-type affinity (added 2026-10-30): before dispatch, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract; referenced, never restated) to the plan's `Required agent type` and the session's active identity; any contract hold outcome leaves that plan open and records the sanctioned must-dispatch exemption reason `agent-type-affinity` in `decision_reason`."
assert dec_old.count(old_d1) == 1
assert dec_new == dec_old.replace(old_d1, new_d1, 1), "F4 decisions.md drifted outside D1 affinity clause"

# 3. phase-0-placement.md
p0p_old = git_show("agents/skills/plans/phase-0-placement.md").splitlines()
p0p_new = pathlib.Path("agents/skills/plans/phase-0-placement.md").read_text(encoding="utf-8").splitlines()
assert len(p0p_old) == len(p0p_new) and p0p_old[:2] == p0p_new[:2] and p0p_old[3:] == p0p_new[3:], "F4 phase-0-placement.md drifted outside line 3"

# 4. run-setup.md
rs_old = git_show("agents/skills/execute-plan/run-setup.md").splitlines()
rs_new = pathlib.Path("agents/skills/execute-plan/run-setup.md").read_text(encoding="utf-8").splitlines()
assert len(rs_old) == len(rs_new) and rs_old[:2] == rs_new[:2] and rs_old[3:] == rs_new[3:], "F4 run-setup.md drifted outside line 3"

allowed = {
    "projects/.ai-playbook/agent-runtime-layout.md",
    "agents/skills/maintenance/decisions.md",
    "agents/skills/plans/phase-0-placement.md",
    "agents/skills/execute-plan/run-setup.md",
}
repo_diff = [p for p in subprocess.check_output(["git", "diff", "--name-only", base], text=True).splitlines() if p and not p.startswith("docs/")]
unexpected = [p for p in repo_diff if p not in allowed]
assert not unexpected, f"F4 unexpected modified non-docs files: {unexpected}"
untracked = [p for p in subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard"], text=True).splitlines() if p and not p.startswith("docs/")]
assert not untracked, f"F4 unexpected untracked non-docs files: {untracked}"
print("F4_PASS")
PY

# F5: skill-text budget, em-dash check, public hygiene scan, and focused maintenance tests under memory guard
"$REPO/scripts/py_guard.sh" python3 "$REPO/scripts/skill_text_budget.py" --check
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file "$ARL" "$DEC" "$P0P" "$RS"
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files "$ARL" "$DEC" "$P0P" "$RS"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" "$REPO/scripts/py_guard.sh" python3 -m pytest \
  "$REPO/scripts/test_maintenance_d17_continuation_scenarios.py" \
  "$REPO/scripts/test_harness_policy_contract.py" -q
```

### Task 1: Shrink restated affinity-contract outcome taxonomies and Enforcement mode narrative

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `projects/.ai-playbook/agent-runtime-layout.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/plans/phase-0-placement.md`
- `agents/skills/execute-plan/run-setup.md`

#### Exact replacements

1. In `projects/.ai-playbook/agent-runtime-layout.md` (`lines 109-119` at `370eacc61`), replace the 11-line `- **Enforcement mode:**` bullet:

```markdown
- **Enforcement mode:** the mismatch outcome runs as a blocking hold at
  every consumer surface: the surface reports the mismatch naming both
  identities and holds the targeted origin or plan open before any setup or
  authoring work, never dispatching it to another runtime; Task 2 of
  `docs/history/plans/2026-10-27-agent-type-affinity-before-plan-work.md`
  promoted it from warning-only after this check's first true catch. The catch evidence is the witnessed origin
  `docs/history/backlog/2026-10-26-session-channel-zcode-runtime-derivation-empty.md`
  (labeled `Required agent type: zcode`) against the 2026-10-27 Codex session
  that selected it; the hold-and-report outcomes for an unrecognized target
  and an absent or unknown identity are binding and unchanged by that
  promotion.
```

with:

```markdown
- **Enforcement mode:** mismatch runs as a blocking hold at every consumer
  surface (report both identities and leave the origin or plan open before
  setup or authoring, never auto-dispatching across runtimes; promoted in
  `docs/history/plans/completed/2026-10-27-agent-type-affinity-before-plan-work.md`);
  unrecognized-target and absent/unknown-identity holds remain binding.
```

2. In `agents/skills/maintenance/decisions.md` on the `- \`D1 (execute)\`:` line (`line 25` at `370eacc61`; preserving the immediately following surviving tail ` Queue and priority ordering (added 2026-09-24, P54):`), replace:

```markdown
Agent-type affinity (added 2026-10-30, the agent-type-affinity-before-plan-work plan): before dispatch, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, the Agent-type affinity contract section, the rule's one home) between the plan's `Required agent type` and the session's active identity; a mismatch is reported naming both identities before setup and the plan is held open for a compatible session, never dispatched to another runtime (blocking hold per the contract), an unrecognized declared target or an absent or unknown active identity holds that plan open with the identity reported (the sanctioned must-dispatch exemption reason `agent-type-affinity`, recorded in `decision_reason`), and a plan without the line stays runtime-neutral.
```

with:

```markdown
Agent-type affinity (added 2026-10-30): before dispatch, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract; referenced, never restated) to the plan's `Required agent type` and the session's active identity; any contract hold outcome leaves that plan open and records the sanctioned must-dispatch exemption reason `agent-type-affinity` in `decision_reason`.
```

3. In `agents/skills/plans/phase-0-placement.md` (`line 3` at `370eacc61`), replace the full line:

```markdown
**Agent-type affinity (authoring entry; blocking hold per the contract):** apply the shared compatibility contract first. Do this before any placement setup or plan work. The contract compares the session's backlog origin or target plan with the invoking agent's active identity. The contract lives in `projects/.ai-playbook/agent-runtime-layout.md`, in the Agent-type affinity contract section. That section is the rule's one home; this entry references it and never restates it. A declared `Required agent type` mismatch is reported naming both identities before authoring. The origin's declared value is carried into the plan's metadata block. Carry it as the line `Required agent type: <id>`, per the contract's propagation rule. An unrecognized declared target, or an absent or unknown active identity, holds only this authoring work open. Report the identity. An origin or plan without the line stays runtime-neutral.
```

with:

```markdown
**Agent-type affinity (authoring entry; blocking hold per the contract):** before any placement setup or plan work, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract; referenced, never restated) to the backlog origin or target plan and the invoking agent's active identity; any hold outcome leaves only this authoring work open with its contract-required identity report, and an origin's declared `Required agent type: <id>` line propagates into the authored plan's metadata block.
```

4. In `agents/skills/execute-plan/run-setup.md` (`line 3` at `370eacc61`), replace the full line:

```markdown
**Agent-type affinity (entry check; blocking hold per the contract):** before placement setup and any plan-scoped work, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, the Agent-type affinity contract section, the rule's one home; this entry references it and never restates it) between the plan's `Required agent type` metadata and the invoking agent's active identity, both normalized through the runtime inventory: a mismatch is reported naming both identities before setup and the plan is never dispatched to another runtime, an unrecognized declared target or an absent or unknown active identity holds only this run open with the identity reported, and a plan without the line stays runtime-neutral.
```

with:

```markdown
**Agent-type affinity (entry check; blocking hold per the contract):** before placement setup and any plan-scoped work, apply the shared compatibility contract (`projects/.ai-playbook/agent-runtime-layout.md`, Agent-type affinity contract; referenced, never restated) to the plan's `Required agent type` and the invoking agent's active identity; any hold outcome leaves only this run open with its contract-required identity report.
```

#### Verification
- Run the full `## Validation Commands` block (`F0` through `F5`) with `PLAN_BASE_REF` set to the worktree's base commit before Task 1 (from both root and subdirectory cwds) and confirm every check exits 0, every edited file shrinks strictly in bytes, zero em dashes or hygiene issues exist, and focused pytest suites stay green.

#### Checklist
- [x] Apply the four exact shrink replacements across `projects/.ai-playbook/agent-runtime-layout.md`, `agents/skills/maintenance/decisions.md`, `agents/skills/plans/phase-0-placement.md`, and `agents/skills/execute-plan/run-setup.md`, leaving all other lines and untouched clauses byte-identical [class: IMPLEMENTATION_REQUIRED]
- [x] Run `## Validation Commands` (`F0` through `F5`) and verify every check exits 0 [class: REPOSITORY_TEST]
