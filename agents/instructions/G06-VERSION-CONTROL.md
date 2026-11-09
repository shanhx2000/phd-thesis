# G06 — VERSION CONTROL (general)

**General file**, synced from the agent template (version in `agents/.template-version`).
Fix it in the template, then re-sync — not here.

Simple on purpose. Each rule below was broken at least once, usually by an agent working
alongside another agent in the same working tree. Whether this repo is versioned, and its
remotes, are in `R02`.

---

## 1. Not versioned?

In a non-git repo there is no undo. **Before overwriting or deleting anything, copy it aside
first**, and say in your report that there was no history to fall back on. Do not `git init`
a repo holding large checkpoints or archives without a plan for them — ask the human.

## 2. Staging — the rule that matters most

**Never `git add -A`, `git add -u`, or `git add .`. Name the paths you changed.**

More than one agent works in a repo at once, and repos routinely carry a pile of uncommitted
work that is not yours. A wildcard add sweeps a colleague's half-finished work into your commit
under your message — that happened: `git add -A <dir>/` pulled another agent's in-flight notes
into a commit about GPU leases.

```bash
git status --short          # always first. Expect other people's work to be here.
git add path/one path/two   # only yours
git diff --cached           # read what you are about to commit
```

**If a file you must touch already has someone else's uncommitted changes**, do not bundle
them. Leave it unstaged and say so, or commit it on its own with a message saying whose work
it is.

**If the shared working tree is checked out on someone else's branch**, commit to your own
branch without touching the checkout, the index or the tree:

```bash
bash agents/scripts/commit_paths.sh <branch> <base-if-new> "<message>" <path>...
```

## 3. When to commit

- **When the human asks**, and at checkpoints you can describe in one line.
- **Never commit broken code silently.** Work in progress says so in the message.
- **Promptly after changing shared state** — an instruction file, a task board, a status table.
  Another agent is reading the old version until you do.

## 4. Branches

- Anything substantial gets a branch: `git checkout -b <topic-in-kebab-case>`.
- **Do not commit directly to `main`** unless it is a small, self-contained fix.
- Check which branch you are on before starting; repos are often left on an unrelated branch.
- **Do not rewrite shared history.** No `push --force`, no `rebase` of anything pushed, no
  `reset --hard` on a branch someone else may hold.
- Do not check out, reset or delete a branch you did not create.

## 5. Commit messages

English (`G02`). Subject in the imperative, ≲72 characters, prefixed with the area it touches.
Then a blank line and a body that says **what** changed, **why**, **how far it was verified**
(tests run, what was only smoke-tested, what was not run), and **what was left out**. End with
any attribution line your harness specifies.

```
q15: add the three-way branch router and a CPU smoke test

Freezes the 4-bit base and learns one reconstruction head per half. The per-branch
reconstruction term is the only genuinely new part -- without it the two halves are a
residual code and the LSB branch cannot work.

Verified: 37 unit tests pass, CPU end-to-end smoke test green for both heads.
Not done: never run on real weights; base is RTN only; fake-quant, so no speed claim.
```

## 6. What never goes in git

PDFs, model weights, checkpoints, datasets, logs, experiment outputs, upstream clones, lease
directories, secrets and tokens. **Read `.gitignore` before adding a new kind of artefact**, and
add its rule in the same commit. `git status --short` showing an unexpected large file is a stop
sign, not a nuisance.

**Never write a credential anywhere** — not a remote URL, a note, a report, a commit message,
or a shell line someone else will read. Let the tool prompt for it.

## 7. Working next to other agents

- `git status` before you stage. Every time.
- **Numbers collide.** `Notes-NNN` / `Reports-NNN` / `TODO-NNN` go to whoever writes first; two
  agents once picked the same note number on the same day. Use
  `bash agents/scripts/next_number.sh`, which checks the tree **and** every branch. If you
  collide and the other file is already committed, yours is the one that moves.
- **Parallel agents get disjoint directories.** Shared index files (a paper index, a task
  board) are edited by the coordinator afterwards, not by each worker.
- **Two or more agents splitting one request share a task board** (skill `task-board`):
  - every task is claimed atomically before work starts;
  - the human's answers are recorded once, for all agents;
  - a problem in another agent's output is left as a note on its task, not fixed in its files.
- When editing a shared board: re-read it immediately before editing, change only your own
  row, never reflow tables.
- If you need someone else's work to finish yours, say so in your summary rather than
  committing it for them.
