"""Cogwise episode: This spacecraft just stole speed from Earth.
One idea (gravity assist): in Earth's frame the probe leaves exactly as fast as it arrived, only the direction changes;
but Earth itself orbits the Sun at ~30 km/s, so seen from the Sun the probe leaves faster, with a little of Earth's
orbital speed (Earth slows by an unmeasurably small amount). Example: Europa Clipper, Dec 3 2026, 3,228 km altitude.

VIEW (screen coordinates, y grows DOWN). Two views of the same flyby, always drawn with the SAME orientation:
- "SEEN FROM THE SUN": the Sun peeks at the bottom of the stage, Earth sits on the top of its orbit arc and moves
  LEFT (-x) along it, i.e. COUNTER-CLOCKWISE around the Sun on screen (Earth's real sense seen from the north).
- "SEEN FROM EARTH": Earth fixed at the centre.
Flyby geometry (a true hyperbola, Earth at the focus): the probe comes from BELOW (moving UP, -y), passes on Earth's
RIGHT side (= behind Earth, the trailing side, since Earth moves left), swings over the top, and leaves to the LEFT
(same direction Earth is moving). Earth frame: speed out = speed in. Sun frame: v = v_rel + v_earth, the exit
v_rel points along v_earth (left) -> the probe leaves the Sun view faster. Periapsis = 1.5 Earth radii (3,228 km alt.)
in the Earth view (true scale); the Sun view is not to scale (labelled).
"""
import math, cairo
from cogwise.style import *

META = dict(
    slug="gravity-assist",
    title="This spacecraft just stole speed from Earth 🚀 #Shorts",
    description=("Seen from Earth, it left as fast as it came. Seen from the Sun, it left faster.\n\n"
                 "#Shorts #howthingswork #space #nasa #cogwise"),
    hashtags=["Shorts", "howthingswork", "space", "nasa", "europaclipper", "cogwise"],
    sources=[
        "https://science.nasa.gov/blogs/europa-clipper/2026/12/03/nasas-europa-clipper-successfully-completes-earth-gravity-assist/",
        "https://science.nasa.gov/blogs/europa-clipper/2026/11/25/nasas-europa-clipper-zooming-by-earth-on-way-to-jupiters-icy-moon/",
        "https://science.nasa.gov/mission/europa-clipper/earth-flyby/",
        "https://science.nasa.gov/learn/basics-of-space-flight/primer/",
        "https://science.nasa.gov/learn/basics-of-space-flight/chapter4-1/",
        "https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html",
    ],
)

_B = [
    ("STOLEN SPEED", "On December third, a NASA probe swung past Earth and stole some speed.", None),
    ("THE SECRET", "The trick: Earth is racing around the Sun, and the probe borrowed that motion.", None),
    ("EUROPA CLIPPER", "It's Europa Clipper, bound for Jupiter, passing just three thousand two hundred kilometres up, two thousand miles.", None),
    ("1 · SEEN FROM EARTH", "Seen from Earth, it falls in, swings around, and climbs back out.", None),
    ("SAME SPEED", "It leaves exactly as fast as it came. Only its direction changed.", None),
    ("2 · SEEN FROM THE SUN", "But Earth isn't parked: it orbits the Sun at nearly thirty kilometres a second, sixty-seven thousand miles an hour.", None),
    (None, "Picture a tennis ball bouncing off a moving truck: it flies back faster than you threw it.", 'truck'),
    ("3 · THE KICK", "Passing behind Earth, the probe gets dragged along and leaves with some of Earth's speed.", None),
    ("EARTH PAYS", "Earth pays for it, slowing down by an amount far too small to measure.", None),
    ("NO FUEL", "No fuel burned. That boost helps Clipper reach Jupiter in April twenty thirty.", None),
    ("GRAVITY ASSIST", "Same speed seen from Earth. Extra speed seen from the Sun.", None),
]
def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)
BEATS = [dict(dur=_d(c), title=ti, caption=c, card=k) for ti, c, k in _B]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def ramp(t, a, d): return ease(clamp((t - a) / d))

# ---------------------------------------------------------------- palette
SPACE1 = hexc('#f6eedd'); SPACE2 = hexc('#eadcc0')
OCEAN = hexc('#4fa3b5'); LAND = hexc('#9bbf6a'); SUNC = hexc('#f6c04a')
PANEL = hexc('#2f6f8f'); GOLD = hexc('#d9a441')
FLOOR_Y = 1478

# ---------------------------------------------------------------- hyperbola (Earth at the focus)
E_ECC = 1.305                                  # -> 100 deg deflection (sin(d/2) = 1/e)
PHI = math.radians(-45)                         # periapsis direction: upper right of Earth

def hyp(H, rp):
    """position relative to Earth (screen px), periapsis distance rp; H = hyperbolic anomaly.
    H < 0: coming from below, H = 0: closest point (upper right), H > 0: leaving to the left."""
    a = rp / (E_ECC - 1); b = a * math.sqrt(E_ECC ** 2 - 1)
    X = a * (E_ECC - math.cosh(H)); Y = -b * math.sinh(H)          # mirrored -> clockwise in maths = CCW... see check
    c, s = math.cos(PHI), math.sin(PHI)
    return X * c - Y * s, X * s + Y * c

def tof(H, rp):
    """time of flight from periapsis, with v_inf = 1 px per unit"""
    a = rp / (E_ECC - 1)
    return a * (E_ECC * math.sinh(H) - H)

def H_of(tp, rp):
    a = rp / (E_ECC - 1); M = tp / a; H = math.asinh(M / E_ECC) if abs(M) > 0 else 0.0
    for _ in range(30):
        f = E_ECC * math.sinh(H) - H - M; H -= f / (E_ECC * math.cosh(H) - 1)
    return H

# ---------------------------------------------------------------- drawing primitives
def earth(ctx, x, y, r, a=1.0):
    ctx.arc(x, y, r, 0, 2 * math.pi); setc(ctx, OCEAN, a); ctx.fill()
    ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    for dx, dy, rx, ry in ((-0.35, -0.3, 0.42, 0.28), (0.3, 0.1, 0.3, 0.45), (-0.2, 0.55, 0.35, 0.18), (0.45, -0.55, 0.22, 0.14)):
        ctx.save(); ctx.translate(x + dx * r, y + dy * r); ctx.scale(rx * r, ry * r)
        ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); setc(ctx, LAND, a); ctx.fill()
    ctx.arc(x + r * 0.35, y + r * 0.35, r * 1.05, 0, 2 * math.pi); setc(ctx, INK, 0.16 * a); ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, 2 * math.pi); setc(ctx, INK, a); ctx.set_line_width(max(3, r / 22)); ctx.stroke()

def probe(ctx, x, y, s=1.0, a=1.0, ang=0.0):
    """Europa-Clipper-like probe: box body, big dish, two long solar wings"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    for sx in (-1, 1):
        ctx.rectangle(sx * 16 - (62 if sx < 0 else 0), -9, 62, 18); fill_stroke(ctx, PANEL, lw=2, alpha=a)
        for k in range(1, 4):
            xx = sx * (16 + k * 15.5)
            ctx.move_to(xx, -9); ctx.line_to(xx, 9); setc(ctx, CREAM, 0.6 * a); ctx.set_line_width(1.5); ctx.stroke()
    rrect(ctx, -13, -14, 26, 30, 4); fill_stroke(ctx, GOLD, lw=2.5, alpha=a)
    ctx.save(); ctx.translate(0, -18); ctx.scale(1, 0.38); ctx.arc(0, 0, 17, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, WHITE, lw=2.5, alpha=a)
    ctx.restore()

def trail(ctx, pts, col, a, lw=5, dash=None):
    if a <= 0 or len(pts) < 2: return
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    if dash: ctx.set_dash(dash)
    setc(ctx, col, a); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke(); ctx.set_dash([])

def arrow_dir(ctx, x, y, dx, dy, L, col, a, lw=10, head=20):
    n = math.hypot(dx, dy) or 1
    straight_arrow(ctx, x, y, x + dx / n * L, y + dy / n * L, col, a, lw=lw, head=head)

# ---------------------------------------------------------------- SUN VIEW
SUN_C = (540, 1660); ORB_R = 860                # Earth's orbit (not to scale)
RP_SUN = 110; R_SUN_E = 60                      # flyby drawn bigger than life here
TP_SUN = tof(1.1, RP_SUN)                       # Earth moves ~0.9 x the probe's speed relative to Earth

def earth_on_orbit(px):
    """Earth position for a given x on the top of its orbit (moving LEFT = counter-clockwise)"""
    dx = px - SUN_C[0]
    return px, SUN_C[1] - math.sqrt(ORB_R ** 2 - dx ** 2)

def sun_frame(u, x0=820, x1=330):
    """u 0..1 along the flyby -> (earth xy, probe xy, probe velocity (sun frame))"""
    tp = lerp(-TP_SUN, TP_SUN, u)
    ex = lerp(x0, x1, u)
    E = earth_on_orbit(ex)
    H = H_of(tp, RP_SUN)
    rx, ry = hyp(H, RP_SUN)
    return E, (E[0] + rx, E[1] + ry)

def sun_backdrop(ctx, t, a=1.0, earth_arrow=0.0):
    cx, cy = SUN_C
    for rr, al in ((420, 0.10), (370, 0.16)):
        ctx.arc(cx, cy, rr, 0, 2 * math.pi); setc(ctx, SUNC, al * a); ctx.fill()
    ctx.arc(cx, cy, 320, 0, 2 * math.pi); fill_stroke(ctx, SUNC, stroke=ORANGE, lw=5, alpha=a)
    text_c(ctx, "SUN", cx, 1440, 30, DISC, True, 3, a)
    ctx.arc(cx, cy, ORB_R, math.radians(200), math.radians(340))
    ctx.set_dash([4, 14]); setc(ctx, INK2, 0.55 * a); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke(); ctx.set_dash([])
    text_c(ctx, "EARTH'S ORBIT · NOT TO SCALE", 540, 1000, 20, INK2, True, 1.5, 0.8 * a)

def sun_scene(ctx, t, u, a=1.0, trail_a=1.0, x0=820, x1=330, ghost=0.0, earth_arrow=0.0, probe_a=1.0):
    E, P = sun_frame(u, x0, x1)
    if trail_a > 0 and u > 0:
        n = max(2, int(80 * u))
        pts = [sun_frame(u * k / n, x0, x1)[1] for k in range(n + 1)]
        trail(ctx, pts, RED, trail_a * a, lw=5, dash=[12, 10])
    if earth_arrow > 0:
        tx, ty = (E[1] - SUN_C[1]), -(E[0] - SUN_C[0])          # counter-clockwise tangent (screen)
        n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
        arrow_dir(ctx, E[0] + tx * (R_SUN_E + 14), E[1] + ty * (R_SUN_E + 14), tx, ty, 170, TEAL, earth_arrow * a, lw=12, head=24)
    earth(ctx, E[0], E[1], R_SUN_E, a)
    if probe_a > 0:
        probe(ctx, P[0], P[1], 0.8, a * probe_a)
    return E, P

# ---------------------------------------------------------------- EARTH VIEW
E_C = (600, 900); R_E = 100; RP_E = 1.5 * R_E     # true scale: 3,228 km altitude = 1.5 Earth radii from the centre
H_MAX = 1.0

def earth_pos(H):
    x, y = hyp(H, RP_E); return E_C[0] + x, E_C[1] + y

def earth_scene(ctx, t, H, a=1.0, trail_from=-H_MAX, trail_a=1.0):
    if trail_a > 0 and H > trail_from:
        n = 90
        pts = [earth_pos(lerp(trail_from, H, k / n)) for k in range(n + 1)]
        trail(ctx, pts, RED, trail_a * a, lw=6, dash=[14, 11])
    earth(ctx, *E_C, R_E, a)
    P = earth_pos(H)
    probe(ctx, P[0], P[1], 1.0, a)
    return P

# ---------------------------------------------------------------- JUPITER cruise
def jupiter(ctx, x, y, r, a):
    ctx.arc(x, y, r, 0, 2 * math.pi); setc(ctx, hexc('#e9c99a'), a); ctx.fill()
    ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    for k, col in ((-0.55, '#c98a5a'), (-0.2, '#b8734a'), (0.15, '#d9a877'), (0.45, '#b8734a')):
        ctx.rectangle(x - r, y + k * r, 2 * r, r * 0.16); setc(ctx, hexc(col), a); ctx.fill()
    ctx.save(); ctx.translate(x + r * 0.3, y + r * 0.5); ctx.scale(r * 0.2, r * 0.1); ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore(); setc(ctx, RED, 0.8 * a); ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, 2 * math.pi); setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()

def cruise_path(u):
    # gentle curve from lower right towards Jupiter (upper left)
    x0, y0, cx, cy, x1, y1 = 860, 1250, 900, 620, 330, 470
    x = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1
    y = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y1
    return x, y

# ---------------------------------------------------------------- recap
def mini_panel(ctx, x0, title, sun, a):
    rrect(ctx, x0, 420, 440, 820, 22); fill_stroke(ctx, CREAM, lw=4, alpha=a)
    ctx.save(); rrect(ctx, x0, 420, 440, 820, 22); ctx.clip()
    text_c(ctx, "SEEN FROM", x0 + 220, 480, 26, INK2, True, 2, a)
    text_c(ctx, title, x0 + 220, 520, 32, TEAL if not sun else ORANGE, True, 2, a)
    ex, ey = x0 + 210, 760
    ctx.save(); ctx.translate(ex, ey); ctx.scale(0.55, 0.55); ctx.translate(-E_C[0], -E_C[1])
    pts = [earth_pos(lerp(-H_MAX, H_MAX, k / 80)) for k in range(81)]
    trail(ctx, pts, RED, a, lw=12, dash=[26, 18])
    earth(ctx, *E_C, R_E, a)
    ctx.restore()
    if sun:
        straight_arrow(ctx, ex + 20, ey + 95, ex - 110, ey + 95, TEAL, a, lw=9, head=18)
        text_c(ctx, "EARTH MOVES", ex - 45, ey + 140, 20, TEAL, True, 1, a)
    # speed bars: in / out
    yb = 1000
    text_c(ctx, "SPEED IN", x0 + 80, yb + 10, 20, INK2, True, 1, a)
    text_c(ctx, "SPEED OUT", x0 + 80, yb + 90, 20, INK2, True, 1, a)
    lin = 130; lout = 130 if not sun else 230
    rrect(ctx, x0 + 170, yb - 14, lin, 30, 8); fill_stroke(ctx, MUSTARD, lw=3, alpha=a)
    rrect(ctx, x0 + 170, yb + 66, lout, 30, 8); fill_stroke(ctx, RED if sun else MUSTARD, lw=3, alpha=a)
    text_c(ctx, "OUT > IN" if sun else "OUT = IN", x0 + 220, 1180, 40, RED if sun else INK, True, 2, a)
    ctx.restore()

# ---------------------------------------------------------------- scene logic
def draw_set(ctx):
    g = cairo.LinearGradient(0, 0, 0, FLOOR_Y)
    g.add_color_stop_rgb(0, *SPACE1[:3]); g.add_color_stop_rgb(1, *SPACE2[:3])
    ctx.set_source(g); ctx.rectangle(0, 0, W, FLOOR_Y); ctx.fill()
    import random
    r = random.Random(3)
    for _ in range(70):
        x, y = r.uniform(20, 1060), r.uniform(200, 1460)
        ctx.arc(x, y, r.uniform(1.5, 3.2), 0, 2 * math.pi); setc(ctx, INK2, r.uniform(0.15, 0.35)); ctx.fill()

def view_label(ctx, text, col, a):
    if a <= 0: return
    tag(ctx, text, 540, 255, col, a, 26)

def speed_bars(ctx, a, k_out):
    """'before / after' speed bars, Sun frame (ratio from the drawn geometry, not to scale)"""
    if a <= 0: return
    rrect(ctx, 600, 1080, 440, 190, 18); fill_stroke(ctx, CREAM, lw=4, alpha=a)
    text_c(ctx, "SPEED, SEEN FROM THE SUN", 820, 1120, 20, INK2, True, 1, a)
    text_c(ctx, "BEFORE", 680, 1175, 22, INK2, True, 1, a)
    text_c(ctx, "AFTER", 680, 1240, 22, INK2, True, 1, a)
    rrect(ctx, 750, 1155, 170, 28, 8); fill_stroke(ctx, MUSTARD, lw=3, alpha=a)
    rrect(ctx, 750, 1220, lerp(170, 270, k_out), 28, 8); fill_stroke(ctx, RED, lw=3, alpha=a)

def draw(ctx, t, E):
    ctx.save(); ctx.rectangle(0, 0, W, FLOOR_Y); ctx.clip()
    # --- beats 0-1: Sun view, the kick shown fast (hook) then again with Earth's motion
    if t < B(2):
        a = 1.0 - ramp(t, B(2) - 0.35, 0.3)
        sun_backdrop(ctx, t, a)
        if t < B(1):
            u = ramp(t, 0.1, 2.3) * 0.88 + 0.02
            Ep, P = sun_scene(ctx, t, u, a)
            k = ramp(t, 1.2, 0.4)
            if k > 0:
                tag(ctx, "+ SPEED", P[0] + 30, P[1] - 90, RED, k * a, 28)
                arrow_dir(ctx, P[0] - 70, P[1], -1, 0.02, 170 * k, RED, k * a, lw=10, head=22)
            k2 = win(t, 2.4, B(1), 0.3)
            tag(ctx, "TAKEN FROM EARTH", Ep[0] + 40, Ep[1] + 110, TEAL, k2 * a, 26)
        else:
            u = clamp((t - B(1) - 0.6) / (B(2) - B(1) - 1.2)) * 0.9
            ea = ramp(t, B(1) + 0.2, 0.5)
            Ep, P = sun_scene(ctx, t, u, a, earth_arrow=ea)
            tag(ctx, "EARTH IS MOVING", Ep[0], Ep[1] + 115, TEAL, ea * a, 26)
            k = win(t, B(1) + 4.3, B(2), 0.3)
            tag(ctx, "BORROWED SPEED", P[0] + 60, P[1] + 90, RED, k * a, 26)
    # --- beats 2-4: Earth view
    elif t < B(5):
        a = ramp(t, B(2), 0.35) * (1.0 - ramp(t, B(5) - 0.35, 0.3))
        view_label(ctx, "VIEW: EARTH STANDS STILL", TEAL, a * (1 if t >= B(3) else ramp(t, B(2) + 3.0, 0.4)))
        if t < B(3):                       # parked near the closest point, altitude marker
            H = lerp(-0.12, 0.12, clamp((t - B(2)) / (B(3) - B(2))))
            P = earth_scene(ctx, t, H, a, trail_from=-0.9, trail_a=0.7)
            k = ramp(t, B(2) + 0.6, 0.5)
            if k > 0:
                # radial line from the surface to the probe
                dx, dy = P[0] - E_C[0], P[1] - E_C[1]; n = math.hypot(dx, dy)
                sx, sy = E_C[0] + dx / n * R_E, E_C[1] + dy / n * R_E
                ctx.move_to(sx, sy); ctx.line_to(sx + (P[0] - sx) * k, sy + (P[1] - sy) * k)
                setc(ctx, INK, a); ctx.set_line_width(4); ctx.set_dash([8, 8]); ctx.stroke(); ctx.set_dash([])
                tag(ctx, "3,228 km UP", P[0] + 120, P[1] + 70, INK, k * a, 24)
            k = ramp(t, B(2) + 0.2, 0.4)
            tag(ctx, "EUROPA CLIPPER", P[0] - 10, P[1] - 70, RED, k * a, 24)
            k = win(t, B(2) + 2.0, B(3), 0.3)
            if k > 0:
                tag(ctx, "BOUND FOR JUPITER", 260, 560, DISC, k * a, 26)
        elif t < B(4):                     # the whole swing
            u = clamp((t - B(3) - 0.2) / (B(4) - B(3) - 0.5))
            H = lerp(-H_MAX, H_MAX, ease(u) * 0.3 + u * 0.7)
            P = earth_scene(ctx, t, H, a)
            tag(ctx, "FALLS IN", 940, 1250, INK, win(t, B(3) + 0.3, B(3) + 2.2, 0.3) * a, 24)
            tag(ctx, "SWINGS AROUND", 880, 600, INK, win(t, B(3) + 1.8, B(3) + 3.8, 0.3) * a, 24)
            tag(ctx, "CLIMBS OUT", 200, 540, INK, win(t, B(3) + 3.4, B(4), 0.3) * a, 24)
        else:                              # same speed in and out
            earth_scene(ctx, t, H_MAX, a)
            k = ramp(t, B(4) + 0.2, 0.5)
            pin = earth_pos(-0.85); pin2 = earth_pos(-0.83)
            pout = earth_pos(0.75); pout2 = earth_pos(0.77)
            arrow_dir(ctx, pin[0] + 50, pin[1], pin2[0] - pin[0], pin2[1] - pin[1], 170 * k, MUSTARD, k * a, lw=12, head=24)
            arrow_dir(ctx, pout[0] - 10, pout[1] - 50, pout2[0] - pout[0], pout2[1] - pout[1], 170 * k, MUSTARD, k * a, lw=12, head=24)
            tag(ctx, "SPEED IN", pin[0] + 120, pin[1] + 110, INK, k * a, 24)
            tag(ctx, "SPEED OUT", pout[0] - 60, pout[1] - 110, INK, k * a, 24)
            k2 = ramp(t, B(4) + 1.4, 0.4)
            if k2 > 0:
                tag(ctx, "IN = OUT", 560, 1300, RED, k2 * a, 30)
            k3 = ramp(t, B(4) + 2.8, 0.4)
            tag(ctx, "NEW DIRECTION", 300, 1150, TEAL, k3 * a, 24)
    # --- beats 5-8: Sun view again
    elif t < B(9):
        a = ramp(t, B(5), 0.35) * (1.0 - ramp(t, B(9) - 0.35, 0.3))
        sun_backdrop(ctx, t, a)
        view_label(ctx, "VIEW: THE SUN STANDS STILL", ORANGE, a * ramp(t, B(5) + 0.3, 0.4))
        if t < B(7):                       # Earth glides along its orbit, probe waits below
            ex = lerp(900, 840, clamp((t - B(5)) / (B(7) - B(5))))
            ea = ramp(t, B(5) + 1.2, 0.5)
            Ep, P = sun_scene(ctx, t, 0.0, a, x0=ex, trail_a=0, earth_arrow=ea, probe_a=ramp(t, B(6), 0.5))
            tag(ctx, "EARTH", Ep[0] + 95, Ep[1] + 10, TEAL, ramp(t, B(5) + 0.4, 0.4) * a * (1 - ramp(t, B(6), 0.3)), 24)
        else:
            u = (clamp((t - B(7) - 0.3) / (B(8) - B(7) - 1.6)) if t < B(8) else 1.0) * 0.9
            ea = 1.0
            Ep, P = sun_scene(ctx, t, u, a, earth_arrow=ea)
            if t < B(8):
                tag(ctx, "BEHIND EARTH", Ep[0] + 170, Ep[1] + 60, RED, win(t, B(7) + 1.0, B(7) + 3.4, 0.3) * a, 24)
                k = ramp(t, B(8) - 1.6, 0.4)
                speed_bars(ctx, k * a, ramp(t, B(8) - 1.2, 0.6))
            else:                          # Earth pays: a tiny slowdown
                k = ramp(t, B(8) + 0.3, 0.4)
                highlight(ctx, Ep[0], Ep[1], 80, 80, TEAL, k * a, t)
                tag(ctx, "EARTH: A TINY BIT SLOWER", 540, 520, TEAL, k * a, 26)
                k2 = ramp(t, B(8) + 2.6, 0.4)
                tag(ctx, "TOO SMALL TO MEASURE", 540, 600, INK, k2 * a, 24)
    # --- beat 9: cruise to Jupiter, engines off
    elif t < B(10):
        a = ramp(t, B(9), 0.35) * (1.0 - ramp(t, B(10) - 0.35, 0.3))
        jupiter(ctx, 260, 440, 120, a)
        n = 60; u = ramp(t, B(9) + 0.2, B(10) - B(9) - 0.6) * 0.75
        trail(ctx, [cruise_path(k / n) for k in range(n + 1)], INK2, 0.5 * a, lw=4, dash=[6, 12])
        x, y = cruise_path(u)
        probe(ctx, x, y, 1.3, a)
        k = ramp(t, B(9) + 0.3, 0.4)
        tag(ctx, "ENGINES OFF · NO FUEL BURNED", min(700, x + 40), y + 110, RED, k * a, 24)
        k = ramp(t, B(9) + 2.4, 0.4)
        tag(ctx, "JUPITER · APRIL 2030", 330, 630, DISC, k * a, 26)
    # --- beat 10: recap
    else:
        a = ramp(t, B(10), 0.35)
        mini_panel(ctx, 70, "EARTH", False, a)
        mini_panel(ctx, 570, "THE SUN", True, a * ramp(t, B(10) + 1.6, 0.4))
    ctx.restore()

def draw_hud(ctx, t, E):
    a = win(t, B(2) + 0.8, B(3), 0.3)
    if a > 0: hud(ctx, "DEC 3, 2026 · CLOSEST POINT", "3,228 km", "2,006 mi above Earth", a, RED, x=40, y=320, w=470)
    a = win(t, B(5) + 1.0, B(6) + 0.2, 0.3)
    if a > 0: hud(ctx, "EARTH AROUND THE SUN", "≈ 30 km/s", "≈ 67,000 mph", a, TEAL, x=40, y=320, w=470)

SFX = [(0.3, 'pop'), (1.25, 'pop'), (2.4, 'pop'), (B(1) + 0.3, 'pop'), (B(2) + 0.3, 'pop'), (B(2) + 0.7, 'pop'),
       (B(3) + 0.3, 'pop'), (B(4) + 0.3, 'pop'), (B(4) + 1.4, 'pop'), (B(5) + 1.1, 'pop'),
       (B(7) + 1.0, 'pop'), (B(8) - 1.6, 'pop'), (B(8) + 0.3, 'pop'), (B(9) + 0.3, 'click'), (B(9) + 2.4, 'pop'),
       (B(10) + 0.2, 'pop'), (B(10) + 1.6, 'pop')]
HUM = []
ANCHOR = (540, 1460)

# ---------------------------------------------------------------- card: tennis ball vs moving truck
def truck(ctx, x, y, a):
    """truck facing LEFT (cab on the left), moving left; x = front bumper"""
    rrect(ctx, x, y - 120, 110, 120, 10); fill_stroke(ctx, RED, lw=4, alpha=a)                 # cab
    ctx.rectangle(x + 14, y - 104, 50, 40); fill_stroke(ctx, TEAL_L, lw=3, alpha=a)          # window
    rrect(ctx, x + 110, y - 160, 210, 160, 8); fill_stroke(ctx, FILL3, lw=4, alpha=a)          # box
    for wx in (x + 55, x + 250):
        ctx.arc(wx, y + 4, 26, 0, 2 * math.pi); fill_stroke(ctx, INK, stroke=INK, lw=3, alpha=a)
        ctx.arc(wx, y + 4, 10, 0, 2 * math.pi); setc(ctx, FILL3, a); ctx.fill()

def card_truck(ctx, t, lt, a):
    card_frame(ctx, "BALL VS MOVING TRUCK", a, "THE TRUCK'S SPEED IS ADDED ON", RED)
    ctx.save(); ctx.rectangle(100, 240, 880, 300); ctx.clip()
    ctx.move_to(110, 510); ctx.line_to(970, 510); setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
    T_HIT = 1.3
    tx = 640 - 60 * lt                                          # truck moves left all the time
    truck(ctx, tx, 480, a)
    straight_arrow(ctx, tx + 200, 290, tx + 90, 290, TEAL, a, lw=8, head=16)
    text_c(ctx, "TRUCK", tx + 260, 300, 22, TEAL, True, 1, a)
    if lt < T_HIT:                                              # thrown towards the truck
        bx = lerp(160, 640 - 60 * T_HIT - 22, lt / T_HIT)
    else:                                                       # bounces back faster (own speed + truck's, twice)
        bx = (640 - 60 * T_HIT - 22) - (lt - T_HIT) * 560
    by = 420
    ctx.arc(bx, by, 20, 0, 2 * math.pi); fill_stroke(ctx, hexc('#cde05a'), lw=3, alpha=a)
    if lt < T_HIT:
        straight_arrow(ctx, 160, 350, 300, 350, MUSTARD, a, lw=8, head=16)
        text_c(ctx, "THROW", 230, 330, 22, DISC, True, 1, a)
    else:
        k = ease(clamp((lt - T_HIT) / 0.3))
        straight_arrow(ctx, 470, 350, 470 - 300 * k, 350, RED, a, lw=10, head=20)
        text_c(ctx, "BACK: FASTER", 320, 330, 24, RED, True, 1, a * k)
    ctx.restore()

CARDS = {'truck': card_truck}
