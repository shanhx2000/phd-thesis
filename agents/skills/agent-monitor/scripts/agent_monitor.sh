#!/bin/bash
# agent_monitor.sh — keep an agent's long-running work moving while no agent session is open.
#
# A detached job does not wake the agent that started it: when the job ends, nothing starts
# the next step until someone opens a session again. This loop closes that gap. Run it in tmux
# so it outlives the editor and the agent session:
#
#   tmux new-session -d -s <name> "bash <path>/agent_monitor.sh <config.env>"
#   tmux attach -t <name>          # watch; detach with Ctrl-b d
#   tmux kill-session -t <name>    # stop
#
# Every INTERVAL seconds it:
#   1. writes a mechanical snapshot to STATE_DIR/status.md, with no model call: progress as
#      percentages (per task from PROGRESS_CMD, per job log from TOTALS_CMD), leases, the agent's
#      processes, exit lines of the watched job logs, watched files, stop files, errors, open
#      questions for the human;
#   2. runs PREP_CMD (e.g. regenerate a results table);
#   3. starts a HEADLESS agent with PROMPT_FILE only when the state changed since the last tick
#      (a watched job ended or failed, a watched file changed, a stop file appeared, the agent's
#      processes all ended) or every HEARTBEAT ticks (0 = never). One agent at a time (flock).
# Design, settings, plan-usage advice and known problems: ../SKILL.md.
#
# Configuration: a bash file of VAR=value lines; ../templates/monitor.env documents every one.
# A variable already set in the environment overrides the file (e.g. NO_AGENT=1 ONCE=1).
set -uo pipefail
CONF="$(readlink -f "${1:?usage: agent_monitor.sh <config.env>}")"
VARS="WORKDIR STATE_DIR AGENT_CWD PROMPT_FILE PROC_REGEX LOG_GLOBS END_REGEX ERROR_REGEX
PROGRESS_REGEX TOTALS_CMD PROGRESS_CMD WATCH_FILES STOP_FILES QUESTIONS_FILE EXTRA_STATUS
LEASE_STATUS_CMD PREP_CMD
AGENT_ENV INTERVAL HEARTBEAT BUDGET MAX_TURNS MODEL EFFORT TIMEOUT NO_AGENT ONCE CLAUDE_BIN"
declare -A OVERRIDE
for v in $VARS; do [ -n "${!v+x}" ] && OVERRIDE[$v]="${!v}"; done
# shellcheck disable=SC1090
source "$CONF"
for v in "${!OVERRIDE[@]}"; do printf -v "$v" '%s' "${OVERRIDE[$v]}"; done

WORKDIR="$(readlink -f "${WORKDIR:-$(dirname "$CONF")}")"
STATE_DIR="${STATE_DIR:-$WORKDIR/logs/monitor}"
AGENT_CWD="${AGENT_CWD:-$WORKDIR}"
PROMPT_FILE="${PROMPT_FILE:-$WORKDIR/monitor_prompt.md}"
: "${PROC_REGEX:?PROC_REGEX (pgrep -f regex matching the processes of the agent) must be set}"
: "${LOG_GLOBS:?LOG_GLOBS (globs of the job logs to watch) must be set}"
END_REGEX="${END_REGEX:-exited rc=|all jobs done|job exited rc}"
ERROR_REGEX="${ERROR_REGEX:-Traceback|RuntimeError|CUDA out of memory}"
PROGRESS_REGEX="${PROGRESS_REGEX:-}"; WATCH_FILES="${WATCH_FILES:-}"; STOP_FILES="${STOP_FILES:-}"
TOTALS_CMD="${TOTALS_CMD:-}"; PROGRESS_CMD="${PROGRESS_CMD:-}"
QUESTIONS_FILE="${QUESTIONS_FILE:-$WORKDIR/logs/NEEDS_HUMAN.md}"
EXTRA_STATUS="${EXTRA_STATUS:-}"; LEASE_STATUS_CMD="${LEASE_STATUS_CMD:-}"; PREP_CMD="${PREP_CMD:-}"
AGENT_ENV="${AGENT_ENV:-}"
INTERVAL="${INTERVAL:-1800}"; HEARTBEAT="${HEARTBEAT:-0}"; BUDGET="${BUDGET:-1}"
MAX_TURNS="${MAX_TURNS:-40}"; MODEL="${MODEL:-}"; EFFORT="${EFFORT:-}"; TIMEOUT="${TIMEOUT:-3600}"
NO_AGENT="${NO_AGENT:-0}"; ONCE="${ONCE:-0}"; CLAUDE_BIN="${CLAUDE_BIN:-}"
mkdir -p "$STATE_DIR"
# shellcheck disable=SC2086
[ -n "$AGENT_ENV" ] && export $AGENT_ENV
cd "$WORKDIR" || exit 1

log() { echo "[$(date '+%F %T')] $*" | tee -a "$STATE_DIR/monitor.log"; }

claude_bin() {   # explicit setting, then PATH, then the CLI bundled with a VS Code extension
  if [ -n "$CLAUDE_BIN" ]; then echo "$CLAUDE_BIN"; return; fi
  command -v claude 2>/dev/null && return
  ls -d "$HOME"/.vscode-server/extensions/anthropic.claude-code-*/resources/native-binary/claude \
        "$HOME"/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude \
    2>/dev/null | sort -V | tail -1
}

logs_list() {    # the watched job logs that exist now, relative to WORKDIR
  local g f; shopt -s nullglob
  # shellcheck disable=SC2086
  for g in $LOG_GLOBS; do for f in $g; do [ -f "$f" ] && echo "$f"; done; done
  shopt -u nullglob
}

mine() {         # the agent's own processes; the monitor and pgrep itself are excluded
  pgrep -af "$PROC_REGEX" | grep -v -E 'pgrep|agent_monitor\.sh' || true
}

snapshot() {
  {
    echo "# monitor snapshot, $(date '+%F %T')"
    echo; echo "Config: $CONF"
    if [ -n "$PROGRESS_CMD" ]; then
      echo; echo '## Progress'; echo '```'; bash -c "$PROGRESS_CMD" 2>&1 | cut -c1-160; echo '```'
    fi
    if [ -n "$LEASE_STATUS_CMD" ]; then
      echo; echo '## Leases'; echo '```'; bash -c "$LEASE_STATUS_CMD" 2>&1 | head -12; echo '```'
    fi
    echo; echo '## Agent processes'; echo '```'; mine | cut -c1-160; echo '```'
    echo; echo '## Job logs (results done/total, % | last line | last end line)'; echo '```'
    declare -A total=()
    if [ -n "$TOTALS_CMD" ]; then   # "<log name without extension> <expected result lines>"
      while read -r k n; do [ -n "$k" ] && total[$k]="$n"; done < <(bash -c "$TOTALS_CMD" 2>/dev/null)
    fi
    logs_list | while read -r f; do
      p=""; [ -n "$PROGRESS_REGEX" ] && p="$(grep -cE "$PROGRESS_REGEX" "$f")"
      k="$(basename "$f")"; k="${k%.*}"; n="${total[$k]:-}"
      [ -n "$p" ] && [ -n "$n" ] && [ "$n" -gt 0 ] && p="$p/$n $(awk -v a="$p" -v b="$n" 'BEGIN{printf "%5.1f%%", 100*a/b}')"
      printf '%-28s %-18s | %s | %s\n' "$f" "$p" "$(tail -1 "$f" | cut -c1-60)" \
        "$(grep -E "$END_REGEX" "$f" | tail -1 | cut -c1-50)"
    done; echo '```'
    if [ -n "$WATCH_FILES" ]; then
      echo; echo '## Watched files (tail)'; echo '```'
      # shellcheck disable=SC2086
      for f in $WATCH_FILES; do [ -f "$f" ] && { echo "== $f"; tail -5 "$f" | cut -c1-200; }; done
      echo '```'
    fi
    echo; echo '## Stop files and errors'; echo '```'
    # shellcheck disable=SC2086
    for f in $STOP_FILES; do [ -f "$f" ] && echo "STOP FILE $f: $(head -c 300 "$f")"; done
    logs_list | xargs -r grep -l -E "$ERROR_REGEX" 2>/dev/null | sed 's/^/ERRORS IN /'; echo '```'
    echo; echo "## Open questions for the human ($QUESTIONS_FILE, tail)"; echo '```'
    tail -15 "$QUESTIONS_FILE" 2>/dev/null; echo '```'
    if [ -n "$EXTRA_STATUS" ]; then
      echo; echo '## Extra status'; echo '```'; bash -c "$EXTRA_STATUS" 2>&1 | cut -c1-160; echo '```'
    fi
  } > "$STATE_DIR/status.md.tmp" && mv "$STATE_DIR/status.md.tmp" "$STATE_DIR/status.md"
}

fingerprint() {  # what counts as "something changed"
  {
    logs_list | xargs -r grep -H -E "$END_REGEX" 2>/dev/null
    # shellcheck disable=SC2086
    for f in $WATCH_FILES; do [ -f "$f" ] && { echo "== $f"; cat "$f"; }; done
    # shellcheck disable=SC2086
    for f in $STOP_FILES; do [ -f "$f" ] && echo "STOP $f"; done
    logs_list | xargs -r grep -l -E "$ERROR_REGEX" 2>/dev/null
    [ -z "$(mine)" ] && echo IDLE
  } | sha256sum | cut -c1-16
}

run_agent() {
  local why="$1" c; c="$(claude_bin)"
  [ "$NO_AGENT" = 1 ] && { log "NO_AGENT=1: agent skipped ($why)"; return; }
  [ -n "$c" ] || { log "no claude CLI found (set CLAUDE_BIN); agent skipped"; return; }
  [ -f "$PROMPT_FILE" ] || { log "no prompt file $PROMPT_FILE; agent skipped"; return; }
  local out; out="$STATE_DIR/agent_$(date +%Y%m%d-%H%M%S).md"
  local args=(-p "$(cat "$PROMPT_FILE"; echo; echo "## Event that triggered this run"; echo "$why")"
              --permission-mode auto --max-budget-usd "$BUDGET" --max-turns "$MAX_TURNS"
              --output-format text)
  [ -n "$MODEL" ] && args+=(--model "$MODEL")
  [ -n "$EFFORT" ] && args+=(--effort "$EFFORT")
  log "agent start ($why) -> $(basename "$out")"
  (
    flock -n 9 || { log "previous agent still running; skipped"; exit 0; }
    cd "$AGENT_CWD" && timeout "$TIMEOUT" "$c" "${args[@]}" > "$out" 2>&1 < /dev/null
    rc=$?
    log "agent end rc=$rc: $(tail -1 "$out" | cut -c1-120)"
  ) 9> "$STATE_DIR/agent.lock"
}

tick=0
last="$(cat "$STATE_DIR/last_fingerprint" 2>/dev/null || true)"
# First start: the current state is the baseline, so starting the monitor does not itself
# trigger an agent. Delete STATE_DIR/last_fingerprint to force one on the first tick.
[ -n "$last" ] || last="$(fingerprint)"
log "monitor start: config $CONF; interval ${INTERVAL}s; heartbeat ${HEARTBEAT} ticks (0 = none);" \
    "agent $([ "$NO_AGENT" = 1 ] && echo off || echo on): model ${MODEL:-default}, effort" \
    "${EFFORT:-default}, max ${MAX_TURNS} turns, budget \$${BUDGET} (list-price estimate)," \
    "timeout ${TIMEOUT}s; claude $(claude_bin)"
while :; do
  tick=$((tick + 1))
  snapshot
  [ -n "$PREP_CMD" ] && { bash -c "$PREP_CMD" > /dev/null 2>&1 || log "PREP_CMD failed"; }
  fp="$(fingerprint)"
  if [ "$fp" != "$last" ]; then
    run_agent "State change since the last tick: a watched job ended or failed, a watched file changed, a stop file appeared, or the agent's processes all ended. Compare $STATE_DIR/status.md with the work's own status file."
    snapshot; fp="$(fingerprint)"
  elif [ "$HEARTBEAT" -gt 0 ] && [ $((tick % HEARTBEAT)) = 0 ]; then
    run_agent "Heartbeat: no change for $((HEARTBEAT * INTERVAL / 60)) min. Check that the running jobs are progressing; usually nothing else is needed."
    snapshot; fp="$(fingerprint)"
  else
    log "tick $tick: no change ($(mine | wc -l) agent processes)"
  fi
  last="$fp"; echo "$fp" > "$STATE_DIR/last_fingerprint"
  [ "$ONCE" = 1 ] && break
  sleep "$INTERVAL"
done
