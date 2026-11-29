"""Cogwise episode: Why fire hydrants never freeze at -15 °C.
One idea (dry-barrel hydrant): the part above the street is EMPTY. The main valve sits at the bottom,
~1.5 m underground, below the frost line. The operating nut on top turns a long stem down to it.
Opening = the stem pushes the valve DOWN off its seat (compression type: it opens against the city
pressure, which comes from below) and water fills the barrel. Closing = the valve rises back onto the seat
and the same assembly uncovers two drain holes at the base: the leftover water drains into a gravel bed.
Result: nothing above the frost line holds water, so there is nothing to freeze.

VIEW (screen coordinates, y grows DOWN): vertical cut-away.
  - winter air (snow falling) y 320..745 ; snow + ground surface y 745..760 ;
  - frozen soil y 760..FROST_Y (1060), unfrozen soil below ; gravel bed around the shoe.
  - hydrant body above ground x 456..624, barrel below ground x 470..610, inner cavity x 484..596.
  - seat ring at SEAT_Y (1290). Valve disc UNDER the seat: closed = pressed UP on the seat by city pressure,
    open = moved DOWN by the stem (+50 px). Drain covers ride on the same assembly: they block the drain
    holes (y 1270) only when the valve is open (down), so the holes are uncovered when it is closed.
  - city main comes from the LEFT (y 1350..1410) into the shoe below the valve: always full of water.
  Flow when open: main (left -> right) -> shoe -> up through the seat -> up the barrel -> out the right nozzle.
  Drain when closed: barrel water -> drain holes (outward, down) -> gravel.
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="fire-hydrant",
    title="Why fire hydrants never freeze at −15 °C 🧯 #Shorts",
    description=("The part you see is empty. The real valve is 1.5 m underground.\n\n"
                 "#Shorts #howthingswork #firehydrant #winter #cogwise"),
    hashtags=["Shorts", "howthingswork", "firehydrant", "winter", "engineering", "cogwise"],
    sources=[
        "https://awwa.org/portals/0/files/publications/documents/m17lookinside.pdf",
        "https://www.fireengineering.com/leadership/the-fire-hydrant/",
        "https://www.avkvalves.eu/en/fire-protection/product-insights-fire/hydrants/wet-barrel-hydrants-and-dry-barrel-hydrants",
        "https://patents.google.com/patent/US3980097A",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("IT WON'T FREEZE", "Minus fifteen Celsius, five Fahrenheit, and this fire hydrant still won't freeze.", None),
    ("THE SECRET: IT'S EMPTY", "The secret: the part you see above the street is completely empty inside.", None),
    (None, "Fill a metal pipe with water in winter, and the ice would crack it open.", 'ice'),
    ("1 · THE MAIN VALVE", "The real valve sits at the bottom, one and a half meters underground.", None),
    ("BELOW THE FROST LINE", "That's below the frost line, where the soil never freezes.", None),
    ("2 · THE LONG STEM", "The big nut on top turns a long stem reaching all the way down.", None),
    ("OPEN: IT FILLS", "Open it, and city water pressure fills the empty barrel in a few seconds.", None),
    ("3 · TWO DRAIN HOLES", "Close it, and the same stem uncovers two tiny drain holes at the base.", None),
    ("IT EMPTIES ITSELF", "The leftover water trickles out into gravel, and the barrel empties itself.", None),
    ("NOTHING TO FREEZE", "So all winter, the part in the cold stays dry. Nothing inside to freeze.", None),
    ("CHECK THE DRAIN", "That's why crews check the drains before winter. A clogged one can crack the barrel.", None),
    ("DEEP VALVE + DRY BARREL", "Fire hydrant: a deep valve, an empty barrel, and a drain that never forgets.", None),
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
BODY = hexc('#e4472f'); BODY_D = hexc('#b8351f')       # classic red hydrant
STEEL = hexc('#cfd5d9'); STEEL_D = hexc('#8f989f'); CAVITY = hexc('#f4efe4')
WATER = hexc('#4aa3c4'); WATER_D = hexc('#2f7f9e'); RUBBER = hexc('#3a3a40')

# ---------------------------------------------------------------- geometry
GROUND_Y = 760
FROST_Y = 1060
SEAT_Y = 1290
IN0, IN1 = 484, 596            # inner cavity
BAR0, BAR1 = 470, 610          # barrel outer (underground)
BOD0, BOD1 = 456, 624          # body outer (above ground)
TOP_Y = 470                    # top of body (bonnet starts)
CAV_TOP = 450
DRAIN_Y = 1270
SHOE = (470, 1290, 140, 150)   # x, y, w, h
MAIN_Y0, MAIN_Y1 = 1350, 1410
NOZ_Y = 580
VALVE_DROP = 50

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    s['open'] = ease(clamp((t - B(6) - 0.3) / 0.8)) * (1 - ease(clamp((t - B(7) - 0.3) / 0.8)))
    fill = ease(clamp((t - B(6) - 0.9) / 2.2))
    drain = ease(clamp((t - B(8) - 0.2) / (B(9) - B(8) - 0.6)))
    s['level'] = fill * (1 - drain)
    s['draining'] = 1.0 if (B(7) + 1.0 < t < B(9) - 0.2 and s['level'] > 0.01) else 0.0
    s['jet'] = win(t, B(6) + 2.6, B(7) + 0.9, 0.3)
    s['cap_off'] = 1.0 if B(6) + 2.3 < t < B(8) + 0.5 else 0.0
    s['flow'] = win(t, B(6) + 0.6, B(7) + 0.8, 0.3)
    s['secret'] = bw(t, 1)
    s['empty0'] = win(t, 0.7, B(1) + 0.2, 0.3)
    s['valve'] = bw(t, 3)
    s['frost'] = bw(t, 4)
    s['stem'] = bw(t, 5)
    s['openb'] = bw(t, 6)
    s['holes'] = bw(t, 7)
    s['gravel'] = bw(t, 8)
    s['dry'] = bw(t, 9)
    s['check'] = bw(t, 10)
    s['recap'] = bw(t, 11)
    return s

# ---------------------------------------------------------------- helpers
def crystal(ctx, x, y, r, a):
    for k in range(3):
        ang = k * math.pi / 3
        ctx.move_to(x - r * math.cos(ang), y - r * math.sin(ang)); ctx.line_to(x + r * math.cos(ang), y + r * math.sin(ang))
    setc(ctx, WHITE, a); ctx.set_line_width(3); ctx.stroke()

def drop(ctx, x, y, r, a, col=WATER):
    ctx.move_to(x, y - r * 1.6)
    ctx.curve_to(x + r, y - r * 0.4, x + r, y + r, x, y + r)
    ctx.curve_to(x - r, y + r, x - r, y - r * 0.4, x, y - r * 1.6)
    setc(ctx, col, a); ctx.fill_preserve(); setc(ctx, INK, 0.6 * a); ctx.set_line_width(1.5); ctx.stroke()

# ---------------------------------------------------------------- stage
def draw_set(ctx):
    pass

def scenery(ctx, t, s):
    # winter air
    ctx.rectangle(40, 320, 1000, GROUND_Y - 320); setc(ctx, SKY_C); ctx.fill()
    # soil
    ctx.rectangle(-200, GROUND_Y, 1480, 1800 - GROUND_Y); setc(ctx, SOIL); ctx.fill()
    # frozen layer (top), icier when we talk about the cold
    fa = 0.85 + 0.15 * max(s['frost'], s['dry'])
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
    # frost line (dashed)
    ctx.move_to(40, FROST_Y); ctx.line_to(1040, FROST_Y)
    ctx.set_dash([18, 12]); setc(ctx, TEAL, 0.7 + 0.3 * s['frost']); ctx.set_line_width(4 + 3 * s['frost']); ctx.stroke(); ctx.set_dash([])
    # gravel bed around the shoe
    rnd = random.Random(3)
    for i in range(170):
        x = rnd.uniform(370, 710); y = rnd.uniform(1215, 1470)
        if BAR0 - 4 < x < BAR1 + 4 and y < SHOE[1] + SHOE[3] + 6: continue
        if x < BAR0 and MAIN_Y0 - 10 < y < MAIN_Y1 + 10: continue
        r = rnd.uniform(6, 11)
        ctx.save(); ctx.translate(x, y); ctx.scale(1.0, 0.75); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore()
        setc(ctx, lerpc(GRAVEL, GRAVEL_L, rnd.random()), 1); ctx.fill_preserve()
        setc(ctx, INK2, 0.6); ctx.set_line_width(1.5); ctx.stroke()
    # snow on the ground
    rrect(ctx, 40, GROUND_Y - 16, 1000, 22, 10); fill_stroke(ctx, SNOW, lw=3)
    # falling snow
    for i in range(46):
        x = 60 + (i * 97.3) % 960 + 14 * math.sin(t * 1.3 + i)
        y = 330 + (t * 55 + i * 61.7) % (GROUND_Y - 345)
        if BOD0 - 6 < x < BOD1 + 6 and y > 380: continue
        ctx.arc(x, y, 4 + (i % 3), 0, 2 * math.pi); setc(ctx, SNOW, 0.95); ctx.fill_preserve()
        setc(ctx, INK2, 0.35); ctx.set_line_width(1); ctx.stroke()
    # thermometer (right)
    thermometer(ctx, 975, 690, 0.12, 1.0, TEAL, h=150)

def main_and_shoe(ctx, t, s):
    # city main from the left into the shoe (always full of water)
    ctx.rectangle(40, MAIN_Y0, BAR0 - 40 + 6, MAIN_Y1 - MAIN_Y0); fill_stroke(ctx, STEEL_D, lw=5)
    ctx.rectangle(40, MAIN_Y0 + 10, BAR0 - 40 + 20, MAIN_Y1 - MAIN_Y0 - 20); setc(ctx, WATER); ctx.fill()
    x, y, w, h = SHOE
    rrect(ctx, x, y, w, h, 24); fill_stroke(ctx, STEEL_D, lw=5)
    rrect(ctx, x + 14, y + 6, w - 28, h - 20, 16); setc(ctx, WATER); ctx.fill()
    ctx.rectangle(x - 4, MAIN_Y0 + 10, 22, MAIN_Y1 - MAIN_Y0 - 20); setc(ctx, WATER); ctx.fill()
    text_c(ctx, "CITY WATER MAIN", 230, MAIN_Y1 + 40, 22, INK, True, 1.5)

def barrel(ctx, t, s):
    # above-ground body (red) with bonnet + nut + nozzles
    ctx.rectangle(BOD0, TOP_Y, BOD1 - BOD0, GROUND_Y - TOP_Y); fill_stroke(ctx, BODY, lw=5)
    ctx.move_to(BOD0 - 6, TOP_Y + 4); ctx.curve_to(BOD0, TOP_Y - 60, BOD1, TOP_Y - 60, BOD1 + 6, TOP_Y + 4)
    ctx.close_path(); fill_stroke(ctx, BODY_D, lw=5)
    # operating nut (pentagon seen from the side = a squat block)
    rrect(ctx, 518, 384, 44, 38, 4); fill_stroke(ctx, STEEL_D, lw=4)
    # flange at ground level
    rrect(ctx, BOD0 - 14, GROUND_Y - 30, BOD1 - BOD0 + 28, 26, 6); fill_stroke(ctx, BODY_D, lw=4)
    # nozzles (left + right)
    for side in (-1, 1):
        x0 = BOD0 if side < 0 else BOD1
        x1 = x0 + side * 56
        ctx.rectangle(min(x0, x1), NOZ_Y - 26, abs(x1 - x0), 52); fill_stroke(ctx, BODY, lw=4)
        if side < 0 or not s['cap_off']:
            cx = x1 + side * 10
            rrect(ctx, min(cx, x1) - (0 if side > 0 else 0), NOZ_Y - 34, 20, 68, 6); fill_stroke(ctx, BODY_D, lw=4)
    # underground barrel (steel)
    ctx.rectangle(BAR0, GROUND_Y - 4, BAR1 - BAR0, SEAT_Y - GROUND_Y + 4); fill_stroke(ctx, STEEL, lw=5)
    # cut-away cavity (inner) from top to seat
    ctx.rectangle(IN0, CAV_TOP, IN1 - IN0, SEAT_Y - CAV_TOP); setc(ctx, CAVITY); ctx.fill()
    # right nozzle bore (cavity -> outside) so the jet has a path
    if s['cap_off']:
        ctx.rectangle(IN1, NOZ_Y - 14, BOD1 + 56 - IN1, 28); setc(ctx, CAVITY); ctx.fill()
    # water inside the barrel
    lv = s['level']
    if lv > 0:
        ytop = lerp(SEAT_Y, CAV_TOP + 6, lv)
        ctx.rectangle(IN0, ytop, IN1 - IN0, SEAT_Y - ytop); setc(ctx, WATER, 0.95); ctx.fill()
        # ripples on the surface
        ctx.move_to(IN0, ytop)
        for k in range(9):
            xx = IN0 + k * (IN1 - IN0) / 8
            ctx.line_to(xx, ytop + 4 * math.sin(t * 6 + k))
        setc(ctx, WATER_D); ctx.set_line_width(3); ctx.stroke()
        if s['cap_off'] and ytop < NOZ_Y:
            ctx.rectangle(IN1, NOZ_Y - 14, BOD1 + 56 - IN1, 28); setc(ctx, WATER, 0.95); ctx.fill()
    # inner wall lines
    for x in (IN0, IN1):
        ctx.move_to(x, CAV_TOP); ctx.line_to(x, SEAT_Y); setc(ctx, INK); ctx.set_line_width(3); ctx.stroke()
    # seat ring (bronze) with the opening in the middle
    for x0, x1 in ((IN0, 505), (575, IN1)):
        ctx.rectangle(x0, SEAT_Y - 10, x1 - x0, 16); fill_stroke(ctx, MUSTARD, lw=3)
    # drain holes through the barrel wall (y DRAIN_Y), always drawn as small bores
    hl = max(s['holes'], s['check'])
    for x0, x1 in ((BAR0 - 2, IN0 + 2), (IN1 - 2, BAR1 + 2)):
        ctx.rectangle(x0, DRAIN_Y - 7, x1 - x0, 14); setc(ctx, lerpc(CAVITY, RED, 0.5 * hl)); ctx.fill()
    # stem + valve assembly (moves DOWN by VALVE_DROP when open)
    dy = VALVE_DROP * s['open']
    ctx.rectangle(535, 400, 10, SEAT_Y + 10 + dy - 400); fill_stroke(ctx, lerpc(STEEL_D, MUSTARD, s['stem']), lw=2)
    # drain covers (upper valve plate): cover the holes only when the valve is open (down)
    for x0 in (IN0, IN1 - 14):
        ctx.rectangle(x0, DRAIN_Y - 62 + dy, 14, 26); fill_stroke(ctx, RUBBER, lw=2)
    ctx.move_to(IN0 + 14, DRAIN_Y - 49 + dy); ctx.line_to(IN1 - 14, DRAIN_Y - 49 + dy)
    setc(ctx, INK2); ctx.set_line_width(4); ctx.stroke()
    # main valve disc UNDER the seat
    rrect(ctx, 494, SEAT_Y + 6 + dy, 92, 22, 8); fill_stroke(ctx, RED if s['valve'] > 0 else RUBBER, lw=3)
    rrect(ctx, 510, SEAT_Y + 28 + dy, 60, 12, 4); fill_stroke(ctx, STEEL_D, lw=3)
    # water between seat and lowered disc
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

def overlays(ctx, t, s):
    a = max(s['secret'], s['empty0'])
    if a > 0:
        highlight(ctx, 540, 860, 92, 420, RED, a, t)
        tag(ctx, "EMPTY INSIDE", 790, 900, RED, a, 26)
    if s['valve'] > 0:
        highlight(ctx, 540, SEAT_Y + 12, 96, 46, RED, s['valve'], t)
        tag(ctx, "1 · MAIN VALVE", 770, 1300, INK, s['valve'], 24)
        tag(ctx, "CITY WATER", 265, 1300, WATER_D, s['valve'], 22)
    fr = s['frost']
    if fr > 0:
        tag(ctx, "FROZEN SOIL", 230, 900, TEAL, fr, 24)
        tag(ctx, "FROST LINE", 840, FROST_Y - 40, TEAL, fr, 24)
        # depth dimension: ground -> valve
        ctx.move_to(700, GROUND_Y + 8); ctx.line_to(700, SEAT_Y)
        ctx.set_dash([10, 8]); setc(ctx, INK, fr); ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])
        straight_arrow(ctx, 700, 900, 700, GROUND_Y + 10, INK, fr, lw=3, head=10)
        straight_arrow(ctx, 700, 1150, 700, SEAT_Y - 2, INK, fr, lw=3, head=10)
        tag(ctx, "≈ 1.5 m · 5 ft", 840, 1160, INK, fr, 24)
    if s['stem'] > 0:
        highlight(ctx, 540, 850, 34, 470, MUSTARD, s['stem'], t)
        tag(ctx, "2 · LONG STEM", 800, 960, INK, s['stem'], 24)
        # turning arrow around the nut
        sa = s['stem']
        ctx.save(); ctx.translate(540, 370); ctx.scale(1.0, 0.35)
        ctx.arc(0, 0, 60, math.radians(200), math.radians(340)); ctx.restore()
        setc(ctx, RED, sa); ctx.set_line_width(6); ctx.stroke()
        straight_arrow(ctx, 585, 358, 600, 366, RED, sa, lw=6, head=12)
        tag(ctx, "TURN", 540, 316, RED, sa, 22)
    if s['openb'] > 0:
        tag(ctx, "VALVE OPEN", 820, 1300, WATER_D, s['openb'], 24)
    hl = s['holes']
    if hl > 0:
        for x in (BAR0 - 4, BAR1 + 4):
            highlight(ctx, x, DRAIN_Y, 30, 22, RED, hl, t)
        tag(ctx, "3 · DRAIN HOLES", 780, 1200, INK, hl, 24)
    if s['gravel'] > 0:
        highlight(ctx, 540, 1350, 190, 130, MUSTARD, s['gravel'], t)
        tag(ctx, "GRAVEL BED", 830, 1420, INK, s['gravel'], 24)
    if s['dry'] > 0:
        highlight(ctx, 540, 760, 100, 320, TEAL, s['dry'], t)
        tag(ctx, "DRY = NOTHING TO FREEZE", 760, 440, TEAL, s['dry'], 24)
    if s['check'] > 0:
        for x in (BAR0 - 4, BAR1 + 4):
            highlight(ctx, x, DRAIN_Y, 30, 22, MUSTARD, s['check'], t)
        tag(ctx, "KEEP THE DRAIN CLEAR", 820, 1200, INK, s['check'], 24)
    ra = s['recap']
    if ra > 0:
        tag(ctx, "EMPTY BARREL", 790, 900, RED, ra, 24)
        tag(ctx, "DEEP VALVE", 820, 1300, INK, ra, 24)
        tag(ctx, "DRAIN", 250, 1220, WATER_D, ra, 24)

def draw(ctx, t, E):
    s = state(t)
    # keep camera push-ins out of the title band (device y < 300)
    m = ctx.get_matrix(); ctx.identity_matrix()
    ctx.rectangle(0, 290, 1080, 1210); ctx.clip(); ctx.set_matrix(m)
    scenery(ctx, t, s)
    main_and_shoe(ctx, t, s)
    barrel(ctx, t, s)
    flows(ctx, t, s)
    overlays(ctx, t, s)

# camera: wide (answer visible at once), push in on the valve (beat 4), back out for the frost line,
# push in on the drain holes (beat 8-9), wide for the dry barrel and recap
CAMKEYS = [(0, 540, 910, 1.0), (B(3) + 0.1, 540, 1150, 1.3), (B(4), 540, 1000, 1.05),
           (B(5), 540, 910, 1.0), (B(7) + 0.1, 540, 1180, 1.4), (B(8) + 0.2, 540, 1150, 1.2),
           (B(9), 540, 910, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

def draw_hud(ctx, t, E):
    a = win(t, 0.15, B(1) + 0.6, 0.3)
    if a > 0:
        hud(ctx, "OUTSIDE", "−15 °C", "5 °F", a, TEAL, x=40, y=196, w=420)

SFX = [(0.8, 'pop'), (B(1) + 0.3, 'pop'), (B(3) + 0.3, 'pop'), (B(4) + 0.3, 'pop'), (B(5) + 0.3, 'pop'),
       (B(6) + 0.3, 'click'), (B(7) + 0.3, 'click'), (B(7) + 0.8, 'pop'), (B(8) + 0.3, 'pop'),
       (B(9) + 0.3, 'pop'), (B(11) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_ice(ctx, t, lt, a):
    card_frame(ctx, "A PIPE FULL OF WATER IN WINTER", a, "ICE TAKES ~9 % MORE ROOM", RED)
    k = ease(clamp((lt - 0.4) / 1.6))
    x0, x1, y0, y1 = 200, 880, 330, 470
    # pipe wall
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 20); fill_stroke(ctx, STEEL, lw=5, alpha=a)
    # water turning to ice from the walls inward
    ctx.rectangle(x0 + 16, y0 + 16, x1 - x0 - 32, y1 - y0 - 32); setc(ctx, lerpc(WATER, hexc('#e6f2f6'), k), a); ctx.fill()
    for i in range(10):
        crystal(ctx, x0 + 60 + i * 62, (y0 + y1) / 2 + (12 if i % 2 else -12), 14, a * k)
    # pushing outward (up and down)
    if k > 0.3:
        for x in (330, 540, 750):
            straight_arrow(ctx, x, y0 + 30, x, y0 - 40, RED, a * k, lw=6, head=12)
            straight_arrow(ctx, x, y1 - 30, x, y1 + 40, RED, a * k, lw=6, head=12)
    # crack
    if k > 0.85:
        ctx.move_to(600, y0 - 2); ctx.line_to(615, y0 + 30); ctx.line_to(598, y0 + 52); ctx.line_to(620, y0 + 80)
        setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
        pop_word(ctx, "CRACK!", lt - 1.9, 1.4, RED, cx=540, cy=400, size=80)

CARDS = {'ice': card_ice}
