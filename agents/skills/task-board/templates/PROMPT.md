# PROMPT — <what the collaborating agents will do>

You are picking up <the work>, shared with another agent through [`BOARD.md`](BOARD.md). **Read this file to the end, then `BOARD.md`**, then ask the human the board's questions **one per turn** before building anything. This prompt was written on __DATE__ by `__COORDINATOR__`; every fact in it was checked that day. Re-verify anything you build on.

Coordinate through the board:
- claim every task with `board.sh` before starting it;
- record the human's answers with `board.sh decide`;
- leave notes on tasks instead of editing another agent's files.

---

## 0. Abbreviations, defined here because this file is read on its own

| Term | Meaning |
|---|---|
| <ABBR> | <meaning> |

## 1. What the human asked for (verbatim, with the date)

> <the request, quoted exactly; split it if parts go to different agents>

## 2. Already done or running — do not duplicate

| What | Where | State on __DATE__ |
|---|---|---|
| <existing result, run or code that covers part of the request> | <path> | done / running / partial |

Search the repo for these before writing this table. A task that silently re-runs finished work is the most common waste on a shared board.

## 3. The experiments

### E1 — <one line: the question it answers>

- **Design:** <models, grid, baselines, protocol, and why each choice>.
- **Harness:** <the existing code to reuse; copy rather than edit another task's directory>.
- **Output:** <tables and figures, in which format (`G05`)>.

## 4. Protocol and rules

- **Protocol:** <the evaluation protocol; one protocol per table (`G05`)>.
- **Compute:** <GPU lease (`G03`, skill `gpu-job`); the per-agent GPU cap; ask before jobs over <n> GPU-h>.
- **Read-only:** <what may not be edited (`R01`)>.
- **Version control:** stage named paths only, and commit only when asked (`G06`).

## 5. Deliverables

- <where results go; an "inputs for the coordinator" section with text for the final deliverable>
- **Only the coordinator edits the final deliverable** (<path>).

## 6. Questions for the human

They are `BOARD.md` §4, Q1…Qn: ask one per turn and record each answer with `bash board.sh decide`.
