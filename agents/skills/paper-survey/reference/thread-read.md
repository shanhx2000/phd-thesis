# Thread read — 3–6 papers whose comparison is the deliverable

Part of skill `paper-survey`. Use this **only** when the cross-comparison is the point. For
individual papers, run one deep read per paper instead.

The point is not five separate analyses — it is **what the thread argues with itself about**.

## Produce

1. An updated `ANALYSIS.md` per paper. Depth may be lighter than a solo read, but the one-line
   summary, the project's per-paper questions and the fairness verdict must be solid. Do not
   create human-facing notes.
2. `agents/reports/Reports-NNN-<thread-slug>.md` (`next_number.sh reports`) — the real
   deliverable.

## The report answers, with evidence

- **What each paper claims the previous one got wrong.** Threads are arguments. Quote the
  criticism and say where it appears. Find every such pair.
- **Which claims are actually comparable.** Different baselines, nodes, models, accuracy targets
  or evidence levels usually mean two headline numbers cannot share a table. **Say so
  explicitly** rather than tabulating them anyway. If a comparison *is* fair, build the table
  under `G05`.
- **What the thread has converged on**, and what is still contested — listed as "A says X,
  B says Y", not reconciled into a compromise.
- **Mechanism cost**: what each approach pays in hardware / compute / memory per unit of
  quality, or a clear statement of why the published numbers cannot support that comparison.
- **A recommended reading order**, one line on what each paper adds.

Conclusions first. Do not edit `$PAPERS_INDEX`; report and let the coordinator update it.

## Report back

The thread's central disagreement in two sentences, which comparisons were judged unfair and
why, and the reading order.
