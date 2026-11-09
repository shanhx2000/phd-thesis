#!/bin/bash
# A task board shared by two or more agents (skill task-board). new_board.sh copies this file
# into the board's own directory; it keeps all state next to itself:
#   tasks.tsv          static task list: id, deps, blocking questions, GPU-h, suggested owner, title
#   board/<id>/        live state: owner, claimed, notes, done | failed   (a claim is an exclusive create of owner)
#   decisions/<Qn>     the human's answer to question Qn, written once
#   DECISIONS.md       the same answers as a readable table
#
#   export AGENT_NAME=<your name>         # required for everything except list/ready/show
#   bash board.sh list                    # every task: state, owner, open deps, open decisions
#   bash board.sh ready                   # todo tasks whose deps are done and decisions answered
#   bash board.sh claim <id>              # take a ready task (fails if anyone holds it)
#   bash board.sh note <id> "<text>"      # append a progress note (anyone)
#   bash board.sh done <id> "<summary>" <result-path>   # owner only
#   bash board.sh fail <id> "<reason>"    # owner only; `release` to put it back
#   bash board.sh release <id>            # owner only (FORCE=1 for someone else's)
#   bash board.sh show <id>               # definition line + state + notes
#   bash board.sh decide <Qn> "<answer, quoted from the human>"   # record a human answer once
#
# This board decides who does WHICH TASK. It does not hand out GPUs: every launcher still
# leases its GPU with agents/scripts/gpu_lease.sh (skill gpu-job).
set -uo pipefail
HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
T="$HERE/tasks.tsv"; B="$HERE/board"; D="$HERE/decisions"
[ -f "$T" ] || { echo "no tasks.tsv next to $0" >&2; exit 2; }
mkdir -p "$B" "$D"
AG="${AGENT_NAME:-}"
now() { date '+%F %T'; }
need_agent() { [ -n "$AG" ] || { echo "export AGENT_NAME=<your name> first" >&2; exit 2; }; }
row() { awk -F'\t' -v i="$1" '$1==i' "$T"; }
field() { row "$1" | cut -f"$2"; }
exists() { [ -n "$(row "$1")" ] || { echo "unknown task $1" >&2; exit 2; }; }

state() {
  local d="$B/$1"
  if [ -f "$d/done" ]; then echo done
  elif [ -f "$d/failed" ]; then echo failed
  elif [ -f "$d/owner" ]; then echo claimed   # the owner file IS the claim, not the directory:
                                             # `note` may create board/<id>/ on an unclaimed task
  else echo todo; fi
}
owner() { cat "$B/$1/owner" 2>/dev/null || echo "-"; }
deps_open() {             # prints the deps that are not done yet
  local deps; deps="$(field "$1" 2)"; [ "$deps" = "-" ] && return
  for x in ${deps//,/ }; do [ "$(state "$x")" = done ] || printf '%s ' "$x"; done
}
dec_open() {              # prints the decisions that are not answered yet
  local q; q="$(field "$1" 3)"; [ "$q" = "-" ] && return
  for x in ${q//,/ }; do [ -f "$D/$x" ] || printf '%s ' "$x"; done
}
is_owner() {
  [ "$(owner "$1")" = "$AG" ] || [ "${FORCE:-0}" = 1 ] || {
    echo "$1 is held by $(owner "$1"), not $AG (FORCE=1 to override)" >&2; exit 1; }
}

case "${1:-list}" in
list|ready)
  printf '%-6s %-8s %-16s %-14s %-9s %5s  %s\n' ID STATE OWNER WAITS_ON DECISION GPU_h TITLE
  grep -v '^#' "$T" | while IFS=$'\t' read -r id deps q est sug title; do
    [ -z "$id" ] && continue
    st="$(state "$id")"; do_="$(deps_open "$id")"; qo="$(dec_open "$id")"
    if [ "$1" = ready ]; then
      [ "$st" = todo ] && [ -z "$do_" ] && [ -z "$qo" ] || continue
    fi
    printf '%-6s %-8s %-16s %-14s %-9s %5s  %s\n' "$id" "$st" "$(owner "$id")" \
      "${do_:-ok}" "${qo:-ok}" "$est" "$title"
  done ;;
claim)
  need_agent; id="${2:?usage: claim <id>}"; exists "$id"
  [ -z "$(deps_open "$id")" ] || { echo "$id waits on: $(deps_open "$id")" >&2; exit 1; }
  [ -z "$(dec_open "$id")" ] || { echo "$id needs the human's answer to: $(dec_open "$id")" >&2; exit 1; }
  mkdir -p "$B/$id"
  # noclobber makes the redirect an exclusive create (O_EXCL): of two racing claims, one fails.
  if ( set -C; echo "$AG" > "$B/$id/owner" ) 2>/dev/null; then
    now > "$B/$id/claimed"
    echo "[$(now)] $AG claimed" >> "$B/$id/notes"; echo "claimed $id"
  else echo "$id is already $(state "$id") by $(owner "$id")" >&2; exit 1; fi ;;
note)
  need_agent; id="${2:?usage: note <id> <text>}"; exists "$id"; mkdir -p "$B/$id"
  echo "[$(now)] $AG: ${3:?text}" >> "$B/$id/notes" ;;
done)
  need_agent; id="${2:?usage: done <id> <summary> <result-path>}"; exists "$id"; is_owner "$id"
  printf '%s\n%s\n%s\n' "$(now)" "${3:?summary}" "${4:?result-path}" > "$B/$id/done"
  rm -f "$B/$id/failed"; echo "[$(now)] $AG done: $3 ($4)" >> "$B/$id/notes"; echo "done $id" ;;
fail)
  need_agent; id="${2:?usage: fail <id> <reason>}"; exists "$id"; is_owner "$id"
  echo "${3:?reason}" > "$B/$id/failed"; echo "[$(now)] $AG FAILED: $3" >> "$B/$id/notes" ;;
release)
  need_agent; id="${2:?usage: release <id>}"; exists "$id"; is_owner "$id"
  mv "$B/$id/notes" "$B/.$id.notes.$(date +%s)" 2>/dev/null; rm -rf "${B:?}/$id"
  echo "released $id (old notes kept as board/.$id.notes.*)" ;;
show)
  id="${2:?usage: show <id>}"; exists "$id"
  row "$id"; echo "state: $(state "$id")  owner: $(owner "$id")"
  echo "waits on: $(deps_open "$id")  decisions open: $(dec_open "$id")"
  [ -f "$B/$id/done" ] && { echo "--- done"; cat "$B/$id/done"; }
  [ -f "$B/$id/notes" ] && { echo "--- notes"; cat "$B/$id/notes"; } ;;
decide)
  need_agent; q="${2:?usage: decide <Qn> <answer>}"
  [ -f "$D/$q" ] && [ "${FORCE:-0}" != 1 ] && { echo "$q already answered:"; cat "$D/$q"; exit 1; }
  printf '%s | recorded by %s | %s\n' "$(now)" "$AG" "${3:?answer}" > "$D/$q"
  printf '| %s | %s | %s | %s |\n' "$q" "$(now)" "$AG" "$3" >> "$HERE/DECISIONS.md"
  echo "recorded $q" ;;
*) sed -n '2,24p' "${BASH_SOURCE[0]}"; exit 2 ;;
esac
