"""Cogwise episode: How you accidentally invented the frost-proof hydrant (rework r1, angle "invent").
One idea (dry-barrel hydrant), told as a chain of problems -> fixes, each beat adds ONE new part:
  try 1  : a pipe full of water with the valve on top -> water swells ~9 % as it freezes -> it splits.
  fix 1  : bury the main valve ~1.5 m (5 ft) down, below the frost line; a long stem from the nut turns it.
  problem: after use, water stays trapped in the column above the valve -> it still freezes.
  fix 2  : drain holes at the bottom, into a gravel bed -> the column drains.
  problem: while the hydrant runs, the holes leak too and wash the soil away.
  fix 3  : a plate on the stem covers the holes, only when the valve is fully open; closed = holes uncovered.
  last   : the valve sits UNDER its seat (compression type): city pressure pushes it UP onto the seat = shut.

VIEW (screen coordinates, y grows DOWN): vertical cut-away.
  - winter air y 320..745 ; ground surface y 760 ; frozen soil 760..FROST_Y (1060), unfrozen below ; gravel bed.
  - body above ground x 456..624, barrel below x 470..610, inner cavity x 484..596.
  - seat ring at SEAT_Y (1290). Valve disc UNDER the seat: closed = pressed UP by city pressure,
    open = moved DOWN by the stem (+50 px). Drain covers ride on the same stem: they sit on the drain holes
    (y 1270) only when the valve is open (down); closed = covers 50 px higher = holes uncovered.
  - city main comes from the LEFT into the shoe below the valve: always full of water.
  Flow when open: main (left -> right) -> shoe -> up through the seat -> up the barrel -> out the right nozzle.
  Drain when closed: barrel water -> drain holes (outward, down) -> gravel.
  Try 1 (beats 1-2): no deep valve, no holes: the column is full from the main up to a valve drawn on top.
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="fire-hydrant",
    title="How you accidentally invented the frost-proof hydrant 🧯 #Shorts",
    description=("Three problems, three fixes: a buried valve, drain holes, and a valve the city pressure holds shut.\n\n"
                 "#Shorts #howthingswork #firehydrant #winter #cogwise"),
    hashtags=["Shorts", "howthingswork", "firehydrant", "winter", "engineering", "cogwise"],
    sources=[
        "https://www.fireengineering.com/leadership/the-fire-hydrant/",
        "https://awwa.org/portals/0/files/publications/documents/m17lookinside.pdf",
        "https://www.avkvalves.eu/en/fire-protection/product-insights-fire/hydrants/wet-barrel-hydrants-and-dry-barrel-hydrants",
        "https://patents.google.com/patent/US3980097A",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("IT CAN'T FREEZE", "Minus fifteen Celsius, five Fahrenheit, and your town needs a fire hydrant that can't freeze.", None),
    ("TRY 1 · A FULL PIPE", "First try: a pipe full of water, valve on top.", None),
    (None, "Water swells nine percent as it freezes. The iron cracks overnight.", 'ice'),
    ("FIX 1 · BURY THE VALVE", "Fix one: bury the valve one and a half meters, five feet, below the frost line.", None),
    ("A LONG STEM", "Now a long stem from the nut on top turns it from the street.", None),
    ("STILL FREEZES", "But after use, water stays trapped in the column. It freezes anyway.", None),
    ("FIX 2 · DRAIN HOLES", "Fix two: drill small drain holes at the bottom, into a bed of gravel.", None),
    ("NEW PROBLEM: A LEAK", "Problem: while the hydrant runs, those holes leak too, and wash the soil away.", None),
    ("FIX 3 · A DRAIN COVER", "Fix three: a plate on the stem covers them, but only when fully open.", None),
    ("CLOSED = IT DRAINS", "Close it, the holes uncover, and the column drains itself dry.", None),
    ("PRESSURE KEEPS IT SHUT", "Last trick: the valve sits under its seat, so city pressure, four bar, sixty psi, pushes it shut.", None),
    ("THE DRY-BARREL HYDRANT", "Buried valve, drain holes, pressure seal: you just invented the dry-barrel hydrant.", None),
]
BEATS = [dict(dur=_d(c), title=ti, caption=c, card=k) for ti, c, k in _B]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)

ANCHOR = (540, 1460)

# ---------------------------------------------------------------- palette
SKY_C = hexc('#dfe8ec'); SNOW = hexc('#ffffff')
SOIL = hexc('#c9ad84'); SOIL_D = hexc('#a88c62'); FROZEN = hexc('#d3e2e6')
GRAVEL = hexc('#9c968c'); GRAVEL_L = hexc('#c4beb2')
BODY = hexc('#e4472f'); BODY_D = hexc('#b8351f')
STEEL = hexc('#cfd5d9'); STEEL_D = hexc('#8f989f'); CAVITY = hexc('#f4efe4')
WATER = hexc('#4aa3c4'); WATER_D = hexc('#2f7f9e'); RUBBER = hexc('#3a3a40')
ICE = hexc('#e3f1f6'); MUD = hexc('#7a5f3c')

# ---------------------------------------------------------------- geometry
GROUND_Y = 760
FROST_Y = 1060
SEAT_Y = 1290
IN0, IN1 = 484, 596
BAR0, BAR1 = 470, 610
BOD0, BOD1 = 456, 624
TOP_Y = 470
CAV_TOP = 450
DRAIN_Y = 1270
SHOE = (470, 1290, 140, 150)
MAIN_Y0, MAIN_Y1 = 1350, 1410
NOZ_Y = 580
VALVE_DROP = 50

def ramp(t, a, d): return ease(clamp((t - a) / d))

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    try1 = B(1) <= t < B(3)
    s['try1'] = 1.0 if try1 else 0.0
    s['deep'] = 0.0 if try1 else (1.0 if t < B(1) else ramp(t, B(3) + 0.1, 0.5))
    s['holes_on'] = 1.0 if t < B(1) else (ramp(t, B(6) + 0.3, 0.5) if t >= B(6) else 0.0)
    s['covers_on'] = 1.0 if t < B(1) else (ramp(t, B(8) + 0.3, 0.6) if t >= B(8) else 0.0)
    # valve opening: b4 (stem turns it) until early b5 ; b7 (runs again) until b9 (closed)
    o1 = ramp(t, B(4) + 1.2, 0.8) * (1 - ramp(t, B(5) + 0.1, 0.6))
    o2 = ramp(t, B(7) + 0.3, 0.8) * (1 - ramp(t, B(9) + 0.2, 0.8))
    s['open'] = max(o1, o2)
    # water level in the column (1 = full to the top)
    if t < B(1):
        lv = 0.0
    elif t < B(6):
        lv = ramp(t, B(1) + 0.2, 1.4)                                        # try 1 fills, stays full
    elif t < B(7):
        lv = 1 - ramp(t, B(6) + 1.0, max(0.8, B(7) - B(6) - 1.4))            # fix 2: drains
    elif t < B(9):
        lv = ramp(t, B(7) + 0.8, 1.6)                                        # running again
    else:
        lv = 1 - ramp(t, B(9) + 1.0, max(0.8, B(10) - B(9) - 1.4))           # closed: drains dry
    s['level'] = lv
    s['draining'] = 1.0 if ((B(6) + 0.8 < t < B(7) - 0.2) or (B(9) + 0.8 < t < B(10) - 0.2)) and lv > 0.02 else 0.0
    s['leak'] = win(t, B(7) + 1.0, B(8) + 1.0, 0.3) * (1 - s['covers_on'])
    s['washout'] = ramp(t, B(7) + 1.2, 2.0) * (1 - ramp(t, B(9), 0.6)) if t >= B(7) else 0.0
    s['jet'] = max(win(t, B(4) + 2.4, B(5) + 0.5, 0.3), win(t, B(7) + 2.0, B(9) + 0.5, 0.3))
    s['cap_off'] = 1.0 if (B(4) + 2.1 < t < B(5) + 0.7) or (B(7) + 1.8 < t < B(9) + 0.7) else 0.0
    s['flow'] = max(win(t, B(4) + 1.6, B(5) + 0.3, 0.3), win(t, B(7) + 0.8, B(9) + 0.3, 0.3))
    # ice in the frozen zone of a full column: end of try 1 (after the card) and "still freezes"
    s['ice'] = max(ramp(t, B(3) - 1.6, 0.8) * (1.0 if t < B(3) else 0.0),
                   ramp(t, B(5) + 1.2, 1.2) * (1.0 if t < B(6) else 1 - ramp(t, B(6) + 0.2, 0.6)))
    s['crack'] = (1.0 if B(3) - 1.0 < t < B(3) + 0.2 else 0.0)
    s['crack5'] = 1.0 if B(5) + 2.4 < t < B(6) + 0.2 else 0.0
    s['intro'] = win(t, 0.5, B(1) + 0.1, 0.3)
    s['b1'] = bw(t, 1, 3)
    s['valve'] = bw(t, 3)
    s['stem'] = bw(t, 4)
    s['still'] = bw(t, 5)
    s['holes'] = bw(t, 6)
    s['leakb'] = bw(t, 7)
    s['cover'] = bw(t, 8)
    s['dry'] = bw(t, 9)
    s['press'] = bw(t, 10)
    s['recap'] = bw(t, 11)
    return s

# ---------------------------------------------------------------- helpers
def crystal(ctx, x, y, r, a, col=WHITE, lw=3):
    for k in range(3):
        ang = k * math.pi / 3
        ctx.move_to(x - r * math.cos(ang), y - r * math.sin(ang)); ctx.line_to(x + r * math.cos(ang), y + r * math.sin(ang))
    setc(ctx, col, a); ctx.set_line_width(lw); ctx.stroke()

def drop(ctx, x, y, r, a, col=WATER):
    ctx.move_to(x, y - r * 1.6)
    ctx.curve_to(x + r, y - r * 0.4, x + r, y + r, x, y + r)
    ctx.curve_to(x - r, y + r, x - r, y - r * 0.4, x, y - r * 1.6)
    setc(ctx, col, a); ctx.fill_preserve(); setc(ctx, INK, 0.6 * a); ctx.set_line_width(1.5); ctx.stroke()

def crack_line(ctx, x, y, a, s=1.0):
    ctx.move_to(x, y); ctx.line_to(x + 14 * s, y + 34 * s); ctx.line_to(x - 6 * s, y + 66 * s)
    ctx.line_to(x + 16 * s, y + 100 * s); ctx.line_to(x + 2 * s, y + 130 * s)
    setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()

# ---------------------------------------------------------------- stage
def draw_set(ctx):
    pass

def scenery(ctx, t, s):
    ctx.rectangle(40, 320, 1000, GROUND_Y - 320); setc(ctx, SKY_C); ctx.fill()
    ctx.rectangle(-200, GROUND_Y, 1480, 1800 - GROUND_Y); setc(ctx, SOIL); ctx.fill()
    fa = 0.85 + 0.15 * max(s['valve'], s['still'])
    ctx.rectangle(40, GROUND_Y, 1000, FROST_Y - GROUND_Y); setc(ctx, FROZEN, fa); ctx.fill()
    rnd = random.Random(7)
    for i in range(34):
        x = rnd.uniform(60, 1020); y = rnd.uniform(GROUND_Y + 25, FROST_Y - 20)
        if BAR0 - 30 < x < BAR1 + 30: continue
        crystal(ctx, x, y, rnd.uniform(7, 12), 0.9)
    rnd = random.Random(8)
    for i in range(40):
        x = rnd.uniform(60, 1020); y = rnd.uniform(FROST_Y + 20, 1700)
        ctx.arc(x, y, rnd.uniform(3, 6), 0, 2 * math.pi); setc(ctx, SOIL_D, 0.7); ctx.fill()
    ctx.move_to(40, FROST_Y); ctx.line_to(1040, FROST_Y)
    ctx.set_dash([18, 12]); setc(ctx, TEAL, 0.7 + 0.3 * s['valve']); ctx.set_line_width(4 + 3 * s['valve']); ctx.stroke(); ctx.set_dash([])
    # gravel bed around the shoe: appears with the drain holes (fix 2)
    ga = s['holes_on']
    if ga > 0:
        rnd = random.Random(3)
        for i in range(170):
            x = rnd.uniform(370, 710); y = rnd.uniform(1215, 1470)
            if BAR0 - 4 < x < BAR1 + 4 and y < SHOE[1] + SHOE[3] + 6: continue
            if x < BAR0 and MAIN_Y0 - 10 < y < MAIN_Y1 + 10: continue
            r = rnd.uniform(6, 11)
            ctx.save(); ctx.translate(x, y); ctx.scale(1.0, 0.75); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore()
            setc(ctx, lerpc(GRAVEL, GRAVEL_L, rnd.random()), ga); ctx.fill_preserve()
            setc(ctx, INK2, 0.6 * ga); ctx.set_line_width(1.5); ctx.stroke()
    # washout: leaking water carves muddy hollows beside the holes (fix 2 problem)
    w = s['washout']
    if w > 0:
        for side in (-1, 1):
            xs = BAR0 if side < 0 else BAR1
            ctx.save(); ctx.translate(xs + side * (40 + 40 * w), DRAIN_Y + 50); ctx.scale(1.0, 0.7)
            ctx.arc(0, 0, 30 + 45 * w, 0, 2 * math.pi); ctx.restore()
            setc(ctx, MUD, 0.85 * w); ctx.fill_preserve(); setc(ctx, INK, 0.6 * w); ctx.set_line_width(2); ctx.stroke()
    rrect(ctx, 40, GROUND_Y - 16, 1000, 22, 10); fill_stroke(ctx, SNOW, lw=3)
    for i in range(46):
        x = 60 + (i * 97.3) % 960 + 14 * math.sin(t * 1.3 + i)
        y = 330 + (t * 55 + i * 61.7) % (GROUND_Y - 345)
        if BOD0 - 6 < x < BOD1 + 6 and y > 380: continue
        ctx.arc(x, y, 4 + (i % 3), 0, 2 * math.pi); setc(ctx, SNOW, 0.95); ctx.fill_preserve()
        setc(ctx, INK2, 0.35); ctx.set_line_width(1); ctx.stroke()
    thermometer(ctx, 975, 690, 0.12, 1.0, TEAL, h=150)

def main_and_shoe(ctx, t, s):
    ctx.rectangle(40, MAIN_Y0, BAR0 - 40 + 6, MAIN_Y1 - MAIN_Y0); fill_stroke(ctx, STEEL_D, lw=5)
    ctx.rectangle(40, MAIN_Y0 + 10, BAR0 - 40 + 20, MAIN_Y1 - MAIN_Y0 - 20); setc(ctx, WATER); ctx.fill()
    x, y, w, h = SHOE
    rrect(ctx, x, y, w, h, 24); fill_stroke(ctx, STEEL_D, lw=5)
    rrect(ctx, x + 14, y + 6, w - 28, h - 20, 16); setc(ctx, WATER); ctx.fill()
    ctx.rectangle(x - 4, MAIN_Y0 + 10, 22, MAIN_Y1 - MAIN_Y0 - 20); setc(ctx, WATER); ctx.fill()
    text_c(ctx, "CITY WATER MAIN", 230, MAIN_Y1 + 40, 22, INK, True, 1.5)

def barrel(ctx, t, s):
    ctx.rectangle(BOD0, TOP_Y, BOD1 - BOD0, GROUND_Y - TOP_Y); fill_stroke(ctx, BODY, lw=5)
    ctx.move_to(BOD0 - 6, TOP_Y + 4); ctx.curve_to(BOD0, TOP_Y - 60, BOD1, TOP_Y - 60, BOD1 + 6, TOP_Y + 4)
    ctx.close_path(); fill_stroke(ctx, BODY_D, lw=5)
    rrect(ctx, 518, 384, 44, 38, 4); fill_stroke(ctx, STEEL_D, lw=4)
    rrect(ctx, BOD0 - 14, GROUND_Y - 30, BOD1 - BOD0 + 28, 26, 6); fill_stroke(ctx, BODY_D, lw=4)
    for side in (-1, 1):
        x0 = BOD0 if side < 0 else BOD1
        x1 = x0 + side * 56
        ctx.rectangle(min(x0, x1), NOZ_Y - 26, abs(x1 - x0), 52); fill_stroke(ctx, BODY, lw=4)
        if side < 0 or not s['cap_off']:
            rrect(ctx, min(x1 + side * 10, x1), NOZ_Y - 34, 20, 68, 6); fill_stroke(ctx, BODY_D, lw=4)
    # try 1: a plain valve (hand wheel) on top of the right nozzle
    if s['try1'] > 0:
        vx = BOD1 + 28
        ctx.rectangle(vx - 6, NOZ_Y - 90, 12, 64); fill_stroke(ctx, STEEL_D, lw=3)
        ctx.save(); ctx.translate(vx, NOZ_Y - 96); ctx.scale(1.0, 0.35)
        ctx.arc(0, 0, 34, 0, 2 * math.pi); ctx.restore(); setc(ctx, RED); ctx.set_line_width(8); ctx.stroke()
    ctx.rectangle(BAR0, GROUND_Y - 4, BAR1 - BAR0, SEAT_Y - GROUND_Y + 4); fill_stroke(ctx, STEEL, lw=5)
    ctx.rectangle(IN0, CAV_TOP, IN1 - IN0, SEAT_Y - CAV_TOP); setc(ctx, CAVITY); ctx.fill()
    if s['cap_off']:
        ctx.rectangle(IN1, NOZ_Y - 14, BOD1 + 56 - IN1, 28); setc(ctx, CAVITY); ctx.fill()
    # water inside the column
    lv = s['level']
    bottom = SEAT_Y + (30 if s['try1'] else 0)        # try 1: no seat, column open to the shoe
    if s['try1']:
        ctx.rectangle(IN0, SEAT_Y - 12, IN1 - IN0, 32); setc(ctx, WATER); ctx.fill()
    if lv > 0:
        ytop = lerp(SEAT_Y, CAV_TOP + 6, lv)
        ctx.rectangle(IN0, ytop, IN1 - IN0, bottom - ytop); setc(ctx, WATER, 0.95); ctx.fill()
        if s['ice'] < 0.5:
            ctx.move_to(IN0, ytop)
            for k in range(9):
                xx = IN0 + k * (IN1 - IN0) / 8
                ctx.line_to(xx, ytop + 4 * math.sin(t * 6 + k))
            setc(ctx, WATER_D); ctx.set_line_width(3); ctx.stroke()
        if s['cap_off'] and ytop < NOZ_Y:
            ctx.rectangle(IN1, NOZ_Y - 14, BOD1 + 56 - IN1, 28); setc(ctx, WATER, 0.95); ctx.fill()
        # ice: the part of the column above the frost line turns white
        ia = s['ice']
        if ia > 0:
            y0 = max(ytop, CAV_TOP)
            ctx.rectangle(IN0, y0, IN1 - IN0, FROST_Y - y0); setc(ctx, ICE, ia); ctx.fill()
            for k in range(9):
                crystal(ctx, 512 + (k % 2) * 56, y0 + 40 + k * (FROST_Y - y0 - 60) / 9, 13, ia, TEAL, 3)
    for x in (IN0, IN1):
        ctx.move_to(x, CAV_TOP); ctx.line_to(x, SEAT_Y); setc(ctx, INK); ctx.set_line_width(3); ctx.stroke()
    if s['crack'] or s['crack5']:
        crack_line(ctx, BOD0 + 26, 600, 1.0); crack_line(ctx, BOD1 - 30, 640, 1.0, 0.9)
    # deep valve: seat ring, stem, disc (fix 1 onwards)
    da = s['deep']
    if da > 0:
        for x0, x1 in ((IN0, 505), (575, IN1)):
            ctx.rectangle(x0, SEAT_Y - 10, x1 - x0, 16); fill_stroke(ctx, MUSTARD, lw=3, alpha=da)
    # drain holes through the barrel wall
    ha = s['holes_on']
    if ha > 0:
        hl = max(s['holes'], s['dry'])
        for x0, x1 in ((BAR0 - 2, IN0 + 2), (IN1 - 2, BAR1 + 2)):
            ctx.rectangle(x0, DRAIN_Y - 7, x1 - x0, 14); setc(ctx, lerpc(CAVITY, RED, 0.5 * hl), ha); ctx.fill()
    dy = VALVE_DROP * s['open']
    if da > 0:
        ctx.rectangle(535, 400, 10, SEAT_Y + 10 + dy - 400); fill_stroke(ctx, lerpc(STEEL_D, MUSTARD, s['stem']), lw=2, alpha=da)
    ca = s['covers_on']
    if ca > 0:
        for x0 in (IN0, IN1 - 14):
            ctx.rectangle(x0, DRAIN_Y - 62 + dy, 14, 26); fill_stroke(ctx, lerpc(RUBBER, RED, s['cover']), lw=2, alpha=ca)
        ctx.move_to(IN0 + 14, DRAIN_Y - 49 + dy); ctx.line_to(IN1 - 14, DRAIN_Y - 49 + dy)
        setc(ctx, INK2, ca); ctx.set_line_width(4); ctx.stroke()
    if da > 0:
        rrect(ctx, 494, SEAT_Y + 6 + dy, 92, 22, 8)
        fill_stroke(ctx, RED if max(s['valve'], s['press']) > 0 else RUBBER, lw=3, alpha=da)
        rrect(ctx, 510, SEAT_Y + 28 + dy, 60, 12, 4); fill_stroke(ctx, STEEL_D, lw=3, alpha=da)
        if s['open'] > 0.05:
            ctx.rectangle(505, SEAT_Y - 10, 70, 14); setc(ctx, WATER, 0.9 * s['open']); ctx.fill()

def flows(ctx, t, s):
    fa = s['flow']
    if fa > 0:
        straight_arrow(ctx, 120, 1380, 400, 1380, WATER_D, fa, lw=10, head=18)
        for x in (500, 580):
            straight_arrow(ctx, x, 1250, x, 1130, WHITE, fa * 0.9, lw=8, head=14)
    ja = s['jet']
    if ja > 0:
        x0 = BOD1 + 66
        for k in range(16):
            u = ((t * 1.1) + k / 16) % 1
            x = x0 + 220 * u; y = NOZ_Y - 30 * math.sin(u * 2.2) + 150 * u * u
            ctx.arc(x, y, 12 - 5 * u, 0, 2 * math.pi); setc(ctx, WATER, ja * (1 - 0.5 * u)); ctx.fill()
    if s['draining']:
        for side in (-1, 1):
            xs = BAR0 if side < 0 else BAR1
            for k in range(4):
                u = ((t * 0.9) + k / 4) % 1
                x = xs + side * (10 + 70 * u); y = DRAIN_Y + 10 + 110 * u * u
                drop(ctx, x, y, 8, 1 - 0.6 * u)
    la = s['leak']
    if la > 0:        # pressurised leak: fast horizontal spurts out of both holes
        for side in (-1, 1):
            xs = BAR0 if side < 0 else BAR1
            for k in range(7):
                u = ((t * 2.2) + k / 7) % 1
                x = xs + side * (8 + 120 * u); y = DRAIN_Y + 40 * u * u
                ctx.arc(x, y, 9 - 3 * u, 0, 2 * math.pi); setc(ctx, WATER, la * (1 - 0.4 * u)); ctx.fill()
    pa = s['press']
    if pa > 0:        # city pressure pushes the disc UP onto the seat (arrows from below, pointing up)
        for k, x in enumerate((508, 540, 572)):
            ph = (t * 1.6 + k * 0.33) % 1
            straight_arrow(ctx, x, SEAT_Y + 120 - 14 * ph, x, SEAT_Y + 48 - 14 * ph, RED, pa, lw=7, head=14)

def overlays(ctx, t, s):
    a = s['intro']
    if a > 0:
        tag(ctx, "MUST NOT FREEZE", 800, 420, TEAL, a, 24)
    a = s['b1']
    if a > 0:
        tag(ctx, "TRY 1: FULL OF WATER", 260, 860, WATER_D, a, 24)
        tag(ctx, "VALVE ON TOP", BOD1 + 150, NOZ_Y - 150, RED, a * (1 if s['try1'] else 0), 24)
    if s['crack'] or s['crack5']:
        tag(ctx, "CRACKED", 260, 640, RED, 1.0, 26)
    va = s['valve']
    if va > 0:
        highlight(ctx, 540, SEAT_Y + 12, 96, 46, RED, va, t)
        tag(ctx, "FIX 1 · DEEP VALVE", 800, 1300, INK, va, 24)
        tag(ctx, "FROST LINE", 840, FROST_Y - 40, TEAL, va, 24)
        ctx.move_to(700, GROUND_Y + 8); ctx.line_to(700, SEAT_Y)
        ctx.set_dash([10, 8]); setc(ctx, INK, va); ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])
        straight_arrow(ctx, 700, 900, 700, GROUND_Y + 10, INK, va, lw=3, head=10)
        straight_arrow(ctx, 700, 1150, 700, SEAT_Y - 2, INK, va, lw=3, head=10)
        tag(ctx, "≈ 1.5 m · 5 ft", 840, 1160, INK, va, 24)
    sa = s['stem']
    if sa > 0:
        highlight(ctx, 540, 850, 34, 470, MUSTARD, sa, t)
        tag(ctx, "LONG STEM", 780, 960, INK, sa, 24)
        ctx.save(); ctx.translate(540, 370); ctx.scale(1.0, 0.35)
        ctx.arc(0, 0, 60, math.radians(200), math.radians(340)); ctx.restore()
        setc(ctx, RED, sa); ctx.set_line_width(6); ctx.stroke()
        straight_arrow(ctx, 585, 358, 600, 366, RED, sa, lw=6, head=12)
        tag(ctx, "TURN", 540, 316, RED, sa, 22)
    a = s['still']
    if a > 0:
        highlight(ctx, 540, 760, 100, 300, TEAL, a, t)
        tag(ctx, "TRAPPED WATER → ICE", 270, 880, TEAL, a, 24)
    a = s['holes']
    if a > 0:
        for x in (BAR0 - 4, BAR1 + 4):
            highlight(ctx, x, DRAIN_Y, 30, 22, RED, a, t)
        tag(ctx, "FIX 2 · DRAIN HOLES", 800, 1190, INK, a, 24)
        tag(ctx, "GRAVEL BED", 830, 1440, INK, a, 24)
    a = s['leakb']
    if a > 0:
        tag(ctx, "LEAKS WHILE OPEN", 800, 1190, RED, a, 24)
        tag(ctx, "SOIL WASHED AWAY", 250, 1200, MUD, a * s['washout'], 22)
    a = s['cover']
    if a > 0:
        for x in (IN0 + 7, IN1 - 7):
            highlight(ctx, x, DRAIN_Y - 49 + VALVE_DROP * s['open'], 26, 24, RED, a, t)
        tag(ctx, "FIX 3 · DRAIN COVER", 800, 1190, INK, a, 24)
        tag(ctx, "OPEN = HOLES SHUT", 800, 1440, INK, a, 22)
    a = s['dry']
    if a > 0:
        tag(ctx, "CLOSED = HOLES OPEN", 800, 1190, INK, a, 24)
        tag(ctx, "DRAINS DRY", 780, 900, TEAL, a, 24)
    a = s['press']
    if a > 0:
        highlight(ctx, 540, SEAT_Y + 12, 96, 46, RED, a, t)
        tag(ctx, "CITY PRESSURE", 820, 1330, RED, a, 24)
        tag(ctx, "4 bar · 60 psi", 820, 1372, RED, a, 22)
        tag(ctx, "PUSHES IT SHUT", 260, 1230, INK, a, 22)
    ra = s['recap']
    if ra > 0:
        tag(ctx, "DRY BARREL", 790, 900, TEAL, ra, 24)
        tag(ctx, "BURIED VALVE", 820, 1330, INK, ra, 24)
        tag(ctx, "DRAIN HOLES", 260, 1200, WATER_D, ra, 24)

def draw(ctx, t, E):
    s = state(t)
    m = ctx.get_matrix(); ctx.identity_matrix()
    ctx.rectangle(0, 290, 1080, 1210); ctx.clip(); ctx.set_matrix(m)
    scenery(ctx, t, s)
    main_and_shoe(ctx, t, s)
    barrel(ctx, t, s)
    flows(ctx, t, s)
    overlays(ctx, t, s)

# camera: wide at first; push in on the valve (fix 1), wide for stem/ice, push in on the holes (fix 2 -> 3),
# back to mid for draining, push in on the disc for the pressure, wide recap
CAMKEYS = [(0, 540, 910, 1.0), (B(3) + 0.1, 540, 1100, 1.15), (B(4), 540, 910, 1.0),
           (B(6) + 0.1, 540, 1180, 1.3), (B(9), 540, 1050, 1.1), (B(10) + 0.1, 540, 1230, 1.35),
           (B(11), 540, 910, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

def draw_hud(ctx, t, E):
    a = win(t, 0.15, B(1) + 0.6, 0.3)
    if a > 0:
        hud(ctx, "OUTSIDE", "−15 °C", "5 °F", a, TEAL, x=40, y=196, w=420)

SFX = [(0.8, 'pop'), (B(1) + 0.3, 'pop'), (B(3) + 0.3, 'pop'), (B(4) + 0.3, 'pop'), (B(4) + 1.2, 'click'),
       (B(5) + 0.3, 'click'), (B(6) + 0.3, 'pop'), (B(7) + 0.3, 'click'), (B(8) + 0.3, 'pop'),
       (B(9) + 0.3, 'click'), (B(10) + 0.3, 'pop'), (B(11) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_ice(ctx, t, lt, a):
    card_frame(ctx, "A PIPE FULL OF WATER IN WINTER", a, "ICE TAKES ~9 % MORE ROOM", RED)
    k = ease(clamp((lt - 0.4) / 1.6))
    x0, x1, y0, y1 = 200, 880, 330, 470
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 20); fill_stroke(ctx, STEEL, lw=5, alpha=a)
    ctx.rectangle(x0 + 16, y0 + 16, x1 - x0 - 32, y1 - y0 - 32); setc(ctx, lerpc(WATER, hexc('#e6f2f6'), k), a); ctx.fill()
    for i in range(10):
        crystal(ctx, x0 + 60 + i * 62, (y0 + y1) / 2 + (12 if i % 2 else -12), 14, a * k)
    if k > 0.3:
        for x in (330, 540, 750):
            straight_arrow(ctx, x, y0 + 30, x, y0 - 40, RED, a * k, lw=6, head=12)
            straight_arrow(ctx, x, y1 - 30, x, y1 + 40, RED, a * k, lw=6, head=12)
    if k > 0.85:
        ctx.move_to(600, y0 - 2); ctx.line_to(615, y0 + 30); ctx.line_to(598, y0 + 52); ctx.line_to(620, y0 + 80)
        setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
        pop_word(ctx, "CRACK!", lt - 1.9, 1.4, RED, cx=540, cy=400, size=80)

CARDS = {'ice': card_ice}
