#!/bin/zsh
# launchd (com.anatomyace.studio-queue, every 30 minutes): one pass of the studio render queue (anatomy/studio.py).
# Runs from its own checkout (~/.anatomy-studio/runner) of origin/main, or of the studio-queue branch until that's merged.
export PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$HOME/.local/bin
H=$HOME/.anatomy-studio; R=$H/runner; MAIN=$HOME/anatomy-reels
pgrep -f "anatomy.studio run" > /dev/null && exit 0   # the last pass is still rendering
git -C $MAIN fetch -q origin 2> /dev/null
ref=origin/main
git -C $MAIN cat-file -e origin/main:anatomy/studio.py 2> /dev/null || ref=origin/studio-queue
[ -d $R ] || git -C $MAIN worktree add --detach -q $R $ref
git -C $R checkout -q --detach $ref
cd $R && exec $HOME/.venvs/explain/bin/python -m anatomy.studio run
