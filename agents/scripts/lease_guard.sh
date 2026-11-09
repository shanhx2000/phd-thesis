#!/usr/bin/env bash
# Keep a GPU lease alive for as long as a job runs, then release it (skill gpu-job §2).
#
# Why: leases carry a TTL, and the advice is to claim a SHORT one. That only works if
# something renews it. Without a renewer the only safe TTL for an 11-hour run is an 11-hour
# TTL -- and if the job dies at hour 1 the GPU stays blocked for 10 more. The guard renews a
# short TTL while the job lives, so a dead job frees its GPU within seconds.
#
#   bash agents/scripts/lease_guard.sh <gpu-list> <watch-pid> [ttl_min] [poll_s]
#     gpu-list  comma-separated, e.g. "0" or "0,1"
#     watch-pid the REAL long-running job pid (the python/torchrun process, not a wrapper)
#
# Start it detached so it outlives the launching shell, with the same AGENT_NAME that claimed
# the lease (release only works for the owner):
#   AGENT_NAME=$AGENT_NAME setsid nohup bash agents/scripts/lease_guard.sh 0 "$PID" 180 300 >>guard.log 2>&1 &
#
# On exit (job gone, or the guard itself signalled) it releases every GPU in the list.
# If the guard is SIGKILLed the TTL is the backstop: the lease expires on its own.
#
# Ownership: it renews and releases only a lease it still owns, i.e. one that records the
# watched pid or was created no later than this guard started (the claim always comes first).
# `gpu_lease.sh release` checks only the agent NAME, and the guard notices the job's exit up to
# LIVE_POLL s late. When one launcher ran jobs back to back under one name, the next job
# re-claimed the GPU inside that window and the old guard then deleted the NEW lock, so a
# third job landed on the same GPU (moe_placement, 2026-10-27). A lease created after this
# guard started is someone else's and is left alone; if it is in fact stale, `reap` clears it.
set -uo pipefail

GPUS="${1:?usage: lease_guard.sh <gpu-list> <watch-pid> [ttl_min] [poll_s]}"
WATCH="${2:?usage: lease_guard.sh <gpu-list> <watch-pid> [ttl_min] [poll_s]}"
TTL="${3:-180}"          # minutes; renewed every poll, so this is the "guard died" grace window
POLL="${4:-300}"         # seconds between renewals; must be well under TTL*60

L="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)/gpu_lease.sh"
: "${AGENT_NAME:=unnamed-guard}"; export AGENT_NAME
IFS=',' read -ra LIST <<< "$GPUS"
# The lease directory exactly as gpu_lease.sh resolves it (GPU_LEASE_DIR, agents/local.env, ...).
LEASE_DIR=$(bash "$L" where 2>/dev/null | sed -n 's/^lease dir *: *//p')
GUARD_START=$(date +%s)

_owned() {   # 0 when gpu $1's lease is the one this guard was started for
  local meta="$LEASE_DIR/gpu$1.lock/meta" pid started
  [ -n "$LEASE_DIR" ] || return 0          # unresolved dir: fall back to the old behaviour
  [ -f "$meta" ] || return 1
  pid=$(grep -m1 '^pid=' "$meta" | cut -d= -f2-)
  started=$(grep -m1 '^started_at=' "$meta" | cut -d= -f2-)
  [ "$pid" = "$WATCH" ] && return 0
  [ -n "$started" ] && [ "$started" -le "$GUARD_START" ] && return 0
  return 1
}

_release_all() {
  for g in "${LIST[@]}"; do
    if _owned "$g"; then
      bash "$L" release "$g" || true
    elif [ -d "$LEASE_DIR/gpu$g.lock" ]; then
      echo "[lease_guard $(date '+%F %T')] gpu$g: lease is not ours any more (newer claim), left alone"
    fi
  done
  echo "[lease_guard $(date '+%F %T')] done with ${GPUS} (watched pid $WATCH)"
}
trap '_release_all; exit 0' INT TERM HUP

echo "[lease_guard $(date '+%F %T')] guarding gpu(s) ${GPUS} for pid $WATCH, ttl=${TTL}min poll=${POLL}s"
# Liveness polling and renewal are DECOUPLED on purpose: a single loop that renewed and then
# slept POLL seconds also delayed the release by up to POLL. Check the pid every LIVE_POLL
# seconds; renew only every POLL seconds.
LIVE_POLL=5
next_renew=0
while kill -0 "$WATCH" 2>/dev/null; do
  now=$(date +%s)
  if [ "$now" -ge "$next_renew" ]; then
    for g in "${LIST[@]}"; do _owned "$g" && { bash "$L" renew "$g" "$TTL" >/dev/null || true; }; done
    next_renew=$(( now + POLL ))
  fi
  sleep "$LIVE_POLL"
done
echo "[lease_guard $(date '+%F %T')] pid $WATCH exited"
_release_all
