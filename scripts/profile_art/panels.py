"""Everything between hero and footer: terminal, toolbox, dialogue box, buttons, divider."""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

from . import goblin
from .core import (AMBER, CYAN, EDGE, LAVENDER, MIDNIGHT, MINT, MUTED, PURPLE, ROSE, SURFACE_2, TEXT, Grid, Svg, fmt, g,
                   notched, rrect, text)
from .lettering import letters, width

WIDE, NARROW = 880, 440
ICONS: dict[str, str] = json.loads((Path(__file__).parent / "icons.json").read_text(encoding="utf-8"))


def panel(x: float, y: float, w: float, h: float, fill: str = MIDNIGHT, edge: str = EDGE, s: int = 4) -> str:
    """Bordered box with stepped corners."""
    return (f'<path fill="{edge}" d="{notched(x, y, w, h, s)}"/>'
            f'<path fill="{fill}" d="{notched(x + s, y + s, w - 2 * s, h - 2 * s, s)}"/>')


def title(s: str, x: float, y: float, unit: float = 3, colour: str = TEXT) -> str:
    return letters(s, colour).svg(unit, x, y)


def icon(name: str, x: float, y: float, size: float, fill: str) -> str:
    return f'<path transform="translate({fmt(float(x))} {fmt(float(y))}) scale({fmt(size / 24)})" fill="{fill}" d="{ICONS[name]}"/>'


# -- terminal ------------------------------------------------------------------------------

SESSION = [
    ("whoami", [("swapnil, CS undergrad at IILM University (B.Tech, 2025-2029)", TEXT)]),
    ("cat interests.txt", [("APIs, distributed systems, security, blockchain forensics, ML", TEXT)]),
    ("curl localhost:8000/backup/.env.production.bak",
     [("200 OK", MINT), ("# that file is bait. the proxy already knows you opened it.", AMBER)]),
]


def _reveal(svg: Svg, t: float) -> str:
    """Fade in once at `t` seconds and stay."""
    return svg.anim([(0, "opacity:0"), (100, "opacity:1")], 0.12, t, "linear", "1", "animation-fill-mode:both;")


def terminal(small: bool = False) -> Svg:
    w, size, pad = (NARROW, 18, 26) if small else (WIDE, 18, 34)
    lh, adv = size * 1.55, size * 0.62
    cols = int((w - 2 * pad) / adv)
    rows: list[tuple[str, str, bool]] = []
    for cmd, out in SESSION:
        parts = textwrap.wrap(cmd, cols - 4, break_on_hyphens=False, break_long_words=True)
        if len(parts) > 1:
            parts = ["curl \\", "  localhost:8000/backup/", "  .env.production.bak"]
        rows += [(("$ " if i == 0 else "  ") + p, LAVENDER, True) for i, p in enumerate(parts)]
        for line, colour in out:
            rows += [(p, colour, False) for p in textwrap.wrap(line, cols)]
    top = 56
    h = round(top + (len(rows) + 1) * lh + 30 + 5 * (len(SESSION)))
    svg = Svg(w, h, "Terminal session", "whoami; cat interests.txt; and a curl to a decoy file that turns out to be bait.")
    svg.add(panel(0, 0, w, h), rrect(8, 8, w - 16, 36, SURFACE_2), rrect(4, 44, w - 8, 4, EDGE))
    for i, c in enumerate((ROSE, AMBER, MINT)):
        svg.add(rrect(24 + i * 20, 20, 12, 12, c))
    svg.add(text(w / 2, 32, "swapnil@localhost: ~", 15, MUTED, anchor="middle"))
    if not small:
        svg.add(text(w - 26, 32, "zsh", 15, "#8A8FC0", anchor="end"))
    y, t = top + lh * 0.9, 0.3
    for line, colour, is_cmd in rows:
        if is_cmd:
            first = line.startswith("$ ")
            if first and t > 0.4:
                y += 5
            body = line[2:]
            if first:
                svg.add(text(pad, y, "$", size, MINT, 700, cls=_reveal(svg, t)))
            svg.add(text(pad + 2 * size * 0.6, y, body, size, "#DCD3FF", 600))
            # A cover the colour of the panel slides off to the right, one character per step.
            n, dur = len(body), max(0.25, len(body) * 0.028)
            reach = w - pad - (pad + 1.9 * size * 0.6) - 6
            cls = svg.anim([(0, "opacity:1;transform:none"), (99.9, f"opacity:1;transform:translateX({fmt(n * size * 0.6)}px)"),
                            (100, f"opacity:0;transform:translateX({fmt(n * size * 0.6)}px)")],
                           dur, t, f"steps({n})", "1", "animation-fill-mode:both;")
            svg.defs.append(f'<clipPath id="c{fmt(round(y))}">{rrect(0, y - size, w - 12, size * 1.4, "#000")}</clipPath>')
            svg.add(f'<g clip-path="url(#c{fmt(round(y))})"><rect x="{fmt(pad + 1.9 * size * 0.6)}" y="{fmt(y - size)}" '
                    f'width="{fmt(reach + 20)}" height="{fmt(size * 1.35)}" fill="{MIDNIGHT}" opacity="0" class="{cls}"/></g>')
            t += dur + 0.1
        else:
            svg.add(text(pad, y, line, size, colour, cls=_reveal(svg, t)))
            t += 0.16
        y += lh
    y += 5
    cursor = rrect(pad + 2 * size * 0.6, y - size * 0.82, size * 0.58, size, MINT, extra=f'class="{svg.blink(1.1, 50, 50)}"')
    svg.add(g(text(pad, y, "$", size, MINT, 700) + cursor, _reveal(svg, t)))
    # The goblin reads over the bottom edge.
    u = 3 if not small else 2.25
    gx, gy = w - 52 * u - (34 if not small else 18), h - 4 - 22 * u
    eyes = svg.blink(7.4, 46, 20, 0)
    away, lids = svg.flash(7.4, 46, 20), svg.flash(4.9, 90, 3.5)
    peek = (goblin.head().svg(u) + g(goblin.face("calm", -1).svg(u), eyes)
            + f'<g opacity="0" class="{away}">{goblin.face("calm", 0).svg(u)}</g>'
            + f'<g opacity="0" class="{lids}">{goblin.face("blink").svg(u)}</g>')
    svg.add(f'<svg x="0" y="0" width="{w}" height="{h - 4}" viewBox="0 0 {w} {h - 4}">{g(peek, x=gx, y=gy)}</svg>')
    svg.add(rrect(gx + 8 * u, h - 8, 7 * u, 5, goblin.SKIN), rrect(gx + 37 * u, h - 8, 7 * u, 5, goblin.SKIN))
    return svg


# -- toolbox -------------------------------------------------------------------------------

CORE = [("python", "Python"), ("fastapi", "FastAPI"), ("postgresql", "PostgreSQL"), ("redis", "Redis"),
        ("docker", "Docker"), ("git", "Git")]
BAG = ["openjdk", "cplusplus", "javascript", "sqlalchemy", "pydantic", "mysql", "sqlite", "react", "html5", "css",
       "vite", "scikitlearn", "googlechrome", "github"]


def _slots(svg: Svg, x: float, y: float, sw: float, sh: float, gap: float, size: float) -> None:
    for i, (key, label) in enumerate(CORE):
        sx, sy = x + (i % 3) * (sw + gap), y + (i // 3) * (sh + gap)
        svg.add(panel(sx, sy, sw, sh, SURFACE_2, "#5A4BA8", 3))
        svg.add(icon(key, sx + sw / 2 - size / 2, sy + 15, size, TEXT))
        svg.add(text(sx + sw / 2, sy + sh - 14, label, 16, TEXT, 600, "middle"))
        cls = svg.anim([(0, "opacity:1"), (4 + i * 5, "opacity:1"), (6 + i * 5, "opacity:.25"), (9 + i * 5, "opacity:1"),
                        (100, "opacity:1")], 12)
        svg.add(g(rrect(sx + sw - 18, sy + 10, 7, 7, MINT), cls))


def _bag(svg: Svg, x: float, y: float, cols: int, s: float, gap: float) -> None:
    for i, key in enumerate(BAG):
        sx, sy = x + (i % cols) * (s + gap), y + (i // cols) * (s + gap)
        svg.add(panel(sx, sy, s, s, "#101629", "#2C3358", 2), icon(key, sx + s / 2 - 12, sy + s / 2 - 12, 24, "#A9B4CE"))


def toolbox(small: bool = False) -> Svg:
    names = ", ".join(n for _, n in CORE)
    desc = f"Game inventory. Equipped: {names}. Everything else is in the bag and listed below."
    if small:
        svg = Svg(NARROW, 450, "Toolbox", desc)
        svg.add(panel(0, 0, NARROW, svg.h), title("Equipped", 24, 24, 2.5))
        _slots(svg, 24, 60, 124, 104, 10, 42)
        svg.add(title("In the bag", 24, 300, 2.5, MUTED))
        _bag(svg, 24, 334, 8, 42, 8)
        return svg
    svg = Svg(WIDE, 300, "Toolbox", desc)
    svg.add(panel(0, 0, WIDE, 300), panel(24, 24, 196, 252, "#1B1640", "#5A4BA8", 3))
    svg.defs.append('<radialGradient id="aura"><stop offset="0" stop-color="#8B5CF6" stop-opacity=".55"/>'
                    '<stop offset="1" stop-color="#8B5CF6" stop-opacity="0"/></radialGradient>')
    svg.add('<ellipse cx="122" cy="150" rx="88" ry="96" fill="url(#aura)"/>')
    u = 3.5
    sky = Grid().disc(44, 11, 5, "#CFC6F7").disc(43, 10, 4, "#EFEAFF")
    for sx, sy in ((6, 6), (14, 14), (21, 5), (30, 9), (9, 21), (34, 20), (49, 22), (24, 16)):
        sky.set(sx, sy, "#8F84D6")
    svg.add(sky.svg(u, 31, 30))
    lids = svg.flash(6.1, 90, 3)
    bob = svg.anim([(0, "transform:none"), (50, "transform:translateY(3.5px)"), (100, "transform:none")], 3.8, 0, "step-end")
    svg.add(g(goblin.body(25).svg(u), x=31, y=114))
    svg.add(g(goblin.head(True).svg(u) + goblin.face("calm", 1).svg(u)
              + f'<g opacity="0" class="{lids}">{goblin.face("blink").svg(u)}</g>', bob, 31, 114))
    svg.add(rrect(27, 268, 190, 5, "#5A4BA8"))
    svg.add(title("Equipped", 248, 26, 2.5), title("In the bag", 642, 26, 2.5, MUTED))
    _slots(svg, 248, 62, 116, 102, 9, 42)
    _bag(svg, 642, 62, 4, 46, 9)
    return svg


# -- dialogue ------------------------------------------------------------------------------

SPEECH = ["I was hired to count browser tabs.", "Then I got a desk, a night shift and a proxy.",
          "Nobody has mentioned overtime."]


def dialogue(small: bool = False) -> Svg:
    w, size = (NARROW, 19) if small else (WIDE, 20)
    face_w = 120 if small else 168
    x = 24 if small else face_w + 48
    cols = int((w - x - 28) / (size * 0.62))
    lines = [p for s in SPEECH for p in textwrap.wrap(s, cols)]
    lh = size * 1.6
    y0 = 150 if small else 84
    h = round(y0 + lh * len(lines) + (20 if small else 24))
    svg = Svg(w, h, "A word from the goblin", " ".join(SPEECH))
    svg.add(panel(0, 0, w, h))
    box_h = 104 if small else h - 40
    svg.add(panel(20, 20, face_w, box_h, "#1B1640", "#5A4BA8", 3))
    u = 2 if small else 2.75
    bx, by = 20 + face_w / 2 - 26 * u, 20 + box_h - 3 - 36 * u
    talk = svg.anim([(0, "opacity:0"), (4, "opacity:1"), (8, "opacity:0"), (12, "opacity:1"), (16, "opacity:0"),
                     (21, "opacity:1"), (25, "opacity:0"), (30, "opacity:1"), (35, "opacity:0"), (100, "opacity:0")], 9, 0,
                    "step-end")
    lids = svg.flash(5.7, 88, 3)
    mouth = Grid().rect(22, 17, 8, 3, goblin.INK).rect(23, 19, 6, 1, "#7A2E4D").set(23, 17, goblin.TOOTH).set(28, 17, goblin.TOOTH)
    sprite = (goblin.bust("calm", 1, height=16).svg(u) + f'<g opacity="0" class="{lids}">{goblin.face("blink").svg(u)}</g>'
              + f'<g opacity="0" class="{talk}">{mouth.svg(u)}</g>')
    svg.add(g(sprite, x=bx, y=by))
    nx, ny = (face_w + 40, 58) if small else (x, 30)
    svg.add(title("Goblin", nx, ny, 3, MINT))
    for i, line in enumerate(lines):
        svg.add(text(x, y0 + lh * (i + 0.6), line, size, TEXT))
    nudge = svg.anim([(0, "transform:none"), (50, "transform:translateY(4px)"), (100, "transform:none")], 1.2, 0, "step-end")
    svg.add(g(Grid().art(0, 0, ["#####", ".###.", "..#.."], {"#": LAVENDER}).svg(4), nudge, w - 48, h - 34))
    return svg


# -- buttons and divider -------------------------------------------------------------------

BUTTON_ART = {
    "linkedin": ("LinkedIn", CYAN, """
..##....##..
.####..####.
.####..####.
..##....##..
............
.####..####.
############
############
#####..#####
####....####"""),
    "leetcode": ("LeetCode", AMBER, """
............
..##....##..
.##......##.
##...##...##
#....##....#
#...##.....#
##..##....##
.##......##.
..##....##..
............"""),
    "repositories": ("All repos", MINT, """
.####.......
######......
############
#..........#
#.##.#####.#
#..........#
#.##.###...#
#..........#
############
............"""),
}


def button(key: str) -> Svg:
    label, colour, art = BUTTON_ART[key]
    svg = Svg(280, 72, label)
    lw = width(label) * 3
    x = (280 - 48 - 16 - lw) / 2
    svg.add(panel(0, 0, 280, 72, "#151A31", colour, 3), Grid().art(0, 0, art, {"#": colour}).svg(4, x, 17))
    svg.add(title(label, x + 64, 23, 3))
    return svg


def divider() -> Svg:
    """A packet crossing a quiet wire. Mid-tone colours sit on both page themes."""
    svg = Svg(WIDE, 32, "Divider")
    wire = Grid()
    for x in range(0, 220):
        wire.set(x, 4, "#5D5A94")
    for x in range(10, 220, 40):
        wire.rect(x - 1, 3, 3, 3, "#5D5A94").set(x, 4, LAVENDER)
    svg.add(wire.svg(4))
    packet = rrect(0, 14, 12, 12, PURPLE) + rrect(-10, 16, 8, 8, PURPLE, extra='opacity=".55"') + rrect(-18, 18, 5, 4, PURPLE, extra='opacity=".3"')
    cls = svg.anim([(0, "transform:translateX(-20px)"), (45, "transform:translateX(900px)"), (100, "transform:translateX(900px)")], 11)
    svg.add(g(packet, cls))
    return svg
