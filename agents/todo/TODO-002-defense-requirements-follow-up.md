# TODO-002 — follow-up from the official requirements

Created 2026-11-05 from [Reports-001](../reports/Reports-001-fetch-dissertation-defense-guidelines.md).
The sources are indexed in [`logistics/guidelines/README.md`](../../logistics/guidelines/README.md).
Delete this file when every box is ticked (`G01` §2).

## For the human

- [x] ~~Choose the graduation term~~ — May 2027 (human, 2026-11-05). Defense date options
      A = Tue Feb 23, 2027 and B = Thu Mar 18 or Fri Mar 19, 2027 (was Mar 25 until 2026-11-09) are open; all dates are tracked in
      [`TIMELINE.md`](../../TIMELINE.md), which replaces the date items here.
- [ ] **Ask the ECE Grad Team (ecephdteam@duke.edu)** about the points where the sources disagree
      ([README](../../logistics/guidelines/README.md#where-the-sources-disagree-or-need-a-closer-look), items 1–2):
      how to report a committee unchanged since the prelim (Kuali form or email), and who submits a
      changed committee (you or the DGSA).
- [ ] **Ask the Graduate School ETD administrator (gradacademics@duke.edu)** whether a PDF built
      directly by LaTeX is accepted, since the ETD guide says to convert with Adobe Acrobat and warns
      that "an alternate PDF creator" may give an invalid file (README item 4).
- [ ] **Publisher permissions** for chapters built on your published papers. ETD guide: "Even if
      you are the sole author or one of several authors of material in a published book or journal,
      you must obtain written permission from the copyright holder". Also needed: a summary of your
      contribution and of each collaborator's, in the Introduction and on the first page of each
      such chapter ("Collaborative Work").
- [ ] **Generative AI disclosure.** ETD guide: any use of generative AI "in producing the scholarly
      content … must be discussed in advance among the student, advisor and committee, and must be
      fully disclosed and explained in a preface to the relevant chapter(s)." This repo uses AI agents,
      so decide with your advisor what counts as scholarly content.

## For an agent, once the Overleaf project is in `dissertation/`

- [x] ~~Check the project against the ETD guide's formatting rules~~ — rules F01–F33 with their
      checks are in [`dissertation/duke-template.md`](../../dissertation/duke-template.md); the
      mechanical ones run with `python3 dissertation/check_format.py` (2026-11-09). Re-run them as
      the text grows.
- [ ] No bookmarks, internal links or hyperlinking in the submitted PDF (rule F20, checked by
      `check_format.py`). Decide how the submission build turns `hyperref` off.
- [x] ~~Fonts (rule F08)~~ — keep the template's fonts (human, 2026-11-09). `check_format.py` now
      warns only if a family outside the template's set appears.
- [ ] **Body font, for the human (found after the decision above):** the template's body text is
      Computer Modern, not Palatino as first reported: the class's `\maketitle` leaves `\fontfamily{cmr}`
      on. Keep CM (what the template prints) or add `\normalfont` after `\maketitle` for a Palatino body
      (tested: same page count). [Reports-004](../reports/Reports-004-trial-include-papers-length.md).
- [ ] **When the paper texts go in (found by the trial, Reports-004):** long bibliography URLs and one
      long citation cross the right margin (F06, 4 pages); figures embed other fonts (DejaVu, STIX,
      Aptos, Cambria Math, DengXian, ...; F08); two Platinum sections start straight with a
      subsection (F29); a contribution statement on each chapter's first page.
- [x] ~~Bibliography style (rule F22)~~ — the template's `apa` (human, 2026-11-09).
- [ ] **Copyright text (rule F05), check with the department:** "All rights reserved" for now (human,
      2026-11-09; the template's Creative Commons text is commented out). Ask the ECE Grad Team whether
      that wording is right; a TODO in `dissertation.tex` marks the line.
- [x] ~~Committee name~~ — "Neil Gong" for now; "Zhenqiang Gong" is also correct (human, 2026-11-09).
- [ ] **Candidate chapters, for the human:** keep or drop the MoE-on-WSC and reconfigurable-operator
      chapters (both empty; `\include` lines marked CANDIDATE in `dissertation.tex`).

## Not fetched yet (public; fetch if needed)

- [ ] Graduate School [ETD Copyright Information](https://gradschool.duke.edu/academics/theses-and-dissertations/etd-copyright-information/)
      page: relevant to the publisher-permission item above.
- [x] ~~The Duke LaTeX template (Box ZIP)~~ — the Overleaf project is identical to the 2026-04 ZIP
      ([Reports-002](../reports/Reports-002-dissertation-template-comparison.md)).
