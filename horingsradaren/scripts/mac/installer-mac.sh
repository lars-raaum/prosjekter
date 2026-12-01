#!/bin/bash
# Installerer launchd-jobben som henter regjeringen.no på hverdager 06:45, 11:45 og 15:45.
# Kjør fra repoet:  bash horingsradaren/scripts/mac/installer-mac.sh
# Avinstaller:      bash horingsradaren/scripts/mac/installer-mac.sh --fjern
set -euo pipefail

LABEL="no.prosjekter.horingsradaren"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
SCRIPT="$(cd "$(dirname "$0")" && pwd)/oppdater-reg.sh"
LOG="$HOME/Library/Logs/horingsradaren.log"

if [ "${1:-}" = "--fjern" ]; then
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  echo "Fjernet."
  exit 0
fi

times=""
for d in 1 2 3 4 5; do for h in 6 11 15; do
  times="$times    <dict><key>Weekday</key><integer>$d</integer><key>Hour</key><integer>$h</integer><key>Minute</key><integer>45</integer></dict>
"
done; done

mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>$SCRIPT</string>
  </array>
  <key>StartCalendarInterval</key>
  <array>
$times  </array>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key><string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string>
  </dict>
</dict>
</plist>
PL
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Installert: $PLIST"
