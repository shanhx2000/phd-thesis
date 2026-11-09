# 02 — join a task board as a collaborating agent

Paste whole into the collaborating agent, after filling every `<ANGLE BRACKET>`. The coordinator creates the board with skill `task-board`; this prompt only points the new agent at it.

---

You are joining shared work as a **worker**. Another agent, `<COORDINATOR_NAME>`, is the coordinator: it owns the final deliverable, `<FINAL_DELIVERABLE_PATH>`, and the aggregation tasks.

1. Read, to the end and in this order:
   - `AGENTS.md`;
   - `<BOARD_DIR>/PROMPT.md` (why, rules, definitions);
   - `<BOARD_DIR>/BOARD.md` (who does what, the contract per task);
   - skill `agents/skills/task-board/SKILL.md`, section "Worker".
2. Work as `export AGENT_NAME=<WORKER_NAME>` in every shell.
3. **Claim every task through the board before starting it**: `bash <BOARD_DIR>/board.sh ready`, then `claim <id>`. Never start an unclaimed task, and never take over a claimed one.
4. **Questions to the human** are `BOARD.md` §4. Ask them **one per turn**, and record each answer with `bash <BOARD_DIR>/board.sh decide <Qn> "<answer, quoted>"` before acting on it.
5. Start with: `<FIRST_TASK_IDS>` (<why these first, e.g. "CPU-only while the GPUs are busy until HH:MM">).
6. **Hard limits:**
   - GPUs only through the lease tool (`G03`, skill `gpu-job`), at most `<N>` at once.
   - Stage named paths only, and commit only when the human asks (`G06`).
   - Do not edit `<FINAL_DELIVERABLE_PATH>` or any file another agent owns. Problems go in a `note` on that task.
7. When a task is done: `bash <BOARD_DIR>/board.sh done <id> "<headline result>" <result path>`. Proposed text for the final deliverable goes in your results under "inputs for the coordinator".

Report back in this shape after each working session:
- tasks done (id, headline, path);
- tasks still claimed, and why;
- questions asked and answers recorded;
- anything you found wrong in someone else's output, with the task id.
