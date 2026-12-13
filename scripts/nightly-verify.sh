#!/bin/bash
# The nightly `npm run verify` (docs/TEST_SPEED_PLAN_2.md 6.4), started by the launchd agent dev.ffgame.verify
# (scripts/nightly-install.sh). It runs only on AC power, under caffeinate, in its own worktree
# `.claude/worktrees/nightly` detached at mainline, with its own node_modules; it never touches the main checkout, its
# node_modules/.vite or port 5173 (the verify suite starts no dev server; `--walk` is not used here). Results:
# ~/temp/ff-game/verify/ (report.md per run, latest.txt, nightly.log) and a macOS notification.
#
#   scripts/nightly-verify.sh [--now]      --now: skip the power check (a manual run)
set -u
REPO=$(cd "$(dirname "$0")/.." && git rev-parse --path-format=absolute --git-common-dir | sed 's|/\.git$||')
WT="$REPO/.claude/worktrees/nightly"
ROOT="$HOME/temp/ff-game/verify"
mkdir -p "$ROOT"
log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$ROOT/nightly.log"; }
notify() { osascript -e "display notification \"$2\" with title \"ff-game verify\" subtitle \"$1\"" 2>> "$ROOT/nightly.log" || log "notify failed"; }

if [ "${1:-}" != "--now" ] && [ -z "${FF_NIGHTLY_AWAKE:-}" ]; then
  pmset -g ps | grep -q "AC Power" || { log "skip: on battery"; exit 0; }
fi
if [ -z "${FF_NIGHTLY_AWAKE:-}" ]; then
  export FF_NIGHTLY_AWAKE=1
  exec caffeinate -i -s "$0" "$@"
fi

LOCK="$ROOT/.nightly.lock.d"
if ! mkdir "$LOCK" 2> /dev/null; then
  pid=$(cat "$LOCK/pid" 2> /dev/null)
  if [ -n "$pid" ] && kill -0 "$pid" 2> /dev/null; then log "skip: run $pid still going"; exit 0; fi
  log "stale lock of $pid taken over"; rm -rf "$LOCK"; mkdir "$LOCK" || exit 1
fi
echo $$ > "$LOCK/pid"
trap 'rm -rf "$LOCK"' EXIT

if [ ! -d "$WT" ]; then
  git -C "$REPO" worktree add --detach "$WT" mainline >> "$ROOT/nightly.log" 2>&1 || { log "worktree add failed"; exit 1; }
fi
cd "$WT" || exit 1
git reset -q --hard && git clean -qfd && git checkout -q --detach mainline || { log "checkout of mainline failed"; exit 1; }
sha=$(git rev-parse --short=8 HEAD)
if [ -f "$ROOT/last-green" ] && [ "$(cut -d' ' -f1 "$ROOT/last-green")" = "$sha" ] && [ "${1:-}" != "--now" ]; then
  log "skip: $sha already green"; exit 0
fi

lock_sha=$(shasum package-lock.json | cut -d' ' -f1)
if [ ! -d node_modules ] || [ "$(cat node_modules/.ff-lock-sha 2> /dev/null)" != "$lock_sha" ]; then
  log "npm ci ($sha)"
  npm ci --no-audit --no-fund >> "$ROOT/nightly.log" 2>&1 || { log "npm ci failed"; notify RED "npm ci failed"; exit 1; }
  echo "$lock_sha" > node_modules/.ff-lock-sha
fi
# The untracked render cache and refs the art checks and the gen selftest read (AGENTS.md "Art & Audio Pipeline"):
# APFS clones of the main checkout's copies, new files only.
for d in assets-src/gen/cache assets-src/gen/refs; do
  [ -d "$REPO/$d" ] && mkdir -p "$d" && /bin/cp -cRn "$REPO/$d/" "$d/" 2>> "$ROOT/nightly.log"
done

log "verify $sha start"
for attempt in 1 2; do
  bash scripts/verify.sh > "$ROOT/nightly-run.log" 2>&1
  rc=$?
  [ $rc -eq 144 ] && [ $attempt -eq 1 ] && { log "exit 144 (the Mac slept): once more"; continue; }
  break
done
report=$(tail -1 "$ROOT/latest.txt" | awk '{print $NF}')
if [ $rc -eq 0 ]; then log "verify $sha GREEN $report"; notify GREEN "$sha: every check passed"
else log "verify $sha RED (rc $rc) $report"; notify RED "$sha: see $report/report.md"; fi
exit $rc
