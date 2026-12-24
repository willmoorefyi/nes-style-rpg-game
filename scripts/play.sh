#!/bin/bash
# `npm run play` (docs/TEST_SPEED_PLAN_2.md 6, AGENTS.md "Who runs what"): the per-merge gate. It proves the game is
# playable: build, the `play` test project, the travel report and the site solver; and, when the change touches world
# or quest data or the rules the verifier reads, `npm run quest -- --strict` (the user's ruling, 2026-12-12).
#
#   npm run play [-- <vitest args>]       e.g. `npm run play -- --maxWorkers=2 --minWorkers=1` on a shared machine
#   PLAY_QUEST=auto|always|never          the quest rule (default auto: on a change since `git merge-base HEAD mainline`
#                                         to the paths of QUEST_PATHS, committed, staged, unstaged or untracked)
#   PLAY_BASE=<rev>                       the base of that diff instead of the merge base with mainline
#
# Every step runs (a failure does not stop the next); the exit status is 1 when any step failed.
set -u
cd "$(dirname "$0")/.." || exit 2

QUEST_PATHS='^(assets-src/maps/|assets/maps/|assets-src/tools/layouts/|assets/data/(quest|world-anchors|sites|orig-travel)\.yaml$|src/progression/|src/systems/fieldRules)'

summary=()
failed=0
step() {
  local name=$1; shift
  local t0=$SECONDS
  echo "== play: $name"
  "$@"
  local rc=$?
  local line
  line=$(printf '%-8s %-5s %4ds' "$name" "$([ $rc -eq 0 ] && echo ok || echo FAIL)" $((SECONDS - t0)))
  summary+=("$line")
  [ $rc -eq 0 ] || failed=1
}

quest_needed() {
  case "${PLAY_QUEST:-auto}" in
    always) echo "PLAY_QUEST=always"; return 0 ;;
    never) return 1 ;;
  esac
  local base=${PLAY_BASE:-}
  if [ -z "$base" ]; then
    base=$(git merge-base HEAD mainline 2>/dev/null) || { echo "no merge base with mainline: running it"; return 0; }
  fi
  local hits
  hits=$({ git diff --name-only "$base"; git ls-files --others --exclude-standard; } | sort -u | grep -E "$QUEST_PATHS")
  [ -n "$hits" ] || return 1
  echo "changed since ${base:0:8}: $(echo "$hits" | head -5 | tr '\n' ' ')$([ "$(echo "$hits" | wc -l)" -gt 5 ] && echo '...')"
  return 0
}

step build npm run build
step tests npx vitest run --project play "$@"
step travel npm run travel
step sites npm run sites
if why=$(quest_needed); then
  echo "== play: quest --strict ($why)"
  step quest npm run quest -- --strict
else
  summary+=("$(printf '%-8s %-5s' quest skip) (no world, quest or rule change since the merge base; PLAY_QUEST=always runs it)")
fi

echo
echo "== play summary"
printf '%s\n' "${summary[@]}"
exit $failed
