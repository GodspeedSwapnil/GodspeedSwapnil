"""Render the stats dashboard and the contribution walk from plain data (no network here)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from . import goblin
from .core import Grid, Svg, fmt, g, rrect, text
from .lettering import letters, width
from .panels import NARROW, WIDE, panel, title


@dataclass(frozen=True)
class Theme:
    panel: str
    edge: str
    text: str
    muted: str
    empty: str
    levels: tuple[str, str, str, str]
    shine: str
    spark: str
    languages: tuple[str, ...]


DARK = Theme("#0B1020", "#39345F", "#E6EDF3", "#9AA7BD", "#1D2440", ("#6D4BD1", "#A78BFA", "#4FC79C", "#8DF5CB"), "#FFFFFF",
             "#6EE7B7", ("#8B5CF6", "#6EE7B7", "#67E8F9", "#FBBF24", "#F0839B", "#7C86A6"))
LIGHT = Theme("#F8F7FF", "#B9B0E0", "#1B1640", "#565A78", "#E3E0F2", ("#C4B2FA", "#8B5CF6", "#34B98A", "#0B7A57"), "#FFFFFF",
              "#12946A", ("#7C3AED", "#12946A", "#0E87A0", "#C27C07", "#CF4A68", "#6B7390"))


def summarise(days: list[dict]) -> dict:
    """Totals and streaks. Today may still be empty without ending the current streak."""
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)
    tail = days[:-1] if days and not days[-1]["count"] else days
    current = 0
    for d in reversed(tail):
        if not d["count"]:
            break
        current += 1
    return {"total": sum(d["count"] for d in days), "active": sum(1 for d in days if d["count"]),
            "longest": longest, "current": current}


def _pretty(iso: str, year: bool = False) -> str:
    d = date.fromisoformat(iso[:10])
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def dashboard(data: dict, theme: Theme, small: bool = False) -> Svg:
    s = summarise(data["days"])
    numbers = [(s["total"], "contributions", "past year"), (s["active"], "active days", "past year"),
               (s["longest"], "longest streak", "days, past year")]
    if s["current"] > 1:
        numbers.append((s["current"], "current streak", "days"))
    if data.get("public_repos"):
        numbers.append((data["public_repos"], "public repos", "and counting"))
    if data.get("stars"):
        numbers.append((data["stars"], "stars", "across repos"))
    numbers = numbers[:4] if small else numbers[:5]

    w = NARROW if small else WIDE
    svg = Svg(w, 10, "GitHub activity", "; ".join(f"{n} {a} ({b})" for n, a, b in numbers))
    svg.add("")  # the panel goes here once the height is known
    cols = 2 if small else len(numbers)
    cw = (w - 56) / cols
    for i, (n, a, b) in enumerate(numbers):
        x, y = 28 + (i % cols) * cw, 28 + (i // cols) * 100
        svg.add(letters(str(n), theme.text).svg(4, x, y))
        svg.add(text(x, y + 56, a, 16, theme.text, 600), text(x, y + 75, b, 14, theme.muted))
    y = 28 + ((len(numbers) - 1) // cols + 1) * 100 + 8

    bar_w = w - 56 if small else 520
    langs = data.get("languages") or []
    if langs:
        svg.add(text(28, y + 12, "Languages, by bytes in public repos", 15, theme.muted))
        x, by = 28.0, y + 26
        for i, (name, share) in enumerate(langs):
            seg = max(4, bar_w * share)
            seg = min(seg, 28 + bar_w - x)
            svg.add(rrect(x, by, max(2, seg - 3), 16, theme.languages[i]))
            x += seg
        per = 2 if small else 3
        for i, (name, share) in enumerate(langs):
            lx, ly = 28 + (i % per) * (bar_w / per), by + 42 + (i // per) * 26
            pct = f"{share * 100:.0f}%" if share >= 0.01 else "<1%"
            svg.add(rrect(lx, ly - 11, 11, 11, theme.languages[i]), text(lx + 19, ly, f"{name} {pct}", 15, theme.text))
        bottom = by + 42 + ((len(langs) - 1) // per) * 26
    else:
        bottom = y
    recent = data.get("recent") or []
    if recent:
        rx, ry = (28, bottom + 40) if small else (596, y + 12)
        svg.add(text(rx, ry, "Latest project pushes", 15, theme.muted))
        for i, (name, when) in enumerate(recent):
            yy = ry + 28 + i * 26
            svg.add(text(rx, yy, name, 15, theme.text), text(w - 28, yy, _pretty(when), 15, theme.muted, anchor="end"))
        bottom = max(bottom, ry + 28 + (len(recent) - 1) * 26)
    pulse = svg.blink(3.3, 55, 25, 0.25)
    svg.add(g(rrect(w - 38, 24, 10, 10, theme.spark), pulse))
    svg.h = round(bottom + 28)
    svg.body[0] = panel(0, 0, w, svg.h, theme.panel, theme.edge)
    return svg


_GEM = ["..ss...", ".slllm.", "slllmmd", "lllmmdd", ".lmmdd.", "..mdd..", "...d..."]


def _gem(colour: str, theme: Theme) -> Grid:
    def shade(c: str, k: float) -> str:
        v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        v = [round(a + (255 - a) * k) if k > 0 else round(a * (1 + k)) for a in v]
        return "#" + "".join(f"{a:02X}" for a in v)
    return Grid().art(0, 0, _GEM, {"s": shade(colour, 0.65), "l": shade(colour, 0.25), "m": colour, "d": shade(colour, -0.28)})


def contributions(data: dict, theme: Theme, small: bool = False) -> Svg:
    """The goblin walks the calendar in date order and pockets every active day."""
    days = data["days"]
    start = date.fromisoformat(days[0]["date"])
    start -= timedelta(days=(start.weekday() + 1) % 7)
    place = lambda d: divmod((date.fromisoformat(d["date"]) - start).days, 7)
    weeks = place(days[-1])[0] + 1
    shown = min(weeks, 26 if small else 53)
    first = weeks - shown
    cells = [(c - first, r, d) for d in days for c, r in [place(d)] if c >= first]
    w, pitch = (NARROW, 15) if small else (WIDE, 15.5)
    left, top = (w - shown * pitch) / 2, 96
    h = round(top + 7 * pitch + 24)
    total = sum(d["count"] for _, _, d in cells)
    span = f"the last {shown} weeks" if small else "the past year"
    svg = Svg(w, h, f"{total} contributions in {span}",
              "A contribution calendar. Each active day is a crystal; the goblin walks through in date order collecting them.")
    svg.add(panel(0, 0, w, h, theme.panel, theme.edge))
    svg.add(title(str(total), left, 26, 3, theme.text))
    svg.add(text(left + width(str(total)) * 3 + 14, 50, f"contributions in {span}", 16, theme.muted))
    if not small:
        x = w - left - 4 * 20 - 44
        svg.add(text(x - 12, 50, "fewer", 14, theme.muted, anchor="end"))
        for i, c in enumerate(theme.levels):
            svg.add(_gem(c, theme).svg(2, x + i * 20, 37))
        svg.add(text(x + 86, 50, "more", 14, theme.muted))
    # Month names over the first full week of each month
    last_label = -9
    for c in range(shown):
        d = start + timedelta(weeks=first + c)
        if d.day <= 7 and c - last_label >= 3 and c < shown - 1:
            svg.add(text(left + c * pitch, top - 10, f"{d:%b}", 13, theme.muted))
            last_label = c
    for c, r, d in cells:
        svg.add(rrect(left + c * pitch + 4, top + r * pitch + 4, 6, 6, theme.empty))

    gems = [(c, r, d) for c, r, d in cells if d["level"]]
    if not gems:
        return svg
    # Route: start off the left edge, visit gems in date order, leave on the right.
    u, feet = 2, 17
    spot = lambda c, r: (left + c * pitch + 7 - 8 * u, top + r * pitch + 12 - feet * u)
    points = [(0.0, *spot(-3, gems[0][1]))]
    t, (pc, pr), arrive = 0.0, (-3, gems[0][1]), []
    for c, r, _ in gems:
        if c != pc:
            t += min(abs(c - pc), 5 + abs(c - pc) * 0.25) * 0.17  # long empty stretches are jogged
            points.append((t, *spot(c, pr)))
        if r != pr:
            t += abs(r - pr) * 0.13
            points.append((t, *spot(c, r)))
        arrive.append(t)
        pc, pr = c, r
    t += (shown + 3 - pc) * 0.17
    points.append((t, *spot(shown + 2, pr)))
    stretch = max(1, 14 / t) * min(1, 42 / t)  # keep the lap between 14 and 42 seconds
    lap = t * stretch + 2.5
    pct = lambda s: 100 * s * stretch / lap
    for i, colour in enumerate(theme.levels, 1):
        svg.defs.append(f'<g id="gem{i}">{_gem(colour, theme).svg(2)}</g>')
    for (c, r, d), when in zip(gems, arrive):
        x, y = left + c * pitch, top + r * pitch
        p = pct(when)
        cls = svg.anim([(0, "opacity:1"), (p, "opacity:0"), (98.5, "opacity:1"), (100, "opacity:1")], lap, 0, "step-end")
        svg.add(f'<g class="{cls}"><use href="#gem{d["level"]}" x="{fmt(float(x))}" y="{fmt(float(y))}"/></g>')
    if len(gems) <= 120:
        burst = Grid().set(0, 0, theme.spark).set(6, 0, theme.spark).set(3, -2, theme.spark).set(-1, 4, theme.spark).set(7, 4, theme.spark)
        for (c, r, _), when in zip(gems, arrive):
            p = pct(when)
            cls = svg.anim([(0, "opacity:0;transform:none"), (p, "opacity:0;transform:none"), (p + 0.05, "opacity:1;transform:none"),
                            (min(p + 100 * 0.7 / lap, 99), "opacity:0;transform:translateY(-12px)"), (100, "opacity:0")], lap)
            svg.add(g(f'<g opacity="0" class="{cls}">{burst.svg(2)}</g>', x=left + c * pitch, y=top + r * pitch))
    svg.defs.append(f'<clipPath id="in">{rrect(5, 5, w - 10, h - 10, "#000")}</clipPath>')
    move = [(pct(s), f"transform:translate({fmt(x)}px,{fmt(y)}px)") for s, x, y in points]
    move.append((100, move[-1][1]))
    rest = spot(gems[-1][0], gems[-1][1])
    at = f'transform="translate({fmt(float(rest[0]))} {fmt(float(rest[1]))})"'
    svg.add('<g clip-path="url(#in)">')
    for i in (3, 2, 1):
        tail = svg.anim(move, lap, 0.14 * i)
        mote = rrect(12, 26 - 3 * i, 6 - i, 6 - i, theme.spark, extra=f'opacity="{0.9 - 0.2 * i:.1f}"')
        svg.add(f'<g {at} class="{tail}">{mote}</g>')
    frames = []
    for i in range(4):
        cls = svg.anim([(0, f"opacity:{int(i == 0)}")] + ([(25 * i, "opacity:1")] if i else []) +
                       [(25 * (i + 1), "opacity:0" if i < 3 else "opacity:1")] + ([(100, "opacity:0")] if i < 3 else []), 0.56, 0, "step-end")
        hidden = ' opacity="0"' if i else ""
        frames.append(f'<g{hidden} class="{cls}">{goblin.walker(i).svg(u)}</g>')
    svg.add(f'<g {at} class="{svg.anim(move, lap)}">{"".join(frames)}</g></g>')
    return svg
