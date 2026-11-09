# TODO-001 — open decisions from the workspace set-up

Created 2026-11-05, when the repo was initialised from the agent template. Each item is waiting
on the human; the current default is what the repo does until they decide. Delete this file
when every box is ticked (`G01` §2).

## Waiting on the human

- [ ] **How `phd-thesis` backs up the dissertation's Overleaf clone** (and, since 2026-11-09, the
      five clones in `previous-writings/`, which Overleaf already keeps). The clone is a nested
      git repo in `dissertation/`, with Overleaf as its remote. Options:
      (a) ignore it here: Overleaf keeps the history, and this repo holds only the build script
      and agent output;
      (b) copy its files into a tracked folder after each round of edits, as
      `~/writings/resume/shan-resume` does for the CV.
      *Default:* nothing; the clone shows as untracked and must not be `git add`-ed (`R01` §4).
      Once decided, add the matching `.gitignore` rule.
- [x] ~~The Overleaf clone's folder name~~ — cloned 2026-11-05 as
      `Dissertation6aecdcd7c2d285066b6e7d2f` (the suggested pattern; the human can rename it with `mv`).
- [ ] **Official originals in `logistics/guidelines/` (PDF, DOCX, PPTX): in git or not?**
      *Default:* not in git (`*.pdf` from the template; `.docx` / `.pptx` there added
      2026-11-05); the verbatim Markdown extract next to each one is committed. Two of them come
      from login-only Duke pages (the ECE timeline example on Box, the Canvas text), which matters
      if the GitHub repo is or becomes public; its visibility is unchecked. To track the originals,
      remove the guidelines lines from `.gitignore` and add `!/logistics/guidelines/**/*.pdf`.
- [ ] **`uploads/` contents: in git or not?** *Default:* not in git (`/uploads/*`); it is an
      inbox, and what is made from each file is filed in a tracked folder.
- [x] ~~Which university, Graduate School, department and defense term~~ — Duke, The Graduate
      School, ECE (2026-11-05). The defense term is still open: [TODO-002](TODO-002-defense-requirements-follow-up.md).

## For an agent, once the Overleaf project is in `dissertation/`

- [x] ~~Engine and root file~~ — pdfLaTeX (`hyperref` loads the `pdftex` driver), `dissertation.tex`;
      `build.sh` defaults updated and a clean build passes (2026-11-05,
      [Reports-002](../reports/Reports-002-dissertation-template-comparison.md)).
- [ ] Compare page count and text with **Overleaf's own** compile: needs the human to download
      Overleaf's PDF into `uploads/` (the `dissertation.pdf` committed in the project is stale).
- [x] ~~Update `R01` §1 and `R02` §4–§5~~ — done 2026-11-05.
