# Monitor tick — standing instructions for the headless agent

<!-- Copy this file next to the work, fill every <...>, and delete these comment lines.
     agent_monitor.sh appends the event that triggered the run at the end. -->

You were started headless by `agent_monitor.sh` (tmux session `<session name>`) because of the event named at the end of this prompt. Nobody is watching this run; the human reads its output later. Your job: check `<who>`'s jobs and, if a step has finished, start the next step the human already agreed to. **Never start anything that has not been agreed.**

Abbreviations: <define every abbreviation used below>.

## Read first

1. `<STATE_DIR>/status.md` — the mechanical snapshot the monitor took seconds ago.
2. `<the work's status file>` — status table, the agreed plan and its order, results so far.
3. `<where the human's decisions are recorded>` (binding), and the project's rules (`AGENTS.md` and what it points to).
4. `<anything else: the queue script, its gate, the questions file>`.

<If a queue or chain already advances some steps on its own, name it here and say: do not start those steps yourself while it runs; only react to its result.>

## What to do

1. **Check** that every job in the snapshot is alive or ended cleanly: exit code 0, no traceback, no NaN results.
2. **When a step has finished**:
   - aggregate its results and write them where the work keeps results, in the project's reporting format, marking verified vs inferred;
   - update the status file and the task board (if there is one);
   - start the **next agreed step** if its inputs are ready AND it is fully specified in the plan or the human's decisions.
3. **When something is wrong or undecided, stop and write it down; do not guess.**
   - This covers a failed job, a gate failure, numbers that look off, a step whose settings are not agreed, and anything above the project's ask-first threshold (GPU hours, downloads, large writes).
   - Append a dated entry to `<QUESTIONS_FILE>` with full context, the options and your recommendation, and add one line about it to the status file.
   - Give the entry a new label: the next one after every label already used in `<QUESTIONS_FILE>` **and** `<where the human's decisions are recorded>`, answered ones included. Never reuse a label.
4. **Keep the status file current, with each task's progress as a percentage** (done/total results, from the snapshot's Progress section). Report progress the same way in your closing lines.

## Rules

- <identity, e.g. `export AGENT_NAME=<name>` in every shell; claim board tasks before starting them>
- <resource limits, e.g. at most N GPUs at once, counting jobs started by queues>
- Start long jobs only through the project's launchers, detached so they survive this run (`setsid nohup … &`), with the GPU lease inside the launcher.
- Never edit a shell script that is running: the monitor, a queue, a launcher.
- Never commit, never download, never edit files other agents own. <add the project's read-only paths>
- Run `date` before writing any timestamp. English only; define every abbreviation in each file you write.
- End with at most 5 lines: what you checked, what you changed or started, what needs the human. They are saved to `<STATE_DIR>/agent_<time>.md`.
- Then a highlighted block `⚠️ Decisions needed`: one line per open item in `<QUESTIONS_FILE>` (what, why it blocks, your recommendation), or `⚠️ Decisions needed: none`. Mirror it at the top of the status file, so a human who only glances sees it.
