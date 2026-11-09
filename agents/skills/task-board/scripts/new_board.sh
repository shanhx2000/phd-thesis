#!/bin/bash
# Create a task board in <dir> (skill task-board). The board is self-contained: it gets its own
# copy of board.sh plus the templates, so it keeps working if this skill changes or moves.
#
#   bash agents/skills/task-board/scripts/new_board.sh <dir> [coordinator-name]
#
# <dir> is normally the dated work directory of the experiments the board covers
# (G01 §3: <YYYYMMDD>-<slug>/), or agents/boards/<YYYYMMDD>-<slug>/ when the tasks span several
# work directories. It refuses to overwrite an existing board.
set -euo pipefail
SKILL="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
DIR="${1:?usage: new_board.sh <dir> [coordinator-name]}"
COORD="${2:-${AGENT_NAME:-coordinator}}"
mkdir -p "$DIR"
DIR="$(cd "$DIR" && pwd)"
[ -e "$DIR/board.sh" ] && { echo "!! $DIR already has a board.sh; not overwriting" >&2; exit 1; }
cp "$SKILL/scripts/board.sh" "$DIR/board.sh"; chmod +x "$DIR/board.sh"
for f in BOARD.md tasks.tsv DECISIONS.md PROMPT.md; do
  [ -e "$DIR/$f" ] && { echo "  kept existing $f"; continue; }
  sed -e "s/__DATE__/$(date +%F)/g" -e "s/__COORDINATOR__/$COORD/g" \
      -e "s#__BOARD_DIR__#$(basename "$DIR")#g" "$SKILL/templates/$f" > "$DIR/$f"
done
mkdir -p "$DIR/board" "$DIR/decisions" "$DIR/jobs"
cat <<EOF
board created in $DIR (coordinator: $COORD)
next, as the coordinator (skill task-board, "Coordinator"):
  1. PROMPT.md   - why, rules, definitions: verbatim request, what already exists, the experiments
  2. tasks.tsv   - one row per claimable task: id, deps, blocking Qn, GPU-h, suggested owner, title
  3. BOARD.md    - roles, the contract per task (what exactly, done when), the questions Q1..Qn
  4. seed state: AGENT_NAME=$COORD bash $DIR/board.sh claim <task already running>
  5. give the human the launch prompt agents/prompts/02-collaborate-on-board.md, filled in
EOF
