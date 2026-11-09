#!/usr/bin/env bash
# Read-only status sweep of $PAPERS_DIR (from agents/local.env). Per paper directory: the
# declared status, whether full text is actually extracted, whether the PDF is present, and
# how many __PLACEHOLDER__s are left in ANALYSIS.md. Then: pending uploads, and papers missing
# from the index.
#
#   bash agents/skills/paper-survey/scripts/check_survey.sh
#
# Run it before updating the index -- the status table there must match reality.
set -uo pipefail

SKILL="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
ROOT="$(cd "$SKILL/../../.." && pwd)"
[ -f "$ROOT/agents/local.env" ] && . "$ROOT/agents/local.env"
PAPERS="$ROOT/${PAPERS_DIR:-survey/papers}"
INDEX="$ROOT/${PAPERS_INDEX:-survey/README.md}"
UPLOADS="$ROOT/${PAPERS_UPLOADS:-survey/uploads}"

echo "########## papers ($PAPERS) ##########"
printf '  %-28s %-16s %-9s %-5s %s\n' DIR STATUS EXTRACTED PDF PLACEHOLDERS
n=0
for d in "$PAPERS"/*/; do
    [ -d "$d" ] || continue
    n=$((n+1))
    name="$(basename "$d")"
    a="$d/ANALYSIS.md"
    status="(no ANALYSIS.md)"; holes=0
    if [ -f "$a" ]; then
        status="$(sed -n 's/^[Ss]tatus: *\*\*\([^*]*\)\*\*.*/\1/p' "$a" | head -1)"
        [ -z "$status" ] && status="(unparsed)"
        holes="$(grep -o '__[A-Z_]*__' "$a" | sort -u | wc -l)"
    fi
    ext="no"; [ -n "$(ls -A "$d/extracted" 2>/dev/null | grep -v '^README.md$')" ] && ext="yes"
    pdf="no"; ls "$d"/*.pdf >/dev/null 2>&1 && pdf="yes"
    flag=""
    case "$status" in
        "pdf missing") [ "$ext" = yes ] && flag="  <- text exists; raise to pdf ready?" ;;
        *ready*)       [ "$ext" = no ]  && flag="  <- claims a read but no extracted text" ;;
    esac
    printf '  %-28s %-16s %-9s %-5s %s%s\n' "$name" "$status" "$ext" "$pdf" "$holes" "$flag"
done
[ "$n" = 0 ] && echo "  (empty -- no papers filed yet)"

echo
echo "########## uploads (should hold nothing but README.md) ##########"
pending="$(ls -A "$UPLOADS" 2>/dev/null | grep -v '^README.md$')"
if [ -n "$pending" ]; then
    echo "$pending" | sed 's/^/  PENDING: /'
    echo "  -> file these into their paper directories, then clear the inbox."
else
    echo "  (clear)"
fi

echo
echo "########## index coverage ($INDEX) ##########"
if [ -f "$INDEX" ]; then
    for d in "$PAPERS"/*/; do
        [ -d "$d" ] || continue
        name="$(basename "$d")"
        grep -q "$name" "$INDEX" || echo "  MISSING from index: $name"
    done
    echo "  (nothing above == every paper directory is listed)"
else
    echo "  no index file yet"
fi
