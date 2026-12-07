"""Cogwise episode: Your bathroom scale weighs you by bending metal.
One idea: each foot holds a small aluminium bar (load cell); your weight bends it a tiny bit; a strain gauge glued on it
stretches, its resistance rises (~0.1 %), the four gauges are wired into ONE Wheatstone bridge, so the wiring itself sums the four feet
(in millivolts) and the chip just reads that sum.
Technician angle: on thick carpet the rug pushes up on the scale's belly -> the bars bend less -> you read lighter;
the tap wakes the scale and it records the empty bars as zero.

VIEW (screen coordinates, y grows DOWN):
- Top: the whole scale seen from the side, at a small size (platform y 600, feet y 700-745, floor y 745).
  A stylised foot steps down on the left half of the platform; a small LCD sits on the right end.
- Bottom: a magnified section of the RIGHT foot (panel x 120..960, y 880..1420), linked by a magnifier circle.
  The foot post rises from the rubber pad (floor y 1380). The aluminium bar is CLAMPED on the post at its LEFT end
  (root x 260..350) and sticks out to the right (cantilever). The top plate presses its FREE RIGHT END DOWN through a
  stud at x 840. Loaded -> tip moves DOWN (larger y). For a cantilever loaded down at the tip, the TOP surface near the
  root is in TENSION: the strain gauge sits there and STRETCHES. Bend is exaggerated on screen (labelled).
"""
import math, cairo
from cogwise.style import *

META = dict(
    slug="scale-bending-metal",
    title="Your bathroom scale weighs you by bending metal ⚖️ #Shorts",
    description=("Four tiny aluminium bars bend under you. A stretched wire, a bridge circuit and a chip do the rest.\n\n"
                 "#Shorts #howthingswork #bathroomscale #sensors #cogwise"),
    hashtags=["Shorts", "howthingswork", "bathroomscale", "sensors", "engineering", "cogwise"],
    sources=[
        "https://www.hbkworld.com/en/knowledge/resource-center/articles/what-is-a-load-cell-and-how-does-a-load-cell-work",
        "https://www.ni.com/en/shop/data-acquisition/sensor-fundamentals/measuring-strain-with-strain-gages.html",
        "https://www.marsden-weighing.co.uk/blogs/news/why-weigh-less-carpet",
        "https://greatergoods.freshdesk.com/support/solutions/articles/47001209607-how-to-calibrate-bathroom-scale",
        "https://www.withings.com/us/en/health-insights/about-scales-accuracy",
        "https://learn.sparkfun.com/tutorials/getting-started-with-load-cells/combinator-basics",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("YOUR SCALE", "Your bathroom scale weighs you by bending metal.", None),
    ("THE SECRET", "In each of its four feet, a small aluminium bar bends under your weight.", None),
    ("THE BAR", "One end is fixed to the foot. The top plate pushes the other end down.", None),
    ("TOO SMALL TO SEE", "It bends less than you could ever see, then springs back.", None),
    ("1 · STRAIN GAUGE", "Glued on top is a strain gauge: a thin metal track zigzagging on a film.", None),
    ("STRETCH", "As the bar bends, its top stretches, and the track gets longer and thinner.", None),
    ("MORE RESISTANCE", "That raises its resistance by about a tenth of a percent.", None),
    (None, "All four gauges are wired into one Wheatstone bridge, turning those tiny changes into millivolts.", 'bridge'),
    ("2 · THE CHIP", "So the wiring itself adds all four feet. The chip just reads that sum: your weight.", None),
    ("ON A CARPET", "On thick carpet, the rug pushes up on the scale's belly. The bars bend less, so you read lighter.", None),
    ("THE TAP", "That first tap wakes the chip: with nobody on, it saves each bar's resting signal as zero.", None),
    ("WEIGHT = BEND", "Your weight is really four tiny bends, measured in millivolts.", None),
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
ALU = hexc('#cfd5d9'); ALU_D = hexc('#8f989f'); STEEL_DD = hexc('#5f676d')
GLASS = hexc('#bfe0e3'); BODYC = hexc('#e9e4d8'); RUBBER = hexc('#4a4a4a')
SKIN = hexc('#f0c9a0'); SKIN_D = hexc('#c99a70')
FILM = hexc('#e8c56a'); TRACK = hexc('#c46a2b'); BOARD = hexc('#3f7f5c')
CARPET = hexc('#b8574a'); CARPET_D = hexc('#8e3f35'); LCD = hexc('#c9d8b0')

# ---------------------------------------------------------------- scale (small, top)
SX0, SX1 = 190, 890          # platform x
PY = 600                     # top of the glass
FEET_X = (260, 820)
FLOOR_Y = 745

# ---------------------------------------------------------------- magnified foot (panel)
PNL = (120, 880, 960, 1420)
PF = 1380                    # floor in the panel
POST = (260, 350)            # post x range (root of the bar)
BAR_Y = 1080; BAR_H = 40     # bar top y (unloaded), thickness
BAR_X1 = 890                 # free end
STUD_X = 840
PLATE_Y = 930                # top plate (bottom edge) unloaded
AMP = 46                     # exaggerated tip deflection at full weight (px)
GAUGE = (380, 540)

# ---------------------------------------------------------------- timeline
STEP = 0.35                  # foot lands
CARPET0 = B(9) + 0.3
LIFT = B(10) + 0.15          # foot lifts for the tap beat
TAP = B(10) + 1.3
BACK = B(11) + 0.2           # foot back on for the recap
KG, KG_CARPET = 72.4, 69.8

def foot_on(t):
    """0 = foot in the air, 1 = standing."""
    if t < LIFT: return ramp(t, STEP - 0.25, 0.3) * (1 - win(t, B(3) + 1.5, B(4) - 0.1, 0.4))
    if t < BACK: return 1 - ramp(t, LIFT, 0.4)
    return ramp(t, BACK, 0.4)

def carpet(t):
    return ramp(t, CARPET0, 0.8) * (1 - ramp(t, LIFT, 0.5))

def bend(t):
    """0..1 bar deflection (1 = full weight on hard floor)."""
    return foot_on(t) * (1 - 0.22 * carpet(t))

def reading(t):
    f = foot_on(t)
    if f < 0.98: return 0.0
    if t < LIFT:
        base = KG * ramp(t, STEP + 0.1, 0.7)
        return base - (KG - KG_CARPET) * carpet(t)
    return KG * ramp(t, BACK + 0.3, 0.6)

def state(t):
    s = {'on': foot_on(t), 'd': bend(t), 'carpet': carpet(t), 'kg': reading(t)}
    s['intro'] = win(t, 0.6, B(1) + 0.1, 0.3)
    for i, k in enumerate(['hook', 'secret', 'bar', 'small', 'gauge', 'stretch', 'res', 'card', 'chip',
                           'carp', 'tap', 'recap']):
        s[k] = bw(t, i)
    return s

# ---------------------------------------------------------------- scale (top view, small)
def draw_scale(ctx, t, s):
    sink = 4 * s['d']
    c = s['carpet']
    # floor / carpet
    ctx.move_to(110, FLOOR_Y); ctx.line_to(970, FLOOR_Y); setc(ctx, INK2); ctx.set_line_width(4); ctx.stroke()
    if c > 0:
        hgt = 42 * c
        ctx.move_to(110, FLOOR_Y)
        for i in range(0, 87):
            x = 110 + i * 10
            belly = 1.0 if SX0 + 90 < x < SX1 - 90 else 0.45
            ctx.line_to(x, FLOOR_Y - hgt * belly - (4 if i % 2 else 0) * c)
        ctx.line_to(970, FLOOR_Y); ctx.close_path(); setc(ctx, CARPET, 0.9 * c); ctx.fill()
    # feet
    for fx in FEET_X:
        rrect(ctx, fx - 32, 700 + sink, 64, 40, 8); fill_stroke(ctx, ALU_D, lw=4)
        rrect(ctx, fx - 36, 734, 72, 12, 5); fill_stroke(ctx, RUBBER, lw=3)
    # body + glass
    rrect(ctx, SX0 + 10, 618 + sink, SX1 - SX0 - 20, 84, 18); fill_stroke(ctx, BODYC, lw=5)
    rrect(ctx, SX0, PY + sink, SX1 - SX0, 22, 8); fill_stroke(ctx, GLASS, lw=4)
    # chip board under the glass, wires to the feet
    bx, by = 540, 660 + sink
    for fx in FEET_X:
        ctx.move_to(bx, by); ctx.line_to(fx, 690 + sink)
        setc(ctx, TRACK, 0.9); ctx.set_line_width(3); ctx.stroke()
    rrect(ctx, bx - 50, by - 16, 100, 32, 5); fill_stroke(ctx, BOARD, lw=3)
    ctx.rectangle(bx - 16, by - 10, 32, 20); setc(ctx, INK); ctx.fill()
    # LCD on the right end
    rrect(ctx, 740, 530 + sink, 140, 64, 8); fill_stroke(ctx, INK2, lw=3)
    rrect(ctx, 750, 538 + sink, 120, 48, 5); setc(ctx, LCD); ctx.fill()
    ctx.select_font_face(CAPTION_FONT, 0, 0); ctx.set_font_size(36); setc(ctx, INK)
    txt = "%.1f" % s['kg']; e = ctx.text_extents(txt)
    ctx.move_to(836 - e.x_advance, 576 + sink); ctx.show_text(txt)
    ctx.select_font_face(SANS, 0, 1); ctx.set_font_size(16); ctx.move_to(842, 576 + sink); ctx.show_text("kg")
    # the foot (side view), coming down from above
    on = s['on']
    dy = -160 * (1 - on) + sink
    if on > 0.02: draw_foot(ctx, 440, PY + dy, on)

def draw_foot(ctx, cx, ysole, a):
    """Side-view bare foot, toes to the right, sole at ysole."""
    ctx.save(); ctx.translate(cx, ysole)
    ctx.move_to(-150, 0); ctx.line_to(150, 0)
    ctx.curve_to(185, 0, 190, -38, 150, -50)        # toes
    ctx.curve_to(90, -62, 40, -80, 0, -120)          # top of the foot
    ctx.line_to(-30, -300); ctx.line_to(-140, -300)  # shin
    ctx.line_to(-145, -110)
    ctx.curve_to(-170, -80, -175, -20, -150, 0)      # heel
    ctx.close_path()
    setc(ctx, SKIN, a); ctx.fill_preserve(); setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(120, -10); ctx.curve_to(135, -20, 140, -35, 130, -45); setc(ctx, SKIN_D, a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()

def magnifier(ctx):
    fx = FEET_X[1]
    ctx.arc(fx, 705, 70, 0, 2 * math.pi); setc(ctx, INK2); ctx.set_line_width(4)
    ctx.set_dash([10, 8]); ctx.stroke()
    ctx.move_to(fx - 66, 730); ctx.line_to(PNL[0] + 20, PNL[1]); ctx.stroke()
    ctx.move_to(fx + 66, 730); ctx.line_to(PNL[2] - 20, PNL[1]); ctx.stroke(); ctx.set_dash([])

# ---------------------------------------------------------------- magnified load cell
def bar_y(x, d, off=0.0):
    """y of a point on the bar at x (off: 0 = top surface, BAR_H = bottom). Cantilever with a tip load."""
    xr = POST[1]; L = BAR_X1 - xr
    u = clamp((x - xr) / L)
    return BAR_Y + off + AMP * d * u * u * (3 - u) / 2

def draw_panel(ctx, t, s):
    x0, y0, x1, y1 = PNL
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 24); fill_stroke(ctx, CREAM, lw=4)
    d = s['d']; c = s['carpet']
    # floor (or carpet) in the panel
    ctx.move_to(x0 + 10, PF); ctx.line_to(x1 - 10, PF); setc(ctx, INK2); ctx.set_line_width(4); ctx.stroke()
    if c > 0:
        ctx.rectangle(x0 + 10, PF - 18 * c, x1 - x0 - 20, 18 * c); setc(ctx, CARPET, 0.85 * c); ctx.fill()
        for i in range(30):
            xx = x0 + 22 + i * 27
            ctx.move_to(xx, PF); ctx.line_to(xx + 4, PF - 26 * c); setc(ctx, CARPET_D, c); ctx.set_line_width(3); ctx.stroke()
    # rubber pad + post (part of the foot)
    rrect(ctx, POST[0] - 40, PF - 46, (POST[1] - POST[0]) + 80, 46, 10); fill_stroke(ctx, RUBBER, lw=4)
    ctx.rectangle(POST[0], BAR_Y, POST[1] - POST[0], PF - 46 - BAR_Y); fill_stroke(ctx, ALU_D, lw=4)
    # the bar (polygon following the bent centre line)
    xs = [POST[0] + i * (BAR_X1 - POST[0]) / 60 for i in range(61)]
    ctx.move_to(xs[0], bar_y(xs[0], d))
    for x in xs[1:]: ctx.line_to(x, bar_y(x, d))
    for x in reversed(xs): ctx.line_to(x, bar_y(x, d, BAR_H))
    ctx.close_path(); fill_stroke(ctx, ALU, lw=4)
    # clamp bolts on the post
    for bx in (POST[0] + 25, POST[1] - 25):
        ctx.arc(bx, BAR_Y + BAR_H / 2, 9, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=2)
    # top plate + stud pressing on the free end
    tip = bar_y(STUD_X, d)
    pd = tip - BAR_Y
    rrect(ctx, x0 + 20, PLATE_Y - 34 + pd, x1 - x0 - 40, 34, 8); fill_stroke(ctx, GLASS, lw=4)
    ctx.rectangle(STUD_X - 18, PLATE_Y + pd, 36, tip - PLATE_Y - pd); fill_stroke(ctx, STEEL_DD, lw=3)
    # strain gauge on the top surface near the root
    g0, g1 = GAUGE
    st = s['d']
    ext = 6 * st                      # drawn stretch of the film
    pts = []
    for i in range(41):
        x = g0 - ext / 2 + (g1 - g0 + ext) * i / 40
        pts.append((x, bar_y(x, d)))
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    for p in reversed(pts): ctx.line_to(p[0], p[1] - 12)
    ctx.close_path(); fill_stroke(ctx, FILM, lw=2)
    # zigzag track (lengthwise loops)
    col = lerpc(TRACK, RED, clamp(st))
    n = 7
    ctx.new_path()
    for k in range(n):
        yy_off = -2 - k * (8.0 / (n - 1)) - 1
        xa, xb = g0 + 8 - ext / 2, g1 - 8 + ext / 2
        if k % 2 == 0: ctx.move_to(xa, bar_y(xa, d) + yy_off) if k == 0 else ctx.line_to(xa, bar_y(xa, d) + yy_off); ctx.line_to(xb, bar_y(xb, d) + yy_off)
        else: ctx.line_to(xb, bar_y(xb, d) + yy_off); ctx.line_to(xa, bar_y(xa, d) + yy_off)
    setc(ctx, col); ctx.set_line_width(1.6); ctx.stroke()
    # lead wires to the chip (leave the panel to the top-left)
    ctx.move_to(g0 + 4, bar_y(g0, d) - 10); ctx.curve_to(g0 - 40, 1010, 220, 990, 170, 960)
    setc(ctx, TRACK); ctx.set_line_width(4); ctx.stroke()
    # labels inside the panel
    text_c(ctx, "BEND EXAGGERATED", 790, 1405, 18, INK2, True, 1, 0.8)

def overlays(ctx, t, s):
    d = s['d']
    a = s['intro']
    if a > 0:
        tag(ctx, "BENDING METAL", 540, 1180, RED, a, 30)
    a = s['secret']
    if a > 0:
        highlight(ctx, FEET_X[1], 705, 80, 60, RED, a, t)
        tag(ctx, "1 OF 4 FEET", 820, 820, RED, a, 22)
        tag(ctx, "ALUMINIUM BAR", 620, 1200, INK, a, 26)
    a = s['bar']
    if a > 0:
        tag(ctx, "FIXED END", 305, 1230, TEAL, a, 22)
        tag(ctx, "PUSHED DOWN", 760, 1210, RED, a, 22)
        straight_arrow(ctx, 900, 870, 900, 990, RED, a, lw=7, head=13)
        tag(ctx, "TOP PLATE", 520, 900, INK, a, 22)
    a = s['small']
    if a > 0:
        tag(ctx, "INVISIBLE TO THE EYE", 600, 1220, INK, a, 24)
        tag(ctx, "SPRINGS BACK", 600, 1290, TEAL, a * ramp(t, B(3) + 1.6, 0.4), 22)
    a = s['gauge']
    if a > 0:
        highlight(ctx, (GAUGE[0] + GAUGE[1]) / 2, bar_y(460, d) - 6, 110, 34, MUSTARD, a, t)
        tag(ctx, "1 · STRAIN GAUGE", 460, 980, MUSTARD, a, 24)
        tag(ctx, "METAL TRACK ON FILM", 600, 1220, INK, a, 22)
    a = s['stretch']
    if a > 0:
        y = bar_y(460, d) - 40
        straight_arrow(ctx, 440, y, 330, y, RED, a, lw=6, head=11)
        straight_arrow(ctx, 480, y, 590, y, RED, a, lw=6, head=11)
        tag(ctx, "TOP SURFACE STRETCHES", 520, 980, RED, a, 22)
        tag(ctx, "LONGER + THINNER", 600, 1220, INK, a, 22)
    a = s['res']
    if a > 0:
        tag(ctx, "RESISTANCE +0.1 %", 520, 980, RED, a, 26)
    a = s['chip']
    if a > 0:
        highlight(ctx, 540, 660, 70, 30, TEAL, a, t)
        tag(ctx, "2 · CHIP", 540, 790, TEAL, a, 24)
        tag(ctx, "18.3 + 17.9 + 18.4 + 17.8 = 72.4 kg", 540, 1200, INK, a, 22)
        tag(ctx, "72.4 kg · 160 lb", 800, 470, INK, a * ramp(t, B(8) + 1.0, 0.4), 20)
    a = s['carp']
    if a > 0:
        for x in (420, 540, 660):
            straight_arrow(ctx, x, 745, x, 708, RED, a * s['carpet'], lw=6, head=10)
        tag(ctx, "RUG PUSHES UP", 540, 830, RED, a, 22)
        tag(ctx, "LESS BEND", 600, 1220, INK, a, 24)
        tag(ctx, "READS LIGHTER", 800, 470, RED, a, 20)
    a = s['tap']
    if a > 0:
        tag(ctx, "EMPTY = ZERO", 800, 470, TEAL, a * ramp(t, TAP + 0.3, 0.3), 20)
        tag(ctx, "RESTING SIGNAL SAVED", 600, 1220, TEAL, a * ramp(t, TAP + 0.3, 0.3), 22)
    a = s['recap']
    if a > 0:
        tag(ctx, "4 TINY BENDS", 540, 830, RED, a, 24)
        tag(ctx, "WEIGHT = MILLIVOLTS", 600, 1220, INK, a, 24)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    magnifier(ctx)
    draw_panel(ctx, t, s)
    draw_scale(ctx, t, s)
    overlays(ctx, t, s)

def draw_hud(ctx, t, E):
    pop_word(ctx, "TAP", t - TAP, 0.9, MUSTARD, cx=440, cy=420, size=90)
    if 0 < t - TAP < 0.5:
        straight_arrow(ctx, 440, 470, 440, 585, MUSTARD, 1 - (t - TAP) / 0.5, lw=8, head=14)

SFX = [(0.3, 'pop'), (STEP, 'click'), (B(1) + 0.3, 'pop'), (B(2) + 0.3, 'pop'), (B(3) + 0.3, 'pop'),
       (B(4) + 0.3, 'pop'), (B(5) + 0.3, 'pop'), (B(6) + 0.3, 'pop'), (B(8) + 0.3, 'pop'), (B(9) + 0.3, 'pop'),
       (TAP, 'click'), (B(11) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- card: Wheatstone bridge
def _resistor(ctx, x0, y0, x1, y1, col, a, stretch=0.0):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    ang = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0)
    ctx.save(); ctx.translate(mx, my); ctx.rotate(ang)
    ctx.move_to(-L / 2, 0); ctx.line_to(-40 - stretch, 0)
    for i in range(1, 8):
        ctx.line_to(-40 - stretch + (80 + 2 * stretch) * i / 8, (-12 if i % 2 else 12))
    ctx.line_to(40 + stretch, 0); ctx.line_to(L / 2, 0)
    setc(ctx, col, a); ctx.set_line_width(5); ctx.stroke(); ctx.restore()

def card_bridge(ctx, t, lt, a):
    card_frame(ctx, "WHEATSTONE BRIDGE", a, "TINY CHANGE TURNED INTO MILLIVOLTS", RED)
    k = ramp(lt, 1.2, 1.0)
    T, Bt, L, R = (360, 270), (360, 520), (220, 395), (500, 395)
    _resistor(ctx, *T, *L, INK, a)
    _resistor(ctx, *L, *Bt, INK, a)
    _resistor(ctx, *T, *R, lerpc(INK, RED, k), a, stretch=6 * k)
    _resistor(ctx, *R, *Bt, INK, a)
    text_c(ctx, "GAUGE", 470, 300, 22, RED, True, 1, a * k)
    for p in (T, Bt, L, R):
        ctx.arc(p[0], p[1], 7, 0, 2 * math.pi); setc(ctx, INK, a); ctx.fill()
    # supply on the left side, meter across the middle
    ctx.move_to(T[0], T[1]); ctx.line_to(150, T[1]); ctx.line_to(150, Bt[1]); ctx.line_to(Bt[0], Bt[1])
    setc(ctx, INK2, a); ctx.set_line_width(3); ctx.stroke()
    ctx.rectangle(132, 380, 36, 30); fill_stroke(ctx, MUSTARD, lw=3, alpha=a)
    text_c(ctx, "+", 150, 372, 22, INK, True, 0, a)
    ctx.move_to(L[0], L[1]); ctx.line_to(R[0], R[1])
    setc(ctx, INK2, a); ctx.set_line_width(3); ctx.set_dash([8, 6]); ctx.stroke(); ctx.set_dash([])
    ctx.arc(360, 395, 26, 0, 2 * math.pi); fill_stroke(ctx, CREAM, lw=3, alpha=a)
    text_c(ctx, "V", 360, 405, 26, INK, True, 0, a)
    ctx.move_to(R[0], R[1]); ctx.line_to(640, R[1]); setc(ctx, INK2, a); ctx.set_line_width(3); ctx.stroke()
    rrect(ctx, 640, 330, 300, 130, 14); fill_stroke(ctx, INK, lw=3, alpha=a)
    v = 2.1 * k
    ctx.select_font_face(CAPTION_FONT, 0, 0); ctx.set_font_size(64); setc(ctx, lerpc(CREAM, RED, k), a)
    txt = "%.1f mV" % v; e = ctx.text_extents(txt); ctx.move_to(790 - e.x_advance / 2, 418); ctx.show_text(txt)
    text_c(ctx, "BALANCED = 0" if k < 0.5 else "UNBALANCED", 790, 312, 20, INK, True, 1, a)

CARDS = {'bridge': card_bridge}
