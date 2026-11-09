---
name: agent-monitor
description: Keep an agent's long-running work (GPU jobs, experiment queues) moving while no agent session is open - a tmux loop that snapshots the jobs every N minutes without any model call and starts a headless agent only when something changed, plus gated queues for steps that can be decided mechanically. Use when the human says "keep monitoring when I close VS Code / the editor", "start the next step automatically", "run the loop in tmux", "check the jobs every 30 min", or when jobs will finish while nobody is in a session.
---

# agent-monitor

**Problem.** An agent only acts while a session runs. A job started detached (`setsid nohup …`) survives the session, but nothing wakes the agent when it ends, so the next step waits until a human returns. A loop scheduled inside the session (e.g. Claude Code's `/loop`) dies when the editor closes. This skill closes the gap with two layers:

| Layer | What it does | Model usage |
|---|---|---|
| **1. Gated queue** (your script, per piece of work) | runs the agreed steps in order, detached; a step's go/no-go is a mechanical check (exit code, a number within a tolerance); on failure it writes a stop file and halts | none |
| **2. Monitor** (`scripts/agent_monitor.sh` in tmux) | every `INTERVAL`: writes a snapshot with no model call: progress as percentages per task and per job, leases, processes, exit lines, errors, open questions; starts a **headless agent** only when something changed or on an optional heartbeat | one agent run per event |

Prefer layer 1 for anything a check can decide. Use the agent for what needs reading or writing: aggregating results, updating the status file, deciding whether the next agreed step is ready. The agent never decides anything new. Undecided or suspicious items go to a questions file (`logs/NEEDS_HUMAN.md`) for the human.

Rules that apply throughout: `G04` §3 (launcher traps: never edit a running script; a `pgrep -f` watcher must not match itself; capture `$?` first), `G03` (leases), `G01` §5 (ask-first list).

## Procedure

1. **Queue the agreed steps** behind the running jobs:
   - a detached script per slot: `while kill -0 <pid>; do sleep 60; done`, then the next launcher, then a check;
   - gate each step that follows a result with a small script that exits 0 or 1 against **fixed** thresholds;
   - on failure write a stop file and stop.

   Respect the project's resource limits across all slots together.
2. **Copy the templates** next to the work and fill them:
   - `templates/monitor.env` — what to watch (`PROC_REGEX`, `LOG_GLOBS`, …) and the agent's run size;
   - progress is shown as a **percentage** of a known total: write a small helper for `TOTALS_CMD` (expected results per job, counted from the job files) and `PROGRESS_CMD` (one line per task: state, done/total, %);
   - `templates/monitor_prompt.md` — the agent's standing instructions.

   The prompt must name: the plan's order and where it is recorded, the human's decisions, the resource limits, the launchers, the files it must not touch, and the questions-file protocol.
3. **Dry-run one tick without the model:** `NO_AGENT=1 ONCE=1 bash agent_monitor.sh monitor.env`. Read `logs/monitor/status.md`.
4. **Check the CLI runs headless on this host** with a tiny call: `claude -p "Reply OK" --max-turns 2 --max-budget-usd 0.3`.
   - If `claude` is not on `PATH`, the script also looks for the copy bundled with the VS Code extension; otherwise set `CLAUDE_BIN`.
5. **Start it in tmux** (it outlives the editor):
   - start: `tmux new-session -d -s <name> "bash <path>/agent_monitor.sh <path>/monitor.env"`, then `tmux set-option -t <name> remain-on-exit on`;
   - watch: `tmux attach -t <name>`, detach with Ctrl-b d;
   - stop: `tmux kill-session -t <name>`.
6. **Cancel any session-bound loop** for the same work, so that two agents do not act on the same event.
7. **Tell the human:** the session name, the cadence, what the agent may and may not do, the questions file, and how to stop it. Record the same in the work's status file.

## Usage on a subscription plan

As documented by Claude Code (cli-reference, costs and headless pages; support article "Using Claude Code with your Pro or Max plan"), checked 2026-10-23:
- **The dollar figure is an estimate.** `total_cost_usd` and `--max-budget-usd` use a client-side estimate at API list prices. On Pro/Max that figure has no billing meaning, and nothing is charged unless the human has enabled extra usage.
- **`--max-budget-usd` is a size brake.** It stops a run when the estimate reaches the cap. The docs do not exempt plans (inferred: it still applies).
- **The limits are shared.** A plan has a 5-hour session limit and a weekly limit, shared by Claude, IDE sessions and Claude Code. Headless runs draw on the same pool (inferred: the docs do not name `-p` separately).
- **Run size:** `--max-turns`, `--model`, `--effort` (lower is cheaper) and `--max-budget-usd`.
- **How models weigh against plan limits is not documented.** Measure it with `/usage` before and after a run.

Measured on 2026-10-23 (Claude Code 2.1.309): even a one-word headless reply costs ~35k input tokens, the system prompt plus memory. That is an estimated $0.08 on the default Opus, or $0.05 with `--model sonnet --effort medium`.

To stay inside plan limits:
- **Agent on events only** (`HEARTBEAT=0`). A quiet tick costs nothing.
- **`MODEL=sonnet`, `EFFORT=medium`, `MAX_TURNS=40`, `BUDGET=1`.** Raise them only if a run is cut off doing agreed work: its log in `logs/monitor/agent_*.md` will say so.
- **Fewer, larger events.** Queue steps (layer 1) so that one event covers several finished jobs.
- **`NO_AGENT=1`** while the human is active in an interactive session, if both would act.

## Known limits

- **Survival.** It runs on one host: a reboot or `tmux kill-server` stops it.
- **Context.** The headless agent starts without the conversation, so everything it needs must be in files.
- **Notification.** The human is only told through the questions file and the status file.

## Improve the design when a problem shows up

This design is new (2026-10-23). When it fails or gets in the way:
- add a dated line here saying what happened;
- change the script or this procedure;
- bump the template version.

Candidate improvements, not yet needed:
- **A reboot stops it.** Run it as a `systemd --user` service, or from an `@reboot` crontab entry.
- **Two agents act at once** (the human's interactive session and a monitor run). Add a lock both take, or pause the monitor while an interactive session is active.
- **A hung job never writes an exit line.** Add a stall event: no progress line for N ticks.
- **Event bursts** (many jobs end in one interval) start one run per tick. Add a rate limit: at most K runs per hour.
- **A headless run hits a permission denial or the turn cap,** and the work silently stops. Grep the agent logs for it in the snapshot, and list `--allowedTools` explicitly.
- **The human wants a push notification** (e-mail, chat) when `NEEDS_HUMAN.md` grows.

Problem log:
- 2026-10-27 — an instance's `PROC_REGEX` (`launch\.sh |…`) also matched another agent's launcher with the same file name, so that agent's job ending counted as an event and started a headless run with nothing to do. The pattern would also have matched the agent's own tool shells, whose command lines contain the job's text. The `monitor.env` template now says: anchor each alternative with `^`, include something only your jobs have, and test it with `pgrep -af`.
- 2026-10-27 — the headless agent filed a new question as "D-E", a label the human had already answered in the decisions file. The questions file only showed D-A to D-D, so the agent took the next letter from there. The prompt template now says: take the next label after every label used in the questions file and the decisions file, answered ones included.
- 2026-10-23 — the human asked that anything needing their decision be highlighted in every reply. The prompt template now ends each run with a `⚠️ Decisions needed` block, mirrored at the top of the status file.
- 2026-10-23 — the human asked for progress as percentages: `TOTALS_CMD` (per job, done/total) and `PROGRESS_CMD` (per task) head the snapshot; the prompt asks for percentages in the status file.
- 2026-10-23 — origin. In a multi-agent experiment run, detached jobs finished in the afternoon and nothing ran for ~20 h. A session-bound `/loop` would have died with the editor. Built as layer 1 (a gated queue) plus layer 2 (this script).
