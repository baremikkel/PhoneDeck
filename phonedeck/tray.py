"""PhoneDeck's icon in the top bar (Ubuntu/GNOME with AppIndicator, KDE, Xfce …).

Started by the server as its own little process, so a problem here never takes the
dashboard down. It quits by itself when the server stops.

    python3 -m phonedeck.tray --port 8765 --parent <pid>

The icon is white while a phone shows the dashboard and grey otherwise. The menu opens
the dashboard, editor and settings, connects the phone, and restarts or stops PhoneDeck.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
try:
    gi.require_version("AyatanaAppIndicator3", "0.1")
    from gi.repository import AyatanaAppIndicator3 as AppIndicator
except (ValueError, ImportError):
    gi.require_version("AppIndicator3", "0.1")
    from gi.repository import AppIndicator3 as AppIndicator
from gi.repository import GLib, Gtk  # noqa: E402

ICONS = Path(__file__).resolve().parent / "icons"
REPO = Path(__file__).resolve().parent.parent


def _spawn(*args: str) -> None:
    subprocess.Popen(args, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _has_service() -> bool:
    return subprocess.run(["systemctl", "--user", "cat", "phonedeck"], capture_output=True).returncode == 0


class Tray:
    def __init__(self, port: int, parent: int | None):
        self.port = port
        self.parent = parent
        self.url = f"http://localhost:{port}"
        self.ind = AppIndicator.Indicator.new("phonedeck", str(ICONS / "phonedeck-tray-idle.svg"),
                                              AppIndicator.IndicatorCategory.APPLICATION_STATUS)
        self.ind.set_status(AppIndicator.IndicatorStatus.ACTIVE)
        self.ind.set_title("PhoneDeck")

        menu = Gtk.Menu()
        self.status = Gtk.MenuItem(label="PhoneDeck kører")
        self.status.set_sensitive(False)
        menu.append(self.status)
        menu.append(Gtk.SeparatorMenuItem())
        for label, fn in (("Forbind telefonen", self.connect_phone),
                          ("Åbn dashboardet", lambda *_: _spawn("xdg-open", self.url)),
                          ("Editor", lambda *_: _spawn("xdg-open", self.url + "/editor")),
                          ("Indstillinger", lambda *_: _spawn("xdg-open", self.url + "/settings"))):
            item = Gtk.MenuItem(label=label)
            item.connect("activate", fn)
            menu.append(item)
        menu.append(Gtk.SeparatorMenuItem())
        self.service = _has_service()
        if self.service:
            for label, verb in (("Genstart PhoneDeck", "restart"), ("Stop PhoneDeck", "stop")):
                item = Gtk.MenuItem(label=label)
                item.connect("activate", lambda _i, v=verb: _spawn("systemctl", "--user", v, "phonedeck"))
                menu.append(item)
        else:
            item = Gtk.MenuItem(label="Stop PhoneDeck")
            item.connect("activate", lambda *_: os.kill(self.parent, 15) if self.parent else None)
            menu.append(item)
        menu.show_all()
        self.ind.set_menu(menu)

        self.tick()
        GLib.timeout_add_seconds(3, self.tick)

    def connect_phone(self, *_):
        script = REPO / "scripts" / "phone-connect.sh"
        # in the background and with a time limit: adb waits forever when no phone is plugged in
        _spawn("timeout", "20", str(script)) if shutil.which("timeout") else _spawn(str(script))
        self.status.set_label("Forbinder telefonen …")

    def tick(self) -> bool:
        if self.parent and not _alive(self.parent):
            Gtk.main_quit()
            return False
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{self.port}/api/status", headers={"X-PhoneDeck": "1"})
            with urllib.request.urlopen(req, timeout=2) as r:
                viewers = json.load(r).get("viewers", 0)
            text = ("Telefonen viser dashboardet" if viewers == 1 else f"{viewers} skærme viser dashboardet") if viewers \
                else "PhoneDeck kører – ingen telefon forbundet"
        except (OSError, ValueError):
            viewers, text = 0, "PhoneDeck svarer ikke"
        self.status.set_label(text)
        self.ind.set_icon_full(str(ICONS / ("phonedeck-tray.svg" if viewers else "phonedeck-tray-idle.svg")), text)
        return True


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def main() -> None:
    p = argparse.ArgumentParser(prog="phonedeck.tray")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--parent", type=int, default=None, help="quit when this process (the server) is gone")
    args = p.parse_args()
    Tray(args.port, args.parent)
    Gtk.main()


if __name__ == "__main__":
    sys.exit(main())
