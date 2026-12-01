"""Cogwise episode: Yank your seat belt and it freezes. Pull it slowly and it never does.
One idea: the WEBBING-sensitive lock of an emergency-locking retractor is a centrifugal clutch. A weighted arm rides
on the spool's toothed gear, held in by a small spring. A slow pull turns the spool gently: the spring wins, the arm
stays in. A yank spins the spool fast: the weight swings outward, catches a toothed ring around the gear, and that
ring shoves the red pawl into the gear teeth. (The second, vehicle-sensitive ball/pendulum sensor is left out.)

VIEW (screen coordinates, y grows DOWN): retractor seen from the side, front cover removed. The gear (annulus,
front) is bolted to the spool; the webbing roll is visible through its centre; the strap leaves the roll on the
RIGHT side and goes straight DOWN to the occupant. Pulling the strap down turns the spool CLOCKWISE on screen
= POSITIVE cairo angle (payout). The pawl sits at the LEFT of the gear, pivot above, tip pointing down into the
teeth. At the left of the gear, clockwise rotation moves the teeth UP, so each tooth's steep face is on its
upper (clockwise-leading) side and runs into the pawl tip from below: payout blocked, rewinding (CCW) free.
"""
import math, cairo
from cogwise.style import *

META = dict(
    slug="seatbelt-yank-lock",
    title="Yank your seat belt and it locks. Pull it slowly and it never does 🚗 #Shorts",
    description=("A slow pull slides right out. A yank flings a tiny weight outward, and the belt locks.\n\n"
                 "#Shorts #howthingswork #seatbelt #carsafety #cogwise"),
    hashtags=["Shorts", "howthingswork", "seatbelt", "carsafety", "cars", "cogwise"],
    sources=[
        "https://auto.howstuffworks.com/car-driving-safety/safety-regulatory-devices/seatbelt3.htm",
        "https://www.law.cornell.edu/cfr/text/49/571.209",
        "https://patents.google.com/patent/US5014926A/en",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("SLOW… THEN YANK", "Pull your seat belt slowly, it slides out. Yank it, and it locks.", None),
    ("THE SECRET", "That lock comes from a tiny weight inside, flung outward by speed.", None),
    ("THE REEL", "Open the reel by your shoulder: the belt is wound on a spool.", None),
    ("1 · THE GEAR", "Bolted to that spool is a steel gear with slanted teeth.", None),
    ("2 · THE PAWL", "Beside it waits a red pawl, a hook that can drop into those teeth.", None),
    ("3 · THE WEIGHT", "And riding on the gear is a weighted arm, held in by a small spring.", None),
    ("SLOW PULL", "Pull slowly: the spool turns gently, the spring wins, and the arm stays tucked in.", None),
    ("YANK", "Yank it: the spool spins fast, and the weight swings out, like a kid on a merry-go-round.", None),
    ("LOCKED", "It catches a toothed ring, and that ring shoves the red pawl into the gear. Locked.", None),
    (None, "By law, a sharp tug must lock it within twenty-five millimetres, one inch.", 'law'),
    ("LET GO", "Let the belt slide back: the weight and pawl drop free again.", None),
    ("SPEED = LOCK", "Slow pull, nothing moves. Fast yank, a flung weight locks your belt.", None),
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
STRAP = hexc('#3d4650'); STRAP_L = hexc('#66717c')
HOUSE = hexc('#e2d3b5')

# ---------------------------------------------------------------- geometry
C = (540, 800)
HUB, ROLL = 58, 132              # webbing roll radii
G_IN, G_ROOT, G_TIP = 140, 192, 215   # gear annulus inner radius, tooth root, tooth tip
NT = 16; STEP = 2 * math.pi / NT
RING_IN, RING_OUT = 236, 254     # lock ring (teal), internal bumps down to RING_IN - 9
PAWL_PIV = (C[0] - 240, C[1] - 150)
PAWL_TIP = (C[0] - 200, C[1] + 0)          # engaged tip: angle pi, radius 200
PAWL_OFF = 0.22                            # disengaged: tip swings LEFT (positive cairo rotation, pivot above)
FACE = math.pi - 0.05                      # world angle of the steep face when locked (just below the pawl tip)
RING_GAP = (math.pi + 0.18, math.pi + 0.52)   # ring is open where the pawl crosses it
RING_TURN = 0.10                           # ring rotation when dragged (clockwise)
FLY_R, FLY_SPAN = 163, 0.62                # flyweight pivot radius, angular length (trailing)

# ---------------------------------------------------------------- motion (precomputed)
DT = 1 / 120.0
# demos: (slow_start, yank_start, fly_out_start, fly_out_dur, ring_start, lock_t, release_t, yank_speed)
DEMOS = [
    (0.15, 2.35, 2.42, 0.22, 2.62, 2.85, B(2) + 0.15, 7.0),
    (B(6) + 0.2, B(7) + 0.25, B(7) + 0.9, B(8) - B(7) - 0.6, B(8) + 0.25, B(8) + 0.85, B(10) + 0.3, 2.6),
]
SLOW_W = 0.75
RETRACT = (-1.4, 0.9)    # rewind speed and duration after release

def _speed(t):
    for (s0, y0, f0, fd, r0, lk, rel, yw) in DEMOS:
        if s0 <= t < y0: return SLOW_W * ramp(t, s0, 0.3)
        if y0 <= t < rel: return yw          # spins until the pawl holds it (see the loop below)
        if rel <= t < rel + RETRACT[1]: return RETRACT[0] * (1 - ramp(t, rel + RETRACT[1] - 0.3, 0.3))
    return 0.0

_N = int((ST[-1] + 6) / DT) + 2
ANG = [0.0] * _N
_a = 0.0; _target = None; _locked_until = -1
for i in range(1, _N):
    t = i * DT
    w = _speed(t)
    hold = False
    for (s0, y0, f0, fd, r0, lk, rel, yw) in DEMOS:
        if lk <= t < rel:
            if _target is None or _locked_until != rel:
                # first aligned angle at or after the current angle
                base = FACE % STEP
                _target = base + math.ceil((_a - base) / STEP) * STEP
                _locked_until = rel
            hold = True
            _a = min(_a + w * DT, _target)
    if not hold:
        _a += w * DT
    ANG[i] = _a

def spool_angle(t):
    i = clamp(t / DT, 0, _N - 1)
    i0 = int(i); i1 = min(i0 + 1, _N - 1); f = i - i0
    return ANG[i0] * (1 - f) + ANG[i1] * f

def speed_now(t):
    return (spool_angle(t + 0.02) - spool_angle(t - 0.02)) / 0.04

# flyweight orientation: choose the swing sign that moves the free end OUTWARD
def _fly_points(alpha, beta):
    px, py = FLY_R * math.cos(alpha), FLY_R * math.sin(alpha)
    fe = (FLY_R * math.cos(alpha - FLY_SPAN), FLY_R * math.sin(alpha - FLY_SPAN))
    dx, dy = fe[0] - px, fe[1] - py
    c, s = math.cos(beta), math.sin(beta)
    return (px, py), (px + c * dx - s * dy, py + s * dx + c * dy)
_SIGN = 1 if math.hypot(*_fly_points(0, 0.3)[1]) > math.hypot(*_fly_points(0, -0.3)[1]) else -1
# swing angle at which the free end reaches the ring bumps (radius ~ RING_IN - 4)
FLY_MAX = 0.0
for _k in range(1, 200):
    _b = _SIGN * _k * 0.01
    if math.hypot(*_fly_points(0, _b)[1]) >= RING_IN - 4:
        FLY_MAX = _b; break

# park the flyweight upper-right while it is explained (beats 2-5)
ALPHA = -0.55 - spool_angle(B(5) + 1.0)

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    fly = 0.0; ring = 0.0; pawl = 0.0
    for (s0, y0, f0, fd, r0, lk, rel, yw) in DEMOS:
        back = ramp(t, rel, 0.45)
        fly = max(fly, ramp(t, f0, fd) * (1 - back))
        ring = max(ring, ramp(t, r0, 0.25) * (1 - back))
        pawl = max(pawl, ramp(t, r0 + 0.1, lk - r0 - 0.1) * (1 - back))
    # slow pull: the arm only twitches, the spring holds it
    if B(6) <= t < B(7) + 0.9:
        fly = max(fly, 0.06 * (0.5 + 0.5 * math.sin(t * 9)) * win(t, B(6) + 0.3, B(7) + 0.9, 0.3))
    s['fly'] = fly; s['ring'] = ring; s['pawl'] = pawl
    s['ang'] = spool_angle(t)
    s['lock_t'] = [d[5] for d in DEMOS]
    # pull arrow strength + label
    s['slow'] = max(win(t, 0.15, 2.35, 0.2), bw(t, 6))
    s['yank'] = max(win(t, 2.35, B(1), 0.2), win(t, B(7) + 0.2, B(8) + 1.0, 0.25))
    s['intro'] = win(t, 0.2, B(1) + 0.1, 0.3)
    for i, k in enumerate(['hook', 'secret', 'reel', 'gear', 'pawlb', 'weight', 'slowb', 'yankb', 'lockb',
                           'law', 'letgo', 'recap']):
        s[k] = bw(t, i)
    s['slowmo'] = bw(t, 7)
    return s

# ---------------------------------------------------------------- parts (world = screen coords)
def P(r, a): return (C[0] + r * math.cos(a), C[1] + r * math.sin(a))

def housing(ctx, s):
    rrect(ctx, C[0] - 320, C[1] - 320, 640, 650, 40); fill_stroke(ctx, HOUSE, lw=5)
    rrect(ctx, C[0] - 296, C[1] - 296, 592, 602, 30); fill_stroke(ctx, FILL2, lw=3)
    # hatching on the cut frame edge
    for x in range(int(C[0] - 316), int(C[0] + 316), 24):
        ctx.move_to(x, C[1] - 302); ctx.line_to(x + 10, C[1] - 316)
        setc(ctx, INK2, 0.5); ctx.set_line_width(2); ctx.stroke()
    # mounting bolts
    for dx, dy in ((-280, -280), (280, -280), (-280, 290), (280, 290)):
        ctx.arc(C[0] + dx, C[1] + dy, 11, 0, 2 * math.pi); fill_stroke(ctx, STEEL_D, lw=3)
    # strap slot at the bottom
    rrect(ctx, C[0] + ROLL - 30, C[1] + 318, 60, 24, 6); fill_stroke(ctx, STEEL_DD, lw=3)

def strap(ctx, t, s):
    a = s['ang']
    x0 = C[0] + ROLL
    # the hanging strap (drawn first; the gear hides its top part)
    ctx.rectangle(x0 - 22, C[1], 44, 1520 - C[1]); fill_stroke(ctx, STRAP, lw=4)
    off = (a * ROLL) % 60
    for k in range(-1, 14):
        y = C[1] + 30 + k * 60 + off
        if C[1] < y < 1500:
            ctx.move_to(x0 - 16, y); ctx.line_to(x0 + 16, y)
            setc(ctx, STRAP_L); ctx.set_line_width(3); ctx.stroke()
    # roll: layers of webbing
    ctx.arc(C[0], C[1], ROLL, 0, 2 * math.pi); fill_stroke(ctx, STRAP, lw=4)
    for r in range(HUB + 12, ROLL, 12):
        ctx.arc(C[0], C[1], r, 0, 2 * math.pi); setc(ctx, STRAP_L, 0.8); ctx.set_line_width(2); ctx.stroke()
    # stitch ticks that turn with the spool
    for k in range(6):
        ang = a + k * math.pi / 3
        ctx.move_to(*P(HUB + 8, ang)); ctx.line_to(*P(ROLL - 6, ang))
        setc(ctx, STRAP_L); ctx.set_line_width(3); ctx.stroke()
    ctx.arc(C[0], C[1], HUB, 0, 2 * math.pi); fill_stroke(ctx, STEEL, lw=4)
    ctx.arc(C[0], C[1], 16, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=3)

def gear(ctx, t, s):
    a = s['ang']
    hi = max(s['gear'], s['recap'] * 0.0)
    col = lerpc(STEEL, MUSTARD, 0.7 * hi)
    # toothed outline: radius rises slowly in the clockwise direction, then drops steeply
    pts = []
    for k in range(NT):
        a0 = a + k * STEP
        for j in range(7):
            u = j / 6 * 0.9
            pts.append(P(G_ROOT + (G_TIP - G_ROOT) * (u / 0.9), a0 + u * STEP))
        pts.append(P(G_TIP, a0 + 0.93 * STEP))
        pts.append(P(G_ROOT, a0 + STEP))
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()
    ctx.new_sub_path(); ctx.arc_negative(C[0], C[1], G_IN, 2 * math.pi, 0)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    setc(ctx, col); ctx.fill_preserve(); setc(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    # bolts that tie the gear to the spool
    for k in range(4):
        ctx.arc(*P((G_IN + G_ROOT) / 2 - 10, a + 0.4 + k * math.pi / 2), 7, 0, 2 * math.pi)
        fill_stroke(ctx, STEEL_D, lw=2)

def flyweight(ctx, t, s):
    a = s['ang']; al = ALPHA + a
    beta = FLY_MAX * s['fly']
    (px, py), (fx, fy) = _fly_points(al, beta)
    px += C[0]; py += C[1]; fx += C[0]; fy += C[1]
    # spring post (fixed on the gear) and spring to the free end
    post = P(G_IN + 8, al - FLY_SPAN * 0.55)
    n = 8
    for i in range(n + 1):
        u = i / n
        x = post[0] + (fx - post[0]) * u; y = post[1] + (fy - post[1]) * u
        nx, ny = -(fy - post[1]), (fx - post[0]); L = math.hypot(nx, ny) or 1
        o = (7 if i % 2 else -7) if 0 < i < n else 0
        (ctx.move_to if i == 0 else ctx.line_to)(x + o * nx / L, y + o * ny / L)
    setc(ctx, TEAL); ctx.set_line_width(3.5); ctx.stroke()
    ctx.arc(*post, 6, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=2)
    # arm: pivot -> free end, heavy round weight at the free end
    hi = max(s['weight'], s['secret'], s['yankb'])
    col = lerpc(MUSTARD, RED, 0.0)
    ctx.move_to(px, py); ctx.line_to(fx, fy)
    setc(ctx, INK); ctx.set_line_width(20); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke_preserve()
    setc(ctx, col); ctx.set_line_width(12); ctx.stroke()
    ctx.arc(fx, fy, 19, 0, 2 * math.pi); fill_stroke(ctx, col, lw=4)
    ctx.arc(px, py, 7, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=3)
    return (fx, fy)

def lock_ring(ctx, t, s):
    rot = RING_TURN * s['ring']
    g0, g1 = RING_GAP[1] + rot, RING_GAP[0] + 2 * math.pi + rot
    hi = max(s['lockb'], 0)
    col = lerpc(TEAL_L, TEAL, 0.4 + 0.6 * hi)
    ctx.arc(C[0], C[1], RING_OUT, g0, g1); ctx.arc_negative(C[0], C[1], RING_IN, g1, g0); ctx.close_path()
    fill_stroke(ctx, col, lw=3)
    # internal bumps
    k = 0
    a = g0 + 0.18
    while a < g1 - 0.1:
        ctx.move_to(*P(RING_IN, a - 0.05)); ctx.line_to(*P(RING_IN - 9, a)); ctx.line_to(*P(RING_IN, a + 0.03))
        fill_stroke(ctx, col, lw=2)
        a += 0.42
    return g0

def pawl(ctx, t, s, ring_end):
    th = PAWL_OFF * (1 - s['pawl'])
    hi = max(s['pawlb'], s['lockb'])
    col = lerpc(RED, hexc('#ff6a4d'), 0.3 * hi)
    ctx.save(); ctx.translate(*PAWL_PIV); ctx.rotate(th)
    tx, ty = PAWL_TIP[0] - PAWL_PIV[0], PAWL_TIP[1] - PAWL_PIV[1]
    L = math.hypot(tx, ty); ang = math.atan2(ty, tx)
    ctx.save(); ctx.rotate(ang)
    ctx.move_to(-20, -22); ctx.line_to(L * 0.55, -16); ctx.line_to(L + 4, -6); ctx.line_to(L + 2, 9)
    ctx.line_to(L * 0.55, 18); ctx.line_to(-20, 22); ctx.close_path()
    fill_stroke(ctx, col, lw=4)
    ctx.restore()
    # pin on the pawl, 40 % of the way to the tip
    pin = (0.4 * tx, 0.4 * ty)
    m = ctx.get_matrix()
    ctx.restore()
    pin_w = (PAWL_PIV[0] + math.cos(th) * pin[0] - math.sin(th) * pin[1],
             PAWL_PIV[1] + math.sin(th) * pin[0] + math.cos(th) * pin[1])
    # link from the ring's end to the pawl pin
    re = P((RING_IN + RING_OUT) / 2, ring_end)
    ctx.move_to(*re); ctx.line_to(*pin_w)
    setc(ctx, INK); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke_preserve()
    setc(ctx, TEAL); ctx.set_line_width(6); ctx.stroke()
    ctx.arc(*pin_w, 7, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=3)
    ctx.arc(*PAWL_PIV, 12, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=4)

def pull_arrow(ctx, t, s):
    x = C[0] + ROLL + 95
    sa, ya = s['slow'], s['yank']
    if sa > 0:
        straight_arrow(ctx, x, 1230, x, 1330, RED, sa, lw=8, head=14)
    if ya > 0:
        k = 1 + 0.08 * math.sin(t * 30) * (1 - s['pawl'])
        straight_arrow(ctx, x, 1180, x, 1180 + 190 * k, RED, ya, lw=16, head=24)

def speed_lines(ctx, t, s):
    w = speed_now(t)
    if w > 2.0:
        a = clamp((w - 2) / 3) * (1 - s['pawl'])
        for k in range(3):
            st = s['ang'] - 0.9 - k * 2.1
            ctx.arc(C[0], C[1], G_TIP + 6 + 0 * k, st, st + 0.8)
            setc(ctx, INK2, 0.6 * a); ctx.set_line_width(3); ctx.stroke()

def overlays(ctx, t, s, fe):
    a = s['intro']
    if a > 0:
        tag(ctx, "SEAT BELT REEL", 540, 420, INK, a, 28)
    a = s['slow']
    if a > 0: tag(ctx, "SLOW PULL", 905, 1280, RED, a, 26)
    a = s['yank']
    if a > 0: tag(ctx, "YANK!", 880, 1270, RED, a, 34)
    a = s['secret']
    if a > 0:
        highlight(ctx, fe[0], fe[1], 46, 46, RED, a, t)
        tag(ctx, "FLUNG WEIGHT", fe[0] + 40, fe[1] - 80, RED, a, 26)
    a = s['reel']
    if a > 0:
        highlight(ctx, C[0], C[1], ROLL + 10, ROLL + 10, TEAL, a, t)
        tag(ctx, "SPOOL", C[0], C[1], TEAL, a, 26)
        tag(ctx, "BELT", C[0] + ROLL + 110, 1200, INK, a, 26)
    a = s['gear']
    if a > 0:
        highlight(ctx, *P(G_TIP - 10, -0.3 + math.pi), 60, 60, MUSTARD, a, t)
        tag(ctx, "1 · TOOTHED GEAR", 300, 1180, INK, a, 26)
    a = s['pawlb']
    if a > 0:
        highlight(ctx, PAWL_PIV[0] + 20, PAWL_PIV[1] + 75, 45, 105, RED, a, t)
        tag(ctx, "2 · PAWL", 200, 560, RED, a, 28)
    a = s['weight']
    if a > 0:
        highlight(ctx, fe[0], fe[1], 40, 40, MUSTARD, a, t)
        tag(ctx, "3 · WEIGHTED ARM", 790, 470, INK, a, 26)
        tag(ctx, "SPRING", fe[0] - 10, fe[1] + 95, TEAL, a, 22)
    a = s['slowb']
    if a > 0:
        tag(ctx, "SPRING WINS", 790, 470, TEAL, a, 26)
    a = s['yankb']
    if a > 0:
        tag(ctx, "SLOW MOTION", 540, 420, INK2, a, 24)
        tag(ctx, "WEIGHT SWINGS OUT", 300, 1180, RED, a * clamp(s['fly'] * 2), 24)
    a = s['lockb']
    if a > 0:
        tag(ctx, "TOOTHED RING", 790, 470, TEAL, a, 26)
        tag(ctx, "PAWL IN THE TEETH", 250, 1180, RED, a * s['pawl'], 24)
    a = s['letgo']
    if a > 0:
        tag(ctx, "WEIGHT DROPS BACK", 790, 470, INK, a, 24)
        tag(ctx, "PAWL LIFTS", 200, 560, RED, a, 24)
    a = s['recap']
    if a > 0:
        tag(ctx, "SLOW = FREE", 300, 1180, TEAL, a, 26)
        tag(ctx, "FAST = LOCKED", 790, 470, RED, a, 26)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    m = ctx.get_matrix(); ctx.identity_matrix()
    ctx.rectangle(0, 290, 1080, 1210); ctx.clip(); ctx.set_matrix(m)
    housing(ctx, s)
    strap(ctx, t, s)
    gear(ctx, t, s)
    ring_end = lock_ring(ctx, t, s)
    fe = flyweight(ctx, t, s)
    pawl(ctx, t, s, ring_end)
    speed_lines(ctx, t, s)
    pull_arrow(ctx, t, s)
    overlays(ctx, t, s, fe)

def _fly_world(t):
    a = spool_angle(t) + ALPHA
    return _fly_points(a, 0)[1]

CAMKEYS = [(0, 540, 880, 1.0), (B(2), 540, 860, 1.0), (B(3), 420, 800, 1.2), (B(4), 380, 760, 1.3),
           (B(5), 600, 720, 1.3), (B(6), 540, 900, 1.0), (B(8), 440, 790, 1.15), (B(10), 540, 880, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

def draw_hud(ctx, t, E):
    s = state(t)
    for lk in s['lock_t']:
        pop_word(ctx, "LOCKED!", t - lk, 1.1, RED, cx=540, cy=360, size=110)

SFX = [(0.3, 'pop'), (2.85, 'click'), (B(1) + 0.3, 'pop'), (B(2) + 0.3, 'pop'), (B(3) + 0.3, 'pop'),
       (B(4) + 0.3, 'pop'), (B(5) + 0.3, 'pop'), (B(6) + 0.3, 'pop'), (B(7) + 0.3, 'pop'),
       (B(8) + 0.85, 'click'), (B(10) + 0.3, 'pop'), (B(11) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_law(ctx, t, lt, a):
    card_frame(ctx, "US SAFETY RULE · FMVSS 209", a, "SHARP TUG: LOCKED WITHIN 25 mm · 1 in", RED)
    # a strap with a ruler: the strap moves out, then stops at 25 mm
    k = ease(clamp((lt - 0.3) / 0.6))
    x0, y0 = 200, 360
    scale = 18.0                              # px per mm (exaggerated ruler)
    L = 25 * scale * k
    ctx.rectangle(x0, y0 - 28, 140 + L, 56); fill_stroke(ctx, STRAP, lw=4, alpha=a)
    for xx in range(int(x0 + 20), int(x0 + 140 + L), 40):
        ctx.move_to(xx, y0 - 20); ctx.line_to(xx, y0 + 20); setc(ctx, STRAP_L, a); ctx.set_line_width(3); ctx.stroke()
    # ruler below
    ry = y0 + 70
    ctx.move_to(x0 + 140, ry); ctx.line_to(x0 + 140 + 25 * scale, ry); setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
    for mm in range(0, 26, 5):
        x = x0 + 140 + mm * scale
        ctx.move_to(x, ry - (16 if mm % 25 == 0 else 9)); ctx.line_to(x, ry + (16 if mm % 25 == 0 else 9))
        setc(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()
    text_c(ctx, "0", x0 + 140, ry + 48, 26, INK, True, 1, a)
    text_c(ctx, "25 mm", x0 + 140 + 25 * scale, ry + 48, 26, RED, True, 1, a)
    if k >= 1:
        straight_arrow(ctx, x0 + 140 + L + 70, y0, x0 + 140 + L + 8, y0, RED, a, lw=7, head=13)
        text_c(ctx, "STOP", x0 + 140 + L + 115, y0 + 10, 30, RED, True, 1, a)

CARDS = {'law': card_law}
