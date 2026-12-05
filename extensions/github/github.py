"""GitHub contribution calendar (the green heat map) for one user.

Reads the public calendar at ``github.com/users/<user>/contributions`` – no
token needed. Private contributions are included only if "Private
contributions" is switched on in the GitHub profile settings.

The repositories you committed to come from GitHub's commit search
(``author:<user>``). Without a token only public repositories are found; with
your own token (sent only to api.github.com) private ones you can read too.
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta

REFRESH = 30 * 60  # seconds

_CELL = re.compile(r'data-date="(\d{4}-\d{2}-\d{2})"\s+id="([^"]+)"[^>]*?data-level="(\d)"')
_TIP = re.compile(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>')
_COUNT = re.compile(r"^(\d[\d,]*) contribution")


def fetch(user: str) -> list[dict]:
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                                 headers={"User-Agent": "PhoneDeck"})
    with urllib.request.urlopen(req, timeout=15) as r:
        html = r.read().decode("utf-8", "replace")
    counts = {}
    for cell_id, text in _TIP.findall(html):
        m = _COUNT.match(text.strip())
        counts[cell_id] = int(m.group(1).replace(",", "")) if m else 0
    days = [{"date": d, "count": counts.get(cid, 0), "level": int(lvl)}
            for d, cid, lvl in _CELL.findall(html)]
    days.sort(key=lambda x: x["date"])
    return days


def fetch_repos(user: str, token: str | None, days: int, include_private: bool) -> dict:
    """Commits per repository in the last `days` days, newest first.
    {"repos": [{"name", "private", "commits", "last"}], "commits": n, "days": days}"""
    since = (date.today() - timedelta(days=days - 1)).isoformat()
    q = urllib.parse.quote(f"author:{user} author-date:>={since}", safe=":>=")
    headers = {"User-Agent": "PhoneDeck", "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    repos: dict[str, dict] = {}
    total = 0
    for page in range(1, 11):  # the search API stops at 1000 results
        req = urllib.request.Request(
            f"https://api.github.com/search/commits?q={q}&sort=author-date&order=desc&per_page=100&page={page}",
            headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.load(r)
        items = data.get("items") or []
        for it in items:
            repo = it.get("repository") or {}
            private = bool(repo.get("private"))
            if private and not include_private:
                continue
            name = repo.get("full_name") or "?"
            when = ((it.get("commit") or {}).get("author") or {}).get("date") or ""
            entry = repos.setdefault(name, {"name": name, "private": private, "commits": 0, "last": when})
            entry["commits"] += 1
            entry["last"] = max(entry["last"], when)
            total += 1
        if len(items) < 100 or page * 100 >= min(1000, data.get("total_count", 0)):
            break
        time.sleep(1)  # unauthenticated search allows 10 requests a minute
    return {"repos": sorted(repos.values(), key=lambda x: x["last"], reverse=True),
            "commits": total, "days": days}


def streak(days: list[dict]) -> int:
    """Consecutive days with contributions, ending today (or yesterday)."""
    n = 0
    today = date.today().isoformat()
    for i, d in enumerate(reversed(days)):
        if d["count"] > 0:
            n += 1
        elif i == 0 and d["date"] == today:
            continue  # nothing yet today doesn't break the streak
        else:
            break
    return n


class GitHub:
    def __init__(self, user: str | None, stopped=None, refresh=lambda: REFRESH, repo_opts=lambda: (None, 90, False)):
        self.stopped = stopped or threading.Event()
        self.refresh = refresh  # callable -> seconds between fetches
        self.repo_opts = repo_opts  # callable -> (token or None, days, include private)
        self.user = user
        self.data: dict | None = None if user else {"error": "Sæt dit GitHub-brugernavn under Indstillinger"}
        self._lock = threading.Lock()
        if user:
            threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self) -> None:
        while not self.stopped.is_set():
            try:
                days = fetch(self.user)
                data = {
                    "user": self.user,
                    "days": days,
                    "total": sum(d["count"] for d in days),
                    "today": days[-1]["count"] if days else 0,
                    "streak": streak(days),
                    "best": max((d["count"] for d in days), default=0),
                    "updated": time.time(),
                }
                token, days_back, private = self.repo_opts()
                try:
                    data["repos"] = fetch_repos(self.user, token, days_back, bool(private and token))
                except Exception as e:  # the heat map still works without the repo list
                    old = (self.data or {}).get("repos")
                    data["repos"] = dict(old or {}, error=_repo_error(e))
                wait = self.refresh()
            except Exception as e:
                data = dict(self.data or {}, error=str(e))
                wait = 120  # retry sooner after a failure
            with self._lock:
                self.data = data
            self.stopped.wait(wait)

    def state(self) -> dict | None:
        with self._lock:
            return self.data


def _repo_error(e: Exception) -> str:
    code = getattr(e, "code", None)
    if code == 401:
        return "GitHub afviste tokenet – lav et nyt under Indstillinger → GitHub"
    if code in (403, 429):
        return "GitHub beder os vente – prøver igen senere"
    if code == 422:
        return "GitHub kender ikke brugernavnet"
    return str(e)
