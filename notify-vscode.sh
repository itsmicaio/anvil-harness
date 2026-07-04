#!/bin/bash
# Claude Code → macOS notification helper for the VS Code extension.
#
# Fires a terminal-notifier banner whose CLICK focuses the VS Code window whose
# open root folder contains Claude's current directory. Claude often runs inside
# a subproject (e.g. ~/projetos/hobby-box/hobby-box-app) while the window root is
# the parent (~/projetos/hobby-box); a plain `code <cwd>` would open a NEW window
# for the subproject, so we resolve UP to the deepest currently-open window root
# that is an ancestor of $PWD and target that instead.
#
# Usage (from a hook):  notify-vscode.sh <kind>
#   kind: question | plan | permission | idle   (permission reads tool JSON on stdin)
#
# Set NOTIFY_DRYRUN=1 to print what would be sent instead of notifying (for tests).
set -u

kind="${1:-info}"
TN=/opt/homebrew/bin/terminal-notifier
JQ=/usr/bin/jq
CODE=/usr/local/bin/code
SJ="$HOME/Library/Application Support/Code/User/globalStorage/storage.json"
PWD_DIR="$PWD"
here="$(basename "$PWD_DIR")"

title="Claude Code"
case "$kind" in
  question) msg="Claude has a question in $here" ;;
  plan)     msg="Plan ready for review in $here" ;;
  idle)     msg="Claude is waiting in $here" ;;
  permission)
    title="Claude Code — permission needed"
    cmd="$("$JQ" -r '.tool_input.command // empty' 2>/dev/null | head -c 100)"
    msg="Allow: ${cmd:-Bash command} in $here"
    ;;
  *) msg="Claude needs you in $here" ;;
esac

# Resolve the deepest currently-open VS Code window root that is $PWD or an ancestor of it.
target="$PWD_DIR"
if [ -f "$SJ" ]; then
  best=-1
  folders="$("$JQ" -r '[.windowsState.openedWindows[]?.folder, .windowsState.lastActiveWindow.folder] | map(select(.!=null)) | .[]' "$SJ" 2>/dev/null | sed 's|^file://||; s|%20| |g')"
  while IFS= read -r f; do
    [ -z "$f" ] && continue
    case "$PWD_DIR/" in
      "$f/"*) len=${#f}; if [ "$len" -gt "$best" ]; then best=$len; target="$f"; fi ;;
    esac
  done <<< "$folders"
fi

if [ -n "${NOTIFY_DRYRUN:-}" ]; then
  printf 'title:   %s\n' "$title"
  printf 'message: %s\n' "$msg"
  printf 'execute: %s "%s"\n' "$CODE" "$target"
  exit 0
fi

"$TN" -message "$msg" -title "$title" -execute "$CODE \"$target\"" >/dev/null 2>&1 || true
exit 0
