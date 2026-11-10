"""Builds every SVG used on the Sanjai Katari portfolio from the brief's data.

Run from anywhere:  python3 tools/svg/build.py
Output goes to assets/svg/. Text is outlined from the site's BDO Grotesk files.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "svg")
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)


def save(name, content):
    p = os.path.join(OUT, name)
    with open(p, "w") as f:
        f.write(content)
    print(f"{name:40s} {len(content)/1024:6.1f} KB")


def tag(s, x, y, size=16, fill=INK, anchor="start", weight=500, opacity=None):
    return text(s, x, y, size, fill, weight, anchor, 0.08, opacity, upper=True)


def chip(s, x, y, bg, fg, size=15, pad=12, anchor="start", weight=500):
    w = measure(s, size, weight, 0.06, upper=True) + pad * 2
    h = size * 2
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    return rect(x, y - h / 2, w, h, bg, h / 2) + text(s, x + pad, y + size * 0.36, size, fg, weight, "start", 0.06, upper=True)


def frame_label(s, x, y, fill, size=15):
    """Small `{ LABEL }` caption, echoing the page's section headers."""
    return (text("{", x, y, size, fill, 500) + tag(s, x + size * 1.1, y, size, fill)
            + text("}", x + size * 1.1 + measure(s, size, 500, 0.08, True) + size * 0.5, y, size, fill, 500))


# ================================================================ loader frames
def loader_heritage():
    W, H = 1600, 900
    b = [rect(0, 0, W, H, SAND)]
    b.append(circle(1250, 250, 150, GOLD))
    b.append(rect(0, 660, W, 240, "#e9cfb4"))
    # kiln & chimney
    b.append(g(factory(CREAM, BROWN, 340, 150), 980, 660))
    # row of pickle jars
    for i, (x, s) in enumerate(((180, 1.9), (420, 2.4), (690, 1.7))):
        b.append(g(jar(CLAY if i != 1 else "#a9532f", AMBER, BROWN, CREAM), x, 660 - 64 * s + 10, s))
    # bricks stack
    for row in range(3):
        for k in range(3 - row):
            b.append(g(brick(), 1380 + k * 72 + row * 36, 640 - row * 34, 0.85))
    b.append(text("1974", 90, 250, 220, BROWN, 600, ls=-0.03))
    b.append(tag("Katari Ceramic Industry · pickle jars & refractory bricks", 96, 320, 26, BROWN))
    return svg(W, H, "".join(b), title="Katari Ceramic Industry, founded 1974")


def loader_sea():
    W, H = 1600, 900
    b = [rect(0, 0, W, H, GOLD)]
    for i in range(7):
        y = 560 + i * 52
        b.append(path(f"M0,{y} " + " ".join(f"Q{x+60},{y-18} {x+120},{y} T{x+240},{y}" for x in range(0, W, 240)),
                      stroke=AMBER, w=6, extra=f' opacity="{0.9 - i*0.1:.2f}"'))
    b.append(g(crab(MUD, GOLD), 800, 470, 3.1))
    b.append(g(plane(INK), 1290, 170, 1.1, -8))
    b.append(path("M330,300 C600,120 1000,120 1180,190", stroke=INK, w=4, extra=' stroke-dasharray="4 16" opacity=".6"'))
    b.append(tag("Live mud crab · Chennai → Singapore · Malaysia · Shanghai", 96, 120, 26, INK))
    return svg(W, H, "".join(b), title="Live mud crab export")


def loader_farm():
    W, H = 1600, 900
    b = [rect(0, 0, W, H, "#dfe7cf")]
    b.append(circle(1260, 200, 110, GOLD))
    horizon = 520
    b.append(rect(0, horizon, W, H - horizon, MOSS))
    for i in range(-16, 17):
        x0 = 800 + i * 40
        x1 = 800 + i * 260
        b.append(line(x0, horizon, x1, H + 40, LEAF, 10, ' opacity=".55"'))
    for k in range(4):
        b.append(g(polyhouse("#f3f6ee", LEAF, 210, 90), 640 + k * 190, horizon + 2, 0.85))
    b.append(g(solar(NAVY, CREAM, 6, 2, 26, 18), 1330, horizon - 62, 1.3))
    b.append(g(palm(BROWN, LEAF), 1500, horizon + 10, 1.4))
    b.append(g(palm(BROWN, MOSS), 1130, horizon + 6, 1.0))
    b.append(text("105", 96, 330, 200, LEAF, 600, ls=-0.03))
    b.append(tag("acres of integrated farms near Chennai", 100, 390, 26, LEAF))
    return svg(W, H, "".join(b), title="Saathviga Integrated Agro Farms")


# ================================================================ world map
LAND = [
    # North America
    [(-168, 66), (-162, 70), (-140, 70), (-125, 72), (-95, 72), (-80, 74), (-62, 66), (-55, 52), (-66, 45),
     (-70, 42), (-76, 35), (-81, 31), (-80, 25), (-82, 28), (-90, 30), (-97, 26), (-97, 21), (-92, 18),
     (-87, 21), (-88, 16), (-83, 10), (-79, 8), (-85, 11), (-92, 15), (-105, 20), (-110, 24), (-112, 30),
     (-117, 33), (-124, 40), (-124, 48), (-131, 55), (-140, 60), (-152, 59), (-165, 60)],
    [(-120, 72), (-80, 72), (-75, 80), (-90, 82), (-115, 78)],
    [(-73, 78), (-60, 82), (-30, 83), (-20, 80), (-20, 70), (-42, 60), (-50, 64), (-55, 70), (-68, 76)],
    [(-85, 22), (-77, 20), (-74, 20), (-80, 23)],
    # South America
    [(-80, 9), (-72, 12), (-62, 11), (-52, 5), (-50, 0), (-35, -5), (-35, -9), (-39, -15), (-41, -22),
     (-48, -26), (-53, -34), (-58, -38), (-63, -41), (-65, -46), (-68, -51), (-70, -55), (-74, -50),
     (-74, -43), (-72, -30), (-71, -18), (-76, -14), (-81, -6), (-80, -1), (-78, 2), (-77, 7)],
    # Africa
    [(-17, 21), (-16, 28), (-9, 32), (-6, 36), (10, 37), (11, 33), (20, 31), (25, 32), (32, 31), (34, 28),
     (38, 22), (43, 12), (51, 12), (50, 8), (41, -2), (40, -11), (35, -20), (33, -26), (27, -34), (20, -35),
     (17, -29), (12, -17), (13, -6), (9, -1), (9, 4), (4, 6), (-4, 5), (-8, 4), (-13, 8), (-17, 14)],
    [(44, -25), (47, -25), (50, -15), (49, -12), (44, -17)],
    # Arabia
    [(35, 28), (39, 21), (43, 13), (52, 16), (59, 22), (56, 26), (51, 24), (48, 30), (39, 32), (35, 32)],
    # Europe
    [(-9, 37), (-9, 43), (-1, 44), (-4, 48), (2, 51), (5, 53), (9, 54), (14, 54), (21, 55), (24, 58), (30, 60),
     (40, 62), (50, 60), (50, 45), (40, 41), (28, 41), (26, 40), (23, 37), (20, 40), (19, 42), (13, 45),
     (12, 44), (8, 44), (3, 43), (-2, 37)],
    [(8, 44), (13, 46), (13, 44), (16, 41), (18, 40), (16, 38), (15, 40), (11, 42)],
    [(5, 58), (5, 62), (10, 64), (15, 68), (20, 70), (28, 71), (30, 69), (25, 65), (22, 62), (18, 60), (17, 57),
     (12, 56), (8, 58)],
    [(-5, 50), (1, 51), (2, 53), (-1, 55), (-3, 58), (-6, 58), (-5, 55), (-3, 54), (-5, 52)],
    [(-10, 52), (-6, 52), (-6, 55), (-9, 55)],
    [(-24, 64), (-14, 64), (-14, 66), (-22, 66)],
    # Asia
    [(28, 41), (40, 41), (50, 45), (50, 60), (40, 62), (30, 60), (30, 70), (45, 68), (60, 69), (70, 73),
     (80, 73), (95, 77), (105, 78), (115, 74), (130, 71), (150, 72), (160, 70), (180, 70), (180, 65),
     (172, 63), (163, 60), (160, 55), (156, 51), (150, 59), (140, 59), (137, 54), (141, 52), (140, 48),
     (135, 43), (130, 42), (129, 35), (126, 35), (125, 38), (122, 40), (118, 38), (122, 37), (120, 34),
     (122, 30), (119, 25), (114, 22), (108, 21), (106, 17), (109, 12), (105, 9), (100, 13), (99, 8),
     (103, 1), (101, 3), (98, 8), (98, 16), (94, 17), (92, 22), (88, 22), (85, 26), (78, 30), (72, 33),
     (68, 30), (62, 25), (57, 26), (51, 27), (48, 30), (36, 32), (36, 36)],
    [(68, 23), (72, 22), (73, 17), (75, 12), (77, 8), (80, 10), (80, 15), (83, 18), (87, 21), (89, 22),
     (92, 22), (92, 26), (88, 27), (80, 30), (74, 34), (70, 30)],
    [(79.6, 6), (82, 6.5), (82, 8.5), (80.3, 10)],
    [(130, 31), (132, 34), (135, 34), (140, 35), (141, 38), (142, 42), (145, 44), (141, 45), (140, 41),
     (139, 38), (136, 36), (132, 35)],
    [(120, 18), (122, 18), (126, 8), (125, 6), (121, 12)],
    [(120, 22), (122, 25), (121, 25)],
    [(109, 1), (110, -3), (116, -4), (119, 1), (117, 7), (113, 3)],
    [(95, 5), (98, 4), (104, -2), (106, -6), (102, -4), (97, 2)],
    [(105, -6), (114, -7), (114, -8.5), (106, -7.5)],
    [(119, -5), (121, 1), (124, 1), (121, -2), (122, -5)],
    [(131, -1), (141, -3), (150, -10), (143, -9), (138, -8), (132, -4)],
    # Australia & NZ
    [(114, -22), (114, -34), (118, -35), (124, -33), (131, -31), (135, -35), (138, -34), (140, -38),
     (146, -39), (150, -37), (153, -30), (153, -25), (146, -19), (142, -11), (141, -17), (136, -12),
     (130, -12), (126, -14), (122, -17)],
    [(172, -35), (175, -37), (178, -38), (174, -42), (171, -45), (167, -46), (170, -43), (174, -39)],
]


def inside(pt, poly_):
    x, y = pt
    c = False
    j = len(poly_) - 1
    for i in range(len(poly_)):
        xi, yi = poly_[i]
        xj, yj = poly_[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            c = not c
        j = i
    return c


def trade_map():
    W, H = 1600, 900
    lon0, lon1, lat0, lat1 = -125, 160, -42, 72
    k = W / (lon1 - lon0)
    top = 170

    def P(lon, lat):
        return ((lon - lon0) * k, top + (lat1 - lat) * k)

    dots = []
    step = 2.0
    lat = lat1
    row = 0
    while lat > lat0:
        lon = lon0 + (step / 2 if row % 2 else 0)
        while lon < lon1:
            if any(inside((lon, lat), p) for p in LAND):
                x, y = P(lon, lat)
                dots.append(f"M{n(x)},{n(y)}h0")
            lon += step
        lat -= step * 0.9
        row += 1
    land = f'<path d="{"".join(dots)}" stroke="{CREAM}" stroke-opacity=".22" stroke-width="5.2" stroke-linecap="round"/>'

    hub = P(80.27, 13.08)
    markets = {
        "Singapore": (103.82, 1.35, (16, 30), "start"),
        "Malaysia": (101.69, 3.14, (16, -14), "start"),
        "Shanghai": (121.47, 31.23, (-14, -14), "end"),
        "Japan": (139.69, 35.69, (12, 30), "start"),
        "USA": (-74.0, 40.7, (0, -20), "middle"),
        "Europe": (4.48, 51.92, (0, -20), "middle"),
        "Sri Lanka": (79.86, 6.93, (-14, 22), "end"),
        "Thailand": (100.50, 13.75, (0, -16), "middle"),
        "Vietnam": (106.70, 10.82, (14, 6), "start"),
        "Dubai": (55.27, 25.20, (0, 28), "middle"),
        "Turkey": (28.98, 41.01, (0, -18), "middle"),
    }
    routes = [
        # (market, kind, bend)
        ("Singapore", "air", -0.35), ("Malaysia", "air", -0.45), ("Shanghai", "air", -0.3),
        ("Singapore", "sea", 0.3), ("Malaysia", "sea", 0.25), ("Japan", "sea", 0.25),
        ("USA", "sea", 0.22), ("Europe", "sea", 0.25), ("Sri Lanka", "trade", -0.9),
        ("Thailand", "agri", -0.5), ("Vietnam", "agri", 0.45), ("Singapore", "agri", 0.6),
        ("Sri Lanka", "agri", 0.9), ("Dubai", "agri", 0.3), ("Turkey", "agri", 0.3),
    ]
    style = """
      .base{fill:none;stroke-linecap:round}
      .air{stroke:#ffcd71;stroke-width:2.6;stroke-dasharray:3 12;animation:flow 1.6s linear infinite}
      .sea{stroke:#bfd7ea;stroke-width:2.2;opacity:.45}
      .trade{stroke:#eb381c;stroke-width:3}
      .agri{stroke:#9ccf6a;stroke-width:2.2;opacity:.5}
      .pulse{fill:none;stroke-width:5;stroke-linecap:round;stroke-dasharray:.07 1;stroke-dashoffset:1.07;animation:travel 4.2s cubic-bezier(.45,0,.25,1) infinite}
      .ring{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out infinite}
      .r2{animation-delay:1.2s}
      @keyframes flow{to{stroke-dashoffset:-30}}
      @keyframes travel{0%{stroke-dashoffset:1.07}80%,100%{stroke-dashoffset:0}}
      @keyframes ring{0%{transform:scale(.4);opacity:.9}100%{transform:scale(2.6);opacity:0}}
      @media (prefers-reduced-motion:reduce){*{animation:none!important}.pulse{stroke-dashoffset:0;stroke-dasharray:none;opacity:.6}}
    """
    b = [rect(0, 0, W, H, "#0f0f0f"), land]
    for i, (m, kind, bend) in enumerate(routes):
        lon, lat_, _, _ = markets[m]
        x2, y2 = P(lon, lat_)
        x1, y1 = hub
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        cx, cy = mx + dy * bend, my - dx * bend
        if L < 80:
            cx, cy = mx + (46 if kind == "agri" else -46), my
        d = f"M{n(x1)},{n(y1)} Q{n(cx)},{n(cy)} {n(x2)},{n(y2)}"
        b.append(f'<path class="base {kind}" d="{d}"/>')
        if kind != "air":
            col = {"sea": SKY, "trade": ORANGE, "agri": "#9ccf6a"}[kind]
            b.append(f'<path class="pulse" pathLength="1" stroke="{col}" d="{d}" style="animation-delay:{i*0.45:.2f}s"/>')
    for idx, (m, (lon, lat_, (ox, oy), anc)) in enumerate(markets.items()):
        x, y = P(lon, lat_)
        b.append(circle(x, y, 6, CREAM))
        b.append(f'<circle class="ring" cx="{n(x)}" cy="{n(y)}" r="7" fill="none" stroke="{CREAM}" stroke-width="2" style="animation-delay:{idx*0.3:.1f}s"/>')
        b.append(tag(m, x + ox, y + oy, 17, CREAM, anc))
    hx, hy = hub
    b.append(f'<circle class="ring" cx="{n(hx)}" cy="{n(hy)}" r="10" fill="none" stroke="{GOLD}" stroke-width="3"/>')
    b.append(f'<circle class="ring r2" cx="{n(hx)}" cy="{n(hy)}" r="10" fill="none" stroke="{GOLD}" stroke-width="3"/>')
    b.append(circle(hx, hy, 10, GOLD))
    b.append(tag("Chennai", hx - 18, hy + 6, 20, GOLD, "end", 600))

    # headline + legend
    b.append(frame_label("Global reach", 64, 74, CREAM, 16))
    b.append(text("Chennai to eleven markets.", 64, 140, 56, CREAM, 500, ls=-0.02))
    lx = 1040
    legend = [
        (GOLD, ' stroke-dasharray="3 8"', "Live mud crab · air cargo · Phoenix"),
        (SKY, "", "Frozen seafood · sea freight · Theja Marine"),
        (ORANGE, "", "Wholesale trade · Bharath Lanka, Colombo"),
        ("#9ccf6a", "", "Agri-commodity exports · Rise and Shine"),
    ]
    for i, (col, dash, label) in enumerate(legend):
        y = 50 + i * 32
        b.append(line(lx, y, lx + 40, y, col, 3, dash))
        b.append(tag(label, lx + 56, y + 6, 15, CREAM))
    b.append(tag("Sourcing across Tamil Nadu · Andhra Pradesh · Maharashtra · Madhya Pradesh · processing plants across India", 64, 860, 15, CREAM, opacity=0.6))
    return svg(W, H, "".join(b), style=style, title="Trade routes from Chennai to eleven markets")


# ================================================================ strengths (accordion media)
def globe(r=120, c=CREAM, wline=2.5):
    out = [f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{c}" stroke-width="{wline*1.4}"/>']
    for k in (-60, -30, 0, 30, 60):
        yy = r * math.sin(math.radians(k))
        rx = r * math.cos(math.radians(k))
        out.append(f'<ellipse cx="0" cy="{n(yy)}" rx="{n(rx)}" ry="{n(rx*0.18)}" fill="none" stroke="{c}" stroke-width="{wline}" opacity=".5"/>')
    for k in (0.25, 0.6, 0.9):
        out.append(f'<ellipse cx="0" cy="0" rx="{n(r*k)}" ry="{r}" fill="none" stroke="{c}" stroke-width="{wline}" opacity=".5"/>')
    return "".join(out)


def strength_trade():
    W, H = 800, 450
    b = [rect(0, 0, W, H, NAVY), g(globe(150, CREAM), 560, 240)]
    b.append(path("M430,330 Q560,110 700,170", stroke=GOLD, w=3, extra=' stroke-dasharray="3 10"'))
    b.append(g(plane(GOLD), 700, 160, 0.45, -18))
    b.append(g(ship(INK, (ORANGE, GOLD, SKY, CREAM)), 470, 380, 0.6))
    b.append(text("11", 44, 230, 190, GOLD, 600, ls=-0.04))
    b.append(tag("markets", 56, 270, 22, CREAM))
    b.append(tag("SG · MY · CN · US · JP · EU", 56, 362, 17, CREAM, opacity=0.7))
    b.append(tag("LK · TH · AE · TR · VN", 56, 390, 17, CREAM, opacity=0.7))
    return svg(W, H, "".join(b), title="International trade across eleven markets")


def strength_seafood():
    W, H = 800, 450
    b = [rect(0, 0, W, H, GOLD), rect(400, 0, 400, H, NAVY)]
    b.append(g(crab(MUD, GOLD), 210, 250, 1.35))
    b.append(g(shrimp("#f08a5d"), 560, 250, 1.3))
    b.append(g(snowflake(SKY, 22, 4), 720, 90))
    b.append(tag("Live · Phoenix", 40, 60, 18, INK))
    b.append(tag("Frozen · Theja Marine", 440, 60, 18, CREAM))
    b.append(chip("MPEDA-registered", 40, 405, INK, GOLD, 14))
    b.append(chip("~₹100 Cr each", 440, 405, CREAM, NAVY, 14))
    return svg(W, H, "".join(b), title="Seafood export, live and frozen")


def strength_sourcing():
    W, H = 800, 450
    b = [rect(0, 0, W, H, SAND)]
    cx, cy = 400, 225
    nodes = [("Crab farmers", 130, 90), ("Processing plants", 640, 80), ("Mills", 110, 340),
             ("Markets", 690, 330), ("Tamil Nadu", 300, 60), ("Andhra Pradesh", 520, 380),
             ("Maharashtra", 250, 400), ("Madhya Pradesh", 560, 190)]
    for s, x, y in nodes:
        b.append(path(f"M{cx},{cy} Q{(cx+x)/2+20},{(cy+y)/2-30} {x},{y}", stroke=BROWN, w=2, extra=' opacity=".45"'))
    for s, x, y in nodes:
        state = s in ("Tamil Nadu", "Andhra Pradesh", "Maharashtra", "Madhya Pradesh")
        b.append(chip(s, x, y, CREAM if state else INK, INK if state else SAND, 14, anchor="middle"))
    b.append(circle(cx, cy, 52, ORANGE))
    b.append(text("Chennai", cx, cy + 6, 18, CREAM, 600, "middle"))
    return svg(W, H, "".join(b), title="Sourcing and supplier networks")


def strength_farming():
    W, H = 800, 450
    b = [rect(0, 0, W, H, LEAF)]
    cx, cy, R = 560, 225, 135
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{CREAM}" stroke-width="3" stroke-dasharray="6 10" opacity=".55"/>')
    items = [(crab(MUD, GOLD), 0.42, -90), (goat(PAPER, INK), 0.62, 0), (hen(PAPER), 0.62, 90), (leaf(MOSS), 0.9, 180)]
    for body, s, ang in items:
        a = math.radians(ang)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        b.append(circle(x, y, 50, "#2d4526"))
        b.append(g(body, x, y + 4, s))
    for ang in (-45, 45, 135, 225):
        a = math.radians(ang)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        b.append(g(poly([(-8, -9), (10, 0), (-8, 9)], fill=GOLD), x, y, 1, ang + 90))
    b.append(text("105", 44, 220, 140, GOLD, 600, ls=-0.04))
    b.append(tag("acres · one loop", 50, 262, 20, CREAM))
    b.append(tag("Seafood · goats · poultry · greens", 50, 400, 16, CREAM, opacity=0.75))
    return svg(W, H, "".join(b), title="Integrated farming loop")


def strength_distribution():
    W, H = 800, 450
    b = [rect(0, 0, W, H, ORANGE), rect(0, 330, W, 120, "#c92e15")]
    b.append(g(motorbike(GOLD, INK, CREAM), 220, 290, 1.5))
    b.append(g(truck(CREAM, INK, INK), 560, 316, 1.1))
    b.append(g(packet(GOLD, CREAM), 470, 150, 0.9, -10))
    b.append(g(packet(CREAM, GOLD), 545, 140, 0.9, 6))
    b.append(g(phone(INK, SKY), 650, 150, 1.0, 8))
    b.append(tag("Dealership · 2009–2026", 40, 60, 18, CREAM))
    b.append(tag("Distribution · 2008–2016", 440, 60, 18, CREAM))
    return svg(W, H, "".join(b), title="Distribution and dealership operations")


def strength_turnaround():
    W, H = 800, 450
    b = [rect(0, 0, W, H, INK)]
    for i in range(6):
        y = 90 + i * 55
        b.append(line(60, y, 740, y, CREAM, 1, ' opacity=".12"'))
    pts = [(60, 160), (150, 200), (240, 260), (320, 330), (390, 345), (460, 300), (540, 230), (620, 150), (720, 80)]
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    b.append(path(d + " L720,390 L60,390 Z", fill=GOLD, extra=' opacity=".12"'))
    b.append(path(d, stroke=GOLD, w=6))
    b.append(g(poly([(-14, -10), (12, 0), (-14, 10)], fill=GOLD), 726, 76, 1.3, -38))
    b.append(circle(390, 345, 9, ORANGE))
    b.append(tag("loss-making unit", 400, 380, 15, ORANGE))
    b.append(tag("Consulting · 2003–2012", 60, 60, 18, CREAM))
    return svg(W, H, "".join(b), title="Business turnaround and consulting")


def strength_partnerships():
    W, H = 800, 450
    b = [rect(0, 0, W, H, CREAM), g(handshake_rings(GOLD, ORANGE, SEA), 560, 260, 1.5)]
    b.append(tag("Export partners", 40, 120, 20, INK))
    b.append(tag("The White Nile, Kochi", 40, 160, 20, INK, opacity=0.65))
    b.append(tag("Co-founder · Colombo", 40, 200, 20, INK, opacity=0.65))
    b.append(tag("Ex-FAO aquaculture advisor", 40, 240, 20, INK, opacity=0.65))
    b.append(text("Partners", 40, 390, 72, INK, 500, ls=-0.03))
    return svg(W, H, "".join(b), title="Strategic partnerships")


def strength_land():
    W, H = 800, 450
    b = [rect(0, 0, W, H, OLIVE)]
    for r_ in range(3):
        for c_ in range(5):
            x, y = 420 + c_ * 74, 60 + r_ * 112
            fill = ["#8b8068", "#94a06a", "#6f8f4e", "#a99a7c", "#8b8068"][(r_ + c_) % 5]
            b.append(rect(x, y, 66, 104, fill, 4))
    b.append(g(building(CREAM, INK, 50, 100, 5, 2), 440, 380))
    b.append(g(building(SAND, INK, 60, 140, 7, 3), 500, 380))
    b.append(g(house(CREAM, ORANGE, INK), 620, 380, 0.9))
    b.append(g(tower_crane(GOLD, INK), 720, 380, 1.0))
    b.append(rect(400, 380, 400, 70, "#5f5645"))
    b.append(tag("Kanchipuram · Tiruvallur", 40, 60, 18, CREAM))
    b.append(text("Land &", 40, 318, 48, CREAM, 500, ls=-0.03))
    b.append(text("infrastructure", 40, 370, 48, CREAM, 500, ls=-0.03))
    return svg(W, H, "".join(b), title="Land and infrastructure development")


# ================================================================ venture panels (600x600)
def venture_phoenix():
    W = H = 600
    b = [rect(0, 0, W, H, MUD)]
    for i in range(6):
        b.append(circle(300, 360, 60 + i * 46, "none", f' stroke="{GOLD}" stroke-width="1.5" opacity="{0.35 - i*0.05:.2f}"'))
    b.append(g(crab("#2e2619", GOLD), 300, 380, 1.75))
    b.append(path("M70,170 C200,60 400,60 520,120", stroke=GOLD, w=3, extra=' stroke-dasharray="3 12"'))
    b.append(g(plane(GOLD), 520, 118, 0.55, 14))
    b.append(tag("Chennai", 40, 205, 16, GOLD))
    b.append(tag("SG · MY · Shanghai", 560, 175, 16, GOLD, "end"))
    b.append(tag("Live mud crab · air cargo", 40, 60, 18, CREAM))
    b.append(chip("Farm → flight", 40, 552, GOLD, INK, 14))
    return svg(W, H, "".join(b), title="Phoenix: live mud crab by air")


def venture_theja():
    W = H = 600
    b = [rect(0, 0, W, H, NAVY)]
    b.append(rect(0, 330, W, 270, DEEP))
    for i in range(5):
        y = 345 + i * 40
        b.append(path(f"M0,{y} " + " ".join(f"Q{x+30},{y-8} {x+60},{y} T{x+120},{y}" for x in range(0, W, 120)),
                      stroke=SEA, w=3, extra=f' opacity="{0.8 - i*0.14:.2f}"'))
    b.append(g(ship(INK, (ORANGE, GOLD, SKY, CREAM)), 300, 330, 1.25))
    # ice block with the three products
    b.append(rect(40, 90, 520, 120, "#e8f1f8", 18, ' opacity=".12"'))
    b.append(g(shrimp("#f08a5d"), 125, 150, 0.55))
    b.append(g(fish(SKY, "#8fb3d1"), 300, 150, 0.85))
    b.append(g(squid(SAND, CLAY), 470, 160, 0.75))
    b.append(g(snowflake(CREAM, 14, 3), 545, 60))
    b.append(tag("Shrimp · fish · cephalopods", 40, 60, 18, CREAM))
    b.append(tag("USA · Japan · Europe · SG · MY", 40, 556, 16, CREAM, opacity=0.8))
    return svg(W, H, "".join(b), title="Theja Marine: frozen seafood by sea")


def venture_saathviga():
    W = H = 600
    b = [rect(0, 0, W, H, "#2c4326")]
    plots = [
        (30, 90, 250, 150, "#1f5e73", "Mud crab · 500k seeds"),
        (290, 90, 280, 150, "#2a7088", "Biofloc · 24 ponds"),
        (30, 250, 170, 140, MOSS, "Goatery"),
        (210, 250, 130, 140, "#8aa35e", "Fodder · 15 ac"),
        (350, 250, 220, 140, SAND, "Poultry sheds"),
        (30, 400, 330, 160, "#e9efe4", "Polyhouses × 4"),
        (370, 400, 200, 160, NAVY, "Solar"),
    ]
    for x, y, w, h, fill, lab in plots:
        b.append(rect(x, y, w, h, fill, 10))
    # ponds
    for i in range(6):
        b.append(rect(305 + (i % 3) * 88, 122 + (i // 3) * 56, 76, 44, "#4fa3b8", 6, ' opacity=".6"'))
    b.append(g(crab(MUD, GOLD), 155, 175, 0.55))
    b.append(g(goat(PAPER, INK), 112, 330, 0.7))
    for i in range(3):
        b.append(rect(370, 285 + i * 30, 180, 18, CREAM, 4))
    b.append(g(hen(PAPER), 520, 352, 0.38))
    for k in range(3):
        b.append(g(polyhouse("#f7faf3", MOSS, 92, 60), 48 + k * 102, 520, 1))
    b.append(g(solar(SKY, CREAM, 5, 2, 30, 22), 395, 440, 1))
    for x, y, w, h, fill, lab in plots:
        dark = fill in (SAND, "#e9efe4", "#8aa35e")
        b.append(tag(lab, x + 12, y + 24, 13, INK if dark else CREAM))
    b.append(tag("105 acres · 7 farm sites", 30, 58, 18, GOLD))
    return svg(W, H, "".join(b), title="Saathviga farm plan")


def venture_kamatchi():
    W = H = 600
    b = [rect(0, 0, W, H, "#f3d9bf")]
    b.append(g(warehouse(CREAM, BROWN, OLIVE, 300, 130), 150, 330))
    b.append(tag("Godown · Red Hills, Chennai", 300, 132, 15, BROWN, "middle"))
    b.append(g(snowflake(SEA, 16, 3), 528, 196))
    b.append(tag("500 MT cold", 528, 236, 13, BROWN, "middle"))
    b.append(tag("storage · Guntur", 528, 254, 13, BROWN, "middle", opacity=0.7))
    b.append(rect(0, 330, W, 270, "#e3c3a1"))
    labels = [("Rice", SAND), ("Dal", "#f6e3c4"), ("Wheat", "#efdcb8"), ("Chilli", "#f4c7b0"), ("Sugar", CREAM)]
    for i, (lab, c) in enumerate(labels):
        b.append(g(sack(c, BROWN, lab, INK), 80 + i * 110, 430 + (i % 2) * 16, 1.05))
    b.append(chip("600+ customers", 40, 560, INK, SAND, 14))
    b.append(chip("APEDA · IEC", 560, 560, BROWN, SAND, 14, anchor="end"))
    b.append(tag("Rice · pulses · grains · spices · oils · flour · sugar · onion", 40, 60, 14, BROWN))
    return svg(W, H, "".join(b), title="Kamatchi Agro Farms: commodity trading")


def venture_lanka():
    W = H = 600
    b = [rect(0, 0, W, H, SEA)]
    # stylised southern tip of India and Sri Lanka
    india = ("M0,0 L330,0 L330,40 C318,70 300,100 296,140 C292,170 290,200 284,232 C276,270 262,300 246,330 "
             "C230,360 214,392 200,420 C192,436 184,446 176,452 C168,446 160,430 150,410 C134,378 118,340 100,300 "
             "C86,268 70,240 50,214 C34,194 16,178 0,166 Z")
    lanka = ("M300,452 C318,440 340,450 352,478 C364,506 362,540 346,560 C332,576 310,578 296,562 "
             "C282,546 278,516 282,490 C285,472 290,460 300,452 Z")
    b.append(path(india, fill="#2f63d6"))
    b.append(path(lanka, fill="#5b86e5"))
    b.append(path("M180,452 C230,470 270,462 300,456", stroke="#5b86e5", w=2, extra=' stroke-dasharray="2 6" opacity=".7"'))
    b.append(circle(284, 232, 9, GOLD) + tag("Chennai", 270, 238, 15, CREAM, "end"))
    b.append(circle(296, 540, 9, ORANGE) + tag("Colombo", 278, 546, 15, CREAM, "end"))
    b.append(path("M290,244 C350,320 360,440 304,530", stroke=CREAM, w=3, extra=' stroke-dasharray="2 10"'))
    # goods
    goods = [
        (430, 150, f'<circle r="28" fill="{GOLD}"/>' + path("M-10,26 L10,26 L8,40 L-8,40 Z", fill=CREAM)),  # bulb
        (520, 240, path("M-30,26 L18,-22 M8,-34 C22,-40 36,-28 30,-14 L20,-24 L12,-16 L22,-6 C8,0 -4,-14 2,-26", stroke=CREAM, w=8)),  # wrench
        (430, 300, f'<circle r="30" fill="{CREAM}"/>' + path("M-30,0 C-10,-12 10,12 30,0 M0,-30 C-12,-10 12,10 0,30", stroke=SEA, w=4)),  # ball
        (520, 380, rect(-34, -12, 68, 24, GOLD, 4) + rect(-44, -18, 14, 36, GOLD, 3) + rect(30, -18, 14, 36, GOLD, 3)),  # pipe
        (440, 450, rect(-30, -24, 60, 44, CREAM, 3) + poly([(-30, -24), (0, -44), (30, -24)], fill=GOLD)),  # materials crate
    ]
    for x, y, body in goods:
        b.append(g(body, x, y))
    b.append(tag("Wholesale only · no retail", 560, 86, 15, CREAM, "end", opacity=0.7))
    b.append(tag("Import · export · distribution", 560, 60, 15, CREAM, "end"))
    return svg(W, H, "".join(b), title="Bharath Lanka Trading, Colombo")


def gear(r=40, teeth=10, c=GOLD):
    pts = []
    for i in range(teeth * 2):
        a = math.pi * i / teeth
        rr = r if i % 2 == 0 else r * 0.78
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return poly(pts, fill=c) + circle(0, 0, r * 0.35, INK)


def venture_jayadurga():
    W = H = 600
    b = [rect(0, 0, W, H, "#2a2a2a"), rect(0, 420, W, 180, "#333")]
    b.append(path("M0,420 L600,420", stroke=GOLD, w=2, extra=' opacity=".4"'))
    b.append(g(motorbike(ORANGE, "#111", CREAM), 300, 370, 2.3))
    b.append(g(gear(46, 10, GOLD), 500, 120))
    b.append(g(gear(28, 8, AMBER), 440, 70))
    b.append(tag("Sales · service · spares · after-sales", 40, 560, 15, CREAM))
    b.append(tag("2009 – Mar 2026", 40, 60, 18, GOLD))
    return svg(W, H, "".join(b), title="Jayadurga Motors two-wheeler dealership")


def venture_maruthy():
    W = H = 600
    b = [rect(0, 0, W, H, "#d93a1e")]
    b.append(rect(0, 440, W, 160, "#b52c13"))
    b.append(g(truck(CREAM, GOLD, INK), 330, 440, 2.0))
    b.append(text("FMCG", 300 - 40 + 0, 405, 30, INK, 700, "middle"))
    b.append(g(packet(GOLD, CREAM, "Chips"), 110, 200, 1.3, -12))
    b.append(g(packet(CREAM, GOLD, "Snacks"), 210, 185, 1.3, 8))
    b.append(g(sack(SAND, BROWN, "Atta"), 330, 205, 1.05))
    b.append(g(phone(INK, SKY), 470, 195, 1.5, 10))
    b.append(tag("Snacks · atta · mobiles", 40, 60, 18, CREAM))
    b.append(tag("2008 – 2016", 560, 60, 18, CREAM, "end"))
    return svg(W, H, "".join(b), title="Maruthy Traders distribution")


# ================================================================ projects
def project_bluebay():
    W = H = 600
    b = [rect(0, 0, W, H, "#0b3a4a")]
    rows = [
        ("0.6M", "crablets / yr", crab(MUD, GOLD), 0.42),
        ("0.5M", "Asian seabass / yr", fish("#c9d6df", "#9fb2c0"), 0.55),
        ("0.3M", "grouper / yr", fish(AMBER, CLAY), 0.55),
        ("75M", "shrimp seed / yr", shrimp("#f08a5d"), 0.45),
    ]
    for i, (num, lab, motif, s) in enumerate(rows):
        x = 40 + (i % 2) * 270
        y = 120 + (i // 2) * 230
        b.append(rect(x, y, 250, 210, "#0f4a5d", 16))
        b.append(g(tank(SKY, "#d7e7ee", "#2a7088", 70, 20, 30), x + 125, y + 150))
        b.append(g(motif, x + 125, y + 150, s * 0.7))
        b.append(text(num, x + 20, y + 58, 44, GOLD, 600, ls=-0.02))
        b.append(tag(lab, x + 22, y + 84, 13, CREAM))
    b.append(tag("Annual output · multi-species hatchery", 40, 70, 16, CREAM))
    return svg(W, H, "".join(b), title="BlueBay Hatcheries annual output")


def project_greenline():
    W = H = 600
    b = [rect(0, 0, W, H, "#1e3b2b")]
    b.append(tag("Inputs · MT per day", 40, 60, 15, GOLD))
    b.append(rect(40, 80, 240, 96, "#284d38", 12))
    b.append(text("80–100", 58, 132, 36, CREAM, 600))
    b.append(tag("from harbours", 60, 160, 13, CREAM, opacity=0.8))
    b.append(rect(320, 80, 240, 96, "#284d38", 12))
    b.append(text("30–50", 338, 132, 36, CREAM, 600))
    b.append(tag("from landing centres", 340, 160, 13, CREAM, opacity=0.8))
    for x in (160, 440):
        b.append(path(f"M{x},180 C{x},220 300,210 300,250", stroke=GOLD, w=3, extra=' stroke-dasharray="2 8"'))
    for i, xx in enumerate((210, 260, 330, 390)):
        b.append(g(fish(SKY, "#8fb3d1"), xx, 225 + (i % 2) * 8, 0.18))
    b.append(g(factory(CREAM, INK, 220, 80), 190, 360))
    b.append(text("Trash fish & by-catch", 300, 396, 15, CREAM, 500, "middle", opacity=0.8))
    outs = [("25 MT", "fishmeal", cow_feed_pellets(AMBER)), ("6 MT", "fish oil", drop(GOLD)), ("6 MT", "fish paste", rect(-26, -18, 52, 36, CLAY, 8))]
    for i, (num, lab, icon) in enumerate(outs):
        x = 40 + i * 180
        b.append(rect(x, 420, 160, 150, "#284d38", 12))
        b.append(g(icon, x + 120, 470, 0.7))
        b.append(text(num, x + 16, 470, 30, GOLD, 600))
        b.append(tag(lab, x + 18, 548, 13, CREAM))
        b.append(tag("per day", x + 18, 528, 11, CREAM, opacity=0.6))
    return svg(W, H, "".join(b), title="Green Line Fish Meal process")



# ================================================================ 2020s projects and new strengths
def dialyzer(body="#f4f7f9", blood=ORANGE, fluid=SKY, cap=INK, h=260, w=74, tube=140):
    """Hollow-fibre haemodialyzer: a clear cylinder with blood ports on the ends
    and dialysate ports on the side."""
    out = [
        rect(-w / 2, -h / 2, w, h, body, 14),
        rect(-w / 2 - 6, -h / 2 - 10, w + 12, 26, cap, 8),
        rect(-w / 2 - 6, h / 2 - 16, w + 12, 26, cap, 8),
        rect(-8, -h / 2 - 34, 16, 26, cap, 4),
        rect(-8, h / 2 + 8, 16, 26, cap, 4),
        rect(w / 2 - 2, -h / 2 + 34, 26, 14, cap, 4),
        rect(-w / 2 - 24, h / 2 - 48, 26, 14, cap, 4),
    ]
    for i in range(7):
        x = -w / 2 + 10 + i * (w - 20) / 6
        out.append(line(x, -h / 2 + 22, x, h / 2 - 22, blood, 3, ' opacity=".55"'))
    out.append(path(f"M0,{-h/2-34} C0,{-h/2-90} -90,{-h/2-70} -110,{-h/2-120}", stroke=blood, w=8))
    out.append(path(f"M0,{h/2+34} C0,{h/2+90} 90,{h/2+70} 110,{h/2+120}", stroke=blood, w=8))
    t1, t2 = tube * 0.57, tube * 0.64
    out.append(path(f"M{w/2+24},{-h/2+41} C{w/2+t1},{-h/2+41} {w/2+t2},{-h/2-10} {w/2+tube},{-h/2-20}", stroke=fluid, w=7))
    out.append(path(f"M{-w/2-24},{h/2-41} C{-w/2-t1},{h/2-41} {-w/2-t2},{h/2+10} {-w/2-tube},{h/2+20}", stroke=fluid, w=7))
    return "".join(out)


def jatropha(leaf=MOSS, dark=LEAF, fruit="#d6c24a", stem=BROWN):
    out = [path("M0,0 C-2,-24 2,-44 0,-64", stroke=stem, w=7),
           path("M0,-40 C-14,-50 -22,-58 -30,-70", stroke=stem, w=4),
           path("M0,-46 C12,-54 20,-62 28,-74", stroke=stem, w=4)]
    for x, y, r, c in ((-30, -78, 20, dark), (28, -82, 22, leaf), (0, -96, 24, leaf),
                       (-14, -110, 18, dark), (16, -112, 17, dark), (-40, -96, 14, leaf), (40, -100, 14, dark)):
        out.append(circle(x, y, r, c))
    for x, y in ((-10, -70), (8, -74), (20, -64)):
        out.append(circle(x, y, 6, fruit))
    return "".join(out)


def sun_rays(r=70, c=GOLD, rays=11, ray_len=40, w=6):
    out = [path(f"M{-r},0 A{r},{r} 0 0 1 {r},0 Z", fill=c)]
    for i in range(rays):
        a = math.pi * (i + 0.5) / rays
        x1, y1 = -math.cos(a) * (r + 14), -math.sin(a) * (r + 14)
        x2, y2 = -math.cos(a) * (r + 14 + ray_len), -math.sin(a) * (r + 14 + ray_len)
        out.append(line(x1, y1, x2, y2, c, w))
    return "".join(out)


def strength_medical():
    W, H = 800, 450
    b = [rect(0, 0, W, H, "#e3eef4")]
    b.append(g(dialyzer("#ffffff", ORANGE, SEA, NAVY, 250, 72), 600, 230, 0.95, 18))
    b.append(text("70,000", 44, 210, 104, NAVY, 600, ls=-0.04))
    b.append(tag("dialyzers needed a month", 50, 250, 18, NAVY))
    b.append(tag("in South India", 50, 276, 18, NAVY, opacity=0.6))
    b.append(chip("Arogyam · est. 2020", 44, 395, NAVY, CREAM, 14))
    return svg(W, H, "".join(b), title="Medical equipment manufacturing and trading: dialyzers")


def strength_plantation():
    W, H = 800, 450
    b = [rect(0, 0, W, H, "#ece6cf"), circle(690, 90, 46, GOLD), rect(0, 300, W, 150, "#8a6a40")]
    for row in range(3):
        y = 300 + row * 46
        s_ = 0.55 + row * 0.22
        for k in range(7 - row):
            x = 380 + k * (440 - row * 40) / (6 - row) - row * 20
            b.append(g(jatropha(), x, y + 10, s_))
    b.append(g(drop(AMBER), 86, 380, 0.9))
    b.append(text("32–35%", 128, 400, 30, CREAM, 600))
    b.append(tag("oil from seed", 130, 424, 13, CREAM, opacity=0.85))
    b.append(text("1,000", 44, 170, 104, LEAF, 600, ls=-0.04))
    b.append(tag("acres of jatropha", 50, 210, 18, LEAF))
    b.append(tag("for biodiesel · 2004", 50, 236, 18, LEAF, opacity=0.65))
    return svg(W, H, "".join(b), title="Plantation and biodiesel project development")


def project_arogyam():
    W = H = 600
    b = [rect(0, 0, W, H, "#102a43")]
    b.append(g(dialyzer("#f4f7f9", ORANGE, SKY, "#06182a", 270, 78, tube=78), 140, 330, 1))
    stats = [("700", "dialysis centres · South India"), ("70,000", "dialyzers needed a month"),
             ("30,000", "a month to start"), ("10,000", "a month · Middle East, in talks")]
    for i, (num, lab) in enumerate(stats):
        y = 150 + i * 96
        b.append(text(num, 300, y, 44, GOLD if i else CREAM, 600, ls=-0.02))
        b.append(tag(lab, 302, y + 26, 13, CREAM, opacity=0.8))
    b.append(tag("Synthetic haemodialyzers · full dialysis range", 40, 60, 15, CREAM))
    b.append(chip("Plant · Thiruvallur", 40, 556, CREAM, NAVY, 13))
    b.append(chip("Line · Suisse Med, France", 560, 556, SEA, CREAM, 13, anchor="end"))
    return svg(W, H, "".join(b), title="Arogyam Medical Equipments: dialyzer market and plan")


def project_riseshine():
    W = H = 600
    b = [rect(0, 0, W, H, "#3a2412"), rect(0, 250, W, 350, "#2a1a0d")]
    b.append(g(sun_rays(84, GOLD, 11, 36, 6), 300, 250))
    b.append(tag("Export", 40, 60, 15, GOLD))
    b.append(tag("Import", 560, 60, 15, GOLD, "end"))
    for i, (lab, c) in enumerate((("Sugar", CREAM), ("Chilli", "#f4c7b0"), ("Onion", "#ead2e6"), ("Rice", SAND), ("Corn", "#f2d98a"))):
        b.append(g(sack(c, BROWN, lab, INK), 76 + i * 112, 360, 0.95))
    b.append(tag("→ Thailand · Dubai · Turkey", 40, 470, 15, CREAM))
    b.append(tag("→ Sri Lanka · Singapore · Vietnam", 40, 496, 15, CREAM))
    b.append(tag("← Cashew · Benin · Ghana · Ivory Coast", 40, 536, 15, GOLD))
    b.append(tag("← Teakwood · dates · dhal", 40, 562, 15, GOLD, opacity=0.8))
    return svg(W, H, "".join(b), title="Rise and Shine: agri exports and imports")


def project_jatropha():
    W = H = 600
    b = [rect(0, 0, W, H, "#ece6cf"), circle(470, 120, 50, GOLD), rect(0, 330, W, 270, "#8a6a40")]
    for row in range(4):
        y = 330 + row * 62
        s_ = 0.5 + row * 0.2
        n_ = 7 - row
        for k in range(n_):
            x = 40 + row * 10 + k * (520 - row * 20) / (n_ - 1)
            b.append(g(jatropha(), x, y + 14, s_))
    b.append(text("1,000", 40, 130, 84, LEAF, 600, ls=-0.04))
    b.append(tag("acres near Alangayam, Vellore", 44, 164, 15, LEAF))
    b.append(chip("~1 million plants", 40, 222, LEAF, CREAM, 13))
    b.append(chip("32–35% oil", 40, 264, AMBER, INK, 13))
    b.append(chip("30-year crop", 196, 264, BROWN, CREAM, 13))
    return svg(W, H, "".join(b), title="Jatropha biodiesel plantation, 1,000 acres")


# ================================================================ Saathviga site map
def saathviga_sites():
    W, H = 800, 720
    lon0, lat0, k = 78.95, 13.75, 520

    def P(lon, lat):
        return ((lon - lon0) * k, (lat0 - lat) * k)

    coast = [(80.33, 13.75), (80.32, 13.45), (80.3, 13.2), (80.28, 13.05), (80.27, 12.9), (80.24, 12.75),
             (80.2, 12.6), (80.15, 12.45), (80.1, 12.35), (80.08, 12.3)]
    pts = [P(*c) for c in coast]
    sea = "M" + " L".join(f"{n(x)},{n(y)}" for x, y in pts) + f" L{W},{H} L{W},0 Z"
    b = [rect(0, 0, W, H, PAPER), path(sea, fill="#dbe8f0")]
    b.append(path("M" + " L".join(f"{n(x)},{n(y)}" for x, y in pts), stroke="#a9c3d3", w=2))
    hub = P(80.27, 13.08)
    for i, (km, lab) in enumerate(((50, "1 hr"), (100, "2 hrs"), (150, "3 hrs"))):
        r = km / 108 * k
        b.append(circle(hub[0], hub[1], r, "none", f' stroke="{OLIVE}" stroke-width="1.5" stroke-dasharray="4 8" opacity=".6"'))
        b.append(tag(lab, hub[0] - r * 0.64, hub[1] - r * 0.77 + 4, 13, OLIVE, "middle"))
    sites = [
        ("Madharpakkam", 80.03, 13.38, (14, 5), "start"),
        ("Tiruttani", 79.62, 13.18, (14, 5), "start"),
        ("Vanganur", 79.47, 13.17, (-14, 5), "end"),
        ("Mahabalipuram", 80.19, 12.62, (-14, 5), "end"),
        ("Cheyyar", 79.54, 12.66, (14, 5), "start"),
        ("Arani", 79.28, 12.67, (-14, 5), "end"),
        ("Periyalkolappalur", 79.2, 12.5, (14, 5), "start"),
    ]
    for name, lon, lat, (ox, oy), anc in sites:
        x, y = P(lon, lat)
        b.append(path(f"M{n(hub[0])},{n(hub[1])} L{n(x)},{n(y)}", stroke=LEAF, w=1.5, extra=' opacity=".35"'))
    for name, lon, lat, (ox, oy), anc in sites:
        x, y = P(lon, lat)
        b.append(circle(x, y, 11, LEAF) + circle(x, y, 4, GOLD))
        b.append(tag(name, x + ox, y + oy, 15, INK, anc))
    b.append(circle(hub[0], hub[1], 14, ORANGE))
    b.append(text("Chennai", hub[0] - 22, hub[1] + 6, 20, ORANGE, 600, "end"))
    b.append(tag("Bay of Bengal", 735, 640, 14, "#7d9fb3", "end"))
    b.append(tag("Seven farm sites · schematic, not to scale", 32, 690, 13, OLIVE))
    return svg(W, H, "".join(b), title="Saathviga farm sites around Chennai")


# ================================================================ heritage
def heritage():
    W, H = 900, 640
    b = [rect(0, 0, W, H, SAND), circle(160, 170, 90, GOLD), rect(0, 470, W, 170, "#ead3ba")]
    b.append(g(palm(BROWN, LEAF), 110, 480, 1.25))
    b.append(g(palm(BROWN, MOSS), 210, 485, 0.95))
    b.append(g(mango(AMBER, ORANGE, LEAF), 300, 440, 0.8))
    b.append(tag("Coconut & mango lands", 60, 560, 15, BROWN))
    b.append(path("M330,520 C380,560 430,560 470,520", stroke=BROWN, w=3, extra=' stroke-dasharray="2 9"'))
    b.append(g(poly([(-9, -8), (9, 0), (-9, 8)], fill=BROWN), 474, 516, 1, -40))
    b.append(g(factory(CREAM, BROWN, 260, 110), 560, 470))
    b.append(g(jar(CLAY, AMBER, BROWN, CREAM), 520, 470 - 60, 0.8))
    for row in range(2):
        for k in range(3 - row):
            b.append(g(brick(), 700 + k * 58 + row * 29, 600 - row * 28, 0.7))
    b.append(text("1974", 520, 140, 120, BROWN, 600, ls=-0.03))
    b.append(tag("Katari Ceramic Industry", 524, 180, 16, BROWN))
    b.append(tag("Pickle jars · refractory bricks", 524, 206, 14, BROWN, "start", opacity=0.75))
    return svg(W, H, "".join(b), title="From farm lands to Katari Ceramic Industry, 1974")


# ================================================================ icons (120x120, transparent)
def icon(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120" role="img">'
            f'<title>{title}</title>{body}</svg>')


def banyan(c=LEAF, trunk=BROWN):
    return (path("M0,40 L0,0", stroke=trunk, w=10) + path("M-20,40 L-16,6 M20,40 L16,6 M-34,40 L-30,10 M34,40 L30,10", stroke=trunk, w=3)
            + circle(-28, -14, 26, c) + circle(28, -14, 26, c) + circle(0, -30, 30, c) + circle(0, -6, 24, MOSS))


ICONS = {
    "sack": lambda: g(sack(SAND, BROWN, "Rice"), 60, 66, 0.85),
    "banyan": lambda: g(banyan(), 60, 70, 1),
    "holistic": lambda: g(sack(SAND, BROWN), 54, 70, 0.8) + g(leaf(LEAF), 86, 46, 0.5, 30),
    "hen": lambda: g(hen(PAPER, ORANGE, INK), 58, 70, 0.75),
    "poultry-shed": lambda: g(hen(PAPER, ORANGE, INK), 44, 78, 0.5) + g(polyhouse(SAND, BROWN, 60, 40), 54, 70, 1),
    "feed": lambda: g(cow_feed_pellets(AMBER), 60, 72, 0.9) + g(sack(SAND, BROWN), 60, 48, 0.42),
    "warehouse": lambda: g(warehouse(SAND, INK, OLIVE, 80, 44), 20, 92),
    "cold": lambda: g(warehouse(SKY, INK, NAVY, 80, 44), 20, 96) + g(snowflake(SEA, 14, 3), 92, 26),
    "crane": lambda: g(tower_crane(AMBER, INK), 40, 112, 0.55),
    "property": lambda: g(house(CREAM, ORANGE, INK), 44, 104, 0.7) + g(building(SAND, INK, 30, 70, 4, 2), 72, 104),
    "bank": lambda: g(bank(CREAM, INK), 60, 104, 0.8),
    "crab": lambda: g(crab(MUD, AMBER), 60, 66, 0.44),
    "goat": lambda: g(goat(CREAM, INK), 54, 64, 0.65),
    "leaf": lambda: g(sprout(LEAF), 60, 96, 1.6),
    "cart": lambda: (path("M14,30 L30,30 L42,78 L94,78 L104,44 L36,44", stroke=INK, w=6)
                     + circle(50, 94, 8, INK) + circle(88, 94, 8, INK) + g(mango(AMBER, ORANGE, LEAF), 70, 40, 0.42)),
    "solar": lambda: g(solar(NAVY, INK, 4, 3, 20, 14), 22, 30, 1) + circle(96, 24, 12, GOLD),
}


# ================================================================ brand
def wordmark(s="KATARI SANJAI", size=68, fill="white", weight=500, ls=0.0):
    from fontTools.pens.boundsPen import BoundsPen
    f = font(weight)
    d = f.path(s, 0, size, size, "start", ls)
    w = f.measure(s, size, ls)
    # bounds
    bp = BoundsPen(f.gs)
    from fontTools.pens.transformPen import TransformPen
    scale = size / f.upm
    cx = 0
    prev = None
    for ch in s:
        gl = f.glyph(ch)
        if prev is not None:
            cx += f.kern.get((prev, gl), 0) * scale
        f.gs[gl].draw(TransformPen(bp, (scale, 0, 0, -scale, cx, size)))
        cx += f.hmtx[gl][0] * scale + ls * size
        prev = gl
    x0, y0, x1, y1 = bp.bounds
    vw, vh = x1 - x0, y1 - y0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{n(x0)} {n(y0)} {n(vw)} {n(vh)}" width="{n(vw)}" height="{n(vh)}" fill="none">'
            f'<title>{s}</title><g style="mix-blend-mode:difference"><path d="{d}" fill="{fill}"/></g></svg>'), d, (x0, y0, vw, vh)


def favicon():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
            f'{rect(0, 0, 64, 64, INK, 14)}{text("SK", 32, 43, 30, GOLD, 600, "middle", -0.02)}</svg>')


def rain_icon(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-110 -110 220 220" width="220" height="220" role="img">'
            f'<title>{title}</title>{body}</svg>')


def small_glyph(kind):
    if kind == "wave":
        body = path("M1,8 Q3.5,4 6.5,8 T12,8", stroke="black", w=1.8) + path("M1,4 Q3.5,0 6.5,4 T12,4", stroke="black", w=1.8, extra=' opacity=".5"')
    else:
        body = path("M6.5,12 C1,8 1.5,3 6.5,0.5 C11.5,3 12,8 6.5,12 Z", fill="black")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 13 13" width="13" height="13" fill="none">{body}</svg>'


if __name__ == "__main__":
    save("loader-heritage.svg", loader_heritage())
    save("loader-sea.svg", loader_sea())
    save("loader-farm.svg", loader_farm())
    save("trade-map.svg", trade_map())
    save("strength-trade.svg", strength_trade())
    save("strength-seafood.svg", strength_seafood())
    save("strength-sourcing.svg", strength_sourcing())
    save("strength-farming.svg", strength_farming())
    save("strength-distribution.svg", strength_distribution())
    save("strength-turnaround.svg", strength_turnaround())
    save("strength-partnerships.svg", strength_partnerships())
    save("strength-land.svg", strength_land())
    save("strength-medical.svg", strength_medical())
    save("strength-plantation.svg", strength_plantation())
    save("venture-phoenix.svg", venture_phoenix())
    save("venture-theja.svg", venture_theja())
    save("venture-saathviga.svg", venture_saathviga())
    save("venture-kamatchi.svg", venture_kamatchi())
    save("venture-lanka.svg", venture_lanka())
    save("venture-jayadurga.svg", venture_jayadurga())
    save("venture-maruthy.svg", venture_maruthy())
    save("project-bluebay.svg", project_bluebay())
    save("project-greenline.svg", project_greenline())
    save("project-arogyam.svg", project_arogyam())
    save("project-riseshine.svg", project_riseshine())
    save("project-jatropha.svg", project_jatropha())
    save("saathviga-sites.svg", saathviga_sites())
    save("heritage.svg", heritage())
    for k, fn in ICONS.items():
        save(f"icons/{k}.svg", icon(fn(), k))
    wm, d, vb = wordmark()
    save("logo-katari-sanjai.svg", wm)
    with open(os.path.join(HERE, "logo-katari-sanjai.path.txt"), "w") as fh:
        fh.write(f"{vb}\n{d}")
    save("favicon.svg", favicon())
    save("rain-crab.svg", rain_icon(crab(MUD, AMBER), "Mud crab"))
    save("rain-mango.svg", rain_icon(g(mango(AMBER, ORANGE, LEAF), 0, 10, 1.7), "Mango"))
    save("glyph-wave.svg", small_glyph("wave"))
    save("glyph-leaf.svg", small_glyph("leaf"))
