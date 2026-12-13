#!/bin/bash
# Installs, removes or shows the nightly verify job (docs/TEST_SPEED_PLAN_2.md 6.4): a launchd user agent
# `dev.ffgame.verify` that runs scripts/nightly-verify.sh of the main checkout at 02:30 every night (launchd starts a
# missed run at the next wake). The job itself skips on battery, keeps the Mac awake and works in its own worktree.
#
#   scripts/nightly-install.sh install     write ~/Library/LaunchAgents/dev.ffgame.verify.plist and load it
#   scripts/nightly-install.sh uninstall   unload it and remove the plist (turns the nightly off)
#   scripts/nightly-install.sh status      is it loaded, and the last results
#   scripts/nightly-install.sh run         start it now (`launchctl kickstart`)
set -u
LABEL=dev.ffgame.verify
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
REPO=$(cd "$(dirname "$0")/.." && git rev-parse --path-format=absolute --git-common-dir | sed 's|/\.git$||')
ROOT="$HOME/temp/ff-game/verify"
DOMAIN="gui/$(id -u)"

case "${1:-status}" in
  install)
    mkdir -p "$ROOT" "$HOME/Library/LaunchAgents"
    cat > "$PLIST" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$REPO/scripts/nightly-verify.sh</string></array>
  <key>StartCalendarInterval</key>
  <dict><key>Hour</key><integer>2</integer><key>Minute</key><integer>30</integer></dict>
  <key>EnvironmentVariables</key>
  <dict><key>PATH</key><string>$PATH</string><key>HOME</key><string>$HOME</string></dict>
  <key>StandardOutPath</key><string>$ROOT/launchd.out.log</string>
  <key>StandardErrorPath</key><string>$ROOT/launchd.err.log</string>
  <key>ProcessType</key><string>Background</string>
  <key>LowPriorityIO</key><true/>
</dict>
</plist>
EOF
    launchctl bootout "$DOMAIN/$LABEL" 2> /dev/null
    launchctl bootstrap "$DOMAIN" "$PLIST" && echo "installed $PLIST (02:30 nightly; turn off: $0 uninstall)"
    ;;
  uninstall)
    launchctl bootout "$DOMAIN/$LABEL" 2> /dev/null
    rm -f "$PLIST" && echo "removed $LABEL (the worktree $REPO/.claude/worktrees/nightly stays; git worktree remove it to free the disk)"
    ;;
  status)
    if launchctl print "$DOMAIN/$LABEL" > /dev/null 2>&1; then echo "$LABEL loaded ($PLIST)"; else echo "$LABEL not loaded"; fi
    [ -f "$ROOT/latest.txt" ] && tail -3 "$ROOT/latest.txt"
    [ -f "$ROOT/nightly.log" ] && tail -3 "$ROOT/nightly.log"
    exit 0
    ;;
  run) launchctl kickstart "$DOMAIN/$LABEL" ;;
  *) echo "usage: $0 install|uninstall|status|run" >&2; exit 2 ;;
esac
