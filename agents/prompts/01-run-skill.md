# Prompt — run one skill on one target

Fill `<SKILL>`, `<MODE>`, `<TARGET>`, `<PURPOSE>` and the write scope, then send everything
below the line.

---

You are working in the repository at `<REPO PATH>`. Your task: **`<SKILL>` (`<MODE>`) on
`<TARGET>`**, so that `<PURPOSE>`.

**Read first, in order:**

1. `AGENTS.md` — entry point and the rules that cost the most when broken.
2. `agents/instructions/R01-REPO-GUIDE.md` — what this project is, and its read-only areas.
3. `agents/skills/<SKILL>/SKILL.md` — your procedure. Follow it; do not improvise. Read the
   reference file it points to for `<MODE>`.

**You may write only to:** `<WRITE SCOPE — e.g. survey/papers/<Name>/ and one new agents/reports/ file>`.

**Non-negotiable:**

- Do not edit `<SHARED FILES — e.g. the papers index, the task board>`; other agents are running.
  Report what should change instead.
- Nothing is written into a read-only area listed in `R01` §2. Check with `git status --short`
  before you finish.
- Mark every claim `verified` (with where) or `inferred / not verified`; no number without its
  frame (`G01` §4, `G05`).
- No downloads of weights or datasets, no GPU without a lease (`G03`).
- No git commits unless this prompt says so; if it does, name the paths (`G06` §2).

**Report back, in this shape and nothing more:**

1. what was produced (paths);
2. the 3 most important findings, one line each;
3. what was not done or left uncertain, and why;
4. anything that needs the human's decision.
