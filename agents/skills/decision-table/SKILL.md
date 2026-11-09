---
name: decision-table
description: Get a batch of proposals approved by the human row by row - a report with evidence per row, plus a separate lightweight decision table the human fills in, then apply only what was decided and record the rulings. Use for tag or label proposals, batch classification, "propose X for each of these and let me decide", or any review where the human approves items individually.
---

# decision-table

Separates **the case** (long, with evidence) from **the decision** (short, one row per item) so
the human can decide quickly and the record of what they decided survives. This shape worked
for multi-batch tag proposals and is the default for any row-by-row approval.

## Files

| File | Holds |
|---|---|
| `agents/reports/Reports-NNN-<slug>.md` | the proposals, row by row, each with justification and evidence |
| `agents/reports/reports-NNN-tmp.md` | **lowercase**, same `NNN`: only what the human must decide |

Number with `bash agents/scripts/next_number.sh reports`. The table belongs to its report — it
is never a report of its own (`G01` §2).

## Procedure

1. **The report** proposes, row by row: item, current value, proposal, justification, evidence
   (a quote with its location). Conclusions first: how many rows, how many change, which are
   contentious.
2. **The decision table** repeats only: item · old value · proposal · `☐ approve ☐ reject` ·
   free-text "your value / comment". Each row links to the evidence (the paper analysis, the
   PDF page, the file) so it can be checked without searching.

   ```markdown
   | # | Item | Current | Proposed | Decision | Your value / comment |
   |---|---|---|---|---|---|
   | 1 | [PaperA](../../survey/papers/PaperA/ANALYSIS.md) | `S1T2` | `S2T4` | ☐ approve ☐ reject | |
   ```

3. **The human writes in the table.** Wait for it.
4. **Apply only rows marked approve, or given an explicit replacement.** Leave undecided rows
   where they are — silence is not approval.
5. **The report gains a `## Decisions` section**: proposed · decided · final · status. Decided
   rows are removed from the table. When none are left, mark both files *closed*.
6. **Rules the human states while deciding** ("a paper with X carries no Y") go into the
   report's Decisions section the first time, and are applied to every later batch. If a rule
   is general to the project, propose adding it to `R01` (or the relevant skill).

Decision tables are committed: they are the record of what the human decided.
