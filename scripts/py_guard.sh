#!/usr/bin/env bash
# py_guard.sh — run a command under a hard memory ceiling for its whole process group.
#
# Why: agent-initiated Python has no memory ceiling. The 2026-11-21 incident
# (backlog row docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md)
# had one pytest helper read the ~7.5GB runtime session store twice per run;
# the multi-GB process plus its timeout-retry loop forced the operator to kill
# the fleet. AGENTS.md (Testing Guidelines + Runtime Safety) mandates this
# wrapper for agent-initiated Python: suites, single scripts, and heredocs.
#
# Usage:
#   scripts/py_guard.sh [--cap-mib N] [--max-spawns N] [--operator-ack] -- command [args...]
#
# Mechanics: the command runs in a fresh process group (setpgid via a python3
# exec shim); the group's summed RSS is polled every second. At the cap (>=)
# the group is SIGKILLed, one JSON incident line is appended to
# .ai-playbook/memory-guard/incidents.jsonl (cwd-relative; gitignored in this
# repository — in a foreign cwd the file still lands cwd-relative, so treat it
# as local residue and never commit it; the command field is truncated to 200
# chars and can carry argv fragments), and the wrapper exits 137 naming the
# breach. Concurrent-pid overflow (spawn storm) kills the group the same way.
# On normal completion the child's exit code is propagated verbatim; crossing
# 80 percent of the cap without breach prints one advisory warning line.
# Detection is bounded by the poll interval: a spike that crosses the cap and
# retreats between polls can be missed. Signals: SIGTERM reaching the wrapper
# kills the group in every launch context; SIGHUP does too, except in launchers
# that ignore it on entry (a nohup exec starts with SIGHUP ignored, so a
# nohup-launched wrapper cannot trap it); INT is foreground-effective only: a
# backgrounded wrapper (an agent shell call or a spawned process sent to the
# background) inherits SIGINT ignored, bash cannot trap it, and the wrapper
# survives an INT entirely (no orphan: the hazard needs the wrapper dead); a
# bare SIGKILL of the wrapper alone is untrappable and leaves the group running
# unguarded, acknowledged residual (the alternative, no setpgid, would aim the
# group kill at the wrapper's own ancestors). Scope: Python is the mandated
# target; other interpreters are out
# of scope by design (extension deferred past the 2027-02-21 review).
#
# Cap policy: default 1024 MiB. A higher cap requires BOTH the --operator-ack
# flag and the operator-owned ack file (default
# ~/.ai-playbook/memory-guard-acks.json, JSON key max_cap_mib >= requested
# cap; override the path with AI_PLAYBOOK_GUARD_ACK_FILE) and is hard-capped
# at 4096 MiB even with the ack. The ack file is operator-maintained outside
# the repository; agents never edit it. AI_PLAYBOOK_GUARD_ACK_FILE is a test
# affordance; the ack gate is behavioral (operator trust of the invoking
# session), not adversarial-resistant.
# Per-poll debug trace: AI_PLAYBOOK_GUARD_DEBUG=1.
# Cross-project twin: ~/.ai-playbook/scripts/py_guard.sh is a symlink to this
# file serving non-repo sessions (user-level AGENTS.md mandate); keep the
# symlink target valid when moving or renaming this file.
#
# Admission: the backlog row above; rare catch; false positives bounded by the ack path; review 2027-02-21.

set -u

DEFAULT_CAP_MIB=1024
HARD_CEILING_MIB=4096
CAP_MIB="$DEFAULT_CAP_MIB"
MAX_SPAWNS=128
OPERATOR_ACK=0
POLL_SECONDS=1

usage_refuse() {
	echo "py_guard: $1" >&2
	exit 2
}

CMD=()
while [ $# -gt 0 ]; do
	case "$1" in
	--cap-mib)
		[ $# -ge 2 ] || usage_refuse "--cap-mib needs a value"
		CAP_MIB="$2"
		shift 2
		;;
	--max-spawns)
		[ $# -ge 2 ] || usage_refuse "--max-spawns needs a value"
		MAX_SPAWNS="$2"
		shift 2
		;;
	--operator-ack)
		OPERATOR_ACK=1
		shift
		;;
	--)
		shift
		CMD=("$@")
		break
		;;
	-*)
		usage_refuse "unknown option $1"
		;;
	*)
		CMD=("$@")
		break
		;;
	esac
done
[ "${#CMD[@]}" -gt 0 ] || usage_refuse "no command given (usage: py_guard.sh [options] -- command [args...])"

case "$CAP_MIB" in
'' | *[!0-9]*) usage_refuse "--cap-mib must be a positive integer" ;;
esac
[ "$CAP_MIB" -ge 1 ] || usage_refuse "--cap-mib must be >= 1"
case "$MAX_SPAWNS" in
'' | *[!0-9]*) usage_refuse "--max-spawns must be a positive integer" ;;
esac
[ "$MAX_SPAWNS" -ge 1 ] || usage_refuse "--max-spawns must be >= 1"

if [ "$CAP_MIB" -gt "$HARD_CEILING_MIB" ]; then
	usage_refuse "cap ${CAP_MIB} MiB exceeds the hard ceiling ${HARD_CEILING_MIB} MiB; no ack grants beyond it"
fi

if [ "$CAP_MIB" -gt "$DEFAULT_CAP_MIB" ]; then
	if [ "$OPERATOR_ACK" -ne 1 ]; then
		usage_refuse "cap ${CAP_MIB} MiB is above the ${DEFAULT_CAP_MIB} MiB default and requires explicit operator acceptance (--operator-ack plus the operator-owned ack file)"
	fi
	ACK_FILE="${AI_PLAYBOOK_GUARD_ACK_FILE:-$HOME/.ai-playbook/memory-guard-acks.json}"
	ACK_MAX=$(python3 -I -c 'import json,sys
try:
    print(json.load(open(sys.argv[1])).get("max_cap_mib", 0))
except Exception:
    print(0)' "$ACK_FILE" 2>/dev/null)
	case "$ACK_MAX" in
	'' | *[!0-9]*) ACK_MAX=0 ;;
	esac
	if [ "$ACK_MAX" -lt "$CAP_MIB" ]; then
		usage_refuse "operator ack file $ACK_FILE does not grant cap ${CAP_MIB} MiB (max_cap_mib=${ACK_MAX:-absent}); the operator must edit it explicitly"
	fi
	echo "py_guard: operator-acknowledged cap ${CAP_MIB} MiB (ack: $ACK_FILE)" >&2
fi

CAP_KB=$((CAP_MIB * 1024))
WARN_KB=$((CAP_KB * 4 / 5))

# Launch in a fresh process group so the group kill can never reach this
# wrapper's own ancestors. <&0 hands the caller's stdin on (a plain `&` job
# reads /dev/null); a tty stays detached, since a re-grouped tty reader stops.
[ -t 0 ] && exec </dev/null
python3 -I -c 'import os, sys
os.setpgid(0, 0)
os.execvp(sys.argv[1], sys.argv[1:])' "${CMD[@]}" <&0 &
child=$!

# The child left this wrapper's group by design, so any INT/TERM/HUP that
# reaches the wrapper must also reach the group — otherwise a killed wrapper
# leaves the group running with no ceiling at all (worse than pre-guard).
# A bare SIGKILL of the wrapper is untrappable; that residual is acknowledged
# in the header. The EXIT trap is the safety net for every other exit path.
trap 'kill -9 -"$child" 2>/dev/null; exit 130' INT
trap 'kill -9 -"$child" 2>/dev/null; exit 143' TERM HUP
trap 'kill -9 -"$child" 2>/dev/null' EXIT

# Wait for setpgid to take effect (pgid == child pid) or the child to exit.
i=0
while [ "$i" -lt 100 ]; do
	if ! kill -0 "$child" 2>/dev/null; then
		break
	fi
	CHILD_PGID=$(ps -o pgid= -p "$child" 2>/dev/null | tr -d ' ')
	if [ "$CHILD_PGID" = "$child" ]; then
		break
	fi
	sleep 0.02
	i=$((i + 1))
done

# Fail closed: a child that is alive but never confirmed into its own group
# would poll as an empty group (no RSS accounting, the breach kill would
# target a nonexistent pgid) — i.e. an unguarded run. Refuse instead.
if kill -0 "$child" 2>/dev/null && [ "${CHILD_PGID:-}" != "$child" ]; then
	kill -9 "$child" 2>/dev/null
	usage_refuse "could not confirm a fresh process group for the child; refusing to run unguarded"
fi

record_incident() {
	# $1 breach class, $2 observed peak KB, $3 concurrent pids at breach,
	# $4 stragglers surviving the bounded reap (0 normally). Returns nonzero
	# when the record could not be written, so the caller reports the missing
	# audit trail instead of claiming it.
	local dir=".ai-playbook/memory-guard"
	mkdir -p "$dir" 2>/dev/null || return 1
	PY_GUARD_CMD="${CMD[*]}" PY_GUARD_CAP="$CAP_MIB" PY_GUARD_CLASS="$1" \
		PY_GUARD_PEAK="$2" PY_GUARD_PIDS="$3" PY_GUARD_STRAGGLERS="${4:-0}" \
		python3 -I - "$dir/incidents.jsonl" <<'PY' 2>/dev/null || return 1
import json, os, sys, time
entry = {
    "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    "breach": os.environ["PY_GUARD_CLASS"],
    "cap_mib": int(os.environ["PY_GUARD_CAP"]),
    "observed_peak_kb": int(os.environ["PY_GUARD_PEAK"]),
    "concurrent_pids": int(os.environ["PY_GUARD_PIDS"]),
    "command": os.environ.get("PY_GUARD_CMD", "")[:200],
}
stragglers = int(os.environ.get("PY_GUARD_STRAGGLERS", "0"))
if stragglers > 0:
    entry["stragglers_survived"] = stragglers
with open(sys.argv[1], "a") as fh:
    fh.write(json.dumps(entry) + "\n")
PY
}

peak_kb=0
pids_at_breach=0
breach_class=""
total_kb=0
warned_degraded=0

while :; do
	if ! kill -0 "$child" 2>/dev/null; then
		break
	fi
	pids=$(pgrep -g "$child" 2>/dev/null)
	n=0
	[ -n "$pids" ] && n=$(printf '%s\n' $pids | grep -c .)
	if [ "${AI_PLAYBOOK_GUARD_DEBUG:-0}" = "1" ]; then
		echo "py_guard[debug]: poll n=$n peak_kb=$peak_kb" >&2
	fi
	# The group was confirmed at launch, so an empty member list while the
	# child still lives means pgrep itself failed: supervision degrades to a
	# liveness-only pass-through. Warn once; never fail open silently.
	if [ -z "$pids" ] && kill -0 "$child" 2>/dev/null && [ "$warned_degraded" -eq 0 ]; then
		echo "py_guard: warning - no group members visible while the child lives; memory supervision degraded" >&2
		warned_degraded=1
	fi
	if [ -n "$pids" ]; then
		plist=$(printf '%s\n' $pids | paste -sd, -)
		total_kb=$(ps -o rss= -p "$plist" 2>/dev/null | awk '{s += $1} END {print s + 0}')
		[ "$total_kb" -gt "$peak_kb" ] && peak_kb="$total_kb"
	else
		total_kb=0
	fi
	# RSS is sampled before the storm break so a spawn-storm incident carries
	# the breach-moment RSS, not a stale peak from an earlier poll.
	if [ "$n" -gt "$MAX_SPAWNS" ]; then
		breach_class="spawn-storm"
		pids_at_breach="$n"
		break
	fi
	if [ "$total_kb" -ge "$CAP_KB" ]; then
		breach_class="memory-cap"
		pids_at_breach="$n"
		break
	fi
	sleep "$POLL_SECONDS"
done

if [ -n "$breach_class" ]; then
	kill -9 -"$child" 2>/dev/null
	# Reap stragglers: a process forked between the kernel's group-member
	# enumeration and the leader's death never receives the group signal and
	# survives as a PPID-1 orphan holding inherited pipes (witnessed 2026-11-21:
	# orphaned sleeps kept the caller's captured stdout open past the guard's
	# own exit). Loop until the group is empty, bounded.
	t=0
	while [ "$t" -lt 40 ]; do
		stragglers=$(pgrep -g "$child" 2>/dev/null)
		[ -z "$stragglers" ] && break
		printf '%s\n' $stragglers | xargs kill -9 2>/dev/null
		sleep 0.05
		t=$((t + 1))
	done
	survivors=$(pgrep -g "$child" 2>/dev/null | grep -c .)
	if [ "$survivors" -gt 0 ]; then
		echo "py_guard: warning - ${survivors} straggler(s) survived the bounded reap" >&2
	fi
	if record_incident "$breach_class" "$peak_kb" "$pids_at_breach" "$survivors"; then
		inc_note="incident recorded to .ai-playbook/memory-guard/incidents.jsonl"
	else
		inc_note="incident could NOT be recorded (cwd not writable)"
	fi
	if [ "$breach_class" = "memory-cap" ]; then
		echo "py_guard: MEMORY CAP BREACHED - group killed (cap ${CAP_MIB} MiB, observed peak $((peak_kb / 1024)) MiB, pids ${pids_at_breach}); ${inc_note}; raising the cap requires explicit operator acceptance (see AGENTS.md Runtime Safety)" >&2
	else
		echo "py_guard: SPAWN STORM BREACHED - group killed (${pids_at_breach} concurrent pids > max ${MAX_SPAWNS}); ${inc_note}" >&2
	fi
	wait "$child" 2>/dev/null
	exit 137
fi

wait "$child" 2>/dev/null
rc=$?
if [ "$peak_kb" -gt "$WARN_KB" ]; then
	echo "py_guard: advisory - command peaked at $((peak_kb / 1024)) MiB, over 80 percent of the ${CAP_MIB} MiB cap (no breach)" >&2
fi
exit "$rc"
