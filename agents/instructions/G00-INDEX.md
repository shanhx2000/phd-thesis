# G00 — INDEX of the general instruction files

**General file**, synced from the agent template (version in `agents/.template-version`).
Fix it in the template, then re-sync with the template's `bin/sync_general.sh`. A `G##-` file
edited inside a repo is overwritten at the next sync, and the other repos never get the fix.

## Three kinds of guidance, three places

| Kind | Where | Loaded | Example |
|---|---|---|---|
| **Instruction** — a rule that is always true here | `agents/instructions/` | Read at the start of every session | "Never `git add -A`." |
| **Skill** — a procedure for one kind of task | `agents/skills/<name>/SKILL.md` | Loaded when the task matches | "How to deep-read one paper." |
| **Prompt** — a self-contained brief pasted into a fresh agent | `agents/prompts/` | By whoever launches the agent | "Read paper `<X>` with skill `paper-survey`." |

**The test:** if it is true no matter what the task is, it is an instruction. If it only
matters while doing one kind of task, it is a skill. If it exists so you can launch a
subagent without re-explaining, it is a prompt — and it should point at a skill rather than
restate it.

## General instruction files

| File | Covers | Applies to |
|---|---|---|
| `G01-WORKING-RULES.md` | `agents/` layout, which folder, naming and numbering, how to record, facts before action, scope, finishing | every repo, every task |
| `G02-WRITING-STYLE.md` | English-only, define terms where used, terse registers for human-facing drafts | every repo, every task |
| `G03-SHARED-COMPUTE.md` | red lines on a shared host, measuring instead of trusting, the GPU lease protocol | anything that runs code |
| `G04-EXPERIMENTS.md` | one config per run, seeds, long jobs, fast verdict loops, trusting your own result | anything that runs experiments |
| `G05-RESULTS-REPORTING.md` | table layout, one protocol per table, config ids, the unpinned-`min()` prohibition | anything that compares numbers |
| `G06-VERSION-CONTROL.md` | staging named paths, branches, commit messages, working next to other agents | every repo |

## Repo-specific files

| File | Covers |
|---|---|
| `R01-REPO-GUIDE.md` | scope, stages, directory layout with its "test" column, local hard rules, read-only areas, human-owned spaces, config-id grammar, skill settings |
| `R02-REPO-ENVIRONMENT.md` | env, paths, host facts (measured, dated), the shared lease tool's path, weights and data |

## Lab-specific files

| Folder | Covers | Read when |
|---|---|---|
| `CEI/` (`README.md`, `CEI-01-SHARED-GPUS.md`, ...) | rules the CEI lab sets for its own servers, e.g. GPU 0 on halo and lighthouse is preemptible | this repo runs anything on a CEI server |

Lab files are kept in the template and synced like `G##` files. A rule set by the lab beats
`G##` and `R##` on the servers it names (`CEI/README.md`).

**Precedence: `R##` beats `G##`.** If a general rule does not fit this repo, override it in
`R01` and say why. If the same override shows up in several repos, the general rule was
wrong — fix it in the template.

**Instructions beat skills, and third-party skills most of all.** A skill says how to do a
task, never whether these rules apply. Skills written outside this project
(`agents/skills/THIRD-PARTY.md`, plugins, a personal skills folder) often say "commit after
each task", "push", "install", or call themselves mandatory. Their steps still go through
`G06` (when to commit, branches) and `G03` (red lines, GPU lease); where they disagree, these
files win, and you say so to the human rather than skipping the step silently.

## The rule that makes this work

**A rule stated in two places becomes two rules that contradict each other.** This has
already happened: one repo told agents to write prose in Chinese while its sibling said
English, and each described the other's convention in a sentence that had gone stale; host
facts copied into four `ENVIRONMENT.md` files drifted apart within two weeks. So:

- general rules live only in `G##` files, and only in the template;
- repo files link to a `G##` section instead of restating it;
- a skill links to the instruction it relies on instead of copying it.
