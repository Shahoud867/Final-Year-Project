"""Render the scenes as a PowerPoint deck: native shapes, theme colours, real title placeholders, notes and a timeline.

Every shape stays editable; nothing is a picture of a slide. Animations are written as PowerPoint's own timeline XML, so they
appear in the Animation Pane and can be changed there.
"""

from __future__ import annotations

import copy
import re
from pathlib import Path

from lxml import etree
from PIL import Image as PilImage
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Emu

from . import scene as sc
from .scene import ASSETS, COLORS, HEAD, SANS, Box, Fx, Group, H, Image, Oval, Path_, Slide, Text, W, bounds, sample

E = 9525  # EMU per canvas unit: 1280 x 720 is PowerPoint's 13.333 x 7.5 in at 96 dpi
NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
DECL = " ".join(f'xmlns:{k}="{v}"' for k, v in NS.items())

# Canvas colours that live in the theme, so the deck can be recoloured in one place (Design > Variants > Colors).
SCHEME = {"ink": "dk1", "white": "lt1", "ever": "dk2", "paper": "lt2", "teal": "accent1", "mint": "accent2", "red": "accent3",
          "amber": "accent4", "muted": "accent5", "line": "accent6"}
SLIDE_NAME = {"dk1": "tx1", "lt1": "bg1", "dk2": "tx2", "lt2": "bg2"}


def e(v: float) -> int:
    return round(v * E)


def clr(name: str, alpha: float = 1.0) -> str:
    a = f'<a:alpha val="{round(alpha * 100000)}"/>' if alpha < 1 else ""
    if name in SCHEME:
        s = SCHEME[name]
        return f'<a:schemeClr val="{SLIDE_NAME.get(s, s)}">{a}</a:schemeClr>'
    return f'<a:srgbClr val="{COLORS[name]}">{a}</a:srgbClr>'


def fill_xml(name: str | None, alpha: float = 1.0) -> str:
    return f"<a:solidFill>{clr(name, alpha)}</a:solidFill>" if name else "<a:noFill/>"


def ln_xml(stroke: str | None, sw: float, dash: bool = False, arrow: bool = False) -> str:
    if not stroke:
        return "<a:ln><a:noFill/></a:ln>"
    d = '<a:prstDash val="dash"/>' if dash else ""
    t = '<a:tailEnd type="triangle" w="med" len="med"/>' if arrow else ""
    return f'<a:ln w="{e(sw)}" cap="rnd"><a:solidFill>{clr(stroke)}</a:solidFill>{d}<a:round/>{t}</a:ln>'


SHADOW = ('<a:effectLst><a:outerShdw blurRad="228600" dist="76200" dir="5400000" algn="t" rotWithShape="0">'
          '<a:srgbClr val="12332C"><a:alpha val="16000"/></a:srgbClr></a:outerShdw></a:effectLst>')


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def font_xml(font: str) -> str:
    face = {SANS: "+mn-lt", HEAD: "+mj-lt"}.get(font, font)
    return f'<a:latin typeface="{face}"/><a:cs typeface="{face}"/>'


class SlideWriter:
    def __init__(self, prs, slide, spec: Slide) -> None:
        self.prs, self.slide, self.spec = prs, slide, spec
        self.next_id = 20
        self.ids: dict[str, int] = {}

    def nid(self, node) -> int:
        self.next_id += 1
        self.ids[node.id] = self.next_id
        return self.next_id

    def nv(self, kind: str, node, extra: str = "", descr: str = "") -> str:
        i = self.nid(node)
        d = f' descr="{esc(descr)}"' if descr else ""
        tag = {"sp": "cNvSpPr", "cxnSp": "cNvCxnSpPr", "pic": "cNvPicPr", "grpSp": "cNvGrpSpPr"}[kind]
        return f'<p:nv{kind[0].upper() + kind[1:]}Pr><p:cNvPr id="{i}" name="{esc(node.name)}"{d}/><p:{tag}{extra}/><p:nvPr/></p:nv{kind[0].upper() + kind[1:]}Pr>'

    @staticmethod
    def xfrm(x, y, w, h, flip: str = "") -> str:
        return f'<a:xfrm{flip}><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'

    def render(self, node) -> str:
        if isinstance(node, Group):
            x1, y1, x2, y2 = bounds(node)
            nv = self.nv("grpSp", node)
            x = f'<a:off x="{e(x1)}" y="{e(y1)}"/><a:ext cx="{e(x2 - x1)}" cy="{e(y2 - y1)}"/>'
            inner = "".join(self.render(i) for i in node.items)
            return (f'<p:grpSp>{nv}<p:grpSpPr><a:xfrm>{x}{x.replace("a:off", "a:chOff").replace("a:ext", "a:chExt")}</a:xfrm>'
                    f"</p:grpSpPr>{inner}</p:grpSp>")
        if isinstance(node, Box):
            if node.r:
                geo = (f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val '
                       f'{min(50000, round(node.r / min(node.w, node.h) * 100000))}"/></a:avLst></a:prstGeom>')
            else:
                geo = '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
            return (f'<p:sp>{self.nv("sp", node)}<p:spPr>{self.xfrm(node.x, node.y, node.w, node.h)}{geo}'
                    f"{fill_xml(node.fill, node.alpha)}{ln_xml(node.stroke, node.sw, node.dash)}{SHADOW if node.shadow else ''}</p:spPr></p:sp>")
        if isinstance(node, Oval):
            return (f'<p:sp>{self.nv("sp", node)}<p:spPr>{self.xfrm(node.cx - node.rx, node.cy - node.ry, 2 * node.rx, 2 * node.ry)}'
                    f'<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>{fill_xml(node.fill)}{ln_xml(node.stroke, node.sw, node.dash)}</p:spPr></p:sp>')
        if isinstance(node, Path_):
            return self.path(node)
        if isinstance(node, Image):
            return self.image(node)
        assert isinstance(node, Text)
        return self.textbox(node)

    def path(self, n: Path_) -> str:
        if len(n.segs) == 2 and n.segs[1][0] == "L" and not n.fill:
            (_, x1, y1), (_, x2, y2) = n.segs
            flip = (' flipH="1"' if x2 < x1 else "") + (' flipV="1"' if y2 < y1 else "")
            return (f'<p:cxnSp>{self.nv("cxnSp", n)}<p:spPr>{self.xfrm(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1), flip)}'
                    f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom>{ln_xml(n.stroke, n.sw, n.dash, n.arrow)}</p:spPr></p:cxnSp>')
        x1, y1, x2, y2 = bounds(n)
        w, h = max(x2 - x1, 0.01), max(y2 - y1, 0.01)

        def pt(x, y):
            return f'<a:pt x="{e(x - x1)}" y="{e(y - y1)}"/>'

        body = ""
        for q in n.segs:
            if q[0] == "M":
                body += f"<a:moveTo>{pt(*q[1:])}</a:moveTo>"
            elif q[0] == "L":
                body += f"<a:lnTo>{pt(*q[1:])}</a:lnTo>"
            elif q[0] == "C":
                body += f"<a:cubicBezTo>{pt(*q[1:3])}{pt(*q[3:5])}{pt(*q[5:7])}</a:cubicBezTo>"
            else:
                body += "<a:close/>"
        nofill = "" if n.fill else ' fill="none"'
        return (f'<p:sp>{self.nv("sp", n)}<p:spPr>{self.xfrm(x1, y1, w, h)}<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
                f'<a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{e(w)}" h="{e(h)}"{nofill}>{body}</a:path></a:pathLst></a:custGeom>'
                f"{fill_xml(n.fill)}{ln_xml(n.stroke, n.sw, n.dash, n.arrow)}</p:spPr></p:sp>")

    def image(self, n: Image) -> str:
        f = ASSETS / n.src
        _, rid = self.slide.part.get_or_add_image_part(str(f))
        left, top, right, bottom = n.crop
        src = f'<a:srcRect l="{round(left * 1e5)}" t="{round(top * 1e5)}" r="{round((1 - right) * 1e5)}" b="{round((1 - bottom) * 1e5)}"/>'
        geo = (f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {round(n.r / min(n.w, n.h) * 100000)}"/></a:avLst></a:prstGeom>'
               if n.r else '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>')
        return (f'<p:pic>{self.nv("pic", n, descr=n.alt)}<p:blipFill><a:blip r:embed="{rid}"/>{src}<a:stretch><a:fillRect/></a:stretch></p:blipFill>'
                f'<p:spPr>{self.xfrm(n.x, n.y, n.w, n.h)}{geo}{ln_xml(n.stroke, 1.25)}{SHADOW if n.shadow else ""}</p:spPr></p:pic>')

    def textbox(self, n: Text) -> str:
        x1, y1, x2, y2 = bounds(n)
        paras = ""
        for para in n.lines:
            runs = ""
            for s, o in sc.runs_of(n, para):
                b = ' b="1"' if o["bold"] else ""
                runs += (f'<a:r><a:rPr lang="en-GB" sz="{round(o["size"] * 75)}"{b} dirty="0">{fill_xml(o["color"])}{font_xml(o["font"])}</a:rPr>'
                         f"<a:t>{esc(s)}</a:t></a:r>")
            lead = f'<a:lnSpc><a:spcPct val="{round(n.leading * 100000)}"/></a:lnSpc>' if n.leading != 1 else ""
            paras += f'<a:p><a:pPr algn="{dict(l="l", c="ctr", r="r")[n.align]}">{lead}</a:pPr>{runs}</a:p>'
        anchor = {"t": "t", "m": "ctr", "b": "b"}[n.valign]
        return (f'<p:sp>{self.nv("sp", n, extra=" txBox=" + chr(34) + "1" + chr(34))}<p:spPr>{self.xfrm(x1, y1, x2 - x1, y2 - y1)}'
                f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
                f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="{anchor}"><a:noAutofit/></a:bodyPr><a:lstStyle/>{paras}</p:txBody></p:sp>')


# timeline -------------------------------------------------------------------------------------------------------------

class Timeline:
    """Builds ``p:timing``. One click (or the automatic opening) is one outer ``p:par``; effects inside it start together
    and are offset by their own delay, which keeps the Animation Pane readable."""

    def __init__(self, ids: dict[str, int]) -> None:
        self.ids = ids
        self.n = 2

    def tid(self) -> int:
        self.n += 1
        return self.n

    def tgt(self, spid: int) -> str:
        return f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'

    def visible(self, spid: int, val: str, delay: int = 0) -> str:
        return (f'<p:set><p:cBhvr><p:cTn id="{self.tid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst></p:cTn>'
                f'{self.tgt(spid)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="{val}"/></p:to></p:set>')

    def filt(self, spid: int, filt: str, dur: int, tr: str = "in") -> str:
        return (f'<p:animEffect transition="{tr}" filter="{filt}"><p:cBhvr><p:cTn id="{self.tid()}" dur="{dur}"/>{self.tgt(spid)}</p:cBhvr></p:animEffect>')

    def anim(self, spid: int, attr: str, frm: str, to: str, dur: int) -> str:
        return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{self.tid()}" dur="{dur}" decel="100000" fill="hold"/>{self.tgt(spid)}'
                f"<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>"
                f'<p:tav tm="0"><p:val><p:strVal val="{frm}"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="{to}"/></p:val></p:tav></p:tavLst></p:anim>')

    def effect(self, f: Fx, node_type: str) -> str:
        spid = self.ids[f.target]
        outer = self.tid()
        rep = ' repeatCount="indefinite"' if f.repeat else ""
        if f.kind == "fade":
            attrs, inner = 'presetID="10" presetClass="entr" presetSubtype="0"', self.visible(spid, "visible") + self.filt(spid, "fade", f.dur)
        elif f.kind in ("wipe", "draw"):
            sub, name = {"l": (8, "left"), "r": (2, "right"), "t": (1, "up"), "b": (4, "down")}[f.direction]
            attrs, inner = f'presetID="22" presetClass="entr" presetSubtype="{sub}"', self.visible(spid, "visible") + self.filt(spid, f"wipe({name})", f.dur)
        elif f.kind == "pop":
            attrs = 'presetID="53" presetClass="entr" presetSubtype="0"'
            inner = (self.visible(spid, "visible") + self.anim(spid, "ppt_w", "#ppt_w*0.7", "#ppt_w", f.dur)
                     + self.anim(spid, "ppt_h", "#ppt_h*0.7", "#ppt_h", f.dur) + self.filt(spid, "fade", f.dur))
        elif f.kind == "rise":
            attrs = 'presetID="42" presetClass="entr" presetSubtype="0"'
            inner = self.visible(spid, "visible") + self.filt(spid, "fade", f.dur) + self.anim(spid, "ppt_y", "#ppt_y+.025", "#ppt_y", f.dur)
        elif f.kind == "out":
            attrs = 'presetID="10" presetClass="exit" presetSubtype="0"'
            inner = self.filt(spid, "fade", f.dur, "out") + self.visible(spid, "hidden", f.dur - 1)
        elif f.kind == "travel":
            d = " ".join(q[0] + " " + " ".join(f"{v / (W if i % 2 == 0 else H):.5f}" for i, v in enumerate(q[1:])) for q in f.path or [])
            attrs = 'presetID="0" presetClass="path" presetSubtype="0"'
            ease = "" if f.repeat else ' accel="30000" decel="30000"'
            inner = (f'<p:animMotion origin="layout" path="{d} E" pathEditMode="relative" ptsTypes=""><p:cBhvr>'
                     f'<p:cTn id="{self.tid()}" dur="{f.dur}" fill="hold"/>{self.tgt(spid)}<p:attrNameLst><p:attrName>ppt_x</p:attrName>'
                     f"<p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion>")
            attrs += ease
        else:
            raise ValueError(f.kind)
        return (f'<p:par><p:cTn id="{outer}" {attrs}{rep} fill="hold" nodeType="{node_type}"><p:stCondLst><p:cond delay="{f.at}"/></p:stCondLst>'
                f"<p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>")

    def build(self, spec: Slide) -> str:
        groups = ""
        for step in spec.steps:
            if not step.fx:
                continue
            a, b = self.tid(), self.tid()
            begin = "" if step.click else '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
            effects = "".join(self.effect(f, ("clickEffect" if i == 0 else "withEffect") if step.click else "withEffect")
                              for i, f in enumerate(step.fx))
            groups += (f'<p:par><p:cTn id="{a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>{begin}</p:stCondLst><p:childTnLst>'
                       f'<p:par><p:cTn id="{b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{effects}</p:childTnLst></p:cTn></p:par>'
                       f"</p:childTnLst></p:cTn></p:par>")
        if not groups:
            return ""
        return (f'<p:timing {DECL}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
                f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{groups}</p:childTnLst></p:cTn>'
                '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
                '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
                "</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>")


# master, layouts, theme -----------------------------------------------------------------------------------------------

TITLE = (64, 44, 1152, 64)  # x, y, w, h of the title placeholder
TITLE_PX = 46


def restyle_template(prs) -> dict:
    """Turn python-pptx's default template into this deck's own theme and four layouts (light or dark, with or without a footer)."""
    master = prs.slide_master
    theme_part = next(r.target_part for r in master.part.rels.values() if r.reltype.endswith("/theme"))
    theme = etree.fromstring(theme_part.blob)
    theme.set("name", "Granite")
    cs = theme.find(".//a:clrScheme", NS)
    cs.set("name", "Granite")
    slots = {v: k for k, v in SCHEME.items()}
    slots.update(hlink="teal", folHlink="muted")
    for slot, name in slots.items():
        el = cs.find(f"a:{slot}", NS)
        for c in list(el):
            el.remove(c)
        etree.SubElement(el, qn("a:srgbClr")).set("val", COLORS[name])
    fs = theme.find(".//a:fontScheme", NS)
    fs.set("name", "Granite")
    fs.find("a:majorFont/a:latin", NS).set("typeface", HEAD)
    fs.find("a:minorFont/a:latin", NS).set("typeface", SANS)
    theme_part._blob = etree.tostring(theme, xml_declaration=True, encoding="UTF-8", standalone=True)

    wanted = {"Title Only": ("Granite light", False, True), "Blank": ("Granite dark", True, True),
              "Title Slide": ("Granite dark, full slide", True, False), "Section Header": ("Granite light, full slide", False, False)}
    for layout in list(prs.slide_layouts):
        if layout.name not in wanted:
            prs.slide_layouts.remove(layout)
    layouts = {}

    for sp in list(master.shapes):
        if sp.placeholder_format.type is not None and "TITLE" not in str(sp.placeholder_format.type):
            if "BODY" in str(sp.placeholder_format.type):
                continue
            sp._element.getparent().remove(sp._element)
    set_bg(master._element, "paper")
    for sp in master.shapes:
        if "TITLE" in str(sp.placeholder_format.type):
            place(sp, *TITLE)
        else:
            place(sp, 64, 140, 1152, 500)
    style = master._element.find(qn("p:txStyles")).find(qn("p:titleStyle"))
    for c in list(style):
        style.remove(c)
    style.append(etree.fromstring(
        f'<a:lvl1pPr {DECL} algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1"><a:lnSpc><a:spcPct val="95000"/></a:lnSpc>'
        f'<a:spcBef><a:spcPct val="0"/></a:spcBef><a:buNone/><a:defRPr sz="{round(TITLE_PX * 75)}" b="0" kern="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill>'
        '<a:latin typeface="+mj-lt"/><a:ea typeface="+mj-ea"/><a:cs typeface="+mj-cs"/></a:defRPr></a:lvl1pPr>'))

    for layout in list(prs.slide_layouts):
        name, is_dark, footer = wanted[layout.name]
        layouts[is_dark, footer] = layout
        tree = layout._element.find(qn("p:cSld")).find(qn("p:spTree"))
        for sp in list(tree.findall(qn("p:sp"))):
            tree.remove(sp)
        layout._element.find(qn("p:cSld")).set("name", name)
        layout._element.attrib.pop("type", None)
        if is_dark:
            set_bg(layout._element, "ever")
        col = "white" if is_dark else "ink"
        small = "fog" if is_dark else "muted"
        x, y, w, h = (e(v) for v in TITLE)
        tree.append(etree.fromstring(
            f'<p:sp {DECL}><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm></p:spPr>'
            f'<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"><a:normAutofit/></a:bodyPr><a:lstStyle><a:lvl1pPr><a:defRPr>{fill_xml(col)}</a:defRPr></a:lvl1pPr></a:lstStyle>'
            '<a:p><a:r><a:rPr lang="en-GB"/><a:t>Slide title</a:t></a:r></a:p></p:txBody></p:sp>'))
        if not footer:
            continue
        tree.append(etree.fromstring(
            f'<p:sp {DECL}><p:nvSpPr><p:cNvPr id="3" name="Footer text"/><p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(64)}" y="{e(682)}"/><a:ext cx="{e(400)}" cy="{e(20)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle/><a:p><a:r><a:rPr lang="en-GB" sz="1050">{fill_xml(small)}</a:rPr>'
            "<a:t>Granite · F26-060 · FYP-1 Final</a:t></a:r></a:p></p:txBody></p:sp>"))
        tree.append(etree.fromstring(sldnum_xml(4, small)))
    return layouts


def sldnum_xml(i: int, color: str, idx: int = 12) -> str:
    return (f'<p:sp {DECL}><p:nvSpPr><p:cNvPr id="{i}" name="Slide number"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph type="sldNum" sz="quarter" idx="{idx}"/></p:nvPr></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(1136)}" y="{e(682)}"/><a:ext cx="{e(80)}" cy="{e(20)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            f'<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle><a:lvl1pPr algn="r"><a:defRPr sz="1050">{fill_xml(color)}<a:latin typeface="+mn-lt"/></a:defRPr></a:lvl1pPr></a:lstStyle>'
            '<a:p><a:fld id="{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}" type="slidenum"><a:rPr lang="en-GB"/><a:t>‹#›</a:t></a:fld><a:endParaRPr lang="en-GB"/></a:p></p:txBody></p:sp>')


def place(sp, x, y, w, h) -> None:
    sp.left, sp.top, sp.width, sp.height = (Emu(e(v)) for v in (x, y, w, h))


def set_bg(el, color: str) -> None:
    csld = el.find(qn("p:cSld"))
    old = csld.find(qn("p:bg"))
    if old is not None:
        csld.remove(old)
    csld.insert(0, etree.fromstring(f"<p:bg {DECL}><p:bgPr>{fill_xml(color)}<a:effectLst/></p:bgPr></p:bg>"))


TRANSITION = ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="{p}">'
              '<mc:Choice xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" Requires="p14">'
              '<p:transition spd="med" p14:dur="600"><p:fade/></p:transition></mc:Choice>'
              '<mc:Fallback><p:transition spd="med"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>').format(p=NS["p"])


def paced(spec: Slide) -> Slide:
    """The same slide with its clicks placed where the script reaches them, for the video fallback."""
    s = copy.copy(spec)
    words = re.sub(r"[^a-z0-9 ]", "", spec.notes.lower())
    merged, clicks = sc.Step(False), [st for st in spec.steps if st.click]
    for st in spec.steps:
        start = 0.0
        if st.click:
            cue = re.search(r'"([^"]+)"', st.cue)
            key = " ".join(re.sub(r"[^a-z0-9 ]", "", cue.group(1).lower()).split()[:3]) if cue else ""
            at = words.find(key) / len(words) if key and key in words else (clicks.index(st) + 1) / (len(clicks) + 1)
            start = max(at * spec.seconds * 1000, max(f.at + f.dur for f in merged.fx if not f.repeat) + 300 if merged.fx else 0)
        merged.fx += [Fx(f.target, f.kind, round(f.at + start), f.dur, f.direction, f.path, f.repeat) for f in st.fx]
    s.steps = [merged]
    return s


def write(slides: list[Slide], out: Path, meta: dict[str, str], video: bool = False) -> None:
    """``video`` writes the self-running version that PowerPoint turns into the backup video."""
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(W * E), Emu(H * E)
    layouts = restyle_template(prs)
    for original in slides:
        spec = paced(original) if video else original
        s = prs.slides.add_slide(layouts[spec.dark, not spec.title_at])
        for ph in list(s.placeholders):
            if ph.placeholder_format.type is not None and "SLIDE_NUMBER" in str(ph.placeholder_format.type):
                ph._element.getparent().remove(ph._element)
        title = s.shapes.title
        title.text_frame.text = spec.title
        title.name = "Title"
        tree = s.shapes._spTree
        w = SlideWriter(prs, s, spec)
        w.ids[spec.title_id] = title.shape_id
        if spec.title_at:
            x, y, size = spec.title_at
            place(title, x, y, min(1216 - x, sc.run_width(spec.title, {"font": HEAD, "bold": False, "size": size}) * 1.04 + 8), size * 1.33)
            title.text_frame.paragraphs[0].runs[0].font.size = Emu(round(size * E))
        for node in spec.items:
            tree.append(etree.fromstring(w.render(node).replace(">", f" {DECL}>", 1)))
        if not spec.title_at:
            tree.append(copy.deepcopy(etree.fromstring(sldnum_xml(10, "fog" if spec.dark else "muted"))))
        # p:transition and p:timing must follow p:clrMapOvr, in that order.
        tr = TRANSITION.replace('spd="med"', f'spd="med" advTm="{spec.seconds * 1000}"') if video else TRANSITION
        s._element.append(etree.fromstring(tr))
        tl = Timeline(w.ids).build(spec)
        if tl:
            s._element.append(etree.fromstring(tl))
        notes = f"{spec.speaker} · {spec.seconds} seconds\n\n{spec.notes}"
        cues = [f"Click {i}: {st.cue}" for i, st in enumerate([q for q in original.steps if q.click], 1)]
        if cues:
            notes += "\n\nCLICKS\n" + "\n".join(cues)
        if spec.if_asked:
            notes += f"\n\nIF ASKED\n{spec.if_asked}"
        s.notes_slide.notes_text_frame.text = notes
    cp = prs.core_properties
    cp.title, cp.author, cp.subject, cp.keywords = meta["title"], meta["author"], meta["subject"], meta["keywords"]
    prs.save(str(out))


__all__ = ["write", "sample", "PilImage"]
