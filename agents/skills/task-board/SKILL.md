---
name: task-board
description: Split one multi-experiment request between two or more agents without duplicated or colliding work - a shared run list (tasks.tsv + BOARD.md) with atomic claims, dependencies, blocking questions to the human recorded once, and a self-contained hand-off prompt. Use when the human says "set up a task list / run list so another agent can collaborate", "split this with another agent", "queue these experiments for agents", or when parallel agents would otherwise pick the same task.
---

# task-board

One request, several agents, one list. The board answers three questions at any moment, mechanically:
- **who holds which task**;
- **what is still blocked, and on what**;
- **what the human already decided.**

It does not hand out GPUs; the lease tool does (`G03`, skill `gpu-job`).

Built from a real hand-off (2026-10-21). One agent kept the human-facing deck and the long sweeps; a second agent took the code-heavy experiments. Both worked from the same prompt.

## Layout

A board is a self-contained directory; `scripts/new_board.sh` creates it:

```
<board dir>/            the experiments' dated work dir (G01 §3), or agents/boards/<YYYYMMDD>-<slug>/
├── PROMPT.md           why + rules + definitions: the brief an agent reads first
├── BOARD.md            roles, working rules, the contract per task, the questions Q1..Qn
├── tasks.tsv           one row per claimable task: id, deps, blocked_on, GPU-h, owner, title
├── board.sh            its own copy: list / ready / claim / note / done / fail / release / decide
├── DECISIONS.md        the human's answers, appended by `board.sh decide`
├── board/<id>/         live state: owner, notes, done (a claim is an exclusive create of owner)
├── decisions/<Qn>      one file per answered question
└── jobs/               ready-to-launch job files
```

## Coordinator: setting a board up

1. **Scaffold.** `bash agents/skills/task-board/scripts/new_board.sh <dir> <your AGENT_NAME>`.
2. **Find what already exists before listing anything.** Search the repo for finished runs, partial results and existing code that covers part of the request. List them in `PROMPT.md` §2 with paths and dates.
   - On the first board this caught two things. Uniform-quantization runs for one experiment's baseline already existed. Half the cells of another sweep were already on disk, so its job files skip them.
3. **Write `PROMPT.md`.** It holds the verbatim request, what exists, each experiment's design and harness, the protocol, the deliverables and the questions. It must stand alone (`agents/prompts/README.md`): the worker has read nothing else.
4. **Cut the work into claimable tasks in `tasks.tsv`.** One task means one owner, one deliverable, and at most about half a day.
   - IDs are grouped by experiment (E1a, E1b, …) and never reused.
   - **Code before runs:** "implement + tests" is its own task, and the runs depend on it.
   - **Aggregation is its own task,** owned by the coordinator, depending on the runs it aggregates.
   - **GPU-h comes from a measured per-unit time under the parallel load it will really see.** Per-cell time doubled when three lanes shared one host.
5. **Write the questions** (BOARD.md §4). Ask one decision per question, with its options and their consequences. Each blocks specific task ids, so `ready` hides those tasks until the answer is recorded. Ask the human one per turn (the habit of skill `decision-table`).
6. **Write the contracts** (BOARD.md §5): for every id, *what exactly* (command or job file) and *done when* (a path that exists and a check it passes). Put job files in `jobs/` so whoever claims a task can launch it without re-deriving anything.
7. **Seed the state.** Claim the tasks that are already running under your name, and mark finished ones done with their result path. A board that shows running work as `todo` invites a duplicate run.
8. **Test the rules once** on a scratch copy (`cp board.sh tasks.tsv DECISIONS.md /tmp/x/`): a second agent cannot claim a held task, a task with an open dependency or question cannot be claimed, and only the owner can finish or release. Then delete the copy.
9. **Hand the human the launch prompt**: `agents/prompts/02-collaborate-on-board.md`, filled in.

## Worker: joining a board

1. Read `PROMPT.md`, then `BOARD.md`, to the end. `export AGENT_NAME=<repo>-<role>`.
2. `bash board.sh ready`; claim one task; work; `bash board.sh done <id> "<headline>" <path>`.
3. Ask the human the open questions, one per turn, and record each with `bash board.sh decide Qn "<answer, quoted>"`.
4. Leave notes, not edits. A bug in another agent's output is a `note` on its task. Proposed text for the final deliverable goes in your results under "inputs for the coordinator".
5. Before each new claim, re-run `ready`. The other agent may have finished a dependency, or the human may have answered.

## Rules (linked, not restated)

- GPU leases and red lines: `G03`. At most the board's per-agent GPU cap at once (`BOARD.md` §3).
- Numbering of reports and notes: `G01` §3 and `next_number.sh`. Staging named paths: `G06` §2. Working next to other agents: `G06` §7.
- Results tables: `G05`. Verified versus inferred: `G01` §4.
- **The board is the only claim mechanism.** A task started without a claim is a task someone else may also start.

## Pitfalls already hit

- **Duplicated work.** Two of the first board's experiments were partly done already. Only §2 of the prompt (step 2 above) caught it.
- **Answers that only one agent heard.** That is why answers live in `decisions/`, not in a chat. `decide` refuses to overwrite; a change of mind is a new, dated row (`FORCE=1`).
- **A delegated subagent may be unable to write files.** Some runtimes let a subagent only return text, and a long hand-back can be cut off. Ask for the full text in the reply, or a scratch path. The coordinator then **checks the key numbers against the source** before writing the file into the repo.
- **Claims drift from reality.** A crashed job leaves its task `claimed`. The owner either marks it `fail` with the reason, or notes the resume plan. `release` keeps the old notes.
- **Editing a launcher while it runs** (`G04`): bash reads scripts incrementally. New queue or lane scripts are new files.

## Closing a board

When every task is `done`, `failed` or explicitly dropped (a note saying so), the coordinator:
- writes the report (`agents/reports/`);
- links it from `BOARD.md`;
- moves open leftovers to `agents/todo/` (`G01` §2).

The board directory stays as the record of who did what.
