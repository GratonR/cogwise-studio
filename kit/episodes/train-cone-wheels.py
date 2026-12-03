"""Cogwise episode: Train wheels have no steering. The cone shape does it.
One idea: both wheels are fixed to one solid axle (same spin), and their treads are cones. In a curve the wheelset
slides toward the outside: the outer wheel rolls on a bigger diameter, the inner one on a smaller diameter, so the
outer wheel covers more ground per turn and the axle steers itself round the curve. No differential. Flanges are
only the safety net (tight curves).

VIEW (screen coordinates, y grows DOWN): cross-section looking ALONG the track, train coming toward us.
The curve turns to OUR LEFT, so the OUTSIDE of the curve is on the RIGHT of the screen. Positive `ys` = wheelset
shifted to the RIGHT (outward).
Each wheel: flange on its INNER side (toward the track centre), tread sloping so the radius is LARGEST next to the
flange and SMALLER toward the outer edge. Contact on the right (outer) wheel moves toward its flange when ys > 0
-> bigger rolling radius; contact on the left (inner) wheel moves toward its outer edge -> smaller radius. The right
end of the axle therefore rides HIGHER (smaller screen y): the axle tilts with its right end up (negative cairo
angle). Taper drawn steeper than the real 1 in 20 so it can be seen ("DRAWN STEEPER" tag).
Top-view cards: train moving UP the card, curving to the LEFT, centre of the curve on the left.
"""
import math, cairo
from cogwise.style import *

META = dict(
    slug="train-cone-wheels",
    title="Train wheels have no steering. The cone shape does it 🚆 #Shorts",
    description=("Both wheels sit on one solid axle. Cone-shaped treads let the train steer itself round every curve.\n\n"
                 "#Shorts #howthingswork #trains #railway #engineering #cogwise"),
    hashtags=["Shorts", "howthingswork", "trains", "railway", "engineering", "cogwise"],
    sources=[
        "https://en.wikipedia.org/wiki/Wheelset_(rail_transport)",
        "https://en.wikipedia.org/wiki/Train_wheel",
        "https://practical.engineering/blog/2023/10/3/why-are-rails-shaped-like-that",
        "https://en.wikipedia.org/wiki/Standard-gauge_railway",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("NO STEERING", "A train has no steering wheel, and its wheels can't turn. Yet it takes every curve.", None),
    ("THE SECRET", "The secret is the wheels themselves: each tread is shaped like a cone.", None),
    ("1 · ONE AXLE", "Both wheels are pressed onto one solid axle, so they always spin together.", None),
    ("THE PROBLEM", "On a curve, that's a problem: the outer rail is longer than the inner one.", None),
    (None, "On a quarter turn, the outer rail is over two metres, seven feet, longer.", 'curve'),
    ("2 · CONE TREAD", "Look at the tread in cross section: it slopes, about one in twenty.", None),
    ("3 · SLIDE OUT", "In the curve, the whole axle slides slightly toward the outside.", None),
    ("BIG VS SMALL", "Now the outer wheel rolls on a bigger diameter, the inner wheel on a smaller one.", None),
    (None, "Same spin, but the outer wheel covers more ground per turn, so the axle swings into the curve.", 'steer'),
    ("NO DIFFERENTIAL", "A car needs a differential for this. A train just needs geometry.", None),
    ("FLANGES", "The big inner rims, the flanges, are only a safety net for tight curves.", None),
    ("CONES = STEERING", "Two cones on one axle: the train steers itself.", None),
]
BEATS = [dict(dur=_d(c), title=ti, caption=c, card=k) for ti, c, k in _B]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def ramp(t, a, d): return ease(clamp((t - a) / d))

ANCHOR = (540, 1480)

# ---------------------------------------------------------------- palette
STEEL = hexc('#cfd5d9'); STEEL_D = hexc('#8f989f'); STEEL_DD = hexc('#5f676d')
RAILC = hexc('#9aa3aa'); TIE = hexc('#8a6a45'); TIE_D = hexc('#6b4d2e'); BALLAST = hexc('#d9ccb0')

# ---------------------------------------------------------------- geometry (px)
CX = 540
RAIL_Y = 1050            # top of the rail heads
RAIL_X = 340             # rail centre distance from the track centre
HEAD_W = 70
FL_IN, FACE, EDGE = 222, 260, 410   # local x: flange inner side, flange face (tread start), tread outer edge
R0 = 250                 # tread radius at the flange face
CON = 0.30               # drawn taper (real: 1 in 20 = 0.05)
FL_R = R0 + 46           # flange tip radius
AXLE_H = 52
YS_RUN = 30              # normal outward slide in a curve
YS_FLANGE = (RAIL_X - HEAD_W / 2) - FACE  # = 45: flange face touches the rail

def prof(x):
    """Wheel radius at local lateral position x (>= 0, right wheel)."""
    if x < FACE:
        # flange: smooth rounded lip, back face slightly below the tread start
        u = clamp((x - FL_IN) / (FACE - FL_IN))
        return R0 - 8 + (FL_R - R0 + 8) * math.sin(math.pi * u) ** 0.45 * (1 - 0.0) if u < 0.5 else \
            R0 + (FL_R - R0) * math.sin(math.pi * u) ** 0.45
    return R0 - CON * (x - FACE)

def contact_r(side, ys):
    """Rolling radius of one wheel; side = +1 right (outer), -1 left (inner)."""
    u = (RAIL_X - side * ys)          # local |x| of the rail centre under the wheel
    return R0 - CON * (u - FACE)

def pose(ys):
    rR, rL = contact_r(1, ys), contact_r(-1, ys)
    yR, yL = RAIL_Y - rR, RAIL_Y - rL
    phi = math.atan2(yR - yL, 2 * RAIL_X)
    return (CX + ys, 0.5 * (yR + yL)), phi, rR, rL

# ---------------------------------------------------------------- motion
def ys_of(t):
    # hook: slide out at once, back to centre for the explanation
    v = YS_RUN * ramp(t, 0.35, 1.0) * (1 - ramp(t, B(2) - 0.6, 0.6))
    # the curve: slide out again and stay
    v += YS_RUN * ramp(t, B(6) + 0.5, 1.3) * (1 - ramp(t, B(10) + 0.2, 0.5))
    # tight curve: flange touches, then back to a normal curve
    v += YS_FLANGE * ramp(t, B(10) + 0.2, 0.7) * (1 - ramp(t, B(11) + 0.1, 0.7))
    v += YS_RUN * ramp(t, B(11) + 0.1, 0.7)
    return v

SPIN = 3.2   # rad/s, same for both wheels

def state(t):
    s = {}
    s['ys'] = ys_of(t)
    for i, k in enumerate(['hook', 'secret', 'axle', 'problem', 'curve', 'cone', 'slide', 'bigsmall', 'steer',
                           'nodiff', 'flange', 'recap']):
        s[k] = bw(t, i)
    s['spin'] = SPIN * t
    s['icons'] = max(win(t, 0.3, B(2) - 0.4, 0.3), win(t, B(2) + 0.1, B(11) + 4, 0.3))
    s['flange_hit'] = ramp(t, B(10) + 0.85, 0.15) * (1 - ramp(t, B(11) + 0.1, 0.3))
    return s

# ---------------------------------------------------------------- drawing
def track(ctx, s):
    # ballast + ties
    ctx.rectangle(60, RAIL_Y + 150, 960, 60); fill_stroke(ctx, BALLAST, lw=3)
    for k in range(14):
        x = 75 + k * 68
        ctx.arc(x, RAIL_Y + 165, 9 + (k * 7) % 6, 0, 2 * math.pi); setc(ctx, FILL3); ctx.fill()
    rrect(ctx, 110, RAIL_Y + 108, 860, 48, 8); fill_stroke(ctx, TIE, lw=4)
    for y in (RAIL_Y + 124, RAIL_Y + 140):
        ctx.move_to(130, y); ctx.line_to(950, y); setc(ctx, TIE_D, 0.6); ctx.set_line_width(2); ctx.stroke()
    for side in (-1, 1):
        x = CX + side * RAIL_X
        hi = max(s['problem'] * (1 if side > 0 else 0.0), 0)
        col = lerpc(RAILC, MUSTARD, 0.8 * hi)
        # foot, web, head (I-shaped rail section)
        rrect(ctx, x - 62, RAIL_Y + 86, 124, 22, 5); fill_stroke(ctx, col, lw=4)
        ctx.rectangle(x - 13, RAIL_Y + 40, 26, 48); fill_stroke(ctx, col, lw=4)
        rrect(ctx, x - HEAD_W / 2, RAIL_Y, HEAD_W, 46, 10); fill_stroke(ctx, col, lw=4)

def wheel_path(ctx, sgn):
    """Silhouette of one wheel in the axle plane, local coords (sgn = +1 right wheel, -1 left)."""
    xs = [FL_IN + i * (EDGE - FL_IN) / 60 for i in range(61)]
    ctx.move_to(sgn * xs[0], -prof(xs[0]))
    for x in xs[1:]: ctx.line_to(sgn * x, -prof(x))
    for x in reversed(xs): ctx.line_to(sgn * x, prof(x))
    ctx.close_path()

def wheelset(ctx, t, s):
    (ox, oy), phi, rR, rL = pose(s['ys'])
    ctx.save(); ctx.translate(ox, oy); ctx.rotate(phi)
    hi_axle = max(s['axle'], s['recap'] * 0.6)
    # axle
    rrect(ctx, -EDGE - 30, -AXLE_H / 2, 2 * (EDGE + 30), AXLE_H, 14)
    fill_stroke(ctx, lerpc(STEEL_D, MUSTARD, 0.85 * hi_axle), lw=4)
    for sgn in (-1, 1):
        # journal (bearing box) on the axle end
        rrect(ctx, sgn * (EDGE + 30) - (34 if sgn > 0 else 0), -40, 34, 80, 8); fill_stroke(ctx, STEEL_DD, lw=4)
        hi_cone = max(s['secret'], s['cone'] * (1 if sgn > 0 else 0.4), s['recap'] * 0.6)
        wheel_path(ctx, sgn); fill_stroke(ctx, lerpc(STEEL, TEAL_L, 0.9 * hi_cone), lw=4)
        # web (thin disc) and rim lines of the section
        for yy in (-(R0 - 70), (R0 - 70)):
            ctx.move_to(sgn * (FACE + 10), yy); ctx.line_to(sgn * (EDGE - 10), yy * (1 - 0.0))
            setc(ctx, STEEL_DD, 0.7); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx, sgn * (FACE + 40) - (0 if sgn > 0 else 70), -(R0 - 70), 70, 2 * (R0 - 70), 10)
        setc(ctx, STEEL_D, 0.55); ctx.fill()
        # hub
        rrect(ctx, sgn * (FACE - 10) - (0 if sgn > 0 else 150), -62, 150, 124, 14); fill_stroke(ctx, STEEL_D, lw=4)
        # spin marks on the rim (edge-on: they run downward over the tread face)
        for k in range(5):
            ph = (s['spin'] * 30 + k * 2 * R0 / 5) % (2 * R0) - R0
            yy = ph * 0.9
            ctx.move_to(sgn * (EDGE - 30), yy); ctx.line_to(sgn * (EDGE - 10), yy)
            setc(ctx, STEEL_DD, 0.5); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()
    return (ox, oy), phi, rR, rL

def contact_pt(side, s):
    (ox, oy), phi, rR, rL = pose(s['ys'])
    return (CX + side * RAIL_X, RAIL_Y)

def rolling_icons(ctx, t, s):
    a = s['icons']
    if a <= 0: return
    (ox, oy), phi, rR, rL = pose(s['ys'])
    r_nom = contact_r(1, 0)
    for side, r in ((1, rR), (-1, rL)):
        cx = CX + side * RAIL_X; cy = 1428
        ir = 46 + 1.6 * (r - r_nom)
        ctx.arc(cx, cy, ir, 0, 2 * math.pi); fill_stroke(ctx, PAPER, lw=4, alpha=a)
        ang = s['spin']
        for k in range(3):
            q = ang + k * 2 * math.pi / 3
            ctx.move_to(cx, cy); ctx.line_to(cx + ir * math.cos(q), cy + ir * math.sin(q))
            setc(ctx, INK2, a); ctx.set_line_width(3); ctx.stroke()
        ctx.arc(cx, cy, 7, 0, 2 * math.pi); setc(ctx, INK, a); ctx.fill()
        # spin direction arrow (train rolls toward us: both turn the same way)
        ctx.arc(cx, cy, ir + 12, -2.2, -1.0); setc(ctx, TEAL, a); ctx.set_line_width(4); ctx.stroke()

def overlays(ctx, t, s):
    (ox, oy), phi, rR, rL = pose(s['ys'])
    ys = s['ys']
    a = s['hook']
    if a > 0:
        tag(ctx, "WHEELS CAN'T TURN", 540, 520, INK, a, 28)
        straight_arrow(ctx, 700, 640, 860, 640, RED, a * ramp(t, 0.35, 0.6), lw=8, head=14)
        tag(ctx, "OUTSIDE OF CURVE", 830, 590, RED, a * ramp(t, 0.35, 0.6), 22)
    a = s['secret']
    if a > 0:
        for side in (-1, 1):
            highlight(ctx, ox + side * 335, RAIL_Y - 10, 105, 60, TEAL, a, t)
        tag(ctx, "CONE-SHAPED TREADS", 540, 520, TEAL, a, 28)
    a = s['axle']
    if a > 0:
        tag(ctx, "1 · ONE SOLID AXLE", 540, 820, INK, a, 26)
        tag(ctx, "SAME SPIN", 540, 1428, TEAL, a, 26)
    a = s['problem']
    if a > 0:
        tag(ctx, "OUTER RAIL", 880, 1335, RED, a, 24)
        tag(ctx, "INNER RAIL", 200, 1335, INK, a, 24)
        tag(ctx, "LONGER PATH", 880, 540, RED, a, 26)
    a = s['cone']
    if a > 0:
        # slope line along the right tread bottom
        x0 = ox + FACE; x1 = ox + EDGE
        y0 = oy + prof(FACE); y1 = oy + prof(EDGE)
        ctx.move_to(x0 - 10, y0 + 18); ctx.line_to(x1 + 20, y1 + 18 - 30 * CON * 0)
        setc(ctx, RED, a); ctx.set_line_width(4); ctx.set_dash([10, 8]); ctx.stroke(); ctx.set_dash([])
        tag(ctx, "2 · SLOPE ≈ 1 : 20", 800, 760, RED, a, 26)
        tag(ctx, "DRAWN STEEPER", 800, 820, INK2, a, 20)
        tag(ctx, "BIG", ox + FACE + 18, oy - prof(FACE) - 40, INK, a, 20)
        tag(ctx, "SMALL", ox + EDGE - 15, oy - prof(EDGE) - 40, INK, a, 20)
    a = s['slide']
    if a > 0:
        straight_arrow(ctx, 470, 700, 610, 700, RED, a, lw=10, head=16)
        tag(ctx, "3 · SLIDES OUT", 540, 630, RED, a, 26)
        tag(ctx, "OUTSIDE OF CURVE", 860, 520, RED, a, 22)
    a = max(s['bigsmall'], s['recap'])
    if a > 0:
        cR = contact_pt(1, s); cL = contact_pt(-1, s)
        highlight(ctx, cR[0] - 10, cR[1] - 4, 34, 22, RED, a, t)
        highlight(ctx, cL[0] - 10, cL[1] - 4, 34, 22, TEAL, a, t)
        tag(ctx, "BIG CIRCLE", CX + RAIL_X - 205, 1428, RED, a, 22)
        tag(ctx, "SMALL CIRCLE", CX - RAIL_X + 215, 1428, TEAL, a, 22)
    a = s['nodiff']
    if a > 0:
        tag(ctx, "NO DIFFERENTIAL", 540, 520, INK, a, 30)
        tag(ctx, "NO GEARS · NO DRIVER", 540, 590, INK2, a, 22)
    a = s['flange']
    if a > 0:
        highlight(ctx, ox + RAIL_X - 85, RAIL_Y + 15, 30, 55, RED, a, t)
        tag(ctx, "FLANGE", 640, 1160, RED, a, 24)
        tag(ctx, "TIGHT CURVE", 660, 700, INK, a, 28)
        tag(ctx, "SAFETY NET", 660, 770, RED, a * s['flange_hit'], 24)
    a = s['recap']
    if a > 0:
        tag(ctx, "CONES + ONE AXLE", 540, 520, TEAL, a, 28)
        tag(ctx, "= SELF-STEERING", 540, 590, RED, a, 28)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    track(ctx, s)
    wheelset(ctx, t, s)
    rolling_icons(ctx, t, s)
    overlays(ctx, t, s)

CAMKEYS = [(0, 540, 900, 1.0), (B(5), 820, 870, 1.4), (B(6), 540, 900, 1.0),
           (B(10), 790, 980, 1.45), (B(11), 540, 900, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

SFX = [(0.3, 'pop'), (B(1) + 0.3, 'pop'), (B(2) + 0.3, 'pop'), (B(3) + 0.3, 'pop'), (B(5) + 0.3, 'pop'),
       (B(6) + 0.5, 'pop'), (B(7) + 0.3, 'pop'), (B(9) + 0.3, 'pop'), (B(10) + 0.9, 'click'),
       (B(11) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_curve(ctx, t, lt, a):
    card_frame(ctx, "QUARTER TURN · SEEN FROM ABOVE", a, "OUTER RAIL: +2.25 m · 7.4 ft LONGER", RED)
    k = ease(clamp((lt - 0.2) / 1.2))
    cx, cy = 150, 545
    for R, col in ((215, INK), (275, RED)):
        ctx.arc_negative(cx, cy, R, 0, -math.pi / 2 * k if k > 0 else -0.001)
        setc(ctx, col, a); ctx.set_line_width(9); ctx.stroke()
    # unrolled lengths on the right
    sc = 0.78
    for i, (R, col, lab) in enumerate(((215, INK, "INNER"), (275, RED, "OUTER"))):
        y = 340 + i * 90
        L = R * math.pi / 2 * sc * ease(clamp((lt - 1.2) / 0.8))
        text_c(ctx, lab, 520, y + 10, 24, col, True, 1, a)
        ctx.move_to(590, y); ctx.line_to(590 + L, y); setc(ctx, col, a); ctx.set_line_width(12); ctx.stroke()
    if lt > 2.0:
        x0 = 590 + 215 * math.pi / 2 * sc; x1 = 590 + 275 * math.pi / 2 * sc
        aa = a * ease(clamp((lt - 2.0) / 0.4))
        ctx.move_to(x0, 320); ctx.line_to(x0, 455); setc(ctx, INK2, aa); ctx.set_dash([6, 6]); ctx.set_line_width(3)
        ctx.stroke(); ctx.set_dash([])
        text_c(ctx, "+", (x0 + x1) / 2, 410, 40, RED, True, 1, aa)

def card_steer(ctx, t, lt, a):
    card_frame(ctx, "SEEN FROM ABOVE", a, "OUTER WHEEL: MORE GROUND PER TURN", RED)
    cx, cy = 170, 560
    Ri, Ro = 230, 300
    for R in (Ri, Ro):
        ctx.arc_negative(cx, cy, R, 0, -math.pi / 2); setc(ctx, RAILC, a); ctx.set_line_width(8); ctx.stroke()
    k = ease(clamp((lt - 0.3) / 3.2))
    th = -math.pi / 2 * 0.85 * k - 0.08
    # trails: the distance each wheel has rolled
    for R, col in ((Ri, TEAL), (Ro, RED)):
        ctx.arc_negative(cx, cy, R, -0.08, th if th < -0.081 else -0.081)
        setc(ctx, col, a); ctx.set_line_width(10); ctx.stroke()
    # wheelset: axle points at the curve centre
    p_in = (cx + (Ri) * math.cos(th), cy + (Ri) * math.sin(th))
    p_out = (cx + (Ro) * math.cos(th), cy + (Ro) * math.sin(th))
    ctx.move_to(*p_in); ctx.line_to(*p_out); setc(ctx, INK, a); ctx.set_line_width(8); ctx.stroke()
    for (px, py), col in ((p_in, TEAL), (p_out, RED)):
        ctx.save(); ctx.translate(px, py); ctx.rotate(th)
        rrect(ctx, -9, -24, 18, 48, 5); fill_stroke(ctx, col, lw=3, alpha=a)
        ctx.restore()
    # direction of travel
    tx, ty = -math.sin(th), math.cos(th)    # tangent for decreasing angle is (sin, -cos)
    mx, my = cx + (Ri + Ro) / 2 * math.cos(th), cy + (Ri + Ro) / 2 * math.sin(th)
    straight_arrow(ctx, mx, my, mx + 70 * math.sin(th), my - 70 * math.cos(th), INK2, a, lw=5, head=11)
    text_c(ctx, "SAME TURNS", 720, 330, 30, INK, True, 1, a)
    text_c(ctx, "INNER: SMALL CIRCLE", 720, 400, 24, TEAL, True, 1, a)
    text_c(ctx, "OUTER: BIG CIRCLE", 720, 450, 24, RED, True, 1, a)

CARDS = {'curve': card_curve, 'steer': card_steer}
