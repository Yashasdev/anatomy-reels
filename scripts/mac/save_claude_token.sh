#!/bin/zsh
# Saves the long-lasting token from `claude setup-token` in this Mac's Keychain for the unattended studio writer.
# Paste the WHOLE token (it can wrap over two lines; that's fine), then press Return on an empty line.
echo "Paste the whole token from claude setup-token (nothing shows), then press Return twice:"
TOKEN=""
while IFS= read -rs line; do
  [ -z "$line" ] && break
  TOKEN+="${line//[[:space:]]/}"
done
echo
[ -z "$TOKEN" ] && { echo "Nothing pasted; nothing saved."; exit 1; }
if CLAUDE_CODE_OAUTH_TOKEN="$TOKEN" /usr/bin/env PATH=/opt/homebrew/bin:$HOME/.local/bin:$PATH \
     timeout 90 claude -p "Reply with just ok" --model claude-haiku-5-5 > /dev/null 2>&1; then
  security add-generic-password -U -a "$USER" -s anatomy-studio-claude-token -w "$TOKEN" && echo "Saved and tested: it works."
else
  echo "That token didn't work (it may be cut off). Run claude setup-token again and paste the full token here."
fi
