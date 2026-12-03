#!/bin/zsh
# launchd (com.anatomyace.studio-writer, daily 11:15): runs the Claude Code writer task when a studio format is low.
export PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$HOME/.local/bin
H=$HOME/.anatomy-studio; R=$H/runner; MAIN=$HOME/anatomy-reels; W=$HOME/anatomy-reels-wt/writer
TASK=$HOME/.claude/scheduled-tasks/anatomy-studio-writer/SKILL.md
PY=$HOME/.venvs/explain/bin/python
mkdir -p $H
mkdir $H/writer.lock 2> /dev/null || { echo "$(date) a writer run is already going"; exit 0; }
trap 'rmdir $H/writer.lock' EXIT
echo "=== $(date)"
[ -d $R ] || { echo "no runner checkout yet (the queue makes it)"; exit 0; }
low=$(cd $R && $PY -c "
from anatomy import stock, studio, series
s = stock.count(stock.remote_history(), {n: stock.remote_index(n) for n in series.SERIES}, studio.jobs())
print(' '.join(stock.low(s, stock.settings().get('write_below_days', 7))))") || { echo "stock check failed"; exit 1; }
[ -z "$low" ] && { echo "stock is fine; nothing to write"; exit 0; }
echo "low: $low"
git -C $MAIN fetch -q origin
[ -d $W ] || git -C $MAIN worktree add -q --detach $W origin/main
cd $W
prompt=$(awk 'f >= 2 {print} /^---$/ {f++}' $TASK)
/opt/homebrew/bin/timeout 18000 claude -p "Low formats today: $low.

$prompt" --model claude-opus-5-5 --dangerously-skip-permissions \
  --add-dir $HOME/anatomy-motion-topics --add-dir $H --add-dir "$HOME/Anatomy Ace samples" --add-dir $MAIN
code=$?
echo "=== writer finished with $code at $(date)"
if [ $code -ne 0 ]; then
  echo "{\"at\": \"$(date -u +%Y-%m-%dT%H:%M:%S+00:00)\", \"event\": \"attention\", \"key\": \"writer\", \"text\": \"writer stopped with code $code\"}" >> $H/ledger.jsonl
fi
