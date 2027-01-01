"""The goblin. One sprite definition, drawn as separate layers so scenes can animate it.

Coordinates: 52 px wide, mirrored around the line between x=25 and x=26. The head
spans y=2..21 and the hoodie continues below it.
"""

from .core import CYAN, LAVENDER, MIDNIGHT, MINT, PURPLE, Grid

INK = "#0A0D1C"
SKIN, LIGHT, SHADE, DEEP = MINT, "#B5F8D9", "#3DB68B", "#23886A"
HOOD, HOOD_LIGHT, HOOD_SHADE = PURPLE, LAVENDER, "#6036C4"
EYE, CHEEK, TOOTH = "#FFF9E0", "#F2A58E", "#FFF9E0"

HEAD_ROWS = [6, 9, 11, 12, 13, 13, 14, 14, 14, 14, 14, 14, 13, 13, 12, 11, 10, 8, 6]
EAR_ROWS = {5: (23, 25), 6: (20, 25), 7: (17, 24), 8: (14, 23), 9: (14, 22), 10: (14, 21), 11: (14, 20),
            12: (14, 18), 13: (14, 17), 14: (13, 15)}
WIDTH = 52


def _both(grid: Grid, o: int, y: int, c: str) -> None:
    """Paint a pixel at offset `o` from the centre line, on both sides."""
    grid.set(26 + o, y, c).set(25 - o, y, c)


def _span(grid: Grid, a: int, b: int, y: int, c: str) -> None:
    for o in range(a, b + 1):
        _both(grid, o, y, c)


def head(headphones: bool = False) -> Grid:
    h = Grid()
    for y, (a, b) in EAR_ROWS.items():
        _span(h, a, b, y, SKIN)
    for i, half in enumerate(HEAD_ROWS):
        _span(h, 0, half - 1, 3 + i, SKIN)
    # Ear hollows, then light from the upper left and shade along the lower right.
    for y, (a, b) in {7: (19, 21), 8: (16, 20), 9: (16, 19), 10: (16, 18), 11: (16, 17)}.items():
        _span(h, a, b, y, SHADE)
    for i, half in enumerate(HEAD_ROWS):
        y = 3 + i
        if i < 8:
            h.set(25 - half + 1, y, LIGHT)
            if i < 3:
                h.rect(26 - half, y, 4 - i, 1, LIGHT)
        if i > 4:
            h.rect(26 + half - (2 if i < 13 else 3), y, 2 if i < 13 else 3, 1, SHADE)
        if i > 15:
            _span(h, 0, half - 1, y, SHADE)
    for x in range(1, 6):
        h.set(x - 1, 5 + x // 3, LIGHT)
    # Identifying marks: a dark tuft, a notch in one ear, a gold ring in the other
    for y, x0, w in ((3, 21, 10), (2, 22, 9), (1, 22, 3), (1, 27, 4), (0, 22, 1), (0, 29, 3), (-1, 31, 2)):
        h.rect(x0, y, w, 1, DEEP)
    h.rect(23, 3, 1, 2, DEEP).rect(28, 3, 1, 2, DEEP)
    for x, y in ((4, 5), (5, 5), (4, 6), (5, 6), (5, 7)):
        h.set(x, y, None)
    # Nose
    h.rect(25, 14, 2, 1, LIGHT).rect(24, 15, 4, 1, SHADE)
    h.outline(INK)
    h.rect(44, 13, 1, 3, "#FBBF24").rect(46, 12, 1, 4, "#D9920F").rect(45, 16, 1, 1, "#FBBF24").set(45, 12, "#FBBF24")
    if headphones:
        for o, y in ((0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 2), (7, 2), (8, 2), (9, 3), (10, 3),
                     (11, 4), (12, 5), (13, 6), (14, 7)):
            _both(h, o, y, "#46507A")
            _both(h, o, y - 1, INK)
        for y in range(8, 15):
            _span(h, 13, 16, y, "#2B3357")
            _both(h, 17, y, INK)
        for y in range(9, 14):
            _both(h, 15, y, CYAN if y in (10, 11, 12) else "#46507A")
        _span(h, 13, 16, 7, INK)
        _span(h, 13, 16, 15, INK)
    return h


def face(mood: str = "calm", look: int = 0) -> Grid:
    """Eyes, brows and mouth. `look` shifts the pupils horizontally."""
    f = Grid()
    closed = mood in ("blink", "sleep", "happy", "cry")
    for side in (0, 1):
        x0 = 15 if side == 0 else 31  # left edge of a 6 px wide eye
        if closed:
            f.rect(x0, 10, 6, 5, SKIN)
            if mood == "happy":
                f.rect(x0, 12, 1, 2, INK).rect(x0 + 1, 11, 4, 1, INK).rect(x0 + 5, 12, 1, 2, INK)
            else:
                f.rect(x0, 13, 6, 1, INK).set(x0, 12, SHADE).set(x0 + 5, 12, SHADE)
        else:
            f.rect(x0, 10, 6, 5, EYE).set(x0, 14, SKIN).set(x0 + 5, 14, SKIN)
            f.rect(x0, 9, 6, 1, INK)
            px = x0 + 2 + look
            if mood == "furious":
                f.rect(px, 12, 2, 2, INK)
            else:
                f.rect(px, 11, 3, 4, INK).set(px, 11, "#FFFFFF")
            if mood == "bored":
                f.rect(x0, 10, 6, 2, SHADE).rect(x0, 12, 6, 1, INK).rect(px, 13, 3, 2, INK)
            if mood in ("annoyed", "furious"):
                inner = 1 if side == 0 else -1
                for i in range(7):
                    bx = (x0 if side == 0 else x0 + 5) + i * inner
                    by = 8 + (i + 1) // 2
                    f.rect(bx, by, 1, 2, INK)
                    for yy in range(9, by):
                        f.set(bx, yy, SKIN)
    if mood in ("calm", "blink"):
        f.rect(21, 18, 9, 1, INK).set(30, 17, INK).rect(28, 16, 1, 2, TOOTH).set(22, 17, TOOTH)
    elif mood == "happy":
        f.rect(20, 17, 12, 1, INK).rect(21, 18, 10, 1, "#7A2E4D").rect(23, 19, 6, 1, INK)
        f.set(21, 18, TOOTH).set(30, 18, TOOTH)
    elif mood == "sleep":
        f.rect(24, 18, 4, 1, INK)
    elif mood == "bored":
        f.rect(22, 18, 8, 1, INK)
    elif mood == "annoyed":
        f.rect(21, 18, 10, 1, INK).set(20, 19, INK).set(31, 19, INK).set(22, 17, TOOTH).set(29, 17, TOOTH)
    elif mood == "furious":
        f.rect(20, 17, 12, 3, INK)
        for x in range(21, 31, 2):
            f.set(x, 17, TOOTH).set(x + 1, 19, TOOTH)
    elif mood == "cry":
        f.rect(22, 18, 8, 1, INK).set(21, 19, INK).set(30, 19, INK)
        for x in (16, 34):
            f.rect(x, 15, 2, 5, "#8BE3FF").set(x, 15, "#FFFFFF")
    cheek = "#F0677A" if mood == "furious" else CHEEK
    f.rect(13, 16, 3, 1, cheek).rect(36, 16, 3, 1, cheek)
    return f


def body(height: int = 18) -> Grid:
    """Hoodie torso, top edge tucked under the chin."""
    b = Grid()
    for i in range(height):
        half = min(17, 12 + i) if i < 6 else 17
        _span(b, 0, half - 1, 20 + i, HOOD)
        b.rect(26 - half, 20 + i, 2, 1, HOOD_LIGHT)
        b.rect(26 + half - 4, 20 + i, 4, 1, HOOD_SHADE)
    # Hood bunched around the neck
    for y, half, c in ((20, 13, HOOD_LIGHT), (21, 13, HOOD), (22, 12, HOOD), (23, 9, HOOD_SHADE), (24, 5, HOOD_SHADE)):
        _span(b, 0, half - 1, y, c)
    if height > 11:  # drawstrings
        b.rect(20, 24, 1, 6, "#DDD3FF").rect(31, 24, 1, 5, "#DDD3FF").set(20, 30, MINT).set(31, 29, MINT)
    return b.outline(INK)


def arm(side: int) -> Grid:
    """A sleeve reaching forward with a small paw. side: 0 left, 1 right."""
    a = Grid()
    a.rect(0, 0, 9, 4, HOOD).rect(0, 0, 9, 1, HOOD_LIGHT).rect(1, 4, 7, 1, HOOD_SHADE)
    a.rect(2, 5, 6, 2, SKIN).rect(2, 7, 2, 1, SHADE).rect(5, 7, 1, 1, SHADE).rect(7, 7, 1, 1, SHADE)
    a.outline(INK)
    if side:
        flipped = Grid()
        for (x, y), c in a.px.items():
            flipped.set(8 - x, y, c)
        return flipped
    return a


def bust(mood: str = "calm", look: int = 0, headphones: bool = False, height: int = 14) -> Grid:
    """Flattened body, head and face, for scenes that do not animate the parts."""
    return Grid().blit(body(height)).blit(head(headphones)).blit(face(mood, look))


_WALK_TOP = """
......g.g.......
.....ggggggg....
....llggggggg...
g..lgggggggggg..
gggggggggggwwg..
.gGGggggggwkkg..
..GGggggggwkkgg.
...GGggggggggg..
.....Gggggkkkg..
......GGggggg...
.....iihhhhhh...
....ihhhhhhhH...
....hHhhhhhgg...
....hHHhhhhgg...
....hhhhhhhhH...
"""
_LEGS = ["....dd....dd....\n...kkk....kkk...", ".....dd..dd.....\n.....kkk.kkk....",
         "......ddd.......\n......kkkk......", ".....dd..dd.....\n....kkk..kkk...."]


def walker(frame: int) -> Grid:
    """Small side view for walking across things. Frames 0..3."""
    c = {"g": SKIN, "l": LIGHT, "G": SHADE, "d": DEEP, "w": EYE, "k": INK, "h": HOOD, "i": HOOD_LIGHT, "H": HOOD_SHADE}
    top = _WALK_TOP.strip("\n").split("\n")
    w = Grid().art(0, 1 if frame % 2 else 0, top, c).art(0, 15, _LEGS[frame], {"d": DEEP, "k": "#2B3357"})
    return w.outline(MIDNIGHT)
