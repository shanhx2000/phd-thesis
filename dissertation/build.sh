#!/usr/bin/env bash
# Build the dissertation's Overleaf project with TeX Live 2026 and put the PDF next to the
# project folder, outside its Overleaf git repo. Same pattern as ~/writings/papers/build.sh.
#
# Usage: bash dissertation/build.sh [<project-folder>]
#   <project-folder>  folder under dissertation/; may be left out while there is exactly one
#   ENGINE=pdf        latexmk engine: pdf (pdfLaTeX, Overleaf's default) | xelatex | lualatex
#   MAIN=dissertation.tex   the root .tex file inside the project (the Duke template's name)
#   -> dissertation/<project-folder>.pdf   (aux files in dissertation/build/<project-folder>/)
set -euo pipefail

here="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
engine="${ENGINE:-pdf}"
main="${MAIN:-dissertation.tex}"

proj="${1:-}"
if [ -z "$proj" ]; then
    # Only folders that hold the root file count (not build/, __pycache__/ and the like).
    mapfile -t found < <(find "$here" -mindepth 2 -maxdepth 2 -type f -name "$main" ! -path "$here/build/*" -printf '%h\n' | xargs -r -n1 basename)
    if [ "${#found[@]}" -ne 1 ]; then
        echo "Name the project folder: found ${#found[@]} candidates under $here" >&2
        printf '  %s\n' "${found[@]}" >&2
        exit 2
    fi
    proj="${found[0]}"
fi
proj="${proj%/}"
src="$here/$proj"
[ -f "$src/$main" ] || { echo "No $main in $src (set MAIN=<file>.tex)" >&2; exit 2; }
case "$engine" in
    pdf|xelatex|lualatex) ;;
    *) echo "ENGINE must be pdf, xelatex or lualatex, not '$engine'" >&2; exit 2 ;;
esac

out="$here/build/$(printf '%s' "$proj" | tr -c 'A-Za-z0-9._-' '_')"
log="$out/latexmk.out"
pdf="$out/${main%.tex}.pdf"

export PATH="$HOME/texlive/2026/bin/x86_64-linux:$PATH"
mkdir -p "$out"
# \include{Dir/file} makes pdfLaTeX write Dir/file.aux under the output directory, and it cannot
# create Dir there itself (latexmk adds one missing folder per pass and gives up). Mirror the
# project's folders first.
(cd "$src" && find . -type d ! -path './.git' ! -path './.git/*' -print0) | (cd "$out" && xargs -0 mkdir -p)
cd "$src"

if latexmk -"$engine" -interaction=nonstopmode -halt-on-error -outdir="$out" "$main" >"$log" 2>&1; then
    cp "$pdf" "$here/$proj.pdf"
    echo "PDF:   $here/$proj.pdf ($(pdfinfo "$here/$proj.pdf" | awk '/^Pages:/ {print $2}') pages)"
else
    echo "Build failed; errors from $out/${main%.tex}.log:" >&2
    grep -A5 '^!' "$out/${main%.tex}.log" >&2 || tail -20 "$log" >&2
    exit 1
fi
