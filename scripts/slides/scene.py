"""Scene model for the slide deck: shapes, groups and animation steps on a 1280 x 720 canvas.

One scene is rendered twice: as native, editable PowerPoint shapes with a real animation timeline (``pptx_out.py``) and as
animated SVG (``svg_out.py``). Keeping one description is what keeps the two in step.
"""

from __future__ import annotations

import json
import math
import re
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

W, H = 1280, 720
ASSETS = Path(__file__).resolve().parents[2] / "docs" / "slides" / "assets"

# The palette comes from the project poster (evergreen, teal, mint). Colour carries meaning in exactly three places:
# red = wrong value, amber = suspect or still open, green = verified.
COLORS = {
    "ink": "12231F",  # text on light
    "paper": "F8FAF8",  # light background
    "ever": "12332C",  # dark background
    "white": "FFFFFF",
    "teal": "1A6C5B",  # brand; verified
    "mint": "BFE0D6",  # brand on dark
    "red": "BC3226",
    "amber": "925400",
    "muted": "4E625C",  # secondary text on light (6.3:1 on paper)
    "line": "C6D3CE",
    "mist": "E7F0EC",  # tinted surface
    "redsoft": "FBE8E5",
    "ambersoft": "FBF0DB",
    "greensoft": "DDF0E9",
    "ever2": "194239",  # raised surface on dark
    "everline": "3B6A60",
    "coral": "FF8A7A",  # wrong value on dark
    "gold": "F4BE5E",  # suspect on dark
    "fog": "A9C4BC",  # secondary text on dark
    "grey": "8A9A95",
}

SANS, HEAD, MONO = "Segoe UI", "Segoe UI Semibold", "Consolas"


@dataclass
class Node:
    id: str = ""
    name: str = ""


@dataclass
class Box(Node):
    x: float = 0
    y: float = 0
    w: float = 0
    h: float = 0
    fill: str | None = None
    stroke: str | None = None
    sw: float = 1.5
    r: float = 0
    dash: bool = False
    shadow: bool = False
    alpha: float = 1.0


@dataclass
class Oval(Node):
    cx: float = 0
    cy: float = 0
    rx: float = 0
    ry: float = 0
    fill: str | None = None
    stroke: str | None = None
    sw: float = 1.5
    dash: bool = False


@dataclass
class Path_(Node):
    """Segments are ("M", x, y), ("L", x, y), ("C", x1, y1, x2, y2, x, y) or ("Z",), in canvas units."""

    segs: list[tuple] = field(default_factory=list)
    stroke: str | None = None
    fill: str | None = None
    sw: float = 2
    dash: bool = False
    arrow: bool = False


@dataclass
class Text(Node):
    """``lines`` is a list of paragraphs; a paragraph is a string or a list of (text, {color, bold, font, size}) runs."""

    x: float = 0
    y: float = 0
    lines: list = field(default_factory=list)
    size: float = 20  # canvas px; points = px * 0.75
    color: str = "ink"
    font: str = SANS
    bold: bool = False
    align: str = "l"
    valign: str = "t"
    leading: float = 1.0
    w: float = 0  # box width; 0 = measured


@dataclass
class Image(Node):
    x: float = 0
    y: float = 0
    w: float = 0
    h: float = 0
    src: str = ""
    crop: tuple[float, float, float, float] = (0, 0, 1, 1)  # l, t, r, b as fractions of the source
    r: float = 0
    stroke: str | None = None
    alt: str = ""
    shadow: bool = False


@dataclass
class Group(Node):
    items: list[Node] = field(default_factory=list)


@dataclass
class Fx:
    target: str
    kind: str  # fade | wipe | draw | pop | rise | travel | out
    at: int = 0  # ms from the start of the step
    dur: int = 500
    direction: str = "l"  # wipe: side it starts from
    path: list[tuple] | None = None  # travel: segments relative to the resting position
    repeat: bool = False


@dataclass
class Step:
    click: bool
    fx: list[Fx] = field(default_factory=list)
    cue: str = ""  # what the presenter says at this click


class Slide:
    def __init__(self, key: str, title: str, *, dark: bool = False, seconds: int, speaker: str, covers: str,
                 notes: str, if_asked: str = "", title_at: tuple[float, float, float] | None = None) -> None:
        self.key, self.title, self.dark = key, title, dark
        self.seconds, self.speaker, self.covers = seconds, speaker, covers
        self.notes, self.if_asked = notes, if_asked
        self.title_at = title_at  # (x, y, size) for slides that place their own headline; these carry no footer
        self.items: list[Node] = []
        self.steps: list[Step] = []
        self._stack: list[list[Node]] = [self.items]
        self._n = 0
        self.title_id = f"{key}-title"

    # building ---------------------------------------------------------------------------------------------------------
    def _add(self, node: Node) -> str:
        self._n += 1
        node.id = node.id or f"{self.key}-{self._n}"
        node.name = node.name or node.id
        self._stack[-1].append(node)
        return node.id

    @contextmanager
    def group(self, name: str) -> Iterator[str]:
        g = Group(id=f"{self.key}-{name}", name=name)
        self._stack[-1].append(g)
        self._stack.append(g.items)
        yield g.id
        self._stack.pop()

    def box(self, x, y, w, h, **k) -> str:
        return self._add(Box(x=x, y=y, w=w, h=h, **k))

    def oval(self, cx, cy, r, ry=None, **k) -> str:
        return self._add(Oval(cx=cx, cy=cy, rx=r, ry=ry or r, **k))

    def path(self, segs, **k) -> str:
        return self._add(Path_(segs=segs, **k))

    def line(self, x1, y1, x2, y2, **k) -> str:
        return self._add(Path_(segs=[("M", x1, y1), ("L", x2, y2)], **k))

    def text(self, x, y, lines, **k) -> str:
        if isinstance(lines, str):
            lines = [lines]
        return self._add(Text(x=x, y=y, lines=lines, **k))

    def image(self, x, y, w, h, src, **k) -> str:
        return self._add(Image(x=x, y=y, w=w, h=h, src=src, **k))

    def icon(self, name, cx, cy, size, color="teal", sw=None) -> str:
        return self._add(Path_(segs=icon_path(name, cx - size / 2, cy - size / 2, size), stroke=color,
                               sw=sw or max(1.6, size / 13), name=f"icon {name}"))

    # animating --------------------------------------------------------------------------------------------------------
    def auto(self) -> None:
        self.steps.append(Step(False))

    def click(self, cue: str = "") -> None:
        self.steps.append(Step(True, cue=cue))

    def fx(self, target: str, kind: str, at: int = 0, dur: int = 500, **k) -> None:
        self.steps[-1].fx.append(Fx(target, kind, at, dur, **k))


# geometry -------------------------------------------------------------------------------------------------------------

_ICONS = json.loads((ASSETS / "icons-lucide.json").read_text(encoding="utf-8"))


def _arc(x1, y1, rx, ry, phi, large, sweep, x2, y2) -> list[tuple]:
    """SVG elliptical arc to cubic Bezier segments (SVG 1.1, appendix F.6)."""
    if rx == 0 or ry == 0:
        return [("L", x2, y2)]
    rx, ry = abs(rx), abs(ry)
    ph = math.radians(phi)
    cp, sp = math.cos(ph), math.sin(ph)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    xp, yp = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = xp * xp / (rx * rx) + yp * yp / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * yp * yp - ry * ry * xp * xp
    co = math.sqrt(max(0, num / (rx * rx * yp * yp + ry * ry * xp * xp))) * (-1 if large == sweep else 1)
    cxp, cyp = co * rx * yp / ry, -co * ry * xp / rx
    cx, cy = cp * cxp - sp * cyp + (x1 + x2) / 2, sp * cxp + cp * cyp + (y1 + y2) / 2
    t1 = math.atan2((yp - cyp) / ry, (xp - cxp) / rx)
    dt = math.atan2((-yp - cyp) / ry, (-xp - cxp) / rx) - t1
    if sweep and dt < 0:
        dt += 2 * math.pi
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    n = max(1, math.ceil(abs(dt) / (math.pi / 2) - 1e-9))
    out, d = [], dt / n
    k = 4 / 3 * math.tan(d / 4)

    def pt(a, b):
        return cp * rx * a - sp * ry * b + cx, sp * rx * a + cp * ry * b + cy

    for i in range(n):
        a, b = t1 + i * d, t1 + (i + 1) * d
        c1 = pt(math.cos(a) - k * math.sin(a), math.sin(a) + k * math.cos(a))
        c2 = pt(math.cos(b) + k * math.sin(b), math.sin(b) - k * math.cos(b))
        out.append(("C", *c1, *c2, *pt(math.cos(b), math.sin(b))))
    return out


_TOK = re.compile(r"[a-zA-Z]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def parse_d(d: str) -> list[tuple]:
    """SVG path data to absolute M, L, C and Z segments."""
    # Arc flags may be written without separators ("a2 2 0 012 2"), so they are read digit by digit.
    toks, i, cmd, out = [], 0, "", []
    pos = 0
    while pos < len(d):
        m = _TOK.search(d, pos)
        if not m:
            break
        t = m.group()
        if t.isalpha():
            cmd, i = t, 0
        elif cmd in "aA" and i % 7 in (3, 4) and len(t) > 1:
            t = t[0]
            m = None
        toks.append(t)
        if not t.isalpha():
            i += 1
        pos = (d.index(t, pos) + 1) if m is None else m.end()
    x = y = sx = sy = 0.0
    lcx = lcy = None
    k = 0
    cmd = ""

    def take(n):
        nonlocal k
        v = [float(q) for q in toks[k:k + n]]
        k += n
        return v

    while k < len(toks):
        if toks[k].isalpha():
            cmd = toks[k]
            k += 1
            if out and out[-1][0] == "Z" and cmd not in "mM":
                out.append(("M", sx, sy))  # PowerPoint needs an explicit start after a closed subpath
            if cmd in "zZ":
                out.append(("Z",))
                x, y = sx, sy
                continue
        rel, c = cmd.islower(), cmd.upper()
        ox, oy = (x, y) if rel else (0, 0)
        new_lc = (None, None)
        if c == "M":
            a, b = take(2)
            x, y = a + ox, b + oy
            sx, sy = x, y
            out.append(("M", x, y))
            cmd = "l" if rel else "L"
        elif c == "L":
            a, b = take(2)
            x, y = a + ox, b + oy
            out.append(("L", x, y))
        elif c == "H":
            x = take(1)[0] + ox
            out.append(("L", x, y))
        elif c == "V":
            y = take(1)[0] + oy
            out.append(("L", x, y))
        elif c in "CS":
            if c == "C":
                a, b, e, f, g, h = take(6)
                c1 = (a + ox, b + oy)
            else:
                e, f, g, h = take(4)
                c1 = (2 * x - lcx, 2 * y - lcy) if lcx is not None else (x, y)
            c2 = (e + ox, f + oy)
            x, y = g + ox, h + oy
            out.append(("C", *c1, *c2, x, y))
            new_lc = c2
        elif c == "Q":
            a, b, g, h = take(4)
            q, p2 = (a + ox, b + oy), (g + ox, h + oy)
            out.append(("C", x + 2 / 3 * (q[0] - x), y + 2 / 3 * (q[1] - y), p2[0] + 2 / 3 * (q[0] - p2[0]),
                        p2[1] + 2 / 3 * (q[1] - p2[1]), *p2))
            x, y = p2
        elif c == "A":
            rx, ry, phi, la, swp, a, b = take(7)
            out += _arc(x, y, rx, ry, phi, int(la), int(swp), a + ox, b + oy)
            x, y = a + ox, b + oy
        else:
            raise ValueError(f"unsupported path command {cmd} in {d}")
        lcx, lcy = new_lc
    return out


def rounded(x, y, w, h, r) -> list[tuple]:
    if r <= 0:
        return [("M", x, y), ("L", x + w, y), ("L", x + w, y + h), ("L", x, y + h), ("Z",)]
    return parse_d(f"M{x + r} {y}H{x + w - r}A{r} {r} 0 0 1 {x + w} {y + r}V{y + h - r}A{r} {r} 0 0 1 {x + w - r} {y + h}"
                   f"H{x + r}A{r} {r} 0 0 1 {x} {y + h - r}V{y + r}A{r} {r} 0 0 1 {x + r} {y}Z")


def transform(segs, s, dx, dy) -> list[tuple]:
    return [(q[0], *[v * s + (dx if i % 2 == 0 else dy) for i, v in enumerate(q[1:])]) for q in segs]


def icon_path(name: str, x: float, y: float, size: float) -> list[tuple]:
    segs: list[tuple] = []
    for tag, a in _ICONS[name]:
        f = {k: float(v) for k, v in a.items() if k != "d" and k != "points" and re.fullmatch(r"[-\d.]+", str(v))}
        if tag == "path":
            segs += parse_d(a["d"])
        elif tag in ("circle", "ellipse"):
            rx, ry = f.get("r", f.get("rx", 0)), f.get("r", f.get("ry", 0))
            cx, cy = f["cx"], f["cy"]
            segs += parse_d(f"M{cx - rx} {cy}A{rx} {ry} 0 1 1 {cx + rx} {cy}A{rx} {ry} 0 1 1 {cx - rx} {cy}Z")
        elif tag == "rect":
            segs += rounded(f.get("x", 0), f.get("y", 0), f["width"], f["height"], f.get("rx", 0))
        elif tag == "line":
            segs += [("M", f["x1"], f["y1"]), ("L", f["x2"], f["y2"])]
        elif tag in ("polyline", "polygon"):
            p = [float(v) for v in re.findall(r"[-\d.]+", a["points"])]
            pts = list(zip(p[::2], p[1::2], strict=True))
            segs += [("M" if i == 0 else "L", *q) for i, q in enumerate(pts)]
            if tag == "polygon":
                segs.append(("Z",))
    return transform(segs, size / 24, x, y)


def sample(segs, n: int = 24) -> list[tuple[float, float]]:
    """Points along a path; used for bounding boxes, motion paths and clip regions."""
    pts, cur = [], (0.0, 0.0)
    for q in segs:
        if q[0] in "ML":
            cur = (q[1], q[2])
            pts.append(cur)
        elif q[0] == "C":
            x0, y0 = cur
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                pts.append((u**3 * x0 + 3 * u * u * t * q[1] + 3 * u * t * t * q[3] + t**3 * q[5],
                            u**3 * y0 + 3 * u * u * t * q[2] + 3 * u * t * t * q[4] + t**3 * q[6]))
            cur = (q[5], q[6])
    return pts


def bounds(node: Node) -> tuple[float, float, float, float]:
    if isinstance(node, Box | Image):
        return node.x, node.y, node.x + node.w, node.y + node.h
    if isinstance(node, Oval):
        return node.cx - node.rx, node.cy - node.ry, node.cx + node.rx, node.cy + node.ry
    if isinstance(node, Path_):
        p = sample(node.segs)
        return min(a for a, _ in p), min(b for _, b in p), max(a for a, _ in p), max(b for _, b in p)
    if isinstance(node, Text):
        return text_box(node)
    assert isinstance(node, Group)
    bs = [bounds(i) for i in node.items]
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)


# text metrics ---------------------------------------------------------------------------------------------------------

_FONT_FILES = {(SANS, False): "segoeui.ttf", (SANS, True): "segoeuib.ttf", (HEAD, False): "seguisb.ttf",
               (HEAD, True): "segoeuib.ttf", (MONO, False): "consola.ttf", (MONO, True): "consolab.ttf"}
_cache: dict = {}
# Line height and ascent as fractions of the font size (from the fonts' own tables).
LINE = {SANS: 1.33, HEAD: 1.33, MONO: 1.17}
ASC = {SANS: 1.079, HEAD: 1.079, MONO: 0.905}


def runs_of(t: Text, para) -> list[tuple[str, dict]]:
    base = {"color": t.color, "bold": t.bold, "font": t.font, "size": t.size}
    runs = [(para, {})] if isinstance(para, str) else para
    return [(s.replace("'", "’"), {**base, **o}) for s, o in runs]


def run_width(s: str, o: dict) -> float:
    from PIL import ImageFont

    key = (_FONT_FILES[(o["font"], bool(o["bold"]))], 200)
    if key not in _cache:
        _cache[key] = ImageFont.truetype("C:/Windows/Fonts/" + key[0], key[1])
    return _cache[key].getlength(s) * o["size"] / 200


def line_widths(t: Text) -> list[float]:
    return [sum(run_width(s, o) for s, o in runs_of(t, p)) for p in t.lines]


def line_heights(t: Text) -> list[float]:
    return [max(LINE[o["font"]] * o["size"] for _, o in runs_of(t, p)) * t.leading for p in t.lines]


def text_box(t: Text) -> tuple[float, float, float, float]:
    w = t.w or max(line_widths(t)) + 4
    h = sum(line_heights(t))
    x = t.x if t.align == "l" else t.x - w / 2 if t.align == "c" else t.x - w
    y = t.y if t.valign == "t" else t.y - h / 2 if t.valign == "m" else t.y - h
    return x, y, x + w, y + h


def walk(items: list[Node]) -> Iterator[Node]:
    for n in items:
        yield n
        if isinstance(n, Group):
            yield from walk(n.items)
