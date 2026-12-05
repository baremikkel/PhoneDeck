"""Keep `adb reverse` in place, so the phone reaches the server over USB on its own.

The port forwarding disappears when the cable is unplugged, the PC restarts or the adb
daemon stops. A background thread checks every few seconds and sets it up again for each
connected phone (with USB debugging allowed). Without adb installed it does nothing.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import threading

POLL = 3.0  # seconds between checks
# under pythonw (Windows autostart) each adb call would flash a console window
_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0


def _adb(adb: str, *args: str) -> str:
    try:
        r = subprocess.run([adb, *args], capture_output=True, text=True, timeout=10,
                           creationflags=_FLAGS)
        return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _devices(adb: str) -> list[str]:
    """Serials of phones that are connected and have allowed USB debugging."""
    out = []
    for line in _adb(adb, "devices").splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            out.append(parts[0])
    return out


def _watch(adb: str, port: int, stop: threading.Event) -> None:
    rule = f"tcp:{port}"
    while not stop.wait(POLL):
        for serial in _devices(adb):
            if rule in _adb(adb, "-s", serial, "reverse", "--list"):
                continue
            _adb(adb, "-s", serial, "reverse", rule, rule)
            ok = rule in _adb(adb, "-s", serial, "reverse", "--list")
            print(f"[phonedeck] adb reverse {rule} på {serial}: {'ok' if ok else 'fejlede'}")


def start(port: int) -> threading.Event | None:
    """Start the watcher. Returns an event that stops it, or None when adb is missing."""
    adb = shutil.which("adb")
    if not adb:
        return None
    stop = threading.Event()
    threading.Thread(target=_watch, args=(adb, port, stop), daemon=True, name="adb-reverse").start()
    print(f"[phonedeck] holder adb reverse tcp:{port} oppe, når telefonen er tilsluttet")
    return stop
