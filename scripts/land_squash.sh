#!/usr/bin/env bash
# land_squash.sh: land a task branch on the base branch with rebase, test, fast-forward.
#
#   land_squash.sh land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main] [--operator-ack] [--preserve-commits] [--archive-no-note <plan-path>]
#
# Outside the lock: squash the branch to one commit (in its own worktree), or
# preserve its commits when explicitly requested, rebase it onto the base, run
# the test command. Inside the merge lock (done-lock.sh
# merge-*, held only for the merge): the primary checkout must be on the base
# branch, then `git merge --ff-only` updates ref, index, and tree together.
# If the rebase conflicts, the base moved, or the merge refuses: release the
# lock, rebase and test again, retry ONCE, then stop. Never forces. A failing
# test or a primary on the wrong branch stops at once. The branch is always kept.
#
# Load flap: the test command's exit code decides retry or stop (on exit 76 the runner's final
# summary line is also read for the hang stop below). Exit 76 is a
# load flap (no real failure, the machine was too busy): wait a random
# 0..min(240, base * 2^n) seconds (n = 1, 2, 3), print `load flap: retry <n>/3 in
# <s>s`, and run the test command again; after 3 retries, or when a flap ends after the 45 minute
# landing deadline (no new retry starts then; a run in progress is not cut short), stop with `load flap after <n> retries`. Exit 75 stops with
# `gate busy` and no retry. Any other non-zero code stops as a test failure. The
# retry counter and the deadline belong to one call and span both rebase attempts.
#
# Hang stop: the test command's output is also copied to a private side file (mktemp, removed
# by cleanup, truncated at each run; the exit status comes from PIPESTATUS, and the output and
# its order are unchanged). On exit 76 only, the final non-empty line must be a JSON object with
# the runner's keys (`status`, `report`, `suite_count`) and a `timed_out` list of strings: the
# suites the runner stopped on their own time limit. When that list shares a suite with the list
# of the run just before it, the landing stops at once with `hanging test suspected: <suites>
# (timed out on 2 runs in a row); ...` (exit 1, branch kept, no further retry or wait), so the
# calling session can analyze the test. Only one previous list is kept; it is replaced on every
# exit-76 run and cleared on a pass and at the start of each rebase attempt. Fail open: when
# the line is missing or unusable, or mktemp failed, the hang check is skipped and today's
# retries run; with a capture in place the landing then prints `land_squash: note: no usable
# summary line after exit 76; hang check skipped`.
#
# Lean check (the root-cause skill): after the tests and before the lock, every
# top-level plan the squash adds, changes, deletes or renames is judged by
# `cause_check.py lean-check` against the real diff. A plan that says
# `Resolution: lean` and breaks its claim stops the landing with
# `needs-operator: lean-check <plan> <measure>` (exit 1, branch kept). A
# lean-check tool error, or a missing cause_check.py beside this script, is a
# usage error (exit 3). Neither refusal enters the rebase retry. With the
# opt-in `--operator-ack` flag the lean-check call receives the flag too and
# may consume an operator-approved small net growth recorded in the
# operator-owned ack file (~/.ai-playbook/lean-check-acks.json; the operator
# writes and maintains it, agents never edit it; see `scripts/cause_check.py`
# for the entry key, schema, hard ceiling, non-yielding measures, and
# fail-closed rules). Under `--operator-ack`, on a passing check the
# `lean-check: ` lines (the pinned consumption line, a skip note) are printed
# once, only after the merge commits; never cause_check's own contract OUTCOME
# line. This script writes no files.
#
# Archive gate: after the lean check, each plan the squash archives (a top-level
# plan renamed into plans/completed/, or a single-file plan added there) is looked
# up for an execution note (`*-plan-review-<slug>-exec-r<N>.md`) in the reviews
# home of the branch checkout and of the primary. A plan with no note stops the
# landing before the merge; the branch is kept (blocking since the operator's
# answer of 2026-12-18 in docs/history/questions/). The operator can waive the stop for one
# plan on one landing with `--archive-no-note <plan-path>` (repeatable); the waived plan then gets
# a warning line instead. The archive-check runs on
# that plan too, and its findings (each archive-check problem, an archive-check
# that could not run, or no resolvable reviews home) print once, after the merge commits or
# before a note stop, as `land_squash: warning: ...` lines. Those warnings stay warning-only
# (review 2027-03-17) and never change an exit code. Fail-open by design: when no reviews
# home resolves (no facts file, or no reviews_dir), no execution note can exist to find, so the
# plan gets a warning line instead of a stop.
#
# Exit codes (scripts/OUTCOME_CONTRACT.md): 0 landed, 1 stopped (report the branch),
# 3 usage error. Env: LAND_SQUASH_LOCK_WAIT_SECS (default 300);
# LAND_SQUASH_SLEEP_CMD (default sleep) and LAND_SQUASH_RETRY_BASE (default 30)
# for the load-flap wait; LAND_SQUASH_DEADLINE_SECS (default 2700).
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOCK="$SCRIPT_DIR/done-lock.sh"

outcome() { echo "OUTCOME: $1"; }
usage_error() { echo "land_squash: $*" >&2; outcome tool_error; exit 3; }
stop() { echo "land_squash: stopped: $*; branch '$BRANCH' is kept for the operator"; outcome fail; exit 1; }

# Names the holder of an off-base primary: branch, tip, and how long ago the
# newest primary HEAD reflog checkout entry arrived at it (timed by that
# entry's own arrival timestamp, never by the tip commit's committer date).
# Each slot falls back to its unknown form; an unknown holder branch also
# yields an unknown age, because there is no holder to match.
holder_facts() {
  local branch tip age_epoch selector subject age age_min sel_re
  branch="$(git -C "$PRIMARY" symbolic-ref -q HEAD 2>/dev/null | sed 's|^refs/heads/||')"
  [[ -n "$branch" ]] || branch="branch unknown"
  tip="$(git -C "$PRIMARY" rev-parse --short HEAD 2>/dev/null)"
  [[ -n "$tip" ]] || tip="tip unknown"
  age="age unknown"
  age_epoch=""
  sel_re='^HEAD@\{([0-9]+)\}$'
  if [[ "$branch" != "branch unknown" ]]; then
    while IFS=$'\t' read -r selector subject; do
      [[ -n "$selector" ]] || continue
      case "$subject" in
        "checkout: moving from "*" to $branch")
          if [[ "$selector" =~ $sel_re ]]; then
            age_epoch="${BASH_REMATCH[1]}"
            break
          fi ;;
      esac
    done < <(git -C "$PRIMARY" reflog --format='%gd%x09%gs' HEAD --date=unix 2>/dev/null)
    if [[ -n "$age_epoch" ]]; then
      age_min=$(( $(date +%s) - age_epoch ))
      age_min=$(( age_min / 60 ))
      [[ "$age_min" -lt 0 ]] && age_min=0
      age="off base for ${age_min}m"
    fi
  fi
  HOLDER_FACTS="(holder $branch at $tip, $age)"
}

[[ "${1:-}" == "land" ]] || usage_error "usage: land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main] [--operator-ack] [--preserve-commits] [--archive-no-note <plan-path>]"
shift
BRANCH="${1:-}"; [[ -n "$BRANCH" ]] || usage_error "missing task branch"
shift
TEST_CMD=""; PRIMARY=""; BASE="main"; ACK_FLAG=""; PRESERVE_COMMITS=0; WAIVED_PLANS=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --test-cmd) TEST_CMD="${2:-}"; shift 2 ;;
    --primary) PRIMARY="${2:-}"; shift 2 ;;
    --base) BASE="${2:-}"; shift 2 ;;
    --operator-ack) ACK_FLAG="--operator-ack"; shift ;;
    --preserve-commits) PRESERVE_COMMITS=1; shift ;;
    --archive-no-note) [[ -n "${2:-}" ]] || usage_error "--archive-no-note needs a plan path"; WAIVED_PLANS+="$2"$'\n'; shift 2 ;;
    *) usage_error "unknown argument: $1" ;;
  esac
done
[[ -n "$TEST_CMD" ]] || usage_error "--test-cmd is required"
[[ "$BRANCH" != "$BASE" ]] || usage_error "task branch equals the base branch"
[[ -n "$PRIMARY" ]] || PRIMARY="$(git worktree list --porcelain | sed -n '1s/^worktree //p')"
[[ -d "$PRIMARY" ]] || usage_error "primary checkout not found"
git -C "$PRIMARY" rev-parse --verify -q "refs/heads/$BRANCH" >/dev/null || usage_error "no branch $BRANCH"

# The branch's own worktree (a temporary one when none exists).
WT="$(git -C "$PRIMARY" worktree list --porcelain | awk -v b="refs/heads/$BRANCH" '/^worktree /{w=substr($0,10)} $0=="branch " b{print w}')"
TMP_WT=""
if [[ -z "$WT" ]]; then
  TMP_WT="$(mktemp -d)"; WT="$TMP_WT/wt"
  git -C "$PRIMARY" worktree add -q "$WT" "$BRANCH" || usage_error "cannot create a worktree for $BRANCH"
fi
[[ -z "$(git -C "$WT" status --porcelain --untracked-files=no)" ]] || stop "worktree has uncommitted changes"
LOCK_ENV=""
cleanup() {
  [[ -z "$LOCK_ENV" ]] || release_lock
  [[ -z "$TMP_WT" ]] || { git -C "$PRIMARY" worktree remove --force "$WT" 2>/dev/null; rm -rf "$TMP_WT"; }
  [[ -z "${SIDE:-}" ]] || rm -f "$SIDE"
}
trap cleanup EXIT

release_lock() {
  (cd "$PRIMARY" && eval "$LOCK_ENV" && bash "$LOCK" merge-release >/dev/null 2>&1)
  LOCK_ENV=""
}

# Squash to one commit, then rebase onto the base. 0 ok, 1 rebase conflict.
prepare() {
  local fork count msg
  fork="$(git -C "$WT" merge-base "$BASE" "$BRANCH")" || stop "no merge base with $BASE"; count="$(git -C "$WT" rev-list --count "$fork..$BRANCH")"
  if [[ "$PRESERVE_COMMITS" -eq 1 && "$count" -ne 2 ]]; then
    stop "--preserve-commits requires exactly two branch commits (found $count)"
  fi
  if [[ "$PRESERVE_COMMITS" -eq 1 && "$fork" != "$(git -C "$WT" rev-parse "$BASE")" ]]; then
    stop "--preserve-commits refuses a moved base because rebasing would rewrite the pinned witness SHA"
  fi
  if [[ "$PRESERVE_COMMITS" -eq 0 ]]; then
    msg="$(git -C "$WT" log --format=%s "$fork..$BRANCH" | awk 'NF && !/^wip:/ { print; found=1; exit } END { if (!found) exit 1 }')" || { [[ "$BRANCH" == */* ]] && msg="${BRANCH%%/*}: ${BRANCH#*/}" || msg="land: $BRANCH"; }
    if [[ "$count" -gt 1 ]]; then git -C "$WT" reset -q --soft "$fork" && git -C "$WT" commit -q -m "$msg" || stop "squash failed"; elif [[ "$(git -C "$WT" log --format=%s -1 "$BRANCH")" != "$msg" ]]; then git -C "$WT" commit -q --amend -m "$msg" || stop "subject normalization failed"; fi
  fi
  if [[ "$PRESERVE_COMMITS" -eq 1 ]]; then
    return 0
  fi
  if ! git -C "$WT" rebase -q "$BASE" >/dev/null 2>&1; then
    git -C "$WT" rebase --abort >/dev/null 2>&1
    return 1
  fi
}

# Merge under the lock. 0 landed, 1 retryable (base moved or merge refused).
merge_locked() {
  local out
  out="$(cd "$PRIMARY" && MERGE_LOCK_HOLDER_PID="$$" bash "$LOCK" merge-wait-acquire \
    --label land-squash --max-wait "${LAND_SQUASH_LOCK_WAIT_SECS:-300}" 2>/dev/null)" \
    || stop "merge lock not acquired"
  LOCK_ENV="$out"
  local rc=0
  if [[ "$(git -C "$PRIMARY" symbolic-ref -q HEAD)" != "refs/heads/$BASE" ]]; then
    holder_facts
    release_lock; stop "primary checkout is not on $BASE ${HOLDER_FACTS}"
  fi
  if ! git -C "$PRIMARY" merge --ff-only -q "$BRANCH" >/dev/null 2>&1; then
    rc=1
    if [[ -n "$(git -C "$PRIMARY" status --porcelain --untracked-files=no)" ]]; then
      release_lock; stop "primary checkout has uncommitted changes"
    fi
  fi
  release_lock
  return "$rc"
}

# Sets PLANS to the top-level plans changed between $1 and $2, one path per line: the base-side path, plus the
# head-side path of a plan that was renamed out of an archive folder (a reactivated plan).
# A failing listing stops the landing: no plan list must never read as "no plan changed".
# Also sets ARCHIVES to the archive-move head-side paths, one per line.
changed_plans() {
  local listing status p1 p2 top='^docs/history/plans/([^/]+\.md|[^/]+/PLAN\.md)$'
  local live_md='^docs/history/plans/[^/]+\.md$' done_md='^docs/history/plans/completed/[^/]+\.md$'
  listing="$(git -C "$WT" diff --name-status -M -z "$1" "$2" -- docs/history/plans/ | tr '\0' '\n')" \
    || stop "cannot list the plan changes"
  PLANS=""
  ARCHIVES=""
  while IFS= read -r status; do
    IFS= read -r p1
    p2=""
    case "$status" in R*|C*) IFS= read -r p2 ;; esac
    # Archive moves (head-side path): a top-level plan renamed into completed/, or a file added there.
    case "$status" in
      R*) if [[ "$p1" =~ $live_md && "$p2" =~ $done_md ]]; then ARCHIVES+="$p2"$'\n'; fi ;;
      A*) if [[ "$p1" =~ $done_md ]]; then ARCHIVES+="$p1"$'\n'; fi ;;
    esac
    case "$p1" in
      docs/history/plans/completed/*|docs/history/plans/deferred/*|docs/history/plans/rejected/*)
        p1="" ;;
    esac
    if [[ -n "$p1" && "$p1" =~ $top ]]; then
      PLANS+="$p1"$'\n'
    elif [[ -z "$p1" && "$status" == R* && "$p2" =~ $top ]]; then
      case "$p2" in
        docs/history/plans/completed/*|docs/history/plans/deferred/*|docs/history/plans/rejected/*) ;;
        *) PLANS+="$p2"$'\n' ;;
      esac
    fi
  done <<< "$listing"
}

# Judge each changed lean plan against the real diff. Recomputed on every attempt.
lean_check() {
  local base head plan out rc measures lines
  LEAN_CHECK_LINES=""
  base="$(git -C "$WT" merge-base "$BASE" HEAD)" || stop "no merge base with $BASE"
  head="$(git -C "$WT" rev-parse HEAD)" || stop "cannot read the branch tip"
  changed_plans "$base" "$head"
  while IFS= read -r plan; do
    [[ -n "$plan" ]] || continue
    # $ACK_FLAG is a controlled value (empty or the literal flag), so the
    # unquoted expansion is the opt-in passthrough.
    out="$(python3 "$SCRIPT_DIR/cause_check.py" lean-check --repo "$WT" --base "$base" --head "$head" --plan "$plan" $ACK_FLAG 2>&1 </dev/null)"
    rc=$?
    case "$rc" in
      0) # Buffer this attempt's `lean-check: ` lines (the consumption line,
         # a skip note), never cause_check's own contract OUTCOME line; the
         # buffer resets per attempt and prints once, only after the merge
         # commits, so a stopped landing prints none and a retry leaves no
         # duplicate audit line.
         if [[ -n "$ACK_FLAG" ]]; then
           lines="$(printf '%s\n' "$out" | sed -n '/^lean-check: /p')"
           [[ -z "$lines" ]] || LEAN_CHECK_LINES+="$lines"$'\n'
         fi ;;
      1)
        measures="$(printf '%s\n' "$out" | sed -n 's/^lean-check: fail: //p' | paste -sd';' -)"
        if [[ -z "$measures" ]]; then  # exit 1 without a failing measure is a crash, not a verdict
          printf '%s\n' "$out" >&2
          usage_error "lean-check failed without a measure for $plan"
        fi
        echo "needs-operator: lean-check $plan $measures"
        stop "the lean check refused $plan" ;;
      *)
        printf '%s\n' "$out" >&2
        usage_error "lean-check tool error (exit $rc) for $plan" ;;
    esac
  done <<< "$PLANS"
}

# The reviews home of checkout $1 as one absolute directory, or nothing. A checkout with no facts file
# or no reviews_dir contributes none; a relative value is anchored at that checkout root.
reviews_home() {
  python3 -c '
import os, sys
sys.path.insert(0, sys.argv[1])
import facts_paths
v = facts_paths.resolve_toml_key_raw(sys.argv[2], "reviews_dir")
if v:
    p = os.path.expanduser(v)
    p = p if os.path.isabs(p) else os.path.join(sys.argv[2], p)
    if os.path.isdir(p):
        print(os.path.realpath(p))
' "$SCRIPT_DIR" "$1" 2>/dev/null </dev/null || true
}

# Buffer one line per finding for each plan this attempt archives. A plan with no execution note is
# collected in ARCHIVE_NOTE_MISSING and stops the landing (see the caller); other findings are
# warning lines printed after the merge or before such a stop. Recomputed on every attempt.
archive_checks() {
  local plan name slug root home homes="" found m suffix out rc last lines
  ARCHIVE_WARN_LINES=""
  ARCHIVE_NOTE_MISSING=""
  ARCHIVE_HOMES=""
  [[ -n "$ARCHIVES" ]] || return 0
  for root in "$WT" "$PRIMARY"; do
    home="$(reviews_home "$root")"
    [[ -n "$home" ]] || continue
    printf '%s' "$homes" | grep -qxF -- "$home" && continue
    homes+="$home"$'\n'
  done
  ARCHIVE_HOMES="$homes"
  while IFS= read -r plan; do
    [[ -n "$plan" ]] || continue
    name="$(basename "$plan" .md)"
    slug="$(printf '%s' "${name#????-??-??-}" | tr 'A-Z' 'a-z')"
    if [[ -z "$homes" ]]; then
      ARCHIVE_WARN_LINES+="land_squash: warning: reviews home unresolved for $plan"$'\n'
    else
      found=0
      while IFS= read -r home; do
        [[ -n "$home" ]] || continue
        for m in "$home"/*-plan-review-"$slug"-exec-r[0-9]*.md; do
          [[ -s "$m" ]] || continue
          suffix="${m##*-exec-r}"; suffix="${suffix%.md}"
          [[ "$suffix" =~ ^[0-9]+$ ]] && found=1
        done
      done <<< "$homes"
      if [[ "$found" -ne 1 ]]; then
        if printf '%s' "$WAIVED_PLANS" | grep -qxF -- "$plan"; then
          ARCHIVE_WARN_LINES+="land_squash: warning: $plan: no execution note, waived by --archive-no-note"$'\n'
        else
          ARCHIVE_NOTE_MISSING+="$plan"$'\n'
        fi
      fi
    fi
    out="$(python3 "$SCRIPT_DIR/cause_check.py" archive-check --repo "$WT" --arm completed "$plan" 2>/dev/null </dev/null)"
    rc=$?
    last="$(printf '%s\n' "$out" | awk 'NF { l = $0 } END { print l }')"
    case "$rc:$last" in
      0:OUTCOME:*|1:OUTCOME:*)
        lines="$(printf '%s\n' "$out" | P="$plan" awk 'index($0, "archive-check: ") == 1 { print "land_squash: warning: " ENVIRON["P"] ": " $0 }')"
        [[ -z "$lines" ]] || ARCHIVE_WARN_LINES+="$lines"$'\n' ;;
      *) ARCHIVE_WARN_LINES+="land_squash: warning: archive-check could not run for $plan"$'\n' ;;
    esac
  done <<< "$ARCHIVES"
}

[[ -f "$SCRIPT_DIR/cause_check.py" ]] || usage_error "cause_check.py not found beside land_squash.sh"

for _v in LAND_SQUASH_RETRY_BASE LAND_SQUASH_DEADLINE_SECS; do
  [[ -z "${!_v:-}" || "${!_v}" =~ ^[0-9]{1,6}$ ]] || usage_error "$_v must be a non-negative integer"
done
FLAP_RETRIES=0; TEST_START_TS=""; PREV_HANG=""
# Side copy of the test command's output (the hang check reads its last line); removed by cleanup.
# When mktemp fails the landing runs with no capture and no hang check.
SIDE="$(mktemp "${TMPDIR:-/tmp}/land_squash.XXXXXX" 2>/dev/null)" || SIDE=""

# Prints the suites of the final non-empty line of the side copy, one per line, and exits 0 when that
# line is a JSON object with the runner's keys and a timed_out list of strings; exits 1 otherwise.
side_suites() {
  python3 -c '
import json, sys
try:
    with open(sys.argv[1], "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 65536))
        raw = f.read()
    lines = [x for x in raw.decode("utf-8", errors="replace").splitlines() if x.strip()]
    d = json.loads(lines[-1])
    t = d["timed_out"]
    ok = (isinstance(d, dict) and all(k in d for k in ("status", "report", "suite_count"))
          and isinstance(t, list) and all(isinstance(s, str) and s for s in t))
except Exception:
    ok = False
if not ok:
    sys.exit(1)
print("\n".join(sorted(set(t))))
' "$SIDE" 2>/dev/null </dev/null
}

# Called after each exit-76 run: stops when the suites of this run share one with the previous run.
hang_check() {
  local cur shared
  [[ -n "$SIDE" ]] || return 0
  if ! cur="$(side_suites)"; then
    echo "land_squash: note: no usable summary line after exit 76; hang check skipped"
    PREV_HANG=""
    return 0
  fi
  if [[ -n "$cur" && -n "$PREV_HANG" ]]; then
    shared="$(comm -12 <(printf '%s\n' "$PREV_HANG" | sort) <(printf '%s\n' "$cur" | sort) | paste -sd',' - | sed 's/,/, /g')"
    [[ -z "$shared" ]] || stop "hanging test suspected: $shared (timed out on 2 runs in a row); run the suite alone to check, then fix the test or land again"
  fi
  PREV_HANG="$cur"
}

# Runs the test command in the worktree; retries only on exit 76 (load flap).
run_tests() {
  local rc delay cap now
  while true; do
    [[ -n "$TEST_START_TS" ]] || TEST_START_TS="$(date +%s)"
    if [[ -n "$SIDE" ]]; then
      : > "$SIDE"
      (cd "$WT" && bash -c "$TEST_CMD") | tee "$SIDE"; rc=${PIPESTATUS[0]}
    else
      (cd "$WT" && bash -c "$TEST_CMD"); rc=$?
    fi
    case "$rc" in
      0) PREV_HANG=""; return 0 ;;
      75) stop "gate busy" ;;
      76) ;;
      *) stop "tests failed (before the lock)" ;;
    esac
    hang_check
    now="$(date +%s)"
    if (( FLAP_RETRIES >= 3 || now - TEST_START_TS >= ${LAND_SQUASH_DEADLINE_SECS:-2700} )); then
      stop "load flap after $FLAP_RETRIES retries"
    fi
    FLAP_RETRIES=$((FLAP_RETRIES + 1))
    cap=$(( ${LAND_SQUASH_RETRY_BASE:-30} * (1 << FLAP_RETRIES) )); (( cap <= 240 )) || cap=240
    delay=$(( RANDOM % (cap + 1) ))
    echo "land_squash: load flap: retry $FLAP_RETRIES/3 in ${delay}s"
    ${LAND_SQUASH_SLEEP_CMD:-sleep} "$delay"
  done
}

for attempt in 1 2; do
  PREV_HANG=""
  if prepare; then
    run_tests
    lean_check
    archive_checks
    if [[ -n "$ARCHIVE_NOTE_MISSING" ]]; then
      [[ -z "$ARCHIVE_WARN_LINES" ]] || printf '%s' "$ARCHIVE_WARN_LINES"
      missing="${ARCHIVE_NOTE_MISSING%$'\n'}"; missing="${missing//$'\n'/, }"
      homes="${ARCHIVE_HOMES%$'\n'}"; homes="${homes//$'\n'/, }"
      stop "archive without an execution note: $missing (no non-empty *-plan-review-<slug>-exec-r<N>.md in: $homes; write it, then land again)"
    fi
    if merge_locked; then
      [[ -z "$LEAN_CHECK_LINES" ]] || printf '%s' "$LEAN_CHECK_LINES" | awk 'NF && !seen[$0]++'
      [[ -z "$ARCHIVE_WARN_LINES" ]] || printf '%s' "$ARCHIVE_WARN_LINES"
      echo "land_squash: landed $BRANCH on $BASE"; outcome pass; exit 0
    fi
    echo "land_squash: attempt $attempt: $BASE moved or the merge refused"
  else
    echo "land_squash: attempt $attempt: rebase conflict"
  fi
done
stop "still not landable after one retry"
