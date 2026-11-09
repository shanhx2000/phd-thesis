# G02 — WRITING STYLE (general)

**General file**, synced from the agent template (version in `agents/.template-version`).
Fix it in the template, then re-sync — not here.

Applies to every agent and human writing anywhere in a repo built from this template.

---

## 1. Code comments are always English

Every comment, docstring, assertion message, log line, `print` string, CLI `--help` text and
error message — including in throwaway playground scripts. Throwaway code is exactly what
someone else ends up reading.

## 2. Technical terms are always English

Never translate a technical term or invent a local-language equivalent. Keep verbatim:
commands, paths, flags, tool output, model and dataset names, paper terminology, and the
field's vocabulary.

## 3. Define a term where it is used, not only where it was introduced

**If a file uses an abbreviation or project-specific term that is not defined in that same
file, restate the definition there** — one clause is enough — or link to the file that
defines it.

Files are read in isolation: a new agent opens one analysis, a reviewer opens one report, a
future you greps one source file. A term defined three files away is a term nobody has.

- `PPL (perplexity, lower is better)` when a table reports it.
- `LWC (learnable weight clipping)` in every file that touches the calibration code.
- **Never expand an abbreviation from memory.** A cell label `pt` was read as "per-tensor"
  and reported that way four times; it meant per-token. Read the code or the source that
  defines it, then write the expansion.

## 4. Prose is English by default

Documents, notes, reports, analyses, commit messages and PR text are English. Use another
language only when the human explicitly asks for it for a given piece of work.

- **Do not retro-translate** existing non-English files unless asked.
- **When editing an existing non-English file**, write the new text in English; if that
  leaves the file badly mixed, say so and offer to convert it.
- **Quoting is not writing.** A verbatim quote stays in its original language.

## 5. Register: write for the reader, not at your default length

Agent drafts run long. When a human will rewrite or read a draft, aim at *their* length.

- **Fragments and arrows beat paragraphs** in notes meant for a human: *"GEMM -> sparse LUT
  construction + lookups."* No topic sentences.
- **A bold label plus one line is a complete entry.** *"**Outliers.** Isolated but not
  high-precision — 5-bit, one above inliers. Cost is metadata, not precision."*
- **A number beats a description.** *"4 + 10%×8 = 4.8"* instead of a sentence about the
  encoding. The derivation goes in the long-form record; the result goes in the short one.
- **State the verdict, drop the case.** *"Fair. Iso-node and iso-area yes; iso-algorithm
  no."* The reasoning lives in the long-form record.
- **Keep the evidence apparatus in the working record, not the human-facing draft** —
  `**verified**` markers, page cites, commentary on how a source frames itself.
- **Leave the human's judgment sections empty** when a template has them. Put what you would
  have said in a clearly marked, strippable "agent notes" section instead.
- **Terseness never licenses dropping a required field.** If a template demands five facts,
  all five appear, however briefly.

When a human shortens your drafts more than once, record the new budget in `R01` (or the
relevant skill's settings) so the next agent starts short.
