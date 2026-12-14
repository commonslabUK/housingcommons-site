"""Pictures for the Stroud Housing Commons site, drawn as inline SVG.

The illustrations use fixed colours, like prints: they look the same in the light and
dark themes. The small line icons use currentColor and follow the text around them.
build.py places them with {{art:hero}}, {{scene:3}}, {{room:2}}, {{spot:key}} and
{{icon:home}}.
"""

ANCHOR, INK, MID, SKY = "#06372A", "#08281F", "#00674E", "#CFEBE9"
DOOR, EMBER, SOFT = "#B4381F", "#D26A47", "#D6E7D2"
SUN, GLOW, CREAM = "#F9B281", "#FFE3C9", "#FFF8EA"
STONE, STONE_D, ROOF = "#F0DDB6", "#D2B983", "#17493D"
GREEN, GREEN_L, GREEN_D = "#397949", "#A4DAAB", "#245239"
SKIN = ("#8A5A44", "#F1C7A5", "#C68B62")
BIRD = "#2F5A50"


def R(x, y, w, h, fill, rx=0, extra=""):
    r = f' rx="{rx:g}"' if rx else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{r} fill="{fill}"{extra}/>'


def C(cx, cy, r, fill, extra=""):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}"{extra}/>'


def P(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def L(d, stroke, w=2, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w:g}" '
            f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')


def T(x, y, text, size, fill, extra=""):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}" '
            f'font-family="inherit" font-weight="700" text-anchor="middle"{extra}>{text}</text>')


def svg(box, body, cls="", label=None, extra=""):
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="{box}" {aria}{extra}>{"".join(body)}</svg>'


def pop(body, delay=0):
    """A group that arrives a moment after its frame when the film plays."""
    return f'<g class="pop" style="--d:{delay:g}s">{"".join(body)}</g>'


def window(x, y, w, h, lit, bar=STONE):
    return "".join([
        R(x, y, w, h, GLOW if lit else ROOF),
        R(x + w / 2 - 1, y, 2, h, bar), R(x, y + h / 2 - 1, w, 2, bar),
        R(x - 3, y + h, w + 6, 4, STONE_D),
    ])


def person(x, base, h, col, skin=0):
    r = h * 0.17
    return "".join([
        R(x - h * 0.2, base - h + 2 * r + 1, h * 0.4, h - 2 * r - 1, col, rx=h * 0.13),
        C(x, base - h + r, r, SKIN[skin]),
    ])


# --------------------------------------------------------------------------- mark

def mark():
    return svg("0 0 40 40", [
        C(20, 20, 20, MID),
        C(12, 11.5, 3.6, SUN),
        R(7, 21, 9, 12, CREAM), R(16, 16, 9, 17, CREAM), R(25, 11, 9, 22, CREAM),
        R(9.5, 26, 4, 7, DOOR),
    ], cls="mark")


# --------------------------------------------------------------------------- hero

def _terrace_house(xl, slope, i):
    w = 74
    xr = xl + w
    base_r, base_l = slope(xr), slope(xl)
    eaves = base_r - 100
    stone = (STONE, "#F6E7C6", "#E9D3A6")[i % 3]
    door = (DOOR, MID, DOOR, GREEN, DOOR, "#E69B72")[i % 6]
    lit = ((1, 0, 1), (0, 1, 1), (1, 1, 0), (0, 0, 1), (1, 0, 0), (1, 1, 1))[i % 6]
    o = [
        R(xl - 8, eaves - 50, 16, 30, STONE_D),
        R(xl - 7, eaves - 58, 5, 9, EMBER), R(xl + 2, eaves - 58, 5, 9, EMBER),
        R(xl, eaves - 26, w, 27, ROOF),
        R(xl, eaves - 26, w, 4, "#215E50"),
        R(xl, eaves, w, base_l - eaves + 4, stone),
        window(xl + 10, eaves + 12, 20, 26, lit[0], stone),
        window(xr - 30, eaves + 12, 20, 26, lit[1], stone),
        window(xl + 10, eaves + 56, 22, 28, lit[2], stone),
        R(xr - 31, base_r - 36, 20, 46, door),
        C(xr - 15, base_r - 14, 1.6, GLOW),
    ]
    return "".join(o)


def hero():
    """Morning over a Stroud valley: a terrace climbing the hill, a mill below."""
    sx, sy = 1180, 470
    o = []
    for r, col in ((900, "#DCEEE6"), (680, "#E6F1E3"), (480, "#F0F3DE"),
                   (320, "#FAEFD4"), (190, EMBER), (138, SUN), (92, GLOW)):
        o.append(C(sx, sy, r, col))
    # birds
    o.append(L("M905,360 q8,-10 16,0 q8,-10 16,0 M965,318 q7,-9 14,0 q7,-9 14,0 "
               "M880,300 q6,-8 12,0 q6,-8 12,0", BIRD, 3))
    # far hills, with a tree line and two distant terraces
    far = "#A9CDBC"
    o.append(P("M0,712 C180,650 360,640 560,688 S900,640 1100,668 S1420,596 1600,640 V900 H0Z", far))
    for x, y, r in ((300, 652, 16), (326, 646, 20), (354, 652, 15), (800, 652, 14),
                    (822, 646, 18), (846, 652, 13), (1010, 654, 15), (1034, 650, 18)):
        o.append(C(x, y, r, far))
    for x0, y0, n, dy in ((70, 706, 8, -2.6), (360, 664, 8, 2.6)):
        for k in range(n):
            x, y = x0 + k * 19, y0 + k * dy
            o.append(R(x, y - 6, 19, 6, "#5F8F80"))
            o.append(R(x, y, 19, 18, "#E6DDC2"))
            if k % 3 != 1:
                o.append(R(x + 6, y + 4, 5, 6, GLOW))
    # middle hill and the mill in the valley
    o.append(P("M0,776 C200,724 420,764 640,750 S1000,800 1240,836 V900 H0Z", "#6DAE8C"))
    mill = "#C7B08F"
    o.append(P("M800,792 L807,612 H821 L828,792Z", mill))
    o.append(R(804, 606, 20, 8, "#5F8F80"))
    o.append(R(556, 700, 232, 12, "#5F8F80"))
    o.append(R(560, 710, 224, 80, mill))
    for row in range(3):
        for col in range(12):
            if (row * 5 + col * 3) % 4 != 0:
                o.append(R(570 + col * 18, 720 + row * 21, 7, 11, GLOW))
    for x, y, r, c in ((180, 772, 22, "#245239"), (206, 780, 16, "#397949"), (500, 786, 22, "#245239"),
                       (528, 794, 15, "#397949"), (852, 800, 20, "#245239"), (40, 770, 20, "#245239"),
                       (330, 770, 18, "#245239"), (352, 778, 13, "#397949")):
        o.append(C(x, y, r, c))
    # smoke from one chimney
    for x, y, r in ((1068, 606, 9), (1082, 584, 12), (1102, 558, 15)):
        o.append(C(x, y, r, "#FFFFFF", ' opacity=".55"'))
    # the terrace, stepping up the hill
    slope = lambda x: 868 - (x - 900) * 0.326
    for i in range(9):
        o.append(_terrace_house(915 + i * 74, slope, i))
    o.append(R(915 + 9 * 74 - 8, slope(1581) - 150, 16, 30, STONE_D))
    # two neighbours on the pavement
    o.append(person(1004, slope(1004) + 3, 30, DOOR, 0))
    o.append(person(1022, slope(1022) + 3, 22, SUN, 1))
    o.append(person(1380, slope(1380) + 3, 30, MID, 2))
    # the hill the street stands on, its pavement, and the foreground
    o.append(P("M520,900 C700,900 830,894 900,868 L1600,640 V900Z", GREEN))
    o.append(P("M900,868 L1600,640 V651 L900,880Z", STONE_D))
    o.append(L("M1040,900 C1200,866 1420,800 1600,716 M1250,900 C1380,872 1500,838 1600,792", "#499357", 4))
    for x, y, r, c in ((1210, 846, 26, GREEN_D), (1246, 858, 19, "#499357"), (1470, 770, 30, GREEN_D),
                       (1512, 786, 22, "#499357"), (1010, 890, 22, GREEN_D)):
        o.append(C(x, y, r, c))
    o.append(P("M0,866 C300,836 620,888 900,890 S1340,880 1600,820 V900 H0Z", GREEN_D))
    return svg("0 0 1600 900", o, extra=' preserveAspectRatio="xMaxYMax slice"')


# --------------------------------------------------------------------------- one house, six frames

def _big_house(lit=False, door=DOOR, x=150, stone=STONE):
    w, eaves, base = 180, 118, 240
    return "".join([
        R(x + w - 54, eaves - 62, 22, 44, STONE_D),
        R(x + w - 53, eaves - 70, 8, 10, EMBER), R(x + w - 41, eaves - 70, 8, 10, EMBER),
        P(f"M{x - 14},{eaves + 4} L{x + w / 2},{eaves - 72} L{x + w + 14},{eaves + 4}Z", ROOF),
        R(x, eaves, w, base - eaves, stone),
        window(x + 22, eaves + 16, 38, 32, lit, stone), window(x + w - 60, eaves + 16, 38, 32, lit, stone),
        window(x + 22, eaves + 70, 38, 36, lit, stone), window(x + w - 60, eaves + 70, 38, 36, lit, stone),
        R(x + w / 2 - 18, base - 62, 36, 62, door, rx=2),
        C(x + w / 2 + 11, base - 30, 2.6, GLOW),
    ])


def _ground():
    return R(0, 236, 480, 64, GREEN) + R(0, 236, 480, 9, STONE_D)


def _backdrop(sky=SKY, sun=True):
    o = [R(0, 0, 480, 300, sky)]
    if sun:
        o.append(C(410, 62, 26, SUN))
    o.append(P("M0,214 C90,178 170,198 260,206 S420,168 480,190 V300 H0Z", GREEN_L))
    return o


def _tick(x, y):
    return C(x, y, 14, GREEN) + L(f"M{x - 6},{y} l4.5,4.5 l8,-9", CREAM, 3.2)


def scene(n):
    n = int(n)
    if n == 1:
        o = _backdrop() + [_big_house(), _ground()]
        o.append(pop([R(84, 150, 7, 90, INK), R(54, 110, 68, 46, CREAM, rx=3),
                      T(88, 130, "FOR", 14, DOOR), T(88, 147, "SALE", 14, DOOR)], 0.1))
        o.append(pop(['<circle cx="240" cy="152" r="136" fill="none" stroke="#F9B281" '
                      'stroke-width="9" stroke-linecap="round" stroke-dasharray="1 18"/>'], 0.5))
        label = "A house with a for-sale board, circled as it comes into the commons."
    elif n == 2:
        o = _backdrop() + [_big_house(), _ground()]
        rungs = "".join(f"M{104 + k * 7.6:.1f},{240 - k * 22:.1f} l20,0 " for k in range(1, 6))
        o.append(pop([L("M104,240 L146,118 M124,240 L166,118 " + rungs, INK, 4),
                      person(134, 196, 46, MID, 2)], 0.1))
        o.append(pop([R(356, 216, 46, 24, DOOR, rx=3), L("M368,216 v-9 h22 v9", INK, 4)], 0.3))
        o.append(pop([_tick(60, 70), _tick(60, 108), _tick(60, 146)], 0.6))
        label = "The house with a ladder against it, a toolbox and three safety checks ticked off."
    elif n == 3:
        o = _backdrop() + [_big_house(lit=True), _ground()]
        o.append(pop([R(338, 214, 26, 24, MID, rx=3), L("M345,214 v-6 h12 v6", INK, 3),
                      person(384, 240, 58, SUN, 0), person(416, 240, 36, DOOR, 0)], 0.15))
        o.append(pop([C(70, 84, 15, "none", ' stroke="#F9B281" stroke-width="8"'),
                      L("M82,95 L118,131 M106,119 l-9,9 M116,129 l-7,7", SUN, 8)], 0.55))
        label = "A parent and child arriving at the house with a suitcase. The windows are lit."
    elif n == 4:
        o = _backdrop() + [_big_house(lit=True), _ground()]
        o.append(pop([R(366, 126, 38, 110, "#7BBABB"), T(385, 118, "100%", 13, INK)], 0.1))
        o.append(pop([R(416, 139.75, 38, 96.25, DOOR), T(435, 132, "85–90%", 13, INK)], 0.4))
        label = ("The house beside two bars: market rent at 100 per cent and the commons rent "
                 "at 85 to 90 per cent.")
    elif n == 5:
        o = _backdrop() + [_big_house(lit=True), _ground()]
        o.append(pop([person(384, 240, 60, GREEN, 2), R(373, 178, 22, 6, INK, rx=3),
                      R(400, 212, 34, 20, DOOR, rx=3), L("M409,212 v-7 h16 v7", INK, 3.5)], 0.15))
        cal = [R(40, 60, 84, 78, CREAM, rx=5), R(40, 60, 84, 18, DOOR, rx=5), R(40, 70, 84, 8, DOOR)]
        for k, (cx, cy) in enumerate(((64, 96), (100, 96), (64, 122), (100, 122))):
            cal.append(C(cx, cy, 10, GREEN) + L(f"M{cx - 4.5},{cy} l3.3,3.3 l6,-7", CREAM, 2.6))
        o.append(pop(cal, 0.5))
        label = "A steward with a toolbox walking to the house, and a calendar showing four visits a year."
    else:
        o = [R(0, 0, 480, 300, GLOW), C(240, 128, 104, SUN),
             P("M0,214 C90,178 170,198 260,206 S420,168 480,190 V300 H0Z", GREEN_L)]
        o.append(pop([_big_house(True, MID, -36, "#F6E7C6")], 0.3))
        o.append(pop([_big_house(True, GREEN, 336, "#F6E7C6")], 0.6))
        o += [_big_house(lit=True), _ground()]
        label = "The house years later, still lit and lived in, with more commons homes beside it."
    return svg("0 0 480 300", o, cls="scene", label=label)


# --------------------------------------------------------------------------- the four floors

def roof():
    return svg("0 0 640 132", [
        R(452, 22, 46, 80, STONE_D), R(457, 6, 14, 18, EMBER), R(479, 6, 14, 18, EMBER),
        P("M4,130 L320,8 L636,130Z", ROOF, ' stroke="#FFF8EA" stroke-width="3" stroke-linejoin="round"'),
        C(320, 84, 15, GLOW),
    ], cls="house-roof")


def room(n):
    n = int(n)
    if n == 1:      # the attic window: the idea
        o = [C(75, 42, 30, CREAM), C(75, 34, 11, DOOR),
             P("M46.7,52 Q75,40 103.3,52 A30,30 0 0 1 46.7,52Z", GREEN),
             L("M75,12 V72 M45,42 H105", ANCHOR, 2.5),
             C(75, 42, 30, "none", f' stroke="{ANCHOR}" stroke-width="4"')]
    elif n == 2:    # the kitchen table: how it works
        o = [L("M75,0 V16", ANCHOR, 2.5), P("M61,31 A14,14 0 0 1 89,31Z", SUN),
             R(40, 50, 70, 6, ANCHOR), R(46, 56, 5, 24, ANCHOR), R(99, 56, 5, 24, ANCHOR),
             R(21, 38, 5, 42, ANCHOR), R(21, 60, 19, 5, ANCHOR), R(35, 60, 4, 20, ANCHOR),
             R(124, 38, 5, 42, ANCHOR), R(110, 60, 19, 5, ANCHOR), R(111, 60, 4, 20, ANCHOR),
             R(69, 39, 11, 11, CREAM, rx=2), L("M80,42 h4 v5 h-4", CREAM, 2)]
    elif n == 3:    # the desk and the ledger: the finance
        o = [R(26, 10, 40, 28, CREAM, rx=3), R(33, 24, 6, 9, DOOR), R(43, 18, 6, 15, SUN),
             R(53, 21, 6, 12, MID),
             R(30, 58, 92, 6, CREAM), R(36, 64, 5, 18, CREAM), R(111, 64, 5, 18, CREAM),
             P("M50,58 V42 Q62,37 74,42 Q86,37 98,42 V58Z", CREAM), L("M74,42 V58", ANCHOR, 2),
             L("M55,47 h14 M55,52 h14 M79,47 h14 M79,52 h14", "#7BBABB", 1.6)]
        for k in range(3):
            o.append(f'<ellipse cx="112" cy="{54 - k * 5}" rx="9" ry="3.6" fill="{SUN}" '
                     f'stroke="{ANCHOR}" stroke-width="1.4"/>')
    else:           # the boiler and the pipes: nuts and bolts
        o = [L("M60,30 H98 V60 H134", SUN, 5), L("M60,58 H80 V84", EMBER, 5),
             R(26, 14, 36, 58, CREAM, rx=7), C(44, 32, 9, SUN), L("M44,32 l5,-5", ANCHOR, 2.4),
             R(36, 50, 16, 4, ANCHOR, rx=2), R(36, 58, 16, 4, ANCHOR, rx=2),
             C(98, 30, 10, ANCHOR), C(98, 30, 10, "none", f' stroke="{CREAM}" stroke-width="3"'),
             L("M98,20 V40 M88,30 H108", CREAM, 2.4),
             P("M124,14 l9,5 v10 l-9,5 l-9,-5 v-10Z", CREAM), C(124, 24, 4, ANCHOR)]
    return svg("0 0 150 84", o, cls="room")


# --------------------------------------------------------------------------- spot illustrations

def _mini(x, base, s=1.0, lit=True, door=DOOR):
    """A small house: x is its centre, base its ground line."""
    w, h = 64 * s, 46 * s
    return "".join([
        R(x + w * 0.22, base - h - 36 * s, 11 * s, 24 * s, STONE_D),
        P(f"M{x - w / 2 - 7 * s},{base - h + 2} L{x},{base - h - 34 * s} L{x + w / 2 + 7 * s},{base - h + 2}Z", ROOF),
        R(x - w / 2, base - h, w, h, STONE),
        R(x - w / 2 + 8 * s, base - h + 9 * s, 14 * s, 14 * s, GLOW if lit else ROOF),
        R(x + w / 2 - 22 * s, base - h + 9 * s, 14 * s, 14 * s, GLOW if lit else ROOF),
        R(x - 7 * s, base - 24 * s, 14 * s, 24 * s, door),
    ])


def spot(name):
    if name == "bought":
        o = [C(120, 100, 92, SUN), R(40, 150, 160, 8, GREEN, rx=4), _mini(112, 152, 1.5),
             C(176, 56, 26, GREEN), L("M164,56 l8,8 l15,-17", CREAM, 6)]
    elif name == "held":
        o = [C(120, 100, 92, MID), _mini(120, 150, 1.35),
             C(120, 104, 78, "none", f' stroke="{CREAM}" stroke-width="9" stroke-dasharray="1 17" stroke-linecap="round"'),
             R(60, 150, 120, 8, GREEN_L, rx=4)]
    elif name == "let":
        o = [C(120, 100, 92, SOFT), R(40, 150, 160, 8, GREEN, rx=4), _mini(104, 152, 1.45),
             f'<g transform="rotate(14 178 70)">{P("M150,52 h46 l14,18 l-14,18 h-46Z", CREAM)}'
             f'{C(196, 70, 4.5, SOFT)}{L("M170,60 v18 M162,71 l8,8 l8,-8", DOOR, 4.5)}</g>']
    elif name == "key":
        key = (C(-46, 0, 25, "none", f' stroke="{SUN}" stroke-width="15"')
               + R(-22, -8, 112, 16, SUN, rx=3) + R(56, 6, 13, 22, SUN, rx=2) + R(76, 6, 12, 15, SUN, rx=2))
        o = [C(120, 100, 92, ANCHOR), f'<g transform="translate(124 96) rotate(-38)">{key}</g>',
             L("M84,124 L70,160", CREAM, 3),
             P("M50,170 L70,152 L90,170 V192 H50Z", CREAM), R(65, 176, 10, 16, DOOR)]
    elif name == "gift":
        o = [C(120, 100, 92, ANCHOR), _mini(120, 92, 1.0),
             R(66, 112, 108, 58, CREAM, rx=3), R(58, 92, 124, 24, STONE, rx=3),
             R(111, 92, 18, 78, DOOR), R(58, 100, 124, 8, DOOR)]
    elif name == "press":
        lines = "".join(R(124, 74 + k * 12, 54, 6, "#96B9AD", rx=3) for k in range(4))
        lines += "".join(R(62, 128 + k * 12, 116, 6, "#96B9AD", rx=3) for k in range(3))
        o = [C(120, 100, 92, MID),
             f'<g transform="rotate(-7 120 100)">{R(48, 34, 144, 136, CREAM, rx=5)}'
             f'{R(62, 48, 116, 15, ANCHOR, rx=2)}{R(62, 72, 52, 46, SUN, rx=2)}'
             f'{_mini(88, 114, 0.5)}{lines}</g>']
    elif name == "people":
        o = [C(120, 100, 92, CREAM), L("M46,92 L120,36 L194,92", ANCHOR, 10),
             person(72, 168, 62, DOOR, 0), person(106, 168, 74, MID, 1),
             person(140, 168, 66, SUN, 2), person(170, 168, 46, GREEN, 0)]
    elif name == "assess":
        o = [C(120, 100, 92, CREAM), R(74, 96, 16, 30, DOOR), R(96, 76, 16, 50, SUN),
             R(118, 62, 16, 64, MID), L("M66,128 H142", ANCHOR, 4),
             C(106, 94, 52, "none", f' stroke="{ANCHOR}" stroke-width="10"'),
             L("M144,132 L178,166", ANCHOR, 15)]
    else:           # doc
        o = [C(120, 100, 92, SKY), R(70, 30, 100, 136, CREAM, rx=5),
             "".join(R(84, 50 + k * 15, 72 if k % 3 else 54, 6, "#96B9AD", rx=3) for k in range(6)),
             C(150, 148, 20, DOOR), L("M142,148 l6,6 l10,-12", CREAM, 4.5)]
    return svg("0 0 240 200", o, cls="spot")


# --------------------------------------------------------------------------- small line icons

ICONS = {
    "home": "M3 11 12 3l9 8M5 9.5V21h14V9.5M10 21v-6h4v6",
    "key": "M11.2 12.3 20.5 3M16.5 7l3 3M13.5 10l2.2 2.2M12 15.5a4.5 4.5 0 1 1-9 0 4.5 4.5 0 0 1 9 0z",
    "wrench": "M20 6.5a4.5 4.5 0 0 1-6 4.2L7 17.8A2 2 0 1 1 4.2 15l7.1-7A4.5 4.5 0 0 1 17.5 2L15 4.5l.5 2.5 2.5.5z",
    "phone": "M9 2h6a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM11 18h2",
    "tag": "M3 12V4h8l10 10-8 8zM7.5 8.5h.01",
    "gift": "M3 8h18v4H3zM5 12v9h14v-9M12 8v13M12 8C10 3 5 5 8 8M12 8c2-5 7-3 4 0",
    "doc": "M6 2h9l4 4v16H6zM9 10h7M9 14h7M9 18h4",
    "hourglass": "M6 2h12M6 22h12M7 2v3c0 3 5 5 5 7s-5 4-5 7v3M17 2v3c0 3-5 5-5 7s5 4 5 7v3",
    "loop": "M20 12a8 8 0 1 1-2.4-5.7M20 3v4h-4",
    "bank": "M3 9l9-6 9 6M4 9h16M6 12v6M10 12v6M14 12v6M18 12v6M3 21h18",
    "lock": "M7 10h10a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2zM8 10V7a4 4 0 0 1 8 0v3",
    "shield": "M12 2 4 5v6c0 5 3.5 9 8 11 4.5-2 8-6 8-11V5z",
    "stairs": "M3 20h5v-5h5v-5h5V5h3",
    "cog": "M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0z",
    "layers": "M12 3 3 8l9 5 9-5zM3 12l9 5 9-5M3 16l9 5 9-5",
    "question": "M9.5 9.5a2.5 2.5 0 1 1 3.6 2.2c-.7.4-1.1.9-1.1 1.8M12 17h.01M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z",
    "eye": "M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12zM15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0z",
    "lanes": "M4 3h16v18H4zM9.3 3v18M14.7 3v18",
    "users": "M12.5 8a3.5 3.5 0 1 1-7 0 3.5 3.5 0 0 1 7 0zM2.5 20c0-3.5 3-6 6.5-6s6.5 2.5 6.5 6M19.5 9.5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0zM17 14.5c2.5 0 4.5 2 4.5 5",
    "scales": "M12 3v18M7 21h10M5 7h14M5 7l-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z",
    "chart": "M4 20V10M10 20V4M16 20v-7M22 20H2",
    "check": "M5 12.5l4.5 4.5L19 7.5",
    "calendar": "M5 5h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM3 10h18M8 3v4M16 3v4",
    "heart": "M12 20s-7-4.5-9-9a5 5 0 0 1 9-3 5 5 0 0 1 9 3c-2 4.5-9 9-9 9z",
    "link": "M14 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0zM20 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0z",
    "pound": "M15.5 8.5A3 3 0 0 0 10 10v6M8 16h7.5M8 12.5h5M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z",
    "arrow": "M4 12h16M14 6l6 6-6 6",
    "down": "M12 4v16M6 14l6 6 6-6",
    "up": "M12 20V4M6 10l6-6 6 6",
    "play": "M7 4v16l13-8z",
    "pause": "M8 5v14M16 5v14",
    "pin": "M12 22s7-6.5 7-12a7 7 0 0 0-14 0c0 5.5 7 12 7 12zM14.5 10a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z",
    "sun": "M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z",
    "box": "M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10",
}


def icon(name):
    fill = ' fill="currentColor"' if name == "play" else ' fill="none"'
    return (f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"{fill} stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[name]}"/></svg>')
