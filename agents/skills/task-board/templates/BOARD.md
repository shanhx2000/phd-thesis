# BOARD — <what this board covers>

Created __DATE__ by `__COORDINATOR__` (skill `task-board`).
- **This file** says *what exactly to run, who holds it, and when it counts as done*.
- **[`PROMPT.md`](PROMPT.md)** says *why* each experiment exists and which rules apply. Read it first.

Abbreviations: define every one used here, or link the table in `PROMPT.md` §0 (`G02`).

---

## 1. Roles

| Agent | `AGENT_NAME` | Owns by default |
|---|---|---|
| **coordinator** (wrote this board; owns the human-facing deliverable) | `__COORDINATOR__` | aggregation tasks, the final report / deck / document |
| **worker** (the collaborator) | picks one, e.g. `<repo>-worker1` | <the code-heavy tasks> |

`any` tasks go to whichever agent claims them first. Suggested owners are defaults; **the claim is what counts.**

## 2. How to work

```bash
cd <this directory>
export AGENT_NAME=<your name>                 # every shell
bash board.sh list                            # every task, who holds it, what it waits on
bash board.sh ready                           # what you may take now
bash board.sh claim <id>                      # atomic; fails if someone holds it
bash board.sh note <id> "<progress or a decision you made>"
bash board.sh done <id> "<headline result>" <path to the result>
```

1. **Claim before you start**, even CPU-only work. Nothing runs unclaimed.
2. **One task per claim.** A task that turns out to be two gets a note. The coordinator adds the new row; never edit a row someone else owns.
3. **GPU work still needs a lease** (`agents/scripts/gpu_lease.sh`, skill `gpu-job`): the board decides *which task*, the lease decides *which GPU*. Keep to the per-agent GPU cap in §3.
4. **`done` means the result is on disk and readable.** The summary states the headline number; the path points at the table, file or report. A half-finished task stays `claimed`, with notes.
5. **Questions to the human** are §4's Q1…Qn. Ask them **one per turn**. Record each answer with `bash board.sh decide Qn "<answer, quoted>"`. It is written once, so every agent acts on the same answer.
6. **If you find a problem in another agent's output**, `note` it on that task. Do not fix their files.
7. **Only the coordinator edits the final deliverable.** Workers put proposed text in their results under "inputs for the coordinator".

## 3. Shared resources and suggested order

- GPU cap per agent: **<n>** at a time. Other users of the host: <who, from `gpu_lease.sh status`>.
- Suggested order: <who starts with what, so GPU tasks do not collide; CPU work first while GPUs are busy>.

## 4. Questions for the human (answers in `DECISIONS.md`)

| id | question | blocks |
|---|---|---|
| Q1 | <one decision, with the options and what each implies> | <task ids> |

## 5. Tasks — the contract per id

`bash board.sh list` prints the live state; these entries are the definitions.

### <Experiment E1 — one line on what it answers>

| id | what, exactly (command, job file, inputs) | done when |
|---|---|---|
| E1a | <`jobs/E1a.txt`, run with ...> | <artifact path exists and passes check ...> |

## 6. Files

| path | what |
|---|---|
| `PROMPT.md` | why, rules, definitions |
| `BOARD.md` | this file: the contract per task |
| `tasks.tsv` | machine-readable list: deps, blocking questions, GPU-h, suggested owner |
| `board.sh` | claim / note / done / decide; state under `board/`, answers under `decisions/` |
| `DECISIONS.md` | the human's answers, appended by `board.sh decide` |
| `jobs/` | ready-to-launch job files |
