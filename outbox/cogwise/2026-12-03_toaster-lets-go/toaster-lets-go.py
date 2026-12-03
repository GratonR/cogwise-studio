"""Cogwise episode: Your toaster doesn't push the toast up. It just lets go.
One idea: pressing the lever stretches a spring; an electromagnet holds the carriage down; a timer (capacitor filling
through a resistor) cuts the magnet; the spring, loaded by YOUR push, throws the toast up and the switch opens.
(Older toasters: bimetal strip timing; cold kitchen -> first slice darker.)

VIEW (screen coordinates, y grows DOWN): toaster seen from its long side, front wall cut away. The bread slice is seen
face-on, standing on the carriage tray. The mechanism lives in the right-hand compartment: a vertical rail, the
carriage slider on it, a TENSION spring hooked from the top of the rail (fixed anchor, y=790) down to the slider.
Slider DOWN (larger y) = spring LONGER = stretched; the spring pulls the slider UP (toward smaller y).
The electromagnet sits at the bottom of the rail; a steel plate under the slider touches it when the tray is down.
A plastic tab under the slider pushes two contact leaves together when down (power on). The timer board lies under
the bread; its resistor feeds the capacitor; when the capacitor is full the magnet loses power.
The lever handle sticks out of the right end wall, moving with the slider.
"""
import math, cairo
from cogwise.style import *

META = dict(
    slug="toaster-lets-go",
    title="Your toaster doesn't push the toast up. It just lets go 🍞 #Shorts",
    description=("The pop comes from a spring you loaded yourself. A magnet holds it, a timer lets go.\n\n"
                 "#Shorts #howthingswork #toaster #kitchen #cogwise"),
    hashtags=["Shorts", "howthingswork", "toaster", "kitchen", "appliances", "cogwise"],
    sources=[
        "https://home.howstuffworks.com/toaster3.htm",
        "https://electronics.howstuffworks.com/toaster4.htm",
        "https://www.ifixit.com/Guide/2+-+Toasters+-+How+do+they+work-/132261",
        "https://patents.google.com/patent/US6655262B2/en",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("YOUR TOASTER", "Your toaster never pushes the toast up. It just lets go.", None),
    ("THE SECRET", "The pop comes from a spring you loaded yourself when you pressed the lever.", None),
    ("THE CARRIAGE", "Inside, your bread rides on a metal tray that slides on a rail.", None),
    ("1 · THE SPRING", "Push the lever, and the tray drags a spring down, stretched tight.", None),
    ("2 · THE MAGNET", "At the bottom, a steel plate on the tray meets an electromagnet, and sticks.", None),
    ("HEAT ON", "That push also closes a switch, so the wires on both sides glow red.", None),
    ("3 · THE TIMER", "Meanwhile, a capacitor slowly fills through a resistor. That's the timer.", None),
    ("BROWNING KNOB", "Your browning knob just changes that resistor: bigger resistance, slower fill, darker toast.", None),
    ("LET GO", "Once it's full, the circuit cuts the magnet. Nothing holds the tray now.", None),
    ("POP", "The spring snaps back, the toast jumps, and the switch opens, cutting the heat.", None),
    (None, "Older toasters used a metal strip that bends when hot, so in a cold kitchen the first slice came out darker.", 'bimetal'),
    ("PUSH = SPRING", "Your push loads the spring. The toaster only decides when to let go.", None),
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
STEEL = hexc('#cfd5d9'); STEEL_D = hexc('#8f989f'); STEEL_DD = hexc('#5f676d')
CHROME = hexc('#dde3e6'); MICA = hexc('#efe0b8')
BREAD = hexc('#f3dca6'); CRUST = hexc('#c98a3e'); TOAST = hexc('#a8652a'); TOAST_D = hexc('#7a4519')
COPPER = hexc('#c46a2b'); BOARD = hexc('#3f7f5c')
GLOW = hexc('#ff6a2a')

# ---------------------------------------------------------------- geometry
BODY = (180, 760, 900, 1420)          # x0, y0, x1, y1
RAIL_X = 790
ANCH_Y = 790                          # spring anchor (fixed, top of the rail)
UP, DOWN = 985, 1285                  # tray y (= bread bottom) when up / when held down
MAG = (750, 1325, 830, 1390)          # electromagnet box
BREAD_X = (275, 655); BREAD_H = 380
KNOB = (948, 1372)

# ---------------------------------------------------------------- timeline
POP1 = 1.3                            # intro: magnet lets go
PUSH0, PUSHD = B(3) + 0.5, 1.1        # main demo: the push
HELD = PUSH0 + PUSHD                  # plate meets the magnet
KNEE = B(7) + 1.0                     # knob turned: slower fill
FULL = B(8) + 0.8                     # capacitor full
MAG_OFF = B(8) + 2.4                  # circuit cuts the magnet
POP2 = MAG_OFF + 0.05

def _pop(t, t0):
    """tray y after release at t0: fast rise with a small overshoot and settle."""
    u = t - t0
    if u <= 0: return DOWN
    if u < 0.22: return DOWN - (DOWN - UP + 25) * ease(u / 0.22)
    return UP - 25 * math.exp(-(u - 0.22) * 9) * math.cos((u - 0.22) * 22)

def tray_y(t):
    if t < POP1: return DOWN
    if t < PUSH0: return _pop(t, POP1)
    if t < MAG_OFF: return UP + (DOWN - UP) * ramp(t, PUSH0, PUSHD)
    return _pop(t, POP2)

def magnet_on(t):
    return t < POP1 or HELD <= t < MAG_OFF

def switch_closed(t):
    return tray_y(t) >= DOWN - 6

# capacitor fill (0..1)
_S1 = 1.0 / ((KNEE - HELD) + 0.6 * (FULL - KNEE))   # slope before the knee
def cap_fill(t):
    if t < POP1: return 0.8 + 0.2 * clamp(t / (POP1 - 0.05))
    if t < HELD: return 0.0
    if t < KNEE: return _S1 * (t - HELD)
    if t < MAG_OFF: return min(1.0, _S1 * (KNEE - HELD) + 0.6 * _S1 * (t - KNEE))
    return 0.0

def heat(t):
    if t < POP1 + 0.1: return 1.0 * (1 - ramp(t, POP1, 0.5))
    return ramp(t, HELD, 0.9) * (1 - ramp(t, POP2, 0.6))

def brown(t):
    if t < B(1): return 0.55
    if t < B(2): return 0.55 - 0.45 * ramp(t, B(1) + 0.2, 1.2)     # fresh slice for the demo
    if t < HELD: return 0.1
    return 0.1 + 0.75 * clamp((t - HELD) / (POP2 - HELD))

def knob_ang(t):
    return -0.9 + 1.4 * ramp(t, B(7) + 0.4, 0.8)      # clockwise toward DARK

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    s['y'] = tray_y(t); s['mag'] = 1.0 if magnet_on(t) else 0.0
    s['sw'] = switch_closed(t); s['cap'] = cap_fill(t); s['heat'] = heat(t); s['brown'] = brown(t)
    s['knob'] = knob_ang(t)
    s['intro'] = win(t, 0.3, B(1) + 0.1, 0.3)
    for i, k in enumerate(['hook', 'secret', 'carr', 'spring', 'magnet', 'heatb', 'timer', 'knobb',
                           'letgo', 'pop', 'card', 'recap']):
        s[k] = bw(t, i)
    return s

# ---------------------------------------------------------------- parts
def body_back(ctx, s):
    x0, y0, x1, y1 = BODY
    # feet
    for fx in (230, 850):
        rrect(ctx, fx - 30, y1 - 10, 60, 32, 8); fill_stroke(ctx, INK2, lw=4)
    # shell (back wall seen through the cut)
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 46); fill_stroke(ctx, CHROME, lw=6)
    rrect(ctx, x0 + 22, y0 + 22, x1 - x0 - 44, y1 - y0 - 44, 30); fill_stroke(ctx, FILL2, lw=3)
    # compartment wall between bread chamber and mechanism
    ctx.move_to(712, y0 + 22); ctx.line_to(712, y1 - 22); setc(ctx, INK2); ctx.set_line_width(4); ctx.stroke()
    # slot on top
    rrect(ctx, BREAD_X[0] - 20, y0 - 6, BREAD_X[1] - BREAD_X[0] + 40, 16, 6); fill_stroke(ctx, INK, lw=2)
    # lever slot in the right end wall
    rrect(ctx, x1 - 10, UP - 30, 18, DOWN - UP + 60, 8); fill_stroke(ctx, INK, lw=2)

def elements(ctx, t, s):
    # mica panel with zig-zag nichrome wire, behind the bread
    rrect(ctx, 215, 820, 480, 450, 12); fill_stroke(ctx, MICA, lw=3)
    h = s['heat']
    col = lerpc(STEEL_DD, GLOW, h)
    for k in range(9):
        x = 240 + k * 54
        ctx.move_to(x, 840)
        for j in range(1, 15):
            ctx.line_to(x + (14 if j % 2 else -14) * 0 + (9 if j % 2 else -9), 840 + j * 29)
        if h > 0.05:
            setc(ctx, GLOW, 0.35 * h); ctx.set_line_width(14); ctx.stroke_preserve()
        setc(ctx, col); ctx.set_line_width(4); ctx.stroke()

def bread(ctx, t, s):
    y = s['y']; x0, x1 = BREAD_X; top = y - BREAD_H
    b = s['brown']
    face = lerpc(BREAD, TOAST, clamp(b * 1.2)) if b < 0.83 else lerpc(TOAST, TOAST_D, (b - 0.83) / 0.17)
    # slice shape: square bottom, domed top
    ctx.move_to(x0, y); ctx.line_to(x0, top + 90)
    ctx.curve_to(x0 - 30, top + 10, x0 + 70, top - 20, (x0 + x1) / 2, top + 4)
    ctx.curve_to(x1 - 70, top - 20, x1 + 30, top + 10, x1, top + 90)
    ctx.line_to(x1, y); ctx.close_path()
    setc(ctx, lerpc(CRUST, TOAST_D, b)); ctx.fill_preserve(); setc(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    # crumb
    ctx.move_to(x0 + 22, y - 18); ctx.line_to(x0 + 22, top + 100)
    ctx.curve_to(x0 + 4, top + 36, x0 + 80, top + 14, (x0 + x1) / 2, top + 26)
    ctx.curve_to(x1 - 80, top + 14, x1 - 4, top + 36, x1 - 22, top + 100)
    ctx.line_to(x1 - 22, y - 18); ctx.close_path()
    setc(ctx, face); ctx.fill()
    for i in range(14):
        px = x0 + 50 + (i * 97) % (x1 - x0 - 100); py = top + 80 + (i * 61) % (BREAD_H - 120)
        ctx.arc(px, py, 4 + i % 3, 0, 2 * math.pi); setc(ctx, lerpc(face, INK, 0.18)); ctx.fill()

def tray(ctx, s):
    y = s['y']
    rrect(ctx, 250, y - 2, RAIL_X - 250, 14, 6); fill_stroke(ctx, STEEL_D, lw=3)
    for x in (300, 450, 600):
        ctx.move_to(x, y); ctx.line_to(x - 12, y - 40); setc(ctx, STEEL_DD); ctx.set_line_width(5); ctx.stroke()

def rail(ctx):
    ctx.rectangle(RAIL_X - 7, ANCH_Y - 10, 14, MAG[1] - ANCH_Y + 10); fill_stroke(ctx, STEEL, lw=3)
    ctx.arc(RAIL_X, ANCH_Y, 12, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=3)

def spring(ctx, s):
    y0, y1 = ANCH_Y + 10, s['y'] - 38
    n = 14
    hi = max(s['spring'], s['secret'], s['pop'] * 0.0)
    col = lerpc(TEAL, RED, 0.0)
    ctx.move_to(RAIL_X, y0)
    for i in range(1, n):
        y = y0 + (y1 - y0) * i / n
        ctx.line_to(RAIL_X + (22 if i % 2 else -22), y)
    ctx.line_to(RAIL_X, y1)
    setc(ctx, INK); ctx.set_line_width(9); ctx.stroke_preserve()
    setc(ctx, col); ctx.set_line_width(5); ctx.stroke()

def slider(ctx, s):
    y = s['y']
    # plastic tab that closes the switch
    ctx.rectangle(730, y + 8, 18, 34); fill_stroke(ctx, MUSTARD, lw=3)
    rrect(ctx, RAIL_X - 28, y - 38, 56, 70, 8); fill_stroke(ctx, STEEL_D, lw=4)
    # steel plate under it
    rrect(ctx, RAIL_X - 34, y + 30, 68, 12, 3); fill_stroke(ctx, STEEL_DD, lw=3)
    # lever stem + handle (outside the right end wall)
    ctx.rectangle(RAIL_X + 28, y - 9, BODY[2] - RAIL_X - 18, 18); fill_stroke(ctx, STEEL_D, lw=3)
    rrect(ctx, BODY[2] + 8, y - 22, 86, 44, 14); fill_stroke(ctx, INK2, lw=4)

def magnet(ctx, t, s):
    x0, y0, x1, y1 = MAG
    on = s['mag']
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 6); fill_stroke(ctx, STEEL_DD, lw=4)
    coil = lerpc(STEEL_D, COPPER, on)
    for k in range(6):
        yy = y0 + 10 + k * 9
        ctx.move_to(x0 + 6, yy); ctx.line_to(x1 - 6, yy + 4)
        setc(ctx, coil); ctx.set_line_width(6); ctx.stroke()
    if on > 0:
        p = 0.5 + 0.5 * math.sin(t * 6)
        for k, r in enumerate((26, 44)):
            ctx.save(); ctx.translate((x0 + x1) / 2, y0); ctx.scale(1.6, 0.6)
            ctx.arc(0, 0, r + 4 * p, math.pi, 2 * math.pi); ctx.restore()
            setc(ctx, RED, 0.35 * on); ctx.set_line_width(3); ctx.stroke()

def contacts(ctx, s):
    closed = s['sw']
    # two leaves: fixed lower leaf, upper leaf pushed down by the tab
    ctx.move_to(685, 1345); ctx.line_to(745, 1345); setc(ctx, COPPER); ctx.set_line_width(6); ctx.stroke()
    ye = 1333 if not closed else 1342
    ctx.move_to(685, 1318); ctx.line_to(745, ye + 0); setc(ctx, COPPER); ctx.set_line_width(6); ctx.stroke()
    for xx, yy in ((685, 1318), (685, 1345)):
        ctx.arc(xx, yy, 6, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=2)

def board(ctx, t, s):
    rrect(ctx, 250, 1305, 440, 92, 8); fill_stroke(ctx, BOARD, lw=4)
    # traces
    setc(ctx, MUSTARD, 0.8); ctx.set_line_width(3)
    ctx.move_to(300, 1352); ctx.line_to(395, 1352); ctx.stroke()
    ctx.move_to(485, 1352); ctx.line_to(560, 1352); ctx.stroke()
    ctx.move_to(620, 1352); ctx.line_to(690, 1352); ctx.line_to(750, 1360); ctx.stroke()
    # resistor (zig-zag body)
    rrect(ctx, 395, 1336, 90, 32, 10); fill_stroke(ctx, MICA, lw=3)
    for k in range(4):
        ctx.rectangle(410 + k * 18, 1338, 6, 28); setc(ctx, [RED, INK, MUSTARD, TEAL][k]); ctx.fill()
    # capacitor: can with a fill gauge
    cx, cy0, cy1 = 590, 1318, 1388
    rrect(ctx, cx - 28, cy0, 56, cy1 - cy0, 10); fill_stroke(ctx, CREAM, lw=4)
    f = s['cap']
    if f > 0:
        h = (cy1 - cy0 - 8) * f
        rrect(ctx, cx - 22, cy1 - 4 - h, 44, h, 6); setc(ctx, TEAL); ctx.fill()
    ctx.move_to(cx - 28, cy0 + 12); ctx.line_to(cx + 28, cy0 + 12); setc(ctx, INK); ctx.set_line_width(2); ctx.stroke()
    # browning knob on the end wall, wired to the resistor
    kx, ky = KNOB
    ctx.arc(kx, ky, 32, 0, 2 * math.pi); fill_stroke(ctx, INK2, lw=4)
    a = s['knob'] - math.pi / 2
    ctx.move_to(kx, ky); ctx.line_to(kx + 26 * math.cos(a), ky + 26 * math.sin(a))
    setc(ctx, CREAM); ctx.set_line_width(6); ctx.stroke()

def overlays(ctx, t, s):
    y = s['y']
    a = s['intro']
    if a > 0:
        tag(ctx, "IT JUST LETS GO", 400, 540, RED, a, 30)
    a = s['secret']
    if a > 0:
        highlight(ctx, RAIL_X, (ANCH_Y + y) / 2, 50, (y - ANCH_Y) / 2 + 20, TEAL, a, t)
        tag(ctx, "SPRING", 860, 690, TEAL, a, 26)
        straight_arrow(ctx, 990, y - 150, 990, y - 40, RED, a, lw=8, head=14)
        tag(ctx, "YOUR PUSH", 985, 790, RED, a, 24)
    a = s['carr']
    if a > 0:
        highlight(ctx, 500, y + 5, 270, 30, MUSTARD, a, t)
        tag(ctx, "TRAY", 470, 1120, INK, a, 26)
        tag(ctx, "RAIL", 650, 1220, INK, a, 26)
    a = s['spring']
    if a > 0:
        highlight(ctx, RAIL_X, (ANCH_Y + y) / 2, 50, (y - ANCH_Y) / 2 + 20, TEAL, a, t)
        tag(ctx, "1 · SPRING", 860, 690, TEAL, a, 26)
        push = win(t, PUSH0 - 0.4, HELD + 0.4, 0.2)
        straight_arrow(ctx, 1030, y - 140, 1030, y - 40, RED, a * push, lw=8, head=14)
        tag(ctx, "STRETCHED", 985, 1010, TEAL, a * ramp(t, HELD - 0.2, 0.4), 24)
    a = s['magnet']
    if a > 0:
        highlight(ctx, RAIL_X, MAG[1] + 10, 70, 45, RED, a, t)
        tag(ctx, "2 · ELECTROMAGNET", 690, 1460, RED, a, 24)
        tag(ctx, "STEEL PLATE", 640, 1262, INK, a, 22)
    a = s['heatb']
    if a > 0:
        tag(ctx, "SWITCH", 640, 1260, INK, a, 22)
        for k, x in enumerate((240, 690)):
            d = 1 if k == 0 else -1
            for yy in (950, 1100):
                wavy_arrow(ctx, x, yy, x + d * 50, yy, t, RED, a, amp=6, wl=24, lw=4, head=9)
        tag(ctx, "WIRES GLOW RED", 460, 790, RED, a, 26)
    a = s['timer']
    if a > 0:
        highlight(ctx, 500, 1352, 130, 55, TEAL, a, t)
        tag(ctx, "3 · TIMER", 470, 1230, TEAL, a, 26)
        tag(ctx, "RESISTOR", 400, 1450, INK, a, 22)
        tag(ctx, "CAPACITOR", 600, 1450, TEAL, a, 22)
    a = s['knobb']
    if a > 0:
        highlight(ctx, KNOB[0], KNOB[1], 48, 48, MUSTARD, a, t)
        tag(ctx, "SLOWER FILL = DARKER", 700, 1230, INK, a * ramp(t, B(7) + 1.2, 0.4), 22)
        tag(ctx, "KNOB", 950, 1450, INK, a, 22)
    a = s['letgo']
    if a > 0:
        tag(ctx, "CAPACITOR FULL", 470, 1230, TEAL, a, 24)
        tag(ctx, "MAGNET OFF", 690, 1460, RED, a * ramp(t, MAG_OFF - 0.2, 0.3), 24)
    a = s['pop']
    if a > 0:
        tag(ctx, "SPRING SNAPS BACK", 860, 690, TEAL, a, 24)
        tag(ctx, "SWITCH OPEN · HEAT OFF", 470, 1230, INK, a, 22)
    a = s['recap']
    if a > 0:
        tag(ctx, "YOUR PUSH = SPRING", 860, 690, TEAL, a, 24)
        tag(ctx, "TOASTER = LET GO", 600, 1460, RED, a, 24)

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    s = state(t)
    body_back(ctx, s)
    elements(ctx, t, s)
    rail(ctx)
    spring(ctx, s)
    contacts(ctx, s)
    magnet(ctx, t, s)
    board(ctx, t, s)
    bread(ctx, t, s)
    tray(ctx, s)
    slider(ctx, s)
    overlays(ctx, t, s)

CAMKEYS = [(0, 600, 1060, 1.15), (B(1), 680, 1040, 1.2), (B(2), 580, 1080, 1.2), (B(3), 680, 1060, 1.2),
           (B(4), 760, 1250, 1.3), (B(5), 580, 1080, 1.15), (B(6), 600, 1250, 1.3), (B(7), 720, 1250, 1.3),
           (B(8), 600, 1060, 1.15), (B(11), 600, 1060, 1.15)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

def draw_hud(ctx, t, E):
    pop_word(ctx, "POP!", t - POP1, 1.0, RED, cx=820, cy=300, size=120)
    pop_word(ctx, "POP!", t - POP2, 1.1, RED, cx=820, cy=300, size=120)

SFX = [(0.3, 'pop'), (POP1, 'click'), (B(1) + 0.3, 'pop'), (B(2) + 0.3, 'pop'), (B(3) + 0.3, 'pop'),
       (HELD, 'click'), (B(4) + 0.3, 'pop'), (B(5) + 0.3, 'pop'), (B(6) + 0.3, 'pop'), (B(7) + 0.3, 'pop'),
       (POP2, 'click'), (B(9) + 0.3, 'pop'), (B(11) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- card: bimetal timing (older toasters)
BRASS = hexc('#e0b04a')
def card_bimetal(ctx, t, lt, a):
    card_frame(ctx, "OLDER TOASTERS · BIMETAL STRIP", a, "COLD KITCHEN = LONGER WAIT = DARKER", RED)
    # strip clamped at the left, steel on top, brass under: brass expands more -> the strip curls UP
    k = ease(clamp((lt - 0.4) / 2.2))
    x0, y0, L = 200, 430, 420
    ctx.rectangle(x0 - 40, y0 - 40, 40, 80); fill_stroke(ctx, STEEL_DD, lw=3, alpha=a)
    R = 1e9 if k < 1e-3 else L / (0.7 * k)          # bend radius, centre ABOVE the strip (y smaller)
    def pt(u, off):
        if k < 1e-3: return (x0 + u * L, y0 + off)
        th = u * L / R
        cx, cy = x0, y0 - R
        r = R - off                                      # off>0 = lower layer (further from the centre)
        return (cx + r * math.sin(th), cy + r * math.cos(th))
    for off0, off1, col in ((-12, 0, STEEL), (0, 12, BRASS)):
        pts = [pt(i / 30, off0) for i in range(31)] + [pt(i / 30, off1) for i in range(30, -1, -1)]
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.close_path(); fill_stroke(ctx, col, lw=3, alpha=a)
    text_c(ctx, "STEEL", x0 + 110, y0 - 30 - 40 * k, 22, INK, True, 1, a)
    text_c(ctx, "BRASS (expands more)", x0 + 200, y0 + 52, 22, INK, True, 1, a)
    # heat from below
    for xx in (300, 420):
        wavy_arrow(ctx, xx, 540, xx, 470, lt, RED, a * 0.8, amp=6, wl=22, lw=4, head=9)
    # latch at the tip: the bent strip lifts it -> release
    tip = pt(1.0, 0)
    tripped = k > 0.95
    lx, ly = 740, 322
    ctx.save(); ctx.translate(lx, ly); ctx.rotate(0.22 * ramp(lt, 2.4, 0.3))
    rrect(ctx, -160, -10, 175, 20, 8); fill_stroke(ctx, RED, lw=3, alpha=a); ctx.restore()
    ctx.arc(lx, ly, 9, 0, 2 * math.pi); fill_stroke(ctx, STEEL_DD, lw=2, alpha=a)
    text_c(ctx, "LATCH", lx - 40, ly - 34, 24, RED, True, 1, a)
    if tripped:
        text_c(ctx, "RELEASED", lx + 20, ly + 70, 26, RED, True, 1, a)
    # thermometer: the strip must reach the same temperature, from a colder start
    thermometer(ctx, 900, 360, 0.2 + 0.7 * k, a, RED, 150)

CARDS = {'bimetal': card_bimetal}
