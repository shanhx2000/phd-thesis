# G01 — WORKING RULES (general)

**General file**, synced from the agent template (version in `agents/.template-version`).
Fix it in the template, then re-sync — not here.

Read this, `G02-WRITING-STYLE.md`, and this repo's `R01-REPO-GUIDE.md` before doing anything.

---

## 1. What lives in `agents/`

```
agents/
├── instructions/   G##- general rules (synced from the template) + R##- repo rules
├── skills/         <name>/SKILL.md — task procedures, loaded on demand (exposed to Claude
│                   Code via the .claude/skills symlink; other agents read them directly)
├── prompts/        NN-<slug>.md — self-contained briefs for launching a fresh agent
├── notes/          Notes-NNN-<slug>.md — reusable knowledge
├── reports/        Reports-NNN-<slug>.md — the outcome of one task
│   │               reports-NNN-tmp.md — the human's decision table for that report
│   └── figures/Reports-NNN/   figures, HTML pages and data a report embeds
├── todo/           TODO-NNN-<slug>.md — open items, with checkboxes
├── research/       machine-gathered material from the auto-research skill (created on use)
├── boards/         task boards shared by several agents, skill task-board (created on use)
├── scripts/        reusable scripts for this repo
└── local.env       repo-specific settings read by skill scripts (optional)
```

## 2. Which folder — pick by what the file is *for*

| Folder | Holds | The test | Lifetime |
|---|---|---|---|
| `instructions/` | a rule: *from now on we do X* | Did a human decide this is how the work is done? | permanent; edited when the rule changes |
| `skills/` | how to do one kind of task well | Would an agent doing *this task* need it, and one doing another task not? | permanent; refined with each use |
| `prompts/` | a brief pasted into a fresh agent | Is it meant for an agent that has read nothing else? | permanent; superseded versions kept and marked |
| `notes/` | a trap, a tool's real limit, a version constraint, a root cause | Will the next person waste that time again without this? | permanent; appended |
| `reports/` | one task's input, method, result, conclusion, leftovers | What did this task deliver, and how far was it verified? | closed when the task is |
| `todo/` | decisions waiting on the human, work for other owners, known-unsafe tools | Is this still to be **done**? | delete the file when every box is ticked |
| `scripts/` | code that will be run again | Will someone run this a second time? | permanent |

**Mistakes already made, each at least once:**

- **A to-do list filed as a note.** A note records what is true; a to-do records what is not
  done yet. They age differently.
- **Leftovers buried in a report.** A report's *Not done* section says what the task did not
  do. Anything someone still has to act on **also** goes in a `todo/` file, linked from the
  report, so it is found without rereading old reports.
- **A decision table filed as its own report.** It belongs to the report that proposed the
  decisions — skill `decision-table`.
- **A document written inside a read-only reference snapshot.** It sat there unnoticed for
  nine days. Agent output goes under `agents/` or the project's own directories, never inside
  something marked read-only in `R01`.

## 3. Naming and numbering

| Kind | Pattern |
|---|---|
| Note | `Notes-NNN-<kebab-slug>.md` |
| Report | `Reports-NNN-<kebab-slug>.md`; its figures in `reports/figures/Reports-NNN/` |
| Decision table | `reports-NNN-tmp.md` — lowercase, same `NNN` as its report |
| To-do | `TODO-NNN-<kebab-slug>.md` |
| Prompt | `NN-<slug>.md`; a revision is `NN-<slug>-v2.md`, and the old one is marked superseded |
| Instruction | `G##-UPPERCASE.md` (general) or `R##-UPPERCASE.md` (repo) |
| Dated work dirs | `<YYYYMMDD>-<slug>/` (experiments, playground runs) — so they can be cleaned by date |

- **`NNN` is zero-padded, monotonic within its kind, and never reused** — even after a file
  is deleted or moved. Allocate with `bash agents/scripts/next_number.sh <kind>`, which checks
  the working tree **and** every branch in `git log`; two agents picking the same number on
  the same day is a known failure (`G06` §7).
- **A moved or renamed file** starts with an italic line saying where it was created and that
  the old number is retired. Update every link to it in the same commit.
- **Slugs are English kebab-case and say what the file is about**, not when it was written.

## 4. How to record

- **Conclusion first.** The answer is at the top of the file; detail below.
- **Separate verified from inferred, with those words.** Paste the real output of commands you
  ran. For modelled or simulated numbers, say which were simulated, which measured, and where
  the model's parameters came from.
- **Quote, do not upgrade.** Use the source's own words. "Up to 2.3x on our workload" stays
  exactly that.
- **Say what a number is relative to.** A speedup with no baseline is not a result (`G05`).
- **Say what you did not finish**, and why. Do not quietly drop it.
- **Derived numbers show their arithmetic** and are labelled *inferred*, so they can be
  checked rather than inherited.
- **Second-hand facts are marked second-hand.** If source A is where you read source B's
  number, say so.
- Commands, paths, flags, tool output and technical terms stay verbatim (`G02`).

## 5. Facts before action

1. **Read `R02` rather than re-deriving the environment.** Then measure anything that matters
   right now (`df`, `nvidia-smi`) — the file records what was true when it was written.
2. **Read the authoritative artifact, not the convenient one.** For a reproduction, the
   reference run's own log, not the repo's `run.sh` (a later edit by someone who already had
   their results). For third-party code, what it implements, not its README. For a paper,
   the body and every figure, not the abstract. One reproduction lost five separate stretches
   of time to this one mistake, including an 11.7-hour run.
3. **If code has a paper, read the paper before judging the code.** Choices that look like
   defects are often stated scope; what a headline number is measured against is usually only
   in the paper.
4. **Record the commit hash and clone date** of anything you clone. Upstream moves.
5. **Do not download large data to explore a tool.** Drive the code path with a synthetic
   input first; that is enough to learn the input format and the capability boundary.
6. **Turn every remembered step into a mechanical one that fails loudly.** A rule that lives
   only in prose gets skipped — the GPU lease rule was written down and still skipped,
   because the real launch path went through a script that did something else. Put the check
   in the script.
7. **When the human is directing a design step by step, assume nothing.** Ask, log the answer,
   then write the code — skill `decision-log`.

## 6. Scope discipline

- **Adding a top-level directory: ask the human first.**
- **Human-owned spaces are read-only to agents** unless `R01` says otherwise — idea drafts,
  manuscripts, shared team repos, vendored snapshots. Prepare material next to them and hand
  it over; drafting a diff "ready to paste" is fine, applying it is not.
- **Do not tidy what you did not create.** Moving, renaming or committing someone else's
  untracked directories is their call; say what you see and ask.
- **Disposable work goes in a playground**, never in the long-lived package. Nothing in a
  playground may be imported by maintained code; once something there acquires a dependent,
  promote it properly and give it tests.

## 7. Finishing a piece of work

- [ ] Output is in the folder §2 says, named as §3 says.
- [ ] Every new file is linked from somewhere a person already reads — `R01`, an index
      README, or the report it belongs to. An unlinked file is a file nobody finds.
- [ ] Anything left for later is in a `todo/` file, not only in a report's *Not done*.
- [ ] Nothing was written into a read-only area (`R01` §2). Check it, do not remember it.
- [ ] Committed per `G06` if the human asked for commits: named paths, verification stated.
- [ ] The summary to the human says what was done, how far it was verified, and what was not
      done.

**At the end of a long multi-session effort**, write one synthesis note: where things stand,
the pattern behind the lost time, and the mechanics worth carrying to the next project.
Individual notes hold the detail; the synthesis is what a newcomer reads first.
