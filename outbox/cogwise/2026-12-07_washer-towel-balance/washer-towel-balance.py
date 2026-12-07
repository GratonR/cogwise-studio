"""Cogwise episode: Your washer can feel one towel out of place.
One idea: before the fast spin the drum turns slowly (~90 rpm, laundry pinned to the wall). A lump of laundry
makes the motor work harder lifting it up one side and less letting it come down the other: the control board
reads that ripple in motor power/torque. The motor is the sensor. Too much imbalance -> stop, tumble to
redistribute, retry (LG: error after 3 attempts) or spin slower.

VIEW (screen coordinates, y grows DOWN): FRONT view of a front-loader, drum seen face-on through a cut-away.
  - drum centre (540, 860). Drum turns CLOCKWISE on screen = angle INCREASING (cairo: 0 = right, pi/2 = bottom).
  - lump at angle a: on the LEFT side (a ~ pi) it moves UP (towards a = 3pi/2 = top) -> "UPHILL" on the left,
    on the RIGHT side (a ~ 0) it moves DOWN -> "DOWNHILL" on the right.
  - extra motor power to lift the lump ~ gravity torque = -cos(a): max at a = pi (left side, rising), min at a = 0.
  - centrifugal pull on the drum points from the centre TOWARDS the lump; the tub shifts that way (hook shake).
  - motor below the tub, belt up to the drum pulley; control board top-left of the cabinet, wire down to the motor.
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="washer-towel-balance",
    title="Your washer can feel one towel out of place 🧺 #Shorts",
    description=("One balled-up towel can stop the spin. Your washer feels it through the motor.\n\n"
                 "#Shorts #howthingswork #washingmachine #laundry #cogwise"),
    hashtags=["Shorts", "howthingswork", "washingmachine", "laundry", "cogwise"],
    sources=[
        "https://patents.google.com/patent/US20050283918A1/en",
        "https://patents.google.com/patent/US20110314616A1/en",
        "https://www.lg.com/us/support/help-library/ue-error-code-top-load-washer-CT00000305-1394563702295",
        "https://www.samsung.com/uk/support/home-appliances/my-samsung-washing-machine-is-showing-a-ue-code-during-a-spin-cycle-what-can-i-do",
        "https://www.ifixit.com/Wiki/LG_Washer_UE_Code",
    ],
)

BEATS = [
    dict(dur=5.6, title="ONE TOWEL", caption="One wet towel can stop your washer from spinning, and it's not broken."),
    dict(dur=3.8, title="THE SECRET", caption="It felt that towel, and it's protecting itself."),
    dict(dur=7.0, title="1 · THE SLOW TURN", caption="Before the fast spin, the drum turns slowly, about ninety rpm, and the laundry hugs the wall."),
    dict(dur=5.4, title="2 · BALANCED", caption="Spread evenly, the load is balanced and the motor's effort stays steady."),
    dict(dur=5.6, title="3 · ONE LUMP", caption="But one towel, balled up, puts all its weight in a single spot."),
    dict(dur=6.4, title="UPHILL · DOWNHILL", caption="Every turn, the motor hauls that lump uphill, then it rolls back down for free."),
    dict(dur=6.8, title=None, caption="The control board reads that rise and dip in motor power. The motor is the sensor.", card='sensor'),
    dict(dur=7.2, title=None, caption="Why care? At fourteen hundred rpm, a one-kilo lump pulls like over half a tonne, twelve hundred pounds.", card='force'),
    dict(dur=5.8, title="SHAKE IT LOOSE", caption="So the washer stops and tumbles left, then right, to shake the laundry loose."),
    dict(dur=5.8, title="TRY AGAIN", caption="Then it tries again. Some LG washers show an error after three failed tries."),
    dict(dur=4.8, title="OR SPIN SLOWER", caption="Others keep spinning, just slower, so your clothes come out wetter."),
    dict(dur=5.0, title="FELT, NOT SEEN", caption="Your washer never sees that towel. It feels it, through the motor."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def sstep(t, t0, d=0.3):
    return ease(clamp((t - t0) / d))

STEEL = hexc('#9aa3ab'); STEEL_D = hexc('#6d757c')
GLASS = hexc('#bfe3df'); DRUM_C = hexc('#c9ccd0')
TOWEL = hexc('#e4472f'); TOWEL_D = hexc('#a82f1d')
BLUE = hexc('#2f6fb3')
CLOTH = [hexc('#2f6fb3'), hexc('#f2b134'), hexc('#1f8a8a'), hexc('#8a6fb3'), hexc('#5a9c4a')]

# ---------------------------------------------------------------- geometry
CX0, CX1, CY0, CY1 = 170, 910, 330, 1460        # cabinet (front)
OX, OY = 540, 860                               # drum axis
RT, RD = 330, 285                               # tub / drum radius
RL = RD - 34                                    # radius of laundry stuck to the wall
MX, MY = 540, 1340                              # motor pulley
BOARD = (205, 352, 250, 64)                     # control board (x, y, w, h)

# ---------------------------------------------------------------- drum motion (angular speed, rad/s, clockwise > 0)
def omega(t):
    if t < B(1): return 3.4                                   # hook: spinning hard, thumping
    if t < B(1) + 0.9: return 3.4 * (1 - (t - B(1)) / 0.9)    # it stops
    if t < B(2): return 0.0
    if t < B(8): return 1.35                                  # slow turn (~90 rpm, shown slowed)
    if t < B(9):                                              # tumble left / right
        lt = t - B(8)
        if lt < 0.5: return 1.35 * (1 - lt / 0.5)
        return 2.2 * math.sin((lt - 0.5) * math.pi / 1.1)
    if t < B(10):                                             # tries again: speeds up, stops, x3
        lt = (t - B(9)) % 1.9
        return 3.0 * math.sin(math.pi * clamp(lt / 1.5))
    if t < B(11): return 2.3                                  # keeps spinning, slower
    return 1.35

_PH = {}
def phase(t):
    """Integrated drum angle (cached on a 1/50 s grid)."""
    n = int(max(0, t) * 50)
    if n in _PH: return _PH[n]
    k = max([m for m in _PH if m < n], default=0)
    a = _PH.get(k, 0.0)
    for i in range(k, n): a += omega(i / 50) / 50
    _PH[n] = a
    return a

LUMP0 = math.pi * 0.55          # lump starts just below the left-hand side (a ~ 99 deg)

def lump_angle(t):
    return LUMP0 + phase(t)

def imbalance(t):
    """0 = balanced load, 1 = single lump. Used for shake + motor-power ripple."""
    if t < B(2): return 1.0
    if t < B(4): return 0.0
    if t < B(8): return sstep(t, B(4) + 0.3, 1.4)
    if t < B(9): return 1 - 0.75 * sstep(t, B(8) + 1.0, 3.5)     # towel shaken loose -> less lumpy
    if t < B(10): return 0.25
    if t < B(11): return 0.25
    return 1.0

def spread(t):
    """How spread out the red towel is along the wall (0 = ball, 1 = long strip)."""
    if B(8) <= t < B(11): return sstep(t, B(8) + 1.0, 3.5)
    return 0.0

def even_load(t):
    """Alpha of the evenly spread laundry (beats 3-4), fading as it becomes 'one towel'."""
    if t < B(2) + 0.2: return 0.0
    return sstep(t, B(2) + 0.3, 0.6) * (1 - sstep(t, B(4) + 0.2, 0.8))

def shake(t):
    """Tub offset: pulled towards the lump when the drum turns fast with a lump."""
    sp = abs(omega(t))
    k = imbalance(t) * clamp((sp - 1.0) / 2.4)
    if k <= 0: return (0.0, 0.0)
    a = lump_angle(t)
    return (9 * k * math.cos(a), 9 * k * math.sin(a))

def power(t, a=None):
    """Motor power ripple: 0 steady, + while lifting the lump (left side), - letting it fall (right side)."""
    a = lump_angle(t) if a is None else a
    return -math.cos(a) * imbalance(t)

# ---------------------------------------------------------------- drawing
def cabinet(ctx, t):
    rrect(ctx, CX0, CY0, CX1 - CX0, CY1 - CY0, 26); fill_stroke(ctx, PAPER, lw=5)
    for x in (CX0 + 40, CX1 - 40):
        ctx.rectangle(x - 22, CY1, 44, 18); fill_stroke(ctx, INK2, lw=2)
    # control board (top-left) + knob
    x, y, w, h = BOARD
    rrect(ctx, x, y, w, h, 10); fill_stroke(ctx, hexc('#3f7a4f'), lw=4)
    for i in range(5):
        ctx.rectangle(x + 20 + i * 44, y + 20, 26, 24); setc(ctx, INK); ctx.fill()
    ctx.arc(800, 384, 26, 0, 6.28); fill_stroke(ctx, FILL3, lw=4)
    rrect(ctx, 600, 368, 130, 34, 6); fill_stroke(ctx, INK, lw=3)

def wire(ctx, t, glow):
    pts = [(BOARD[0] + 30, BOARD[1] + BOARD[3]), (BOARD[0] + 30, 1250), (MX - 70, 1250), (MX - 70, MY - 30)]
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    setc(ctx, INK2); ctx.set_line_width(5); ctx.set_dash([12, 8]); ctx.stroke(); ctx.set_dash([])
    if glow > 0:
        # pulses travel from the motor UP to the board (the motor reports its effort)
        L = [0.0]
        for p, q in zip(pts, pts[1:]): L.append(L[-1] + math.dist(p, q))
        for k in range(6):
            u = 1 - ((k / 6 + t * 0.35) % 1)
            d = u * L[-1]
            for i in range(1, len(L)):
                if L[i] >= d:
                    f = (d - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
                    x = lerp(pts[i - 1][0], pts[i][0], f); y = lerp(pts[i - 1][1], pts[i][1], f)
                    ctx.arc(x, y, 8, 0, 6.28); setc(ctx, MUSTARD, glow); ctx.fill_preserve()
                    setc(ctx, INK, glow); ctx.set_line_width(2); ctx.stroke()
                    break

def motor(ctx, t):
    ph = phase(t) * 4.0
    # belt from the motor pulley up to the drum pulley (behind the tub)
    for sx in (-1, 1):
        ctx.move_to(MX + sx * 26, MY); ctx.line_to(OX + sx * 95, OY + RT - 20)
        setc(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    rrect(ctx, MX - 110, MY - 40, 220, 100, 16); fill_stroke(ctx, STEEL, lw=5)
    for i in range(6):
        ctx.move_to(MX - 90 + i * 34, MY - 30); ctx.line_to(MX - 90 + i * 34, MY + 50)
        setc(ctx, STEEL_D); ctx.set_line_width(4); ctx.stroke()
    ctx.arc(MX, MY, 30, 0, 6.28); fill_stroke(ctx, FILL3, lw=4)
    ctx.move_to(MX, MY); ctx.line_to(MX + 26 * math.cos(ph), MY + 26 * math.sin(ph))
    setc(ctx, INK); ctx.set_line_width(5); ctx.stroke()

def blob(ctx, x, y, r, col, a=1.0, seed=1, rot=0.0):
    rnd = random.Random(seed)
    n = 9
    pts = []
    for i in range(n):
        ang = rot + 2 * math.pi * i / n
        rr = r * rnd.uniform(0.82, 1.12)
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    ctx.new_path(); ctx.move_to(*pts[0])
    for i in range(n):
        p1 = pts[i]; p2 = pts[(i + 1) % n]
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ctx.curve_to(p1[0], p1[1], p1[0], p1[1], mx, my)
    ctx.close_path()
    setc(ctx, col, a); ctx.fill_preserve(); setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()

def towel(ctx, t, ph):
    """Red towel: a ball at lump_angle, or (when shaken loose) a strip along the wall."""
    a = lump_angle(t)
    sp = spread(t)
    if sp < 0.05:
        x, y = OX + RL * math.cos(a), OY + RL * math.sin(a)
        blob(ctx, x, y, 52, TOWEL, 1, seed=3, rot=a)
        # stripes of the towel
        for k in (-1, 1):
            ctx.arc(x, y, 26 + 6 * k, a + 0.4, a + 2.2); setc(ctx, TOWEL_D); ctx.set_line_width(4); ctx.stroke()
        return
    half = lerp(0.2, 1.5, sp)        # half-angle of the strip (rad)
    th = lerp(70, 26, sp)
    ctx.new_path()
    ctx.arc(OX, OY, RD - 4, a - half, a + half)
    ctx.arc_negative(OX, OY, RD - 4 - th, a + half, a - half)
    ctx.close_path(); setc(ctx, TOWEL); ctx.fill_preserve(); setc(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    for k in range(1, 6):
        aa = a - half + 2 * half * k / 6
        ctx.move_to(OX + (RD - 6) * math.cos(aa), OY + (RD - 6) * math.sin(aa))
        ctx.line_to(OX + (RD - th) * math.cos(aa), OY + (RD - th) * math.sin(aa))
        setc(ctx, TOWEL_D); ctx.set_line_width(3); ctx.stroke()

def drum(ctx, t):
    dx, dy = shake(t)
    ctx.save(); ctx.translate(dx, dy)
    # outer tub
    ctx.arc(OX, OY, RT, 0, 6.28); fill_stroke(ctx, FILL3, lw=6)
    # drum
    ctx.arc(OX, OY, RD, 0, 6.28); fill_stroke(ctx, DRUM_C, lw=5)
    ph = phase(t)
    # perforations ring + lifters, turning with the drum
    for k in range(36):
        aa = ph + k * 2 * math.pi / 36
        for r in (RD - 18,):
            ctx.arc(OX + r * math.cos(aa), OY + r * math.sin(aa), 5, 0, 6.28); setc(ctx, INK2, 0.5); ctx.fill()
    ctx.arc(OX, OY, RD - 95, 0, 6.28); setc(ctx, GLASS, 0.35); ctx.fill()
    for k in range(3):
        aa = ph + 0.5 + k * 2 * math.pi / 3
        ctx.save(); ctx.translate(OX + (RD - 18) * math.cos(aa), OY + (RD - 18) * math.sin(aa)); ctx.rotate(aa)
        ctx.move_to(14, -26); ctx.line_to(-30, -12); ctx.line_to(-30, 12); ctx.line_to(14, 26); ctx.close_path()
        fill_stroke(ctx, STEEL, lw=4); ctx.restore()
    # axle
    ctx.arc(OX, OY, 26, 0, 6.28); fill_stroke(ctx, STEEL_D, lw=4)
    # evenly spread laundry
    ea = even_load(t)
    if ea > 0:
        for k in range(6):
            aa = lump_angle(t) + k * 2 * math.pi / 6
            blob(ctx, OX + RL * math.cos(aa), OY + RL * math.sin(aa), 38, CLOTH[k % 5] if k else TOWEL, ea, seed=10 + k, rot=aa)
    # the towel (hidden while the even load is shown)
    ta = 1.0 - ea
    if ta > 0.02:
        ctx.push_group(); towel(ctx, t, ph); ctx.pop_group_to_source(); ctx.paint_with_alpha(ta)
    ctx.restore()

def rotation_arrow(ctx, t, a, ccw=False):
    """Curved arrow outside the tub showing the drum's turning direction (clockwise by default)."""
    if a <= 0: return
    r = RT + 34
    n = 20
    s0, s1 = (-2.25, -1.45) if not ccw else (-1.45, -2.25)
    ctx.new_path()
    for i in range(n + 1):
        aa = s0 + (s1 - s0) * i / n
        (ctx.move_to if i == 0 else ctx.line_to)(OX + r * math.cos(aa), OY + r * math.sin(aa))
    setc(ctx, TEAL, a); ctx.set_line_width(7); ctx.stroke()
    ex, ey = OX + r * math.cos(s1), OY + r * math.sin(s1)
    d = 1 if s1 > s0 else -1
    tx, ty = -math.sin(s1) * d, math.cos(s1) * d
    straight_arrow(ctx, ex - tx * 20, ey - ty * 20, ex + tx * 6, ey + ty * 6, TEAL, a, lw=7, head=16)

def thuds(ctx, t):
    """Hook: red impact marks where the tub slams the cabinet, on the lump's side."""
    if t > B(1) + 0.4: return
    a = lump_angle(t)
    k = clamp(abs(omega(t)) / 3.4) * clamp(t / 0.3)
    hit = max(0.0, math.cos(a - math.pi)) ** 6 + max(0.0, math.cos(a)) ** 6
    for side, cond in ((CX0 + 18, math.cos(a) < 0), (CX1 - 18, math.cos(a) > 0)):
        if not cond: continue
        s = -1 if side < OX else 1
        for i in range(3):
            y = OY - 50 + i * 50
            ctx.move_to(side + s * 10, y); ctx.line_to(side + s * (40 + 20 * hit), y + (i - 1) * 18)
            setc(ctx, RED, k * (0.3 + 0.7 * hit)); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)

def stage(ctx, t):
    cabinet(ctx, t)
    glow = win(t, B(5) + 0.4, B(7) + 0.2, 0.4) + win(t, B(11) + 0.6, B(12), 0.4)
    wire(ctx, t, clamp(glow))
    motor(ctx, t)
    drum(ctx, t)
    thuds(ctx, t)
    # turning-direction arrow (clockwise) whenever the drum turns steadily
    ra = bw(t, 2, 6)
    rotation_arrow(ctx, t, ra)

def overlays(ctx, t):
    a = lump_angle(t)
    lx, ly = OX + RL * math.cos(a), OY + RL * math.sin(a)
    # hook: the towel, straight away
    k = win(t, 0.3, B(2) - 0.1, 0.3)
    if k > 0:
        tag(ctx, "ONE WET TOWEL", 540, 1220, RED, k, 32)
    k = bw(t, 1)
    if k > 0:
        highlight(ctx, lx, ly, 80, 80, RED, k, t)
        tag(ctx, "IT FELT THIS", 540, 860, RED, k * sstep(t, B(1) + 0.6), 30)
    # slow turn
    k = bw(t, 2)
    if k > 0:
        tag(ctx, "≈ 90 RPM", 780, 470, TEAL, k * sstep(t, B(2) + 0.8), 28)
        tag(ctx, "PINNED TO THE WALL", 540, 1240, INK, k * sstep(t, B(2) + 3.6), 26)
    k = bw(t, 3)
    if k > 0:
        tag(ctx, "WEIGHT ALL AROUND", 540, 1240, TEAL, k, 26)
    k = bw(t, 4)
    if k > 0:
        highlight(ctx, lx, ly, 80, 80, RED, k * sstep(t, B(4) + 1.4), t)
        tag(ctx, "ALL THE WEIGHT · ONE SPOT", 540, 1240, RED, k * sstep(t, B(4) + 1.4), 26)
    # uphill / downhill
    k = bw(t, 5)
    if k > 0:
        up = 0.3 + 0.7 * clamp(-math.cos(a) * 1.5)      # bright while the lump is on the rising (left) side
        dn = 0.3 + 0.7 * clamp(math.cos(a) * 1.5)       # bright while it is on the falling (right) side
        straight_arrow(ctx, 135, 980, 135, 740, RED, k * up, lw=8, head=18)
        straight_arrow(ctx, 945, 740, 945, 980, TEAL, k * dn * sstep(t, B(5) + 2.6), lw=8, head=18)
        tag(ctx, "UPHILL · HARD", 300, 1240, RED, k * up, 26)
        tag(ctx, "DOWNHILL · FREE", 780, 1240, TEAL, k * dn * sstep(t, B(5) + 2.6), 26)
        tag(ctx, "MOTOR", MX, MY + 95, INK, k, 24)
    # control board
    k = win(t, B(11) + 0.4, B(12), 0.4)
    if k > 0:
        highlight(ctx, MX, MY + 10, 140, 70, MUSTARD, k, t)
        tag(ctx, "THE MOTOR FEELS IT", 540, 1240, RED, k * sstep(t, B(11) + 1.4), 28)
    # tumble
    k = bw(t, 8)
    if k > 0:
        tag(ctx, "LEFT · RIGHT · LEFT", 540, 1240, TEAL, k * sstep(t, B(8) + 0.6), 26)
    k = bw(t, 10)
    if k > 0:
        tag(ctx, "SLOWER SPIN", 540, 1240, BLUE, k, 26)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    stage(ctx, t)
    overlays(ctx, t)

# ---------------------------------------------------------------- HUD (top zone)
def _panel(ctx, a, x=60, y=175, w=960, h=300):
    rrect(ctx, x, y, w, h, 18); setc(ctx, CREAM, 0.97 * a); ctx.fill_preserve()
    setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()

def power_graph(ctx, t, a):
    """Live trace of motor power over the last few seconds (beats 4-6)."""
    _panel(ctx, a)
    text_c(ctx, "MOTOR POWER", 210, 225, 28, INK, True, 2, a)
    x0, x1, yc = 110, 980, 350
    ctx.move_to(x0, yc); ctx.line_to(x1, yc); setc(ctx, INK2, 0.5 * a); ctx.set_line_width(2)
    ctx.set_dash([8, 8]); ctx.stroke(); ctx.set_dash([])
    span = 4.0
    ctx.new_path()
    for i in range(121):
        u = i / 120; tt = t - span * (1 - u)
        y = yc - 85 * power(max(0.0, tt)) if tt >= B(3) else yc
        x = lerp(x0, x1, u)
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    setc(ctx, RED if imbalance(t) > 0.2 else TEAL, a); ctx.set_line_width(6); ctx.stroke()
    p = power(t)
    ctx.arc(x1, yc - 85 * p, 10, 0, 6.28); setc(ctx, INK, a); ctx.fill()
    lab = "STEADY" if imbalance(t) < 0.2 else ("LIFTING · HARDER" if p > 0.3 else ("FALLING · EASIER" if p < -0.3 else ""))
    text_c(ctx, lab, 820, 225, 28, TEAL if lab == "STEADY" else RED, True, 2, a)

def tries_panel(ctx, t, a):
    _panel(ctx, a)
    lt = t - B(9)
    for i in range(3):
        k = a * sstep(lt, 0.3 + 1.9 * i, 0.3)
        x = 200 + i * 240
        ctx.arc(x, 300, 70, 0, 6.28); fill_stroke(ctx, PAPER, lw=4, alpha=k)
        text_c(ctx, f"TRY {i + 1}", x, 312, 32, INK, True, 2, k)
        if lt > 1.6 + 1.9 * i:
            kk = a * sstep(lt, 1.6 + 1.9 * i, 0.2)
            ctx.move_to(x - 40, 260); ctx.line_to(x + 40, 340); ctx.move_to(x + 40, 260); ctx.line_to(x - 40, 340)
            setc(ctx, RED, kk); ctx.set_line_width(8); ctx.stroke()
    k = a * sstep(lt, 4.3, 0.3)
    rrect(ctx, 790, 250, 150, 100, 12); fill_stroke(ctx, INK, stroke=RED, lw=4, alpha=k)
    text_c(ctx, "ERROR", 865, 315, 36, RED, True, 2, k)
    text_c(ctx, "LG: 3 TRIES, THEN AN ERROR CODE", 540, 440, 26, INK, True, 1.5, a)

def slower_panel(ctx, t, a):
    _panel(ctx, a)
    lt = t - B(10)
    text_c(ctx, "SPIN SPEED", 200, 228, 28, INK, True, 2, a)
    # two bars: full spin vs reduced spin (patent example: 900 -> 700 rpm)
    for i, (lab, frac, col) in enumerate((("FULL", 1.0, INK2), ("WITH A LUMP", 700 / 900, BLUE))):
        y = 270 + i * 80
        w = 560 * frac * (1 if i == 0 else sstep(lt, 0.4, 0.8))
        rrect(ctx, 310, y, 560, 46, 10); fill_stroke(ctx, PAPER, lw=3, alpha=a)
        if w > 4:
            rrect(ctx, 310, y, w, 46, 10); fill_stroke(ctx, col, lw=3, alpha=a)
        text_c(ctx, lab, 190, y + 34, 24, col, True, 1.5, a)
    text_c(ctx, "LESS WATER SPUN OUT = WETTER CLOTHES", 540, 445, 26, BLUE, True, 1.5, a * sstep(lt, 2.2, 0.3))
    for k in range(4):
        u = (lt * 1.3 + k / 4) % 1
        ctx.arc(900 + 18 * (k % 2), lerp(290, 420, u), 7, 0, 6.28); setc(ctx, BLUE, a * sstep(lt, 2.2, 0.3)); ctx.fill()

def draw_hud(ctx, t, E):
    a = win(t, B(3) + 0.2, B(6), 0.35)
    if a > 0: power_graph(ctx, t, a)
    a = win(t, B(9) + 0.1, B(10), 0.3)
    if a > 0: tries_panel(ctx, t, a)
    a = win(t, B(10) + 0.1, B(11), 0.3)
    if a > 0: slower_panel(ctx, t, a)

SFX = [(0.3, 'pop'), (B(1) + 0.6, 'pop'), (B(2) + 0.8, 'pop'), (B(2) + 3.6, 'pop'), (B(3) + 0.3, 'pop'),
       (B(4) + 1.4, 'pop'), (B(5) + 0.3, 'pop'), (B(5) + 2.6, 'pop'), (B(8) + 0.6, 'click'),
       (B(9) + 0.3, 'pop'), (B(9) + 2.2, 'pop'), (B(9) + 4.1, 'pop'), (B(9) + 4.3, 'click'),
       (B(10) + 0.4, 'pop'), (B(11) + 1.4, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_sensor(ctx, t, lt, a):
    card_frame(ctx, "THE MOTOR IS THE SENSOR", a, "ONE BUMP PER TURN = A LUMP", RED)
    rows = (("EVEN LOAD", 0.0, TEAL, 320), ("ONE LUMP", 1.0, RED, 455))
    for lab, amp, col, yc in rows:
        k = a * (1 if amp == 0 else sstep(lt, 1.2, 0.4))
        text_c(ctx, lab, 225, yc + 9, 26, col, True, 1.5, k)
        ctx.move_to(340, yc); ctx.line_to(950, yc); setc(ctx, INK2, 0.4 * k); ctx.set_line_width(2); ctx.stroke()
        ctx.new_path()
        n = 140; prog = clamp(lt / 2.2)
        for i in range(n + 1):
            u = i / n
            if u > prog: break
            x = lerp(340, 950, u)
            y = yc - 48 * amp * math.sin(u * 3 * 2 * math.pi)
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        setc(ctx, col, k); ctx.set_line_width(6); ctx.stroke()
    k = a * sstep(lt, 3.0, 0.3)
    for j in range(3):
        x = lerp(340, 950, (j + 0.25) / 3)
        text_c(ctx, "UPHILL", x, 390, 20, RED, True, 1, k)

def card_force(ctx, t, lt, a):
    card_frame(ctx, "1 KG · 2.2 LB AT 1,400 RPM", a, "PULLS LIKE ≈ 550 KG · 1,200 LB", RED)
    cx, cy, r = 300, 395, 120
    ang = lt * 9.0
    ctx.arc(cx, cy, r, 0, 6.28); fill_stroke(ctx, DRUM_C, lw=5, alpha=a)
    ctx.arc(cx, cy, 14, 0, 6.28); fill_stroke(ctx, STEEL_D, lw=3, alpha=a)
    lx, ly = cx + (r - 26) * math.cos(ang), cy + (r - 26) * math.sin(ang)
    blob(ctx, lx, ly, 24, TOWEL, a, seed=3, rot=ang)
    # outward pull, from the axle through the lump
    g = sstep(lt, 0.8, 1.2)
    L = r + 10 + 25 * g
    straight_arrow(ctx, cx, cy, cx + L * math.cos(ang), cy + L * math.sin(ang), RED, a * g, lw=8, head=16)
    # the same pull as weights on a hook
    k = a * sstep(lt, 2.0, 0.4)
    text_c(ctx, "=", 520, 410, 64, INK, True, 0, k)
    for i in range(5):
        kk = a * sstep(lt, 2.2 + 0.25 * i, 0.25)
        x = 620 + (i % 3) * 110; y = 300 + (i // 3) * 110
        if i >= 3: x += 55
        ctx.move_to(x - 40, y + 90); ctx.line_to(x - 28, y + 20); ctx.line_to(x + 28, y + 20); ctx.line_to(x + 40, y + 90); ctx.close_path()
        fill_stroke(ctx, INK2, lw=3, alpha=kk)
        ctx.arc(x, y + 14, 12, math.pi, 2 * math.pi); setc(ctx, INK, kk); ctx.set_line_width(5); ctx.stroke()
        text_c(ctx, "110", x, y + 72, 24, CREAM, True, 0, kk)
    text_c(ctx, "110 KG = 240 LB EACH", 730, 535, 22, INK2, True, 0, a * sstep(lt, 3.4, 0.3))

CARDS = {'sensor': card_sensor, 'force': card_force}
