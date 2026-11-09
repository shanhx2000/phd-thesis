#!/usr/bin/env bash
# Scaffold one paper directory under $PAPERS_DIR (from agents/local.env; default survey/papers).
#
#   bash agents/skills/paper-survey/scripts/new_paper.sh <ShortName> <arxiv-id | pdf-url>
#   bash agents/skills/paper-survey/scripts/new_paper.sh <ShortName> --web <page-url>
#
# Examples:
#   bash agents/skills/paper-survey/scripts/new_paper.sh GPTQ 2210.17323
#   bash agents/skills/paper-survey/scripts/new_paper.sh SomeVendorPost --web https://example.com/post
#
# Creates <ShortName>/ with extract.py (or fetch.py), extracted/README.md and an ANALYSIS.md
# skeleton, with the download command and URL filled in. It downloads NOTHING -- the next
# command is printed for you.
set -euo pipefail

usage() { sed -n '2,13p' "$0"; exit 1; }
[ $# -ge 2 ] || usage

SKILL="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
ROOT="$(cd "$SKILL/../../.." && pwd)"
[ -f "$ROOT/agents/local.env" ] && . "$ROOT/agents/local.env"
PAPERS_DIR="${PAPERS_DIR:-survey/papers}"
PAPERS_INDEX="${PAPERS_INDEX:-survey/README.md}"
TPL="$SKILL/templates/paper"

NAME="$1"; shift
[[ "$NAME" =~ ^[A-Za-z0-9._+-]+$ ]] || { echo "!! ShortName must have no spaces or slashes: '$NAME'"; exit 1; }
DEST="$ROOT/$PAPERS_DIR/$NAME"
[ -e "$DEST" ] && { echo "!! $PAPERS_DIR/$NAME already exists; nothing done."; exit 1; }

MODE=pdf
if [ "$1" = "--web" ]; then MODE=web; shift; fi
SRC="${1:?missing source}"

mkdir -p "$DEST/extracted"
cp "$TPL/extracted/README.md" "$DEST/extracted/README.md"

# sed with | as the delimiter: URLs contain / but not |
if [ "$MODE" = web ]; then
    STEM="$(echo "$NAME" | tr '[:upper:]' '[:lower:]')"
    sed -e "s|__URL__|$SRC|g" -e "s|__STEM__|$STEM|g" "$TPL/fetch.py" > "$DEST/fetch.py"
    DOWNLOAD="python3 fetch.py --refetch"
    URL="$SRC"
    NEXT="cd $PAPERS_DIR/$NAME && python3 fetch.py"
else
    case "$SRC" in
        http*) URL="$SRC"; STEM="$(basename "${SRC%.pdf}")"; PDFURL="$SRC" ;;
        *)     URL="https://arxiv.org/abs/$SRC"; STEM="$SRC"; PDFURL="https://arxiv.org/pdf/$SRC" ;;
    esac
    DOWNLOAD="curl -sSL -o $STEM.pdf $PDFURL"
    sed -e "s|__DOWNLOAD__|$DOWNLOAD|g" "$TPL/extract.py" > "$DEST/extract.py"
    NEXT="cd $PAPERS_DIR/$NAME && $DOWNLOAD && python3 extract.py"
fi

sed -e "s|__NAME__|$NAME|g" \
    -e "s|__URL__|$URL|g" \
    -e "s|__DOWNLOAD__|$DOWNLOAD|g" \
    -e "s|__DATE__|$(date +%F)|g" \
    -e "s|__STATUS__|pdf missing|g" \
    "$TPL/ANALYSIS.md" > "$DEST/ANALYSIS.md"

echo "created $PAPERS_DIR/$NAME/"
find "$DEST" -type f | sed "s|$ROOT/|  |"
echo
echo "next:"
echo "  $NEXT"
echo "  # then fill ANALYSIS.md (every __PLACEHOLDER__ must go), verify the publication"
echo "  # info (skill paper-survey §2), and add a row to $PAPERS_INDEX"
