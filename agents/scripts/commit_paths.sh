#!/usr/bin/env bash
# Commit selected paths to a branch WITHOUT touching the checked-out branch, the shared index,
# or the working tree.  Used when several sessions share one working tree that is checked
# out on someone else's branch (G06 §2).
#
#   bash agents/scripts/commit_paths.sh <branch> <base-if-new> "<message>" <path>...
#
# The branch is created from <base-if-new> on first use.  Paths are read from the working tree;
# .gitignore applies.  Paths that disappeared from the working tree are removed from the commit.
set -euo pipefail
branch=$1; base=$2; msg=$3; shift 3
root=$(git rev-parse --show-toplevel)
cd "$root"
parent=$(git rev-parse --verify -q "refs/heads/$branch" || git rev-parse --verify "$base")
idx=$(mktemp "${TMPDIR:-/tmp}/commit_paths.idx.XXXXXX")
trap 'rm -f "$idx"' EXIT
GIT_INDEX_FILE=$idx git read-tree "$parent"
GIT_INDEX_FILE=$idx git add -- "$@"   # named paths only (G06 §2)
tree=$(GIT_INDEX_FILE=$idx git write-tree)
if [ "$tree" = "$(git rev-parse "$parent^{tree}")" ]; then
    echo "nothing to commit for $branch"; exit 0
fi
commit=$(printf '%s\n' "$msg" | git commit-tree "$tree" -p "$parent")
git update-ref "refs/heads/$branch" "$commit" "$(git rev-parse --verify -q "refs/heads/$branch" || echo)"
git --no-pager log --oneline -1 "$branch"
GIT_INDEX_FILE=$idx git --no-pager diff --stat "$parent" "$commit" | tail -1
