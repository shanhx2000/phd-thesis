# CEI-01 — GPU 0 on halo and lighthouse is reservable and preemptible

**Lab file** (see `README.md` in this folder). Synced from the agent template.

Terms: **CEI** = the lab that runs these servers. **Preemptible** = a job can be killed at any
moment to free the GPU for someone else. **SIGKILL** = the kill signal that cannot be caught,
handled or delayed; **SIGTERM** = the default signal of `kill`, which a process may handle.
**Exit 137 / 143** = what a shell reports for a process killed by SIGKILL (128 + 9) or
SIGTERM (128 + 15). **Lease** = a GPU reservation made with `agents/scripts/gpu_lease.sh` (`G03` §3).
**Pipeline split** = one model spread over several GPUs, for example with accelerate's
`device_map`.

## 1. Scope

- **Applies to:** GPU 0 on the CEI servers **halo** and **lighthouse**
  (`lighthouse.egr.duke.edu`). GPUs 1 and up on those servers are unchanged.
- **Does not apply to** any other host, for example a development host such as `hl279-cmp-04`.
- Each repo records the SSH alias and hostname of each server in `R02` §8. halo's hostname was
  not recorded when this file was written; add it there when the connection is set up.

## 2. The rule

Set by Zishan for CEI; reached this template through a lab member on 2026-10-19.

- With no reservation, GPU 0 is used as a normal shared GPU.
- Exclusive access is reserved by contacting Zishan (private message or email).
- **Once a reservation is confirmed, every job on GPU 0 is killed immediately, with no grace
  period.** There is no notice before the kill.
- An exclusive session is generally limited to 6 hours. If others are waiting, the GPU passes to
  the next user. Otherwise the session may continue.
- In the rule's own words: "GPU 0 is a preemptible shared resource. Please save checkpoints
  regularly and manage your jobs accordingly. Avoid running long, non-interruptible jobs on
  GPU 0. Running jobs may be terminated without prior notice due to reservations, and any unsaved
  progress may be lost."

## 3. What agents do on these servers

1. **Treat GPU 0 as able to vanish at any second.** The rule does not say which signal is used.
   Plan for SIGKILL: no signal handler, `finally` block, `atexit` hook or final write runs, so
   only what is already on disk survives. A SIGTERM (exit 143) may arrive instead; on
   2026-10-19 a job on lighthouse GPU 0 ended that way, cause unconfirmed.
2. **Put only two kinds of job on GPU 0:**
   - a **short** job, roughly under 1 hour, such as a smoke test;
   - a **resumable** job that saves its progress at least every ~30 minutes and skips finished
     work when restarted. A kill then costs one restart plus at most ~30 minutes.

   Run everything else on the other GPUs.
3. **One part on GPU 0 makes the whole job preemptible.** A pipeline split over GPUs 0, 2 and 3
   dies completely when GPU 0 is taken back. Leave GPU 0 out of multi-GPU jobs unless the job is
   resumable as in item 2.
4. **Save results as they are produced**: per chunk, per task, per config. Do not save only at
   the end. A result written only when a 6-hour job finishes is lost in a preemption.
5. **Make the launcher able to leave GPU 0 out.** A launcher that picks GPUs by free memory will
   often pick GPU 0: it is the GPU people avoid, so it is often the emptiest. Give the launcher an
   exclusion list (for example `EXCLUDE_GPUS=0`) and use it for every long job. Whether the
   exclusion is on by default is a repo decision; record it in `R01`. A rule kept only in prose
   gets skipped (`G03` §3), so the launcher is where it belongs.
6. **Recognise a preemption.** The job disappears with exit 137 (SIGKILL) or 143 (SIGTERM) and
   no traceback in its log. Do not debug it as a crash. Do not restart it on GPU 0 right away: a reservation can hold the GPU
   for about 6 hours. A job queue should treat exit 137 from a job that used GPU 0 as "retry
   later, on other GPUs", not as a failure, for exit 137 and 143 alike. Write the event into the
   run's log or notes.
7. **A lease does not protect against a reservation.** `gpu_lease.sh` cannot see reservations,
   and the server does not announce them.
8. **Agents never request a reservation.** Contacting Zishan is the human's decision. If a run
   needs exclusive use of GPU 0, say so to the human and let them arrange it.
