"""Cogwise episode: Your dishwasher's slowest program is the cheapest one.
One idea: almost all of a dishwasher's running cost is HEATING THE WATER. Eco heats less (50 °C instead of 70 °C on
Intensive) and makes up for the missing heat with TIME: the enzymes in the detergent (protease for egg/proteins,
amylase for starch) work fine in warm water, they just need longer, so Eco soaks the dishes longer.

VIEW (screen coordinates, y grows DOWN): two dishwashers in FRONT cut-away, side by side.
  LEFT  = INTENSIVE, centre x 290.   RIGHT = ECO, centre x 790.
  For each machine (cx = centre):
    clock      centre (cx-50, 420) r 56, digital read-out at (cx+95, 437). Hand turns CLOCKWISE (screen), 4 h = 1 turn.
    cabinet    x cx-200..cx+200, y 520..1340 ; control panel y 520..580 with the programme name.
    tub        x cx-170..cx+170, y 600..1160.
    plates     two plates face-on, centres (cx-55, 900) and (cx+70, 900), r 60, standing in the rack (y 975).
    thermo     bulb (cx-150, 1095), tube up to y 935 (inside the tub, LEFT wall).
    dispenser  ECO only: small box on the RIGHT wall (cx+140..cx+166, y 690..760), lid swings open to the LEFT.
    spray arm  y 1070, spins (seen edge-on: its apparent length pulses), jets go UP to the plates.
    sump water y 1118..1160 (bottom of the tub) ; colour = temperature (blue -> red).
    heater     zig-zag element UNDER the tub floor, y 1190..1220 ; glows orange/red when heating; heat arrows go UP.
    energy bar y 1270..1302 in the base ; fills left -> right.
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="dishwasher-eco-slow",
    title="Your dishwasher's slowest program is the cheapest one 🍽️ #Shorts",
    description=("Eco heats the water less and lets the detergent take its time.\n\n"
                 "#Shorts #howthingswork #dishwasher #appliances #cogwise"),
    hashtags=["Shorts", "howthingswork", "dishwasher", "appliances", "cogwise"],
    sources=[
        "https://www.which.co.uk/news/article/main-vs-quick-vs-eco-wash-which-dishwasher-program-is-the-best-akubJ2t3A6gi",
        "https://www.coolblue.nl/en/advice/what-is-the-eco-program-of-a-dishwasher.html",
        "https://www.toptenreviews.com/worried-that-your-appliances-eco-setting-is-a-con-miele-debunks-the-myths",
        "https://www.manualslib.com/manual/3184077/Ikea-Torsboda.html?page=13",
        "https://www.novonesis.com/en/biosolutions/household-care/dish/automatic-dish-wash",
        "https://eur-lex.europa.eu/eli/reg/2019/2022/oj/eng",
    ],
)

BEATS = [
    dict(dur=4.8, title="SLOW = CHEAP", caption="Your dishwasher's slowest program is also the cheapest one to run."),
    dict(dur=6.2, title="THE SECRET", caption="The trick: most of the cost is heating the water. Eco trades that heat for time."),
    dict(dur=4.8, title="INTENSIVE", caption="Intensive heats the water to seventy Celsius, a hundred fifty-eight Fahrenheit."),
    dict(dur=4.4, title=None, caption="Eco stops at fifty Celsius, a hundred twenty-two Fahrenheit.", card='heat'),
    dict(dur=6.0, title="1 · THE HEATER", caption="Under the tub, a heating element warms the water. Most of your money goes there."),
    dict(dur=4.6, title="COOLER = SLOWER", caption="But cooler water is slower at loosening dried egg and grease."),
    dict(dur=5.4, title="2 · THE ENZYMES", caption="So Eco leans on your detergent. It's packed with enzymes that cut up food."),
    dict(dur=5.0, title=None, caption="Protease chops egg and other proteins. Amylase chops starch, like pasta.", card='enzyme'),
    dict(dur=6.0, title="3 · THE SOAK", caption="Enzymes work fine in warm water. They just need time, so Eco soaks the dishes longer."),
    dict(dur=6.0, title="ALMOST 4 HOURS", caption="That's why Eco runs close to four hours, versus two or three for hotter programs."),
    dict(dur=5.2, title="≈ 30 % CHEAPER", caption="Over a year, that's roughly thirty percent off the cost of running it."),
    dict(dur=5.4, title="TIME = HEAT", caption="Less heat, more time. On Eco, the clock is doing the heater's job."),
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
EGG = hexc('#f2b134'); EGG_D = hexc('#b07a12')
GREASE = hexc('#b98a52')
ENZ = hexc('#3aa55c'); ENZ_D = hexc('#1f6b38')
STARCH = hexc('#f6f4ee'); STARCH_D = hexc('#a9a49a')

LX, RX = 290, 790
TUB_Y0, TUB_Y1 = 600, 1160
ARM_Y = 1070
HEAT_Y = 1205

# ---------------------------------------------------------------- timeline
def state(t):
    s = {}
    # clocks (hours shown). Hook: both run, Intensive stops at 2 h 30, Eco keeps going to 3 h 55.
    # Beat 10 (index 9): both replay.
    if t < B(9):
        s['hL'] = 2.5 * sstep(t, 0.3, 2.2)
        s['hR'] = 3.92 * sstep(t, 0.3, 3.9)
    else:
        s['hL'] = 2.5 * sstep(t, B(9) + 0.3, 2.0)
        s['hR'] = 3.92 * sstep(t, B(9) + 0.3, 3.6)
    # energy bars: hook fills them (Eco about 30 % lower); beat 11 (index 10) replays them
    if t < B(10):
        s['eL'] = 1.0 * sstep(t, 0.3, 2.2)
        s['eR'] = 0.70 * sstep(t, 0.3, 3.9)
    else:
        s['eL'] = 1.0 * sstep(t, B(10) + 0.2, 1.4)
        s['eR'] = 0.70 * sstep(t, B(10) + 0.2, 2.2)
    # water temperature (°C): tap water, then Intensive to 70 (beat 3), Eco to 50 (beat 4)
    s['TL'] = 15 + 55 * sstep(t, B(2) + 0.2, 2.4)
    s['TR'] = 15 + 35 * sstep(t, B(3) + 0.2, 2.4)
    # heater glow
    g = sstep(t, B(1) + 0.4, 0.6)
    s['gL'] = max(g, sstep(t, B(2) + 0.1, 0.4)) * (1 if t < B(3) + 2.8 else 0.45)
    s['gR'] = g * 0.6 + 0.4 * win(t, B(4) + 0.1, B(5), 0.3)
    s['heatarrows'] = win(t, B(1) + 0.4, B(2), 0.3) + win(t, B(4) + 0.3, B(5), 0.3)
    # stains on the Eco plates: appear in beat 6 (index 5), dissolve during the soak (index 8)
    s['stain'] = sstep(t, B(5) + 0.3, 0.5) * (1 - 0.92 * sstep(t, B(8) + 0.4, 5.0)) if t < B(9) else 0.0
    # enzymes released from the dispenser (index 6) and busy until the end of the soak
    s['lid'] = sstep(t, B(6) + 0.8, 0.4) if t < B(9) else 0.0
    s['enz'] = sstep(t, B(6) + 1.0, 1.5) * (1 - sstep(t, B(9) - 0.4, 0.4))
    return s

CAMKEYS = [(0, 540, 880, 1.0),
           (B(4) + 0.1, RX, 1050, 1.6),        # the Eco heater
           (B(5) + 0.1, RX, 900, 1.7),         # plates
           (B(9) + 0.1, 540, 880, 1.0),        # both machines again
           (B(10) + 0.1, 540, 905, 1.03),
           (B(11) + 0.1, 540, 880, 1.0)]

# ---------------------------------------------------------------- pieces
def temp_col(T):
    k = clamp((T - 15) / 55)                            # blue (tap) -> orange (50 °C) -> red (70 °C)
    if k < 0.64: return lerpc(WATER, ORANGE, k / 0.64)
    return lerpc(ORANGE, HOTW, (k - 0.64) / 0.36)

def clock(ctx, cx, h, a=1.0, done=False):
    x, y, r = cx - 50, 420, 56
    ctx.arc(x, y, r, 0, 6.2832); fill_stroke(ctx, PAPER, lw=5, alpha=a)
    frac = clamp(h / 4.0)
    if frac > 0.002:
        ctx.move_to(x, y); ctx.arc(x, y, r - 7, -math.pi / 2, -math.pi / 2 + frac * 2 * math.pi); ctx.close_path()
        setc(ctx, MUSTARD if cx == RX else ORANGE, 0.55 * a); ctx.fill()
    for k in range(4):                                  # one tick per hour
        an = -math.pi / 2 + k * math.pi / 2
        ctx.move_to(x + (r - 4) * math.cos(an), y + (r - 4) * math.sin(an))
        ctx.line_to(x + (r - 16) * math.cos(an), y + (r - 16) * math.sin(an))
    setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
    an = -math.pi / 2 + frac * 2 * math.pi              # clockwise on screen
    ctx.move_to(x, y); ctx.line_to(x + (r - 12) * math.cos(an), y + (r - 12) * math.sin(an))
    setc(ctx, INK, a); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.arc(x, y, 6, 0, 6.2832); setc(ctx, INK, a); ctx.fill()
    hh = int(h); mm = int(round((h - hh) * 60)) // 5 * 5
    if mm == 60: hh += 1; mm = 0
    text_c(ctx, f"{hh}:{mm:02d}", cx + 95, 437, 48, INK, True, 1, a, fontname=CAPTION_FONT)

def cabinet(ctx, cx, name):
    rrect(ctx, cx - 200, 520, 400, 820, 20); fill_stroke(ctx, PAPER, lw=6)
    rrect(ctx, cx - 200, 520, 400, 60, 18); fill_stroke(ctx, FILL3, lw=4)
    text_c(ctx, name, cx, 562, 30, INK, True, 3)
    ctx.rectangle(cx - 192, TUB_Y1 + 10, 384, 1332 - TUB_Y1 - 10); setc(ctx, WALL2); ctx.fill()
    for x in (cx - 170, cx + 130):
        ctx.rectangle(x, 1340, 40, 26); fill_stroke(ctx, FILL3, lw=3)

def plate(ctx, x, y, stain, seed):
    ctx.arc(x, y, 60, 0, 6.2832); fill_stroke(ctx, WHITE, lw=4)
    ctx.arc(x, y, 40, 0, 6.2832); setc(ctx, STEEL, 0.6); ctx.set_line_width(2); ctx.stroke()
    if stain > 0.02:
        rnd = random.Random(seed)
        for i in range(5):
            sx = x + rnd.uniform(-30, 30); sy = y + rnd.uniform(-30, 30)
            rr = rnd.uniform(8, 15) * (0.4 + 0.6 * stain)
            col = EGG if i % 2 == 0 else GREASE
            ctx.save(); ctx.translate(sx, sy); ctx.scale(1.3, 0.85); ctx.arc(0, 0, rr, 0, 6.2832); ctx.restore()
            setc(ctx, col, stain); ctx.fill_preserve(); setc(ctx, EGG_D, 0.8 * stain); ctx.set_line_width(2); ctx.stroke()

def tub(ctx, t, cx, T, stain, running):
    rrect(ctx, cx - 170, TUB_Y0, 340, TUB_Y1 - TUB_Y0, 16); fill_stroke(ctx, hexc('#e9ecee'), lw=5)
    # rack
    ctx.move_to(cx - 150, 975); ctx.line_to(cx + 150, 975); setc(ctx, STEEL_D); ctx.set_line_width(5); ctx.stroke()
    for i in range(7):
        x = cx - 135 + i * 45
        ctx.move_to(x, 975); ctx.line_to(x, 935); ctx.set_line_width(3); ctx.stroke()
    plate(ctx, cx - 55, 900, stain, 3)
    plate(ctx, cx + 70, 900, stain, 8)
    # sump water
    ctx.rectangle(cx - 165, 1118, 330, 38); setc(ctx, temp_col(T), 0.75); ctx.fill()
    # spray arm (spins: seen edge-on its length pulses) + jets up to the plates
    ang = t * 7 * running
    L = 140 * (0.35 + 0.65 * abs(math.cos(ang)))
    if running > 0.05:
        for k in range(5):
            jx = cx + (k - 2) * L / 2.2
            u = (t * 2.2 + k * 0.37) % 1
            ctx.set_dash([10, 12], -u * 44)
            ctx.move_to(jx, ARM_Y - 10); ctx.line_to(jx + (k - 2) * 6, 975)
            setc(ctx, temp_col(T), 0.75 * running); ctx.set_line_width(4); ctx.stroke()
        ctx.set_dash([])
    rrect(ctx, cx - L, ARM_Y - 9, 2 * L, 18, 9); fill_stroke(ctx, STEEL, lw=3)
    ctx.move_to(cx, ARM_Y + 9); ctx.line_to(cx, 1118); setc(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    ctx.arc(cx, ARM_Y, 12, 0, 6.2832); fill_stroke(ctx, STEEL_D, lw=3)
    # thermometer on the left wall
    thermometer(ctx, cx - 150, 1095, clamp((T - 10) / 65), 1.0, temp_col(T), h=165)

def heater(ctx, t, cx, glow, arrows):
    pts = []
    for i in range(15):
        x = cx - 140 + i * 20
        pts.append((x, HEAT_Y + (-14 if i % 2 else 14)))
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if glow > 0.02:
        setc(ctx, ORANGE, 0.35 * glow); ctx.set_line_width(22); ctx.stroke_preserve()
    setc(ctx, INK); ctx.set_line_width(11); ctx.stroke_preserve()
    setc(ctx, lerpc(STEEL_D, RED, glow)); ctx.set_line_width(6); ctx.stroke()
    if arrows > 0.03 and glow > 0.05:
        for k in range(3):
            x = cx - 90 + k * 90
            wavy_arrow(ctx, x, HEAT_Y - 22, x, 1125, t, ORANGE, arrows * glow, amp=6, wl=26, lw=5, head=11)

def energy_bar(ctx, cx, e, a=1.0):
    text_c(ctx, "ENERGY", cx - 140, 1295, 20, INK2, True, 1, a)
    rrect(ctx, cx - 85, 1266, 255, 36, 10); fill_stroke(ctx, PAPER, lw=4, alpha=a)
    if e > 0.01:
        rrect(ctx, cx - 80, 1271, 245 * e, 26, 7); setc(ctx, RED if cx == LX else MUSTARD, a); ctx.fill()

def dispenser(ctx, t, cx, lid):
    x0, y0 = cx + 140, 690
    rrect(ctx, x0, y0, 26, 70, 4); fill_stroke(ctx, FILL2, lw=3)
    rrect(ctx, x0 + 5, y0 + 15, 16, 38, 3); setc(ctx, ENZ, 0.9); ctx.fill()     # the tablet
    # lid hinged at its BOTTOM-left corner, swings open to the LEFT (into the tub)
    ctx.save(); ctx.translate(x0, y0 + 70); ctx.rotate(-lid * 1.2)
    ctx.rectangle(-6, -70, 8, 70); fill_stroke(ctx, FILL3, lw=3); ctx.restore()

ENZ_PTS = []
_rnd = random.Random(5)
for i in range(16):
    ENZ_PTS.append((_rnd.uniform(-150, 140), _rnd.uniform(640, 1100), _rnd.uniform(0, 6.28), _rnd.random()))

def enzyme(ctx, x, y, r, mouth, a, col=ENZ, edge=ENZ_D, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    m = 0.25 + 0.45 * mouth
    ctx.move_to(0, 0); ctx.arc(0, 0, r, m, 6.2832 - m); ctx.close_path()
    setc(ctx, col, a); ctx.fill_preserve(); setc(ctx, edge, a); ctx.set_line_width(2.5); ctx.stroke()
    ctx.arc(-r * 0.15, -r * 0.5, r * 0.14, 0, 6.2832); setc(ctx, INK, a); ctx.fill()
    ctx.restore()

def enzymes_in_tub(ctx, t, cx, a):
    if a <= 0.02: return
    for (dx, y, ph, k) in ENZ_PTS:
        x = cx + dx + 12 * math.sin(t * 1.3 + ph)
        yy = y + 10 * math.cos(t * 1.1 + ph)
        # start at the dispenser and drift out to their spot
        u = clamp(a * 1.2 - k * 0.2)
        x = lerp(cx + 150, x, u); yy = lerp(725, yy, u)
        enzyme(ctx, x, yy, 11, 0.5 + 0.5 * math.sin(t * 9 + ph), a * clamp(u * 3), rot=ph)

def machines(ctx, t, s):
    for cx, name, T, glow, h, e in ((LX, "INTENSIVE", s['TL'], s['gL'], s['hL'], s['eL']),
                                    (RX, "ECO", s['TR'], s['gR'], s['hR'], s['eR'])):
        cabinet(ctx, cx, name)
        running = 1.0
        if cx == LX and t < B(9) and h >= 2.49 and t < B(1):
            running = 0.0                               # Intensive is done in the hook while Eco keeps going
        tub(ctx, t, cx, T, s['stain'] if cx == RX else 0.0, running)
        if cx == RX:
            dispenser(ctx, t, cx, s['lid'])
            enzymes_in_tub(ctx, t, cx, s['enz'])
        heater(ctx, t, cx, glow, s['heatarrows'])
        energy_bar(ctx, cx, e)
        clock(ctx, cx, h)

def labels(ctx, t, s):
    a = win(t, 0.3, B(1), 0.3)
    if a > 0:
        tag(ctx, "SLOWEST", RX, 335, MUSTARD, a * sstep(t, 1.3, 0.3), 24)
        tag(ctx, "CHEAPEST", RX + 40, 1385, TEAL, a * sstep(t, 3.0, 0.3), 26)
        tag(ctx, "DONE", LX - 50, 335, INK2, a * sstep(t, 2.6, 0.3), 22)
    a = bw(t, 1)
    if a > 0:
        tag(ctx, "HEATING = THE COST", 540, 1385, RED, a, 26)
    a = bw(t, 2)
    if a > 0:
        tag(ctx, "70 °C · 158 °F", LX, 1385, RED, a * sstep(t, B(2) + 1.0, 0.3), 26)
    a = win(t, B(3) + 0.1, B(4) + 0.2, 0.35)
    if a > 0:
        tag(ctx, "50 °C · 122 °F", RX, 1385, ORANGE, a * sstep(t, B(3) + 1.0, 0.3), 26)
    a = bw(t, 4)
    if a > 0:
        highlight(ctx, RX, HEAT_Y, 175, 45, RED, a, t)
        tag(ctx, "1 · HEATING ELEMENT", RX, 1270, RED, a, 20)
    a = bw(t, 5)
    if a > 0:
        tag(ctx, "DRIED EGG + GREASE", RX + 5, 805, EGG_D, a * sstep(t, B(5) + 0.6, 0.3), 18)
    a = bw(t, 6)
    if a > 0:
        highlight(ctx, RX + 153, 725, 34, 55, ENZ, a, t)
        tag(ctx, "2 · ENZYMES", RX + 20, 650, ENZ_D, a * sstep(t, B(6) + 1.0, 0.3), 20)
    a = bw(t, 8)
    if a > 0:
        tag(ctx, "3 · LONG SOAK", RX, 650, TEAL, a, 20)
    a = bw(t, 9)
    if a > 0:
        tag(ctx, "≈ 2–3 H", LX, 335, INK2, a * sstep(t, B(9) + 2.2, 0.3), 24)
        tag(ctx, "≈ 4 H", RX, 335, MUSTARD, a * sstep(t, B(9) + 3.8, 0.3), 24)
    a = bw(t, 10)
    if a > 0:
        tag(ctx, "≈ −30 % PER YEAR", RX + 20, 1385, TEAL, a * sstep(t, B(10) + 2.2, 0.3), 24)
    a = win(t, B(11) + 0.2, B(12) + 3, 0.3)
    if a > 0:
        tag(ctx, "LESS HEAT · MORE TIME", 540, 1385, RED, a, 28)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    fx, fy, z = cam_track(CAMKEYS, t, move=0.8)
    ctx.save()
    ctx.rectangle(0, 178, 1080, 1322); ctx.clip()
    ctx.translate(540, 930); ctx.scale(z, z); ctx.translate(-fx, -fy)
    machines(ctx, t, s)
    labels(ctx, t, s)
    ctx.restore()

SFX = [(0.3, 'pop'), (1.3, 'pop'), (2.6, 'click'), (3.0, 'pop'), (B(1) + 0.4, 'click'), (B(1) + 0.3, 'pop'),
       (B(2) + 1.0, 'pop'), (B(4) + 0.3, 'pop'), (B(5) + 0.6, 'pop'), (B(6) + 0.8, 'click'),
       (B(8) + 0.3, 'pop'), (B(9) + 2.2, 'pop'), (B(9) + 3.8, 'pop'), (B(10) + 2.2, 'pop'), (B(11) + 0.2, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_heat(ctx, t, lt, a):
    card_frame(ctx, "HEATING THE WATER", a, "EVERY DEGREE COSTS ELECTRICITY", RED)
    rows = [("INTENSIVE", 11, RED, 330, "70 °C"), ("ECO", 7, MUSTARD, 450, "50 °C")]
    for name, n, col, y, lab in rows:
        text_c(ctx, name, 220, y + 12, 28, INK, True, 1, a)
        text_c(ctx, "TAP", 345, y - 34, 18, WATER_D, True, 1, a)
        for k in range(n):
            ka = sstep(lt, 0.3 + k * 0.17, 0.15)
            if ka <= 0: continue
            x = 330 + k * 50
            rrect(ctx, x, y - 22, 44, 44, 6); setc(ctx, lerpc(WATER, col, (k + 1) / n), a * ka); ctx.fill_preserve()
            setc(ctx, INK, a * ka); ctx.set_line_width(3); ctx.stroke()
        end = sstep(lt, 0.3 + n * 0.17, 0.25)
        text_c(ctx, lab, 330 + n * 50 + 60, y + 12, 30, col, True, 1, a * end)
    # the 4 blocks Eco never pays for
    sk = sstep(lt, 2.4, 0.4)
    for k in range(7, 11):
        x = 330 + k * 50
        ctx.set_dash([7, 6]); rrect(ctx, x, 450 - 22, 44, 44, 6)
        setc(ctx, INK2, a * sk); ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])
    text_c(ctx, "SKIPPED", 330 + 9 * 50 + 22, 512, 20, INK2, True, 1, a * sk)

def card_enzyme(ctx, t, lt, a):
    card_frame(ctx, "ENZYMES, ZOOMED IN", a, "THEY CUT FOOD INTO BITS THAT RINSE AWAY", ENZ_D)
    # LEFT: protein chain (egg) cut by protease, travelling LEFT -> RIGHT along the chain
    def chain(x0, y, n, col, edge, shape, cutter_t, enz_col, label, sub):
        cut = clamp(cutter_t)
        ex = x0 + cut * (n - 1) * 38
        for k in range(n):
            x = x0 + k * 38
            gap = 10 * sstep(ex - x, 8, 30) if k % 2 == 0 else 0      # cut links drift apart
            if k < n - 1 and ex < x + 19:
                ctx.move_to(x, y); ctx.line_to(x + 38, y); setc(ctx, edge, a); ctx.set_line_width(4); ctx.stroke()
            yy = y + (gap if k % 2 else -gap)
            if shape == 'ball':
                ctx.arc(x, yy, 14, 0, 6.2832)
            else:
                for j in range(6):
                    an = j * math.pi / 3
                    (ctx.move_to if j == 0 else ctx.line_to)(x + 15 * math.cos(an), yy + 15 * math.sin(an))
                ctx.close_path()
            setc(ctx, col, a); ctx.fill_preserve(); setc(ctx, edge, a); ctx.set_line_width(3); ctx.stroke()
        enzyme(ctx, ex, y - 34, 22, 0.5 + 0.5 * math.sin(lt * 10), a, col=enz_col, edge=INK, rot=math.pi / 2)
        text_c(ctx, label, x0 + (n - 1) * 19, y + 70, 26, INK, True, 1, a)
        text_c(ctx, sub, x0 + (n - 1) * 19, y + 100, 20, INK2, True, 1, a)
    chain(140, 380, 9, EGG, EGG_D, 'ball', (lt - 0.4) / 3.2, ENZ, "PROTEASE", "EGG · PROTEINS")
    chain(600, 380, 9, STARCH, STARCH_D, 'hex', (lt - 0.9) / 3.2, TEAL_L, "AMYLASE", "STARCH · PASTA")

CARDS = {'heat': card_heat, 'enzyme': card_enzyme}
