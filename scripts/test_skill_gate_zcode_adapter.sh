#!/usr/bin/env bash
# Contract tests for the ZCode skill-gate adapter (synthetic payloads, stubbed
# install). Hermetic: builds a temp HOME with stub session_channel.py and
# stub skill_gate.py, runs the adapter against synthetic ZCode PreToolUse
# payloads, and tears down with rm -rf. See plan
# docs/history/plans/2026-12-04-skill-gate-zcode-host-adapter.md Task 1.
#
# Usage: bash scripts/test_skill_gate_zcode_adapter.sh
# Exit 0 when every case passes; 1 otherwise (a missing adapter fails every
# case with a missing-adapter report, so a RED run is visible per case).
set -u

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ADAPTER="$SCRIPT_DIR/../agents/hooks/skill-gate/zcode.sh"

PASS=0
FAIL=0
FAILURES=""

report() { # report <case-name> <ok:0|1> <detail>
    if [ "$2" = "0" ]; then
        PASS=$((PASS + 1))
        printf 'PASS %s\n' "$1"
    else
        FAIL=$((FAIL + 1))
        FAILURES="$FAILURES $1"
        printf 'FAIL %s: %s\n' "$1" "$3"
    fi
}

require_adapter() { # require_adapter <case-name>; echoes 0 when present
    if [ ! -f "$ADAPTER" ]; then
        printf 'missing adapter: %s\n' "$ADAPTER" >&2
        echo 1
    else
        echo 0
    fi
}

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
HOME_STUB="$TMP/home"
mkdir -p "$HOME_STUB/.ai-playbook/scripts"

SID_RECORD="$TMP/sid_argv.jsonl"
CORE_RECORD="$TMP/core_argv.jsonl"

# Stub session_channel.py: explicit --session-id VALUE strips and derives;
# an explicit value empty after strip exits non-zero with empty stdout (the
# real helper exits 2; the stub uses 3 to stay distinct from it); no-arg
# derivation prints a fixed id.
cat > "$HOME_STUB/.ai-playbook/scripts/session_channel.py" <<'PYEOF'
import json
import os
import sys

args = sys.argv[1:]
rec = os.environ.get("STUB_SID_RECORD", "")
if rec:
    with open(rec, "a") as f:
        f.write(json.dumps(args) + "\n")
if os.environ.get("STUB_SID_MODE", "") == "fail":
    sys.exit(3)
if "--session-id" in args:
    i = args.index("--session-id")
    v = args[i + 1] if i + 1 < len(args) else ""
    if not v.strip():
        sys.exit(3)
    print("derived-" + v.strip())
else:
    print("fixedsessionid0001")
sys.exit(0)
PYEOF

# Stub skill_gate.py: records argv, prints the canned decision per
# STUB_DECISION (allow | block | empty), mimics the real core's usage-error
# shape (exit 2, empty stdout) on an empty target.
cat > "$HOME_STUB/.ai-playbook/scripts/skill_gate.py" <<'PYEOF'
import json
import os
import sys

args = sys.argv[1:]
rec = os.environ.get("STUB_CORE_RECORD", "")
if rec:
    with open(rec, "a") as f:
        f.write(json.dumps(args) + "\n")


def opt(name):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return None


target = opt("--target") or ""
if not target.strip():
    sys.exit(2)
mode = os.environ.get("STUB_DECISION", "allow")
if mode == "allow":
    print(json.dumps({"allow_tool": True}))
elif mode == "block":
    print(json.dumps({
        "allow_tool": False,
        "deny_reason": "Invoke the plans skill before authoring a plan file.",
    }))
elif mode == "empty":
    pass
sys.exit(0)
PYEOF

# run_adapter <stdin-payload> [extra env as KEY=VAL args]; sets OUT / CODE.
OUT=""
CODE=0
run_adapter() {
    local payload="$1"
    shift || true
    OUT="$(printf '%s' "$payload" | env -u ZCODE_SESSION_ID -u CLAUDE_SESSION_ID \
        HOME="$HOME_STUB" \
        STUB_SID_RECORD="$SID_RECORD" STUB_CORE_RECORD="$CORE_RECORD" \
        "$@" bash "$ADAPTER" 2>/dev/null)"
    CODE=$?
}

reset_records() {
    : > "$SID_RECORD"
    : > "$CORE_RECORD"
}

DENY='Invoke the plans skill before authoring a plan file.'
ENVELOPE="{\"decision\": \"block\", \"reason\": \"$DENY\"}"

# Case 1: gated plan write + core block decision -> exit 2, deny envelope on
# stdout, byte-exact.
c1="block-envelope"
if [ "$(require_adapter "$c1")" = "1" ]; then
    report "$c1" 1 "missing adapter"
else
    reset_records
    run_adapter "{\"tool_input\":{\"file_path\":\"$TMP/proj/docs/history/plans/x.md\"},\"cwd\":\"$TMP/proj\"}" STUB_DECISION=block
    if [ "$CODE" -eq 2 ] && [ "$OUT" = "$ENVELOPE" ]; then
        report "$c1" 0 ""
    else
        report "$c1" 1 "exit=$CODE stdout=$OUT"
    fi
fi

# Case 2: core allow decision -> exit 0, empty stdout.
c2="allow-silent"
if [ "$(require_adapter "$c2")" = "1" ]; then
    report "$c2" 1 "missing adapter"
else
    reset_records
    run_adapter "{\"tool_input\":{\"file_path\":\"$TMP/proj/docs/history/plans/x.md\"},\"cwd\":\"$TMP/proj\"}" STUB_DECISION=allow
    if [ "$CODE" -eq 0 ] && [ -z "$OUT" ]; then
        report "$c2" 0 ""
    else
        report "$c2" 1 "exit=$CODE stdout=$OUT"
    fi
fi

# Case 3: core stub prints nothing (unreadable decision) -> fail-open allow:
# exit 0, empty stdout.
c3="unreadable-decision-fail-open"
if [ "$(require_adapter "$c3")" = "1" ]; then
    report "$c3" 1 "missing adapter"
else
    reset_records
    run_adapter "{\"tool_input\":{\"file_path\":\"$TMP/proj/docs/history/plans/x.md\"},\"cwd\":\"$TMP/proj\"}" STUB_DECISION=empty
    if [ "$CODE" -eq 0 ] && [ -z "$OUT" ]; then
        report "$c3" 0 ""
    else
        report "$c3" 1 "exit=$CODE stdout=$OUT"
    fi
fi

# Case 4: empty payload cwd + absolute target -> the core stub received
# --cwd with the target's dirname (Cursor empty-cwd rule).
c4="empty-cwd-dirname"
if [ "$(require_adapter "$c4")" = "1" ]; then
    report "$c4" 1 "missing adapter"
else
    reset_records
    run_adapter '{"tool_input":{"file_path":"/abs/repo/docs/history/plans/x.md"}}' STUB_DECISION=allow
    want_cwd="/abs/repo/docs/history/plans"
    if grep -q -- '--cwd' "$CORE_RECORD" && grep -q -- "\"$want_cwd\"" "$CORE_RECORD"; then
        report "$c4" 0 ""
    else
        report "$c4" 1 "record=$(cat "$CORE_RECORD")"
    fi
fi

# Case 5: session id in the adapter environment -> helper stub invoked with
# --session-id <value> and the core call carried --session-id with the
# derived id.
c5="session-env-explicit-derivation"
if [ "$(require_adapter "$c5")" = "1" ]; then
    report "$c5" 1 "missing adapter"
else
    reset_records
    run_adapter "{\"tool_input\":{\"file_path\":\"$TMP/proj/docs/history/plans/x.md\"},\"cwd\":\"$TMP/proj\"}" \
        STUB_DECISION=allow ZCODE_SESSION_ID=zsess123
    if grep -q -- '--session-id' "$SID_RECORD" && grep -q 'zsess123' "$SID_RECORD" \
        && grep -q 'derived-zsess123' "$CORE_RECORD"; then
        report "$c5" 0 ""
    else
        report "$c5" 1 "sid=$(cat "$SID_RECORD") core=$(cat "$CORE_RECORD")"
    fi
fi

# Case 6: helper stub exits non-zero -> adapter aborts with exit exactly 1
# (never 2), empty stdout, and no core-stub call recorded.
c6="helper-failure-abort-1"
if [ "$(require_adapter "$c6")" = "1" ]; then
    report "$c6" 1 "missing adapter"
else
    reset_records
    run_adapter "{\"tool_input\":{\"file_path\":\"$TMP/proj/docs/history/plans/x.md\"},\"cwd\":\"$TMP/proj\"}" \
        STUB_DECISION=allow ZCODE_SESSION_ID=zsess123 STUB_SID_MODE=fail
    if [ "$CODE" -eq 1 ] && [ -z "$OUT" ] && [ ! -s "$CORE_RECORD" ]; then
        report "$c6" 0 ""
    else
        report "$c6" 1 "exit=$CODE stdout=$OUT core_called=$(test -s "$CORE_RECORD" && echo yes || echo no)"
    fi
fi

# Case 7: static shape - the adapter carries the literal helper invocation
# token and never shell-expands CLAUDE_CODE_SESSION_ID (doctor check 3 scan).
c7="static-shape-doctor-scan"
if [ "$(require_adapter "$c7")" = "1" ]; then
    report "$c7" 1 "missing adapter"
else
    token='python3 ~/.ai-playbook/scripts/session_channel.py'
    if grep -qF -- "$token" "$ADAPTER" \
        && ! grep -qE '\$\{?CLAUDE_CODE_SESSION_ID' "$ADAPTER"; then
        report "$c7" 0 ""
    else
        report "$c7" 1 "token or direct-read scan failed"
    fi
fi

# Case 8: payload with no file-path field (ApplyPatch alias shape) -> the
# core's usage-error exit is consumed by the fail-open path: exit 0, empty
# stdout.
c8="no-file-path-field"
if [ "$(require_adapter "$c8")" = "1" ]; then
    report "$c8" 1 "missing adapter"
else
    reset_records
    run_adapter '{"tool_input":{"content":"x"},"cwd":"/abs/repo"}' STUB_DECISION=allow
    if [ "$CODE" -eq 0 ] && [ -z "$OUT" ]; then
        report "$c8" 0 ""
    else
        report "$c8" 1 "exit=$CODE stdout=$OUT"
    fi
fi

# Case 9 (safety witness): helper present with empty-after-strip semantics
# (stub exits non-zero on an explicit whitespace-only value) -> the adapter
# aborts fail-loud before the core consult: exit exactly 1, empty stdout, no
# core-stub call.
c9="empty-after-strip-witness"
if [ "$(require_adapter "$c9")" = "1" ]; then
    report "$c9" 1 "missing adapter"
else
    reset_records
    run_adapter "{\"tool_input\":{\"file_path\":\"$TMP/proj/docs/history/plans/x.md\"},\"cwd\":\"$TMP/proj\"}" \
        STUB_DECISION=allow ZCODE_SESSION_ID="   "
    if [ "$CODE" -eq 1 ] && [ -z "$OUT" ] && [ ! -s "$CORE_RECORD" ]; then
        report "$c9" 0 ""
    else
        report "$c9" 1 "exit=$CODE stdout=$OUT core_called=$(test -s "$CORE_RECORD" && echo yes || echo no)"
    fi
fi

# Case 10: the CLAUDE_SESSION_ID fallback candidate also drives the explicit
# derivation (both candidates tolerated, like the two path field names).
c10="claude-session-id-fallback"
if [ "$(require_adapter "$c10")" = "1" ]; then
    report "$c10" 1 "missing adapter"
else
    reset_records
    run_adapter "{\"tool_input\":{\"file_path\":\"$TMP/proj/docs/history/plans/x.md\"},\"cwd\":\"$TMP/proj\"}" \
        STUB_DECISION=allow CLAUDE_SESSION_ID=csess456
    if grep -q 'csess456' "$SID_RECORD" && grep -q 'derived-csess456' "$CORE_RECORD"; then
        report "$c10" 0 ""
    else
        report "$c10" 1 "sid=$(cat "$SID_RECORD") core=$(cat "$CORE_RECORD")"
    fi
fi

# Case 11 (live-host witness, 2026-12-05): the adapter ships executable. The
# host executes the registered path directly; a non-executable file fails the
# spawn (EACCES) and the host fail-opens, silently disabling the gate. The
# hermetic cases above invoke the adapter via bash and cannot see the mode.
c11="adapter-ships-executable"
if [ ! -f "$ADAPTER" ]; then
    report "$c11" 1 "missing adapter"
elif [ -x "$ADAPTER" ]; then
    report "$c11" 0 ""
else
    report "$c11" 1 "adapter is not executable: $ADAPTER"
fi

printf '\n%d passed, %d failed\n' "$PASS" "$FAIL"
if [ "$FAIL" -gt 0 ]; then
    printf 'failed cases:%s\n' "$FAILURES"
    exit 1
fi
exit 0
