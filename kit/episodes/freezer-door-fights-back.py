"""Cogwise episode: Close your freezer, then try to reopen it. It fights back.
One idea: right after closing, the door is held shut by the KITCHEN air pressing on it. Warm room air got in while
the door was open; the seal traps it; the freezer chills it and cold air shrinks, so the pressure inside drops below
the pressure outside. The difference, on the whole door, is a real force. Air seeps back past the gasket (or through
a pressure-equalisation valve on some models) and after seconds to a minute the door opens normally again.
Sources: GE Appliances support (warm air -> vacuum, hard to open ~10-15 s), Whirlpool product help (warm air mixing
with cold creates a vacuum, equalises in < 1 min), Electrolux UK support (air 'shrinks' as it gets colder; slamming
pushes air out, can take several minutes; wait ~1 min), Sub-Zero (30-60 s), Electrolux 261 GT freezer manual
("the role of the pressure equalisation valve": air flows in through an outlet in the back wall), DESY school lab
(cooled air -> inside pressure lower than outside).
Arithmetic (not a sourced claim, our own calculation): 0.1 % of 101.3 kPa = ~100 Pa; x 0.5 m2 door = ~50 N
= weight of ~5 kg (11 lb).

VIEW (screen coordinates, y grows DOWN): one upright freezer in SIDE cut-away, front facing RIGHT.
  cabinet   outer x 250..770, y 360..1440; insulated walls 40 px; cavity x 290..730, y 400..1400.
  back wall x 250..290 (LEFT). Equalisation valve in the back wall at y 1250.
  front     opening plane x = 770 (RIGHT side of the cabinet).
  door      closed: x 770..838, y 356..1444; gasket = two soft blobs where the door meets the cabinet
            (top y ~382 and bottom y ~1418, x 770..784). Handle on the OUTER face x 846..872, y 760..900.
            Opening = the door swings toward the viewer around its vertical hinge; seen from the side its
            projection grows to the RIGHT (width = d*cos + W*sin), hinge edge stays at x 770.
  kitchen   air outside (right of the door, x 860..1060): warm dots.
  pressure  OUTSIDE arrows point LEFT onto the outer door face (push the door shut);
            INSIDE arrows point RIGHT onto the inner door face (push it open). Inside shorter = lower pressure.
            Net = door held shut. Pull on the handle = red arrow pointing RIGHT.
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="freezer-door-fights-back",
    title="Close your freezer, then try to reopen it. It fights back 🧊 #Shorts",
    description=("Right after you close it, your freezer door is held shut by the air in your kitchen.\n\n"
                 "#Shorts #howthingswork #freezer #appliances #cogwise"),
    hashtags=["Shorts", "howthingswork", "freezer", "appliances", "cogwise"],
    sources=[
        "https://products.geappliances.com/appliance/gea-support-search-content?contentId=18946",
        "https://producthelp.whirlpool.com/Refrigeration/Freezers/Upright_Freezer/Door_Concerns/Door_Hard_to_Open_-_Freezer",
        "https://support.electrolux.co.uk/support-articles/article/my-freezers-door-is-difficult-to-open",
        "https://www.subzero-wolf.com/assistance/answers/sub-zero/common/sub-zero-door-difficult-to-open",
        "https://auto.manualsonline.com/manuals/mfg/electrolux/261_gt.html?p=11",
        "https://www.desy.de/school/school_lab/zeuthen_site/vacuum_lab/vacuum_information/applications/the_freezer/index_eng.html",
    ],
)

BEATS = [
    dict(dur=5.0, title="IT FIGHTS BACK", caption="Close your freezer, then try to open it again. It fights back."),
    dict(dur=5.6, title="THE SECRET", caption="The secret: it's not suction inside. It's the kitchen air pushing the door shut."),
    dict(dur=4.8, title="1 · WARM AIR IN", caption="Every time you open the door, warm kitchen air pours in."),
    dict(dur=5.6, title="2 · THE SEAL", caption="Close it, and the rubber seal locks that warm air in the cold box."),
    dict(dur=5.2, title="3 · AIR SHRINKS", caption="The freezer chills it fast, and cold air shrinks. Its pressure drops."),
    dict(dur=5.4, title=None, caption="Now the air outside pushes harder on the door than the air inside.", card='push'),
    dict(dur=7.2, title="5 KG · 11 LB", caption="Just a tenth of a percent less pressure, on a whole door, is about five kilos. Eleven pounds."),
    dict(dur=5.4, title="SLAM IT? WORSE", caption="Slam it, and you push even more air out. The grip gets stronger."),
    dict(dur=6.0, title="THE LEAK", caption="Wait. Within a minute, air seeps back past the seal and the pressures even out."),
    dict(dur=6.2, title=None, caption="Some freezers even have a tiny valve that lets the air back in.", card='valve'),
    dict(dur=5.8, title="COLD AIR SHRINKS", caption="Warm air in, cold air shrinks, seal holds. The kitchen's air keeps it shut."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def sstep(t, t0, d=0.3):
    return ease(clamp((t - t0) / d))

CX0, CX1, CY0, CY1 = 250, 770, 360, 1440        # cabinet outer
IX0, IX1, IY0, IY1 = 290, 730, 400, 1400         # cavity
DX0, DX1 = 770, 838                              # door (closed)
HY0, HY1 = 760, 900                              # handle
VALVE_Y = 1250
WARM = hexc('#f2902b'); COOLC = hexc('#1f8a8a')
FOAM = hexc('#efe4cd'); LINER = hexc('#eef3f3')
GASKET = hexc('#5a5560')

# ---------------------------------------------------------------- timeline
def state(t):
    s = {}
    # door opening 0..1 (1 = wide open, ~70 deg)
    op = 0.0
    if B(2) <= t < B(3) + 0.6:
        op = sstep(t, B(2) + 0.2, 0.7) * (1 - sstep(t, B(3) + 0.15, 0.35))
    if B(7) <= t < B(8):                           # slam: opens a little, then bangs shut
        op = 0.3 * sstep(t, B(7) + 0.3, 0.4) * (1 - sstep(t, B(7) + 1.15, 0.12))
    if t < B(1):                                   # hook: tugged, the door barely moves
        op = 0.015 * max(0.0, math.sin(t * 9)) * win(t, 0.8, B(1), 0.2)
    s['op'] = op
    # inside air temperature: 1 = warm kitchen air, 0 = freezer cold
    if t < B(2): ti = 0.0
    elif t < B(4): ti = sstep(t, B(2) + 0.4, 1.0)
    elif t < B(5): ti = 1 - sstep(t, B(4) + 0.5, 3.0)
    else: ti = 0.0
    s['ti'] = ti
    # inside pressure relative to outside: 1 = equal, 0 = lower (held shut), <0 = even lower (after a slam)
    if t < B(2): p = 0.0
    elif t < B(4): p = 1.0
    elif t < B(5): p = ti
    elif t < B(7): p = 0.0
    elif t < B(8): p = -0.35 * sstep(t, B(7) + 1.15, 0.3)
    elif t < B(10): p = -0.35 + 1.35 * sstep(t, B(8) + 0.9, 3.2)
    else: p = 0.0
    s['p'] = p
    # pressure arrows visible?
    s['arrows'] = max(win(t, 0.4, B(2) + 0.1, 0.3), win(t, B(4) + 1.8, B(10) + 0.1, 0.4),
                      win(t, B(10) + 0.3, B(11), 0.3))
    s['pull'] = max(win(t, 0.5, B(1) - 0.2, 0.25), win(t, B(10) + 1.0, B(11), 0.3))
    s['seep'] = win(t, B(8) + 0.6, B(9) + 0.2, 0.4)
    s['valve'] = win(t, B(9) + 0.2, B(10), 0.3)
    s['inflow'] = win(t, B(2) + 0.5, B(3) + 0.3, 0.3)
    s['puff'] = win(t, B(7) + 0.75, B(7) + 1.7, 0.2)
    return s

CAMKEYS = [(0, 700, 820, 1.25),
           (B(1) + 0.1, 560, 960, 0.92),
           (B(2) + 0.1, 640, 960, 0.95),
           (B(4) + 0.1, 560, 960, 0.92),
           (B(6) + 0.1, 620, 960, 1.0),
           (B(7) + 0.1, 600, 960, 0.95),
           (B(8) + 0.1, 680, 960, 1.04),
           (B(10) + 0.1, 560, 960, 0.92)]

# ---------------------------------------------------------------- pieces
def air_col(ti):
    return lerpc(COOLC, WARM, clamp(ti))

def cabinet(ctx, s):
    # outer shell with insulation (foam) walls, open at the FRONT (right)
    ctx.rectangle(CX0, CY0, CX1 - CX0, CY1 - CY0); fill_stroke(ctx, FOAM, lw=6)
    ctx.rectangle(IX0, IY0, IX1 - IX0 + 40, IY1 - IY0); fill_stroke(ctx, LINER, lw=4)
    # foam hatching on back wall, top, bottom
    setc(ctx, INK2, 0.25); ctx.set_line_width(2)
    for y in range(CY0 + 20, CY1 - 10, 34):
        ctx.move_to(CX0 + 6, y); ctx.line_to(IX0 - 6, y + 18)
    for x in range(CX0 + 30, CX1 - 10, 40):
        ctx.move_to(x, CY0 + 6); ctx.line_to(x + 16, IY0 - 6)
        ctx.move_to(x, IY1 + 6); ctx.line_to(x + 16, CY1 - 6)
    ctx.stroke()
    # shelves / drawers with frozen food
    for k, y in enumerate((700, 1000, 1300)):
        rrect(ctx, IX0 + 20, y - 150, 390, 150, 10); setc(ctx, WHITE, 0.55); ctx.fill_preserve()
        setc(ctx, INK2); ctx.set_line_width(3); ctx.stroke()
        for j in range(3):
            bx = IX0 + 50 + j * 120 + (k * 17) % 30
            rrect(ctx, bx, y - 70 - (j % 2) * 30, 90, 70 + (j % 2) * 30, 8)
            fill_stroke(ctx, (FILL3, hexc('#cfe6e3'), hexc('#f3d9b8'))[(j + k) % 3], lw=3)
    # feet + compressor bay
    for x in (280, 720):
        ctx.rectangle(x - 20, CY1, 40, 26); fill_stroke(ctx, FILL3, lw=3)
    # pressure-equalisation valve in the back wall (small disc + flap)
    ctx.rectangle(CX0, VALVE_Y - 14, IX0 - CX0, 28); fill_stroke(ctx, FILL3, lw=3)
    flap = 0.6 * s['valve']
    ctx.save(); ctx.translate(IX0, VALVE_Y - 16); ctx.rotate(-flap)   # swings INTO the cavity (right)
    ctx.rectangle(0, 0, 8, 32); fill_stroke(ctx, GASKET, lw=2); ctx.restore()

AIR_IN = []
_r = random.Random(5)
for _i in range(46):
    AIR_IN.append((_r.uniform(IX0 + 20, IX1 + 20), _r.uniform(IY0 + 20, IY1 - 20), _r.uniform(0, 6.28), _r.uniform(0.7, 1.3)))
AIR_OUT = []
for _i in range(26):
    AIR_OUT.append((_r.uniform(880, 1050), _r.uniform(CY0, CY1), _r.uniform(0, 6.28), _r.uniform(0.7, 1.3)))

def air(ctx, t, s):
    c = air_col(s['ti']); speed = 0.6 + 2.2 * clamp(s['ti'])
    amp = 10 + 22 * clamp(s['ti'])
    for x, y, ph, k in AIR_IN:
        xx = x + amp * math.sin(t * speed * k + ph); yy = y + amp * math.cos(t * speed * 0.8 * k + ph * 1.7)
        ctx.arc(min(xx, IX1 + 30), yy, 7, 0, 6.2832); setc(ctx, c, 0.75); ctx.fill()
    for x, y, ph, k in AIR_OUT:
        xx = x + 18 * math.sin(t * 2.4 * k + ph); yy = y + 18 * math.cos(t * 2.0 * k + ph)
        ctx.arc(xx, yy, 7, 0, 6.2832); setc(ctx, WARM, 0.55); ctx.fill()

def door(ctx, t, s):
    op = s['op']; th = op * math.radians(70)
    d = DX1 - DX0; W = 300
    w = d * math.cos(th) + W * math.sin(th)
    a = 1.0 - 0.45 * clamp(op * 3)          # swung toward the viewer: drawn lighter so the opening stays visible
    ctx.rectangle(DX0, CY0 - 4, w, CY1 - CY0 + 8)
    setc(ctx, PAPER, a); ctx.fill_preserve(); setc(ctx, INK, max(a, 0.6)); ctx.set_line_width(6); ctx.stroke()
    if op < 0.03:
        # door section: liner + foam
        ctx.rectangle(DX0 + 8, IY0 - 10, 22, IY1 - IY0 + 20); setc(ctx, FOAM, 1); ctx.fill()
        setc(ctx, INK2, 0.25); ctx.set_line_width(2)
        for y in range(IY0, IY1, 40):
            ctx.move_to(DX0 + 10, y); ctx.line_to(DX0 + 28, y + 16)
        ctx.stroke()
        # gasket blobs (where door meets the cabinet face)
        for gy in (CY0 + 22, CY1 - 22):
            rrect(ctx, DX0 - 2, gy - 16, 18, 32, 8); fill_stroke(ctx, GASKET, lw=3)
        # handle on the OUTER face
        dx = s.get('tug', 0.0)
        rrect(ctx, DX1 + 8 + dx, HY0, 26, HY1 - HY0, 10); fill_stroke(ctx, FILL3, lw=4)
        ctx.rectangle(DX1, HY0 + 10, 10 + dx, 16); ctx.rectangle(DX1, HY1 - 26, 10 + dx, 16); fill_stroke(ctx, FILL3, lw=3)
    else:
        # face lines suggest the panel turning toward us
        setc(ctx, INK2, 0.5 * a); ctx.set_line_width(3)
        for f in (0.35, 0.7):
            x = DX0 + w * f
            ctx.move_to(x, CY0 + 40); ctx.line_to(x, CY1 - 40)
        ctx.stroke()
        rrect(ctx, DX0 + w - 40, HY0, 26, HY1 - HY0, 10); fill_stroke(ctx, FILL3, lw=4, alpha=a)

def pressure_arrows(ctx, t, s):
    a = s['arrows']
    if a <= 0.02 or s['op'] > 0.03: return
    p = s['p']
    Lout = 110
    Lin = Lout * clamp(0.35 + 0.65 * p, 0.12, 1.0)
    for y in (500, 650, 1050, 1200, 1340):
        straight_arrow(ctx, 990, y, 852, y, RED, a, lw=7, head=14)            # outside pushes LEFT
        straight_arrow(ctx, 752 - Lin, y + 30, 752, y + 30, TEAL, a, lw=6, head=12)  # inside pushes RIGHT

def flows(ctx, t, s):
    # warm air pouring IN through the open front (right -> left)
    a = s['inflow']
    if a > 0.02:
        for y in (560, 820, 1080, 1300):
            wavy_arrow(ctx, 1010, y, 640, y, t, WARM, a, amp=10, wl=44, lw=7, head=16)
    # slam: air pushed OUT (left -> right) through the closing gap
    a = s['puff']
    if a > 0.02:
        for y in (700, 1000, 1250):
            wavy_arrow(ctx, 720, y, 1020, y, t, TEAL, a, amp=8, wl=40, lw=6, head=14)
    # leak: thin streams of kitchen air sneaking past the gasket (outside -> in)
    a = s['seep']
    if a > 0.02:
        for gy in (CY0 + 22, CY1 - 22):
            wavy_arrow(ctx, 900, gy, 700, gy + (40 if gy < 900 else -40), t, WARM, a, amp=5, wl=24, lw=4, head=10)
    a = s['valve']
    if a > 0.02:
        wavy_arrow(ctx, 120, VALVE_Y, 360, VALVE_Y, t, WARM, a, amp=6, wl=26, lw=5, head=12)

def scene(ctx, t, s):
    cabinet(ctx, s)
    air(ctx, t, s)
    door(ctx, t, s)
    flows(ctx, t, s)
    pressure_arrows(ctx, t, s)

def labels(ctx, t, s):
    a = s['pull']
    if a > 0:
        straight_arrow(ctx, 880, 830, 1010 + 8 * math.sin(t * 9), 830, RED, a, lw=10, head=20)
        tag(ctx, "PULL", 960, 760, RED, a, 26)
    a = win(t, 0.6, B(2), 0.3)
    if a > 0:
        tag(ctx, "AIR PUSHES IT SHUT", 760, 300, RED, a * sstep(t, 1.0, 0.3), 26)
    a = bw(t, 1)
    if a > 0:
        tag(ctx, "KITCHEN AIR", 960, 1480, RED, a, 24)
        tag(ctx, "NOT SUCTION", 510, 1480, TEAL, a * sstep(t, B(1) + 1.2, 0.3), 24)
    a = bw(t, 2)
    if a > 0:
        tag(ctx, "1 · WARM AIR IN", 640, 300, WARM, a * sstep(t, B(2) + 0.6, 0.3), 26)
    a = bw(t, 3)
    if a > 0:
        highlight(ctx, DX0 + 6, CY0 + 22, 40, 34, TEAL, a * sstep(t, B(3) + 0.6, 0.3), t)
        highlight(ctx, DX0 + 6, CY1 - 22, 40, 34, TEAL, a * sstep(t, B(3) + 0.6, 0.3), t)
        tag(ctx, "2 · RUBBER SEAL", 640, 300, TEAL, a * sstep(t, B(3) + 0.6, 0.3), 26)
        tag(ctx, "WARM AIR TRAPPED", 510, 1480, WARM, a * sstep(t, B(3) + 1.6, 0.3), 24)
    a = bw(t, 4)
    if a > 0:
        tag(ctx, "3 · COLD AIR SHRINKS", 640, 300, TEAL, a, 26)
        tag(ctx, "20 °C → -18 °C · 68 °F → 0 °F", 540, 1480, TEAL, a * sstep(t, B(4) + 0.6, 0.3), 22)
        thermometer(ctx, 680, 1150, 1 - 0.85 * (1 - s['ti']), a, lerpc(COOLC, RED, s['ti']), h=200)
    a = bw(t, 6)
    if a > 0:
        tag(ctx, "-0.1 % PRESSURE × 0.5 m² DOOR", 600, 300, RED, a, 22)
        k = sstep(t, B(6) + 1.6, 0.4)
        rrect(ctx, 920, 980, 120, 110, 14); fill_stroke(ctx, INK2, lw=4, alpha=a * k)
        ctx.arc(980, 980, 26, math.pi, 2 * math.pi); setc(ctx, INK, a * k); ctx.set_line_width(8); ctx.stroke()
        text_c(ctx, "5 kg", 980, 1030, 30, WHITE, True, 1, a * k)
        text_c(ctx, "11 lb", 980, 1068, 22, WHITE, True, 1, a * k)
        tag(ctx, "≈ 50 N HOLDING IT SHUT", 600, 1480, RED, a * sstep(t, B(6) + 2.6, 0.3), 22)
    a = bw(t, 7)
    if a > 0:
        tag(ctx, "SLAM = MORE AIR OUT", 640, 300, TEAL, a * sstep(t, B(7) + 1.2, 0.3), 26)
    a = bw(t, 8)
    if a > 0:
        highlight(ctx, DX0 + 6, CY0 + 22, 46, 38, WARM, a, t)
        highlight(ctx, DX0 + 6, CY1 - 22, 46, 38, WARM, a, t)
        tag(ctx, "AIR SEEPS BACK IN", 640, 300, WARM, a, 26)
        tag(ctx, "SECONDS TO A MINUTE", 540, 1480, INK, a * sstep(t, B(8) + 1.0, 0.3), 22)
    a = bw(t, 9)
    if a > 0:
        highlight(ctx, CX0 + 20, VALVE_Y, 60, 46, WARM, a, t)
    a = win(t, B(10) + 0.2, B(11), 0.3)
    if a > 0:
        tag(ctx, "COLD AIR SHRINKS = DOOR HELD SHUT", 540, 300, RED, a, 22)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    s['tug'] = 4 * max(0.0, math.sin(t * 9)) * s['pull'] if s['op'] < 0.03 else 0.0
    fx, fy, z = cam_track(CAMKEYS, t, move=0.8)
    if t < B(1): z *= 1.0 + 0.06 * ease(clamp(t / B(1)))
    ctx.save()
    ctx.rectangle(0, 178, 1080, 1322); ctx.clip()
    ctx.translate(540, 930); ctx.scale(z, z); ctx.translate(-fx, -fy)
    scene(ctx, t, s)
    labels(ctx, t, s)
    ctx.restore()

SFX = [(0.5, 'pop'), (1.0, 'pop'), (B(1) + 1.2, 'pop'), (B(2) + 0.2, 'click'), (B(2) + 0.6, 'pop'),
       (B(3) + 0.15, 'click'), (B(3) + 0.6, 'pop'), (B(4) + 0.2, 'pop'), (B(6) + 0.2, 'pop'), (B(6) + 1.6, 'pop'),
       (B(7) + 1.15, 'click'), (B(7) + 1.2, 'pop'), (B(8) + 0.2, 'pop'), (B(10) + 0.2, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_push(ctx, t, lt, a):
    card_frame(ctx, "PRESSURE ON THE DOOR, ZOOMED IN", a, "OUTSIDE PUSHES HARDER · DOOR HELD SHUT", RED)
    # door slab in the middle; INSIDE (cold) on the LEFT, KITCHEN on the RIGHT
    ctx.rectangle(505, 255, 70, 290); fill_stroke(ctx, PAPER, lw=4, alpha=a)
    text_c(ctx, "INSIDE", 290, 285, 24, TEAL, True, 2, a)
    text_c(ctx, "KITCHEN", 790, 285, 24, RED, True, 2, a)
    g = sstep(lt, 0.4, 0.6)
    for i, y in enumerate((330, 400, 470)):
        straight_arrow(ctx, 900, y, 590, y, RED, a * g, lw=9, head=18)              # big push LEFT
        straight_arrow(ctx, 370, y + 18, 490, y + 18, TEAL, a * sstep(lt, 0.9, 0.6), lw=7, head=14)  # small push RIGHT
    # sparse cold air dots inside, denser warm dots outside
    rnd = random.Random(2)
    for i in range(10):
        x = rnd.uniform(140, 470); y = rnd.uniform(300, 530)
        ctx.arc(x + 6 * math.sin(lt * 2 + i), y, 6, 0, 6.2832); setc(ctx, TEAL, 0.5 * a); ctx.fill()
    for i in range(18):
        x = rnd.uniform(620, 960); y = rnd.uniform(300, 530)
        ctx.arc(x + 9 * math.sin(lt * 4 + i), y, 6, 0, 6.2832); setc(ctx, WARM, 0.5 * a); ctx.fill()
    text_c(ctx, "ARROWS EXAGGERATED", 290, 540, 16, INK2, True, 1, a * 0.8)

def card_valve(ctx, t, lt, a):
    card_frame(ctx, "PRESSURE-EQUALISATION VALVE", a, "A TINY FLAP LETS AIR BACK IN", WARM)
    # cabinet wall (vertical) in the middle: KITCHEN on the LEFT (behind the back wall), INSIDE on the RIGHT
    ctx.rectangle(470, 255, 140, 290); fill_stroke(ctx, FOAM, lw=4, alpha=a)
    ctx.rectangle(470, 375, 140, 50); fill_stroke(ctx, FILL3, lw=3, alpha=a)       # the channel through the wall
    text_c(ctx, "KITCHEN", 280, 285, 24, RED, True, 2, a)
    text_c(ctx, "INSIDE", 800, 285, 24, TEAL, True, 2, a)
    # flap on the INSIDE end, hinged at its top, swings INWARD (toward the low-pressure side, right)
    op = sstep(lt, 1.0, 0.5) * (1 - sstep(lt, 4.6, 0.4))
    ctx.save(); ctx.translate(612, 370); ctx.rotate(-0.9 * op)
    ctx.rectangle(0, 0, 10, 60); fill_stroke(ctx, GASKET, lw=3, alpha=a); ctx.restore()
    if op > 0.1:
        for dy in (-12, 12):
            wavy_arrow(ctx, 200, 400 + dy, 820, 400 + dy * 3, t, WARM, a * op, amp=6, wl=30, lw=5, head=12)
    text_c(ctx, "LOW PRESSURE", 800, 500, 20, TEAL, True, 1, a)

CARDS = {'push': card_push, 'valve': card_valve}
