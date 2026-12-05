"""Cogwise episode: Bridges shrink in winter. These metal teeth stop them from cracking.
One idea: a bridge deck changes length with temperature (steel ~12 millionths per metre per degree C); a 100 m deck
moves ~5 cm between -10 and +35 C. The finger joint (interlocking steel teeth) lets the end slide in and out, and a
roller bearing under the free end lets the deck slide instead of shoving the abutment. One end is pinned.

VIEW (screen coordinates, y grows DOWN). Two aligned projections of the SAME joint, same x scale:
  - TOP VIEW (y 400-800): road surface seen from above. Deck asphalt on the LEFT, abutment road on the RIGHT.
    Deck fingers point RIGHT (+x) from the deck end; abutment fingers point LEFT (-x) from the backwall face.
  - SIDE VIEW (y 960-1440): deck slab + steel girder on the LEFT, concrete abutment on the RIGHT, the gap between.
    Roller bearing under the girder end, sitting on the abutment seat.
The far LEFT end of the deck (off-screen) is the pinned end, so a WARMER deck grows toward the RIGHT:
  deck end x = XD0 + K * (T + 10): T=-10 C -> gap widest; T=+35 C -> gap narrow, teeth deep in mesh.
Roller: when the deck moves right by dx, the roller centre moves dx/2 and turns CLOCKWISE on screen
  (cairo angle +dx/2/r, y down). Movement exaggerated (real: about 5 cm over 100 m).
"""
import math, cairo
from cogwise.style import *

META = dict(
    slug="bridge-finger-joint",
    title="Bridges shrink in winter. These metal teeth stop them from cracking 🌉 #Shorts",
    description=("A 100 m bridge deck changes length by about 5 cm between winter and summer. "
                 "Steel finger joints and rollers let it move.\n\n"
                 "#Shorts #howthingswork #bridges #engineering #cogwise"),
    hashtags=["Shorts", "howthingswork", "bridges", "engineering", "infrastructure", "cogwise"],
    sources=[
        "https://azdot.gov/adot-blog/expansion-joints-give-bridges-room-breathe",
        "https://www.tn.gov/content/dam/tn/tdot/structures/SDG-9-Joints_and_Bearings-V10202026.pdf",
        "https://www.wsdot.wa.gov/publications/manuals/fulltext/m23-50/chapter9.pdf",
        "https://practical.engineering/blog/2018/8/1/why-do-bridges-move",
        "https://www.dot.state.oh.us/Divisions/Engineering/Structures/bridge%20operations%20and%20maintenance/PreventiveMaintenanceManual/BPMM/bearings/bearings.htm",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("BRIDGE JOINT", "Bridges shrink in winter, and these metal teeth stop them from cracking.", None),
    ("THE SECRET", "Steel and concrete grow when they warm up and shrink when they cool.", None),
    ("HOW MUCH?", "Steel stretches twelve millionths of its length per degree Celsius, six and a half per degree Fahrenheit.", None),
    ("THE DECK", "Picture a deck one hundred meters long, about three hundred thirty feet.", None),
    (None, "From minus ten to thirty-five Celsius, fourteen to ninety-five Fahrenheit, it grows about five centimeters, two inches.", 'math'),
    ("NO GAP?", "Bolt both ends to solid ground, and that push has nowhere to go. Concrete cracks.", None),
    ("1 · FINGER JOINT", "So at the end, steel plates with long fingers reach across the gap and interlock.", None),
    ("JANUARY · JULY", "In January the deck shrinks and the teeth pull apart. In July they slide back together.", None),
    ("YOUR TIRES", "The fingers carry your tires across, even when the gap is at its widest.", None),
    (None, "Underneath, one end is pinned down. The other rides on rollers, free to slide.", 'span'),
    ("GAP = BREATHING ROOM", "Gap in winter, teeth closed in summer. The bridge breathes, and nothing cracks.", None),
]
BEATS = [dict(dur=_d(c), title=ti, caption=c, card=k) for ti, c, k in _B]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def ramp(t, a, d): return ease(clamp((t - a) / d))

ANCHOR = (540, 1460)

# ---------------------------------------------------------------- palette
STEEL = hexc('#cfd5d9'); STEEL_D = hexc('#8f989f'); STEEL_DD = hexc('#5f676d')
CONC = hexc('#ddd6c8'); CONC_D = hexc('#b9b0a0')
ASPH = hexc('#5b5862'); ASPH_L = hexc('#76727c')
PLATE_A = hexc('#b8c3c9')      # deck-side finger plate
PLATE_B = hexc('#e0b04a')      # abutment-side finger plate (brass-ish tint to tell them apart)
WARM = RED

# ---------------------------------------------------------------- geometry (shared x scale)
XL = 60                       # left edge of the drawing (deck continues off-screen to the pinned end)
XA = 760                      # abutment backwall face (fixed)
XD0 = 540                     # deck end at -10 C (widest gap = 220 px, narrowest 130 px)
K = 2.0                       # px per degree C (exaggerated)
FL = 118                      # finger length: < narrowest gap (tips never hit), 2*FL > widest gap (always meshed)
XR = 1000                     # right edge
# top view
PY0, PY1 = 420, 800
NF = 7                        # finger pitch count
# side view
ROAD = 990                    # road surface (top of slab / plates)
SLAB = (ROAD + 12, ROAD + 62)
GIRD = (ROAD + 62, ROAD + 170)
SEAT = 1200                   # abutment seat (bearing sits on it)
RR = 16                       # roller radius

# ---------------------------------------------------------------- temperature timeline (deg C)
def _seg(t, keys):
    """keys = [(time, value)], eased between keys."""
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t < b: return va + (vb - va) * ease((t - a) / (b - a))
    return keys[-1][1]

TKEYS = [
    (0.0, 35), (0.3, 35), (1.6, -10),                       # hook: summer -> winter, teeth pull apart
    (B(1) + 0.4, -10), (B(1) + 1.6, 35), (B(1) + 2.6, 35), (B(1) + 4.0, -10),   # warm grows, cool shrinks
    (B(2) + 0.4, 12),
    (B(4) + 0.6, -10), (B(4) + 0.9, -10), (B(4) + 5.5, 35),  # behind the math card
    (B(5) + 0.2, 15), (B(5) + 3.0, 35), (B(5) + 4.4, 35), (B(6) - 0.3, 15),   # no gap: it warms but cannot move
    (B(6) + 0.2, 15),
    (B(7) + 0.3, 15), (B(7) + 1.4, -10), (B(7) + 3.3, -10), (B(7) + 4.6, 35),   # January / July
    (B(8) + 0.2, 35), (B(8) + 1.0, -10),                     # tires at the widest gap
    (B(9) + 0.6, -10), (B(9) + 3.4, 35),                     # span card
    (B(10) + 0.3, 35), (B(10) + 1.6, -10), (B(10) + 3.4, 35),
]
def temp(t): return _seg(t, TKEYS)
def fah(c): return c * 9 / 5 + 32
def fmt(c):
    n = int(round(c))
    return f"{n:+d}" if n else "0"

NOGAP0, NOGAP1 = B(5) + 0.2, B(6) + 0.1
def nogap(t): return win(t, NOGAP0, NOGAP1, 0.3)

def deck_x(t):
    if nogap(t) > 0.5: return XD0 + K * 25          # solid block: the deck cannot grow, it pushes
    return XD0 + K * (temp(t) + 10)

# crack growth in the "no gap" beat: the solid block is pushed by the warming deck
def crack(t): return ramp(t, B(5) + 2.6, 1.6) * nogap(t)

# tire (side view wheel + top view footprint), beat 8
TIRE0, TIRE1 = B(8) + 1.0, B(9) - 0.2
def tire_x(t):
    return 220 + (XR - 120 - 220) * clamp((t - TIRE0) / (TIRE1 - TIRE0))

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    s['T'] = temp(t); s['xd'] = deck_x(t); s['ng'] = nogap(t); s['crack'] = crack(t)
    for i, k in enumerate(['hook', 'secret', 'coef', 'deck', 'math', 'nog', 'fing', 'janjul', 'tires',
                           'span', 'recap']):
        s[k] = bw(t, i)
    s['tire'] = win(t, TIRE0 - 0.2, TIRE1 + 0.2, 0.2)
    return s

# ---------------------------------------------------------------- TOP VIEW
def _finger(ctx, x0, x1, y, w):
    """finger from x0 to x1 (x1 may be < x0), rounded tip at x1."""
    d = 1 if x1 > x0 else -1
    r = w / 2
    ctx.move_to(x0, y - r); ctx.line_to(x1 - d * r, y - r)
    ctx.arc(x1 - d * r, y, r, -math.pi / 2, math.pi / 2) if d > 0 else ctx.arc_negative(x1 - d * r, y, r, -math.pi / 2, math.pi / 2)
    ctx.line_to(x0, y + r); ctx.close_path()

def top_view(ctx, t, s):
    xd = s['xd']
    # gap (dark: looking down into the hole)
    ctx.rectangle(XL, PY0, XR - XL, PY1 - PY0); setc(ctx, INK); ctx.fill()
    # abutment road (right)
    ctx.rectangle(XA, PY0, XR - XA, PY1 - PY0); fill_stroke(ctx, ASPH, lw=4)
    # deck road (left)
    ctx.rectangle(XL, PY0, xd - XL, PY1 - PY0); fill_stroke(ctx, ASPH, lw=4)
    # lane marking
    for x in range(XL + 20, int(xd) - 40, 120):
        ctx.rectangle(x, (PY0 + PY1) / 2 - 6, 60, 12); setc(ctx, CREAM); ctx.fill()
    for x in range(XA + 60, XR - 40, 120):
        ctx.rectangle(x, (PY0 + PY1) / 2 - 6, 60, 12); setc(ctx, CREAM); ctx.fill()
    if s['ng'] > 0.5:
        # hypothetical: gap filled solid, no fingers
        ctx.rectangle(xd, PY0, XA - xd, PY1 - PY0); fill_stroke(ctx, CONC_D, lw=4)
        return
    pitch = (PY1 - PY0) / NF
    w = pitch * 0.42
    # base plates
    ctx.rectangle(xd - 50, PY0, 50, PY1 - PY0); fill_stroke(ctx, PLATE_A, lw=3)
    ctx.rectangle(XA, PY0, 50, PY1 - PY0); fill_stroke(ctx, PLATE_B, lw=3)
    for k in range(NF):
        yc = PY0 + pitch * (k + 0.5)
        _finger(ctx, xd - 2, xd + FL, yc - pitch * 0.25, w); fill_stroke(ctx, PLATE_A, lw=3)
        _finger(ctx, XA + 2, XA - FL, yc + pitch * 0.25, w); fill_stroke(ctx, PLATE_B, lw=3)
    # bolts on the base plates
    for k in range(NF + 1):
        yy = PY0 + 14 + k * (PY1 - PY0 - 28) / NF
        for xx in (xd - 25, XA + 25):
            ctx.arc(xx, yy, 5, 0, 2 * math.pi); setc(ctx, STEEL_DD); ctx.fill()

def tire_top(ctx, t, s):
    a = s['tire']
    if a <= 0: return
    x = tire_x(t)
    for yc in (PY0 + 70, PY1 - 70):
        rrect(ctx, x - 55, yc - 38, 110, 76, 16); setc(ctx, INK, 0.85 * a); ctx.fill()
        for k in range(5):
            ctx.move_to(x - 40 + k * 20, yc - 34); ctx.line_to(x - 40 + k * 20, yc + 34)
            setc(ctx, INK2, a); ctx.set_line_width(4); ctx.stroke()

# ---------------------------------------------------------------- SIDE VIEW
def side_view(ctx, t, s):
    xd = s['xd']; dx = xd - XD0
    # abutment: seat at SEAT, backwall up to the road, body down to 1440
    ctx.move_to(360, SEAT); ctx.line_to(XA, SEAT); ctx.line_to(XA, ROAD + 12); ctx.line_to(XR, ROAD + 12)
    ctx.line_to(XR, 1440); ctx.line_to(360, 1440); ctx.close_path(); fill_stroke(ctx, CONC, lw=5)
    # approach road on the abutment
    ctx.rectangle(XA, ROAD, XR - XA, 12); fill_stroke(ctx, ASPH, lw=3)
    # soil behind
    for k in range(6):
        ctx.move_to(XR - 10 - k * 34, 1440); ctx.line_to(XR - 30 - k * 34, 1460)
        setc(ctx, INK2); ctx.set_line_width(3); ctx.stroke()
    # roller bearing: centre moves dx/2, turns clockwise (positive cairo angle) as the deck moves right
    xr0 = XD0 - 75 - 45                 # roller under the middle of the sole plate at mid-range
    xr = xr0 + 45 + dx / 2
    yr = SEAT - RR
    ctx.rectangle(xr0 - 50, SEAT - 4, 160, 8); fill_stroke(ctx, STEEL_D, lw=3)          # masonry plate (fixed)
    ctx.arc(xr, yr, RR, 0, 2 * math.pi); fill_stroke(ctx, STEEL, lw=4)
    ang = (dx / 2) / RR
    ctx.move_to(xr, yr); ctx.line_to(xr + RR * math.cos(ang - math.pi / 2), yr + RR * math.sin(ang - math.pi / 2))
    setc(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    # sole plate (moves with the deck), on top of the roller
    ctx.rectangle(xd - 130, GIRD[1], 110, SEAT - 2 * RR - GIRD[1]); fill_stroke(ctx, STEEL_D, lw=3)
    # steel girder (I-beam seen from the side)
    gx1 = xd - 12
    ctx.rectangle(XL - 20, GIRD[0], gx1 - XL + 20, 14); fill_stroke(ctx, STEEL_D, lw=3)
    ctx.rectangle(XL - 20, GIRD[1] - 14, gx1 - XL + 20, 14); fill_stroke(ctx, STEEL_D, lw=3)
    ctx.rectangle(XL - 20, GIRD[0] + 14, gx1 - XL + 20, GIRD[1] - GIRD[0] - 28); fill_stroke(ctx, STEEL, lw=3)
    for x in range(XL + 40, int(gx1) - 20, 110):
        ctx.move_to(x, GIRD[0] + 14); ctx.line_to(x, GIRD[1] - 14); setc(ctx, STEEL_DD); ctx.set_line_width(3); ctx.stroke()
    # concrete slab + asphalt
    ctx.rectangle(XL - 20, SLAB[0], xd - XL + 20, SLAB[1] - SLAB[0]); fill_stroke(ctx, CONC, lw=4)
    ctx.rectangle(XL - 20, ROAD, xd - XL + 20, 12); fill_stroke(ctx, ASPH, lw=3)
    if s['ng'] > 0.5:
        ctx.rectangle(xd, ROAD, XA - xd, SEAT - ROAD - 2 * RR - 6); fill_stroke(ctx, CONC_D, lw=4)
        return
    # finger plates seen edge-on: deck plate reaches right, abutment plate reaches left; they overlap
    ctx.rectangle(xd - 50, ROAD - 14, 50 + FL, 14); fill_stroke(ctx, PLATE_A, lw=3)
    ctx.rectangle(XA - FL, ROAD - 14, FL + 50, 14); setc(ctx, PLATE_B, 0.85); ctx.fill_preserve()
    setc(ctx, INK); ctx.set_line_width(3); ctx.stroke()

def wheel_side(ctx, t, s):
    a = s['tire']
    if a <= 0: return
    x = tire_x(t); R = 62; y = ROAD - 14 - R
    ctx.arc(x, y, R, 0, 2 * math.pi); setc(ctx, INK, a); ctx.fill()
    ctx.arc(x, y, R * 0.55, 0, 2 * math.pi); setc(ctx, STEEL, a); ctx.fill()
    ang = (x - 220) / R                                   # rolling right = clockwise on screen
    for k in range(5):
        th = ang + k * 2 * math.pi / 5
        ctx.move_to(x, y); ctx.line_to(x + R * 0.5 * math.cos(th), y + R * 0.5 * math.sin(th))
        setc(ctx, INK2, a); ctx.set_line_width(4); ctx.stroke()

def cracks(ctx, t, s):
    c = s['crack']
    if c <= 0: return
    def zig(pts):
        n = max(2, int(len(pts) * c))
        ctx.move_to(*pts[0])
        for p in pts[1:n]: ctx.line_to(*p)
        setc(ctx, RED); ctx.set_line_width(6); ctx.stroke()
    zig([(XA + 10, ROAD + 30), (XA + 40, ROAD + 70), (XA + 25, ROAD + 110), (XA + 60, ROAD + 160), (XA + 45, ROAD + 210)])
    zig([(XA + 150, ROAD + 20), (XA + 130, ROAD + 60), (XA + 165, ROAD + 100), (XA + 140, ROAD + 150)])
    zig([(450, SLAB[0] + 2), (470, SLAB[0] + 22), (455, SLAB[0] + 40), (478, SLAB[1] - 2)])
    # top view: cracks across the road surface
    zig([(XA + 30, PY0 + 40), (XA + 70, PY0 + 110), (XA + 50, PY0 + 190), (XA + 95, PY0 + 280)])
    zig([(470, PY1 - 30), (440, PY1 - 110), (480, PY1 - 190)])

def views_labels(ctx, t, s):
    text_c(ctx, "TOP VIEW", 160, PY0 - 18, 22, INK2, True, 2)
    text_c(ctx, "SIDE VIEW", 165, ROAD - 40, 22, INK2, True, 2)
    text_c(ctx, "movement exaggerated", 840, 1478, 18, INK2, False, 0)
    # projection guide: the deck end in both views
    ctx.set_dash([8, 8]); setc(ctx, INK2, 0.5); ctx.set_line_width(2)
    ctx.move_to(s['xd'], PY1 + 6); ctx.line_to(s['xd'], ROAD - 20); ctx.stroke()
    ctx.move_to(XA, PY1 + 6); ctx.line_to(XA, ROAD - 20); ctx.stroke(); ctx.set_dash([])

def overlays(ctx, t, s):
    xd = s['xd']; T = s['T']
    gapy = (PY0 + PY1) / 2
    a = s['hook']
    if a > 0:
        highlight(ctx, (xd + XA) / 2, gapy, 150, 210, MUSTARD, a, t)
        tag(ctx, "METAL TEETH", (xd + XA) / 2, PY0 - 60, RED, a, 28)
    a = s['secret']
    if a > 0:
        warm = T > 12
        tag(ctx, "WARM = LONGER" if warm else "COLD = SHORTER", 360, PY0 - 60, RED if warm else TEAL, a, 28)
        straight_arrow(ctx, xd - 160, ROAD + 120, xd - 40, ROAD + 120, RED if warm else TEAL, a * 0.9, lw=7, head=14) if warm else \
            straight_arrow(ctx, xd - 40, ROAD + 120, xd - 160, ROAD + 120, TEAL, a * 0.9, lw=7, head=14)
    a = s['coef']
    if a > 0:
        highlight(ctx, 330, (GIRD[0] + GIRD[1]) / 2, 260, 60, TEAL, a, t)
        tag(ctx, "STEEL GIRDER", 330, GIRD[1] + 50, INK, a, 24)
        tag(ctx, "12 MILLIONTHS PER °C", 400, PY0 - 60, TEAL, a, 26)
        tag(ctx, "6.5 MILLIONTHS PER °F", 400, PY0 - 12, TEAL, a * ramp(t, B(2) + 2.6, 0.4), 22)
    a = s['deck']
    if a > 0:
        y = GIRD[1] + 60
        straight_arrow(ctx, xd - 10, y, XL - 30, y, INK, a, lw=5, head=14)
        tag(ctx, "DECK · 100 m · 330 ft", 300, y + 46, INK, a, 26)
        tag(ctx, "PINNED END: FAR LEFT", 260, PY0 - 60, INK2, a * ramp(t, B(3) + 1.0, 0.4), 22)
    a = s['nog']
    if a > 0:
        tag(ctx, "NO GAP: SOLID", (xd + XA) / 2, PY1 + 40, INK, a, 26)
        for yy in (gapy - 80, gapy + 80):
            straight_arrow(ctx, xd - 170, yy, xd - 30, yy, RED, a * ramp(t, B(5) + 1.0, 0.4), lw=7, head=14)
        tag(ctx, "CRACKS", XA + 120, ROAD + 250, RED, a * s['crack'], 28)
    a = s['fing']
    if a > 0:
        highlight(ctx, (xd + XA) / 2, gapy, 170, 210, MUSTARD, a, t)
        tag(ctx, "1 · FINGER JOINT", (xd + XA) / 2, PY0 - 60, RED, a, 28)
        tag(ctx, "DECK PLATE", xd - 70, PY1 + 40, INK, a, 22)
        tag(ctx, "ABUTMENT PLATE", XA + 110, PY1 + 40, INK, a, 22)
    a = s['janjul']
    if a > 0:
        jan = t < B(7) + 3.6
        tag(ctx, "JANUARY · TEETH APART" if jan else "JULY · TEETH CLOSED", (xd + XA) / 2,
            PY0 - 60, TEAL if jan else RED, a, 28)
    a = s['tires']
    if a > 0:
        tag(ctx, "WIDEST GAP · STILL MESHED", 540, PY0 - 60, INK, a, 26)
    a = s['span']
    if a > 0:
        highlight(ctx, XD0 - 75 + (xd - XD0) / 2, SEAT - RR, 60, 40, TEAL, a, t)
        tag(ctx, "2 · ROLLER", XD0 - 75, SEAT + 50, TEAL, a, 26)
    a = s['recap']
    if a > 0:
        cold = T < 12
        tag(ctx, "WINTER = GAP" if cold else "SUMMER = TEETH CLOSED", 540, PY0 - 60, TEAL if cold else RED, a, 28)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    top_view(ctx, t, s)
    tire_top(ctx, t, s)
    side_view(ctx, t, s)
    wheel_side(ctx, t, s)
    cracks(ctx, t, s)
    views_labels(ctx, t, s)
    overlays(ctx, t, s)

CAMKEYS = [(0, 540, 900, 1.0), (B(5), 560, 960, 1.05), (B(6), 620, 700, 1.12), (B(8), 540, 860, 1.02),
           (B(9), 540, 920, 1.0), (B(10), 540, 900, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

def draw_hud(ctx, t, E):
    a = 1 - max(win(t, B(4), B(5) + 0.05, 0.3), win(t, B(9), B(10) + 0.05, 0.3))
    if a <= 0.01: return
    T = temp(t)
    hud(ctx, "DECK TEMPERATURE", f"{fmt(T)} °C · {fah(T):.0f} °F", None, a, RED if T > 12 else TEAL, x=40, y=190, w=600)

SFX = [(0.3, 'pop'), (B(1) + 0.3, 'pop'), (B(2) + 0.3, 'pop'), (B(3) + 0.3, 'pop'), (B(5) + 0.3, 'pop'),
       (B(5) + 2.7, 'click'), (B(6) + 0.3, 'pop'), (B(7) + 0.3, 'pop'), (B(8) + 0.3, 'pop'), (B(10) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- card: the arithmetic
def card_math(ctx, t, lt, a):
    card_frame(ctx, "HOW FAR DOES IT MOVE?", a, "≈ 5 cm · 2 in", RED)
    # deck bar that grows from cold to warm
    k = ramp(lt, 0.8, 3.6)
    x0, y0 = 150, 330
    L = 560 + 70 * k
    rrect(ctx, x0, y0, L, 26, 6); fill_stroke(ctx, lerpc(STEEL, hexc('#f0b0a0'), k), lw=3, alpha=a)
    ctx.move_to(x0 + 560, y0 - 16); ctx.line_to(x0 + 560, y0 + 42)
    ctx.set_dash([6, 6]); setc(ctx, INK2, a); ctx.set_line_width(2); ctx.stroke(); ctx.set_dash([])
    if k > 0.05:
        straight_arrow(ctx, x0 + 560, y0 + 60, x0 + L, y0 + 60, RED, a * k, lw=5, head=10)
    text_c(ctx, "100 m · 330 ft", x0 + 280, y0 - 22, 24, INK, True, 1, a)
    Tn = -10 + 45 * k
    text_c(ctx, f"{fmt(Tn)} °C · {fah(Tn):.0f} °F", 840, 290, 26, RED if Tn > 12 else TEAL, True, 1, a)
    thermometer(ctx, 840, 500, 0.15 + 0.8 * k, a, RED if Tn > 12 else TEAL, 150)
    text_c(ctx, "100 m × 45 °C × 12 millionths", 400, 450, 26, INK, True, 0, a * ramp(lt, 1.2, 0.5))
    text_c(ctx, "= 0.054 m ≈ 5 cm", 400, 500, 30, RED, True, 0, a * ramp(lt, 2.6, 0.5))

# ---------------------------------------------------------------- card: the whole span
def card_span(ctx, t, lt, a):
    card_frame(ctx, "THE WHOLE SPAN", a, "PINNED · FREE TO SLIDE", TEAL)
    T = temp(t)
    grow = K * 0.6 * (T + 10)                     # deck grows only toward the roller end
    xL, y = 200, 380
    xR = 620 + grow
    # piers / abutments
    for px in (xL, 640):
        ctx.rectangle(px - 40, y + 70, 80, 90); fill_stroke(ctx, CONC, lw=3, alpha=a)
    # deck
    rrect(ctx, xL - 40, y, xR - xL + 40, 34, 6); fill_stroke(ctx, STEEL, lw=3, alpha=a)
    # pin (triangle) at the left
    ctx.move_to(xL, y + 34); ctx.line_to(xL - 30, y + 70); ctx.line_to(xL + 30, y + 70); ctx.close_path()
    fill_stroke(ctx, INK2, lw=3, alpha=a)
    ctx.arc(xL, y + 40, 7, 0, 2 * math.pi); fill_stroke(ctx, CREAM, lw=2, alpha=a)
    text_c(ctx, "PINNED", xL, y - 30, 24, INK, True, 1, a)
    # rollers at the right: centres move half as far as the deck, turn clockwise
    for j in (-1, 1):
        cx = 620 + j * 22 + grow / 2
        ctx.arc(cx, y + 52, 16, 0, 2 * math.pi); fill_stroke(ctx, STEEL, lw=3, alpha=a)
        ang = (grow / 2) / 16
        ctx.move_to(cx, y + 52); ctx.line_to(cx + 16 * math.cos(ang - math.pi / 2), y + 52 + 16 * math.sin(ang - math.pi / 2))
        setc(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()
    text_c(ctx, "ROLLERS", 600, y - 30, 24, TEAL, True, 1, a)
    if T > 12:
        straight_arrow(ctx, xR + 20, y + 17, xR + 90, y + 17, RED, a * 0.9, lw=5, head=12)
    else:
        straight_arrow(ctx, xR + 90, y + 17, xR + 20, y + 17, TEAL, a * 0.9, lw=5, head=12)
    text_c(ctx, "WARM: GROWS" if T > 12 else "COLD: SHRINKS", 840, y - 30, 24, RED if T > 12 else TEAL, True, 1, a)

CARDS = {'math': card_math, 'span': card_span}
