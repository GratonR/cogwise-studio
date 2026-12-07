"""Cogwise episode: This spaceship's last job is to burn up full of trash.
One idea: a cargo ship (Cygnus) leaving the space station is sent DOWN, not out, because braking a
little is cheap (its path then dips into the air) while escaping Earth would take ~40 % more speed
(escape speed = sqrt(2) x orbital speed). Then the air ahead is squeezed so hard it gets hot enough
to split its molecules; the ship breaks up and what survives falls in the empty South Pacific, near
Point Nemo (2,688 km / 1,670 mi from the nearest land, NOAA).

VIEW (screen coordinates, y grows DOWN): space is a dark plate (x 40..1040, y 200..1462), Earth's
limb at the bottom. The ship is seen from the SIDE. Ship LOCAL frame: +x = cargo module + hatch,
-x = service module + main engine nozzle (pointing -x), round solar arrays above/below the service
module. Orbit motion = to the RIGHT (+x world): stars stream LEFT.
 - beats 3 (release): rot 0 -> engine at the LEFT = rear, ship travels engine-last.
 - beat 4 (brake): ship turns 180 deg (rot = pi), engine now faces RIGHT = forward; flame goes RIGHT,
   thrust arrow points LEFT = against the motion. That is the deorbit burn.
 - beats 7-9 (entry): still flying RIGHT, engine first. Relative wind comes from the RIGHT and flows
   LEFT; the squeezed-air layer (bow shock) sits in FRONT = on the RIGHT, shaped ')' with its tips
   trailing back (left). Flames and debris trails stream LEFT (behind).
 - beat 0-1 teaser: same ship, burning, diving down-right toward Earth (direction angle +0.5 rad,
   y down); glow ahead (down-right), trail behind (up-left).
Point Nemo map (beat 10): north UP. NOAA: Ducie Island to the north, Motu Nui (Easter Island area)
to the northeast, Maher Island (Antarctica) to the south, all ~2,688 km away.
"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="cargo-trash-burn",
    title="This spaceship's last job is to burn up full of trash 🔥 #Shorts",
    description=("The space station's trash goes down, not out. Braking a little is cheap. Escaping is not.\n\n"
                 "#Shorts #howthingswork #space #iss #cogwise"),
    hashtags=["Shorts", "howthingswork", "space", "iss", "cygnus", "cogwise"],
    sources=[
        "https://www.nasa.gov/blogs/spacestation/2025/03/28/cygnus-departs-station-after-release-from-robotic-arm/",
        "https://en.wikipedia.org/wiki/Cygnus_(spacecraft)",
        "https://www.grc.nasa.gov/www/BGH/hihyper.html",
        "https://oceanservice.noaa.gov/facts/nemo.html",
        "https://www.space.com/space-exploration/international-space-station/meet-point-nemo-where-the-international-space-station-will-die-in-2030",
        "https://en.wikipedia.org/wiki/Escape_velocity",
    ],
)

BEATS = [
    dict(dur=6.0, title="LAST FLIGHT", caption="This spaceship's last job is to burn up, stuffed with the space station's trash."),
    dict(dur=5.6, title="THE SECRET", caption="It's sent down to Earth, because falling costs far less fuel than escaping."),
    dict(dur=6.0, title="1 · PACKED WITH TRASH", caption="Astronauts pack the empty Cygnus cargo ship with bags of trash and broken gear."),
    dict(dur=8.4, title="2 · LET GO", caption="Set free, it still circles Earth at twenty-eight thousand kilometers an hour, seventeen thousand five hundred miles an hour."),
    dict(dur=5.2, title="3 · THE BRAKE", caption="Then its engine fires against the direction of travel, like a brake."),
    dict(dur=5.2, title=None, caption="Losing a little speed is enough: its path dips into the air.", card='dip'),
    dict(dur=6.4, title=None, caption="Sending the trash out into space would mean going forty percent faster. Way more fuel.", card='escape'),
    dict(dur=5.2, title="4 · THE AIR", caption="At that speed, the air ahead can't move aside. It gets squeezed."),
    dict(dur=5.2, title="SQUEEZED = HOT", caption="Squeezed that hard, the air gets so hot its molecules break apart."),
    dict(dur=4.8, title="BREAKUP", caption="The thin hull tears open, and the trash burns with it."),
    dict(dur=6.4, title="POINT NEMO", caption="Whatever survives sinks in the South Pacific, near Point Nemo, the spot farthest from land."),
    dict(dur=5.2, title="BRAKE = FIREBALL", caption="A gentle brake, then a fireball: the cheapest garbage truck in orbit."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)

# ---------------------------------------------------------------- palette / plate
SPACE = hexc('#26324a'); SPACE2 = hexc('#36476a')
SHELL = hexc('#d9d4cb'); DARK = hexc('#3b3842'); STEEL = hexc('#b9bec4'); STEEL_D = hexc('#7d848b')
CELL = hexc('#2f5f86'); BAG = hexc('#efe6cf'); BAG2 = hexc('#d8c9a3')
OCEAN = hexc('#9fd3cc'); OCEAN_D = hexc('#5fa8a0'); EARTH = hexc('#4f9a8a')
PX0, PY0, PX1, PY1 = 40, 200, 1040, 1462

_rnd = random.Random(11)
STARS = [(_rnd.uniform(PX0, PX1), _rnd.uniform(PY0, PY1), _rnd.uniform(1.5, 3.5)) for _ in range(90)]
AIR = [(_rnd.uniform(0, 1), _rnd.uniform(-1, 1), _rnd.uniform(0, 1)) for _ in range(140)]

def plate(ctx, top=SPACE, bot=SPACE2):
    rrect(ctx, PX0, PY0, PX1 - PX0, PY1 - PY0, 26)
    g = cairo.LinearGradient(0, PY0, 0, PY1)
    g.add_color_stop_rgb(0, *top[:3]); g.add_color_stop_rgb(1, *bot[:3])
    ctx.set_source(g); ctx.fill()

def clip_plate(ctx):
    rrect(ctx, PX0, PY0, PX1 - PX0, PY1 - PY0, 26); ctx.clip()

def plate_border(ctx):
    rrect(ctx, PX0, PY0, PX1 - PX0, PY1 - PY0, 26); setc(ctx, INK); ctx.set_line_width(6); ctx.stroke()

def stars(ctx, off, streak=0.0):
    for x, y, r in STARS:
        xx = PX0 + (x - PX0 - off) % (PX1 - PX0)
        if streak > 0:
            ctx.move_to(xx, y); ctx.line_to(xx + 40 * streak, y)
            setc(ctx, CREAM, 0.55); ctx.set_line_width(r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        else:
            ctx.arc(xx, y, r, 0, 2 * math.pi); setc(ctx, CREAM, 0.75); ctx.fill()

def earth_limb(ctx, top=1250, glow=1.0):
    R = 1500; cy = top + R
    ctx.arc(540, cy, R + 50, 0, 2 * math.pi); setc(ctx, TEAL_L, 0.22 * glow); ctx.fill()
    ctx.arc(540, cy, R + 22, 0, 2 * math.pi); setc(ctx, TEAL_L, 0.30 * glow); ctx.fill()
    ctx.arc(540, cy, R, 0, 2 * math.pi); setc(ctx, EARTH); ctx.fill_preserve()
    setc(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    # a few clouds on the limb
    for x in (180, 430, 760, 930):
        ctx.arc(x, top + 40 + (abs(x - 540) ** 2) / (2 * R), 22, 0, 2 * math.pi); setc(ctx, WHITE, 0.6); ctx.fill()

# ---------------------------------------------------------------- the ship (local frame, see docstring)
def bag(ctx, x, y, w, h, a=1.0, col=BAG):
    rrect(ctx, x - w / 2, y - h / 2, w, h, 9); fill_stroke(ctx, col, lw=3, alpha=a)
    ctx.move_to(x - 7, y - h / 2 - 7); ctx.line_to(x, y - h / 2 + 2); ctx.line_to(x + 7, y - h / 2 - 7)
    setc(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()

BAG_SLOTS = [(x, y) for x in (5, 70, 135, 195) for y in (-38, 22)]

def fan(ctx, cx, cy, r, a=1.0):
    n = 10
    for i in range(n + 1):
        ang = i * 2 * math.pi / n
        (ctx.move_to if i == 0 else ctx.line_to)(cx + r * math.cos(ang), cy + r * math.sin(ang))
    ctx.close_path(); fill_stroke(ctx, CELL, lw=4, alpha=a)
    for i in range(n):
        ang = i * 2 * math.pi / n
        ctx.move_to(cx, cy); ctx.line_to(cx + r * math.cos(ang), cy + r * math.sin(ang))
    setc(ctx, CREAM, 0.6 * a); ctx.set_line_width(2); ctx.stroke()

def ship_body(ctx, bags, a=1.0, hot=0.0):
    # solar arrays on booms (service module)
    for sy in (-1, 1):
        ctx.move_to(-100, sy * 70); ctx.line_to(-100, sy * 125)
        setc(ctx, DARK, a); ctx.set_line_width(7); ctx.stroke()
        fan(ctx, -100, sy * 200, 78, a)
    # engine nozzle (points -x)
    ctx.move_to(-150, -16); ctx.line_to(-150, 16); ctx.line_to(-200, 34); ctx.line_to(-200, -34); ctx.close_path()
    fill_stroke(ctx, STEEL_D, lw=3, alpha=a)
    # service module
    rrect(ctx, -152, -68, 110, 136, 8); fill_stroke(ctx, lerpc(SHELL, ORANGE, 0.5 * hot), lw=4, alpha=a)
    for yy in (-30, 8, 40):
        ctx.move_to(-146, yy); ctx.line_to(-48, yy)
    setc(ctx, INK2, 0.5 * a); ctx.set_line_width(2); ctx.stroke()
    # pressurised cargo module, cut away to show the bags
    rrect(ctx, -44, -82, 276, 164, 30); fill_stroke(ctx, lerpc(WHITE, ORANGE, 0.5 * hot), lw=5, alpha=a)
    rrect(ctx, -30, -66, 248, 132, 20); setc(ctx, DARK, a); ctx.fill()
    for i, (x, y) in enumerate(BAG_SLOTS):
        k = clamp(bags * len(BAG_SLOTS) - i)
        if k > 0: bag(ctx, x + 6, y + 10 * (1 - ease(k)), 56, 50, a * ease(k), BAG if i % 3 else BAG2)
    # hatch / berthing ring at the +x end, grapple pin on top
    ctx.rectangle(232, -48, 22, 96); fill_stroke(ctx, STEEL, lw=3, alpha=a)
    ctx.rectangle(92, -96, 16, 16); fill_stroke(ctx, MUSTARD, lw=3, alpha=a)

def flame_x(ctx, x, y, L, w, t, k, seed=0):
    """exhaust along -x from (x, y) in LOCAL frame (the nozzle points -x)"""
    if k <= 0: return
    fl = 1 + 0.08 * math.sin(t * 31 + seed) + 0.05 * math.sin(t * 17 + seed)
    L = L * k * fl
    for col, sw, sl, al in ((RED, 1.0, 1.0, 0.85), (ORANGE, 0.75, 0.78, 0.95), (MUSTARD, 0.5, 0.55, 1.0), (WHITE, 0.25, 0.3, 0.9)):
        ww = w * sw
        ctx.move_to(x, y - ww / 2)
        ctx.curve_to(x - L * sl * 0.5, y - ww / 2, x - L * sl * 0.85, y - ww * 0.12, x - L * sl, y)
        ctx.curve_to(x - L * sl * 0.85, y + ww * 0.12, x - L * sl * 0.5, y + ww / 2, x, y + ww / 2)
        ctx.close_path(); setc(ctx, col, al * min(1, k * 1.5)); ctx.fill()

def ship(ctx, cx, cy, s, rot, bags=1.0, burn=0.0, t=0.0, hot=0.0, a=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(s, s)
    flame_x(ctx, -200, 0, 230, 62, t, burn)
    ship_body(ctx, bags, a, hot)
    ctx.restore()

# fragments for the breakup: (clip rect in local frame, drift (dx, dy) in WORLD px, spin)
FRAGS = [((-300, -300, 600, 180), (-120, -150), -0.5),   # top array
         ((-300, 120, 600, 180), (-160, 170), 0.6),      # bottom array
         ((-300, -120, 255, 240), (-60, 30), 0.25),      # engine + service module (front, world right)
         ((-45, -120, 140, 240), (-230, -40), -0.35),    # cargo module, first half
         ((95, -120, 200, 240), (-380, 60), 0.45)]       # cargo module, rear half + hatch

def broken_ship(ctx, cx, cy, s, rot, k, t):
    """k 0 = intact .. 1 = pieces spread. Pieces drift LEFT (behind) in the world frame."""
    for (x, y, w, h), (dx, dy), sp in FRAGS:
        ctx.save(); ctx.translate(cx + dx * k, cy + dy * k); ctx.rotate(rot + sp * k); ctx.scale(s, s)
        ctx.rectangle(x, y, w, h); ctx.clip()
        ship_body(ctx, 1.0, 1.0, 1.0)
        ctx.restore()
        fire_trail(ctx, cx + dx * k + (x + w / 2) * s * math.cos(rot), cy + dy * k + (y + h / 2) * s, 0.6 + 0.4 * k, t, 120)

def fire_trail(ctx, x, y, k, t, L=160, ang=math.pi):
    """glowing blob at (x, y) with a fiery streak toward `ang` (pi = to the LEFT = behind)"""
    if k <= 0: return
    fl = 1 + 0.1 * math.sin(t * 23 + x)
    g = cairo.RadialGradient(x, y, 4, x, y, 70 * k * fl)
    g.add_color_stop_rgba(0, 1, 1, 0.85, 0.9 * k); g.add_color_stop_rgba(0.4, *ORANGE[:3], 0.6 * k)
    g.add_color_stop_rgba(1, *RED[:3], 0)
    ctx.set_source(g); ctx.arc(x, y, 70 * k * fl, 0, 2 * math.pi); ctx.fill()
    ex, ey = x + math.cos(ang) * L * k * fl, y + math.sin(ang) * L * k * fl
    for col, w, al in ((RED, 34, 0.45), (ORANGE, 20, 0.6), (MUSTARD, 8, 0.8)):
        ctx.move_to(x, y); ctx.line_to(ex, ey); setc(ctx, col, al * k); ctx.set_line_width(w * k)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()

def robot_arm(ctx, ex, ey, a=1.0):
    """two-segment arm coming from the station, off-screen top-left, end effector at (ex, ey)"""
    if a <= 0: return
    bx, by = ex - 330, 170; jx, jy = ex - 120, ey - 260
    for (x0, y0, x1, y1) in ((bx, by, jx, jy), (jx, jy, ex, ey - 26)):
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); setc(ctx, INK, a); ctx.set_line_width(30)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); setc(ctx, WHITE, a); ctx.set_line_width(20); ctx.stroke()
    ctx.arc(jx, jy, 20, 0, 2 * math.pi); fill_stroke(ctx, STEEL, lw=4, alpha=a)
    rrect(ctx, ex - 22, ey - 40, 44, 32, 6); fill_stroke(ctx, STEEL_D, lw=4, alpha=a)

# ---------------------------------------------------------------- scenes
def scene_teaser(ctx, t):
    plate(ctx); stars(ctx, 0)
    earth_limb(ctx, 1250)
    th = 0.5                                       # diving down-right (screen y down)
    u = clamp(t / B(2))
    cx, cy = lerp(300, 640, u), lerp(470, 820, u)
    fx, fy = math.cos(th), math.sin(th)
    fire_trail(ctx, cx + fx * 150, cy + fy * 150, 1.0, t, 380, th + math.pi)   # trail behind = up-left
    ship(ctx, cx, cy, 0.62, th + math.pi, 1.0, 0, t, hot=0.8)
    # bow glow ahead (down-right)
    g = cairo.RadialGradient(cx + fx * 175, cy + fy * 175, 5, cx + fx * 175, cy + fy * 175, 120)
    g.add_color_stop_rgba(0, 1, 1, 0.9, 0.95); g.add_color_stop_rgba(0.5, *ORANGE[:3], 0.6); g.add_color_stop_rgba(1, *RED[:3], 0)
    ctx.set_source(g); ctx.arc(cx + fx * 175, cy + fy * 175, 120, 0, 2 * math.pi); ctx.fill()
    a = win(t, 0.4, B(1), 0.3)
    if a > 0:
        highlight(ctx, cx - fx * 40, cy - fy * 40, 120, 90, MUSTARD, a, t)
        tag(ctx, "FULL OF TRASH", cx - 40, cy - 190, MUSTARD, a, 28)
    a = bw(t, 1)
    if a > 0:
        straight_arrow(ctx, 230, 1000, 230, 1220, TEAL_L, a, lw=14, head=24)
        tag(ctx, "DOWN · LITTLE FUEL", 250, 950, TEAL, a, 26)
        straight_arrow(ctx, 860, 640, 860, 330, RED, a, lw=14, head=24)
        tag(ctx, "OUT · LOTS OF FUEL", 800, 700, RED, a, 26)
        k = ease(clamp((t - B(1) - 1.2) / 0.4))
        ctx.move_to(800, 420); ctx.line_to(920, 540); ctx.move_to(920, 420); ctx.line_to(800, 540)
        setc(ctx, RED, a * k); ctx.set_line_width(10); ctx.stroke()

SHIP_C = (560, 820)

def flip(t):
    """0 = engine at the rear (left) .. pi = engine forward (right): the braking attitude"""
    return math.pi * ease(clamp((t - B(4) - 0.15) / 1.1))

def scene_close(ctx, t):
    plate(ctx)
    moving = t >= B(3) + 0.6
    off = (t - B(3)) * 420 if moving else 0
    stars(ctx, off, 0.8 if moving else 0.0)
    earth_limb(ctx, 1290)
    cx, cy = SHIP_C
    rot = flip(t)
    burn = ease(clamp((t - B(4) - 1.4) / 0.4)) if t >= B(4) else 0.0
    bags = clamp((t - B(2) - 0.3) / 3.6) if t < B(3) else 1.0
    # robot arm: holds the grapple pin, lets go, slides back LEFT (the ship moves on to the right)
    gx, gy = cx + 100 * 1.1, cy - 88 * 1.1
    if t < B(3) + 0.5:
        robot_arm(ctx, gx, gy)
    else:
        u = ease(clamp((t - B(3) - 0.5) / 1.6))
        robot_arm(ctx, gx - 520 * u, gy - 120 * u, 1 - u)
    ship(ctx, cx, cy, 1.1, rot, bags, burn, t)
    # beat 3 tags
    a = win(t, B(2) + 0.6, B(3), 0.3)
    tag(ctx, "TRASH BAGS", cx + 120, cy + 170, MUSTARD, a, 26)
    a = win(t, B(2) + 2.8, B(3), 0.3)
    tag(ctx, "CARGO MODULE · CUT OPEN", cx + 60, 540, INK, a, 24)
    # beat 4: let go, motion to the right
    a = win(t, B(3) + 0.2, B(3) + 2.0, 0.3)
    tag(ctx, "ROBOT ARM", 320, 420, INK, a, 24)
    a = win(t, B(3) + 1.2, B(4), 0.3)
    if a > 0:
        straight_arrow(ctx, cx - 120, 1140, cx + 300, 1140, TEAL_L, a, lw=14, head=24)
        tag(ctx, "ORBIT · STILL FAST", cx + 80, 1200, TEAL, a, 24)
    # beat 5: turn around, fire forward = brake
    a = bw(t, 4, 7)
    if a > 0:
        k = ease(clamp((t - B(4) - 1.5) / 0.4))
        straight_arrow(ctx, cx + 20, 1140, cx + 230, 1140, TEAL_L, a, lw=12, head=22)
        tag(ctx, "MOTION", cx + 125, 1200, TEAL, a, 22)
        straight_arrow(ctx, cx - 40, 1060, cx - 330, 1060, RED, a * k, lw=16, head=26)
        tag(ctx, "THRUST = BRAKE", cx - 200, 1000, RED, a * k, 26)
    a = win(t, B(4) + 1.4, B(5), 0.3)
    tag(ctx, "ENGINE FIRES FORWARD", cx + 230, 600, ORANGE, a, 24)

def scene_entry(ctx, t):
    plate(ctx, SPACE, hexc('#5a5f7a'))
    stars(ctx, (t - B(7)) * 500, 0.6)
    earth_limb(ctx, 1360)
    lt = t - B(7)
    cx, cy = 470, 760 + lt * 12
    s = 0.95; rot = math.pi                       # engine forward (right), moving RIGHT
    sq = ease(clamp(lt / 2.0))                    # air piling up
    heat = ease(clamp((t - B(8)) / 1.4)) if t >= B(8) else 0.0
    brk = ease(clamp((t - B(9) - 0.2) / 3.2)) if t >= B(9) else 0.0
    nose = cx + 200 * s                           # front-most point (nozzle tip, world right)
    # relative wind: dots streaming LEFT, bunching up in front of the nose
    for u0, v, ph in AIR:
        u = (u0 - lt * 0.9 + ph) % 1.0           # 1 = far right .. 0 = at the shock
        x = nose + 40 + (PX1 - nose - 40) * (u ** (1 + 1.3 * sq))
        y = cy + v * 330 * (0.5 + 0.5 * u)
        r = 4 + 3 * (1 - u) * sq
        ctx.arc(x, y, r, 0, 2 * math.pi); setc(ctx, lerpc(CREAM, ORANGE, heat * (1 - u)), 0.75); ctx.fill()
        ctx.move_to(x + 6, y); ctx.line_to(x + 30, y); setc(ctx, CREAM, 0.25); ctx.set_line_width(2); ctx.stroke()
    # squeezed layer: ')' in front, tips trailing back to the left
    def shock_path():
        ax = nose + 55
        ctx.move_to(nose - 150, cy - 300)
        ctx.curve_to(ax - 20, cy - 220, ax, cy - 90, ax, cy)
        ctx.curve_to(ax, cy + 90, ax - 20, cy + 220, nose - 150, cy + 300)
    if sq > 0:
        shock_path(); ctx.curve_to(nose - 60, cy + 160, nose - 10, cy + 60, nose - 10, cy)
        ctx.curve_to(nose - 10, cy - 60, nose - 60, cy - 160, nose - 150, cy - 300); ctx.close_path()
        col = lerpc(CREAM, ORANGE, heat)
        setc(ctx, col, 0.35 * sq + 0.45 * heat); ctx.fill()
        if heat > 0:
            g = cairo.RadialGradient(nose + 10, cy, 10, nose + 10, cy, 230)
            g.add_color_stop_rgba(0, 1, 1, 0.9, 0.9 * heat); g.add_color_stop_rgba(0.5, *ORANGE[:3], 0.5 * heat)
            g.add_color_stop_rgba(1, *RED[:3], 0)
            ctx.set_source(g); ctx.arc(nose + 10, cy, 230, 0, 2 * math.pi); ctx.fill()
        shock_path(); setc(ctx, lerpc(CREAM, RED, heat), sq); ctx.set_line_width(6); ctx.set_dash([16, 10]); ctx.stroke(); ctx.set_dash([])
    if brk > 0:
        broken_ship(ctx, cx, cy, s, rot, brk, t)
        for i in range(6):                         # bags tumbling out, burning, falling behind (left)
            k = clamp(brk * 1.3 - i * 0.08)
            if k <= 0: continue
            bx = cx - 60 - k * (120 + 70 * i); by = cy + (-140 + 56 * i) * k
            fire_trail(ctx, bx, by, 0.5, t, 90)
            ctx.save(); ctx.translate(bx, by); ctx.rotate(k * (i - 2.5)); bag(ctx, 0, 0, 46, 42, 1.0)
            ctx.restore()
    else:
        fire_trail(ctx, cx - 60, cy, 0.7 * heat, t, 300)
        ship(ctx, cx, cy, s, rot, 1.0, 0, t, hot=heat)
    # tags
    a = bw(t, 7)
    if a > 0:
        tag(ctx, "AIR RUSHES IN", 840, 400, INK, a, 24)
        straight_arrow(ctx, 990, 470, 860, 470, CREAM, a, lw=8, head=16)
        k = win(t, B(7) + 2.0, B(8), 0.3)
        tag(ctx, "SQUEEZED AIR", nose + 80, cy + 360, MUSTARD, k * a, 26)
    a = bw(t, 8)
    if a > 0:
        tag(ctx, "HOT ENOUGH TO SPLIT AIR", 640, 330, ORANGE, a, 24)
        # molecule O=O splitting into O + O
        mx, my = 840, 1180
        k = ease(clamp((t - B(8) - 1.5) / 0.8))
        for sx in (-1, 1):
            ctx.arc(mx + sx * (24 + 50 * k), my, 22, 0, 2 * math.pi); fill_stroke(ctx, TEAL_L, lw=3, alpha=a)
            text_c(ctx, "O", mx + sx * (24 + 50 * k), my + 9, 24, INK, True, 0, a)
        if k < 0.5:
            ctx.move_to(mx - 3, my - 8); ctx.line_to(mx + 3, my - 8); ctx.move_to(mx - 3, my + 8); ctx.line_to(mx + 3, my + 8)
            setc(ctx, INK, a * (1 - 2 * k)); ctx.set_line_width(4); ctx.stroke()
        tag(ctx, "OXYGEN · SPLIT", mx, my + 70, TEAL, a, 22)
        for i, dy in enumerate((-120, 0, 120)):
            wavy_arrow(ctx, nose + 60, cy + dy, nose - 20, cy + dy * 0.8, t, ORANGE, a * heat, amp=8, wl=30, lw=5, head=12)
    a = bw(t, 9)
    tag(ctx, "HULL TEARS OPEN", 560, 360, RED, a, 26)

def scene_nemo(ctx, t):
    plate(ctx, OCEAN, OCEAN)
    ctx.save(); clip_plate(ctx)
    for gx in range(120, 1040, 160):
        ctx.move_to(gx, PY0); ctx.line_to(gx, PY1)
    for gy in range(280, 1462, 160):
        ctx.move_to(PX0, gy); ctx.line_to(PX1, gy)
    setc(ctx, OCEAN_D, 0.5); ctx.set_line_width(2); ctx.set_dash([8, 10]); ctx.stroke(); ctx.set_dash([])
    lt = t - B(10)
    cx, cy, R = 540, 840, 330
    # debris streaks falling in from the upper left, splashing near Point Nemo
    for i in range(4):
        u = clamp((lt - 0.3 - 0.45 * i) / 1.2)
        if 0 < u < 1:
            sx, sy = 150 + 60 * i, 300 + 30 * i
            ex, ey = cx - 40 + 30 * i, cy - 20 + 20 * i
            x, y = lerp(sx, ex, u), lerp(sy, ey, u)
            fire_trail(ctx, x, y, 0.45 * (1 - u * 0.6), t, 120, math.atan2(sy - ey, sx - ex))
        if u >= 1:
            k = clamp((lt - 1.5 - 0.45 * i) / 1.5)
            ctx.arc(cx - 40 + 30 * i, cy - 20 + 20 * i, 10 + 60 * k, 0, 2 * math.pi)
            setc(ctx, WHITE, 0.8 * (1 - k)); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()
    a = win(t, B(10) + 0.2, B(11), 0.3)
    ctx.arc(cx, cy, R, 0, 2 * math.pi); setc(ctx, INK, a * 0.8); ctx.set_line_width(4); ctx.set_dash([18, 12]); ctx.stroke(); ctx.set_dash([])
    # Point Nemo marker
    ctx.move_to(cx - 22, cy - 22); ctx.line_to(cx + 22, cy + 22); ctx.move_to(cx + 22, cy - 22); ctx.line_to(cx - 22, cy + 22)
    setc(ctx, RED, a); ctx.set_line_width(9); ctx.stroke()
    tag(ctx, "POINT NEMO", cx, cy + 70, RED, a, 28)
    # nearest land, all on the circle (NOAA): Ducie I. north, Motu Nui north-east, Maher I. south
    b = win(t, B(10) + 1.6, B(11), 0.3)
    for ang, name, dx, dy in ((-90, "DUCIE I.", 0, -50), (-45, "MOTU NUI", 70, -40), (90, "MAHER I. · ANTARCTICA", 0, 52)):
        x = cx + R * math.cos(math.radians(ang)); y = cy + R * math.sin(math.radians(ang))
        ctx.arc(x, y, 13, 0, 2 * math.pi); fill_stroke(ctx, hexc('#c9a66b'), lw=3, alpha=b)
        tag(ctx, name, x + dx, y + dy, INK, b, 22)
    if b > 0:
        straight_arrow(ctx, cx + 30, cy, cx + R - 18, cy, INK, b, lw=5, head=12)
        text_c(ctx, "2,688 km", cx + R / 2 + 10, cy - 18, 26, INK, True, 1, b)
    tag(ctx, "SOUTH PACIFIC", 230, 1380, TEAL, a, 24)
    # compass
    ctx.move_to(960, 300); ctx.line_to(975, 345); ctx.line_to(945, 345); ctx.close_path(); setc(ctx, INK, a); ctx.fill()
    text_c(ctx, "N", 960, 290, 26, INK, True, 0, a)
    plate_border(ctx)

def scene_recap(ctx, t):
    plate(ctx); stars(ctx, (t - B(11)) * 120, 0.0)
    earth_limb(ctx, 1290)
    lt = t - B(11)
    sx, sy = 260, 640
    ship(ctx, sx, sy, 0.45, math.pi, 1.0, 1.0, t)
    tag(ctx, "SMALL BRAKE", sx, sy - 150, RED, ease(clamp(lt / 0.4)), 26)
    # path: gentle curve down to the fireball, low in the air
    k = ease(clamp((lt - 0.6) / 1.4))
    ctx.move_to(sx + 110, sy)
    ex, ey = lerp(sx + 110, 820, k), lerp(sy, 1120, k * k)
    ctx.curve_to(sx + 110 + 300 * k, sy, ex - 80 * k, ey - 200 * k, ex, ey)
    setc(ctx, CREAM, 0.8); ctx.set_line_width(6); ctx.set_dash([16, 12]); ctx.stroke(); ctx.set_dash([])
    if k > 0.9:
        b = ease(clamp((lt - 2.0) / 0.5))
        fire_trail(ctx, 820, 1120, 1.2 * b, t, 260, math.atan2(-300, -250))
        tag(ctx, "FIREBALL", 820, 960, ORANGE, b, 28)

def draw(ctx, t, E):
    global PY0
    PY0 = 200 + 230 * ease(clamp((t - B(12) - 0.1) / 0.6))   # outro: plate top slides down, clear of the wordmark
    ctx.save(); clip_plate(ctx)
    if t < B(2): scene_teaser(ctx, t)
    elif t < B(7): scene_close(ctx, t)
    elif t < B(10): scene_entry(ctx, t)
    elif t < B(11): scene_nemo(ctx, t)
    else: scene_recap(ctx, t)
    ctx.restore()
    plate_border(ctx)

def draw_hud(ctx, t, E):
    a = win(t, B(3) + 1.0, B(4), 0.3)
    if a > 0: hud(ctx, "ORBIT SPEED", "28,000 km/h", "17,500 mph", a, TEAL, x=600, y=232, w=420)
    a = win(t, B(10) + 2.2, B(11), 0.3)
    if a > 0: hud(ctx, "NEAREST LAND", "2,688 km", "1,670 mi · NOAA", a, TEAL, x=600, y=232, w=420)

SFX = [(0.4, 'pop'), (B(1) + 0.3, 'pop'), (B(1) + 1.2, 'click'), (B(2) + 0.6, 'pop'), (B(2) + 2.8, 'pop'),
       (B(3) + 0.5, 'click'), (B(3) + 1.2, 'pop'), (B(4) + 1.4, 'click'), (B(7) + 0.3, 'pop'), (B(7) + 2.0, 'pop'),
       (B(8) + 0.3, 'pop'), (B(9) + 0.25, 'click'), (B(10) + 0.3, 'pop'), (B(10) + 1.6, 'pop'), (B(11) + 2.0, 'pop')]
HUM = []

# ---------------------------------------------------------------- cards
def card_dip(ctx, t, lt, a):
    card_frame(ctx, "SLOW DOWN A LITTLE", a, "THE PATH DIPS INTO THE AIR", RED)
    cx, cy = 300, 405
    ctx.arc(cx, cy, 98, 0, 2 * math.pi); setc(ctx, TEAL_L, 0.55 * a); ctx.fill()
    ctx.arc(cx, cy, 78, 0, 2 * math.pi); fill_stroke(ctx, EARTH, lw=4, alpha=a)
    # old circular orbit (dashed)
    ctx.arc(cx, cy, 125, 0, 2 * math.pi); setc(ctx, INK2, a * 0.7); ctx.set_line_width(3); ctx.set_dash([10, 8]); ctx.stroke(); ctx.set_dash([])
    # burn at the top -> new ellipse: highest point stays at 160, lowest point at 112 (inside the air)
    ra, rp = 125, 88
    ecy = cy - (ra - rp) / 2; A = (ra + rp) / 2; Bm = math.sqrt(ra * rp)
    k = ease(clamp((lt - 0.6) / 1.6))
    ctx.save(); ctx.translate(cx, ecy); ctx.scale(Bm, A)
    ctx.arc(0, 0, 1, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k * 0.5); ctx.restore()
    setc(ctx, RED, a); ctx.set_line_width(5); ctx.stroke()
    # ship dot moving clockwise from the top along the new path (to the right, then down)
    ang = -math.pi / 2 + math.pi * k
    x, y = cx + Bm * math.cos(ang), ecy + A * math.sin(ang)
    ctx.arc(x, y, 10, 0, 2 * math.pi); fill_stroke(ctx, MUSTARD, lw=3, alpha=a)
    if k > 0.95: fire_trail(ctx, x, y, 0.35 * a, t, 50, math.pi)
    # brake mark at the top
    straight_arrow(ctx, cx + 40, cy - 125, cx - 20, cy - 125, RED, a, lw=6, head=12)
    text_c(ctx, "BRAKE", cx - 110, cy - 118, 22, RED, True, 1, a)
    text_c(ctx, "OLD ORBIT", 640, 330, 28, INK2, True, 1, a)
    text_c(ctx, "NEW PATH", 640, 400, 28, RED, True, 1, a)
    text_c(ctx, "HITS THE AIR", 640, 470, 28, ORANGE, True, 1, a)
    ctx.move_to(480, 320); ctx.line_to(540, 320); setc(ctx, INK2, a); ctx.set_line_width(3); ctx.set_dash([10, 8]); ctx.stroke(); ctx.set_dash([])
    ctx.move_to(480, 390); ctx.line_to(540, 390); setc(ctx, RED, a); ctx.set_line_width(5); ctx.stroke()

def card_escape(ctx, t, lt, a):
    card_frame(ctx, "DOWN OR OUT?", a, "ESCAPING = 40 % MORE SPEED", RED)
    x0 = 330; full = 380
    rows = (("NOW (ORBIT)", 1.0, TEAL), ("TO FALL", 0.97, MUSTARD), ("TO ESCAPE", 1.41, RED))
    for i, (lab, v, col) in enumerate(rows):
        y = 290 + i * 85
        k = ease(clamp((lt - 0.3 - 0.5 * i) / 0.7))
        text_c(ctx, lab, 200, y + 12, 24, col, True, 1, a)
        rrect(ctx, x0, y - 22, max(4, full * v * k), 44, 10); fill_stroke(ctx, col, lw=3, alpha=a)
        if i == 1 and k > 0.9: text_c(ctx, "A LITTLE LESS", x0 + full * v + 130, y + 10, 22, INK, True, 1, a)
        if i == 2 and k > 0.9: text_c(ctx, "+40 %", x0 + full * v + 60, y + 12, 30, RED, True, 1, a)
    ctx.move_to(x0 + full, 255); ctx.line_to(x0 + full, 490); setc(ctx, INK2, a * 0.6); ctx.set_line_width(2); ctx.set_dash([6, 6]); ctx.stroke(); ctx.set_dash([])

CARDS = {'dip': card_dip, 'escape': card_escape}
