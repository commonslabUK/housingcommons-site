"""Pictures for the Stroud Housing Commons site, drawn as inline SVG.

Pen and wash. Each thing is painted first in loose, flat colour and then drawn over in ink,
one stroke to an edge, the way a person sketches with a fineliner: lines bow a little and
run past their corners, and the colour does not sit exactly inside them. The wobble comes
from each shape's own position, so every build draws the same picture.

The illustrations use fixed colours, like prints: they look the same on the light and the
dark site. The small line icons use currentColor and follow the text around them.
build.py places them with {{art:hero}}, {{scene:3}}, {{room:2}}, {{spot:key}} and
{{icon:home}}.
"""

import math
import random
import re
from pathlib import Path

ANCHOR, INK, MID, SKY = "#06372A", "#08281F", "#00674E", "#CFEBE9"
DOOR, EMBER, SOFT = "#B4381F", "#D26A47", "#D6E7D2"
SUN, GLOW, CREAM = "#F9B281", "#FFE3C9", "#FFF8EA"
STONE, STONE_D, ROOF = "#F0DDB6", "#D2B983", "#4A8272"
GREEN, GREEN_L, GREEN_D = "#397949", "#A4DAAB", "#245239"
SKIN = ("#8A5A44", "#F1C7A5", "#C68B62")
BIRD = "#2F5A50"
# the ink: darkest for what is near, paler for what is far away
PEN, PEN_MID, PEN_FAR = "#12332B", "#2F5F52", "#5E8A7C"
SHADE, BRICK, PANE, RUST = "#C9AE7B", "#A88F5E", "#9CC3B8", "#A8462B"


def R(x, y, w, h, fill, rx=0, extra=""):
    r = f' rx="{rx:g}"' if rx else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{r} fill="{fill}"{extra}/>'


def C(cx, cy, r, fill, extra=""):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{extra}/>'


def P(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def L(d, stroke, w=2, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w:.2g}" '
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


# --------------------------------------------------------------------------- pen and wash
# The parts every picture is made from. A wash is colour; a stroke is one pull of the pen.

def _rnd(*key):
    return random.Random(hash(tuple(int(round(float(k) * 10)) for k in key)) & 0xFFFFFFFF)


def stroke(a, b, r, over=1.6, bow=.014, jit=.6):
    """One pen stroke from a to b: it bows slightly and starts and ends a little off the mark."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    over, jit = min(over, ln * .2), min(jit, ln * .08)
    o0, o1 = r.uniform(-.4, 1) * over, r.uniform(-.4, 1) * over
    b1, b2 = r.uniform(-1, 1) * max(.4, ln * bow), r.uniform(-1, 1) * max(.4, ln * bow)
    j = lambda: r.uniform(-jit, jit)
    return (f"M{x0 - ux * o0 + j():.1f},{y0 - uy * o0 + j():.1f} "
            f"C{x0 + dx * .3 - uy * b1:.1f},{y0 + dy * .3 + ux * b1:.1f} "
            f"{x0 + dx * .7 - uy * b2:.1f},{y0 + dy * .7 + ux * b2:.1f} "
            f"{x1 + ux * o1 + j():.1f},{y1 + uy * o1 + j():.1f} ")


def edges(pts, r, closed=True, **kw):
    """A shape drawn edge by edge, each a separate stroke, so the corners cross."""
    n = len(pts)
    return "".join(stroke(pts[i], pts[(i + 1) % n], r, **kw) for i in range(n if closed else n - 1))


def quad(x, y, w, h, lean=0.0):
    return [(x + lean, y), (x + w + lean, y), (x + w, y + h), (x, y + h)]


def wash(pts, fill, r, slip=1.2, amp=.8, extra=""):
    """Colour laid in with a brush: it slips a little off the drawn line."""
    ox, oy = r.uniform(-slip, slip), r.uniform(-slip, slip)
    q = [(x + ox + r.uniform(-amp, amp), y + oy + r.uniform(-amp, amp)) for x, y in pts]
    d = f"M{q[0][0]:.1f},{q[0][1]:.1f}"
    for i in range(len(q)):
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % len(q)]
        d += f" Q{(x0 + x1) / 2 + r.uniform(-amp, amp):.1f},{(y0 + y1) / 2 + r.uniform(-amp, amp):.1f} {x1:.1f},{y1:.1f}"
    return P(d + "Z", fill, extra)


def pen(d, w=1.7, col=PEN, o=1.0):
    return L(d, col, w, f' opacity="{o:g}"' if o < 1 else "")


def box(x, y, w, h, fill, r, lw=1.7, slip=1.0, col=PEN):
    q = quad(x, y, w, h)
    return wash(q, fill, r, slip, slip * .7) + pen(edges(q, r), lw, col)


def tube(a, b, wd, fill, r, lw=1.6, col=PEN, closed=True):
    """A post, a rail, a handle: a thick line with a drawn edge."""
    (x0, y0), (x1, y1) = a, b
    ln = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / ln * wd / 2, (x1 - x0) / ln * wd / 2
    q = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
    return wash(q, fill, r, .5, .4) + pen(edges(q, r, closed=closed, over=.8), lw, col)


def smooth(pts, closed=False):
    """A flowing line through the points."""
    n = len(pts)
    g = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += (f" C{p1[0] + (p2[0] - p0[0]) / 6:.1f},{p1[1] + (p2[1] - p0[1]) / 6:.1f} "
              f"{p2[0] - (p3[0] - p1[0]) / 6:.1f},{p2[1] - (p3[1] - p1[1]) / 6:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return d + ("Z " if closed else " ")


def wline(pts, r, amp=1.0, step=36):
    """A long line drawn freehand: it wanders a little either side of true."""
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(1, k + 1):
            t = i / k
            out.append((x0 + (x1 - x0) * t + r.uniform(-amp, amp), y0 + (y1 - y0) * t + r.uniform(-amp, amp)))
    return smooth(out)


def loop(cx, cy, rx, ry=None, r=None, amp=.045, turns=1.08):
    """A circle drawn in one go: not quite round, and the end runs past the start."""
    ry = rx if ry is None else ry
    r = r or _rnd(cx, cy, rx)
    n = 9
    a0, k0, drift = r.uniform(0, 2 * math.pi), 1 + r.uniform(-amp, amp), r.uniform(-amp, amp) * 1.4
    m = int(n * turns) + 1
    pts = []
    for i in range(m + 1):
        a = a0 + 2 * math.pi * i / n
        k = k0 + drift * i / m + r.uniform(-amp, amp) * .4
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    return smooth(pts)


def scallop(cx, cy, rx, ry, r, n=None, puff=.3, a0=None, sweep=2 * math.pi):
    """A leafy or cloudy outline: a run of small arcs around a round shape."""
    n = n or max(5, int((rx + ry) * .3))
    a0 = r.uniform(0, 2 * math.pi) if a0 is None else a0
    d, pa = "", a0
    for i in range(n + 1):
        a = a0 + sweep * i / n + (r.uniform(-.07, .07) if 0 < i < n else 0)
        k = 1 + r.uniform(-.06, .06)
        px, py = cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k
        if i == 0:
            d += f"M{px:.1f},{py:.1f}"
        else:
            am, kk = (a + pa) / 2, 1 + puff * r.uniform(.7, 1.3)
            d += f" Q{cx + math.cos(am) * rx * kk:.1f},{cy + math.sin(am) * ry * kk:.1f} {px:.1f},{py:.1f}"
        pa = a
    return d + " "


def blob(cx, cy, rx, ry, fill, n=9, amp=.14, extra=""):
    """A soft uneven round wash: a tree's crown, a bush, the sun."""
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


def hatch(x, y, w, h, r, gap=4.0, slant=.6):
    """Shading: quick parallel strokes across a patch."""
    d, t = "", -h * slant + r.uniform(0, gap)
    while t < w:
        x0, y0, x1, y1 = x + t, y + h, x + t + h * slant, y
        if x0 < x:
            y0 -= (x - x0) / slant
            x0 = x
        if x1 > x + w:
            y1 += (x1 - x - w) / slant
            x1 = x + w
        if y0 - y1 > 1.2:
            d += f"M{x0 + r.uniform(-.4, .4):.1f},{y0 + r.uniform(-.7, .7):.1f} L{x1 + r.uniform(-.4, .4):.1f},{y1 + r.uniform(-.7, .7):.1f} "
        t += gap * r.uniform(.75, 1.25)
    return d


def strokes(x, y, w, h, n, col, lw=1.1, o=.5, lean=0.0, length=(5, 11)):
    """Short marks scattered over an area: the lie of a field, rough grass."""
    r = _rnd(x, y, w, h, n)
    d = ""
    for _ in range(n):
        px, py, ln = x + r.random() * w, y + r.random() * h, r.uniform(*length)
        d += f"M{px:.1f},{py:.1f} q{ln * .5:.1f},{ln * lean * .5 - r.uniform(.3, 1.2):.1f} {ln:.1f},{ln * lean + r.uniform(-.5, .5):.1f} "
    return pen(d, lw, col, o)


def tufts(points, col=GREEN_D, lw=1.5, o=.9):
    """Tufts of grass at (x, y, size) points, drawn as one path."""
    d = "".join(f"M{x:.0f},{y:.0f} q{-1 * s:.1f},{-4 * s:.1f} {-3 * s:.1f},{-7 * s:.1f} M{x:.0f},{y:.0f} l{.5 * s:.1f},{-9 * s:.1f} "
                f"M{x:.0f},{y:.0f} q{1 * s:.1f},{-4 * s:.1f} {3.5 * s:.1f},{-6.5 * s:.1f} " for x, y, s in points)
    return pen(d, lw, col, o)


def slates(x, y, w, h, rows, r, inset=0.0):
    """A slate roof as a pen hints at it: broken course lines and a few upright ticks.
    inset narrows the top of the slope on each side, for a hipped roof or a gable."""
    d, step = "", h / rows
    for i in range(1, rows):
        yy = y + step * i
        e = (1 - (yy - y) / h) * inset
        xx, x1 = x + e + 2 + r.uniform(0, 6), x + w - e - 2
        while xx < x1 - 4:
            ln = min(r.uniform(.12, .3) * w, x1 - xx)
            d += stroke((xx, yy), (xx + ln, yy + r.uniform(-.6, .6)), r, over=0, jit=.4)
            xx += ln + r.uniform(3, 9)
    for i in range(rows):
        yy = y + step * i
        e = (1 - (yy - y) / h) * inset + 4
        for _ in range(max(1, int((w - 2 * e) / (step * 3.2)))):
            xx = x + e + r.random() * max(1, w - 2 * e)
            d += f"M{xx:.1f},{yy + 1.2:.1f} l{r.uniform(-.5, .5):.1f},{step - 2.4:.1f} "
    return d


def bricks(x, y, w, h, n, r, s=1.0):
    """A few stones picked out on a wall."""
    d = ""
    for _ in range(n):
        px, py, a = x + r.random() * max(1, w - 10 * s), y + r.random() * h, r.uniform(5, 9) * s
        d += f"M{px:.1f},{py:.1f} h{a:.1f} M{px + a * .45:.1f},{py + 3.4 * s:.1f} h{a * r.uniform(.7, 1.1):.1f} "
    return d


def tree(x, base, h, dark=GREEN_D, mid=GREEN, light="#5FA56B", trunk="#6B5238", col=PEN):
    """A broadleaf tree: a trunk with a fork, and a crown drawn as a run of leafy arcs."""
    r = _rnd(x, base, h)
    rad, cy = h * .36, base - h * .62
    lw = max(1.0, min(1.9, h * .03))
    o = [P(f"M{x - h * .05:.1f},{base:.1f} L{x - h * .03:.1f},{base - h * .42:.1f} "
           f"L{x + h * .03:.1f},{base - h * .42:.1f} L{x + h * .055:.1f},{base:.1f}Z", trunk),
         blob(x + r.uniform(-1, 1), cy + r.uniform(-1, 1), rad, rad * .92, mid, 10, .12),
         blob(x + rad * .3, cy + rad * .34, rad * .56, rad * .46, dark, 8, .15),
         blob(x - rad * .3, cy - rad * .3, rad * .52, rad * .44, light, 8, .15)]
    inner = ""
    for _ in range(max(3, int(h / 11))):
        a, q, u = r.uniform(0, 2 * math.pi), r.uniform(.1, .7) * rad, h * r.uniform(.07, .11)
        ax, ay = x + math.cos(a) * q - u / 2, cy + math.sin(a) * q * .9
        inner += f"M{ax:.1f},{ay:.1f} q{u * .5:.1f},{-u * .7:.1f} {u:.1f},{r.uniform(-.1, .1) * u:.1f} "
    line = (stroke((x - h * .05, base), (x - h * .03, base - h * .38), r, over=0) + stroke((x + h * .055, base), (x + h * .03, base - h * .38), r, over=0)
            + f"M{x:.1f},{base - h * .3:.1f} l{-h * .1:.1f},{-h * .13:.1f} M{x:.1f},{base - h * .26:.1f} l{h * .11:.1f},{-h * .13:.1f} "
            + scallop(x, cy, rad, rad * .92, r, puff=.26))
    return "".join(o) + pen(inner, lw * .75, col, .6) + pen(line, lw, col)


def bush(x, base, w, fill=GREEN_D, hi=GREEN, col=PEN, lw=1.3):
    r = _rnd(x, base, w)
    return (blob(x, base - w * .24, w * .5, w * .3, fill, 8, .14) + blob(x - w * .12, base - w * .3, w * .22, w * .16, hi, 7, .15)
            + pen(scallop(x, base - w * .2, w * .5, w * .34, r, n=max(4, int(w / 6)), a0=math.pi * .97, sweep=math.pi * 1.06), lw, col))


def cloud(x, y, w, line=PEN_FAR):
    r = _rnd(x, y, w)
    h = w * .5
    return (P(f"M{x - w:.1f},{y:.1f} C{x - w:.1f},{y - h * 1.5:.1f} {x + w:.1f},{y - h * 1.5:.1f} {x + w:.1f},{y:.1f}Z", "#FFFFFF", ' opacity=".8"')
            + pen(scallop(x, y, w, h, r, n=5, a0=math.pi, sweep=math.pi, puff=.2) + stroke((x - w * .92, y + .8), (x + w * .92, y + .8), r, over=3), 1.2, line))


def window(x, y, w, h, lit, sill=True, panes=(2, 2), extra=None, s=1.0):
    """A sash window: the glass washed in, then frame, glazing bars, lintel and sill in ink."""
    r = _rnd(x, y, w, h)
    q = quad(x, y, w, h, r.uniform(-.5, .5) * s)
    o, fine = [wash(q, GLOW if lit else PANE, r, .7 * s, .5 * s)], ""
    if lit:       # curtains drawn back
        o.append(P(f"M{x:.1f},{y:.1f} h{w * .36:.1f} q{-w * .05:.1f},{h * .5:.1f} {-w * .36:.1f},{h * .8:.1f}Z", SUN, ' opacity=".8"'))
        fine += f"M{x + w * .36:.1f},{y + 1:.1f} q{-w * .05:.1f},{h * .5:.1f} {-w * .34:.1f},{h * .78:.1f} "
        if r.random() < .6:
            o.append(P(f"M{x + w:.1f},{y:.1f} h{-w * .32:.1f} q{w * .05:.1f},{h * .5:.1f} {w * .32:.1f},{h * .72:.1f}Z", SUN, ' opacity=".8"'))
            fine += f"M{x + w * .68:.1f},{y + 1:.1f} q{w * .05:.1f},{h * .5:.1f} {w * .3:.1f},{h * .7:.1f} "
    else:         # sky caught in the glass
        o.append(pen(f"M{x + w * .16:.1f},{y + h * .46:.1f} l{w * .3:.1f},{-h * .34:.1f} M{x + w * .24:.1f},{y + h * .64:.1f} l{w * .2:.1f},{-h * .22:.1f}",
                     1.2 * s, "#FFFFFF", .75))
    cols, rows = panes
    for c in range(1, cols):
        fine += stroke((x + w * c / cols, y), (x + w * c / cols, y + h), r, over=0, jit=.3)
    for k in range(1, rows):
        fine += stroke((x, y + h * k / rows), (x + w, y + h * k / rows), r, over=0, jit=.3)
    out = edges(q, r, over=1.3 * s) + stroke((x - 1.5 * s, y - 2.8 * s), (x + w + 1.5 * s, y - 2.8 * s), r, over=1)
    o += [pen(fine, 1.0 * s, PEN, .85), pen(out, 1.5 * s)]
    if sill:
        o.append(pen(stroke((x - 3 * s, y + h + 2.2 * s), (x + w + 3 * s, y + h + 2.2 * s), r, over=1), 2.4 * s))
    if extra == "box":      # a window box in flower
        bq = quad(x - 2 * s, y + h - 1, w + 4 * s, 5.5 * s)
        o.append(wash(bq, "#8A5638", r, .5, .4))
        for i in range(int(w / (3.6 * s))):
            fx = x + 1 + i * 3.6 * s + r.uniform(-.6, .6)
            o.append(C(fx + 1.4 * s, y + h - 1.8 * s, 1.7 * s, GREEN))
            o.append(C(fx, y + h - 3.6 * s + r.uniform(-1, 1), 2 * s, (DOOR, SUN, CREAM, EMBER)[i % 4]))
        o.append(pen(edges(bq, r, over=.8) + scallop(x + w / 2, y + h - 2.6 * s, w * .52, 3.8 * s, r, n=max(4, int(w / 5)),
                                                     a0=math.pi, sweep=math.pi, puff=.5), 1.1 * s))
    elif extra == "cat" and not lit:
        cx, cy = x + w * .64, y + h - .5
        cat = f"M{cx - 4:.1f},{cy:.1f} q-.6,-7 3.4,-7.4 l-.4,-3.2 l2.2,1.9 l2.4,-1.6 l-.2,3.4 q2.2,2.4 1.4,6.9"
        o += [P(cat + "Z", CREAM), pen(cat, 1.0 * s)]
    return "".join(o)


def door(x, y, w, h, col, fanlight=True, step=True, s=1.0):
    """A panelled front door with a fanlight over it and a step below."""
    r = _rnd(x, y, w, h)
    o, fine, out = [], "", ""
    if fanlight:
        fh = h * .19
        fq = quad(x, y - fh - 1, w, fh)
        o.append(wash(fq, PANE, r, .5 * s, .4 * s))
        out += edges(fq, r, over=1.0 * s)
        for tx in (.12, .5, .88):
            fine += stroke((x + w / 2, y - 1), (x + w * tx, y - fh - 1), r, over=0, jit=.3)
    q = quad(x, y, w, h)
    o.append(wash(q, col, r, .9 * s, .6 * s))
    out += edges(q, r, over=1.4 * s)
    pw, g = w * .3, w * .13
    for px in (x + g, x + w - g - pw):
        fine += edges(quad(px, y + h * .1, pw, h * .3), r, over=.5, jit=.3) + edges(quad(px, y + h * .52, pw, h * .34), r, over=.5, jit=.3)
    fine += stroke((x + w * .32, y + h * .455), (x + w * .68, y + h * .455), r, over=0)
    o += [pen(fine, .9 * s, PEN, .7), pen(out, 1.6 * s), C(x + w * .84, y + h * .5, max(1.1, w * .065), GLOW),
          C(x + w * .84, y + h * .5, max(.5, w * .028), PEN)]
    if step:
        sq = quad(x - 4 * s, y + h - .5, w + 8 * s, 4 * s)
        o += [wash(sq, SHADE, r, .5, .4), pen(edges(sq, r, over=1), 1.2 * s)]
    return "".join(o)


def chimney(x, y, w, h, pots=2, s=1.0):
    """A stone stack with a cap and clay pots. x, y is the top-left of the stack."""
    r = _rnd(x, y, w, h)
    q = quad(x, y, w, h)
    o = [wash(q, STONE_D, r, .7 * s, .5 * s)]
    out = (stroke(q[0], q[3], r, over=1) + stroke(q[1], q[2], r, over=1) + stroke((x - 2 * s, y), (x + w + 2 * s, y), r, over=.8)
           + stroke((x - 1.6 * s, y + 2.8 * s), (x + w + 1.6 * s, y + 2.8 * s), r, over=.8))
    fine = hatch(x + w * .55, y + 4 * s, w * .42, h - 5 * s, r, gap=2.6 * s, slant=.5)
    pw = min(6 * s, (w - 3 * s) / pots)
    for i in range(pots):
        px = x + 1.5 * s + i * (w - 3 * s - pw) / max(1, pots - 1) if pots > 1 else x + (w - pw) / 2
        pq = [(px, y - .5), (px + .8 * s, y - pw * 1.7), (px + pw - .8 * s, y - pw * 1.7), (px + pw, y - .5)]
        o.append(wash(pq, EMBER, r, .4 * s, .3 * s))
        out += edges(pq, r, closed=False, over=.6)
    return "".join(o) + pen(fine, .8 * s, PEN, .55) + pen(out, 1.4 * s)


def person(x, base, h, col, skin=0, hair=None, arm=0):
    """A figure in a coat. arm: 0 by the side, 1 raised in a wave, -1 holding a hand out low."""
    r = _rnd(x, base, h)
    hair = hair or (INK, "#7A4A32", "#3B2A20")[skin % 3]
    hr = h * .1
    hy = base - h + hr * 1.05
    sh, hem = hy + hr * 1.3, base - h * .3
    sw, hw = h * .135, h * .185
    lw, aw = max(1.0, min(1.8, h * .032)), max(1.8, h * .075)
    o = [pen(stroke((x - h * .065, hem - 1), (x - h * .075, base - 1), r, over=0) + stroke((x + h * .055, hem - 1), (x + h * .065, base - 1), r, over=0)
             + f"M{x - h * .075:.1f},{base - .5:.1f} h{-h * .06:.1f} M{x + h * .065:.1f},{base - .5:.1f} h{h * .065:.1f} ", max(1.6, h * .06), INK)]
    coat = [(x - sw, sh + h * .035), (x - sw * .45, sh), (x + sw * .45, sh), (x + sw, sh + h * .035), (x + hw, hem), (x - hw, hem)]
    lsh, rsh = (x - sw * .92, sh + h * .06), (x + sw * .92, sh + h * .06)
    right = {1: (x + sw + h * .13, sh - h * .12), -1: (x + sw + h * .12, sh + h * .22)}.get(arm, (x + sw + h * .035, sh + h * .3))
    arms = ((lsh, (x - sw - h * .035, sh + h * .3)), (rsh, right))
    for a, b in arms:
        o += [L(stroke(a, b, r, over=0, bow=.05, jit=0), col, aw), C(b[0], b[1], aw * .55, SKIN[skin])]
    o.append(wash(coat, col, r, .5, max(.3, h * .01)))
    line = edges(coat, r, over=.6) + stroke((x + r.uniform(-.01, .02) * h, sh + h * .03), (x + h * .01, hem), r, over=0)
    for a, b in arms:        # the outer line of each sleeve
        k = (-1 if b[0] < x else 1) * aw * .5
        line += stroke((a[0] + k, a[1]), (b[0] + k, b[1]), r, over=0, bow=.05)
    o.append(pen(line, lw))
    o += [blob(x, hy, hr, hr * 1.08, SKIN[skin], 8, .04),
          P(f"M{x - hr * 1.08:.1f},{hy + hr * .15:.1f} A{hr * 1.08:.1f},{hr * 1.12:.1f} 0 0 1 {x + hr * 1.08:.1f},{hy + hr * .15:.1f} "
            f"Q{x + hr * .3:.1f},{hy - hr * .55:.1f} {x - hr * .5:.1f},{hy - hr * .2:.1f} Q{x - hr * .9:.1f},{hy - hr * .1:.1f} {x - hr * 1.08:.1f},{hy + hr * .15:.1f}Z", hair),
          pen(loop(x, hy, hr * 1.04, hr * 1.12, r), lw)]
    if h >= 44:              # big enough to have a face
        o.append(C(x - hr * .34, hy + hr * .24, hr * .09, PEN) + C(x + hr * .38, hy + hr * .24, hr * .09, PEN)
                 + pen(f"M{x - hr * .26:.1f},{hy + hr * .56:.1f} q{hr * .3:.1f},{hr * .22:.1f} {hr * .6:.1f},0", lw * .8))
    return "".join(o)


# --------------------------------------------------------------------------- mark

def mark():
    """The logo: the hillside terrace beside the name, on one line. The artwork is src/logo.svg,
    one colour, and here it takes the colour of the text around it."""
    art = (Path(__file__).parent / "src" / "logo.svg").read_text(encoding="utf-8")
    box = re.search(r'viewBox="([^"]+)"', art).group(1)
    body = art[art.index(">", art.index("<svg")) + 1:art.rindex("</svg>")]
    body = re.sub(r"<title>.*?</title>", "", body, flags=re.S)
    body = re.sub(r'\sid="[^"]*"', "", body)          # it is on the page twice, so no ids
    return svg(box, [" ".join(body.split())], cls="logo", extra=' fill="currentColor"')


# --------------------------------------------------------------------------- hero

def _terrace_house(xl, slope, i, end=False):
    w = 74
    xr = xl + w
    r = _rnd(xl, i, w)
    base_r, base_l = slope(xr), slope(xl)
    eaves = base_r - 100
    stone = (STONE, "#F6E7C6", "#E9D3A6")[i % 3]
    dcol = (DOOR, MID, DOOR, GREEN, DOOR, "#E69B72")[i % 6]
    lit = ((1, 0, 1), (0, 1, 1), (1, 1, 0), (0, 0, 1), (1, 0, 0), (1, 1, 1))[i % 6]
    extra = ("box", None, "cat", None, "box", None, None, "box", None)[i % 9]
    lean = r.uniform(-.9, .9)
    wall = [(xl + lean, eaves), (xr + lean, eaves), (xr, base_r + 6), (xl, base_l + 6)]
    roof = [(xl - 2 + lean, eaves + 1), (xl + 2 + lean, eaves - 30), (xr + lean, eaves - 30), (xr + 3 + lean, eaves + 1)]
    # stacks stand on the ridge, wholly on this house's roof; the last house has one at each end
    o = [chimney(xl + 8, eaves - 55, 16, 31)] + ([chimney(xr - 25, eaves - 55, 16, 31)] if end else [])
    o += [wash(wall, stone, r, 1.1, .8), wash(roof, ROOF, r, 1.0, .7),
         pen(slates(xl, eaves - 29, w, 29, 5, r) + hatch(xl + 1, eaves + 4.5, w - 2, 5, r, gap=3.4, slant=.7), .9, PEN, .6),
         pen(bricks(xl + 5, eaves + 14, w - 10, base_r - eaves - 24, 7, r), 1, BRICK, .9)]
    out = (stroke(roof[1], roof[2], r) + stroke(roof[0], roof[1], r, over=.6) + stroke(roof[3], roof[2], r, over=.6)
           + stroke((xl - 3, eaves + 1), (xr + 3, eaves + 1), r, over=1) + stroke((xl - 2, eaves + 3.8), (xr + 3, eaves + 3.8), r, over=.6)
           + stroke(wall[0], wall[3], r, over=0) + stroke(wall[1], wall[2], r, over=0)
           + stroke((xr - 4, eaves + 4), (xr - 4.5, base_r), r, over=0))
    o.append(pen(out, 1.7))
    j = lambda: r.uniform(-1.2, 1.2)
    o += [window(xl + 10 + j(), eaves + 15 + j(), 19, 26, lit[0]),
          window(xr - 32 + j(), eaves + 15 + j(), 19, 26, lit[1], extra="cat" if extra == "cat" else None),
          window(xl + 9 + j(), eaves + 58 + j(), 22, 28, lit[2], extra="box" if extra == "box" else None),
          door(xr - 32, base_r - 37, 19, 44, dcol)]
    if i % 3 == 1:      # a pot plant by the door
        px, py = xr - 43, base_r - 3
        o += [wash([(px, py), (px + 7, py), (px + 6, py + 8), (px + 1, py + 8)], EMBER, r, .3, .3), blob(px + 3.5, py - 5, 6, 6, GREEN, 7, .2),
              pen(scallop(px + 3.5, py - 5, 6, 6, r, n=6) + edges([(px, py), (px + 1, py + 8), (px + 6, py + 8), (px + 7, py)], r, closed=False, over=.3), 1)]
    return "".join(o)


def _mill(x, y):
    """A Stroud cloth mill: four storeys of stone, a slate roof, a stair tower and a stack."""
    stone, dark, slate = "#D9C7A6", "#B59F7C", "#6E9C8E"
    w, h = 236, 84
    r = _rnd(x, y, w)
    arch = lambda ax, ay, aw, ah: f"M{ax:.1f},{ay + ah:.1f} v{-ah * .75:.1f} q{aw / 2:.1f},{-ah * .32:.1f} {aw:.1f},0 v{ah * .75:.1f}"
    # the stack, banded, with a flared cap
    sx = x + w + 26
    stack = [(sx, y + h + 4), (sx + 5, y - 96), (sx + 17, y - 96), (sx + 22, y + h + 4)]
    cap = quad(sx + 3, y - 102, 16, 6)
    o = [wash(stack, "#D2B49A", r, .8, .5), wash(cap, dark, r, .4, .3),
         pen(hatch(sx + 12.5, y - 92, 7, h + 92, r, gap=5, slant=.35), .9, PEN_MID, .55),
         pen(stroke(stack[0], stack[1], r) + stroke(stack[3], stack[2], r) + edges(cap, r, over=.8)
             + "".join(stroke((sx + a, y + k), (sx + 22 - a, y + k), r, over=0) for a, k in ((4.4, -70), (3.6, -40), (2.5, -8))), 1.4, PEN_MID)]
    # roof and walls
    roof = [(x - 5, y + 1), (x + 7, y - 20), (x + w - 7, y - 20), (x + w + 5, y + 1)]
    wall = quad(x, y, w, h + 4)
    fine = (slates(x - 3, y - 19, w + 6, 19, 3, r, inset=11) + hatch(x + 1, y + 2, w - 2, 4.5, r, gap=4, slant=.7)
            + "".join(stroke((x + 2, y + k), (x + w - 2, y + k), r, over=0, bow=.004) for k in (23, 44, 65)))
    o += [wash(roof, slate, r, .8, .6), wash(wall, stone, r, 1, .7), pen(fine, .9, PEN_MID, .65)]
    lit, unlit, lines = "", "", ""
    for row in range(4):
        for col in range(13):
            wx, wy = x + 9 + col * 17.2 + r.uniform(-.5, .5), y + 7.5 + row * 21 + r.uniform(-.5, .5)
            if 97 < wx - x < 135:
                continue
            a = arch(wx, wy, 6.8, 12)
            if (row * 5 + col * 3) % 4:
                lit += a + "Z "
            else:
                unlit += a + "Z "
            lines += a + f" M{wx - .9:.1f},{wy + 12.6:.1f} h8.6 "
    o += [P(lit, GLOW), P(unlit, "#8FB3A7"), pen(lines, .9, PEN_MID),
          pen(edges(roof, r, closed=False) + stroke((x - 6, y + 1), (x + w + 6, y + 1), r, over=1)
              + stroke(wall[0], wall[3], r, over=0) + stroke(wall[1], wall[2], r, over=0), 1.5, PEN_MID)]
    # the stair tower, with its clock
    tx = x + 100
    tq, tcap = quad(tx, y - 28, 36, h + 32), [(tx - 3, y - 28), (tx + 18, y - 52), (tx + 39, y - 28)]
    lights = [arch(tx + 14.2, y + 9 + k * 21, 7.6, 12) for k in range(3)]
    entry = arch(tx + 12, y + h - 14, 12, 18)
    o += [wash(tcap, slate, r, .7, .5), wash(tq, "#E2D0AF", r, .8, .6), blob(tx + 18, y - 10, 7.4, 7.4, "#FFFDF6", 8, .03),
          P(entry + "Z", "#7A5A40"), P("".join(a + "Z " for a in lights), GLOW),
          pen(edges(tcap, r, closed=False) + stroke((tx - 4, y - 28), (tx + 40, y - 28), r, over=1) + stroke(tq[0], tq[3], r, over=0)
              + stroke(tq[1], tq[2], r, over=0) + loop(tx + 18, y - 10, 7.6, 7.6, r)
              + f"M{tx + 18},{y - 10} v-4.6 M{tx + 18},{y - 10} l3.4,2 M{tx + 18},{y - 52} v-9 " + entry + " " + " ".join(lights), 1.3, PEN_MID),
          C(tx + 18, y - 62, 2, SUN)]
    return "".join(o)


def _viaduct(x, y, n, far):
    """A railway viaduct across the valley, a long way off, with a short train on it."""
    span, r = 31, _rnd(x, y, n)
    holes = "".join(f"M{x + k * span + 4},{y + 44} v-24 q{(span - 8) / 2:.1f},-17 {span - 8},0 v24Z " for k in range(n))
    o = [f'<path d="M{x},{y} h{span * n} v44 h{-span * n}Z {holes}" fill="{far}" fill-rule="evenodd"/>']
    d = stroke((x, y), (x + span * n, y), r, bow=.003) + stroke((x, y + 8.5), (x + span * n, y + 8.5), r, bow=.003)
    for k in range(n):
        ax = x + k * span + 4 + r.uniform(-.5, .5)
        d += f"M{ax:.1f},{y + 44} v-24 q{(span - 8) / 2:.1f},{-17 + r.uniform(-1, 1):.1f} {span - 8},0 v24 "
    tx = x + span * 1.3
    for k, c in enumerate((DOOR, "#E6DDC2", "#E6DDC2")):
        q = quad(tx + k * 25, y - 9.5, 23, 9)
        o.append(wash(q, c, r, .4, .3))
        d += edges(q, r, over=.6) + stroke((tx + k * 25 + 3, y - 6), (tx + k * 25 + 20, y - 6), r, over=0)
    return "".join(o) + pen(d, 1.1, PEN_FAR)


def _sheep(x, y, s=1.0, flip=1):
    r = _rnd(x, y, s)
    return (pen(f"M{x - 3 * s:.1f},{y + 3 * s:.1f} v{4 * s:.1f} M{x + 3 * s:.1f},{y + 3 * s:.1f} v{4 * s:.1f}", 1.3 * s, PEN)
            + blob(x, y, 7 * s, 4.6 * s, CREAM, 8, .12) + blob(x + 6.6 * s * flip, y - 1.6 * s, 2.6 * s, 2.3 * s, INK, 6, .1)
            + pen(scallop(x, y, 7 * s, 4.6 * s, r, n=8, puff=.22), 1.0 * s, PEN))


def _bicycle(bx, by):
    r = _rnd(bx, by)
    d = (loop(bx - 9, by - 7, 6.5, 6.5, r) + loop(bx + 9, by - 7, 6.5, 6.5, r)
         + f"M{bx - 9},{by - 7} l6,-9 h9 l3,9 M{bx - 3},{by - 16} l5,9 h-11 M{bx + 6},{by - 16} l-1.5,-3.5 h4 M{bx - 4},{by - 18} h4 ")
    return f'<g transform="rotate(-18 {bx:.1f} {by:.1f})">{pen(d, 1.4)}</g>'


def hero():
    """Morning over a Stroud valley: a terrace climbing the hill, a mill and the canal below."""
    sx, sy = 1180, 470
    r = _rnd(16, 9, 0)
    o = [C(sx, sy, rr, col) for rr, col in ((900, "#DCEEE6"), (680, "#E6F1E3"), (480, "#F0F3DE"), (320, "#FAEFD4"))]
    o += [C(sx, sy, 190, EMBER), C(sx + 3, sy - 2, 138, SUN), C(sx - 2, sy + 3, 92, GLOW),
          pen(loop(sx, sy, 193, 193, r, amp=.008), 2, RUST, .75)]
    rays = ""
    for k in range(28):
        a = math.pi * (0.94 + k * 0.047) + r.uniform(-.012, .012)
        r0, r1 = 204 + r.uniform(0, 12), 228 + r.uniform(0, 30)
        rays += stroke((sx + math.cos(a) * r0, sy + math.sin(a) * r0), (sx + math.cos(a) * r1, sy + math.sin(a) * r1), r, over=0, bow=.04)
    o.append(pen(rays, 2, RUST, .6))
    o.append(pen("M905,360 q8,-10 16,0 q8,-10 16,0 M965,318 q7,-9 14,0 q7,-9 14,0 M880,300 q6,-8 12,0 q6,-8 12,0", 2.6, BIRD))

    # ---- the far side of the valley: woods on the tops, fields, a church, two terraces
    far, far_l = "#A9CDBC", "#BBD9CA"
    ridge = "M0,712 C180,650 360,640 560,688 S900,640 1100,668 S1420,596 1600,640"
    o += [P(ridge + " V900 H0Z", far), pen(ridge, 1.5, PEN_FAR)]
    for x, y, rr in ((262, 668, 13), (360, 668, 12), (282, 661, 17), (336, 660, 16), (308, 657, 20),
                     (846, 668, 10), (882, 666, 10), (862, 662, 13),
                     (984, 664, 11), (1054, 666, 12), (1004, 659, 15), (1028, 659, 17)):
        o += [blob(x, y, rr, rr * .82, "#7FB596", 8, .16), blob(x - rr * .28, y - rr * .3, rr * .46, rr * .36, "#A3D0B2", 6, .2),
              pen(scallop(x, y, rr, rr * .82, _rnd(x, y), n=5, a0=math.pi * .95, sweep=math.pi * 1.1), 1.1, PEN_FAR)]
    o.append(pen("M120,702 C230,676 330,676 430,700 M470,694 C540,712 640,700 700,676 M560,740 C660,700 800,690 930,700 "
                 "M40,742 C120,722 200,716 300,724", 1.3, PEN_FAR, .9))
    o.append(strokes(40, 690, 1000, 70, 46, far_l, 1.6, .9, -.08, (10, 22)))
    # the church
    cx, cy = 918, 648
    rc = _rnd(cx, cy)
    nave, nroof = quad(cx, cy - 2, 32, 18), [(cx - 2, cy - 1), (cx + 16, cy - 15), (cx + 34, cy - 1)]
    tower, spire = quad(cx + 30, cy - 20, 14, 38), [(cx + 28, cy - 19), (cx + 37, cy - 58), (cx + 46, cy - 19)]
    o += [wash(nave, "#E6DDC2", rc, .6, .5), wash(nroof, "#7FA99B", rc, .6, .5), wash(tower, "#EFE6CC", rc, .6, .5), wash(spire, "#7FA99B", rc, .6, .5),
          pen(edges(nave, rc, over=1) + edges(nroof, rc, closed=False, over=1) + edges(tower, rc, over=1) + edges(spire, rc, closed=False, over=1)
              + f"M{cx + 37},{cy - 58} v-8 M{cx + 34},{cy - 62} h6 M{cx + 34.5},{cy - 2} v-6 q2.5,-3 5,0 v6 "
              + f"M{cx + 6},{cy + 11} v-6 q2,-2.5 4,0 v6 M{cx + 17},{cy + 11} v-6 q2,-2.5 4,0 v6 ", 1.2, PEN_MID)]
    # two terraces across the valley
    for x0, y0, n, dy in ((70, 706, 8, -2.6), (360, 664, 8, 2.6)):
        rt, d = _rnd(x0, y0), ""
        x1, y1 = x0 + n * 19, y0 + (n - 1) * dy
        o += [wash([(x0 - 1, y0), (x0 + 1, y0 - 7), (x1 - 1, y1 - 7), (x1 + 1, y1)], "#7FA99B", rt, .5, .4),
              wash([(x0, y0), (x1, y1), (x1, y1 + 18), (x0, y0 + 18)], "#E6DDC2", rt, .5, .4)]
        for k in range(n):
            x, y = x0 + k * 19, y0 + k * dy
            o.append(R(x + 4, y - 12, 4.5, 6, "#D2B983"))
            if k % 3 != 1:
                o.append(R(x + 3.5, y + 4, 4.5, 6, GLOW))
            o.append(R(x + 11.5, y + 9, 4, 9, (DOOR, MID, "#5F8F80")[k % 3]))
            d += (stroke((x, y - 6), (x, y + 18), rt, over=.5) + stroke((x - 1, y), (x + 20, y), rt, over=.5) + stroke((x + 1, y - 7), (x + 18, y - 7), rt, over=.5)
                  + edges(quad(x + 4, y - 12, 4.5, 5), rt, closed=False, over=.3) + edges(quad(x + 3.5, y + 4, 4.5, 6), rt, over=.3)
                  + edges(quad(x + 11.5, y + 9, 4, 9), rt, closed=False, over=.3))
        o.append(pen(d + stroke((x1, y1 - 6), (x1, y1 + 18), rt, over=.5), .9, PEN_FAR))
    o.append(_viaduct(96, 722, 9, "#C9BFA4"))

    # ---- the valley floor: fields and hedges, sheep, the canal, the mill
    floor = "M0,776 C200,724 420,764 640,750 S1000,800 1240,836"
    o += [P(floor + " V900 H0Z", "#6DAE8C"), pen(floor, 1.5, PEN_MID, .85),
          P("M0,790 C150,756 300,766 430,784 L300,900 H0Z", "#7BB896", ' opacity=".8"')]
    hedge = "#3F8A62"
    o.append(L("M0,806 C120,780 280,780 432,786 M432,786 C400,820 360,850 320,880 M150,778 C170,810 176,850 170,880", hedge, 5, ' opacity=".9"'))
    for x, y in ((60, 794), (122, 786), (216, 783), (300, 784), (384, 787), (418, 806), (386, 838), (160, 812), (172, 850)):
        o += [blob(x, y, 9, 6.5, hedge, 7, .2), pen(scallop(x, y, 9, 6.5, _rnd(x, y), n=5, a0=math.pi * .9, sweep=math.pi * 1.2), 1.1, PEN_MID)]
    o.append(strokes(20, 800, 420, 70, 40, "#4F9272", 1.5, .9, -.12, (8, 18)))
    for x, y, s, f in ((66, 812, .9, 1), (100, 822, .8, -1), (232, 806, .9, 1), (262, 818, .75, 1), (318, 806, .7, -1)):
        o.append(_sheep(x, y, s, f))
    # the canal, a footbridge and a narrowboat
    o += [P("M380,822 C520,802 720,802 912,826 L912,840 C720,816 520,816 388,836Z", "#BFE3DF"),
          pen("M452,818 h22 M560,812 h30 M770,817 h26 M700,811 h14", 1.2, "#FFFFFF", .85),
          pen("M380,822 C520,802 720,802 912,826 M388,836 C520,816 720,816 912,840", 1.3, PEN_MID)]
    rb = _rnd(596, 805)
    hull, cabin = [(593, 805), (661, 805), (656, 814.5), (599, 814.5)], quad(606, 797.5, 40, 8)
    o += [wash(hull, DOOR, rb, .5, .4), wash(cabin, CREAM, rb, .4, .3),
          pen(edges(hull, rb, over=1) + edges(cabin, rb, closed=False, over=.8) + "".join(edges(quad(610 + k * 10, 800, 5, 3.6), rb, over=.3) for k in range(3))
              + stroke((649.5, 797), (649.5, 791.5), rb, over=0), 1.2)]
    o += [P("M470,824 q26,-24 52,-5 v7 q-26,-17 -52,5Z", "#D4BF9C"),
          pen("M470,818 q26,-24 52,-5 M470,824 q26,-22 52,-4 M476,819 v-7 M487,811 v-7 M498,807 v-7 M509,808 v-7 M519,812 v-7 M474,811 q24,-20 47,-5", 1.2, PEN_MID)]
    o.append(_mill(548, 706))
    for x, base, h in ((176, 792, 54), (212, 798, 38), (40, 792, 46), (496, 806, 50), (524, 812, 34), (880, 826, 54)):
        o.append(tree(x, base, h))
    # smoke from one chimney
    smoke = "q-12,-14 2,-26 q16,-12 4,-28 q-9,-13 6,-24"
    o += [L("M1087,632 " + smoke, "#FFFFFF", 9, ' opacity=".55"'), pen("M1091,630 " + smoke, 1.1, PEN_FAR, .9)]

    # ---- the terrace, stepping up the hill
    slope = lambda x: 868 - (x - 900) * 0.326
    for i in range(9):
        o.append(_terrace_house(915 + i * 74, slope, i, end=i == 8))

    # ---- the hill the street stands on, its pavement and kerb, gardens below
    o += [P("M520,900 C700,900 830,894 900,868 L1600,640 V900Z", GREEN), P("M900,868 L1600,640 V653 L900,882Z", STONE_D),
          pen(wline([(898, 868.6), (1602, 639.4)], r, .5, 60), 1.7), pen(wline([(898, 882), (1602, 652.6)], r, .6, 60), 1.3),
          pen("".join(f"M{x + r.uniform(-3, 3):.1f},{slope(x) + 1.5:.1f} l{r.uniform(.8, 2.4):.1f},11 " for x in range(930, 1600, 37)), 1, PEN, .5)]
    # neighbours on the pavement, and a bicycle against a wall
    o += [person(998, slope(998) + 8, 35, DOOR, 0, arm=1), person(980, slope(980) + 8, 24, SUN, 1),
          person(1376, slope(1376) + 8, 35, MID, 2, arm=-1), person(1397, slope(1397) + 8, 34, "#E69B72", 1, hair="#D9D2C4"),
          _bicycle(1150, slope(1150) + 6)]
    o.append(L("M1040,900 C1200,866 1420,800 1600,716 M1250,900 C1380,872 1500,838 1600,792", "#499357", 4))
    o.append(strokes(960, 800, 620, 96, 60, "#245239", 1.4, .7, -.34, (8, 18)))
    # a washing line in the garden
    lx, ly = 1296, 806
    rw = _rnd(lx, ly)
    o += [tube((lx, ly + 44), (lx, ly - 2), 3.4, "#8A6A4A", rw, 1.1, closed=False), tube((lx + 118, ly + 4), (lx + 118, ly - 40), 3.4, "#8A6A4A", rw, 1.1, closed=False),
          pen(f"M{lx},{ly} Q{lx + 60},{ly - 8} {lx + 118},{ly - 38}", 1.2)]
    for k, (c, wd, hg) in enumerate(((CREAM, 15, 19), (DOOR, 12, 15), (SUN, 17, 13), (CREAM, 10, 17), ("#7BBABB", 14, 16))):
        px = lx + 10 + k * 21
        py = ly - 1.5 - (k * 21 + 10) * .28 - (0 if k < 2 else (k - 1) * 1.6)
        q = [(px, py), (px + wd, py), (px + wd * rw.uniform(.9, 1.12), py + hg), (px - wd * rw.uniform(-.06, .12), py + hg)]
        o.append(f'<g transform="rotate(-16 {px:.1f} {py:.1f})">{wash(q, c, rw, .5, .5)}{pen(edges(q, rw, over=.8), 1.1)}</g>')
    for x, base, h in ((1206, 872, 62), (1250, 878, 42), (1476, 800, 70), (1520, 808, 46), (1008, 906, 48)):
        o.append(tree(x, base, h, GREEN_D, "#2F6C3F", "#499357"))
    # ---- the near bank: long grass and flowers
    bank = "M0,866 C300,836 620,888 900,890 S1340,880 1600,820"
    o += [P(bank + " V900 H0Z", GREEN_D), pen(bank, 1.6, PEN, .8)]
    pts = []
    for _ in range(46):
        x = r.uniform(0, 1600)
        y = 866 + 22 * math.sin(x / 190) + r.uniform(4, 30)
        if x > 900:
            y = 890 - (x - 900) * .1 + r.uniform(2, 14)
        pts.append((x, min(898, y + 10), r.uniform(.9, 1.5)))
    o.append(tufts(pts, "#3F8A52"))
    for _ in range(26):
        x, y = r.uniform(0, 900), 874 + r.uniform(0, 12)
        o.append(pen(f"M{x:.1f},{y:.1f} q{r.uniform(-2, 2):.1f},5 {r.uniform(-1, 1):.1f},10", 1.1, "#3F8A52")
                 + C(x, y, r.uniform(1.8, 2.8), (CREAM, SUN, CREAM, EMBER)[int(r.random() * 4)]))
    return svg("0 0 1600 900", o, extra=' preserveAspectRatio="xMaxYMax slice"')


# --------------------------------------------------------------------------- one house, six frames

def _big_house(lit=False, door_col=DOOR, x=150, stone=STONE, stack=122):
    """stack: how far along the house the chimney stands; keep it on the ridge (20 to 136)."""
    w, eaves, base = 180, 118, 240
    r = _rnd(x, eaves, w)
    roof = [(x - 13, eaves + 3), (x + 20, eaves - 62), (x + w - 20, eaves - 62), (x + w + 13, eaves + 3)]
    wall = quad(x, eaves, w, base - eaves, r.uniform(-1, 1))
    o = [chimney(x + stack, eaves - 77, 24, 43, s=1.4), wash(roof, ROOF, r, 1.6, 1.2), wash(wall, stone, r, 1.6, 1.2),
         pen(slates(x - 10, eaves - 60, w + 20, 61, 6, r, inset=31) + hatch(x + 2, eaves + 8, w - 4, 8, r, gap=5, slant=.7), 1.1, PEN, .6),
         pen(bricks(x + 8, eaves + 22, w - 16, base - eaves - 36, 12, r, 1.5), 1.2, BRICK, .9)]
    out = (edges(roof, r, closed=False, over=2) + stroke((x - 15, eaves + 3), (x + w + 15, eaves + 3), r, over=1.5)
           + stroke((x - 12, eaves + 7), (x + w + 12, eaves + 7), r, over=1) + stroke(wall[0], wall[3], r, over=0) + stroke(wall[1], wall[2], r, over=0)
           + stroke((x + w - 7, eaves + 8), (x + w - 7.5, base - 2), r, over=0) + stroke((x + w - 10.5, eaves + 8), (x + w - 11, base - 2), r, over=0))
    o.append(pen(out, 2.1))
    o += [window(x + 22, eaves + 23, 38, 34, lit, s=1.35), window(x + w - 60, eaves + 22, 38, 34, lit, s=1.35),
          window(x + 21, eaves + 78, 38, 36, lit, extra="box", s=1.35), window(x + w - 60, eaves + 79, 38, 36, lit, s=1.35),
          door(x + w / 2 - 17, base - 58, 34, 58, door_col, s=1.35)]
    return "".join(o)


def _ground():
    r = _rnd(4, 8, 0)
    pts = [(r.uniform(4, 476), r.uniform(260, 296), r.uniform(.9, 1.4)) for _ in range(16)]
    slab = "".join(f"M{x + r.uniform(-3, 3):.1f},237.5 l{r.uniform(.6, 2):.1f},8.5 " for x in range(22, 480, 38))
    return (R(0, 236, 480, 64, GREEN) + R(0, 236, 480, 10.5, STONE_D)
            + pen(wline([(-3, 236), (483, 236)], r, .7) + wline([(-3, 246.5), (483, 246.5)], r, .7), 1.6)
            + pen(slab, 1, PEN, .5) + tufts(pts, GREEN_D, 1.6))


def _backdrop(sky=SKY, sun=True):
    r = _rnd(48, 30, 1)
    o = [R(0, 0, 480, 300, sky)]
    if sun:
        rays = ""
        for k in range(14):
            a = 2 * math.pi * k / 14 + r.uniform(-.06, .06)
            e = r.uniform(50, 56)
            rays += stroke((410 + math.cos(a) * 44, 62 + math.sin(a) * 44), (410 + math.cos(a) * e, 62 + math.sin(a) * e), r, over=0)
        o += [blob(410, 62, 39, 39, GLOW, 10, .03), blob(411, 61, 26, 26, SUN, 9, .04), pen(loop(410, 62, 27, 27, r) + rays, 1.4, RUST, .8)]
    o += [cloud(100, 60, 34), cloud(296, 40, 24)]
    hill = "M0,214 C90,178 170,198 260,206 S420,168 480,190"
    o += [P(hill + " V300 H0Z", GREEN_L), pen(hill, 1.5, PEN_MID, .9), pen("M30,214 C90,196 150,204 214,212 M300,204 C360,188 420,184 470,196", 1.2, PEN_MID, .6)]
    for x, y, rr in ((52, 206, 9), (86, 207, 8), (68, 202, 11), (392, 186, 10), (430, 187, 9), (410, 182, 12)):
        o += [blob(x, y, rr, rr * .85, "#7FC08A", 7, .16), pen(scallop(x, y, rr, rr * .85, _rnd(x, y), n=5, a0=math.pi * .95, sweep=math.pi * 1.1), 1.1, PEN_MID)]
    o += [tree(36, 240, 70), bush(128, 240, 34), bush(352, 240, 30)]
    return o


def _tick(x, y, rad=14, fill=GREEN):
    r = _rnd(x, y, rad)
    return (blob(x, y, rad, rad, fill, 9, .04) + pen(loop(x, y, rad * 1.03, rad * 1.03, r), 1.5)
            + pen(stroke((x - rad * .43, y), (x - rad * .1, y + rad * .34), r, over=0) + stroke((x - rad * .1, y + rad * .34), (x + rad * .48, y - rad * .32), r, over=.6), rad * .23, CREAM))


def _key(k, fill=SUN, lw=1.8):
    """A door key lying along the x axis, its bow at the origin."""
    r = _rnd(k, 17, 72)
    ro, ri = 17 * k, 8 * k
    pts = [(16.4 * k, 4.5 * k), (52 * k, 4.5 * k), (52 * k, 15 * k), (59 * k, 15 * k), (59 * k, 4.5 * k), (62 * k, 4.5 * k), (62 * k, 12 * k),
           (68.5 * k, 12 * k), (68.5 * k, 4.5 * k), (72 * k, 4.5 * k), (72 * k, -4.5 * k), (16.4 * k, -4.5 * k)]
    return (C(0, 0, (ro + ri) / 2, "none", f' stroke="{fill}" stroke-width="{ro - ri:.1f}"') + wash(quad(15 * k, -4.5 * k, 57 * k, 9 * k), fill, r, .3, .3)
            + wash(quad(52 * k, 4 * k, 7 * k, 11 * k), fill, r, .3, .3) + wash(quad(62 * k, 4 * k, 6.5 * k, 8 * k), fill, r, .3, .3)
            + pen(edges(pts, r, closed=False, over=.8) + loop(0, 0, ro, ro, r, amp=.02) + loop(0, 0, ri, ri, r, amp=.03), lw))


def _case(x, y, w, h, fill, r, lw=1.6):
    """A toolbox or a suitcase: a box with a handle."""
    return (pen(f"M{x + w * .26:.1f},{y + 1:.1f} v{-h * .34:.1f} h{w * .48:.1f} v{h * .34:.1f}", lw * 1.5) + box(x, y, w, h, fill, r, lw)
            + pen(stroke((x + 1, y + h * .34), (x + w - 1, y + h * .34), r, over=0), lw * .7, PEN, .7))


def scene(n):
    n = int(n)
    r = _rnd(n, 48, 30)
    if n == 1:
        o = _backdrop() + [_big_house(), _ground()]
        o.append(pop([tube((87.5, 240), (87.5, 152), 7, "#6B5238", r, 1.4, closed=False),
                      f'<g transform="rotate(-3 88 133)">{box(54, 110, 68, 46, CREAM, r, 1.8)}'
                      f'{T(88, 130, "FOR", 14, DOOR)}{T(88, 147, "SALE", 14, DOOR)}</g>'], 0.1))
        o.append(pop([f'<path d="{loop(240, 152, 136, 136, r, amp=.012, turns=1.0)}" fill="none" stroke="{SUN}" '
                      'stroke-width="9" stroke-linecap="round" stroke-dasharray="1 18"/>'], 0.5))
        label = "A house with a for-sale board, circled as it comes into the commons."
    elif n == 2:
        o = _backdrop() + [_big_house(), _ground()]
        rungs = "".join(stroke((104 + k * 7.6, 240 - k * 22), (124 + k * 7.6, 240 - k * 22), r, over=1.5) for k in range(1, 6))
        o.append(pop([pen(stroke((104, 240), (146, 118), r, over=2) + stroke((124, 240), (166, 118), r, over=2), 3.6), pen(rungs, 2.6),
                      person(134, 196, 46, MID, 2)], 0.1))
        o.append(pop([_case(356, 216, 46, 24, DOOR, r)], 0.3))
        o.append(pop([_tick(60, 70), _tick(60, 108), _tick(60, 146)], 0.6))
        label = "The house with a ladder against it, a toolbox and three safety checks ticked off."
    elif n == 3:
        o = _backdrop() + [_big_house(lit=True), _ground()]
        o.append(pop([_case(338, 214, 26, 24, MID, r), person(384, 240, 58, SUN, 0), person(416, 240, 36, DOOR, 0)], 0.15))
        o.append(pop([f'<g transform="translate(72 86) rotate(45)">{_key(.92)}</g>'], 0.55))
        label = "A parent and child arriving at the house with a suitcase. The windows are lit."
    elif n == 4:
        o = _backdrop() + [_big_house(lit=True), _ground()]
        o.append(pop([box(366, 126, 38, 110, "#7BBABB", r, 1.7, .6), T(385, 118, "100%", 13, INK)], 0.1))
        o.append(pop([box(416, 139.75, 38, 96.25, DOOR, r, 1.7, .6), T(435, 132, "85–90%", 13, INK)], 0.4))
        label = ("The house beside two bars: market rent at 100 per cent and the commons rent "
                 "at 85 to 90 per cent.")
    elif n == 5:
        o = _backdrop() + [_big_house(lit=True), _ground()]
        o.append(pop([person(384, 240, 60, GREEN, 2), pen("M372,183.5 q11,-7 23,-1.5 l5,2.5", 4.5, INK), _case(400, 212, 34, 20, DOOR, r)], 0.15))
        cal = [box(40, 60, 84, 78, CREAM, r, 1.8), wash(quad(41, 61, 82, 17), DOOR, r, .4, .4),
               pen(stroke((40, 78), (124, 78), r, over=0) + stroke((60, 54), (60, 66), r, over=0) + stroke((104, 54), (104, 66), r, over=0), 1.8)]
        cal += [_tick(cx, cy, 10) for cx, cy in ((64, 98), (100, 98), (64, 122), (100, 122))]
        o.append(pop(cal, 0.5))
        label = "A steward with a toolbox walking to the house, and a calendar showing four visits a year."
    else:
        hill = "M0,214 C90,178 170,198 260,206 S420,168 480,190"
        o = [R(0, 0, 480, 300, GLOW), blob(240, 128, 104, 104, SUN, 14, .02), pen(loop(240, 128, 106, 106, r, amp=.012), 1.6, RUST, .7),
             P(hill + " V300 H0Z", GREEN_L), pen(hill, 1.5, PEN_MID, .9)]
        o.append(pop([_big_house(True, MID, -36, "#F6E7C6")], 0.3))
        o.append(pop([_big_house(True, GREEN, 336, "#F6E7C6", stack=40)], 0.6))
        o += [_big_house(lit=True), _ground()]
        label = "The house years later, still lit and lived in, with more commons homes beside it."
    return svg("0 0 480 300", o, cls="scene", label=label)


# --------------------------------------------------------------------------- the four floors

def roof():
    r = _rnd(640, 132, 1)
    tri = [(4, 130), (320, 8), (636, 130)]
    return svg("0 0 640 132", [
        chimney(452, 22, 46, 82, s=2.2),
        wash(tri, ROOF, r, 1.2, 1.0),
        pen(slates(22, 14, 596, 113, 8, r, inset=292), 1.5, PEN, .5),
        pen(stroke(tri[0], tri[1], r, over=3, bow=.006) + stroke(tri[2], tri[1], r, over=3, bow=.006) + stroke((1, 129.5), (639, 129.5), r, over=0, bow=.002), 3),
        blob(320, 86, 15, 15, GLOW, 9, .03),
        pen(loop(320, 86, 16, 16, r) + stroke((320, 71), (320, 101), r, over=0) + stroke((305, 86), (335, 86), r, over=0), 2.2),
    ], cls="house-roof")


def room(n):
    """The small picture on each floor of the house. The top two floors are pale, so they are
    drawn in dark ink; the lower two are dark green, so their lines are cream."""
    n = int(n)
    r = _rnd(n, 150, 84)
    if n == 1:      # the attic window: the idea
        o = [blob(75, 42, 30, 30, CREAM, 12, .02), blob(75, 33, 10.5, 10.5, DOOR, 9, .04),
             P("M46.7,52 Q75,40 103.3,52 A30,30 0 0 1 46.7,52Z", GREEN), pen("M47,52 Q75,40 103,52", 1.6, ANCHOR),
             pen(stroke((75, 12), (75, 72), r, over=0) + stroke((45, 42), (105, 42), r, over=0), 2.2, ANCHOR),
             pen(loop(75, 42, 30.5, 30.5, r, amp=.02), 3.2, ANCHOR)]
    elif n == 2:    # the kitchen table: how it works
        shade, mug = [(61, 31), (66, 19), (84, 19), (89, 31)], quad(69, 39, 11, 11)
        o = [pen(stroke((75, 0), (75, 18), r, over=0), 2, ANCHOR), wash(shade, SUN, r, .4, .4), pen(edges(shade, r, over=.8), 1.8, ANCHOR),
             pen(stroke((23, 36), (24, 80), r, over=0) + stroke((23, 61), (40, 61), r, over=0) + stroke((38, 62), (39, 80), r, over=0)
                 + stroke((127, 36), (126, 80), r, over=0) + stroke((127, 61), (110, 61), r, over=0) + stroke((112, 62), (111, 80), r, over=0), 3, ANCHOR),
             pen(stroke((47, 54), (45, 80), r, over=0) + stroke((103, 54), (105, 80), r, over=0), 3, ANCHOR),
             pen(stroke((38, 52), (112, 52), r, over=1.5), 4.4, ANCHOR),
             wash(mug, CREAM, r, .3, .3), pen(edges(mug, r, over=.6) + "M80,42 q5,2.5 0,6 ", 1.6, ANCHOR),
             pen("M72,35 q-2,-3 0,-5 M77,35 q-2,-3 0,-5", 1.2, ANCHOR, .7)]
    elif n == 3:    # the desk and the ledger: the finance
        chart, book = quad(26, 10, 40, 28), "M50,58 V42 Q62,37 74,42 Q86,37 98,42 V58"
        o = [wash(chart, CREAM, r, .5, .4), wash(quad(33, 24, 6, 9), DOOR, r, .2, .2), wash(quad(43, 18, 6, 15), SUN, r, .2, .2),
             wash(quad(53, 21, 6, 12), MID, r, .2, .2), pen(edges(chart, r, over=1), 1.6, ANCHOR),
             P(book + "Z", CREAM), pen(book + " M74,42 V58", 1.6, ANCHOR), pen("M55,47 h14 M55,52 h12 M79,47 h14 M79,52 h11", 1.3, "#6F9A8D"),
             pen(stroke((38, 63), (37, 82), r, over=0) + stroke((113, 63), (114, 82), r, over=0), 3, CREAM),
             pen(stroke((28, 60.5), (124, 60.5), r, over=1.5), 4.4, CREAM)]
        for k in range(3):
            o.append(f'<ellipse cx="{112 + r.uniform(-.9, .9):.1f}" cy="{53.5 - k * 5}" rx="9" ry="3.6" fill="{SUN}" '
                     f'stroke="{ANCHOR}" stroke-width="1.4"/>')
    else:           # the boiler and the pipes: nuts and bolts
        boiler = quad(26, 14, 36, 58)
        o = [pen(wline([(60, 30), (98, 30), (98, 60), (136, 60)], r, .5, 14), 4.6, SUN),
             pen(wline([(60, 58), (80, 58), (80, 84)], r, .5, 14), 4.6, EMBER),
             wash(boiler, CREAM, r, .5, .5), pen(edges(boiler, r, over=1), 1.8, ANCHOR),
             blob(44, 32, 9, 9, SUN, 9, .04), pen(loop(44, 32, 9.3, 9.3, r) + "M44,32 l5,-5 ", 1.6, ANCHOR),
             pen(stroke((36, 52), (52, 52), r, over=0) + stroke((36, 60), (52, 60), r, over=0), 3, ANCHOR),
             blob(98, 30, 10, 10, ANCHOR, 9, .03),
             pen(loop(98, 30, 10, 10, r, amp=.03) + stroke((98, 21), (98, 39), r, over=0) + stroke((89, 30), (107, 30), r, over=0), 2.2, CREAM),
             P("M124,14 l9,5 v10 l-9,5 l-9,-5 v-10Z", CREAM), pen(loop(124, 24, 4, 4, r), 1.6, ANCHOR)]
    return svg("0 0 150 84", o, cls="room")


# --------------------------------------------------------------------------- spot illustrations

def _mini(x, base, s=1.0, lit=True, door_col=DOOR):
    """A small house: x is its centre, base its ground line."""
    w, h = 64 * s, 46 * s
    xl, top = x - w / 2, base - h
    r = _rnd(x, base, s)
    roof = [(xl - 7 * s, top + 2), (xl + 9 * s, top - 28 * s), (xl + w - 9 * s, top - 28 * s), (xl + w + 7 * s, top + 2)]
    wall = quad(xl, top, w, h, r.uniform(-.6, .6) * s)
    o = [chimney(x + w * .07, top - 35 * s, 11 * s, 24 * s, 1, s=s * .9), wash(roof, ROOF, r, 1.0 * s, .7 * s), wash(wall, STONE, r, 1.0 * s, .7 * s),
         pen(slates(xl - 5 * s, top - 27 * s, w + 10 * s, 28 * s, 3, r, inset=14 * s) + hatch(xl + 1, top + 3.5 * s, w - 2, 4 * s, r, gap=3.2 * s, slant=.7), .9 * s, PEN, .6),
         pen(edges(roof, r, closed=False, over=1.4 * s) + stroke((xl - 8 * s, top + 2), (xl + w + 8 * s, top + 2), r, over=1)
             + stroke(wall[0], wall[3], r, over=0) + stroke(wall[1], wall[2], r, over=0) + stroke((xl - 2 * s, base), (xl + w + 2 * s, base), r, over=1.5), 1.6 * s)]
    for wx in (xl + 8 * s, xl + w - 22 * s):
        o.append(window(wx, top + 9 * s, 14 * s, 14 * s, lit, s=s * .85))
    o.append(door(x - 7 * s, base - 25 * s, 14 * s, 25 * s, door_col, fanlight=False, step=False, s=s * .85))
    return "".join(o)


def _disc(fill):
    return blob(120, 100, 92, 92, fill, 14, .03)


def _turf(x, y, w, r, fill=GREEN):
    """A strip of grass for a small house to stand on."""
    return wash(quad(x, y, w, 8), fill, r, .8, .8) + pen(wline([(x - 2, y), (x + w + 2, y)], r, .6, 30), 1.5)


def _lines(x, y, w, n, r, gap=12, short=()):
    """Lines of writing on a page: a wavering pen line for each."""
    return "".join(wline([(x, y + k * gap), (x + (w * .72 if k in short else w), y + k * gap)], r, .7, 10) for k in range(n))


def spot(name):
    r = _rnd(len(name), ord(name[0]), 240)
    if name == "bought":
        o = [_disc(SUN), _turf(40, 150, 160, r), _mini(112, 152, 1.5), bush(184, 152, 26), _tick(176, 56, 26)]
    elif name == "held":
        o = [_disc(MID), _mini(120, 150, 1.35),
             f'<path d="{loop(120, 104, 78, 78, r, amp=.012, turns=1.0)}" fill="none" stroke="{CREAM}" stroke-width="9" stroke-dasharray="1 17" stroke-linecap="round"/>',
             _turf(60, 150, 120, r, GREEN_L)]
    elif name == "let":
        tag = [(150, 52), (196, 52), (210, 70), (196, 88), (150, 88)]
        o = [_disc(SOFT), _turf(40, 150, 160, r), _mini(104, 152, 1.45), bush(42, 152, 24),
             f'<g transform="rotate(14 178 70)">{wash(tag, CREAM, r, .8, .6)}{pen(edges(tag, r) + loop(197, 70, 4.5, 4.5, r), 1.7)}'
             f'{pen(stroke((170, 59), (170, 79), r, over=0) + stroke((162, 71), (170, 79), r, over=.5) + stroke((178, 71), (170, 79), r, over=.5), 4, DOOR)}</g>']
    elif name == "key":
        home = [(50, 170), (70, 152), (90, 170), (90, 192), (50, 192)]
        o = [_disc(MID), f'<g transform="translate(124 96) rotate(-38) translate(-46 0)">{_key(1.9, SUN, 2.1)}</g>',
             pen(stroke((84, 124), (70, 158), r, over=0), 1.6, CREAM),
             wash(home, CREAM, r, .6, .5), wash(quad(65, 176, 10, 16), DOOR, r, .3, .3), pen(edges(home, r) + edges(quad(65, 176, 10, 16), r, closed=False, over=.4), 1.6)]
    elif name == "gift":
        o = [_disc(GLOW), _mini(120, 92, 1.0), box(66, 114, 108, 56, CREAM, r, 1.9), box(58, 92, 124, 24, STONE, r, 1.9),
             wash(quad(111, 92, 18, 78), DOOR, r, .5, .5), wash(quad(58, 100, 124, 8), DOOR, r, .5, .5),
             pen(stroke((111, 92), (111, 170), r, over=0) + stroke((129, 92), (129, 170), r, over=0) + stroke((58, 100), (182, 100), r, over=0)
                 + stroke((58, 108), (182, 108), r, over=0), 1.4)]
    elif name == "press":
        page = (box(48, 34, 144, 136, CREAM, r, 1.9) + box(62, 48, 116, 15, ANCHOR, r, 1.4, .5) + box(62, 72, 52, 46, SUN, r, 1.4, .6) + _mini(88, 114, 0.5)
                + pen(_lines(124, 77, 54, 4, r, 12, (3,)) + _lines(62, 131, 116, 3, r, 12, (2,)), 1.8, "#6F9A8D"))
        o = [_disc(MID), f'<g transform="rotate(-7 120 100)">{page}</g>']
    elif name == "people":
        o = [_disc(CREAM), tube((44, 94), (121, 35), 9, ANCHOR, r, 1.5), tube((196, 94), (119, 35), 9, ANCHOR, r, 1.5),
             person(72, 168, 62, DOOR, 0), person(106, 168, 74, MID, 1, arm=1), person(140, 168, 66, SUN, 2), person(170, 168, 46, GREEN, 0)]
    elif name == "assess":
        o = [_disc(CREAM), box(74, 96, 16, 30, DOOR, r, 1.5, .5), box(96, 76, 16, 50, SUN, r, 1.5, .5), box(118, 62, 16, 64, MID, r, 1.5, .5),
             pen(stroke((64, 127), (144, 127), r, over=2), 2.4),
             C(106, 94, 52, "none", f' stroke="{ANCHOR}" stroke-width="9"'),
             tube((143, 131), (180, 168), 14, ANCHOR, r, 1.5),
             pen(loop(106, 94, 57, 57, r, amp=.012) + loop(106, 94, 47.5, 47.5, r, amp=.014), 1.6)]
    else:           # doc
        page = [(70, 30), (150, 30), (170, 50), (170, 166), (70, 166)]
        o = [_disc(SKY), wash(page, CREAM, r, .8, .6),
             pen(edges(page, r) + stroke((150, 30), (150, 50), r, over=0) + stroke((150, 50), (170, 50), r, over=0), 1.9),
             pen(_lines(84, 54, 60, 6, r, 15, (0, 3)), 1.8, "#6F9A8D"), _tick(150, 148, 20, DOOR)]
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
