#!/usr/bin/env bash
# Every new session starts by reading the list.
hooks=$(cd "$(dirname "$0")" && pwd)
cd "$(jq -r '.cwd')" || exit 0
git fetch -q origin 2>/dev/null
list=$("$hooks/wip.sh" | head -60)
[ -n "$list" ] || exit 0
echo "Other worktrees of this repo have work that isn't on main yet:"
echo "$list"
echo "Run .claude/hooks/wip.sh for the full list."
echo "If your task overlaps with any of it, stop and tell me before you start."
