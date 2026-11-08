"""Shared helpers for the Sanjai Katari portfolio SVGs.

Text is converted to outlines from the site's own BDO Grotesk files, so every
illustration renders in the page typeface even when loaded through <img>.
"""
import math
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT_DIR = os.path.join(ROOT, "_ext", "cdn.prod.website-files.com", "6a71a3264c012e91819a93fc")
FONT_FILES = {
    300: "6a71cddeb6e361fe1c4cb0b7_BDOGrotesk-Light.woff2",
    400: "6a71cdde200be9977dfc7a15_BDOGrotesk-Regular.woff2",
    500: "6a71cdde808e64bec43afab3_BDOGrotesk-Medium.woff2",
    600: "6a71cdde24d51f690a25bdcc_BDOGrotesk-DemiBold.woff2",
    700: "6a71cdde24d51f690a25bdc6_BDOGrotesk-Bold.woff2",
}

# palette (shared with the page)
INK = "#1a1a1a"
CREAM = "#f5f2f3"
PAPER = "#fbf6ee"
GOLD = "#ffcd71"
AMBER = "#f2a33a"
ORANGE = "#eb381c"
SEA = "#1049cc"
NAVY = "#0d2a4a"
DEEP = "#081b31"
TEAL = "#0f5b66"
LEAF = "#3c5a32"
MOSS = "#6f8f4e"
OLIVE = "#7a6e5b"
SAND = "#fae7d5"
CLAY = "#c0643a"
BROWN = "#5a3b26"
SKY = "#bfd7ea"
MUD = "#4b3f2a"


def n(v):
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    if s == "-0":
        s = "0"
    return s


class Font:
    def __init__(self, weight):
        self.f = TTFont(os.path.join(FONT_DIR, FONT_FILES[weight]))
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.hmtx = self.f["hmtx"]
        self.kern = self._load_kern()

    def _load_kern(self):
        kern = {}
        if "GPOS" not in self.f:
            return kern
        gpos = self.f["GPOS"].table
        for lookup in gpos.LookupList.Lookup:
            subs = []
            for st in lookup.SubTable:
                if lookup.LookupType == 9:
                    if st.ExtSubTable.LookupType == 2:
                        subs.append(st.ExtSubTable)
                elif lookup.LookupType == 2:
                    subs.append(st)
            for st in subs:
                cov = st.Coverage.glyphs
                if st.Format == 1:
                    for i, first in enumerate(cov):
                        for pvr in st.PairSet[i].PairValueRecord:
                            v = getattr(pvr.Value1, "XAdvance", 0) if pvr.Value1 else 0
                            if v:
                                kern.setdefault((first, pvr.SecondGlyph), v)
                elif st.Format == 2:
                    c1 = st.ClassDef1.classDefs if st.ClassDef1 else {}
                    c2 = st.ClassDef2.classDefs if st.ClassDef2 else {}
                    by2 = {}
                    for g, c in c2.items():
                        by2.setdefault(c, []).append(g)
                    for first in cov:
                        k1 = c1.get(first, 0)
                        rec = st.Class1Record[k1]
                        for k2, r2 in enumerate(rec.Class2Record):
                            v = getattr(r2.Value1, "XAdvance", 0) if r2.Value1 else 0
                            if v and k2 in by2:
                                for second in by2[k2]:
                                    kern.setdefault((first, second), v)
        return kern

    def glyph(self, ch):
        g = self.cmap.get(ord(ch))
        if g is None:
            g = self.cmap[ord("?")]
        return g

    def measure(self, s, size, ls=0.0):
        scale = size / self.upm
        w = 0
        prev = None
        for ch in s:
            g = self.glyph(ch)
            if prev is not None:
                w += self.kern.get((prev, g), 0) * scale
            w += self.hmtx[g][0] * scale
            prev = g
        w += ls * size * max(len(s) - 1, 0)
        return w

    def path(self, s, x, y, size, anchor="start", ls=0.0):
        scale = size / self.upm
        w = self.measure(s, size, ls)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        pen = SVGPathPen(self.gs, ntos=n)
        cx = x
        prev = None
        for ch in s:
            g = self.glyph(ch)
            if prev is not None:
                cx += self.kern.get((prev, g), 0) * scale
            tp = TransformPen(pen, (scale, 0, 0, -scale, cx, y))
            self.gs[g].draw(tp)
            cx += self.hmtx[g][0] * scale + ls * size
            prev = g
        return pen.getCommands()


_fonts = {}


def font(weight=500):
    if weight not in _fonts:
        _fonts[weight] = Font(weight)
    return _fonts[weight]


def text(s, x, y, size, fill=INK, weight=500, anchor="start", ls=0.0, opacity=None, upper=False, extra=""):
    if upper:
        s = s.upper()
    d = font(weight).path(s, x, y, size, anchor, ls)
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{d}" fill="{fill}"{op}{extra}/>'


def measure(s, size, weight=500, ls=0.0, upper=False):
    if upper:
        s = s.upper()
    return font(weight).measure(s, size, ls)


def lines(items, x, y, size, lh, **kw):
    out = []
    for i, s in enumerate(items):
        out.append(text(s, x, y + i * lh, size, **kw))
    return "".join(out)


def svg(w, h, body, defs="", style="", title=""):
    t = f"<title>{title}</title>" if title else ""
    st = f"<style>{style}</style>" if style else ""
    df = f"<defs>{defs}</defs>" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'preserveAspectRatio="xMidYMid slice" role="img">{t}{st}{df}{body}</svg>'
    )


def g(body, x=0, y=0, s=1, r=0, extra=""):
    tr = []
    if x or y:
        tr.append(f"translate({n(x)} {n(y)})")
    if r:
        tr.append(f"rotate({n(r)})")
    if s != 1:
        tr.append(f"scale({s})")
    t = f' transform="{" ".join(tr)}"' if tr else ""
    return f"<g{t}{extra}>{body}</g>"


def rect(x, y, w, h, fill, rx=0, extra=""):
    r = f' rx="{n(rx)}"' if rx else ""
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{r} fill="{fill}"{extra}/>'


def circle(cx, cy, r, fill, extra=""):
    return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{fill}"{extra}/>'


def line(x1, y1, x2, y2, stroke, w=2, extra=""):
    return (
        f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" '
        f'stroke-width="{n(w)}" stroke-linecap="round"{extra}/>'
    )


def path(d, fill="none", stroke=None, w=None, extra=""):
    s = f' stroke="{stroke}"' if stroke else ""
    sw = f' stroke-width="{n(w)}"' if w is not None else ""
    lc = ' stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s}{sw}{lc}{extra}/>'


def poly(pts, fill="none", stroke=None, w=None, close=True, extra=""):
    d = "M" + " L".join(f"{n(x)},{n(y)}" for x, y in pts) + (" Z" if close else "")
    return path(d, fill, stroke, w, extra)


def grain(id_="grain", opacity=0.08):
    """Subtle paper noise filter definition."""
    return (
        f'<filter id="{id_}" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/>'
        f'<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 {opacity} 0"/></filter>'
    )


# ---------------------------------------------------------------- motifs
# Each motif is drawn around (0,0) at roughly 200 units wide; place with g().

def crab(body=MUD, accent=AMBER, eye=INK):
    legs = []
    for side in (-1, 1):
        for i in range(3):
            y0 = 4 + i * 11
            x1 = side * (88 + i * 4)
            y1 = -8 + i * 16
            x2 = side * (104 + i * 2)
            y2 = 26 + i * 16
            legs.append(path(f"M{side*44},{y0} L{x1},{y1} L{x2},{y2}", stroke=body, w=8))
        # swimming paddle
        legs.append(path(f"M{side*36},26 L{side*70},48 L{side*82},62", stroke=body, w=8))
        legs.append(path(f"M{side*78},56 q{side*14},2 {side*10},14 q{side*-10},2 {side*-12},-8z", fill=body, stroke=body, w=4))
    claws = []
    for side in (-1, 1):
        claws.append(path(f"M{side*40},-18 L{side*66},-40 L{side*76},-60", stroke=body, w=12))
        # pincer
        claws.append(path(
            f"M{side*60},-62 C{side*56},-92 {side*92},-104 {side*108},-86 "
            f"C{side*114},-78 {side*110},-70 {side*100},-72 L{side*86},-76 "
            f"C{side*96},-66 {side*96},-54 {side*86},-50 C{side*74},-46 {side*62},-50 {side*60},-62 Z",
            fill=body))
        claws.append(path(f"M{side*86},-76 C{side*96},-82 {side*104},-82 {side*108},-86", stroke=accent, w=4))
    teeth = []
    for i in range(9):
        t = i / 8
        ang = math.pi * (1.08 - 1.16 * t)
        x = 64 * math.cos(ang)
        y = -36 * math.sin(ang) - 2
        teeth.append(circle(x, y, 4.5, body))
    carapace = path("M-64,-2 C-64,-44 64,-44 64,-2 C64,24 34,36 0,36 C-34,36 -64,24 -64,-2 Z", fill=body)
    shine = path("M-40,-20 C-24,-32 24,-32 40,-20", stroke=accent, w=4, extra=' opacity=".55"')
    eyes = (line(-12, -34, -15, -48, body, 5) + line(12, -34, 15, -48, body, 5)
            + circle(-15, -50, 5, eye) + circle(15, -50, 5, eye))
    return "".join(legs) + "".join(claws) + eyes + carapace + "".join(teeth) + shine


def shrimp(body=CLAY, line_c=None, segs=7):
    line_c = line_c or body
    out = []
    r_out, r_in = 62, 34
    a0, a1 = -200, 30  # degrees, sweep of the curled body
    step = (a1 - a0) / segs
    for i in range(segs):
        s0 = math.radians(a0 + i * step)
        s1 = math.radians(a0 + (i + 1) * step + 2)
        taper = 1 - i * 0.07
        ro = r_out
        ri = r_in + (r_out - r_in) * (1 - taper)
        pts = []
        for a in (s0, s1):
            pts.append((ro * math.cos(a), ro * math.sin(a)))
        d = (f"M{n(ro*math.cos(s0))},{n(ro*math.sin(s0))} "
             f"A{ro},{ro} 0 0 1 {n(ro*math.cos(s1))},{n(ro*math.sin(s1))} "
             f"L{n(ri*math.cos(s1))},{n(ri*math.sin(s1))} "
             f"A{ri},{ri} 0 0 0 {n(ri*math.cos(s0))},{n(ri*math.sin(s0))} Z")
        out.append(path(d, fill=body, extra=f' opacity="{1 - i*0.04:.2f}"'))
    # head at the start angle
    a = math.radians(a0)
    hx, hy = 48 * math.cos(a), 48 * math.sin(a)
    out.append(path(f"M{n(hx-6)},{n(hy-16)} C{n(hx-40)},{n(hy-18)} {n(hx-52)},{n(hy+4)} {n(hx-34)},{n(hy+16)} L{n(hx+8)},{n(hy+14)} Z", fill=body))
    out.append(path(f"M{n(hx-44)},{n(hy-4)} L{n(hx-90)},{n(hy-30)}", stroke=body, w=3))
    out.append(path(f"M{n(hx-40)},{n(hy-10)} C{n(hx-70)},{n(hy-70)} {n(hx+20)},{n(hy-110)} {n(hx+80)},{n(hy-90)}", stroke=body, w=2.5))
    out.append(path(f"M{n(hx-40)},{n(hy-6)} C{n(hx-90)},{n(hy-40)} {n(hx-60)},{n(hy-110)} {n(hx+10)},{n(hy-120)}", stroke=body, w=2.5))
    out.append(circle(hx - 26, hy - 4, 4, INK))
    # legs under the body
    for i in range(5):
        aa = math.radians(a0 + 25 + i * 22)
        x0, y0 = r_in * math.cos(aa), r_in * math.sin(aa)
        out.append(line(x0, y0, x0 * 0.55, y0 * 0.55, body, 3))
    # tail fan at the end angle
    a = math.radians(a1 + 4)
    tx, ty = 48 * math.cos(a), 48 * math.sin(a)
    out.append(path(f"M{n(tx-10)},{n(ty)} L{n(tx-34)},{n(ty+40)} L{n(tx-6)},{n(ty+30)} L{n(tx+14)},{n(ty+42)} L{n(tx+12)},{n(ty)} Z", fill=body))
    return "".join(out)


def fish(body=SKY, fin=None, eye=INK):
    fin = fin or body
    return (
        path("M-70,0 L-96,-24 L-90,0 L-96,24 Z", fill=fin)
        + path("M-74,0 C-50,-34 30,-38 70,-4 C74,0 74,4 70,6 C30,36 -50,32 -74,0 Z", fill=body)
        + path("M-10,-28 L10,-44 L24,-30 Z", fill=fin)
        + path("M40,-14 C34,-4 34,8 40,16", stroke=INK, w=3, extra=' opacity=".35"')
        + circle(54, -4, 5, eye)
    )


def squid(body=SAND, line_c=CLAY):
    out = [path("M0,-80 C20,-60 24,-20 20,10 L-20,10 C-24,-20 -20,-60 0,-80 Z", fill=body)]
    out.append(path("M0,-80 L-28,-56 L-14,-48 Z", fill=body))
    out.append(path("M0,-80 L28,-56 L14,-48 Z", fill=body))
    for i, x in enumerate((-16, -9, -3, 3, 9, 16)):
        wv = 8 if i % 2 else -8
        out.append(path(f"M{x},8 C{x+wv},30 {x-wv},50 {x+wv/2},{70+abs(x)}", stroke=body, w=5))
    out.append(circle(-9, -2, 4, INK) + circle(9, -2, 4, INK))
    for y in (-50, -34, -18):
        out.append(path(f"M-12,{y} C-4,{y-3} 4,{y-3} 12,{y}", stroke=line_c, w=2, extra=' opacity=".5"'))
    return "".join(out)


def goat(body=PAPER, dark=INK):
    return (
        path("M-46,-10 C-46,-30 24,-34 34,-18 L44,-40 C48,-50 62,-52 70,-44 L78,-30 C80,-24 74,-20 68,-22 L60,-24 "
             "C56,-12 46,-2 38,4 C30,12 -36,14 -44,4 Z", fill=body)
        + rect(-38, 0, 9, 40, body, 3) + rect(-22, 2, 9, 38, body, 3)
        + rect(18, 2, 9, 38, body, 3) + rect(32, 0, 9, 40, body, 3)
        + path("M-46,-12 L-58,-26", stroke=body, w=6)
        + path("M52,-46 C46,-66 30,-70 22,-62", stroke=dark, w=5)
        + path("M62,-24 L58,-8", stroke=body, w=5)
        + path("M44,-36 L36,-30", stroke=body, w=4)
        + circle(62, -38, 3, dark)
    )


def hen(body=PAPER, comb=ORANGE, dark=INK):
    return (
        path("M-44,-30 L-58,-60 L-40,-44 L-46,-72 L-28,-46 L-26,-62 L-16,-38 Z", fill=dark)
        + path("M-40,-28 C-48,10 -10,40 22,26 C44,16 46,-6 40,-22 L40,-44 C40,-60 22,-64 14,-52 "
               "C10,-44 12,-36 10,-30 C-2,-22 -24,-22 -40,-28 Z", fill=body)
        + path("M14,-60 C14,-72 22,-74 24,-66 C26,-76 34,-74 34,-64 C40,-70 46,-62 40,-56 Z", fill=comb)
        + path("M40,-44 L54,-40 L40,-34 Z", fill=AMBER)
        + path("M38,-32 C42,-24 34,-22 34,-30", fill=comb)
        + circle(30, -46, 3.5, dark)
        + path("M-8,-6 C2,4 18,4 24,-6", stroke=dark, w=3, extra=' opacity=".35"')
        + line(-2, 30, -6, 50, AMBER, 4) + line(12, 30, 14, 50, AMBER, 4)
        + line(-12, 50, 0, 50, AMBER, 4) + line(8, 50, 20, 50, AMBER, 4)
    )


def plane(c=PAPER):
    return (
        path("M-90,0 C-90,-10 -80,-12 -60,-12 L70,-12 C90,-12 104,-6 108,0 C104,6 90,10 70,10 L-60,10 C-80,10 -90,8 -90,0 Z", fill=c)
        + path("M-10,-6 L-44,-58 L-26,-58 L30,-6 Z", fill=c)
        + path("M-10,6 L-34,44 L-20,44 L26,6 Z", fill=c, extra=' opacity=".8"')
        + path("M-78,-10 L-92,-44 L-80,-44 L-58,-10 Z", fill=c)
        + "".join(circle(-40 + i * 16, -3, 3, INK, ' opacity=".35"') for i in range(8))
    )


def ship(hull=INK, boxes=(ORANGE, AMBER, SEA, CREAM)):
    out = [path("M-130,0 L130,0 L112,36 L-118,36 Z", fill=hull)]
    out.append(rect(84, -54, 30, 54, hull))
    out.append(rect(88, -48, 22, 8, CREAM, extra=' opacity=".7"'))
    out.append(rect(96, -70, 8, 16, hull))
    k = 0
    for row in range(3):
        for col in range(7):
            if row == 2 and col in (0, 6):
                continue
            c = boxes[(k * 7 + row * 3) % len(boxes)]
            k += 1
            out.append(rect(-112 + col * 27, -18 - row * 18, 25, 16, c, 1.5))
    return "".join(out)


def truck(c=CREAM, box=ORANGE, dark=INK):
    return (
        rect(-80, -60, 110, 60, box, 4)
        + path("M34,-44 L64,-44 L82,-20 L82,0 L34,0 Z", fill=c)
        + path("M42,-38 L60,-38 L72,-22 L42,-22 Z", fill=dark, extra=' opacity=".75"')
        + circle(-52, 4, 13, dark) + circle(-52, 4, 5, c)
        + circle(56, 4, 13, dark) + circle(56, 4, 5, c)
    )


def sack(c=SAND, tie=BROWN, label=None, label_fill=INK):
    out = [
        path("M-34,-46 C-30,-52 30,-52 34,-46 L40,40 C40,50 34,54 24,54 L-24,54 C-34,54 -40,50 -40,40 Z", fill=c),
        path("M-22,-48 C-30,-62 -14,-72 0,-62 C14,-72 30,-62 22,-48 Z", fill=c),
        rect(-20, -52, 40, 6, tie, 3),
        path("M-36,-8 L36,-8", stroke=tie, w=2, extra=' opacity=".25"'),
    ]
    if label:
        out.append(text(label, 0, 20, 15, label_fill, 600, "middle", 0.04, upper=True))
    return "".join(out)


def jar(body=CLAY, glaze=AMBER, lid=BROWN, cloth=CREAM):
    return (
        path("M-26,-60 L26,-60 L30,-48 C70,-38 78,20 52,58 C46,66 -46,66 -52,58 C-78,20 -70,-38 -30,-48 Z", fill=body)
        + path("M-62,-6 C-30,4 30,4 62,-6 L64,8 C30,18 -30,18 -64,8 Z", fill=glaze)
        + path("M-34,-74 C-34,-82 34,-82 34,-74 L34,-60 L-34,-60 Z", fill=cloth)
        + path("M-36,-64 L36,-64", stroke=lid, w=4)
        + path("M-20,-34 C-36,-26 -44,-10 -44,4", stroke=CREAM, w=5, extra=' opacity=".35"')
    )


def brick(c=CLAY, top=None, side=None, w=80, h=30, d=18):
    top = top or "#d98a5f"
    side = side or "#8e4223"
    return (
        poly([(0, 0), (w, 0), (w + d, -d * 0.6), (d, -d * 0.6)], fill=top)
        + poly([(w, 0), (w + d, -d * 0.6), (w + d, h - d * 0.6), (w, h)], fill=side)
        + rect(0, 0, w, h, c)
    )


def palm(trunk=BROWN, frond=LEAF):
    out = [path("M0,0 C6,-40 2,-90 10,-140", stroke=trunk, w=10)]
    for ang, ln in ((-160, 80), (-130, 90), (-95, 70), (-60, 90), (-25, 80), (-180, 60), (0, 60)):
        a = math.radians(ang)
        x2, y2 = 10 + ln * math.cos(a), -140 + ln * math.sin(a) + 30
        cx, cy = 10 + ln * 0.5 * math.cos(a), -140 + ln * 0.5 * math.sin(a) - 18
        out.append(path(f"M10,-140 Q{n(cx)},{n(cy)} {n(x2)},{n(y2)}", stroke=frond, w=12))
    out.append(circle(4, -134, 7, BROWN) + circle(16, -132, 7, BROWN))
    return "".join(out)


def mango(c=AMBER, blush=ORANGE, leaf=LEAF):
    return (
        path("M0,-40 C30,-44 48,-16 44,12 C40,40 10,52 -14,44 C-40,36 -46,4 -34,-18 C-26,-32 -14,-38 0,-40 Z", fill=c)
        + path("M20,-30 C36,-16 40,4 34,22 C46,4 44,-20 20,-30 Z", fill=blush, extra=' opacity=".7"')
        + path("M0,-40 C4,-50 8,-54 12,-58", stroke=BROWN, w=4)
        + path("M10,-56 C26,-74 52,-70 60,-60 C44,-50 24,-48 10,-56 Z", fill=leaf)
    )


def leaf(c=LEAF, vein=None, s=1):
    vein = vein or "rgba(255,255,255,.35)"
    return (path("M0,40 C-30,10 -26,-30 0,-50 C26,-30 30,10 0,40 Z", fill=c)
            + path("M0,40 L0,-44", stroke=vein, w=2))


def sprout(c=MOSS):
    return (path("M0,0 L0,-30", stroke=c, w=4) + path("M0,-22 C-18,-30 -22,-44 -18,-50 C-6,-46 0,-34 0,-22 Z", fill=c)
            + path("M0,-28 C14,-40 26,-40 30,-36 C24,-24 12,-22 0,-28 Z", fill=c))


def polyhouse(c="#e9efe4", rib=MOSS, w=160, h=70):
    out = [path(f"M0,0 L0,{-h*0.35} C0,{-h*1.2} {w},{-h*1.2} {w},{-h*0.35} L{w},0 Z", fill=c, extra=' opacity=".95"')]
    for i in range(1, 6):
        x = w * i / 6
        out.append(line(x, 0, x, -h * 0.82 if 1 < i < 5 else -h * 0.68, rib, 2, ' opacity=".6"'))
    out.append(path(f"M0,{-h*0.35} C0,{-h*1.2} {w},{-h*1.2} {w},{-h*0.35}", stroke=rib, w=3))
    return "".join(out)


def solar(c=NAVY, frame=CREAM, cols=4, rows=2, cw=22, ch=16):
    out = []
    skew = 10
    for r in range(rows):
        for k in range(cols):
            x = k * cw + r * skew * -1
            y = r * ch
            out.append(poly([(x + skew, y), (x + cw + skew - 2, y), (x + cw - 2, y + ch - 2), (x, y + ch - 2)], fill=c))
    out.append(line(cols * cw / 2, rows * ch, cols * cw / 2, rows * ch + 20, frame, 3))
    return "".join(out)


def motorbike(c=ORANGE, dark=INK, light=CREAM):
    return (
        circle(-60, 20, 28, dark) + circle(-60, 20, 12, light) + circle(-60, 20, 5, dark)
        + circle(64, 20, 28, dark) + circle(64, 20, 12, light) + circle(64, 20, 5, dark)
        + path("M-60,20 L-20,-16 L30,-16 L64,20", stroke=dark, w=7)
        + path("M-30,-20 C-30,-40 30,-44 36,-22 L20,-12 L-24,-12 Z", fill=c)
        + path("M-62,-26 L-24,-26 L-20,-18 L-58,-18 Z", fill=dark)
        + path("M36,-22 L50,-48 L62,-50", stroke=dark, w=6)
        + path("M44,-36 L64,20", stroke=dark, w=6)
        + circle(58, -40, 7, light)
        + path("M-4,-12 L-16,14 L12,14 Z", fill=dark)
    )


def phone(c=INK, screen=SKY):
    return (rect(-24, -44, 48, 88, c, 9) + rect(-19, -36, 38, 66, screen, 3)
            + circle(0, 37, 3, CREAM))


def packet(c=ORANGE, band=GOLD, label=None):
    zig_top = " ".join(f"L{-30+i*7.5},{-56 if i%2 else -50}" for i in range(9))
    zig_bot = " ".join(f"L{30-i*7.5},{56 if i%2 else 50}" for i in range(9))
    out = [path(f"M-30,-50 {zig_top} L30,50 {zig_bot} Z", fill=c),
           path("M-30,-10 L30,-10 L30,18 L-30,18 Z", fill=band)]
    if label:
        out.append(text(label, 0, 9, 11, INK, 700, "middle", 0.04, upper=True))
    return "".join(out)


def warehouse(c=CREAM, roof=INK, door=OLIVE, w=180, h=80):
    return (
        poly([(-10, -h), (w / 2, -h - 40), (w + 10, -h)], fill=roof)
        + rect(0, -h, w, h, c)
        + rect(w * 0.3, -h * 0.7, w * 0.4, h * 0.7, door)
        + "".join(line(w * 0.3, -h * 0.7 + i * 8, w * 0.7, -h * 0.7 + i * 8, CREAM, 1.5, ' opacity=".35"') for i in range(1, 7))
    )


def snowflake(c=SKY, r=24, w=4):
    out = []
    for k in range(6):
        a = math.radians(k * 60)
        x, y = r * math.cos(a), r * math.sin(a)
        out.append(line(0, 0, x, y, c, w))
        for t in (0.55,):
            bx, by = x * t, y * t
            for d in (-40, 40):
                b = a + math.radians(d + 180)
                out.append(line(bx, by, bx - 0.35 * r * math.cos(b - math.pi), by - 0.35 * r * math.sin(b - math.pi), c, w * 0.8))
    return "".join(out)


def tower_crane(c=AMBER, dark=INK):
    out = [path("M0,0 L0,-150", stroke=c, w=8), path("M-40,-150 L120,-150", stroke=c, w=8),
           path("M0,-150 L0,-176 L-40,-150 M0,-176 L120,-150", stroke=c, w=3),
           rect(-46, -160, 22, 20, dark), path("M90,-150 L90,-100", stroke=dark, w=2),
           rect(80, -100, 20, 14, dark)]
    for i in range(8):
        y = -i * 18
        out.append(path(f"M-6,{y} L6,{y-18} M6,{y} L-6,{y-18}", stroke=c, w=2))
    return "".join(out)


def building(c=CREAM, win=INK, w=60, h=120, floors=6, cols=3):
    out = [rect(0, -h, w, h, c)]
    pw = (w - 16) / cols
    ph = (h - 20) / floors
    for f_ in range(floors):
        for k in range(cols):
            out.append(rect(8 + k * pw + 2, -h + 10 + f_ * ph + 2, pw - 6, ph - 8, win, 1, ' opacity=".7"'))
    return "".join(out)


def house(c=CREAM, roof=ORANGE, door=INK):
    return (poly([(-48, -40), (0, -84), (48, -40)], fill=roof) + rect(-38, -42, 76, 42, c)
            + rect(-8, -24, 16, 24, door) + rect(-28, -32, 12, 12, door, extra=' opacity=".6"')
            + rect(16, -32, 12, 12, door, extra=' opacity=".6"'))


def tank(c=SKY, rim=CREAM, water=SEA, rx=50, ry=16, h=34):
    return (path(f"M{-rx},0 L{-rx},{h} A{rx},{ry} 0 0 0 {rx},{h} L{rx},0", fill=rim)
            + f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" fill="{water}"/>'
            + f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" fill="none" stroke="{rim}" stroke-width="4"/>'
            + path(f"M{-rx*0.5},-2 C{-rx*0.2},-8 {rx*0.2},4 {rx*0.5},-2", stroke=c, w=2, extra=' opacity=".7"'))


def factory(c=CREAM, roof=INK, w=200, h=70):
    out = [rect(0, -h, w, h, c)]
    for i in range(4):
        x = i * w / 4
        out.append(poly([(x, -h), (x + w / 4, -h - 26), (x + w / 4, -h)], fill=roof))
    out.append(rect(w * 0.8, -h - 80, 18, 80, roof))
    out.append(rect(w * 0.62, -h - 60, 14, 60, roof))
    for i in range(5):
        out.append(rect(14 + i * 36, -h + 22, 20, 18, roof, 2, ' opacity=".55"'))
    return "".join(out)


def drop(c=AMBER):
    return path("M0,-40 C14,-18 26,-4 26,12 C26,28 14,40 0,40 C-14,40 -26,28 -26,12 C-26,-4 -14,-18 0,-40 Z", fill=c)


def cow_feed_pellets(c=AMBER, seed=3):
    import random
    rnd = random.Random(seed)
    out = []
    for i in range(18):
        x = rnd.uniform(-40, 40)
        y = rnd.uniform(-10, 14) + abs(x) * 0.2
        out.append(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="7" ry="4.5" fill="{c}" transform="rotate({rnd.randint(-40,40)} {n(x)} {n(y)})"/>')
    return "".join(out)


def bank(c=CREAM, dark=INK):
    out = [poly([(-60, -70), (0, -100), (60, -70)], fill=dark), rect(-60, -70, 120, 8, dark)]
    for i in range(5):
        out.append(rect(-50 + i * 24, -60, 10, 50, c))
    out.append(rect(-66, -10, 132, 10, dark))
    return "".join(out)


def handshake_rings(a=GOLD, b=ORANGE, c=SEA):
    return (f'<circle cx="-34" cy="0" r="46" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<circle cx="34" cy="0" r="46" fill="none" stroke="{b}" stroke-width="12"/>'
            f'<circle cx="0" cy="-54" r="46" fill="none" stroke="{c}" stroke-width="12"/>')
