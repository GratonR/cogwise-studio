"""BEEPMELODY — 422,000 men marched on Moscow. Listen to who came back  (napoleon-march)
Chosen by Guillaume at the Rédac meeting redac_meetings/2026-12-06-1649, point p13 (mode autonome).

Data: C. J. Minard's 1869 figures for the 1812 Russian campaign, as digitised by L. Wilkinson and published in
  (1) npm @stdlib/datasets-minard-napoleons-march (army + temperature + cities) and
  (2) M. Friendly's R package HistData (Minard.troops / Minard.temp / Minard.cities).
  Every one of the 48 troop points is one beep (napoleon_march.csv, both sources row by row);
  the 9 temperatures of the retreat are in Réaumur (x 1.25 = °C) (napoleon_march_temp.csv).

Scene (DA Beep Melody, light): three columns of tiny pixel soldiers march across the screen, one lane per column
  (MAIN ARMY / NORTH COLUMN / FAR NORTH), 1 soldier = 2,000 men. Every point of the data = a beep, the column is redrawn
  with the new count and the missing soldiers fall and stay in the snow. Signposts (Minard's towns) scroll past,
  the season turns from summer green to snow as the temperature drops. Bottom: a small route strip Kowno -> Moscow.
  Not Minard's picture: no flow band, no map of widths.

Music (rule 2026-11-23, musicality first):
  loop Dm - Bb - Gm - A, 4/4, 92 BPM; one data point = one step of 2 beats.
  outbound = military march (kick 1-3, snare 2-4 with a roll, 8th hats, oom-pah bass); each point = one note in the
    chord, degree = log(men) (big army = high note): main = soft square lead, north = marimba, far north = bell.
    motif "DAAA-da": the data note + a passing note one degree below on the and-of-2 (outbound only).
  the curve -> arrangement: the bigger the main army, the more layers (16th snare roll, pad, hats).
  break: Moscow, 2 bars, drums out, church bells toll over the pad.
  retreat: no more march; a slow heartbeat kick, a wind layer that grows with the cold, and THE BASS = TEMPERATURE
    (0 °R -> 5th of the chord, -9/-11 -> 3rd, -20..-26 -> root, -30 -> root an octave down).
  drop: the Berezina (crash + boom, the two columns become one).
  end: the two last notes (4,000 + 6,000) ring alone, then the opening motif comes back on a single soft voice.

    python3 napoleon_march.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
"""
import sys, os, math, random, subprocess, csv
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx

FXK = float(os.environ.get("PI_FX", "0.5"))

# ================= data =================
ROWS = []
for r in csv.DictReader(open(os.path.join(HERE, "napoleon_march.csv"))):
    ROWS.append(dict(order=float(r["order"]), lane=r["lane"], lon=float(r["lon"]), dir=r["direction"], n=int(r["survivors"])))
assert len(ROWS) == 48
ORDERS = sorted(set(r["order"] for r in ROWS))
assert len(ORDERS) == 38
STEP_OF = {o: k for k, o in enumerate(ORDERS)}
for r in ROWS: r["k"] = STEP_OF[r["order"]]
K_MOSCOW = STEP_OF[37.6]
K_BOBR = STEP_OF[46.0]
K_BEREZ = STEP_OF[46.9]            # lon 28.3 on the way back: the two columns meet at the Berezina
K_STUD = STEP_OF[46.7]             # lon 28.5 Studienska (Minard's crossing point)
K_LAST = len(ORDERS) - 1
first = {l: next(r for r in ROWS if r["lane"] == l)["n"] for l in ("main", "north", "far")}
assert sum(first.values()) == 422000                        # 340,000 + 60,000 + 22,000
last = {l: [r for r in ROWS if r["lane"] == l][-1]["n"] for l in ("main", "far")}
assert last["main"] + last["far"] == 10000                  # 4,000 + 6,000
assert [r["n"] for r in ROWS if r["k"] == K_MOSCOW] == [100000]

TEMPS = []
for r in csv.DictReader(open(os.path.join(HERE, "napoleon_march_temp.csv"))):
    TEMPS.append(dict(lon=float(r["lon"]), R=int(r["temp_reaumur"]), C=float(r["temp_c"]), F=float(r["temp_f"]), date=r["date"]))
assert len(TEMPS) == 9 and min(t["R"] for t in TEMPS) == -30
for t in TEMPS: assert abs(t["C"] - 1.25 * t["R"]) < 1e-9 and abs(t["F"] - (t["C"] * 1.8 + 32)) < .01

# ================= clock =================
BPM = 92; BEAT = 60 / BPM; BAR = 4 * BEAT
T0 = 2 * BAR
BREAK_BEATS = 8
def tstep(k): return T0 + 2 * BEAT * k + (BREAK_BEATS * BEAT if k > K_MOSCOW else 0) + (2 * BEAT if k >= K_BEREZ else 0)   # 2 silent beats before the Berezina
def on_bar(t): x = t / BEAT; return abs(x - 4 * round(x / 4)) < 1e-6
assert on_bar(tstep(K_MOSCOW + 1)) and on_bar(tstep(K_LAST))
T_BREAK0 = tstep(K_MOSCOW) + 2 * BEAT
T_RETREAT = tstep(K_MOSCOW + 1)
T_TURN = (T_BREAK0 + T_RETREAT) / 2
T_LASTSTEP = tstep(K_LAST)
T_END = T_LASTSTEP + 12 * BEAT                       # last step (2 beats) + 2 ending bars, on a downbeat
assert on_bar(T_END)
OUTRO = 4.2
TOTAL = T_END + OUTRO
for r in ROWS: r["t"] = tstep(r["k"])
CUTS = [0, T0, tstep(9), T_RETREAT, tstep(30), T_END, TOTAL]
NAMES = ["intro", "a", "b", "c", "d", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}

def step_at(T):
    k = -1
    for j in range(len(ORDERS)):
        if tstep(j) <= T + 1e-6: k = j
    return k
def s_at(T):
    """continuous march coordinate (lon outbound, 75.2 - lon on the way back)"""
    if T <= T0: return ORDERS[0]
    k = step_at(T)
    if k >= K_LAST: return ORDERS[-1]
    if k == K_MOSCOW: return ORDERS[K_MOSCOW]
    a, b = tstep(k), tstep(k + 1)
    if k == K_MOSCOW - 0: pass
    f = (T - a) / (b - a)
    return lerp(ORDERS[k], ORDERS[k + 1], ease(f) * .35 + f * .65)
def outbound(T): return T < T_TURN
def lon_at(T):
    s = s_at(T); return s if s <= 37.6 else 75.2 - s
def lane_val(lane, T):
    v = None
    for r in ROWS:
        if r["lane"] == lane and r["t"] <= T + 1e-6: v = r["n"]
    if T < T0: v = first[lane]
    if lane == "north" and T >= tstep(K_BEREZ) + 1.0: v = None      # merged into the main column
    return v
def temp_at(T):
    """latest temperature reading reached on the way back (None before leaving Moscow, 18 Oct)"""
    cur = None
    for i, t in enumerate(TEMPS):
        if TEMP_T[i] <= T + 1e-6: cur = t
    return cur
def temp_time(t):
    """time at which the army passes the temperature point (first step at or west of its longitude)"""
    s = 75.2 - t["lon"]
    if t["lon"] >= 37.6: return T_RETREAT - 2 * BEAT        # 18 Oct: leaving Moscow
    k = min(range(K_MOSCOW + 1, len(ORDERS)), key=lambda k: abs(ORDERS[k] - s))
    return tstep(k)
TEMP_T = [temp_time(t) for t in TEMPS]

# ================= palette (light, Beep Melody) =================
SKY_S, SKY_W = (150, 182, 226), (196, 204, 218)
GND_S, GND_A, GND_W = (150, 190, 116), (176, 160, 112), (236, 238, 244)
HILL_S, HILL_W = (118, 160, 104), (206, 212, 226)
CREAM, INK, INK2, WHITE = (255, 246, 234), (34, 40, 68), (96, 104, 132), (255, 255, 255)
GOLD = (232, 168, 52)
COLD = (70, 120, 200)
LANECOL = {"main": (214, 82, 66), "north": (36, 140, 118), "far": (128, 92, 196)}
LANENAME = {"main": "MAIN ARMY", "north": "NORTH COLUMN", "far": "FAR NORTH"}
FRAME = CREAM
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))
def cold(T):
    """0 = summer, 1 = deepest cold (-30 °R)"""
    if T < T_BREAK0: return 0.0
    tp = temp_at(T)
    if tp is None: return .15 * ease((T - T_BREAK0) / (T_RETREAT - T_BREAK0))
    return .15 + .85 * min(1, -tp["R"] / 30)

def cold_ground(T):
    """snow on the ground only builds up: the coldest reading so far"""
    c = cold(T)
    for i, t in enumerate(TEMPS):
        if TEMP_T[i] <= T + 1e-6: c = max(c, .15 + .85 * min(1, -t["R"] / 30))
    return c

# ================= sprites =================
NAVY, COAT, SKIN, BELT, LEG, BOOT = (40, 44, 70), (62, 94, 160), (236, 196, 160), (250, 250, 250), (230, 226, 214), (40, 36, 40)
def soldier(img_px, x, y, face_right, frame, snow=0.0, col=None):
    """6 px high, 3 px wide soldier, top-left at (x, y)"""
    p = img_px
    C = mixc(COAT, (210, 216, 232), snow * .5) if col is None else col
    pts = [(1, 0, NAVY), (0, 0, NAVY), (2, 0, NAVY), (1, 1, SKIN), (0, 2, C), (1, 2, BELT), (2, 2, C), (0, 3, C), (1, 3, C), (2, 3, C)]
    if frame % 2 == 0: pts += [(0, 4, LEG), (2, 4, LEG), (0, 5, BOOT), (2, 5, BOOT)]
    else: pts += [(1, 4, LEG), (1, 5, BOOT), (0, 5, BOOT) if face_right else (2, 5, BOOT)]
    # musket over the shoulder
    pts += [((2 if face_right else 0), 1, (120, 90, 60))]
    for dx, dy, c in pts:
        xx, yy = x + dx, y + dy
        if 0 <= xx < AW and 0 <= yy < AH: p[xx, yy] = c
def fallen(img_px, x, y, snow):
    c = mixc((120, 116, 128), (226, 230, 240), snow * .7)
    for dx, dy in ((0, 0), (1, 0), (2, 0), (1, -1)):
        xx, yy = x + dx, y + dy
        if 0 <= xx < AW and 0 <= yy < AH: img_px[xx, yy] = c

# ================= layout (art px; text layer = x2) =================
SCENE_Y0, HORIZON, SCENE_Y1 = 96, 122, 236
LANES = {"far": dict(y=128, rows=1), "north": dict(y=146, rows=2), "main": dict(y=178, rows=5)}
SPX, SPY = 5, 9                  # spacing between soldiers (x) and rows (y)
KPX = 70                         # world px per degree of march
def front_x(T): return 168 if outbound(T) else 10
def path_p(T): return s_at(T) * KPX
def screen_x(p_world, T):
    d = p_world - path_p(T)
    return front_x(T) + d if outbound(T) else front_x(T) - d
def slot(lane, idx, T):
    rows = LANES[lane]["rows"]; col, row = idx // rows, idx % rows
    stag = 2 if row % 2 else 0
    x = front_x(T) - col * SPX - stag if outbound(T) else front_x(T) + col * SPX + stag
    return x, LANES[lane]["y"] + row * SPY

def drops():
    """soldiers that fall: (lane, t_drop, world p, y, idx) for every decrease of a lane count"""
    out = []
    for lane in ("main", "north", "far"):
        prev = round(first[lane] / 2000)
        for r in ROWS:
            if r["lane"] != lane: continue
            c = round(r["n"] / 2000)
            if c < prev:
                for idx in range(c, prev):
                    x, y = slot(lane, idx, r["t"])
                    d = (x - front_x(r["t"]))
                    p = path_p(r["t"]) + (d if outbound(r["t"]) else -d)
                    out.append((lane, r["t"], p, y, idx))
            prev = c
    return out
DROPS = drops()
MERGE_T = tstep(K_BEREZ)

SIGNS = [("KOWNO", 24.0), ("VILNA", 25.3), ("VITEBSK", 30.2), ("SMOLENSK", 32.0), ("VYAZMA", 34.3), ("MOZHAYSK", 36.0),
         ("MOSCOW", 37.6), ("VYAZMA", 75.2 - 34.3), ("SMOLENSK", 75.2 - 32.0), ("ORSHA", 75.2 - 30.4), ("BOBR", 75.2 - 29.2),
         ("BEREZINA", 75.2 - 28.5), ("MOLODECHNO", 75.2 - 26.8), ("VILNA", 75.2 - 25.3), ("KOWNO", 75.2 - 24.1)]
RIVER_S = 75.2 - 28.4            # the Berezina, between Studienska (28.5) and lon 28.3

def draw_scene(img, T):
    d = ImageDraw.Draw(img); px = img.load()
    cd = cold(T); snow = max(0, (cd - .2) / .8)
    sky = mixc(SKY_S, SKY_W, cd)
    cg = cold_ground(T)
    gnd = mixc(GND_S, GND_A, min(1, cg * 3)) if cg < .34 else mixc(GND_A, GND_W, (cg - .34) / .5)
    hill = mixc(HILL_S, HILL_W, cd)
    d.rectangle([0, SCENE_Y0, AW, HORIZON], fill=sky)
    # distant hills (parallax)
    pp = path_p(T) * .25 * (1 if outbound(T) else -1)
    for x in range(AW):
        h = 5 + 3 * math.sin((x + pp) / 13) + 2 * math.sin((x + pp) / 5.3)
        d.line([x, HORIZON - h, x, HORIZON], fill=hill)
    d.rectangle([0, HORIZON, AW, SCENE_Y1], fill=gnd)
    # ground texture (scrolls with the march)
    rnd = random.Random(7)
    for j in range(140):
        wx = rnd.uniform(0, 2400); y = rnd.uniform(HORIZON + 2, SCENE_Y1 - 2)
        x = screen_x(wx, T) % (AW + 40) - 20
        c = mixc(gnd, (90, 120, 70), .25) if cd < .3 else mixc(gnd, (180, 186, 204), .4)
        d.point((x, y), fill=c)
    # Moscow skyline during the stay
    if tstep(K_MOSCOW) - 3 * BEAT <= T < T_RETREAT + 3 * BEAT:
        if T < tstep(K_MOSCOW): mx = int(lerp(AW + 4, 66, ease((T - tstep(K_MOSCOW) + 3 * BEAT) / (3 * BEAT))))
        elif T < T_RETREAT: mx = 66
        else: mx = int(lerp(66, AW + 4, ease((T - T_RETREAT) / (3 * BEAT))))
        for i, (dx, h) in enumerate(((0, 16), (9, 22), (18, 14), (26, 19))):
            x0 = mx + dx
            d.rectangle([x0, HORIZON - h + 4, x0 + 6, HORIZON], fill=(236, 226, 210))
            d.ellipse([x0 - 1, HORIZON - h - 2, x0 + 7, HORIZON - h + 6], fill=GOLD if i % 2 else (64, 140, 120))
            d.line([x0 + 3, HORIZON - h - 6, x0 + 3, HORIZON - h - 2], fill=GOLD)
    # river Berezina
    rx = screen_x(RIVER_S * KPX, T)
    if -30 < rx < AW + 30:
        for y in range(HORIZON, SCENE_Y1):
            w = 9 + int(2 * math.sin(y / 6))
            d.line([rx - w + int(3 * math.sin(y / 9)), y, rx + w + int(3 * math.sin(y / 9)), y], fill=(120, 170, 220) if snow < .9 else (150, 186, 224))
        for y in range(HORIZON + 3, SCENE_Y1, 7):
            d.line([rx - 3, y, rx + 2, y], fill=(220, 236, 250))
    # signposts
    for name, s in SIGNS:
        x = screen_x(s * KPX, T)
        if -10 < x < AW + 10:
            d.rectangle([x, HORIZON - 14, x + 1, HORIZON + 2], fill=(110, 80, 54))
            d.rectangle([x - 8, HORIZON - 16, x + 9, HORIZON - 11], fill=(150, 112, 74))
    # fallen soldiers (stay where they fell)
    for lane, td, p, y, idx in DROPS:
        if T < td + .35: continue
        x = screen_x(p, T)
        if -4 < x < AW + 4: fallen(px, int(x), int(y) + 5, snow)
    # the columns
    stepk = step_at(T)
    face = outbound(T)
    beatn = int(T / (BEAT / 2))
    for lane in ("far", "north", "main"):
        v = lane_val(lane, T)
        if v is None: continue
        n = round(v / 2000)
        # previous count, for the falling animation
        prevn = n
        for r in ROWS:
            if r["lane"] == lane and r["t"] <= T + 1e-6 and r["t"] > T - .6:
                pr = [q for q in ROWS if q["lane"] == lane and q["t"] < r["t"] - 1e-6]
                prevn = round(pr[-1]["n"] / 2000) if pr else n
        merging = lane == "north" and MERGE_T <= T < MERGE_T + 1.0
        for idx in range(max(n, prevn)):
            x, y = slot(lane, idx, T)
            if merging:
                f = ease((T - MERGE_T) / 1.0); y = int(lerp(y, LANES["main"]["y"] + 2 * SPY, f))
            if idx >= n:                                        # falling now
                continue
            moving = not (T_BREAK0 <= T < T_RETREAT) and T >= T0 - BEAT
            fr = (beatn + idx) % 2 if moving else 0
            bob = -1 if (moving and (beatn + idx) % 2 == 0 and idx % 3 == 0) else 0
            soldier(px, int(x), int(y) + bob, face, fr, snow)
        # flag bearer at the front
        if n > 0:
            x, y = slot(lane, 0, T)
            fx = int(x) + (1 if face else 1)
            d.line([fx, y - 6, fx, y], fill=(110, 80, 54))
            fl = LANECOL[lane]
            if face: d.rectangle([fx + 1, y - 6, fx + 4, y - 4], fill=fl)
            else: d.rectangle([fx - 3, y - 6, fx, y - 4], fill=fl)
    # flash on each beep (the counted lanes)
    for r in ROWS:
        a = T - r["t"]
        if 0 <= a < .25 and lane_val(r["lane"], T) is not None:
            x, y = slot(r["lane"], 0, T)
            rr = int(3 + 10 * a / .25)
            d.ellipse([x + 1 - rr, y - 2 - rr, x + 1 + rr, y - 2 + rr], outline=WHITE)
    # snowfall
    if snow > 0:
        rs = random.Random(11)
        for j in range(int(160 * snow)):
            x0 = rs.uniform(0, AW); sp = rs.uniform(10, 22); y0 = rs.uniform(0, 200)
            y = SCENE_Y0 + (y0 + T * sp) % (SCENE_Y1 - SCENE_Y0)
            x = (x0 + T * (-6 if face else 6) + 3 * math.sin(T * 2 + j)) % AW
            px[int(x), int(y)] = WHITE
    return img

def scene_text(c, T):
    W = c.t
    for name, s in SIGNS:
        x = screen_x(s * KPX, T)
        if -10 < x < AW + 10:
            text(W, 2 * x + 1, 2 * (HORIZON - 16) - 20, name, fill=INK, align="c")

def fmt_t(x):
    if abs(x - round(x)) < 1e-6: return f"{int(round(x))}"
    if abs(abs(x - int(x)) - .5) < 1e-6: return f"{x:.1f}"
    return f"{int(math.floor(x + .5))}"

def hud(c, T):
    W = c.t
    W.rectangle([16, 12, 344, 98], fill=CREAM); W.rectangle([16, 12, 344, 13], fill=INK); W.rectangle([16, 97, 344, 98], fill=INK)
    text(W, 24, 15, "1812 · THE MARCH ON MOSCOW", fill=INK2)
    v = lane_val("main", T)
    text(W, 24, 32, f"{v:,}", size=40, fill=LANECOL["main"])
    text(W, 24 + 18 * len(f"{v:,}") + 6, 46, "MEN", fill=LANECOL["main"])
    parts = [("north", "NORTH"), ("far", "FAR N.")]
    x = 24
    for lane, lab in parts:
        vv = lane_val(lane, T)
        if vv is None: continue
        s = f"{lab} {vv:,}"; text(W, x, 74, s, fill=LANECOL[lane]); x += 8 * len(s) + 14
    if T < T_TURN:
        text(W, 336, 15, "ADVANCE" if T >= T0 else "JUNE 1812", fill=INK2, align="r")
    else:
        text(W, 336, 15, "RETREAT", fill=COLD, align="r")
    tp = temp_at(T)
    if tp is not None:
        col = mixc(INK, COLD, min(1, -tp["R"] / 15))
        text(W, 336, 32, f"{fmt_t(tp['C'])} °C", size=40, fill=col, align="r")
        text(W, 336, 66, f"{fmt_t(tp['F'])} °F", fill=col, align="r")
        text(W, 336, 80, f"{tp['date'][:6].upper()}", fill=INK2, align="r")

def legend(c, T):
    W = c.t; x = 24
    for lane in ("main", "north", "far"):
        if lane_val(lane, T) is None and T > T0: continue
        W.rectangle([x, 610, x + 8, 618], fill=LANECOL[lane]); text(W, x + 12, 606, LANENAME[lane], fill=LANECOL[lane]); x += 8 * len(LANENAME[lane]) + 30

def route(c, T):
    W = c.t
    W.rectangle([16, 496, 344, 632], fill=CREAM); W.rectangle([16, 496, 344, 497], fill=INK)
    text(W, 180, 500, "EVERY BEEP = ONE COUNT OF THE ARMY", fill=INK, align="c")
    text(W, 180, 518, "1 SOLDIER = 2,000 MEN", fill=INK2, align="c")
    x0, x1, y = 34, 326, 566
    def X(lon): return x0 + (x1 - x0) * (lon - 24.0) / (37.6 - 24.0)
    W.line([x0, y, x1, y], fill=(200, 192, 180), width=2)
    s = s_at(T) if T >= T0 else 24.0
    if s <= 37.6: W.line([x0, y, X(s), y], fill=LANECOL["main"], width=4)
    else:
        W.line([x0, y, x1, y], fill=LANECOL["main"], width=4)
        W.line([X(75.2 - s), y + 6, x1, y + 6], fill=COLD, width=4)
    for name, lon in (("KOWNO", 24.0), ("SMOLENSK", 32.0), ("MOSCOW", 37.6), ("BEREZINA", 28.5)):
        W.rectangle([X(lon) - 2, y - 2, X(lon) + 2, y + 2], fill=INK)
        al = "l" if lon == 24.0 else ("r" if lon == 37.6 else "c")
        xx = X(lon) - 2 if al == "l" else (X(lon) + 3 if al == "r" else X(lon))
        text(W, xx, y + 14 if name != "BEREZINA" else y - 26, name, fill=INK2, align=al)
    lo = lon_at(T) if T >= T0 else 24.0
    mx = X(lo); my = y if s <= 37.6 else y + 6
    W.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=GOLD, outline=INK)

BY = 112
def banner_box(W, yb, tt, sub, big, a, col):
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30); w = min(w, 340)
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=CREAM)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt, size=40, fill=INK, align="c")
        if sub and a > 0.2: text(W, 180, yb + 40, sub, fill=col, align="c")
    else:
        text(W, 180, yb + 3, tt, fill=INK, align="c")
        if sub and a > 0.2: text(W, 180, yb + 21, sub, fill=col, align="c")

def tl(t): return t
TT = {t["date"]: TEMP_T[i] for i, t in enumerate(TEMPS)}
BANNERS = [
    (tstep(0), tstep(0) + 2.4, "KOWNO", "422,000 MEN ENTER RUSSIA", True, LANECOL["main"]),
    (tstep(STEP_OF[30.0]), tstep(STEP_OF[30.0]) + 1.8, "VITEBSK", "MAIN ARMY: 180,000", False, LANECOL["main"]),
    (tstep(STEP_OF[32.0]), tstep(STEP_OF[32.0]) + 1.8, "SMOLENSK", "MAIN ARMY: 145,000", False, LANECOL["main"]),
    (tstep(K_MOSCOW), T_BREAK0 + 2 * BEAT, "MOSCOW", "100,000 MADE IT", True, GOLD),
    (T_BREAK0 + 2 * BEAT, T_RETREAT, "...AND NOW", "THE WAY BACK", True, COLD),
    (TT["18 Oct 1812"], TT["18 Oct 1812"] + 2.4, "RETREAT", "18 OCT 1812 · 0 °C · 32 °F", True, COLD),
    (TT["14 Nov 1812"], TT["14 Nov 1812"] + 2.0, "14 NOV: -26 °C", "-15 °F · 24,000 LEFT", False, COLD),
    (tstep(K_BOBR), tstep(K_BOBR) + 1.6, "BOBR", "THE NORTH COLUMN JOINS", False, LANECOL["north"]),
    (tstep(K_STUD), tstep(K_BEREZ) + 1.6, "BEREZINA", "THE RIVER CROSSING", True, COLD),
    (TT["06 Dec 1812"], TT["06 Dec 1812"] + 2.4, "6 DEC: -37.5 °C", "-35.5 °F · THE COLDEST", True, COLD),
    (T_LASTSTEP, T_LASTSTEP + 2.4, "KOWNO", "BACK OUT OF RUSSIA", True, LANECOL["main"]),
    (T_LASTSTEP + 2.4, T_END, "10,000", "CAME BACK (4,000 + 6,000)", True, LANECOL["main"]),
]
# 14 Nov reading falls between steps: show the main value at that moment instead of a fixed number
def banner(c, T):
    for t0, t1, tt, sub, big, col in BANNERS:
        if t0 <= T < t1:
            if tt.startswith("14 NOV"):
                sub = f"-15 °F · MAIN ARMY {lane_val('main', T):,}"
            banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); scene_text(c, T); route(c, T); legend(c, T); hud(c, T)
    return c

def sc_intro(t):
    T = t; c = frame(T); W = c.t
    W.rectangle([16, 12, 344, 98], fill=CREAM); W.rectangle([16, 12, 344, 14], fill=LANECOL["main"]); W.rectangle([16, 97, 344, 98], fill=INK)
    text(W, 180, 20, "422,000 MEN", size=40, fill=INK, align="c")
    text(W, 180, 54, "MARCHED ON MOSCOW", size=40, fill=INK, align="c")
    if T > .9:
        W.rectangle([180 - 130, 120, 180 + 130, 142], fill=INK)
        text(W, 180, 122, "LISTEN TO WHO COMES BACK", fill=GOLD, align="c")
    if T > 2.4:
        text(W, 180, 156, "= 340,000 + 60,000 + 22,000", fill=INK2, align="c")
    return c

def sc_march(name):
    def f(t):
        T = START[name] + t; c = frame(T); banner(c, T); return c
    return f

def sc_outro(t):
    T = T_END + t; c = frame(T_END - 1e-3); W = c.t
    W.rectangle([16, 12, 344, 300], fill=CREAM); W.rectangle([16, 12, 344, 14], fill=LANECOL["main"])
    text(W, 180, 22, "RUSSIA, 1812 · MINARD'S COUNT", fill=INK2, align="c")
    if t > .2:
        text(W, 180, 44, "422,000 WENT IN", size=40, fill=INK, align="c")
    if t > .7:
        text(W, 180, 80, "10,000 CAME BACK", size=40, fill=LANECOL["main"], align="c")
        text(W, 180, 116, "ABOUT 1 IN 42", fill=LANECOL["main"], align="c")
    if t > 1.3:
        text(W, 180, 140, "COLDEST: -37.5 °C · -35.5 °F", fill=COLD, align="c")
        text(W, 180, 156, "(MINARD: -30 °RÉAUMUR, 6 DEC)", fill=INK2, align="c")
    if t > 1.9:
        text(W, 180, 190, "DATA: C. J. MINARD (1869),", fill=INK2, align="c")
        text(W, 180, 208, "VIA M. FRIENDLY (HISTDATA)", fill=INK2, align="c")
        text(W, 180, 226, "AND STDLIB · MODERN HISTORIANS'", fill=INK2, align="c")
        text(W, 180, 244, "ESTIMATES DIFFER.", fill=INK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for n in NAMES[1:-1]: SCENEFN[n] = sc_march(n)

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [tstep(K_MOSCOW), tstep(K_BEREZ)]
def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    fr = compose_light(SCENEFN[name](t))
    for m in MOMENTS:
        if 0 <= T - m < 0.25:
            a = T - m; s = int(round(7 * FXK * math.exp(-a / 0.07) * math.sin(a * 90))); fr = np.roll(fr, s, axis=1)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.8)) / 0.8)
        if f > 0: fr = (fr * (1 - f) + np.array(FRAME) * f).astype(np.uint8)
    return fr

# ================= music plan =================
PROG = [[62, 65, 69], [58, 62, 65], [55, 58, 62], [57, 61, 64]]       # Dm, Bb, Gm, A
def chord_at(t): return PROG[int((t + 1e-6) // BAR) % 4]
def deg(ch, i, base=0): return ch[i % 3] + 12 * (i // 3) + base
LO, HI = math.log(4000), math.log(340000)
def degree(n): return max(0, min(5, int(round(5 * (math.log(n) - LO) / (HI - LO)))))
LANE_KIND = {"main": "fife", "north": "marimba", "far": "bell"}
LANE_BASE = {"main": 0, "north": 0, "far": 12}
EV = []
def ev(t, kind, **kw): EV.append((t, kind, kw))
INTRO_MOTIF = []
for r in ROWS:
    t = r["t"]; ch = chord_at(t); i = degree(r["n"]); m = deg(ch, i, LANE_BASE[r["lane"]])
    d = 1.5 * BEAT if t < T_TURN else 1.8 * BEAT
    if r["k"] == K_LAST: d = 6 * BEAT
    if r["k"] == K_MOSCOW: d = 4 * BEAT
    ev(t, LANE_KIND[r["lane"]], m=m, d=d, v=.8)
    if t < T_TURN and r["lane"] == "main" and r["k"] != K_MOSCOW:
        ev(t + 1.5 * BEAT, "fife", m=deg(ch, max(0, i - 1)), d=.45 * BEAT, v=.45)     # "DAAA-da"
# intro: the motif of the opening (the full army) twice, quietly
for j in range(4):
    t = j * 2 * BEAT; ch = chord_at(t)
    ev(t, "fife", m=deg(ch, 5 if j % 2 == 0 else 4), d=1.5 * BEAT, v=.55); ev(t + 1.5 * BEAT, "fife", m=deg(ch, 3 if j % 2 == 0 else 4), d=.45 * BEAT, v=.35)
# ending: the opening motif again, one soft voice, after the two last notes ring
for j in range(4):
    t = T_LASTSTEP + 4 * BEAT + j * 2 * BEAT; ch = chord_at(t)
    ev(t, "marimba", m=deg(ch, 5 if j % 2 == 0 else 4), d=1.5 * BEAT, v=.35 - .06 * j)
EV.sort(key=lambda e: e[0])

def bass_degree_from_temp(R):
    if R is None: return None
    if R >= 0: return 2
    if R >= -11: return 1
    if R >= -26: return 0
    return -3                       # -30 °R: root an octave down
def groove():
    G = []
    def g(t, k, **kw): G.append((t, k, kw))
    b = 0.0; n = 0
    while b < T_END - 1e-6:
        bib = n % 4; ch = chord_at(b); root = ch[0] - 24
        while root < 36: root += 12
        mainv = lane_val("main", b) or 0
        if b < T0:                                                    # intro: snare drum alone, then kick
            if n >= 4:
                g(b, "snare", v=.35 + .05 * bib)
                if bib == 3: [g(b + q * BEAT / 4, "snare", v=.25 + .05 * q) for q in range(4)]
            if n >= 4 and bib in (0, 2): g(b, "kick", v=.5)
        elif b < T_BREAK0 - 1e-6:                                     # the march
            big = mainv / 340000
            if bib in (0, 2): g(b, "kick", v=.85)
            if bib in (1, 3): g(b, "snare", v=.7)
            if bib == 3: g(b + BEAT / 2, "snare", v=.35); g(b + .75 * BEAT, "snare", v=.45)
            if big > .7: [g(b + q * BEAT / 4, "snare", v=.18) for q in (1, 3)]
            g(b, "hat", v=.3); g(b + BEAT / 2, "hat", v=.42 if big > .4 else .2)
            g(b, "bass", m=root + (0 if bib in (0, 1) else 7) - (12 if bib in (1, 3) else 0) + (12 if bib in (1, 3) else 0), d=BEAT * .45, v=.8)
            if bib == 0 and big > .3: g(b, "pad", ch=ch, d=BAR, v=.15 + .25 * big)
        elif b < T_RETREAT - 1e-6:                                    # Moscow: bells over the pad, no drums
            if bib == 0: g(b, "pad", ch=ch, d=BAR, v=.3)
            if n % 2 == 0: g(b, "toll", m=50 if (n // 2) % 2 == 0 else 45, d=2 * BEAT, v=.7)
            if bib == 0: g(b, "bass", m=38, d=BAR * .9, v=.5)
        else:                                                         # the retreat
            ending = b >= T_LASTSTEP + 2 * BEAT - 1e-6
            tp = temp_at(b + 1e-3); R = tp["R"] if tp else 0
            fade = 1.0 if not ending else max(.25, 1 - (b - T_LASTSTEP) / (10 * BEAT))
            if bib == 0: g(b, "kick", v=.7 * fade); g(b + .75 * BEAT, "kick", v=.4 * fade)      # heartbeat
            if bib == 2 and not ending: g(b, "brush", v=.35)
            if not ending: g(b, "wind", v=min(1, .1 + -R / 30), d=BEAT)
            if bib == 0:
                bd = bass_degree_from_temp(R)
                m = (ch[bd % 3] - 24 + 12 * (bd // 3)) if bd >= 0 else ch[0] - 36
                while m < 31: m += 12
                g(b, "bass", m=m, d=BAR * .95, v=.85 * fade)
                g(b, "pad", ch=ch, d=BAR, v=(.22 if not ending else .3) * fade)
        b += BEAT; n += 1
    # Moscow & Berezina accents
    g(tstep(K_MOSCOW), "crash", v=.6); g(tstep(K_MOSCOW), "boom", v=.6)
    for q in range(8): g(tstep(K_BEREZ) - 2 * BEAT + q * BEAT / 4, "tom", m=52 - 2 * q, v=.4 + .05 * q)
    g(tstep(K_BEREZ), "crash", v=.8); g(tstep(K_BEREZ), "boom", v=.9)
    g(T_END, "pad", ch=[50, 57, 62, 65], d=3.8, v=.35); g(T_END, "toll", m=38, d=3.5, v=.6)
    return sorted(G, key=lambda e: e[0])
GROOVE_EV = groove()

# ================= Atelier musique export =================
ATELIER_KIND = {"fife": "lead", "marimba": "mallet", "bell": "bell"}
ATELIER_SECS = [("intro", 0.0, T0), ("aller", T0, T_BREAK0), ("Moscou", T_BREAK0, T_RETREAT), ("retraite", T_RETREAT, tstep(K_BEREZ)),
                ("Berezina et retour", tstep(K_BEREZ), T_END), ("fin", T_END, TOTAL)]
def atelier_events():
    out = []
    SCALE = {"kick": .65, "snare": .4, "brush": .2, "hat": .14, "bass": .35, "pad": .14, "toll": .35, "crash": .35, "boom": .5, "tom": .35, "wind": .0}
    MAPK = {"brush": "snare", "toll": "bell", "tom": "snare"}
    for t, k, kw in GROOVE_EV:
        if k == "wind": continue
        v = round(kw.get("v", .5) * SCALE[k], 3); kk = MAPK.get(k, k)
        if k == "pad": out.append((t, "pad", dict(ch=kw["ch"], d=kw["d"], v=v)))
        elif "m" in kw: out.append((t, kk, dict(m=kw["m"], d=kw.get("d", BEAT / 2), v=v)))
        else: out.append((t, kk, dict(v=v)))
    return sorted(out, key=lambda e: e[0])

# ================= audio =================
SR = 44100
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def render_audio(path):
    from scipy.io import wavfile
    from scipy.signal import butter, lfilter
    def lowpass(x, fc, o=2):
        b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
    def highpass(x, fc, o=2):
        b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
    def tt_(dur): return np.arange(int(dur * SR)) / SR
    def env(n, a, d):
        t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    def noise(dur, fc, dec, seed, hp=None):
        n = int(dur * SR); s = lowpass(np.random.RandomState(seed).randn(n), fc)
        if hp: s = highpass(s, hp)
        return s * np.exp(-np.arange(n) / SR * dec)
    def sq(f, dur, duty=.5):
        t = tt_(dur); return np.where((f * t) % 1 < duty, 1.0, -1.0)
    def fife(f, dur):
        t = tt_(max(dur, .2)); vib = 1 + .004 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / .3)
        ph = np.cumsum(f * vib) / SR
        s = lowpass(np.where(ph % 1 < .25, 1., -1.), 2800) * .6 + .5 * np.sin(2 * np.pi * ph)
        return s * np.minimum(1, t / .012) * np.clip((len(t) / SR - t) / .06, 0, 1) * (0.75 + .25 * np.exp(-t / .3))
    def marimba(f, dur):
        dur = max(dur, .6); t = tt_(dur)
        return (np.sin(2*np.pi*f*t) * np.exp(-t/.4) + .35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/.05) + .12*np.sin(2*np.pi*f*10*t)*np.exp(-t/.01)) * np.minimum(1, t/.002)
    def bell(f, dur=1.6):
        dur = max(dur, 1.2); t = tt_(dur)
        return (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4) + .3*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*8)) * env(len(t), .002, .7)
    def toll(f, dur):
        t = tt_(max(dur, 2.5))
        parts = [(.5, 1.0, 1.6), (1.0, .8, 1.2), (1.19, .5, .9), (1.56, .35, .6), (2.0, .3, .5), (2.51, .2, .35), (2.66, .15, .3)]
        s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / dd) for r, a, dd in parts)
        return s * np.minimum(1, t / .003)
    VOICE = {"fife": (fife, .13, .1), "marimba": (marimba, .2, -.35), "bell": (bell, .07, .4)}
    L = np.zeros((int((TOTAL + 3) * SR), 2))
    def put(t, sig, g=1.0, pan=0.0):
        i = int(round(t * SR)); j = min(len(L), i + len(sig))
        if 0 <= i < len(L):
            L[i:j, 0] += g * np.sqrt(.5 * (1 - pan)) * sig[:j - i]
            L[i:j, 1] += g * np.sqrt(.5 * (1 + pan)) * sig[:j - i]
    def kick(v):
        n = int(.42 * SR); t = np.arange(n) / SR
        body = np.sin(2 * np.pi * np.cumsum(46 + 100 * np.exp(-t * 26)) / SR) * np.exp(-t * 7)
        click = lowpass(np.random.RandomState(7).randn(n), 3000) * np.exp(-t * 300)
        return v * .34 * (body + .2 * click)
    def snare(v, seed):
        n = int(.25 * SR); t = np.arange(n) / SR
        tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) + .4 * np.sin(2 * np.pi * 340 * t) * np.exp(-t * 40)
        nz = highpass(lowpass(np.random.RandomState(seed).randn(n), 6500), 1200) * np.exp(-t * 18)
        return v * .15 * (.55 * tone + nz)
    def brush(v, seed):
        n = int(.35 * SR); t = np.arange(n) / SR
        return v * .07 * highpass(lowpass(np.random.RandomState(seed).randn(n), 6000), 900) * np.minimum(1, t / .03) * np.exp(-t * 9)
    def hat(v, seed): return v * .045 * noise(.05, 10000, 110, seed, 7000)
    def tom(v, m):
        n = int(.3 * SR); t = np.arange(n) / SR; f = mtof(m)
        return v * .3 * np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t * 25))) / SR) * np.exp(-t * 9)
    def bass(m, d_, v):
        f = mtof(m); n = int(d_ * SR); t = np.arange(n) / SR
        body = lowpass(sq(f, d_, .5), 500 + 600 * v) * .6 + 1.2 * np.sin(2 * np.pi * f * t)
        return v * .09 * body * np.minimum(1, t / .006) * np.exp(-t / max(.15, d_ * .9)) * np.clip((d_ - t) / .03, 0, 1)
    def pad(chd, d_, v):
        n = int(d_ * SR); t = np.arange(n) / SR
        saw = sum(2 * ((mtof(m) * dd * t) % 1) - 1 for m in chd for dd in (.995, 1.005))
        return v * .02 * lowpass(saw, 1100, 2) * np.minimum(1, t / .3) * np.clip((d_ - t) / .35, 0, 1)
    def wind(v, d_, seed):
        n = int(d_ * SR); t = np.arange(n) / SR
        s = lowpass(highpass(np.random.RandomState(seed).randn(n), 300), 1400 + 1200 * v)
        return v * .035 * s * (0.7 + .3 * np.sin(2 * np.pi * (.3 + seed % 5 * .05) * t))
    def boom(v):
        n = int(2.2 * SR); t = np.arange(n) / SR
        return v * .5 * np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-t * 6)) / SR) * np.exp(-t * 1.6)
    for q, (t, kind, kw) in enumerate(GROOVE_EV):
        v = kw.get("v", .5)
        if kind == "kick": put(t, kick(v))
        elif kind == "snare": put(t, snare(v, 2000 + q), pan=.08)
        elif kind == "brush": put(t, brush(v, 2000 + q), pan=.1)
        elif kind == "hat": put(t, hat(v, 3000 + q), pan=-.25)
        elif kind == "tom": put(t, tom(v, kw["m"]), pan=(kw["m"] - 46) / 14)
        elif kind == "bass": put(t, bass(kw["m"], kw["d"], v))
        elif kind == "pad": put(t, pad(kw["ch"], kw["d"], v))
        elif kind == "toll": put(t, .09 * v * toll(mtof(kw["m"]), kw["d"] + 2.5), pan=-.2)
        elif kind == "wind": put(t, wind(v, kw["d"] + .3, q), pan=.3 * math.sin(q))
        elif kind == "crash": put(t, noise(2.2, 11000, 1.8, 77 + q, 4000), .07 * v / .6)
        elif kind == "boom": put(t, boom(v))
    for t, kind, kw in EV:
        fn, g, pan = VOICE[kind]
        put(t, g * kw["v"] / .8 * fn(mtof(kw["m"]), kw["d"]), pan=pan)
    # a soft echo on the retreat notes (the cold, empty space)
    def reverb(x, mix=.22, size=.8):
        out = x.copy()
        for dl, gg in [(.083, .5), (.127, .42), (.191, .35), (.263, .28), (.347, .22), (.461, .16), (.613, .11), (.83, .07)]:
            nn = int(dl * size * SR); out[nn:] += gg * .6 * x[:-nn]
        return (1 - mix) * x + mix * np.stack([lowpass(out[:, q], 5000) for q in (0, 1)], 1)
    L = reverb(L)
    L = L / (np.max(np.abs(L)) + 1e-9); L = np.tanh(1.5 * L) / np.tanh(1.5)
    tt = np.arange(len(L)) / SR; L *= np.clip((TOTAL - tt) / 1.4, 0, 1)[:, None]
    L = L[:int(TOTAL * SR)]
    L = L / (np.max(np.abs(L)) + 1e-9) * .89
    wavfile.write(path, SR, (L * 32767).astype(np.int16)); print(path, round(len(L) / SR, 2), "s")

def render_scene(args):
    idx, out = args; name = NAMES[idx]; dur = DUR[name]
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    nf = int(round((START[name] + dur) * FPS)) - int(round(START[name] * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    f0 = int(round(START[name] * FPS))
    for f in range(nf): p.stdin.write(render_frame(idx, max(0.0, (f0 + f) / FPS - START[name])).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, fin); return fin

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "audio":
        render_audio(out); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print("total", round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES})
        print("moscow", round(tstep(K_MOSCOW), 2), "retreat", round(T_RETREAT, 2), "bobr", round(tstep(K_BOBR), 2), "berezina", round(tstep(K_BEREZ), 2), "last", round(T_LASTSTEP, 2), "end", round(T_END, 2))
        print("temps", [(t["date"], round(TEMP_T[i], 2)) for i, t in enumerate(TEMPS)])
        print("events", len(ROWS), "steps", len(ORDERS), "drops", len(DROPS))
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n}'\n" for n in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{out}/{sys.argv[3]}"], check=True)
    else:
        from multiprocessing import Pool
        only = sys.argv[3:]
        idxs = [i for i, n in enumerate(NAMES) if not only or n in only]
        with Pool(min(6, os.cpu_count() or 3)) as pool: print(pool.map(render_scene, [(i, out) for i in idxs]))
