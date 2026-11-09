# asd-ste100 — vendored copy

Rewrites English that an agent or another system must parse (tool descriptions, error
messages, prompts, agent-to-agent text) into Simplified Technical English (STE, the
controlled-language standard ASD-STE100). `scripts/ste-lint.py` is a Python-standard-library
linter for the structural rules. This folder is the skill itself (upstream's repo root);
this file and `UPSTREAM.env` are ours, not upstream's.

| | |
|---|---|
| Upstream | https://github.com/danyuchn/asd-ste100-skill |
| Our fork | `git@github.com:shanhx2000/asd-ste100-skill.git` (update from here) |
| Commit | `3944283c183eea13fe5bd902b572da3b4de8bf44` (2026-10-14), skill version 0.4.0 |
| License | MIT (`LICENSE`); keep the file |
| Copied | 2026-10-15, whole repo. Reviewed then: no network, no subprocess, writes only a temp dir under `--selftest`, no `allowed-tools`, no hooks |

Its `README.md` gives upstream's install commands (`npx skills add`, a clone into the
personal skills folder). Ignore them here: enabling goes through `../enabled-skills.txt`.

## Local changes

| Date | File | Change | Why |
|---|---|---|---|
