# G04 — EXPERIMENTS (general)

**General file**, synced from the agent template (version in `agents/.template-version`).
Fix it in the template, then re-sync — not here.

How results get reported is `G05`. Reproducing someone else's result has its own procedure:
skill `reproduce-paper`.

---

## 1. One experiment = one config + one output directory

Name output directories `<YYYYMMDD>-<slug>/`. **Copy the config that was actually used into
the output directory.** When command-line flags override the config, dump the *effective*
configuration, not the original file — otherwise nobody can tell two weeks later how a number
was produced.

## 2. Seeds

Anything stochastic — search, sampling, shuffling, initialisation, workload generation —
takes its seed **from the config**. Never from the clock.

## 3. Long jobs

Run them in the background with a logfile; never hold the foreground waiting. On a GPU,
lease it and attach the job PID (`G03`, skill `gpu-job`).

- **Never edit a shell script while it is running.** bash reads a script incrementally, so a
  queue or launcher that is edited mid-run executes a mix of the old and the new text. Write
  the change to a new file and start that.
- **A watcher that waits on `pgrep -f <pattern>` must not match itself.** If the pattern text
  appears in the watcher's own command line (a heredoc counts), it waits forever. Use the
  bracket form, e.g. `pgrep -f "[m]y_job.py"`.
- **Capture an exit code before anything else runs.** In `echo "$(date) exit $?"`, the `$?`
  belongs to `date`. Write `wait $PID; rc=$?` first.
- **A detached job does not wake the agent that started it.** If its end should start the next
  step, queue that step behind it (a gated, detached queue) or run skill `agent-monitor`. Do not
  rely on a loop inside the agent's session: it dies when the editor closes.

## 4. Get the verdict loop short before running anything long

Before a multi-hour run, find a configuration that answers "is this working?" in **under
~15 minutes** — a few layers, a few chunks, a small model, a synthetic input. One project cut
a 5-hour verdict to 15 minutes with a `--max_layers 3` flag, and only then found the bug.

## 5. Check the thing you care about, not its proxy

- **"Loss is going down" is not "the parameters are learning."** Inspect the parameters
  directly: assert they moved from their initialisation. A loss curve looked fine while 31 of
  32 layers were silently untrained.
- **Before calling something a bug, check the reference behaviour at the same point.** A
  `nan` that looked like our bug was in the authors' own log at the same iteration — it was
  an expected overflow the scaler skips. Three hypotheses were chased before anyone looked.
- **Make the check a script that fails loudly**, not a step you remember (`G01` §5.6).

## 6. Before trusting your own result

- Re-run with a second seed before reporting a difference as real.
- Where the comparison is against a null or shuffled version of the input, **build the null
  from the same sampled population as the measurement**. Mismatched populations have produced
  false "real signals" more than once.
- **If the result is surprising, suspect the comparison first** (`G05` §3). Every withdrawn
  claim so far was interesting precisely because it was wrong.
- **A negative result is a result.** Write it down with the same care; otherwise the next
  agent repeats it.

## 7. Reporting assumptions

For anything modelled or simulated, state the assumptions **with** the result: the bandwidth
model, how batching is organised, whether fixed overheads are counted. A simulator's numbers
mean something only inside its assumptions. Say which numbers are measured and which modelled,
in the same table.
