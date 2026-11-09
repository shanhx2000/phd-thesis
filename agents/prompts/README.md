# agents/prompts/ — briefs for launching a fresh agent

Each file is one prompt, **pasted whole** into a new agent (or passed as a subagent task). It
carries its own hard constraints, so an agent that reads nothing else still cannot break the
rules that matter. Fill the `<ANGLE BRACKETS>` before sending.

**Prompts point at skills; they do not restate them.** The prompt says *which* target and
*what for*; the skill says *how*. When a skill changes, its prompts usually need no edit.

| Prompt | Use it when | Scale |
|---|---|---|
| [`01-run-skill.md`](01-run-skill.md) | any delegated task that a skill covers — the generic launcher | 1 target, 1 agent |
| [`02-collaborate-on-board.md`](02-collaborate-on-board.md) | a second agent joins work shared through a task board (skill `task-board`) | 1 board, 2+ agents |

Add a project prompt when the same delegation is pasted more than twice. Name it `NN-<slug>.md`;
a revision is `NN-<slug>-v2.md`, and the old file gets a first line saying it is superseded and
by what.

## Practical notes

- **One target per agent** is the default — a paper, a tool, a run. An agent spread over many
  targets does each shallowly.
- **Parallel agents get disjoint directories.** Tell them which shared files (indexes, boards)
  they must not edit; update those yourself afterwards (`G06` §7).
- Ask each agent to report back in a **fixed, short shape**, so results can be merged without
  rereading their files.
