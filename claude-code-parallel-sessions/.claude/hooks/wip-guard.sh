#!/usr/bin/env bash
# Before an edit: is another worktree already changing this file?
hooks=$(cd "$(dirname "$0")" && pwd)
export GIT_LITERAL_PATHSPECS=1
input=$(cat)
file=$(jq -r '.tool_input.file_path' <<<"$input")
cd "$(jq -r '.cwd' <<<"$input")" || exit 0
top=$(git rev-parse --show-toplevel) || exit 0
base=$(git symbolic-ref --short refs/remotes/origin/HEAD) || exit 0
case $file in "$top"/*) rel=${file#"$top"/} ;; *) exit 0 ;; esac

# This session already changes the file, so you've said yes once. Stay quiet.
[ -z "$(git -C "$top" status --porcelain -- "$rel")" ] || exit 0
git -C "$top" diff --quiet "$base"...HEAD -- "$rel" || exit 0

who=$("$hooks/wip.sh" "$rel" 2>/dev/null)
[ -n "$who" ] || exit 0
jq -n --arg why "Another worktree is already changing $rel:
$who" '{hookSpecificOutput: {hookEventName: "PreToolUse",
  permissionDecision: "ask", permissionDecisionReason: $why}}'
