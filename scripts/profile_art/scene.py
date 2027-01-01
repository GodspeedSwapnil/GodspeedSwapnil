"""The world outside the window and the things on the desk. Shared by hero and footer."""

from __future__ import annotations

import random
from dataclasses import dataclass

from . import goblin
from .core import AMBER, CRISP, CYAN, LAVENDER, MINT, ROSE, Grid, Svg, fmt, g, rrect

U = 4  # one scene pixel in SVG units
INK = goblin.INK


@dataclass(frozen=True)
class Sky:
    bands: tuple[str, ...]
    far: str
    mid: str
    near: str
    rim: str
    windows: tuple[str, ...]
    lit: float
    cloud: str
    stars: bool


NIGHT = Sky(
    bands=("#0A0D22", "#0F1030", "#17133F", "#211950", "#2F2163", "#422B78", "#5A378A", "#77469A"),
    far="#33266A", mid="#201B4E", near="#10112C", rim="#463990",
    windows=(AMBER, "#FDE3A0", LAVENDER, CYAN, "#F9C97A"), lit=0.58, cloud="#8E7BD0", stars=True,
)
DAWN = Sky(
    bands=("#2A2358", "#433072", "#644088", "#8A5296", "#B4699B", "#D98A98", "#F0AE95", "#F9D3A0"),
    far="#8A5A92", mid="#4E3A74", near="#2A2350", rim="#A06A92",
    windows=(AMBER, "#FDE3A0"), lit=0.06, cloud="#F7C3B0", stars=False,
)

KANA = {  # "goburin", for the vertical neon sign
    "go": "###.#|..#..|..#..|..#..|####.",
    "bu": "###.#|..#..|..#..|.#...|#....",
    "ri": "#..#.|#..#.|#..#.|...#.|..#..",
    "n": "#...#|.#..#|...#.|..#..|##...",
}


def draw_sky(svg: Svg, sky: Sky, w: int, h: int) -> None:
    """Flat colour bands joined by dithered rows (dashed lines, so they cost almost nothing)."""
    n = len(sky.bands)
    edges = [round(h * (i / n) ** 0.85) for i in range(n + 1)]
    svg.add(f"<g {CRISP}>")
    for i, c in enumerate(sky.bands):
        svg.add(rrect(0, edges[i] * U, w * U, (edges[i + 1] - edges[i] + 1) * U, c))
    for i, c in enumerate(sky.bands[1:], 1):
        for dy, on, off, shift in ((-3, 1, 3, 0), (-2, 1, 1, 1), (-1, 3, 1, 2)):
            y = (edges[i] + dy) * U + U / 2
            svg.add(f'<path d="M0 {fmt(y)}h{w * U}" stroke="{c}" stroke-width="{U}" '
                    f'stroke-dasharray="{on * U} {off * U}" stroke-dashoffset="{shift * U}"/>')
    svg.add("</g>")


def draw_stars(svg: Svg, w: int, h: int, seed: int) -> None:
    rng, still, groups = random.Random(seed), Grid(), [Grid(), Grid(), Grid()]
    for _ in range(w * h // 190):
        x, y = rng.randrange(w), int(rng.random() ** 1.4 * h)
        still.set(x, y, rng.choice(("#6F66B5", "#9D93E0", "#574F99")))
    for i in range(w // 22):
        x, y = rng.randrange(4, w - 4), rng.randrange(3, h)
        groups[i % 3].set(x, y, "#E9E4FF")
        if i % 4 == 0:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                groups[i % 3].set(x + dx, y + dy, "#7F76C8")
    svg.add(still.svg(U))
    for i, s in enumerate(groups):
        svg.add(g(s.svg(U), svg.blink(7 + i * 2.6, 40 + 9 * i, 7, 0.25)))


def draw_moon(svg: Svg, x: int, y: int, r: int) -> None:
    gid = f"moon{x}"
    svg.defs.append(f'<radialGradient id="{gid}"><stop offset="0" stop-color="#CFC2FF" stop-opacity=".42"/>'
                    f'<stop offset="1" stop-color="#CFC2FF" stop-opacity="0"/></radialGradient>')
    svg.add(f'<circle cx="{x * U}" cy="{y * U}" r="{r * 3 * U}" fill="url(#{gid})"/>')
    m = Grid().disc(x, y, r, "#CFC6F7").disc(x - 1, y - 1, r - 1.4, "#EFEAFF")
    for cx, cy, cr in ((-3, -2, 1.6), (3, 1, 2), (-1, 4, 1.2), (4, -4, 1)):
        m.disc(x + cx, y + cy, cr, "#CFC6F7")
    svg.add(m.svg(U))


def draw_clouds(svg: Svg, sky: Sky, w: int, seed: int, rows: tuple[tuple[int, float, float], ...]) -> None:
    """Long flat clouds. Each row is (y, seconds per lap, opacity); two copies make the lap seamless."""
    rng = random.Random(seed)
    for y, lap, opacity in rows:
        c = Grid()
        x = rng.randrange(0, 30)
        while x < w - 46:
            length = rng.randrange(20, 42)
            c.rect(x, y, length, 1, sky.cloud).rect(x + 4, y - 1, length - 11, 1, sky.cloud)
            c.rect(x + 9, y - 2, max(3, length // 3), 1, sky.cloud).rect(x + 7, y + 1, length - 3, 1, sky.cloud)
            x += length + rng.randrange(34, 70)
        cls = svg.anim([(0, "transform:translateX(0)"), (100, f"transform:translateX(-{w * U}px)")], lap)
        svg.add(f'<g opacity="{opacity}">' + g(c.svg(U) + g(c.svg(U), x=w * U), cls) + "</g>")


def shooting_star(svg: Svg, x: int, y: int) -> None:
    s = Grid()
    for i in range(9):
        s.set(x + i * 2, y - i, "#FFFFFF" if i == 0 else "#CFC6F7" if i < 4 else "#7F76C8")
        s.set(x + i * 2 + 1, y - i, "#CFC6F7" if i < 4 else "#7F76C8")
    cls = svg.anim([(0, "opacity:0;transform:translate(80px,-40px)"), (71, "opacity:0;transform:translate(80px,-40px)"),
                    (72, "opacity:1"), (74.5, "opacity:0;transform:translate(-120px,60px)"),
                    (100, "opacity:0;transform:translate(-120px,60px)")], 23)
    svg.add(f'<g opacity="0" class="{cls}">{s.svg(U)}</g>')


def draw_city(svg: Svg, sky: Sky, w: int, base: int, seed: int, profile, sign: tuple[int, int] | None = None,
              train: bool = True) -> None:
    """Three skyline layers standing on `base`. `profile(x)` gives a 0..1 height factor."""
    rng = random.Random(seed)
    flicker = [Grid() for _ in range(6)]
    for colour, tallest, wmin, wmax, lit in ((sky.far, 60, 8, 16, 0.10), (sky.mid, 47, 10, 19, sky.lit),
                                             (sky.near, 31, 13, 25, sky.lit * 0.7)):
        layer, x = Grid(), -rng.randrange(6)
        while x < w:
            bw = rng.randrange(wmin, wmax)
            bh = max(7, round(tallest * profile(x + bw / 2) * rng.uniform(0.62, 1)))
            top = base - bh
            layer.rect(x, top, bw, bh, colour)
            style = rng.randrange(5)
            if style == 0:
                layer.rect(x + 2, top - 2, bw - 4, 2, colour).rect(x + bw // 2, top - 8, 1, 6, colour)
            elif style == 1:
                layer.rect(x + 2, top - 3, 4, 3, colour).rect(x + bw - 5, top - 2, 3, 2, colour)
            elif style == 2:
                for i in range(1, min(4, bw // 3)):
                    layer.rect(x + i * 2, top - i, bw - i * 4, 1, colour)
            if colour != sky.far:
                layer.rect(x, top, 1, bh, sky.rim if colour == sky.mid else sky.mid)
            step = 3 if colour != sky.near else 4
            tint = rng.choice(sky.windows)
            for wy in range(top + 3, base - 2, 3):
                for wx in range(x + 2, x + bw - 2, step):
                    if rng.random() < lit:
                        c = tint if rng.random() < 0.75 else rng.choice(sky.windows)
                        target = rng.choice(flicker) if rng.random() < 0.10 and colour != sky.far else layer
                        target.rect(wx, wy, 1 if step == 3 else 2, 1, c if colour != sky.far else "#6B559E")
            x += bw + rng.choice((0, 0, 1, 2))
        # Keep everything inside the scene so files stay lean.
        layer.px = {p: c for p, c in layer.px.items() if 0 <= p[0] < w}
        svg.add(layer.svg(U))
        if colour == sky.mid:
            beacon = Grid()
            tops = {}
            for (px, py), c in layer.px.items():
                tops[px] = min(py, tops.get(px, 999))
            for px in sorted(tops, key=lambda k: tops[k])[:2]:
                beacon.set(px, tops[px] - 1, ROSE)
            svg.add(g(beacon.svg(U), svg.blink(3.4, 45, 45, 0.15)))
    for i, f in enumerate(flicker):
        svg.add(g(f.svg(U), svg.blink(13 + i * 3.7, 15 + i * 11, 18 + i * 4, 0.1)))
    if sign:
        sx, sy = sign
        box = Grid().rect(sx, sy, 9, 29, "#150F33").frame(sx, sy, 9, 29, "#6A48C8").rect(sx + 9, sy + 4, 3, 1, sky.rim)
        box.rect(sx + 9, sy + 23, 3, 1, sky.rim)
        glyphs = Grid()
        for i, k in enumerate(("go", "bu", "ri", "n")):
            glyphs.art(sx + 2, sy + 2 + i * 7, KANA[k].split("|"), {"#": "#F49AC1" if i % 2 else "#D9B8FF"})
        svg.add(box.svg(U), g(glyphs.svg(U), svg.anim(
            [(0, "opacity:1"), (61, "opacity:.3"), (61.6, "opacity:1"), (62.4, "opacity:.25"), (63.2, "opacity:1"),
             (100, "opacity:1")], 17, 0, "step-end")))
    if train:
        track = Grid().rect(0, base - 4, w, 1, sky.rim).rect(0, base - 3, w, 1, sky.near)
        for x in range(6, w, 24):
            track.rect(x, base - 2, 3, 2, sky.near)
        cars = Grid()
        for i in range(4):
            x = i * 24
            cars.rect(x, base - 10, 23, 5, "#3A3270").rect(x, base - 10, 23, 1, "#5A4FA3").rect(x, base - 6, 23, 1, MINT)
            cars.rect(x + 1, base - 5, 21, 1, INK)
            for wx in range(x + 2, x + 20, 4):
                cars.rect(wx, base - 9, 3, 2, "#FDE3A0")
        cls = svg.anim([(0, f"transform:translateX({-100 * U}px)"), (22, f"transform:translateX({(w + 4) * U}px)"),
                        (100, f"transform:translateX({(w + 4) * U}px)")], 41, 3)
        svg.add(g(cars.svg(U, dx=round(w * 0.04) * U), cls), track.svg(U))


def desk(w: int, h: int, y: int) -> Grid:
    d = Grid().rect(0, y, w, 1, "#7A5FC9").rect(0, y + 1, w, 7, "#2B2150").rect(0, y + 8, w, 1, "#43337C")
    d.rect(0, y + 9, w, h - y - 9, "#17122F")
    rng = random.Random(5)
    for _ in range(w // 9):  # wood grain
        d.rect(rng.randrange(w - 8), y + rng.choice((2, 4, 6)), rng.randrange(4, 15), 1, "#33285E")
        d.rect(rng.randrange(w - 8), y + rng.randrange(11, max(12, h - y)), rng.randrange(6, 18), 1, "#1D1739")
    d.px = {p: c for p, c in d.px.items() if p[0] < w and p[1] < h}
    return d


def mug(svg: Svg, x: int, y: int, steam: bool = True) -> None:
    """Coffee mug standing on row y."""
    m = Grid().rect(x, y - 8, 8, 8, "#E6EDF3").rect(x + 6, y - 8, 2, 8, "#9AA7BD").rect(x, y - 8, 8, 1, "#5A3A2E")
    m.rect(x + 8, y - 6, 2, 1, "#9AA7BD").rect(x + 9, y - 5, 1, 2, "#9AA7BD").rect(x + 8, y - 3, 2, 1, "#9AA7BD")
    m.art(x + 1, y - 6, ["#...#", "##.##", ".###."], {"#": "#3DB68B"})  # goblin-ear logo
    svg.add(m.outline(INK).svg(U))
    if steam:
        for i, (sx, dur) in enumerate(((x + 2, 5.2), (x + 5, 6.7))):
            s = Grid()
            for j, dx in enumerate((0, 0, 1, 1, 0, 0)):
                s.set(sx + dx, y - 11 - j, "#CFC6F7")
            cls = svg.anim([(0, "opacity:0;transform:translateY(12px)"), (30, "opacity:.55"),
                            (100, "opacity:0;transform:translateY(-20px)")], dur, i * 1.9)
            svg.add(f'<g opacity=".4" class="{cls}">{s.svg(U)}</g>')


def duck(x: int, y: int) -> Grid:
    d = Grid().art(x, y - 9, """
..yyy....
.yykyy...
ooyyyy...
..yyy...y
.yyyyyyyy
yyyYYyyyy
yyyyYYyyY
.yyyyyyY.
..YYYYY..""", {"y": "#FCD34D", "Y": "#D9920F", "k": INK, "o": "#F2855E"})
    return d.outline(INK)


def books(x: int, y: int) -> Grid:
    b = Grid()
    for i, (dx, w, c, hi) in enumerate(((0, 27, "#5B3CC4", LAVENDER), (2, 23, "#1F6F78", CYAN), (1, 25, "#8A4A5E", ROSE))):
        yy = y - 4 * (i + 1)
        b.rect(x + dx, yy, w, 4, c).rect(x + dx, yy, w, 1, hi).rect(x + dx + w - 3, yy + 1, 3, 2, "#E9E1CF")
        b.rect(x + dx + 4, yy + 1, 1, 3, hi).rect(x + dx + 7, yy + 2, 8, 1, hi)
    return b.outline(INK)


def plant(x: int, y: int) -> Grid:
    p = Grid().art(x, y - 15, """
....g....g.
.g..gG..gg.
.gg.gG.gg..
..gGgGgG.g.
g..gGGG.gg.
gg..GGGgg..
.ggGGGGG...
..gGGGG....
...GGG.....
.rrrrrrrr..
.RrrrrrrR..
..RrrrrR...
..RrrrrR...
..RrrrrR...
..RRRRRR...""", {"g": "#4ADE80", "G": "#1F8A5B", "r": "#C97B5A", "R": "#8E4E3C"})
    return p.outline(INK)


def code_screen(svg: Svg, x: int, y: int, w: int, h: int, seed: int, total: float) -> None:
    """Coloured code tokens that type themselves in, hold, then start over."""
    rng = random.Random(seed)
    lines = []
    for row in range(h // 2):
        if row and rng.random() < 0.12:
            continue
        cx, tokens = x + 3 + 2 * rng.choice((0, 1, 1, 2, 2, 3)), []
        while cx < x + w - 8 and len(tokens) < 5:
            tw = min(rng.choice((2, 3, 4, 5, 7, 9)), x + w - 2 - cx)
            tokens.append((cx, y + row * 2, tw, rng.choice((LAVENDER, MINT, CYAN, "#C6CEE4", "#C6CEE4", AMBER))))
            cx += tw + 1
            if rng.random() < 0.25:
                break
        lines.append(tokens)
    flat = [t for line in lines for t in line]
    numbers = Grid()
    for row in range(h // 2):
        numbers.set(x, y + row * 2, "#3A4270")
    svg.add(numbers.svg(U))
    for i, (tx, ty, tw, c) in enumerate(flat):
        cls = svg.appear(1 + (i / len(flat)) * total * 0.55, total)
        svg.add(g(Grid().rect(tx, ty, tw, 1, c).svg(U), cls))


def monitor(svg: Svg, x: int, y: int, w: int, h: int, foot: int, seed: int, total: float) -> None:
    m = Grid().rect(x + w // 2 - 3, y + h, 6, foot - y - h, "#2B3357").rect(x + w // 2 - 9, foot - 1, 18, 2, "#46507A")
    m.rect(x, y, w, h, "#2B3357").rect(x, y, w, 1, "#59659A").rect(x + 2, y + 2, w - 4, h - 5, "#0E1226")
    m.rect(x + 2, y + 2, w - 4, 2, "#1C2244").set(x + 3, y + 2, ROSE).set(x + 5, y + 2, AMBER).set(x + 7, y + 2, MINT)
    m.rect(x + w // 2 - 1, y + h - 2, 2, 1, MINT)
    svg.add(m.outline(INK).svg(U))
    code_screen(svg, x + 4, y + 6, w - 8, h - 10, seed, total)


def laptop(svg: Svg, x: int, y: int) -> None:
    """Open laptop facing us, its base resting on row y."""
    p = Grid().rect(x, y - 19, 29, 18, "#46507A").rect(x + 1, y - 18, 27, 16, "#0B1020").rect(x - 2, y - 1, 33, 3, "#59659A")
    p.rect(x - 2, y + 1, 33, 1, "#2B3357").rect(x + 11, y - 1, 7, 1, "#2B3357")
    p.art(x + 3, y - 15, ["#..", ".#.", "..#", ".#.", "#.."], {"#": MINT})
    svg.add(p.outline(INK).svg(U))
    svg.add(g(Grid().rect(x + 8, y - 11, 4, 1, MINT).svg(U), svg.blink(1.2, 50, 50)))
    out = Grid().rect(x + 3, y - 8, 12, 1, "#C6CEE4").rect(x + 3, y - 6, 18, 1, LAVENDER).rect(x + 3, y - 4, 8, 1, CYAN)
    svg.add(out.svg(U))


def rack(svg: Svg, x: int, y: int, h: int, standby: bool = False) -> None:
    """Server rack; status lights blink on unrelated intervals."""
    r = Grid().rect(x, y, 34, h, "#1B1F3D").rect(x, y, 34, 1, "#59659A").rect(x, y, 1, h, "#46507A")
    leds = [Grid() for _ in range(5)]
    rng = random.Random(99)
    units = range(y + 3, y + h - 7, 8)
    for i, uy in enumerate(units):
        r.rect(x + 3, uy, 28, 7, "#262C52").rect(x + 3, uy, 28, 1, "#3A4270").rect(x + 3, uy + 6, 28, 1, "#12152C")
        if i % 3 == 2:
            r.rect(x + 6, uy + 2, 12, 3, "#0E1226")
            r.rect(x + 7, uy + 3, rng.randrange(4, 10), 1, "#5B3CC4")
        else:
            for vx in range(x + 6, x + 18, 2):
                r.rect(vx, uy + 2, 1, 3, "#12152C")
        for j in range(3):
            c = AMBER if standby or (i * 3 + j) % 11 == 7 else rng.choice((MINT, MINT, GREEN_LED, CYAN))
            leds[(i * 2 + j * 3) % 5].rect(x + 21 + j * 3, uy + 3, 2, 1, c)
    svg.add(r.outline(INK).svg(U))
    for i, l in enumerate(leds):
        dur = (1.7, 2.9, 0.9, 4.3, 3.1)[i] * (3 if standby else 1)
        svg.add(g(l.svg(U), svg.blink(dur, 50 + 6 * i, 14 + 3 * i, 0.2)))


GREEN_LED = "#4ADE80"


def keyboard(x: int, y: int, w: int = 38) -> Grid:
    k = Grid().rect(x, y, w, 6, "#46507A").rect(x, y + 5, w, 1, "#2B3357")
    for row in range(2):
        for kx in range(x + 1 + row, x + w - 2, 3):
            c = {0: MINT, 7: LAVENDER}.get((kx - x) // 3 + row * 5, "#C6CEE4")
            k.rect(kx, y + 1 + row * 2, 2, 1, c)
    return k.outline(INK)
