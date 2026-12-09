#!/usr/bin/env bash
# Release-identity census: counts the publish delta's author and committer
# identities and warns when an identity outside the configured one holds a
# share, before the rewrite spends the publish.
#
# Usage (run inside the audited repository):
#   release_identity_census.sh <commit-range>
#
# The commit range is the publish delta (ordinary mode
# refs/remotes/<remote>/main..refs/heads/main; recovery mode the recorded
# pre-rewrite base..refs/heads/main), the same range the excluded-path
# audit reads.
#
# The configured identity is this repository's effective `git config
# user.name` and `user.email`, composed as `name <email>`. Each commit
# contributes two share units: its author identity and its committer
# identity. Output goes to stderr under the IDENTITY CENSUS banner: one
# header line, then one share line per distinct identity, most shares
# first:
#
#   IDENTITY CENSUS: <2N> share units over <range>
#   IDENTITY CENSUS: <count>/<2N> <identity>
#
# An identity outside the configured one holding a share prints one
# warning line per foreign identity:
#
#   IDENTITY CENSUS: warning: identity outside the configured one holds a share: <identity> (<count>/<2N>)
#
# A delta with no commits prints one skip line. A repository with no
# configured user.name or user.email prints one notice line and treats
# every share as foreign.
#
# Warning-only machinery: the census reports and exits 0 on every input;
# only tool misuse (wrong argument count) exits nonzero.
# Machinery admission: witness
# docs/history/questions/answered/2026-12-07-commit-identity-inspection-machinery.md;
# promotion to blocking needs a true catch (review 2027-03-08).

set -u

if [ "$#" -ne 1 ]; then
  printf 'usage: release_identity_census.sh <commit-range>\n' >&2
  exit 2
fi

range="$1"

uname="$(git config user.name || true)"
uemail="$(git config user.email || true)"
configured=""
if [ -n "$uname" ] && [ -n "$uemail" ]; then
  configured="$uname <$uemail>"
fi
if [ -z "$configured" ]; then
  printf 'IDENTITY CENSUS: notice: no configured user identity; treating every share as foreign\n' >&2
fi

total="$(git rev-list --count "$range" 2>/dev/null)" || total=0
if [ "$total" -eq 0 ]; then
  printf 'IDENTITY CENSUS: publish delta %s is empty; nothing to census\n' "$range" >&2
  exit 0
fi
units=$(( total * 2 ))

shares="$( { git log --format='%an <%ae>' "$range"; git log --format='%cn <%ce>' "$range"; } | sort | uniq -c | sort -rn )"

printf 'IDENTITY CENSUS: %s share units over %s\n' "$units" "$range" >&2
printf '%s\n' "$shares" | while read -r count ident; do
  [ -n "$count" ] || continue
  printf 'IDENTITY CENSUS: %s/%s %s\n' "$count" "$units" "$ident" >&2
  if [ "$ident" != "$configured" ]; then
    printf 'IDENTITY CENSUS: warning: identity outside the configured one holds a share: %s (%s/%s)\n' "$ident" "$count" "$units" >&2
  fi
done

exit 0
