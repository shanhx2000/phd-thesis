# phd-thesis

Workspace for my PhD final dissertation and defense, and the logistics around them.

**Deadlines: [TIMELINE.md](TIMELINE.md)** (target May 2027; move each item to the end when it is done).

| Folder | Contents |
|---|---|
| `dissertation/` | The dissertation: the Overleaf clone `Dissertation6aecdcd7c2d285066b6e7d2f/` (Duke ETD LaTeX template), `build.sh`, the format rules [`duke-template.md`](dissertation/duke-template.md) and `check_format.py` |
| `defense/` | The defense talk and slides (empty for now) |
| `previous-writings/` | Earlier papers (Overleaf clones: prelim report, Platinum, Vortex, Frame Skipping, neuromorphic review) and the prelim slides; [index](previous-writings/README.md) |
| `logistics/guidelines/` | Official requirements: Graduate School and department rules, deadlines, forms |
| `logistics/prelim/` | Records of my prelim: forms, date, committee |
| `logistics/notes/` | My own tracking: timeline, committee, forms submitted, checklists |
| `uploads/` | Inbox: files I drop here for an agent to process (contents not in git) |
| `agents/` | Agent rules, skills and output (reports, notes, to-dos). Agents start at `AGENTS.md` |

## Build the dissertation

Needs TeX Live 2026 (`~/texlive/2026`). Aux files go to `dissertation/build/`, and the PDF is
written next to the project folder, outside the Overleaf repo.

```bash
bash dissertation/build.sh        # pdfLaTeX + biber, dissertation.tex
                                  # -> dissertation/Dissertation6aecdcd7c2d285066b6e7d2f.pdf
```

`ENGINE=xelatex` / `MAIN=<file>.tex` override the defaults. Then check the format:
`python3 dissertation/check_format.py` (rules and what is checked by hand: `dissertation/duke-template.md`).

PDFs are not committed (`.gitignore`).
