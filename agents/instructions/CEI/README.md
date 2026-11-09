# CEI — lab-specific instructions

**Lab file**, synced from the agent template like the `G##` files (`bin/sync_general.sh`).
Fix it in the template, not in a repo.

**CEI** is the lab whose shared servers these rules govern. The files here hold rules set by the
lab for its own hosts. They are not general practice, so they are kept apart from the `G##` files.
Read them when this repo runs anything on a CEI host. A repo that never touches a CEI host can
ignore this folder, or delete it and record that in `R01`.

| File | Covers | Applies to |
|---|---|---|
| `CEI-01-SHARED-GPUS.md` | GPU 0 on halo and lighthouse: reservable and preemptible (2026-10-19) | any job on halo or lighthouse |

**Precedence:** a CEI rule is set by the lab, so it beats `G##` and `R##` for the hosts it
names. Where `G03` (shared compute) and a CEI file both speak, follow both; if they conflict,
follow the CEI file and tell the human.

Each rule records who set it, when, and how it reached this file. If the lab changes a rule,
update the file in the template, date the change, and keep the old wording in a "superseded"
note rather than deleting it.
