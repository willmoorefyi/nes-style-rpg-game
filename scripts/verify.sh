#!/bin/bash
# `npm run verify` (docs/TEST_SPEED_PLAN_2.md 6, AGENTS.md "Who runs what"): the design-property suite, nightly
# (the tools repo's terminal-fantasy-tools/nightly/nightly-verify.sh) or on demand. It proves what `npm run play` does
# not: the quest is completable and cannot be skipped (--strict, --mutate, --from-reset), the balance bounds, the
# geography, the site rules, the art's pixels, FF1 fidelity and the determinism of the compilers and generators.
#
#   npm run verify [-- --only strict,mutate] [--walk] [--jobs N] [--out DIR]
#   checks: tests strict mutate reset grind detfull m7 layouts gensel mapsel (+ walk with --walk)
#
# Writes <out>/report.md (one row per check: status, wall, peak RSS, the first failure lines) and a log per check;
# <out> defaults to $TF_WIP_DIR/verify/<yyyy-mm-ddThhmm>-<sha8>. Appends one line to $TF_WIP_DIR/verify/latest.txt and,
# on a green run of every check, writes $TF_WIP_DIR/verify/last-green. TF_WIP_DIR is the work folder (AGENTS.md "Where
# things live"): default $HOME/personal/terminal-fantasy-wip, overridable by the environment; the nightly sets it.
# Exit 1 when a check failed, so `git bisect run scripts/verify.sh --only <check>` finds the batch that broke it.
set -u
cd "$(dirname "$0")/.." || exit 2

ALL="tests strict mutate reset grind detfull m7 layouts gensel mapsel"
only=""; walk=0; jobs=6; out=""
while [ $# -gt 0 ]; do
  case $1 in
    --only) only=$(echo "$2" | tr ',' ' '); shift 2 ;;
    --walk) walk=1; shift ;;
    --jobs) jobs=$2; shift 2 ;;
    --out) out=$2; shift 2 ;;
    *) echo "verify: unknown option $1" >&2; exit 2 ;;
  esac
done
checks=${only:-$ALL}
[ $walk -eq 1 ] && [ -z "$only" ] && checks="$checks walk"

sha=$(git rev-parse HEAD)
# The one output root (closeout 2026-12-13): exported, so the checks' own tools (assets-src/gen/wip.py) use it too.
export TF_WIP_DIR="${TF_WIP_DIR:-$HOME/personal/terminal-fantasy-wip}"
# An absolute path only: after the cd above a relative one would put the reports inside the repo, and a quoted "~"
# is not expanded here (it would become a folder named "~"). Refused before anything is written.
case $TF_WIP_DIR in
  /*) ;;
  *) echo "verify: TF_WIP_DIR must be an absolute path, not relative and not a literal ~ (got '$TF_WIP_DIR')" >&2
     exit 2 ;;
esac
root="$TF_WIP_DIR/verify"
out=${out:-"$root/$(date +%Y-%m-%dT%H%M)-${sha:0:8}"}
mkdir -p "$out" "$root"
started=$(date '+%Y-%m-%d %H:%M')

run_check() {
  case $1 in
    tests) npm run test:verify ;;
    strict) npm run quest -- --strict --json "$out/strict.json" ;;
    mutate) QUEST_MUTATE_JOB_TIMEOUT_S=${QUEST_MUTATE_JOB_TIMEOUT_S:-3600} \
      npm run quest -- --strict --mutate --jobs "$jobs" --json "$out/mutate.json" ;;
    reset) npm run quest -- --strict --only c --from-reset --json "$out/reset.json" ;;
    grind) npm run grind-fit -- --check docs/steps_ff1_base.json ;;
    detfull) python3 -I assets-src/tools/build_map.py --check-determinism overworld ;;
    m7) python3 -I assets-src/tools/mode7_atlas.py --check-determinism overworld ;;
    layouts) python3 -I assets-src/tools/layouts/run_layouts.py \
      && git diff --exit-code --stat assets assets-src/maps ;;
    gensel) python3 -I assets-src/gen/selftest.py --jobs "$jobs" ;;
    mapsel) python3 -I assets-src/tools/build_map.py --selftest ;;
    walk) npm run sites:walk ;;
    *) echo "verify: unknown check $1"; return 2 ;;
  esac
}

export -f run_check
export out jobs
rows=(); failed=0
for c in $checks; do
  echo "== verify: $c"
  log="$out/$c.log"
  t0=$SECONDS
  /usr/bin/time -l bash -c 'run_check "$0"' "$c" > "$log" 2>&1
  rc=$?
  wall=$((SECONDS - t0))
  rss=$(awk '/maximum resident set size/ { printf "%.1f GB", $1 / 1e9 }' "$log")
  if [ $rc -eq 0 ]; then status=ok; note=""; else
    status=FAIL; failed=1
    note=$(grep -E 'FAIL|Error|error|failed|✗|×' "$log" | grep -v 'maximum resident' | head -3 | tr '|\n' '/ ' | cut -c1-300)
  fi
  echo "   $status ${wall}s ${rss:-}"
  rows+=("| $c | $status | ${wall} s | ${rss:-} | ${note} |")
done

{
  echo "# verify $(date '+%Y-%m-%d %H:%M') at ${sha:0:8}"
  echo
  echo "Started $started on \`$(git rev-parse --abbrev-ref HEAD)\` ($(git log -1 --format='%h %s' | cut -c1-100))."
  [ -f "$root/last-green" ] && echo "Last green: $(cat "$root/last-green"); range \`$(cut -d' ' -f1 "$root/last-green")..${sha:0:8}\`."
  echo
  echo "| Check | Status | Wall | Peak RSS | First failure lines |"
  echo "|---|---|---|---|---|"
  printf '%s\n' "${rows[@]}"
  echo
  echo "Logs: one per check beside this file. Re-run one: \`npm run verify -- --only <check>\`; find the batch:"
  echo "\`git bisect start ${sha:0:8} <last green>; git bisect run scripts/verify.sh --only <check>\`."
} > "$out/report.md"

result=$([ $failed -eq 0 ] && echo GREEN || echo RED)
echo "$(date '+%Y-%m-%d %H:%M') $result ${sha:0:8} $out" >> "$root/latest.txt"
[ $failed -eq 0 ] && [ -z "$only" ] && echo "${sha:0:8} $(date '+%Y-%m-%d %H:%M')" > "$root/last-green"
echo "verify: $result, report $out/report.md"
exit $failed
