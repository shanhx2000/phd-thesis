#!/usr/bin/env bash
# GPU leases for a GPU host shared by several agents and repos (G03 §3, skill gpu-job).
#
#   bash agents/scripts/gpu_lease.sh status                  # who holds what + real VRAM
#   bash agents/scripts/gpu_lease.sh free [GB] [max_util%]   # print one usable GPU index, else nothing
#   bash agents/scripts/gpu_lease.sh claim <gpu> <min> "<task>" [job_pid]
#   bash agents/scripts/gpu_lease.sh attach <gpu> <pid>      # register the real long-running PID
#   bash agents/scripts/gpu_lease.sh renew  <gpu> <min>      # extend the TTL
#   bash agents/scripts/gpu_lease.sh release <gpu>           # FORCE=1 to break someone else's
#   bash agents/scripts/gpu_lease.sh reap                    # drop expired / dead-PID leases
#   bash agents/scripts/gpu_lease.sh where                   # print the lease dir and the host board
#
# THE LEASE DIRECTORY IS HOST-WIDE, NOT PER REPO. Every repo initialised from the template
# carries its own copy of this script, and mutual exclusion only exists if every copy on the
# host uses the SAME directory. So the directory is never derived from this script's location:
#   1. $GPU_LEASE_DIR if set in the environment;
#   2. else GPU_LEASE_DIR from <repo>/agents/local.env;
#   3. else $HOME/.gpu-leases  (shared by every repo of this user on this host).
# If several users share the GPUs, point every repo at one group-writable directory.
# `where` prints the resolved directory; check_host.sh prints it too -- compare across repos.
#
# Mutual exclusion relies on `mkdir` being atomic (POSIX), not on editing a file. Leases are
# NOT in git: all agents are on the same host and filesystem.
#
# Identity: $AGENT_NAME (export it once per agent session), else <user>@<host>:sh<parent pid>.
# It must be stable across calls, so it cannot be $$ -- each call is a new process.
set -uo pipefail

_root="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../.." && pwd)"
if [ -z "${GPU_LEASE_DIR:-}" ] && [ -f "$_root/agents/local.env" ]; then
  GPU_LEASE_DIR="$(. "$_root/agents/local.env" >/dev/null 2>&1; echo "${GPU_LEASE_DIR:-}")"
fi
LEASE_DIR="${GPU_LEASE_DIR:-$HOME/.gpu-leases}"
LEASE_DIR="${LEASE_DIR/#\~/$HOME}"
AGENT="${AGENT_NAME:-${USER:-user}@$(hostname -s):sh$PPID}"
mkdir -p "$LEASE_DIR"

_gpus() { nvidia-smi --query-gpu=index --format=csv,noheader 2>/dev/null | tr -d ' '; }
_meta() { cat "$LEASE_DIR/gpu$1.lock/meta" 2>/dev/null; }
_field() { _meta "$1" | grep -m1 "^$2=" | cut -d= -f2-; }

_is_stale() {           # returns 0 when the lease can be reclaimed
  # TTL is the authoritative signal. The PID is only an ADDITIONAL signal, and only once the
  # real job PID was registered via `attach`. Storing this script's own $$ as the PID made
  # every lease look dead the instant it was created, so a second agent could take the GPU.
  local g=$1 pid exp now
  [ -d "$LEASE_DIR/gpu$g.lock" ] || return 0
  exp=$(_field "$g" expires_at); pid=$(_field "$g" pid); now=$(date +%s)
  [ -n "$exp" ] && [ "$now" -gt "$exp" ] && return 0             # expired -> reclaimable
  if [ -n "$pid" ] && [ "$pid" != "-" ]; then
    kill -0 "$pid" 2>/dev/null || return 0                       # registered job is gone
  fi
  return 1
}

cmd_reap() {
  for g in $(_gpus); do
    if [ -d "$LEASE_DIR/gpu$g.lock" ] && _is_stale "$g"; then
      echo "reap gpu$g  (agent=$(_field "$g" agent) task=$(_field "$g" task))"
      rm -rf "$LEASE_DIR/gpu$g.lock"
    fi
  done
}

_query() { nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits; }

cmd_status() {
  cmd_reap >/dev/null
  echo "lease dir: $LEASE_DIR"
  printf "%-4s %-11s %-7s %-26s %s\n" GPU VRAM_MiB UTIL LEASE TASK
  while IFS=, read -r idx used total util; do
    idx=${idx// /}; used=${used// /}; total=${total// /}; util=${util// /}
    if [ -d "$LEASE_DIR/gpu$idx.lock" ]; then
      lease="$(_field "$idx" agent)"
      task="$(_field "$idx" task) (until $(date -d "@$(_field "$idx" expires_at)" +%H:%M 2>/dev/null))"
    else
      lease="-"; task="-"
    fi
    printf "%-4s %-11s %-7s %-26s %s\n" "$idx" "$used/$total" "${util}%" "$lease" "$task"
  done < <(_query)
  echo
  echo "WARNING: no lease != free. Other users or agents may not use this tool."
  echo "         Always trust the VRAM column over the lease column."
}

cmd_free() {
  # Both must hold: (1) enough free VRAM -- hard, too little means OOM; (2) utilisation not
  # already high -- soft, a 99%-busy GPU is slow for you and slows the incumbent too.
  local need_gb=${1:-8} max_util=${2:-50} idx used total util
  cmd_reap >/dev/null
  while IFS=, read -r idx used total util; do
    idx=${idx// /}; used=${used// /}; total=${total// /}; util=${util// /}
    [ -d "$LEASE_DIR/gpu$idx.lock" ] && continue
    [ $((total - used)) -ge $((need_gb * 1024)) ] || continue
    [ "$util" -le "$max_util" ] || continue
    echo "$idx"; return 0
  done < <(_query)
  return 1
}

cmd_claim() {
  local g=$1 mins=$2 task=${3:-unnamed} jobpid=${4:--}
  _gpus | grep -qx "$g" || { echo "no such GPU index: $g (have: $(_gpus | tr '\n' ' '))"; return 2; }
  _is_stale "$g" && rm -rf "$LEASE_DIR/gpu$g.lock"
  if ! mkdir "$LEASE_DIR/gpu$g.lock" 2>/dev/null; then
    echo "gpu$g is held by $(_field "$g" agent): $(_field "$g" task)"; return 1
  fi
  {
    echo "agent=$AGENT"; echo "pid=$jobpid"; echo "task=$task"
    echo "started_at=$(date +%s)"; echo "expires_at=$(( $(date +%s) + mins * 60 ))"
    echo "started_human=$(date '+%F %T')"
  } > "$LEASE_DIR/gpu$g.lock/meta"
  echo "claimed gpu$g for ${mins}min by $AGENT: $task"
  echo "now run: CUDA_VISIBLE_DEVICES=$g <your command>"
  echo "once the job is up, register its PID: bash $0 attach $g <pid>"
}

cmd_release() {
  local g=$1
  [ -d "$LEASE_DIR/gpu$g.lock" ] || { echo "gpu$g holds no lease"; return 0; }
  if [ "${FORCE:-0}" != 1 ] && [ "$(_field "$g" agent)" != "$AGENT" ] && ! _is_stale "$g"; then
    echo "gpu$g belongs to $(_field "$g" agent), not you. Confirm they exited, then FORCE=1 to break it."; return 1
  fi
  rm -rf "$LEASE_DIR/gpu$g.lock"; echo "released gpu$g"
}

cmd_attach() {
  local g=$1 pid=$2
  [ -d "$LEASE_DIR/gpu$g.lock" ] || { echo "gpu$g has no lease; claim it first"; return 1; }
  sed -i "s/^pid=.*/pid=$pid/" "$LEASE_DIR/gpu$g.lock/meta"
  echo "gpu$g lease now tracks pid=$pid; it becomes reclaimable when that process exits"
}

cmd_renew() {
  local g=$1 mins=$2
  [ -d "$LEASE_DIR/gpu$g.lock" ] || { echo "gpu$g has no lease"; return 1; }
  sed -i "s/^expires_at=.*/expires_at=$(( $(date +%s) + mins * 60 ))/" "$LEASE_DIR/gpu$g.lock/meta"
  echo "gpu$g renewed for ${mins} min"
}

cmd_where() {
  # The host board lives next to the leases so every repo on the host sees the same one.
  local board="$LEASE_DIR/BOARD.md"
  if [ ! -f "$board" ]; then
    cat > "$board" <<'TPL'
# Host board — CPU work for agents that found no free GPU

Shared by every repo on this host that uses this lease directory. Agents that find no free GPU
take a row from here instead of polling (G03 §3). One task per row; re-read before editing;
change only your own row; never reflow the table.

| Repo | Task (CPU-only, no new downloads) | Owner / status | Added |
|---|---|---|---|
TPL
  fi
  echo "lease dir : $LEASE_DIR"
  echo "host board: $board"
}

case "${1:-status}" in
  status)  cmd_status ;;
  free)    cmd_free "${2:-8}" "${3:-50}" ;;
  claim)   shift; cmd_claim "$@" ;;
  attach)  cmd_attach "${2:?usage: attach <gpu> <pid>}" "${3:?usage: attach <gpu> <pid>}" ;;
  renew)   cmd_renew  "${2:?usage: renew <gpu> <min>}" "${3:?usage: renew <gpu> <min>}" ;;
  release) cmd_release "${2:?usage: release <gpu>}" ;;
  reap)    cmd_reap ;;
  where)   cmd_where ;;
  *) sed -n '2,11p' "${BASH_SOURCE[0]}"; exit 2 ;;
esac
