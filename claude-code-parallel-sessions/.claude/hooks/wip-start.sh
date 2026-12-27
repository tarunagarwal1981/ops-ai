#!/usr/bin/env bash
# Every new session starts by reading the list.
hooks=$(cd "$(dirname "$0")" && pwd)
cd "$(jq -r '.cwd')" || exit 0
git fetch -q origin >/dev/null 2>&1 &   # give it 10 seconds, then show the list anyway
for _ in {1..10}; do kill -0 $! 2>/dev/null || break; sleep 1; done
list=$("$hooks/wip.sh" | head -60)
[ -n "$list" ] || exit 0
echo "Other worktrees of this repo have work that isn't on main yet:"
echo "$list"
echo "Run .claude/hooks/wip.sh for the full list."
echo "If your task overlaps with any of it, stop and tell me before you start."
