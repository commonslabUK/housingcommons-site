"""Pictures for the Stroud Housing Commons site, drawn as inline SVG.

The illustrations use fixed colours, like prints: they look the same in the light and
dark themes. The small line icons use currentColor and follow the text around them.
build.py places them with {{art:hero}}, {{scene:3}}, {{room:2}}, {{spot:key}} and
{{icon:home}}.
"""

import math
import random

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


# --------------------------------------------------------------------------- drawing by hand
# Everything below is built from these parts, so a house, a tree or a person is drawn the
# same way wherever it appears. Shapes are nudged a little off true, the way a hand would
# leave them. The nudges come from the shape's own position, so every build draws the same.

LINE, SLATE, SHADE = "#1F4A3F", "#2E6B5B", "#C9AE7B"
PANE, PANE_HI, FRAME = "#2B5F55", "#7FB3A6", "#FFFDF6"


def _rnd(*key):
    return random.Random(hash(tuple(int(round(float(k) * 10)) for k in key)) & 0xFFFFFFFF)


def W(x, y, w, h, fill, amp=1.0, extra=""):
    """A rectangle drawn by hand: its corners are nudged and its edges bow slightly."""
    r = _rnd(x, y, w, h)
    j = lambda: (r.random() * 2 - 1) * amp
    pts = [(x + j(), y + j()), (x + w + j(), y + j()), (x + w + j(), y + h + j()), (x + j(), y + h + j())]
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(4):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 4]
        d += f" Q{(x0 + x1) / 2 + j() * .6:.1f},{(y0 + y1) / 2 + j() * .6:.1f} {x1:.1f},{y1:.1f}"
    return P(d + "Z", fill, extra)


def blob(cx, cy, rx, ry, fill, n=9, amp=.14, extra=""):
    """A soft uneven round shape: a tree's crown, a bush, a puff of smoke."""
    r = _rnd(cx, cy, rx, ry)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + (r.random() - .5) * .25
        k = 1 + (r.random() * 2 - 1) * amp
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    m0 = mid(pts[-1], pts[0])
    d = f"M{m0[0]:.1f},{m0[1]:.1f}"
    for i in range(n):
        m = mid(pts[i], pts[(i + 1) % n])
        d += f" Q{pts[i][0]:.1f},{pts[i][1]:.1f} {m[0]:.1f},{m[1]:.1f}"
    return P(d + "Z", fill, extra)


def ink(d, w=1.3, col=LINE, o=1.0):
    return L(d, col, w, f' opacity="{o:g}"' if o < 1 else "")


def strokes(x, y, w, h, n, col, lw=1.1, o=.5, lean=0.0, length=(5, 11)):
    """Short pencil marks scattered over an area: stone courses, slates, grass."""
    r = _rnd(x, y, w, h, n)
    d = ""
    for _ in range(n):
        px, py, ln = x + r.random() * w, y + r.random() * h, r.uniform(*length)
        d += f"M{px:.1f},{py:.1f} l{ln:.1f},{ln * lean + r.uniform(-.5, .5):.1f} "
    return ink(d, lw, col, o)


def tufts(points, col=GREEN_D, lw=1.5, o=.9):
    """Tufts of grass at (x, y, size) points, drawn as one path."""
    d = "".join(f"M{x:.0f},{y:.0f} l{-3 * s:.1f},{-7 * s:.1f} M{x:.0f},{y:.0f} l{.5 * s:.1f},{-9 * s:.1f} "
                f"M{x:.0f},{y:.0f} l{3.5 * s:.1f},{-6.5 * s:.1f} " for x, y, s in points)
    return ink(d, lw, col, o)


def tree(x, base, h, dark=GREEN_D, mid=GREEN, light="#5FA56B", trunk="#5B4630"):
    """A broadleaf tree: a short trunk and a crown built from three uneven shapes."""
    r, cy = h * .36, base - h * .62
    o = [P(f"M{x - h * .045:.1f},{base:.1f} L{x - h * .03:.1f},{base - h * .42:.1f} "
           f"L{x + h * .03:.1f},{base - h * .42:.1f} L{x + h * .05:.1f},{base:.1f}Z", trunk),
         ink(f"M{x:.1f},{base - h * .4:.1f} l{-h * .12:.1f},{-h * .13:.1f} M{x:.1f},{base - h * .36:.1f} "
             f"l{h * .13:.1f},{-h * .12:.1f}", max(1.2, h * .03), trunk),
         blob(x, cy, r, r * .92, dark, 10, .13),
         blob(x - r * .34, cy + r * .12, r * .62, r * .56, mid, 8, .15),
         blob(x + r * .3, cy - r * .3, r * .5, r * .44, light, 8, .15)]
    k = _rnd(x, base, h)
    d1 = d2 = ""
    for i in range(max(8, int(h / 3.5))):
        a, q = k.uniform(0, 2 * math.pi), k.uniform(.15, .82) * r
        ax, ay, ln = x + math.cos(a) * q, cy + math.sin(a) * q * .9, h * k.uniform(.03, .055)
        s = f"M{ax:.1f},{ay:.1f} l{ln:.1f},{-ln * .8:.1f} "
        if i % 2:
            d1 += s
        else:
            d2 += s
    o.append(ink(d1, max(1, h * .028), light, .9))
    o.append(ink(d2, max(1, h * .028), INK, .22))
    return "".join(o)


def bush(x, base, w, col=GREEN_D, hi=GREEN):
    return blob(x, base - w * .26, w * .5, w * .3, col, 8, .16) + blob(x - w * .12, base - w * .3, w * .22, w * .16, hi, 7, .15)


def slates(x, y, w, h, rows, col=SLATE, o=.9, top_inset=0.0):
    """A slate roof slope: courses, with a few slates picked out. top_inset narrows the top
    of the slope on each side, for a hipped roof (or a gable: half the width)."""
    d = ""
    r = _rnd(x, y, w, rows)
    step = h / rows
    edge = lambda yy: (1 - (yy - y) / h) * top_inset
    for i in range(1, rows):
        yy = y + step * i
        e = edge(yy)
        d += f"M{x + e + 1:.1f},{yy + r.uniform(-.5, .5):.1f} L{x + w - e - 1:.1f},{yy + r.uniform(-.5, .5):.1f} "
    for i in range(rows):
        e = edge(y + step * i) + 3
        xx = x + e + (i % 2) * step * .7 + r.uniform(0, 3)
        while xx < x + w - e:
            if r.random() < .55:
                d += f"M{xx:.1f},{y + step * i + 1:.1f} v{step - 1.5:.1f} "
            xx += step * 1.45
    return ink(d, .9, col, o)


def window(x, y, w, h, lit, bar=STONE, sill=True, panes=(2, 2), extra=None):
    """A sash window: frame, glazing bars, stone lintel and sill; lit or dark."""
    r = _rnd(x, y, w, h)
    cols, rows = panes
    o = [R(x - 2.2, y - 3.6, w + 4.4, 3.2, SHADE, rx=.8),                         # lintel
         R(x - 1.4, y - 1.2, w + 2.8, h + 2.4, FRAME, rx=1),                       # frame
         R(x, y, w, h, GLOW if lit else PANE)]
    if lit:
        o.append(P(f"M{x},{y} h{w * .34:.1f} q{-w * .06:.1f},{h * .55:.1f} {-w * .34:.1f},{h * .78:.1f}Z", SUN, ' opacity=".75"'))
        if r.random() < .5:
            o.append(P(f"M{x + w},{y} h{-w * .3:.1f} q{w * .05:.1f},{h * .5:.1f} {w * .3:.1f},{h * .7:.1f}Z", SUN, ' opacity=".75"'))
    else:
        o.append(P(f"M{x + w * .12:.1f},{y + h * .5:.1f} L{x + w * .55:.1f},{y + 1} h{w * .2:.1f} L{x + w * .12:.1f},{y + h * .82:.1f}Z",
                   PANE_HI, ' opacity=".5"'))
    d = "".join(f"M{x + w * c / cols:.1f},{y} v{h} " for c in range(1, cols))
    d += "".join(f"M{x},{y + h * k / rows:.1f} h{w} " for k in range(1, rows))
    o.append(L(d, FRAME, max(1.1, w * .07)))
    if sill:
        o.append(R(x - 3.2, y + h + 1, w + 6.4, 3.4, SHADE, rx=1))
        o.append(ink(f"M{x - 3},{y + h + 4.6:.1f} h{w + 6}", .8, LINE, .35))
    if extra == "box":      # a window box in flower
        o.append(R(x - 2, y + h - 1.5, w + 4, 5, "#7A4A32", rx=1.2))
        for i in range(int(w / 3.4)):
            fx = x + 1 + i * 3.4 + r.uniform(-.6, .6)
            o.append(C(fx, y + h - 3 + r.uniform(-1, 1), 1.9, (DOOR, SUN, CREAM, EMBER)[i % 4]))
            o.append(C(fx + 1.4, y + h - 1.4, 1.5, GREEN))
    elif extra == "cat" and not lit:
        cx, cy = x + w * .64, y + h - 1
        o.append(P(f"M{cx - 4:.1f},{cy} q-.6,-7 3.4,-7.4 l-.4,-3.2 l2.2,1.9 l2.4,-1.6 l-.2,3.4 q2.2,2.4 1.4,6.9Z", CREAM))
    return "".join(o)


def door(x, y, w, h, col, fanlight=True, step=True):
    """A panelled front door with a fanlight over it and a step below."""
    o = []
    if fanlight:
        o += [R(x - 2, y - h * .2 - 3, w + 4, 3, SHADE, rx=.8), R(x - 1.2, y - h * .2, w + 2.4, h * .2 + 1, FRAME),
              R(x, y - h * .2 + 1.2, w, h * .2 - 2.2, PANE), L(f"M{x + w / 2:.1f},{y - h * .2 + 1.2:.1f} v{h * .2 - 2.2:.1f}", FRAME, 1)]
    o += [R(x - 1.2, y, w + 2.4, h, FRAME), R(x, y + 1, w, h - 1, col, rx=.8)]
    pw, g = w * .32, w * .12
    dark = ' fill-opacity=".22"'
    for px in (x + g, x + w - g - pw):
        o.append(R(px, y + h * .1, pw, h * .32, INK, rx=.6, extra=dark))
        o.append(R(px, y + h * .5, pw, h * .36, INK, rx=.6, extra=dark))
    o.append(R(x + w * .3, y + h * .445, w * .4, 1.3, GLOW, rx=.6))
    o.append(C(x + w * .84, y + h * .5, max(1.1, w * .07), GLOW))
    if step:
        o.append(R(x - 4, y + h - 1, w + 8, 4, SHADE, rx=1))
    return "".join(o)


def chimney(x, y, w, h, pots=2):
    """A stone stack with a cap and clay pots. x, y is the top-left of the stack."""
    o = [W(x, y, w, h, STONE_D, .6), R(x - 1.6, y - 1, w + 3.2, 3.4, SHADE, rx=.8),
         ink(f"M{x + 1},{y + h * .4:.1f} h{w - 2} M{x + 1},{y + h * .7:.1f} h{w - 2}", .8, LINE, .3)]
    pw = min(6, (w - 3) / pots)
    for i in range(pots):
        px = x + 1.5 + i * (w - 3 - pw) / max(1, pots - 1) if pots > 1 else x + (w - pw) / 2
        o.append(P(f"M{px:.1f},{y - 1} l.7,{-pw * 1.6:.1f} h{pw - 1.4:.1f} l.7,{pw * 1.6:.1f}Z", EMBER))
        o.append(R(px - .3, y - 1 - pw * 1.75, pw + .6, 2, DOOR, rx=.8))
    return "".join(o)


def person(x, base, h, col, skin=0, hair=None, arm=0):
    """A figure in a coat. arm: 0 by the side, 1 raised in a wave, -1 holding a hand out low."""
    hair = hair or (INK, "#7A4A32", "#3B2A20")[skin % 3]
    r = h * .105
    hy = base - h + r
    sh, hem = base - h + 2 * r + h * .03, base - h * .3
    sw, hw = h * .15, h * .19
    o = [R(x - h * .085, hem - 1, h * .07, h * .3, INK, rx=h * .02), R(x + h * .015, hem - 1, h * .07, h * .3, INK, rx=h * .02),
         P(f"M{x - h * .12:.1f},{base:.1f} h{h * .13:.1f} v{-h * .035:.1f} h{-h * .09:.1f}Z M{x - .02 * h:.1f},{base:.1f} "
           f"h{h * .14:.1f} v{-h * .035:.1f} h{-h * .1:.1f}Z", INK),
         P(f"M{x - sw:.1f},{sh + h * .05:.1f} Q{x - sw:.1f},{sh:.1f} {x - sw * .5:.1f},{sh:.1f} H{x + sw * .5:.1f} "
           f"Q{x + sw:.1f},{sh:.1f} {x + sw:.1f},{sh + h * .05:.1f} L{x + hw:.1f},{hem:.1f} H{x - hw:.1f}Z", col)]
    aw = max(1.6, h * .075)
    if arm == 1:
        o.append(L(f"M{x + sw * .8:.1f},{sh + h * .06:.1f} l{h * .13:.1f},{-h * .17:.1f}", col, aw))
        o.append(C(x + sw * .8 + h * .14, sh - h * .13, aw * .62, SKIN[skin]))
    elif arm == -1:
        o.append(L(f"M{x + sw * .8:.1f},{sh + h * .07:.1f} l{h * .12:.1f},{h * .2:.1f}", col, aw))
        o.append(C(x + sw * .8 + h * .125, sh + h * .29, aw * .62, SKIN[skin]))
    else:
        o.append(L(f"M{x + sw * .85:.1f},{sh + h * .07:.1f} l{h * .02:.1f},{h * .24:.1f}", col, aw, ' stroke-opacity=".0"'))
    o.append(ink(f"M{x - sw * .2:.1f},{sh + h * .1:.1f} L{x - sw * .1:.1f},{hem - h * .03:.1f}", max(.8, h * .018), INK, .25))
    o += [R(x - r * .35, hy + r * .7, r * .7, r * .7, SKIN[skin]), C(x, hy, r, SKIN[skin]),
          P(f"M{x - r * 1.05:.1f},{hy + r * .1:.1f} A{r * 1.05:.1f},{r * 1.05:.1f} 0 0 1 {x + r * 1.05:.1f},{hy + r * .1:.1f} "
            f"Q{x + r * .3:.1f},{hy - r * .55:.1f} {x - r * .5:.1f},{hy - r * .2:.1f} Q{x - r * .9:.1f},{hy - r * .1:.1f} {x - r * 1.05:.1f},{hy + r * .1:.1f}Z", hair)]
    return "".join(o)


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
    dcol = (DOOR, MID, DOOR, GREEN, DOOR, "#E69B72")[i % 6]
    lit = ((1, 0, 1), (0, 1, 1), (1, 1, 0), (0, 0, 1), (1, 0, 0), (1, 1, 1))[i % 6]
    extra = ("box", None, "cat", None, "box", None, None, "box", None)[i % 9]
    o = [
        chimney(xl - 8, eaves - 52, 16, 28),
        # the wall, with a shadow under the eaves and a few courses of stone picked out
        W(xl, eaves, w, base_l - eaves + 4, stone, .7),
        R(xl, eaves, w, 5, SHADE, extra=' opacity=".55"'),
        strokes(xl + 4, eaves + 8, w - 12, base_r - eaves - 12, 9, SHADE, 1, .7, 0, (4, 9)),
        ink(f"M{xl + .5:.1f},{eaves + 2:.1f} V{base_l + 2:.1f}", 1.1, LINE, .28),
        # the roof slope, its slates, ridge and gutter
        W(xl - 2, eaves - 29, w + 4, 31, ROOF, .7),
        slates(xl - 1, eaves - 28, w + 2, 28, 5),
        R(xl - 2, eaves - 31, w + 4, 3.4, INK, rx=1.4),
        R(xl - 3, eaves, w + 6, 2.6, "#0F3A30", rx=1.2),
        ink(f"M{xr - 3:.1f},{eaves + 2.6:.1f} V{base_r - 2:.1f}", 1.6, "#0F3A30", .8),
        window(xl + 10, eaves + 15, 19, 26, lit[0], stone),
        window(xr - 32, eaves + 15, 19, 26, lit[1], stone, extra="cat" if extra == "cat" else None),
        window(xl + 9, eaves + 58, 22, 28, lit[2], stone, extra="box" if extra == "box" else None),
        door(xr - 32, base_r - 37, 19, 44, dcol),
    ]
    if i % 3 == 1:      # a pot plant by the door
        o.append(R(xr - 43, base_r - 5, 7, 8, EMBER, rx=1) + blob(xr - 39.5, base_r - 10, 6, 6, GREEN, 7, .2))
    return "".join(o)


def _mill(x, y):
    """A Stroud cloth mill: four storeys of stone, a slate roof, a stair tower and a stack."""
    stone, dark = "#D4BF9C", "#B59F7C"
    w, h = 236, 84
    o = [
        # the stack, banded, with a flared cap
        P(f"M{x + w + 26},{y + h + 4} L{x + w + 31},{y - 96} h12 L{x + w + 48},{y + h + 4}Z", "#C9A98B"),
        R(x + w + 28.5, y - 101, 17, 6, dark, rx=1.5),
        ink(f"M{x + w + 30.6},{y - 70} h12.8 M{x + w + 29.8},{y - 40} h14.6 M{x + w + 28.6},{y - 8} h17", 1.2, dark, .9),
        # roof and walls
        P(f"M{x - 5},{y + 1} L{x + 7},{y - 20} H{x + w - 7} L{x + w + 5},{y + 1}Z", "#4F8273"),
        slates(x - 3, y - 19, w + 6, 19, 3, "#3C6F61", .8, 11),
        R(x + 5, y - 22, w - 10, 3, "#3C6F61", rx=1.2),
        W(x, y, w, h + 4, stone, .8),
        R(x, y, w, 4, dark, extra=' opacity=".6"'),
        ink(f"M{x + 2},{y + 23} h{w - 4} M{x + 2},{y + 44} h{w - 4} M{x + 2},{y + 65} h{w - 4}", .9, dark, .75),
        strokes(x + 4, y + 6, w - 12, h - 8, 26, dark, .9, .6, 0, (3, 7)),
    ]
    panes, bars = {True: "", False: ""}, ""
    for row in range(4):
        for col in range(13):
            wx, wy = x + 9 + col * 17.2, y + 7.5 + row * 21
            if 97 < wx - x < 135:
                continue
            on = (row * 5 + col * 3) % 4 != 0
            panes[on] += f"M{wx:.1f},{wy + 12:.1f} v-9 q3.4,-3.6 6.8,0 v9Z "
            bars += f"M{wx + 3.4:.1f},{wy + 1.6:.1f} v10.4 M{wx:.1f},{wy + 7:.1f} h6.8 "
    o += [P(panes[True], GLOW), P(panes[False], "#7C9C90"), ink(bars, .7, stone, .9)]
    # the stair tower, with its clock
    tx = x + 100
    o += [P(f"M{tx - 3},{y - 28} L{tx + 18},{y - 52} L{tx + 39},{y - 28}Z", "#4F8273"),
          L(f"M{tx + 18},{y - 52} v-9", "#3C6F61", 1.6), C(tx + 18, y - 62, 2, SUN),
          W(tx, y - 28, 36, h + 32, "#DCC8A6", .7), R(tx, y - 28, 36, 4, dark, extra=' opacity=".6"'),
          C(tx + 18, y - 10, 7.5, FRAME), C(tx + 18, y - 10, 7.5, "none", f' stroke="{dark}" stroke-width="1.2"'),
          ink(f"M{tx + 18},{y - 10} v-4.6 M{tx + 18},{y - 10} l3.4,2", 1, LINE),
          P(f"M{tx + 12},{y + h + 4} v-17 q6,-7 12,0 v17Z", "#6E5038")]
    for k in range(3):
        o.append(P(f"M{tx + 14.2},{y + 21 + k * 21} v-9 q3.8,-4 7.6,0 v9Z", GLOW if k != 1 else "#7C9C90"))
    return "".join(o)


def _viaduct(x, y, n, far):
    """A railway viaduct across the valley, a long way off, with a short train on it."""
    span, o = 31, []
    deck = f"M{x},{y} h{span * n} v9 h{-span * n}Z "
    arches = "".join(f"M{x + k * span + 4},{y + 44} v-24 q{(span - 8) / 2:.1f},-17 {span - 8},0 v24Z " for k in range(n))
    o.append(f'<path d="M{x},{y + 7} h{span * n} v37 h{-span * n}Z {arches}" fill="{far}" fill-rule="evenodd"/>')
    o.append(P(deck, far))
    o.append(ink(f"M{x},{y + 9.5} h{span * n}", 1, "#7FA897", .8))
    tx = x + span * 1.3
    for k, c in enumerate(("#B4381F", "#E6DDC2", "#E6DDC2")):
        o.append(R(tx + k * 25, y - 9, 23, 9, c, rx=1.6))
        o.append(ink(f"M{tx + k * 25 + 3},{y - 5.5} h17", 1.6, "#5F8F80", .9))
    return "".join(o)


def _sheep(x, y, s=1.0, flip=1):
    return (blob(x, y, 7 * s, 4.6 * s, CREAM, 8, .12) + blob(x + 6.4 * s * flip, y - 1.6 * s, 2.6 * s, 2.3 * s, INK, 6, .1)
            + ink(f"M{x - 3 * s:.1f},{y + 3.6 * s:.1f} v{3.4 * s:.1f} M{x + 3 * s:.1f},{y + 3.6 * s:.1f} v{3.4 * s:.1f}", 1.3 * s, INK))


def hero():
    """Morning over a Stroud valley: a terrace climbing the hill, a mill and the canal below."""
    sx, sy = 1180, 470
    o = []
    for r, col in ((900, "#DCEEE6"), (680, "#E6F1E3"), (480, "#F0F3DE"),
                   (320, "#FAEFD4"), (190, EMBER), (138, SUN), (92, GLOW)):
        o.append(C(sx, sy, r, col))
    # a few fine rays, and birds
    rays = ""
    for k in range(28):
        a = math.pi * (0.94 + k * 0.047)
        r0, r1 = 202 + (k % 3) * 7, 226 + (k % 4) * 9
        rays += f"M{sx + math.cos(a) * r0:.1f},{sy + math.sin(a) * r0:.1f} L{sx + math.cos(a) * r1:.1f},{sy + math.sin(a) * r1:.1f} "
    o.append(ink(rays, 2.2, EMBER, .5))
    o.append(L("M905,360 q8,-10 16,0 q8,-10 16,0 M965,318 q7,-9 14,0 q7,-9 14,0 "
               "M880,300 q6,-8 12,0 q6,-8 12,0", BIRD, 3))

    # ---- the far side of the valley: woods on the tops, fields, a church, two terraces
    far, far_d, far_l = "#A9CDBC", "#8FBBA8", "#BBD9CA"
    o.append(P("M0,712 C180,650 360,640 560,688 S900,640 1100,668 S1420,596 1600,640 V900 H0Z", far))
    # woods on the tops: green canopies with a lit side and a shadow under them, so they read as trees
    wood, wood_l, wood_d = "#7FB596", "#A3D0B2", "#5E9A7C"
    woods = ((262, 668, 13), (282, 661, 17), (308, 657, 20), (336, 660, 16), (360, 668, 12),
             (846, 668, 10), (862, 662, 13), (882, 666, 10),
             (984, 664, 11), (1004, 659, 15), (1028, 659, 17), (1054, 666, 12))
    o.append(ink("M250,679 h122 M838,675 h54 M974,675 h92", 3.2, wood_d, .55))
    for x, y, r in woods:
        o.append(blob(x, y, r, r * .82, wood, 8, .16))
    for x, y, r in woods:
        o.append(blob(x - r * .28, y - r * .3, r * .46, r * .36, wood_l, 6, .2))
    o.append(ink("M120,702 C230,676 330,676 430,700 M470,694 C540,712 640,700 700,676 M560,740 C660,700 800,690 930,700 "
                 "M40,742 C120,722 200,716 300,724", 2.2, far_d, .75))
    o.append(strokes(40, 690, 1000, 70, 46, far_l, 1.6, .8, -.08, (10, 22)))
    # the church
    cx, cy = 918, 648
    o += [R(cx, cy - 2, 32, 18, "#E6DDC2"), P(f"M{cx - 2},{cy - 1} L{cx + 16},{cy - 15} L{cx + 34},{cy - 1}Z", "#5F8F80"),
          R(cx + 30, cy - 20, 14, 38, "#EFE6CC"), P(f"M{cx + 28},{cy - 19} L{cx + 37},{cy - 58} L{cx + 46},{cy - 19}Z", "#5F8F80"),
          L(f"M{cx + 37},{cy - 58} v-8 M{cx + 34},{cy - 62} h6", "#5F8F80", 1.4), R(cx + 34.5, cy - 9, 5, 8, "#5F8F80", rx=2.4),
          R(cx + 6, cy + 3, 4, 8, "#5F8F80", rx=2), R(cx + 17, cy + 3, 4, 8, "#5F8F80", rx=2)]
    for x0, y0, n, dy in ((70, 706, 8, -2.6), (360, 664, 8, 2.6)):
        for k in range(n):
            x, y = x0 + k * 19, y0 + k * dy
            o.append(R(x + 1, y - 12, 4.5, 7, "#D2B983"))
            o.append(P(f"M{x - 1},{y} l2,-7 h17 l2,7Z", "#5F8F80"))
            o.append(R(x, y, 19, 18, "#E6DDC2"))
            o.append(ink(f"M{x + .4:.1f},{y} v18", .8, "#B9AD8C", .9))
            if k % 3 != 1:
                o.append(R(x + 3.5, y + 4, 4.5, 6, GLOW))
            o.append(R(x + 11.5, y + 9, 4, 9, ("#B4381F", "#00674E", "#5F8F80")[k % 3]))
    o.append(_viaduct(96, 722, 9, "#C9BFA4"))

    # ---- the valley floor: fields and hedges, sheep, the canal, the mill
    o.append(P("M0,776 C200,724 420,764 640,750 S1000,800 1240,836 V900 H0Z", "#6DAE8C"))
    o.append(P("M0,790 C150,756 300,766 430,784 L300,900 H0Z", "#7BB896", ' opacity=".8"'))
    hedge = "#3F8A62"
    o.append(ink("M0,806 C120,780 280,780 432,786 M432,786 C400,820 360,850 320,880 M150,778 C170,810 176,850 170,880", 5, hedge, .9))
    for x, y in ((60, 794), (122, 786), (216, 783), (300, 784), (384, 787), (418, 806), (386, 838), (160, 812), (172, 850)):
        o.append(blob(x, y, 9, 6.5, hedge, 7, .2))
    o.append(strokes(20, 800, 420, 70, 40, "#5C9E7B", 1.6, .9, -.12, (8, 18)))
    for x, y, s, f in ((66, 812, .9, 1), (100, 822, .8, -1), (232, 806, .9, 1), (262, 818, .75, 1), (318, 806, .7, -1)):
        o.append(_sheep(x, y, s, f))
    # the canal, a footbridge and a narrowboat
    water = "#BFE3DF"
    o.append(P("M380,822 C520,802 720,802 912,826 L912,840 C720,816 520,816 388,836Z", water))
    o.append(ink("M452,818 h22 M560,812 h30 M770,817 h26 M700,811 h14", 1.2, "#FFFFFF", .8))
    o.append(ink("M388,836 C520,816 720,816 912,840", 1.6, "#4E9C7B", .8))
    o += [R(596, 805, 62, 9, DOOR, rx=3), R(606, 798, 40, 8, CREAM, rx=1.5), R(610, 800, 5, 4, PANE), R(620, 800, 5, 4, PANE),
          R(630, 800, 5, 4, PANE), ink("M596,812.5 h62", 1.4, INK, .5), R(648, 793, 3, 6, INK)]
    o.append(P("M470,824 q26,-24 52,-5 v7 q-26,-17 -52,5Z", "#D4BF9C"))
    o.append(ink("M470,818 q26,-24 52,-5", 1.4, "#B59F7C"))
    o.append(_mill(548, 706))
    for x, base, h in ((176, 792, 54), (212, 798, 38), (40, 792, 46), (496, 806, 50), (524, 812, 34), (880, 826, 54)):
        o.append(tree(x, base, h))
    # smoke from one chimney
    o.append(ink("M1071,632 q-12,-14 2,-26 q16,-12 4,-28 q-9,-13 6,-24", 9, "#FFFFFF", .5))
    o.append(ink("M1071,632 q-12,-14 2,-26 q16,-12 4,-28 q-9,-13 6,-24", 3.5, "#FFFFFF", .5))

    # ---- the terrace, stepping up the hill
    slope = lambda x: 868 - (x - 900) * 0.326
    for i in range(9):
        o.append(_terrace_house(915 + i * 74, slope, i))
    o.append(chimney(915 + 9 * 74 - 8, slope(1581) - 152, 16, 28))
    # neighbours on the pavement, and a bicycle against a wall
    o.append(person(1002, slope(1002) + 3, 34, DOOR, 0, arm=1))
    o.append(person(1024, slope(1024) + 3, 23, SUN, 1))
    o.append(person(1376, slope(1376) + 3, 34, MID, 2, arm=-1))
    o.append(person(1396, slope(1396) + 3, 33, "#E69B72", 1, hair="#D9D2C4"))
    bx, by = 1150, slope(1150) + 1
    o.append(f'<g transform="rotate(-18 {bx} {by})" fill="none" stroke="{INK}" stroke-width="1.5" stroke-linecap="round">'
             f'<circle cx="{bx - 9}" cy="{by - 7}" r="6.5"/><circle cx="{bx + 9}" cy="{by - 7}" r="6.5"/>'
             f'<path d="M{bx - 9},{by - 7} l6,-9 h9 l3,9 M{bx - 3},{by - 16} l5,9 h-11 M{bx + 6},{by - 16} l-1.5,-3.5 h4 M{bx - 4},{by - 18} h4"/></g>')

    # ---- the hill the street stands on, its pavement and kerb, gardens below
    o.append(P("M520,900 C700,900 830,894 900,868 L1600,640 V900Z", GREEN))
    o.append(P("M900,868 L1600,640 V652 L900,881Z", STONE_D))
    o.append(ink("M900,880.5 L1600,651.5", 1.6, "#A8905F", .9))
    slab = "".join(f"M{x},{slope(x) + 1:.1f} l1.6,10.6 " for x in range(930, 1600, 37))
    o.append(ink(slab, 1, "#A8905F", .7))
    o.append(L("M1040,900 C1200,866 1420,800 1600,716 M1250,900 C1380,872 1500,838 1600,792", "#499357", 4))
    o.append(strokes(960, 800, 620, 96, 60, "#2F6C3F", 1.6, .7, -.34, (8, 18)))
    # a washing line in the garden
    lx, ly = 1296, 806
    o += [L(f"M{lx},{ly + 44} v-46 M{lx + 118},{ly + 4} v-44", "#6E5038", 3),
          ink(f"M{lx},{ly} Q{lx + 60},{ly - 8} {lx + 118},{ly - 38}", 1.2, INK, .8)]
    for k, (c, wd, hg) in enumerate(((CREAM, 15, 19), (DOOR, 12, 15), (SUN, 17, 13), (CREAM, 10, 17), ("#7BBABB", 14, 16))):
        px = lx + 10 + k * 21
        py = ly - 1.5 - (k * 21 + 10) * .28 - (0 if k < 2 else (k - 1) * 1.6)
        o.append(f'<g transform="rotate(-16 {px} {py})">{W(px, py, wd, hg, c, .8)}</g>')
    for x, base, h in ((1206, 872, 62), (1250, 878, 42), (1476, 800, 70), (1520, 808, 46), (1008, 906, 48)):
        o.append(tree(x, base, h, GREEN_D, "#2F6C3F", "#499357"))
    # ---- the near bank: long grass and flowers
    o.append(P("M0,866 C300,836 620,888 900,890 S1340,880 1600,820 V900 H0Z", GREEN_D))
    k = _rnd(1, 2, 3)
    pts = []
    for _ in range(46):
        x = k.uniform(0, 1600)
        y = 866 + 22 * math.sin(x / 190) + k.uniform(4, 30)
        if x > 900:
            y = 890 - (x - 900) * .1 + k.uniform(2, 14)
        pts.append((x, min(898, y + 10), k.uniform(.9, 1.5)))
    o.append(tufts(pts, "#3F8A52"))
    for _ in range(26):
        x = k.uniform(0, 900)
        y = 880 + k.uniform(0, 16)
        o.append(C(x, y, k.uniform(1.6, 2.6), (CREAM, SUN, CREAM, EMBER)[int(k.random() * 4)]))
    return svg("0 0 1600 900", o, extra=' preserveAspectRatio="xMaxYMax slice"')


# --------------------------------------------------------------------------- one house, six frames

def _big_house(lit=False, door_col=DOOR, x=150, stone=STONE):
    w, eaves, base = 180, 118, 240
    return "".join([
        chimney(x + w - 58, eaves - 74, 24, 40),
        P(f"M{x - 13},{eaves + 3} L{x + 20},{eaves - 62} H{x + w - 20} L{x + w + 13},{eaves + 3}Z", ROOF),
        slates(x - 10, eaves - 59, w + 20, 60, 6, top_inset=31),
        P(f"M{x - 13},{eaves + 3} L{x + 20},{eaves - 62} v6 L{x - 6},{eaves + 3}Z", "#0F3A30"),
        P(f"M{x + w + 13},{eaves + 3} L{x + w - 20},{eaves - 62} v6 L{x + w + 6},{eaves + 3}Z", "#0F3A30"),
        R(x + 18, eaves - 65, w - 36, 5, INK, rx=2),
        W(x, eaves, w, base - eaves, stone, 1),
        R(x, eaves, w, 7, SHADE, extra=' opacity=".55"'),
        strokes(x + 6, eaves + 12, w - 22, base - eaves - 20, 16, SHADE, 1.3, .7, 0, (7, 15)),
        R(x - 5, eaves, w + 10, 4, "#0F3A30", rx=2),
        ink(f"M{x + w - 5},{eaves + 4} V{base - 3}", 2.4, "#0F3A30", .8),
        window(x + 22, eaves + 20, 38, 34, lit, stone), window(x + w - 60, eaves + 20, 38, 34, lit, stone),
        window(x + 22, eaves + 76, 38, 36, lit, stone, extra="box"), window(x + w - 60, eaves + 76, 38, 36, lit, stone),
        door(x + w / 2 - 17, base - 60, 34, 60, door_col),
    ])


def _ground():
    k = _rnd(4, 8, 0)
    pts = [(k.uniform(4, 476), k.uniform(258, 296), k.uniform(.9, 1.4)) for _ in range(16)]
    return (R(0, 236, 480, 64, GREEN) + R(0, 236, 480, 9, STONE_D) + ink("M0,245.5 h480", 1.2, "#A8905F", .8)
            + ink("".join(f"M{x},237 l1.2,8 " for x in range(22, 480, 38)), 1, "#A8905F", .7)
            + tufts(pts, GREEN_D, 1.6))


def _backdrop(sky=SKY, sun=True):
    o = [R(0, 0, 480, 300, sky)]
    if sun:
        o += [C(410, 62, 40, GLOW), C(410, 62, 26, SUN)]
    o += [blob(96, 52, 30, 11, "#FFFFFF", 9, .12, ' opacity=".7"'), blob(124, 60, 24, 9, "#FFFFFF", 8, .12, ' opacity=".7"'),
          blob(300, 34, 22, 8, "#FFFFFF", 8, .12, ' opacity=".6"')]
    o.append(P("M0,214 C90,178 170,198 260,206 S420,168 480,190 V300 H0Z", GREEN_L))
    o.append(ink("M30,214 C90,196 150,204 214,212 M300,204 C360,188 420,184 470,196", 3, "#7FC08A", .9))
    for x, y, r in ((52, 206, 9), (68, 202, 11), (86, 207, 8), (392, 186, 10), (410, 182, 12), (430, 187, 9)):
        o.append(blob(x, y, r, r * .85, "#7FC08A", 7, .16))
    o.append(tree(36, 240, 70))
    o.append(bush(128, 240, 34) + bush(352, 240, 30))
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
        chimney(452, 24, 46, 78),
        P("M4,130 L320,8 L636,130Z", ROOF, ' stroke="#FFF8EA" stroke-width="3" stroke-linejoin="round"'),
        slates(22, 14, 596, 113, 8, SLATE, .8, top_inset=292),
        C(320, 86, 17, FRAME), C(320, 86, 13.5, GLOW), L("M320,72.5 v27 M306.5,86 h27", FRAME, 2.2),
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

def _mini(x, base, s=1.0, lit=True, door_col=DOOR):
    """A small house: x is its centre, base its ground line."""
    w, h = 64 * s, 46 * s
    xl, top = x - w / 2, base - h
    pane = GLOW if lit else PANE
    o = [chimney(x + w * .2, top - 33 * s, 11 * s, 22 * s, 1),
         P(f"M{xl - 7 * s:.1f},{top + 2:.1f} L{xl + 9 * s:.1f},{top - 28 * s:.1f} H{xl + w - 9 * s:.1f} L{xl + w + 7 * s:.1f},{top + 2:.1f}Z", ROOF),
         slates(xl - 5 * s, top - 27 * s, w + 10 * s, 28 * s, 3, top_inset=14 * s),
         R(xl + 8 * s, top - 30 * s, w - 16 * s, 3 * s, INK, rx=1.2 * s),
         W(xl, top, w, h, STONE, .6 * s),
         R(xl, top, w, 3.2 * s, SHADE, extra=' opacity=".6"'),
         R(xl - 2.5 * s, top, w + 5 * s, 2.2 * s, "#0F3A30", rx=s)]
    for wx in (xl + 8 * s, xl + w - 22 * s):
        o += [R(wx - 1.2 * s, top + 7.8 * s, 16.4 * s, 16.4 * s, FRAME, rx=.8), R(wx, top + 9 * s, 14 * s, 14 * s, pane),
              L(f"M{wx + 7 * s:.1f},{top + 9 * s:.1f} v{14 * s:.1f} M{wx:.1f},{top + 16 * s:.1f} h{14 * s:.1f}", FRAME, 1.1 * s),
              R(wx - 2 * s, top + 24.6 * s, 18 * s, 2.4 * s, SHADE, rx=.8)]
    o.append(door(x - 7 * s, base - 25 * s, 14 * s, 25 * s, door_col, fanlight=False, step=False))
    return "".join(o)


def spot(name):
    if name == "bought":
        o = [C(120, 100, 92, SUN), R(40, 150, 160, 8, GREEN, rx=4), _mini(112, 152, 1.5), bush(184, 152, 26),
             C(176, 56, 26, GREEN), L("M164,56 l8,8 l15,-17", CREAM, 6)]
    elif name == "held":
        o = [C(120, 100, 92, MID), _mini(120, 150, 1.35),
             C(120, 104, 78, "none", f' stroke="{CREAM}" stroke-width="9" stroke-dasharray="1 17" stroke-linecap="round"'),
             R(60, 150, 120, 8, GREEN_L, rx=4)]
    elif name == "let":
        o = [C(120, 100, 92, SOFT), R(40, 150, 160, 8, GREEN, rx=4), _mini(104, 152, 1.45), bush(42, 152, 24),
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
