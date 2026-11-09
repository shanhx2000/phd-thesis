#!/usr/bin/env bash
# Print the host and repo state an agent needs before running anything. Read-only.
#   bash agents/scripts/check_host.sh
# Host facts written in R02 go stale; this measures them now (G03 §2).
set -uo pipefail

root="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../.." && pwd)"

echo "########## host ##########"
echo "hostname : $(hostname)"
echo "kernel   : $(uname -r)"
echo "uptime   :$(uptime)"
echo "cpu      : $(lscpu 2>/dev/null | sed -n 's/^Model name: *//p') / $(nproc) logical cores"
free -g 2>/dev/null | sed -n '1,2p' | sed 's/^/  /'

echo
echo "########## disk ##########"
df -h "$root" 2>/dev/null
echo "-- largest top-level entries in this repo --"
du -sh "$root"/* "$root"/.[!.]* 2>/dev/null | sort -rh | head -8 | sed "s|$root/|  |"

echo
echo "########## GPUs ##########"
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu \
             --format=csv
  echo "-- compute processes (empty == nobody is on the GPUs) --"
  nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader || true
  echo "-- leases (agents/scripts/gpu_lease.sh; compare the lease dir across repos) --"
  bash "$root/agents/scripts/gpu_lease.sh" status 2>/dev/null | sed '/^$/,$d' || true
else
  echo "nvidia-smi not found"
fi

echo
echo "########## repo ##########"
if git -C "$root" rev-parse --git-dir >/dev/null 2>&1; then
  echo "branch   : $(git -C "$root" branch --show-current)"
  echo "dirty    : $(git -C "$root" status --short | wc -l) paths (expect other agents' work)"
  git -C "$root" log --oneline -3 | sed 's/^/  /'
else
  echo "NOT a git repo -- no undo; copy aside before overwriting (G06 §1)"
fi
for k in notes reports todo; do
  printf '  next %-8s %s\n' "$k" "$(bash "$root/agents/scripts/next_number.sh" "$k" 2>/dev/null)"
done
