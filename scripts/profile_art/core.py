"""Pixel grids, SVG assembly and CSS animation helpers.

Every asset follows one rule: the un-animated markup is the finished picture.
Animations only depart from that state and come back to it, so a viewer with
reduced motion (or a renderer without animation) still sees complete artwork.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"

MONO = "ui-monospace,SFMono-Regular,'Cascadia Mono',Menlo,Consolas,'DejaVu Sans Mono','Liberation Mono',monospace"

# Palette. Change a colour here and regenerate to restyle everything.
BG = "#0D1117"
MIDNIGHT = "#0B1020"
SURFACE = "#111827"
SURFACE_2 = "#1A2036"
BORDER = "#30363D"
EDGE = "#39345F"
LAVENDER = "#A78BFA"
PURPLE = "#8B5CF6"
DEEP_PURPLE = "#5B3CC4"
MINT = "#6EE7B7"
GREEN = "#4ADE80"
CYAN = "#67E8F9"
TEXT = "#E6EDF3"
MUTED = "#9AA7BD"
AMBER = "#FBBF24"
ROSE = "#F0839B"


def fmt(n: float) -> str:
    """Shortest sensible decimal form, to keep files small."""
    return f"{n:.2f}".rstrip("0").rstrip(".") if isinstance(n, float) else str(n)


class Grid:
    """A sparse pixel canvas. Colours are strings; missing pixels are transparent."""

    def __init__(self) -> None:
        self.px: dict[tuple[int, int], str] = {}

    def set(self, x: int, y: int, c: str | None) -> "Grid":
        if c is None:
            self.px.pop((x, y), None)
        else:
            self.px[x, y] = c
        return self

    def rect(self, x: int, y: int, w: int, h: int, c: str | None) -> "Grid":
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)
        return self

    def frame(self, x: int, y: int, w: int, h: int, c: str) -> "Grid":
        self.rect(x, y, w, 1, c).rect(x, y + h - 1, w, 1, c)
        return self.rect(x, y, 1, h, c).rect(x + w - 1, y, 1, h, c)

    def disc(self, cx: float, cy: float, r: float, c: str) -> "Grid":
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, c)
        return self

    def art(self, x: int, y: int, rows: str | list[str], colours: dict[str, str]) -> "Grid":
        """Stamp text art. Characters absent from `colours` are transparent."""
        lines = rows.strip("\n").split("\n") if isinstance(rows, str) else rows
        for dy, row in enumerate(lines):
            for dx, ch in enumerate(row):
                if ch in colours:
                    self.set(x + dx, y + dy, colours[ch])
        return self

    def blit(self, other: "Grid", dx: int = 0, dy: int = 0) -> "Grid":
        for (x, y), c in other.px.items():
            self.px[x + dx, y + dy] = c
        return self

    def outline(self, c: str) -> "Grid":
        """Add a one-pixel outline around everything drawn so far."""
        edge = {
            (x + dx, y + dy)
            for x, y in self.px
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        }
        for p in edge - self.px.keys():
            self.px[p] = c
        return self

    def scale2x(self) -> "Grid":
        """Double the resolution with the classic Scale2x rule, which rounds corners."""
        out, g = Grid(), self.px.get
        xs = [p[0] for p in self.px]
        ys = [p[1] for p in self.px]
        for y in range(min(ys) - 1, max(ys) + 2):
            for x in range(min(xs) - 1, max(xs) + 2):
                p, a, b, c, d = g((x, y)), g((x, y - 1)), g((x + 1, y)), g((x - 1, y)), g((x, y + 1))
                quad = (
                    a if c == a and c != d and a != b else p,
                    b if a == b and a != c and b != d else p,
                    c if d == c and d != b and c != a else p,
                    d if b == d and b != a and d != c else p,
                )
                for i, q in enumerate(quad):
                    if q:
                        out.set(2 * x + i % 2, 2 * y + i // 2, q)
        return out

    def svg(self, unit: float = 1, dx: float = 0, dy: float = 0) -> str:
        """Render as one path per colour, merging pixels into maximal rectangles."""
        by_colour: dict[str, set[tuple[int, int]]] = {}
        for p, c in self.px.items():
            by_colour.setdefault(c, set()).add(p)
        out = []
        for colour, pixels in by_colour.items():
            left, d = set(pixels), []
            for x, y in sorted(pixels, key=lambda p: (p[1], p[0])):
                if (x, y) not in left:
                    continue
                w = 1
                while (x + w, y) in left:
                    w += 1
                h = 1
                while all((x + i, y + h) in left for i in range(w)):
                    h += 1
                left -= {(x + i, y + j) for i in range(w) for j in range(h)}
                X, Y, W, H = (fmt(float(v)) for v in (x * unit + dx, y * unit + dy, w * unit, h * unit))
                d.append(f"M{X} {Y}h{W}v{H}h-{W}z")
            out.append(f'<path fill="{colour}" d="{"".join(d)}"/>')
        return "".join(out)


class Svg:
    """Collects markup and animations, then writes a self-contained file."""

    def __init__(self, width: int, height: int, title: str, desc: str = "") -> None:
        self.w, self.h, self.title, self.desc = width, height, title, desc
        self.defs: list[str] = []
        self.body: list[str] = []
        self._frames: dict[str, str] = {}
        self._rules: dict[str, str] = {}

    def add(self, *parts: str) -> "Svg":
        self.body.extend(parts)
        return self

    def anim(
        self,
        frames: list[tuple[float, str]],
        dur: float,
        delay: float = 0,
        timing: str = "linear",
        repeat: str = "infinite",
        extra: str = "",
    ) -> str:
        """Register keyframes [(percent, css), ...] and return a class that plays them."""
        body = "".join(f"{fmt(float(p))}%{{{css}}}" for p, css in frames)
        k = self._frames.setdefault(body, f"k{len(self._frames)}")
        rule = f"animation:{k} {fmt(float(dur))}s {timing} {fmt(float(delay))}s {repeat};{extra}"
        return self._rules.setdefault(rule, f"a{len(self._rules)}")

    def blink(self, dur: float, off: float, length: float, low: float = 0, delay: float = 0) -> str:
        """Visible normally; drops to `low` opacity from `off`% for `length`%."""
        return self.anim(
            [(0, "opacity:1"), (off, f"opacity:{low}"), (off + length, "opacity:1"), (100, "opacity:1")],
            dur, delay, "step-end",
        )

    def flash(self, dur: float, on: float, length: float, delay: float = 0) -> str:
        """Hidden normally; shown from `on`% for `length`%. Pair with opacity="0"."""
        return self.anim(
            [(0, "opacity:0"), (on, "opacity:1"), (on + length, "opacity:0"), (100, "opacity:0")],
            dur, delay, "step-end",
        )

    def appear(self, t: float, total: float) -> str:
        """Hidden until `t` seconds into a `total`-second loop, then visible."""
        p = 100 * t / total
        return self.anim([(0, "opacity:0"), (p, "opacity:1"), (100, "opacity:1")], total, 0, "step-end")

    def render(self) -> str:
        css = "".join(f"@keyframes {k}{{{b}}}" for b, k in self._frames.items())
        css += "".join(f".{c}{{{r}}}" for r, c in self._rules.items())
        css += "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        desc = f"<desc>{escape(self.desc)}</desc>" if self.desc else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img">'
            f"<title>{escape(self.title)}</title>{desc}<style>{css}</style>"
            f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n'
        )

    def save(self, relative: str) -> None:
        path = ASSETS / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        text = self.render()
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8", newline="\n")
        print(f"{len(text.encode()) / 1024:7.1f} KB  assets/{relative}")


def g(content: str, cls: str = "", x: float = 0, y: float = 0, attrs: str = "") -> str:
    """Group with a position and an animation class.

    CSS transforms replace the transform attribute, so the two live on separate groups.
    """
    if cls or attrs:
        content = f'<g{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{" " + attrs if attrs else ""}>{content}</g>'
    return f'<g transform="translate({fmt(float(x))} {fmt(float(y))})">{content}</g>' if x or y else content


def text(x: float, y: float, s: str, size: float, fill: str = TEXT, weight: int = 400,
         anchor: str = "start", cls: str = "") -> str:
    """Monospace text. Advance width is at most 0.62em in every font of the stack."""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    w = f' font-weight="{weight}"' if weight != 400 else ""
    c = f' class="{cls}"' if cls else ""
    return (f'<text x="{fmt(float(x))}" y="{fmt(float(y))}" font-family="{MONO}" font-size="{fmt(float(size))}" '
            f'fill="{fill}"{w}{a}{c} xml:space="preserve">{escape(s)}</text>')


def rrect(x: float, y: float, w: float, h: float, fill: str, r: float = 0, stroke: str = "", sw: float = 2,
          extra: str = "") -> str:
    s = f' stroke="{stroke}" stroke-width="{fmt(float(sw))}"' if stroke else ""
    rr = f' rx="{fmt(float(r))}"' if r else ""
    return (f'<rect x="{fmt(float(x))}" y="{fmt(float(y))}" width="{fmt(float(w))}" height="{fmt(float(h))}"'
            f'{rr} fill="{fill}"{s}{" " + extra if extra else ""}/>')


def notched(x: float, y: float, w: float, h: float, s: float = 4) -> str:
    """Path data for a rectangle with stepped pixel corners, the shared panel silhouette."""
    a = (f"h{fmt(float(w - 6 * s))}v{fmt(float(s))}h{fmt(float(s))}v{fmt(float(s))}h{fmt(float(s))}"
         f"v{fmt(float(s))}h{fmt(float(s))}")
    v = fmt(float(h - 6 * s))
    return (f"M{fmt(float(x + 3 * s))} {fmt(float(y))}{a}v{v}h-{s}v{s}h-{s}v{s}h-{s}h-{fmt(float(w - 6 * s))}"
            f"v-{s}h-{s}v-{s}h-{s}v-{s}h-{s}v-{v}h{s}v-{s}h{s}v-{s}h{s}z")


CRISP = 'shape-rendering="crispEdges"'
