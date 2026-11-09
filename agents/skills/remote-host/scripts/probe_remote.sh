#!/usr/bin/env bash
# Read-only probe of a remote run host over SSH (skill remote-host, step 6).
#
#   bash probe_remote.sh <ssh-alias>
#
# Prints host, GPUs and their current load, the users of GPU processes, scheduler, RAM,
# filesystems, home usage, conda envs and internet reach. Changes nothing on either host.
# Requires non-interactive login (BatchMode); set that up first (SKILL.md steps 1-5).
set -uo pipefail
alias_="${1:-}"; [ -n "$alias_" ] || { sed -n '2,8p' "$0"; exit 2; }

echo "# probe of '$alias_' from $(hostname) at $(date '+%F %T %Z')"
ssh -o BatchMode=yes -o ConnectTimeout=15 "$alias_" 'bash -s' <<'REMOTE'
sec() { printf '\n## %s\n' "$1"; }
sec "host";       hostname; . /etc/os-release 2>/dev/null && echo "$PRETTY_NAME"; uname -r
sec "cpu / ram";  echo "logical cores: $(nproc)"; free -g | head -2
sec "gpus"
if command -v nvidia-smi >/dev/null; then
  nvidia-smi --query-gpu=index,name,memory.total,memory.used,utilization.gpu --format=csv
  nvidia-smi | sed -n '3p'
  sec "gpu process owners (count, user)"
  for p in $(nvidia-smi --query-compute-apps=pid --format=csv,noheader | sort -u); do
    ps -o user= -p "$p"
  done | sort | uniq -c
  sec "gpu topology"; nvidia-smi topo -m 2>/dev/null | head -12
else
  echo "no nvidia-smi"
fi
sec "scheduler";  for c in sbatch squeue qsub bsub; do command -v $c; done; echo "(none listed = no scheduler found)"
sec "filesystems"; df -h -x tmpfs -x devtmpfs -x squashfs -x overlay 2>/dev/null
sec "home usage"; echo "HOME=$HOME"; du -sh "$HOME" 2>/dev/null; du -sh "$HOME/.cache/huggingface" 2>/dev/null
sec "python / conda"; command -v python3 conda uv 2>/dev/null; ls "$HOME"/miniconda3/envs "$HOME"/anaconda3/envs 2>/dev/null
sec "internet";   for u in https://huggingface.co https://pypi.org https://github.com; do
  printf '%-26s %s\n' "$u" "$(timeout 10 curl -sI -o /dev/null -w '%{http_code}' "$u" 2>/dev/null || echo unreachable)"
done
REMOTE
rc=$?
[ $rc -eq 0 ] || echo "!! ssh failed (rc=$rc): check the alias and key login (SKILL.md step 5)" >&2
exit $rc
