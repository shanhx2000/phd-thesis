# R02 — phd-thesis ENVIRONMENT (repo-specific)

**Repo-specific file.** Only what is true of *this repo and the host it runs on*. General rules
for shared machines are in `G03-SHARED-COMPUTE.md` — do not copy them here.

Last verified: **2026-11-05**. Everything below is **measured, with the command that measured
it**, not copied from documentation. Re-measure before relying on anything that changes
(disk, free VRAM): `bash agents/scripts/check_host.sh`.

---

## 1. Host

| Item | Value | Command |
|---|---|---|
| hostname | `hl279-cmp-04` | `hostname` |
| OS / kernel | Ubuntu 22.04.5 LTS / `5.15.0-153-generic` | `/etc/os-release`, `uname -r` |
| CPU | Intel Xeon Gold 6254 @ 3.10GHz, 72 logical cores; shared (load average 41.6 at 14:30) | `lscpu`, `nproc`, `uptime` |
| RAM | 1510 GiB | `free -g` |
| disk (the filesystem this repo is on) | `/home`: 56T, 11T free (81% used) | `df -h .` |
| GPUs | 4× NVIDIA TITAN RTX 24 GiB, in use by other people. **Not used by this repo.** | `nvidia-smi` |
| GPU topology | n/a — no GPU work here | — |
| CUDA toolkit vs driver | n/a — no GPU work here | — |
| sudo? | not checked; not needed (TeX Live is a user-space install) | — |

## 2. Shared GPU lease

n/a — this repo runs no GPU jobs. For the record, `bash agents/scripts/gpu_lease.sh where`
resolved to `/home/hs359/.gpu-leases` (the default; `GPU_LEASE_DIR` is empty in `local.env`).

## 3. Environment

| Item | Value | Command |
|---|---|---|
| env name / manager | none: no Python env. Only TeX is needed. | — |
| TeX | TeX Live 2026, user-space install in `~/texlive/2026`; `~/.bashrc` puts `~/texlive/2026/bin/x86_64-linux` on `PATH`, and `dissertation/build.sh` sets it itself | `which pdflatex` |
| engines | pdfTeX 3.141592653-2.6-1.40.29; `xelatex`, `lualatex`, `biber` present | `pdflatex --version` |
| `latexmk` | 4.88 (9 March 2026) | `latexmk -v` |
| fonts | Arial is not installed; a local `~/texmf` fontspec file maps `\setmainfont{Arial}` to Liberation Sans (same metrics). Only matters for XeLaTeX/LuaLaTeX projects that ask for Arial. | — |
| `gh` (GitHub CLI) | not installed | `which gh` |

`tlmgr` points at live CTAN, so never run `tlmgr update --all`.

## 4. Version control

| Item | Value |
|---|---|
| versioned? | yes |
| remote(s) | `origin` = `git@github.com:shanhx2000/phd-thesis.git` (cloned 2026-11-05, empty at clone time; visibility not checked, since `gh` is not installed) |
| default branch | `main` |
| nested repos that are NOT ours | `dissertation/Dissertation6aecdcd7c2d285066b6e7d2f/`, cloned 2026-11-05 at `aca2a31`; remote `https://git@git.overleaf.com/6aecdcd7c2d285066b6e7d2f`, branch `main` (local commits not pushed yet), plus the local-only branch `trial-include-papers` (paper texts included to measure length; Overleaf only syncs `main`); token through a repo-local `credential.helper` that reads `~/writings/overleaf-git-token`. Human-owned (`R01` §2.2); its tracking here is open (`TODO-001`). Also the five clones in `previous-writings/` (cloned 2026-11-09; branch `main`, except Vortex on `master`; same credential helper), read-only (`R01` §2.1); listed in `previous-writings/README.md`. |

## 5. Paths that matter

| Path | What it is | Writable? | In git? |
|---|---|---|---|
| `dissertation/build.sh` | dissertation build script | yes | yes |
| `dissertation/build/` | LaTeX aux files | yes (by `build.sh`) | no |
| `dissertation/<project>.pdf` | built dissertation | yes (by `build.sh`) | no (`*.pdf`) |
| `dissertation/Dissertation6aecdcd7c2d285066b6e7d2f/` | the manuscript (Overleaf clone) | only by approved rows (`R01` §2.2) | its own repo |
| `TIMELINE.md` | the human's deadline list | when asked; rotation rule in `R01` §2.3 | yes |
| `dissertation/check_format.py`, `dissertation/duke-template.md` | format checks and the rules they implement | yes | yes |
| `previous-writings/[…]…<overleaf-id>/` | earlier papers, Overleaf clones | no (`R01` §2.1) | their own repos |
| `previous-writings/prelim-slides/*.pptx`, `logistics/prelim/*.pdf` | prelim decks and forms | no | no (ignored) |
| `logistics/guidelines/` | official requirements | add files; never edit an official document | `.md` yes, `.pdf` no |
| `logistics/notes/` | the human's tracking | only when asked | yes |
| `uploads/` | the human's inbox | no (read only) | only `.gitkeep` |
| `~/writings/overleaf-git-token` | Overleaf git token, outside every repo | no | never |

## 6. Model weights, datasets, external data

n/a — none.

## 7. Relationship to sibling repos

- `~/writings/papers/`: the paper Overleaf clones, built with `papers/build.sh`.
  `dissertation/build.sh` follows the same pattern. Dissertation chapters may draw on those
  papers; read them there, do not copy their repos here.
- `~/writings/resume/`: the CV. No hand-off.
- `~/moe_ws/agent-workspace-template`: the template this repo was initialised from (version in
  `agents/.template-version`). Re-sync the general files with its `bin/sync_general.sh`.

## 8. Remote run hosts

n/a — everything runs on this host.
