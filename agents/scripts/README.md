# agents/scripts/ — reusable scripts for this repo

One-off commands do not go here (`G01` §2). Skill-specific scripts live inside their skill
(`agents/skills/<name>/scripts/`).

| Script | What it does | From the template? |
|---|---|---|
| `next_number.sh <notes\|reports\|todo>` | next free `NNN`, checking the tree **and** every branch | yes |
| `check_host.sh` | host, disk, GPUs, leases, repo state, next numbers — read-only | yes |
| `commit_paths.sh <branch> <base> "<msg>" <path>...` | commit named paths to a branch without touching the checkout, index or tree (`G06` §2) | yes |
| `gpu_lease.sh <status\|free\|claim\|attach\|renew\|release\|reap\|where>` | GPU leases shared by every repo on the host (`G03` §3, skill `gpu-job`) | yes |
| `lease_guard.sh <gpus> <pid> [ttl] [poll]` | renews a lease while a job lives, releases when it dies | yes |

Scripts marked "from the template" are re-synced by the template's `bin/sync_general.sh`; fix
them in the template. Add this repo's own scripts below the table with one line each.

⚠️ **`gpu_lease.sh` only excludes repos that use the same lease directory.** It is resolved
from `$GPU_LEASE_DIR`, then `agents/local.env`, then `$HOME/.gpu-leases` — never from the
script's own location. Check with `gpu_lease.sh where` (`G03` §3).

- [build_defense.py](build_defense.py) generates both December 2026 PowerPoint decks from the local source material.
- [check_defense.py](check_defense.py) checks package links, shape identifiers, speaker notes and corresponding previews. See [rebuild instructions](../notes/Notes-001-dissertation-drafting.md#rebuilding-the-presentations).
- [defense_mac.sh](defense_mac.sh) runs the isolated FP16 and INT8/INT18 arithmetic comparison on cmp00. This archived MAC experiment is separate from the current multiplier comparison.
- [defense_figures.py](defense_figures.py) sizes the defense figures and builds editable diagrams for the PowerPoint generator.
- [defense_mul.sh](defense_mul.sh) extends the survey multiplier sweep on cmp00 for BF16 and E2M1. See [slide 3 of the complete guide](../../defense/slides-outline/Haoxuan_261215-Dissertation_Complete.md) for area assumptions and the NVFP4 model.
