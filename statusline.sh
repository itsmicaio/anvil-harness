#!/bin/sh
# Wraps Orca's statusline hook (which posts to its pane and prints nothing)
# and renders a context-size meter on the terminal status line.
payload=$(cat)

orca="$HOME/.orca/agent-hooks/claude-statusline.sh"
if [ -r "$orca" ]; then
  printf '%s' "$payload" | sh "$orca" >/dev/null 2>&1 || :
fi

printf '%s' "$payload" | "$HOME/.local/bin/mise" exec -- python3 "$HOME/.claude/statusline-context.py" 2>/dev/null || :
