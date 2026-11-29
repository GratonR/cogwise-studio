"""Cogwise episode: Your dishwasher isn't weak. You loaded it wrong.
One idea: the spray arms have no motor, their own jets spin them. Block one arm and its jets
hit the same thin strips forever -> a whole rack stays dirty. Loading = keeping the water's path clear.
(Community request: Facebook comment under the dishwasher Reel.)"""
import math, random, cairo
from cogwise.style import *

META = dict(
    slug="dishwasher-loading",
    title="Your dishwasher isn't weak. You loaded it wrong. 🍽️",
    description=("The spray arms have no motor. Block one, and a whole rack stops getting washed.\n\n"
                 "#Shorts #howthingswork #dishwasher #appliances #cogwise"),
    hashtags=["Shorts", "howthingswork", "dishwasher", "appliances", "cleaning", "cogwise"],
    sources=[
        "https://producthelp.whirlpool.com/Dishwashers/Dishwasher/Operation/Spray_Arms_Not_Working/Spray_Arm_Not_Working_-_Dishwasher",
        "https://www.whirlpool.com/blog/kitchen/proper-way-to-load-a-dishwasher.html",
        "https://www.bosch-home.com/ae/en/customer-service/get-support/dishwasher-not-cleaning",
        "https://thermador.com/us/support/dishwashers/appliance-features/how-to-load-your-dishwasher",
        "https://www.kitchenaid.ca/en_ca/blog/s/dishwasher-not-cleaning.html",
    ],
)

BEATS = [
    dict(dur=6.4, title="YOU LOADED IT WRONG", caption="Your dishwasher isn't weak. One plate in the wrong spot can switch off a whole rack."),
    dict(dur=5.0, title="THE SECRET: NO MOTOR", caption="The secret: the spray arms have no motor. The water spins them."),
    dict(dur=6.6, title=None, caption="Each jet is angled. Water shoots back, and the arm is pushed forward, like a lawn sprinkler.", card='arms'),
    dict(dur=5.0, title="1 · SPINNING = COVERAGE", caption="Spinning, its jets sweep every corner of the rack, over and over."),
    dict(dur=6.2, title="2 · ONE TALL PLATTER", caption="Now stand a tall platter in the bottom rack. The upper arm hits it and stops."),
    dict(dur=5.6, title="3 · A STUCK ARM", caption="The stuck arm still sprays, but only the same thin strips, again and again."),
    dict(dur=6.0, title=None, caption="The rest of the top rack gets almost nothing. Same water, same heat, still dirty.", card='cover'),
    dict(dur=5.8, title="STRAIGHT LINES ONLY", caption="Clear the arm, and there's a second rule: jets only fly in straight lines."),
    dict(dur=5.4, title="BOWL FACING UP", caption="A bowl facing up only gets its back washed. The inside stays dirty."),
    dict(dur=5.0, title="FACE THE SPRAY", caption="Turn it to face the spray, and the water reaches every inch."),
    dict(dur=6.0, title="LOADING = CLEAR PATH", caption="So loading isn't about fitting more in. It's about keeping the water's path clear."),
]

ST = [0.0]
for _b in BEATS: ST.append(ST[-1] + _b['dur'])
def B(i): return ST[i]
def bw(t, i, j=None, f=0.35):
    return win(t, B(i) + 0.1, B(j if j is not None else i + 1), f)

ANCHOR = (540, 1480)

# ---------------------------------------------------------------- geometry (screen: y grows DOWN)
CAB = (190, 420, 700, 1070)              # cabinet 190..890 x, 420..1490 y
TUB_L, TUB_R, TUB_T, TUB_B = 222, 858, 450, 1440
UP_Y, LO_Y = 900, 1320                    # spray-arm heights (upper arm under the top rack)
UP_L, LO_L = 200, 250
UP_RACK, LO_RACK = 836, 1268              # rack wire heights (dishes stand ON them)
BOWLS = [300, 420, 540, 660, 780]         # top rack, upside-down bowls (mouth down = facing the jets)
FLIP = 0                                  # index of the bowl loaded mouth-up in beats 7-9
PLATES = [290, 400, 510, 620]             # bottom rack plates
PLAT_X, PLAT_W, PLAT_TOP = 762, 104, 866  # tall platter standing in the bottom rack (x 710..814)
STUCK_LV = 730 - 540                      # stuck arm: tip pressed on the platter's edge (oval edge at y=900 is x~733)
STEEL = hexc('#c9ced3'); STEEL_D = hexc('#9aa3ab'); TUB = hexc('#eef0ee')
WATER = hexc('#8fcfc8'); WATER_D = hexc('#1f8a8a'); FOOD = hexc('#8a6a3a')
PLATE = hexc('#fffaf0'); BOWL = hexc('#d8ecea')

def jets_x(lv):
    return [540 + lv * k / 3.0 for k in (-3, -2, -1, 1, 2, 3)]
STUCK_JETS = jets_x(STUCK_LV)             # 380 433 487 | 593 647 700

# ---------------------------------------------------------------- state (pure function of t)
def platter_in(t):
    """0 = out, 1 = standing in the rack (it slides up from the rack)."""
    if t < B(1): return 1 - ease((t - B(1) + 0.9) / 0.8)        # hook: in; leaves just before beat 1
    a = ease((t - B(4) - 0.5) / 1.3)
    b = ease((t - B(7) - 0.2) / 0.9)
    return a * (1 - b)

def upper_stuck(t):
    return t < B(1) - 0.6 or (B(4) + 1.75 <= t < B(7) + 0.5)

def load_phase(t):
    """returns (start of current load, cleaning start, stuck_phase) for the upper rack."""
    if t < B(1): return (-99, -99, True)
    if t < B(4): return (B(1), B(3) + 0.3, False)
    if t < B(7): return (B(4), B(4) + 1.8, True)
    return (B(7), B(7) + 0.6, False)

def state(t):
    s = {}
    s['plat'] = platter_in(t)
    s['stuck'] = upper_stuck(t)
    s['spray'] = 1.0 if t < B(1) - 0.6 else max(win(t, B(1) + 0.5, 999, 0.4), 0.0)
    if B(1) - 0.6 <= t < B(1) + 0.5: s['spray'] = 0.0             # short reset between hook and the story
    s['impact'] = (win(t, 0.0, B(1) - 0.7, 0.2) * (0.6 + 0.4 * math.sin(t * 9) ** 2)
                   + win(t, B(4) + 1.75, B(4) + 3.2, 0.15))
    s['flipped'] = ease((t - B(7) - 0.3) / 0.8) * (1 - ease((t - B(9) - 0.4) / 0.9))   # mouth up
    s['h_arm'] = bw(t, 1); s['l_arm'] = max(bw(t, 1), bw(t, 3)); s['l_motor'] = bw(t, 1)
    s['l_stuck'] = max(win(t, 0.6, B(1) - 0.6, 0.3), bw(t, 5))
    s['h_plat'] = win(t, B(4) + 1.6, B(5), 0.3)
    s['l_plat'] = win(t, B(4) + 0.8, B(5) + 0.4, 0.3)
    s['strips'] = max(win(t, 0.4, B(1) - 0.6, 0.3), win(t, B(5) + 0.1, B(6) + 0.5, 0.3))
    s['rays'] = win(t, B(7) + 1.2, B(9) + 0.5, 0.3)
    s['h_bowl'] = max(bw(t, 8), bw(t, 9))
    s['clear'] = bw(t, 10, 11)
    return s

def arm_angle(t, k=1.0, off=0.0):
    return 5.0 * k * t + off

# dirt: each dish has fixed blobs; a blob is clean when the spray has reached it
def blobs(seed, cx, cy, rx, ry, n=9):
    rnd = random.Random(seed); out = []
    for i in range(n):
        out.append((cx + rnd.uniform(-rx, rx), cy + rnd.uniform(-ry, ry), rnd.uniform(5, 8), rnd.random()))
    return out

BOWL_BLOBS = [blobs(10 + i, x, UP_RACK - 38, 30, 26) for i, x in enumerate(BOWLS)]
PLATE_BLOBS = [blobs(40 + i, x, 1170, 44, 44, 7) for i, x in enumerate(PLATES)]

def blob_food(t, bx, upper=True, inside_up=False):
    """1 = dirty, 0 = clean. Each new load (beats 1, 4, 7) fades the dirt back in."""
    st, cs, stuck = load_phase(t)
    if inside_up:                                               # mouth-up bowl: inside is shielded
        return 1 - ease((t - (B(9) + 1.3)) / 2.2)
    if not upper:                                               # lower arm always spins
        if t < B(1): return 0.0
        clean = 1 - ease((t - cs) / 3.2)
    elif stuck:
        hit = min(abs(bx - j) for j in STUCK_JETS) < 11
        clean = 1 - ease((t - cs) / 1.4) if hit else 1.0
    else:
        clean = 1 - ease((t - cs) / (3.0 if t < B(7) else 1.6))
    return clean * (ease((t - st) / 0.5) if st > 0 else 1.0)

# ---------------------------------------------------------------- drawing helpers
def plate(ctx, cx, cy, r, bl, t):
    ctx.arc(cx, cy, r, 0, 2*math.pi); fill_stroke(ctx, PLATE, lw=4)
    ctx.arc(cx, cy, r * 0.62, 0, 2*math.pi); setc(ctx, INK2); ctx.set_line_width(2); ctx.stroke()
    for (x, y, rr, _) in bl:
        f = blob_food(t, x, upper=False)
        if f > 0: ctx.arc(x, y, rr, 0, 2*math.pi); setc(ctx, FOOD, f); ctx.fill()

def bowl_down(ctx, x, yb, w=84, h=76):
    """upside-down bowl on the top rack: rim DOWN (open to the jets below), round base UP."""
    ctx.move_to(x - w/2, yb)
    ctx.curve_to(x - w/2, yb - h * 1.05, x + w/2, yb - h * 1.05, x + w/2, yb)
    ctx.close_path(); fill_stroke(ctx, BOWL, lw=4)
    ctx.rectangle(x - w*0.16, yb - h * 0.83, w*0.32, 7); setc(ctx, INK2); ctx.fill()   # foot ring on top

def bowl_up(ctx, x, yb, w=84, h=76, food=1.0):
    """bowl standing mouth UP: round base down on the rack, rim up (inside hidden from the jets)."""
    top = yb - h * 0.79                                          # base touches the rack
    ctx.move_to(x - w/2, top)
    ctx.curve_to(x - w/2, top + h * 1.05, x + w/2, top + h * 1.05, x + w/2, top)
    ctx.close_path(); fill_stroke(ctx, BOWL, lw=4)
    ctx.save(); ctx.translate(x, top); ctx.scale(w/2, 11); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
    fill_stroke(ctx, hexc('#bcdcd8'), lw=3)
    if food > 0:                                                 # dirt inside, seen through the rim
        for dx in (-22, -6, 10, 24):
            ctx.arc(x + dx, top + (2 if dx % 2 == 0 else -2), 5.5, 0, 2*math.pi); setc(ctx, FOOD, food); ctx.fill()
        for dx in (-14, 4, 18):
            ctx.arc(x + dx, top + 16, 6, 0, 2*math.pi); setc(ctx, FOOD, food); ctx.fill()

def spray_arm(ctx, cy, L, lv, t, spray, up=True, stuck=False):
    """front view of an arm spinning about a vertical axis: apparent half-length lv = L*cos(angle)."""
    ctx.move_to(540 - lv, cy); ctx.line_to(540 + lv, cy)
    setc(ctx, INK); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.move_to(540 - lv, cy); ctx.line_to(540 + lv, cy)
    setc(ctx, RED if stuck else STEEL); ctx.set_line_width(14); ctx.stroke()
    ctx.arc(540, cy, 15, 0, 2*math.pi); fill_stroke(ctx, STEEL_D, lw=4)
    if spray <= 0: return
    rnd = random.Random(int(cy))
    for x0 in jets_x(lv):
        for j in range(3):
            u = (t * 2.2 + rnd.random()) % 1.0
            ln = 20 + 50 * u if up else 70 + 150 * u             # upper: short gap up to the top rack
            ctx.move_to(x0, cy - 12 - max(0, ln - 26)); ctx.line_to(x0, cy - 12 - ln)
            setc(ctx, WATER_D, spray * (1 - 0.6 * u)); ctx.set_line_width(5); ctx.stroke()

def splash(ctx, x, y, t, a):
    if a <= 0: return
    for k in range(5):
        ang = -math.pi/2 + (k - 2) * 0.5
        r = 10 + 10 * ((t * 3 + k * 0.2) % 1.0)
        ctx.arc(x + r * math.cos(ang), y + r * math.sin(ang), 3, 0, 2*math.pi); setc(ctx, WATER_D, a * 0.8); ctx.fill()

# ---------------------------------------------------------------- stage
def draw_dishwasher(ctx, t, s):
    x, y, w, h = CAB
    rrect(ctx, x, y, w, h, 16); fill_stroke(ctx, STEEL, lw=6)
    rrect(ctx, TUB_L, TUB_T, TUB_R - TUB_L, TUB_B - TUB_T, 10); fill_stroke(ctx, TUB, lw=5)
    rrect(ctx, x + 20, y - 34, w - 40, 30, 8); fill_stroke(ctx, STEEL_D, lw=4)
    for i in range(4):
        ctx.arc(x + 70 + i * 40, y - 19, 7, 0, 2*math.pi); setc(ctx, CREAM); ctx.fill()
    # puddle + riser feeding the upper arm (right wall)
    ctx.rectangle(TUB_L + 3, 1400, TUB_R - TUB_L - 6, TUB_B - 1403); setc(ctx, WATER); ctx.fill()
    ctx.move_to(540, 1440); ctx.line_to(540, LO_Y)
    setc(ctx, INK); ctx.set_line_width(24); ctx.stroke(); ctx.move_to(540, 1440); ctx.line_to(540, LO_Y)
    setc(ctx, hexc('#dfe3e6')); ctx.set_line_width(14); ctx.stroke()
    ctx.move_to(540, 1460); ctx.line_to(836, 1460); ctx.line_to(836, UP_Y - 26); ctx.line_to(540, UP_Y - 26); ctx.line_to(540, UP_Y)
    setc(ctx, INK); ctx.set_line_width(22); ctx.stroke()
    ctx.move_to(540, 1460); ctx.line_to(836, 1460); ctx.line_to(836, UP_Y - 26); ctx.line_to(540, UP_Y - 26); ctx.line_to(540, UP_Y)
    setc(ctx, hexc('#dfe3e6')); ctx.set_line_width(12); ctx.stroke()
    ctx.arc(540, 1460, 26, 0, 2*math.pi); fill_stroke(ctx, TEAL, lw=5)

    # ---- bottom rack + plates
    ctx.move_to(TUB_L + 10, LO_RACK); ctx.line_to(TUB_R - 10, LO_RACK); setc(ctx, INK2); ctx.set_line_width(5); ctx.stroke()
    for k in range(9):
        xx = 270 + k * 68; ctx.move_to(xx, LO_RACK); ctx.line_to(xx, LO_RACK - 28); ctx.stroke()
    for i, cx in enumerate(PLATES):
        plate(ctx, cx, 1170, 66, PLATE_BLOBS[i], t)
    # tall platter standing in the bottom rack (slides up into place)
    pa = s['plat']
    if pa > 0:
        top = lerp(LO_RACK - 40, PLAT_TOP, pa)
        ctx.save(); ctx.translate(PLAT_X, (top + LO_RACK) / 2); ctx.scale(PLAT_W / 2, (LO_RACK - top) / 2)
        ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
        fill_stroke(ctx, hexc('#fff3d6'), lw=5, alpha=min(1, pa * 1.5))
        ctx.save(); ctx.translate(PLAT_X, (top + LO_RACK) / 2); ctx.scale(PLAT_W / 2 * 0.62, (LO_RACK - top) / 2 * 0.8)
        ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
        setc(ctx, INK2, min(1, pa * 1.5)); ctx.set_line_width(2); ctx.stroke()

    # ---- top rack + bowls
    ctx.move_to(TUB_L + 10, UP_RACK); ctx.line_to(TUB_R - 10, UP_RACK); setc(ctx, INK2); ctx.set_line_width(5); ctx.stroke()
    for k in range(9):
        xx = 270 + k * 68; ctx.move_to(xx, UP_RACK); ctx.line_to(xx, UP_RACK - 22); ctx.stroke()
    fl = s['flipped']
    for i, bx in enumerate(BOWLS):
        if i == FLIP and fl > 0.01:
            # flip animation: squash through the middle
            sq = abs(1 - 2 * fl)
            ctx.save(); ctx.translate(bx, UP_RACK - 38); ctx.scale(1, max(0.05, sq)); ctx.translate(-bx, -(UP_RACK - 38))
            if fl > 0.5: bowl_up(ctx, bx, UP_RACK, food=blob_food(t, bx, inside_up=True))
            else: bowl_down(ctx, bx, UP_RACK)
            ctx.restore()
            if fl > 0.5: continue
        else:
            bowl_down(ctx, bx, UP_RACK)
        for (x_, y_, rr, _) in BOWL_BLOBS[i]:
            f = blob_food(t, x_)
            if f > 0: ctx.arc(x_, y_, rr, 0, 2*math.pi); setc(ctx, FOOD, f); ctx.fill()

    # ---- spray arms
    lo_lv = LO_L * math.cos(arm_angle(t, 1.0))
    spray_arm(ctx, LO_Y, LO_L, lo_lv, t, s['spray'] if t >= B(1) else 1.0, up=False)
    up_lv = STUCK_LV if s['stuck'] else UP_L * math.cos(arm_angle(t, 1.3, 0.7))
    spray_arm(ctx, UP_Y, UP_L, up_lv, t, s['spray'], up=True, stuck=s['stuck'] and s['impact'] > 0.05)
    # impact spark where the arm tip meets the platter
    if s['stuck'] and pa > 0.5 and s['impact'] > 0:
        ix, iy = 732, UP_Y
        for k in range(8):
            ang = k * math.pi / 4
            ctx.move_to(ix + 16 * math.cos(ang), iy + 16 * math.sin(ang)); ctx.line_to(ix + 34 * math.cos(ang), iy + 34 * math.sin(ang))
        setc(ctx, RED, s['impact']); ctx.set_line_width(5); ctx.stroke()
    # wet strips on the top rack when stuck
    if s['strips'] > 0 and s['stuck']:
        for jx in STUCK_JETS:
            ctx.rectangle(jx - 10, UP_RACK - 90, 20, 90 + UP_Y - UP_RACK - 12)
            setc(ctx, WATER_D, 0.16 * s['strips']); ctx.fill()
            ctx.move_to(jx - 10, UP_RACK - 90); ctx.line_to(jx - 10, UP_Y - 12); ctx.move_to(jx + 10, UP_RACK - 90); ctx.line_to(jx + 10, UP_Y - 12)
            ctx.set_dash([8, 6]); setc(ctx, WATER_D, 0.8 * s['strips']); ctx.set_line_width(2.5); ctx.stroke(); ctx.set_dash([])
    # straight rays: they stop on the back of the mouth-up bowl, they don't bend inside
    if s['rays'] > 0 and fl > 0.5:
        bx = BOWLS[FLIP]
        for dx in (-26, -9, 9, 26):
            ctx.move_to(bx + dx, UP_Y - 14); ctx.line_to(bx + dx, UP_RACK + 4)
            setc(ctx, WATER_D, s['rays']); ctx.set_line_width(4); ctx.stroke()
            splash(ctx, bx + dx, UP_RACK + 2, t + dx, s['rays'])
        xa = s['rays'] * (1 - ease((t - B(9) - 0.3) / 0.4)); xx, xy = bx + 60, UP_RACK - 52
        if xa > 0:
            ctx.move_to(xx - 12, xy - 12); ctx.line_to(xx + 12, xy + 12); ctx.move_to(xx + 12, xy - 12); ctx.line_to(xx - 12, xy + 12)
            setc(ctx, RED, xa); ctx.set_line_width(6); ctx.stroke()

    # ---- highlights + tags
    highlight(ctx, 540, UP_Y, 230, 40, TEAL, s['h_arm'], t)
    highlight(ctx, 540, LO_Y, 280, 40, TEAL, s['h_arm'], t)
    tag(ctx, "SPRAY ARMS", 540, 990, TEAL, s['l_arm'])
    if s['l_motor'] > 0:
        tag(ctx, "NO MOTOR", 540, 1390, RED, s['l_motor'])
    highlight(ctx, PLAT_X, (PLAT_TOP + LO_RACK) / 2, 80, 230, ORANGE, s['h_plat'], t)
    tag(ctx, "TALL PLATTER", 760, 1340, ORANGE, s['l_plat'])
    tag(ctx, "STUCK", 800, 950, RED, s['l_stuck'])
    highlight(ctx, BOWLS[FLIP], UP_RACK - 38, 70, 60, ORANGE, s['h_bowl'], t)
    if s['clear'] > 0:
        if True:
            ctx.save(); ctx.translate(540, UP_Y); ctx.scale(1, 0.18); ctx.arc(0, 0, UP_L + 30, 0, 2*math.pi); ctx.restore()
        ctx.set_dash([12, 8]); setc(ctx, TEAL, s['clear']); ctx.set_line_width(4); ctx.stroke(); ctx.set_dash([])
        tag(ctx, "FREE TO SPIN", 540, 990, TEAL, s['clear'])

def draw_set(ctx):
    pass

def draw(ctx, t, E):
    draw_dishwasher(ctx, t, state(t))

CAMKEYS = [(0, 540, 960, 1.0),
           (B(5) + 0.1, 540, 900, 1.22),
           (B(7) + 0.1, 540, 960, 1.0),
           (B(8) + 0.1, 420, 880, 1.3),
           (B(10) + 0.1, 540, 960, 1.0),
]
def CAM(t): return cam_track(CAMKEYS, t)

def draw_hud(ctx, t, E):
    pass

SFX = [(0.6, 'pop'), (B(1) + 0.3, 'pop'), (B(3) + 0.3, 'pop'), (B(4) + 0.9, 'pop'), (B(4) + 1.75, 'click'),
       (B(5) + 0.3, 'pop'), (B(7) + 0.3, 'pop'), (B(8) + 0.3, 'pop'), (B(9) + 0.4, 'click'), (B(10) + 0.2, 'ding')]
HUM = []

# ---------------------------------------------------------------- cards
def card_arms(ctx, t, lt, a):
    """TOP view of a spray arm. Jets leave each tip backwards; the reaction pushes the tip forward.
    Screen y grows down, so a positive cairo rotation = CLOCKWISE on screen."""
    card_frame(ctx, "SPRAY ARM, SEEN FROM ABOVE", a, "JETS PUSH BACK = THE ARM SPINS", TEAL)
    cx, cy, L = 380, 400, 105
    ang = 1.6 * lt                                     # clockwise on screen
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang)
    ctx.move_to(-L, 0); ctx.line_to(L, 0); setc(ctx, INK, a); ctx.set_line_width(30); ctx.stroke()
    ctx.move_to(-L, 0); ctx.line_to(L, 0); setc(ctx, STEEL, a); ctx.set_line_width(20); ctx.stroke()
    ctx.arc(0, 0, 18, 0, 2*math.pi); fill_stroke(ctx, STEEL_D, lw=4, alpha=a)
    # right tip moves toward +y (clockwise) -> its jet leaves toward -y; left tip mirrored
    for sx in (1, -1):
        tipx = sx * (L - 10)
        jy = -sx
        for k in range(4):
            u = (lt * 2.5 + k / 4) % 1.0
            ctx.arc(tipx + sx * 10 * u, jy * (20 + 90 * u), 6 * (1 - u) + 2, 0, 2*math.pi)
            setc(ctx, WATER_D, a * (1 - u)); ctx.fill()
        straight_arrow(ctx, tipx, jy * 18, tipx + sx * 14, jy * 95, WATER_D, a, lw=5, head=11)   # jet
        straight_arrow(ctx, tipx, -jy * 18, tipx, -jy * 80, RED, a, lw=6, head=12)              # push
    ctx.restore()
    ctx.arc(cx, cy, L + 36, -2.2, -0.9); setc(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
    ex, ey = cx + (L + 36) * math.cos(-0.9), cy + (L + 36) * math.sin(-0.9)
    straight_arrow(ctx, ex - 12 * math.cos(-0.9 + math.pi/2), ey - 12 * math.sin(-0.9 + math.pi/2), ex, ey, INK, a, lw=5, head=12)
    straight_arrow(ctx, 680, 320, 760, 320, WATER_D, a, lw=6, head=12)
    text_c(ctx, "WATER JET", 860, 330, 26, WATER_D, True, 1, a)
    straight_arrow(ctx, 680, 400, 760, 400, RED, a, lw=6, head=12)
    text_c(ctx, "PUSH BACK", 860, 410, 26, RED, True, 1, a)
    text_c(ctx, "no motor", 810, 480, 26, INK2, False, 1, a)

def card_cover(ctx, t, lt, a):
    """TOP view of the top rack, twice: spinning arm (whole disc swept) vs stuck arm (6 fixed spots)."""
    card_frame(ctx, "WHERE THE JETS LAND, FROM ABOVE", a, "SPINNING: EVERYTHING · STUCK: A FEW STRIPS", RED)
    rnd = random.Random(5)
    dishes = [(rnd.uniform(-120, 120), rnd.uniform(-100, 100)) for _ in range(16)]
    for (cx, label, spin) in ((300, "SPINNING", True), (780, "STUCK", False)):
        cy = 400
        rrect(ctx, cx - 150, cy - 125, 300, 250, 14); fill_stroke(ctx, CREAM, lw=3, alpha=a)
        th = 1.8 * lt if spin else 0.55
        if spin:
            g = ease(lt / 2.0)
            ctx.move_to(cx, cy); ctx.arc(cx, cy, 118, th - g * 2 * math.pi, th); ctx.close_path()
            setc(ctx, WATER, a * 0.55); ctx.fill()
        jets = [(cx + k / 3.0 * 110 * math.cos(th), cy + k / 3.0 * 110 * math.sin(th)) for k in (-3, -2, -1, 1, 2, 3)]
        for (dx, dy) in dishes:
            px, py = cx + dx, cy + dy * 0.95
            if spin:
                ang_d = math.atan2(py - cy, px - cx); rd = math.hypot(px - cx, py - cy)
                swept = rd < 118 and ((th - ang_d) % (2 * math.pi)) < ease(lt / 2.0) * 2 * math.pi
                clean = swept
            else:
                clean = min(math.hypot(px - jx, py - jy) for (jx, jy) in jets) < 26
            ctx.arc(px, py, 13, 0, 2*math.pi); fill_stroke(ctx, BOWL if clean else hexc('#c9a978'), lw=2.5, alpha=a)
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(th)
        ctx.move_to(-110, 0); ctx.line_to(110, 0); setc(ctx, INK, a); ctx.set_line_width(14); ctx.stroke()
        ctx.move_to(-110, 0); ctx.line_to(110, 0); setc(ctx, RED if not spin else STEEL, a); ctx.set_line_width(8); ctx.stroke()
        ctx.restore()
        for (jx, jy) in jets:
            ctx.arc(jx, jy, 7, 0, 2*math.pi); setc(ctx, WATER_D, a); ctx.fill()
    text_c(ctx, "VS", 540, 410, 34, INK, True, 2, a)

CARDS = {'arms': card_arms, 'cover': card_cover}
