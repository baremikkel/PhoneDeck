"""GitHub contribution heat map."""

import threading

from .github import GitHub


class Extension:
    def __init__(self, ctx):
        self.ctx = ctx
        self._start()

    def _start(self):
        self._stop = threading.Event()
        self.github = GitHub(self.ctx.settings().get("user") or None, self._stop,
                             refresh=lambda: self.ctx.number("refresh_min", 30) * 60,
                             repo_opts=self._repo_opts)

    def _repo_opts(self):
        s = self.ctx.settings()
        return ((s.get("token") or "").strip() or None, int(s.get("repo_days") or 90), bool(s.get("show_private")))

    def info(self):
        s = self.ctx.settings()
        repos = (self.github.state() or {}).get("repos") or {}
        if repos.get("error"):
            status = "⚠ " + repos["error"]
        elif "repos" in repos:
            priv = sum(1 for r in repos["repos"] if r["private"])
            status = (f"✓ {len(repos['repos'])} repos med commits de sidste {repos['days']} dage"
                      + (f", heraf {priv} private" if priv else ""))
        else:
            status = "Henter …"
        if s.get("show_private") and not (s.get("token") or "").strip():
            status += " · Private repos kræver et token"
        return {"repo_status": status}

    def state(self):
        if self.ctx.stopped.is_set():
            self._stop.set()
        return self.github.state()

    def settings_changed(self):  # new user name -> start over
        self._stop.set()
        self._start()

    def stop(self):
        self._stop.set()
