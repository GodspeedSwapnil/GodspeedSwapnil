"""Hero banner (midnight) and footer (dawn): the same desk, a few hours apart."""

from . import goblin
from .core import AMBER, CRISP, MINT, Grid, Svg, g, notched, text
from .lettering import letters
from .scene import (DAWN, INK, NIGHT, U, books, desk, draw_city, draw_clouds, draw_moon, draw_sky, draw_stars, duck,
                    keyboard, laptop, monitor, mug, plant, rack, shooting_star)

FRAME, FRAME_LIGHT = "#15122E", "#3A2F70"


def _open_scene(svg: Svg, w: int, h: int) -> None:
    svg.defs.append(f'<clipPath id="round"><path d="{notched(0, 0, w * U, h * U)}"/></clipPath>')
    for name, c, o in (("violet", "#8B5CF6", 0.38), ("mint", "#6EE7B7", 0.20)):
        svg.defs.append(f'<radialGradient id="{name}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/>'
                        f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
    svg.add('<g clip-path="url(#round)">')


def _glow(x: int, y: int, rx: int, ry: int, name: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<ellipse cx="{x * U}" cy="{y * U}" rx="{rx * U}" ry="{ry * U}" fill="url(#{name})"{c}/>'


def _window_frame(svg: Svg, w: int, right: int, sill: int, mullions: tuple[int, ...]) -> None:
    f = Grid().rect(0, 0, w, 4, FRAME).rect(0, 4, right, 1, FRAME_LIGHT).rect(0, 0, 4, sill, FRAME)
    f.rect(4, 5, 1, sill - 5, FRAME_LIGHT)
    if right < w:
        f.rect(right, 0, w - right, sill + 2, FRAME).rect(right, 5, 1, sill - 5, FRAME_LIGHT)
        for y in range(9, sill, 9):  # wall panelling
            f.rect(right + 3, y, w - right - 3, 1, "#1B1738")
    for m in mullions:
        f.rect(m, 5, 3, sill - 5, FRAME).rect(m + 3, 5, 1, sill - 5, FRAME_LIGHT)
    svg.add(f.svg(U))


def _typing_goblin(svg: Svg, x: int, y: int, desk_y: int) -> None:
    """x, y: sprite origin. Body sits behind the desk, paws in front of it."""
    svg.add(g(goblin.body(desk_y - y - 20 + 1).svg(U), x=x * U, y=y * U))
    bob = svg.anim([(0, "transform:translateY(0)"), (52, "transform:translateY(4px)"), (100, "transform:translateY(0)")],
                   4.6, 0, "step-end")
    look = svg.blink(19, 58, 13, 0)
    away = svg.flash(19, 58, 13)
    lids = svg.flash(5.3, 91, 3.2)
    svg.add(g(
        goblin.head(True).svg(U)
        + g(goblin.face("calm", 0).svg(U), look)
        + f'<g opacity="0" class="{away}">{goblin.face("calm", -1).svg(U)}</g>'
        + f'<g opacity="0" class="{lids}">{goblin.face("blink").svg(U)}</g>', bob, x * U, y * U))


def _paws(svg: Svg, x: int, desk_y: int) -> None:
    down, up = "transform:translateY(0)", "transform:translateY(-4px)"
    # Bursts of typing, then a pause to think.
    left = [(0, down), (4, up), (8, down), (14, up), (18, down), (26, up), (30, down), (36, up), (40, down), (48, up),
            (52, down), (100, down)]
    right = [(0, up), (5, down), (11, up), (15, down), (22, up), (27, down), (33, up), (37, down), (44, up), (49, down),
             (100, down)]
    svg.add(g(goblin.arm(0).svg(U), svg.anim(left, 3.1, 0, "step-end"), (x + 11) * U, (desk_y - 3) * U))
    svg.add(g(goblin.arm(1).svg(U), svg.anim(right, 3.1, 0, "step-end"), (x + 32) * U, (desk_y - 3) * U))


def _name(svg: Svg, x: int, y: int, gap: int) -> None:
    for colour, d in (("#1A1140", 1), ("#F6F3FF", 0)):
        n = Grid().blit(letters("Swapnil", colour).scale2x()).blit(letters("Mukherjee", colour).scale2x(), 0, gap)
        svg.add(n.svg(U, (x + d) * U, (y + d) * U))


ALT = ("Pixel-art desk at midnight. A green goblin in a purple hoodie and headphones types at a keyboard, "
       "with a monitor of scrolling code, a server rack, and a neon city outside the window.")


def hero() -> Svg:
    w, h, dy = 300, 112, 88
    svg = Svg(w * U, h * U, "Swapnil Mukherjee, backend and security, mostly in Python", ALT)
    _open_scene(svg, w, h)
    draw_sky(svg, NIGHT, w, dy)
    draw_stars(svg, 254, 50, 11)
    draw_moon(svg, 174, 25, 12)
    shooting_star(svg, 118, 17)
    draw_clouds(svg, NIGHT, 260, 3, ((34, 150, 0.16), (52, 95, 0.22)))
    draw_city(svg, NIGHT, 258, dy - 2, 21, lambda x: 0.42 if x < 132 else 0.72 + 0.28 * min(1, (x - 132) / 60),
              sign=(243, 21))
    _window_frame(svg, w, 257, dy, (143,))
    svg.add(_glow(222, 66, 62, 44, "violet"), _glow(172, 72, 46, 34, "mint", svg.anim(
        [(0, "opacity:1"), (50, "opacity:.6"), (100, "opacity:1")], 9, 0, "ease-in-out")))
    text_shade = f'<rect width="{150 * U}" height="{h * U}" fill="url(#shade)"/>'
    svg.defs.append('<linearGradient id="shade"><stop offset="0" stop-color="#0A0D22" stop-opacity=".5"/>'
                    '<stop offset="1" stop-color="#0A0D22" stop-opacity="0"/></linearGradient>')
    svg.add(text_shade)
    rack(svg, 262, 16, 76)
    monitor(svg, 150, 50, 46, 31, dy, 8, 21)
    _typing_goblin(svg, 197, 49, dy)
    svg.add(f"<g {CRISP}>{desk(w, h, dy).svg(U)}</g>")
    shine = Grid()
    for i, (x, ww, c) in enumerate(((154, 38, "#3C3F86"), (160, 26, "#4A5AA0"), (158, 30, "#3C3F86"))):
        shine.rect(x, dy + 2 + i * 2, ww, 1, c)
    svg.add(shine.svg(U))
    svg.add(plant(9, dy + 5).svg(U), books(30, dy + 6).svg(U), duck(118, dy + 7).svg(U))
    mug(svg, 136, dy + 5)
    laptop(svg, 256, dy + 3)
    svg.add(keyboard(204, dy + 4).svg(U))
    _paws(svg, 197, dy)
    _name(svg, 14, 20, 23)
    svg.add(text(14 * U, 15 * U, "~/godspeedswapnil", 23, MINT, 600))
    svg.add(text(14 * U, 73 * U + 2, "Backend and security, mostly in Python", 21.5, "#E4DDFF", 500))
    svg.add("</g>")
    return svg


def hero_small() -> Svg:
    """Portrait crop for phones: same room, name on top, goblin below."""
    w, h, dy = 160, 158, 136
    svg = Svg(w * U, h * U, "Swapnil Mukherjee, backend and security, mostly in Python", ALT)
    _open_scene(svg, w, h)
    draw_sky(svg, NIGHT, w, dy)
    draw_stars(svg, w, 84, 4)
    draw_moon(svg, 134, 22, 10)
    shooting_star(svg, 70, 74)
    draw_clouds(svg, NIGHT, w, 9, ((88, 120, 0.2),))
    draw_city(svg, NIGHT, w, dy - 2, 6, lambda x: 0.75 + 0.25 * abs(x - 80) / 80, sign=(144, 92))
    _window_frame(svg, w, w - 4, dy, ())
    svg.add(_glow(80, 112, 66, 46, "violet"))
    monitor(svg, 8, 97, 44, 31, dy, 8, 21)
    _typing_goblin(svg, 54, 97, dy)
    svg.add(f"<g {CRISP}>{desk(w, h, dy).svg(U)}</g>")
    mug(svg, 44, dy + 6)
    laptop(svg, 116, dy + 4)
    svg.add(duck(8, dy + 7).svg(U), keyboard(61, dy + 4).svg(U))
    _paws(svg, 54, dy)
    _name(svg, 13, 23, 23)
    svg.add(text(13 * U, 16 * U, "~/godspeedswapnil", 30, MINT, 600))
    svg.add(text(13 * U, 79 * U, "Backend and security,", 31, "#E4DDFF", 500))
    svg.add(text(13 * U, 88 * U, "mostly in Python", 31, "#E4DDFF", 500))
    svg.add("</g>")
    return svg


def footer(small: bool = False) -> Svg:
    """Sunrise. The goblin made it to the end of the README and no further."""
    w, h, dy = (160, 92, 72) if small else (300, 66, 50)
    svg = Svg(w * U, h * U, "$ exit. The goblin has logged off.",
              "The same desk at sunrise. The goblin is asleep on folded arms beside a closed laptop and cold coffee.")
    _open_scene(svg, w, h)
    draw_sky(svg, DAWN, w, dy)
    sun_y = dy - (15 if small else 21)
    sun = Grid().disc(w * 0.56, sun_y, 11, "#FBD9A0").disc(w * 0.56, sun_y, 9, "#FFF0C9")
    svg.add(sun.svg(U))
    draw_clouds(svg, DAWN, w, 5, ((9, 140, 0.35), (19, 90, 0.4)) if not small else ((38, 110, 0.4),))
    draw_city(svg, DAWN, w, dy - 1, 33, lambda x: 0.38 if x < w * 0.5 else 0.3 + 0.6 * abs(x / w - 0.56) * 2, train=not small)
    _window_frame(svg, w, 257 if not small else w - 4, dy, () if small else (143,))
    if not small:
        rack(svg, 262, 8, 46, standby=True)
    cx = 88 if small else 176
    svg.add(f"<g {CRISP}>{desk(w, h, dy).svg(U)}</g>")
    breathe = svg.anim([(0, "transform:translateY(0)"), (50, "transform:translateY(4px)"), (100, "transform:translateY(0)")],
                       5.2, 0, "step-end")
    back = Grid()
    for i in range(9):
        half = 12 + min(i, 5)
        back.rect(26 - half, i, 2 * half, 1, goblin.HOOD).rect(26 - half, i, 3, 1, goblin.HOOD_LIGHT)
    svg.add(g(back.outline(INK).svg(U), x=cx * U, y=(dy - 7) * U))
    svg.add(g(Grid().blit(goblin.head()).blit(goblin.face("sleep")).svg(U), breathe, cx * U, (dy - 19) * U))
    arms = Grid().rect(8, 0, 36, 5, goblin.HOOD).rect(8, 0, 36, 1, goblin.HOOD_LIGHT).rect(8, 4, 36, 1, goblin.HOOD_SHADE)
    arms.rect(20, 1, 5, 3, goblin.SKIN).rect(20, 3, 5, 1, goblin.SHADE)
    svg.add(g(arms.outline(INK).svg(U), x=cx * U, y=(dy + 2) * U))
    z = ["###", "..#", ".#.", "#..", "###"]
    for i, (zx, zy) in enumerate(((cx + 50, dy - 20), (cx + 55, dy - 27), (cx + 60, dy - 34))):
        cls = svg.anim([(0, "opacity:0;transform:translateY(8px)"), (25 + i * 14, "opacity:0;transform:translateY(8px)"),
                        (38 + i * 14, "opacity:1;transform:none"), (88, "opacity:1"), (100, "opacity:0")], 6.4)
        svg.add(g(Grid().art(zx, zy, z, {"#": "#FFF4D6"}).svg(U), cls))
    lx = cx + 56 if not small else 18
    shut = Grid().rect(lx, dy + 1, 32, 2, "#59659A").rect(lx, dy + 3, 32, 1, "#2B3357").rect(lx + 28, dy + 2, 2, 1, AMBER)
    svg.add(shut.outline(INK).svg(U))
    mug(svg, cx - 9, dy + 5, steam=False)
    if not small:
        svg.add(plant(9, dy + 5).svg(U), books(30, dy + 6).svg(U), duck(118, dy + 7).svg(U))
    size = 34 if small else 27
    tx, ty = (12 * U, 19 * U) if small else (12 * U, 17 * U)
    svg.add(text(tx, ty, "$ exit", size, "#FFFFFF", 700),
            text(tx, ty + size * 1.45, "The goblin logged off.", size * 0.86, "#FFEBD9", 500),
            text(tx, ty + size * 2.65, "The servers didn't.", size * 0.86, "#FFEBD9", 500))
    svg.add("</g>")
    return svg
