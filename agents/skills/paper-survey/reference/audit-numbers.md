# Audit — try to break the recorded numbers

Part of skill `paper-survey`. A verification pass, not a reading pass: check what earlier
agents wrote against what the papers say. **Your job is to break those records, not extend
them.**

If a human-authored note exists for a paper, **read it, never edit it** — report its defects.

## For every recorded number

1. **It exists in the paper** at the cited section or table. Quote the sentence. A number that
   cannot be located is struck, not softened.
2. **Its frame is complete and correct** — model, dataset, baseline and the baseline's precision,
   setting, granularity. A wrong baseline is worse than a missing number.
3. **Its evidence level is stated and right** — papers put projections in the same table as
   measurements.
4. **Peak vs end-to-end.** If only peak is recorded and the paper also reports end-to-end, fix it.
5. **The escape hatch is accounted for.** Compute the effective cost where the paper gives
   enough to do so, and show the arithmetic.
6. **The table's own arithmetic adds up.** Internally inconsistent numbers are a finding —
   record them; do not paper over them.

Then, per paper: is the headline comparison iso-area / iso-accuracy / iso-node / iso-era — or
none? Rewrite the fairness line where it is thin.

## Produce

`agents/reports/Reports-NNN-<slug>.md`:

- **Conclusions first**: how many recorded numbers survived, were corrected, were struck.
- A defect table: paper · what was recorded · what the paper says · severity.
- How many audited papers use a same-node, same-accuracy baseline — report the real number
  whichever way it falls.
- Corrections applied in place to each `ANALYSIS.md`, listed. Defects in human-written notes
  are **reported, never edited**.

Do not add numbers that were not previously recorded unless they replace a defective one. Scope
creep dilutes an audit.
