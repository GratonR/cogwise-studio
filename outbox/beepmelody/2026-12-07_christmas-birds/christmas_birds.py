"""BEEPMELODY — Every Christmas since 1921, one city counts every bird  (christmas-birds)
Chosen by Guillaume at the Rédac meeting (redac_meetings/2026-12-06-1649, point p11), mode autonome.
Hamilton (Ontario) Christmas Bird Count, 1921 -> 2017: species seen and birds counted, every count in the data
(94 counts; no data for 1923, 1927, 1929).

Scene: a snowy winter tree. Every species seen that year = one small bird perched on the tree (9 in 1921, 105 in 2011).
The flock in the sky grows with the number of birds counted (32 in 1921, 106,435 in 1981). A species seen for the first
time lands with a glow; the famous newcomers get a banner (starling 1924, cardinal 1930, Canada goose 1960, wild turkey 2001).

Music (rule 2026-11-23, musicality first):
  loop G - Em - C - D (I-vi-IV-V, the Christmas-song loop), 100 BPM, light swing, one count = one beat (4 years per bar).
  species -> degree inside the current chord (glockenspiel, 1.5 octave max): more species = higher note.
  birds counted (continuous) -> arrangement: < 3k bare (bass + soft kick), 3k hats, 10k sleigh bells + snare,
  40k chord pad + celesta counter-line, 80k 16th sleigh bells = "the flock years" (1979-1984).
  new species = a two-note chirp (chord tones, soft).  a missing count (1923, 1927, 1929) = a silent beat (the break).
  drop: 2011, record 105 species -> arpeggio root-5th-8ve-12th; end 2017 + 2 bars, final chord.
Data: christmas_birds.csv (year, species, birds, hours, new_species, source).

    python3 christmas_birds.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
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
DATA = {}
NEW = {}
for r in csv.DictReader(open(os.path.join(HERE, "christmas_birds.csv"))):
    y = int(r["year"]); DATA[y] = (int(r["species"]), int(r["birds"]))
    NEW[y] = [s for s in r["new_species"].split("|") if s]
YEARS = sorted(DATA)
Y0Y, Y1Y = YEARS[0], YEARS[-1]
assert (Y0Y, Y1Y, len(YEARS)) == (1921, 2017, 94)
MISSING = [y for y in range(Y0Y, Y1Y + 1) if y not in DATA]
assert MISSING == [1923, 1927, 1929]
SP = {y: DATA[y][0] for y in YEARS}; BI = {y: DATA[y][1] for y in YEARS}
assert SP[1921] == 9 and BI[1921] == 32 and SP[2017] == 100 and BI[2017] == 35946
assert max(SP.values()) == 105 and [y for y in YEARS if SP[y] == 105] == [2011]
assert max(BI.values()) == 106435 and [y for y in YEARS if BI[y] == 106435] == [1981]
assert SP[1945] == 33 and min(SP[y] for y in YEARS if 1928 < y < 1945) > 33 and SP[1928] < 33
assert SP[1960] == 94 and max(SP[y] for y in YEARS if y < 1960) == 78
assert SP[1997] == 100 and max(SP[y] for y in YEARS if y < 1997) == 98
assert BI[1936] == 12163 and max(BI[y] for y in YEARS if y < 1936) < 10000
NOTABLE = {1924: "European Starling", 1930: "Northern Cardinal", 1960: "Canada Goose", 2001: "Wild Turkey"}
for y, s in NOTABLE.items(): assert s in NEW[y], (y, s)
SPMAX = 105

# ================= clock =================
BPM = 100; BEAT = 60 / BPM; BAR = 4 * BEAT       # one count (year) = one beat
T0 = 2 * BAR                                       # 1921
def tyr(y): return T0 + (y - Y0Y) * BEAT           # calendar beat (missing years keep their beat, silent)
T_REC = tyr(2011)
T_DROP = tyr(Y1Y)
T_END = T_DROP + 2 * BAR
OUTRO = 4.6
TOTAL = T_END + OUTRO
def cal_at(T):
    if T < T0: return Y0Y
    return min(Y1Y, Y0Y + int((T - T0 + 1e-6) // BEAT))
def year_at(T):
    """last year WITH data at time T"""
    c = cal_at(T)
    while c not in DATA: c -= 1
    return c
CUTS = [0, T0, tyr(1946), tyr(1971), tyr(1996), T_END, TOTAL]
NAMES = ["intro", "a", "b", "c", "d", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}

# ================= palette (light winter day) =================
SKY0, SKY1 = (176, 206, 232), (226, 238, 248)
SNOW, SNOW2, SNOW3 = (250, 252, 255), (222, 232, 244), (196, 210, 228)
BARK, BARK2 = (86, 66, 58), (62, 46, 42)
HILL = (200, 214, 230)
INK, INK2 = (36, 44, 66), (104, 116, 140)
CREAM, WHITE = (255, 252, 244), (255, 255, 255)
RED, GREEN, GOLD = (200, 46, 56), (34, 128, 84), (214, 160, 40)
HUDBG = CREAM; HUDINK = INK; HUDINK2 = INK2
FRAME = SKY1
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))
BIRDCOL = [(122, 86, 60), (96, 100, 112), (44, 44, 52), (200, 54, 50), (64, 110, 190), (214, 176, 52), (150, 120, 92),
           (176, 92, 60), (90, 120, 96), (130, 130, 140), (180, 150, 110), (70, 76, 92), (160, 70, 110), (110, 80, 70)]
NOTCOL = {"European Starling": (52, 40, 76), "Northern Cardinal": (214, 30, 40), "Canada Goose": (60, 50, 46), "Wild Turkey": (120, 76, 44)}

# ================= the tree and its perches =================
TREE_X, GROUND_Y = 90, 226
def _tree():
    rnd = random.Random(1921); segs = []
    def grow(x, y, ang, ln, w, depth):
        x2 = x + ln * math.cos(ang); y2 = y - ln * math.sin(ang)
        segs.append((x, y, x2, y2, w, depth))
        if depth >= 5 or ln < 7: return
        n = 2 if depth else 5
        for k in range(n):
            if depth == 0: a2 = math.radians([22, 52, 90, 128, 158][k]) + rnd.uniform(-.08, .08); l2 = 84 if k in (1, 3) else (74 if k == 2 else 66)
            else: a2 = ang + (k - .5) * rnd.uniform(.55, .85); l2 = ln * rnd.uniform(.6, .72)
            t = .55 + .45 * rnd.random() if depth else 1.0
            grow(x + (x2 - x) * t, y + (y2 - y) * t, a2, l2, max(1, w - 1), depth + 1)
    grow(TREE_X, GROUND_Y, math.pi / 2, 54, 6, 0)
    return segs
SEGS = _tree()
def _perches():
    pts = []
    for x0, y0, x1, y1, w, dpt in SEGS:
        if dpt == 0: continue
        L = math.hypot(x1 - x0, y1 - y0)
        for k in range(1, int(L // 4) + 1):
            t = k * 4 / L; pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    rnd = random.Random(7); rnd.shuffle(pts); out = []
    for p in pts:
        if p[1] > GROUND_Y - 56 or p[1] < 64 or not (6 <= p[0] <= AW - 10): continue
        if all((p[0] - q[0]) ** 2 + ((p[1] - q[1]) * 1.4) ** 2 >= 22 for q in out): out.append(p)
    return out
PERCH = _perches()
assert len(PERCH) >= SPMAX, len(PERCH)
PERCH = PERCH[:SPMAX]
def _slot_colours():
    rnd = random.Random(3); cols = [BIRDCOL[rnd.randrange(len(BIRDCOL))] for _ in range(SPMAX)]
    return cols
SLOTCOL = _slot_colours()
# a notable newcomer takes the first new slot of its year
def prev_year(y):
    i = YEARS.index(y); return YEARS[i - 1] if i else y
BIRD = ["...HH.", "BBBHHK", "BBBBB.", "T.F.F."]
BIRD_L = [r[::-1] for r in BIRD]

def put_sprite(d, x, y, rows, pal, s=1):
    x, y = int(round(x)), int(round(y))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != "." and ch in pal:
                d.rectangle([x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1], fill=pal[ch])

def beat_phase(T): return ((T - T0) / BEAT) % 1.0 if T >= T0 else (T / BEAT) % 1.0

_BG = {}
def background():
    if "bg" in _BG: return _BG["bg"].copy()
    a = np.zeros((AH, AW, 3), np.float32)
    for y in range(AH):
        t = min(1, y / 230); a[y, :] = np.array(SKY0) * (1 - t) + np.array(SKY1) * t
    img = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(img)
    # far hills + the escarpment line (Hamilton sits under the Niagara Escarpment)
    for x in range(AW):
        h = 214 - 10 * math.sin(x / 23) - 6 * math.sin(x / 9 + 1)
        d.line([x, h, x, GROUND_Y], fill=HILL)
    d.rectangle([0, GROUND_Y - 4, AW, AH], fill=SNOW)
    for x in range(0, AW, 7): d.point((x, GROUND_Y - 4 + (x * 7) % 3), fill=SNOW2)
    # trunk + branches
    for x0, y0, x1, y1, w, dpt in SEGS:
        d.line([x0, y0, x1, y1], fill=BARK, width=int(w))
        if w >= 2: d.line([x0 + 1, y0, x1 + 1, y1], fill=BARK2, width=1)
    for x0, y0, x1, y1, w, dpt in SEGS:                                   # snow on the branches
        if dpt >= 1 and w <= 3: d.line([x0, y0 - 1, (x0 + x1) / 2, (y0 + y1) / 2 - 1], fill=SNOW)
    d.ellipse([TREE_X - 18, GROUND_Y - 6, TREE_X + 18, GROUND_Y + 2], fill=SNOW2)
    _BG["bg"] = img
    return img.copy()

def flock_n(T):
    """birds in the sky ~ birds counted, smoothed between counts"""
    if T < T0: return 0.0
    y = year_at(T); c = cal_at(T)
    n1 = BI[y] ** .45
    yp = prev_year(y); n0 = BI[yp] ** .45
    a = min(1, (T - tyr(y)) / (BEAT * .8)) if y == c else 1
    return n0 + (n1 - n0) * ease(a)

def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    # snow
    rnd = random.Random(5)
    for k in range(70):
        x0 = rnd.uniform(0, AW); sp = rnd.uniform(6, 14); ph = rnd.uniform(0, 400)
        y = (ph + T * sp) % (GROUND_Y + 10) - 6; x = (x0 + 3 * math.sin(T * .7 + k)) % AW
        d.point((x, y), fill=WHITE if k % 3 else SNOW2)
    # the flock (birds counted)
    n = int(min(260, flock_n(T)))
    for i in range(n):
        ph = i * 2.399; r = 18 + (i * 37 % 61)
        x = 90 + (r + 8 * math.sin(T * .9 + i)) * math.cos(T * .35 + ph) * 1.05
        y = 40 + .3 * r * math.sin(T * .35 + ph) + 5 * math.sin(T * 1.7 + i * .7) - (i % 5)
        if 0 <= x < AW - 2 and 18 <= y < 70:
            wing = int((T * 6 + i) % 2)
            col = (58, 62, 78) if i % 4 else (88, 92, 108)
            d.point((x, y), fill=col); d.point((x - 1, y - wing), fill=col); d.point((x + 1, y - wing), fill=col)
    if T < T0:
        # intro: an empty tree, a single robin lands on beat 6
        if T > 5 * BEAT: _bird(d, 0, T - 5 * BEAT, 99, (176, 92, 60), False)
        return img
    y = year_at(T); c = cal_at(T); n = SP[y]; np_ = SP[prev_year(y)] if y != Y0Y else 0
    age = T - tyr(y) if y == c else 9.0
    hop_on = beat_phase(T) < .16
    # birds that left this year fly off upward
    if y == c and n < np_ and age < .5:
        for i in range(n, np_):
            f = age / .5; px, py = PERCH[i]
            _sprite(d, px + 20 * f * (1 if i % 2 else -1), py - 40 * f, SLOTCOL[i], i % 2 == 0)
    k_new = min(n, len(NEW[y])) if y != Y0Y else 0
    landing = set(range(np_, n)) | set(range(n - k_new, n)) if y == c else set()
    for i in range(n):
        new_now = (i in landing) or (y == Y0Y and T - T0 < .5)
        land = (age if y != Y0Y else T - T0)
        col = NOTCOL[NOTABLE[y]] if (y in NOTABLE and i == n - 1) else SLOTCOL[i]
        _bird(d, i, land if new_now else 9.0, i, col, hop_on and (i * 7 + int((T - T0) / BEAT)) % 5 == 0)
        if new_now and land < .9 and (i >= n - k_new or y == Y0Y):
            px, py = PERCH[i]; rr = 2 + 6 * land
            if land > .25: d.ellipse([px - rr + 2, py - rr + 1, px + rr + 2, py + rr + 1], outline=GOLD)
        if y in NOTABLE and i == n - 1 and y == c and .3 < age < 2.0:
            px, py = PERCH[i]; d.ellipse([px - 5, py - 6, px + 7, py + 4], outline=RED)
    return img

def _sprite(d, x, y, col, left):
    pal = {"B": col, "H": mixc(col, (0, 0, 0), .2), "K": (226, 150, 40), "T": mixc(col, (0, 0, 0), .35), "F": BARK2}
    put_sprite(d, x - 3, y - 4, BIRD_L if left else BIRD, pal)

def _bird(d, i, land, seed, col, hop):
    px, py = PERCH[i]
    left = (seed * 13) % 3 == 0
    if land < .3:                                                    # flying in from the sky
        f = ease(land / .3); sx = px + (40 if left else -40); sy = py - 60
        x, y = lerp(sx, px, f), lerp(sy, py, f)
    else:
        x, y = px, py - (1 if hop else 0)
    _sprite(d, x, y, col, left)

# ================= text layer =================
def fmt(n): return f"{n:,}"
def counters(c, T):
    W = c.t; y0 = 2 * GROUND_Y + 4
    W.rectangle([16, y0, 344, y0 + 54], fill=HUDBG)
    W.rectangle([16, y0, 344, y0 + 1], fill=GREEN)
    if T < T0:
        text(W, 98, y0 + 3, "SPECIES SEEN", fill=GREEN, align="c"); text(W, 262, y0 + 3, "BIRDS COUNTED", fill=RED, align="c")
        text(W, 98, y0 + 16, "?", size=40, fill=HUDINK, align="c"); text(W, 262, y0 + 16, "?", size=40, fill=HUDINK, align="c")
        return
    y = year_at(T)
    text(W, 98, y0 + 3, "SPECIES SEEN", fill=GREEN, align="c")
    text(W, 98, y0 + 16, str(SP[y]), size=40, fill=HUDINK, align="c")
    text(W, 262, y0 + 3, "BIRDS COUNTED", fill=RED, align="c")
    text(W, 262, y0 + 16, fmt(BI[y]), size=40, fill=HUDINK, align="c")
    if cal_at(T) not in DATA:
        W.rectangle([120, y0 - 26, 240, y0 - 6], fill=HUDBG)
        text(W, 180, y0 - 25, f"{cal_at(T)}: NO DATA", fill=HUDINK2, align="c")
    elif NEW.get(cal_at(T)) and cal_at(T) != Y0Y and .3 < T - tyr(cal_at(T)) < 1.4:
        k = len(NEW[cal_at(T)])
        W.rectangle([120, y0 - 26, 240, y0 - 6], fill=GOLD)
        text(W, 180, y0 - 25, f"+{k} NEW SPECIES", fill=WHITE, align="c")

def graph(c, T):
    W = c.t; x0, x1, yb, yt = 30, 336, 612, 548
    W.rectangle([16, 518, 344, 636], fill=HUDBG); W.rectangle([16, 518, 344, 519], fill=HUDINK)
    text(W, 180, 522, "EVERY BEEP = ONE CHRISTMAS COUNT", fill=HUDINK, align="c")
    def X(y): return x0 + (x1 - x0) * (y - Y0Y) / (Y1Y - Y0Y)
    def YS(s): return yb - (yb - yt) * s / 110
    def YB(b): return yb - (yb - yt) * b / 110000
    for s in (50, 100):
        W.line([x0, YS(s), x1, YS(s)], fill=(228, 224, 214)); text(W, x0 - 3, YS(s) - 8, str(s), size=20, fill=HUDINK2, align="r")
    show = (Y1Y if T >= T_DROP else cal_at(T)) if T >= T0 else Y0Y - 1
    for y in YEARS:                                                     # birds counted: light bars
        if y > show: break
        W.rectangle([X(y) - 1, YB(BI[y]), X(y) + 1, yb], fill=(244, 200, 200))
    pts = [(X(y), YS(SP[y])) for y in YEARS if y <= show]
    if len(pts) > 1: W.line(pts, fill=GREEN, width=2)
    if pts: W.rectangle([pts[-1][0] - 2, pts[-1][1] - 2, pts[-1][0] + 2, pts[-1][1] + 2], fill=GREEN)
    W.line([x0, yb, x1, yb], fill=HUDINK2)
    text(W, x0, 614, "1921", fill=HUDINK2); text(W, x1, 614, "2017", fill=HUDINK2, align="r")
    text(W, 120, 614, "— SPECIES", fill=GREEN, align="c"); text(W, 222, 614, "BARS = BIRDS", fill=(214, 120, 120), align="c")

def hud(c, T):
    W = c.t
    W.rectangle([16, 14, 344, 40], fill=HUDBG); W.rectangle([16, 40, 344, 41], fill=HUDINK)
    text(W, 24, 17, "HAMILTON XMAS BIRD COUNT", fill=HUDINK2)
    text(W, 336, 17, str(cal_at(T)) if T >= T0 else "1921-2017", fill=HUDINK, align="r")

def banner_box(W, yb, tt, sub, big, a, col):
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30); w = min(w, 340)
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=HUDBG)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt, size=40, fill=HUDINK, align="c")
        if sub and a > 0.2: text(W, 180, yb + 40, sub, fill=col, align="c")
    else:
        text(W, 180, yb + 3, tt, fill=HUDINK, align="c")
        if sub and a > 0.2: text(W, 180, yb + 21, sub, fill=col, align="c")

BY = 48
BANNERS = [   # t0, t1, title, sub, big, colour
    (tyr(1921), tyr(1921) + 2.4, "1921: 9 SPECIES", "32 BIRDS COUNTED", True, GREEN),
    (tyr(1924), tyr(1924) + 1.5, "1924: FIRST STARLING", "NEW IN THE COUNT", False, NOTCOL["European Starling"]),
    (tyr(1930), tyr(1930) + 1.5, "1930: CARDINAL ARRIVES", "NEW IN THE COUNT", False, RED),
    (tyr(1936), tyr(1936) + 1.5, "1936: 12,163 BIRDS", "FIRST TIME OVER 10,000", False, RED),
    (tyr(1945), tyr(1945) + 1.5, "1945: 33 SPECIES", "LOWEST SINCE 1928", False, INK2),
    (tyr(1960), tyr(1960) + 2.0, "1960: 94 SPECIES", "NEW HIGH · FIRST CANADA GOOSE", True, GREEN),
    (tyr(1979), tyr(1979) + 1.2, "THE FLOCK YEARS", "1979: 87,937 BIRDS", False, RED),
    (tyr(1981), tyr(1981) + 2.0, "1981: 106,435 BIRDS", "ALL-TIME HIGH", True, RED),
    (tyr(1985), tyr(1985) + 1.5, "1985: 46,830 BIRDS", "HALF OF 1984", False, INK2),
    (tyr(1997), tyr(1997) + 2.0, "1997: 100 SPECIES", "FIRST TIME", True, GREEN),
    (tyr(2001), tyr(2001) + 1.5, "2001: FIRST WILD TURKEY", "NEW IN THE COUNT", False, NOTCOL["Wild Turkey"]),
    (T_REC, T_REC + 2.4, "2011: 105 SPECIES", "THE RECORD", True, GOLD),
    (T_DROP, T_DROP + 2.4, "2017: 100 SPECIES", "35,946 BIRDS", True, GREEN),
    (T_DROP + 2.4, T_END, "MORE SPECIES", "FEWER BIRDS THAN 1981 (-66%)", True, RED),
]
def banner(c, T):
    for t0, t1, tt, sub, big, col in BANNERS:
        if t0 <= T < t1: banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    img = draw_scene(background(), T)
    c = Ctx(np.array(img)); counters(c, T); graph(c, T)
    return c

def sc_intro(t):
    T = t; c = frame(T); W = c.t
    hud(c, T)
    W.rectangle([16, 46, 344, 120], fill=HUDBG); W.rectangle([16, 46, 344, 48], fill=RED)
    text(W, 180, 50, "EVERY CHRISTMAS", size=40, fill=HUDINK, align="c")
    text(W, 180, 84, "SINCE 1921, ONE CITY", fill=GREEN, align="c")
    text(W, 180, 100, "COUNTS EVERY BIRD", fill=GREEN, align="c")
    if T > 1.4:
        W.rectangle([180 - 134, 2 * 150, 180 + 134, 2 * 150 + 22], fill=HUDBG)
        text(W, 180, 2 * 150 + 2, "1 BIRD ON THE TREE = 1 SPECIES", fill=HUDINK, align="c")
    if T > 2.6:
        W.rectangle([180 - 110, 2 * 150 + 26, 180 + 110, 2 * 150 + 48], fill=HUDBG)
        text(W, 180, 2 * 150 + 28, "1 BEEP = 1 COUNT", fill=RED, align="c")
    return c

def sc_years(name):
    def f(t):
        T = START[name] + t; c = frame(T); hud(c, T); banner(c, T); return c
    return f

def sc_outro(t):
    T = T_END + t; c = frame(T_END - 1e-3); W = c.t
    W.rectangle([16, 14, 344, 330], fill=HUDBG); W.rectangle([16, 14, 344, 16], fill=GREEN)
    text(W, 180, 22, "HAMILTON, ONTARIO · 1921 -> 2017", fill=HUDINK2, align="c")
    if t > .2:
        text(W, 180, 42, "9 -> 100 SPECIES", size=40, fill=GREEN, align="c")
    if t > .7:
        text(W, 180, 82, "BIRDS PEAKED IN 1981: 106,435", fill=RED, align="c")
        text(W, 180, 100, "MORE COUNTERS TOO: 8 H -> 199 H", fill=HUDINK2, align="c")
    if t > 1.3:
        text(W, 180, 126, "NEXT COUNT:", size=40, fill=HUDINK, align="c")
        text(W, 180, 160, "DECEMBER 26", size=40, fill=RED, align="c")
    if t > 1.9:
        text(W, 180, 210, "DATA: HAMILTON CHRISTMAS BIRD COUNT", fill=HUDINK2, align="c")
        text(W, 180, 228, "(BIRD STUDIES CANADA / AUDUBON CBC,", fill=HUDINK2, align="c")
        text(W, 180, 246, "CLEANED BY S. WHITEHEAD, TIDYTUESDAY)", fill=HUDINK2, align="c")
        text(W, 180, 264, "CROSS-CHECKED: HAMILTON NATURALISTS'", fill=HUDINK2, align="c")
        text(W, 180, 282, "CLUB REPORTS, CBC NEWS", fill=HUDINK2, align="c")
        text(W, 180, 304, "NO DATA FOR 1923, 1927, 1929", fill=HUDINK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for n in NAMES[1:-1]: SCENEFN[n] = sc_years(n)

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [tyr(1960), tyr(1981), tyr(1997), T_REC, T_DROP]
def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    fr = compose_light(SCENEFN[name](t))
    for m in MOMENTS:
        if 0 <= T - m < 0.2:
            a = T - m; s = int(round(6 * FXK * math.exp(-a / 0.06) * math.sin(a * 90))); fr = np.roll(fr, s, axis=0)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.8)) / 0.8)
        if f > 0: fr = (fr * (1 - f) + np.array(FRAME) * f).astype(np.uint8)
    return fr

# ================= music plan =================
PROG = [[67, 71, 74], [64, 67, 71], [60, 64, 67], [62, 66, 69]]     # G, Em, C, D
FINAL = [55, 62, 67, 71, 74]                                          # G (open voicing)
def chord_at(t):
    if t < T0: return PROG[int(t // BAR) % 4]
    return PROG[int((t - T0 + 1e-6) // BAR) % 4]
def deg(ch, i, base=0): return ch[i % 3] + 12 * (i // 3) + base
def sp_deg(s):
    """species -> degree 0..4 inside the chord (1.5 octave max)"""
    return int(round(4 * max(0, s - 9) / (SPMAX - 9)))
def layer(b):
    """birds counted -> arrangement level 0..4"""
    return 0 if b < 3000 else 1 if b < 10000 else 2 if b < 40000 else 3 if b < 80000 else 4
SWING = 2 / 3
INTRO = [0, 1, 2, 1, 0, 2, 3, 2]                                       # the hook: 8 notes on G | Em
EV = []
def ev(t, kind, **kw): EV.append((t, kind, kw))
for j, i in enumerate(INTRO): ev(j * BEAT, "glock", m=deg(chord_at(j * BEAT), i), d=.8 * BEAT, v=.7)
for y in YEARS:
    t = tyr(y); ch = chord_at(t); i = sp_deg(SP[y]); L = layer(BI[y])
    ev(t, "glock", m=deg(ch, i), d=.8 * BEAT, v=.8)
    if L >= 2: ev(t + SWING * BEAT, "glock", m=deg(ch, max(0, i - 1)), d=.3 * BEAT, v=.45)   # echo note: busier years
    for k, s in enumerate(NEW[y][:3]):                                                   # chirp per new species (3 max)
        if y == Y0Y: break
        ev(t + (.5 + k * .17) * BEAT, "chirp", m=ch[k % 3] + 24, d=.12, v=.35)
EV.sort(key=lambda e: e[0])

def groove():
    G = []
    def g(t, k, **kw): G.append((t, k, kw))
    b = T0
    while b < T_END - 1e-6:
        y = cal_at(b + 1e-6); n = int(round((b - T0) / BEAT)); bib = n % 4
        ch = chord_at(b); root = ch[0] - 24
        while root < 40: root += 12
        ending = b >= T_DROP + BEAT - 1e-6
        if y not in DATA and not ending:                    # missing count: one silent beat (bass holds, nothing else)
            g(b, "bass", m=root, d=BEAT * .5, v=.35); b += BEAT; continue
        L = 3 if ending else layer(BI[year_at(b + 1e-6)])
        fade = 1.0 if b < T_DROP + BAR else max(.45, 1 - (b - T_DROP - BAR) / BAR)
        # drums
        if bib == 0: g(b, "kick", v=.85 * fade)
        if bib == 2 and L >= 1: g(b, "kick", v=.6 * fade)
        if bib in (1, 3) and L >= 2: g(b, "snare", v=.55 * fade)
        if bib in (1, 3) and L < 2: g(b, "rim", v=.35)
        if L >= 1: g(b, "hat", v=.28 * fade); g(b + SWING * BEAT, "hat", v=.38 * fade)
        if L >= 2:
            g(b, "sleigh", v=.4 * fade); g(b + SWING * BEAT, "sleigh", v=.3 * fade)
        if L >= 4:
            for q in (.25, .75): g(b + q * BEAT, "sleigh", v=.22)
        if n % 16 == 15 and not ending:                      # end of a 4-bar phrase: little fill
            g(b + SWING * BEAT, "snare", v=.4); g(b + .83 * BEAT, "snare", v=.3)
        # bass: root on 1, fifth on 3, walking pickup into the next chord
        nxt = chord_at(b + BEAT + 1e-6)[0] - 24
        while nxt < 40: nxt += 12
        if bib == 0: g(b, "bass", m=root, d=BEAT * .8, v=.8 * fade)
        elif bib == 2: g(b, "bass", m=root + 7, d=BEAT * .7, v=.65 * fade)
        elif bib == 3 and L >= 1: g(b + SWING * BEAT, "bass", m=nxt + (1 if (root - nxt) % 12 > 6 else -1), d=BEAT * .25, v=.45 * fade)
        elif bib == 1 and L >= 2: g(b + SWING * BEAT, "bass", m=root + 12, d=BEAT * .2, v=.35 * fade)
        # pad + celesta counter-line
        if bib == 0 and L >= 3: g(b, "pad", ch=[m - 12 for m in ch], d=BAR * .98, v=.5 * fade)
        if L >= 3 and not ending:
            g(b + .5 * BEAT, "celesta", m=deg(ch, (n * 2 + 1) % 4, 12), d=BEAT * .3, v=.3)
        b += BEAT
    return sorted(G, key=lambda e: e[0])
GROOVE_EV = groove()

# ================= Atelier musique export (dump_events.py) =================
ATELIER_KIND = {"glock": "bell", "chirp": "tick"}
ATELIER_SECS = [("intro", 0.0, T0), ("1921-1945", T0, tyr(1946)), ("1946-1970", tyr(1946), tyr(1971)),
                ("1971-1995", tyr(1971), tyr(1996)), ("1996-2017", tyr(1996), T_END), ("fin", T_END, TOTAL)]
def atelier_events():
    out = []
    def ev2(t, k, **kw): out.append((t, k, kw))
    for j in range(8):
        ev2(j * BEAT + SWING * BEAT, "hat", v=.06)
        if j >= 4 and j % 2 == 0: ev2(j * BEAT, "kick", v=.35)
    SCALE = {"kick": .65, "snare": .4, "rim": .2, "hat": .14, "sleigh": .12, "bass": .35, "pad": .14, "celesta": .25}
    MAPK = {"rim": "tick", "sleigh": "ohat", "celesta": "mallet"}
    for t, k, kw in GROOVE_EV:
        v = round(kw.get("v", .5) * SCALE[k], 3); kk = MAPK.get(k, k)
        if k == "pad": ev2(t, kk, ch=kw["ch"], d=kw["d"], v=v)
        elif "m" in kw: ev2(t, kk, m=kw["m"], d=kw.get("d", BEAT / 2), v=v)
        else: ev2(t, kk, v=v)
    for tt in (tyr(1960), tyr(1981), tyr(1997)): ev2(tt, "crash", v=.25)
    ev2(T_REC, "crash", v=.35)
    for j in range(8):
        t = T_REC + j * BEAT / 2; ev2(t, "arp", m=chord_at(t)[0] + [0, 7, 12, 19][j % 4], d=BEAT / 2, v=.35)
    ev2(T_DROP, "crash", v=.35)
    for j in range(16):
        t = T_DROP + BEAT / 2 + j * BEAT / 2; ev2(t, "bell", m=chord_at(t)[0] + [0, 7, 12, 19][j % 4], d=BEAT / 2, v=.35 * (1 - j / 30))
    ev2(T_END, "pad", ch=FINAL, d=3.6, v=.12); ev2(T_END, "bell", m=FINAL[-1] + 12, d=2.0, v=.35)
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
    def env(n, a, d):
        t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    def noise(dur, fc, dec, seed, hp=None):
        n = int(dur * SR); s = lowpass(np.random.RandomState(seed).randn(n), fc)
        if hp: s = highpass(s, hp)
        return s * np.exp(-np.arange(n) / SR * dec)
    def tt_(dur): return np.arange(int(dur * SR)) / SR
    def sq(f, dur, duty=.5):
        t = tt_(dur); return np.where((f * t) % 1 < duty, 1.0, -1.0)
    def glock(f, dur):
        dur = max(dur, .9); t = tt_(dur)
        s = np.sin(2*np.pi*f*t) * np.exp(-t/.55) + .3*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.12) + .12*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.04)
        return lowpass(s * np.minimum(1, t/.002), 6000)
    def celesta(f, dur):
        dur = max(dur, .5); t = tt_(dur)
        return (np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*2*f*t)*np.exp(-t/.08)) * np.minimum(1, t/.003) * np.exp(-t/.28)
    def chirp(f, dur):
        t = tt_(dur); s = np.sin(2*np.pi*f*t) * np.minimum(1, t/.004) * np.exp(-t/.035)
        return lowpass(s, 4000)
    def kick(v):
        n = int(.38 * SR); t = np.arange(n) / SR
        body = np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-t * 26)) / SR) * np.exp(-t * 8)
        return v * .32 * body
    def snare(v, seed):                                   # brushed snare
        n = int(.22 * SR); t = np.arange(n) / SR
        nz = highpass(lowpass(np.random.RandomState(seed).randn(n), 6500), 900) * np.exp(-t * 20)
        return v * .13 * (nz + .4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 35))
    def rim(v):
        n = int(.05 * SR); t = np.arange(n) / SR
        return v * .15 * (np.sin(2 * np.pi * 1600 * t) + .6 * np.sin(2 * np.pi * 800 * t)) * np.exp(-t * 90)
    def hat(v, seed): return v * .06 * noise(.04, 11000, 120, seed, 7000)
    def sleigh(v, seed):                                  # jingle: several short metallic partials, shaken
        n = int(.16 * SR); t = np.arange(n) / SR; rs = np.random.RandomState(seed); out = np.zeros(n)
        for k in range(5):
            f = rs.uniform(4200, 7200); d0 = int(rs.uniform(0, .03) * SR)
            out[d0:] += np.sin(2 * np.pi * f * t[:n - d0]) * np.exp(-t[:n - d0] * 45)
        out += .3 * highpass(rs.randn(n), 6000) * np.exp(-t * 30)
        return v * .028 * out
    def bass(m, d_, v):
        f = mtof(m); t = tt_(d_)
        body = np.sin(2 * np.pi * f * t) + .3 * lowpass(sq(f, d_), 600)
        return v * .11 * body * np.minimum(1, t / .005) * np.exp(-t / max(.15, d_ * .9)) * np.clip((d_ - t) / .02, 0, 1)
    def pad(chd, d_, v):
        t = tt_(d_)
        s = sum(np.sin(2 * np.pi * mtof(m) * dd * t) for m in chd for dd in (.997, 1.003))
        return v * .02 * lowpass(s, 1800) * np.minimum(1, t / .4) * np.clip((d_ - t) / .4, 0, 1)
    def bell(f, dur=1.6):
        t = tt_(dur)
        return (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4) + .3*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*8)) * env(len(t), .002, .6)
    L = np.zeros((int((TOTAL + 2) * SR), 2))
    def put(t, sig, g=1.0, pan=0.0):
        i = int(round(t * SR)); j = min(len(L), i + len(sig))
        if 0 <= i < len(L):
            L[i:j, 0] += g * np.sqrt(.5 * (1 - pan)) * sig[:j - i]
            L[i:j, 1] += g * np.sqrt(.5 * (1 + pan)) * sig[:j - i]
    # intro: sleigh bells shaking in, then the hook on glockenspiel
    for j in range(8):
        put(j * BEAT, sleigh(.5 + .05 * j, 900 + j)); put(j * BEAT + SWING * BEAT, sleigh(.35, 950 + j))
        if j >= 4 and j % 2 == 0: put(j * BEAT, kick(.5))
    put(T0 - BEAT / 2, snare(.4, 11)); put(T0 - BEAT / 4, snare(.5, 12))
    # groove
    for q, (t, kind, kw) in enumerate(GROOVE_EV):
        v = kw.get("v", .5)
        if kind == "kick": put(t, kick(v))
        elif kind == "snare": put(t, snare(v, 2000 + q), pan=.05)
        elif kind == "rim": put(t, rim(v), pan=.15)
        elif kind == "hat": put(t, hat(v, 3000 + q), pan=-.25)
        elif kind == "sleigh": put(t, sleigh(v, 4000 + q), pan=.35)
        elif kind == "bass": put(t, bass(kw["m"], kw["d"], v))
        elif kind == "pad": put(t, pad(kw["ch"], kw["d"], v))
        elif kind == "celesta": put(t, .07 * v * celesta(mtof(kw["m"]), kw["d"]), pan=-.4)
    # data voices
    for t, kind, kw in EV:
        if kind == "glock": put(t, .16 * kw["v"] * glock(mtof(kw["m"]), kw["d"]), pan=.1)
        elif kind == "chirp":
            put(t, .05 * chirp(mtof(kw["m"]), .07), pan=-.5); put(t + .06, .045 * chirp(mtof(kw["m"] + 4), .07), pan=-.5)
    # big moments: soft crash + bell
    for tt in (tyr(1960), tyr(1981), tyr(1997)):
        put(tt, noise(1.6, 10000, 2.5, int(tt * 10), 4000), .045); put(tt, .05 * bell(mtof(chord_at(tt)[0] + 12)), pan=.3)
    # the record 2011: crash + arpeggio over one bar
    put(T_REC, noise(2.0, 11000, 1.8, 2011, 4000), .07)
    for j in range(8):
        t = T_REC + j * BEAT / 2; m = chord_at(t)[0] + [0, 7, 12, 19][j % 4]
        put(t + .02, .08 * (1 - j / 16) * glock(mtof(m), .5), pan=(.3 if j % 2 else -.3))
    # the end: 2017 + 2 bars of arpeggio, final chord
    put(T_DROP, noise(2.4, 11000, 1.6, 2017, 4000), .07); put(T_DROP, kick(.6))
    for j in range(16):
        t = T_DROP + BEAT / 2 + j * BEAT / 2; m = chord_at(t)[0] + [0, 7, 12, 19][j % 4]
        put(t, .07 * (1 - j / 30) * (glock(mtof(m), .5) if j % 2 else celesta(mtof(m), .4)), pan=(.3 if j % 2 else -.3))
    put(T_END, pad(FINAL, 4.0, .9)); put(T_END, .09 * bell(mtof(FINAL[-1] + 12), 2.4), pan=.2)
    for j in range(6): put(T_END + j * BEAT / 2, sleigh(.5 - .07 * j, 7000 + j), pan=.35)
    def reverb(x, mix=.2, size=.8):
        out = x.copy()
        for dl, g in [(.083, .5), (.127, .42), (.191, .35), (.263, .28), (.347, .22), (.461, .16), (.613, .11), (.83, .07)]:
            nn = int(dl * size * SR); out[nn:] += g * .6 * x[:-nn]
        return (1 - mix) * x + mix * np.stack([lowpass(out[:, q], 5000) for q in (0, 1)], 1)
    L = reverb(L)
    L = L / (np.max(np.abs(L)) + 1e-9); L = np.tanh(1.5 * L) / np.tanh(1.5)
    tt = np.arange(len(L)) / SR; L *= np.clip((TOTAL - tt) / 1.2, 0, 1)[:, None]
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
        print(round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES}, "rec", round(T_REC, 2), "drop", round(T_DROP, 2), "perches", len(PERCH))
        from collections import Counter; print(Counter(k for _, k, _ in EV), Counter(k for _, k, _ in GROOVE_EV))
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
