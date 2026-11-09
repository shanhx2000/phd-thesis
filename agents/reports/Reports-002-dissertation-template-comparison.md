# Reports-002 — dissertation Overleaf project vs the Duke LaTeX template (2026-04)

Date: 2026-11-05. Task: clone the dissertation's Overleaf project into `dissertation/`, compare it with
the Graduate School's LaTeX template ZIP, and build it locally.

## Conclusion

- **The Overleaf project is the official template, unchanged.** All 29 files are byte-identical to
  `Duke LaTeX Template 2026-04.zip` (`diff -rq` empty; *verified*). The ZIP you uploaded is the file currently
  on the Graduate School's Box link: same SHA-1 `379991480c0db1b40212fc618d3bd595e3f58c16`, 580,653 bytes
  (*verified* 2026-11-05).
- **It builds here:** `bash dissertation/build.sh` → `dissertation/Dissertation6aecdcd7c2d285066b6e7d2f.pdf`,
  40 pages, pdfLaTeX + biber, no undefined references (*verified*). The build needed one fix in `build.sh`
  (below). The Overleaf repo stays clean after a build.
- **The template conflicts with the ETD guide on links and bookmarks.** `dissertation.tex` line 114 loads
  `hyperref` with `bookmarks, bookmarksnumbered, colorlinks`; the built PDF has **33 bookmark entries and
  22 link annotations (6 web links, 16 internal)** (*verified* with `qpdf --json` and `pdfinfo -url`). The
  ETD guide: "There should be no bookmarks, internal links, or hyperlinking within the submission." The ETD
  guide also says the LaTeX template "may not reflect current formatting requirements". Proposed handling
  is below; nothing in the manuscript was changed (`R01` §2.2).

## The clone

| Item | Value |
|---|---|
| folder | `dissertation/Dissertation6aecdcd7c2d285066b6e7d2f` (papers naming pattern `<Name><overleaf-id>`; rename with `mv` if you prefer another name) |
| remote | `https://git@git.overleaf.com/6aecdcd7c2d285066b6e7d2f`; token via repo-local `credential.helper` reading `~/writings/overleaf-git-token` (not in the URL or config) |
| history at clone time | 1 commit, `aca2a31` "Update on Overleaf.", 2026-11-05 19:45 UTC |
| root file / engine | `dissertation.tex`; `hyperref` is loaded with the `pdftex` driver, so pdfLaTeX; bibliography with `biblatex` + `biber` (style `apa`) |
| class | `dukedissertation2025.cls`, changelog last entry 2025-08-13 (Michael Gao); the file itself still says `\ProvidesClass{dukedissertation2023}`, which only causes a warning |

## Template vs ZIP

| Check | Result |
|---|---|
| file list | the same 29 files |
| content | identical (`diff -rq --exclude=.git` empty) |
| PDF shipped inside the template (`dissertation.pdf`) | **stale**: built from an older class. Compared with our build it shows "2023" and "Supervisor" where the current class prints "2025"/"2026" and "Advisor", and it lacks the 2025 dot leaders in the table of contents. Do not use it as the reference; use our build or Overleaf's. |
| build leftovers committed in the template | `dissertation.pdf`, `.bcf`, `.lof`, `.lot`, `.run.xml`, and an empty `Pictures/dukeshield-.png.4og` |

## Things in the template to check against the ETD guide

Observations only. Each needs a decision by you; once the content is real, the full check goes into a
decision table (TODO-002).

| # | Template | ETD guide (rev. 10/2025) | Proposal |
|---|---|---|---|
| 1 | `hyperref` with `bookmarks`, `colorlinks` (all link colours black) | "There should be no bookmarks, internal links, or hyperlinking within the submission." | For the submitted PDF: load `hyperref` with `draft` (keeps `\href`/`\url` text, writes no links or bookmarks) or drop the option set. Verify with `qpdf --json` (bookmarks = 0, link annotations = 0). |
| 2 | default font Palatino (`\usepackage{mathpazo}`; a comment offers Times via `mathptmx`). *Corrected 2026-11-09 ([Reports-004](Reports-004-trial-include-papers-length.md)): the body text actually prints in Computer Modern, because the class's `\maketitle` sets `\fontfamily{cmr}` outside a group* | "All text must be in a commonly accepted font in your field (typically Times Roman, Garamond, Arial, or Helvetica)" | Ask the ETD administrator, or switch to Times. |
| 3 | sample copyright text: "All rights reserved except the rights granted by the [hyperlinked] Creative Commons Attribution-Noncommercial Licence" | template copyright page: "Copyright by / [Full Name] / [Current Year]" | Decide the copyright wording; at least remove the hyperlink (row 1). |
| 4 | PDF made by pdfTeX | "Use the most up-to-date Adobe Acrobat to convert your document to PDF. If you use an alternate PDF creator, your file may not be valid." | Ask the ETD administrator (already in TODO-002). |
| 5 | margins per its own guide chapter: "1in top, 1in right, 1.5in left, 1in below footer" | "1.5-inch margin on the left side and a 1-inch margin on the top, right side, and bottom" | Consistent on paper; measure on the real PDF later. |

## `build.sh` change

`\include{./Appendix1/chLorem3}` makes pdfLaTeX write `Appendix1/chLorem3.aux` inside the output directory,
and it cannot create `Appendix1/` there. latexmk 4.88 creates one missing folder per pass and then stops
("I can't write on file `./Appendix1/chLorem3.aux'"). `build.sh` now mirrors the project's folder tree into
`dissertation/build/<project>/` before compiling. Its default root file is now `dissertation.tex`.
*Verified:* a clean build passes (4 pdfLaTeX runs, biber).

## Not done

- Did not edit the manuscript (rows 1–3 are proposals).
- Did not compare our PDF with Overleaf's own compile: Overleaf's output is not in git, and the PDF in the
  repo is stale. You can download Overleaf's PDF into `uploads/` if you want that check.
- Did not decide how `phd-thesis` backs up the clone ([TODO-001](../todo/TODO-001-workspace-open-decisions.md)).
