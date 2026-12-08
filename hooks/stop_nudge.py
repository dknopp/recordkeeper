#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Stop hook: ask the agent to write a work log after a stretch of real work.

Reads the hook JSON on stdin, counts file edits in the session transcript since
the last work log write (or the last nudge), and when that count reaches
`nudgeAfterEdits` it either blocks the stop with an instruction to write a work
log (`nudge: "block"`) or shows the user a reminder (`nudge: "remind"`).

Fail-open: any error exits 0 with no output, so the hook never disrupts a session.
Standard library only.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
WRITE_SUFFIXES = ("bm_write", "bm_edit")
DEFAULTS = {
    "nudge": "block",
    "nudgeAfterEdits": 5,
    "worklogFolder": "worklogs",
}

BLOCK_REASON = (
    "recordkeeper: this session has made {edits} file edits since the last work log. "
    "Before finishing, append a short entry to today's work log with the recordkeeper "
    "`worklog` skill (/recordkeeper:worklog): what was done, decisions, blockers, and the "
    "next action. If the work so far is trivial or already logged, reply with one line "
    "saying no log is needed and stop."
)
REMIND_MESSAGE = (
    "recordkeeper: {edits} file edits since the last work log. "
    "Run /recordkeeper:worklog to record this work."
)


def home() -> Path:
    return Path(os.environ.get("RECORDKEEPER_HOME") or Path.home() / ".recordkeeper")


def repo_root(cwd: str) -> Path:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=cwd or None,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    except Exception:
        pass
    return Path(cwd or os.getcwd())


def load_config(cwd: str) -> dict:
    config = dict(DEFAULTS)
    for path in (home() / "config.json", repo_root(cwd) / ".recordkeeper.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                config.update(data)
        except Exception:
            continue
    return config


def tool_uses(transcript_path: str):
    """Yield (name, input) for every tool call in a Claude Code transcript, in order."""
    with open(transcript_path, encoding="utf-8") as f:
        for line in f:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("type") != "assistant":
                continue
            content = (entry.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    yield block.get("name") or "", block.get("input") or {}


def is_worklog_write(name: str, tool_input: dict, worklog_folder: str) -> bool:
    if not name.endswith(WRITE_SUFFIXES):
        return False
    if tool_input.get("note_type") == "worklog":
        return True
    target = f"{tool_input.get('identifier') or ''} {tool_input.get('directory') or ''}"
    return bool(re.search(rf"(^|[\s/]){re.escape(worklog_folder)}/", target.replace("\\", "/")))


def count_edits(transcript_path: str, worklog_folder: str) -> tuple[int, int]:
    """Return (total edits, edits made before the most recent work log write)."""
    total = 0
    at_last_log = 0
    for name, tool_input in tool_uses(transcript_path):
        if name in EDIT_TOOLS:
            total += 1
        elif is_worklog_write(name, tool_input, worklog_folder):
            at_last_log = total
    return total, at_last_log


def state_file(session_id: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", session_id) or "unknown"
    return home() / "state" / f"{safe}.json"


def decide(hook: dict) -> dict | None:
    """Return the hook's JSON output, or None to let the agent stop normally."""
    if hook.get("stop_hook_active"):
        return None
    config = load_config(hook.get("cwd") or "")
    mode = str(config.get("nudge", "block")).lower()
    if mode not in ("block", "remind"):
        return None
    try:
        threshold = max(1, int(config.get("nudgeAfterEdits", 5)))
    except (TypeError, ValueError):
        threshold = 5

    transcript = hook.get("transcript_path")
    if not transcript or not Path(transcript).is_file():
        return None
    total, at_last_log = count_edits(transcript, str(config.get("worklogFolder") or "worklogs"))

    state_path = state_file(str(hook.get("session_id") or ""))
    try:
        at_last_nudge = int(json.loads(state_path.read_text(encoding="utf-8")).get("edits", 0))
    except Exception:
        at_last_nudge = 0

    since = total - max(at_last_log, at_last_nudge)
    if since < threshold:
        return None

    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps({"edits": total}), encoding="utf-8")

    if mode == "block":
        return {"decision": "block", "reason": BLOCK_REASON.format(edits=since)}
    return {"systemMessage": REMIND_MESSAGE.format(edits=since)}


def main() -> None:
    hook = json.loads(sys.stdin.read() or "{}")
    result = decide(hook)
    if result:
        print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except BaseException:  # noqa: BLE001 - fail open, never disrupt the session
        pass
    sys.exit(0)
