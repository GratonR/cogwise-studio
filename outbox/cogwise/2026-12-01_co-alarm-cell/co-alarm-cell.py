"""Cogwise episode: Your CO alarm hides a tiny battery that only works in poisoned air.
One idea: the sensor of a home carbon monoxide alarm is an electrochemical cell (a tiny fuel cell). It makes its own
current FROM the gas: no CO, no current.
  top (working / sensing) electrode:  CO + H2O -> CO2 + 2 H+ + 2 e-
  bottom (counter) electrode:         1/2 O2 + 2 H+ + 2 e- -> H2O
  electrons go out of the TOP electrode, through the wire (and the meter / chip), into the BOTTOM electrode.
  protons (H+) go DOWN through the acid, from the top electrode to the bottom one.
  current is proportional to the CO concentration (~1.2-3.2 nA per ppm for a home-alarm sensor).

VIEW (screen coordinates, y grows DOWN): a vertical section of the sensor cell, gas side ON TOP.
  - room air above (y 400-650): CO molecules drift; some go DOWN through the pinhole (x 540, y 680-710) into the
    headspace, reach the top electrode (y 770-800) and turn into CO2 that rises back UP and out through the pinhole.
  - acid (y 800-1080), bottom electrode (y 1080-1110), bottom chamber, bottom vent (y 1290-1320): O2 rises UP from
    below the cell (y > 1330) through the vent to the bottom electrode, where water droplets form.
  - wire: top electrode right end (780, 785) -> right to x 900 -> DOWN to y 1095 -> left into the bottom electrode.
    Electrons (mustard dots) move along it in that order; the meter sits on the wire at (900, 940).
  - meter needle: zero = up-LEFT, full = up-RIGHT (angle pi*1.15 -> pi*1.85, screen coords).
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="co-alarm-cell",
    title="Your CO alarm hides a battery that only works in poisoned air ⚡ #Shorts",
    description=("Your carbon monoxide alarm hides a tiny battery that only works in poisoned air.\n\n"
                 "#Shorts #howthingswork #carbonmonoxide #homesafety #cogwise"),
    hashtags=["Shorts", "howthingswork", "carbonmonoxide", "homesafety", "science", "cogwise"],
    sources=[
        "https://www.alphasense.com/-/media/project/oneweb/oneweb/alphasense/products/application-notes/aan_104_app-note_v0.pdf",
        "https://www.figarosensor.com/product/tgs5141-p00_product%20information%28fusa%29_rev09.pdf",
        "https://www.figarosensor.com/technicalinfo/co.html",
        "https://www.brkelectronics.com/blogs/installer-corner/what-levels-of-co-cause-an-alarm",
        "https://www.cpsc.gov/Recalls/2027/Zenara-Recalls-4-in-1-Plug-in-Steadfast-Haven-Carbon-Monoxide-CO-and-Natural-Gas-Detectors-Due-to-Risk-of-Serious-Injury-or-Death-from-Failure-to-Alert-Consumers-to-Hazardous-Levels-of-Gas-and-CO",
    ],
)

BEATS = [
    dict(dur=6.0, title="RUNS ON POISON", caption="Your carbon monoxide alarm hides a tiny battery that only works in poisoned air."),
    dict(dur=5.8, title="THE SECRET", caption="The gas has no smell and no color, so the sensor uses it as fuel."),
    dict(dur=5.6, title="THE CELL", caption="The sensor is a cell the size of a fingertip: two electrodes, with acid between."),
    dict(dur=5.6, title="1 · THE PINHOLE", caption="Room air seeps in through a pinhole that sets how much gas gets in."),
    dict(dur=5.6, title="2 · TOP ELECTRODE", caption="On the top electrode, carbon monoxide reacts with water and becomes carbon dioxide."),
    dict(dur=5.0, title=None, caption="That frees two electrons per molecule. They escape into the wire.", card='reaction'),
    dict(dur=5.4, title="3 · BOTTOM ELECTRODE", caption="At the bottom, oxygen from the air takes them back and makes water."),
    dict(dur=5.8, title=None, caption="More gas, more current: about two billionths of an amp per part per million.", card='meter'),
    dict(dur=5.4, title="THE ALARM CHIP", caption="By U.S. rules, seventy parts per million must trigger it within four hours."),
    dict(dur=3.8, title="FASTER AT 400", caption="Four hundred parts per million, within fifteen minutes."),
    dict(dur=6.4, title="WHEN IT FAILS", caption="In November, over two hundred thousand plug-in alarms were recalled: they may not sound."),
    dict(dur=5.2, title="GAS = POWER", caption="Poison in, electricity out. No gas, no current, no alarm."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def sstep(t, t0, d=0.3):
    return ease(clamp((t - t0) / d))

# ---------------------------------------------------------------- palette
CO_C = INK; CO_O = RED; HYD = WHITE
ACID = hexc('#bfe3dd'); CATA = hexc('#4a4650'); HOUSING = hexc('#d9dde0'); HOUSING_D = hexc('#9aa1a7')
ELEC = MUSTARD

# ---------------------------------------------------------------- geometry
CX = 540
HX0, HX1, HY0, HY1 = 300, 780, 680, 1320        # housing
CAP0, CAP1 = 680, 710                           # top cap with the pinhole
WE0, WE1 = 770, 800                             # top (working) electrode
AC0, AC1 = 800, 1080                            # acid
CE0, CE1 = 1080, 1110                           # bottom (counter) electrode
BOT0, BOT1 = 1290, 1320                         # bottom cap with the vent
HOLE = 12                                       # half width of the pinhole / vent
WX = 900                                        # wire x
WY_TOP, WY_BOT = (WE0 + WE1) / 2, (CE0 + CE1) / 2
MTR = (900, 940)                                # meter centre

WIRE = [(HX1, WY_TOP), (WX, WY_TOP), (WX, WY_BOT), (HX1, WY_BOT)]

class Path:
    def __init__(self, pts):
        self.p = pts; self.L = [0.0]
        for a, b in zip(pts, pts[1:]): self.L.append(self.L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def at(self, u):
        d = clamp(u) * self.L[-1]
        for i in range(1, len(self.L)):
            if self.L[i] >= d:
                k = (d - self.L[i - 1]) / max(1e-6, self.L[i] - self.L[i - 1])
                a, b = self.p[i - 1], self.p[i]
                return (lerp(a[0], b[0], k), lerp(a[1], b[1], k))
        return self.p[-1]

WPATH = Path(WIRE)

# ---------------------------------------------------------------- state
def co_level(t):
    if t < B(2): return 1.0
    if t < B(4): return 0.55
    if t < B(8): return 0.55 + 0.45 * sstep(t, B(7) + 0.3, 4.0)
    if t < B(11) + 2.4: return 1.0
    return 1 - sstep(t, B(11) + 2.4, 0.8)        # "no gas": the room clears

def state(t):
    s = {}
    s['co'] = co_level(t)
    s['cur'] = co_level(max(0.0, t - 0.5)) if t > 0.5 else 1.0      # current follows the gas with a short lag
    s['alarm'] = clamp((s['cur'] - 0.85) / 0.15) * (1 if (t < B(2) or t > B(8)) else 0)
    s['o2'] = sstep(t, B(6) + 0.3, 0.6) if t < B(11) + 3.3 else 1 - sstep(t, B(11) + 3.3, 0.5)
    s['o2'] = max(s['o2'], 0.6 * win(t, 0.0, B(2), 0.3))
    s['prot'] = max(sstep(t, B(5) + 0.5, 0.6), 0.6 * win(t, 0.0, B(2), 0.3))
    return s

# ---------------------------------------------------------------- molecules
def atom(ctx, x, y, r, col, a):
    ctx.arc(x, y, r, 0, 6.283); setc(ctx, col, a); ctx.fill_preserve()
    setc(ctx, INK, a); ctx.set_line_width(2.5); ctx.stroke()

def mol_co(ctx, x, y, a, s=1.0, ang=0.0):
    dx, dy = 11 * s * math.cos(ang), 11 * s * math.sin(ang)
    atom(ctx, x - dx, y - dy, 11 * s, CO_C, a); atom(ctx, x + dx, y + dy, 12 * s, CO_O, a)

def mol_co2(ctx, x, y, a, s=1.0):
    atom(ctx, x - 21 * s, y, 11 * s, CO_O, a); atom(ctx, x + 21 * s, y, 11 * s, CO_O, a); atom(ctx, x, y, 11 * s, CO_C, a)

def mol_o2(ctx, x, y, a, s=1.0):
    atom(ctx, x - 10 * s, y, 11 * s, CO_O, a); atom(ctx, x + 10 * s, y, 11 * s, CO_O, a)

def mol_h2o(ctx, x, y, a, s=1.0):
    atom(ctx, x - 12 * s, y - 9 * s, 6 * s, HYD, a); atom(ctx, x + 12 * s, y - 9 * s, 6 * s, HYD, a)
    atom(ctx, x, y, 11 * s, CO_O, a)

def electron(ctx, x, y, a, r=10):
    atom(ctx, x, y, r, ELEC, a)
    ctx.move_to(x - 5, y); ctx.line_to(x + 5, y); setc(ctx, INK, a); ctx.set_line_width(2.5); ctx.stroke()

def proton(ctx, x, y, a, r=8):
    atom(ctx, x, y, r, PAPER, a)
    ctx.move_to(x - 4, y); ctx.line_to(x + 4, y); ctx.move_to(x, y - 4); ctx.line_to(x, y + 4)
    setc(ctx, RED, a); ctx.set_line_width(2.5); ctx.stroke()

# ---------------------------------------------------------------- stage
def room(ctx, t, s):
    """CO drifting in the room; a share of it goes DOWN through the pinhole to the top electrode, CO2 comes back UP."""
    rnd = random.Random(7)
    n = 18
    for i in range(n):
        x0 = rnd.uniform(150, 930); y0 = rnd.uniform(430, 630); ph = rnd.random() * 6.28; ang = rnd.random() * 6.28
        a = clamp(s['co'] * n - i)                       # molecules vanish one by one when the gas level drops
        if a <= 0: continue
        x = x0 + 18 * math.sin(t * 0.7 + ph); y = y0 + 12 * math.cos(t * 0.9 + ph)
        if abs(x - CX) < 70 and y > 600: continue
        mol_co(ctx, x, y, a, 1.0, ang + t * 0.6)
    # flow into the cell: CO (down) and CO2 (up)
    k = s['co']
    if k <= 0.02: return
    for i in range(6):
        u = (i / 6 + t * 0.32) % 1
        if u < 0.45:                                     # CO going down: from above the hole, through it
            v = u / 0.45
            x = CX + (1 - v) * (60 if i % 2 else -60); y = lerp(600, 735, v)
            mol_co(ctx, x, y, k * min(1, v * 4 + 0.2), 0.8, math.pi / 2)
        elif u < 0.6:                                    # spreads onto the top electrode
            v = (u - 0.45) / 0.15
            x = CX + (i - 2.5) * 70 * v; y = 735 + 22 * v
            mol_co(ctx, x, y, k * (1 - v * 0.6), 0.8, 0.0)
        else:                                            # CO2 rising back up and out
            v = (u - 0.6) / 0.4
            x = lerp(CX + (i - 2.5) * 70, CX, min(1, v * 2.2)) + (v > 0.5) * (v - 0.5) * 90 * (1 if i % 2 else -1)
            y = lerp(755, 590, v)
            mol_co2(ctx, x, y, k * 0.85 * (1 - max(0, v - 0.8) * 5), 0.7)

def cell(ctx, t, s):
    # housing
    rrect(ctx, HX0, HY0, HX1 - HX0, HY1 - HY0, 26); fill_stroke(ctx, HOUSING, lw=6)
    # inside
    ctx.rectangle(HX0 + 22, CAP1, HX1 - HX0 - 44, BOT0 - CAP1); setc(ctx, PAPER); ctx.fill()
    # headspace filter (dotted)
    ctx.rectangle(HX0 + 22, CAP1 + 8, HX1 - HX0 - 44, WE0 - CAP1 - 8); setc(ctx, FILL2); ctx.fill()
    for i in range(30):
        for j in range(3):
            ctx.arc(HX0 + 40 + i * 15 + (j % 2) * 7, CAP1 + 22 + j * 16, 2, 0, 6.28)
    setc(ctx, INK2, 0.35); ctx.fill()
    # acid
    ctx.rectangle(HX0 + 22, AC0, HX1 - HX0 - 44, AC1 - AC0); setc(ctx, ACID); ctx.fill()
    for i in range(7):
        y = AC0 + 30 + i * 36
        ctx.move_to(HX0 + 50, y)
        for xx in range(HX0 + 50, HX1 - 50, 20):
            ctx.line_to(xx, y + 4 * math.sin(xx * 0.05 + t * 1.5 + i))
        setc(ctx, TEAL, 0.25); ctx.set_line_width(2); ctx.stroke()
    # electrodes (catalyst bands)
    for y0, y1 in ((WE0, WE1), (CE0, CE1)):
        ctx.rectangle(HX0 + 22, y0, HX1 - HX0 - 44, y1 - y0); setc(ctx, CATA); ctx.fill()
        rnd = random.Random(int(y0))
        for i in range(60):
            ctx.arc(rnd.uniform(HX0 + 30, HX1 - 30), rnd.uniform(y0 + 5, y1 - 5), 2.2, 0, 6.28)
        setc(ctx, WHITE, 0.45); ctx.fill()
        ctx.rectangle(HX0 + 22, y0, HX1 - HX0 - 44, y1 - y0); setc(ctx, INK); ctx.set_line_width(3); ctx.stroke()
    # bottom chamber
    ctx.rectangle(HX0 + 22, CE1, HX1 - HX0 - 44, BOT0 - CE1); setc(ctx, WALL1); ctx.fill()
    # caps with the pinhole (top) and vent (bottom)
    for y0, y1 in ((CAP0, CAP1), (BOT0, BOT1)):
        ctx.rectangle(HX0 + 4, y0, CX - HOLE - HX0 - 4, y1 - y0); setc(ctx, HOUSING_D); ctx.fill()
        ctx.rectangle(CX + HOLE, y0, HX1 - 4 - CX - HOLE, y1 - y0); setc(ctx, HOUSING_D); ctx.fill()
    # outline again
    rrect(ctx, HX0, HY0, HX1 - HX0, HY1 - HY0, 26); setc(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    # terminals poking out on the right
    for y in (WY_TOP, WY_BOT):
        ctx.rectangle(HX1 - 6, y - 8, 20, 16); fill_stroke(ctx, STEEL, lw=3)

STEEL = hexc('#b9c0c6')

def protons(ctx, t, a):
    if a <= 0: return
    rnd = random.Random(21)
    for i in range(12):
        x = rnd.uniform(HX0 + 60, HX1 - 60); ph = rnd.random()
        u = (ph + t * 0.25 * max(0.2, a)) % 1
        y = lerp(AC0 + 14, AC1 - 14, u)                  # DOWN through the acid
        proton(ctx, x, y, a * min(1, (1 - u) * 6, u * 6))

def oxygen(ctx, t, a, cur):
    if a <= 0: return
    for i in range(5):
        u = (i / 5 + t * 0.3) % 1
        if u < 0.5:                                      # below the cell, rising to the vent
            v = u / 0.5
            x = CX + (1 - v) * (i - 2) * 60; y = lerp(1450, BOT1 + 5, v)
        else:                                            # inside: rising to the bottom electrode
            v = (u - 0.5) / 0.5
            x = CX + v * (i - 2) * 70; y = lerp(BOT0 - 5, CE1 + 18, v)
        mol_o2(ctx, x, y, a * min(1, (1 - u) * 8), 0.85)
    # water droplets formed under the bottom electrode
    k = a * min(1, cur * 1.5)
    rnd = random.Random(4)
    for i in range(7):
        x = rnd.uniform(HX0 + 70, HX1 - 70)
        ph = (rnd.random() + t * 0.4) % 1
        mol_h2o(ctx, x, CE1 + 16 + 10 * ph, k * (0.5 + 0.5 * math.sin(ph * 3.14)), 0.75)

def wire(ctx, t, cur):
    ctx.new_path(); ctx.move_to(*WIRE[0])
    for p in WIRE[1:]: ctx.line_to(*p)
    setc(ctx, INK); ctx.set_line_width(7); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    if cur <= 0.02: return
    n = 10
    for i in range(n):
        u = (i / n + t * 0.35 * cur) % 1               # top electrode -> wire -> bottom electrode
        x, y = WPATH.at(u)
        electron(ctx, x, y, min(1, cur * 1.6) * min(1, u * 10, (1 - u) * 10))

def meter(ctx, t, cur):
    cx, cy = MTR
    rrect(ctx, cx - 72, cy - 62, 144, 124, 16); fill_stroke(ctx, PAPER, lw=5)
    ctx.new_path(); ctx.arc(cx, cy + 34, 62, math.pi * 1.15, math.pi * 1.85); setc(ctx, INK2); ctx.set_line_width(3); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy + 34, 62, math.pi * 1.7, math.pi * 1.85); setc(ctx, RED); ctx.set_line_width(6); ctx.stroke()
    ang = math.pi * (1.15 + 0.7 * clamp(cur) + 0.01 * math.sin(t * 9) * cur)
    straight_arrow(ctx, cx, cy + 34, cx + 56 * math.cos(ang), cy + 34 + 56 * math.sin(ang), INK, 1, lw=4, head=7)
    ctx.arc(cx, cy + 34, 6, 0, 6.28); setc(ctx, INK); ctx.fill()
    text_c(ctx, "nA", cx, cy + 54, 20, INK2, True, 1)

def alarm(ctx, t, a):
    """Little horn above the meter; red rings when sounding."""
    x, y = 900, 470
    ctx.move_to(x - 40, y - 16); ctx.line_to(x - 18, y - 16); ctx.line_to(x + 8, y - 38); ctx.line_to(x + 8, y + 38)
    ctx.line_to(x - 18, y + 16); ctx.line_to(x - 40, y + 16); ctx.close_path()
    fill_stroke(ctx, RED if a > 0.5 and (t * 4) % 1 < 0.6 else FILL3, lw=4)
    if a > 0:
        for k in range(3):
            r = 26 + k * 18 + 8 * ((t * 3) % 1)
            ctx.new_path(); ctx.arc(x + 8, y, r, -0.7, 0.7); setc(ctx, RED, a * (1 - k * 0.25)); ctx.set_line_width(5); ctx.stroke()
    # lead from the meter (chip) to the horn
    ctx.move_to(x, y + 40); ctx.line_to(x, MTR[1] - 62); setc(ctx, INK2); ctx.set_line_width(3); ctx.set_dash([8, 8]); ctx.stroke(); ctx.set_dash([])

def stage(ctx, t, s):
    cell(ctx, t, s)
    protons(ctx, t, s['prot'] * min(1, s['cur'] * 1.5))
    oxygen(ctx, t, s['o2'], s['cur'])
    room(ctx, t, s)
    wire(ctx, t, s['cur'])
    alarm(ctx, t, s['alarm'])
    meter(ctx, t, s['cur'])

def overlays(ctx, t, s):
    a = win(t, 0.6, B(1) + 0.3, 0.3)
    if a > 0:
        tag(ctx, "TINY BATTERY", 170, 1000, INK, a, 26)
        tag(ctx, "POISON GAS", 330, 400, RED, a * sstep(t, 1.0), 26)
    a = bw(t, 1)
    if a > 0:
        tag(ctx, "NO SMELL · NO COLOR", 330, 400, RED, a, 24)
        tag(ctx, "FUEL", 170, 1000, RED, a * sstep(t, B(1) + 2.6), 30)
        straight_arrow(ctx, CX, 560, CX, 700, RED, a * sstep(t, B(1) + 2.6), lw=6, head=12)
    a = bw(t, 2)
    if a > 0:
        tag(ctx, "ELECTRODE", 155, WE0 + 15, INK, a * sstep(t, B(2) + 1.8), 22)
        tag(ctx, "ACID", 155, (AC0 + AC1) / 2, TEAL, a * sstep(t, B(2) + 2.6), 24)
        tag(ctx, "ELECTRODE", 155, CE0 + 15, INK, a * sstep(t, B(2) + 3.2), 22)
        tag(ctx, "≈ 14 mm", CX, 1400, INK2, a * sstep(t, B(2) + 1.0), 24)
    a = bw(t, 3)
    if a > 0:
        highlight(ctx, CX, (CAP0 + CAP1) / 2, 60, 40, RED, a, t)
        tag(ctx, "PINHOLE", 160, 695, RED, a, 24)
        tag(ctx, "SIZE = SENSITIVITY", CX, 1400, INK, a * sstep(t, B(3) + 2.4), 24)
    a = bw(t, 4)
    if a > 0:
        highlight(ctx, CX, (WE0 + WE1) / 2, 260, 34, TEAL, a, t)
        tag(ctx, "CO BECOMES CO2", 165, 640, INK, a * sstep(t, B(4) + 2.0), 24)
    a = bw(t, 6)
    if a > 0:
        highlight(ctx, CX, (CE0 + CE1) / 2, 260, 34, TEAL, a, t)
        tag(ctx, "OXYGEN", 175, 1390, RED, a * sstep(t, B(6) + 1.0), 24)
        tag(ctx, "WATER", 170, 1180, TEAL, a * sstep(t, B(6) + 3.0), 24)
        tag(ctx, "ELECTRONS", 960, 1170, INK, a * sstep(t, B(6) + 1.6), 22)
    a = bw(t, 8, 10)
    if a > 0:
        highlight(ctx, MTR[0], MTR[1], 90, 80, RED, a, t)
        tag(ctx, "CHIP", 960, 1040, RED, a, 24)
    a = win(t, B(11) + 2.6, B(12) + 0.4, 0.3)
    if a > 0:
        tag(ctx, "NO GAS = NO CURRENT", CX, 1400, RED, a, 26)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    stage(ctx, t, s)
    overlays(ctx, t, s)

# ---------------------------------------------------------------- HUD (top zone)
def _panel(ctx, a, x=60, y=175, w=960, h=290):
    rrect(ctx, x, y, w, h, 18); setc(ctx, CREAM, 0.97 * a); ctx.fill_preserve()
    setc(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()

def rules_panel(ctx, t, a):
    _panel(ctx, a)
    text_c(ctx, "U.S. STANDARD · UL 2034", 540, 222, 26, INK2, True, 2, a)
    rows = ((70, "WITHIN 4 HOURS", 4 * 60, B(8) + 0.5, TEAL), (400, "WITHIN 15 MINUTES", 15, B(9) + 0.3, RED))
    for k, (ppm, lab, mins, t0, col) in enumerate(rows):
        y = 300 + k * 95
        ka = a * sstep(t, t0, 0.4)
        if ka <= 0: continue
        text_c(ctx, f"{ppm} PPM", 200, y + 14, 40, col, True, 1, ka)
        w = 380 * (mins / 240) ** 0.5 * sstep(t, t0 + 0.2, 1.0)
        rrect(ctx, 320, y - 22, max(8, w), 44, 10); fill_stroke(ctx, col, lw=3, alpha=ka)
        text_c(ctx, lab, 860, y + 10, 24, INK, True, 1, ka * sstep(t, t0 + 1.0, 0.3))

def recall_panel(ctx, t, a):
    _panel(ctx, a)
    # plug-in alarm (front + prongs)
    x, y = 230, 320
    ctx.rectangle(x - 60, y - 105, 18, 34); ctx.rectangle(x + 42, y - 105, 18, 34); setc(ctx, STEEL, a); ctx.fill_preserve()
    setc(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()
    rrect(ctx, x - 95, y - 75, 190, 210, 30); fill_stroke(ctx, PAPER, lw=5, alpha=a)
    rrect(ctx, x - 60, y - 40, 120, 60, 8); fill_stroke(ctx, INK, lw=3, alpha=a)
    text_c(ctx, "CO", x, y + 2, 28, MUSTARD, True, 2, a)
    for i in range(3):
        ctx.arc(x - 40 + i * 40, y + 80, 9, 0, 6.28); fill_stroke(ctx, FILL3, lw=2, alpha=a)
    # stamp
    k = a * sstep(t, B(10) + 1.4, 0.25)
    if k > 0:
        ctx.save(); ctx.translate(x, y + 20); ctx.rotate(-0.25); ctx.scale(1 + 0.4 * (1 - k), 1 + 0.4 * (1 - k))
        rrect(ctx, -120, -32, 240, 64, 8); setc(ctx, CREAM, 0.92 * k); ctx.fill_preserve(); setc(ctx, RED, k); ctx.set_line_width(6); ctx.stroke()
        text_c(ctx, "RECALLED", 0, 14, 38, RED, True, 3, k)
        ctx.restore()
    k2 = a * sstep(t, B(10) + 0.8, 0.4)
    text_c(ctx, "210,410", 700, 300, 76, RED, True, 2, k2)
    text_c(ctx, "PLUG-IN CO ALARMS", 700, 350, 28, INK, True, 1.5, k2)
    k3 = a * sstep(t, B(10) + 3.2, 0.4)
    text_c(ctx, "MAY NOT ALARM", 700, 410, 30, RED, True, 2, k3)
    text_c(ctx, "CPSC · NOV 25, 2026", 700, 448, 20, INK2, True, 1.5, k2)

def recap_panel(ctx, t, a):
    _panel(ctx, a)
    k2 = sstep(t, B(11) + 2.4, 0.4)
    a1 = a * (1 - k2)
    if a1 > 0:
        mol_co(ctx, 190, 320, a1, 1.6)
        text_c(ctx, "+", 300, 342, 64, INK, True, 0, a1)
        mol_o2(ctx, 400, 320, a1, 1.6)
        straight_arrow(ctx, 480, 320, 600, 320, INK, a1, lw=6, head=12)
        text_c(ctx, "CURRENT", 800, 300, 56, MUSTARD, True, 2, a1)
        for i in range(5):
            u = (i / 5 + t * 0.6) % 1
            electron(ctx, lerp(650, 950, u), 370, a1 * min(1, u * 6, (1 - u) * 6))
        text_c(ctx, "POISON IN · ELECTRICITY OUT", 540, 440, 26, INK, True, 2, a1)
    a2 = a * k2
    if a2 > 0:
        text_c(ctx, "NO GAS", 250, 340, 54, INK, True, 2, a2)
        text_c(ctx, "=", 450, 340, 64, INK, True, 0, a2)
        text_c(ctx, "0 nA", 640, 340, 64, RED, True, 2, a2)
        text_c(ctx, "= SILENCE", 860, 340, 40, INK2, True, 2, a2)

def draw_hud(ctx, t, E):
    a = win(t, B(8) + 0.2, B(10), 0.3)
    if a > 0: rules_panel(ctx, t, a)
    a = win(t, B(10) + 0.2, B(11), 0.3)
    if a > 0: recall_panel(ctx, t, a)
    a = win(t, B(11) + 0.2, B(12) + 0.4, 0.3)
    if a > 0: recap_panel(ctx, t, a)

SFX = [(0.6, 'pop'), (1.0, 'pop'), (B(1) + 0.3, 'pop'), (B(1) + 2.6, 'pop'),
       (B(2) + 1.8, 'pop'), (B(2) + 2.6, 'pop'), (B(2) + 3.2, 'pop'),
       (B(3) + 0.3, 'pop'), (B(3) + 2.4, 'pop'), (B(4) + 2.0, 'pop'),
       (B(6) + 1.0, 'pop'), (B(6) + 1.6, 'pop'), (B(6) + 3.0, 'pop'),
       (B(8) + 0.5, 'pop'), (B(9) + 0.3, 'pop'), (B(10) + 1.4, 'click'), (B(10) + 3.2, 'pop'),
       (B(11) + 0.3, 'pop'), (B(11) + 2.6, 'click')]
HUM = []

# ---------------------------------------------------------------- cards
def card_reaction(ctx, t, lt, a):
    card_frame(ctx, "ON THE TOP ELECTRODE", a, "2 ELECTRONS PER MOLECULE, INTO THE WIRE", MUSTARD)
    # catalyst strip along the bottom of the card
    ctx.rectangle(130, 500, 820, 22); setc(ctx, CATA, a); ctx.fill()
    k1 = a
    mol_co(ctx, 190, 380, k1, 1.5)
    text_c(ctx, "CO", 190, 445, 24, INK, True, 1, k1)
    text_c(ctx, "+", 275, 395, 52, INK, True, 0, k1)
    mol_h2o(ctx, 355, 385, k1, 1.5)
    text_c(ctx, "WATER", 355, 445, 24, TEAL, True, 1, k1)
    k2 = a * sstep(lt, 0.9, 0.4)
    straight_arrow(ctx, 425, 380, 520, 380, INK, k2, lw=6, head=12)
    k3 = a * sstep(lt, 1.3, 0.4)
    mol_co2(ctx, 600, 380, k3, 1.3)
    text_c(ctx, "CO2", 600, 445, 24, INK, True, 1, k3)
    proton(ctx, 720, 360, k3, 12); proton(ctx, 720, 400, k3, 12)
    text_c(ctx, "2 H+", 720, 445, 24, RED, True, 1, k3)
    # two electrons leaving to the right, to the wire
    k4 = a * sstep(lt, 1.8, 0.3)
    for i in range(2):
        u = ((lt - 1.8) * 0.5 + i * 0.5) % 1 if lt > 1.8 else 0
        electron(ctx, lerp(800, 930, u), 360 + i * 40, k4 * min(1, (1 - u) * 5), 13)
    text_c(ctx, "2 e−", 840, 445, 24, INK, True, 1, k4)

def card_meter(ctx, t, lt, a):
    card_frame(ctx, "MORE GAS, MORE CURRENT", a, "≈ 2 nA PER PPM · nA = BILLIONTH OF AN AMP", INK2)
    x0, y0, x1, y1 = 220, 510, 900, 270
    straight_arrow(ctx, x0, y0, x1 + 20, y0, INK, a, lw=4, head=10)
    straight_arrow(ctx, x0, y0, x0, y1 - 10, INK, a, lw=4, head=10)
    text_c(ctx, "PPM", x1 - 10, y0 - 14, 22, INK2, True, 1, a)
    text_c(ctx, "nA", x0 + 34, y1 + 10, 22, INK2, True, 1, a)
    for ppm in (0, 100, 200, 300, 400):
        x = lerp(x0, x1, ppm / 400)
        ctx.move_to(x, y0); ctx.line_to(x, y0 + 10); setc(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()
    frac = clamp(lt / 4.0)
    xe, ye = lerp(x0, x1, frac), lerp(y0, y1 + 30, frac)
    ctx.move_to(x0, y0); ctx.line_to(xe, ye); setc(ctx, MUSTARD, a); ctx.set_line_width(7); ctx.stroke()
    ctx.arc(xe, ye, 11, 0, 6.28); fill_stroke(ctx, MUSTARD, lw=3, alpha=a)
    ppm = int(400 * frac)
    text_c(ctx, f"{ppm} PPM  =  ~{2 * ppm} nA", 470, 320, 34, INK, True, 1, a)

CARDS = {'reaction': card_reaction, 'meter': card_meter}
