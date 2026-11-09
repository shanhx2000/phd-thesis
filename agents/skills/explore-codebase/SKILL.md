---
name: explore-codebase
description: Size up a third-party repository, simulator or tool before relying on it - what it actually implements versus what its README claims, its real input format and capability boundary, and whether it can be adapted. Driven with synthetic input, never large downloads. Use for "can we use simulator X", "what does this repo actually do", "evaluate tool X for our purpose", "is X modelled in Y", or inventorying an inherited codebase.
---

# explore-codebase

The deliverable is a **note a newcomer can act on**: what the code really does, what it would
take to make it do what we need, and the evidence for both. `R01` §3.2 says where clones go and
which criteria decide "usable here".

## 1. Clone and record

- Clone into the repo's clone directory (not in git; `.gitignore` has `**/repos/`).
- **Record the commit hash and clone date** in the note. Upstream moves; memory does not.
- **Never edit the clone in place.** Our scripts, patches and minimal repros go in a sibling
  directory named after the tool. If the tool has a vendored snapshot we must not modify, list
  it in `R01` §2.1.

## 2. Read the paper before judging the code

If the code has a paper, read it first. Choices that look like defects are often stated scope
(one simulator zeroed attention time because its paper's metric was "MoE layers during decode").
The reverse also holds: what a headline number is measured against is usually only in the paper.

## 3. What it implements, not what it claims

Answer these in the note, with file:line evidence. Adapt the list in `R01` §3.2; the defaults:

1. **Granularity** — what is the unit of simulation or computation (token / request / kernel /
   cycle / layer)?
2. **Does it model the thing we care about explicitly?** If not, what would adding it cost —
   which modules, which interfaces?
3. **Inputs** — real traces, synthetic workload, a config? What format, exactly?
4. **Calibration and validation** — against what, with what error? **Quote its README or paper
   verbatim**; never restate a validation claim more strongly than written.
5. **Dead and live code** — which entry points and scripts actually run, which reference files
   that no longer exist, which flags are silently swallowed (`parse_known_args` hides typos).
   For an inherited repo, an inventory table "what runs, what is dead" is worth writing.

## 4. Drive it with a synthetic input first

**Do not download large datasets to explore a tool** — artifact-evaluation packages often want
tens to hundreds of GB. Build the smallest synthetic input that exercises the code path; that is
enough to learn the input format and the capability boundary. Real data needs the human's
agreement on disk (`G03` §1). Keep the smoke test as a script — it is the proof in the note.

## 5. Write it down

- `agents/notes/Notes-NNN-<tool>.md`: conclusion first (usable / usable with changes X / not
  usable, and why), then the §3 answers, the smoke test command and its real output, the commit
  hash, and open questions.
- If the project keeps an index of explored tools, add one row pointing at the note.
- A comparison across several tools is a `Reports-NNN`, with the same criteria as columns.
