"""One animated diagram per project. Each scene is drawn in a 540 x 224 box, so the wide
card (legend beside it) and the phone card (legend below it) share the same artwork."""

from __future__ import annotations

import textwrap

from . import goblin
from .core import AMBER, CYAN, EDGE, LAVENDER, MINT, MUTED, PURPLE, ROSE, SURFACE_2, TEXT, Grid, Svg, fmt, g, rrect, text
from .goblin import INK
from .panels import NARROW, WIDE, panel, title

SW, SH = 540, 224
WIRE = "#4A4580"


def card(name: str, legend: list[tuple[str, str]], scene, desc: str, small: bool = False) -> Svg:
    cols = 36 if small else 28
    rows = [(c, textwrap.wrap(s, cols)) for c, s in legend]
    size, lh = (17, 24) if small else (16, 22)
    block = sum(len(r) * lh + 11 for _, r in rows) - 11
    if small:
        k = (NARROW - 24) / SW
        y0 = 70 + SH * k + 26
        svg = Svg(NARROW, round(y0 + block + 20), name, desc)
        svg.add(panel(0, 0, NARROW, svg.h), title(name, 24, 24, 3))
        scene_at, x = f"translate(12 62) scale({fmt(k)})", 24
    else:
        svg = Svg(WIDE, 264, name, desc)
        svg.add(panel(0, 0, WIDE, 264), title(name, 28, 32, 4))
        scene_at, x, y0 = "translate(322 20)", 28, 94
    y = y0
    for colour, lines in rows:
        svg.add(rrect(x, y + 1, 12, 12, colour))
        for line in lines:
            svg.add(text(x + 24, y + 13, line, size, "#C9D2E3"))
            y += lh
        y += 11
    svg.add(f'<g transform="{scene_at}">')
    scene(svg)
    svg.add("</g>")
    return svg


def _wire(*points: tuple[int, int], colour: str = WIRE, width: int = 4) -> str:
    d = "M" + "L".join(f"{x} {y}" for x, y in points)
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}"/>'


def _travel(svg: Svg, stops: list[tuple[float, int, int]], dur: float, delay: float = 0) -> str:
    """Class that moves an element through (percent, x, y) stops and hides it outside them."""
    first, last = stops[0], stops[-1]
    at = lambda s: f"transform:translate({s[1]}px,{s[2]}px)"
    frames = [(0.0, "opacity:0;" + at(first))]
    if first[0] > 0.2:
        frames.append((first[0] - 0.1, "opacity:0;" + at(first)))
    frames += [(max(s[0], 0.1), "opacity:1;" + at(s)) for s in stops]
    frames += [(min(last[0] + 0.1, 99.9), "opacity:0;" + at(last)), (100, "opacity:0;" + at(last))]
    return svg.anim(frames, dur, delay)


def _packet(c: str, s: int = 12) -> str:
    return rrect(-s / 2, -s / 2, s, s, c)


def _at(x: int, y: int, body: str, cls: str) -> str:
    """Static position (x, y) without animation; `cls` supplies its own translation."""
    return f'<g transform="translate({x} {y})" class="{cls}">{body}</g>'


def _client(x: int, y: int, c: str) -> str:
    m = Grid().rect(0, 0, 14, 10, "#46507A").rect(1, 1, 12, 7, "#0E1226").rect(5, 10, 4, 2, "#2B3357").rect(3, 12, 8, 1, "#46507A")
    m.rect(3, 3, 5, 1, c).rect(3, 5, 7, 1, c)
    return m.outline(INK).svg(4, x, y)


def aegis_scene(svg: Svg) -> None:
    gate, top, low = (222, 112), 54, 168
    svg.add(_wire((66, 54), (130, 54), (130, 100), (gate[0], 100)), _wire((66, 170), (130, 170), (130, 124), (gate[0], 124)))
    svg.add(_wire((gate[0], 100), (330, 100), (330, top), (430, top)), _wire((gate[0], 124), (330, 124), (330, low), (420, low), colour="#5B3CC4"))
    svg.add(_client(8, 26, MINT), _client(8, 144, AMBER))
    # Packets
    for d in (0, 3.1, 5.4):
        svg.add(_at(176, 100, _packet(MINT), _travel(svg, [(0, 68, 54), (10, 130, 54), (17, 130, 100), (28, 200, 100), (34, 250, 100),
                                                          (46, 330, 100), (53, 330, 54), (68, 436, 54)], 7.4, d)))
    svg.add(_at(108, 170, _packet(AMBER, 14), _travel(svg, [(20, 68, 170), (30, 130, 170), (37, 130, 124), (46, 200, 124)], 9)))
    svg.add(_at(372, low, _packet(PURPLE, 14), _travel(svg, [(50, 250, 124), (58, 330, 124), (64, 330, low), (74, 436, low), (98, 436, low + 14)], 9)))
    # App server
    app = Grid().rect(0, 0, 21, 18, "#262C52").rect(0, 0, 21, 1, "#59659A")
    for i in range(3):
        app.rect(2, 2 + i * 5, 17, 4, "#12152C").rect(4, 4 + i * 5, 6, 1, "#46507A").rect(15, 4 + i * 5, 2, 1, MINT)
    svg.add(app.outline(INK).svg(4, 438, 18))
    # Tarpit: thick purple goo with slow bubbles
    pit = Grid().rect(0, 0, 25, 12, "#3B2580").rect(0, 0, 25, 2, PURPLE).rect(3, 1, 4, 1, LAVENDER).rect(14, 0, 6, 1, LAVENDER)
    for x in (2, 9, 17):
        pit.rect(x, 2, 4, 2, PURPLE)
    pit.rect(-1, -2, 1, 15, "#59659A").rect(25, -2, 1, 15, "#59659A").rect(-1, 12, 27, 1, "#59659A")
    svg.add(pit.outline(INK).svg(4, 428, 158))
    for i, bx in enumerate((452, 486, 510)):
        cls = svg.anim([(0, "opacity:0;transform:translateY(20px)"), (40, "opacity:1"), (70, "opacity:1;transform:translateY(0)"),
                        (72, "opacity:0;transform:translateY(0)"), (100, "opacity:0;transform:translateY(0)")], 4.6 + i, i * 1.3)
        svg.add(g(rrect(bx, 172, 8, 8, LAVENDER), cls))
    # Proxy: shield that flares when a decoy is touched
    sh = Grid()
    for y, half in enumerate((9, 9, 9, 9, 9, 9, 9, 9, 8, 8, 7, 6, 5, 4, 2)):
        sh.rect(-half, y, half * 2, 1, "#5B3CC4").rect(-half, y, half, 1, PURPLE)
    sh.rect(-9, 0, 18, 1, LAVENDER)
    eye = Grid().art(-5, 4, ["..######..", ".#......#.", "#...##...#", ".#......#.", "..######.."], {"#": "#F6F3FF"})
    flare = svg.anim([(0, "opacity:0"), (45, "opacity:0"), (47, "opacity:1"), (53, "opacity:.9"), (60, "opacity:0"), (100, "opacity:0")], 9)
    hot = Grid()
    for p in sh.px:
        hot.set(*p, AMBER)
    sh.outline(INK)
    svg.add(sh.svg(4, 224, 80), f'<g opacity="0" class="{flare}">{hot.svg(4, 224, 80)}</g>', eye.svg(4, 224, 80))
    for x, y, s, c in ((224, 166, "proxy", TEXT), (480, 112, "real app", TEXT), (480, 145, "tarpit", "#CDBDFF")):
        svg.add(text(x, y, s, 17, c, 600, "middle"))
    svg.add(text(36, 100, "request", 15, MUTED, anchor="middle"), text(44, 218, "takes bait", 15, AMBER, anchor="middle"))


def nirmaan_scene(svg: Svg) -> None:
    nodes = {"a": (40, 92), "b": (126, 40), "c": (132, 136), "d": (216, 84), "e": (236, 158), "f": (300, 30), "g": (318, 112),
             "h": (396, 62), "i": (404, 152), "x": (486, 100)}
    edges = ["ab", "ac", "bd", "cd", "ce", "bf", "df", "dg", "eg", "fh", "gh", "gi", "ei"]
    path = ["a", "c", "d", "g", "h", "x"]
    for e in edges:
        svg.add(_wire(nodes[e[0]], nodes[e[1]], colour="#353B68", width=3))
    total, step = 10.0, 1.05
    for i, (p, q) in enumerate(zip(path, path[1:])):
        (x1, y1), (x2, y2) = nodes[p], nodes[q]
        length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        a, b = (0.6 + i * step) / total * 100, (0.6 + (i + 0.8) * step) / total * 100
        L = fmt(length)
        cls = svg.anim([(0, f"stroke-dashoffset:{L}"), (a, f"stroke-dashoffset:{L}"), (b, "stroke-dashoffset:0"),
                        (94, "stroke-dashoffset:0;opacity:1"), (98, "stroke-dashoffset:0;opacity:0"), (100, f"stroke-dashoffset:{L};opacity:0")], total)
        svg.add(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{CYAN}" stroke-width="5" stroke-dasharray="{L}" class="{cls}"/>')
    coin = ["..####..", ".######.", "########", "########", "########", "########", ".######.", "..####.."]
    for k, (x, y) in nodes.items():
        if k == "x":
            continue
        on = k in path
        body = Grid().art(0, 0, coin, {"#": "#2A3160"}).art(0, 0, coin[:2], {"#": "#46507A"}).outline(INK)
        svg.add(body.svg(4, x - 16, y - 16), rrect(x - 4, y - 4, 8, 8, "#59659A"))
        if on:
            lit = Grid().art(0, 0, coin, {"#": LAVENDER if k != "a" else AMBER}).art(0, 0, coin[:1], {"#": "#FFFFFF"})
            lit.rect(3, 3, 2, 2, "#1B1640")
            t = 0.6 + path.index(k) * step
            cls = svg.anim([(0, "opacity:0"), (t / total * 100, "opacity:1"), (94, "opacity:1"), (98, "opacity:0"), (100, "opacity:0")], total,
                           0, "step-end") if k != "a" else svg.blink(2.4, 50, 30, 0.6)
            svg.add(g(lit.svg(4, x - 16, y - 16), cls))
    x, y = nodes["x"]
    bank = Grid().rect(-9, 9, 18, 2, MINT).rect(-9, -4, 18, 2, MINT).rect(-6, -6, 12, 2, MINT).rect(-3, -8, 6, 2, MINT)
    for cx in (-7, -2, 3):
        bank.rect(cx, -2, 4 if cx == -2 else 3, 11, "#3DB68B")
    halo = svg.anim([(0, "opacity:0"), (58, "opacity:0"), (62, "opacity:1"), (70, "opacity:.35"), (78, "opacity:1"), (94, "opacity:.5"),
                     (98, "opacity:0"), (100, "opacity:0")], total)
    svg.add(g(rrect(x - 46, y - 42, 92, 96, "none", 0, MINT, 3, 'stroke-dasharray="14 10"'), halo), bank.outline(INK).svg(4, x, y))
    svg.add(text(40, 64, "wallet", 15, AMBER, anchor="middle"), text(486, 46, "exchange", 16, MINT, 600, "middle"))
    # Two data providers; the first drops out and the second takes over.
    svg.add(text(150, 211, "data source", 15, MUTED, anchor="end"))
    down = svg.anim([(0, "opacity:1"), (28, "opacity:.25"), (82, "opacity:1"), (100, "opacity:1")], total, 0, "step-end")
    up = svg.anim([(0, "opacity:.25"), (30, "opacity:1"), (82, "opacity:.25"), (100, "opacity:.25")], total, 0, "step-end")
    cross = svg.flash(total, 28, 54)
    svg.add(panel(166, 192, 96, 30, SURFACE_2, EDGE, 2), panel(274, 192, 96, 30, SURFACE_2, EDGE, 2))
    svg.add(text(202, 212, "first", 15, TEXT), text(304, 212, "backup", 15, TEXT))
    svg.add(g(rrect(178, 201, 12, 12, MINT), down), f'<g opacity="0" class="{cross}">{rrect(178, 201, 12, 12, ROSE)}</g>')
    svg.add(f'<g opacity=".25" class="{up}">{rrect(284, 201, 12, 12, MINT)}</g>')


def finpath_scene(svg: Svg) -> None:
    total = 11.0
    page = Grid().rect(0, 0, 30, 40, "#E9E6F7").rect(24, 0, 6, 6, MIDPAGE).rect(24, 5, 6, 1, "#9D93C8").rect(24, 0, 1, 6, "#9D93C8")
    for i in range(6):
        page.set(24 + i, i, "#9D93C8")
        page.rect(25 + i, 0, 5 - i, i + 1, None) if i < 5 else None
    page.rect(4, 5, 13, 2, "#5B3CC4")
    for i, w in enumerate((22, 19, 22, 14, 22, 20, 9)):
        page.rect(4, 11 + i * 3, w, 1, "#A7A2C6")
    page.rect(4, 33, 10, 4, "#CFC6F7").rect(18, 34, 8, 1, "#5B3CC4").rect(19, 33, 2, 1, "#5B3CC4")
    svg.add(page.outline(INK).svg(4, 62, 28))
    scan = svg.anim([(0, "opacity:0;transform:translateY(-150px)"), (4, "opacity:1;transform:translateY(-150px)"), (18, "transform:translateY(0)"),
                     (32, "opacity:1;transform:translateY(-150px)"), (34, "opacity:0;transform:translateY(-150px)"),
                     (100, "opacity:0;transform:translateY(-150px)")], total)
    trail = rrect(54, 165, 136, 15, MINT, extra='opacity=".18"')
    svg.add(f'<g opacity="0" class="{scan}">{rrect(50, 180, 144, 5, MINT)}{trail}</g>')
    arrow = Grid().art(0, 0, ["....#..", "....##.", "#######", "....##.", "....#.."], {"#": LAVENDER})
    svg.add(g(arrow.svg(4, 208, 98), svg.blink(2.2, 50, 50, 0.35)))
    svg.add(panel(258, 20, 262, 186, SURFACE_2, EDGE, 3))
    tick = ["......#", ".....##", "#...##.", "##.##..", ".###...", "..#...."]
    for i, label in enumerate(("Identity proof", "Income proof", "Bank statement")):
        y, at = 40 + i * 40, 36 + i * 14
        svg.add(rrect(278, y, 24, 24, "#0E1226", 0, "#59659A", 3), text(316, y + 18, label, 17, TEXT))
        svg.add(g(Grid().art(0, 0, tick, {"#": MINT}).svg(4, 278, y - 2), svg.appear(at / 100 * total, total)))
    svg.add(rrect(278, 168, 222, 16, "#0E1226", 0, "#59659A", 3))
    fill = svg.anim([(0, "transform:scaleX(0)"), (36, "transform:scaleX(0)"), (37.5, "transform:scaleX(.333)"), (50, "transform:scaleX(.333)"),
                     (51.5, "transform:scaleX(.667)"), (64, "transform:scaleX(.667)"), (65.5, "transform:scaleX(1)"), (100, "transform:scaleX(1)")], total)
    svg.add(f'<g transform="translate(281 171)"><g class="{fill}">{rrect(0, 0, 216, 10, MINT)}</g></g>')


MIDPAGE = "#CFC6F7"


def tab_goblin_scene(svg: Svg) -> None:
    total = 15.0
    phases = [(3, "happy", "Happy"), (8, "bored", "Bored"), (17, "annoyed", "Annoyed"), (26, "furious", "Furious"), (34, "cry", "Breakdown")]
    svg.add(panel(6, 6, 528, 212, "#151A31", "#59659A", 3), rrect(9, 46, 522, 4, "#2C3358"))
    svg.add(rrect(24, 62, 300, 22, "#0E1226"), rrect(32, 69, 8, 8, MUTED), rrect(48, 70, 150, 6, "#3A4270"))
    for i, (x, y, w, h) in enumerate(((24, 102, 130, 46), (168, 102, 156, 10), (168, 120, 120, 10), (168, 138, 140, 10), (24, 164, 300, 10), (24, 182, 236, 10))):
        svg.add(rrect(x, y, w, h, "#222948" if i else "#2A2F5A"))
    svg.add(panel(346, 58, 172, 150, "#1B1640", "#5A4BA8", 3))
    u, n = 2.75, len(phases)
    # One head for the whole loop; only the expression changes. It rattles while furious.
    jitter = [(0.0, "transform:none")]
    for k in range(40):
        jitter.append((60 + k / 2, f"transform:translateX({2.75 if k % 2 else 0}px)"))
    shake = svg.anim(jitter + [(80, "transform:none"), (100, "transform:none")], total, 0, "step-end")
    faces = []
    for i, (count, mood, label) in enumerate(phases):
        a, b = 100 * i / n, 100 * (i + 1) / n
        vis = [(0, "opacity:1" if i == 0 else "opacity:0")] + ([(a, "opacity:1")] if i else []) + ([(b, "opacity:0")] if i < n - 1 else []) + [(100, "opacity:0" if i < n - 1 else "opacity:1")]
        cls = svg.anim(vis, total, 0, "step-end")
        tabs, avail = [], 496
        tw = min(96, avail / count)
        gap = 4 if tw > 20 else 3
        for t in range(count):
            tx, hot = 20 + t * tw, t == count - 1
            tabs.append(rrect(tx, 18 if hot else 22, tw - gap, 28 if hot else 24, "#3A3F78" if hot else "#272E55"))
            if tw > 12:
                tabs.append(rrect(tx + 4, 29, 6, 6, (MINT, LAVENDER, CYAN, AMBER, ROSE)[t % 5]))
        hidden = "" if mood == "annoyed" else ' opacity="0"'
        svg.add(f'<g{hidden} class="{cls}">{"".join(tabs)}'
                f'{text(432, 176, label, 18, TEXT, 700, "middle")}{text(432, 196, f"{count} tabs open", 15, "#B9AEEA", anchor="middle")}</g>')
        faces.append(f'<g{hidden} class="{cls}">{goblin.face(mood).svg(u)}</g>')
    base = Grid().blit(goblin.body(7)).blit(goblin.head()).svg(u)
    svg.add(g(base + "".join(faces), shake, 360, 76))


PROJECTS = {
    "aegis": ("Aegis", [(MINT, "Normal traffic passes straight through"), (AMBER, "Touching a decoy flags the session"),
                        (PURPLE, "Everything after that lands in the tarpit")], aegis_scene,
              "Requests reach a proxy. Normal ones continue to the real app; one that touches a decoy is diverted to a tarpit."),
    "nirmaan": ("NIRMAAN", [(CYAN, "Follows funds hop by hop across wallets"), (MINT, "Flags likely exchange deposit addresses"),
                            (ROSE, "Switches source when an API goes down")], nirmaan_scene,
                "A wallet graph. One path lights up hop by hop until it reaches an exchange, while the first data source fails and a backup takes over."),
    "finpath": ("FinPath", [(MINT, "Reads the PDF and extracts its text"), (LAVENDER, "Spots locked, scanned, broken or empty files"),
                            (AMBER, "Says what to do next")], finpath_scene,
                "A PDF is scanned, then identity proof, income proof and bank statement are ticked off and a progress bar fills."),
    "tab-goblin": ("Tab Goblin", [(MINT, "Up to 5 tabs: happy"), (AMBER, "11 or more: annoyed"), (ROSE, "Past 30: a full breakdown")], tab_goblin_scene,
                   "A browser window fills with tabs while the goblin goes from happy to bored, annoyed, furious and finally in tears."),
}


def project(key: str, small: bool = False) -> Svg:
    name, legend, scene, desc = PROJECTS[key]
    return card(name, legend, scene, desc, small)
