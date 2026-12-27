# Claude Code Parallel Sessions

Git worktrees stop your Claude Code sessions overwriting each other. They don't stop
two sessions fixing the same bug. This folder does two things about that:

- **Every new session starts with a list** of what your other worktrees are changing
  that isn't on `main` yet, committed or not.
- **Claude Code asks you first** before it edits a file another worktree is already
  changing.

```
feat/gift-cards  (/code/shop/.claude/worktrees/add-gift-cards)
    committed      src/pay.ts
fix/cart-total  (/code/shop/.claude/worktrees/fix-cart-total)
    NOT COMMITTED  src/cart.ts
    NOT COMMITTED  tests/rounding.test.ts
```

## Install

```bash
git clone https://github.com/tarunagarwal1981/ops-ai
bash ops-ai/claude-code-parallel-sessions/install.sh /path/to/your-repo
```

Then commit `.claude/` and start a new session. If you already have a
`.claude/settings.json`, the installer adds two hooks after yours, keeps everything
else and leaves a backup beside it. Needs `bash`, `jq`, `git` and a remote called
`origin`. Claude Code only runs a project's hooks once you've trusted the folder.

**Only want the list?** Copy [`wip.sh`](.claude/hooks/wip.sh) and run `bash wip.sh` in
your repo. It works without the hooks, and without Claude Code. If it complains about
`refs/remotes/origin/HEAD`, run `git remote set-head origin --auto` once.

## What's inside

```
claude-code-parallel-sessions/
├── install.sh              adds the scripts and hooks to your repo
├── CLAUDE.md               three lines to paste into yours: commit to a branch, open a draft PR, never merge
├── pm-prompt.md            a prompt for one "PM" session per project (optional, needs the GitHub CLI)
├── .claude/
│   ├── settings.json       the two hooks, wired up
│   └── hooks/
│       ├── wip.sh          the list: whole repo, or one file or folder
│       ├── wip-start.sh    SessionStart: shows the list to a new session
│       └── wip-guard.sh    PreToolUse on Edit and Write: asks before a clash
└── tests/test_hooks.sh     builds a throwaway repo and runs everything (26 checks)
```

## Check it works

```bash
bash ops-ai/claude-code-parallel-sessions/tests/test_hooks.sh    # expect: 26 passed, 0 failed
```

Then, in your repo:
1. Leave an uncommitted edit to one file in worktree A.
2. Start a new session in worktree B. It should know about A's change.
3. Ask it to edit the same file. You should get a question that names worktree A.

## Good habits that make it work better

- Name the worktree after the job: `claude --worktree fix-cart-total`.
- Remove a worktree once its work is on `main`, or it can stay on the list.
- Paste [`CLAUDE.md`](CLAUDE.md) into yours, so a finished fix is never left uncommitted.

## What this does not catch

- Two sessions that start in the same minute. Neither has changed a file yet.
- The same bug fixed in different files. The scripts compare paths, not ideas.
- Edits made through a shell command. The guard only watches the Edit and Write tools.
- Work on another machine. The list only sees worktrees on this one. If that work is in a
  draft pull request, `gh pr list` shows it.

The scripts read your repo and run `git fetch` when a session starts. They don't change
your files.

MIT License. Use it, change it, ship it.
