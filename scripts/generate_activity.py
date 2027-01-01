"""Fetch public GitHub activity and redraw the dashboard and contribution walk.

Usage:
    python scripts/generate_activity.py             fetch, then draw if anything changed
    python scripts/generate_activity.py --offline   redraw from assets/generated/activity.json

With GITHUB_TOKEN set (GitHub Actions provides one) the calendar comes from the GraphQL
API. Without a token it is read from the public profile calendar, so local runs need no
credentials. If a request fails, the existing files stay exactly as they are.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date

from profile_art import activity
from profile_art.core import ASSETS

USER = "GodspeedSwapnil"
DATA = ASSETS / "generated" / "activity.json"
# Repositories eligible for "latest project pushes". Edit freely.
PROJECTS = ["aegis-deception-soc", "Finpath", "tab-goblin", "student-management-api", "CC-fraud_detection", "Glyph"]
TOP_LANGUAGES = 5
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""


def request(url: str, body: dict | None = None) -> bytes:
    headers = {"User-Agent": "profile-readme-generator", "Accept": "*/*"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    payload = json.dumps(body).encode() if body else None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, payload, headers), timeout=20) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            # Rate limits and other client errors will not clear up within this run.
            if e.code < 500 or attempt == 2:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 * (attempt + 1))
    raise RuntimeError("unreachable")


def calendar_from_api() -> list[dict]:
    reply = json.loads(request("https://api.github.com/graphql", {"query": QUERY, "variables": {"login": USER}}))
    if reply.get("errors") or not (reply.get("data") or {}).get("user"):
        raise ValueError(f"GraphQL error: {reply.get('errors')}")
    weeks = reply["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [{"date": d["date"], "count": d["contributionCount"], "level": LEVELS[d["contributionLevel"]]}
            for w in weeks for d in w["contributionDays"]]


def calendar_from_page() -> list[dict]:
    html = request(f"https://github.com/users/{USER}/contributions").decode()
    counts = {m[0]: 0 if m[1] == "No" else int(m[1].replace(",", ""))
              for m in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution', html)}
    days = []
    for tag in re.findall(r"<td[^>]*\bdata-date=[^>]*>", html):
        attr = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        days.append({"date": attr["data-date"], "count": counts[attr["id"]], "level": int(attr["data-level"])})
    return sorted(days, key=lambda d: d["date"])


def fetch() -> dict:
    days = calendar_from_api() if os.environ.get("GITHUB_TOKEN") else calendar_from_page()
    if len(days) < 300:
        raise ValueError(f"calendar looks incomplete ({len(days)} days)")
    repos, page = [], 1
    while True:
        batch = json.loads(request(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}"))
        repos += [r for r in batch if not r["private"]]
        if len(batch) < 100:
            break
        page += 1
    sizes: dict[str, int] = {}
    for r in repos:
        if not r["fork"]:
            for name, n in json.loads(request(f"https://api.github.com/repos/{r['full_name']}/languages")).items():
                sizes[name] = sizes.get(name, 0) + n
    ranked = sorted(sizes.items(), key=lambda kv: -kv[1])
    total = sum(sizes.values()) or 1
    languages = [[name, round(n / total, 4)] for name, n in ranked[:TOP_LANGUAGES]]
    if len(ranked) > TOP_LANGUAGES:
        languages.append(["Other", round(sum(n for _, n in ranked[TOP_LANGUAGES:]) / total, 4)])
    pushes = sorted(((r["name"], r["pushed_at"][:10]) for r in repos if r["name"] in PROJECTS), key=lambda p: p[1], reverse=True)
    return {"days": days, "public_repos": len(repos), "stars": sum(r["stargazers_count"] for r in repos),
            "languages": languages, "recent": [list(p) for p in pushes[:3]]}


def fingerprint(data: dict) -> dict:
    """What a viewer would notice. An extra empty day alone is not worth a commit."""
    first = date.fromisoformat(data["days"][0]["date"])
    return {**data, "days": [d for d in data["days"] if d["count"]], "from": first.isocalendar()[:2]}


def draw(data: dict) -> None:
    for theme, name in ((activity.DARK, "dark"), (activity.LIGHT, "light")):
        for small in (False, True):
            suffix = f"{name}-small" if small else name
            activity.dashboard(data, theme, small).save(f"generated/stats-{suffix}.svg")
            activity.contributions(data, theme, small).save(f"generated/contributions-{suffix}.svg")


def main() -> int:
    old = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else None
    if "--offline" in sys.argv:
        if not old:
            print("No saved data yet. Run once without --offline.")
            return 1
        draw(old)
        return 0
    try:
        data = fetch()
    except (OSError, ValueError, KeyError, TypeError) as e:
        # A skipped refresh should not break the profile or spam failure emails.
        print(f"::warning::Activity refresh skipped, existing files kept: {type(e).__name__}: {e}")
        return 0 if old else 1
    if old and fingerprint(old) == fingerprint(data):
        print("Nothing new to draw.")
        return 0
    draw(data)
    DATA.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
