#!/usr/bin/env bash
# Print the next free NNN for a numbered agents/ file kind, checking BOTH the working tree
# and every git branch, so two agents do not pick the same number (G06 §7).
#
#   bash agents/scripts/next_number.sh notes      # -> e.g. 017
#   bash agents/scripts/next_number.sh reports
#   bash agents/scripts/next_number.sh todo
#
# Numbers are never reused, so the answer is max(seen) + 1, not the first gap.
# Read-only. It allocates nothing: create your file promptly and commit it, or another
# agent may get the same answer.
set -euo pipefail

kind="${1:-}"
case "$kind" in
  notes)   prefix="Notes" ;;
  reports) prefix="Reports" ;;
  todo)    prefix="TODO" ;;
  *) echo "usage: next_number.sh <notes|reports|todo>" >&2; exit 2 ;;
esac

root="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../.." && pwd)"
dir="$root/agents/$kind"

{
  # working tree (case-insensitive: decision tables are reports-NNN-tmp.md)
  ls -1 "$dir" 2>/dev/null || true
  # every branch, including ones not checked out here
  if git -C "$root" rev-parse --git-dir >/dev/null 2>&1; then
    git -C "$root" log --all --name-only --pretty=format: -- "agents/$kind" 2>/dev/null || true
  fi
} | grep -oiE "(^|[^A-Za-z])${prefix}-[0-9]{3}" | grep -oE '[0-9]{3}$' \
  | sort -n | tail -1 | {
    read -r max || max=""
    printf '%03d\n' $(( 10#${max:-0} + 1 ))
  }
