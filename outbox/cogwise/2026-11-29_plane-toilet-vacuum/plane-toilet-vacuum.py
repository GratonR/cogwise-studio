"""Cogwise episode: A plane toilet flushes by borrowing the sky.
One idea: the bowl is (almost) dry; a flap valve separates it from a pipe that leads to a waste tank
VENTED TO THE OUTSIDE. At cruise the outside air has ~1/3 of the cabin pressure (≈ 23 kPa vs ≈ 75 kPa),
so opening the flap lets the cabin air rush toward the thin air and drive everything into the tank.
On the ground a pump (vacuum generator) makes the suction instead. Waste stays in the tank (never dumped).

VIEW (screen coordinates, y grows DOWN): longitudinal cut-away of the lower fuselage.
  - cabin (lavatory) on top, y 320..1000 ; floor beam y 1000..1030 ; belly y 1030..1360 ;
    fuselage skin y 1360..1390 ; OUTSIDE (sky, thin air) below, y 1390..1500.
  - bowl on the LEFT (x 170..430), flap valve at its outlet (y 900), hinge on the LEFT edge,
    opens by rotating CLOCKWISE (positive angle in cairo = swings DOWN into the pipe).
  - pipe: down through the floor, then RIGHT with two bends, into the tank at the back (RIGHT, x 700..960).
  - vent: from the tank top, right, then DOWN through the skin to the sky.
  Flow when flushing: cabin -> bowl (down) -> pipe (down, then right) -> tank -> vent -> sky (down).
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="plane-toilet-vacuum",
    title="A plane toilet flushes by borrowing the sky ✈️ #Shorts",
    description=("Barely a splash of water up there. The thin air outside does the pulling.\n\n"
                 "#Shorts #howthingswork #aviation #planes #cogwise"),
    hashtags=["Shorts", "howthingswork", "aviation", "planes", "engineering", "cogwise"],
    sources=[
        "https://www.popsci.com/science/how-do-airplane-toilets-work/",
        "https://thepointsguy.com/news/how-airplane-toilets-work/",
        "https://science.howstuffworks.com/transport/flight/modern/question314.htm",
        "https://en.wikipedia.org/wiki/Aircraft_toilet",
        "https://patents.google.com/patent/US11123677B2",
    ],
)

BEATS = [
    dict(dur=4.8, title="IT BORROWS THE SKY", caption="Your plane toilet barely uses any water. It borrows the sky."),
    dict(dur=5.6, title="THE SECRET: THIN AIR", caption="The secret: that loud whoosh is the thin air outside, pulling on the bowl."),
    dict(dur=6.2, title=None, caption="At home, a bowl of water does the work. On a plane, it would slosh everywhere.", card='slosh'),
    dict(dur=4.6, title="1 · A DRY BOWL", caption="So the bowl stays almost dry, with a slippery, nonstick coating."),
    dict(dur=5.2, title="2 · THE FLAP VALVE", caption="Under it, a flap valve seals the bowl off from a narrow pipe."),
    dict(dur=6.2, title="3 · A VENTED TANK", caption="The pipe winds back to a waste tank, and the tank is vented to the outside."),
    dict(dur=5.6, title="CABIN VS OUTSIDE", caption="Up at cruise, the air outside has about a third of the cabin's pressure."),
    dict(dur=5.6, title="PRESS FLUSH", caption="Press flush, the flap swings open, and cabin air rushes toward that thin air."),
    dict(dur=5.6, title="ONE LOUD GULP", caption="It drives everything down the pipe and into the tank in one loud gulp."),
    dict(dur=6.0, title="ONLY AIR ESCAPES", caption="In the tank, a separator spins it: the waste stays, only air escapes."),
    dict(dur=6.4, title=None, caption="On the ground, there's no thin air to borrow, so a pump makes the suction instead.", card='ground'),
    dict(dur=4.8, title="FLAP + PIPE + SKY", caption="Plane toilet: one flap, one pipe, and the sky doing the pulling."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)

ANCHOR = (540, 1460)

# ---------------------------------------------------------------- palette
CABIN_C = hexc('#f7efdf'); BELLY_C = hexc('#e9dcc0'); SKIN = hexc('#9aa3ab'); SKIN_D = hexc('#6e767d')
SKY_T = hexc('#3f7fae'); SKY_B = hexc('#8fc0dc')
STEEL = hexc('#d9dde0'); STEEL_D = hexc('#9aa3ab'); BOWL_C = hexc('#f4f6f6')
WASTE = hexc('#8a6a3a'); PIPE_C = hexc('#cfd5d9')

# ---------------------------------------------------------------- geometry
FLOOR0, FLOOR1 = 1000, 1030
SKIN0, SKIN1 = 1360, 1390
RIM_Y, OUT_Y = 650, 900                    # bowl rim / outlet height
RIM_L, RIM_R = 170, 430
OUT_L, OUT_R = 274, 326                    # outlet (flap) width
TANK = (700, 1080, 260, 250)               # x, y, w, h
PIPE_W = 44
PIPE = [(300, OUT_Y + 6), (300, 1150), (420, 1150), (470, 1100), (540, 1100), (590, 1150), (700, 1150)]
VENT = [(930, 1080), (930, 1050), (1010, 1050), (1010, SKIN1 + 6)]
FLUSH_BTN = (520, 700)

def path_pt(pts, u):
    """point at fraction u (0..1) along a polyline"""
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    d = clamp(u) * sum(L)
    for i, l in enumerate(L):
        if d <= l or i == len(L) - 1:
            k = d / l if l else 0
            return lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k)
        d -= l

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    # flap opening (0 closed .. 1 open): a teaser flush in beat 1, the real one from beat 8
    s['flap'] = max(win(t, 0.4, 3.6, 0.35), win(t, B(7) + 0.9, B(9) - 0.2, 0.35))
    s['flow1'] = win(t, 0.5, 3.8, 0.3)                       # teaser flow
    s['flow2'] = win(t, B(7) + 1.0, B(9) + 0.2, 0.3)          # real flush air
    s['waste'] = clamp((t - B(8) - 0.2) / 3.2)               # waste travels bowl -> tank in beat 9
    s['waste_on'] = 1.0 if B(7) + 1.4 < t < B(9) + 0.6 else 0.0
    s['level'] = 0.18 + 0.10 * ease(clamp((t - B(8) - 2.6) / 1.4))
    s['bowl'] = bw(t, 3)
    s['valve'] = bw(t, 4)
    s['tank'] = bw(t, 5)
    s['press'] = bw(t, 6)
    s['push'] = bw(t, 7, 9)
    s['sep'] = bw(t, 9)
    s['recap'] = bw(t, 11)
    s['secret'] = bw(t, 1)
    return s

def dots(ctx, x0, x1, y0, y1, n, seed, t, a, col=None, r=5):
    if a <= 0 or n <= 0: return
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1) + 6 * math.sin(t * 2.0 + i)
        y = rnd.uniform(y0, y1) + 6 * math.cos(t * 1.7 + i * 1.3)
        ctx.arc(clamp(x, x0, x1), clamp(y, y0, y1), r, 0, 2 * math.pi); setc(ctx, col or TEAL, a); ctx.fill()

def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)

def bowl_path(ctx):
    ctx.move_to(RIM_L, RIM_Y)
    ctx.curve_to(RIM_L + 10, RIM_Y + 150, OUT_L - 30, OUT_Y - 70, OUT_L, OUT_Y)
    ctx.line_to(OUT_R, OUT_Y)
    ctx.curve_to(OUT_R + 30, OUT_Y - 70, RIM_R - 10, RIM_Y + 150, RIM_R, RIM_Y)
    ctx.close_path()

# ---------------------------------------------------------------- stage
def draw_set(ctx):
    pass

def structure(ctx, t, s):
    # cabin (lavatory)
    ctx.rectangle(40, 320, 1000, FLOOR0 - 320); setc(ctx, CABIN_C); ctx.fill()
    # belly (under the floor)
    ctx.rectangle(40, FLOOR1, 1000, SKIN0 - FLOOR1); setc(ctx, BELLY_C); ctx.fill()
    # floor beam
    ctx.rectangle(40, FLOOR0, 1000, FLOOR1 - FLOOR0); fill_stroke(ctx, FILL3, lw=4)
    for x in range(60, 1040, 40):
        ctx.move_to(x, FLOOR1); ctx.line_to(x + 22, FLOOR0); setc(ctx, INK2, 0.5); ctx.set_line_width(2); ctx.stroke()
    # outside: sky
    g = cairo.LinearGradient(0, SKIN1, 0, 1500)
    g.add_color_stop_rgb(0, *SKY_T[:3]); g.add_color_stop_rgb(1, *SKY_B[:3])
    ctx.rectangle(40, SKIN1, 1000, 1500 - SKIN1); ctx.set_source(g); ctx.fill()
    # fuselage skin with rivets (gap where the vent exits)
    vx = VENT[-1][0]
    for x0, x1 in ((40, vx - 14), (vx + 14, 1040)):
        ctx.rectangle(x0, SKIN0, x1 - x0, SKIN1 - SKIN0); fill_stroke(ctx, SKIN, lw=4)
        for x in range(int(x0) + 24, int(x1) - 8, 52):
            ctx.arc(x, (SKIN0 + SKIN1) / 2, 4, 0, 2 * math.pi); setc(ctx, SKIN_D); ctx.fill()
    # lavatory wall + flush button
    ctx.rectangle(580, 320, 22, FLOOR0 - 320); fill_stroke(ctx, FILL2, lw=4)
    bx, by = FLUSH_BTN
    rrect(ctx, bx - 34, by - 24, 68, 48, 10); fill_stroke(ctx, PAPER, lw=4)
    push = 1.0 if B(7) + 0.3 < t < B(7) + 0.9 or 0.1 < t < 0.4 else 0.0
    rrect(ctx, bx - 20, by - 12 + 3 * push, 40, 24, 8); fill_stroke(ctx, RED if push else MUSTARD, lw=3)
    text_c(ctx, "FLUSH", bx, by - 36, 18, INK, True, 1)

def pipe_and_tank(ctx, t, s):
    # pipe: thick ink outline, steel inside
    poly(ctx, PIPE); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    setc(ctx, INK); ctx.set_line_width(PIPE_W + 8); ctx.stroke()
    poly(ctx, PIPE); setc(ctx, PIPE_C); ctx.set_line_width(PIPE_W); ctx.stroke()
    # vent line (thinner)
    poly(ctx, VENT); setc(ctx, INK); ctx.set_line_width(28); ctx.stroke()
    poly(ctx, VENT); setc(ctx, lerpc(PIPE_C, TEAL_L, 0.6 * max(s['tank'], s['sep']))); ctx.set_line_width(20); ctx.stroke()
    # tank
    x, y, w, h = TANK
    rrect(ctx, x, y, w, h, 30); fill_stroke(ctx, lerpc(STEEL, MUSTARD, 0.45 * s['tank']), lw=5)
    lv = s['level']
    ctx.save(); rrect(ctx, x + 5, y + 5, w - 10, h - 10, 26); ctx.clip()
    ctx.rectangle(x, y + h - h * lv, w, h * lv); setc(ctx, WASTE, 0.9); ctx.fill(); ctx.restore()
    text_c(ctx, "WASTE TANK", x + w / 2, y + 120, 24, INK, True, 1.5, 1 - s['sep'])

def bowl(ctx, t, s):
    # toilet shroud
    rrect(ctx, 140, RIM_Y - 20, 320, FLOOR0 - RIM_Y + 20, 26); fill_stroke(ctx, FILL2, lw=5)
    # bowl (steel, nonstick)
    bowl_path(ctx); fill_stroke(ctx, lerpc(BOWL_C, MUSTARD, 0.4 * s['bowl']), lw=5)
    # shine streaks (slippery)
    for dx in (-60, -30):
        ctx.move_to(300 + dx, RIM_Y + 30); ctx.curve_to(300 + dx + 6, RIM_Y + 100, 300 + dx / 2, OUT_Y - 80, 300 + dx / 3, OUT_Y - 30)
        setc(ctx, WHITE, 0.9); ctx.set_line_width(6); ctx.stroke()
    # seat / rim
    rrect(ctx, RIM_L - 24, RIM_Y - 18, RIM_R - RIM_L + 48, 22, 11); fill_stroke(ctx, PAPER, lw=4)
    # outlet throat down to the floor (joins the pipe)
    ctx.rectangle(OUT_L, OUT_Y, OUT_R - OUT_L, 14); setc(ctx, PIPE_C); ctx.fill()
    # FLAP VALVE: hinge on the LEFT edge, swings DOWN (clockwise = positive angle, y down)
    ang = math.radians(78) * ease(s['flap'])
    ctx.save(); ctx.translate(OUT_L, OUT_Y + 2); ctx.rotate(ang)
    rrect(ctx, 0, -6, OUT_R - OUT_L, 12, 5); fill_stroke(ctx, RED if s['valve'] > 0 else INK2, stroke=INK, lw=3)
    ctx.restore()
    ctx.arc(OUT_L, OUT_Y + 2, 7, 0, 2 * math.pi); fill_stroke(ctx, INK, lw=2)

def airflow(ctx, t, s):
    # pressure dots: cabin = dense, pipe/tank/outside = sparse
    pa = max(s['press'], 0.35)
    dots(ctx, 620, 1020, 340, 980, 46, 1, t, pa)
    dots(ctx, 60, 130, 340, 980, 16, 2, t, pa)
    dots(ctx, 60, 1020, SKIN1 + 14, 1490, 7, 3, t, max(s['press'], 0.6), col=WHITE)
    x, y, w, h = TANK
    dots(ctx, x + 30, x + w - 30, y + 30, y + h * 0.55, 4, 4, t, pa * 0.9)
    # flowing air (teal) along cabin -> bowl -> pipe -> tank -> vent -> sky
    fa = max(s['flow1'], s['flow2'])
    if fa > 0:
        path = [(300, 560), (300, OUT_Y + 40)] + PIPE[1:] + [(760, 1150), (840, 1120), (930, 1090)] + VENT[1:] + [(1010, 1480)]
        for k in range(26):
            u = ((t * 0.45) + k / 26) % 1
            px, py = path_pt(path, u)
            ctx.arc(px, py, 7, 0, 2 * math.pi); setc(ctx, TEAL, fa); ctx.fill_preserve()
            setc(ctx, INK, 0.6 * fa); ctx.set_line_width(1.5); ctx.stroke()
        # arrows: down into the bowl, along the pipe (right), down out of the vent
        straight_arrow(ctx, 300, 480, 300, 600, TEAL, fa, lw=10, head=20)
        straight_arrow(ctx, 470, 1210, 600, 1210, TEAL, fa, lw=8, head=16)
        straight_arrow(ctx, 1010, 1400, 1010, 1488, TEAL, fa, lw=10, head=18)

def waste(ctx, t, s):
    if not s['waste_on']: return
    u0 = s['waste']
    path = [(300, OUT_Y - 40)] + PIPE[1:] + [(780, 1230)]
    if u0 <= 0:
        # sitting in the bowl
        for i, (dx, dy) in enumerate(((-14, 0), (10, -8), (2, 10))):
            ctx.arc(300 + dx, OUT_Y - 40 + dy, 13, 0, 2 * math.pi); setc(ctx, WASTE); ctx.fill()
        return
    if u0 >= 1: return
    for i in range(5):
        u = clamp(u0 - i * 0.025)
        px, py = path_pt(path, u)
        ctx.arc(px, py, 12 - i, 0, 2 * math.pi); setc(ctx, WASTE, 1 - i * 0.12); ctx.fill()

def separator(ctx, t, s):
    """Beat 10: vortex separator at the tank inlet. The mix enters from the pipe (LEFT, x 700, y 1150),
    swirls around the tank's upper half (arrows go clockwise on screen), waste is flung out and drops
    DOWN to the pool at the bottom; air leaves UP from the swirl's centre into the vent (top right),
    then down through the skin to the sky. Nothing brown ever enters the vent."""
    a = s['sep']
    if a <= 0: return
    x, y, w, h = TANK
    cx, cy, rx, ry = x + w / 2, y + 85, 95, 42
    # swirl: three clockwise arcs (screen coords: increasing angle = clockwise)
    rot = t * 3.0
    for k in range(3):
        a0 = rot + k * 2 * math.pi / 3
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1, ry / rx)
        ctx.arc(0, 0, rx, a0, a0 + 1.5); ctx.restore()
        setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
        a1 = a0 + 1.5
        hx, hy = cx + rx * math.cos(a1), cy + ry * math.sin(a1)
        tx, ty = -math.sin(a1) * rx, math.cos(a1) * ry            # tangent (clockwise direction)
        n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
        ctx.move_to(hx + 14 * tx, hy + 14 * ty)
        ctx.line_to(hx - 8 * tx + 8 * ty, hy - 8 * ty - 8 * tx)
        ctx.line_to(hx - 8 * tx - 8 * ty, hy - 8 * ty + 8 * tx); ctx.close_path(); setc(ctx, INK, a); ctx.fill()
    # waste blobs: ride the swirl, then fall down to the pool
    for k in range(6):
        u = ((t * 0.5) + k / 6) % 1
        if u < 0.55:
            ang = rot * 0.8 + u * 9 + k
            px, py = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        else:
            f = (u - 0.55) / 0.45
            px = cx + rx * math.cos(k * 1.7) * (1 - 0.3 * f); py = lerp(cy + ry, y + h - h * s['level'], f)
        ctx.arc(px, py, 9, 0, 2 * math.pi); setc(ctx, WASTE, a); ctx.fill()
    # air: rises from the swirl centre into the vent, then out to the sky
    path = [(cx, cy), (cx + 60, y + 30), (930, y + 10)] + VENT[1:] + [(1010, 1480)]
    for k in range(14):
        u = ((t * 0.5) + k / 14) % 1
        px, py = path_pt(path, u)
        ctx.arc(px, py, 7, 0, 2 * math.pi); setc(ctx, TEAL, a); ctx.fill_preserve()
        setc(ctx, INK, 0.6 * a); ctx.set_line_width(1.5); ctx.stroke()
    straight_arrow(ctx, 1010, 1400, 1010, 1488, TEAL, a, lw=10, head=18)
    # inlet: mix enters from the pipe (left -> right)
    straight_arrow(ctx, 640, 1215, 720, 1215, WASTE, a, lw=8, head=16)

def overlays(ctx, t, s):
    sa = s['secret']
    if sa > 0:
        tag(ctx, "THIN AIR OUTSIDE", 760, 1450, TEAL, sa, 24)
        highlight(ctx, 1010, 1420, 40, 50, RED, sa, t)
    if s['bowl'] > 0:
        highlight(ctx, 300, 780, 150, 140, MUSTARD, s['bowl'], t)
        tag(ctx, "1 · NONSTICK BOWL", 300, 420, INK, s['bowl'], 24)
    if s['valve'] > 0:
        highlight(ctx, 300, OUT_Y + 4, 54, 34, RED, s['valve'], t)
        tag(ctx, "2 · FLAP VALVE", 300, 420, INK, s['valve'], 24)
        tag(ctx, "PIPE", 400, 1060, INK, s['valve'], 22)
    if s['tank'] > 0:
        x, y, w, h = TANK
        highlight(ctx, x + w / 2, y + h / 2, 150, 150, MUSTARD, s['tank'], t)
        tag(ctx, "3 · WASTE TANK", 830, 420, INK, s['tank'], 24)
        tag(ctx, "VENT TO OUTSIDE", 830, 1450, TEAL, s['tank'], 22)
    pa = s['press']
    if pa > 0:
        tag(ctx, "CABIN ≈ 75 kPa", 830, 520, INK, pa, 24)
        tag(ctx, "OUTSIDE ≈ 23 kPa", 520, 1450, TEAL, pa, 24)
    if s['push'] > 0:
        tag(ctx, "CABIN AIR PUSHES", 830, 420, TEAL, s['push'], 24)
    if s['sep'] > 0:
        tag(ctx, "SEPARATOR", 830, 1030, INK, s['sep'], 22)
        tag(ctx, "ONLY AIR OUT", 860, 1450, TEAL, s['sep'], 24)
        highlight(ctx, 1010, 1420, 40, 50, TEAL, s['sep'], t)
    ra = s['recap']
    if ra > 0:
        tag(ctx, "FLAP", 160, OUT_Y + 60, RED, ra, 24)
        tag(ctx, "PIPE", 520, 1260, INK, ra, 24)
        tag(ctx, "SKY PULLS", 830, 1450, TEAL, ra, 24)

def draw(ctx, t, E):
    s = state(t)
    structure(ctx, t, s)
    pipe_and_tank(ctx, t, s)
    bowl(ctx, t, s)
    airflow(ctx, t, s)
    waste(ctx, t, s)
    separator(ctx, t, s)
    overlays(ctx, t, s)

# camera: start wide on the whole path (answer visible in 1st second), push in on the flap for beat 5,
# back out for the tank, push on the tank's vortex separator in beat 10
CAMKEYS = [(0, 540, 910, 1.0), (B(4) + 0.1, 330, 860, 1.5), (B(5) - 0.1, 540, 910, 1.0),
           (B(9) + 0.1, 590, 1010, 1.2), (B(10) - 0.3, 540, 910, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

def draw_hud(ctx, t, E):
    lt = t - 0.5
    if lt < 1.4: pop_word(ctx, "WHOOSH!", lt, 1.4, TEAL, cx=650, cy=470, size=110)
    a = win(t, B(6) + 0.5, B(7), 0.3)
    if a > 0:
        hud(ctx, "CABIN", "≈ 75 kPa", "11 psi", a, MUSTARD, x=40, y=196, w=480)
        hud(ctx, "OUTSIDE · 11 km", "≈ 23 kPa", "3.3 psi · about 1/3", a, TEAL, x=560, y=196, w=480)

SFX = [(0.3, 'click'), (B(3) + 0.3, 'pop'), (B(4) + 0.3, 'pop'), (B(5) + 0.3, 'pop'),
       (B(6) + 0.3, 'pop'), (B(7) + 0.5, 'click'), (B(9) + 0.3, 'pop'), (B(11) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_slosh(ctx, t, lt, a):
    card_frame(ctx, "A HOME TOILET IN TURBULENCE", a, "WATER + BUMPS = MESS", RED)
    tilt = math.radians(14) * math.sin(lt * 4.2) * clamp((lt - 0.3) / 0.6)
    ctx.save(); ctx.translate(540, 470); ctx.rotate(tilt)
    # bowl with a water pool
    ctx.move_to(-150, -170); ctx.curve_to(-150, -40, -60, 10, 0, 10); ctx.curve_to(60, 10, 150, -40, 150, -170)
    ctx.close_path(); fill_stroke(ctx, BOWL_C, lw=4, alpha=a)
    ctx.save(); ctx.move_to(-150, -170); ctx.curve_to(-150, -40, -60, 10, 0, 10); ctx.curve_to(60, 10, 150, -40, 150, -170)
    ctx.close_path(); ctx.clip()
    ctx.rotate(-tilt)                                   # water surface stays level-ish while the bowl rocks
    ctx.rectangle(-300, -60, 600, 200); setc(ctx, TEAL_L, a); ctx.fill(); ctx.restore()
    rrect(ctx, -170, -186, 340, 20, 10); fill_stroke(ctx, PAPER, lw=3, alpha=a)
    ctx.restore()
    # droplets thrown out over the rim, on the side the bowl dips
    side = 1 if math.sin(lt * 4.2) > 0 else -1
    if lt > 0.7:
        for k in range(4):
            u = ((lt * 1.6) + k / 4) % 1
            x = 540 + side * (170 + 140 * u); y = 300 - 60 * math.sin(u * math.pi) + 120 * u * u
            ctx.arc(x, y, 9, 0, 2 * math.pi); setc(ctx, TEAL, a * (1 - u)); ctx.fill()

def card_ground(ctx, t, lt, a):
    card_frame(ctx, "ON THE GROUND", a, "A PUMP MAKES THE SUCTION", MUSTARD)
    # tank -> pump -> outlet, left to right
    rrect(ctx, 150, 300, 220, 200, 26); fill_stroke(ctx, STEEL, lw=4, alpha=a)
    text_c(ctx, "TANK", 260, 412, 24, INK, True, 1, a)
    ctx.move_to(370, 400); ctx.line_to(470, 400); setc(ctx, INK, a); ctx.set_line_width(26); ctx.stroke()
    ctx.move_to(610, 400); ctx.line_to(860, 400); setc(ctx, INK, a); ctx.set_line_width(26); ctx.stroke()
    # pump housing + spinning fan
    ctx.arc(540, 400, 70, 0, 2 * math.pi); fill_stroke(ctx, MUSTARD, lw=4, alpha=a)
    rot = lt * 9
    for k in range(5):
        ang = rot + k * 2 * math.pi / 5
        ctx.move_to(540, 400); ctx.line_to(540 + 55 * math.cos(ang), 400 + 55 * math.sin(ang))
        setc(ctx, INK, a); ctx.set_line_width(8); ctx.stroke()
    ctx.arc(540, 400, 12, 0, 2 * math.pi); setc(ctx, INK, a); ctx.fill()
    text_c(ctx, "PUMP", 540, 300, 24, INK, True, 1, a)
    # air pulled out of the tank, pushed outside (left -> right)
    wavy_arrow(ctx, 640, 340, 900, 340, t, TEAL, a, amp=6, wl=26, lw=5, head=12)
    text_c(ctx, "OUTSIDE", 880, 470, 22, TEAL, True, 1, a)

CARDS = {'slosh': card_slosh, 'ground': card_ground}
