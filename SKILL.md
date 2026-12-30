---
name: park
description: Save every open Claude Code session on this Mac, and reopen them later in Ghostty tabs. `/park` saves, `/park restore` reopens, `/park list` shows what is saved.
argument-hint: "[restore | list]"
disable-model-invocation: true
allowed-tools: Bash(python3 -I ~/.claude/skills/park/park.py:*)
---

The argument is: "$ARGUMENTS". Run exactly one command, once:

- empty or `save`: `python3 -I ~/.claude/skills/park/park.py save`
- `restore`: `python3 -I ~/.claude/skills/park/park.py restore`
- `list`: `python3 -I ~/.claude/skills/park/park.py list`

Anything else: say which three forms exist and run nothing.

Then tell the user what the output says, in a few short lines: the session names, and anything marked BUSY, SKIPPED or
FAILED. After a save with a BUSY session, say to let it finish before shutting down. After a
restore, say this tab can be closed if it was only opened to run the command. Do nothing else.
