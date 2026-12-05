#!/bin/zsh
# launchd (com.anatomyace.studio-writer, daily 11:15): runs the Claude Code writer task when a studio format is low.
export PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$HOME/.local/bin
H=$HOME/.anatomy-studio; R=$H/runner; MAIN=$HOME/anatomy-reels; W=$HOME/anatomy-reels-wt/writer
TASK=$HOME/.claude/scheduled-tasks/anatomy-studio-writer/SKILL.md
PY=$HOME/.venvs/explain/bin/python
mkdir -p $H
# the lock holds the running writer's process id; a lock left by a run that died (Dec 3: it blocked two runs) is cleared
if ! mkdir $H/writer.lock 2> /dev/null; then
  old=$(cat $H/writer.lock/pid 2> /dev/null)
  if [ -n "$old" ] && kill -0 "$old" 2> /dev/null; then echo "$(date) a writer run is already going"; exit 0; fi
  echo "$(date) clearing a stale writer lock"; rm -rf $H/writer.lock; mkdir $H/writer.lock
fi
echo $$ > $H/writer.lock/pid
trap 'rm -rf $H/writer.lock' EXIT
echo "=== $(date)"
# The long-lasting sign-in from `claude setup-token`, saved in the Keychain by save_claude_token.sh (Dec 2). Without it
# the writer uses the normal login, which expires about every 10 days.
TOKEN=$(security find-generic-password -s anatomy-studio-claude-token -w 2>/dev/null)
if [ -n "$TOKEN" ]; then export CLAUDE_CODE_OAUTH_TOKEN="$TOKEN"; echo "sign-in: saved long-lasting token"; else echo "sign-in: normal login (no saved token)"; fi
unset TOKEN
[ -d $R ] || { echo "no runner checkout yet (the queue makes it)"; exit 0; }
for try in 1 2 3; do  # the network can be slow to come back after the Mac wakes
low=$(cd $R && $PY -c "
from anatomy import stock, studio, series
s = stock.count(stock.remote_history(), {n: stock.remote_index(n) for n in series.SERIES}, studio.jobs())
print(' '.join(stock.to_write(s)))") && break
[ $try = 3 ] && { echo "stock check failed"; exit 1; }; sleep 120
done
[ -z "$low" ] && { echo "stock is fine; nothing to write"; exit 0; }
echo "low: $low"
git -C $MAIN fetch -q origin
[ -d $W ] || git -C $MAIN worktree add -q --detach $W origin/main
cd $W
prompt=$(awk 'f >= 2 {print} /^---$/ {f++}' $TASK)
export API_TIMEOUT_MS=1800000  # Dec 3: three API timeouts at the 10-minute default ended a run
write() {  # caffeinate -i: the Mac doesn't idle-sleep mid-run (Dec 4: a run died when it slept)
  caffeinate -i /opt/homebrew/bin/timeout 18000 claude -p "Low formats today: $low.

$prompt" --model claude-opus-5-5 --dangerously-skip-permissions \
    --add-dir $HOME/anatomy-motion-topics --add-dir $H --add-dir "$HOME/Anatomy Ace samples" --add-dir $MAIN
}
start=$(date +%s)
write; code=$?
if [ $code -ne 0 ] && [ $code -ne 124 ] && [ $(( $(date +%s) - start )) -lt 14400 ]; then
  echo "=== writer stopped with $code; one retry in 5 minutes"; sleep 300
  write; code=$?
fi
echo "=== writer finished with $code at $(date)"
if [ $code -ne 0 ]; then
  echo "{\"at\": \"$(date -u +%Y-%m-%dT%H:%M:%S+00:00)\", \"event\": \"attention\", \"key\": \"writer\", \"text\": \"writer stopped with code $code\"}" >> $H/ledger.jsonl
fi
