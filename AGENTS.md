# AGENTS.md — start here

Entry point for **every coding agent** working in this repo (Claude Code, Codex, Cursor,
Copilot, Gemini CLI, …) and for any human who wants to know how agents are told to behave.
`CLAUDE.md` only imports this file, so there is a single copy of the rules.

Everything agent-related lives in [`agents/`](agents/). Nothing in it is specific to one
agent vendor.

---

## 1. Read before doing anything

1. [`agents/instructions/R01-REPO-GUIDE.md`](agents/instructions/R01-REPO-GUIDE.md) — what this
   project is, its layout, and its local hard rules. **Repo-specific rules win over general ones.**
2. [`agents/instructions/G00-INDEX.md`](agents/instructions/G00-INDEX.md) — the general rules,
   and which of them apply to the task in front of you. `G01` and `G02` always apply.
3. [`agents/instructions/R02-REPO-ENVIRONMENT.md`](agents/instructions/R02-REPO-ENVIRONMENT.md)
   — env, paths, host, and the shared GPU lease tool, before you run anything.
   If anything runs on a server of the CEI lab (halo, lighthouse), also read
   [`agents/instructions/CEI/`](agents/instructions/CEI/README.md): rules the lab sets for its servers.
4. If the task matches a skill in [`agents/skills/`](agents/skills/README.md), **load that
   skill and follow it** instead of improvising.

## 2. The rules that cost the most when broken

Each is stated in full in the file named; this list exists so they are seen first.

1. **Conclusions first; verified vs. inferred marked everywhere.** Quote sources, never
   upgrade a hedged claim. (`G01` §3)
2. **Name the paths you stage.** Never `git add -A` / `-u` / `.` — other agents' unfinished
   work is in the tree. (`G06` §2)
3. **No comparison with an unpinned axis.** Never select a cell with `min()` / "best of" over
   axes you are not reporting; one protocol per table. (`G05`)
4. **Ask before**: downloading weights or datasets, writing anything large, holding a GPU,
   adding a top-level directory, touching anything marked read-only in `R01`. (`G03`, `G01` §5)
5. **Lease a GPU before using it**, from inside the launcher, never by eyeballing
   `nvidia-smi`. If none is free, do CPU work instead of polling. (`G03`, skill `gpu-job`)
6. **Read the authoritative artifact, not the convenient one** — the reference run's log,
   not the repo's `run.sh`; the paper, not the README. (`G01` §4)
7. **English** for code comments, terms and prose; define every abbreviation in the file
   that uses it. (`G02`)
8. **A number in chat is a published number.** The same rules apply to it as to a report.

## 3. Where your output goes

| You produced… | It goes in | Named |
|---|---|---|
| reusable knowledge — a trap, a tool's real limit, a root cause | `agents/notes/` | `Notes-NNN-<slug>.md` |
| the result of one task | `agents/reports/` | `Reports-NNN-<slug>.md` (+ `figures/Reports-NNN/`) |
| something still to be done | `agents/todo/` | `TODO-NNN-<slug>.md` |
| machine-gathered research material | `agents/research/` | via skill `auto-research` |
| a prompt for launching another agent | `agents/prompts/` | `NN-<slug>.md` |
| a run list shared with other agents | the work's dated dir, or `agents/boards/` | via skill `task-board` |
| jobs that must keep moving while no session is open | the work's dir + a tmux session | via skill `agent-monitor` |
| a script someone will run twice | `agents/scripts/` | — |

Get the next free number with `bash agents/scripts/next_number.sh <notes|reports|todo>`.
Full rules: `G01`.

## 4. When you finish

Say what you did, how far it was verified, and what you did **not** do and why. Link every
new file from somewhere a person already reads. Put leftovers in `agents/todo/`.
