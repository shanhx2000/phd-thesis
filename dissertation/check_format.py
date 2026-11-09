#!/usr/bin/env python3
"""Mechanical checks of the dissertation against the Duke ETD guide (rev. 10/2025).

    python3 dissertation/check_format.py [PDF] [--src PROJECT_DIR]

Defaults: the one built PDF next to a project folder under dissertation/, and that project folder.
Rule IDs (F01..F31) are the ones in dissertation/duke-template.md, which also lists the rules that
need a human eye. Needs poppler-utils (pdfinfo, pdftotext, pdffonts, pdfimages) and qpdf.
Exit status 1 if any check FAILs. Margins (F06) are measured on the rendered page, so figures count;
page numbers (F13) and blank pages (F19) are read from the text layer.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PT = 72.0                       # points per inch
LEFT, OTHER = 1.5 * PT, 1.0 * PT
TOL = 1.0                       # pt of slack for rounding in pdftotext boxes
results = []


def report(rule, status, msg):
    results.append((rule, status, msg))


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def default_paths():
    projects = [d for d in sorted(os.listdir(HERE))
                if os.path.isdir(os.path.join(HERE, d)) and d not in ("build",)
                and os.path.exists(os.path.join(HERE, d, "dissertation.tex"))]
    if len(projects) != 1:
        sys.exit(f"name the PDF and --src: found projects {projects}")
    return os.path.join(HERE, projects[0] + ".pdf"), os.path.join(HERE, projects[0])


# ----------------------------------------------------------------------------- PDF checks
def pdf_words(pdf):
    """[(width, height, [(xmin, ymin, xmax, ymax, word), ...]) per page] from pdftotext -bbox."""
    html = run("pdftotext", "-bbox", pdf, "-")
    pages = []
    for m in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', html, re.S):
        words = [(float(a), float(b), float(c), float(d), w) for a, b, c, d, w in re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',
            m.group(3))]
        pages.append((float(m.group(1)), float(m.group(2)), words))
    return pages


ROMAN = re.compile(r"^[ivxlc]+$")


def roman_value(s):
    vals = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
    total = 0
    for i, ch in enumerate(s):
        v = vals[ch]
        total += -v if i + 1 < len(s) and vals[s[i + 1]] > v else v
    return total


def footer(width, words):
    """The page-number token: a lone roman/arabic token on the bottom line, set apart (>= 10pt)
    from the line above. The gap rule keeps the year line at the foot of the title pages out."""
    if not words:
        return None, None
    ymax = max(w[3] for w in words)
    line = [w for w in words if abs(w[3] - ymax) < 2.0]
    if len(line) != 1:
        return None, None
    x0, y0, x1, _, tok = line[0]
    above = [w[3] for w in words if w[3] < ymax - 2.0]          # every other, higher line
    if above and y0 - max(above) < 10.0:                         # (boxes may overlap: gap < 0)
        return None, None
    if ROMAN.match(tok) or tok.isdigit():
        return tok, (x0 + x1) / 2
    return None, None


def ink_boxes(pdf, npages, dpi=144, chunk=20):
    """Bounding box of the ink (any pixel darker than 160/255) on each page, in points:
    {page: (x0, y0, x1, y1)}; pages with no ink are left out. Covers text, images and vector art."""
    boxes, s = {}, dpi / PT
    with tempfile.TemporaryDirectory() as tmp:
        for first in range(1, npages + 1, chunk):
            last = min(first + chunk - 1, npages)
            subprocess.run(["pdftoppm", "-gray", "-r", str(dpi), "-f", str(first), "-l", str(last),
                            pdf, os.path.join(tmp, "p")], check=True)
            for name in sorted(os.listdir(tmp)):
                n = int(re.search(r"-(\d+)\.pgm$", name).group(1))
                data = open(os.path.join(tmp, name), "rb").read()
                os.remove(os.path.join(tmp, name))
                magic, w, h, _maxv, px = data.split(maxsplit=4)
                w, h = int(w), int(h)
                rows = [r for r in range(h) if min(px[r * w:(r + 1) * w]) < 160]
                if not rows:
                    continue
                band = px[rows[0] * w:(rows[-1] + 1) * w]
                cols = [c for c in range(w) if min(band[c::w]) < 160]
                boxes[n] = (cols[0] / s, rows[0] / s, (cols[-1] + 1) / s, (rows[-1] + 1) / s)
    return boxes


def check_pdf(pdf):
    info = run("pdfinfo", "-l", "9999", pdf)
    sizes = re.findall(r"Page\s+\d+ size:\s+([\d.]+) x ([\d.]+)", info)
    bad = [i + 1 for i, (w, h) in enumerate(sizes)
           if {round(float(w)), round(float(h))} != {612, 792}]
    report("PDF", "FAIL" if bad else "PASS",
           f"page size US Letter on all {len(sizes)} pages" + (f"; not Letter: {bad}" if bad else ""))

    pages = pdf_words(pdf)
    # F06 margins: measured on the rendered ink, so figures and vector art count too
    viol, tight = [], (9e9, 9e9, 9e9, 9e9)
    for n, (x0, y0, x1, y1) in sorted(ink_boxes(pdf, len(pages)).items()):
        w, h, _ = pages[n - 1]
        if w > h:
            continue
        m = (x0, w - x1, y0, h - y1)
        tight = tuple(min(a, b) for a, b in zip(tight, m))
        msgs = [f"{side} {v / PT:.2f}in" for side, v, need in
                zip(("left", "right", "top", "bottom"), m, (LEFT, OTHER, OTHER, OTHER)) if v < need - TOL]
        if msgs: viol.append(f"p{n} ({', '.join(msgs)})")
    report("F06", "FAIL" if viol else "PASS",
           "all ink inside 1.5in left / 1in top, right, bottom"
           + (": " + "; ".join(viol[:12]) + (" ..." if len(viol) > 12 else "") if viol else
              f" (tightest: left {tight[0] / PT:.2f}, right {tight[1] / PT:.2f}, top {tight[2] / PT:.2f}, bottom {tight[3] / PT:.2f} in)"))
    land = [n for n, (w, h, _) in enumerate(pages, 1) if w > h]
    if land:
        report("F14", "INFO", f"landscape pages {land}: check them by hand (top margin 1.5in, rotated page number)")

    # F13 page numbers
    tokens = [footer(w, words) for (w, h, words) in pages]
    problems = []
    for n in (1, 2, 3):
        if n <= len(tokens) and tokens[n - 1][0]:
            problems.append(f"p{n} has a page number '{tokens[n - 1][0]}' (title/abstract-title/copyright pages must not)")
    if len(tokens) >= 4 and tokens[3][0] != "iv":
        problems.append(f"p4 (abstract) shows '{tokens[3][0]}', expected 'iv'")
    expect_roman, expect_arabic, first_arabic = 4, None, None
    for n in range(4, len(tokens) + 1):
        tok, cx = tokens[n - 1]
        w = pages[n - 1][0]
        if tok is None:
            problems.append(f"p{n}: no page number found")
            continue
        if cx is not None and abs(cx - (LEFT + (w - OTHER)) / 2) > 8:
            problems.append(f"p{n}: number '{tok}' not centred between the margins ({cx:.0f}pt)")
        if expect_arabic is None and ROMAN.match(tok):
            if roman_value(tok) != expect_roman:
                problems.append(f"p{n}: '{tok}', expected roman {expect_roman}")
            expect_roman = roman_value(tok) + 1
        elif tok.isdigit():
            if expect_arabic is None:
                first_arabic = n
                if tok != "1":
                    problems.append(f"p{n}: arabic numbering starts at {tok}, expected 1")
                expect_arabic = int(tok) + 1
            else:
                if int(tok) != expect_arabic:
                    problems.append(f"p{n}: '{tok}', expected {expect_arabic}")
                expect_arabic = int(tok) + 1
        else:
            problems.append(f"p{n}: roman '{tok}' after arabic numbering began")
    if first_arabic:
        top = " ".join(w[4] for w in sorted(pages[first_arabic - 1][2], key=lambda a: (a[1], a[0]))[:12])
        if "Introduction" not in top:
            problems.append(f"page 1 (PDF p{first_arabic}) does not start with the Introduction: '{top[:60]}'")
    report("F13", "FAIL" if problems else "PASS",
           "page numbers: none on pp.1-3, roman from iv, arabic 1 at the Introduction, centred"
           + (": " + "; ".join(problems[:10]) if problems else ""))

    # F19 blank pages
    with_images = set()
    for line in run("pdfimages", "-list", pdf).splitlines()[2:]:
        parts = line.split()
        if parts and parts[0].isdigit():
            with_images.add(int(parts[0]))
    def content(n, words):          # words other than the page number
        tok = tokens[n - 1][0]
        return [w for w in words if not (tok and w[4] == tok and w[3] == max(x[3] for x in words))]
    blank = [n for n, (_, _, words) in enumerate(pages, 1)
             if not content(n, words) and n not in with_images]
    report("F19", "FAIL" if blank else "PASS",
           "no blank pages (nothing but a page number, no raster image)" + (f": {blank}" if blank else ""))

    # F20 bookmarks and links
    with tempfile.TemporaryDirectory() as tmp:
        q = os.path.join(tmp, "q.pdf")
        subprocess.run(["qpdf", "--qdf", "--object-streams=disable", pdf, q], capture_output=True)
        raw = open(q, "rb").read()
    links = len(re.findall(rb"/Subtype\s*/Link", raw))
    import json
    outl = json.loads(run("qpdf", "--json", "--json-key=outlines", pdf)).get("outlines", [])
    count = lambda xs: sum(1 + count(x.get("kids", [])) for x in xs)
    nb = count(outl)
    report("F20", "FAIL" if (links or nb) else "PASS",
           f"no bookmarks or links: {nb} bookmark entries, {links} link annotations"
           + (" (expected while drafting; turn off for ProQuest)" if (links or nb) else ""))

    # F08 fonts
    fonts = [l.split() for l in run("pdffonts", pdf).splitlines()[2:] if l.strip()]
    not_emb = sorted({f[0] for f in fonts if len(f) >= 7 and f[-5] == "no"})   # the "emb" column
    report("F08a", "FAIL" if not_emb else "PASS",
           "all fonts embedded" + (f"; not embedded: {not_emb}" if not_emb else ""))
    def family(name):
        low = name.split("+")[-1].lower()
        if re.match(r"(cmmi|cmsy|cmex|msbm|msam|lmmath|rsfs|eufm|stmary|wasy|tex-math|pazomath)", low):
            return None      # math and symbol fonts (incl. the template's mathabx and mathpazo math)
        return ("Times" if re.search(r"times|nimbusrom|termes|ptm", low) else
                "Palatino" if re.search(r"palat|palladio|pagella|ppl", low) else
                "Helvetica/Arial" if re.search(r"helvet|arial|nimbussan|heros|phv|liberationsans", low) else
                "Garamond" if "garamond" in low else
                "Computer Modern" if re.match(r"(sf|ec|cm|lm)|lmroman|lmsans", low) else name)
    fam_pages = {}
    for p in range(1, len(pages) + 1):
        for l in run("pdffonts", "-f", str(p), "-l", str(p), pdf).splitlines()[2:]:
            if l.strip():
                fm = family(l.split()[0])
                if fm:
                    fam_pages.setdefault(fm, []).append(p)
    def span(ps):
        ps = sorted(set(ps)); out, a = [], ps[0]
        for x, y in zip(ps, ps[1:] + [None]):
            if y != x + 1:
                out.append(f"{a}" if a == x else f"{a}-{x}"); a = y
        return ",".join(out)
    # Decided 2026-11-09 (human): keep the template's fonts, i.e. Palatino body, Helvetica headings,
    # Computer Modern on the title, abstract-title and copyright pages and in the TOC leaders.
    # A family outside that set (for example, a font a figure brings in) is reported as WARN.
    template_fonts = {"Palatino", "Helvetica/Arial", "Computer Modern"}
    fams = set(fam_pages)
    extra = sorted(fams - template_fonts)
    report("F08b", "WARN" if extra or not fams else "PASS",
           "text fonts by page: " + "; ".join(f"{f} p{span(ps)}" for f, ps in sorted(fam_pages.items()))
           + (f". Not in the template's font set: {extra}" if extra
              else ". The template's font set, kept by decision (duke-template.md, F08)"))


# ----------------------------------------------------------------------------- source checks
def strip_comments(s):
    return re.sub(r"(?<!\\)%.*", "", s)


def included_files(src):
    """dissertation.tex and every file it \\include-s or \\input-s, following nested \\input-s
    (paths are relative to the project folder, as in LaTeX)."""
    main = open(os.path.join(src, "dissertation.tex"), encoding="utf8").read()
    files = []
    def follow(text):
        for m in re.finditer(r"\\(?:include|input)\{([^}]+)\}", strip_comments(text)):
            p = os.path.normpath(os.path.join(src, m.group(1)))
            p = p if p.endswith(".tex") else p + ".tex"
            if os.path.exists(p) and p not in files:
                files.append(p)
                follow(open(p, encoding="utf8").read())
    follow(main)
    return main, files


SMALL = {"a", "an", "the", "and", "or", "but", "so", "yet", "nor", "for",
         "in", "on", "at", "to", "of", "by", "up", "via", "as"}


def check_src(src):
    main, files = included_files(src)
    body = strip_comments(main)
    get = lambda cmd: re.findall(r"\\" + cmd + r"\{([^}]*)\}", body)

    title = (get("title") or [""])[0]
    words = re.findall(r"[A-Za-z][\w'-]*", title)
    bad = [w for i, w in enumerate(words)
           if w[0].islower() and (i in (0, len(words) - 1) or w.lower() not in SMALL)]
    report("F01", "WARN" if bad or not title else "PASS",
           f"title in Title Case: '{title}'" + (f"; lower-case words: {bad}" if bad else ""))

    people = get("supervisor") + get("cosupervisor") + get("member")
    titled = [p for p in people if re.search(r"\b(Dr|Prof|Professor|Ph\.?\s?D|M\.?D)\b\.?", p)]
    report("F03", "FAIL" if titled else "PASS",
           f"committee names without titles ({len(people)} names)" + (f": {titled}" if titled else "")
           + "; also compare with DukeHub by hand")

    hyper = re.search(r"\\usepackage\[([^\]]*)\]\{hyperref\}", body)
    on = bool(hyper) and "draft" not in hyper.group(1) and ("bookmarks" in hyper.group(1) or "colorlinks" in hyper.group(1))
    if hyper:
        report("F20s", "WARN" if on else "PASS",
               "hyperref writes links/bookmarks (fine for drafts; not for ProQuest)" if on
               else "hyperref in draft mode")

    # A \href in the copyright text (the template's Creative Commons sample has one) is a link only
    # while hyperref makes links, so it is a WARN, and F20 catches the link in the PDF.
    cp = get("copyrighttext")
    linked = any("\\href" in c for c in cp)
    report("F05", "WARN" if linked and on else "PASS",
           ("copyright text has an \\href: a link until hyperref is off for the submission (F20)" if linked and on
            else "copyright text prints no link") + ("" if cp else " (class default 'All rights reserved')"))

    nbib = len(re.findall(r"\\printbibliography|\\bibliography\{", body))
    for f in files:
        nbib += len(re.findall(r"\\printbibliography|\\bibliography\{", strip_comments(open(f, encoding="utf8").read())))
    report("F22", "PASS" if nbib == 1 else "FAIL", f"one bibliography for the whole document (found {nbib})")

    if re.search(r"\\include\{\./Abbreviations", body) and not re.search(r"\\renewcommand\\loaname\{List of Abbreviations\}", body):
        report("F18", "WARN", "the class titles the list 'List of Abbreviations and Symbols'; the guide says 'List of Abbreviations'")

    # empty headings and placeholders
    heads, todos = [], 0
    for f in files:
        txt = open(f, encoding="utf8").read()
        todos += len(re.findall(r"\bTODO\b", txt))
        clean = strip_comments(txt)
        parts = re.split(r"(\\(?:chapter|section|subsection|subsubsection)\*?\{[^\n]*)", clean)
        for i in range(1, len(parts), 2):
            rest = re.sub(r"\\label\{[^}]*\}", "", parts[i + 1] if i + 1 < len(parts) else "")
            if not rest.strip():
                heads.append(os.path.relpath(f, src) + ": " + re.sub(r"\\label\{[^}]*\}", "", parts[i])[:60])
    report("F29", "FAIL" if heads else "PASS",
           f"no empty sections ('Submissions with blank sections will be rejected'): {len(heads)} empty headings"
           + (f", e.g. {heads[0]}" if heads else ""))
    placeholders = re.findall(r"\\(?:defensedate|title|author|member|supervisor)\{\[[^}]*\]\}", body)
    report("DRAFT", "INFO", f"{todos} TODO markers in included files; placeholders in main: {placeholders or 'none'}")
    # TODOs in dissertation.tex are open submission items (for example, the copyright wording): list each.
    for n, line in enumerate(main.splitlines(), 1):
        if re.search(r"\bTODO\b", line):
            report("TODO", "INFO", f"dissertation.tex:{n}: {line.strip().lstrip('%').strip()[:110]}")
    figs = sum(len(re.findall(r"\\begin\{figure\*?\}", open(f, encoding="utf8").read())) for f in files)
    tabs = sum(len(re.findall(r"\\begin\{table\*?\}", open(f, encoding="utf8").read())) for f in files)
    if (r"\listoffigures" in body and figs == 0) or (r"\listoftables" in body and tabs == 0):
        report("F16", "WARN", f"List of Figures/Tables printed with {figs} figures and {tabs} tables "
               "(the guide: include them 'if any')")


def main():
    args = sys.argv[1:]
    src = None
    if "--src" in args:
        i = args.index("--src"); src = args[i + 1]; del args[i:i + 2]
    pdf_default, src_default = default_paths() if (not args or src is None) else (None, None)
    pdf = args[0] if args else pdf_default
    src = src or src_default
    print(f"PDF: {pdf}\nsource: {src}\n")
    check_pdf(pdf)
    check_src(src)
    width = max(len(r) for r, _, _ in results)
    for rule, status, msg in results:
        print(f"{rule:<{width}}  {status:<4}  {msg}")
    fails = sum(1 for _, s, _ in results if s == "FAIL")
    print(f"\n{fails} FAIL, {sum(1 for _, s, _ in results if s == 'WARN')} WARN. "
          "Rules that need a human eye: dissertation/duke-template.md.")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
