# Deep read — one paper to `analysis ready`

Part of skill `paper-survey`; its §1 hard rules and §4 reading discipline apply throughout.

You are preparing **reading assistance** for a human. They may read the paper themselves and
rewrite what you draft. Make their reading faster and better-aimed; do not replace it.

## Inputs

- `$PAPERS_DIR/<Name>/extracted/` — the full text. **Download nothing.** If it is missing, the
  paper is `pdf missing`: file it first, or stop and say so.
- `$PAPERS_DIR/<Name>/ANALYSIS.md` — usually a brief from an abstract-level read. Treat it as a
  **hypothesis to confirm or overturn**, never as ground truth.
- `R01` §3.2 — the per-paper questions this project asks (e.g. "weight precision / activation
  precision / what is in the LUT / table size"), and the human-facing note template, if any.

## Order of work

1. **Read the paper**, figures included (render pages for anything numeric).
2. **Write the one-sentence summary first.** If you cannot, you have not finished reading.
3. **Answer the project's per-paper questions** as a table, in the project's words. If the
   paper does not state something, say so — do not fill it from a sibling paper without
   marking it second-hand.
4. **Fill `Key numbers, with their frame`.** This is usually what the brief is missing.
5. Fill `Method`, `Cost and requirements`, `Limitations and open questions`,
   `Relation to other entries` (relative links; record conflicting numbers, do not resolve
   them silently).
6. **The fairness verdict**: is the headline comparison iso-area, iso-node, iso-accuracy,
   iso-era, iso-training — or none? Which number must not be quoted?
7. **Correct the brief** where the close read contradicts it; the close read wins. Say in one
   line what changed rather than silently overwriting.
8. Raise status to `analysis ready` and write `How far it was read:` honestly. **If you skimmed
   something load-bearing, say so and itemise what you did not resolve.**

**Leave a field empty rather than guessing**, and say why.

## If the project has a human-facing note (set in `R01` §3.2)

Write `ANALYSIS.md` **first** and the note **second**, as a compression of it: nothing goes in
the note that is not in the analysis with its evidence. Then follow `G02` §5:

- Human notes run **about half an agent's default length**. Aim at their length.
- Full care on what lands unchanged (typically the tags, the one-line summary, the results
  table). Compress everything else: one labelled point per line, fragments, numbers over
  descriptions.
- **Keep the fairness verdict as the results table's last row**, verdicts only (~50–60 words,
  hard ceiling ~70): what is iso, what is not, the number not to quote. No "because".
- **Leave the human's judgment sections empty** (heading only). Put what you would have said in
  a final `## Agent notes` section that opens with *"Suggestions from the reading agent —
  strip this section before publishing."*
- No `**verified**` markers or page cites in the note — those stay in `ANALYSIS.md`.
- Terseness never drops a field the template requires.

## Report back

The one-line summary, the answers to the project's questions in one line each, anything left
blank and why, any disagreement with existing tags or with the brief, and — if a note was
drafted — that it is a **draft for the human to rewrite**.
