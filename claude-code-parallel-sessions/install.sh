#!/usr/bin/env bash
# Adds the three scripts and two hooks to a repo, and keeps the settings it already has.
#   ./install.sh /path/to/your-repo
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(git -C "${1:?usage: ./install.sh /path/to/your-repo}" rev-parse --show-toplevel)
command -v jq >/dev/null || { echo "install jq first"; exit 1; }
git -C "$repo" symbolic-ref -q refs/remotes/origin/HEAD >/dev/null ||
  git -C "$repo" remote set-head origin --auto ||
  { echo "can't reach a remote called origin, so nothing was changed"; exit 1; }

mkdir -p "$repo/.claude/hooks"
cp "$here"/.claude/hooks/wip*.sh "$repo/.claude/hooks/"
chmod +x "$repo"/.claude/hooks/wip*.sh

set="$repo/.claude/settings.json"
if [ ! -f "$set" ]; then
  cp "$here/.claude/settings.json" "$set"
elif grep -q 'hooks/wip-guard.sh' "$set" && grep -q 'hooks/wip-start.sh' "$set"; then
  echo "hooks are already in $set"
else   # add our hooks after yours, change nothing else
  merged=$(jq -s '.[0] as $a | .[1].hooks as $b | $a
    | .hooks = (reduce ($b | keys[]) as $k (($a.hooks // {}); .[$k] = (((.[$k] // []) - $b[$k]) + $b[$k])))' \
    "$set" "$here/.claude/settings.json")
  cp "$set" "$set.bak"
  echo "$merged" > "$set"
  echo "your old settings are in $set.bak"
fi

echo "Done. Commit .claude/, then start a new Claude Code session."
