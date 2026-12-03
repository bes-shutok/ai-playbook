# lessons-recall adapters

Per-agent adapters around the agent-agnostic `lessons_recall.py` core. Each
adapter reads the agent's hook payload on stdin, extracts the prompt with
python3, dispatches it to the core through the lessons hub (`lessons.py
recall`), derives the session id via the shared
`session_channel.py` subprocess, and builds the agent's specific envelope via
`json.dumps` dict construction.

## Boundary vs pr-skill-reminder

These are INDEPENDENT hooks:
- `agents/hooks/pr-skill-reminder/` (the versioned home of
  `pr-skill-reminder.sh`) injects the PR-skill reminder (a workflow nudge).
- `lessons-recall` injects family-tagged lessons from the development-lessons
  corpus (proactive recall keyed on prompt INTENT).

Neither subsumes the other.

## jq-free / python-parse convention

All four adapters parse the stdin JSON payload with **python3, not jq** (see the
plan Design Invariant). Rationale: agy hosts may not have jq, and python3 is
already required by the core, so python3 is the single robust extraction path
across all four agents.

## json.dumps-envelope invariant

Each adapter builds its envelope ONLY via `json.dumps(<dict>)` construction,
never via f-string or string concatenation. This prevents corpus text containing
`"`, `}`, or newlines from breaking the envelope or injecting sibling keys. The
core emits a single `json.dumps(text)` string value; the adapter wraps it.

Each agent's envelope shape is DISTINCT:
- **Claude** wraps context as
  `{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext": ...}}`.
- **Codex** emits a flat `{"additionalContext": ...}`.
- **agy** emits a TOP-LEVEL `{"additionalContext": ...}` with NO
  `hookSpecificOutput` wrapper (the nested shape fails agy schema validation).
- **Cursor** emits a flat `{"additionalContext": <family-index>}` (best-effort
  one-shot; see below).

## Session channel derivation (subprocess, not import)

The session id is derived VERBATIM via the shared helper subprocess:

```bash
SID="$(python3 ~/.ai-playbook/scripts/session_channel.py)"
```

This idiom is PINNED here so the plans-skill marker recipe and every adapter
use the SAME artifact (Family D single source). The helper prints the first
set and non-empty value of ``CLAUDE_CODE_SESSION_ID, CURSOR_SESSION_ID,
CURSOR_CONVERSATION_ID, CODEX_SESSION_ID``, else `""`, with NO trailing
newline (Claude at v9; Cursor hook bridge at v2 via `CURSOR_SESSION_ID`;
Cursor agent-shell fallback at v3 via `CURSOR_CONVERSATION_ID`, which matches
the bridged session id for the same composer tab; Codex final fallback at v4
via `CODEX_SESSION_ID`, not a generic `SESSION_ID` fallback). At v5 the same
invocation accepts an explicit identity, `--session-id <value>`: a runtime
whose session identity lives in runtime context rather than the subprocess
environment (ZCode) passes that identity through it, and the explicit value
outranks ALL four env sources. Run the derivation as its own command and abort
on a non-zero exit, with the abort OUTSIDE the capture substitution (a bare
`exit 1` inside `$()` cannot escape it): for example
`SID="$(python3 ~/.ai-playbook/scripts/session_channel.py --session-id '<runtime session id>')" || { echo "session derivation failed" >&2; exit 1; }`;
never chain it with `;`. The runtime id must contain no shell metacharacters,
no quote characters, and no leading dash (the value is interpolated into a
shell command line; see the skill-gate
marker recipe's precondition). An explicit input PRESENT but empty-after-whitespace is a
fail-loud caller error: the helper exits NON-ZERO with empty stdout and a
stderr message, so the calling recipe aborts BEFORE the marker core: no env
fallback, no `no-session` key. When `SID` is
empty (every supported source unset or empty) the adapter OMITS
`--session-id`, so the core keys the literal `no-session` and uses the FULL
window. Per-session isolation is Claude-only at v9 and Cursor-without-bridge
at v9; optional Cursor bridge install (v2) supplies `CURSOR_SESSION_ID` per
composer tab; v3 also lets agent-shell marker writers (learn/plans) key the
same session without the bridge env var; at v4 an exported
`CODEX_SESSION_ID` keys a Codex session the same way; at v5 a
runtime-context identity passed explicitly keys a ZCode session the same way
(marker recipes only; this input does not by itself make the runtime a
trusted gateway channel).

The cores NEVER import `session_channel.py`; they accept `--session-id` as
opaque data, so the agent-agnostic-core invariant holds.

### Session channel precedence (read this before multi-agent use)

`session_channel.py` evaluates **one subprocess environment** per hook invocation:

```text
explicit --session-id input →  if present and non-empty, use it (runtime-context
                               identity; ZCode marker recipes)
else CLAUDE_CODE_SESSION_ID →  if set and non-empty, use it
else CURSOR_SESSION_ID      →  if set and non-empty, use it (hook bridge)
else CURSOR_CONVERSATION_ID →  if set and non-empty, use it (Cursor agent shell)
else CODEX_SESSION_ID       →  if set and non-empty, use it (Codex)
else ""                     →  adapter omits --session-id (no-session key)
```

A present-but-empty-after-whitespace explicit input is not the bottom row: the helper fails
loud (non-zero exit) before any keying, and the bottom row applies only to
callers that pass no explicit input at all.

**Claude wins when both Claude and any Cursor var are set in the same process.**
The explicit `--session-id` input outranks every env source, Claude included.
`CURSOR_SESSION_ID` wins over `CURSOR_CONVERSATION_ID` when both are set.
Cursor does not override Claude. `CODEX_SESSION_ID` is the FINAL fallback: it
is consulted only when the Claude and Cursor sources are all unset or empty,
so a Claude or Cursor value in the same process outranks it, and it is never a
generic `SESSION_ID` fallback. The precedence rule exists for the rare case
where env vars leak into one hook subprocess (for example
`CLAUDE_CODE_SESSION_ID` exported in your shell while Cursor hooks also set
`CURSOR_SESSION_ID`). In that edge case, hooks use the Claude session id, not
Cursor's.

**All-source empty rule:** when every supported source is unset or empty, the
helper prints `""` and every adapter OMITS `--session-id`, so the core keys
the literal `no-session` and uses the FULL window. (This rule covers callers
WITHOUT the explicit input; a caller passing an explicit `--session-id` that
strips empty gets the fail-loud refusal above instead, never this rule.)
Per-runtime empty shapes:
Claude empty is the unexpected case (the Claude adapter warns on stderr);
Cursor is empty without the optional bridge; Codex is empty unless something
exported `CODEX_SESSION_ID` into its subprocess (the documented Codex steady
state without that export); agy sets none of the four sources, so its output
is empty by construction.

**Cursor agent shell vs hook subprocess (v3):** Cursor injects
`CURSOR_CONVERSATION_ID` into the agent process and `CURSOR_SESSION_ID` into
hook subprocesses (via `cursor-session-bridge.sh`). Those values match for the
same composer tab. Without the conversation-id fallback, learn/plans marker
writes from the agent shell keyed `no-session` while the gate keyed the hashed
session id, so the gate blocked even after a fresh `learn` marker.

**Normal case (Claude + Cursor on the same repo):** each agent runs hooks in its
own subprocess tree with its own env. Claude Code sets `CLAUDE_CODE_SESSION_ID`
only in Claude hooks. Cursor sets `CURSOR_SESSION_ID` only in Cursor hooks (when
the session bridge is registered). They do not share one hook process, so precedence
almost never applies. Claude hooks work fully in Claude; Cursor hooks work fully in
Cursor. Markers and dedup state are keyed by `(project_hash, session_component)`;
different session ids produce different filenames, so Claude and Cursor sessions on
the same repo do not clobber each other's markers.

**What v2 changed:** only Cursor gained an optional way to populate
`CURSOR_SESSION_ID` (the session bridge). Claude, Codex, and agy env and adapter
logic are unchanged.

## Agent differences (v2 at a glance)

Shared cores (`lessons_recall.py`, `skill_gate.py`, `session_channel.py`) serve
all agents. Per-agent **adapters** and **host config** differ. v2 production
changes are **Cursor-only** (optional session bridge + docs); frozen adapter
scripts for Claude, Codex, and agy were not rewritten.

| Agent | Recall hook event | Recall tier | Session env (steady state) | Session bridge | Skill-gate |
|-------|-------------------|-------------|----------------------------|----------------|------------|
| Claude | `UserPromptSubmit` (every prompt) | FULL | `CLAUDE_CODE_SESSION_ID` (product) | N/A | `PreToolUse` block, live |
| Codex | `SessionStart` one-shot | DEGRADED | none by default (`no-session`); `CODEX_SESSION_ID` if exported | N/A | adapter exists; config often unwired |
| agy | `PreInvocation` | DEGRADED | none (`no-session`) | N/A | `PreToolUse` block, live |
| Cursor | `sessionStart` one-shot | DEGRADED | none without bridge; `CURSOR_SESSION_ID` with bridge | **optional** `cursor-session-bridge.sh` | `PreToolUse` block, live |

**Classifier:** core default remains `--classifier v1` for all agents. v2 phrase+verb
classifier is opt-in CLI only until a follow-on plan wires adapters.

**Frozen adapters (v2):** `claude.sh`, `codex.sh`, `agy.sh`, and all three
non-Cursor `skill-gate` adapters. Do not edit their stdin parsing, envelopes, or
exit codes without a regression-driven unfreeze. 2026-09-21 (harness triage
plan): the dispatch line inside the three recall adapters was switched from
direct `lessons_recall.py` invocation to hub dispatch (`lessons.py recall`);
stdin parsing, envelopes, and exit codes are unchanged.

## Same repository, multiple agents

Using Claude Code, Cursor, Codex CLI, and agy on **one git repo** is supported.

- **Hooks are per agent, not per repo.** Installing Cursor hooks does not change
  Claude's `~/.claude/settings.json`. Installing Claude hooks does not change
  Cursor's `~/.cursor/hooks.json`.
- **Runtime state is partitioned by session id.** Example marker:
  `plans.<project>.<session_hash>.marker`. Claude's session hash comes from
  `CLAUDE_CODE_SESSION_ID`. Cursor's comes from `CURSOR_SESSION_ID` when the
  bridge is installed. Same repo, different agents → different session components
  → no cross-agent marker admission unless you reuse the same session id on purpose.
- **Shared symlinked cores** under `~/.ai-playbook/scripts/` are updated once and
  used by every agent's adapters. Backward compat: with the Cursor and Codex
  sources unset, `session_channel.py` output matches v1 (Claude var or empty).

Per-prompt recall quality remains agent-specific (Claude FULL; others degraded as in
the table above). That is a product wiring limitation, not a v2 regression.

## Install (step-by-step)

Host-level install: symlinks under `~/` agent dirs plus JSON registration in each
agent's config. Rollback: remove symlinks and config entries.

**0. Resolve repo path** from `user_facts_path` (`instructions_repo`).

**1. Symlink shared scripts** (all agents that use hooks):

```bash
INSTRUCTIONS_REPO=~/path/to/ai-playbook   # edit
mkdir -p ~/.ai-playbook/scripts ~/.ai-playbook/runtime ~/.ai-playbook/logs
ln -sf "$INSTRUCTIONS_REPO/scripts/session_channel.py"  ~/.ai-playbook/scripts/session_channel.py
ln -sf "$INSTRUCTIONS_REPO/scripts/lessons_recall.py"   ~/.ai-playbook/scripts/lessons_recall.py
# Lessons hub: the recall adapters exec `lessons.py recall`, so a host without
# this symlink has silently dead recall.
ln -sf "$INSTRUCTIONS_REPO/scripts/lessons.py"          ~/.ai-playbook/scripts/lessons.py
ln -sf "$INSTRUCTIONS_REPO/scripts/skill_gate.py"       ~/.ai-playbook/scripts/skill_gate.py
ln -sf "$INSTRUCTIONS_REPO/scripts/facts_paths.py"      ~/.ai-playbook/scripts/facts_paths.py
ln -sf "$INSTRUCTIONS_REPO/scripts/lessons_classify.py" ~/.ai-playbook/scripts/lessons_classify.py
ln -sf "$INSTRUCTIONS_REPO/scripts/hooks_probe.py"       ~/.ai-playbook/scripts/hooks_probe.py
ln -sf "$INSTRUCTIONS_REPO/scripts/hooks_log_summary.py" ~/.ai-playbook/scripts/hooks_log_summary.py
```

**2. Per-agent adapter symlinks** (install only the agents you use):

| Agent | Recall adapter symlink | Skill-gate adapter (see skill-gate README) |
|-------|------------------------|--------------------------------------------|
| Claude | `.../lessons-recall/claude.sh` → `~/.claude/hooks/lessons-recall.sh` | `.../skill-gate/claude.sh` → `~/.claude/hooks/skill-gate.sh` |
| Codex | `.../codex.sh` → `~/.codex/hooks/lessons-recall.sh` | `.../skill-gate/codex.sh` → `~/.codex/hooks/skill-gate.sh` |
| Cursor | `.../cursor.sh` → `~/.cursor/hooks/lessons-recall.sh` | `.../skill-gate/cursor.sh` → `~/.cursor/hooks/skill-gate.sh` |
| agy | `.../agy.sh` → `~/.gemini/antigravity-cli/hooks/lessons-recall.sh` | `.../skill-gate/agy.sh` → `~/.gemini/antigravity-cli/hooks/skill-gate.sh` |

**3. Register hooks in agent config** (required for hooks to fire):

- Claude: `UserPromptSubmit` → lessons-recall; `PreToolUse` → skill-gate (see recipes below).
- Codex: `SessionStart` → lessons-recall (degraded); skill-gate when wired.
- Cursor: `sessionStart` → lessons-recall; `preToolUse` → skill-gate (see Cursor section).
- agy: `PreInvocation` → lessons-recall (see agy section).

**4. Cursor session bridge (optional, Cursor only):**

The bridge is **not** required for hooks to run. Without it, Cursor behaves as v1
(`no-session`, all composer tabs on a repo share dedup/marker session key).

To install per-tab session isolation:

```bash
ln -sf "$INSTRUCTIONS_REPO/agents/hooks/lessons-recall/cursor-session-bridge.sh" \
  ~/.cursor/hooks/cursor-session-bridge.sh
```

Register it **first** in `~/.cursor/hooks.json` `sessionStart` (before
`lessons-recall.sh`). On each new composer tab, Cursor calls the bridge with
`{"session_id":"..."}`; the bridge returns `{"env":{"CURSOR_SESSION_ID":"..."}}`;
later hooks in that tab inherit the var. See **Cursor (sessionStart one-shot)** below.

**5. Verify:**

```bash
python3 ~/.ai-playbook/scripts/hooks_probe.py --all
```

See **Capability probe** for expected PASS / DEGRADED / FAIL per agent.

**6. After repo updates:** symlinks point at `$INSTRUCTIONS_REPO`; `git pull` in
the clone updates behavior on next hook run. Re-open Cursor composer tabs after
bridge or env renames so new sessions pick up current env keys.

## Window and budget

- `RECALL_DEDUP_WINDOW` default 86400s (24h). ALL agents use the FULL window
  unconditionally; omitting `--session-id` does NOT halve the window.
- `--budget` default 1500 chars (HEAD-truncated, measured on the injected body
  before `json.dumps` wrapping). FLAGGED threshold; user-tunable.

## Observability

`~/.ai-playbook/logs/hooks.log` records one JSON line per consultation.

### Recall JSONL (v2, every consultation)

On every `_consult` call the core appends one recall observability line:

```json
{"ts":"<iso8601-utc>","event":"recall","outcome":"fire","family":"G"}
```

| Field | Required | Values |
|-------|----------|--------|
| `ts` | yes | ISO8601 UTC timestamp |
| `event` | yes | always `"recall"` |
| `outcome` | yes | `fire` (injected), `suppress-dedup` (matched, all deduped), `suppress-empty-corpus` (matched, no corpus content), `suppress-classify` (no family match) |
| `family` | optional | Present on match arms (`fire`, `suppress-dedup`, `suppress-empty-corpus`); absent on `suppress-classify` |

Summarize fire vs suppress ratio over the last N days:

```bash
python3 scripts/hooks_log_summary.py --days 7
# or after symlink install:
python3 ~/.ai-playbook/scripts/hooks_log_summary.py --days 7
```

### Legacy keying lines (coexist in the same file)

Legacy LOUD keying metadata is separate JSONL lines (no `event` field):

- The CORE emits `keying=env-var` (Claude steady state: a session id was
  supplied; Cursor with optional session bridge installed; Codex with an
  exported `CODEX_SESSION_ID`) or
  `keying=project-only` (Codex without an exported `CODEX_SESSION_ID`;
  Cursor/agy without bridge at v9:
  no session id). `keying` is PURE LOG METADATA and drives NO core branch.
- The RESOLVER `facts_paths.resolve_project_key` emits `keying=no-anchor` to the
  SAME file on its git-failure branch (a non-git dir; in a non-git tree the
  `project` component is cwd-derived and unstable across `cd`).
- `keying=error` = an unexpected exception escaped `_consult` to `main`'s
  generic `except Exception` backstop; recall stayed silent and returned no
  reminder (the never-blocking Family-G arm). The recall core has NO
  `keying=fail-open` analogue (it has no `OSError`-specific arm; any exception
  including `OSError` falls through to the generic arm -> `keying=error`).
- The Claude adapter additionally warns on stderr `CLAUDE_CODE_SESSION_ID
  absent; running in no-session mode` when SID is empty-after-strip (only the
  Claude adapter does this; for the others empty is documented steady state).

`hooks_log_summary.py` counts both recall outcomes and `keying=*` lines
(including `no-anchor`) in the same pass.

The runtime paths (`~/.ai-playbook/runtime/lessons-recall/`,
`~/.ai-playbook/logs/hooks.log`) are disposable; safe to delete.

## Capability probe (steady state)

The probe has three related views. The legacy hook rows below validate each
installed hook adapter and its host registration. It also emits one
registry-derived `final_response` row for every canonical runtime and every
explicitly deferred runtime in
`projects/.ai-playbook/execute-plan-runtime-inventory.toml`. The registry owns
the expected tier and fallback. The third view reports each repository-versioned
hook script under `agents/hooks/*/` and asserts the skill names it emits resolve
under an installed skills root. Lifecycle states and result fields are defined
once in `agents/skills/execute-plan/runtime-contract.md`; this document keeps
only the hook-specific probe behavior.

For the two registry views, the diagnostics remain separate: `missing adapter`,
`missing registration`, `unsupported event`, `malformed adapter`, and `degraded
fallback`; the versioned-hook view reports `missing skill name(s)` and
`unreadable hook script`. The normative hook capability boundary rule lives in
`agents/skills/execute-plan/runtime-contract.md` (Hook capability boundary);
this document does not restate it. Missing registration and malformed adapter
data fail closed and never produce `PASS`.

Run `python3 scripts/hooks_probe.py --all` from the instructions repo (or
`python3 ~/.ai-playbook/scripts/hooks_probe.py --all` after the core symlink
exists). Exit 0 when no cell is FAIL; DEGRADED is honest steady state for
several agents. Weekly cron (Mondays 09:00 local):

```cron
0 9 * * 1 python3 "$HOME/.ai-playbook/scripts/hooks_probe.py" --all >> "$HOME/.ai-playbook/logs/hooks-probe.log" 2>&1
```

| Agent | Probe tier | Wiring | Notes |
|-------|------------|--------|-------|
| Claude | FULL | `UserPromptSubmit` + adapter symlink | Per-prompt recall; `CLAUDE_CODE_SESSION_ID` session channel |
| Codex | DEGRADED | `SessionStart` one-shot + adapter symlink | No per-prompt hook in this install; adapter ready for future `user_prompt_submit` |
| agy | DEGRADED | `PreInvocation` + adapter symlink | Best-effort injection; not Claude-grade per-prompt |
| Cursor | DEGRADED | `sessionStart` one-shot + adapter symlink | Optional `cursor-session-bridge.sh` adds per-tab session env (v2); per-prompt recall blocked on product schema |

Classifier: the recall core's default remains `--classifier v1`; v2 is opt-in
through the hub CLI only (`lessons.py recall --classifier v2`) until a
follow-on plan wires adapters.

## Dedup behavior

Append-only, home-anchored, PATH-ISOLATED per (project, session) state file at
`~/.ai-playbook/runtime/lessons-recall/<project>.<session>.state`. The
membership key is the lesson number `N`; the file grows within a session and is
safe to delete per-session. The `<project>` component is derived via the shared
`facts_paths.resolve_project_key` (the one function both cores import; not
re-implemented here).

## Cursor limitation

Cursor cannot silently inject context on every prompt the way Claude
UserPromptSubmit does; it fires a `sessionStart` hook ONCE per session. So
`cursor.sh` is a best-effort one-shot that emits a COMPACT FAMILY INDEX
(lowest-numbered lesson per present family) at session start, rather than
per-prompt recall. For the project corpus, `cursor.sh` reads through the
`lessons_corpus.read_index` loader (using the slim index file on sharded
corpora and falling back to the single-file corpus before sharding); the
user-level corpus arm keeps its existing `lessons_corpus.iter_lessons` read.
Benign absence of an optional corpus (`LessonsCorpusNotFoundError`) is skipped
silently, while corpus corruption logs `keying=error` to `hooks.log` without
blocking session start. On-demand recall reads family shards under
`docs/maintenance/lessons/` on sharded project corpora (or runs
`grep -nE '^\*\*Principle:\*\* Family' <corpus>` on the user-level or legacy
single-file corpus, documented in user AGENTS.md).

## Build-time verifications (outcomes)

### Codex prompt-event

Probed `~/.codex/config.toml` and `~/.codex/hooks.json`. Codex does NOT expose a
prompt-equivalent hook event in this install:
- `~/.codex/hooks.json` carries a `SessionStart` array only (one-shot).
- `~/.codex/config.toml` `[hooks]` carries `post_tool_use = "~/.agents/scripts/learn-counter-codex.sh"`.

Neither delivers the user prompt per turn, and neither exposes `user_prompt_submit`
or `pre_tool_use`. `codex --help` shows no hook subcommand.

OUTCOME: `codex.sh` is documented as a DEGRADED one-shot. The CLI is identical
to the Claude adapter's prompt-extraction path, so a future Codex
`user_prompt_submit` event can be wired by changing only the Codex config entry
(no adapter rewrite). Preferred event when available: `user_prompt_submit`; the
degraded fallback is `SessionStart` (no per-turn prompt).

### agy PreInvocation field

DEFERRED to first real agy session (fix-on-first-use). The cited article
describes the PreInvocation event but does not show the context-injection field
in a concrete example. The adapter ships LIVE wired assuming the field is
`additionalContext`; on the first real agy session confirm the injected text
surfaces in the agent's next turn and correct the field name if it does not.

## Per-agent wiring recipes

### Claude (UserPromptSubmit)

Register in `~/.claude/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "matcher": "*",
        "hooks": [{"type": "command", "command": "~/.claude/hooks/lessons-recall.sh", "timeout": 10}]
      }
    ]
  }
}
```

Pin a per-hook `timeout` (seconds) so a stuck core degrades to a missed recall
(recall is non-blocking in intent, but a hang wedges the prompt until the harness
intervenes; r2-M4). The canonical home for the timeout table, field name, and
threshold rationale is the skill-gate README's "Host hook timeout" section
(`>= 2 * RESOLVER_GIT_TIMEOUT_S` = 10 seconds, field `timeout` lowercase
seconds); see that section rather than duplicating it here.

### Codex (degraded SessionStart one-shot)

Codex has no per-prompt hook in this install. To wire the degraded one-shot, add
to `~/.codex/hooks.json` under `hooks.SessionStart` (alongside any existing
entry):

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {"type": "command", "command": "bash ~/.codex/hooks/lessons-recall.sh", "timeout": 10}
        ]
      }
    ]
  }
}
```

(Outcome: the adapter extracts `.prompt` from a SessionStart payload if present;
in practice SessionStart does not carry the prompt, so this is best-effort. When
Codex ships `user_prompt_submit`, re-point this entry at it.)

### Cursor (sessionStart one-shot)

**Optional session bridge (v2):** Cursor does not expose a per-session env var
natively. Without the bridge, `session_channel.py` returns empty and adapters
key `no-session` (v1 steady state). To isolate markers and dedup state per
composer tab, register `cursor-session-bridge.sh` **FIRST** in the
`sessionStart` array so it exports `CURSOR_SESSION_ID` before
other hooks run in the same tab:

```json
{
  "hooks": {
    "sessionStart": [
      {"type": "command", "command": "bash ~/.cursor/hooks/cursor-session-bridge.sh", "timeout": 10},
      {"type": "command", "command": "bash ~/.cursor/hooks/lessons-recall.sh", "timeout": 10}
    ]
  }
}
```

The bridge reads `sessionStart` JSON on stdin, extracts `.session_id`, and
emits `{"env":{"CURSOR_SESSION_ID":"<id>"}}` via `json.dumps`.
Missing `session_id` emits `{}`. Exit 0 always. Later hooks in the same
composer session inherit the env var; `session_channel.py` reads
`CURSOR_SESSION_ID` only when `CLAUDE_CODE_SESSION_ID` is unset (Claude wins if
both are present in the same subprocess; see **Session channel precedence**).

Without the bridge installed, Cursor behavior is unchanged from v1 (`no-session`).

#### Live verification (optional)

With the bridge installed, open two Cursor composer tabs on the same repo and
trigger skill-gate marker writes; each tab should get a different `session`
component in marker filenames. If live two-tab smoke is not feasible, the
required backstop is:

```bash
python3 scripts/skill_gate.py --selftest#distinct_cursor_session_components
```

### Agent parity (v2)

v2 hook changes are **Cursor-only** (optional session bridge + docs). Claude
(`UserPromptSubmit`), Codex (`SessionStart` one-shot), and agy (`PreInvocation`)
adapters and steady-state recall/gate behavior are unchanged.

### agy (PreInvocation)

Register in `~/.gemini/antigravity-cli/hooks.json`. The `command` MUST be an
ABSOLUTE path (relative paths resolve against the launch cwd and fail with exit
127, silently bypassing the guardrail):

```json
{
  "PreInvocation": [
    {"type": "command", "command": "/home/<you>/.gemini/antigravity-cli/hooks/lessons-recall.sh", "timeout": 10}
  ]
}
```

(The `command` MUST be the absolute path to the symlink under your home
directory; JSON does not expand `~` or `$HOME`. Replace `/home/you` with your
real home directory, for example via `echo ~/.gemini/antigravity-cli/hooks/lessons-recall.sh`.)

## Install (symlink block)

Copy-paste symlink block for hosts that already followed **Install (step-by-step)**.
Prefer the step-by-step section above for first-time setup (includes skill-gate
symlinks, config registration, and bridge ordering).

This is a HOST-LEVEL change: it creates symlinks under the `~/` agent config
dirs. These are NEW filenames (`lessons-recall.sh`, `session_channel.py`,
`lessons_recall.py`), so `ln -sf` will not clobber existing hooks. Execution
context: host. Impact: new symlinks in `~/` agent dirs. Rollback: `rm` the
symlink paths.

```bash
# Resolve clone path from user facts (key: instructions_repo); edit before running.
INSTRUCTIONS_REPO=~/path/to/ai-playbook
# r12-M2: create target parent dirs that do not always exist on a default install.
# r13-M3: ~/.ai-playbook/scripts/ is the symlink TARGET dir for the cores + helper.
mkdir -p ~/.ai-playbook/scripts ~/.codex/hooks ~/.gemini/antigravity-cli/hooks ~/.claude/hooks ~/.cursor/hooks
# Helper + core + 2 leaves symlinked to ~/.ai-playbook/scripts/. The cores reach
# the leaves at runtime via Path(__file__).resolve().parent (following their own
# symlink to the repo dir), but the leaves ALSO need their own symlinks for
# DIRECT invocation (the plan's Validation Commands block invokes every script
# in ~/.ai-playbook/scripts/) and for single-source-model consistency.
ln -sf "$INSTRUCTIONS_REPO/scripts/session_channel.py"  ~/.ai-playbook/scripts/session_channel.py
ln -sf "$INSTRUCTIONS_REPO/scripts/lessons_recall.py"   ~/.ai-playbook/scripts/lessons_recall.py
# Lessons hub: the recall adapters exec `lessons.py recall`, so a host without
# this symlink has silently dead recall.
ln -sf "$INSTRUCTIONS_REPO/scripts/lessons.py"          ~/.ai-playbook/scripts/lessons.py
ln -sf "$INSTRUCTIONS_REPO/scripts/facts_paths.py"      ~/.ai-playbook/scripts/facts_paths.py
ln -sf "$INSTRUCTIONS_REPO/scripts/lessons_classify.py" ~/.ai-playbook/scripts/lessons_classify.py
ln -sf "$INSTRUCTIONS_REPO/scripts/hooks_probe.py"       ~/.ai-playbook/scripts/hooks_probe.py
ln -sf "$INSTRUCTIONS_REPO/scripts/hooks_log_summary.py" ~/.ai-playbook/scripts/hooks_log_summary.py
# Four lessons-recall adapter symlinks (absolute targets)
ln -sf "$INSTRUCTIONS_REPO/agents/hooks/lessons-recall/claude.sh" ~/.claude/hooks/lessons-recall.sh
ln -sf "$INSTRUCTIONS_REPO/agents/hooks/lessons-recall/codex.sh"  ~/.codex/hooks/lessons-recall.sh
ln -sf "$INSTRUCTIONS_REPO/agents/hooks/lessons-recall/cursor.sh" ~/.cursor/hooks/lessons-recall.sh
ln -sf "$INSTRUCTIONS_REPO/agents/hooks/lessons-recall/cursor-session-bridge.sh" ~/.cursor/hooks/cursor-session-bridge.sh
ln -sf "$INSTRUCTIONS_REPO/agents/hooks/lessons-recall/agy.sh"    ~/.gemini/antigravity-cli/hooks/lessons-recall.sh
```

After symlinks, register Cursor hooks in `~/.cursor/hooks.json` with the
bridge **first** in `sessionStart` (see the ordered example under **Cursor
(sessionStart one-shot)** above).

The cores + helper are SYMLINKED to `~/.ai-playbook/scripts/` (the new
single-source model; a deviation from the four existing copy-synced lessons
scripts `lessons_index.py`/`lessons_adopt.py`/`lessons_migrate.py`/
`lessons_corpus.py`, whose cleanup is out of scope).
