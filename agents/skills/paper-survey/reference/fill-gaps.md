# Fill gaps — find and file what the corpus is missing

Part of skill `paper-survey`. Acquisition, not reading. Ends with papers filed at
`brief ready`, or an honest statement of what could not be obtained.

## Read first

- `$PAPERS_INDEX` — the scope, the master table, and its "Known gaps" section.
- Any repo note on source access (what is and is not reachable from this host — measured, not
  guessed).

## Method

1. For each gap, **search arXiv by exact title** before concluding there is no arXiv version.
   Sleep ~3 s between API calls.
2. Found → `new_paper.sh <ShortName> <arxiv-id>`, download, extract, and write a real
   `ANALYSIS.md`: verified publication info (venue + year at minimum; DOI and pages from the
   publisher record, marked second-hand if read via search results), the **verbatim** abstract,
   why it is in the survey, status `brief ready`.
3. Not on arXiv → status `pdf missing`, a row in the "Needs a human download" table with title,
   venue, DOI, record link and why we want it. **Do not substitute a copy from elsewhere.**
4. **A paper from outside the corpus's stated scope is a scope question.** File it if it fills a
   named gap, and flag in your report that the scope moved — that is the human's call to ratify.

## Rules

- Never bypass a paywall; a 403 is the answer — record it and queue the paper for a human.
- Edit `$PAPERS_INDEX` only in the download table and the rows for papers you actually filed —
  other agents may be running.
- **Do not pad the corpus.** A paper that does not populate a named gap is not filed.

## Produce

The new paper directories, plus a report: what was filed, what could not be obtained and
exactly why, and which part of the survey each new paper populates.
