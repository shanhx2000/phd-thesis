---
name: paper-survey
description: File, read, compare and audit research papers for a literature survey. One directory per paper with extracted full text and an ANALYSIS.md on a fixed status ladder. Use for "add this paper", "read paper X", "survey the papers on X", "compare these papers", "audit the numbers", "fill the gaps in the corpus", or any related-work reading.
---

# paper-survey

Turns papers into material someone else can rely on: full text extracted and greppable,
publication facts exact, every number carried with its frame, and a status that says honestly
how far each paper was read.

**Settings** come from `agents/local.env` (`PAPERS_DIR`, `PAPERS_INDEX`, `PAPERS_UPLOADS`) and
are explained in `R01` §3.2, together with the per-paper questions this project asks and any
human-facing note template. Read both first. Below, `$PAPERS_DIR` means that setting.

## Pick the mode

| Mode | When | Read next |
|---|---|---|
| **File** | a new paper or web page enters the corpus | §2 below |
| **Deep read** | one paper, close read → `analysis ready` | [`reference/deep-read.md`](reference/deep-read.md) |
| **Thread** | 3–6 papers whose *comparison* is the deliverable | [`reference/thread-read.md`](reference/thread-read.md) |
| **Audit** | after papers are read, try to break the recorded numbers | [`reference/audit-numbers.md`](reference/audit-numbers.md) |
| **Fill gaps** | find and file what the corpus is missing | [`reference/fill-gaps.md`](reference/fill-gaps.md) |
| **Status check** | before updating the index | `bash <skill>/scripts/check_survey.sh` |

**One paper per agent** is the default for deep reads. A shared agent across ten papers reads
all of them shallowly. Parallel single-paper agents touch disjoint directories and do not
conflict; tell them **not** to edit `$PAPERS_INDEX` and update it yourself afterwards.

## 1. Hard rules

1. **Provenance: one auditable chain per paper.** Default policy (override only in `R01`):
   **PDFs from arXiv only**; metadata may also come from the publisher's own record (ACM DL,
   IEEE Xplore). No author homepages, mirrors or aggregators — even when they serve a
   legitimate free copy. A paper with no arXiv version stays `pdf missing`; **do not
   substitute a copy from elsewhere.**
2. **Never bypass a paywall.** ACM DL / IEEE Xplore / Elsevier return 403 to scripts, even on
   landing pages. List the paper in the index's **"Needs a human download"** table (title /
   venue / DOI / link / target directory / why), set `pdf missing`, and let the human fetch it
   into `$PAPERS_UPLOADS`; then file it. Note when a paper is open-access in a browser but
   blocked to scripts — it needs a human, not a subscription.
3. **PDFs are not committed; extracted text is.** Every `ANALYSIS.md` opens with the command
   that re-downloads its PDF, or says why there is none.
4. **Web pages keep an HTML snapshot in git.** `fetch.py` is offline by default; `--refetch`
   overwrites, so confirm the old snapshot is committed first. Cite web content by its
   snapshot timestamp, never "the site currently says".
5. **Before sharing any PDF outside the repo**, check it is not a personally stamped
   institutional download:
   `pdftotext -q -l 3 file.pdf - | grep -i 'Authorized licensed use limited to'`.
   If it hits, share a public copy instead (match on text, not bytes).
6. **Human-owned files are read-only.** If the project hands notes to a shared repo or the
   human writes their own note per paper, the agent drafts next to it and the human places it
   (`R01` §2.2).

## 2. Filing a paper

```bash
bash agents/skills/paper-survey/scripts/new_paper.sh <ShortName> <arxiv-id | pdf-url>
bash agents/skills/paper-survey/scripts/new_paper.sh <ShortName> --web <page-url>
```

It creates `$PAPERS_DIR/<ShortName>/` with `extract.py` (or `fetch.py`), `extracted/README.md`
and an `ANALYSIS.md` skeleton, prints the download command, and downloads nothing. Then:
download → `python3 extract.py` (needs `pdftotext` / `pdfinfo` from poppler-utils; the
script fails with a clear message if they are absent) → fill every `__PLACEHOLDER__` → add a row to `$PAPERS_INDEX`.

- **Directory name = readable short name**, spaces removed (`GPTQ`, `LUT-DLA`), not the arXiv
  id — the id goes on the PDF and the extracted files.
- **Publication info is mandatory and exact**: venue + year; DOI, pages, the date checked and
  the source checked where findable. No record → `preprint`, the arXiv id **and version**, and
  "no publication record as of <date>". Never blank, never guessed. A preprint and the
  published version are different documents — say which one is archived.
- An arXiv `comment` claiming a venue is the **authors' claim**, not a record.
- **Name collisions happen** (twice so far: two unrelated papers sharing a name). Record the
  disambiguation in `ANALYSIS.md`.

## 3. Status ladder — use these; do not invent new ones

The test is always "what can someone else do with this material?"

| Status | Meaning | Test |
|---|---|---|
| `pdf missing` | metadata only, **no full text** | no `extracted/` content |
| `pdf ready` | text extracted and greppable, **nobody has read it** | `ANALYSIS.md` is metadata only |
| `brief ready` | + metadata, verbatim abstract, first-pass "why it is here", questions for a close read | conclusions rest on the abstract alone |
| `analysis ready` | **full text read**: method, key numbers **with their frame**, limitations | can answer "under what assumptions does this hold?" |
| `thorough ready` | + cross-checked against released code or data | can say where paper and implementation disagree |

`R01` may add rungs (e.g. `note ready` when a human-facing note exists). **Never raise a rung
that is the human's call** — such as "the human will publish this note under their name".

Every entry at `analysis ready` or above has a **"How far it was read"** line naming sections
read closely vs skimmed. `brief ready` conclusions are guesses from the abstract — never cite
them outside the repo.

## 4. Reading discipline (every mode)

- **Full text into `extracted/` before any judgement.** Quote from the `-layout` text;
  `.raw.txt` is for grep and splices captions; `.pages/pNN.txt` pins the page.
- **Mark every claim** `**verified**` (with section / table) or `**inferred / not verified**`.
  Quote; never upgrade a hedged claim (`G01` §4).
- **Every number keeps its frame**: model / workload, dataset, baseline **and the baseline's
  precision**, setting, granularity. "3.0× over X" and "3.0× over a systolic array" are
  different claims. A number without its frame does not enter a comparison table.
- **Evidence level**: silicon / post-synthesis / RTL sim / simulator / analytical model. Never
  pool them.
- **Peak vs end-to-end**: prefer end-to-end; peak ratios across precisions routinely exceed
  the end-to-end gain several-fold.
- **Find the escape hatch** — whatever is kept in high precision (accumulators, first/last
  layer, softmax, a fraction of values). It sets the effective cost.
- **Read the figures.** Render the pages; in short papers the real numbers, and sometimes the
  only configuration that distinguishes two readings, live in a supplementary figure that text
  extraction cannot see. Before writing "the paper does not say", look at every sub-figure.
- **Recompute tables you intend to cite.** Published arithmetic is wrong often enough.
- **Second-hand facts are marked second-hand**; papers tabulate each other's parameters and
  those tabulations disagree with the originals. Check the original.
- **Derived numbers show their arithmetic** and are marked inferred.
- **The paper's property is not your construction.** If a paper states a property and you
  build something satisfying it, label it `[our choice]` (vs `[paper text]`, `[paper figure]`)
  and verify it really satisfies the property.

## 5. Finishing

```bash
bash agents/skills/paper-survey/scripts/check_survey.sh   # declared status vs disk, index coverage
```

Report: the one-line summary per paper, the status reached, what was left blank and why, any
disagreement with existing tags or with a sibling paper's numbers. If you drafted a note for
the human, say plainly it is **a draft for them to rewrite**.
