"""Batterier: battery levels of connected devices from UPower, plus wireless mice Linux
doesn't report itself (ROG) – read every 30 s."""

from __future__ import annotations

import threading

from . import rog
from .upower import read


class Extension:
    def __init__(self, ctx):
        self.ctx = ctx
        self.devices: list[dict] = []
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while not self.ctx.stopped.is_set():
            devices = read()
            try:
                devices += rog.read()
            except Exception as e:  # never lose the UPower list over one odd mouse
                print(f"[phonedeck] battery: ROG-mus: {e}")
            devices.sort(key=lambda d: (d["kind"] == "Batteri", d["percent"]))
            self.devices = devices
            self.ctx.stopped.wait(self.ctx.number("poll_s", 30))

    def state(self):
        return {"devices": self.devices, "warn": int(self.ctx.settings().get("warn") or 20)}
