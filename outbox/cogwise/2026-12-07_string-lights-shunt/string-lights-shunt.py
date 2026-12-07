"""Cogwise episode: One bulb burns out, the rest stay lit. A hidden wire does it.
One idea: incandescent mini-lights are wired in SERIES (50 bulbs x 2.4 V = 120 V). Under the filament, a shunt wire is
wrapped around both lead posts, insulated by a coating (oxide). Intact filament -> current goes through the filament.
Filament breaks -> the full supply voltage appears across that one bulb -> the coating breaks down / burns off -> the
shunt bridges the posts, current flows around the dead filament, the other bulbs stay lit. A shunt drops less voltage
than a working filament (HSW: filament 7-8 ohm, shunt 2-3 ohm), so each dead bulb raises the voltage on the others:
brighter, hotter, shorter life (US 6,765,313 background).
Sources: US 4,233,543 (oxide-coated aluminium wire wound about the inner lead wires; "if a filament should open, then
the full supply voltage is on the shunt"), US 6,765,313 (50 x 2.4 V = 120 V; remaining bulbs get higher voltage,
increased light output, decreased life expectancy), HowStuffWorks (shunt wire wrapped around the two posts, coating,
50-bulb strands), energy.gov (shunts are small wires wrapped beneath the filament, coated to be an insulator).

VIEW (screen coordinates, y grows DOWN):
  garland   one wire sagging across the top: y_wire(x) = 430 + 55*(1-((x-540)/600)^2); 7 small bulbs at
            x = 90 + 150*i, socket ON the wire, glass pointing UP. Bulb i=3 (x 540) is THE bulb.
  big bulb  the same bulb in cut-away, pointing UP: socket (green) x 440..640, y 1260..1440, glass y 640..1260.
            LEFT post x 500, RIGHT post x 580, from the socket (y 1260) UP to the filament (y 800).
            filament: coil between the post tops, y ~795.  shunt: coil wrapped round BOTH posts BELOW the filament,
            y 885..935.  glass bead holding the posts: y 1030..1070.
            current enters the LEFT lead at the bottom, goes UP the left post, across the filament, DOWN the right post.
            after the break it goes UP the left post only to the shunt, across the shunt, DOWN the right post.
  magnifier dashed lines from the small bulb 3 to the big bulb.
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="string-lights-shunt",
    title="One bulb burns out, the rest stay lit. A hidden wire does it 🎄 #Shorts",
    description=("Mini lights are wired in series. A coated wire under each filament takes over when it breaks.\n\n"
                 "#Shorts #howthingswork #christmaslights #electricity #cogwise"),
    hashtags=["Shorts", "howthingswork", "christmaslights", "electricity", "cogwise"],
    sources=[
        "https://patents.google.com/patent/US4233543",
        "https://patents.google.com/patent/US6765313",
        "https://people.howstuffworks.com/culture-traditions/holidays-christmas/christmas-lights1.htm",
        "https://www.energy.gov/articles/how-do-holiday-lights-work",
    ],
)

BEATS = [
    dict(dur=5.4, title="ONE OUT, ALL ON", caption="One mini bulb burns out, yet the rest of your string stays lit."),
    dict(dur=4.6, title="THE SECRET", caption="The secret is a tiny wire hidden under the filament."),
    dict(dur=5.8, title="IN SERIES", caption="Fifty bulbs sit in series, sharing one hundred and twenty volts from the outlet."),
    dict(dur=6.4, title="ONE BREAK = DARK", caption="That's two point four volts each. One break, and normally the whole string goes dark."),
    dict(dur=6.0, title="1 · THE SHUNT", caption="So below the filament, a tiny wire wraps around both posts. It's the shunt."),
    dict(dur=5.4, title="COATED", caption="A coating insulates it, so current still has to cross the filament."),
    dict(dur=5.8, title="2 · THE BREAK", caption="When the filament snaps, that one bulb suddenly gets the outlet's full voltage."),
    dict(dur=5.4, title=None, caption="That jolt breaks through the coating, and the shunt bridges the gap.", card='zap'),
    dict(dur=5.8, title="3 · STILL LIT", caption="Current flows around the dead filament, and the other forty-nine bulbs stay lit."),
    dict(dur=6.8, title="THE CATCH", caption="But a shunt drops less voltage than a filament, so every other bulb gets a little more."),
    dict(dur=6.6, title=None, caption="They glow brighter, run hotter, and burn out sooner. Each dead bulb speeds up the next.", card='cascade'),
    dict(dur=6.0, title="SHUNT = STILL LIT", caption="A hidden wire keeps your string lit, but every dead bulb shortens the others' lives."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)
def sstep(t, t0, d=0.3):
    return ease(clamp((t - t0) / d))

GREEN = hexc('#3f7d4e'); GREEN_D = hexc('#2a5636')
WIRE = hexc('#2f5a3a')
GLOW = hexc('#ffd36b'); GLOW_H = hexc('#fff2c4')
GLASSC = hexc('#eef4ef')
COPPER = hexc('#c77a3a')
COAT = hexc('#6b5a8e')          # the insulating coating (violet-grey)
SPARK = hexc('#fff6a0')

BX = [90 + 150 * i for i in range(7)]
THE = 3
def y_wire(x): return 430 + 55 * (1 - ((x - 540) / 600) ** 2)

PL, PR = 500, 580               # posts
FIL_Y = 795
SH0, SH1 = 885, 935             # shunt band
SOCK_Y = 1260

# ---------------------------------------------------------------- timeline
def state(t):
    s = {}
    # hook + secret: THE bulb is dead (broken filament, shunt conducting), the rest lit
    # B2: all lit (story restarts with a new bulb) ; B3 second half: no-shunt case -> all dark
    # B4..B6: intact + lit ; B6 + 1.2: filament snaps ; B7 card ; B8 shunt conducts, rest lit
    if t < B(2):
        s['broken'] = 1.0; s['shunted'] = 1.0; s['allDark'] = 0.0
    elif t < B(6) + 1.6:
        s['broken'] = 0.0; s['shunted'] = 0.0
        s['allDark'] = sstep(t, B(3) + 2.4, 0.35) * (1 - sstep(t, B(4) - 0.2, 0.4))
        if B(3) + 2.4 <= t < B(4):
            s['broken'] = sstep(t, B(3) + 2.2, 0.2)          # the no-shunt break
    else:
        s['broken'] = 1.0
        s['shunted'] = sstep(t, B(7) + 2.0, 0.4)
        s['allDark'] = (1 - s['shunted']) if t < B(9) else 0.0
    # bulbs momentarily dark between the snap and the shunt closing
    s['spark'] = 0.0
    if B(6) + 1.6 <= t < B(6) + 2.2: s['spark'] = 1 - (t - B(6) - 1.6) / 0.6
    if B(7) + 1.6 <= t < B(7) + 2.6: s['spark'] = 0.8 * math.sin(math.pi * (t - B(7) - 1.6))
    # coating colour: 1 = intact coating, 0 = burnt through
    s['coat'] = 1.0 - s['shunted']
    # extra brightness of the other bulbs (the catch)
    s['boost'] = sstep(t, B(9) + 2.4, 1.2) if B(9) <= t < B(12) + 3 else 0.0
    if t < B(2): s['boost'] = 0.0
    s['flow'] = 1.0 - s['allDark']
    s['noShunt'] = 1.0 if B(3) + 2.2 <= t < B(4) else 0.0
    return s

CAMKEYS = [(0, 540, 470, 1.45),
           (B(1) + 0.2, 540, 900, 1.0),
           (B(2) + 0.1, 540, 520, 1.25),
           (B(4) + 0.1, 540, 930, 1.35),
           (B(6) + 0.1, 540, 950, 1.15),
           (B(8) + 0.1, 540, 880, 1.0),
           (B(9) + 0.1, 540, 520, 1.25),
           (B(11) + 0.1, 540, 880, 1.0)]

# ---------------------------------------------------------------- pieces
def glow(ctx, x, y, r, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, GLOW_H[0], GLOW_H[1], GLOW_H[2], 0.85 * a)
    g.add_color_stop_rgba(0.45, GLOW[0], GLOW[1], GLOW[2], 0.45 * a)
    g.add_color_stop_rgba(1, GLOW[0], GLOW[1], GLOW[2], 0.0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 6.2832); ctx.fill()

def small_bulb(ctx, x, lit, dead, boost=0.0):
    y = y_wire(x)
    gy = y - 52
    glow(ctx, x, gy, 55 + 25 * boost, lit * (0.85 + 0.15 * boost))
    ctx.save(); ctx.translate(x, gy); ctx.scale(15, 30); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore()
    fill_stroke(ctx, lerpc(lerpc(GLASSC, GLOW, 0.85 * lit), GLOW_H, 0.5 * boost * lit) if not dead else hexc('#c9cfc9'), lw=3)
    if dead:   # broken filament ends
        setc(ctx, INK); ctx.set_line_width(2)
        ctx.move_to(x - 6, gy + 6); ctx.line_to(x - 4, gy - 4); ctx.move_to(x + 6, gy + 6); ctx.line_to(x + 4, gy - 4); ctx.stroke()
    rrect(ctx, x - 13, y - 22, 26, 32, 5); fill_stroke(ctx, GREEN, lw=3)

def garland_wire(ctx):
    ctx.move_to(-40, y_wire(-40))
    for xx in range(-40, 1130, 20): ctx.line_to(xx, y_wire(xx))
    setc(ctx, WIRE); ctx.set_line_width(6); ctx.stroke()

def garland(ctx, t, s, dead3):
    garland_wire(ctx)
    # current dots along the wire (left -> right)
    if s['flow'] > 0.05:
        for k in range(20):
            u = ((t * 0.12) + k / 20.0) % 1
            x = -40 + 1170 * u
            ctx.arc(x, y_wire(x), 5, 0, 6.2832); setc(ctx, MUSTARD, 0.9 * s['flow']); ctx.fill()
    for i, x in enumerate(BX):
        dead = (i == THE and dead3)
        lit = 0.0 if dead else (1 - s['allDark'])
        small_bulb(ctx, x, lit, dead, s['boost'] if not dead else 0.0)

def big_bulb(ctx, t, s):
    lit = (1 - s['broken']) * (1 - s['allDark'])
    # glass envelope
    glow(ctx, 540, FIL_Y, 230, lit)
    ctx.move_to(450, SOCK_Y)
    ctx.curve_to(400, 1050, 405, 820, 470, 700)
    ctx.curve_to(505, 630, 575, 630, 610, 700)
    ctx.curve_to(675, 820, 680, 1050, 630, SOCK_Y)
    ctx.close_path()
    fill_stroke(ctx, lerpc(GLASSC, GLOW_H, 0.6 * lit), lw=5, alpha=1.0)
    ctx.move_to(452, 1000); ctx.curve_to(440, 900, 450, 800, 482, 730)
    setc(ctx, WHITE, 0.9); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # posts
    setc(ctx, INK); ctx.set_line_width(6)
    ctx.move_to(PL, SOCK_Y + 120); ctx.line_to(PL, FIL_Y); ctx.move_to(PR, SOCK_Y + 120); ctx.line_to(PR, FIL_Y); ctx.stroke()
    # glass bead
    ctx.save(); ctx.translate(540, 1050); ctx.scale(70, 24); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore()
    fill_stroke(ctx, hexc('#d6e4dc'), lw=4)
    # filament: a tight coil strung ACROSS the tops of the two posts
    br = s['broken']
    fc = lerpc(INK, ORANGE, lit)
    setc(ctx, fc); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    n = 8
    for k in range(n):
        x0 = PL + (PR - PL) * k / n; x1 = PL + (PR - PL) * (k + 1) / n
        if br > 0.5 and 3 <= k <= 4: continue                    # the gap in the middle
        droop = 0 if br < 0.5 else (6 + 4 * (k if k < 3 else n - 1 - k))
        ctx.move_to(x0, FIL_Y + droop); ctx.curve_to(x0, FIL_Y - 16 + droop, x1, FIL_Y - 16 + droop, x1, FIL_Y + droop)
    ctx.stroke()
    if lit > 0.05:
        glow(ctx, 540, FIL_Y, 60, lit)
    # shunt: several turns wrapped round BOTH posts, below the filament
    c = s['coat']
    col = lerpc(COPPER, COAT, c)
    for k in range(5 if s['noShunt'] < 0.5 else 0):
        yy = SH0 + k * 11
        ctx.move_to(PL - 12, yy + 6); ctx.line_to(PR + 12, yy)
        setc(ctx, INK); ctx.set_line_width(9); ctx.stroke()
        ctx.move_to(PL - 12, yy + 6); ctx.line_to(PR + 12, yy)
        setc(ctx, col); ctx.set_line_width(5); ctx.stroke()
    # socket
    rrect(ctx, 440, SOCK_Y, 200, 180, 18); fill_stroke(ctx, GREEN, lw=5)
    for y in (SOCK_Y + 50, SOCK_Y + 100):
        ctx.move_to(450, y); ctx.line_to(630, y); setc(ctx, GREEN_D); ctx.set_line_width(3); ctx.stroke()
    # current path dots
    fl = s['flow']
    if fl > 0.05:
        top = FIL_Y if s['shunted'] < 0.5 else (SH0 + 22)
        path = [(PL, SOCK_Y + 120), (PL, top), (PR, top), (PR, SOCK_Y + 120)]
        segs = []; L = 0
        for a, b in zip(path, path[1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1]); segs.append((a, b, d)); L += d
        if s['broken'] > 0.5 and s['shunted'] < 0.5:
            return                                               # open circuit: nothing moves
        for k in range(16):
            u = ((t * 0.28) + k / 16.0) % 1
            dist = u * L
            for a, b, d in segs:
                if dist <= d:
                    f = dist / d; x = lerp(a[0], b[0], f); y = lerp(a[1], b[1], f); break
                dist -= d
            ctx.arc(x, y, 7, 0, 6.2832); setc(ctx, MUSTARD, fl); ctx.fill_preserve()
            setc(ctx, INK, fl); ctx.set_line_width(2); ctx.stroke()

def spark(ctx, x, y, a, t, r=40):
    if a <= 0.02: return
    rnd = random.Random(int(t * 20))
    for k in range(9):
        ang = rnd.uniform(0, 6.2832); ln = rnd.uniform(0.5, 1.0) * r
        ctx.move_to(x, y); ctx.line_to(x + ln * math.cos(ang), y + ln * math.sin(ang))
    setc(ctx, MUSTARD, a); ctx.set_line_width(4); ctx.stroke()
    ctx.arc(x, y, r * 0.35, 0, 6.2832); setc(ctx, SPARK, a); ctx.fill()

def magnifier(ctx, a):
    if a <= 0.02: return
    x = BX[THE]; y = y_wire(x) + 12
    ctx.set_dash([10, 10])
    ctx.move_to(x - 14, y); ctx.line_to(420, 690); ctx.move_to(x + 14, y); ctx.line_to(660, 690)
    setc(ctx, INK, 0.45 * a); ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])

def scene(ctx, t, s):
    dead3 = s['broken'] > 0.5 and (t < B(2) or t >= B(6) + 1.6 or (B(3) + 2.4 <= t < B(4)))
    garland(ctx, t, s, dead3)
    magnifier(ctx, sstep(t, B(1) - 0.3, 0.4))
    big_bulb(ctx, t, s)
    spark(ctx, 540, FIL_Y, s['spark'] if t < B(7) else 0, t)
    if B(7) <= t < B(8): spark(ctx, 540, (SH0 + SH1) / 2, s['spark'], t, 55)

def labels(ctx, t, s):
    gy = y_wire(540)
    a = win(t, 0.2, B(1), 0.3)
    if a > 0:
        tag(ctx, "BURNED OUT", 540, gy - 125, RED, a, 26)
        tag(ctx, "STILL LIT", 240, gy - 125, TEAL, a * sstep(t, 0.7, 0.3), 22)
        tag(ctx, "STILL LIT", 840, gy - 125, TEAL, a * sstep(t, 0.9, 0.3), 22)
    a = bw(t, 1)
    if a > 0:
        highlight(ctx, 540, (SH0 + SH1) / 2, 90, 45, RED, a, t)
        tag(ctx, "HIDDEN WIRE", 760, (SH0 + SH1) / 2, RED, a * sstep(t, B(1) + 0.7, 0.3), 24)
    a = bw(t, 2)
    if a > 0:
        tag(ctx, "50 BULBS IN SERIES", 540, gy + 95, TEAL, a, 26)
        tag(ctx, "120 V", 175, gy - 130, RED, a * sstep(t, B(2) + 2.0, 0.3), 24)
    a = bw(t, 3)
    if a > 0:
        tag(ctx, "120 V ÷ 50 = 2.4 V EACH", 540, gy + 95, TEAL, a * (1 - sstep(t, B(3) + 2.3, 0.3)), 24)
        tag(ctx, "NO SHUNT: ALL DARK", 540, gy + 95, RED, a * sstep(t, B(3) + 2.5, 0.3), 24)
    a = bw(t, 4)
    if a > 0:
        highlight(ctx, 540, (SH0 + SH1) / 2, 90, 45, TEAL, a, t)
        tag(ctx, "1 · SHUNT", 760, (SH0 + SH1) / 2, TEAL, a, 24)
        tag(ctx, "FILAMENT", 540, FIL_Y - 75, ORANGE, a * sstep(t, B(4) + 0.8, 0.3), 22)
        tag(ctx, "POST", 360, 1140, INK, a * sstep(t, B(4) + 2.4, 0.3), 20)
        tag(ctx, "POST", 720, 1140, INK, a * sstep(t, B(4) + 2.4, 0.3), 20)
    a = bw(t, 5)
    if a > 0:
        tag(ctx, "INSULATING COATING", 760, (SH0 + SH1) / 2, COAT, a, 20)
        tag(ctx, "CURRENT → FILAMENT", 540, FIL_Y - 75, ORANGE, a * sstep(t, B(5) + 1.2, 0.3), 20)
    a = bw(t, 6)
    if a > 0:
        tag(ctx, "2 · SNAP", 540, FIL_Y - 75, RED, a * sstep(t, B(6) + 1.6, 0.3), 24)
        tag(ctx, "FULL 120 V HERE", 760, (SH0 + SH1) / 2, RED, a * sstep(t, B(6) + 2.6, 0.3), 20)
    a = bw(t, 8)
    if a > 0:
        tag(ctx, "3 · CURRENT TAKES THE SHUNT", 540, 600, TEAL, a, 22)
        tag(ctx, "49 STILL LIT", 540, gy - 125, TEAL, a * sstep(t, B(8) + 2.2, 0.3), 22)
    a = bw(t, 9)
    if a > 0:
        tag(ctx, "A BIT MORE VOLTAGE EACH", 540, gy + 95, ORANGE, a * sstep(t, B(9) + 2.4, 0.3), 22)
    a = win(t, B(11) + 0.2, B(12) + 3, 0.3)
    if a > 0:
        highlight(ctx, 540, (SH0 + SH1) / 2, 90, 45, TEAL, a, t)
        tag(ctx, "SHUNT = STILL LIT", 540, 600, TEAL, a, 26)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    fx, fy, z = cam_track(CAMKEYS, t, move=0.8)
    if t < B(1): z *= 1.0 + 0.08 * ease(clamp(t / B(1)))
    ctx.save()
    ctx.rectangle(0, 178, 1080, 1322); ctx.clip()
    ctx.translate(540, 900); ctx.scale(z, z); ctx.translate(-fx, -fy)
    scene(ctx, t, s)
    labels(ctx, t, s)
    ctx.restore()

SFX = [(0.2, 'pop'), (0.7, 'pop'), (B(1) + 0.7, 'pop'), (B(2) + 0.2, 'pop'), (B(3) + 2.4, 'click'),
       (B(4) + 0.2, 'pop'), (B(5) + 0.2, 'pop'), (B(6) + 1.6, 'click'), (B(6) + 2.6, 'pop'),
       (B(8) + 0.2, 'pop'), (B(9) + 2.4, 'pop'), (B(11) + 0.2, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_zap(ctx, t, lt, a):
    card_frame(ctx, "THE SHUNT, ZOOMED IN", a, "120 V BREAKS THROUGH THE COATING", RED)
    # two posts (vertical), shunt turns between them. Current: UP the left post, ACROSS, DOWN the right post.
    L, R = 380, 700
    setc(ctx, INK, a); ctx.set_line_width(10)
    ctx.move_to(L, 540); ctx.line_to(L, 270); ctx.move_to(R, 540); ctx.line_to(R, 270); ctx.stroke()
    # broken filament stubs at the top
    setc(ctx, INK, a); ctx.set_line_width(4)
    ctx.move_to(L, 270); ctx.line_to(L + 70, 285); ctx.move_to(R, 270); ctx.line_to(R - 70, 285); ctx.stroke()
    text_c(ctx, "BROKEN FILAMENT", 540, 262, 20, RED, True, 1, a)
    burn = sstep(lt, 1.6, 0.8)
    for k in range(4):
        y = 370 + k * 30
        ctx.move_to(L - 18, y + 10); ctx.line_to(R + 18, y)
        setc(ctx, INK, a); ctx.set_line_width(16); ctx.stroke()
        ctx.move_to(L - 18, y + 10); ctx.line_to(R + 18, y)
        setc(ctx, lerpc(COAT, COPPER, burn), a); ctx.set_line_width(10); ctx.stroke()
    # voltage label before the breakdown
    text_c(ctx, "120 V", 540, 345, 30, RED, True, 2, a * (1 - burn))
    if 1.2 < lt < 2.6:
        spark(ctx, 540, 415, a * math.sin(math.pi * (lt - 1.2) / 1.4), t, 70)
    # current dots after the breakdown
    if burn > 0.5:
        path = [(L, 540), (L, 410), (R, 410), (R, 540)]
        for k in range(10):
            u = ((lt * 0.45) + k / 10.0) % 1
            d = u * (130 + 320 + 130)
            if d < 130: x, y = L, 540 - d
            elif d < 450: x, y = L + (d - 130), 410
            else: x, y = R, 410 + (d - 450)
            ctx.arc(x, y, 8, 0, 6.2832); setc(ctx, MUSTARD, a * burn); ctx.fill()
    text_c(ctx, "COATING", 250, 420, 20, COAT, True, 1, a * (1 - burn))
    text_c(ctx, "BRIDGED", 830, 420, 22, TEAL, True, 1, a * burn)

def card_cascade(ctx, t, lt, a):
    card_frame(ctx, "EACH DEAD BULB SPEEDS UP THE NEXT", a, "FEWER BULBS SHARE THE SAME 120 V", ORANGE)
    n = 8
    ndead = 1 + int(min(3, max(0, (lt - 0.6) // 1.2)))
    boost = (ndead - 1) / 3.0
    for i in range(n):
        x = 180 + i * 102; y = 420
        dead = i in (1, 5, 3, 6)[:ndead]
        glow(ctx, x, y - 40, 45 + 30 * boost, 0.0 if dead else a)
        ctx.save(); ctx.translate(x, y - 40); ctx.scale(20, 38); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore()
        fill_stroke(ctx, hexc('#c9cfc9') if dead else lerpc(GLOW, GLOW_H, boost), lw=3, alpha=a)
        rrect(ctx, x - 16, y, 32, 32, 5); fill_stroke(ctx, GREEN, lw=3, alpha=a)
    ctx.move_to(130, 470); ctx.line_to(950, 470); setc(ctx, WIRE, a); ctx.set_line_width(5); ctx.stroke()
    # meter: voltage per working bulb rises
    text_c(ctx, "VOLTS PER WORKING BULB", 400, 528, 20, INK, True, 1, a)
    rrect(ctx, 560, 508, 360, 28, 8); fill_stroke(ctx, PAPER, lw=3, alpha=a)
    w = 360 * (0.45 + 0.17 * boost)
    rrect(ctx, 560, 508, w, 28, 8); fill_stroke(ctx, lerpc(MUSTARD, RED, boost), lw=3, alpha=a)

CARDS = {'zap': card_zap, 'cascade': card_cascade}
