# Plan: skill-gate ZCode host adapter

Backlog origin: docs/history/backlog/2026-12-03-skill-gate-marker-recipe-unenforced-on-zcode-host.md
Driving force: new-capability (implemented anyway because the origin row records a witnessed cause-level silent bypass on this host: gated writes here run with no consent reminder; re-triage would not take it because the bypass is a witnessed miss, and the operator approved the net growth in docs/history/questions/2026-12-04-skill-gate-zcode-adapter-net-growth.md, answer "1", landed 813659dfc)
Surface: agents/hooks/skill-gate/zcode.sh, agents/hooks/skill-gate/README.md, scripts/skill_gate.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-04-skill-gate-zcode-adapter-net-growth.md
Plan review record: the review series .ai-playbook/reviews/2026-12-04-plan-review-skill-gate-zcode-host-adapter-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 3.5h total, largest task 1h
Executed: yes

Trigger notes (authoring evidence): T1 computed today with `python3 scripts/cause_check.py seen --repo . --exclude docs/history/backlog/2026-12-03-skill-gate-marker-recipe-unenforced-on-zcode-host.md agents/hooks/skill-gate scripts/skill_gate.py`: `seen: 4`, OUTCOME: pass (2026-12-04, main edf9793f6). The origin row's stored `seen: 1` is stale; this block carries the computed value. T2: the harness built the skill-gate, and this fix adds machinery (one adapter, one doctor path). T3 no: the fix is at the cause link (no mechanical layer on this host). T4 no: the work is the origin row's first candidate direction, inside its scope.

## Terms

- **Skill-write consent gate (skill gate)**: the PreToolUse gate around plan-file and lessons-corpus writes. It refuses a gated write when the owning skill was not invoked first. Core: `scripts/skill_gate.py`, already approved and grandfathered machinery.
- **Adapter**: a small per-host script. It reads the host hook payload, calls the shared core, and translates the decision into the host's own contract.
- **ZCode host**: the desktop agent runtime this repository's operator runs. Its hook config file is `~/.zcode/cli/config.json`; its hooks dir is `~/.zcode/hooks/`.
- **PreToolUse**: the host hook event that fires before a tool call runs. It can refuse the call.
- **Matcher**: the optional regex field on a hook entry. ZCode tests it against the tool name (`Write`, `Edit`, `Bash`, `Agent`), case-sensitive. `Write` and `Edit` also match the `ApplyPatch` alias.
- **Deny envelope**: the JSON a ZCode hook writes to stdout to refuse a tool call: `{"decision": "block", "reason": <text>}`, with exit code 2. A pass is exit 0 with empty stdout.
- **Consent marker**: the small file the owning skill refreshes before each gated write, at `~/.ai-playbook/runtime/skill-invoked/<class>.<project>.<session>.marker`.
- **Marker recipe**: the write recipe in `agents/hooks/skill-gate/README.md` (plans and learn classes). It derives the session id through the `session_channel.py` subprocess and writes the marker atomically, fail-loud.
- **Session key**: the marker's session component: empty-after-strip becomes `no-session`; otherwise `sha1(value)[:16]` hex.
- **session_channel helper**: `scripts/session_channel.py`. It prints the first set and non-empty session id from its known env sources, or accepts an explicit `--session-id <value>` that outranks every env source. An explicit value present but empty after strip makes it exit non-zero with empty stdout.
- **no-session mode**: the adapter passes no `--session-id`; the core keys the literal `no-session` and uses the full window. Documented steady state for runtimes whose session identity is absent in the hook environment (Codex, Cursor, agy, ZCode automation sessions).
- **Fail-loud**: a miss becomes a visible error right away. The marker recipe aborts on a failed derivation before writing anything.
- **Fail-open**: an unreadable or failed consultation allows the write. The core owns this contract; an adapter that cannot read a decision allows and exits 0.
- **Doctor**: `skill_gate.py --doctor`. Its five checks verify the real adapter install surface.
- **Doctor's checked set**: `_DOCTOR_PATHS` in `scripts/skill_gate.py`. It carries 11 paths at authoring time (3 helper and core paths plus 8 adapter symlinks, derived from the file at main edf9793f6 on 2026-12-04). This plan grows it to 12 with the ZCode adapter symlink.
- **Registration**: the entry in `~/.zcode/cli/config.json` under `hooks.events.PreToolUse` that makes the adapter fire on every matching tool call. Configuration-file hooks need top-level `hooks.enabled: true`; this host already carries it.
- **INSTRUCTIONS_REPO**: the repository clone path the install block symlinks from (resolved from the user facts document, key `instructions_repo`).
- **Payload probe**: the Task 4 diagnostic that captures one real ZCode PreToolUse payload and its hook-process environment through a temporary logging shim, then removes the shim.
- **Family G (existing-entry preservation)**: the pinned rule from the skill-gate README: a new registration never removes or rewrites an existing wired hook entry.
- **hooks.log**: `~/.ai-playbook/logs/hooks.log`, one JSON line per gate consultation; the shared observability sink.

## Why

The consent gate enforces on a host only where an adapter is registered. This desktop host has no adapter, so every plan write and lessons-corpus write here skips the reminder, and a skipped skill invocation stays silent. The operator approved deploying the shared gate's fifth adapter on this host.

## Gist & Examples

TLDR: add a fifth skill-gate adapter for the ZCode host, grow the doctor's checked set to 12, and wire the registration, closing the witnessed silent bypass, driven by new-capability.

- Before: a plan-file write on this host with no fresh consent marker goes through with no refusal and no log line. The gate's loudness is off here.
- After: the same write is refused with exit 2 and the deny envelope `{"decision": "block", "reason": "Invoke the plans skill before authoring a plan file."}`. After the plans skill runs its marker recipe, the same write passes. One consultation line lands in `hooks.log` per attempt.
- Edge cases: an unreadable core decision or a missing `python3` allows the write (fail-open is the core's contract). A payload with no file-path field consults the core with an empty target, the core exits 2 with a usage line, the adapter consumes that into an allow (probed 2026-12-04). A session id absent in the hook environment keys `no-session` with the full window. A hung core degrades to a missed consult through the host timeout, never a wedged session.

## Outcome

Plan-file and lessons-corpus writes on the ZCode host pass through the consent gate like on the four covered hosts.

- A gated write without a fresh marker is refused loudly, with the same deny message the other hosts show.
- The doctor verifies the fifth adapter's install path, so a broken or dangling install fails its self-check.
- The deployment README names five hosts and carries the ZCode wiring recipe, so the next ZCode install repeats it.
- The skills stay agent-neutral: no skill text changes, and the deciding logic stays in the existing shared core.

Gate delta: +1 refusal-path addition (the ZCode adapter refusal surface: deny envelope plus exit 2), priced by the origin row's no-exit record (the row lists the three candidate directions and the question file records why each alternative fails the lean test) and by the operator's net-growth approval (answer "1", landed 813659dfc); +1 doctor checked path and +1 parent dir (checked-set growth, same pricing); README documentation growth; no removals: every existing refusal, check, and field stays; no new blocking review-layer steps.

## Assumptions

- The ZCode PreToolUse payload carries the write target in a tool-input field compatible with `file_path` or `path`, and a workspace `cwd`. Basis: the ZCode hook contract is Claude-compatible (its template variables are the `CLAUDE_*` pair, and tool-name aliases mirror Claude Code); Task 4's payload probe captures the real field names before live wiring, and the adapter tolerates both field names like `claude.sh` does.
- A session identity reaches the hook process as an environment variable (`CLAUDE_SESSION_ID` is documented as injected; `ZCODE_SESSION_ID` was observed in interactive shells on 2026-12-04). Basis: the diagnosing-hooks contract; Task 4's probe confirms which variable is set. When none is set, the adapter derives no session id and keys `no-session` (documented steady state, full window).
- The ZCode block convention is exit 2 with the deny envelope on stdout, and a pass is exit 0 with empty stdout. Basis: the wired `~/.ai-playbook/hooks/budget-guard/zcode.sh` precedent and its core (block envelope constructed at `budget_guard_core.py`, runtime branch), plus the official hook contract (exit 2 blocks a PreToolUse call).
- `~/.zcode/hooks/` exists on this host. Basis: verified 2026-12-04 (`~/.zcode/hooks/no-russian-reply.py` is installed there). The install block runs `mkdir -p` anyway.
- `hooks.enabled` is `true` in `~/.zcode/cli/config.json`. Basis: read 2026-12-04.
- Requirements confirmation rode the answered question file instead of a separate grill round: the operator chose option 1 verbatim, and this plan implements exactly that option's priced scope.
- The doctor count contract: `_DOCTOR_PATHS` carries 11 entries at main edf9793f6 (2026-12-04). The re-derivation step for a drifted count is a plan correction that re-pins through the same review series; never edit the doctor list to chase a count.

Decision points requiring a grill: none remain.

## Standing constraints

- Preserve every existing entry in `~/.zcode/cli/config.json` (Family G). The registration edit appends exactly one array member to `hooks.events.PreToolUse` through an atomic JSON rewrite with a pre-edit backup copy, and the task verifies the neighbor entries survive byte-for-byte.
- Repo content carries no machine-specific absolute paths. Host-level recipes in the README use `~` and placeholder forms like the agy recipe does.
- Adapter invariants pinned by the deployment README: parse the stdin payload with python3, never jq; build the deny envelope only through `json.dumps` dict construction; derive the session id through the `session_channel.py` subprocess, never by reading a session env var into the core call directly; discard core stderr; treat an unreadable decision as allow; use the bash-3.2-safe empty-array expansion under `set -u`.
- The host hook timeout must stay at or above `2 * RESOLVER_GIT_TIMEOUT_S` (10 seconds); the registration pins `"timeout": 10`.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: every Task 1 contract case passes against the real adapter with a stubbed install, and the Task 4 live block and pass witnesses fire on a real ZCode session.
- Consistency: the adapter mirrors `claude.sh`'s structure and the README's five-adapter claims match the on-disk file set and the doctor's checked set.
- Safety: the host config keeps all pre-existing entries byte-for-byte; the fail-open semantics stay unchanged; the payload probe's shim is removed in the same task.

**Done when:**
- `bash scripts/test_skill_gate_zcode_adapter.sh` exits 0 on the contract case set.
- `python3 scripts/skill_gate.py --selftest` exits 0, including the new doctor pin label.
- `python3 scripts/skill_gate.py --doctor` exits 0 against the real install with 12 live paths.
- A live gated write without a marker is refused with the exact deny message, and the same write after the marker recipe passes, both witnessed from a ZCode session.
- The two pre-existing `PreToolUse` entries (agterm, budget-guard) survive byte-equal and the new skill-gate entry is present after the registration edit (the array grows from 2 entries to 3).

**Ship when:**
- The gate is active on this desktop host for plan and lessons-corpus writes.
- Other ZCode installs repeat the README install block; the evidence owner is that install's runner, and the closure condition is `--doctor` exiting 0 on the target host.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/hooks/skill-gate/zcode.sh` (Task 1) *(new)*
- `scripts/skill_gate.py` (Task 2)
- `agents/hooks/skill-gate/README.md` (Task 3)

**Tests:**
- `scripts/test_skill_gate_zcode_adapter.sh` (Task 1) *(new)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/hooks_probe.py`; the probe's per-agent enumeration growth is not in the answered scope, and the README documents the limitation honestly instead.
- `agents/hooks/skill-gate/claude.sh`, `codex.sh`, `cursor.sh`, `agy.sh`; frozen siblings, read-only reference for shape sync.
- Scheduler and maintenance machinery; unrelated to this gate deployment.

## Validation Commands

Authoring-time record (rule 29): the pinned commands were executed over the current tree on 2026-12-04 at main edf9793f6. Observed outcomes: the adapter contract script is absent (`bash scripts/test_skill_gate_zcode_adapter.sh` exits 127), so pin 1 is RED-today and flips GREEN at Task 1. `--selftest` exits 0 today (no zcode label exists yet); its zcode-label pin turns RED at Task 2's first checklist item and GREEN at its third. `--doctor` exits 0 today because the current checked list does not name the zcode path yet; the doctor's own RED window opens when Task 2 grows the list and closes when Task 4 installs the symlink (Task 4's interim gate line states this). The stale-count sweep fired today: under the widened pattern the block pins (`11 paths|11-path`), eight live spots, seven spaced-form (six in `scripts/skill_gate.py`, one in `agents/hooks/skill-gate/README.md` line 416) plus one hyphenated `11-path` at the README's Codex-probe paragraph (line 200) that the spaced-only pattern cannot catch; it flips GREEN when Tasks 2 and 3 land. `bash scripts/scan-public-hygiene.sh` exited 0. Plan bytes pass the no-em-dash authoring sweeps; the sentence-length reporter counts 60 sentences over 20 words, dominated by single-line metadata statements (Driving force, Gate delta, witness lines) kept intact for precision.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
bash scripts/test_skill_gate_zcode_adapter.sh
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_gate.py --selftest
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_gate.py --doctor
if grep -rnE "11 paths|11-path" agents/hooks/skill-gate/README.md scripts/skill_gate.py; then echo "stale 11-path count survives"; exit 1; fi
bash scripts/scan-public-hygiene.sh
```

### Task 1: ZCode adapter script with synthetic-payload contract tests

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/hooks/skill-gate/zcode.sh` *(new)*
- `scripts/test_skill_gate_zcode_adapter.sh` *(new)*

Primary class anchors:
- `main` in `agents/hooks/skill-gate/zcode.sh`
- `_consult` in `scripts/skill_gate.py`

The adapter mirrors `claude.sh` structure with the ZCode contract:

- Read the stdin payload; parse it with python3 (never jq), extracting the write target from `tool_input.file_path`, tolerating `tool_input.path`; extract `cwd` the same way; when `cwd` is empty and the target is absolute, use the target's dirname (Cursor empty-cwd rule).
- Derive the session id through the helper subprocess. When the hook environment carries a session id (the variable Task 4's probe confirms; candidates `ZCODE_SESSION_ID`, `CLAUDE_SESSION_ID`), derive with the explicit input and the fail-loud abort form from the README's marker recipe step 5 (own command, abort outside the capture substitution, aborting with exit 1, never 2: ZCode reserves exit 2 for a deliberate block, so an abort as exit 2 would fail closed on every gated write). When none is set, run the no-argument derivation and omit `--session-id` (no-session mode, full window). No empty-SID alarm: empty is documented steady state on this runtime.
- Survive the doctor's check (3) literal-token scan: the file carries the literal invocation token `python3 ~/.ai-playbook/scripts/session_channel.py` in its derivation comment, exactly like the four sibling adapters (whose helper path lives in a `SESSION_CHANNEL=` variable), and the file never shell-expands `$CLAUDE_CODE_SESSION_ID` (the check fails any `$`-prefixed expansion of that name). The doctor scans the deployment dir beside the core that runs it, so the worktree doctor in Tasks 4 and 5 scans the worktree's `zcode.sh`.
- Consult the core: `python3 "$CORE" --target "$target"` plus `--cwd` and optional `--session-id` args, discarding core stderr, with the bash-3.2-safe empty-array expansion.
- Translate the decision: on `allow_tool: true`, exit 0 with empty stdout. On `allow_tool: false`, write `json.dumps({"decision": "block", "reason": deny_reason})` to stdout and exit 2. On unreadable or empty core output, allow (exit 0, empty stdout).
- Wrap the translate-and-branch tail in a `main` function invoked at file end, so the anchor and the contract script have a stable entry point.

Real core literals (probed 2026-12-04, isolated HOME): allow `{"allow_tool": true}`; block `{"allow_tool": false, "deny_reason": "Invoke the plans skill before authoring a plan file."}`; empty target: usage line on stderr, exit 2, empty stdout.

The contract test script is hermetic: it builds a temp install with `mktemp -d` (stub `session_channel.py` printing a fixed id, stub `skill_gate.py` emitting each canned decision), runs the adapter against synthetic payloads, and tears down with `rm -rf` (placement and teardown are part of the recipe).

- [x] Write the contract test script first, covering the case set below, then run it and every case fails because the adapter does not exist. [class: REPOSITORY_TEST]
- [x] Run → expect RED: `bash scripts/test_skill_gate_zcode_adapter.sh` exits non-zero; every case reports a missing adapter. [class: REPOSITORY_TEST]
- [x] Write `agents/hooks/skill-gate/zcode.sh` implementing the pinned shape above. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the same script exits 0 with every case passing. [class: REPOSITORY_TEST]
- [x] Behavior: given a Write payload for a gated plan path and the core block decision, expects exit 2 and stdout exactly `{"decision": "block", "reason": "Invoke the plans skill before authoring a plan file."}` [class: REPOSITORY_TEST]
- [x] Behavior: given the core allow decision, expects exit 0 and empty stdout. [class: REPOSITORY_TEST]
- [x] Behavior: given a core stub that prints nothing (unreadable decision), expects exit 0 and empty stdout; the fail-open path consumes it. [class: REPOSITORY_TEST]
- [x] Behavior: given an empty payload cwd and an absolute target, expects the core stub received `--cwd` with the target's dirname (asserted from the stub's recorded argv). [class: REPOSITORY_TEST]
- [x] Behavior: given a session id in the adapter's environment, expects the helper stub was invoked with `--session-id <value>` and the core call carried `--session-id` with the derived id; given the helper stub exits non-zero, expects the adapter exit code exactly 1 (never 2), empty stdout, and no core-stub call recorded. [class: REPOSITORY_TEST]
- [x] Static shape: the adapter file contains the literal token `python3 ~/.ai-playbook/scripts/session_channel.py` and contains no `$CLAUDE_CODE_SESSION_ID` expansion, so the doctor's check (3) scan passes with the fifth adapter present. [class: REPOSITORY_TEST]
- [x] Behavior: given a payload with no file-path field (the `ApplyPatch` alias shape), expects exit 0 and empty stdout; the core's usage-error exit is consumed by the fail-open path. [class: REPOSITORY_TEST]
- [x] Safety witness: given the helper present but empty after strip semantics (stub exits non-zero on an explicit empty value), expects the adapter aborts fail-loud before the core consult with exit code exactly 1, empty stdout, and no core-stub call recorded. [class: REPOSITORY_TEST]
- [x] Commit: `feat: add zcode skill-gate adapter with synthetic-payload contract tests`

### Task 2: Doctor checked set grows to 12 with a selftest pin

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/skill_gate.py`

Primary class anchors:
- `_doctor_check_paths` in `scripts/skill_gate.py`
- `_DOCTOR_PATHS` in `scripts/skill_gate.py`

- [x] Add the selftest label first: a labeled check asserting `_DOCTOR_PATHS` contains `~/.zcode/hooks/skill-gate.sh` and `_DOCTOR_PARENT_DIRS` contains `~/.zcode/hooks/`. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: `--selftest#zcode` (or the label's own filter token) exits non-zero with the new label failing; the pre-existing labels' outcomes are unchanged. [class: REPOSITORY_TEST]
- [x] Append `~/.zcode/hooks/skill-gate.sh` to `_DOCTOR_PATHS` and `~/.zcode/hooks/` to `_DOCTOR_PARENT_DIRS`; update the count strings from 11 to 12 in the list comments, the check (2) docstring and label text, and every operative mention inside this file. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: `--selftest` exits 0 with the new label passing. [class: REPOSITORY_TEST]
- [x] Behavior: given the doctor path check, expects a missing or dangling `~/.zcode/hooks/skill-gate.sh` to fail check (2) with a failure line naming that path, and the parent-dir check to require `~/.zcode/hooks/`. [class: REPOSITORY_TEST]
- [x] Count pin: `_DOCTOR_PATHS` carries exactly 12 entries after this task; the selftest label asserts the count, not presence alone. [class: REPOSITORY_TEST]
- [x] Commit: `feat: grow skill-gate doctor checked set to 12 paths for the zcode adapter`

### Task 3: README documents the fifth adapter

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/hooks/skill-gate/README.md`

- [x] Update the adapter-set mentions from four to five and name `zcode.sh` beside the existing four: the header line, the jq-free section, the envelope shape list, the install block, the intro contract parenthetical (`Claude: stderr + exit 2 on block; agy/Cursor/Codex: top-level JSON, exit 0 always`), the empty-SID steady-state sentence (`for Codex/Cursor/agy empty is documented steady state`), and the block-message surfacing bullets (`Codex, Cursor, and agy all surface it as a flat top-level ... envelope`). [class: IMPLEMENTATION_REQUIRED]
- [x] Add the ZCode envelope bullet to the per-agent shape list: exit 2 with the deny envelope `{"decision": "block", "reason": ...}` on stdout on block; exit 0 with empty stdout on pass. [class: IMPLEMENTATION_REQUIRED]
- [x] Add a `### ZCode (PreToolUse, exit-2 + stdout decision JSON)` wiring recipe: registration under `hooks.events.PreToolUse` in `~/.zcode/cli/config.json`, entry form `{"matcher": "Write|Edit", "hooks": [{"type": "command", "command": "<absolute path to ~/.zcode/hooks/skill-gate.sh>", "timeout": 10}]}`, with the placeholder note (JSON does not expand `~`), the `hooks.enabled: true` precondition, the `ApplyPatch` alias note, and the no-matcher fallback warning (an omitted matcher matches every tool call). [class: IMPLEMENTATION_REQUIRED]
- [x] Add the ZCode row to the host hook timeout table: host field `timeout` (seconds, in `~/.zcode/cli/config.json`), required bound at or above `2 * RESOLVER_GIT_TIMEOUT_S` (10), same tight-bound recipe. [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the Install block: add `~/.zcode/hooks` to the `mkdir -p` line and the `ln -sf` line for `~/.zcode/hooks/skill-gate.sh`; state the host-level context, impact (new symlink plus one config entry), and rollback (remove the symlink path and the config entry). [class: IMPLEMENTATION_REQUIRED]
- [x] Update the Doctor section: 12 live paths and the ZCode parent dir. State honestly that check (2) covers the ZCode install path and parent dir only, that no doctor check reads `~/.zcode/cli/config.json`, and that the ZCode registration is hand-verified at install time (mirror the timeout table's hand-sync note); the recipe carries a one-line post-install verification: fire one gated write and confirm the consultation line in `hooks.log`. [class: IMPLEMENTATION_REQUIRED]
- [x] Correct the Doctor section's check (3) KNOWN LIMITATION paragraph to match the anchored predicate: only a `$`-prefixed expansion of the env name fails the scan; a bare token in a comment or warning string does not match. [class: IMPLEMENTATION_REQUIRED]
- [x] Add an honest probe-table row: ZCode is not yet enumerated by `hooks_probe.py`; doctor check (2) covers the install path. No probe code changes in this plan. [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior: the README's ZCode recipe matches the on-disk contract sources: the entry form matches the diagnosing-hooks schema (entry-level matcher, `timeout` in seconds), and the deny envelope matches the wired budget-guard precedent. [class: REPOSITORY_TEST]
- [x] Commit: `docs: document the zcode skill-gate adapter wiring and registration`

### Task 4: host install, payload probe, live witnesses

Context surface: the plan's Terms, this task, `## Standing constraints`, and the README's ZCode recipe from Task 3.

Files: none; this task mutates only host-level state (`~/.zcode/cli/config.json`, `~/.zcode/hooks/skill-gate.sh`) and temporary probe files under `mktemp -d`. Rollback for the whole task: remove the config entry (reverse JSON edit), `rm ~/.zcode/hooks/skill-gate.sh`, remove any probe residue. Execution context: host, not sandbox.

- [x] Payload probe: register a temporary first entry in `hooks.events.PreToolUse` (`python3 <mktemp dir>/hook_payload_probe.py`, `timeout: 5`) whose script dumps the full stdin payload and the hook process's session-bearing env names to a file, exits 0 with empty stdout. Trigger one real `Write` from a ZCode session, then prove the shim fired before reading anything: the dump file must exist and the ZCode hook execution log (it records source, matcher, outcome, and duration per run) must show the shim's run. If the dump is absent, treat the config edit as not yet live (reload or restart the client) and retry; never conclude payload shape from an unfired hook. Record the observed field names and session env in the execution record, then remove the shim entry and the probe file, proving the removal the same way. Impact: one extra config entry plus one temp file; rollback: delete both. [class: IMPLEMENTATION_REQUIRED]
- [x] Session-env adjudication: only from a dump proven fired, name the variable the adapter's session derivation reads; if a fired dump shows no session env, the adapter's no-session branch is the verified shape. [class: IMPLEMENTATION_REQUIRED]
- [x] Install: `mkdir -p ~/.zcode/hooks` and `ln -sf "$INSTRUCTIONS_REPO/agents/hooks/skill-gate/zcode.sh" ~/.zcode/hooks/skill-gate.sh`, binding `INSTRUCTIONS_REPO` to this run's own checkout for the live witnesses below. [class: IMPLEMENTATION_REQUIRED]
- [x] Register: append one entry to `hooks.events.PreToolUse` in `~/.zcode/cli/config.json` with matcher `Write|Edit`, the absolute adapter path, and `"timeout": 10`, through an atomic JSON rewrite with a pre-edit backup. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the pre-edit backup, expects a diff of the whole config after the edit against the backup to show exactly one added array member under `hooks.events.PreToolUse` and no other byte changed (the strongest form; a named-entry checklist is weaker and can drop an unnamed entry such as the `no-russian-reply` Stop process hook). [class: REPOSITORY_TEST]
- [x] Run → expect live RED: from a ZCode session, attempt a Write to a path under a `docs/history/plans/` directory with no fresh marker; expects the call refused with the message `Invoke the plans skill before authoring a plan file.` The refusal itself is the proof the registration fired. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect live GREEN: run the marker recipe from the README (plans class, ZCode explicit-identity derivation, fail-loud, keyed to the write target), then repeat the same write; expects the write to pass and a consultation line in `hooks.log`. [class: IMPLEMENTATION_REQUIRED]
- [x] Interim doctor gate: run the doctor from this run's checkout copy (`python3 scripts/skill_gate.py --doctor`), expects exit 0 with 12 live paths. The canonical `~/.ai-playbook/scripts/skill_gate.py` core symlink still points at the pre-landing core in this window: that canonical doctor exits 0 at 11 paths (it cannot verify the zcode path yet); it does not fail, and a canonical failure in this window is a real signal, never the expected state. The post-landing repoint item below closes the window. [class: REPOSITORY_TEST]
- [ ] Post-landing repoint: after this plan's execution landing, re-run the install line with `INSTRUCTIONS_REPO` bound to the canonical clone, re-run the canonical doctor, and record both outputs; expects exit 0 with 12 live paths from the canonical core. This item completes between the execution landing and the archive step. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: none; host-level surface, repo bytes unchanged by this task. (Reality deviation, recorded in the manifest: the live phase surfaced two repo-side fixes that did commit - the adapter exec mode pin 9d936124f and the README install-block copy form - because a symlinked adapter into a sibling worktree fails host spawn, and a 100644 adapter fails direct exec.)

### Task 5: final validation

Context surface: the plan's Terms, this task, and `## Validation Commands`.

Files: none.

- [x] Run the full Validation Commands block from the repository root; expects exit 0 from every command, including the stale-count sweep now GREEN and the doctor run GREEN against the real install. [class: REPOSITORY_TEST]
- [x] Confirm the Task 1 contract script, the selftest, the doctor, and the hygiene scan each appear in the execution record with their outcomes. [class: REPOSITORY_TEST]

## Disposition of question file

- Resolution: operator.
- Operator's answer (verbatim): "1" (approve the net growth; recorded in `docs/history/questions/answered/2026-12-04-skill-gate-zcode-adapter-net-growth.md`, landed 813659dfc).
- Disposal: the question file moves to `docs/history/questions/answered/2026-12-04-skill-gate-zcode-adapter-net-growth.md` in this archive commit and its `for:` list is emptied (the named backlog row is deleted by this commit and this plan's path is archived above), per the Question-file closeout of `agents/skills/plans/plan-lifecycle.md`. No skill-text citation or pin names the question path, so no retarget rides this commit; the live install evidence lives in the run manifest under `docs/tmp/execute-plan/skill-gate-zcode-host-adapter/`.
- Deciding commit: this execution archive commit (its bytes land squashed; the landed commit SHA is recorded in the run manifest).
