---
name: gpu-job
description: Launch a job on a shared GPU host safely - lease the GPU with agents/scripts/gpu_lease.sh, attach the real PID, guard long jobs so a crash frees the GPU, and do CPU work instead of polling when nothing is free. Use before running anything with CUDA, training, evaluation, profiling, or "run this on a GPU".
---

# gpu-job

The rules and the reasons are `G03` §3; this is the procedure. Both tools ship in this repo:
`agents/scripts/gpu_lease.sh` and `agents/scripts/lease_guard.sh`. They coordinate only with
repos that resolve to the **same lease directory** — check once per host (§0).

## 0. Once per repo: confirm the lease directory

```bash
bash agents/scripts/gpu_lease.sh where     # lease dir + host board path
```

Run the same command in a sibling repo on this host. If the directories differ, set
`GPU_LEASE_DIR` in `agents/local.env` to the one already in use and record it in `R02` §2.

## 1. Interactive / short job

```bash
L=agents/scripts/gpu_lease.sh
export AGENT_NAME=<repo>-<task>

bash $L status                            # who holds what + real VRAM. Trust VRAM over leases.
G=$(bash $L free <GB> <max_util%>) || G=""
if [ -z "$G" ]; then
  echo "no GPU free -> do CPU work (agents/todo/ or the host board); do NOT poll"
else
  bash $L claim $G 120 "$AGENT_NAME: <task>"
  CUDA_VISIBLE_DEVICES=$G <command> > <logfile> 2>&1 &
  bash $L attach $G $!                    # the REAL job PID, not a wrapper shell
  # ... when done:
  bash $L release $G
fi
```

`<GB>` is the **measured peak** of this job, not a guess. Unknown? Measure it on a short run
first. Under-reserving leaves the card looking partly free and someone lands on you.

## 2. Long job: short TTL + guard

Do not claim a TTL as long as the job; a job that dies in hour 1 would block the GPU for the
rest. Claim a short TTL and start a guard (same `AGENT_NAME`, or it cannot release):

```bash
setsid nohup bash agents/scripts/lease_guard.sh $G <job-pid> 180 300 >> guard.log 2>&1 &
```

It renews while the PID lives and releases within ~5 s once it dies, including after SIGKILL.
**Watch the real job PID**, not a wrapper.

## 3. Put it in the launcher

A lease step that lives in a README gets skipped — it was, by the agent that wrote the README.
Any script that launches GPU work does the lease itself and fails loudly without one:

```bash
# in <launcher>.sh  --  usage: NEED_GB=12 RUN=<name> OUT=<dir> bash <launcher>.sh <command...>
root="$(git rev-parse --show-toplevel)"
L="$root/agents/scripts/gpu_lease.sh"; GD="$root/agents/scripts/lease_guard.sh"
: "${AGENT_NAME:?export AGENT_NAME first}"
G="${GPU:-auto}"
[ "$G" = auto ] && { G=$(bash "$L" free "$NEED_GB" 50) || { echo "no free GPU" >&2; exit 3; }; }
bash "$L" claim "$G" 60 "$AGENT_NAME: $RUN" || exit 3
mkdir -p "$OUT"
CUDA_VISIBLE_DEVICES=$G "$@" > "$OUT/run.log" 2>&1 &
pid=$!
bash "$L" attach "$G" "$pid"
setsid nohup bash "$GD" "$G" "$pid" 60 300 >> "$OUT/guard.log" 2>&1 &
echo "GPU $G, pid $pid, log $OUT/run.log"
```

List launchers that already do this in `R01` §3.2, so agents use them instead of raw commands.

## 4. Multi-GPU

Take more than one GPU only with the human's agreement (`G03` §1). Respect the host topology in
`R02` §1 — prefer GPUs on the same PCIe switch for anything communication-heavy.
`lease_guard.sh` takes a comma list (`0,1`).

## 5. Never

- Point one repo at a different lease directory from its siblings on the same host.
- Break someone else's lease without the human's say-so (`FORCE=1` exists for the human).
- Sit in a loop waiting for a GPU.
