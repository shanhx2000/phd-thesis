# Duke dissertation format — rules and checks

The formatting rules the Graduate School checks at the ProQuest format review, how each one is checked
here, and where the dissertation stands. Rule wording is quoted from the
[ETD guide, rev. 10/2025](../logistics/guidelines/gradschool/etd-guide-rev2025-10.md) (page numbers are the
guide's). The guide wins over this file and over the LaTeX template: the guide says the template "may not
reflect current formatting requirements".

**Run the checks** (after every structural change, and before the initial and final ProQuest submissions):

```bash
bash dissertation/build.sh && python3 dissertation/check_format.py
```

`check_format.py` covers the rules marked **auto**; it exits 1 on any FAIL. Margins are measured on the
rendered pages, so figures count. The rules marked **manual** need a person: go through them before
each ProQuest submission. Last run: **2026-11-09**, on the empty skeleton (18 pages).

## Rules

| ID | Rule (ETD guide) | Check | Status 2026-11-09 |
|---|---|---|---|
| F01 | Title in "Headline Capitalization, also known as Title Case"; "The title cannot be changed after the exam certificate is issued and signed by the committee." (p. 8) | auto (heuristic) + manual | PASS; working title = prelim title |
| F02 | "both a Title Page and an Abstract Title Page (labeled “Abstract”)"; bottom paragraph begins "An abstract of a dissertation", centered, "just above the 1-inch bottom margin" (p. 8) | manual (the class generates both) | looks right on pp. 1–2 |
| F03 | Committee names "as they are listed in the DukeHub system", without "professional titles, such as Dr., Ph.D., M.D." (p. 8) | auto (titles) + manual (DukeHub) | PASS. "Neil Gong" for now; "Zhenqiang Gong" is also correct (decided 2026-11-09). Confirm the DukeHub form before submission |
| F04 | If the committee form lists different people as Chair and Advisor, label the advisor "Thesis/dissertation Advisor" (p. 8) | manual | n/a so far: Yiran Chen is both |
| F05 | Copyright page after the Abstract Title Page: "(1) the copyright notice, (2) your full legal name, and (3) the year of submission" (p. 7), centered, just above the bottom margin (p. 8) | auto (link while `hyperref` is on) + manual | PASS: **"All rights reserved"** (decided 2026-11-09; the template's Creative Commons sample is commented out). **Check the wording with the department** before submission (TODO in `dissertation.tex`, listed by `check_format.py`). The class prints the **compile year** (`\number\year`; `\date{}` is ignored), so build the submission PDF in 2027 |
| F06 | "1.5-inch margin on the left side and a 1-inch margin on the top, right side, and bottom"; bottom "measured from below the page number"; everything, including figures and page numbers, inside (p. 8) | **auto** (rendered ink) | PASS (tightest: left 1.50, right 1.05, top 1.01, bottom 1.01 in) |
| F07 | Double-spaced, except multi-line list/TOC entries, title-page titles and bottom paragraphs, the copyright page, multi-line headings, indented quotations, footnotes and captions (pp. 8–9) | manual (class option `doublespace`) | — |
| F08 | "a commonly accepted font in your field (typically Times Roman, Garamond, Arial, or Helvetica) and consistently used throughout the document" (p. 9); fonts embedded | **auto** (families per page; embedding) | Skeleton PASS by decision: **keep the template's fonts** (decided 2026-11-09). *Corrected 2026-11-09:* the body text is **Computer Modern**, not Palatino: the class's `\maketitle` runs `\fontfamily{cmr}\selectfont` outside a group, so CM stays on after the title page (the template's own sample shows the same). Palatino (`mathpazo`) appears only in parts that reset the font, such as the abstract page, math and the bibliography; headings Helvetica. **Open: CM or Palatino body** (TODO-002). With the paper texts (trial branch), fonts embedded in figures appear: DejaVu/STIX (matplotlib), Aptos, Cambria Math, DengXian, Segoe UI Symbol, Cascadia Mono (Office). All embedded |
| F09 | Bold only for chapter/section headings, figure/table titles or captions, equations, and inside tables/figures (p. 9) | manual | — |
| F10 | Italics only in common practice (e.g. species names, bibliographic entries) (p. 9) | manual | — |
| F11 | Prefatory pages, chapters, appendices, bibliography and biography start on a new page (p. 9) | manual (class does it) | — |
| F12 | No color, highlighting or underlining in the text; web links in the same black font, not underlined (p. 9) | manual | — |
| F13 | No numbers on the Title, Abstract Title and Copyright pages; roman from the abstract as "iv"; arabic 1 on the first page of the Introduction; centered between the margins; "no symbols or dashes" (p. 9) | **auto** | PASS |
| F14 | Landscape pages: 1.5 in top margin, number rotated, on the left (pp. 9–10) | auto lists them; manual | none yet |
| F15 | Footnotes at the bottom of the page, numbered from 1 in each chapter, starting on the page where cited (p. 9) | manual | — |
| F16 | List of Tables / Figures / Schemes after the TOC, **if** the document has any; only titles in the TOC, at most two lines (pp. 9–10) | auto (lists printed with nothing in them) + manual | **WARN**: the template always prints both lists; there are no tables or figures yet |
| F17 | Table number, title and caption **above** the table; figure number, title and caption **below**; single-spaced; no "continued" captions; no text wrapped beside a float; floats centered, not side by side (pp. 9–10) | manual | — |
| F18 | Page order and titles: Title, Abstract Title, Copyright (no numbers, not in TOC); Abstract (iv); Dedication (optional); Table of Contents; List of Tables; List of Figures; List of Schemes; List of Abbreviations (alphabetical); Acknowledgements (optional); Introduction (1); research chapters; Conclusion(s); Appendices; References / Bibliography / Works Cited; Biography (optional) (p. 10) | auto (parts) + manual | order matches. The class titles the abbreviations list "List of Abbreviations and Symbols"; fix with `\renewcommand\loaname{List of Abbreviations}` when the list is enabled |
| F19 | "Blank pages are not allowed within the submission." (p. 10) | **auto** | PASS |
| F20 | "There should be no bookmarks, internal links, or hyperlinking within the submission." (p. 10) | **auto** (bookmarks, link annotations; hyperref options) | **FAIL, expected while drafting**: 67 bookmarks. Turn `hyperref` off (or load it with `draft`) for the ProQuest PDF; with `draft`, `\href` prints its text without a link |
| F21 | Abstract presents the problem, approach, findings and conclusions; no chapter abstracts (p. 10) | manual | — |
| F22 | One bibliography for the whole manuscript, none per chapter; single-spaced within, double-spaced between entries; alphabetical or numbered (p. 11) | auto (count) + manual | PASS (1). Style: **the template's `apa`** (decided 2026-11-09) |
| F23 | Biography optional, about one page, third person; no CV, no date or place of birth (p. 11) | manual | — |
| F24 | Published articles "must be reformatted" and "logically connected and integrated"; reprints bound together are not acceptable (p. 11) | manual | chapters 3–4 are built from the papers |
| F25 | Collaborative work: your contribution and the relationship to the dissertation "summarized in the Introduction and listed on the first page of the relevant chapter"; "The text of your chapters must be your own" (p. 12) | manual | placeholders: Introduction §1.5 and the top of chapters 3–4 |
| F26 | Generative AI used for scholarly content: discussed in advance with advisor and committee, "fully disclosed and explained in a preface to the relevant chapter(s)" (p. 12) | manual | — |
| F27 | Plagiarism: iThenticate scan through the advisor is encouraged (p. 12) | manual | — |
| F28 | Copyrighted material: written permission from the copyright holder, "Even if you are the sole author" (p. 12) | manual | Platinum (ASP-DAC 2026): ask the copyright holder. Vortex and the GLSVLSI paper: their sources set `\setcopyright{cc}`; check the licence terms |
| F29 | "Submissions with blank sections will be rejected." Complete document (pp. 5, 8) | **auto** (empty headings in the source) | **FAIL, expected now**: 61 empty headings in the skeleton |
| F30 | Written in English (p. 5) | manual | — |
| F31 | "Use the most up-to-date Adobe Acrobat to convert your document to PDF. If you use an alternate PDF creator, your file may not be valid." (p. 5) | open question | ask the ETD administrator (TODO-002) |
| F32 | Supplemental files listed in the dissertation; no images unrelated to the research, including in the dedication and biography (p. 11) | manual | — |
| F33 | No "confidential, proprietary or sensitive personal information" (p. 5) | manual | — |

## What the template does that the rules do not want

Found by building the template (2026-11-05, [Reports-002](../agents/reports/Reports-002-dissertation-template-comparison.md)) and the skeleton (2026-11-09):

1. `hyperref` with `bookmarks, colorlinks` → bookmarks and links in the PDF (F20).
2. Three font families, and Computer Modern on the title, abstract-title and copyright pages and in the TOC
   leaders (F08). Palatino is not in the guide's "typical" list. *Kept: the template's fonts (decided 2026-11-09).*
   The class's `\maketitle` switches to Computer Modern without a group, so the **body text is CM too**,
   although `\usepackage{mathpazo}` suggests Palatino. Tested on a copy of the trial: one line `\normalfont` after
   `\maketitle` gives a Palatino body; pp. 1–3 stay CM; the page count does not change (73).
3. The copyright year and the title-page year are the year of compilation; `\date{}` does nothing (F05).
4. "List of Abbreviations and Symbols" instead of "List of Abbreviations" (F18).
5. List of Tables and List of Figures are printed even when empty (F16).
6. The class file says `\ProvidesClass{dukedissertation2023}` but is named `dukedissertation2025.cls`
   (a harmless warning).

## Source layout (Overleaf project)

`dissertation.tex` includes: `Abstract/`, `Acknowledgements/`, (`Abbreviations/`, off), `Introduction/`,
`Background/`, `Platinum/`, the candidate `MoEWSC/`, `Vortex/`, the candidate `ReconfigOperator/`
(chapter order decided 2026-11-09), `Conclusion/`, `Bibliography/references.bib`, `Biography/`. The original template files are in `template/`
(not compiled).
