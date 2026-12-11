"""Claude Code usage (local logs) + plan limits (optional, via the Claude Code login)."""

import threading
import time

from .plan import ClaudePlan, statusline_seen
from .usage import ClaudeUsage

SCAN_EVERY = 15  # seconds


def _fmt(n):
    if not n:
        return "0"
    return f"{n / 1e6:.1f} mio." if n >= 1e6 else f"{round(n / 1e3)}k"


class Extension:
    def __init__(self, ctx):
        self.ctx = ctx
        self.usage = ClaudeUsage()
        self.plan = ClaudePlan(lambda: bool(ctx.settings().get("use_login")), ctx.stopped,
                               poll=lambda: ctx.number("login_poll_min", 2) * 60)
        self._summary = {}
        # the latest "Claude is done / waits for you" from scripts/claude-notify.py (a Claude
        # Code hook); the phone vibrates when n goes up
        self._notify = {"n": 0}
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while not self.ctx.stopped.is_set():
            try:
                self.usage.scan()
                self._summary = self.usage.summary()
            except Exception as e:  # keep running even if a log line is odd
                self._summary = {"error": str(e)}
            self.ctx.stopped.wait(self.ctx.number("scan_s", SCAN_EVERY))

    def state(self):
        return {"usage": self._summary, "plan": self.plan.state(), "settings": self.ctx.settings(),
                "notify": self._notify}

    def action(self, name, body):
        if name == "refresh":  # after `phonedeck login`: fetch the plan limits right away
            self.plan.refresh_soon()
            return {}
        if name != "notify":
            raise ValueError(f"ukendt handling: {name}")
        event = (body or {}).get("event")
        if event not in ("done", "waiting"):
            raise ValueError("ukendt hændelse")
        project = str((body or {}).get("project") or "")[:60]
        self._notify = {"n": self._notify["n"] + 1, "event": event, "project": project, "at": time.time()}
        return {}

    def settings_changed(self):
        self.plan.refresh_soon()

    def info(self):
        p = self.plan.state()
        seen = statusline_seen()
        if (p is None or (p.get("error") and not p.get("five_hour"))) and seen:
            plan_status = (f"Statusline kører (sidst kl. {time.strftime('%H:%M', time.localtime(seen))}), "
                           "men Claude Code har ikke sendt plan-grænser endnu. De kommer efter et svar "
                           "og kun med Pro, Max eller Ultra.")
        elif p is None:
            plan_status = ("Ingen plan-tal endnu. Sæt Claude Codes statusline op (se herunder) "
                           "eller slå login til.")
        elif p.get("error"):
            plan_status = "⚠ " + p["error"]
        elif p.get("five_hour"):
            via = ("via statusline" if p.get("source") == "statusline" else "via login")
            at = time.strftime("%H:%M", time.localtime(p["updated"])) if p.get("updated") else "?"
            plan_name = str(p.get("plan") or "").capitalize()
            plan_status = (f"✓ {plan_name + '-plan: ' if plan_name else ''}"
                           f"{round(p['five_hour']['used_pct'])} % brugt i 5-timers vinduet"
                           + (f", {round(p['seven_day']['used_pct'])} % af ugen" if p.get("seven_day") else "")
                           + f" ({via}, kl. {at})")
        else:
            plan_status = "Henter …"
        s = self._summary
        hint = (f"Nu: {_fmt(s.get('block_used'))} · største 5-timers blok de sidste 30 dage: "
                f"{_fmt(s.get('block_max'))}") if s else ""
        return {"plan_status": plan_status, "block_hint": hint}
