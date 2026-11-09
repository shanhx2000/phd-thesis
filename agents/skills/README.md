# agents/skills/ — procedures for one kind of task

A skill is loaded when the task matches it, not read every session (`G00`). Each one is a
folder with a `SKILL.md` whose YAML front matter (`name`, `description`) says when to use it.
This is the open Agent Skills layout, so the same folder works for any agent that supports it:
Claude Code finds these through the `.claude/skills -> ../agents/skills` symlink; for any other
agent, point it at this directory or tell it "follow `agents/skills/<name>/SKILL.md`".

| Skill | Use it when | Writes to |
|---|---|---|
| [`paper-survey`](paper-survey/SKILL.md) | filing, reading, comparing or auditing papers; a literature survey | the papers dir from `local.env`, `agents/reports/` |
| [`auto-research`](auto-research/SKILL.md) | "has anyone done X", "find papers on X", broad web research on a question | **only** `agents/research/` |
| [`reproduce-paper`](reproduce-paper/SKILL.md) | reproducing a published result or someone else's run | the project's repro dir, `agents/notes/`, `agents/reports/` |
| [`explore-codebase`](explore-codebase/SKILL.md) | sizing up a third-party repo, simulator or tool before using it | a clone dir (not in git), `agents/notes/` |
| [`gpu-job`](gpu-job/SKILL.md) | launching anything on a shared GPU | a launcher script, the host's lease dir |
| [`remote-host`](remote-host/SKILL.md) | connecting to a remote run host over SSH (key, config alias, verify, probe) | `~/.ssh/config` (after saying so), `R02` §8 |
| [`decision-table`](decision-table/SKILL.md) | a batch of proposals the human must approve row by row | `agents/reports/` |
| [`decision-log`](decision-log/SKILL.md) | the human is dictating a design step by step | one `agents/notes/` log |
| [`task-board`](task-board/SKILL.md) | one multi-task request split between two or more agents: a shared run list with atomic claims, dependencies, and the human's answers recorded once | the board's own dir (the work's dated dir, or `agents/boards/`) |
| [`agent-monitor`](agent-monitor/SKILL.md) | jobs will finish while no agent session is open: gated queues plus a tmux loop that snapshots the jobs and starts a headless agent only on events | the work's dir (`monitor.env`, `monitor_prompt.md`, `logs/monitor/`), a tmux session |

Third-party skills switched on for this repo are listed, with source, commit and license, in
[`THIRD-PARTY.md`](THIRD-PARTY.md). Instructions win over them (`G00`, Precedence).

## Rules for skills

- **A skill links to instructions; it does not copy them.** "Mark verified vs inferred
  (`G01` §4)" — not a paraphrase of `G01` §4.
- **Project specifics stay out of the skill.** Paths and settings come from
  `agents/local.env` (machine-read) and `R01` §3.2 (the explanation). A skill that names one
  project's directories cannot be re-synced to the next project.
- **Scripts inside a skill find the repo root from their own resolved path**
  (`readlink -f`), so they work through the `.claude/skills` symlink and from any cwd.
- **General skills are fixed in the template and re-synced.** A repo-only skill is fine — add
  it here with a row in this table and it is left alone by the sync, as long as its name does
  not collide with a template skill.
- **When a human corrects how a task is done, update the skill** — not just your memory of
  the session. Date the change and keep the reason in one line.

## Adding a skill

```
agents/skills/<kebab-name>/
├── SKILL.md          front matter + the procedure (keep it under ~300 lines)
├── reference/        longer material loaded only when SKILL.md points to it
├── scripts/          helpers; resolve the repo root from their own path
└── templates/        files the scripts copy and fill
```

Front matter:

```yaml
---
name: <kebab-name>
description: <what it does, when to use it, and the trigger phrases a user would say>
---
```

## Third-party skills

Written outside this project, copied in at a pinned commit, listed in `THIRD-PARTY.md`.
In the template they are links into `agents/vendor/`, where each source is saved in full; in
a repo they are plain copies. Switch them on and off, edit or update them **in the template**
(`agents/vendor/README.md` there), then re-sync; an edit made only in a repo is overwritten at
the next sync, like any template skill.
