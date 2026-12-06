"""Cogwise episode: Glass comes out dry. Plastic comes out wet. Same cycle.
One idea: many dishwashers dry by CONDENSATION. The last rinse is very hot, the dishes store that heat; once the
water drains, the stored heat evaporates the water left on them; the stainless steel tub walls cool faster than
heavy glass/ceramic, so the steam condenses on the walls and runs down to the drain. A light plastic box stores
little heat, cools fast, becomes a cold surface itself (droplets condense on it) and water beads on plastic
(hydrophobic) so it evaporates slowly. Rinse aid lowers surface tension: water sheets off.
Sources: Bosch "tips to maximize drying" (condensation, steel tub cools faster, rinse aid), Reviewed "how dishwashers
dry dishes" (condensation / heated / fan / zeolite, plastic low thermal mass), NC State (plastic cooler -> water
condenses on it), UniSA / The Conversation (thermal mass, hydrophobic beads, rinse aid surfactants).
No claim that machines have "no heater": the script says MANY dishwashers dry this way.

VIEW (screen coordinates, y grows DOWN): one dishwasher in FRONT cut-away.
  cabinet   x 170..910, y 360..1420 (control strip y 360..410).
  tub       steel walls (thick band, colour = wall temperature) inner x 222..858, y 432..1290.
            LEFT wall x 210..222, RIGHT wall x 858..870, CEILING y 420..432, FLOOR y 1290..1302.
  sump      y 1250..1290 (bottom of the tub), drain hole at x 540 in the floor, pipe DOWN to y 1400.
  spray arm y 1185 (below the rack), jets go UP to the dishes.
  rack      y 1080, items stand ON it:
    glass   UPSIDE DOWN tumbler (open rim DOWN on the rack): rim y 1076 width 150 (x 255..405), base y 880 width 116.
    plate   face-on, centre (540, 965) r 108, standing in the rack.
    box     plastic food box UPSIDE DOWN (open side down on the rack): x 665..825, top (its base) y 950,
            base has a RECESS (well) on top where water pools: inner x 687..803, y 950..968.
  steam     rises UP from the hot dishes, then drifts to the nearest cold wall (glass -> LEFT wall,
            plate -> ceiling/left, box -> RIGHT wall); droplets on walls run DOWN into the sump -> drain.
  heat      item fill tint: paper -> orange with stored heat (1 = hot). Wall tint: orange (hot) -> teal (cool).
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="dishwasher-plastic-wet",
    title="Glass comes out dry. Plastic comes out wet. Same cycle 🍽️ #Shorts",
    description=("Many dishwashers dry with the heat stored in the dishes. A light plastic box just doesn't store enough.\n\n"
                 "#Shorts #howthingswork #dishwasher #appliances #cogwise"),
    hashtags=["Shorts", "howthingswork", "dishwasher", "appliances", "cogwise"],
    sources=[
        "https://www.bosch-home.com/us/experience-bosch/tips-and-tricks/all-articles/tips-to-maximize-drying",
        "https://www.reviewed.com/dishwashers/features/how-dishwashers-dry-dishes",
        "https://news.ncsu.edu/2013/01/wms-dishwasher-drying/",
        "https://unisa.edu.au/unisanews/2025/april/why-do-plastic-containers-always-come-out-wet-from-the-dishwasher-science-has-the-answer",
        "https://www.bosch-home.com/us/experience-bosch/crystaldry",
    ],
)

BEATS = [
    dict(dur=6.4, title="DRY vs WET", caption="Same dishwasher, same cycle. The glass comes out dry, the plastic box is still wet."),
    dict(dur=5.2, title="THE SECRET", caption="The secret: many dishwashers dry with heat stored in the dishes themselves."),
    dict(dur=5.8, title="HOT RINSE", caption="The last rinse is extra hot. Every glass and plate soaks up that heat."),
    dict(dur=6.2, title="1 · STEAM", caption="When the water drains, that stored heat turns the water left on them into steam."),
    dict(dur=5.8, title="2 · COLD STEEL", caption="The steel walls of the tub cool down faster than heavy glass and ceramic."),
    dict(dur=6.6, title=None, caption="So the steam hits the cool steel, turns back into droplets, and runs down to the drain.", card='condense'),
    dict(dur=4.8, title="CONDENSATION DRYING", caption="Hot dishes, cold wall, water drains away. That's condensation drying."),
    dict(dur=5.2, title="3 · THE PLASTIC", caption="A light plastic box holds far less heat. It cools down fast."),
    dict(dur=5.2, title="A COLD SURFACE TOO", caption="Soon it's cooler than the steam, so droplets land on it too."),
    dict(dur=5.8, title=None, caption="And water doesn't spread on plastic. It beads up, and fat beads evaporate slowly.", card='beads'),
    dict(dur=5.8, title="RINSE AID", caption="Rinse aid helps: it lowers surface tension, so water slides off in a sheet."),
    dict(dur=4.8, title="HEAT = DRY", caption="Stored heat dries your dishes. Plastic just doesn't store enough."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def sstep(t, t0, d=0.3):
    return ease(clamp((t - t0) / d))

WATER = hexc('#5aa9e6'); WATER_D = hexc('#2f6fb3')
HOTW = hexc('#e4472f')
STEEL = hexc('#b9c0c6'); STEEL_D = hexc('#7d858c')
GLASS = hexc('#dff0f2'); GLASS_D = hexc('#7fb3ba')
PLAST = hexc('#f4f1e6'); PLAST_D = hexc('#9a9480')

TX0, TX1, TY0, TY1 = 222, 858, 432, 1290
RACK_Y = 1080
ARM_Y = 1185
GX, PX, PY, BX0, BX1, BY0 = 330, 540, 965, 665, 825, 950

# ---------------------------------------------------------------- timeline
def state(t):
    s = {}
    hook = t < B(2)
    # stored heat of each item (0 cold .. 1 hot)
    if hook:
        k = sstep(t, B(1) + 0.4, 0.8) * (1 - sstep(t, B(2) - 0.5, 0.4))     # secret: dishes glow with stored heat
        s['hG'] = s['hP'] = 0.85 * k
        s['hB'] = 0.15 * k
        s['hW'] = 0.0
    else:
        rinse = sstep(t, B(2) + 0.3, 1.6)
        s['hG'] = s['hP'] = rinse * (1 - 0.25 * sstep(t, B(3), 12.0))
        s['hB'] = rinse * (1 - 0.35 * sstep(t, B(3), 6.0)) * (1 - 0.95 * sstep(t, B(7) + 0.4, 2.6))
        s['hW'] = rinse * (1 - sstep(t, B(4) + 0.3, 2.4))                     # steel walls cool first
    # spray running (rinse) and sump water level
    s['spray'] = win(t, B(2) + 0.1, B(3) + 0.2, 0.3)
    s['sump'] = (1 - sstep(t, B(3) + 0.1, 1.4)) if not hook else 0.0
    if t >= B(2) and t < B(3) + 0.1: s['sump'] = 1.0
    # water film on glass/plate (wet sheen): wet after the rinse, evaporates in steam beats
    if hook:
        s['filmGP'] = 0.0
    else:
        s['filmGP'] = sstep(t, B(2) + 0.6, 0.8) * (1 - sstep(t, B(3) + 1.2, 9.0))
    # steam: rises from hot dishes after the drain
    s['steam'] = win(t, B(3) + 0.8, B(7) + 0.3, 0.5) + 0.6 * win(t, B(8) + 0.1, B(9), 0.4)
    s['toWall'] = sstep(t, B(4) + 2.0, 1.0) if t < B(7) + 0.3 else (1.0 if t < B(9) else 0.0)
    # droplets running down the walls
    s['wallDrops'] = sstep(t, B(4) + 2.4, 1.0) * (1 - sstep(t, B(11) + 0.2, 0.6)) if not hook else 0.0
    # droplets on the plastic box
    if hook:
        s['boxDrops'] = 1.0; s['sheet'] = 0.0
    else:
        wet = sstep(t, B(2) + 0.6, 0.8) * 0.55
        cond = sstep(t, B(8) + 0.4, 2.6) * 0.45
        s['boxDrops'] = wet + cond
        s['sheet'] = sstep(t, B(10) + 0.6, 2.4) if t < B(11) else 1.0
    return s

CAMKEYS = [(0, 555, 985, 1.42),
           (B(1) + 0.1, 540, 895, 1.0),
           (B(3) + 0.1, 540, 900, 1.05),
           (B(4) + 0.1, 540, 880, 1.0),
           (B(7) + 0.1, 745, 1000, 1.65),
           (B(10) + 0.1, 745, 1000, 1.75),
           (B(11) + 0.1, 540, 895, 1.0)]

# ---------------------------------------------------------------- pieces
def heat_col(base, h):
    return lerpc(base, ORANGE, 0.75 * clamp(h))

def wall_col(h):
    return lerpc(lerpc(STEEL, TEAL_L, 0.55), ORANGE, clamp(h))

def cabinet(ctx):
    rrect(ctx, 170, 360, 740, 1060, 22); fill_stroke(ctx, PAPER, lw=6)
    rrect(ctx, 170, 360, 740, 52, 20); fill_stroke(ctx, FILL3, lw=4)
    for i, x in enumerate((760, 800, 840)):
        ctx.arc(x, 386, 9, 0, 6.2832); fill_stroke(ctx, PAPER if i else TEAL, lw=3)
    for x in (200, 830):
        ctx.rectangle(x, 1420, 50, 24); fill_stroke(ctx, FILL3, lw=3)

def tub_walls(ctx, s):
    c = wall_col(s['hW'])
    ctx.rectangle(TX0 - 12, TY0 - 12, TX1 - TX0 + 24, TY1 - TY0 + 24); fill_stroke(ctx, c, lw=5)
    ctx.rectangle(TX0, TY0, TX1 - TX0, TY1 - TY0); fill_stroke(ctx, hexc('#eef1f2'), lw=4)
    # brushed-steel strokes on the walls
    setc(ctx, STEEL_D, 0.35); ctx.set_line_width(2)
    for y in range(470, 1270, 60):
        ctx.move_to(TX0 - 9, y); ctx.line_to(TX0 - 3, y + 24)
        ctx.move_to(TX1 + 3, y); ctx.line_to(TX1 + 9, y + 24)
    ctx.stroke()
    # drain + pipe down
    ctx.rectangle(520, TY1 + 12, 40, 1405 - TY1 - 12); fill_stroke(ctx, FILL2, lw=4)

def sump(ctx, t, s):
    lvl = s['sump']
    if lvl > 0.01:
        h = 38 * lvl
        ctx.rectangle(TX0 + 3, TY1 - h, TX1 - TX0 - 6, h); setc(ctx, lerpc(WATER, HOTW, 0.55), 0.7); ctx.fill()
    if s['sump'] < 0.99 and s['sump'] > 0.0:
        # water leaving through the drain, DOWN the pipe
        u = (t * 2.5) % 1
        ctx.set_dash([12, 12], -u * 24)
        ctx.move_to(540, TY1 + 5); ctx.line_to(540, 1400)
        setc(ctx, WATER_D, 0.8 * (1 - s['sump'])); ctx.set_line_width(8); ctx.stroke(); ctx.set_dash([])

def rack(ctx):
    ctx.move_to(TX0 + 20, RACK_Y); ctx.line_to(TX1 - 20, RACK_Y); setc(ctx, STEEL_D); ctx.set_line_width(6); ctx.stroke()
    for i in range(13):
        x = TX0 + 40 + i * 47
        ctx.move_to(x, RACK_Y); ctx.line_to(x, RACK_Y - 36); ctx.set_line_width(3); ctx.stroke()
    for x in (TX0 + 30, TX1 - 30):
        ctx.arc(x, RACK_Y + 14, 12, 0, 6.2832); fill_stroke(ctx, FILL3, lw=3)

def spray(ctx, t, s):
    run = s['spray']
    ang = t * 7 * (1 if run > 0.05 else 0)
    L = 250 * (0.35 + 0.65 * abs(math.cos(ang)))
    if run > 0.05:
        for k in range(7):
            jx = 540 + (k - 3) * L / 3.2
            u = (t * 2.2 + k * 0.37) % 1
            ctx.set_dash([10, 12], -u * 44)
            ctx.move_to(jx, ARM_Y - 10); ctx.line_to(jx + (k - 3) * 10, RACK_Y + 4)
            setc(ctx, HOTW, 0.7 * run); ctx.set_line_width(4); ctx.stroke()
        ctx.set_dash([])
    rrect(ctx, 540 - L, ARM_Y - 9, 2 * L, 18, 9); fill_stroke(ctx, STEEL, lw=3)
    ctx.move_to(540, ARM_Y + 9); ctx.line_to(540, TY1 - 4); setc(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    ctx.arc(540, ARM_Y, 12, 0, 6.2832); fill_stroke(ctx, STEEL_D, lw=3)

def glass(ctx, s):
    # upside-down tumbler: wide rim DOWN on the rack (y 1076), base UP (y 880)
    ctx.move_to(GX - 75, 1076); ctx.line_to(GX - 58, 880); ctx.line_to(GX + 58, 880); ctx.line_to(GX + 75, 1076)
    ctx.close_path()
    fill_stroke(ctx, heat_col(GLASS, s['hG']), lw=5)
    ctx.rectangle(GX - 58, 880, 116, 22); setc(ctx, GLASS_D, 0.45); ctx.fill()               # thick base, on top
    ctx.move_to(GX - 45, 925); ctx.line_to(GX - 56, 1050); setc(ctx, WHITE, 0.9); ctx.set_line_width(7)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()                                    # shine
    f = s['filmGP']
    if f > 0.02:                                                                             # thin even water film
        ctx.move_to(GX + 60, 900); ctx.line_to(GX + 74, 1070)
        setc(ctx, WATER, 0.7 * f); ctx.set_line_width(7); ctx.stroke()
        ctx.move_to(GX - 52, 884); ctx.line_to(GX + 52, 884); ctx.set_line_width(5); ctx.stroke()

def plate(ctx, s):
    ctx.arc(PX, PY, 108, 0, 6.2832); fill_stroke(ctx, heat_col(WHITE, s['hP']), lw=5)
    ctx.arc(PX, PY, 70, 0, 6.2832); setc(ctx, STEEL_D, 0.5); ctx.set_line_width(3); ctx.stroke()
    f = s['filmGP']
    if f > 0.02:
        ctx.arc(PX, PY, 92, math.pi * 0.15, math.pi * 0.85); setc(ctx, WATER, 0.7 * f)
        ctx.set_line_width(7); ctx.stroke()

BOX_DROPS = []
_r = random.Random(11)
for _i in range(9):                       # in the recess on top
    BOX_DROPS.append((_r.uniform(BX0 + 30, BX1 - 30), 961 + _r.uniform(-3, 3), _r.uniform(7, 11), _r.random(), 'top'))
for _i in range(12):                      # on the front face
    BOX_DROPS.append((_r.uniform(BX0 + 18, BX1 - 18), _r.uniform(990, 1060), _r.uniform(6, 10), _r.random(), 'side'))

def droplet(ctx, x, y, r, a, flat=0.0):
    rx = r * (1 + 1.4 * flat); ry = r * (1 - 0.65 * flat)
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore()
    setc(ctx, WATER, 0.85 * a); ctx.fill_preserve(); setc(ctx, WATER_D, a); ctx.set_line_width(2); ctx.stroke()
    ctx.arc(x - rx * 0.35, y - ry * 0.35, max(1.5, r * 0.25), 0, 6.2832); setc(ctx, WHITE, 0.9 * a); ctx.fill()

def plastic_box(ctx, t, s):
    # upside-down box: open side DOWN on the rack, base (with a recess) UP
    ctx.move_to(BX0 - 6, 1076); ctx.line_to(BX0, BY0); ctx.line_to(BX1, BY0); ctx.line_to(BX1 + 6, 1076); ctx.close_path()
    fill_stroke(ctx, heat_col(PLAST, s['hB']), lw=5)
    ctx.rectangle(BX0 - 10, 1060, BX1 - BX0 + 20, 16); fill_stroke(ctx, heat_col(PLAST, s['hB']), lw=4)  # rim, down
    ctx.move_to(BX0 + 22, BY0); ctx.line_to(BX0 + 22, 968); ctx.line_to(BX1 - 22, 968); ctx.line_to(BX1 - 22, BY0)
    setc(ctx, PLAST_D); ctx.set_line_width(4); ctx.stroke()                                  # the recess (well)
    d = s['boxDrops']; sh = s['sheet']
    if d > 0.02:
        n = len(BOX_DROPS)
        for i, (x, y, r, k, where) in enumerate(BOX_DROPS):
            vis = clamp(d * 1.6 - k * 0.6)
            if vis <= 0: continue
            if sh > 0 and k < 0.7:                    # with rinse aid most drops flatten and slide off
                if where == 'side':
                    y = y + sh * 90; vis *= (1 - sh)
                else:
                    vis *= (1 - 0.8 * sh)
            if t < B(1) and where == 'side' and k > 0.5:      # hook: a few drops creep DOWN the box
                y = min(1060, y + 14 * t * (k - 0.4))
            droplet(ctx, x, y, r * (0.6 + 0.4 * vis), vis, flat=0.8 * sh if k < 0.7 else 0.0)
    if sh > 0.05 and sh < 0.98:                       # a thin sheet running DOWN the front face
        y0 = 975 + sh * 80
        ctx.rectangle(BX0 + 8, y0 - 22, BX1 - BX0 - 16, 22); setc(ctx, WATER, 0.35 * (1 - sh)); ctx.fill()

STEAM = []
_r = random.Random(3)
for _i in range(30):
    src = ('G', 'P', 'B')[_i % 3]
    STEAM.append((src, _r.random(), _r.uniform(-40, 40), _r.uniform(0, 6.28)))

def steam(ctx, t, s):
    a = s['steam']
    if a <= 0.02: return
    for src, ph, dx, w in STEAM:
        if src == 'G': x0, y0, wall = GX + dx, 870, (TX0 + 8, 700)
        elif src == 'P': x0, y0, wall = PX + dx, 850, (PX + dx * 3, TY0 + 8)
        else: x0, y0, wall = (BX0 + BX1) / 2 + dx, 940, (TX1 - 8, 760)
        strength = 1.0 if src != 'B' else 0.35 * (1 - clamp((t - B(7)) / 3.0)) if t > B(7) else 0.4
        if t >= B(8) and t < B(9): strength = 0.0 if src == 'B' else 1.0
        u = (t * 0.45 + ph) % 1
        # rise straight UP, then (once the walls are cold) bend towards the nearest wall/ceiling
        up = (x0 + 14 * math.sin(t * 3 + w), y0 - 260 * u)
        tw = s['toWall'] * clamp(u * 1.3)
        x = lerp(up[0], wall[0], tw); y = lerp(up[1], lerp(y0 - 260 * u, wall[1], 1.0), tw)
        al = a * strength * math.sin(math.pi * u)
        if al <= 0.02: continue
        ctx.arc(x, y, 7 + 6 * u, 0, 6.2832); setc(ctx, VAPOR, 0.55 * al); ctx.fill()

WALL_DROPS = []
_r = random.Random(7)
for _i in range(14):
    side = _i % 2
    WALL_DROPS.append((TX0 + 8 if side == 0 else TX1 - 8, _r.uniform(500, 1150), _r.random()))
for _i in range(5):
    WALL_DROPS.append((_r.uniform(300, 780), TY0 + 8, _r.random()))

def wall_drops(ctx, t, s):
    a = s['wallDrops']
    if a <= 0.02: return
    for x, y, ph in WALL_DROPS:
        if y == TY0 + 8:                               # ceiling: hangs, then falls
            droplet(ctx, x, y + 4, 6, a * 0.8); continue
        u = (t * 0.25 + ph) % 1
        yy = y + (TY1 - 30 - y) * u                     # runs DOWN the wall to the sump
        ctx.move_to(x, y); ctx.line_to(x, yy); setc(ctx, WATER, 0.35 * a); ctx.set_line_width(4); ctx.stroke()
        droplet(ctx, x, yy, 7, a)

def scene(ctx, t, s):
    cabinet(ctx)
    tub_walls(ctx, s)
    sump(ctx, t, s)
    spray(ctx, t, s)
    rack(ctx)
    glass(ctx, s)
    plate(ctx, s)
    plastic_box(ctx, t, s)
    steam(ctx, t, s)
    wall_drops(ctx, t, s)

def labels(ctx, t, s):
    a = win(t, 0.25, B(1), 0.3)
    if a > 0:
        tag(ctx, "DRY", GX, 820, TEAL, a, 30)
        tag(ctx, "WET", 745, 890, WATER_D, a * sstep(t, 0.6, 0.3), 30)
    a = bw(t, 1)
    if a > 0:
        tag(ctx, "HEAT STORED IN THE DISHES", 540, 1350, ORANGE, a * sstep(t, B(1) + 1.0, 0.3), 24)
        for x in (GX, PX):
            wavy_arrow(ctx, x, 830, x, 740, t, ORANGE, a * sstep(t, B(1) + 0.6, 0.3), amp=6, wl=26, lw=5, head=11)
    a = bw(t, 2)
    if a > 0:
        tag(ctx, "HOTTEST RINSE", 540, 1350, RED, a * sstep(t, B(2) + 0.6, 0.3), 24)
    a = bw(t, 3)
    if a > 0:
        tag(ctx, "1 · STEAM", PX, 690, TEAL, a * sstep(t, B(3) + 1.2, 0.3), 24)
    a = bw(t, 4)
    if a > 0:
        highlight(ctx, TX0 - 6, 860, 40, 400, TEAL, a, t)
        highlight(ctx, TX1 + 6, 860, 40, 400, TEAL, a, t)
        tag(ctx, "2 · COLD STEEL", 540, 1350, TEAL, a, 24)
        tag(ctx, "STAYS HOT", (GX + PX) / 2, 800, ORANGE, a * sstep(t, B(4) + 2.0, 0.3), 20)
    a = bw(t, 6)
    if a > 0:
        tag(ctx, "HOT DISH · COLD WALL · DRAIN", 540, 1350, TEAL, a, 22)
        straight_arrow(ctx, 540, 1300, 540, 1385, WATER_D, a * sstep(t, B(6) + 1.6, 0.3), lw=6, head=12)
    a = bw(t, 7)
    if a > 0:
        highlight(ctx, 745, 1013, 105, 85, RED, a, t)
        tag(ctx, "3 · LITTLE STORED HEAT", 745, 880, RED, a, 18)
    a = bw(t, 8)
    if a > 0:
        tag(ctx, "COLD SURFACE", 745, 880, TEAL, a, 18)
    a = bw(t, 10)
    if a > 0:
        tag(ctx, "RINSE AID: WATER SHEETS OFF", 745, 880, TEAL, a, 15)
    a = win(t, B(11) + 0.2, B(12) + 3, 0.3)
    if a > 0:
        tag(ctx, "DRY", GX, 820, TEAL, a, 26)
        tag(ctx, "DRY", PX, 825, TEAL, a, 26)
        tag(ctx, "WET", 745, 890, WATER_D, a, 26)
        tag(ctx, "STORED HEAT = DRY", 540, 1350, ORANGE, a, 28)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    fx, fy, z = cam_track(CAMKEYS, t, move=0.8)
    if t < B(1): z *= 1.0 + 0.10 * ease(clamp(t / B(1)))          # slow push-in on the hook
    ctx.save()
    ctx.rectangle(0, 178, 1080, 1322); ctx.clip()
    ctx.translate(540, 930); ctx.scale(z, z); ctx.translate(-fx, -fy)
    scene(ctx, t, s)
    labels(ctx, t, s)
    ctx.restore()

SFX = [(0.25, 'pop'), (0.6, 'pop'), (B(1) + 1.0, 'pop'), (B(2) + 0.3, 'click'), (B(2) + 0.6, 'pop'),
       (B(3) + 1.2, 'pop'), (B(4) + 0.2, 'pop'), (B(6) + 0.2, 'pop'), (B(7) + 0.2, 'pop'),
       (B(8) + 0.2, 'pop'), (B(10) + 0.2, 'pop'), (B(11) + 0.2, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_condense(ctx, t, lt, a):
    card_frame(ctx, "CONDENSATION, ZOOMED IN", a, "STEAM GIVES UP ITS WATER ON COLD STEEL", TEAL)
    # LEFT: hot dish (orange block), RIGHT: cool steel wall (teal). Vapour travels LEFT -> RIGHT.
    rrect(ctx, 150, 290, 170, 230, 14); fill_stroke(ctx, lerpc(WHITE, ORANGE, 0.7), lw=4, alpha=a)
    text_c(ctx, "HOT DISH", 235, 412, 24, INK, True, 1, a)
    ctx.rectangle(800, 270, 50, 270); fill_stroke(ctx, lerpc(STEEL, TEAL_L, 0.6), lw=4, alpha=a)
    text_c(ctx, "COLD", 900, 395, 22, TEAL, True, 1, a)
    text_c(ctx, "STEEL", 900, 422, 22, TEAL, True, 1, a)
    rnd = random.Random(4)
    for i in range(14):
        y = rnd.uniform(300, 500); ph = rnd.random()
        u = ((lt * 0.55) + ph) % 1
        if lt < 0.4 + ph * 1.2: continue
        x = lerp(330, 790, u); yy = y + 12 * math.sin(u * 9 + i)
        ctx.arc(x, yy, 9, 0, 6.2832); setc(ctx, VAPOR, 0.7 * a * math.sin(math.pi * min(u * 1.2, 1))); ctx.fill()
    # droplets growing on the wall, then running DOWN
    for i in range(4):
        g = sstep(lt, 1.2 + i * 0.5, 0.6)
        if g <= 0: continue
        y0 = 310 + i * 50
        fall = clamp((lt - 2.6 - i * 0.4) / 2.0)
        yy = lerp(y0, 525, ease(fall))
        ctx.move_to(788, y0); ctx.line_to(788, yy); setc(ctx, WATER, 0.4 * a * (fall > 0)); ctx.set_line_width(4); ctx.stroke()
        droplet(ctx, 788, yy, 6 + 6 * g, a * g)
    straight_arrow(ctx, 760, 530, 760, 555, WATER_D, a * sstep(lt, 3.0, 0.3), lw=5, head=10)

def card_beads(ctx, t, lt, a):
    card_frame(ctx, "SAME WATER, TWO SURFACES", a, "SPREAD THIN DRIES FAST · BEADS DRY SLOWLY", WATER_D)
    for x0, name, spread, col in ((140, "GLASS", True, GLASS), (580, "PLASTIC", False, PLAST)):
        ctx.rectangle(x0, 450, 360, 40); fill_stroke(ctx, col, lw=4, alpha=a)
        text_c(ctx, name, x0 + 180, 530, 24, INK, True, 2, a)
        for k in range(3):
            g = sstep(lt, 0.4 + k * 0.4, 0.5)
            if g <= 0: continue
            cx = x0 + 60 + k * 120
            if spread:                                      # thin flat film: low, wide
                w = lerp(26, 52, g); h = lerp(26, 9, g)
                ctx.save(); ctx.translate(cx, 450); ctx.scale(w, h); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore()
            else:                                           # round bead sitting up
                r = 26
                ctx.arc(cx, 450 - r * 0.8, r, 0, 6.2832)
            setc(ctx, WATER, 0.85 * a); ctx.fill_preserve(); setc(ctx, WATER_D, a); ctx.set_line_width(3); ctx.stroke()
            # evaporation: many arrows from thin films, one small from beads
            ev = sstep(lt, 2.0 + k * 0.2, 0.4)
            n = 2 if spread else 1
            for j in range(n):
                xx = cx + (j - (n - 1) / 2) * 30
                ln = 85 if spread else 40
                y_ev = 438 if spread else 398
                wavy_arrow(ctx, xx, y_ev, xx, y_ev - ln, t, VAPOR, a * ev, amp=5, wl=22, lw=4, head=9)

CARDS = {'condense': card_condense, 'beads': card_beads}
