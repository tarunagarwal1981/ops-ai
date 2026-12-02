# Safe setup checklist (one page)

**Install (5 min)**
- [ ] Copy `.claude/` and `CLAUDE.md` into your repo; `chmod +x .claude/hooks/*.sh`
- [ ] `jq --version` works
- [ ] Swap `pnpm` commands in `settings.json` for your own test and lint commands
- [ ] Fill in `CLAUDE.md`; delete rules that don't apply

**Verify (5 min)**
- [ ] `bash tests/test_hooks.sh` shows 0 failed
- [ ] `/permissions` in Claude Code lists the rules and their source file
- [ ] Ask Claude to edit `.env`: blocked
- [ ] Ask Claude to `git push --force`: blocked
- [ ] Ask Claude to `git push`: prompts you

**Audit (weekly, 2 min)**
- [ ] Open `.claude/bash-audit.jsonl`: anything run that you wouldn't have approved?
- [ ] Anything you clicked "don't ask again" on? Those save to `.claude/settings.local.json`; check it
- [ ] Does your allow list still only hold read-only or safe-to-repeat commands?

**Still on you**
- [ ] Read-only DB role for anything that touches data
- [ ] Protected `main` branch on the remote
- [ ] Secrets in a vault, not in files Claude can read
