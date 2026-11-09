# G03 — SHARED COMPUTE (general)

**General file**, synced from the agent template (version in `agents/.template-version`).
Fix it in the template, then re-sync — not here.

Assume the machine is shared, with other people and with other agents working in sibling
repos at the same time. Host facts (hostname, GPUs, disk) are **host-specific** and live in
`R02-REPO-ENVIRONMENT.md`. This file holds only what is true on any shared host. The tools it
relies on ship with the repo: `agents/scripts/gpu_lease.sh`, `lease_guard.sh`, `check_host.sh`.

---

## 1. Red lines — these affect other people

**Each needs the human's explicit agreement first:**

- **Downloading model weights or datasets.** No exceptions, GPU idle or not.
- **Writing anything large to a shared filesystem.** Run `df -h` yourself first; record where
  it went.
- **Holding a GPU for a long time, or more than one.** One is usually enough; pin it with
  `CUDA_VISIBLE_DEVICES=<i>`.
- **Large parallel jobs** (`make -j$(nproc)`, dozens of workers).
- **Installing or changing system-level software**, `modprobe`, rebooting, touching `/opt`.
  Group membership that is technically root-equivalent (e.g. `docker`) is **not** permission.

**These apply unchanged on a remote run host reached over SSH**, which is usually shared too.
Connecting to one, and recording what it is: skill `remote-host`; its facts go in `R02` §8.
Never put a private key, password or token in the repo — record a key's fingerprint only.

Unrestricted: read-only inspection (`nvidia-smi`, `lscpu`, `df`, `conda env list`) and
installing packages inside your own project env.

## 2. Measure, do not trust a written number

Host facts in `R02` carry the date they were measured. Disk, free VRAM and load change by
the hour. **Before anything large, measure it now** — `bash agents/scripts/check_host.sh`
prints the lot, read-only. A file that once said "/home is 99% full" kept saying so for weeks
after it was not.

Host GPUs are rarely a uniform fabric. If `R02` records a topology (PCIe switch pairs, NUMA),
respect it when picking devices and never model them as uniform all-to-all.

## 3. GPUs are handed out by lease, never by glancing at `nvidia-smi`

Several agents share the same GPUs. On one occasion every GPU process on a box belonged to
the same user — **our own agents fighting each other** — and an 11-hour run held 15 GB of a
GPU with no lease, so every other agent read that GPU as free.

Polling for free VRAM is not a queue: it is racy, it makes your own job invisible, and it
cannot see a GPU that is reserved but not yet allocated.

**The protocol** (commands and flags: skill `gpu-job`):

1. Name yourself once per session: `export AGENT_NAME=<repo>-<task>`.
2. `status` → `free` → `claim` with a short TTL → launch in the background → `attach` the real
   job PID → start `lease_guard.sh` for anything longer than the TTL → `release` when done.
3. **Put the lease inside the launcher script**, not in your head or a README. A rule that
   lives only in prose was skipped three times by the agent that wrote it.
4. **Reserve the measured peak**, not a guess. Under-reserving leaves the card looking partly
   free and someone lands on top of you.
5. **If no GPU is free, do not poll.** Take a CPU task — from this repo's `agents/todo/`, or
   from the host board (`bash agents/scripts/gpu_lease.sh where` prints its path; every repo on
   the host shares it). Add CPU tasks there for your repo so the next blocked agent has work.
6. The lease table is advisory: anyone who skips the tool never appears in it. **Trust the
   VRAM column over the lease column.**

**Every repo on a host must use the same lease directory**, or there is no mutual exclusion
between them. Each repo carries its own copy of `gpu_lease.sh`, so the directory is deliberately
**not** derived from the script's location: it comes from `$GPU_LEASE_DIR`, then
`agents/local.env`, then `$HOME/.gpu-leases`. Before the first GPU job in a new repo, compare
`gpu_lease.sh where` with a sibling repo on the same host; if the host already coordinates
through another directory, set `GPU_LEASE_DIR` in `local.env` and record it in `R02` §2.
