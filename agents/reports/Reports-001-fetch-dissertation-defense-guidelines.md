# Reports-001 — fetch the official dissertation and defense requirements

Date: 2026-11-05. Task: fetch the instructions behind the links on the ECE Graduate Program's Canvas page
"Final Dissertation & Defense", process the two uploaded Box files, and report what could not be accessed.

## Conclusion

- **Fetched (6 of the 10 links, plus one linked guide):** the three Graduate School pages, OIT, Registrar
  and HR, plus the Graduate School's ETD guide PDF (rev. 10/2025), which the pages name as the detailed
  instructions. Each is in `logistics/guidelines/` as a verbatim Markdown extract; index:
  [`logistics/guidelines/README.md`](../../logistics/guidelines/README.md).
- **Not accessible (4 links, all need a Duke login):** the Canvas page (used the text the human pasted),
  the timeline example on Box (used the upload), and the two Kuali Build forms (catering, and the committee
  form linked from Canvas). The Kuali links are forms to fill in, not instructions.
- **The ECE guidelines upload is current:** the Box link opens without login, and its page reports SHA-1
  `b05ff26c…`, 56,412 bytes, identical to the uploaded `.docx` (*verified*). The timeline upload could not be
  checked against Box.
- **Time-critical:** for a December 2026 graduation the initial ProQuest submission is due **2026-11-06,
  5:00 p.m.** (tomorrow), and the October 1 application deadline has passed. The next term listed is May 2027
  (defend by April 2, 2027).
- **Six places where the sources disagree or need a closer look** are listed in the README. The ones that
  affect a LaTeX dissertation: the ETD guide says the LaTeX template "is not supported … and it may not
  reflect current formatting requirements", says to make the PDF with Adobe Acrobat, and forbids bookmarks,
  internal links and hyperlinking. Follow-ups: [TODO-002](../todo/TODO-002-defense-requirements-follow-up.md).

## Method

- Web pages: `curl -L` with a generic browser user agent, recording HTTP status, redirects and final URL;
  then the page's `<main>` element was converted to Markdown with a standard-library converter (headings,
  lists, tables and links kept; site navigation dropped). The Graduate School pages render accordion section
  titles as buttons; these were kept as `###` headings.
- `.docx`: parsed from its XML (pandoc is not installed); table rows became headings, bullet glyphs became
  list levels. `.pptx`: text from the slide XML; the label-to-date mapping was read off a LibreOffice
  rendering, because the labels are separate rotated text boxes.
- ETD guide PDF: `pdftotext -layout`, converted to Markdown using the guide's own Contents for headings;
  the fill-in templates (pp. 13–19) are kept as laid out.
- The originals were copied, not moved: `uploads/` is untouched (`R01` §2.1). Copies of the originals and the
  PDF sit next to their extracts and are git-ignored (`.gitignore`, `R01` §2.3).

| Link | HTTP result (final URL) | Outcome |
|---|---|---|
| gradschool …/theses-and-dissertations/ | 200 | fetched |
| gradschool …/overview-electronic-theses-and-dissertations | 200 (1 redirect, trailing slash) | fetched |
| canvas.duke.edu/courses/28296/pages/exam-committee-submission | 200 at `go.canvas.duke.edu` (login portal) | not accessible; pasted text used |
| duke.kualibuild.com/app/696a6b14…/run (catering) | 200, 6.7 kB JavaScript app shell, no content | not accessible |
| duke.kualibuild.com/app/66f44d2d…/run (committee) | same | not accessible |
| duke.box.com/s/b98bx… (ECE guidelines) | 200 at `duke.app.box.com/s/…` (public preview) | file metadata read; upload used |
| gradschool …/graduation-information-and-deadlines | HTML refresh to `…/milestone-and-graduation-information-and-deadlines/`, then 200 | fetched |
| duke.box.com/s/kk039… (timeline) | 200 at `duke.account.box.com/login?…` | not accessible; upload used |
| oit.duke.edu/help/articles/kb0023279/ | 200 | fetched |
| registrar.duke.edu/…/letters-authentication/ | 200 | fetched |
| hr.duke.edu/resource/verification-employment/ | 200 | fetched |

## Verification

- *Verified:* every phrase quoted in the guidelines README (34 quotes and dates) was matched verbatim
  against the extract files by a script.
- *Verified:* word-count cross-checks. ECE `.docx` extract vs LibreOffice's plain-text export: the only
  differences are the bullet glyphs (•, ◦, ▪). ETD guide extract vs the raw `pdftotext` output: no word
  missing.
- *Verified:* the filed copies have the same SHA-1 as the uploads.
- *Not verified:* that the timeline `.pptx` is the version currently on Box (login).
- *Inferred, marked in the files:* the expansions of CTN and EIS; that "NLT 16 FEB 25" in the timeline
  example is a typo for 16 APR.

## Not done

- Second-level links were not fetched (listed in the README): the ETD Copyright, Availability and Technical
  Help pages, the LaTeX and Word templates, the deadlines PDF, the workshop video, and login-only items
  (Exam Details Form, the "same committee" Kuali form, Room Reservation Guide, Program of Study form,
  *Complete Guidelines for the Preliminary Examination*).
- Nothing was committed (`G06` §3: the human has not asked yet).
- No personal tracking was written into `logistics/notes/` (human-owned, `R01` §2.2).
