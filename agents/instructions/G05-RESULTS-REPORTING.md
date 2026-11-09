# G05 — RESULTS REPORTING (general)

**General file**, synced from the agent template (version in `agents/.template-version`).
Fix it in the template, then re-sync — not here.

Applies to every table or comparative claim in `agents/reports/`, in any results file the
project keeps, in generated tables, **and in chat**. A number in chat is a published number:
it gets quoted back and acted on, and most of the failures below were first stated in chat.

**The rule in one line: every axis that is not the axis under comparison is held fixed and
named — never selected by a `min()`, a "best per cell", or a default.**

---

## 1. Why this file exists

In one project, four reported claims were withdrawn within one hour, all from the same
defect. In each, the confound was **larger than the effect**, so the sign flipped.

| claim | axis that silently varied | confound | effect | verdict |
|---|---|---|---|---|
| "W4A8 beats W4A16 on all three models" | a clipping flag — on in one cell, off in the other | 0.009–0.024 | ~0.005 | **reversed** |
| "site X costs more than site Y" | the same clipping flag | ~0.006 | 0.004 | **reversed** |
| "W4A4 is *better* than W16A4" | symmetric vs asymmetric scheme | **0.36–0.78** | 0.11–0.15 | **reversed** |
| "per-tensor A4 collapses" | none — an abbreviation guessed wrong | — | — | it was **per-token** |

A separate audit found baselines split between two evaluation protocols (20 chunks vs the
full 166); FP16 alone differed by **4.1%** between them — more than most effects measured —
and two headline claims had to be withdrawn.

**The pattern is recursive.** After the first instance a warning was written naming the
clipping flag specifically, and the same section repeated the error on the scheme axis one
paragraph later. **Patching the instance does not patch the class.** Remove the unpinned
`min()`, not the axis that last burned you.

## 2. Tables

### 2.1 One header line, then one table

Before each table, one line of prose naming: **what was measured** (exact model / workload id
as loaded, not a nickname), its size and any structure that changes the numbers, **the metric**
with dataset, length and how much of the test set, **the protocol**, and **what was varied**.

### 2.2 Varies → column; constant → header; nothing omitted from both

> **Any field that varies within the table is a column. Every field that is constant goes in
> the header line. Nothing may be omitted from both.**

That rule is what makes a confound impossible to hide: the moment the clipping flag varies, it
is a column, and you can see you are comparing across it.

### 2.3 One protocol per table

Every number in one table comes from the same evaluation protocol, stated in the header. If two
protocols are both worth showing, make two tables. Never merge them, never "scale" one to the
other in a results table; a scaled estimate belongs in prose, labelled as an estimate. Check
mechanically before mixing runs:

```bash
for d in <run-a> <run-b>; do python -c "import json;print('$d', json.load(open('$d/config.json')).get('<protocol-key>'))"; done
```

### 2.4 Cells

- **Blank means not measured.** Never interpolate, never carry a number across from another
  setting or protocol.
- Report the **measured** value of a knob, not the requested one, and footnote the difference
  when it matters.
- Spell out every non-default option in a method's name. "GPTQ" with `act_order` on is not
  "GPTQ" — that option alone was worth 0.14 perplexity on one model.
- **Measured and modelled numbers are labelled as such** in the same table.
- **A published reference row**, when one exists for the same setup and protocol, goes last and
  names its source — so the reader can judge our implementation before our results. Cite a
  source that includes the baseline the question is about.

### 2.5 Below the table

One line per footnote marker; the run directory for each row; what is **not verified**. A
result not measured at the table's protocol does not go in the table — it goes in this list.
Interpretation goes in the surrounding prose, separating measured from inferred.

## 3. Selecting cells: the prohibition

**Never write a selector that reduces over an axis you are not reporting.**

```python
# WRONG -- silently ranges over every axis not named
best = min(p for r, p in cells if r["method"] == "awq" and r["bits"] == "4")

# RIGHT -- every axis pinned; the pins are the caption of the table
sel = [r for r in cells if r["method"] == "awq" and r["bits"] == "4"
       and r["clip"] == "False" and r["scheme"] == "sym" and r["protocol"] == "full"]
assert len(sel) == 1, f"expected exactly one cell, got {len(sel)}: {[r['out'] for r in sel]}"
```

**`assert len(sel) == 1` is the load-bearing line.** A best-of returns a number whatever
happens; this raises. If more than one row survives, an axis is unpinned or a cell was run
twice — and a rerun must be checked to agree, not quietly minimised over.

A genuine best-of question ("the best configuration at 4 bits") is legitimate — but the
**winning configuration is printed in the cell or its footnote**, because it is part of the
result.

## 4. Config ids

Every measured cell should have a **config id**: a verbose string with every axis written out,
**including defaults** (`clip:none`, not omitted). An axis you cannot see is an axis you cannot
hold fixed. "Unset" is not "default": a record that predates a field gets `?`.

The grammar is project-specific and is defined in `R01` §3. The shape:

```
W:<weights> | A:<activations> | C:<coverage> | P:<protocol>
```

## 5. Checklist before any comparative claim leaves a file

1. **Name the axis.** Write "this compares X against Y, all else equal" and list *all else*.
2. **Diff the config ids.** They differ in exactly the compared field:
   ```python
   d = {k for k in a if a[k] != b[k]}
   assert d == {"act_bits"}, f"comparison also varies over {d - {'act_bits'}}"
   ```
3. **Size every unpinned axis against the effect.** If any is larger, the claim is unsupported
   regardless of sign. Do this *before* writing the sentence.
4. **State the pins in the caption**, not only in code.
5. **Surprising result → suspect the comparison first.** A finding that contradicts standard
   practice earns an extra pass over its pins, not a headline.
6. **Read the implementation before naming a method or granularity in prose** (`G02` §3).
