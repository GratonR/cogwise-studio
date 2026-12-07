"""BEEPMELODY — THE YOUNGEST WAS 17. THE OLDEST, 97.
Every Nobel Prize given to a person, 1901 -> 2026 (1,005 prizes), as one arcade song.
Co-pilot: step 1 = angle "extremes" (records of youngest / oldest), step 2 = mood "arcade high score".

Picture: an arcade playfield. x = year (1901 left -> 2026 right, a playhead sweeps it), y = age at the announcement
(up = older). Each laureate drops in as a coin in its category colour and stays as a dot: the cloud rises = the prize
gets older. Two score bars: OLDEST (top) and YOUNGEST (bottom); a record pushes its bar out with "NEW HIGH SCORE".
Music: 4/4, 120 BPM, A minor Am-F-C-G (1 bar = 4 years), 8-bit square lead + chiptune bass + drums.
1 year = 1 beat. Each year = a fast strum of its laureates (one slot per category, shared prizes = a chord).
Age -> degree in the current chord (young = high, old = low, 1.5 octave). Record = accent + arpeggio + crash.
Break: 1940-1943 (no prizes): drums drop out. Drop: 2014 Malala 17 -> 2018 Ashkin 96 -> 2019 Goodenough 97.
Data: nobel_ages.csv (API nobelprize.org + Wikidata + TidyTuesday; 2 sources per age).

    python3 nobel_ages.py info out | preview out <scene>:<s> ... | at out <T> ... | audio out/music.wav | render out | final out x.mp4
    NOBEL_PAL=light -> light palette variant (step-3 option)
"""
import sys, os, math, random, subprocess, csv
import numpy as np
from collections import defaultdict, Counter
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx, warp

FXK = float(os.environ.get("PI_FX", "0.6"))
PAL = os.environ.get("NOBEL_PAL", "dark")

# ================= data =================
ROWS = list(csv.DictReader(open(os.path.join(HERE, "nobel_ages.csv"), encoding="utf-8")))
N = len(ROWS)
for r in ROWS:
    r["age"] = int(r["value"]); r["year"] = int(r["date"][:4])
CATS = ["Physics", "Chemistry", "Physiology or Medicine", "Literature", "Peace", "Economic Sciences"]
CAT_SHORT = {"Physics": "PHYSICS", "Chemistry": "CHEMISTRY", "Physiology or Medicine": "MEDICINE",
             "Literature": "LITERATURE", "Peace": "PEACE", "Economic Sciences": "ECONOMICS"}
CAT_LEG = {"Physics": "PHYS", "Chemistry": "CHEM", "Physiology or Medicine": "MED",
           "Literature": "LIT", "Peace": "PEACE", "Economic Sciences": "ECON"}
Y0, Y1 = 1901, 2026
NOPRIZE = sorted(set(range(Y0, Y1 + 1)) - {r["year"] for r in ROWS})      # 1914, 1940-1943

# records (youngest / oldest so far); 1901 is the starting score, records count from 1902
REC = {}
lo = hi = None
for i, r in enumerate(ROWS):
    a = r["age"]
    if lo is None: lo = hi = a; continue
    if a < lo:
        lo = a
        if r["year"] > Y0: REC[i] = "young"
    if a > hi:
        hi = a
        if r["year"] > Y0: REC[i] = "old"

# ================= palette =================
if PAL == "light":
    BG = (246, 242, 230); GRID = (226, 220, 204); INK = (40, 40, 66); INK2 = (112, 108, 128)
    PANEL = (255, 252, 244); HEAD = (236, 150, 40)
    CCOL = {"Physics": (52, 110, 220), "Chemistry": (30, 150, 110), "Physiology or Medicine": (214, 64, 96),
            "Literature": (150, 92, 200), "Peace": (230, 140, 30), "Economic Sciences": (60, 160, 190)}
    OLDC, YNGC, GOLD = (214, 52, 60), (24, 140, 200), (210, 140, 20)
else:
    BG = (14, 14, 36); GRID = (30, 32, 66); INK = (240, 240, 250); INK2 = (140, 146, 190)
    PANEL = (22, 22, 52); HEAD = (255, 210, 80)
    CCOL = {"Physics": (90, 170, 255), "Chemistry": (90, 235, 150), "Physiology or Medicine": (255, 100, 140),
            "Literature": (200, 140, 255), "Peace": (255, 190, 70), "Economic Sciences": (110, 230, 240)}
    OLDC, YNGC, GOLD = (255, 90, 90), (90, 220, 255), (255, 210, 80)

# ================= timeline (all on the beat) =================
BPM = 120.0
BEAT = 60.0 / BPM
INTRO_B, HOLD_B, OUTRO_B = 6, 3, 8
def year_t(y): return (INTRO_B + (y - Y0)) * BEAT
SLOT = BEAT / 6
RT = [0.0] * N
by_year = defaultdict(list)
for i, r in enumerate(ROWS): by_year[r["year"]].append(i)
GROUPS = {}                                       # year -> [(t, [indices])], one strum slot per category
for y, idx in by_year.items():
    order = []
    for i in idx:
        c = ROWS[i]["category"]
        if c not in [o[0] for o in order]: order.append((c, []))
        next(o for o in order if o[0] == c)[1].append(i)
    GROUPS[y] = []
    for k, (c, ii) in enumerate(order):
        t = year_t(y) + min(k, 5) * SLOT
        for i in ii: RT[i] = t
        GROUPS[y].append((t, ii))
T_END = year_t(Y1) + BEAT
TOTAL = T_END + (HOLD_B + OUTRO_B) * BEAT
SC = [("intro", year_t(Y0)), ("early", year_t(1940) - year_t(Y0)), ("war", year_t(1944) - year_t(1940)),
      ("postwar", year_t(2000) - year_t(1944)), ("drop", T_END + HOLD_B * BEAT - year_t(2000)), ("outro", OUTRO_B * BEAT)]
START, acc_ = {}, 0.0
for n_, d_ in SC: START[n_] = acc_; acc_ += d_
DUR = dict(SC); NAMES = [n for n, _ in SC]
ORDER = sorted(range(N), key=lambda i: (RT[i], i))
RTS = [RT[i] for i in ORDER]
def last_index(T):
    k = np.searchsorted(RTS, T, side="right") - 1
    return ORDER[k] if k >= 0 else -1
def count_at(T): return int(np.searchsorted(RTS, T, side="right"))
def score_at(T):
    """(youngest, oldest, index of youngest, index of oldest) among the laureates already played"""
    n = count_at(T)
    if n == 0: return None
    ii = ORDER[:n]
    y = min(ii, key=lambda i: (ROWS[i]["age"], RT[i])); o = max(ii, key=lambda i: (ROWS[i]["age"], -RT[i]))
    return ROWS[y]["age"], ROWS[o]["age"], y, o
SCORE_CACHE = {}

# ================= music plan (shared by picture + audio) =================
PROG = [[57, 60, 64], [53, 57, 60], [60, 64, 67], [55, 59, 62]]           # Am F C G
ROOT = [45, 41, 48, 43]
def chord_at(t):
    b = int(math.floor(t / BEAT + 1e-6)); return (b // 4) % 4
def age_deg(a): return int(round((97 - a) / 80 * 5))                     # 97 -> 0 (low) ... 17 -> 5 (high)
def tone(ch, deg):
    tones = [m + 12 * o for o in range(4) for m in PROG[ch]]
    return tones[deg]
EV = []
def ev(t, kind, **kw): EV.append((t, kind, kw))
def build():
    nb = int(round(TOTAL / BEAT))
    war0, war1 = year_t(1940), year_t(1944)
    ev(0.05, "arp", m=81, d=0.1, v=0.30)                                   # coin-in at 0 s
    for j, m in enumerate((69, 72, 76, 81)): ev(0.05 + (j + 1) * BEAT / 4, "arp", m=m, d=0.1, v=0.24)
    for b in range(nb):
        t = b * BEAT; bar, pos = divmod(b, 4); ch = bar % 4; ro = ROOT[ch]
        outro = t >= T_END + HOLD_B * BEAT
        war = war0 <= t < war1
        if t < year_t(Y0) - 2 * BEAT:                                     # intro: bass only, then fill
            if pos == 0: ev(t, "bass", m=ro, d=BEAT * 0.9, v=0.30)
            ev(t, "hat", v=0.05)
            continue
        if outro:
            if pos == 0 and t < TOTAL - 2 * BEAT: ev(t, "pad", ch=[m - 12 for m in PROG[ch]], d=4 * BEAT, v=0.14)
            continue
        if war:
            if pos == 0: ev(t, "bass", m=ro, d=BEAT * 3.5, v=0.24)
            if pos == 0: ev(t, "pad", ch=[m - 12 for m in PROG[ch]], d=4 * BEAT, v=0.12)
            continue
        ev(t, "bass", m=ro, d=BEAT * 0.42, v=0.28)
        ev(t + BEAT / 2, "bass", m=ro + 12, d=BEAT * 0.3, v=0.20)
        if t >= year_t(Y0):
            if pos in (0, 2): ev(t, "kick", v=0.60)
            if pos == 2 and bar % 2 == 1: ev(t + BEAT * 0.75, "kick", v=0.36)
            if pos in (1, 3): ev(t, "snare", v=0.32)
            for h in range(2 if t < year_t(1970) else 4):
                ev(t + h * BEAT / (2 if t < year_t(1970) else 4), "hat", v=0.07 if h % 2 == 0 else 0.05)
        else:
            ev(t, "snare", v=0.10 + 0.08 * pos)                           # fill into 1901
    ev(war0 - BEAT * 2, "riser", d=BEAT * 2, v=0.0)                       # (placeholder, silent)
    ev(year_t(2014) - BEAT * 4, "riser", d=BEAT * 4, v=0.12)              # drop
    for y, grp in GROUPS.items():
        for t, ii in grp:
            ch = chord_at(t)
            for i in ii:
                a = ROWS[i]["age"]; rec = REC.get(i)
                ev(t, "lead", m=tone(ch, age_deg(a)), d=0.12, v=0.85 if rec else 0.42)
                if rec:
                    span = [tone(ch, d) + 12 for d in (0, 2, 4, 5)]
                    if rec == "old": span = span[::-1]
                    for j, mm in enumerate(span): ev(t + BEAT / 2 + j * BEAT / 4, "arp", m=mm, d=0.1, v=0.34)
                    ev(t, "crash", v=0.26 if ROWS[i]["year"] > 1910 else 0.14)
    # game-over fanfare on the final score
    tf = T_END + BEAT
    for j, m in enumerate((57, 60, 64, 69, 72, 76, 81)): ev(tf + j * BEAT / 4, "arp", m=m, d=0.12, v=0.30)
    ev(tf, "crash", v=0.26)
    EV.sort(key=lambda e: e[0])
build()
EV[:] = [e for e in EV if not (e[1] == "riser" and e[2].get("v", 0) == 0)]
KICKS = sorted(t for t, k, _ in EV if k == "kick")

# ================= drawing =================
PX0, PX1 = 26, 172                       # playfield x (art px)
PY0, PY1 = 92, 288                       # playfield y
A0, A1 = 10, 100                         # age axis
def x_of(y): return PX0 + (y - Y0 + 0.5) / (Y1 - Y0 + 1) * (PX1 - PX0)
def y_of(a): return PY1 - (a - A0) / (A1 - A0) * (PY1 - PY0)
def jit(i): return (random.Random(i * 7 + 1).random() - 0.5) * 0.8

def dashed(d, y, x0, x1, col, on=2, off=2):
    x = x0
    while x < x1: d.line([x, y, min(x1, x + on - 1), y], fill=col); x += on + off

MED = {}
for y in range(Y0, Y1 + 1):
    w = [ROWS[i]["age"] for yy in range(y - 4, y + 5) for i in by_year.get(yy, [])]
    if len(w) >= 6: MED[y] = float(np.median(w))

def coin(d, x, y, col, s):
    d.ellipse([x - s, y - s, x + s, y + s], fill=col, outline=INK if PAL == "light" else (255, 255, 255))
    if s >= 3: d.point((x - 1, y - 1), fill=(255, 255, 255))

def draw_scene(c, T, dim=0.0):
    img = Image.new("RGB", (AW, AH), BG); d = ImageDraw.Draw(img); W = c.t
    c.art = img; c.a = d
    for a in range(20, 101, 20):
        y = int(y_of(a)); dashed(d, y, PX0, PX1, GRID, 1, 2)
        text(W, PX0 * 2 - 6, y * 2 - 10, str(a), fill=INK2, align="r")
    text(W, 6, PY0 * 2 - 30, "AGE", fill=INK2)
    for yr in (1901, 1950, 2000):
        x = int(x_of(yr)); d.line([x, PY1 + 1, x, PY1 + 3], fill=INK2)
        text(W, x * 2, PY1 * 2 + 6, str(yr), fill=INK2, align="c")
    d.line([PX0 - 1, PY0, PX0 - 1, PY1], fill=INK2); d.line([PX0 - 1, PY1, PX1, PY1], fill=INK2)
    # war gap
    if T >= year_t(1940):
        xa, xb = x_of(1940) - 0.6, x_of(1943) + 0.6
        for yy in range(PY0, PY1, 3): d.line([xa, yy, xb, yy], fill=GRID)
    n = count_at(T)
    # median line (9-year window), drawn up to the playhead
    pts = [(x_of(y), y_of(m)) for y, m in MED.items() if year_t(y) <= T]
    if len(pts) > 1: d.line(pts, fill=GOLD if PAL != "light" else (200, 150, 40), width=1)
    # dots
    for k in range(n):
        i = ORDER[k]; r = ROWS[i]; age_t = T - RT[i]
        x = x_of(r["year"]) + jit(i); y = y_of(r["age"])
        col = CCOL[r["category"]]
        if age_t < 0.35:                                                 # falling coin
            f = ease(age_t / 0.25); yy = lerp(PY0 - 10, y, f) if r["age"] > 50 else lerp(PY1 + 10, y, f)
            coin(d, int(x), int(yy), col, 3 if age_t < 0.3 else 2)
        else:
            d.rectangle([int(x), int(y), int(x) + (1 if i in REC else 0), int(y) + (1 if i in REC else 0)], fill=col)
    # score bars
    sc = score_at(T)
    if sc:
        yg, og, iy, io = sc
        for (a, col, idx) in ((og, OLDC, io), (yg, YNGC, iy)):
            yy = int(y_of(a))
            hot = idx in REC and 0 <= T - RT[idx] < 0.6
            dashed(d, yy, PX0, PX1, col if not hot or int(T * 12) % 2 == 0 else (255, 255, 255), 3, 2)
    # playhead
    if year_t(Y0) <= T <= T_END + HOLD_B * BEAT:
        yr = min(Y1, Y0 + int((T - year_t(Y0)) / BEAT))
        x = int(x_of(yr)) + 1
        for yy in range(PY0, PY1, 2): d.point((x, yy), fill=INK2)
        d.polygon([(x - 2, PY0 - 4), (x + 2, PY0 - 4), (x, PY0 - 1)], fill=HEAD)
    if dim:
        a = np.array(img).astype(np.float32); a = a * (1 - dim) + np.array(BG) * dim
        c.art = Image.fromarray(a.astype(np.uint8)); c.a = ImageDraw.Draw(c.art)

def hud(c, T):
    W = c.t; i = last_index(T)
    W.rectangle([10, 14, 350, 132], fill=PANEL); W.rectangle([10, 14, 350, 15], fill=HEAD); W.rectangle([10, 131, 350, 132], fill=HEAD)
    sc = score_at(T)
    if i < 0 or not sc:
        text(W, 22, 20, "PLAYER 1  ·  READY", fill=INK2); return
    r = ROWS[i]; a = T - RT[i]; col = CCOL[r["category"]]
    yr = r["year"] if T < year_t(r["year"] + 1) else min(Y1, Y0 + int((T - year_t(Y0)) / BEAT))
    text(W, 22, 18, str(yr), size=40, fill=HEAD)
    if T < year_t(r["year"] + 1) or T >= T_END:
        est = "" ; isest = bool(r["age_est"])
        text(W, 22, 56, f"AGE {est}{r['age']}", size=40, fill=col if a < 0.25 else INK)
        if isest: text(W, 150, 70, "EST.", fill=INK2)
        text(W, 22, 92, r["label"][:26].upper(), fill=INK)
        text(W, 22, 110, CAT_SHORT[r["category"]], fill=col)
    else:
        text(W, 22, 64, "NO PRIZE THIS YEAR", fill=INK2)
    yg, og, iy, io = sc
    text(W, 340, 20, "OLDEST", fill=OLDC, align="r")
    text(W, 340, 36, str(og), size=40, fill=OLDC, align="r")
    text(W, 340, 76, "YOUNGEST", fill=YNGC, align="r")
    text(W, 340, 92, str(yg), size=40, fill=YNGC, align="r")
    text(W, 250, 20, f"{count_at(T):,}", fill=INK, align="r")
    text(W, 250, 36, "PRIZES", fill=INK2, align="r")

def legend(c, T):
    W = c.t
    W.rectangle([0, 600, 360, 640], fill=PANEL); W.rectangle([0, 600, 360, 601], fill=INK2)
    seen = Counter(ROWS[ORDER[k]]["category"] for k in range(count_at(T)))
    i = last_index(T); hotc = ROWS[i]["category"] if i >= 0 and T - RT[i] < 0.3 else None
    for j, ct in enumerate(CATS):
        x = 30 + j * 60
        text(W, x, 604, CAT_LEG[ct], fill=CCOL[ct], align="c")
        text(W, x, 620, str(seen[ct]), fill=INK if ct != hotc else CCOL[ct], align="c")

def rec_label(i):
    r = ROWS[i]; return f"{r['label'].upper()}, {r['age']}"
BIG = {i for i in REC if ROWS[i]["year"] in (1915, 2014, 2018, 2019)}
def banner(c, T):
    W = c.t
    if year_t(1940) - 0.05 <= T < year_t(1944):
        W.rectangle([60, 300, 300, 352], fill=PANEL); W.rectangle([60, 300, 300, 302], fill=INK2)
        text(W, 180, 304, "1940-1943: NO PRIZES", fill=INK, align="c")
        text(W, 180, 326, "WORLD WAR II · PAUSE", fill=INK2, align="c")
        return
    act = [i for i in REC if 0.05 < T - RT[i] < (3.2 if i in BIG else 1.6)]
    if not act: return
    i = max(act, key=lambda j: RT[j]); a = T - RT[i]; kind = REC[i]; r = ROWS[i]
    col = OLDC if kind == "old" else YNGC
    yb = 520 if kind == "old" else 188
    big = i in BIG
    tt = ("NEW OLDEST!" if kind == "old" else "NEW YOUNGEST!")
    sub = rec_label(i); sub2 = f"{CAT_SHORT[r['category']]} {r['year']}"
    w = max((16 if big else 8) * len(tt), 8 * len(sub)) + 30
    h = 80 if big else 62
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + h], fill=PANEL)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col); W.rectangle([180 - w / 2, yb + h - 2, 180 + w / 2, yb + h], fill=col)
    blink = int(a * 8) % 2 == 0 or a > 0.6
    if big:
        if blink: text(W, 180, yb + 4, tt, size=40, fill=col, align="c")
        text(W, 180, yb + 40, sub, fill=INK, align="c"); text(W, 180, yb + 56, sub2, fill=INK2, align="c")
    else:
        if blink: text(W, 180, yb + 3, tt, fill=col, align="c")
        text(W, 180, yb + 20, sub, fill=INK, align="c"); text(W, 180, yb + 37, sub2, fill=INK2, align="c")

def frame_ctx(T, dim=0.0):
    c = Ctx(np.zeros((AH, AW, 3), np.uint8)); draw_scene(c, T, dim); legend(c, T); return c

def sc_intro(t):
    T = t; c = frame_ctx(T); W = c.t
    W.rectangle([10, 14, 350, 176], fill=PANEL); W.rectangle([10, 14, 350, 15], fill=HEAD); W.rectangle([10, 175, 350, 176], fill=HEAD)
    text(W, 22, 22, "THE YOUNGEST", size=40, fill=YNGC)
    text(W, 22, 56, "WAS 17.", size=40, fill=YNGC)
    if t > 0.5: text(W, 22, 96, "THE OLDEST, 97.", size=40, fill=OLDC)
    if t > 1.1: text(W, 22, 140, "EVERY NOTE = ONE NOBEL LAUREATE", fill=INK)
    if t > 1.7:
        W.rectangle([50, 330, 310, 400], fill=PANEL); W.rectangle([50, 330, 310, 332], fill=HEAD)
        text(W, 180, 336, "1,005 PRIZES · 1901 TO 2026", fill=INK, align="c")
        text(W, 180, 356, "HIGH NOTE = YOUNG", fill=YNGC, align="c")
        text(W, 180, 376, "LOW NOTE = OLD", fill=OLDC, align="c")
    if t > 2.4 and int(t * 6) % 2 == 0: text(W, 180, 250, "INSERT COIN", fill=HEAD, align="c")
    return c

def sc_main(name):
    def f(t):
        T = START[name] + t
        dim = 0.35 if year_t(1940) <= T < year_t(1944) else 0.0
        c = frame_ctx(T, dim); hud(c, T); banner(c, T); return c
    return f

def sc_outro(t):
    T = START["outro"] + t
    c = frame_ctx(T, 0.55); W = c.t
    W.rectangle([10, 30, 350, 420], fill=PANEL); W.rectangle([10, 30, 350, 32], fill=HEAD); W.rectangle([10, 418, 350, 420], fill=HEAD)
    if int(t * 4) % 2 == 0 or t > 1.0: text(W, 180, 40, "HIGH SCORES", size=40, fill=HEAD, align="c")
    if t > 0.4:
        text(W, 24, 92, "YOUNGEST", fill=YNGC); text(W, 336, 84, "17", size=40, fill=YNGC, align="r")
        text(W, 24, 112, "MALALA YOUSAFZAI · PEACE 2014", fill=INK)
    if t > 1.0:
        text(W, 24, 152, "OLDEST", fill=OLDC); text(W, 336, 144, "97", size=40, fill=OLDC, align="r")
        text(W, 24, 172, "JOHN B. GOODENOUGH · CHEM 2019", fill=INK)
    if t > 1.6:
        text(W, 24, 214, "TYPICAL AGE", fill=GOLD)
        text(W, 24, 232, "1900s", fill=INK2); text(W, 110, 222, "58", size=40, fill=INK)
        text(W, 196, 232, "2020s", fill=INK2); text(W, 336, 222, "70", size=40, fill=GOLD, align="r")
        text(W, 24, 268, "(MEDIAN AGE AT ANNOUNCEMENT)", fill=INK2)
    if t > 2.4: text(W, 180, 316, "WHO BREAKS 97 NEXT?", fill=GOLD, align="c")
    if t > 2.8:
        text(W, 180, 360, "PRIZES TO PEOPLE ONLY. DATA:", fill=INK2, align="c")
        text(W, 180, 378, "NOBELPRIZE.ORG, WIKIDATA", fill=INK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "early": sc_main("early"), "war": sc_main("war"), "postwar": sc_main("postwar"),
           "drop": sc_main("drop"), "outro": sc_outro}

def compose(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    fr = compose(SCENEFN[name](t))
    ki = np.searchsorted(KICKS, T, side="right") - 1
    kp = math.exp(-(T - KICKS[ki]) / 0.08) if ki >= 0 else 0.0
    z = 1.0 + 0.008 * kp * FXK
    if z > 1.0005: fr = warp(fr, z, 0, 0, z)
    rec = [i for i in REC if 0 <= T - RT[i] < 0.10]
    if rec:
        fr = np.minimum(255, fr.astype(np.int16) + int(60 * FXK * (1 - (T - RT[rec[0]]) / 0.10))).astype(np.uint8)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.6)) / 0.6)
        if f > 0: fr = (fr * (1 - f) + np.array(BG) * f).astype(np.uint8)
    if name == "intro":
        f = 1 - ease(t / 0.2)
        if f > 0: fr = (fr * (1 - f) + np.array(BG) * f).astype(np.uint8)
    return fr

# ================= audio =================
SR = 44100
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a, dec):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / dec)
def render_audio(path):
    from scipy.io import wavfile
    from scipy.signal import butter, lfilter
    n = int((TOTAL + 1.5) * SR)
    L = np.zeros(n); R = np.zeros(n); fx = np.zeros(n)
    rng = np.random.default_rng(7)
    def put(t, x, pan=0.0, send=0.0):
        i = int(t * SR)
        if i >= n or i < 0: return
        j = min(n, i + len(x))
        L[i:j] += x[:j - i] * (1 - pan) ** 0.5 * 0.9; R[i:j] += x[:j - i] * (1 + pan) ** 0.5 * 0.9
        if send: fx[i:j] += x[:j - i] * send
    lp_b, lp_a = butter(1, 3800 / (SR / 2))
    def square(f, d, duty=0.25):
        m_ = int(d * SR); tt = np.arange(m_) / SR
        return np.where((f * tt) % 1 < duty, 1.0, -1.0)
    for t, k, kw in EV:
        v = kw.get("v", 0.3)
        if k == "lead":
            d = 0.16; x = lfilter(lp_b, lp_a, square(mtof(kw["m"]), d, 0.25)) * env(int(d * SR), 0.002, 0.07)
            pan = 0.25 * math.sin(kw["m"] * 1.7)
            put(t, x * v * 0.16, pan=pan, send=0.12)
        elif k == "arp":
            d = 0.12; x = lfilter(lp_b, lp_a, square(mtof(kw["m"]), d, 0.5)) * env(int(d * SR), 0.002, 0.08)
            put(t, x * v * 0.30, pan=-0.2, send=0.2)
        elif k == "bass":
            d = kw["d"]; m_ = int((d + 0.03) * SR)
            x = lfilter(*butter(2, 1100 / (SR / 2)), square(mtof(kw["m"]), d + 0.03, 0.5)) * env(m_, 0.002, max(0.15, d))
            x *= np.clip((d + 0.03 - np.arange(m_) / SR) / 0.03, 0, 1)
            put(t, x * v * 0.42)
        elif k == "pad":
            d = kw["d"]; m_ = int((d + 0.4) * SR); tt = np.arange(m_) / SR
            e = np.minimum(1, tt / 0.3) * np.clip((d + 0.4 - tt) / 0.4, 0, 1)
            x = sum(lfilter(lp_b, lp_a, square(mtof(m), d + 0.4, 0.5)) * 0.5 + np.sin(2 * np.pi * mtof(m) * tt) for m in kw["ch"]) * e
            put(t, x * v * 0.10, send=0.25)
        elif k == "kick":
            m_ = int(0.32 * SR); tt = np.arange(m_) / SR
            ph = 2 * np.pi * np.cumsum(50 + 120 * np.exp(-tt / 0.03)) / SR
            put(t, np.sin(ph) * env(m_, 0.001, 0.12) * v)
        elif k == "snare":
            m_ = int(0.2 * SR); b, a = butter(2, [1500 / (SR / 2), 8000 / (SR / 2)], "band")
            x = lfilter(b, a, rng.standard_normal(m_)) * env(m_, 0.001, 0.06) * 1.3
            x += 0.35 * square(190, 0.2, 0.5) * env(m_, 0.001, 0.02)
            put(t, x * v * 0.75, send=0.1)
        elif k == "hat":
            m_ = int(0.05 * SR); b, a = butter(2, 8000 / (SR / 2), "high")
            put(t, lfilter(b, a, rng.standard_normal(m_)) * env(m_, 0.001, 0.012) * v, pan=0.3)
        elif k == "crash":
            m_ = int(1.8 * SR); b, a = butter(2, 5000 / (SR / 2), "high")
            put(t, lfilter(b, a, rng.standard_normal(m_)) * env(m_, 0.002, 0.5) * v * 0.45, send=0.15)
        elif k == "riser":
            m_ = int(kw["d"] * SR); tt = np.arange(m_) / SR; b, a = butter(2, 2500 / (SR / 2), "high")
            put(t, lfilter(b, a, rng.standard_normal(m_)) * (tt / kw["d"]) ** 2 * v)
    out = np.zeros(n)
    for dl, g in ((0.083, .5), (0.127, .42), (0.191, .35), (0.263, .28), (0.347, .2), (0.461, .14)):
        s = int(dl * SR); out[s:] += g * 0.6 * fx[:-s]
    out = lfilter(*butter(1, 4000 / (SR / 2)), out)
    L += out * 0.5; R += np.roll(out, 400) * 0.5
    tt = np.arange(n) / SR; duck = np.ones(n)
    for kt in KICKS:
        i0 = int(kt * SR); i1 = min(n, i0 + int(0.2 * SR))
        if i0 < n: duck[i0:i1] = np.minimum(duck[i0:i1], 1 - 0.18 * np.exp(-np.arange(i1 - i0) / SR / 0.07))
    L *= duck; R *= duck
    b, a = butter(1, 30 / (SR / 2), "high"); L = lfilter(b, a, L); R = lfilter(b, a, R)
    fade = np.clip((TOTAL - tt) / 1.5, 0, 1); L *= fade; R *= fade
    mx = max(np.abs(L).max(), np.abs(R).max())
    st = np.stack([L, R], 1) / mx * 0.89
    wavfile.write(path, SR, (st * 32767).astype(np.int16))
    print(path, round(n / SR, 2), "s")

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
    if mode == "preview":
        for x in sys.argv[3:]:
            name, tt = x.split(":")
            Image.fromarray(render_frame(NAMES.index(name), float(tt))).resize((540, 960), Image.LANCZOS).save(f"{out}/{name}_{tt}.png")
    elif mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/{PAL}_t{T:05.2f}.png")
    elif mode == "info":
        print(round(TOTAL, 2), {n: round(d, 2) for n, d in SC}, Counter(k for _, k, _ in EV))
        print("no prize:", NOPRIZE)
        print("records:", [(ROWS[i]["year"], ROWS[i]["age"], ROWS[i]["label"], k, round(RT[i], 2)) for i, k in REC.items()])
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
