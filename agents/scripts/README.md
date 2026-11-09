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
