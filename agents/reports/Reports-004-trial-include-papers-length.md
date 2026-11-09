# Reports-004 — trial: the dissertation with the Platinum and Vortex paper texts

Date: 2026-11-09. Task (human): "on a separate branch, try including the ASPDAC and ASPLOS papers' contents
into the dissertation, show me how long it will with those"; also "replace \pn with the corresponding names",
and reorder the chapters as Platinum, MoE on WSC, Vortex.

## Conclusion

- **Length** (*verified*, built with the template's double spacing, 22.5 pt line pitch):

  | Part | Pages | Content |
  |---|---|---|
  | Front matter (i–xi) | 11 | title, abstract title, copyright, abstract, TOC, lists of 6 tables / 26 figures, acknowledgements |
  | Ch. 3 Platinum (ASP-DAC 2026) | **16** (17 with figures at full text width) | 4,886 words, 10 figures, 1 table, 2 algorithms |
  | Ch. 5 Vortex (ASPLOS '27) | **31** (32) | 8,880 words, 16 figures, 5 tables |
  | Ch. 1, 2, 4, 6, 7 | 1 each | still headings only |
  | Bibliography | 9 | 91 cited works, `apa` style |
  | Biography | 1 | empty |
  | **Total** | **73** (75) | |

  Each paper grows by about 2.5×: Vortex has about 12 two-column body pages in the camera-ready PDF
  (artifact appendix from p. 13, references from p. 14 of 16) and becomes 31 pages; the ASP-DAC paper
  (7 pages with references) becomes 16.
- **Figure size barely matters** (*verified*): with the papers' column-wide figures at their published size
  (0.6\textwidth ≈ 3.6 in) or at full text width (6 in), each chapter differs by 1 page.
- **Correction to Reports-002/003** (*verified*): the template's body text is **Computer Modern**, not
  Palatino. The class's `\maketitle` runs `\fontfamily{cmr}\selectfont` outside a group, so CM stays on for
  the rest of the document; the template's own sample PDF has its body in `SFRM1095` (CM) too. A copy of
  the trial with `\normalfont` after `\maketitle` prints the body in Palatino, keeps pp. 1–3 in CM and
  stays 73 pages. The human's "fonts follow the template" decision was made on the wrong description,
  so it is asked again (TODO-002).

## Where it is

| Item | Where |
|---|---|
| Branch | `trial-include-papers` in `dissertation/Dissertation6aecdcd7c2d285066b6e7d2f` (local only; Overleaf syncs `main` only). Commits `1f3b899` (trial), `c8a9d0b` (merge of `main` with the new chapter order) |
| PDF | `dissertation/trial-include-papers.pdf` (not in git). The clone is checked out on `main` again |
| `main` | `606adb4`: chapter order Platinum (3), MoE on WSC (4, candidate), Vortex (5), reconfigurable operators (6, candidate), Conclusion (7). 18 pages |

## How the papers were converted (mechanical; no wording changed)

A script copied each paper's section files (following `\input`) and the figures they use into
`Platinum/paper/` and `Vortex/paper/`. The paper clones in `previous-writings/` are unchanged (`git status`
empty).

| Change | Platinum | Vortex | Why |
|---|---|---|---|
| `\pn`, `\pn{}` → `\textit{Platinum}` / `\textit{Vortex}` (the macro's output) | 29 in text (+33 in comments) | 1 | human's request |
| `\cite` → `\parencite` | 31 in text | 51 | the template's author-year `apa` style |
| `figure*` / `table*` → `figure` / `table` | 2 figures | 1 figure | one column |
| negative `\vspace` removed | 23 in text | 0 | page-limit squeezing |
| column-wide figure widths `k\linewidth` → `k\paperfigwidth` | 8 graphics | 15 | keeps published size; one setting in the preamble |
| left out | abstract, keywords | abstract, CCS concepts, acknowledgements, artifact appendix | not chapter content |

The counts in the table are of uncommented text. Preamble additions on the branch: `algorithm`,
`algpseudocode`, `\paperfigwidth`, `\mypara` (Vortex's bold run-in heading, 19 uses), a no-op
`\Description` (ACM accessibility text, 17 uses). Bibliography: Vortex's 130 entries (checked against
Crossref and arXiv on 2026-10-09, per its `refs_hint.txt`) plus Platinum's 20 entries whose keys Vortex
lacks; the 11 shared keys have identical entries.

Each chapter keeps its paper's own Introduction and Background, which overlap Chapter 2; that overlap is
counted in the pages above.

## Format check on the trial (`check_format.py`)

| Rule | Result | Cause |
|---|---|---|
| F06 margins | FAIL, PDF pp. 31, 66, 68, 70 | an un-breakable citation "(Achiam et al., 2023)" in Vortex's first paragraph; long DOIs/URLs and arXiv IDs in the bibliography |
| F08b fonts | WARN | fonts inside figure PDFs: DejaVu Sans / STIX (matplotlib), Aptos, Cambria Math, DengXian, Segoe UI Symbol, Cascadia Mono, PingFang (Office-made figures) |
| F20 | FAIL, expected | 66 bookmarks, 271 links (`hyperref` still on) |
| F29 | FAIL | the 19 empty skeleton headings, plus two Platinum sections ("Methodologies", "System-Level Design") that open straight with a subsection |
| others | PASS | page numbers, blank pages, embedding, title case, names, copyright, one bibliography |

No LaTeX errors; no undefined references or citations. 16 overfull lines (5 in the paper texts, the
rest in the bibliography).

## Changes outside the branch

- `check_format.py`: follows nested `\input` (it had reported 0 figures and 0 tables for the trial), and
  treats the template's math fonts (mathabx `TeX-math*`, mathpazo `PazoMath*`) as math, not as foreign text fonts.
- `duke-template.md` (F08, source layout), `TODO-002`, `R01`, `R02`, correction notes in Reports-002/003.

## Not done

- No wording changed in the papers; no dissertation text written.
- The margin overflows and the figure fonts are not fixed (listed in TODO-002 for when the texts go in).
- Nothing pushed; the trial branch cannot go to Overleaf as a branch.
