# auto-research — pre-hand-off checklist

## Fence
- [ ] `git status` shows changes **only** under `agents/research/`?
- [ ] Nothing touched in the papers directory, other `agents/` folders, project code, or any
      human-owned space from `R01` §2.2?
- [ ] No git write operation was run?
- [ ] Every `.md` starts with the 🤖 banner?

## Content
- [ ] `FINDINGS.md` opens with conclusions, not background?
- [ ] Every **number** states its frame (relative to what, which hardware, which batch size)?
- [ ] Single-source or unclear-frame conclusions are marked `not verified`?
- [ ] Second-hand sources (blogs, summaries) are marked and not mixed with primary ones?
- [ ] The "original seen" column in `SOURCES.md` holds only `full text` / `abstract only` /
      `not obtained`?
- [ ] **"Not found / could not get" is non-empty?**
- [ ] Papers already in the repo are marked "already in the repo", not presented as new?
- [ ] No abstract restated more strongly than written?

## Hand-off
- [ ] One row appended to `agents/research/INDEX.md`?
- [ ] The message to the human has exactly four things: path / 3 conclusions / 3 candidates /
      what was not found?
