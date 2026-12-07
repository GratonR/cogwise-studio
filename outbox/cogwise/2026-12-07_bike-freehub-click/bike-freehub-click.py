"""Cogwise episode: Your bike only clicks when you stop pedaling (pawl freehub).
One idea: the click is spring-loaded pawls skipping over the hub's ratchet teeth while the wheel overtakes the
freehub. Pedaling = pawls jammed against the steep faces (silent); coasting = pawls ride up each slope and snap.

VIEW (screen coordinates, y grows DOWN): rear hub cut open, seen from the DRIVE side, bike riding to the RIGHT.
Forward wheel rotation = CLOCKWISE on screen = POSITIVE cairo angle.
- Outer part = hub shell (turns with the wheel), its inner surface cut into 18 ratchet teeth.
  Going clockwise (+angle) along the inner surface, the radius grows slowly from R_TIP (tooth top) to R_ROOT
  (pocket floor) along a ramp, then a STEEP WALL brings it back to R_TIP.
  The wall faces counter-clockwise, so a pawl pushed clockwise (pedaling) jams against it.
- Inner part = freehub (driven by the chain), with 3 pawls at 120 deg. Each pawl pivots on the freehub and leans
  CLOCKWISE (tip ahead of the pivot); a spring pushes the tip OUTWARD into the teeth.
- Coasting: the shell turns clockwise faster than the freehub, so relative to the shell the pawl tips move
  counter-clockwise: up the ramp (pushed inward), off the edge, snap outward = click.
"""
import math, cairo
from cogwise.style import *

META = dict(
    slug="bike-freehub-click",
    title="Your bike only clicks when you stop pedaling 🚲 #Shorts",
    description=("The ticking is three spring-loaded pawls skipping over the teeth inside your rear hub.\n\n"
                 "#Shorts #howthingswork #bike #cycling #cogwise"),
    hashtags=["Shorts", "howthingswork", "bike", "cycling", "bikemechanic", "cogwise"],
    sources=[
        "https://www.sheldonbrown.com/freewheels.html",
        "https://www.bikeradar.com/advice/buyers-guides/freehubs",
        "https://www.gearpatrol.com/outdoors/bicycle-free-hub-sound-explained/",
        "https://www.parktool.com/blog/repair-help/freehub-service",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("ONLY WHEN YOU STOP", "Your bike only clicks when you stop pedaling. Pedal again, and it goes silent.", None),
    ("THE SECRET", "That ticking comes from tiny spring-loaded levers hidden inside the rear hub.", None),
    ("1 · TOOTHED RING", "The hub shell is lined with slanted teeth, all facing one way.", None),
    ("2 · PAWLS", "Inside sits the freehub, which your chain turns, carrying little hooks called pawls.", None),
    ("3 · SPRINGS", "A small spring pushes each pawl outward, so it always rubs on the teeth.", None),
    ("PEDAL = LOCKED", "Pedal, and the pawls jam against a tooth's steep face. The wheel must follow.", None),
    ("COAST", "Stop pedaling. The wheel keeps rolling forward, faster than the freehub.", None),
    ("CLICK!", "Now each pawl slides up a tooth's slope, then snaps down behind it: click.", None),
    (None, "That's why high-end hubs have more teeth: thirty-six means ten degrees of slack, seventy-two only five.", 'engage'),
    ("MORE TEETH = BUZZ", "More teeth also mean more clicks per turn, so the tick becomes a buzz.", None),
    (None, "Without this ratchet, your pedals would spin with the wheel on every descent.", 'fixie'),
    ("CLICK = COASTING", "Silence means you're driving the wheel. Clicking means it's rolling on its own.", None),
]
BEATS = [dict(dur=_d(c), title=ti, caption=c, card=k) for ti, c, k in _B]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)

ANCHOR = (540, 1460)

# ---------------------------------------------------------------- palette
STEEL = hexc('#cfd5d9'); STEEL_D = hexc('#8f989f'); STEEL_DD = hexc('#5f676d')
CAVITY = hexc('#f4efe4'); FREE_C = hexc('#9fd3cc'); PAWL_C = MUSTARD

# ---------------------------------------------------------------- geometry
HC = (540, 900)
N_T = 18
P = 2 * math.pi / N_T            # tooth pitch (20 deg)
R_TIP, R_ROOT = 232, 268         # ratchet: tooth top / pocket floor
R_SH = 330                       # shell outer radius
R_FL = 380                       # flange radius (spoke holes)
R_F = 178                        # freehub radius
R_AX = 46                        # axle
PIV_R = 150                      # pawl pivot radius
DELTA = math.radians(24)         # tip angle ahead of the pivot (clockwise)
EPS = 0.04 * P
TH0 = -math.pi / 2 + DELTA       # tip angle of pawl 0 at rest (top)
PHI0 = TH0 - (P - EPS)           # ring phase so the tips sit in pockets when rel = 0
RAMP = 0.8                       # part of the pitch that is ramp (rest = flat pocket floor)

def surf(w):
    """Inner radius of the shell at position w (0..P) after a wall, going clockwise."""
    return R_TIP + (R_ROOT - R_TIP) * min(1.0, w / (RAMP * P))

# ---------------------------------------------------------------- motion (integrated table)
DEG = math.pi / 180
def _phase(t):
    """returns (wheel speed rad/s, mode) ; mode 'coast' or 'pedal' ; freehub speed in coast = wf"""
    if t < 0.15: return 0.0, 'pedal', 0.0
    if t < 3.2: return 55 * DEG, 'coast', 0.0
    if t < B(1): return 55 * DEG, 'pedal', 0.0
    if t < B(5) + 0.4: return 0.0, 'pedal', 0.0
    if t < B(6) + 0.2: return 55 * DEG, 'pedal', 0.0
    if t < B(7):
        k = clamp((t - B(6) - 0.2) / 0.8)
        return 55 * DEG, 'coast', 55 * DEG * (1 - k)
    if t < B(9): return 22 * DEG, 'coast', 0.0
    if t < B(10): return 22 * DEG + 230 * DEG * ease(clamp((t - B(9) - 0.2) / 1.2)), 'coast', 0.0
    if t < B(11) + 0.2: return 0.0, 'pedal', 0.0
    if t < B(11) + 2.4: return 55 * DEG, 'pedal', 0.0
    if t < B(12): return 55 * DEG, 'coast', 0.0
    return 0.0, 'pedal', 0.0

DT = 1 / 240
_TAB = []          # (t, aR, rho)
_CLICKS = []
def _build():
    base = P - EPS                                 # rho values where the tips fall off a tooth edge (snap)
    aR, rho, t = 0.0, -EPS / 2, 0.0                # start locked: tips in the pockets, against the walls
    end = B(12) + 5
    while t <= end:
        _TAB.append((t, aR, rho))
        w, mode, wf = _phase(t)
        aR += w * DT
        if mode == 'coast':
            old = rho
            rho += (w - wf) * DT
            if math.floor((rho - base) / P) > math.floor((old - base) / P):
                _CLICKS.append(t)
        else:
            j = math.floor((rho - base - EPS / 2 + 1e-9) / P)
            target = base + j * P + EPS / 2
            rho = max(target, rho - 4.0 * DT)          # freehub catches up until the pawls hit the walls
        t += DT
_build()

def motion(t):
    i = int(clamp(t / DT, 0, len(_TAB) - 1))
    _, aR, rho = _TAB[i]
    return aR, aR - rho, rho

def last_click(t):
    lc = None
    for c in _CLICKS:
        if c <= t: lc = c
        else: break
    return lc

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    s['aR'], s['aF'], s['rho'] = motion(t)
    s['intro'] = win(t, 0.2, B(1), 0.3)
    s['secret'] = bw(t, 1)
    s['ring'] = bw(t, 2)
    s['pawls'] = bw(t, 3)
    s['springs'] = bw(t, 4)
    s['pedal'] = max(bw(t, 5), win(t, 3.3, B(1), 0.3))
    s['coast'] = bw(t, 6)
    s['click'] = bw(t, 7, 9)
    s['buzz'] = bw(t, 9)
    s['recap'] = bw(t, 11)
    s['recap_pedal'] = win(t, B(11) + 0.1, B(11) + 2.4, 0.3)
    s['recap_coast'] = win(t, B(11) + 2.4, B(12), 0.3)
    return s

# ---------------------------------------------------------------- drawing
def P2(r, a): return (HC[0] + r * math.cos(a), HC[1] + r * math.sin(a))

def shell(ctx, s):
    aR = s['aR']
    # spokes (stubs) leaving the flange
    for i in range(16):
        a = aR + i * 2 * math.pi / 16 + (0.12 if i % 2 else -0.12)
        x0, y0 = P2(R_FL - 18, aR + i * 2 * math.pi / 16)
        x1, y1 = P2(640, a)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); setc(ctx, INK2); ctx.set_line_width(5); ctx.stroke()
    # flange disc
    ctx.arc(*HC, R_FL, 0, 2 * math.pi); fill_stroke(ctx, STEEL_D, lw=5)
    for i in range(16):
        x, y = P2(R_FL - 18, aR + i * 2 * math.pi / 16)
        ctx.arc(x, y, 7, 0, 2 * math.pi); fill_stroke(ctx, CAVITY, lw=3)
    # shell body with ratchet teeth inside (even-odd)
    ctx.arc(*HC, R_SH, 0, 2 * math.pi); ctx.close_path()
    n = 18 * 24
    phi = PHI0 + aR
    pts = []
    for k in range(N_T):
        a0 = phi + k * P
        pts.append(P2(R_ROOT, a0)); pts.append(P2(R_TIP, a0))          # steep wall (at a0)
        for j in range(1, 13):
            w = P * j / 12
            pts.append(P2(surf(w), a0 + w))
    ctx.new_sub_path()
    for i, (x, y) in enumerate(pts): (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    hi = s['ring']
    setc(ctx, lerpc(STEEL, MUSTARD, 0.55 * hi)); ctx.fill_preserve()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    setc(ctx, INK); ctx.set_line_width(5); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    # hatching on the cut shell
    for k in range(48):
        a = aR + k * 2 * math.pi / 48
        x0, y0 = P2(R_ROOT + 14, a); x1, y1 = P2(R_SH - 10, a + 0.05)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); setc(ctx, STEEL_D, 0.7); ctx.set_line_width(2); ctx.stroke()

def cavity(ctx):
    ctx.arc(*HC, R_TIP - 2, 0, 2 * math.pi); setc(ctx, CAVITY); ctx.fill()

def pawl_geom(s, k):
    """pivot point, tip point, tip radius for pawl k."""
    aF, aR = s['aF'], s['aR']
    th_t = TH0 + aF + k * 2 * math.pi / 3
    w = (th_t - (PHI0 + aR)) % P
    rt = surf(w)
    piv = P2(PIV_R, th_t - DELTA)
    tip = P2(rt, th_t)
    return piv, tip, rt, th_t

def freehub(ctx, t, s):
    aF = s['aF']
    hi = s['pawls']
    ctx.arc(*HC, R_F, 0, 2 * math.pi); fill_stroke(ctx, lerpc(FREE_C, TEAL_L, 0.0), lw=5)
    # splines marks (where the cassette slides on), rotate with the freehub
    for i in range(12):
        a = aF + i * math.pi / 6
        x0, y0 = P2(R_AX + 30, a); x1, y1 = P2(R_AX + 52, a)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); setc(ctx, TEAL, 0.8); ctx.set_line_width(4); ctx.stroke()
    # pawl pockets
    for k in range(3):
        th = TH0 + aF + k * 2 * math.pi / 3
        ctx.move_to(*P2(PIV_R - 26, th - DELTA - 0.12))
        ctx.arc(HC[0], HC[1], R_F, th - DELTA - 0.12, th + 0.10)
        ctx.line_to(*P2(PIV_R - 4, th + 0.10))
        ctx.close_path(); setc(ctx, CAVITY); ctx.fill_preserve(); setc(ctx, INK); ctx.set_line_width(3); ctx.stroke()
    # axle
    ctx.arc(*HC, R_AX, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=4)
    ctx.arc(*HC, 16, 0, 2 * math.pi); fill_stroke(ctx, CAVITY, lw=3)

def spring_draw(ctx, x0, y0, x1, y1, a, col):
    n = 6; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    ctx.move_to(x0, y0)
    for i in range(1, 2 * n):
        f = i / (2 * n); amp = 9 if i % 2 else -9
        ctx.line_to(x0 + dx * f + nx * amp, y0 + dy * f + ny * amp)
    ctx.line_to(x1, y1)
    setc(ctx, INK, a); ctx.set_line_width(7); ctx.stroke_preserve()
    setc(ctx, col, a); ctx.set_line_width(3.5); ctx.stroke()

def pawls(ctx, t, s):
    hi_p = max(s['pawls'], s['click'], s['buzz'])
    hi_s = s['springs']
    for k in range(3):
        piv, tip, rt, th = pawl_geom(s, k)
        # spring: from the freehub (deeper, under the pawl's middle) up to the pawl's belly
        mid = ((piv[0] + tip[0]) / 2, (piv[1] + tip[1]) / 2)
        base = P2(PIV_R - 34, th - DELTA * 0.35)
        spring_draw(ctx, base[0], base[1], mid[0] + (HC[0] - mid[0]) * 0.06, mid[1] + (HC[1] - mid[1]) * 0.06, 1,
                    lerpc(TEAL, RED, hi_s))
        # pawl body: thick lever, tapering to the tip
        dx, dy = tip[0] - piv[0], tip[1] - piv[1]; L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        # make sure n points away from the hub centre (outer side)
        if (mid[0] - HC[0]) * nx + (mid[1] - HC[1]) * ny < 0: nx, ny = -nx, -ny
        ctx.move_to(piv[0] - nx * 16, piv[1] - ny * 16)
        ctx.line_to(tip[0] - nx * 2 - ux * 4, tip[1] - ny * 2 - uy * 4)
        ctx.line_to(tip[0] + ux * 3, tip[1] + uy * 3)
        ctx.line_to(tip[0] + nx * 4 - ux * 10, tip[1] + ny * 4 - uy * 10)
        ctx.line_to(piv[0] + nx * 16, piv[1] + ny * 16)
        ctx.arc(piv[0], piv[1], 16, math.atan2(ny, nx), math.atan2(ny, nx) + math.pi)
        ctx.close_path()
        fill_stroke(ctx, lerpc(PAWL_C, RED, 0.75 * hi_p), lw=4)
        ctx.arc(piv[0], piv[1], 6, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=2)

def curved_arrow(ctx, r, a0, a1, col, a, lw=8):
    if a <= 0: return
    if a1 > a0: ctx.arc(HC[0], HC[1], r, a0, a1 - 0.08)
    else: ctx.arc_negative(HC[0], HC[1], r, a0, a1 + 0.08)
    setc(ctx, col, a); ctx.set_line_width(lw); ctx.stroke()
    sgn = 1 if a1 > a0 else -1
    x0, y0 = P2(r, a1 - sgn * 0.14); x1, y1 = P2(r, a1)
    straight_arrow(ctx, x0, y0, x1, y1, col, a, lw=lw, head=18)

def click_marks(ctx, t, s):
    lc = last_click(t)
    if lc is None: return
    lt = t - lc
    if lt > 0.35: return
    k = 1 - lt / 0.35
    for kk in range(3):
        piv, tip, rt, th = pawl_geom(s, kk)
        for i in range(6):
            ang = th + i * math.pi / 3
            ctx.move_to(tip[0] + 12 * math.cos(ang), tip[1] + 12 * math.sin(ang))
            ctx.line_to(tip[0] + (26 + 30 * lt) * math.cos(ang), tip[1] + (26 + 30 * lt) * math.sin(ang))
            setc(ctx, RED, k); ctx.set_line_width(4); ctx.stroke()

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    m = ctx.get_matrix(); ctx.identity_matrix()
    ctx.rectangle(0, 290, 1080, 1210); ctx.clip(); ctx.set_matrix(m)
    shell(ctx, s)
    freehub(ctx, t, s)
    pawls(ctx, t, s)
    click_marks(ctx, t, s)
    # motion arrows
    wheel_a = max(s['coast'], s['click'] * 0.8, s['buzz'], s['recap_coast'], win(t, 0.2, 3.2, 0.3))
    curved_arrow(ctx, R_FL + 40, -2.2, -1.3, RED, wheel_a)
    ped_a = max(s['pedal'], s['recap_pedal'])
    curved_arrow(ctx, R_AX + 70, 0.6, 1.6, TEAL, ped_a)
    # highlights
    a = s['ring']
    if a > 0:
        piv, tip, rt, th = pawl_geom(s, 0)
        highlight(ctx, HC[0] + 120, HC[1] - 200, 90, 70, RED, a, t)
    a = s['pawls']
    if a > 0:
        piv, tip, rt, th = pawl_geom(s, 0)
        highlight(ctx, (piv[0] + tip[0]) / 2, (piv[1] + tip[1]) / 2, 85, 50, RED, a, t)
    a = s['springs']
    if a > 0:
        piv, tip, rt, th = pawl_geom(s, 0)
        b = P2(PIV_R - 20, th - DELTA * 0.4)
        highlight(ctx, b[0], b[1], 45, 45, TEAL, a, t)
    a = bw(t, 5)
    if a > 0:
        piv, tip, rt, th = pawl_geom(s, 0)
        straight_arrow(ctx, tip[0] - 60, tip[1] + 6, tip[0] - 6, tip[1] + 2, RED, a, lw=7, head=14)
    overlays(ctx, t, s)

def overlays(ctx, t, s):
    a = s['intro']
    if a > 0:
        tag(ctx, "REAR HUB, CUT OPEN", 540, 1420, INK, a, 28)
    a = s['secret']
    if a > 0:
        tag(ctx, "SPRING-LOADED LEVERS", 540, 1420, RED, a, 26)
    a = s['ring']
    if a > 0:
        tag(ctx, "1 · HUB SHELL TEETH", 760, 470, RED, a, 26)
        tag(ctx, "TURNS WITH THE WHEEL", 540, 1420, INK, a, 24)
    a = s['pawls']
    if a > 0:
        tag(ctx, "2 · PAWL", 330, 560, RED, a, 26)
        tag(ctx, "FREEHUB · CHAIN SIDE", 540, 1420, TEAL, a, 24)
    a = s['springs']
    if a > 0:
        tag(ctx, "3 · SPRING", 300, 640, TEAL, a, 26)
    a = bw(t, 5)
    if a > 0:
        tag(ctx, "JAMMED ON THE STEEP FACE", 540, 470, RED, a, 24)
        tag(ctx, "CHAIN DRIVES", 540, 1420, TEAL, a, 26)
    a = s['coast']
    if a > 0:
        tag(ctx, "WHEEL OVERTAKES", 300, 470, RED, a, 26)
        tag(ctx, "FREEHUB STOPS", 540, 1420, TEAL, a, 26)
    a = s['click']
    if a > 0:
        tag(ctx, "UP THE SLOPE… SNAP", 540, 470, RED, a, 26)
    a = s['buzz']
    if a > 0:
        tag(ctx, "TICK-TICK… BUZZ", 540, 470, RED, a, 26)
    a = s['recap_pedal']
    if a > 0:
        tag(ctx, "SILENCE = DRIVING", 540, 1420, TEAL, a, 28)
    a = s['recap_coast']
    if a > 0:
        tag(ctx, "CLICK = COASTING", 540, 1420, RED, a, 28)

CAMKEYS = [(0, 540, 900, 1.0), (B(2), 600, 760, 1.25), (B(3), 470, 760, 1.35), (B(5), 540, 800, 1.2),
           (B(7), 560, 720, 1.45), (B(9), 540, 900, 1.0), (B(11), 540, 900, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

def bike_icon(ctx, a):
    if a <= 0: return
    x, y = 790, 210
    rrect(ctx, x - 190, y - 70, 380, 150, 18); setc(ctx, CREAM, 0.95 * a); ctx.fill_preserve()
    setc(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()
    rw, fw = (x - 95, y + 20), (x + 95, y + 20)
    for c in (rw, fw):
        ctx.arc(c[0], c[1], 48, 0, 2 * math.pi); setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
    bb = (x - 5, y + 25)
    for p0, p1 in ((rw, bb), (bb, (x + 60, y - 30)), ((x - 30, y - 35), (x + 60, y - 30)), (rw, (x - 30, y - 35)),
                   ((x - 30, y - 35), bb), ((x + 60, y - 30), fw)):
        ctx.move_to(*p0); ctx.line_to(*p1); setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
    ctx.arc(rw[0], rw[1], 12, 0, 2 * math.pi); setc(ctx, RED, a); ctx.fill()
    ctx.arc(rw[0], rw[1], 22, 0, 2 * math.pi); setc(ctx, RED, a); ctx.set_line_width(3); ctx.stroke()

def draw_hud(ctx, t, E):
    s = state(t)
    bike_icon(ctx, win(t, B(1) + 0.1, B(2) + 0.6, 0.3))
    lc = last_click(t)
    in_click = (t < 3.2) or (B(7) <= t < B(9))
    if lc is not None and in_click and t - lc < 0.6:
        pop_word(ctx, "CLICK", t - lc, 0.6, RED, cx=260, cy=1290, size=90)

# click SFX: at most ~3 per second, none during the fast buzz (too dense)
def _sfx():
    out = [(0.25, 'pop')]
    last = -9
    for c in _CLICKS:
        if B(9) + 1.0 < c < B(10): continue
        if c - last >= 0.3:
            out.append((c, 'click')); last = c
    for i in (1, 2, 3, 4, 5, 6, 9, 11):
        out.append((B(i) + 0.3, 'pop'))
    return sorted(out)
SFX = _sfx()
HUM = []

# ---------------------------------------------------------------- cards
def mini_ring(ctx, cx, cy, n, r, a, rot):
    ctx.arc(cx, cy, r + 26, 0, 2 * math.pi); ctx.close_path()
    p = 2 * math.pi / n
    ctx.new_sub_path()
    for k in range(n):
        a0 = rot + k * p
        for j, (rr, f) in enumerate(((r + 12, 0), (r, 0), (r + 12, 0.8))):
            x, y = cx + rr * math.cos(a0 + f * p), cy + rr * math.sin(a0 + f * p)
            (ctx.move_to if (k == 0 and j == 0) else ctx.line_to)(x, y)
    ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); setc(ctx, STEEL, a); ctx.fill_preserve()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING); setc(ctx, INK, a); ctx.set_line_width(2.5); ctx.stroke()

def card_engage(ctx, t, lt, a):
    card_frame(ctx, "SLACK BEFORE IT BITES", a, "360° ÷ TEETH", RED)
    for cx, n, lab in ((320, 36, "36: 10°"), (760, 72, "72: 5°")):
        cy, r = 390, 100
        mini_ring(ctx, cx, cy, n, r, a, -math.pi / 2)
        # the slack wedge (one tooth pitch), pulsing
        p = 2 * math.pi / n
        k = 0.6 + 0.4 * math.sin(lt * 4)
        ctx.move_to(cx, cy); ctx.arc(cx, cy, r + 8, -math.pi / 2, -math.pi / 2 + p); ctx.close_path()
        setc(ctx, RED, a * k); ctx.fill()
        text_c(ctx, lab, cx, cy + 12, 40, INK, True, 1, a)

def card_fixie(ctx, t, lt, a):
    card_frame(ctx, "NO RATCHET = FIXED GEAR", a, "PEDALS TURN WHENEVER THE WHEEL TURNS", RED)
    wc, cc = (330, 400), (720, 410)
    rot = lt * 4.0
    ctx.arc(wc[0], wc[1], 120, 0, 2 * math.pi); setc(ctx, INK, a); ctx.set_line_width(8); ctx.stroke()
    for i in range(8):
        ang = rot + i * math.pi / 4
        ctx.move_to(*wc); ctx.line_to(wc[0] + 116 * math.cos(ang), wc[1] + 116 * math.sin(ang))
        setc(ctx, INK2, a); ctx.set_line_width(3); ctx.stroke()
    ctx.arc(wc[0], wc[1], 26, 0, 2 * math.pi); fill_stroke(ctx, RED, lw=3, alpha=a)
    # chain
    for sgn in (-1, 1):
        ctx.move_to(wc[0], wc[1] + sgn * 26); ctx.line_to(cc[0], cc[1] + sgn * 50)
        setc(ctx, INK2, a); ctx.set_line_width(4); ctx.stroke()
    gear(ctx, cc[0], cc[1], 54, 46, 16, 14, MUSTARD, lw=3, rot=rot * 0.5)
    ang = rot * 0.5
    x1, y1 = cc[0] + 110 * math.cos(ang), cc[1] + 110 * math.sin(ang)
    ctx.move_to(*cc); ctx.line_to(x1, y1); setc(ctx, INK, a); ctx.set_line_width(14); ctx.stroke()
    rrect(ctx, x1 - 30, y1 - 10, 60, 20, 6); fill_stroke(ctx, RED, lw=3, alpha=a)

CARDS = {'engage': card_engage, 'fixie': card_fixie}
