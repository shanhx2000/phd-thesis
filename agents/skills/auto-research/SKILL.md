---
name: auto-research
description: Machine-gathered research on a question - search the web, fetch originals, cross-check, and produce a conclusions-first findings report plus a list of candidate papers, kept physically apart from the human's own thinking. Use for "has anyone done X", "what approaches exist for X", "find papers on X", "related work", "state of the art", "look into X for me". Hard constraint - writes only under agents/research/, never anywhere else in the repo.
---

# auto-research — machine research, physically separated from human thinking

Everything this skill produces is **machine-generated and not confirmed by a human**. It
exists to separate the labour of casting a wide net from the judgment of what it means, so the
human can think about the problem without first spending two days paging through papers.

---

## 0. Hard constraints — these outrank everything else in this file

### 0.1 Write fence (breaking it is the only unrecoverable failure)

```
WRITE_ROOT = <repo root>/agents/research/
```

- **Read**: the whole repo, the host (read-only), the internet.
- **Write**: **only `WRITE_ROOT` and below.** No exceptions.
- **Never write, edit or delete** anything else — in particular the papers directory, other
  `agents/` folders, the project's code, the repo `README.md` / `.gitignore`, and any
  human-owned space named in `R01` §2.2.
- **No git write operations** (`commit` / `add` / `push` / `checkout` / `stash` / `restore`).
  Read-only `git log` / `status` / `diff` only.
- **Never download PDFs into the papers directory.** Recommend; give the download command; the
  human decides what is filed (skill `paper-survey`).
- If the task seems to require writing outside `WRITE_ROOT`, **stop and ask**.

The scaffold script resolves `WRITE_ROOT` from its own location and refuses to write anywhere
else. It deliberately takes **no environment override** — an override would be a hole in the
fence.

### 0.2 Banner

The **first line** of every `.md` under `WRITE_ROOT` is:

```
> 🤖 **auto-research — machine-generated, not confirmed by a human.** run: `<run-id>` | generated <YYYY-MM-DD>
```

### 0.3 Budget

At most **~200 MB fetched per run**; ask before going over. Shared-host red lines: `G03`.

---

## 1. Output layout

```
agents/research/
├── INDEX.md                    one row per run, appended
└── runs/<YYYYMMDD>-<slug>/
    ├── QUESTION.md             the question verbatim + my reading + boundaries + search plan
    ├── FINDINGS.md             the main product: conclusions-first report
    ├── CANDIDATES.md           material recommended for the papers dir (the human decides)
    ├── SOURCES.md              every source: URL, how obtained, whether the original was seen
    └── raw/                    fetched raw text (*.txt / *.json) — not in git
```

Scaffold: `bash agents/skills/auto-research/scripts/new_run.sh <kebab-slug>` — prints the run
directory. The date comes from `date`, never typed by hand.

## 2. Procedure

1. **See what is already in the repo.** Before touching the network, read the papers index,
   `agents/notes/` and `agents/reports/`. **A paper already filed is not a new finding** — say
   "already in the repo, see `<path>`".
2. **Write `QUESTION.md`.** Restate the question in searchable form: 3–6 sub-questions, the
   search terms (English keywords, arXiv categories, venues), and **what this run will not
   cover**. This is for the human: if my reading is off, they stop me here.
3. **Search.** Use the agent's web-search tool for leads and its fetch tool (or `curl`) for
   originals. Priority: arXiv / official
   proceedings / the authors' own project page > vendor documentation > blogs and second-hand
   summaries (**always marked as second-hand**). Paywalled pages (ACM DL / IEEE often 403) are
   recorded as `not obtained`; never pass an abstract off as the body.
4. **Cross-check.** For every key conclusion — especially numbers — establish (a) whether the
   source is the original or a retelling, and (b) **what the number is relative to** (baseline,
   hardware, batch size, protocol). One source or an unclear frame → **`not verified`**.
5. **Write `FINDINGS.md`**, in this order:
   1. **Conclusions** — 3–8 one-sentence bullets, first.
   2. **What it means for this project** (`R01` §0 says what the project is) in three tiers:
      `possibly usable directly` / `worth reading, needs adapting` / `background only`.
   3. **Findings by theme**, each tagged with its source id `[S3]` from `SOURCES.md`.
   4. **Contradictions** — where sources disagree, list "A says X, B says Y". **Do not
      reconcile them into a compromise.**
   5. **Not found / could not get** — paywalls, dead ends, time. **Never empty**; an empty
      section means it was not thought about.
   6. **Open questions for the human** — judgment calls that are theirs.
6. **Write `CANDIDATES.md` and `SOURCES.md`; append one row to `INDEX.md`.** Each candidate
   carries everything needed to file it: short name, year/venue, arXiv id, a priority guess,
   **the exact download command**, and one sentence on why it is relevant.

## 3. Writing rules

`G01` §4 and `G02` apply. In particular:

- **Separate what was seen in the original from what was inferred.** Not seen in full →
  `not verified / abstract only`.
- Quote originals in blockquotes with the source; never restate an abstract more strongly than
  it is written.
- Status vocabulary is skill `paper-survey` §3. **A single run reaches `brief ready` at most** —
  it did not close-read anything; do not claim more.

## 4. Hand-off

Tell the human only four things — do not recite the report:

1. the run directory path;
2. the 3 most important conclusions;
3. the top 3 candidates from `CANDIDATES.md`;
4. **what was not found.**

**Never write conclusions into the human's spaces or the papers directory on their behalf.**
Going from material to ideas is the human's job; this skill stops at laying the material out.

Before handing off, run the checklist in [`reference/checklist.md`](reference/checklist.md).
