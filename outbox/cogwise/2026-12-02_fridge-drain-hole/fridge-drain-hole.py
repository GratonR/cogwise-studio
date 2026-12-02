"""Cogwise episode: That puddle in your fridge comes from a hole you've never noticed.
One idea: in a cold-back-wall fridge, frost forms on the back wall while the compressor runs and melts when it stops;
the water runs down into a small gutter, through a drain hole at the bottom of the back wall (behind the vegetable
drawer), down a tube to a tray on top of the warm compressor, where it evaporates. One crumb in that hole and the
meltwater overflows the gutter and pools under the drawer.

VIEW (screen coordinates, y grows DOWN): SIDE SECTION of a fridge, FRONT (door) on the LEFT, back on the RIGHT.
  - door slab x 228-304; food compartment x 320-690, y 400-1260 (floor at y 1260).
  - back wall liner x 690 (its inner face looks LEFT into the food). Evaporator coil foamed in BEHIND it (x 704-724).
    Frost / drops form on the INNER face (x 680-690) and run DOWN the wall.
  - gutter: U-shaped channel at the foot of the back wall, x 648-690, y 1186-1214; drain hole at its bottom (669, 1214).
  - drain tube: hole -> DOWN and BACK through the insulation under the floor -> ends above the tray that sits ON the
    compressor dome in the machine compartment (bottom right, y 1300-1470). Water only goes DOWN.
  - vegetable drawer x 336-640, y 1060-1236 on the floor; the puddle forms on the floor UNDER it (y 1236-1260).
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="fridge-drain-hole",
    title="That puddle in your fridge comes from a hole you've never noticed 💧 #Shorts",
    description=("Behind your vegetable drawer, a tiny hole drains the fridge's own meltwater. Block it and you get a puddle.\n\n"
                 "#Shorts #howthingswork #fridge #appliances #cogwise"),
    hashtags=["Shorts", "howthingswork", "fridge", "appliances", "cogwise"],
    sources=[
        "https://media3.bosch-home.com/Documents/9001556820/en-GB/595973259.html",
        "https://www.beko.co.uk/support/faqs/fridges/droplets-of-water-ice-on-fridge-rear-wall",
        "https://www.samsung.com/uk/support/home-appliances/what-should-i-do-when-water-leaks-from-the-drain-tray-of-the-refrigerator/",
        "https://www.homeserve.com/blog/home-improvement/bottom-drawer-of-fridge-freezer-leaking",
        "https://www.checkatrade.com/blog/expert-advice/fridge-drain-hole-troubleshooting",
    ],
)

BEATS = [
    dict(dur=5.6, title="THE PUDDLE", caption="That puddle under your vegetable drawer? It comes from a hole you've never seen."),
    dict(dur=5.6, title="THE SECRET", caption="Pull the drawer out. At the foot of the back wall sits a tiny drain hole."),
    dict(dur=5.0, title="THE COLD WALL", caption="Behind that back wall hides the coil that makes the cold."),
    dict(dur=5.4, title="FROST", caption="While the compressor runs, moisture from your food freezes onto the wall."),
    dict(dur=5.4, title="THE MELT", caption="When the compressor stops, the frost melts and runs down the wall in drops."),
    dict(dur=5.6, title="1 · THE GUTTER", caption="A little gutter at the bottom catches every drop and slopes it into the hole."),
    dict(dur=5.2, title="2 · THE TUBE", caption="The hole feeds a tube that runs through the insulation, down the back."),
    dict(dur=5.2, title="3 · THE TRAY", caption="It ends in a tray sitting right on top of the warm compressor."),
    dict(dur=5.0, title=None, caption="The compressor's heat turns the water into vapor, back into your kitchen.", card='evaporate'),
    dict(dur=5.0, title="THE CLOG", caption="But one crumb or a scrap of lettuce can plug that hole."),
    dict(dur=6.0, title=None, caption="Then the meltwater has nowhere to go. It spills over the gutter and pools under the drawer.", card='overflow'),
    dict(dur=5.6, title="NOT A LEAK", caption="So that puddle isn't a leak. It's your fridge's own drain, blocked."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def sstep(t, t0, d=0.3):
    return ease(clamp((t - t0) / d))

STEEL = hexc('#9aa3ab'); STEEL_D = hexc('#6d757c')
FROST = hexc('#ffffff'); WATER = hexc('#8fcfc8'); BLUE = hexc('#2f6fb3')
INNER = hexc('#e6f1ef'); INSUL = hexc('#f2e6c9'); COPPER = hexc('#c9844a')
LETTUCE = hexc('#7fbf5a')

# ---------------------------------------------------------------- geometry
CX0, CX1, CY0, CY1 = 240, 880, 360, 1480     # cabinet
FX0, FX1, FY0, FY1 = 320, 690, 400, 1260     # food compartment
WALL = 690                                   # back wall liner (inner face)
GX0, GX1, GY0, GY1 = 648, 690, 1186, 1214    # gutter
HOLE = (669, 1214)
DRX0, DRX1, DRY0, DRY1 = 336, 640, 1060, 1236   # vegetable drawer
COMP = (720, 1415)
PAN = (668, 1330, 104, 24)
TUBE = [(669, 1214), (669, 1244), (700, 1276), (800, 1284), (812, 1300), (790, 1316), (742, 1320)]
COILY = [470 + 56 * k for k in range(13)]   # coil tubes behind the wall (end-on)

def polylen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
def along(pts, u):
    L = polylen(pts) * clamp(u)
    for i in range(len(pts) - 1):
        d = math.dist(pts[i], pts[i + 1])
        if L <= d or i == len(pts) - 2:
            v = clamp(L / d) if d else 0
            return (lerp(pts[i][0], pts[i + 1][0], v), lerp(pts[i][1], pts[i + 1][1], v))
        L -= d
    return pts[-1]

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    # "clogged" picture in the hook, cleared for the normal story, back from beat 9
    hook = 1 - sstep(t, B(2) + 0.2, 0.8)
    clog_in = sstep(t, B(9) + 1.4, 0.9)
    s['crumb'] = max(hook, clog_in)
    s['crumb_fall'] = clamp((t - (B(9) + 0.4)) / 1.0) if B(9) + 0.4 <= t < B(9) + 1.4 else (1.0 if t >= B(9) + 1.4 else 0.0)
    s['puddle'] = max(hook, sstep(t, B(10) + 1.6, 3.6))
    s['gutter_fill'] = max(hook, sstep(t, B(10) + 0.2, 1.6))
    s['overflow'] = max(win(t, -1, B(2) + 0.6, 0.3), win(t, B(10) + 1.0, B(12) + 2, 0.4))
    s['drawer_ghost'] = sstep(t, B(1) + 0.3, 0.8)     # drawer becomes see-through ("pull it out")
    s['coil'] = sstep(t, B(2) + 0.2, 0.8)            # reveal the coil behind the wall
    s['comp_on'] = 0.0 if (B(4) + 0.3 <= t < B(8) + 0.2) else 1.0
    # frost on the wall: grows in beat 3, melts in beat 4
    s['frost'] = 0.15 + 0.85 * sstep(t, B(3) + 0.8, 3.6) - 1.0 * sstep(t, B(4) + 0.8, 3.4)
    s['frost'] = clamp(s['frost'])
    if t >= B(9): s['frost'] = 0.0
    s['moist'] = bw(t, 3)
    s['wall_drops'] = max(win(t, B(4) + 1.0, B(8), 0.4), win(t, B(9) + 0.2, B(12) + 2, 0.4))
    s['flow_tube'] = win(t, B(5) + 1.2, B(9) + 1.4, 0.4)
    s['pan'] = clamp(sstep(t, B(6) + 2.0, 3.0) - 0.8 * sstep(t, B(8) + 0.3, 4.0))
    s['vapor'] = win(t, B(8) + 0.2, B(9) + 0.3, 0.4)
    return s

def cam_keys():
    Z = (600, 968, 1.15)      # bottom focus: whole fridge still fits under the title band
    N = (560, 920, 1.0)
    return [(0,) + Z, (B(2) - 0.3,) + N, (B(5) - 0.2,) + Z, (B(8) - 0.2,) + Z, (B(11) + 2.0,) + N]
def CAM(t):
    return cam_track(cam_keys(), t, 0.8)

# ---------------------------------------------------------------- drawing
def cabinet(ctx, t, s):
    for fx in (300, 820):
        rrect(ctx, fx - 16, 1478, 32, 14, 4); setc(ctx, INK); ctx.fill()
    rrect(ctx, CX0, CY0, CX1 - CX0, CY1 - CY0, 22); fill_stroke(ctx, PAPER, lw=6)
    rrect(ctx, CX0 + 14, CY0 + 14, CX1 - CX0 - 28, CY1 - CY0 - 28, 14); setc(ctx, INSUL); ctx.fill()
    for i in range(26):
        rnd = random.Random(i)
        x = rnd.uniform(CX0 + 20, CX1 - 20); y = rnd.uniform(CY0 + 20, CY1 - 20)
        ctx.arc(x, y, 3, 0, 6.28); setc(ctx, FILL3, 0.8); ctx.fill()
    rrect(ctx, FX0, FY0, FX1 - FX0, FY1 - FY0, 10); fill_stroke(ctx, INNER, lw=4)
    rrect(ctx, 560, 1300, 304, 170, 8); fill_stroke(ctx, FILL2, lw=4)       # machine compartment
    for i in range(4):
        rrect(ctx, 846, 1324 + i * 30, 26, 8, 3); setc(ctx, INK2); ctx.fill()

def coil(ctx, t, s):
    a = s['coil']
    # coil foamed in behind the back wall: always faintly visible, full when revealed
    al = 0.35 + 0.65 * a
    ctx.move_to(714, COILY[0])
    for y in COILY: ctx.line_to(714, y)
    setc(ctx, COPPER, al * 0.6); ctx.set_line_width(4); ctx.stroke()
    for y in COILY:
        ctx.arc(714, y, 9, 0, 6.28); setc(ctx, COPPER, al); ctx.fill_preserve(); setc(ctx, INK, al); ctx.set_line_width(2); ctx.stroke()
    # cold seeping LEFT through the wall into the food
    if a > 0.05 and s['comp_on'] > 0.5:
        for i, y in enumerate((560, 760, 960)):
            wavy_arrow(ctx, 706, y, 600, y, t + i * 0.3, COLD, a * win(t, B(2) + 0.6, B(4) + 0.3, 0.4), amp=5, wl=26, lw=4, head=10)

def shelves(ctx, t, s):
    for y in (640, 880):
        rrect(ctx, 326, y, 360, 8, 3); fill_stroke(ctx, STEEL, lw=2)
    # top shelf: milk + jar
    rrect(ctx, 360, 520, 70, 120, 8); fill_stroke(ctx, WHITE, lw=4)
    ctx.move_to(360, 528); ctx.line_to(395, 490); ctx.line_to(430, 528); fill_stroke(ctx, WHITE, lw=4)
    rrect(ctx, 372, 560, 46, 22, 4); setc(ctx, BLUE, 0.7); ctx.fill()
    rrect(ctx, 470, 560, 80, 80, 10); fill_stroke(ctx, hexc('#f6d36b'), lw=4)
    rrect(ctx, 466, 546, 88, 18, 5); fill_stroke(ctx, RED, lw=3)
    # middle shelf: cheese + leftovers box
    ctx.move_to(370, 880); ctx.line_to(470, 880); ctx.line_to(470, 820); ctx.close_path(); fill_stroke(ctx, hexc('#f7dc8a'), lw=4)
    rrect(ctx, 510, 800, 140, 80, 10); fill_stroke(ctx, hexc('#bfe0dc'), lw=4)
    rrect(ctx, 504, 790, 152, 16, 6); fill_stroke(ctx, TEAL, lw=3)

def drawer(ctx, t, s):
    g = s['drawer_ghost']
    al = 1 - 0.65 * g
    # vegetables
    for i, (x, c) in enumerate(((400, LETTUCE), (480, hexc('#e98f3a')), (560, RED))):
        if i == 0:
            ctx.arc(x, 1150, 46, 0, 6.28); setc(ctx, c, al); ctx.fill_preserve(); setc(ctx, INK, al); ctx.set_line_width(3); ctx.stroke()
        elif i == 1:
            ctx.move_to(x - 40, 1140); ctx.line_to(x + 50, 1128); ctx.line_to(x + 50, 1152); ctx.close_path()
            setc(ctx, c, al); ctx.fill_preserve(); setc(ctx, INK, al); ctx.set_line_width(3); ctx.stroke()
        else:
            ctx.arc(x, 1180, 36, 0, 6.28); setc(ctx, c, al); ctx.fill_preserve(); setc(ctx, INK, al); ctx.set_line_width(3); ctx.stroke()
    # drawer box: open top, sits on two small feet above the floor
    ctx.move_to(DRX0, DRY0); ctx.line_to(DRX0, DRY1 - 10); ctx.line_to(DRX1, DRY1 - 10); ctx.line_to(DRX1, DRY0)
    setc(ctx, hexc('#ffffff'), 0.35 * al); ctx.fill()
    ctx.move_to(DRX0, DRY0); ctx.line_to(DRX0, DRY1 - 10); ctx.line_to(DRX1, DRY1 - 10); ctx.line_to(DRX1, DRY0)
    setc(ctx, INK, al); ctx.set_line_width(5); ctx.stroke()
    for fx in (DRX0 + 20, DRX1 - 30):
        ctx.rectangle(fx, DRY1 - 10, 10, FY1 - DRY1 + 10); setc(ctx, INK2, al); ctx.fill()
    rrect(ctx, DRX0 - 10, DRY0 + 30, 22, 60, 6); fill_stroke(ctx, FILL3, lw=3, alpha=al)   # handle (front)

def wall(ctx, t, s):
    # back wall liner (the inner face looks into the food)
    ctx.move_to(WALL, FY0 + 8); ctx.line_to(WALL, GY0); setc(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    f = s['frost']
    if f > 0.01:
        rnd = random.Random(3)
        for y in range(FY0 + 30, GY0 - 20, 12):
            w = (3 + 10 * f) * rnd.uniform(0.7, 1.2)
            rrect(ctx, WALL - w, y, w, 13, w / 2); setc(ctx, FROST, 0.95); ctx.fill_preserve()
            setc(ctx, INK2, 0.25); ctx.set_line_width(1); ctx.stroke()

def gutter(ctx, t, s):
    # U channel at the foot of the back wall, drain hole at its bottom
    lvl = s['gutter_fill']
    if lvl > 0:
        top = lerp(GY1 - 4, GY0 - 2, lvl)
        ctx.rectangle(GX0 + 3, top, GX1 - GX0 - 6, GY1 - 2 - top); setc(ctx, WATER, 0.95); ctx.fill()
    ctx.move_to(GX0, GY0); ctx.line_to(GX0, GY1); ctx.line_to(HOLE[0] - 7, GY1)
    ctx.move_to(HOLE[0] + 7, GY1); ctx.line_to(GX1, GY1); ctx.line_to(GX1, GY0 - 4)
    setc(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    # tube from the hole, down and back to the tray (through the insulation)
    for w, c in ((14, INK), (8, hexc('#d9d2c3'))):
        ctx.move_to(*TUBE[0])
        for p in TUBE[1:]: ctx.line_to(*p)
        setc(ctx, c); ctx.set_line_width(w); ctx.stroke()
    # crumb / lettuce scrap plugging the hole
    c = s['crumb']
    if s['crumb_fall'] > 0 and s['crumb_fall'] < 1 and t > B(9):
        u = ease(s['crumb_fall'])
        x, y = lerp(560, HOLE[0], u), lerp(1020, HOLE[1] - 4, u * u)
        _scrap(ctx, x, y, 1.0)
    elif c > 0.01:
        _scrap(ctx, HOLE[0], HOLE[1] - 4, c)

def _scrap(ctx, x, y, a):
    ctx.move_to(x - 14, y + 2); ctx.curve_to(x - 10, y - 14, x + 8, y - 16, x + 14, y - 2)
    ctx.curve_to(x + 8, y + 8, x - 6, y + 8, x - 14, y + 2); ctx.close_path()
    setc(ctx, LETTUCE, a); ctx.fill_preserve(); setc(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()
    ctx.move_to(x - 10, y); ctx.line_to(x + 10, y - 4); setc(ctx, hexc('#4f8f36'), a); ctx.set_line_width(2); ctx.stroke()

def puddle(ctx, t, s):
    p = s['puddle']
    if p > 0.01:
        x0 = lerp(GX0 - 10, 330, p)
        ctx.move_to(GX0, FY1 - 2)
        ctx.curve_to(GX0 - 20, FY1 - 12 * p, x0 + 40, FY1 - 14 * p, x0, FY1 - 2)
        ctx.close_path(); setc(ctx, WATER, 0.9); ctx.fill_preserve(); setc(ctx, BLUE, 0.8); ctx.set_line_width(3); ctx.stroke()
        for i in range(3):     # glints
            x = lerp(x0 + 30, GX0 - 30, (i + 0.5) / 3)
            ctx.move_to(x - 12, FY1 - 8 * p); ctx.line_to(x + 12, FY1 - 8 * p); setc(ctx, WHITE, 0.8 * p); ctx.set_line_width(3); ctx.stroke()

def compressor(ctx, t, s):
    cx, cy = COMP
    on = s['comp_on']
    vib = math.sin(t * 70) * 2.0 * on
    ctx.save(); ctx.translate(vib, 0)
    ctx.move_to(cx - 52, 1468); ctx.line_to(cx - 52, 1400); ctx.curve_to(cx - 52, 1350, cx + 52, 1350, cx + 52, 1400)
    ctx.line_to(cx + 52, 1468); ctx.close_path(); fill_stroke(ctx, lerpc(hexc('#3b3842'), hexc('#7a3a30'), 0.5), lw=5)
    rrect(ctx, cx - 64, 1462, 128, 10, 3); setc(ctx, INK); ctx.fill()
    x, y, w, h = PAN
    lvl = s['pan']
    if lvl > 0:
        ctx.rectangle(x + 4, y + h - 2 - 16 * lvl, w - 8, 16 * lvl); setc(ctx, WATER, 0.9); ctx.fill()
    ctx.move_to(x, y); ctx.line_to(x + 4, y + h); ctx.line_to(x + w - 4, y + h); ctx.line_to(x + w, y)
    setc(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()
    if on > 0.5:
        for i, (dx, dy) in enumerate([(-74, -10), (74, 0)]):
            ph = (t * 3 + i * 0.4) % 1
            ctx.move_to(cx + dx, 1420 + dy - 12); ctx.line_to(cx + dx * (1.05 + 0.1 * ph), 1420 + dy + 12)
            setc(ctx, INK2, 0.8 * (1 - ph)); ctx.set_line_width(4); ctx.stroke()
    # mustard vapour puffs rising from the tray (UP)
    v = s['vapor']
    if v > 0:
        for i in range(4):
            ph = (t * 0.6 + i / 4) % 1
            px = x + 18 + i * 22; py = y - 6 - ph * 70
            ctx.move_to(px, py + 20); ctx.curve_to(px - 10, py + 10, px + 10, py, px, py - 10)
            setc(ctx, MUSTARD, v * (1 - ph)); ctx.set_line_width(5); ctx.stroke()

def door(ctx, t, s):
    rrect(ctx, 228, 368, 76, 1104, 14); fill_stroke(ctx, PAPER, lw=5)
    for y in (560, 820, 1080):
        rrect(ctx, 300, y, 22, 60, 4); fill_stroke(ctx, hexc('#bfe0dc'), lw=3)
    rrect(ctx, 208, 640, 20, 260, 8); fill_stroke(ctx, FILL3, lw=4)

def water(ctx, t, s):
    # moisture from the food drifting RIGHT to the cold wall
    m = s['moist']
    if m > 0:
        rnd = random.Random(7)
        for i in range(12):
            y0 = rnd.uniform(500, 1000); d = rnd.uniform(0, 2.4)
            u = clamp((t - B(3) - 0.3 - d) / 2.0)
            if u <= 0 or u >= 1: continue
            x = lerp(rnd.uniform(380, 600), WALL - 8, u)
            ctx.arc(x, y0 + 10 * math.sin(u * 6), 7 - 3 * u, 0, 6.28); setc(ctx, hexc('#9fb3c8'), 0.85 * m); ctx.fill()
    # drops running DOWN the wall into the gutter
    d = s['wall_drops']
    if d > 0:
        for i in range(10):
            ph = (t * 0.45 + i / 10) % 1
            y = lerp(FY0 + 40, GY0 + 6, ph)
            x = WALL - 8 - (i % 3) * 3
            ctx.move_to(x, y - 10); ctx.curve_to(x + 6, y, x + 6, y + 6, x, y + 6); ctx.curve_to(x - 6, y + 6, x - 6, y, x, y - 10)
            setc(ctx, BLUE, 0.85 * d); ctx.fill()
    # flow through the hole and the tube
    g = s['flow_tube'] * (1 - s['crumb'])
    if g > 0.02:
        for i in range(9):
            u = (t * 0.32 + i / 9) % 1
            p = along(TUBE, u)
            ctx.arc(p[0], p[1], 5, 0, 6.28); setc(ctx, BLUE, g); ctx.fill()
        for i in range(2):
            ph = (t * 1.6 + i * 0.5) % 1
            ctx.arc(738, lerp(1324, 1346, ph), 4, 0, 6.28); setc(ctx, BLUE, g * (1 - ph)); ctx.fill()
    # overflow: water spilling LEFT over the gutter lip and DOWN to the floor
    o = s['overflow'] * s['gutter_fill']
    if o > 0.02:
        for i in range(4):
            ph = (t * 1.2 + i / 4) % 1
            x = GX0 - 4 - 6 * ph; y = lerp(GY0, FY1 - 6, ph)
            ctx.arc(x, y, 5, 0, 6.28); setc(ctx, BLUE, o * (1 - 0.4 * ph)); ctx.fill()

def stage(ctx, t, s):
    cabinet(ctx, t, s)
    coil(ctx, t, s)
    shelves(ctx, t, s)
    wall(ctx, t, s)
    puddle(ctx, t, s)
    gutter(ctx, t, s)
    compressor(ctx, t, s)
    water(ctx, t, s)
    drawer(ctx, t, s)
    door(ctx, t, s)

def overlays(ctx, t, s):
    a = win(t, 0.2, B(1) + 0.2, 0.3)
    highlight(ctx, 490, FY1 - 8, 180, 26, BLUE, a, t)
    tag(ctx, "PUDDLE", 470, 1310, BLUE, a, 28)
    a = win(t, 1.2, B(2), 0.3)
    highlight(ctx, HOLE[0], HOLE[1] - 8, 34, 30, RED, a, t)
    tag(ctx, "DRAIN HOLE", 560, 1020, RED, a, 26)
    a = bw(t, 2)
    highlight(ctx, 714, 800, 30, 360, COPPER, a, t)
    tag(ctx, "COOLING COIL", 520, 470, hexc('#9a5a22'), a, 26)
    tag(ctx, "MOIST AIR", 470, 960, INK2, win(t, B(3) + 0.5, B(4), 0.3), 24)
    tag(ctx, "FROST", 560, 720, COLD, win(t, B(3) + 2.4, B(4) + 0.6, 0.3), 26)
    tag(ctx, "COMPRESSOR OFF", 640, 1290, RED, win(t, B(4) + 0.4, B(5), 0.3), 22)
    tag(ctx, "MELTING", 560, 720, BLUE, win(t, B(4) + 1.2, B(5), 0.3), 26)
    a = bw(t, 5) + win(t, B(11) + 0.8, B(12) + 2, 0.3)
    highlight(ctx, (GX0 + GX1) / 2, (GY0 + GY1) / 2, 36, 24, MUSTARD, bw(t, 5), t)
    tag(ctx, "1 · GUTTER", 540, 1020, hexc('#b07a10'), a, 24)
    a = bw(t, 6) + win(t, B(11) + 1.1, B(12) + 2, 0.3)
    highlight(ctx, 760, 1282, 70, 26, BLUE, bw(t, 6), t)
    tag(ctx, "2 · TUBE", 780, 1240, BLUE, a, 24)
    a = bw(t, 7) + win(t, B(11) + 1.4, B(12) + 2, 0.3)
    highlight(ctx, PAN[0] + PAN[2] / 2, PAN[1] + 10, 70, 30, RED, bw(t, 7), t)
    tag(ctx, "3 · TRAY", 520, 1380, RED, a, 24)
    tag(ctx, "WARM", 720, 1440, MUSTARD, win(t, B(7) + 1.6, B(8), 0.3), 22)
    a = bw(t, 9)
    highlight(ctx, HOLE[0], HOLE[1] - 8, 34, 30, RED, win(t, B(9) + 1.4, B(10), 0.3), t)
    tag(ctx, "BLOCKED", 560, 1020, RED, win(t, B(9) + 1.6, B(10), 0.3), 26)
    a = bw(t, 11)
    highlight(ctx, 490, FY1 - 8, 180, 26, BLUE, a, t)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    stage(ctx, t, s)
    overlays(ctx, t, s)

def _panel(ctx, a, x=60, y=175, w=960, h=300):
    rrect(ctx, x, y, w, h, 18); setc(ctx, CREAM, 0.97 * a); ctx.fill_preserve()
    setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()

def draw_hud(ctx, t, E):
    a = win(t, B(2) + 0.2, B(3) + 1.2, 0.3)
    if a > 0:
        hud(ctx, "NORMALLY", "NO PUDDLE", None, a, TEAL, x=40, y=190, w=470)
    a = win(t, B(11) + 0.4, B(12) + 2, 0.3)
    if a > 0:
        _panel(ctx, a, x=90, y=200, w=900, h=120)
        text_c(ctx, "PUDDLE = BLOCKED DRAIN", 540, 262, 46, RED, True, 2, a)
        text_c(ctx, "NOT A LEAK", 540, 304, 28, INK, True, 2, a * sstep(t, B(11) + 2.2, 0.3))

SFX = [(0.3, 'pop'), (1.2, 'pop'), (B(2) + 0.3, 'pop'), (B(3) + 0.5, 'pop'), (B(4) + 0.3, 'click'),
       (B(5) + 0.3, 'pop'), (B(6) + 0.3, 'pop'), (B(7) + 0.3, 'pop'), (B(8) + 0.2, 'click'), (B(9) + 1.4, 'pop'),
       (B(11) + 0.8, 'pop'), (B(11) + 1.1, 'pop'), (B(11) + 1.4, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_evaporate(ctx, t, lt, a):
    card_frame(ctx, "WHERE THE WATER GOES", a, "WARM COMPRESSOR · WATER EVAPORATES", RED)
    cx = 540
    ctx.move_to(cx - 170, 545); ctx.line_to(cx - 170, 470); ctx.curve_to(cx - 170, 400, cx + 170, 400, cx + 170, 470)
    ctx.line_to(cx + 170, 545); ctx.close_path(); fill_stroke(ctx, lerpc(hexc('#3b3842'), RED, 0.45), lw=5, alpha=a)
    lvl = 1 - 0.7 * ease(clamp(lt / 4.5))
    ctx.rectangle(cx - 150, 400 - 34 * lvl, 300, 34 * lvl); setc(ctx, WATER, 0.9 * a); ctx.fill()
    ctx.move_to(cx - 160, 350); ctx.line_to(cx - 150, 402); ctx.line_to(cx + 150, 402); ctx.line_to(cx + 160, 350)
    setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
    for i, x in enumerate((cx - 220, cx + 220)):
        wavy_arrow(ctx, x, 520, x + (60 if x < cx else -60), 420, t + i * 0.4, RED, a, amp=6, wl=30, lw=5, head=12)
    for i in range(5):
        ph = (lt * 0.55 + i / 5) % 1
        x = cx - 110 + i * 55; y = 350 - ph * 110
        ctx.move_to(x, y + 30); ctx.curve_to(x - 16, y + 14, x + 16, y, x, y - 16)
        setc(ctx, MUSTARD, a * (1 - ph)); ctx.set_line_width(6); ctx.stroke()
    text_c(ctx, "TO THE KITCHEN AIR", 820, 290, 24, TEAL, True, 1.5, a * sstep(lt, 1.6, 0.3))

def card_overflow(ctx, t, lt, a):
    f = ease(clamp((lt - 0.6) / 3.0))
    card_frame(ctx, "HOLE PLUGGED", a, "WATER BACKS UP · SPILLS OVER" if f > 0.6 else "MELTWATER KEEPS COMING", RED if f > 0.6 else TEAL)
    # zoom: gutter in section (U), wall on the right, floor at the bottom
    gx0, gx1, gy0, gy1 = 420, 720, 300, 440
    hx = 570
    lvl = lerp(0.1, 1.0, f)
    top = lerp(gy1 - 8, gy0 - 4, lvl)
    ctx.rectangle(gx0 + 6, top, gx1 - gx0 - 12, gy1 - 4 - top); setc(ctx, WATER, 0.95 * a); ctx.fill()
    ctx.move_to(gx0, gy0); ctx.line_to(gx0, gy1); ctx.line_to(gx1, gy1); ctx.line_to(gx1, gy0 - 120)
    setc(ctx, INK, a); ctx.set_line_width(8); ctx.stroke()
    # tube below the hole (dry)
    ctx.rectangle(hx - 16, gy1, 32, 70); fill_stroke(ctx, hexc('#d9d2c3'), lw=5, alpha=a)
    # scrap plugging the hole
    ctx.save(); ctx.translate(hx, gy1 - 8); ctx.scale(2.6, 2.6)
    ctx.move_to(-14, 2); ctx.curve_to(-10, -14, 8, -16, 14, -2); ctx.curve_to(8, 8, -6, 8, -14, 2); ctx.close_path()
    ctx.restore(); setc(ctx, LETTUCE, a); ctx.fill_preserve(); setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
    # drops falling from the wall (right) into the gutter
    for i in range(3):
        ph = (lt * 0.9 + i / 3) % 1
        y = lerp(gy0 - 110, top, ph)
        ctx.arc(gx1 - 30, y, 8, 0, 6.28); setc(ctx, BLUE, a); ctx.fill()
    # spill over the LEFT lip, down to the floor
    if f > 0.6:
        k = a * sstep(lt, 2.4, 0.4)
        for i in range(4):
            ph = (lt * 1.1 + i / 4) % 1
            ctx.arc(gx0 - 14 - 10 * ph, lerp(gy0, 505, ph), 8, 0, 6.28); setc(ctx, BLUE, k); ctx.fill()
        ctx.move_to(gx0 - 20, 520); ctx.curve_to(gx0 - 60, 500, 220, 500, 180, 520); ctx.close_path()
        setc(ctx, WATER, k); ctx.fill()
        ctx.move_to(170, 522); ctx.line_to(gx1, 522); setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
        text_c(ctx, "PUDDLE", 280, 482, 26, BLUE, True, 1.5, k)
    ctx.move_to(170, 522); ctx.line_to(gx1, 522); setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()

CARDS = {'evaporate': card_evaporate, 'overflow': card_overflow}
