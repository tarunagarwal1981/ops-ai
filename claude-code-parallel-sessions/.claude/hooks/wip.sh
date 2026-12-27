#!/usr/bin/env bash
# wip.sh: work that isn't on main yet, in every other worktree of this repo
#   wip.sh                 the whole list
#   wip.sh src/cart.ts     only the worktrees changing that file or folder
want=${1:-.}
export GIT_LITERAL_PATHSPECS=1   # app/[id]/page.ts means that file, not a pattern
base=$(git symbolic-ref --short refs/remotes/origin/HEAD) || exit 1
here=$(git rev-parse --show-toplevel)
cd "$here" || exit 1

git worktree list --porcelain | sed -n 's/^worktree //p' |
while read -r wt; do
  [ "$wt" = "$here" ] || [ ! -d "$wt" ] && continue
  open=$({ git -C "$wt" diff --name-only HEAD -- "$want"
           git -C "$wt" ls-files --others --exclude-standard -- "$want"; } | sort -u)
  saved=$(git -C "$wt" -c core.quotePath=off diff --name-only "$base"...HEAD -- "$want" |
    while read -r f; do   # skip files that already match main
      git -C "$wt" diff --quiet "$base" HEAD -- "$f" || echo "$f"
    done)
  [ -n "$open$saved" ] || continue
  echo "$(git -C "$wt" branch --show-current)  ($wt)"
  [ -z "$open" ]  || echo "$open"  | sed 's/^/    NOT COMMITTED  /'
  [ -z "$saved" ] || echo "$saved" | sed 's/^/    committed      /'
done
