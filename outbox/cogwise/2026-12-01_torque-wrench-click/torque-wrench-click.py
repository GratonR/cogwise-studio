"""Cogwise episode: This wrench gives way on purpose the moment your bolt is tight (click-type torque wrench).
One idea: the click is the head breaking over on purpose. A coil spring pushes a plunger that traps a small
square block (pawl / tilt block) against the inner end of the head's arm. Below the setting the spring holds
the block straight; at the setting the block tips, the head swings on its pin and the arm smacks the tube.

VIEW (screen coordinates, y grows DOWN): the wrench lies flat, seen from above, head on the LEFT, handle on
the RIGHT, tube cut open lengthwise. The user pulls the handle DOWN (screen) = clockwise around the nut =
tightening a right-hand thread seen from the outside of the wheel.
Everything is drawn in the TUBE's frame (tube fixed). The nut resists, so relative to the tube the head turns
the other way: counter-clockwise on screen = NEGATIVE angle in cairo (y down). Its socket (left of the pin)
dips DOWN, its arm end (right of the pin) rises UP until it hits the top inner wall: that hit is the click.
The block, trapped between the arm end (left) and the plunger (right), tips CLOCKWISE on screen, rolling on its
upper right corner (its left side rises with the arm) and pushes the plunger a little to the right (more spring squeeze).
"""
import math, cairo
from cogwise.style import *

META = dict(
    slug="torque-wrench-click",
    title="This wrench gives way on purpose the moment your bolt is tight 🔧 #Shorts",
    description=("The click is the head tipping over on purpose: a spring, a tiny block, and a pin.\n\n"
                 "#Shorts #howthingswork #torquewrench #tools #cogwise"),
    hashtags=["Shorts", "howthingswork", "torquewrench", "tools", "mechanic", "cogwise"],
    sources=[
        "https://largiader.com/articles/kiat/tegger/",
        "https://www.parktool.com/en-int/blog/repair-help/torque-wrench-use-and-care",
        "https://patents.google.com/patent/US7174818",
        "https://stahlwille.com/en_us/news/clicking-systems-for-torque-wrenches/43112597",
        "https://saabwisonline.com/9-5-9600/1999/7-suspension-wheels/wheels-and-tyres/technical-data/tightening-torque",
        "https://www.tirerack.com/wheels/tech/techpage.jsp?techid=107",
    ],
)

def _d(c): return round(0.40 * len(c.split()) + 0.5, 1)

_B = [
    ("IT GIVES WAY ON PURPOSE", "This torque wrench gives way on purpose the moment your bolt is tight.", None),
    ("THE CLICK", "That click is its head tipping over and hitting the inside of the tube.", None),
    ("A PIN AND AN ARM", "Inside, the head swings on a pin, with a short arm reaching into the tube.", None),
    ("1 · THE SPRING", "Behind it, a big coil spring pushes a steel plunger toward that arm.", None),
    ("2 · THE BLOCK", "Trapped between the two sits a small square block, held perfectly straight.", None),
    ("3 · THE GRIP", "Twisting the grip screws in and squeezes the spring harder. That's your setting.", None),
    (None, "Winter tires going on? Many cars want about one hundred ten newton meters, eighty foot-pounds.", 'wheel'),
    ("PULL", "Now pull. The nut resists, and the arm leans harder and harder on the block.", None),
    ("THE SPRING WINS", "Below the setting, the spring wins, and nothing moves.", None),
    ("CLICK!", "At the setting, the block tips over, the arm swings free, and smacks the tube: click.", None),
    ("ONLY A SIGNAL", "That's only a signal: keep pulling, and the nut keeps getting tighter.", None),
    ("SPRING = LIMIT", "A spring sets the limit, a little block gives way, and the click says stop.", None),
]
BEATS = [dict(dur=_d(c), title=ti, caption=c, card=k) for ti, c, k in _B]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)

ANCHOR = (540, 1460)

# ---------------------------------------------------------------- palette
STEEL = hexc('#cfd5d9'); STEEL_D = hexc('#8f989f'); STEEL_DD = hexc('#5f676d')
CAVITY = hexc('#f4efe4'); GRIP_C = hexc('#3a3a40'); SPRING_C = hexc('#2f7f9e')

# ---------------------------------------------------------------- geometry
CY = 900                      # wrench axis
TUBE0, TUBE1 = 300, 1010      # tube ends (x)
T_OUT = 70                    # outer half height
T_IN = 54                     # inner half height  -> inner walls at CY-44 / CY+44
PIN = (360, CY)               # head pivot pin
SOCK = (170, CY)              # socket / nut centre
ARM_END = 530                 # x of the arm's inner end (at rest)
ARM_H = 20                    # half thickness of the arm
BLK_W, BLK_H = 60, 50         # tilt block
PL0 = ARM_END + BLK_W         # plunger left face (at rest) = 584
PL_W = 70
SEAT0 = 930                   # spring seat (adjuster) x at the lowest setting
GRIP0 = 800                   # grip sleeve starts here
# max head angle: arm end top touches the top inner wall
TH_MAX = math.asin((T_IN - ARM_H) / (ARM_END - PIN[0]))   # ~0.16 rad ~ 9 deg (exaggerated for clarity)

# The whole wrench is drawn in "design" coordinates (horizontal, head left) and turned a quarter turn
# CLOCKWISE onto the portrait screen: head at the TOP, handle at the BOTTOM. A rotation keeps the sense of
# turning, so "pull" (design: down) becomes "pull to the LEFT" on screen = still clockwise around the nut.
#   screen_x = 540 - K*(y - CY) ; screen_y = Y0 + K*(x - X0)   -> design "above the tube" = screen RIGHT
K, X0, Y0 = 1.12, 80, 360
def SY(x): return Y0 + K * (x - X0)
def to_screen(ctx):
    ctx.translate(540, Y0); ctx.scale(K, K); ctx.rotate(math.pi / 2); ctx.translate(-X0, -CY)
RX, LX = 800, 260      # tag columns: right of the tube / left of the tube

def ramp(t, a, d): return ease(clamp((t - a) / d))

# ---------------------------------------------------------------- state
def state(t):
    s = {}
    # tip 0..1 : 0 = block straight, 1 = block tipped, arm against the wall
    k1 = ramp(t, 0.7, 0.18) * (1 - ramp(t, 2.3, 0.4))                         # hook demo
    k2 = ramp(t, B(1) + 1.6, 0.18) * (1 - ramp(t, B(2) + 0.1, 0.5))          # "that click is its head"
    k3 = ramp(t, B(9) + 1.5, 0.18) * (1 - ramp(t, B(11) + 0.1, 0.6))         # the real click, held through b10
    s['tip'] = max(k1, k2, k3)
    s['click_t'] = [0.75, B(1) + 1.65, B(9) + 1.55]
    # setting: 0 = lowest, 1 = set (spring squeezed)
    s['set'] = 0.0 if t < B(5) else ramp(t, B(5) + 0.4, 2.4)
    s['grip_spin'] = (clamp((t - B(5) - 0.4) / 2.4) if t >= B(5) else 0.0) * 6.0
    # pull force 0..1 (arrow at the handle)
    s['pull'] = max(win(t, 0.25, 2.5, 0.25),
                    win(t, B(1) + 0.4, B(2) + 0.2, 0.3),
                    ramp(t, B(7) + 0.3, 2.4) * (1 - ramp(t, B(11) + 0.1, 0.5)) if t >= B(7) else 0.0)
    # leaning force of the arm on the block (grows while pulling, before the click)
    s['lean'] = (ramp(t, B(7) + 0.6, 2.2) * (1 - s['tip'])) if B(7) <= t < B(10) else 0.0
    s['intro'] = win(t, 0.3, B(1), 0.3)
    s['b1'] = bw(t, 1)
    s['pin'] = bw(t, 2)
    s['spring'] = bw(t, 3)
    s['block'] = bw(t, 4)
    s['grip'] = bw(t, 5)
    s['pullb'] = bw(t, 7)
    s['wins'] = bw(t, 8)
    s['click'] = bw(t, 9)
    s['signal'] = bw(t, 10)
    s['recap'] = bw(t, 11)
    return s

def geom(s):
    """Head angle (cairo, negative = counter-clockwise on screen), block angle, plunger push, seat x."""
    tip = s['tip']
    th = -TH_MAX * tip
    rise = (ARM_END - PIN[0]) * math.sin(-th)           # how much the arm end went UP (px)
    phi = math.radians(50) * tip                        # block tips clockwise on screen (left side up)
    push = 10 * math.sin(math.pi * tip) + 4 * tip       # plunger pushed right while the block rolls over
    seat = SEAT0 - 80 * s['set']
    return th, rise, phi, push, seat

# ---------------------------------------------------------------- parts
def tube(ctx, s):
    # outer tube (steel), cut open from x 400 to GRIP0 so we see inside
    rrect(ctx, TUBE0, CY - T_OUT, TUBE1 - TUBE0, 2 * T_OUT, 14); fill_stroke(ctx, STEEL, lw=5)
    ctx.rectangle(TUBE0 + 4, CY - T_IN, TUBE1 - TUBE0 - 8, 2 * T_IN); setc(ctx, CAVITY); ctx.fill()
    for y in (CY - T_IN, CY + T_IN):
        ctx.move_to(TUBE0 + 4, y); ctx.line_to(TUBE1 - 4, y); setc(ctx, INK); ctx.set_line_width(3); ctx.stroke()
    # hatching on the cut walls
    for x in range(TUBE0 + 20, TUBE1 - 10, 22):
        for y0 in (CY - T_OUT, CY + T_IN):
            ctx.move_to(x, y0 + 12); ctx.line_to(x + 10, y0 + 2)
            setc(ctx, STEEL_D, 0.8); ctx.set_line_width(2); ctx.stroke()

def spring(ctx, x0, x1, s):
    n = 11
    amp = T_IN - 8
    ctx.move_to(x0, CY)
    for i in range(n * 2 + 1):
        x = x0 + (x1 - x0) * i / (n * 2)
        y = CY + (amp if i % 2 else -amp) if 0 < i < n * 2 else CY
        ctx.line_to(x, y)
    col = lerpc(SPRING_C, RED, 0.6 * s['set'] * s['grip'])
    setc(ctx, INK); ctx.set_line_width(11); ctx.stroke_preserve()
    setc(ctx, col); ctx.set_line_width(6); ctx.stroke()

def internals(ctx, t, s):
    th, rise, phi, push, seat = geom(s)
    # adjuster screw + seat (moves left when the grip is twisted)
    ctx.rectangle(seat, CY - 36, TUBE1 - 10 - seat, 72); fill_stroke(ctx, STEEL_D, lw=4)
    for x in range(int(seat) + 8, TUBE1 - 14, 12):
        ctx.move_to(x, CY - 36); ctx.line_to(x - 6, CY + 36); setc(ctx, STEEL_DD, 0.8); ctx.set_line_width(2); ctx.stroke()
    rrect(ctx, seat - 14, CY - T_IN + 4, 18, 2 * T_IN - 8, 4); fill_stroke(ctx, STEEL, lw=4)
    # plunger
    px = PL0 + push
    spring(ctx, px + PL_W, seat - 14, s)
    rrect(ctx, px, CY - 40, PL_W, 80, 8); fill_stroke(ctx, lerpc(STEEL, MUSTARD, max(s['spring'], 0) * 0.8), lw=4)
    # tilt block: rolls on its upper right corner (which stays against the plunger); phi > 0 = clockwise
    # on screen, so its left side (pushed by the arm end) rises
    ctx.save(); ctx.translate(px, CY - BLK_H / 2); ctx.rotate(phi)
    rrect(ctx, -BLK_W, 0, BLK_W, BLK_H, 5)
    fill_stroke(ctx, lerpc(STEEL_D, RED, max(s['block'], s['click'], s['wins']) * 0.85), lw=4)
    ctx.restore()

def head(ctx, t, s):
    th, rise, phi, push, seat = geom(s)
    ctx.save(); ctx.translate(*PIN); ctx.rotate(th); ctx.translate(-PIN[0], -PIN[1])
    # arm inside the tube, from the head to ARM_END
    rrect(ctx, PIN[0] - 40, CY - ARM_H, ARM_END - PIN[0] + 40, 2 * ARM_H, 6)
    fill_stroke(ctx, lerpc(STEEL_D, MUSTARD, s['pin']), lw=4)
    # neck + head outside the tube
    ctx.move_to(SOCK[0] + 30, CY - 62); ctx.line_to(TUBE0 + 4, CY - 36); ctx.line_to(TUBE0 + 4, CY + 36)
    ctx.line_to(SOCK[0] + 30, CY + 62); ctx.close_path(); fill_stroke(ctx, STEEL, lw=5)
    ctx.arc(SOCK[0], SOCK[1], 100, 0, 2 * math.pi); fill_stroke(ctx, STEEL, lw=5)
    ctx.arc(SOCK[0], SOCK[1], 72, 0, 2 * math.pi); fill_stroke(ctx, STEEL_D, lw=4)
    # nut (hex) in the socket
    ctx.save(); ctx.translate(*SOCK)
    for i in range(6):
        a = math.pi / 6 + i * math.pi / 3
        (ctx.move_to if i == 0 else ctx.line_to)(48 * math.cos(a), 48 * math.sin(a))
    ctx.close_path(); fill_stroke(ctx, MUSTARD, lw=4)
    ctx.arc(0, 0, 18, 0, 2 * math.pi); fill_stroke(ctx, STEEL_D, lw=3)
    ctx.restore()
    ctx.restore()
    # pivot pin (fixed in the tube)
    ctx.arc(PIN[0], PIN[1], 13, 0, 2 * math.pi); fill_stroke(ctx, RED if s['pin'] > 0 else STEEL_DD, lw=4)

def grip(ctx, t, s):
    a = 0.82
    rrect(ctx, GRIP0, CY - 84, TUBE1 + 40 - GRIP0, 168, 26); setc(ctx, GRIP_C, a); ctx.fill_preserve()
    setc(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    # see-through window in the grip
    # knurl stripes that scroll when the grip is twisted
    off = (s['grip_spin'] * 40) % 24
    for i in range(-1, 11):
        x = GRIP0 + 30 + i * 24 + off
        if GRIP0 + 20 < x < TUBE1 + 30:
            for y0, y1 in ((CY - 80, CY - 58), (CY + 58, CY + 80)):
                ctx.move_to(x, y0); ctx.line_to(x - 8, y1); setc(ctx, CREAM, 0.6); ctx.set_line_width(3); ctx.stroke()

def draw_set(ctx):
    pass

def forces(ctx, t, s):
    th, rise, phi, push, seat = geom(s)
    pa = s['pull']
    if pa > 0:
        L = 60 + 110 * pa
        straight_arrow(ctx, 880, CY + 100, 880, CY + 100 + L, RED, min(1, pa * 1.5), lw=10, head=18)
    la = s['lean']
    if la > 0:
        straight_arrow(ctx, ARM_END - 18, CY + 10, ARM_END - 18, CY - 20 - 50 * la, RED, la, lw=7, head=13)
    sa = max(s['spring'], s['wins'])
    if sa > 0:
        straight_arrow(ctx, PL0 + PL_W + 70, CY - 112, PL0 + 10, CY - 112, TEAL, sa, lw=8, head=16)
    ga = s['grip']
    if ga > 0:
        straight_arrow(ctx, seat + 60, CY + 112, seat - 10, CY + 112, TEAL, ga, lw=7, head=14)

def overlays(ctx, t, s):
    """Tags, in SCREEN coordinates (drawn after the rotated wrench)."""
    pa = s['pull']
    if pa > 0:
        tag(ctx, "PULL", 540 - K * (100 + 60 + 110 * pa) - 70, SY(880), RED, min(1, pa * 1.5), 26)
    a = s['intro']
    if a > 0:
        tag(ctx, "TORQUE WRENCH", RX, SY(700), INK, a, 28)
    a = s['b1']
    if a > 0:
        tag(ctx, "HEAD TIPS", LX, SY(170), RED, a, 24)
        tag(ctx, "HITS THE TUBE", RX, SY(ARM_END - 30), RED, a, 24)
    a = s['pin']
    if a > 0:
        tag(ctx, "PIVOT PIN", LX, SY(PIN[0]), RED, a, 24)
        tag(ctx, "ARM", RX, SY(450), INK, a, 24)
    a = s['spring']
    if a > 0:
        tag(ctx, "1 · COIL SPRING", LX, SY(760), TEAL, a, 24)
        tag(ctx, "PLUNGER", RX, SY(PL0 + 35), INK, a, 24)
    a = s['block']
    if a > 0:
        tag(ctx, "2 · BLOCK", LX, SY(ARM_END + 30), RED, a, 26)
    a = s['grip']
    if a > 0:
        tag(ctx, "3 · TWIST THE GRIP", LX + 20, SY(1000), INK, a, 24)
        tag(ctx, "MORE SQUEEZE", RX, SY(780), TEAL, a * s['set'], 24)
    a = s['pullb']
    if a > 0:
        tag(ctx, "ARM PUSHES", RX + 20, SY(ARM_END - 70), RED, a * s['lean'], 24)
    a = s['wins']
    if a > 0:
        tag(ctx, "SPRING WINS", RX, SY(700), TEAL, a, 24)
        tag(ctx, "BLOCK STAYS STRAIGHT", LX + 30, SY(ARM_END + 30), INK, a, 22)
    a = s['click']
    if a > 0:
        tag(ctx, "BLOCK TIPS", LX, SY(ARM_END + 40), RED, a * s['tip'], 24)
        tag(ctx, "ARM HITS THE TUBE", RX - 20, SY(ARM_END - 90), RED, a * s['tip'], 24)
    a = s['signal']
    if a > 0:
        tag(ctx, "STILL TIGHTENING", RX, SY(170) - 140, RED, a, 24)
    a = s['recap']
    if a > 0:
        tag(ctx, "SPRING = LIMIT", LX, SY(760), TEAL, a, 24)
        tag(ctx, "BLOCK GIVES WAY", RX, SY(ARM_END + 30), RED, a, 24)
        tag(ctx, "CLICK = STOP", RX, SY(250), INK, a, 24)

def marks(ctx, t, s):
    """Highlights + the 'still tightening' arrow, in DESIGN coordinates (rotated with the wrench)."""
    th, rise, phi, push, seat = geom(s)
    a = s['b1']
    if a > 0: highlight(ctx, ARM_END - 30, CY - T_IN, 60, 30, RED, a, t)
    a = s['pin']
    if a > 0: highlight(ctx, PIN[0], PIN[1], 34, 34, RED, a, t)
    a = s['spring']
    if a > 0: highlight(ctx, 750, CY, 130, 66, TEAL, a, t)
    a = s['block']
    if a > 0: highlight(ctx, ARM_END + BLK_W / 2, CY, 48, 46, RED, a, t)
    a = s['grip']
    if a > 0: highlight(ctx, 930, CY, 130, 95, MUSTARD, a, t)
    a = s['signal']
    if a > 0:
        # curved arrow around the socket: the nut is still being turned (clockwise on screen)
        # design angles 150..250 deg = screen top-right of the socket after the quarter turn
        ctx.arc(SOCK[0], SOCK[1], 135, math.radians(150), math.radians(250))
        setc(ctx, RED, a); ctx.set_line_width(7); ctx.stroke()
        ang = math.radians(250)
        straight_arrow(ctx, SOCK[0] + 135 * math.cos(ang - 0.25), SOCK[1] + 135 * math.sin(ang - 0.25),
                       SOCK[0] + 135 * math.cos(ang + 0.1), SOCK[1] + 135 * math.sin(ang + 0.1), RED, a, lw=7, head=14)

def click_stars(ctx, t, s):
    for ct in s['click_t']:
        lt = t - ct
        if 0 <= lt <= 1.0:
            k = 1 - lt
            for i in range(8):
                ang = i * math.pi / 4
                x, y = ARM_END - 10, CY - T_IN
                ctx.move_to(x + 14 * math.cos(ang), y + 14 * math.sin(ang))
                ctx.line_to(x + (30 + 20 * lt) * math.cos(ang), y + (30 + 20 * lt) * math.sin(ang))
                setc(ctx, RED, k); ctx.set_line_width(4); ctx.stroke()

def click_words(ctx, t, s):
    for ct in s['click_t']:
        lt = t - ct
        if 0 <= lt <= 1.0:
            pop_word(ctx, "CLICK!", lt, 1.0, RED, cx=790, cy=640, size=110)

def draw(ctx, t, E):
    s = state(t)
    m = ctx.get_matrix(); ctx.identity_matrix()
    ctx.rectangle(0, 290, 1080, 1210); ctx.clip(); ctx.set_matrix(m)
    ctx.save(); to_screen(ctx)
    tube(ctx, s)
    internals(ctx, t, s)
    grip(ctx, t, s)
    # see-through window in the grip: spring + seat redrawn inside it
    ctx.save(); rrect(ctx, GRIP0 + 20, CY - T_IN, TUBE1 - GRIP0 - 30, 2 * T_IN, 10); ctx.clip()
    ctx.rectangle(GRIP0, CY - T_IN, TUBE1 - GRIP0, 2 * T_IN); setc(ctx, CAVITY); ctx.fill()
    internals(ctx, t, s)
    ctx.restore()
    head(ctx, t, s)
    forces(ctx, t, s)
    marks(ctx, t, s)
    click_stars(ctx, t, s)
    ctx.restore()
    overlays(ctx, t, s)

# camera (screen coords): wide; push in on pin/arm, spring, block; wide for the grip; tight on the block for
# pull/click; wide end
CAMKEYS = [(0, 540, 900, 1.0), (B(2), 540, 780, 1.15), (B(3), 540, 900, 1.15), (B(4), 540, 860, 1.25),
           (B(5), 540, 1000, 1.05), (B(7), 540, 860, 1.15), (B(9), 540, 830, 1.2), (B(10), 540, 900, 1.0)]
def CAM(t): return cam_track(CAMKEYS, t, move=0.8)

def draw_hud(ctx, t, E):
    s = state(t)
    click_words(ctx, t, s)      # not zoomed by the camera
    a = bw(t, 5, 6) * clamp(s['set'] * 3)
    if a > 0:
        v = int(round(20 + 90 * s['set']))
        hud(ctx, "SETTING", f"{v} N·m", f"{int(round(v * 0.7376))} ft-lb", a, MUSTARD, x=40, y=196, w=420)

SFX = [(0.6, 'pop'), (0.75, 'click'), (B(1) + 1.65, 'click'), (B(2) + 0.3, 'pop'), (B(3) + 0.3, 'pop'),
       (B(4) + 0.3, 'pop'), (B(5) + 0.3, 'pop'), (B(7) + 0.3, 'pop'), (B(8) + 0.3, 'pop'),
       (B(9) + 1.55, 'click'), (B(10) + 0.3, 'pop'), (B(11) + 0.3, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_wheel(ctx, t, lt, a):
    card_frame(ctx, "WHEEL NUTS, MANY CARS", a, "≈ 110 N·m · 80 ft-lb", RED)
    cx, cy = 360, 400
    ctx.arc(cx, cy, 130, 0, 2 * math.pi); fill_stroke(ctx, GRIP_C, lw=5, alpha=a)
    ctx.arc(cx, cy, 92, 0, 2 * math.pi); fill_stroke(ctx, STEEL, lw=4, alpha=a)
    ctx.arc(cx, cy, 26, 0, 2 * math.pi); fill_stroke(ctx, STEEL_D, lw=3, alpha=a)
    k = ease(clamp((lt - 0.3) / 1.2))
    for i in range(5):
        ang = -math.pi / 2 + i * 2 * math.pi / 5
        x, y = cx + 58 * math.cos(ang), cy + 58 * math.sin(ang)
        ctx.save(); ctx.translate(x, y)
        for j in range(6):
            b = j * math.pi / 3
            (ctx.move_to if j == 0 else ctx.line_to)(15 * math.cos(b), 15 * math.sin(b))
        ctx.close_path(); ctx.restore()
        on = 1 if k * 5 > i + 0.5 else 0
        fill_stroke(ctx, MUSTARD if on else STEEL_D, lw=3, alpha=a)
    # small wrench silhouette + snowflake: winter tyre change
    text_c(ctx, "WINTER TIRES", 700, 360, 40, TEAL, True, 2, a)
    text_c(ctx, "EVERY NUT, SAME TORQUE", 700, 430, 28, INK, True, 1.5, a)

CARDS = {'wheel': card_wheel}
