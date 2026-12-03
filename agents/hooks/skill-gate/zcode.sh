#!/usr/bin/env bash
# ZCode PreToolUse adapter for skill-gate.
#
# Gates Write/Edit on gated plan files. Reads the ZCode hook JSON payload on
# stdin, extracts the write target from `.tool_input.file_path` (tolerating
# `.tool_input.path`) and the workspace `cwd` with python3 (NOT jq; see the
# deployment README's jq-free section; python3 is already required by the core
# and is the single robust extraction path), pipes them to the agent-agnostic
# core, and translates the core's allow/block decision into the ZCode
# PreToolUse contract.
#
# PINNED CONTRACT (matches the wired ~/.ai-playbook/hooks/budget-guard/zcode.sh
# precedent and the official hook contract):
#   - exit 0 with EMPTY stdout = allow (a pass is silent).
#   - exit 2 = BLOCK, with the deny envelope on stdout:
#     {"decision": "block", "reason": <text>}
#   - other non-zero = non-blocking error (avoid; fail-open is core-side).
# The block reason EXACT text is
#   "Invoke the plans skill before authoring a plan file."
# (emitted by the core as `deny_reason`; this adapter wraps it in the deny
# envelope via json.dumps dict construction, never f-string/concatenation, and
# writes the envelope to STDOUT on block).
#
# Core contract: the core ALWAYS exits 0 and emits one JSON line on stdout -
#   {"allow_tool": true}                       on allow
#   {"allow_tool": false, "deny_reason": ...}  on block
# An unreadable or empty core output is consumed as allow (fail-open is the
# core's contract; the adapter cannot prove a block from nothing). A payload
# with no file-path field consults the core with an empty target; the core
# exits 2 with a usage line and empty stdout, and that empty output is
# consumed by the same fail-open path.
#
# Session model (shared helper subprocess): the session id is derived VERBATIM as
#   SID="$(python3 ~/.ai-playbook/scripts/session_channel.py)"
# (shared helper contract, owned by agents/hooks/skill-gate/README.md,
# "Session channel derivation"). ZCode session identity lives in runtime
# context rather than the hook subprocess environment, so empty is the
# documented steady state on this runtime (README empty-SID steady-state rule)
# and NO alarm is emitted. When the hook environment nonetheless carries a
# session id (candidate variables ZCODE_SESSION_ID, CLAUDE_SESSION_ID; Task 4's
# payload probe names the live one), the adapter derives with the helper's
# explicit input and the README marker recipe's fail-loud abort form: the
# derivation runs as its own command and a non-zero helper exit aborts with
# exit 1 (NEVER 2: ZCode reserves exit 2 for a deliberate block, so an abort
# as exit 2 would fail closed on every gated write). When no session variable
# is set, the adapter runs the no-argument derivation and OMITS --session-id
# (the core keys `no-session` with the FULL window).
set -u

SESSION_CHANNEL="$HOME/.ai-playbook/scripts/session_channel.py"
CORE="$HOME/.ai-playbook/scripts/skill_gate.py"

# Read the entire stdin payload.
payload="$(cat)"

# Extract .tool_input path and cwd with python3 (NOT jq).
# Python prints two lines (target, then cwd). Bash `read` is one line per call.
{
  read -r target
  read -r cwd
} <<EOF
$(printf '%s' "$payload" | python3 -c 'import json,sys
try:
    obj = json.loads(sys.stdin.read() or "{}")
except Exception:
    obj = {}
ti = obj.get("tool_input")
if not isinstance(ti, dict):
    ti = {}
v = ti.get("file_path")
if not isinstance(v, str):
    v = ti.get("path")
cwd = obj.get("cwd")
# Empty payload cwd must not fall through to the hook process cwd (e.g. the
# desktop client cwd): that keys gated markers to the wrong project. Prefer
# the write-target parent.
if not (isinstance(cwd, str) and cwd.strip()) and isinstance(v, str) and v.startswith("/"):
    import os as _os
    cwd = _os.path.dirname(v)
sys.stdout.write((v if isinstance(v, str) else "") + "\n")
sys.stdout.write((cwd if isinstance(cwd, str) else "") + "\n")
')
EOF

# Session derivation. Explicit runtime session id first (README marker recipe
# fail-loud form: the derivation runs as its own command, the abort sits
# OUTSIDE the capture substitution, exit 1 never 2, never chained with `;`).
sid_raw="${ZCODE_SESSION_ID:-}"
if [ -z "$sid_raw" ]; then
    sid_raw="${CLAUDE_SESSION_ID:-}"
fi

if [ -n "$sid_raw" ]; then
    SID="$(python3 ~/.ai-playbook/scripts/session_channel.py --session-id "$sid_raw")" || {
        printf 'session derivation failed; refusing to consult the gate\n' >&2
        exit 1
    }
    session_args=(--session-id "$SID")
else
    SID="$(python3 "$SESSION_CHANNEL")"
    session_args=()
fi

# Build cwd args when the hook payload carries a workspace directory.
cwd_args=()
if [ -n "$cwd" ]; then
    cwd_args=(--cwd "$cwd")
fi

main() {
    # Consult the core. Capture stdout (the decision JSON). Discard core stderr
    # (the core's loud fail-open warnings land in hooks.log via the shared
    # _append_hooks_log_line helper, the documented observability sink; the
    # adapter does NOT forward core stderr to avoid leaking benign python noise
    # into the user's transcript). The core ALWAYS exits 0; a non-zero here is
    # an environment failure (e.g. python3 missing) - on failure core_out is
    # empty and the decision parser below treats an unreadable decision as
    # allow (fail-open is the core's job; a missing interpreter is outside the
    # gate's contract).
    # NOTE: `${arr[@]+"${arr[@]}"}` is the bash-3.2-safe empty-array expansion
    # under `set -u` (bare `"${arr[@]}"` errors on an empty array in macOS bash).
    core_out="$(python3 "$CORE" --target "$target" ${cwd_args[@]+"${cwd_args[@]}"} ${session_args[@]+"${session_args[@]}"} 2>/dev/null)" || core_out=""

    # Translate the core decision into the ZCode PreToolUse contract.
    # Build the deny envelope ONLY via json.dumps dict construction.
    #   allow -> exit 0, empty stdout.
    #   block -> deny envelope on stdout, exit 2.
    #   unreadable/empty -> allow (exit 0, empty stdout).
    printf '%s' "$core_out" | python3 -c 'import json,sys
raw = sys.stdin.read()
try:
    obj = json.loads(raw) if raw.strip() else {}
except Exception:
    # Unreadable core output: cannot prove a block, so allow (fail-open is
    # the core'\''s job; an unreadable decision is outside the gate'\''s contract).
    obj = {"allow_tool": True}
allow = bool(obj.get("allow_tool", True))
if allow:
    sys.exit(0)
deny = obj.get("deny_reason", "")
deny = deny if isinstance(deny, str) else str(deny)
# Deny envelope via dict construction, never f-string.
sys.stdout.write(json.dumps({"decision": "block", "reason": deny}))
sys.exit(2)
'
}

main
