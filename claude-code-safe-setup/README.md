# Claude Code Safe Setup Kit

A `.claude/` folder you can copy into a repo in five minutes. It stops Claude Code
from doing the expensive things (force-push, `rm -rf`, editing `.env`, writing a
secret into a file) without making you click "allow" on every `git status`.

Free, MIT licensed. Built from three posts on Level Up Coding:
- *How to Stop Claude Code Permission Prompts Without Auto-Approving Everything*
- *5 Claude Code Hooks Worth Adding Today*
- *How to Review Claude Code's Work With a Subagent*

Source and updates: https://github.com/tarunagarwal1981/ops-ai

## What's inside

```
claude-code-safe-setup/
├── CLAUDE.md                    project memory template (fill in the <placeholders>)
├── CHECKLIST.md                 one page: install, verify, what this can't catch
├── .claude/
│   ├── settings.json            three permission tiers + five hooks wired up
│   ├── agents/code-reviewer.md  read-only reviewer subagent (Read, Grep, Glob only)
│   └── hooks/
│       ├── block-dangerous.sh   Bash: blocks rm -rf /, force push, reset --hard, DROP TABLE, curl | sh
│       ├── secret-scan.sh       Edit/Write: blocks text that looks like an API key or private key
│       ├── block-env.sh         Edit/Write: refuses edits to .env files
│       ├── format.sh            after Edit/Write: formats the file (ruff / prettier if installed)
│       ├── audit-bash.sh        logs every Bash command to .claude/bash-audit.jsonl
│       ├── stop-run-tests.sh    optional: runs your tests when Claude says "done"
│       ├── notify.sh            optional: desktop alert when Claude is waiting on you
│       └── session-context.sh   optional: branch, recent commits, uncommitted files at session start
└── tests/test_hooks.sh          pipes sample JSON into every hook (60 checks)
```

The last three hooks are included but **not wired in** by default. Each one changes
how a session behaves, so you turn them on yourself (see "Optional hooks").

## Install

```bash
cp -r claude-code-safe-setup/.claude  your-repo/
cp    claude-code-safe-setup/CLAUDE.md your-repo/     # or run /init and merge
chmod +x your-repo/.claude/hooks/*.sh
```

Needs `bash`, `jq` and `git`. Already have a `.claude/settings.json`? Merge the
`permissions` and `hooks` blocks by hand instead of overwriting yours.

Then edit before you rely on it:
- `settings.json`: the allow list assumes `pnpm`. Swap in your own test and lint commands.
- `CLAUDE.md`: replace every `<placeholder>`, delete rules that don't apply.
- `Edit(**/migrations/**)` in the deny list: change the path or remove it.

## The three tiers

| Tier | What's in it | Why |
|---|---|---|
| **allow** | `git status`, `git diff`, `git log`, `pnpm test`, `pnpm lint` | Read-only or safe to repeat. No prompt. |
| **ask** | `git push`, `pnpm install`, `pnpm publish` | Worth a second look every time. |
| **deny** | `rm -rf`, `git reset --hard`, `git clean`, reading `.env`, editing migrations | Never, even if you click through a prompt by habit. |

Rules are checked deny, then ask, then allow, and the first match wins. A bare
command needs its own rule: `Bash(git diff)` and `Bash(git diff *)` are two rules.

## Check it works

```bash
bash tests/test_hooks.sh        # expect: 60 passed, 0 failed
```

Then, inside Claude Code:
- `/permissions` lists every rule and which file it came from
- Ask Claude to edit `.env`: it should be blocked with a message
- Ask Claude to run `git push --force`: it should be blocked, not prompted

## Optional hooks

Add any of these to `settings.json` under `hooks`. The tests already cover them.

```json
"Stop": [{ "hooks": [{ "type": "command",
  "command": "HOOK_TEST_CMD=\"pnpm test\" \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/stop-run-tests.sh",
  "timeout": 300 }] }],
"Notification": [{ "matcher": "permission_prompt|idle_prompt", "hooks": [{ "type": "command",
  "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/notify.sh" }] }],
"SessionStart": [{ "matcher": "startup|clear|compact", "hooks": [{ "type": "command",
  "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session-context.sh" }] }]
```

## What this does not catch

Be honest about the limits before you trust it:
- Permission rules and `block-dangerous.sh` read the **command text**. A command hidden
  inside a script file, or a pattern the regex doesn't know, gets through.
- Hooks that block a tool don't stop the same change made another way (for example
  editing a file through `echo >> file` in Bash). The deny rules help, but not fully.
- Database access, branch protection and cloud permissions need real locks on the
  server side: a read-only database role, protected branches, scoped credentials.

A hook is a seatbelt, not a vault.

## Rule of thumb

Annoying if it's broken? Write it in `CLAUDE.md`. Expensive if it's broken? Make it a
hook or a deny rule. Instructions can slip on a long task; hooks and permissions are
enforced by Claude Code itself, not by the model.

MIT License. Use it, change it, ship it.
