#!/usr/bin/env bash
# Scaffold one auto-research run. Writes ONLY under <repo>/agents/research/; anything else exits.
#   bash agents/skills/auto-research/scripts/new_run.sh <slug>     # kebab-case, e.g. expert-replication
# Prints the run directory's absolute path on stdout (everything else goes to stderr, so
# run_dir=$(bash new_run.sh <slug>) works).
set -euo pipefail

# WRITE_ROOT is derived from this script's real location (works through the .claude/skills
# symlink) and deliberately accepts NO environment override -- an override is a hole in the fence.
self="$(readlink -f "${BASH_SOURCE[0]}")"
repo_root="$(cd "$(dirname "$self")/../../../.." && pwd)"
WRITE_ROOT="$repo_root/agents/research"

# Second assertion: whatever happened above, the root must end in agents/research inside a
# directory that really holds this skill.
case "$(readlink -m "$WRITE_ROOT")" in
  */agents/research) : ;;
  *) echo "FENCE VIOLATION: WRITE_ROOT resolved to '$WRITE_ROOT'; refusing" >&2; exit 1 ;;
esac
[ -f "$repo_root/agents/skills/auto-research/SKILL.md" ] || {
  echo "FENCE VIOLATION: $repo_root does not hold agents/skills/auto-research; refusing" >&2; exit 1; }

slug="${1:-}"
[ -n "$slug" ] || { echo "usage: new_run.sh <slug>" >&2; exit 2; }
[[ "$slug" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || {
  echo "error: slug must be lowercase kebab-case English, got '$slug'" >&2; exit 2; }

today="$(date +%Y-%m-%d)"
run_id="$(date +%Y%m%d)-${slug}"
run_dir="$WRITE_ROOT/runs/$run_id"

canon_root="$(readlink -m "$WRITE_ROOT")"
case "$(readlink -m "$run_dir")" in
  "$canon_root"/*) : ;;
  *) echo "FENCE VIOLATION: $run_dir is not inside $canon_root; refusing" >&2; exit 1 ;;
esac
[ -e "$run_dir" ] && { echo "error: $run_dir exists; pick another slug or deal with the old run" >&2; exit 1; }
mkdir -p "$run_dir/raw"

banner="> 🤖 **auto-research — machine-generated, not confirmed by a human.** run: \`${run_id}\` | generated ${today}"

if [ ! -f "$WRITE_ROOT/INDEX.md" ]; then
cat > "$WRITE_ROOT/INDEX.md" <<TPL
> 🤖 **auto-research — machine-generated, not confirmed by a human.** Index of all runs.

# auto-research runs

Everything under \`agents/research/\` is machine-gathered material (skill \`auto-research\`).
Nothing here has been confirmed by a human; promote material into the project only by hand.

| Run | Question (one line) | Top conclusion | Status |
|---|---|---|---|
TPL
fi

cat > "$run_dir/QUESTION.md" <<TPL
${banner}

# Question and search plan — ${slug}

## The question, verbatim

> (paste as given; do not rewrite)

## My reading of it (if this is off, stop me here)

## Sub-questions

1.
2.
3.

## Search terms

- English keywords:
- arXiv categories / venues:

## What this run will NOT cover

-
TPL

cat > "$run_dir/FINDINGS.md" <<TPL
${banner}
> Status ceiling: **brief ready** (nothing close-read). Ladder: skill \`paper-survey\` §3.

# ${slug} — findings

## Conclusions (first)

1.
2.
3.

## What it means for this project

| Tier | Content |
|---|---|
| possibly usable directly | |
| worth reading, needs adapting | |
| background only | |

## Findings by theme

### Theme A

## Contradictions

(where sources disagree, list them as they are — **do not reconcile**)

## Not found / could not get

## Open questions for the human

- [ ]
TPL

cat > "$run_dir/CANDIDATES.md" <<TPL
${banner}

# Candidates for the papers directory

**This skill never touches the papers directory.** Each entry carries what is needed to file
it; the human decides, then files it with skill \`paper-survey\`.

## 1. <ShortName>

- **Year / venue**:
- **Source**: arXiv:XXXX.XXXXX
- **Priority guess**: ★★☆ (how close to this project's question)
- **Why relevant (abstract only, not close-read)**:
- **Download**: \`curl -sSL -o XXXX.XXXXX.pdf https://arxiv.org/pdf/XXXX.XXXXX\`
- **Already in the repo?**: no / yes (see \`<path>\`)
TPL

cat > "$run_dir/SOURCES.md" <<TPL
${banner}

# Sources

The "original seen" column takes exactly one of: \`full text\` / \`abstract only\` / \`not obtained\`.

| # | Title | URL | Type | Original seen | Local copy |
|---|---|---|---|---|---|
| S1 | | | arXiv / official docs / second-hand blog | | \`raw/\` |
TPL

echo "created run: $run_id (append a row to agents/research/INDEX.md when done)" >&2
echo "$run_dir"
