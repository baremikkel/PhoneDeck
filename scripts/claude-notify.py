#!/usr/bin/env python3
"""Claude Code hook: tells PhoneDeck that Claude is done (Stop) or waits for you
(Notification), so the phone can vibrate.

Claude Code runs this with a JSON object on stdin. Only the event name and the name of
the project folder are passed on – to PhoneDeck on this computer, nothing else. It never
prints anything and never fails, so it can't get in Claude Code's way.

Install (Windows and Linux):  python scripts/install-claude-hooks.py
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EVENTS = {"Stop": "done", "Notification": "waiting"}


def port() -> int:
    try:
        from phonedeck.actions import load_config
        return int(load_config().get("server", {}).get("port", 8765))
    except Exception:
        return 8765


def main() -> None:
    try:
        data = json.loads(sys.stdin.buffer.read() or b"{}")
    except ValueError:
        data = {}
    event = EVENTS.get(data.get("hook_event_name", ""))
    if not event:
        return
    body = {"event": event, "project": os.path.basename(str(data.get("cwd") or "").rstrip("/\\"))}
    req = urllib.request.Request(
        f"http://127.0.0.1:{port()}/api/ext/claude-code/action/notify",
        data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "X-PhoneDeck": "1"})
    try:
        urllib.request.urlopen(req, timeout=2).close()
    except Exception:
        pass  # PhoneDeck isn't running – nothing to do


if __name__ == "__main__":
    main()
