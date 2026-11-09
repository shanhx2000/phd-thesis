# Reports-003 — dissertation skeleton, earlier writings, format rules

Date: 2026-11-09. Task: clone five earlier Overleaf projects into a separate folder; file the uploaded
prelim slides and forms; set up the dissertation's chapter structure from the Duke template and the prelim
outline (headings only, no text), keeping the template's files in a `template/` folder; write
`duke-template.md` with the format rules and checks.

## Conclusion

- **Skeleton builds and passes the format checks that apply now** (*verified*): 18 pages; title,
  abstract-title and copyright pages, then Abstract (iv), TOC, lists, Acknowledgements, Chapters 1–7,
  Bibliography, Biography. `check_format.py` passes page size, margins, page numbering, blank pages,
  fonts embedded, title case, committee names, one bibliography. It fails F20 (67 bookmarks) and F29
  (61 empty headings), both expected for a skeleton.
- **Structure** (from the prelim's agenda "For quantized models, how can we further improve the efficiency?"):
  1 Introduction · 2 Background · 3 Platinum (ASP-DAC 2026) · 4 Vortex (ASPLOS '27) ·
  5 *candidate*: mixed precision for MoE on wafer-scale chips · 6 *candidate*: reconfigurable operator
  design automation (FP16 / 2×INT8 MAC) · 7 Conclusion. Chapter 3–4 headings follow the papers' sections.
- **Nothing was committed or pushed to Overleaf.** The changes are in the local clone's working tree only.
- **New format finding:** the template typesets the title, abstract-title and copyright pages, and the TOC
  dot leaders/numbers, in Computer Modern, while the body is Palatino and headings Helvetica. *(Corrected in
  [Reports-004](Reports-004-trial-include-papers-length.md): the body text is Computer Modern too.)* The guide asks
  for one font "consistently used throughout the document" (rule F08; decision in TODO-002).

## What was done

| Item | Where | Notes |
|---|---|---|
| 5 Overleaf clones | `previous-writings/` | renamed `[Venue]Name<overleaf-id>`; venues from the resume's publication list and the sources' `\acmConference` lines; read-only (`R01` §2.1). Index: `previous-writings/README.md` |
| prelim slides | `previous-writings/prelim-slides/` | copies, local only; outline in the index |
| prelim forms | `logistics/prelim/` | copies, local only; facts (date Jul 22, 2025; committee; title) in its README, without IDs |
| template files | `dissertation/Dissertation…/template/` | all sample files moved there unchanged (nothing deleted); original `dissertation.tex` copied; `template/README.md` |
| skeleton | `Abstract/`, `Acknowledgements/`, `Abbreviations/` (off), `Introduction/`, `Background/`, `Platinum/`, `Vortex/`, `MoEWSC/`, `ReconfigOperator/`, `Conclusion/`, `Biography/`, `Bibliography/references.bib` | headings, labels and source comments only |
| format rules | `dissertation/duke-template.md` | F01–F33, each quoted from the ETD guide with its page; 25 quotes and pages checked against the PDF by script |
| checks | `dissertation/check_format.py` | margins on the rendered pages; page numbers; blank pages; bookmarks/links; fonts; source checks |
| timeline | `TIMELINE.md` | prelim date found → 4-year limit Jul 22, 2029 (row moved to *Done*) |

## Choices made without asking (all reversible; please confirm)

| # | Choice | Why |
|---|---|---|
| 1 | Clone folder names, e.g. `[ASPLOS27]Vortex…`, `[Prelim25]Report…` | the papers workspace's naming pattern |
| 2 | Vortex = the published form of the prelim's "Residual Quantization Enabled Dynamic Precision" line | both are vector/residual-quantization accelerators; marked "to confirm" in `Vortex/vortex.tex` |
| 3 | Frame Skipping (GLSVLSI '26) and the neuromorphic review are not chapters | outside "acceleration for quantized models" |
| 4 | Working titles for the two candidate chapters | from your description; titles only |
| 5 | Title page data: prelim title, Yiran Chen as supervisor, the four other prelim members | prelim forms; check names against DukeHub (F03) |
| 6 | Template's CC-licence copyright text, `\nocite{*}` and sample `\dedication` commented out | the CC text grants rights on your behalf; `\nocite{*}` would list uncited entries |
| 7 | `hyperref`, fonts and the `apa` style left as in the template | open decisions (TODO-002) |
| 8 | Section "Mixture-of-Experts Models" in Chapter 2 | only needed if the MoE chapter stays |

### Rulings (human, 2026-11-09)

| # | Ruling | Applied |
|---|---|---|
| 1 | Folder names: keep | no change |
| 5 | Committee member: "Neil Gong" for now ("Zhenqiang Gong" is also correct) | `\member{Neil Gong}` |
| 6 | Copyright: follow the template, then changed the same day to "All rights reserved", to be checked with the department | `\copyrighttext{All rights reserved}` with a TODO comment; the Creative Commons sample stays commented out; `\nocite{*}` and the sample `\dedication` stay commented out (not ruled) |
| 7 | Fonts and bibliography style: follow the template | no source change; `check_format.py` F08b passes the template's three families and warns on any other; F05 is now WARN while `hyperref` makes links |

Still open: 2 (Vortex mapping), 3, 4 (candidate titles), 8, and the `hyperref` part of 7.
After the rulings: 18 pages; no link annotations (67 bookmarks remain); `check_format.py` lists each TODO in
`dissertation.tex`. `build.sh` now
picks the project folder by its `dissertation.tex`, so a stray folder such as `__pycache__` no longer stops it.

## Verification

- Build: `bash dissertation/build.sh` → 18 pages; log warnings only "Empty bibliography" (no citations yet).
- `check_format.py` on the skeleton: 2 FAIL (F20, F29), 3 WARN (F08b fonts, F20s hyperref, F16 empty lists).
- `check_format.py` on a deliberately broken PDF (0.6 in left margin, page number on p. 1, a page with
  only its number, links): it reported F06, F13, F19 and F20 as FAIL. Two checker bugs were found and
  fixed on the way (text boxes overstate the bottom margin by about 1.4 pt, so margins are measured on
  rendered ink; the title page's year line was mistaken for a page number).
- Clones in `previous-writings/` have no local changes (`git status` empty in each).

## Not done

- No text written (as asked).
- No commit in the Overleaf clone and no push: the human decides when it goes to Overleaf.
- Bibliography not merged from the papers' `.bib` files.
- `check_format.py` does not check spacing, captions, footnotes or colour; those are listed as manual
  in `duke-template.md`.
