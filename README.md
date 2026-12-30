# park

A [Claude Code](https://code.claude.com/docs) skill that saves every Claude Code session open on your Mac, and reopens
them in [Ghostty](https://ghostty.org) tabs after a restart.

| Command | What it does |
|---|---|
| `/park` | Saves the open sessions |
| `/park restore` | Reopens each one in its own tab, in its folder, with its conversation |
| `/park list` | Shows what is saved |

## Install

```bash
git clone git@github.com:aryasheikhi/claude-park.git ~/.claude/skills/park
```

It needs macOS, Python 3 and a Ghostty version with AppleScript support (tested with 1.4.0). macOS may ask once to
allow controlling Ghostty.

## Good to know

- It saves only when you run `/park`, so run it last. The save before it is kept in
  `~/.claude/parked-sessions.previous.json`.
- Sessions that are already open are skipped on restore.
- Only conversations come back: running commands, other tabs and launch options such as `--add-dir` do not.
- It reads the list of open sessions in `~/.claude/sessions`, which is internal to Claude Code and can change.
