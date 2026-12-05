#!/usr/bin/env python3
"""Adds PhoneDeck's hooks to Claude Code (~/.claude/settings.json), so the phone can
vibrate when Claude is done or waits for you. Works on Windows and Linux.

    py scripts/install-claude-hooks.py            (Windows)
    python3 scripts/install-claude-hooks.py       (Linux)
    ... --remove                                  take them out again

Respects CLAUDE_CONFIG_DIR. Other settings and your own hooks are kept as they are.
Choose whether the phone vibrates under Indstillinger → Claude Code.
"""

from __future__ import annotations

import json
import os
import sys

MARKER = "claude-notify.py"
EVENTS = ("Stop", "Notification")


def settings_path() -> str:
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    return os.path.join(base, "settings.json")


def command() -> str:
    exe = sys.executable
    if os.path.basename(exe).lower() == "pythonw.exe":  # the hook reads Claude Code's JSON from stdin
        exe = os.path.join(os.path.dirname(exe), "python.exe")
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), MARKER)
    q = lambda p: '"' + p.replace("\\", "/") + '"'
    return f"{q(exe)} {q(script)}"


def ours(group) -> bool:
    return isinstance(group, dict) and any(MARKER in str(h.get("command", "")) for h in group.get("hooks", []) if isinstance(h, dict))


def main() -> int:
    remove = "--remove" in sys.argv
    path = settings_path()
    try:
        with open(path, encoding="utf-8") as f:
            settings = json.load(f)
    except FileNotFoundError:
        settings = {}
    except ValueError as e:
        print(f"Kunne ikke læse {path}: {e}\nRet filen først – den er ikke ændret.")
        return 1

    hooks = settings.setdefault("hooks", {})
    for event in EVENTS:
        groups = [g for g in hooks.get(event, []) if not ours(g)]  # never twice, never someone else's
        if not remove:
            groups.append({"hooks": [{"type": "command", "command": command(), "timeout": 5}]})
        if groups:
            hooks[event] = groups
        else:
            hooks.pop(event, None)
    if not hooks:
        settings.pop("hooks")

    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)
    print(f"{'Fjernet fra' if remove else 'Sat op i'} {path}")
    if not remove:
        print("Telefonen vibrerer, når Claude er færdig eller venter på dig (slå til/fra under Indstillinger → Claude Code).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
