---
name: decision-log
description: Build something the human is designing step by step - assume nothing, ask before every unrecorded choice, and keep a numbered decision log (D1..Dn) with the verbatim question and answer before writing code. Use when the human says "build it bit by bit from my instructions", "don't assume, ask me", "I'll tell you the design", or is dictating the architecture of their own tool or simulator.
---

# decision-log

When the human is the designer, the agent's job is to implement **only what was decided** and to
make every open choice visible as a question. The log is the single source of truth for the
design; code that embodies an unlogged choice is a bug, even if it works.

## The log

One note per design: `agents/notes/Notes-NNN-<thing>-build-log.md`, referenced from `R01` §3.2.

```markdown
# Notes-NNN — <thing> build log

Conclusion first: current state in 3 lines, and the open questions waiting on the human.

## Decisions

| # | Date | Decision | Status | Where in code |
|---|---|---|---|---|
| D1 | 2026-09-29 | Routing is XY by default | DECIDED | `router.py:route_xy` |
| D2 | 2026-09-29 | Link bandwidth model | OPEN — asked, see Q&A D2 | — |

## Q&A (verbatim)

### D2 — 2026-09-29
**Asked:** <the question exactly as asked, with the options offered>
**Answer:** <the human's words, verbatim, in their language>
**Recorded as:** <the decision in one English line>
```

## Procedure

1. **Read the log before anything else** each session.
2. Before writing code that needs a choice, check the log. **Not there as DECIDED → ask.**
   Offer concrete options with their consequences, recommend one if you have a view, and wait.
3. **Log the answer (verbatim, dated) before writing the code** that depends on it.
4. Implement exactly that. Point the log's "Where in code" at it.
5. If you notice a later decision contradicts an earlier one, do not pick — ask, and log both.
6. Placeholders you need to make code run are marked `# PLACEHOLDER (not decided, see Dn)` in
   the code and logged as OPEN.

## Never

- Add a "sensible default" that is not in the log.
- Paraphrase the human's answer in the Q&A section — the verbatim text is what settles disputes.
- Let a convenience refactor change a decided behaviour silently.
