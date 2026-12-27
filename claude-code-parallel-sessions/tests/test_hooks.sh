#!/usr/bin/env bash
# Builds a throwaway repo with worktrees and runs every script against it.
# Needs: bash, jq, git. Run: bash tests/test_hooks.sh
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
KIT="$HERE/.."
WORK="$(cd "$(mktemp -d)" && pwd -P)"
trap 'rm -rf "$WORK"' EXIT
H="$WORK/hooks"; cp -r "$KIT/.claude/hooks" "$H"; chmod +x "$H"/*.sh   # as install.sh does
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.com
pass=0; fail=0
ok()  { echo "  PASS  $1"; pass=$((pass+1)); }
bad() { echo "  FAIL  $1"; fail=$((fail+1)); }
has() { if grep -qF -- "$3" <<<"$2"; then ok "$1"; else bad "$1"; echo "$2"; fi; }
hasnt() { if grep -qF -- "$3" <<<"$2"; then bad "$1"; echo "$2"; else ok "$1"; fi; }
empty() { if [ -z "$2" ]; then ok "$1"; else bad "$1"; echo "$2"; fi; }

# A shop repo: an uncommitted fix, a committed feature and a squash-merged branch.
R="$WORK/shop"; W="$R/.claude/worktrees"
git init -q --bare -b main "$WORK/remote"
git init -q -b main "$R"; cd "$R" || exit 1
git remote add origin "$WORK/remote"
mkdir -p src tests
echo cart > src/cart.ts; echo pay > src/pay.ts; echo t > tests/cart.test.ts
echo ".claude/worktrees/" > .gitignore
git add -A; git commit -qm init; git push -q origin main 2>/dev/null; git fetch -q origin
git remote set-head origin --auto >/dev/null

git worktree add -q "$W/fix-cart-total" -b fix/cart-total
echo fix >> "$W/fix-cart-total/src/cart.ts"; echo new > "$W/fix-cart-total/tests/rounding.test.ts"
git worktree add -q "$W/add-gift-cards" -b feat/gift-cards
echo gift >> "$W/add-gift-cards/src/pay.ts"; git -C "$W/add-gift-cards" commit -qam gift
git worktree add -q "$W/old-job" -b fix/old
echo old > "$W/old-job/src/old.ts"; git -C "$W/old-job" add -A; git -C "$W/old-job" commit -qm old
echo old > src/old.ts; git add -A; git commit -qm "old, squashed"; git push -q origin main 2>/dev/null; git fetch -q origin
git worktree add -q "$W/cart-bug" -b fix/cart-bug
cd "$W/cart-bug" || exit 1

echo "1. wip.sh"
out=$("$H/wip.sh")
has   "lists an uncommitted fix"             "$out" "NOT COMMITTED  src/cart.ts"
has   "lists a brand new file"               "$out" "NOT COMMITTED  tests/rounding.test.ts"
has   "lists committed work not on main"     "$out" "committed      src/pay.ts"
hasnt "leaves out a squash-merged branch"    "$out" "fix/old"
hasnt "leaves out the worktree you're in"    "$out" "cart-bug"
out=$("$H/wip.sh" src/cart.ts)
has   "one file: shows who is changing it"   "$out" "fix/cart-total"
hasnt "one file: leaves out the rest"        "$out" "gift-cards"
empty "a file nobody is changing: silent"    "$("$H/wip.sh" src/old.ts)"

f=$(printf 'src/caf\303\251.ts')
echo accent > "$W/add-gift-cards/$f"; git -C "$W/add-gift-cards" add -A; git -C "$W/add-gift-cards" commit -qm accent
has   "committed file with an accent"        "$("$H/wip.sh")" "committed      $f"

echo "2. wip-start.sh (SessionStart)"
start() { jq -nc --arg c "$1" '{cwd:$c,hook_event_name:"SessionStart",source:"startup"}' | "$H/wip-start.sh"; }
out=$(start "$PWD")
has   "shows the list to a new session"      "$out" "NOT COMMITTED  src/cart.ts"
has   "tells it to stop on overlap"          "$out" "stop and tell me"

echo "3. wip-guard.sh (PreToolUse, Edit and Write)"
guard() { jq -nc --arg c "$PWD" --arg f "$1" \
  '{cwd:$c,hook_event_name:"PreToolUse",tool_name:"Edit",tool_input:{file_path:$f}}' | "$H/wip-guard.sh"; }
out=$(guard "$PWD/src/cart.ts")
has   "asks before a clash"      "$(jq -r .hookSpecificOutput.permissionDecision <<<"$out")" "ask"
has   "names the other worktree" "$(jq -r .hookSpecificOutput.permissionDecisionReason <<<"$out")" "fix/cart-total"
empty "a free file: silent"                  "$(guard "$PWD/src/old.ts")"
empty "a file outside the repo: silent"      "$(guard /etc/hosts)"
mkdir -p "src/[id]" src/i; echo p > "src/[id]/page.ts"; echo i > src/i/page.ts; git add -A; git commit -qm pages
mkdir -p "$W/add-gift-cards/src/[id]"; echo theirs > "$W/add-gift-cards/src/[id]/page.ts"
git reset -q --hard HEAD~1; mkdir -p src/i; echo mine > src/i/page.ts
has   "brackets in a path are not a pattern" "$(guard "$PWD/src/[id]/page.ts" | jq -r .hookSpecificOutput.permissionDecision)" "ask"
rm -r src/i
echo mine >> src/cart.ts
empty "after your first yes: silent"         "$(guard "$PWD/src/cart.ts")"
git commit -qam mine
empty "after your own commit: silent"        "$(guard "$PWD/src/cart.ts")"

echo "4. install.sh"
git clone -q "$WORK/remote" "$WORK/fresh"; mkdir -p "$WORK/fresh/.claude"
echo '{"permissions":{"deny":["Read(./.env)"]},"hooks":{"PreToolUse":[{"matcher":"Bash","hooks":[{"type":"command","command":"mine.sh"}]}]}}' > "$WORK/fresh/.claude/settings.json"
if bash "$KIT/install.sh" "$WORK/fresh" >/dev/null; then ok "installs cleanly"; else bad "installs cleanly"; fi
S="$WORK/fresh/.claude/settings.json"
has   "keeps your permissions"  "$(jq -c .permissions "$S")" "Read(./.env)"
has   "keeps your hooks"        "$(jq -r '.hooks.PreToolUse[0].hooks[0].command' "$S")" "mine.sh"
has   "adds the guard after them" "$(jq -r '.hooks.PreToolUse[1].hooks[0].command' "$S")" "wip-guard.sh"
has   "adds the start list"     "$(jq -r '.hooks.SessionStart[0].hooks[0].command' "$S")" "wip-start.sh"
bash "$KIT/install.sh" "$WORK/fresh" >/dev/null
has   "a second run adds nothing" "$(jq '.hooks.PreToolUse | length' "$S")" "2"
git init -q "$WORK/noremote"
if bash "$KIT/install.sh" "$WORK/noremote" >/dev/null 2>&1; then bad "no remote: stops"; else ok "no remote: stops"; fi
empty "no remote: changes nothing" "$(ls -A "$WORK/noremote" | grep -v '^.git$')"

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
