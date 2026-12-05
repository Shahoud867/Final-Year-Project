"""Render the scenes as animated SVG: one self-playing file per slide, and one offline HTML deck that presents them.

The animation is CSS inside the SVG, so the files play in any current browser without a script or a network connection.
"""

from __future__ import annotations

import base64
import html
import io
import json
from pathlib import Path

from PIL import Image as PilImage

from . import scene as sc
from .pptx_out import TITLE, TITLE_PX
from .scene import ASC, ASSETS, COLORS, HEAD, LINE, MONO, SANS, Box, Fx, Group, H, Image, Oval, Path_, Slide, Text, W

FACE = {SANS: ("'Segoe UI',system-ui,-apple-system,Roboto,Arial,sans-serif", 400),
        HEAD: ("'Segoe UI Semibold','Segoe UI',system-ui,-apple-system,Roboto,Arial,sans-serif", 600),
        MONO: ("Consolas,Menlo,'DejaVu Sans Mono',monospace", 400)}

KEYFRAMES = """
@keyframes g-fade{from{opacity:0}to{opacity:1}}
@keyframes g-out{from{opacity:1}to{opacity:0}}
@keyframes g-rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
@keyframes g-pop{from{opacity:0;transform:scale(.7)}to{opacity:1;transform:none}}
@keyframes g-wl{0%{opacity:1;clip-path:inset(-30px 100% -30px -30px)}100%{opacity:1;clip-path:inset(-30px)}}
@keyframes g-wr{0%{opacity:1;clip-path:inset(-30px -30px -30px 100%)}100%{opacity:1;clip-path:inset(-30px)}}
@keyframes g-wt{0%{opacity:1;clip-path:inset(-30px -30px 100% -30px)}100%{opacity:1;clip-path:inset(-30px)}}
@keyframes g-wb{0%{opacity:1;clip-path:inset(100% -30px -30px -30px)}100%{opacity:1;clip-path:inset(-30px)}}
@keyframes g-draw{from{opacity:1;stroke-dashoffset:1}to{opacity:1;stroke-dashoffset:0}}
.pop{transform-box:fill-box;transform-origin:center}
svg.still .fx,svg.still .fx *{opacity:1!important;animation:none!important;stroke-dasharray:none}
svg.still .fx.gone{opacity:0!important}
svg.still .dash{stroke-dasharray:6 5!important}
"""
EASE = "cubic-bezier(.22,.8,.3,1)"


def n(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def d_of(segs) -> str:
    return "".join(q[0] + " ".join(n(v) for v in q[1:]) for q in segs)


def hexc(c: str | None) -> str:
    return "#" + COLORS[c] if c else "none"


class SvgWriter:
    def __init__(self, spec: Slide, images: dict[str, str] | None = None) -> None:
        self.spec, self.css, self.defs = spec, [], []
        self.images = images  # None = embed; otherwise src -> symbol key, shared by the HTML deck
        self.fx: dict[str, list[tuple[int, Fx]]] = {}
        for k, st in enumerate(spec.steps):
            for f in st.fx:
                self.fx.setdefault(f.target, []).append((k, f))

    # shapes -----------------------------------------------------------------------------------------------------------
    def stroke(self, s, sw, dash=False) -> str:
        if not s:
            return ' stroke="none"'
        return f' stroke="{hexc(s)}" stroke-width="{n(sw)}" stroke-linecap="round" stroke-linejoin="round"' + (' class="dash" stroke-dasharray="6 5"' if dash else "")

    def shape(self, node, drawn: bool = False) -> str:
        if isinstance(node, Group):
            return "".join(self.render(i) for i in node.items)
        if isinstance(node, Box):
            sh = ' filter="url(#soft)"' if node.shadow else ""
            op = f' fill-opacity="{node.alpha}"' if node.alpha < 1 else ""
            return (f'<rect x="{n(node.x)}" y="{n(node.y)}" width="{n(node.w)}" height="{n(node.h)}" rx="{n(min(node.r, node.h / 2, node.w / 2))}" '
                    f'fill="{hexc(node.fill)}"{op}{self.stroke(node.stroke, node.sw, node.dash)}{sh}/>')
        if isinstance(node, Oval):
            return (f'<ellipse cx="{n(node.cx)}" cy="{n(node.cy)}" rx="{n(node.rx)}" ry="{n(node.ry)}" fill="{hexc(node.fill)}"'
                    f"{self.stroke(node.stroke, node.sw, node.dash)}/>")
        if isinstance(node, Path_):
            segs, head = list(node.segs), ""
            if node.arrow:
                pts = sc.sample(segs)
                (x0, y0), (x1, y1) = pts[-2], pts[-1]
                ln = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 or 1
                ux, uy, a = (x1 - x0) / ln, (y1 - y0) / ln, 3.6 * node.sw + 2
                bx, by = x1 - ux * a, y1 - uy * a
                head = (f'<path class="head" d="M{n(x1)} {n(y1)}L{n(bx - uy * a * .5)} {n(by + ux * a * .5)}L{n(bx + uy * a * .5)} {n(by - ux * a * .5)}Z" '
                        f'fill="{hexc(node.stroke)}"/>')
                segs[-1] = (*segs[-1][:-2], bx + ux, by + uy)
            extra = ' class="drawn" pathLength="1"' if drawn else ""
            st = self.stroke(node.stroke, node.sw, node.dash and not drawn)
            return f'<path d="{d_of(segs)}" fill="{hexc(node.fill)}"{st}{extra}/>{head}'
        if isinstance(node, Image):
            return self.image(node)
        assert isinstance(node, Text)
        return self.text(node)

    def image(self, node: Image) -> str:
        left, top, right, bottom = node.crop
        iw, ih = node.w / (right - left), node.h / (bottom - top)
        cid = f"c-{node.id}"
        self.defs.append(f'<clipPath id="{cid}"><rect x="{n(node.x)}" y="{n(node.y)}" width="{n(node.w)}" height="{n(node.h)}" rx="{n(node.r)}"/></clipPath>')
        href = data_uri(node.src, round(iw * 2)) if self.images is None else f"#img-{self.images[node.src]}"
        pos = f'x="{n(node.x - left * iw)}" y="{n(node.y - top * ih)}" width="{n(iw)}" height="{n(ih)}"'
        pic = (f'<image href="{href}" {pos} preserveAspectRatio="none"/>' if self.images is None
               else f'<image data-img="{self.images[node.src]}" {pos} preserveAspectRatio="none"/>')
        sh = f'<rect x="{n(node.x)}" y="{n(node.y)}" width="{n(node.w)}" height="{n(node.h)}" rx="{n(node.r)}" fill="#fff" filter="url(#soft)"/>' if node.shadow else ""
        fr = (f'<rect x="{n(node.x)}" y="{n(node.y)}" width="{n(node.w)}" height="{n(node.h)}" rx="{n(node.r)}" fill="none"{self.stroke(node.stroke, 1.25)}/>'
              if node.stroke else "")
        return f'{sh}<g clip-path="url(#{cid})" role="img" aria-label="{html.escape(node.alt)}">{pic}</g>{fr}'

    def text(self, node: Text) -> str:
        x1, y1, x2, _ = sc.text_box(node)
        ax, anchor = {"l": (x1, "start"), "c": ((x1 + x2) / 2, "middle"), "r": (x2, "end")}[node.align]
        out, y = "", y1
        for para, lh in zip(node.lines, sc.line_heights(node), strict=True):
            runs = sc.runs_of(node, para)
            big = max(runs, key=lambda r: r[1]["size"])[1]
            base = y + lh - (LINE[big["font"]] - ASC[big["font"]]) * big["size"] * node.leading
            y += lh
            spans = ""
            for s, o in runs:
                fam, wt = FACE[o["font"]]
                wt = 700 if o["bold"] else wt
                spans += (f'<tspan style="font-family:{fam};font-weight:{wt}" font-size="{n(o["size"])}" fill="{hexc(o["color"])}">{html.escape(s, quote=False)}</tspan>')
            out += f'<text x="{n(ax)}" y="{n(base)}" text-anchor="{anchor}" xml:space="preserve">{spans}</text>'
        return out

    # animation --------------------------------------------------------------------------------------------------------
    def render(self, node) -> str:
        fxs = self.fx.get(node.id, [])
        drawn = any(f.kind == "draw" for _, f in fxs) and isinstance(node, Path_) and not node.dash
        body = self.shape(node, drawn)
        if not fxs:
            return body if not isinstance(node, Group) else f'<g id="{node.id}">{body}</g>'
        gone = any(f.kind == "out" for _, f in fxs)
        for i, (k, f) in enumerate(fxs):
            wid = f"{node.id}__{i}"
            cls = ["fx"] + (["pop"] if f.kind == "pop" else []) + (["gone"] if gone and i == 0 else [])
            hidden = f.kind not in ("out", "travel")
            if hidden:
                self.css.append(("base", f"#{wid}{{opacity:0}}"))
            if f.kind == "draw" and drawn:
                self.css.append((k, f, f"#{wid}", "g-fade", 1))
                self.css.append(("base", f"#{wid} .drawn{{stroke-dasharray:1;stroke-dashoffset:1}}#{wid} .head{{opacity:0}}"))
                self.css.append((k, f, f"#{wid} .drawn", "g-draw", f.dur))
                self.css.append((k, Fx(f.target, "fade", f.at + int(f.dur * .8), 160), f"#{wid} .head", "g-fade", 160))
            elif f.kind in ("wipe", "draw"):
                self.css.append((k, f, f"#{wid}", "g-w" + f.direction, f.dur))
            elif f.kind == "travel":
                name = f"t-{node.id}-{i}"
                p = sc.sample(f.path or [], 16)
                seg = [0.0]
                for a, b in zip(p, p[1:], strict=False):
                    seg.append(seg[-1] + ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5)
                tot = seg[-1] or 1
                fr = "".join(f"{n(s / tot * 100)}%{{transform:translate({n(x)}px,{n(y)}px)}}" for s, (x, y) in zip(seg, p, strict=True))
                self.css.append(("base", f"@keyframes {name}{{{fr}}}"))
                self.css.append((k, f, f"#{wid}", name, f.dur))
            else:
                self.css.append((k, f, f"#{wid}", {"fade": "g-fade", "rise": "g-rise", "pop": "g-pop", "out": "g-out"}[f.kind], f.dur))
            body = f'<g id="{wid}" class="{" ".join(cls)}">{body}</g>'
        return body

    def build(self, sequential: bool) -> tuple[str, str]:
        spec = self.spec
        bg = hexc("ever" if spec.dark else "paper")
        body = f'<rect width="{W}" height="{H}" fill="{bg}"/>'
        tx, ty, ts = spec.title_at or (*TITLE[:2], TITLE_PX)
        body += self.render(Text(id=spec.title_id, x=tx, y=ty, lines=[spec.title], size=ts, font=HEAD, color="white" if spec.dark else "ink", leading=.95))
        if not spec.title_at:
            body += self.text(Text(x=64, y=692, lines=["Granite · F26-060 · FYP-1 Final"], size=14, color="fog" if spec.dark else "muted", valign="m"))
        body += "".join(self.render(i) for i in spec.items)
        # In the self-playing file each step starts when the previous one has finished; in the deck it waits for a click.
        offs, t = [], 400
        for st in spec.steps:
            offs.append(t)
            t += max((f.at + (f.dur if not f.repeat else 0) for f in st.fx), default=0) + 1100
        rules = ""
        for c in self.css:
            if c[0] == "base":
                rules += c[1] + "\n"
                continue
            k, f, sel, name, dur = c
            at = f.at + (offs[k] if sequential else 0)
            ease = "linear" if f.repeat else ("ease-in-out" if f.kind == "travel" else EASE)
            rep = " infinite" if f.repeat else ""
            pre = "" if sequential else f"svg.on-{k} "
            rules += f"{pre}{sel}{{animation:{name} {dur}ms {ease} {at}ms{rep} both}}\n"
        # A target that enters and later leaves carries two wrappers, so the rules never override each other.
        defs = "".join(self.defs) + ('<filter id="soft" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="8" stdDeviation="11" '
                                     'flood-color="#12332C" flood-opacity=".16"/></filter>')
        return f"<defs>{defs}</defs>{body}", rules


_uri_cache: dict = {}


def data_uri(src: str, max_w: int = 2400) -> str:
    key = (src, max_w)
    if key not in _uri_cache:
        im = PilImage.open(ASSETS / src)
        if im.width > max_w:
            im = im.resize((max_w, round(im.height * max_w / im.width)), PilImage.LANCZOS)
        buf = io.BytesIO()
        alpha = im.mode in ("RGBA", "LA") and im.getextrema()[-1][0] < 255
        im.save(buf, "PNG", optimize=True) if alpha else im.convert("RGB").save(buf, "JPEG", quality=90)
        _uri_cache[key] = f"data:image/{'png' if alpha else 'jpeg'};base64," + base64.b64encode(buf.getvalue()).decode()
    return _uri_cache[key]


def write_svgs(slides: list[Slide], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(slides, 1):
        body, css = SvgWriter(s).build(sequential=True)
        rm = "@media (prefers-reduced-motion:reduce){.fx,.fx *{opacity:1!important;animation:none!important}}"
        (folder / f"{i:02d}-{s.key}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t"><title id="t">{html.escape(s.title)}</title>'
            f"<style>{KEYFRAMES}{css}{rm}</style>{body}</svg>\n", encoding="utf-8")


def write_html(slides: list[Slide], out: Path, title: str) -> None:
    srcs = sorted({i.src for s in slides for i in sc.walk(s.items) if isinstance(i, Image)})
    keys = {s: f"i{k}" for k, s in enumerate(srcs)}
    secs, css = "", ""
    for i, s in enumerate(slides):
        body, rules = SvgWriter(s, keys).build(sequential=False)
        body = body.replace('id="soft"', f'id="soft{i}"').replace("url(#soft)", f"url(#soft{i})")
        css += rules
        num = f'<text x="1216" y="697" text-anchor="end" font-size="14" style="font-family:{FACE[SANS][0]}" fill="{hexc("fog" if s.dark else "muted")}">{i + 1}</text>' if not s.title_at else ""
        secs += f'<svg class="slide" viewBox="0 0 {W} {H}" data-steps="{len(s.steps)}" role="group" aria-label="{i + 1}. {html.escape(s.title)}">{body}{num}</svg>\n'
    meta = [{"t": s.title, "who": s.speaker, "sec": s.seconds, "n": s.notes, "auto": [not st.click for st in s.steps],
             "cue": [st.cue for st in s.steps]} for s in slides]
    page = (Path(__file__).parent / "player.html").read_text(encoding="utf-8")
    for a, b in {"__TITLE__": html.escape(title), "__CSS__": KEYFRAMES + css, "__SLIDES__": secs,
                 "__IMAGES__": json.dumps({keys[s]: data_uri(s) for s in srcs}), "__META__": json.dumps(meta, ensure_ascii=False).replace("</", "<\\/")}.items():
        page = page.replace(a, b)
    out.write_text(page, encoding="utf-8")
