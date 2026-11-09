# DECISIONS — the human's answers for this board

The questions are in [`BOARD.md`](BOARD.md) §4. Each answer is recorded **once**, by whichever agent asked, with `bash board.sh decide <Qn> "<answer>"`. That appends a row here and writes `decisions/<Qn>`, which unblocks the tasks waiting on it.

Quote the human; do not paraphrase (skill `decision-log` explains why). A later change of mind gets a new row (`FORCE=1`) saying which earlier row it supersedes.

| id | recorded | by | answer |
|---|---|---|---|
