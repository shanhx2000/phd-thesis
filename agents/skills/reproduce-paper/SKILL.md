---
name: reproduce-paper
description: Reproduce a published result or someone else's run from their code, checkpoints and logs - match the reference configuration exactly, keep the reference snapshot untouched, and verify against the reference's own artifacts before trusting anything. Use for "reproduce paper X", "get their numbers", "why doesn't our run match theirs", "re-run the authors' training", or porting a paper's construction into our code.
---

# reproduce-paper

A reproduction is done when our number matches theirs **under the same protocol**, or when we
can say exactly why it does not. Most lost time in past reproductions had one shape: **trusting
a convenient source instead of the authoritative one, and checking the authoritative one only
after paying for it.** That happened six times in one effort, including an 11.7-hour run.

Reference artifacts and where they live are listed in `R01` §3.2. Read `G04` and `G05` too.

## 1. Set up so that mistakes are visible

1. **Keep the reference snapshot byte-identical.** Mark it read-only in `R01` §2.1. All patches
   go in a separate directory (e.g. `repro/code/`). **Verify** it is untouched — diff against the
   original archive — before saying so; one "verified untouched" claim was false, with a doc
   sitting inside the snapshot for nine days.
2. **Record the provenance** of every input: commit hash, archive hash, checkpoint hashes,
   download date.
3. **Get the edit → verdict loop under ~15 minutes** (`G04` §4) before running anything long.

## 2. Configuration: read what the reference run emitted

For every input — hyperparameters, model id, data, environment — **name the artifact the
reference run itself produced, and read that one.** A shell script in the repo is a later edit
by someone who already had their results.

- **Diff the full argument namespace against the reference log before launching.** In one case
  ours differed in exactly 4 lines, 3 of which mattered: a learning rate 10× too low, another
  2.5× too high, a loss weight 40% off — the "small model" values applied to a large model. The
  diff takes seconds.
- **Model ids come from the logs too** (base vs `-Instruct` was caught this way).
- **Paper ranges ("1e-3 to 1e-2 depending on size") are not values.** Find which end the
  authors actually used, per model size, in their logs.
- **Things the paper never documents** (an extra loss stage, a weight) exist only in code and
  logs. Search for them.

Make the match mechanical: a launcher that **aborts** when a run has no recorded hyperparameter
entry beats a note saying "remember to check".

## 3. While it runs: check the reference at the same point

- **Before calling anything a bug, read the reference log at the same position.** A `nan` at
  layer 1 iteration 0 was in the authors' log too — expected overflow, skipped by the scaler.
- **"Loss is going down" is not "parameters are learning."** Add a checkpoint check that asserts
  parameters moved from their init (per-layer std above a floor, a router away from its init
  value). One such check FAILed correctly on a checkpoint where 31 of 32 layers never trained.
- Compare intermediate statistics against the reference (e.g. per-layer sparsity / effective
  bits at layer 0) early; they tell you within minutes whether the run is on track.
- **Diff code with `diff -w` after `tr -d '\r'`.** A CRLF file showed 1389 changed lines; the
  real diff was 19.

## 4. Porting a paper's construction into our code

- **A paper states properties; your construction is yours.** Write the property as a checkable
  predicate and assert it for every configuration. A "snake" ring order sat next to the paper's
  "hop count being one" quote in a docstring, read as if the paper specified it — the paper
  never says snake, and snake *violates* the property beyond 2 rows.
- **Tag provenance in docstrings**: `[paper text]`, `[paper figure]`, `[our choice]`.
- **Find the configuration that distinguishes the candidates.** It is often only in a
  supplementary figure outside the degenerate range the main text uses. Render every sub-figure
  before concluding "the paper does not say".

## 5. Reporting

- Results table per `G05`, with the **published number as the last row**, same protocol.
- State what matched bit-exactly, what matched within tolerance, and what did not, with the
  explained cause for each gap. A gap without a cause is reported as unexplained.
- Write the traps as `Notes-NNN` (one trap per note, root cause first), and the run itself as a
  `Reports-NNN`. At the end of a multi-session reproduction, write the synthesis note (`G01` §7).
