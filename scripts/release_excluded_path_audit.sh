#!/usr/bin/env bash
# Group-end excluded-path audit: names excluded-path classes carried by the
# release delta's chunk-end trees before the rewrite spends the publish.
#
# Usage (run inside the audited repository):
#   release_excluded_path_audit.sh <commit-range> <groups-file>
#
# The commit range is the publish delta (ordinary mode
# refs/remotes/<remote>/main..refs/heads/main; recovery mode the recorded
# pre-rewrite base..refs/heads/main). The groups file is the release
# rewrite's format: a "base <sha>" line, then alternating "group <count>" /
# "msg <subject>" lines, oldest group first. Only the "group <count>" lines
# carry tiling input here; they are read leniently and tile
# git rev-list --reverse --first-parent <range>, so the counts must sum to
# the first-parent walk size (recovery deltas carry merge side branches
# that the plain commit enumeration would miscount).
#
# For each chunk the audit lists the chunk-end commit's tree (git ls-tree
# -r --name-only; path presence only, never blob content) and reports, on
# stderr, one banner line per carrying tree:
#
#   EXCLUDED-PATH AUDIT: <short-sha> group <n>: <matched classes>
#
# Excluded-path classes (local two-entry constant; plan
# docs/history/plans/2026-11-20-release-intermediate-tree-excluded-path-audit.md):
#   - root .ai-playbook/: any path under the root audit home.
#   - docs/history/backlog/completed/ dated row: a dated item file
#     (YYYY-MM-DD-*) strictly inside the directory, mirroring the
#     charter-empty rule in scripts/release_publish_scope_check.sh whose
#     rule home is docs/history/backlog/completed/README.md. The charter
#     README itself never matches, and a sibling directory
#     ("completed-spring/") never matches: the directory component is
#     compared at the full component boundary, never as a string prefix.
#
# Warning-only machinery: findings, skips, and degraded arms all report one
# line on stderr and exit 0; the caller is never aborted. Only tool misuse
# (wrong argument count) exits nonzero.

set -u

# Completed-directory constant (rule home:
# docs/history/backlog/completed/README.md; class home:
# scripts/release_publish_scope_check.sh).
COMPLETED_DIR="docs/history/backlog/completed"

# git_enumerate-class environment scrub (mirrors scrub_git_env in
# scripts/release_publish_scope_check.sh): ambient GIT_* state must not
# redirect the audit's read-only git calls.
scrub_git_env() {
  unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY \
    GIT_COMMON_DIR GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_GRAFT_FILE \
    GIT_NAMESPACE GIT_CONFIG GIT_CONFIG_PARAMETERS GIT_CONFIG_COUNT \
    GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM
  GIT_CONFIG_NOSYSTEM=1
  export GIT_CONFIG_NOSYSTEM
}

usage() {
  printf 'usage: release_excluded_path_audit.sh <commit-range> <groups-file>\n' >&2
}

# One-line degraded/skip report; never a refusal.
skip_line() {
  printf 'excluded-path audit: skipping; %s\n' "$1" >&2
}

# Dated item file (YYYY-MM-DD-*) strictly inside the completed directory.
# The date pattern already excludes the charter README; the exact
# directory-component comparison below already excludes sibling
# directories such as "completed-spring/".
is_dated_completed_row() {
  _path=$1
  _base=${_path##*/}
  case $_base in
    [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-*) ;;
    *) return 1 ;;
  esac
  _dir=${_path%/*}
  [ "$_dir" = "$_path" ] && return 1
  case $_dir in
    "$COMPLETED_DIR") return 0 ;;
    *) return 1 ;;
  esac
}

# Matched class labels for the tree paths read on stdin (one path per
# line); one label per matching path, deduped by the caller.
match_classes() {
  while IFS= read -r _path || [ -n "$_path" ]; do
    [ -z "$_path" ] && continue
    case $_path in
      .ai-playbook/*)
        printf 'root .ai-playbook/\n'
        continue
        ;;
    esac
    if is_dated_completed_row "$_path"; then
      printf '%s dated row\n' "$COMPLETED_DIR/"
    fi
  done
  return 0
}

# One banner line per carrying chunk-end tree; silent for a clean tree.
emit_banner() {
  _gn=$1
  _sha=$2
  git rev-parse --verify "$_sha^{tree}" >/dev/null 2>&1 || {
    skip_line "tree listing failed for chunk-end commit $_sha"
    return 0
  }
  # NUL-safe, status-checked enumeration: the -z listing goes to a temp
  # file, never a command substitution (bash strips NUL bytes from
  # $(...) output, gluing a multi-path listing into one unmatched line),
  # and the file redirect carries a real ls-tree exit status, so the skip
  # line keys on status, never output emptiness.
  _tmp=$(mktemp) || {
    skip_line "tree listing failed for chunk-end commit $_sha"
    return 0
  }
  if git ls-tree -r --name-only -z "$_sha" >"$_tmp" 2>/dev/null; then
    _classes=$(tr '\0' '\n' < "$_tmp" | match_classes)
    _classes=$(printf '%s\n' "$_classes" | sort -u | tr '\n' ',')
    _classes=${_classes%,}
  else
    skip_line "tree listing failed for chunk-end commit $_sha"
    _classes=""
  fi
  rm -f "$_tmp"
  [ -n "$_classes" ] || return 0
  _short=$(git rev-parse --short "$_sha" 2>/dev/null) || _short=$_sha
  printf 'EXCLUDED-PATH AUDIT: %s group %s: %s\n' "$_short" "$_gn" "$_classes" >&2
  return 0
}

# Lenient read of the groups file: only "group <count>" lines carry tiling
# input (base and msg lines are ignored); any invalid count shape is one
# skip, never a refusal. Sets COUNTS (space-separated, oldest group first)
# and COUNT_SUM.
parse_counts() {
  _gf=$1
  COUNTS=""
  COUNT_SUM=0
  while IFS= read -r line || [ -n "$line" ]; do
    [ -n "$line" ] || continue
    case $line in
      group\ *)
        value=${line#group }
        case $value in
          ''|*[!0-9]*) return 1 ;;
        esac
        [ "$value" -ge 1 ] 2>/dev/null || return 1
        COUNTS="$COUNTS $value"
        COUNT_SUM=$((COUNT_SUM + value))
        ;;
      *) : ;;
    esac
  done < "$_gf"
  [ -n "$COUNTS" ] || return 1
  return 0
}

# Nth count from the validated counts string.
count_at() {
  _i=$1
  _n=0
  for _w in $COUNTS; do
    _n=$((_n + 1))
    if [ "$_n" -eq "$_i" ]; then
      printf '%s' "$_w"
      return 0
    fi
  done
  return 9
}

# The audit over one commit range and one groups file. Every finding, skip,
# and degraded path returns 0 with report lines on stderr only; stdout
# stays silent.
audit_range() {
  range=$1
  groups_file=$2

  if [ ! -f "$groups_file" ]; then
    skip_line "groups file not found: $groups_file"
    return 0
  fi
  # Readability pre-check: a permission-denied file passes -f but fails the
  # redirect inside parse_counts, whose shell-level error line would pair
  # with the skip line for two stderr lines; one pre-check keeps it one.
  if [ ! -r "$groups_file" ]; then
    skip_line "groups file unreadable: $groups_file"
    return 0
  fi
  if ! parse_counts "$groups_file"; then
    skip_line "groups file unreadable or carries no usable group counts: $groups_file"
    return 0
  fi

  walk=$(git rev-list --reverse --first-parent "$range" 2>/dev/null) || {
    skip_line "first-parent walk failed for range: $range"
    return 0
  }

  total=0
  for sha in $walk; do
    total=$((total + 1))
  done
  if [ "$COUNT_SUM" -ne "$total" ]; then
    skip_line "groups tile $COUNT_SUM of $total first-parent commits in range $range; counts must sum"
    return 0
  fi

  group_n=0
  pending=0
  for sha in $walk; do
    if [ "$pending" -eq 0 ]; then
      group_n=$((group_n + 1))
      pending=$(count_at "$group_n") || {
        skip_line "groups derivation failed at group $group_n"
        return 0
      }
    fi
    pending=$((pending - 1))
    if [ "$pending" -eq 0 ]; then
      emit_banner "$group_n" "$sha"
    fi
  done
  return 0
}

if [ "$#" -ne 2 ]; then
  usage
  exit 2
fi

scrub_git_env
audit_range "$1" "$2"
exit 0
