# R01 — phd-thesis GUIDE (repo-specific)

**Repo-specific file.** Edited here, never synced from the template. Everything general is in
the `G##-` files — link to them, do not restate them. If you find yourself writing a rule that
would be true in another repo, it belongs in the template.

Last reviewed: **2026-11-05**

---

## 0. What this project is (scope)

The workspace for the repo owner's PhD finish: the **final dissertation** and the **defense**,
plus the logistics around them (official requirements, deadlines, forms, committee). There are
two deliverables, kept apart: the dissertation document (written in an Overleaf project that
will be cloned into `dissertation/`) and the defense presentation (`defense/`).

| Stage | Content | Status |
|---|---|---|
| 1. | Workspace: folders, agent rules, dissertation build script | done 2026-11-05 |
| 2. | Collect the official requirements into `logistics/guidelines/` | **in progress**: Duke Graduate School + ECE sources fetched 2026-11-05 ([Reports-001](../reports/Reports-001-fetch-dissertation-defense-guidelines.md)); follow-ups in [TODO-002](../todo/TODO-002-defense-requirements-follow-up.md) |
| 3. | Dissertation: clone the Overleaf project into `dissertation/`, build it locally | **in progress**: cloned and building 2026-11-05 ([Reports-002](../reports/Reports-002-dissertation-template-comparison.md)); chapter skeleton set up 2026-11-09, no text yet ([Reports-003](../reports/Reports-003-dissertation-skeleton.md)); length trial with the Platinum and Vortex paper texts on branch `trial-include-papers` ([Reports-004](../reports/Reports-004-trial-include-papers-length.md)) |
| 4. | Defense: talk and slides in `defense/` | not started |

**Out of scope right now:** anything in `defense/`. The human asked for it to stay empty
(only `.gitkeep`) until they start it; do not create files there before then.

## 1. Directory layout

```
phd-thesis/
├── AGENTS.md              entry point for agents (CLAUDE.md imports it)
├── README.md              the human-facing overview of the folders
├── TIMELINE.md            the human's deadline list (§2.3)
├── agents/                agent rules, skills and output (G01 §1)
├── dissertation/          the dissertation
│   ├── build.sh           local build (TeX Live 2026); usage in the script header
│   ├── check_format.py    mechanical ETD format checks (rule IDs from duke-template.md)
│   ├── duke-template.md   the format rules, how each is checked, current status
│   ├── Dissertation6aecdcd7c2d285066b6e7d2f/   Overleaf clone; a nested git repo (see §2.2, §4)
│   │   └── template/      the Duke template's original sample files, not compiled
│   ├── Dissertation6aecdcd7c2d285066b6e7d2f.pdf   built PDF (not in git)
│   └── build/             aux files (not in git)
├── defense/               the defense; empty on purpose until the human starts it
├── previous-writings/     earlier papers (Overleaf clones) and the prelim slides; index in README.md
├── logistics/             the process around the degree
│   ├── guidelines/        official requirements, as issued; index in its README.md
│   │   ├── gradschool/        Duke Graduate School (ETD guide, deadlines)
│   │   ├── ece/               Duke ECE Graduate Program
│   │   ├── university/        Registrar academic calendar
│   │   └── after-graduation/  OIT, Registrar, HR
│   ├── prelim/            records of the human's own prelim (forms, date, committee)
│   └── notes/             the human's own tracking
└── uploads/               inbox: files the human drops for an agent to process
```

| Directory | What goes in | The test |
|---|---|---|
| `dissertation/` | the manuscript and what builds it | Does it end up in, or build, the dissertation PDF? |
| `defense/` | the defense talk, slides, rehearsal material | Is it for the defense presentation? |
| `logistics/guidelines/` | rules issued by an office: Graduate School formatting guide, submission deadlines, defense procedures, required forms, committee rules. Each with its source URL or issuing office and the date it was retrieved | Did an office (Graduate School, department, committee) issue it? |
| `logistics/prelim/` | records of a past milestone of the human's: forms and the facts taken from them | Is it a record of something already done? |
| `logistics/notes/` | the human's personal tracking: timeline, committee scheduling, forms submitted, checklists | Is it the human keeping track of their own process? |
| `previous-writings/` | the human's earlier papers and prelim material, as source for chapters | Was it written before the dissertation, and is it read rather than edited? |
| `uploads/` | raw files the human hands over, not yet processed | Has an agent filed what it made from it somewhere else yet? |
| `agents/notes/`, `reports/`, `todo/` | agent output (`G01` §2) | Did an agent produce it? |

`logistics/notes/` and `agents/notes/` are different things: the first is the human's tracking,
the second is reusable knowledge an agent recorded (`G01` §2).

Ask the human before adding a top-level directory (`G01` §6).

## 2. Hard rules specific to this repo

### 2.1 Read-only areas

| Path | Why | What to do instead |
|---|---|---|
| `uploads/*` | the human's originals | Read them. Do not edit, rename, move or delete them. Put what you make from them (an extract, a summary, a filed copy) in the folder §1 names; the human clears the inbox. |
| official documents in `logistics/guidelines/` | must stay as issued | Never edit one. Put a summary or text extract next to it as `<same-name>.md`, with the source and retrieval date at the top. |
| `previous-writings/*` (Overleaf clones) | published papers and the prelim; co-authors' Overleaf projects | Read only: no edits, commits, pulls or pushes unless the human asks. Material moves into the dissertation by being rewritten there. |
| `dissertation/Dissertation…/template/` | the Duke template's own files, kept for reference | Do not edit; copy from it. |

### 2.2 Human-owned spaces

- **The Overleaf clone in `dissertation/`** is the manuscript (`G01` §6). Propose edits with
  skill `decision-table` (report + `reports-NNN-tmp.md` in `agents/reports/`) and apply only
  the rows the human approves. Overleaf is the source of truth: fetch right before any commit
  in the clone, and pull from or push to Overleaf only when the human asks.
- **`defense/`**: the human's slides and talk. Same rule as the manuscript once it has content.
- **`logistics/notes/`**: the human's personal tracking. Edit it only when asked, and only the
  lines asked about.

### 2.3 Other local rules

- **Official requirements come from the primary source.** The Graduate School's or department's
  own page or document, never a third-party summary or a past student's thesis. A deadline,
  margin or page limit is quoted verbatim with its location (`G01` §4). If a source blocks
  automated access, tell the human and ask them to drop the file in `uploads/`.
- **PDFs stay out of git** (template `.gitignore`, `G06` §6), and so do the `.docx` / `.pptx`
  originals in `logistics/guidelines/`. That covers official documents and built dissertation
  PDFs: they exist only on this host. Commit the verbatim Markdown extract next to each original
  so the content is backed up, and list it in `logistics/guidelines/README.md`. Whether to track
  the originals is open: [`TODO-001`](../todo/TODO-001-workspace-open-decisions.md).
- **Duke sources that need a login** (Canvas, Box folders, Kuali Build, Qualtrics) cannot be
  fetched from here: they redirect to a login page. Ask the human to paste the text or drop the
  file in `uploads/`, and record in the extract's header how it was obtained.
- **`uploads/` contents stay out of git** (`/uploads/*` in `.gitignore`); only `.gitkeep` is
  tracked.
- **Build the dissertation with `dissertation/build.sh`**, never inside the Overleaf clone by
  hand: aux files go to `dissertation/build/<project>/`, the PDF to
  `dissertation/<project>.pdf`. Defaults match the project: pdfLaTeX, `dissertation.tex`
  (biber runs through latexmk). Override with `ENGINE=` / `MAIN=`.
- **After any change to the dissertation's structure or preamble, build and run
  `python3 dissertation/check_format.py`.** Keep `dissertation/duke-template.md` (rules, status column) in
  step with what the checks show. While drafting, F20 (bookmarks) and F29 (empty sections) are
  expected to fail; nothing may fail at a ProQuest submission.
- **`TIMELINE.md` is the human's deadline list.** Open items stay in date order. When the human
  says an item is finished, tick it, add the date, and move that row to the end of the file
  (under *Done*), as the file's header says. When a defense date or a rule changes, recompute the
  A/B dates with `date -d` and check them against the linked source.
- **The Overleaf token is never written into this repo.** It lives in
  `~/writings/overleaf-git-token`. Clone with username `git` and a repo-local
  `credential.helper` that reads that file, as the clones in `~/writings/papers/` do.

## 3. Conventions beyond `agents/`

### 3.1 Config-id grammar (G05 §4)

n/a — this repo writes and builds documents; it runs no experiments and compares no measured
numbers. Numbers quoted from the papers that make up the dissertation come from those papers.

### 3.2 Skill settings

All template skills were kept, so `sync_general.sh` stays quiet; the ones marked "no" do not
apply here and should not be loaded.

| Skill | Enabled? | Settings |
|---|---|---|
| `paper-survey` | no, for now | Could serve the related-work chapter. `PAPERS_*` in `agents/local.env` still hold the template defaults (`survey/…`, which does not exist); set them and add the directory, after asking, before using it. |
| `auto-research` | on request | Relevant here: official requirements (Graduate School, department), dissertation and defense norms. Output always goes to `agents/research/`. |
| `reproduce-paper` | no | — |
| `explore-codebase` | no | — |
| `gpu-job` | no | No GPU work in this repo. |
| `remote-host` | no | — |
| `decision-table` | **yes** | Default for every manuscript edit (§2.2). Report and table in `agents/reports/`. |
| `decision-log` | yes | When the human dictates structure step by step (chapter outline, defense storyline). |
| `task-board` | only if two or more agents split one request | — |
| `agent-monitor` | no | — |
| third-party `asd-ste100` | on request | Read-only prose linter; the human decides whether its suggestions are applied. |

## 4. Anything a newcomer will get wrong

- **The Overleaf clone is a nested git repo.** `git status` in `phd-thesis` will list it as
  untracked. Never `git add` it: that records an embedded-repo link, not the files. How this
  repo should back it up is open: [`TODO-001`](../todo/TODO-001-workspace-open-decisions.md).
- **`defense/` looks unused, and that is deliberate.** Do not fill it until the human starts it.
- **A PDF anywhere in this repo is not on GitHub** (`*.pdf` is ignored), nor is anything in
  `uploads/`.
