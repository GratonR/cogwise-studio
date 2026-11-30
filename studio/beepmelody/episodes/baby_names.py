"""BEEPMELODY — Every #1 baby name since 1880  (baby-names)
Co-pilot: step 1 = title t2 « EVERY #1 BABY NAME SINCE 1880 », step 2 = mood m2 « Fanfare 8-bit du couronnement ».
Rework r1 (30 nov.): same data, same visuals; the groove follows the reign length (new motif + rhythm every 10 years
on the throne, decade drum fill + bell, counter-melody climbing one chord tone per decade of the longest reign).
USA, Social Security Administration: the most given girl name and boy name of every year, 1880 -> 2025.
Scene: a pixel throne room. Two thrones (girls left, boys right), a crowned baby on each. Every year one cradle rolls up
the carpet of each lane (= one beep). When the #1 name changes, the crown drops on the new baby (= coronation).

Music (rule 2026-11-23, musicality first), as chosen on the step-2 card:
  loop D - Bm - G - A, 4/4, 144 BPM, one year = one beat (4 years per bar): 8-bit kick/snare/hat + pulse octave bass.
  data -> degree: each name owns a place in the chord (order of its first reign, mod 4) + the same 4-step motif
  (chord tones 0-1-2-1) -> same name = same tune, new name = the tune shifts, always inside the chord (1.5 octave max).
  girls = square "trumpet" on the beat, boys = thin pulse voice on the off-beat, an octave lower.
  continuous data -> arrangement: the longer the current reign, the softer/darker that voice (Mary's 67 years breathe);
  the number of throne changes in the last 15 years -> layers (16th hats, off-beat chord stabs, counter-arpeggio).
  break: the bar of 1960 (David, one single year): drums out, David's note is the flat 7th, then Michael comes back.
  every throne change = crown bell + cymbal + 3-note rising fanfare.  drop: 2025 then the arpeggio root-5th-8ve-12th.
Data: baby_names.csv (SSA "Top 5 names in each of the last 100 years" + SSA national names file, 0 differences on the
92 common years; 1880-1925 SSA national file only).

    python3 baby_names.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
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
ROWS = [(int(r["year"]), r["girl"], r["boy"]) for r in csv.DictReader(open(os.path.join(HERE, "baby_names.csv")))]
Y0Y, Y1Y = ROWS[0][0], ROWS[-1][0]
assert (Y0Y, Y1Y, len(ROWS)) == (1880, 2025, 146)
LANES = ("girl", "boy")
NAME = {(lane, y): (g if lane == "girl" else b) for y, g, b in ROWS for lane in LANES}

def reigns(lane):
    out, prev, st = [], None, None
    for y, *_ in ROWS:
        n = NAME[(lane, y)]
        if n != prev:
            if prev: out.append((prev, st, y - 1))
            prev, st = n, y
    out.append((prev, st, Y1Y)); return out
REIGNS = {l: reigns(l) for l in LANES}
CHANGES = {l: [s for n, s, e in REIGNS[l][1:]] for l in LANES}
assert len(CHANGES["girl"]) == 13 and len(CHANGES["boy"]) == 9
assert REIGNS["girl"][0] == ("Mary", 1880, 1946) and REIGNS["boy"][0] == ("John", 1880, 1923)
assert ("David", 1960, 1960) in REIGNS["boy"] and REIGNS["boy"][-1] == ("Liam", 2017, 2025)
assert REIGNS["girl"][-1] == ("Olivia", 2019, 2025)
def total_years(lane, n): return sum(e - s + 1 for m, s, e in REIGNS[lane] if m == n)
assert total_years("girl", "Mary") == 76 and total_years("boy", "Michael") == 44
def reign_at(lane, y):
    for n, s, e in REIGNS[lane]:
        if s <= y <= e: return n, s, e
    return REIGNS[lane][0]
def order(lane):
    seen = []
    for n, s, e in REIGNS[lane]:
        if n not in seen: seen.append(n)
    return {n: i for i, n in enumerate(seen)}
IDX = {l: order(l) for l in LANES}
def churn(y):
    return sum(1 for l in LANES for c in CHANGES[l] if y - 15 < c <= y)

# ================= clock =================
BPM = 144; BEAT = 60 / BPM; BAR = 4 * BEAT       # one year = one beat
T0 = 2 * BAR                                       # 1880
def tyr(y): return T0 + (y - Y0Y) * BEAT
T_DROP = tyr(Y1Y)                                  # 2025
T_END = T_DROP + 2 * BAR
OUTRO = 4.0
TOTAL = T_END + OUTRO
def year_f(T):
    if T < T0: return float(Y0Y)
    return min(float(Y1Y), Y0Y + (T - T0) / BEAT)
CUTS = [0, T0, tyr(1915), tyr(1950), tyr(1985), T_END, TOTAL]
NAMES = ["intro", "a", "b", "c", "d", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}

# ================= palette (light, royal hall) =================
WALL, WALL2 = (238, 228, 210), (222, 210, 188)
FLOOR, FLOOR2 = (204, 186, 160), (190, 170, 142)
CARPET, CARPET2 = (176, 52, 66), (146, 38, 52)
GOLD, GOLD2, GOLDL = (232, 178, 52), (184, 132, 30), (255, 222, 120)
INK, INK2 = (52, 40, 58), (120, 108, 120)
CREAM, WHITE = (255, 249, 236), (255, 255, 255)
SKIN, SKIN2 = (246, 206, 172), (222, 172, 138)
FRAME = (238, 228, 210); HUDBG = CREAM; HUDINK = INK; HUDINK2 = INK2
LANECOL = {"girl": (214, 74, 120), "boy": (54, 104, 196)}
NAMECOL = {
    "girl": {"Mary": (200, 56, 108), "Linda": (236, 132, 48), "Lisa": (146, 84, 196), "Jennifer": (32, 150, 132),
             "Jessica": (226, 84, 74), "Ashley": (80, 142, 226), "Emily": (108, 168, 60), "Emma": (214, 104, 172),
             "Isabella": (176, 124, 30), "Sophia": (96, 102, 204), "Olivia": (40, 160, 96)},
    "boy": {"John": (48, 86, 178), "Robert": (186, 66, 46), "James": (30, 136, 116), "Michael": (110, 66, 170),
            "David": (226, 142, 24), "Jacob": (40, 150, 204), "Noah": (146, 104, 64), "Liam": (206, 72, 126)}}
for l in LANES: assert set(NAMECOL[l]) == set(IDX[l])
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))
LX = {"girl": 46, "boy": 134}                      # lane centre (art px)

# ================= music plan =================
PROG = [[62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64]]     # D, Bm, G, A
def chord_at(t):
    if t < T0: return PROG[0]
    return PROG[int((t - T0 + 1e-6) // BAR) % 4]
# rework r1 (Guillaume, 30 nov.: « pas assez d'infos, trop répétitif » -> rythme seul, mêmes données):
# the groove now follows the length of each reign. Every 10 years on the throne = a new motif AND a new rhythm
# for that lane's voice, a drum fill marks each decade, and a counter-melody climbs one chord tone per decade
# of the longest current reign (Mary's 67 years = 6 steps up), then falls back to the floor at each coronation.
MOTIFS = [[0, 1, 2, 1], [2, 1, 0, 1], [0, 2, 1, 2], [1, 0, 2, 0], [0, 1, 0, 2], [2, 0, 1, 0], [1, 2, 0, 2], [0, 2, 0, 1]]
RHYTHMS = [[(0, .8)], [(0, .4), (.5, .35)], [(0, .3), (.75, .22)], [(0, .22), (.25, .2), (.5, .35)],
           [(0, .4), (.5, .2), (.75, .2)], [(.25, .2), (.5, .45)], [(0, .2), (.25, .2), (.5, .2), (.75, .2)]]
def decade(ry): return (ry - 1) // 10
def pick(chord, lane, name, k, base, ry=1):
    i = IDX[lane][name] % 4 + MOTIFS[decade(ry) % len(MOTIFS)][k % 4]
    return chord[i % 3] + 12 * (i // 3) + base
def brightness(reign_len): return max(.6, 1 - .007 * reign_len)
BREAK = (T0 + BAR * ((1960 - Y0Y) // 4), T0 + BAR * ((1960 - Y0Y) // 4 + 1))

# ================= drawing =================
def put_sprite(d, x, y, rows, pal, s=1):
    x, y = int(round(x)), int(round(y))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != "." and ch in pal:
                if s == 1: d.point((x + i, y + j), fill=pal[ch])
                else: d.rectangle([x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1], fill=pal[ch])
BABY = ["..SSSSS..", ".SSSSSSS.", "SSKSSSKSS", "SSHSSSHSS", ".SSPSPSS.", "..SSSSS..", ".OOOOOOO.", "SOOOWOOOS",
        "SOOOOOOOS", ".OOOOOOO.", ".OO...OO.", ".SS...SS."]
CROWN = ["Y...Y...Y", "YY.YYY.YY", "YYYYYYYYY", "YRYYBYYRY", "YYYYYYYYY"]
CRADLE = ["......CC.", "..SS.C...", "CCSSCCCCC", "CWWWWWWWC", ".CCCCCCC.", "C.......C"]
def babypal(col): return {"S": SKIN, "K": INK, "H": WHITE, "P": (250, 150, 150), "O": col, "W": WHITE}
CROWNPAL = {"Y": GOLD, "R": (214, 50, 60), "B": (60, 120, 220)}

def draw_hall(d):
    d.rectangle([0, 22, AW, 196], fill=WALL)
    for yy in range(26, 196, 8):                                     # stone courses
        d.line([0, yy, AW, yy], fill=WALL2)
        off = 0 if (yy // 8) % 2 else 8
        for xx in range(off, AW, 16): d.line([xx, yy, xx, yy + 7], fill=WALL2)
    for cx in (20, 90, 160):                                         # arched windows
        d.rectangle([cx - 8, 30, cx + 8, 58], fill=(176, 214, 238)); d.ellipse([cx - 8, 22, cx + 8, 38], fill=(176, 214, 238))
        d.line([cx, 24, cx, 58], fill=WALL); d.line([cx - 8, 44, cx + 8, 44], fill=WALL)
    for x in (2, 84, 172):                                           # pillars
        d.rectangle([x, 60, x + 6, 196], fill=(228, 214, 190)); d.rectangle([x - 1, 60, x + 7, 64], fill=GOLD2)
        d.line([x + 2, 64, x + 2, 196], fill=(244, 236, 220))
    d.rectangle([0, 196, AW, 252], fill=FLOOR)
    for yy in range(200, 252, 9): d.line([0, yy, AW, yy], fill=FLOOR2)
    for l in LANES:                                                  # carpets
        cx = LX[l]; d.rectangle([cx - 13, 186, cx + 13, 252], fill=CARPET)
        d.line([cx - 11, 186, cx - 11, 252], fill=GOLD2); d.line([cx + 11, 186, cx + 11, 252], fill=GOLD2)

def draw_throne(d, cx, col):
    d.rectangle([cx - 15, 104, cx + 15, 176], fill=GOLD2)            # back
    d.rectangle([cx - 13, 106, cx + 13, 150], fill=GOLD)
    d.rectangle([cx - 10, 110, cx + 10, 148], fill=col)              # cushion (name colour)
    d.rectangle([cx - 10, 110, cx + 10, 112], fill=mixc(col, WHITE, .3))
    for x in (cx - 15, cx + 13): d.rectangle([x, 98, x + 2, 106], fill=GOLD); d.ellipse([x - 1, 95, x + 3, 99], fill=GOLDL)
    d.rectangle([cx - 18, 146, cx - 13, 166], fill=GOLD); d.rectangle([cx + 13, 146, cx + 18, 166], fill=GOLD)   # arms
    d.rectangle([cx - 15, 158, cx + 15, 166], fill=col)              # seat
    d.rectangle([cx - 15, 166, cx + 15, 176], fill=GOLD)
    d.rectangle([cx - 17, 176, cx - 13, 186], fill=GOLD2); d.rectangle([cx + 13, 176, cx + 17, 186], fill=GOLD2)

def coronation_age(lane, T):
    """seconds since the last throne change in this lane (None if none yet / intro)"""
    if T < T0: return None
    yi = int(year_f(T) + 1e-6); n, s, e = reign_at(lane, yi)
    if s == Y0Y: return None
    return T - tyr(s)

def draw_scene(img, T):
    d = ImageDraw.Draw(img); draw_hall(d)
    yi = int(year_f(T) + 1e-6)
    for l in LANES:
        cx = LX[l]; n, s, e = reign_at(l, yi); col = NAMECOL[l][n]
        draw_throne(d, cx, col)
        # cradles: one per year rolls up the carpet (one beep)
        if T >= T0 - 1e-6:
            for k in range(4):
                y = yi - k
                if y < Y0Y: break
                a = T - tyr(y) + (BEAT / 2 if l == "boy" else 0) * 0
                if a < 0 or a > 1.6: continue
                f = ease(a / 1.6); py = lerp(244, 222, f)
                put_sprite(d, cx - 9, py, CRADLE, {"C": mixc(NAMECOL[l][NAME[(l, y)]], INK, .1), "W": WHITE, "S": SKIN}, 2)
        # the baby on the throne + crown
        age = coronation_age(l, T)
        bx, by = cx - 9, 134
        bounce = 0
        if age is not None and age < .6: bounce = -int(4 * math.sin(math.pi * min(1, age / .3)))
        put_sprite(d, bx, by + bounce, BABY, babypal(col), 2)
        cy = by - 9 + bounce
        if age is not None and age < .35: cy -= int(40 * (1 - ease(age / .35)))
        put_sprite(d, cx - 9, cy, CROWN, CROWNPAL, 2)
        if age is not None and age < 1.2:                            # sparkles
            rnd = random.Random(hash((l, yi)) % 9973)
            for k in range(14):
                ang = rnd.uniform(0, 2 * math.pi); r = 6 + age * rnd.uniform(18, 40)
                if rnd.random() < age / 1.2: continue
                x = cx + r * math.cos(ang); y = 128 + r * math.sin(ang) * .8
                c_ = GOLDL if k % 2 else WHITE
                d.rectangle([x, y, x + 1, y + 1], fill=c_)
    return img

def lanes_text(c, T):
    W = c.t; yi = int(year_f(T) + 1e-6)
    for l in LANES:
        tx = LX[l] * 2; n, s, e = reign_at(l, yi); col = NAMECOL[l][n]
        text(W, tx, 156, "#1 GIRL NAME" if l == "girl" else "#1 BOY NAME", fill=LANECOL[l], align="c")
        W.rectangle([tx - 76, 382, tx + 76, 426], fill=HUDBG); W.rectangle([tx - 76, 382, tx + 76, 384], fill=col)
        age = coronation_age(l, T)
        text(W, tx, 386, n.upper(), size=40, fill=col, align="c")
        ry = yi - s + 1
        W.rectangle([tx - 76, 426, tx + 76, 446], fill=mixc(HUDBG, col, .12))
        text(W, tx, 427, f"REIGN: {ry} YR" + ("S" if ry > 1 else ""), fill=HUDINK, align="c")
        if age is not None and age < 1.4 and T < T_DROP + 1e-6:
            W.rectangle([tx - 36, 362, tx + 36, 381], fill=col); text(W, tx, 362, "NEW #1!", fill=WHITE, align="c")

def graph(c, T):
    W = c.t; x0, x1 = 24, 336; yf = year_f(T)
    W.rectangle([16, 508, 344, 636], fill=HUDBG); W.rectangle([16, 508, 344, 509], fill=HUDINK)
    text(W, 180, 512, "EVERY BEEP = ONE YEAR'S #1 NAME", fill=HUDINK, align="c")
    def X(y): return x0 + (x1 - x0) * (y - Y0Y) / (Y1Y + 1 - Y0Y)
    show = Y1Y if T >= T_DROP else (int(yf + 1e-6) if T >= T0 else Y0Y - 1)
    for l, yy in (("girl", 540), ("boy", 576)):
        text(W, x0, yy - 1, "GIRLS" if l == "girl" else "BOYS", fill=LANECOL[l]) if show < Y0Y else None
        for n, s, e in REIGNS[l]:
            if s > show: break
            e2 = min(e, show); col = NAMECOL[l][n]
            W.rectangle([X(s), yy, X(e2 + 1) - 1, yy + 22], fill=col)
            if X(e2 + 1) - X(s) >= len(n) * 8 + 6: text(W, X(s) + 3, yy + 1, n.upper(), fill=WHITE)
    text(W, x0, 604, "1880", fill=HUDINK2); text(W, 180, 604, "1950", fill=HUDINK2, align="c"); text(W, x1, 604, "2025", fill=HUDINK2, align="r")
    if T0 <= T:
        x = X(min(yf, Y1Y) + 1); W.rectangle([x, 534, x + 1, 602], fill=HUDINK)

def hud(c, T):
    W = c.t; yf = year_f(T)
    W.rectangle([16, 14, 344, 40], fill=HUDBG); W.rectangle([16, 40, 344, 41], fill=HUDINK)
    text(W, 24, 17, "USA · #1 BABY NAMES", fill=HUDINK2)
    text(W, 336, 17, f"YEAR {int(yf + 1e-6)}", fill=HUDINK, align="r")

def banner_box(W, yb, tt, sub, big, a, col):
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30)
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=HUDBG)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt, size=40, fill=HUDINK, align="c")
        if sub and a > 0.2: text(W, 180, yb + 40, sub, fill=col, align="c")
    else:
        text(W, 180, yb + 3, tt, fill=HUDINK, align="c")
        if sub and a > 0.2: text(W, 180, yb + 21, sub, fill=col, align="c")

BY = 56
G, B_ = LANECOL["girl"], LANECOL["boy"]
BANNERS = [   # t0, t1, title, sub, big, colour
    (tyr(1880), tyr(1880) + 2.2, "1880: MARY & JOHN", "FIRST YEAR ON RECORD", True, GOLD2),
    (tyr(1900), tyr(1900) + 1.8, "STILL MARY. STILL JOHN.", "20 YEARS", False, GOLD2),
    (tyr(1924), tyr(1924) + 2.0, "JOHN FALLS", "AFTER 44 YEARS IN A ROW", True, B_),
    (tyr(1947), tyr(1947) + 2.4, "MARY FALLS", "AFTER 67 YEARS IN A ROW", True, G),
    (tyr(1953), tyr(1953) + 1.8, "MARY IS BACK", "FOR 9 MORE YEARS", False, G),
    (tyr(1960), tyr(1961), "DAVID!", "ONE YEAR ONLY", True, B_),
    (tyr(1961), tyr(1961) + 1.8, "MICHAEL IS BACK", "FOR 38 YEARS", False, B_),
    (tyr(1985), tyr(1985) + 2.0, "THEN IT SPEEDS UP", "", True, GOLD2),
    (tyr(2008), tyr(2008) + 2.0, "7 NEW #1s IN 12 YEARS", "2008 -> 2019", False, GOLD2),
    (T_DROP, T_DROP + 1.7, "2025: OLIVIA & LIAM", "STILL ON THE THRONE", True, GOLD2),
    (T_DROP + 1.7, T_END, "LONGEST REIGN: MARY", "67 YEARS IN A ROW (1880-1946)", True, G),
]
def banner(c, T):
    for t0, t1, tt, sub, big, col in BANNERS:
        if t0 <= T < t1: banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); lanes_text(c, T); graph(c, T)
    return c

def sc_intro(t):
    T = t; c = frame(T); W = c.t
    hud(c, T)
    W.rectangle([16, 52, 344, 152], fill=HUDBG); W.rectangle([16, 52, 344, 54], fill=GOLD2)
    text(W, 180, 56, "EVERY #1 BABY NAME", size=40, fill=HUDINK, align="c")
    text(W, 180, 90, "SINCE 1880", size=40, fill=GOLD2, align="c")
    if T > .8: text(W, 180, 130, "1 BEEP = 1 YEAR · GIRLS + BOYS", fill=LANECOL["girl"], align="c")
    return c

def sc_years(name):
    def f(t):
        T = START[name] + t; c = frame(T); hud(c, T); banner(c, T); return c
    return f

def sc_outro(t):
    T = T_END + t; c = frame(T_END); W = c.t
    W.rectangle([16, 14, 344, 300], fill=HUDBG); W.rectangle([16, 14, 344, 16], fill=GOLD2)
    text(W, 180, 22, "146 YEARS OF #1 NAMES", fill=HUDINK2, align="c")
    if t > .2: text(W, 180, 44, "MARY: 76 YEARS AT #1", size=40, fill=G, align="c")
    if t > .7:
        text(W, 180, 90, "JOHN: 44 YEARS IN A ROW", fill=B_, align="c")
        text(W, 180, 110, "MICHAEL: 44 YEARS IN TOTAL", fill=B_, align="c")
    if t > 1.3:
        text(W, 180, 138, "WAS YOUR NAME", size=40, fill=HUDINK, align="c")
        text(W, 180, 172, "EVER #1?", size=40, fill=HUDINK, align="c")
    if t > 1.9:
        text(W, 180, 218, "DATA: U.S. SOCIAL SECURITY ADMINISTRATION", fill=HUDINK2, align="c")
        text(W, 180, 236, "(SSA) TOP NAMES + NATIONAL NAMES FILE.", fill=HUDINK2, align="c")
        text(W, 180, 254, "EARLY YEARS FROM LATER SOCIAL", fill=HUDINK2, align="c")
        text(W, 180, 272, "SECURITY CARD APPLICATIONS.", fill=HUDINK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for n in NAMES[1:-1]: SCENEFN[n] = sc_years(n)

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [tyr(y) for y in (1924, 1947, 1960)] + [T_DROP]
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

# ================= audio (mood m2, extended to the whole piece) =================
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
    def kick(g=.3, f0=90, f1=45):
        n = int(.3 * SR); tt = np.arange(n) / SR
        return g * np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-tt * 16) + f1) / SR) * np.exp(-tt * 12)
    def sq(f, dur, duty=.5):
        n = int(dur * SR); tt = np.arange(n) / SR
        return np.where((f * tt) % 1 < duty, 1.0, -1.0)
    def bell(f, dur=1.6):
        n = int(dur * SR); tt = np.arange(n) / SR
        return (np.sin(2*np.pi*f*tt) + .5*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*4) + .3*np.sin(2*np.pi*f*5.4*tt)*np.exp(-tt*8)) * env(n, .002, .6)
    L = np.zeros((int((TOTAL + 2) * SR), 2))
    def put(t, sig, g=1.0, pan=0.0):
        i = int(t * SR); j = min(len(L), i + len(sig))
        if 0 <= i < len(L):
            L[i:j, 0] += g * np.sqrt(.5 * (1 - pan)) * sig[:j - i]
            L[i:j, 1] += g * np.sqrt(.5 * (1 + pan)) * sig[:j - i]
    def crown(t, top, seed, g=1.0):
        put(t, .10 * g * bell(mtof(top + 12))); put(t, noise(1.2, 9000, 3.5, seed, 3000), .05 * g)
    def fanfare(t, chord, g=.06):
        for j in range(3):
            f = mtof(chord[j] + 24); put(t + j * BEAT / 4, g * sq(f, .12, .5) * env(int(.12 * SR), .002, .08), pan=.4)
    def in_break(t): return BREAK[0] - 1e-6 <= t < BREAK[1] - 1e-6
    # --- intro: 2 bars, crown fanfare at 0.05, pad, drums build ---
    crown(0.05, 62 + 12, 1); fanfare(0.05, PROG[0], .07)
    n = int(T0 * SR); tt = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * mtof(m - 12) * dd * tt) for m in PROG[0] for dd in (.997, 1.003))
    put(0.0, .018 * lowpass(pad, 1800) * np.minimum(1, tt / .2) * np.clip((T0 - tt) / .3, 0, 1))
    for k in range(8):
        b = k * BEAT
        put(b, kick(.22 if k % 2 == 0 else 0))
        if k >= 4: put(b + BEAT / 2, noise(.03, 10000, 160, 300 + k, 7000), .04)
        if k >= 6: put(b, noise(.16, 7000, 18, 50 + k, 800), .10)
    fanfare(T0 - BEAT, PROG[3], .05)
    # --- the loop, 1880 -> 2025 (+ 2 bars ending) ---
    k = 0; b = T0
    while b < T_END - 1e-6:
        yr = Y0Y + int(round((b - T0) / BEAT)); ch = chord_at(b); br = in_break(b)
        cn = churn(min(yr, Y1Y)); fade = 1.0 if b < T_DROP + BAR else max(.4, 1 - (b - T_DROP - BAR) / BAR)
        if not br:
            put(b, kick(.28 * fade if k % 2 == 0 else .0))
            if k % 2: put(b, noise(.16, 7000, 18, k, 800), .13 * fade)
            put(b + BEAT / 2, noise(.03, 10000, 160, 300 + k, 7000), .04 * fade)
            if cn >= 3:
                for q in (.25, .75): put(b + q * BEAT, noise(.02, 10000, 200, 700 + k, 8000), .022 * fade)
            for h in (0, .5):
                put(b + h * BEAT, .07 * fade * lowpass(sq(mtof(ch[0] - 24 + (12 if h else 0)), BEAT * .45, .5), 1200) * env(int(BEAT * .45 * SR), .002, .12))
            if cn >= 5 and k % 2 == 1:
                for m in ch: put(b + BEAT / 2, .018 * lowpass(sq(mtof(m), .1, .25), 2500) * env(int(.1 * SR), .002, .05), pan=.15)
            if cn >= 7 and b < T_DROP:
                put(b + BEAT * .75, .03 * lowpass(sq(mtof(ch[(k % 3)] + 24), .09, .125), 3000) * env(int(.09 * SR), .002, .05), pan=-.4)
        else:
            put(b, .05 * lowpass(sq(mtof(ch[0] - 24), BEAT * .9, .5), 700) * env(int(BEAT * .9 * SR), .004, .25))
        b += BEAT; k += 1
    # --- data voices: one note per year per lane ---
    for y, *_ in ROWS:
        t = tyr(y); ch = chord_at(t); yi = y - Y0Y
        for lane in LANES:
            nme = NAME[(lane, y)]; n_, s_, e_ = reign_at(lane, y); changed = (s_ == y and y > Y0Y)
            brt = 1.0 if changed else brightness(y - s_ + 1)
            ry = y - s_ + 1; dec = decade(ry); rhy = RHYTHMS[dec % len(RHYTHMS)]
            if lane == "girl":
                for q, (off, du) in enumerate(rhy):
                    f = mtof(pick(ch, lane, nme, yi + q, 12, ry))
                    s = lowpass(sq(f, BEAT * du, .25), 1800 + 4000 * brt) * env(int(BEAT * du * SR), .003, min(.18, BEAT * du * .5))
                    put(t + off * BEAT, (.09 if q == 0 else .065) * brt * s, pan=.25)
                    if q == 0 and len(rhy) == 1: put(t + .75 * BEAT, .03 * s, pan=-.25)
            else:
                brhy = [(off * .5 + .5, du * .5) for off, du in rhy] if dec else [(.5, .7)]
                for q, (off, du) in enumerate(brhy):
                    m = pick(ch, lane, nme, yi + q, -12, ry)
                    if nme == "David": m = ch[0] - 2               # the flat 7th: one wrong year
                    f = mtof(m)
                    s = lowpass(sq(f, BEAT * du, .125), 1200 + 2500 * brt) * env(int(BEAT * du * SR), .003, min(.15, BEAT * du * .5))
                    put(t + off * BEAT, (.08 if q == 0 else .06) * brt * s, pan=-.25)
            if ry > 1 and ry % 10 == 1 and t < T_DROP and not in_break(t):          # decade fill: "10 more years"
                for j in range(4):
                    put(t - BEAT + j * BEAT / 4, noise(.07, 6000 + 600 * j, 30, 5000 + yi * 8 + j + 4 * (lane == "boy"), 600), (.05 + .015 * j))
                put(t, .035 * bell(mtof(ch[0] + (24 if lane == "girl" else 12)), .8), pan=(.3 if lane == "girl" else -.3))
            if changed:
                crown(t, ch[0] + 12, 1000 + yi * 2 + (lane == "boy")); fanfare(t + (BEAT / 2 if lane == "boy" else 0), ch)
    # --- counter-melody: climbs one chord tone per decade of the longest current reign, falls at coronations ---
    b = T0
    while b < T_DROP - 1e-6:
        yr = Y0Y + int(round((b - T0) / BEAT)); ch = chord_at(b)
        best = max(LANES, key=lambda l: yr - reign_at(l, yr)[1])
        ry = yr - reign_at(best, yr)[1] + 1; step = decade(ry)
        if step >= 1 and not in_break(b):
            i = step + 1; m = ch[i % 3] + 12 * (i // 3) + 12
            n = int(BAR * .95 * SR); tt = np.arange(n) / SR
            tone = (np.sin(2 * np.pi * mtof(m) * tt) + .35 * np.sin(2 * np.pi * mtof(m) * 2 * tt)) * np.minimum(1, tt / .08) * np.exp(-tt / 1.4)
            vib = 1 + .004 * np.sin(2 * np.pi * 5.5 * tt)
            tone = tone * vib
            put(b, (.02 + .006 * min(step, 6)) * tone, pan=(-.45 if best == "girl" else .45))
        b += BAR
    # --- drop 2025: crash, arpeggio over the 2 ending bars, final chord ---
    put(T_DROP, noise(2.4, 11000, 1.6, 77, 4000), .09); put(T_DROP, kick(.34))
    crown(T_DROP, 62 + 12, 78, 1.2)
    arp = [0, 7, 12, 19]
    for j in range(16):
        t = T_DROP + BEAT / 2 + j * BEAT / 2; ch = chord_at(t)
        f = mtof(ch[0] + 12 + arp[j % 4]); put(t, .11 * (1 - j / 30) * sq(f, .22, .25) * env(int(.22 * SR), .002, .12), pan=(.3 if j % 2 else -.3))
    n = int(3.6 * SR); tt = np.arange(n) / SR
    fin = sum(lowpass(sq(mtof(m), 3.6, .25), 2200) for m in (62, 66, 69, 74)) * env(n, .005, 1.2)
    put(T_END, .05 * fin); crown(T_END, 74, 79, .8)
    def reverb(x, mix=.18, size=.7):
        out = x.copy()
        for dl, g in [(.083, .5), (.127, .42), (.191, .35), (.263, .28), (.347, .22), (.461, .16), (.613, .11), (.83, .07)]:
            nn = int(dl * size * SR); out[nn:] += g * .6 * x[:-nn]
        return (1 - mix) * x + mix * np.stack([lowpass(out[:, q], 5000) for q in (0, 1)], 1)
    L = reverb(L)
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
        print(round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES}, "drop", round(T_DROP, 2), "break", BREAK)
        for l in LANES: print(l, [(n, s, e, round(tyr(s), 2)) for n, s, e in REIGNS[l]])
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
