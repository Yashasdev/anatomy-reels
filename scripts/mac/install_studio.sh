#!/bin/zsh
# Installs the two launchd jobs for the studio stock system (docs/STUDIO.md). Safe to run again.
set -e
H=$HOME/.anatomy-studio; LA=$HOME/Library/LaunchAgents
mkdir -p $H/bin $H/checks "$HOME/Anatomy Ace samples/Experiments/Veto"
cp "$(dirname $0)/studio_queue.sh" "$(dirname $0)/studio_writer.sh" "$(dirname $0)/save_claude_token.sh" $H/bin/ && chmod +x $H/bin/*.sh
plist() {  # label, script, schedule xml
  cat > $LA/$1.plist <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$1</string>
  <key>ProgramArguments</key><array><string>/bin/zsh</string><string>$H/bin/$2</string></array>
  $3
  <key>StandardOutPath</key><string>$HOME/Library/Logs/$4</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/$4</string>
  <key>ProcessType</key><string>Background</string>
</dict></plist>
P
  launchctl bootout gui/$(id -u)/$1 2> /dev/null || true
  launchctl bootstrap gui/$(id -u) $LA/$1.plist
}
plist com.anatomyace.studio-queue studio_queue.sh "<key>StartInterval</key><integer>1800</integer><key>RunAtLoad</key><true/>" AnatomyStudio-queue.log
plist com.anatomyace.studio-writer studio_writer.sh "<key>StartCalendarInterval</key><dict><key>Hour</key><integer>11</integer><key>Minute</key><integer>15</integer></dict>" AnatomyStudio-writer.log
echo "installed: com.anatomyace.studio-queue (every 30 min), com.anatomyace.studio-writer (daily 11:15)"
