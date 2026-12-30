"""Saves the open Claude Code sessions of this Mac and reopens them in Ghostty tabs."""

import datetime
import json
import os
import pathlib
import subprocess
import sys

CLAUDE_DIR = pathlib.Path.home() / ".claude"
PARKED_FILE = pathlib.Path(os.environ.get("PARK_FILE", CLAUDE_DIR / "parked-sessions.json"))

OPEN_TAB_SCRIPT = """
on run argv
  tell application "Ghostty"
    set tabConfig to new surface configuration
    set initial working directory of tabConfig to item 1 of argv
    set initial input of tabConfig to (item 2 of argv) & linefeed
    if (count of windows) is 0 then
      new window with configuration tabConfig
    else
      new tab in front window with configuration tabConfig
    end if
  end tell
end run
"""


def is_claude_running(pid: int) -> bool:
    """Checks the command too, as another program can have the same PID after a restart."""
    result = subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True)
    return "claude" in result.stdout


def open_sessions() -> list[dict]:
    sessions = []
    for path in (CLAUDE_DIR / "sessions").glob("*.json"):
        try:
            session = json.loads(path.read_text())
            if session.get("kind") == "interactive" and is_claude_running(session["pid"]):
                sessions.append(session)
        except (OSError, ValueError, KeyError):
            print(f"SKIPPED unreadable session file {path.name}")
    return sorted(sessions, key=lambda session: session.get("startedAt", 0))


def has_conversation(session_id: str) -> bool:
    return any((CLAUDE_DIR / "projects").glob(f"*/{session_id}.jsonl"))


def read_parked() -> dict:
    if not PARKED_FILE.exists():
        sys.exit("Nothing is saved yet. Run /park first.")
    return json.loads(PARKED_FILE.read_text())


def save() -> None:
    parked = []
    for session in open_sessions():
        name = session.get("name") or session["sessionId"]
        if not has_conversation(session["sessionId"]):
            print(f"SKIPPED {name}: it has no messages yet")
            continue
        # The session that runs this command is always busy with it.
        is_busy = session.get("status") == "busy" and session["sessionId"] != os.environ.get("CLAUDE_CODE_SESSION_ID")
        parked.append({"id": session["sessionId"], "name": name, "cwd": session["cwd"]})
        print(f"saved {name} ({session['cwd']}){' BUSY' if is_busy else ''}")
    if not parked:
        sys.exit("FAILED: no open session found, the earlier save is unchanged")
    if PARKED_FILE.exists():
        PARKED_FILE.replace(PARKED_FILE.with_suffix(".previous.json"))
    saved_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    PARKED_FILE.write_text(json.dumps({"saved_at": saved_at, "sessions": parked}, ensure_ascii=False, indent=2))
    print(f"{len(parked)} saved at {saved_at}")


def restore() -> None:
    parked = read_parked()
    print(f"restoring the save of {parked['saved_at']}")
    already_open = {session["sessionId"] for session in open_sessions()}
    failed = False
    for session in parked["sessions"]:
        if session["id"] in already_open:
            print(f"SKIPPED {session['name']}: already open")
            continue
        if not has_conversation(session["id"]):
            print(f"FAILED {session['name']}: its conversation is no longer on this Mac")
            failed = True
            continue
        cwd = session["cwd"]
        if not os.path.isdir(cwd):
            print(f"{session['name']}: {cwd} is gone, opening it in the home folder")
            cwd = str(pathlib.Path.home())
        result = subprocess.run(
            ["osascript", "-e", OPEN_TAB_SCRIPT, cwd, f"claude --resume {session['id']}"],
            capture_output=True,
            text=True,
        )
        if result.returncode:
            print(f"FAILED {session['name']}: {result.stderr.strip()}")
            failed = True
        else:
            print(f"opened {session['name']}")
    if failed:
        sys.exit(1)


def show() -> None:
    parked = read_parked()
    print(f"saved at {parked['saved_at']}")
    for session in parked["sessions"]:
        print(f"{session['name']} ({session['cwd']})")


COMMANDS = {"save": save, "restore": restore, "list": show}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit("usage: park.py save|restore|list")
    COMMANDS[sys.argv[1]]()
