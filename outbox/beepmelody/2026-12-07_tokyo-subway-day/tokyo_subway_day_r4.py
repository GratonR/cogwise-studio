"""BEEPMELODY — Tokyo's trains, one weekday  (tokyo-subway-day, retravail r4 : la foule)  · co-pilote
Decisions : r1 « tozai » = 1 note = 1 Tozai line train (Kiba -> Monzen-nakacho, towards central Tokyo), 291 trains a day ;
r2 « paris » = Guillaume's « Midi · la suite (version courte) », A minor 132 BPM, Paris instruments
(score : tokyo_subway_day_r2_score.py -> out/plan.json, 1 hour = 2 bars so the note density is the real train frequency).
Rework note (8 déc.) : « mettre les personnes comme pour Paris, ça crée du mouvement » -> a crowd of
commuters on a wider platform, 1 commuter = 100 people (CROWD=a drop like Paris | b they board | c salarymen board).
Rework note (7 déc.) : big plain numbers (people, not %), music in the spirit of the Paris video, nicer train cars.

Scene : Tokyo skyline + street above ; underground, the Monzen-nakacho platform : every note, a new 10-car train
(stainless, sky-blue band) slides in ; a big card counts the trains (TRAIN n OF 291) and the places offered (1,424 per train) ;
in the rush the card shows the 2025 survey (64,800 riders in 27 trains = 2,400 per train, 160 %). Bottom : trains per hour.
Data : tokyo_subway_day_tozai.csv (MLIT 2015 Census, capacity per band / 1,424) + tokyo_subway_day_peak2025.csv (MLIT FY2025).

    python3 tokyo_subway_day_r2.py info out | at out <T> ... | render out | final out x.mp4   (out/plan.json + out/music.wav)
"""
import sys, os, math, random, subprocess, csv, json
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx

FXK = float(os.environ.get("PI_FX", "0.5"))
OUTD = os.environ.get("TSD_OUT", os.path.join(HERE, "out_tokyo_r2"))

# ================= data =================
ROWS = list(csv.DictReader(open(os.path.join(HERE, "tokyo_subway_day_tozai.csv"))))
BANDS = [r["band"] for r in ROWS]
TRAINS = {r["band"]: int(r["trains"]) for r in ROWS}
CAP = {r["band"]: int(r["capacity_places"]) for r in ROWS}
PER_TRAIN = 1424
assert all(CAP[b] == TRAINS[b] * PER_TRAIN for b in BANDS) and sum(TRAINS.values()) == 291
PK = next(r for r in csv.DictReader(open(os.path.join(HERE, "tokyo_subway_day_peak2025.csv"))) if r["line"] == "Tozai")
PK_TRAINS, PK_RIDERS, PK_CAP, PK_PCT = int(PK["trains"]), int(PK["riders"]), int(PK["capacity"]), int(PK["crowding_pct"])
assert (PK_TRAINS, PK_RIDERS, PK_CAP, PK_PCT) == (27, 64800, 40500, 160)
PK_PER = PK_RIDERS // PK_TRAINS                       # 2,400 riders per train
PK_GAP = 3600 / PK_TRAINS                             # 133.3 s = 2 min 13 s

def band_hours(b):
    """(start, end) in hours of the day; first band drawn from 5:00 (sky only, never written on screen)"""
    a, z = b.split("～")
    s = 5.0 if a == "始発" else int(a.split(":")[0]) + int(a.split(":")[1]) / 60
    if z == "終発": e = 24.5
    else: hh, mm = z.split(":"); e = int(hh) + (int(mm) + 1) / 60
    return s, e
def hm(h):
    h24 = int(h) % 24; m = int(round((h - int(h)) * 60))
    if m == 60: h24, m = (h24 + 1) % 24, 0
    return f"{(h24 % 12) or 12}:{m:02d} {'AM' if h24 < 12 else 'PM'}"
def blabel(b):
    a, z = b.split("～")
    if a == "始発": return "FIRST TRAIN - 7:00 AM"
    if z == "終発": return "MIDNIGHT - LAST TRAIN"
    s, e = band_hours(b); return f"{hm(s)} - {hm(e)}"
# trains per clock hour (bands of 30 min summed, 2-hour bands averaged) : 7 AM -> 11 PM
HOURLY = {}
for b in BANDS[1:-1]:
    s, e = band_hours(b); n = TRAINS[b]; span = e - s
    for h in range(int(s), int(math.ceil(e - 1e-6))):
        HOURLY[h] = HOURLY.get(h, 0) + n / span * min(1, (min(e, h + 1) - max(s, h)) / 1)
HOURLY = {h: round(v, 1) for h, v in HOURLY.items()}
assert HOURLY[8] == 26 and HOURLY[10] == 13

PLAN = json.load(open(os.path.join(OUTD, "plan.json")))
NOTES = PLAN["notes"]; assert len(NOTES) == 291
SECS = PLAN["secs"]; BEAT = 60 / PLAN["bpm"]
NAMES = ["wake", "rise", "drop", "breath", "rise2", "drop2", "end"]
LAST_NOTE = NOTES[-1]["t"]
T_OUTRO = round(SECS[-1]["t1"], 2)                    # end of the song's last bar (70.96 s)
TOTAL = round(T_OUTRO + 3.6, 2)
CUTS = [0.0] + [s["t0"] for s in SECS[1:]] + [TOTAL]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}
NT = [e["t"] for e in NOTES]
BAND_OF = [e["band"] for e in NOTES]
J_IN_BAND = []
for i, e in enumerate(NOTES):
    J_IN_BAND.append(sum(1 for q in NOTES[:i] if q["band"] == e["band"]))
RUSH = {"7:30～7:59", "8:00～8:29", "8:30～8:59"}
PEAKBANDS = {"8:00～8:29", "8:30～8:59"}               # inside the 2025 survey's busiest hour (7:50-8:50)

def note_at(T):
    lo, hi = 0, len(NT)
    while lo < hi:
        mid = (lo + hi) // 2
        if NT[mid] <= T + 1e-6: lo = mid + 1
        else: hi = mid
    return lo - 1
def first_note_of_band(b): return min(e["t"] for e in NOTES if e["band"] == b)
def clock(T):
    """hour of the day shown by the scene : band start + share of the band's trains already in"""
    k = note_at(T)
    if k < 0: return 5.0
    b = BAND_OF[k]; s, e = band_hours(b); n = TRAINS[b]
    nxt = NT[k + 1] if k + 1 < len(NT) else NT[k] + 1.0
    f = (J_IN_BAND[k] + min(1, (T - NT[k]) / max(.05, nxt - NT[k]))) / n
    return s + (e - s) * f
def num(v): return f"{int(round(v)):,}"

# ================= palette (light, Tokyo) =================
INK, INK2 = (34, 40, 58), (104, 112, 132)
CREAM, WHITE = (250, 248, 242), (255, 255, 255)
SKYB, SKYB2 = (0, 158, 206), (0, 110, 160)            # Tozai line colour (sky blue)
NAVY = (24, 44, 92)
STEEL, STEEL2, STEEL3 = (214, 220, 226), (178, 186, 196), (132, 140, 152)
TILE, TILE2 = (232, 236, 238), (210, 216, 220)
AMBER, AMBER2 = (240, 170, 40), (196, 120, 20)
RED = (214, 64, 60)
HUDBG = CREAM; FRAME = TILE
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))
SKY = {0: ((16, 22, 52), (34, 44, 88)), 5: ((30, 36, 80), (110, 80, 120)), 6: ((96, 120, 190), (250, 170, 120)),
       8: ((120, 180, 236), (200, 228, 248)), 12: ((100, 170, 236), (190, 224, 250)), 17: ((110, 160, 220), (250, 200, 150)),
       19: ((70, 80, 150), (248, 140, 100)), 20: ((40, 44, 100), (120, 80, 130)), 21: ((20, 26, 64), (40, 48, 96)), 24: ((16, 22, 52), (34, 44, 88))}
def sky_cols(hf):
    ks = sorted(SKY); hf = hf % 24
    for a, b in zip(ks, ks[1:]):
        if a <= hf <= b:
            t = (hf - a) / (b - a); return mixc(SKY[a][0], SKY[b][0], t), mixc(SKY[a][1], SKY[b][1], t)
    return SKY[0]
def nightness(hf):
    h = hf % 24
    if h < 5.5 or h >= 22: return 1.0
    if h < 7: return 1 - (h - 5.5) / 1.5
    if h < 18.5: return 0.0
    return (h - 18.5) / 3.5

# ================= art layout (art px 180 x 320) =================
SKY_Y0, SKY_Y1 = 22, 92
UND_Y0 = 104                                          # underground starts
WALL_Y1 = 200
CAR_Y0, CAR_Y1 = 196, 233                             # train body (roof -> skirt)
RAIL_Y = 236
PLAT_Y = 238                                          # platform edge (foreground)
GRAPH_Y0 = 274                                        # (r4) taller platform for the crowd
CAR_W = 92; GAP = 2
random.seed(7)
SKYLINE = []
x = 0
while x < AW:
    w = random.randint(7, 15); h = random.randint(12, 30); SKYLINE.append((x, w, h)); x += w
WIN = [(random.random() < .45) for _ in range(600)]
CROWD = os.environ.get("TSD_CROWD", "a")   # r4 tranchée : A « façon Paris »
PER_FIG = 100                                          # 1 commuter on screen = 100 people
random.seed(11)
PSEED = [(random.randrange(8), random.random(), random.random()) for _ in range(400)]
HEAD = [(30, 30, 36), (46, 40, 36), (60, 50, 44), (24, 24, 30)]
COAT = [(48, 52, 66), (34, 38, 50), (70, 74, 88), (220, 222, 228), (96, 100, 112), (52, 70, 110), (120, 84, 70), (40, 44, 48)]

def draw_sky_street(d, hf):
    top, bot = sky_cols(hf)
    for y in range(SKY_Y0, SKY_Y1):
        d.line([0, y, AW, y], fill=mixc(top, bot, (y - SKY_Y0) / (SKY_Y1 - SKY_Y0)))
    h = hf % 24; day = 6.0 <= h <= 18.8
    if day:
        p = (h - 6) / 12.8; sx = 12 + p * (AW - 24); sy = SKY_Y1 - 24 - math.sin(p * math.pi) * 36
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 214, 90)); d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 240, 170))
    else:
        hh = (h - 18.8) % 24; p = min(1, hh / 11); sx = 14 + p * (AW - 28); sy = SKY_Y1 - 30 - math.sin(p * math.pi) * 26
        d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(236, 236, 220)); d.ellipse([sx - 2, sy - 6, sx + 7, sy + 3], fill=top)
        random.seed(3)
        for _ in range(26):
            d.point([random.randrange(AW), random.randrange(SKY_Y0 + 2, SKY_Y1 - 34)], fill=(230, 230, 250))
    n = nightness(hf)
    bcol = mixc((96, 106, 134), (28, 32, 58), n)
    # broadcast tower (lattice, 2 decks)
    tx, ty = 132, SKY_Y1
    for j in range(64):
        w = max(1, int(7 * (1 - j / 64) ** 1.4)); d.line([tx - w, ty - j, tx + w, ty - j], fill=bcol)
    for yy in (ty - 36, ty - 46):
        d.rectangle([tx - 4, yy - 2, tx + 4, yy + 1], fill=mixc(bcol, WHITE, .15))
    d.line([tx, ty - 64, tx, ty - 70], fill=bcol)
    if n > .5:
        d.point([tx, ty - 70], fill=(255, 90, 80)); d.rectangle([tx - 4, ty - 37, tx + 4, ty - 36], fill=(140, 200, 255))
    k_ = 0
    for (x, w, h) in SKYLINE:
        if 124 <= x <= 140: h = min(h, 14)
        d.rectangle([x, SKY_Y1 - h, x + w - 2, SKY_Y1], fill=bcol)
        for wy in range(SKY_Y1 - h + 3, SKY_Y1 - 2, 3):
            for wx in range(x + 2, x + w - 3, 3):
                k_ += 1
                if WIN[k_ % 600]: d.point([wx, wy], fill=(255, 220, 130) if n > .5 else mixc(bcol, WHITE, .22))
    # street + station entrance (canopy with the line colour)
    d.rectangle([0, SKY_Y1, AW, UND_Y0], fill=mixc((150, 148, 146), (60, 62, 76), n * .7))
    d.rectangle([0, SKY_Y1, AW, SKY_Y1], fill=(110, 108, 106))
    ex = 24
    d.rectangle([ex, SKY_Y1 - 14, ex + 36, SKY_Y1 - 11], fill=SKYB)        # canopy
    d.rectangle([ex, SKY_Y1 - 11, ex + 36, SKY_Y1 - 10], fill=SKYB2)
    d.rectangle([ex + 1, SKY_Y1 - 10, ex + 2, SKY_Y1], fill=STEEL3); d.rectangle([ex + 34, SKY_Y1 - 10, ex + 35, SKY_Y1], fill=STEEL3)
    for s in range(5): d.rectangle([ex + 4 + s, SKY_Y1 + 2 + s * 2, ex + 32 - s, SKY_Y1 + 3 + s * 2], fill=(112, 110, 108))
    # street lamp
    d.rectangle([84, SKY_Y1 - 18, 84, SKY_Y1], fill=(60, 62, 70)); d.rectangle([82, SKY_Y1 - 20, 87, SKY_Y1 - 18], fill=(200, 196, 186) if n < .5 else (255, 230, 150))
    return n

def draw_station(d):
    # ceiling + strip lights
    d.rectangle([0, UND_Y0, AW, UND_Y0 + 7], fill=(196, 200, 204))
    d.rectangle([0, UND_Y0 + 7, AW, UND_Y0 + 7], fill=(160, 166, 172))
    for lx in range(6, AW, 30): d.rectangle([lx, UND_Y0 + 4, lx + 18, UND_Y0 + 5], fill=(255, 252, 236))
    # wall tiles (track wall)
    d.rectangle([0, UND_Y0 + 8, AW, WALL_Y1], fill=TILE)
    for y in range(UND_Y0 + 8, WALL_Y1, 5):
        d.line([0, y, AW, y], fill=TILE2)
        off = 4 if (y // 5) % 2 else 0
        for x in range(off, AW, 8): d.line([x, y, x, y + 4], fill=TILE2)
    # line-colour stripe along the wall
    d.rectangle([0, 186, AW, 189], fill=SKYB); d.rectangle([0, 190, AW, 190], fill=NAVY)
    # station name board
    d.rectangle([18, 113, 162, 136], fill=WHITE); d.rectangle([18, 113, 162, 114], fill=(190, 196, 200))
    d.rectangle([18, 133, 162, 136], fill=SKYB)
    d.ellipse([22, 117, 34, 129], fill=SKYB); d.ellipse([25, 120, 31, 126], fill=WHITE)
    # track bed + rails
    d.rectangle([0, WALL_Y1, AW, PLAT_Y], fill=(70, 68, 72))
    d.rectangle([0, RAIL_Y, AW, RAIL_Y], fill=(170, 170, 176))
    # platform (foreground)
    d.rectangle([0, PLAT_Y, AW, GRAPH_Y0], fill=(150, 150, 154))
    d.rectangle([0, PLAT_Y, AW, PLAT_Y + 1], fill=(236, 236, 230))
    d.rectangle([0, PLAT_Y + 3, AW, PLAT_Y + 5], fill=(244, 200, 40))       # tactile strip
    for x in range(0, AW, 3): d.point([x, PLAT_Y + 4], fill=(214, 170, 20))

def draw_car(d, x0, lead, packed, seed, door_open):
    """one stainless car, x0 = left edge, CAR_W wide. lead = cab at the left (front)"""
    y0, y1 = CAR_Y0, CAR_Y1
    x1 = x0 + CAR_W - 1
    if x1 < -2 or x0 > AW + 2: return
    # roof
    d.rectangle([x0 + 2, y0, x1 - 2, y0 + 3], fill=STEEL3)
    d.rectangle([x0 + 2, y0, x1 - 2, y0], fill=STEEL)
    for vx in (x0 + 20, x1 - 24): d.rectangle([vx, y0 - 2, vx + 8, y0 - 1], fill=STEEL2)    # air-con units
    # body
    for y in range(y0 + 4, y1 - 4):
        t = (y - y0 - 4) / (y1 - y0 - 8)
        d.line([x0, y, x1, y], fill=mixc((236, 240, 244), STEEL2, t * .8))
    d.line([x0, y0 + 4, x1, y0 + 4], fill=WHITE)
    # sky-blue band + navy pinstripe under the windows, thin band at the top
    d.rectangle([x0, y0 + 21, x1, y0 + 24], fill=SKYB); d.rectangle([x0, y0 + 25, x1, y0 + 25], fill=NAVY)
    d.rectangle([x0, y0 + 6, x1, y0 + 6], fill=SKYB)
    # windows + doors (4 doors per car)
    doors = [x0 + 6 + q * 22 for q in range(4)]
    rr = random.Random(seed)
    for q, dx in enumerate(doors):
        # window between doors
        wx0, wx1 = dx + 10, dx + 19
        if q < 3 and wx1 < x1 - 3:
            d.rectangle([wx0, y0 + 9, wx1, y0 + 18], fill=(44, 60, 86))
            d.rectangle([wx0, y0 + 9, wx1, y0 + 9], fill=(30, 40, 60))
            heads = 5 if packed else rr.randint(0, 3)
            for hcount in range(heads):
                hx = wx0 + 1 + (hcount * 2 + rr.randint(0, 1)) % (wx1 - wx0 - 1)
                hy = y0 + 13 + rr.randint(0, 2) - (1 if packed and hcount % 2 else 0)
                d.rectangle([hx, hy, hx + 1, y0 + 18], fill=COAT[(seed + hcount) % 8])
                d.rectangle([hx, hy - 2, hx + 1, hy - 1], fill=HEAD[hcount % 4])
            d.line([wx0 + 2, y0 + 17, wx0 + 6, y0 + 10], fill=(110, 130, 160))   # reflection
        # door
        dc = (196, 202, 210)
        if door_open:
            d.rectangle([dx - 1, y0 + 8, dx + 7, y1 - 5], fill=(60, 66, 76))
        else:
            d.rectangle([dx, y0 + 8, dx + 7, y1 - 5], fill=dc)
            d.rectangle([dx, y0 + 8, dx, y1 - 5], fill=STEEL3); d.rectangle([dx + 7, y0 + 8, dx + 7, y1 - 5], fill=STEEL3)
            d.line([dx + 3, y0 + 8, dx + 3, y1 - 5], fill=STEEL3)
            d.rectangle([dx + 1, y0 + 10, dx + 2, y0 + 17], fill=(44, 60, 86)); d.rectangle([dx + 5, y0 + 10, dx + 6, y0 + 17], fill=(44, 60, 86))
            d.rectangle([dx + 1, y0 + 21, dx + 6, y0 + 24], fill=SKYB2)
    # car ends
    d.rectangle([x0, y0 + 4, x0, y1 - 4], fill=STEEL3); d.rectangle([x1, y0 + 4, x1, y1 - 4], fill=STEEL3)
    # skirt + bogies
    d.rectangle([x0 + 1, y1 - 4, x1 - 1, y1 - 2], fill=(56, 58, 64))
    for bx in (x0 + 14, x1 - 22):
        d.rectangle([bx, y1 - 3, bx + 10, y1], fill=(40, 42, 46))
        d.ellipse([bx, y1 - 2, bx + 3, y1 + 1], fill=(28, 28, 30)); d.ellipse([bx + 7, y1 - 2, bx + 10, y1 + 1], fill=(28, 28, 30))
    if lead:
        # cab : sloped nose, dark windscreen, headlight, destination display
        for j in range(8):
            d.line([x0 - 8 + j, y0 + 4 + max(0, 6 - j), x0 - 8 + j, y1 - 4], fill=mixc((236, 240, 244), STEEL2, .3))
        d.polygon([(x0 - 6, y0 + 9), (x0 - 1, y0 + 6), (x0 + 4, y0 + 6), (x0 + 4, y0 + 18), (x0 - 7, y0 + 18)], fill=(30, 36, 50))
        d.rectangle([x0 - 4, y0 + 8, x0 + 3, y0 + 10], fill=(20, 20, 24)); d.rectangle([x0 - 3, y0 + 8, x0 + 1, y0 + 9], fill=(255, 176, 40))
        d.rectangle([x0 - 8, y0 + 21, x0 + 4, y0 + 24], fill=SKYB)
        d.rectangle([x0 - 8, y0 + 26, x0 - 5, y0 + 27], fill=(255, 250, 210))   # headlight
        d.rectangle([x0 - 8, y1 - 4, x0 + 4, y1 - 2], fill=(56, 58, 64))
        # pantograph
        d.line([x0 + 30, y0 - 1, x0 + 36, y0 - 6], fill=(60, 60, 66)); d.line([x0 + 42, y0 - 1, x0 + 36, y0 - 6], fill=(60, 60, 66))
        d.line([x0 + 31, y0 - 6, x0 + 41, y0 - 6], fill=(60, 60, 66))
    # gangway to the next car
    d.rectangle([x1 + 1, y0 + 8, x1 + GAP, y1 - 6], fill=(40, 40, 44))

def train_x(T, k):
    """x of the cab of train k (note k) at time T, or None. Arrives on its note, leaves when the next one comes."""
    t0 = NT[k]; nxt = NT[k + 1] if k + 1 < len(NT) else NT[k] + 1.5
    gap = nxt - t0
    arr = min(.32, .55 * gap)                          # quick slide-in, braking at the end
    STOP = 22
    if T < t0: return None
    a = T - t0
    if a < arr:
        u = a / arr; return STOP + (AW + 30 - STOP) * (1 - u) ** 2.2
    if k + 1 < len(NT) and T >= nxt:                    # leaving to the left as the next one comes in
        u = (T - nxt) / max(.06, min(.3, .55 * ((NT[k + 2] if k + 2 < len(NT) else nxt + 1) - nxt)))
        return STOP - (u ** 1.6) * (CAR_W * 2 + 60) if u < 1 else None
    return STOP

def draw_trains(d, T):
    k = note_at(T)
    if k < 0: return
    for q in (k - 1, k):
        if q < 0: continue
        x = train_x(T, q)
        if x is None: continue
        packed = BAND_OF[q] in RUSH
        door = (T - NT[q]) > .5 and (q == k) and (k + 1 >= len(NT) or NT[k + 1] - T > .25)
        for c in range(3):
            draw_car(d, int(x) + c * (CAR_W + GAP), c == 0, packed, q * 7 + c, door)

PARIS_COL = [(214, 64, 60), (40, 90, 170), (60, 60, 70), (232, 170, 40), (90, 140, 80), (150, 90, 160), (200, 120, 90), (70, 150, 170)]
SUIT = [(34, 38, 50), (48, 52, 66), (24, 26, 34), (70, 74, 88), (40, 44, 48), (52, 56, 72), (30, 34, 44), (60, 62, 70)]
SKIN = [(236, 196, 160), (224, 180, 140), (240, 206, 172), (214, 170, 132)]
HAIR = [(30, 30, 36), (46, 40, 36), (24, 24, 30), (60, 50, 44)]
def figs_for(k):
    """(inside capacity, over capacity) figures for train k : peak bands = MLIT 2025 riders (2,400 -> 24, 14 fit + 10 over),
    other bands = capacity of the train (1,424 places -> 14)"""
    cap = int(round(PER_TRAIN / PER_FIG))
    if BAND_OF[k] in PEAKBANDS: return cap, int(round(PK_PER / PER_FIG)) - cap
    return cap, 0
DOORS = [22 + 6 + q * 22 + c * (CAR_W + GAP) for c in range(2) for q in range(4)]   # door x when the train is stopped (STOP=22)
SC = 1 if CROWD == "a" else 2
def person(d, x, y, k, p, over, bob, front=True):
    c = (k * 7 + p * 3) % 8
    d0 = d
    class _R:
        def rectangle(self, box, fill):
            x0, y0, x1, y1 = box
            d0.rectangle([x + (x0 - x) * SC, y + (y0 - y) * SC, x + (x1 - x + 1) * SC - 1, y + (y1 - y + 1) * SC - 1], fill=fill)
    d = _R()
    if CROWD == "c":
        body = SUIT[c]; skin = SKIN[p % 4]
        d.rectangle([x + 1, y - 10 - bob, x + 3, y - 8 - bob], fill=skin)
        d.rectangle([x + 1, y - 11 - bob, x + 3, y - 11 - bob], fill=HAIR[p % 4])
        d.rectangle([x, y - 7 - bob, x + 4, y - 3], fill=body)
        d.rectangle([x + 2, y - 7 - bob, x + 2, y - 5 - bob], fill=WHITE)          # shirt
        if p % 3 == 0: d.rectangle([x + 4, y - 4, x + 6, y - 2], fill=(60, 40, 30))  # briefcase
    else:
        body = PARIS_COL[c]
        d.rectangle([x + 1, y - 10 - bob, x + 3, y - 8 - bob], fill=SKIN[p % 4])
        d.rectangle([x, y - 7 - bob, x + 4, y - 3], fill=body)
    if over:   # over capacity : red outline cue (they do not fit)
        d.rectangle([x - 1, y - 12 - bob, x + 5, y - 12 - bob], fill=RED)
    d.rectangle([x + 1, y - 2, x + 1, y], fill=(50, 50, 60)); d.rectangle([x + 3, y - 2, x + 3, y], fill=(50, 50, 60))

def crowd_pos(p):
    if SC == 1:
        row, col = divmod(p, 26)
        return 4 + col * 6.8 + (row % 2) * 3.4, GRAPH_Y0 - 9 - row * 8
    row, col = divmod(p, 12)
    return 4 + col * 14.2 + (1 - row) * 7, GRAPH_Y0 - 8 - (1 - row) * 9

def draw_crowd(d, T):
    """(r4) one commuter = 100 people. a : each train's riders drop onto the platform (Paris) ;
    b/c : they drop in, then walk into the doors once the train has stopped"""
    k = note_at(T)
    if k < 0: return
    groups = [k]
    if CROWD in ("b", "c") and k + 1 < len(NT): groups = [k]   # riders of train k board train k
    for q in groups:
        fit, over = figs_for(q); n = fit + over
        age = T - NT[q]
        nxt = NT[q + 1] if q + 1 < len(NT) else NT[q] + 1.5
        gap = nxt - NT[q]
        for p in range(n):
            x, yb = crowd_pos(p)
            delay = (p / max(n, 1)) * min(.18, .45 * gap)
            if age < delay: continue
            drop = 1 - ease((age - delay) / min(.12, .3 * gap))
            y = yb - 22 * drop
            ph = PSEED[p % 400][1]
            bob = 1 if ((T * 4 + ph * 4) % 2) < 1 and age > .5 else 0
            if CROWD in ("b", "c"):
                # board : after the train has stopped (arrival ~ min(.32, .55 gap)), walk up to the nearest door
                t_b = min(.32, .55 * gap) + (p % 5) * .012 * min(1, gap / .3)
                dur = max(.04, min(.6, .38 * gap))
                u = (age - t_b) / dur
                if u >= 1 and p < fit: continue                  # inside the train
                if u > 0:
                    u = min(1, u)
                    dx = min(DOORS, key=lambda X: abs(X - x)) + 1
                    if p >= fit: u = min(u, .7); dx = x + (dx - x) * .9   # the over-capacity ones squeeze at the doors
                    x = x + (dx - x) * ease(u); y = y + (PLAT_Y + 9 - y) * ease(u)
            person(d, int(x), int(y), q, p, p >= fit, bob)

def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    hf = clock(T)
    n = draw_sky_street(d, hf)
    draw_station(d)
    draw_trains(d, T)
    draw_crowd(d, T)
    d.rectangle([0, GRAPH_Y0, AW, AH], fill=TILE)
    if n > 0:                                           # night only touches the sky and the street (the platform is underground)
        a = np.asarray(img).astype(np.float32)
        a[SKY_Y1:UND_Y0] = a[SKY_Y1:UND_Y0] * (1 - .35 * n) + np.array([26, 30, 66], np.float32) * .35 * n
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img

# ================= text layer (360 x 640) =================
def sign_text(c, T):
    W = c.t
    text(W, 2 * 38, 2 * 114 + 2, "MONZEN-NAKACHO", size=20, fill=INK)
    text(W, 2 * 38, 2 * 114 + 20, "TOZAI LINE · TO CENTRAL TOKYO", fill=INK2)

def card(c, T):
    W = c.t; k = note_at(T)
    if k < 0: return
    b = BAND_OF[k]; age = T - NT[k]
    y = 2 * 140
    W.rectangle([16, y, 344, y + 84], fill=CREAM); W.rectangle([16, y, 344, y + 2], fill=SKYB2)
    text(W, 180, y + 6, f"TRAIN {k + 1} OF 291", size=40, fill=INK if age > .12 else SKYB2, align="c")
    text(W, 180, y + 42, f"{blabel(b)} · {TRAINS[b]} TRAINS", fill=INK2, align="c")
    if b in PEAKBANDS:
        text(W, 180, y + 62, f"ABOUT {num(PK_PER)} ABOARD · {PK_PCT}% FULL", fill=RED, align="c")
    else:
        text(W, 180, y + 62, f"{num((k + 1) * PER_TRAIN)} PLACES SO FAR", fill=SKYB2, align="c")

def graph(c, T):
    W = c.t; y0, y1 = 2 * GRAPH_Y0 + 4, 636
    W.rectangle([10, y0, 350, y1], fill=HUDBG); W.rectangle([10, y0, 350, y0 + 1], fill=INK)
    text(W, 180, y0 + 3, "TOZAI LINE · TRAINS PER HOUR", fill=INK, align="c")
    base = y1 - 20; top = y0 + 38; HRS = list(range(7, 24)); bw = 17; x0 = 180 - bw * len(HRS) / 2
    k = note_at(T); hf = clock(T) if k >= 0 else 0
    cur = int(hf) if k >= 0 else None
    done_h = hf if k >= 0 else 0
    for q, h in enumerate(HRS):
        x = x0 + q * bw
        if k >= 0 and h <= done_h - 1e-6 and BAND_OF[k] != BANDS[0]:
            hgt = (base - top) * HOURLY[h] / 26
            col = AMBER if h == cur else (RED if HOURLY[h] >= 26 else mixc(SKYB, CREAM, .25))
            W.rectangle([x + 2, base - hgt, x + bw - 2, base], fill=col)
        else:
            W.rectangle([x + 2, base - 1, x + bw - 2, base], fill=mixc(INK2, CREAM, .5))
        if h in (7, 9, 12, 15, 18, 21):
            text(W, x + bw / 2, base + 2, f"{(h % 12) or 12}{'A' if h < 12 else 'P'}", fill=INK2, align="c")
    if k >= 0 and BAND_OF[k] != BANDS[0] and BAND_OF[k] != BANDS[-1] and cur in HOURLY:
        text(W, 180, y0 + 18, f"{hm(cur)}: {num(HOURLY[cur]) if HOURLY[cur] == int(HOURLY[cur]) else HOURLY[cur]} TRAINS", fill=AMBER2, align="c")
    elif k >= 0 and BAND_OF[k] == BANDS[0]:
        text(W, 180, y0 + 18, f"BEFORE 7 AM: {TRAINS[BANDS[0]]} TRAINS", fill=AMBER2, align="c")
    elif k >= 0:
        text(W, 180, y0 + 18, f"AFTER MIDNIGHT: {TRAINS[BANDS[-1]]} TRAINS", fill=AMBER2, align="c")

def scale_label(c, T):
    k = note_at(T)
    if k < 0: return
    W = c.t; y = 2 * GRAPH_Y0 - 14
    W.rectangle([0, y - 1, 360, y + 12], fill=(70, 66, 70))
    if BAND_OF[k] in PEAKBANDS:
        text(W, 180, y, "1 COMMUTER = 100 PEOPLE · RED = NO ROOM", fill=(255, 200, 190), align="c")
    else:
        text(W, 180, y, "1 COMMUTER = 100 PEOPLE · FULL TRAIN = 14", fill=WHITE, align="c")

def hud(c, T):
    W = c.t
    W.rectangle([10, 10, 350, 40], fill=HUDBG); W.rectangle([10, 40, 350, 41], fill=INK)
    text(W, 18, 15, "TOKYO · TOZAI LINE", fill=INK2)
    k = note_at(T)
    if k >= 0:
        b = BAND_OF[k]
        lab = "BEFORE 7 AM" if b == BANDS[0] else "AFTER MIDNIGHT" if b == BANDS[-1] else hm(clock(T))
        text(W, 342, 15, lab, fill=INK, align="r")

def banner_box(W, yb, tt, sub, big, a, col):
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30); w = min(w, 344)
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=HUDBG)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt, size=40, fill=INK, align="c")
        if sub and a > 0.15: text(W, 180, yb + 40, sub, fill=col, align="c")
    else:
        text(W, 180, yb + 3, tt, fill=INK, align="c")
        if sub and a > 0.15: text(W, 180, yb + 21, sub, fill=col, align="c")

BY = 50
T8 = first_note_of_band("8:00～8:29")
BANNERS = [   # t0, t1, title, sub, big, colour
    (SECS[1]["t0"], SECS[1]["t0"] + 2.2, "7 AM", "TOKYO GOES TO WORK", True, SKYB2),
    (T8, T8 + 2.0, "8 AM: THE WALL", f"A TRAIN EVERY 2 MIN {int(PK_GAP) - 120} S", True, RED),
    (T8 + 2.0, T8 + 5.2, f"{num(PK_RIDERS)} RIDERS", f"IN ONE HOUR · {PK_TRAINS} TRAINS · {num(PK_PER)} EACH", True, RED),
    (SECS[3]["t0"] + .2, SECS[3]["t0"] + 2.4, "10 AM", "HALF AS MANY TRAINS", True, SKYB2),
    (SECS[4]["t0"], SECS[4]["t0"] + 2.2, "3 PM", "A FEW MORE TRAINS", False, SKYB2),
    (SECS[5]["t0"], SECS[5]["t0"] + 2.2, "5 PM", "THE WAY HOME", True, SKYB2),
    (SECS[6]["t0"] + .2, SECS[6]["t0"] + 2.2, "NIGHT FALLS", "", False, INK2),
    (first_note_of_band(BANDS[-1]), first_note_of_band(BANDS[-1]) + 1.6, "LAST TRAIN", "", True, INK2),
]
def banner(c, T):
    live = [b for b in BANNERS if b[0] <= T < b[1]]
    if live:
        t0, t1, tt, sub, big, col = max(live, key=lambda b: b[0]); banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); sign_text(c, T); card(c, T); graph(c, T); hud(c, T); scale_label(c, T)
    return c

TOT_PLACES = 291 * PER_TRAIN
def scene(T):
    c = frame(T); W = c.t
    if T < 4.2:
        W.rectangle([10, 46, 350, 136], fill=HUDBG); W.rectangle([10, 46, 350, 48], fill=RED)
        text(W, 180, 50, f"{num(PK_PER)} PEOPLE", size=40, fill=RED, align="c")
        text(W, 180, 84, "IN EVERY TRAIN", size=40, fill=INK, align="c")
        if T > .6: text(W, 180, 116, "TOKYO RUSH HOUR · 1 BEEP = 1 TRAIN", fill=INK2, align="c")
    else:
        banner(c, T)
    if T >= T_OUTRO:
        t = T - T_OUTRO
        W.rectangle([10, 46, 350, 272], fill=HUDBG); W.rectangle([10, 46, 350, 48], fill=RED)
        text(W, 180, 52, "ONE LINE · ONE WEEKDAY", fill=INK2, align="c")
        text(W, 180, 68, "291 TRAINS", size=40, fill=INK, align="c")
        text(W, 180, 104, f"{num(TOT_PLACES)} PLACES", fill=SKYB2, align="c")
        if t > .5:
            text(W, 180, 128, f"{num(PK_PER)} PER TRAIN", size=40, fill=RED, align="c")
            text(W, 180, 162, f"AT 8 AM ({PK_PCT}% OF CAPACITY)", fill=RED, align="c")
        if t > 1.0:
            text(W, 180, 192, "DATA: MLIT (JAPAN) · TRANSPORT CENSUS", fill=INK2, align="c")
            text(W, 180, 210, "2015 (KIBA > MONZEN-NAKACHO, PER TRAIN", fill=INK2, align="c")
            text(W, 180, 228, "1,424 PLACES) · CONGESTION SURVEY 2025", fill=INK2, align="c")
    return c

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [SECS[2]["t0"], SECS[5]["t0"]]
def render_frame(T):
    random.seed(int(T * 1000))
    fr = compose_light(scene(T))
    for m in MOMENTS:
        if 0 <= T - m < 0.2:
            a = T - m; s = int(round(6 * FXK * math.exp(-a / 0.06) * math.sin(a * 90))); fr = np.roll(fr, s, axis=0)
    f = ease((T - (TOTAL - 0.8)) / 0.8)
    if f > 0: fr = (fr * (1 - f) + np.array(FRAME) * f).astype(np.uint8)
    return fr

def render_scene(args):
    idx, out = args; name = NAMES[idx]
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    f0 = int(round(START[name] * FPS)); f1 = int(round((START[name] + DUR[name]) * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(render_frame(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, fin); return fin

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); Image.fromarray(render_frame(T)).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print("total", TOTAL, "outro", T_OUTRO, {n: round(DUR[n], 2) for n in NAMES}, "last note", LAST_NOTE, "8AM", round(T8, 2))
        print("hourly", HOURLY, "peak", PK_PER, PK_GAP)
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n}'\n" for n in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), f"{out}/{sys.argv[3]}"], check=True)
    else:
        from multiprocessing import Pool
        only = sys.argv[3:]
        idxs = [i for i, n in enumerate(NAMES) if not only or n in only]
        with Pool(min(6, os.cpu_count() or 3)) as pool: print(pool.map(render_scene, [(i, out) for i in idxs]))
