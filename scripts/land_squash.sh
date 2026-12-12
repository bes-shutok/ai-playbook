#!/usr/bin/env bash
# land_squash.sh: land a task branch on the base branch with rebase, test, fast-forward.
#
#   land_squash.sh land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main] [--operator-ack] [--preserve-commits]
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
# Exit codes (scripts/OUTCOME_CONTRACT.md): 0 landed, 1 stopped (report the branch),
# 3 usage error. Env: LAND_SQUASH_LOCK_WAIT_SECS (default 300).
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

[[ "${1:-}" == "land" ]] || usage_error "usage: land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main] [--operator-ack] [--preserve-commits]"
shift
BRANCH="${1:-}"; [[ -n "$BRANCH" ]] || usage_error "missing task branch"
shift
TEST_CMD=""; PRIMARY=""; BASE="main"; ACK_FLAG=""; PRESERVE_COMMITS=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --test-cmd) TEST_CMD="${2:-}"; shift 2 ;;
    --primary) PRIMARY="${2:-}"; shift 2 ;;
    --base) BASE="${2:-}"; shift 2 ;;
    --operator-ack) ACK_FLAG="--operator-ack"; shift ;;
    --preserve-commits) PRESERVE_COMMITS=1; shift ;;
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
changed_plans() {
  local listing status p1 p2 top='^docs/history/plans/([^/]+\.md|[^/]+/PLAN\.md)$'
  listing="$(git -C "$WT" diff --name-status -M -z "$1" "$2" -- docs/history/plans/ | tr '\0' '\n')" \
    || stop "cannot list the plan changes"
  PLANS=""
  while IFS= read -r status; do
    IFS= read -r p1
    p2=""
    case "$status" in R*|C*) IFS= read -r p2 ;; esac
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

[[ -f "$SCRIPT_DIR/cause_check.py" ]] || usage_error "cause_check.py not found beside land_squash.sh"

for attempt in 1 2; do
  if prepare; then
    (cd "$WT" && bash -c "$TEST_CMD") || stop "tests failed (before the lock)"
    lean_check
    if merge_locked; then
      [[ -z "$LEAN_CHECK_LINES" ]] || printf '%s' "$LEAN_CHECK_LINES" | awk 'NF && !seen[$0]++'
      echo "land_squash: landed $BRANCH on $BASE"; outcome pass; exit 0
    fi
    echo "land_squash: attempt $attempt: $BASE moved or the merge refused"
  else
    echo "land_squash: attempt $attempt: rebase conflict"
  fi
done
stop "still not landable after one retry"
