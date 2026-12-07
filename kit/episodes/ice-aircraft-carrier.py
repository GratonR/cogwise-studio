"""Cogwise episode: In WWII, Britain planned an aircraft carrier made of ice.
One idea: pykrete = ice frozen with ~14 % wood pulp by weight. In plain ice a crack starts at one flaw and runs
straight through; in pykrete the crack meets wood fibres, which stop or deflect it and keep holding both sides
together, so the block dents instead of shattering. Bonus consequences shown: rifle-bullet test, >4x tensile strength
(1943 Admiralty table: ice 1.1 MPa, pykrete 4.8 MPa), slow melting (wet pulp skin insulates). Context: Habakkuk
(planned ~600 m / 2,000 ft hull, refrigerated by pipes), plain-ice test hull 18 m / 60 ft on Patricia Lake (Alberta),
project shelved Dec 1943 (cost, steel, longer-range aircraft, escort carriers).

VIEW (screen coordinates, y grows DOWN).
  SHIP scene (beats 0, 9, 11): side view, sea surface at y SEA, ice hull floats with most of it under water.
  LAKE scene (beat 10): small test hull on a lake, pines behind.
  BLOCKS scene (beats 1-8): two blocks standing on the floor (y 1478). LEFT = plain ICE, RIGHT = PYKRETE.
    Hammer comes DOWN from above (+y) onto the top face. Bullet flies LEFT -> RIGHT (+x) into the left face.
    Ice cracks from the top flaw straight DOWN to the floor, halves tip outward: left half rotates counter-clockwise
    about its bottom-left corner (negative cairo angle), right half clockwise about its bottom-right (positive).
    Heat (beat 8) comes from the warm air: wavy arrows point INTO the blocks from above and the sides.
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="ice-aircraft-carrier",
    title="In WWII, Britain planned an aircraft carrier made of ice 🧊 #Shorts",
    description=("Plain ice shatters. Freeze it with 14 % wood pulp and the fibres stop the cracks. "
                 "That was pykrete, the material of Project Habakkuk.\n\n"
                 "#Shorts #howthingswork #pykrete #history #engineering #cogwise"),
    hashtags=["Shorts", "howthingswork", "pykrete", "history", "engineering", "cogwise"],
    sources=[
        "https://en.wikipedia.org/wiki/Pykrete",
        "https://en.wikipedia.org/wiki/Project_Habakkuk",
        "https://www.cambridge.org/core/journals/journal-of-glaciology/article/description-of-the-iceberg-aircraft-carrier-and-the-bearing-of-the-mechanical-properties-of-frozen-log-pulp-upon-some-problems-of-glacier-run/BE12BCCE68FE5D9C307299A2F1F2DFC6",
        "https://99percentinvisible.org/article/project-habbakuk-britains-secret-ice-bergship-aircraft-carrier-project/",
        "https://www.chem.ucl.ac.uk/resources/history/people/goodeve_cf/pykrete.html",
        "https://scitechdaily.com/scientists-create-super-ice-thats-10-times-stronger-and-rivals-concrete-in-strength/",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("AN ICE CARRIER", "In World War Two, Britain planned an aircraft carrier made of ice.", None),
    ("PLAIN ICE", "Plain ice has a flaw: hit it hard, and it shatters.", None),
    ("THE SECRET · PYKRETE", "The fix: freeze it with wood pulp, fourteen percent by weight. That's pykrete.", None),
    ("1 · THE CRACK", "In plain ice, a crack starts at one tiny flaw and races straight through.", None),
    (None, "In pykrete, the crack hits a wood fibre and has to stop, or go around.", 'zoom'),
    ("2 · FIBRES HOLD", "The fibres also hold both halves together, so it dents instead of splitting.", None),
    ("BULLET TEST", "A rifle bullet shattered plain ice. In pykrete, it just left a small crater.", None),
    ("PULLED APART", "Wartime tests: over four times as strong as ice, pulled apart.", None),
    ("3 · SLOW MELT", "It melts slowly too: wet pulp on the surface acts like an insulating skin.", None),
    ("THE PLAN", "The ship: six hundred meters, two thousand feet long, chilled by pipes.", None),
    ("TEST HULL · ALBERTA", "An eighteen-meter, sixty-foot test hull of plain ice was built on a lake in Alberta.", None),
    ("SHELVED", "Then steel got easier to find, and planes flew farther. The ice ship was shelved.", None),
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
ICE = hexc('#e3f3f6'); ICE_D = hexc('#a8d4dc'); ICE_DD = hexc('#6fa9b4')
PYK = hexc('#ecdfc2'); PYK_D = hexc('#c9b58e'); FIB = hexc('#8a5a2b')
SEA = hexc('#2f7f8f'); SEA_L = hexc('#5fa7b2')
PINE = hexc('#3d6b52'); MOUNT = hexc('#c9c3d6')
STEELC = hexc('#8f989f')

# ---------------------------------------------------------------- scenes
def sc_ship(t):
    return max(win(t, -1, B(1) + 0.15, 0.3), win(t, B(9) - 0.15, B(10) + 0.15, 0.3), win(t, B(11) - 0.15, 999, 0.3))
def sc_lake(t): return win(t, B(10) - 0.15, B(11) + 0.15, 0.3)
def sc_blocks(t): return win(t, B(1) - 0.15, B(9) + 0.15, 0.3)

# ---------------------------------------------------------------- blocks geometry
FY = 1478                     # floor top (blocks stand on it)
BH = 620                      # block height
IX0, IX1 = 70, 500            # ice block x
PX0, PX1 = 580, 1010          # pykrete block x
BY0 = FY - BH                 # top face

rnd = random.Random(7)
FIBRES = []
for _ in range(300):
    x = rnd.uniform(PX0 + 14, PX1 - 14); y = rnd.uniform(BY0 + 14, FY - 14)
    a = rnd.uniform(0, math.pi); L = rnd.uniform(16, 34)
    FIBRES.append((x, y, a, L))

# ice crack: from the flaw on the top face straight down to the floor (slight zigzag)
CRACK = [(285, BY0), (299, BY0 + 85), (273, BY0 + 185), (303, BY0 + 290), (277, BY0 + 400),
         (305, BY0 + 510), (287, FY)]

def crack_partial(pts, p):
    """polyline cut at fraction p of its length"""
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(segs) * clamp(p); out = [pts[0]]
    for (a, b), s in zip(zip(pts, pts[1:]), segs):
        if L >= s: out.append(b); L -= s
        else:
            out.append((a[0] + (b[0] - a[0]) * L / s, a[1] + (b[1] - a[1]) * L / s)); break
    return out

def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()

def ice_texture(ctx, x0, y0, x1, y1, a):
    for k in range(4):
        y = y0 + 50 + k * (y1 - y0 - 80) / 3
        ctx.move_to(x0 + 30 + k * 12, y); ctx.line_to(x0 + 90 + k * 12, y - 18)
        setc(ctx, WHITE, 0.8 * a); ctx.set_line_width(5); ctx.stroke()

# ice events: (start, kind) -> each event resets the block at its beat start
HIT1 = B(1) + 1.0             # hammer hits ice, shatters
CR3 = B(3) + 0.6              # crack runs straight through (slow, highlighted)
HIT5 = B(5) + 0.9             # hammer hits pykrete: dent, fibres bridge
SHOT_I = B(6) + 0.8           # bullet into ice
SHOT_P = B(6) + 3.2           # bullet into pykrete

def ice_state(t):
    """returns (crack progress 0..1, split 0..1, shards 0..1)"""
    if B(1) <= t < B(2):
        cp = ramp(t, HIT1, 0.25); return cp, ramp(t, HIT1 + 0.25, 0.9), ramp(t, HIT1, 1.0)
    if B(3) <= t < B(4):
        return ramp(t, CR3 + 0.6, 2.2), 0.0, 0.0
    if B(4) <= t < B(5):
        return 1.0, 0.0, 0.0
    if B(6) <= t < B(7):
        cp = ramp(t, SHOT_I, 0.2); return cp, ramp(t, SHOT_I + 0.2, 0.8), ramp(t, SHOT_I, 1.0)
    return 0.0, 0.0, 0.0

def melt(t):
    return ramp(t, B(8) + 0.6, B(9) - B(8) - 0.9) if B(8) <= t < B(9) + 0.2 else 0.0

def draw_ice(ctx, t, a):
    cp, sp, sh = ice_state(t)
    tilt = 0.22 if t < B(2) else 0.07          # bullet beat: halves barely tip (pykrete stays visible)
    m = melt(t)
    top = BY0 + 130 * m                       # melting: plain ice loses height fast
    x0, x1 = IX0 + 18 * m, IX1 - 18 * m
    if sp <= 0:
        rrect(ctx, x0, top, x1 - x0, FY - top, 10 - 4 * m); fill_stroke(ctx, ICE, lw=5, alpha=a)
        ice_texture(ctx, x0, top, x1, FY, a)
        if cp > 0:
            pts = crack_partial(CRACK, cp)
            ctx.move_to(*pts[0])
            for p in pts[1:]: ctx.line_to(*p)
            setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
        if m > 0:                            # puddle + drips
            ctx.save(); ctx.translate((x0 + x1) / 2, FY + 2); ctx.scale(215 + 60 * m, 14)
            ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore(); setc(ctx, ICE_D, a * m); ctx.fill()
            for k in range(3):
                ph = (t * 1.3 + k * 0.33) % 1
                xx = x0 + 6 if k != 1 else x1 - 6
                yy = top + 60 + ph * (FY - top - 80) + k * 30
                ctx.arc(xx, min(yy, FY - 10), 7, 0, 2 * math.pi); setc(ctx, ICE_DD, a * m); ctx.fill()
        return
    # split: two halves tip outward, shards fly
    L = [(IX0, BY0)] + CRACK + [(IX0, FY)]
    R = [(IX1, BY0), (IX1, FY)] + CRACK[::-1]
    ctx.save(); ctx.translate(IX0, FY); ctx.rotate(-tilt * sp); ctx.translate(-IX0 - 20 * sp, -FY)
    poly(ctx, L); fill_stroke(ctx, ICE, lw=5, alpha=a); ctx.restore()
    ctx.save(); ctx.translate(IX1, FY); ctx.rotate(tilt * sp); ctx.translate(-IX1 + 8 * sp, -FY)
    poly(ctx, R); fill_stroke(ctx, ICE, lw=5, alpha=a); ctx.restore()
    r2 = random.Random(3)
    for k in range(9):
        ang = -math.pi / 2 + r2.uniform(-1.2, 1.2); v = r2.uniform(180, 340)
        cx = 285 + math.cos(ang) * v * sh; cy = BY0 + 40 + math.sin(ang) * v * sh + 500 * sh * sh
        if cy > FY - 10: cy = FY - 10
        s = r2.uniform(10, 22)
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(sh * 6 + k)
        poly(ctx, [(-s, -s * 0.6), (s, -s * 0.2), (0, s)]); fill_stroke(ctx, ICE, lw=3, alpha=a * (1 - 0.3 * sh))
        ctx.restore()

def pyk_on(t):  # pykrete block visible (not in beat 1: plain ice alone)
    return 0.0 if t < B(2) - 0.1 else ramp(t, B(2) - 0.1, 0.5)

def draw_pyk(ctx, t, a):
    m = melt(t)
    top = BY0 + 25 * m                     # pykrete loses much less height
    rrect(ctx, PX0, top, PX1 - PX0, FY - top, 10); fill_stroke(ctx, PYK, lw=5, alpha=a)
    ctx.save(); rrect(ctx, PX0 + 3, top + 3, PX1 - PX0 - 6, FY - top - 6, 8); ctx.clip()
    for (x, y, an, L) in FIBRES:
        dx, dy = math.cos(an) * L / 2, math.sin(an) * L / 2
        ctx.move_to(x - dx, y - dy); ctx.line_to(x + dx, y + dy)
        setc(ctx, FIB, a * 0.9); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    if m > 0:                              # wet pulp skin on the surface (thickens as it melts)
        th = 6 + 22 * m
        ctx.rectangle(PX0, top, PX1 - PX0, th); ctx.rectangle(PX0, top, th, FY - top); ctx.rectangle(PX1 - th, top, th, FY - top)
        setc(ctx, FIB, a * 0.75 * clamp(m * 3)); ctx.fill()
    ctx.restore()
    # dent from the hammer (beat 5) + short arrested crack bridged by fibres
    d = ramp(t, HIT5, 0.2) if B(5) <= t < B(6) else 0.0
    if d > 0:
        cx = 795
        ctx.save(); ctx.translate(cx, BY0); ctx.scale(46, 18 * d); ctx.arc(0, 0, 1, 0, math.pi); ctx.restore()
        setc(ctx, PYK_D, a); ctx.fill_preserve(); setc(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()
        pts = crack_partial([(cx, BY0 + 18), (cx + 10, BY0 + 60), (cx - 6, BY0 + 105), (cx + 6, BY0 + 140)], ramp(t, HIT5, 0.5))
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
        bb = ramp(t, HIT5 + 0.6, 0.4)
        for yy in (BY0 + 45, BY0 + 85, BY0 + 125):   # fibres spanning the crack, holding both halves
            ctx.move_to(cx - 40, yy - 8); ctx.line_to(cx + 40, yy + 8)
            setc(ctx, MUSTARD, a * bb); ctx.set_line_width(13); ctx.stroke()
            ctx.move_to(cx - 40, yy - 8); ctx.line_to(cx + 40, yy + 8)
            setc(ctx, FIB, a * bb); ctx.set_line_width(6); ctx.stroke()
    # bullet crater on the LEFT face (bullet came from the left)
    c = ramp(t, SHOT_P, 0.12) if B(6) <= t < B(7) else 0.0
    if c > 0:
        ctx.save(); ctx.translate(PX0, 1200); ctx.scale(22 * c, 34 * c); ctx.arc(0, 0, 1, -math.pi / 2, math.pi / 2); ctx.restore()
        setc(ctx, INK2, a); ctx.fill()
        rrect(ctx, PX0 - 14, 1194, 22, 12, 6); setc(ctx, STEELC, a); ctx.fill()

def hammer(ctx, t, x, hit, a):
    """hammer falls DOWN onto the top face at time `hit`, rebounds slightly"""
    k = t - (hit - 0.5)
    if k < 0 or k > 1.4: return
    y_hit = BY0 - 40
    if k < 0.5: y = y_hit - 260 * (1 - ease(k / 0.5)) ** 1.0
    else: y = y_hit - 60 * math.sin(clamp((k - 0.5) / 0.5) * math.pi / 2)
    al = a * (1 - ramp(k, 1.1, 0.3))
    rrect(ctx, x - 14, y - 300, 28, 280, 10); fill_stroke(ctx, hexc('#b07a45'), lw=4, alpha=al)
    rrect(ctx, x - 75, y - 40, 150, 80, 10); fill_stroke(ctx, STEELC, lw=5, alpha=al)
    if 0.5 <= k < 0.75:
        for s in (-1, 1):
            straight_arrow(ctx, x + s * 90, BY0 - 30, x + s * 150, BY0 - 70, RED, al, lw=5, head=10)

def bullet(ctx, t, x_stop, t0, a):
    k = (t - (t0 - 0.35)) / 0.35
    if k < 0 or k > 1: return
    x = 0 + (x_stop - 0) * k
    rrect(ctx, x - 30, 1194, 30, 12, 6); setc(ctx, STEELC, a); ctx.fill()
    for j in range(3):
        ctx.move_to(x - 40 - j * 26, 1200); ctx.line_to(x - 56 - j * 26, 1200)
        setc(ctx, INK2, a * 0.6); ctx.set_line_width(3); ctx.stroke()

def strength_bars(ctx, t, a):
    if a <= 0: return
    x0 = 40; y = 470
    text_c(ctx, "PULLING STRENGTH", 540, 410, 34, INK, True, 2, a)
    for k, (lab, val, sub, col) in enumerate([("ICE", 1.1, "1.1 MPa · 160 psi", ICE_DD),
                                              ("PYKRETE", 4.8, "4.8 MPa · 700 psi", FIB)]):
        yy = y + 40 + k * 120
        grow = ramp(t, B(7) + 0.4 + k * 0.6, 0.8)
        w = 115 * val * grow
        text_c(ctx, lab, x0 + 70, yy + 40, 28, INK, True, 1, a)
        rrect(ctx, x0 + 150, yy, max(w, 1), 60, 8); fill_stroke(ctx, col, lw=3, alpha=a)
        text_c(ctx, sub, x0 + 150 + 115 * val + 130, yy + 40, 27, INK, True, 0, a * grow)
    # pull arrows on both blocks: outward on each side
    for (x0b, x1b) in ((IX0, IX1), (PX0, PX1)):
        straight_arrow(ctx, x0b - 2, 1200, x0b - 36, 1200, RED, a, lw=6, head=11)
        straight_arrow(ctx, x1b + 2, 1200, x1b + 36, 1200, RED, a, lw=6, head=11)

def blocks_scene(ctx, t, a):
    if a <= 0: return
    draw_ice(ctx, t, a)
    pa = a * pyk_on(t)
    if pa > 0: draw_pyk(ctx, t, pa)
    hammer(ctx, t, 285, HIT1, a)
    hammer(ctx, t, 795, HIT5, a)
    if B(6) <= t < B(7):
        bullet(ctx, t, IX0, SHOT_I, a)
        bullet(ctx, t, PX0, SHOT_P, a)
    # heat from the warm air goes INTO the blocks (beat 8)
    h = bw(t, 8)
    if h > 0:
        for xx in (190, 380, 700, 890):
            wavy_arrow(ctx, xx, BY0 - 190, xx, BY0 - 30, t, RED, h * 0.85, amp=8, lw=5, head=12)
    strength_bars(ctx, t, bw(t, 7))
    text_c(ctx, "PLAIN ICE", (IX0 + IX1) / 2, 1585, 34, TEAL_L, True, 3, a)
    text_c(ctx, "PYKRETE", (PX0 + PX1) / 2, 1585, 34, MUSTARD, True, 3, a * pyk_on(t))

# ---------------------------------------------------------------- ship
SEAY = 1010
def sea(ctx, t, a, y=SEAY):
    ctx.rectangle(0, y, 1080, 1478 - y); setc(ctx, SEA, a); ctx.fill()
    ctx.move_to(0, y)
    for x in range(0, 1081, 20):
        ctx.line_to(x, y + 8 * math.sin(x / 50 + t * 2))
    setc(ctx, SEA_L, a); ctx.set_line_width(5); ctx.stroke()

def plane(ctx, x, y, s, a):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -60, -14, 120, 26, 12); fill_stroke(ctx, STEELC, lw=4, alpha=a)      # fuselage (nose at +x)
    poly(ctx, [(-10, -2), (25, -2), (5, 30), (-25, 30)]); fill_stroke(ctx, STEELC, lw=4, alpha=a)  # wing
    poly(ctx, [(-60, -12), (-48, -40), (-40, -12)]); fill_stroke(ctx, STEELC, lw=4, alpha=a)      # tail fin (up)
    ctx.move_to(62, -24); ctx.line_to(62, 24); setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()  # propeller
    ctx.restore()

def ship(ctx, t, a):
    if a <= 0: return
    bob = 6 * math.sin(t * 1.4)
    x0, x1 = 60, 1020
    top = 760 + bob; bot = 1450 + bob
    # ice hull: blocky iceberg-ship, mostly under water
    pts = [(x0 + 40, top), (x1 - 10, top), (x1, top + 60), (x1 - 40, bot), (x0 + 80, bot), (x0, top + 90)]
    poly(ctx, pts); fill_stroke(ctx, ICE, lw=6, alpha=a)
    for k in range(1, 6):                      # block joints
        xx = x0 + k * (x1 - x0) / 6
        ctx.move_to(xx, top + 6); ctx.line_to(xx - 10, bot - 6); setc(ctx, ICE_D, a); ctx.set_line_width(3); ctx.stroke()
    ice_texture(ctx, x0 + 60, top, x0 + 300, top + 300, a)
    # flat deck + island
    ctx.rectangle(x0 + 40, top - 14, x1 - x0 - 50, 14); fill_stroke(ctx, ICE_D, lw=4, alpha=a)
    rrect(ctx, 760, top - 110, 90, 96, 6); fill_stroke(ctx, ICE_D, lw=4, alpha=a)
    plane(ctx, 330, top - 46, 1.0, a); plane(ctx, 560, top - 46, 1.0, a)
    # pipes (beat 9): refrigeration loop inside the hull, cold brine flowing
    p = bw(t, 9) * ramp(t, B(9) + 1.6, 0.6)
    if p > 0:
        ys = [top + 120 + k * 70 for k in range(5)]
        ctx.move_to(x0 + 110, ys[0])
        for k, y in enumerate(ys):
            xa, xb = (x0 + 110, x1 - 120) if k % 2 == 0 else (x1 - 120, x0 + 110)
            ctx.line_to(xb, y)
            if k < len(ys) - 1: ctx.line_to(xb, ys[k + 1])
        setc(ctx, TEAL, a * p); ctx.set_line_width(9); ctx.stroke()
        for j in range(16):
            u = ((t * 0.08) + j / 16) % 1
            k = int(u * 5); f = u * 5 - k
            xa, xb = (x0 + 110, x1 - 120) if k % 2 == 0 else (x1 - 120, x0 + 110)
            ctx.arc(xa + (xb - xa) * f, ys[k], 7, 0, 2 * math.pi); setc(ctx, TEAL_L, a * p); ctx.fill()
    sea(ctx, t, a * 0.78)

def lake(ctx, t, a):
    if a <= 0: return
    # mountains + pines behind the lake
    poly(ctx, [(0, 1000), (250, 700), (480, 1000)]); fill_stroke(ctx, MOUNT, lw=4, alpha=a)
    poly(ctx, [(380, 1000), (700, 620), (1080, 1000)]); fill_stroke(ctx, MOUNT, lw=4, alpha=a)
    for (x, h) in ((90, 170), (170, 220), (900, 200), (990, 160)):
        poly(ctx, [(x, 1000 - h), (x - 45, 1010), (x + 45, 1010)]); fill_stroke(ctx, PINE, lw=4, alpha=a)
    bob = 4 * math.sin(t * 1.4)
    # small test hull of plain ice, motor hut on top
    hx0, hx1 = 290, 790; top = 1000 + bob
    poly(ctx, [(hx0, top), (hx1, top), (hx1 - 20, top + 230), (hx0 + 20, top + 230)]); fill_stroke(ctx, ICE, lw=5, alpha=a)
    ice_texture(ctx, hx0 + 20, top, hx0 + 200, top + 200, a)
    rrect(ctx, 470, top - 90, 140, 90, 6); fill_stroke(ctx, FILL3, lw=4, alpha=a)
    poly(ctx, [(460, top - 90), (540, top - 140), (620, top - 90)]); fill_stroke(ctx, RED, lw=4, alpha=a)
    sea(ctx, t, a * 0.7, y=1090)
    straight_arrow(ctx, hx0 + 40, 1300, hx0, 1300, INK, a, lw=4, head=10)
    straight_arrow(ctx, hx1 - 40, 1300, hx1, 1300, INK, a, lw=4, head=10)
    ctx.move_to(hx0 + 40, 1300); ctx.line_to(hx1 - 40, 1300); setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
    text_c(ctx, "18 m · 60 ft", (hx0 + hx1) / 2, 1360, 32, CREAM, True, 1, a)

def overlays(ctx, t):
    a = bw(t, 0)
    if a > 0:
        tag(ctx, "HULL OF ICE", 540, 930, TEAL, a * ramp(t, 0.2, 0.3), 30)
    a = bw(t, 1)
    if a > 0:
        highlight(ctx, 300, BY0 + 10, 80, 40, RED, a * ramp(t, B(1) + 0.2, 0.3), t)
        tag(ctx, "SHATTERS", 300, BY0 - 330, RED, a * ramp(t, HIT1 + 0.2, 0.3), 30)
    a = bw(t, 2)
    if a > 0:
        tag(ctx, "14 % WOOD PULP", (PX0 + PX1) / 2, BY0 - 120, FIB, a, 28)
        tag(ctx, "86 % WATER · FROZEN", (PX0 + PX1) / 2, BY0 - 55, TEAL, a * ramp(t, B(2) + 0.8, 0.3), 24)
        highlight(ctx, (PX0 + PX1) / 2, (BY0 + FY) / 2, 200, 250, MUSTARD, a, t)
    a = bw(t, 3)
    if a > 0:
        highlight(ctx, 300, BY0 + 4, 36, 22, RED, a, t)
        tag(ctx, "TINY FLAW", 300, BY0 - 60, RED, a, 26)
        tag(ctx, "STRAIGHT THROUGH", 300, FY + 0 - 120, INK, a * ramp(t, CR3 + 2.0, 0.3), 22)
    a = bw(t, 5)
    if a > 0:
        tag(ctx, "DENTS · HOLDS", 780, BY0 - 330, FIB, a * ramp(t, HIT5 + 0.4, 0.3), 30)
        highlight(ctx, 780, BY0 + 80, 70, 90, MUSTARD, a * ramp(t, HIT5 + 0.6, 0.3), t)
    a = bw(t, 6)
    if a > 0:
        tag(ctx, "SHATTERED", 285, BY0 - 60, RED, a * ramp(t, SHOT_I + 0.2, 0.3), 26)
        tag(ctx, "SMALL CRATER", 795, BY0 - 60, FIB, a * ramp(t, SHOT_P + 0.2, 0.3), 26)
    a = bw(t, 8)
    if a > 0:
        tag(ctx, "MELTS FAST", 300, BY0 - 250, ICE_DD, a * ramp(t, B(8) + 1.5, 0.3), 24)
        tag(ctx, "PULP SKIN INSULATES", 780, BY0 - 250, FIB, a * ramp(t, B(8) + 2.2, 0.3), 24)
    a = bw(t, 9)
    if a > 0:
        y = 560
        straight_arrow(ctx, 540, y, 100, y, INK, a, lw=5, head=14); straight_arrow(ctx, 540, y, 1000, y, INK, a, lw=5, head=14)
        tag(ctx, "600 m · 2,000 ft", 540, y - 50, INK, a, 30)
        tag(ctx, "COOLING PIPES", 540, 1390, TEAL, a * ramp(t, B(9) + 1.8, 0.3), 26)
    a = bw(t, 10)
    if a > 0:
        tag(ctx, "PLAIN ICE · PATRICIA LAKE", 540, 560, TEAL, a, 26)
    a = bw(t, 11)
    if a > 0:
        k = ramp(t, B(11) + 2.6, 0.25)
        if k > 0:
            ctx.save(); ctx.translate(540, 850); ctx.rotate(-0.12); s = lerp(1.6, 1.0, k); ctx.scale(s, s)
            rrect(ctx, -230, -60, 460, 120, 12); setc(ctx, CREAM, 0.9 * k); ctx.fill_preserve()
            setc(ctx, RED, k); ctx.set_line_width(8); ctx.stroke()
            text_c(ctx, "SHELVED · 1943", 0, 22, 56, RED, True, 3, k)
            ctx.restore()
        u = ramp(t, B(11) + 1.0, 3.0)
        if 0 < u < 1:
            px = -80 + 1240 * u
            ctx.set_dash([10, 12]); ctx.move_to(-80, 470); ctx.line_to(px - 70, 470)
            setc(ctx, INK2, a * 0.6); ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])
            plane(ctx, px, 470, 1.1, a)
        tag(ctx, "STEEL EASIER TO FIND", 290, 380, INK, a * ramp(t, B(11) + 0.3, 0.3), 24)
        tag(ctx, "PLANES FLY FARTHER", 790, 380, INK, a * ramp(t, B(11) + 1.3, 0.3), 24)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    ship(ctx, t, sc_ship(t))
    lake(ctx, t, sc_lake(t))
    blocks_scene(ctx, t, sc_blocks(t))
    overlays(ctx, t)

SFX = [(0.3, 'pop'), (HIT1, 'click'), (B(2) + 0.3, 'pop'), (B(3) + 0.3, 'pop'), (HIT5, 'click'), (B(5) + 0.3, 'pop'),
       (SHOT_I, 'click'), (SHOT_P, 'click'), (B(7) + 0.3, 'pop'), (B(8) + 0.3, 'pop'), (B(9) + 0.3, 'pop'),
       (B(10) + 0.3, 'pop'), (B(11) + 2.6, 'click')]
HUM = []

CAMKEYS = [(0, 540, 900, 1.0), (B(5) + 0.1, 795, 1000, 1.45), (B(6) - 0.4, 540, 900, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.7)

# ---------------------------------------------------------------- card: crack meets a fibre (zoomed)
def card_zoom(ctx, t, lt, a):
    card_frame(ctx, "ZOOM · INSIDE PYKRETE", a, "THE FIBRE STOPS THE CRACK", FIB)
    x0, x1, y0, y1 = 130, 950, 260, 545
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 10); fill_stroke(ctx, ICE, lw=3, alpha=a)
    # wood fibre standing across the crack's path
    fx = 640
    rrect(ctx, fx - 16, y0 + 20, 32, y1 - y0 - 40, 14); fill_stroke(ctx, FIB, lw=3, alpha=a)
    for k in range(6):
        yy = y0 + 40 + k * 40
        ctx.move_to(fx - 8, yy); ctx.line_to(fx + 8, yy + 20); setc(ctx, hexc('#6a4220'), a); ctx.set_line_width(2); ctx.stroke()
    # crack runs LEFT -> RIGHT along the middle, reaches the fibre, then deflects along it and stops
    ym = (y0 + y1) / 2
    path = [(x0 + 10, ym), (250, ym - 14), (360, ym + 10), (470, ym - 8), (fx - 18, ym + 4),
            (fx - 22, ym - 50), (fx - 20, ym - 80)]
    p = ramp(lt, 0.4, 2.6)
    pts = crack_partial(path, p)
    ctx.move_to(*pts[0])
    for q in pts[1:]: ctx.line_to(*q)
    setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
    tip = pts[-1]
    ctx.arc(tip[0], tip[1], 9, 0, 2 * math.pi); setc(ctx, RED, a); ctx.fill()
    text_c(ctx, "CRACK", 230, ym - 40, 26, RED, True, 1, a * ramp(lt, 0.6, 0.3))
    straight_arrow(ctx, 290, ym - 48, 360, ym - 48, RED, a * ramp(lt, 0.6, 0.3), lw=4, head=9)
    if p >= 0.999:
        text_c(ctx, "STOPPED", fx + 140, ym - 60, 30, RED, True, 2, a * ramp(lt, 3.1, 0.3))
    text_c(ctx, "ICE", 880, y1 - 24, 24, ICE_DD, True, 2, a)
    text_c(ctx, "WOOD FIBRE", fx - 120, y1 - 24, 24, FIB, True, 1, a)

CARDS = {'zoom': card_zoom}
