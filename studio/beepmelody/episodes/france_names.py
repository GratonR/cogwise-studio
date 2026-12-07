"""BEEPMELODY — France's #1 baby name, every year since 1900  (france-baby-names)
Chosen by Guillaume at the Rédac meeting (redac_meetings/2026-12-06-1649, point p10), mode AUTONOME.
France, INSEE "Fichier des prénoms" (2025 edition, national file, 1900 -> 2025): the most given girl name and boy name
of every year, cross-checked with ThinkR's "prenoms" package (INSEE data, 1900 -> 2021: same #1 on all 122 common years)
and INSEE / Coulmont yearly reports for 2022 -> 2025.

Scene: a Paris street at street level, the Eiffel tower behind the roofs. Two towers of blocks, girls left, boys right:
HEIGHT = share of that year's babies who got the #1 name (one block = 1 %). A crowned baby stands on top.
Marie 1900 = 20.6 % of baby girls (a tall tower) ... Louise 2025 = 1.1 % (the crown almost on the cobbles).
Every year = one beep. Every new #1 = the crown drops on a new baby AND that lane's instrument changes.

Music — a valse musette (a musical thing that comes from the subject: France, accordion, 3/4):
  3/4, 132 BPM, one year = one beat, 3 years per bar. Loop Am - Dm - E - Am (4 bars = 12 years) until 1959,
  then the waltz turns major for the name-churn years: C - F - G - C.  Accordion "oom-pah-pah": bass on 1, chords on 2-3.
  data -> degree: the share of the #1 name picks the chord tone (big share = high, small = low; 1.5 octave max)
  + a 3-note motif owned by the name (same name = same tune). girls on the beat, boys on the "and", an octave lower.
  every new #1 = a new timbre for that lane (each name owns an instrument: lead, harpsichord, marimba, bell,
  e-piano, horn, organ, chip, flute) + crown bell + 3-note accordion run.
  break: 1955, Martine, one single year: drums out for that bar, her note is the flat 2nd over E (phrygian, musette).
  every 10 years on the throne = a brush fill + bell.  drop: 2025, then crash + arpeggio over 2 bars, final chord.
Data: france_names.csv

    python3 france_names.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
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
_R = list(csv.DictReader(open(os.path.join(HERE, "france_names.csv"), encoding="utf-8")))
ROWS = [(int(r["year"]), r["girl"], r["boy"]) for r in _R]
SHARE = {}
for r in _R:
    SHARE[("girl", int(r["year"]))] = float(r["girl_share_pct"]); SHARE[("boy", int(r["year"]))] = float(r["boy_share_pct"])
Y0Y, Y1Y = ROWS[0][0], ROWS[-1][0]
assert (Y0Y, Y1Y, len(ROWS)) == (1900, 2025, 126)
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
assert len(CHANGES["girl"]) == 22 and len(CHANGES["boy"]) == 21
assert REIGNS["girl"][0] == ("Marie", 1900, 1954) and REIGNS["boy"][0] == ("Jean", 1900, 1957)
assert ("Martine", 1955, 1955) in REIGNS["girl"] and ("Kevin", 1989, 1994) in REIGNS["boy"]
assert REIGNS["girl"][-1] == ("Louise", 2022, 2025) and REIGNS["boy"][-1] == ("Gabriel", 2021, 2025)
def total_years(lane, n): return sum(e - s + 1 for m, s, e in REIGNS[lane] if m == n)
assert total_years("girl", "Marie") == 58 and total_years("boy", "Jean") == 58
assert SHARE[("girl", 1900)] == 20.61 and SHARE[("girl", 2025)] == 1.07 and SHARE[("boy", 1943)] == 13.98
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

# ================= clock (3/4, one year = one beat) =================
BPM = 132; BEAT = 60 / BPM; BAR = 3 * BEAT
T0 = 2 * BAR                                       # 1900
def tyr(y): return T0 + (y - Y0Y) * BEAT
T_DROP = tyr(Y1Y)                                  # 2025 (last beat of bar 42)
T_FIN = tyr(Y1Y + 1)                               # downbeat after 2025: crash + arpeggio
T_END = T_FIN + 2 * BAR
OUTRO = 4.6
TOTAL = T_END + OUTRO
def year_f(T):
    if T < T0: return float(Y0Y)
    return min(float(Y1Y), Y0Y + (T - T0) / BEAT)
CUTS = [0, T0, tyr(1930), tyr(1960), tyr(1990), T_END, TOTAL]
NAMES = ["intro", "a", "b", "c", "d", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}

# ================= palette (light Paris street) =================
SKY, SKY2 = (196, 226, 244), (232, 242, 248)
ZINC, ZINC2 = (132, 150, 170), (104, 120, 140)
STONE, STONE2 = (240, 228, 204), (222, 206, 178)
WIN = (120, 150, 178)
COBBLE, COBBLE2 = (178, 172, 164), (156, 150, 142)
EIFFEL = (128, 104, 90)
GOLD, GOLD2, GOLDL = (232, 178, 52), (184, 132, 30), (255, 222, 120)
INK, INK2 = (44, 46, 66), (112, 114, 130)
CREAM, WHITE = (255, 250, 238), (255, 255, 255)
SKIN = (246, 206, 172)
BLEU, ROUGE = (0, 85, 164), (220, 40, 52)
FRAME = (238, 232, 220); HUDBG = CREAM; HUDINK = INK; HUDINK2 = INK2
LANECOL = {"girl": (206, 64, 110), "boy": (44, 96, 190)}
PAL10 = [(200, 56, 108), (236, 132, 48), (146, 84, 196), (32, 150, 132), (226, 84, 74),
         (80, 142, 226), (108, 168, 60), (214, 104, 172), (176, 124, 30), (60, 110, 200)]
NAMECOL = {l: {n: PAL10[(i + (0 if l == "girl" else 9)) % 10] for n, i in IDX[l].items()} for l in LANES}
for l in LANES:
    for (a, *_), (b, *_) in zip(REIGNS[l], REIGNS[l][1:]): assert NAMECOL[l][a] != NAMECOL[l][b]
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))
LX = {"girl": 44, "boy": 136}                      # tower centre (art px)
GND = 184                                          # street level (art px)
PX = 4.6                                           # art px per 1 % of babies
TW_ = 13                                           # half-width of a tower

# ================= music plan =================
MINOR = [[57, 60, 64], [57, 62, 65], [56, 59, 64], [57, 60, 64]]     # Am, Dm, E, Am   (close voicings)
MAJOR = [[55, 60, 64], [57, 60, 65], [55, 59, 62], [55, 60, 64]]     # C, F, G, C
ROOT_MIN = [45, 50, 40, 45]; ROOT_MAJ = [48, 41, 43, 48]
T_MAJ = tyr(1960)                                                  # bar start (1960 = 1900 + 20 bars)
def bar_i(t): return int((t - T0 + 1e-6) // BAR)
def chord_at(t):
    if t < T0: return MINOR[0]
    return (MAJOR if t >= T_MAJ - 1e-6 else MINOR)[bar_i(t) % 4]
def root_at(t):
    if t < T0: return ROOT_MIN[0]
    return (ROOT_MAJ if t >= T_MAJ - 1e-6 else ROOT_MIN)[bar_i(t) % 4]
LSH = {l: (math.log(min(SHARE[(l, y)] for y in range(Y0Y, Y1Y + 1))), math.log(max(SHARE[(l, y)] for y in range(Y0Y, Y1Y + 1)))) for l in LANES}
def share_deg(l, y):
    a, b = LSH[l]; return int(round(3 * (math.log(SHARE[(l, y)]) - a) / (b - a)))         # 0..3
MOTIFS = [[0, 1, 2], [2, 1, 0], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [0, 1, 0], [1, 2, 1]]
def pick(chord, lane, name, y, base):
    i = share_deg(lane, y) + MOTIFS[IDX[lane][name] % len(MOTIFS)][(y - Y0Y) % 3]
    return chord[i % 3] + 12 * (i // 3) + base
BANK = ["lead", "harpsi", "mallet", "bell", "epiano", "horn", "organ", "chip", "flute"]
def timbre(lane, name): return BANK[(IDX[lane][name] + (0 if lane == "girl" else 4)) % len(BANK)]
BREAK = (T0 + BAR * ((1955 - Y0Y) // 3), T0 + BAR * ((1955 - Y0Y) // 3 + 1))
def in_break(t): return BREAK[0] - 1e-6 <= t < BREAK[1] - 1e-6

def build_score():
    """every sound of the track: (t, kind, {m, d, v, ch, pan}) — the WAV and the Atelier score both come from here"""
    S = []
    def e(t, k, **kw): S.append((t, k, kw))
    # intro: 2 bars of accordion waltz, crown bell at 0
    e(0.05, "bell", m=81, d=1.6, v=.8); e(0.05, "crash", v=.4)
    for k in range(6):
        b = k * BEAT
        if k % 3 == 0: e(b, "bass", m=ROOT_MIN[0], d=BEAT * .9, v=.7); e(b, "kick", v=.5 if k else .0)
        else: e(b, "acc", ch=MINOR[0], d=BEAT * .5, v=.45 + .1 * (k > 2))
        if k >= 3: e(b + BEAT / 2, "hat", v=.4)
    for j, m in enumerate((64, 68, 71)): e(T0 - BEAT + j * BEAT / 3, "acc1", m=m + 12, d=BEAT / 3, v=.5)
    # the waltz, 1900 -> 2025
    k = 0; b = T0
    while b < T_FIN - 1e-6:
        y = Y0Y + int(round((b - T0) / BEAT)); ch = chord_at(b); pos = k % 3; br = in_break(b)
        if not br:
            if pos == 0:
                rt = root_at(b) + (7 if (bar_i(b) // 4) % 2 and False else 0)
                e(b, "kick", v=.85); e(b, "bass", m=rt, d=BEAT * .9, v=.8)
            else:
                e(b, "acc", ch=ch, d=BEAT * .45, v=.55 if pos == 1 else .45)
                e(b, "brush", v=.35 if pos == 1 else .25)
            e(b + BEAT / 2, "hat", v=.3)
            if y >= 1960 and pos == 2: e(b + BEAT / 2, "brush", v=.15)        # busier after 1960
        else:
            if pos == 0: e(b, "bass", m=root_at(b), d=BAR * .95, v=.55)
        b += BEAT; k += 1
    # data voices: one note per year per lane
    for y, *_ in ROWS:
        t = tyr(y); ch = chord_at(t)
        for lane in LANES:
            nme = NAME[(lane, y)]; n_, s_, e_ = reign_at(lane, y); changed = (s_ == y and y > Y0Y)
            tb = timbre(lane, nme)
            if lane == "girl":
                m = pick(ch, lane, nme, y, 12)
                if nme == "Martine": m = 77                                   # F over E: the phrygian 2nd, one year only
                e(t, tb, m=m, d=BEAT * .8, v=.85 if changed else .7, pan=.25)
            else:
                m = pick(ch, lane, nme, y, 0)
                e(t + BEAT / 2, tb, m=m, d=BEAT * .45, v=.75 if changed else .6, pan=-.25)
            ry = y - s_ + 1
            if ry > 1 and ry % 10 == 1 and not in_break(t):                    # "10 more years on the throne"
                for j in range(3): e(t - BEAT + j * BEAT / 3, "brush", v=.3 + .12 * j)
                e(t, "bell", m=ch[0] + (24 if lane == "girl" else 12), d=.8, v=.35, pan=(.3 if lane == "girl" else -.3))
            if changed:
                e(t, "crash", v=.16); e(t, "bell", m=ch[0] + 24, d=1.2, v=.5)
                for j in range(3): e(t + (BEAT / 2 if lane == "boy" else 0) + j * BEAT / 6, "acc1", m=ch[j] + 12, d=BEAT / 6, v=.45)
    # drop: 2025, then crash + arpeggio over 2 bars, final chord
    e(T_FIN, "crash", v=.6); e(T_FIN, "kick", v=1.0); e(T_FIN, "bell", m=72, d=1.8, v=.8)
    arp = [0, 7, 12, 16, 19, 24]
    for j in range(12):
        t = T_FIN + j * BEAT / 2; ch = chord_at(min(t, T_FIN))
        e(t, "harpsi" if j % 2 else "lead", m=ch[1] + arp[j % 6], d=BEAT / 2, v=.75 * (1 - j / 24), pan=(.3 if j % 2 else -.3))
        if j % 2 == 0: e(t, "acc", ch=[60, 64, 67], d=BEAT * .45, v=.4)
    e(T_FIN, "bass", m=48, d=BAR * 2, v=.7)
    e(T_END, "acc", ch=[60, 64, 67, 72], d=3.4, v=.6); e(T_END, "bass", m=36, d=3.4, v=.7); e(T_END, "bell", m=84, d=2.0, v=.6)
    return sorted(S, key=lambda x: x[0])
SCORE = build_score()
EV = SCORE                                                    # Atelier: the score is the whole track
ATELIER_KIND = {"acc": "accordion", "acc1": "accordion", "brush": "snare", "chip": "arp", "organ": "keys", "flute": "pad"}
ATELIER_SECS = [("intro", 0.0, T0), ("Marie & Jean", T0, tyr(1955)), ("the 60s churn", tyr(1955), tyr(1975)),
                ("70s-90s", tyr(1975), tyr(1997)), ("Léa, Emma, Louise", tyr(1997), T_FIN), ("fin", T_FIN, TOTAL)]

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
def babypal(col): return {"S": SKIN, "K": INK, "H": WHITE, "P": (250, 150, 150), "O": col, "W": WHITE}
CROWNPAL = {"Y": GOLD, "R": ROUGE, "B": BLEU}

def draw_street(d):
    for yy in range(22, GND):                                         # sky gradient
        d.line([0, yy, AW, yy], fill=mixc(SKY, SKY2, (yy - 22) / (GND - 22)))
    for cx, cy in ((30, 46), (150, 38)):                              # clouds
        d.ellipse([cx - 14, cy - 4, cx + 14, cy + 5], fill=WHITE); d.ellipse([cx - 6, cy - 9, cx + 8, cy + 3], fill=WHITE)
    # Eiffel tower (behind the roofs)
    ex, top = 90, 66
    for yy in range(top, GND):
        f = (yy - top) / (GND - top); hw = 1 + 22 * f ** 2.2
        if yy in (top + 40, top + 72): d.line([ex - hw - 2, yy, ex + hw + 2, yy], fill=EIFFEL)
        d.point((int(ex - hw), yy), fill=EIFFEL); d.point((int(ex + hw), yy), fill=EIFFEL)
        if yy % 4 == 0 and hw > 3: d.line([ex - hw, yy, ex + hw, yy + 4], fill=mixc(EIFFEL, SKY, .45))
        if hw < 3: d.line([ex - hw, yy, ex + hw, yy], fill=EIFFEL)
    d.line([ex, top - 8, ex, top], fill=EIFFEL)
    d.arc([ex - 14, GND - 28, ex + 14, GND + 4], 180, 360, fill=EIFFEL)
    # Haussmann buildings
    for x0, x1, h in ((0, 30, 44), (30, 64, 36), (116, 150, 40), (150, 180, 46)):
        yt = GND - h
        d.rectangle([x0, yt, x1, GND], fill=STONE); d.line([x0, yt, x0, GND], fill=STONE2)
        d.polygon([(x0 - 1, yt), (x1 + 1, yt), (x1 - 4, yt - 8), (x0 + 4, yt - 8)], fill=ZINC)
        d.line([x0 + 4, yt - 8, x1 - 4, yt - 8], fill=ZINC2)
        for wx in range(x0 + 4, x1 - 3, 7):
            d.rectangle([wx, yt - 6, wx + 2, yt - 3], fill=WIN)                     # dormers
            for wy in range(yt + 5, GND - 8, 10):
                d.rectangle([wx, wy, wx + 3, wy + 5], fill=WIN); d.line([wx - 1, wy + 6, wx + 4, wy + 6], fill=INK2)
        d.rectangle([x0 + 8, yt - 13, x0 + 11, yt - 7], fill=STONE2)               # chimney
    d.rectangle([0, GND, AW, 252], fill=COBBLE)                       # cobbles
    for yy in range(GND + 3, 252, 5):
        off = 0 if (yy // 5) % 2 else 3
        for xx in range(off, AW, 6): d.line([xx, yy, xx + 3, yy], fill=COBBLE2)

def share_now(lane, T):
    """tower height in %: eases from last year's share to this year's share in 0.25 s after each beat"""
    yf = year_f(T); yi = int(yf + 1e-6)
    cur = SHARE[(lane, yi)]
    if T < T0 or yi == Y0Y: return cur
    prev = SHARE[(lane, yi - 1)]; a = (T - tyr(yi)) / .25
    return prev + (cur - prev) * ease(max(0, min(1, a)))

def coronation_age(lane, T):
    if T < T0: return None
    yi = int(year_f(T) + 1e-6); n, s, e = reign_at(lane, yi)
    if s == Y0Y: return None
    return T - tyr(s)

def draw_scene(img, T):
    d = ImageDraw.Draw(img); draw_street(d)
    for p in (5, 10, 15, 20):                                         # ruler lines (1 % = 1 block)
        yy = GND - p * PX
        for xx in range(0, AW, 4): d.point((xx, int(yy)), fill=mixc(INK2, SKY, .35))
    yi = int(year_f(T) + 1e-6)
    for l in LANES:
        cx = LX[l]; n, s, e = reign_at(l, yi); col = NAMECOL[l][n]
        h = share_now(l, T) * PX
        d.rectangle([cx - TW_ - 2, GND - 3, cx + TW_ + 2, GND + 2], fill=STONE2)       # plinth
        top = GND - 3 - h
        d.rectangle([cx - TW_, top, cx + TW_, GND - 3], fill=col)
        d.line([cx - TW_, top, cx - TW_, GND - 3], fill=mixc(col, WHITE, .35))
        d.line([cx + TW_, top, cx + TW_, GND - 3], fill=mixc(col, INK, .3))
        kk = 1
        while GND - 3 - kk * PX > top + .5:                                            # 1 block = 1 %
            yy = int(GND - 3 - kk * PX); d.line([cx - TW_ + 1, yy, cx + TW_ - 1, yy], fill=mixc(col, WHITE, .45)); kk += 1
        # the beep: the top block flashes on every year
        if T >= T0 - 1e-6:
            a = T - tyr(yi) - (BEAT / 2 if l == "boy" else 0)
            if 0 <= a < .22:
                d.rectangle([cx - TW_, top, cx + TW_, min(GND - 3, top + max(2, PX))], fill=mixc(col, WHITE, .75 * (1 - a / .22)))
        # baby + crown on top
        age = coronation_age(l, T)
        bounce = 0
        if age is not None and age < .6: bounce = -int(4 * math.sin(math.pi * min(1, age / .3)))
        by = top - 24 + bounce
        put_sprite(d, cx - 9, by, BABY, babypal(col), 2)
        cy = by - 9
        if age is not None and age < .35: cy -= int(40 * (1 - ease(age / .35)))
        put_sprite(d, cx - 9, cy, CROWN, CROWNPAL, 2)
        if age is not None and age < 1.2:                                              # sparkles
            rnd = random.Random(hash((l, s)) % 9973)
            for k in range(14):
                ang = rnd.uniform(0, 2 * math.pi); r = 6 + age * rnd.uniform(18, 40)
                if rnd.random() < age / 1.2: continue
                x = cx + r * math.cos(ang); y = by + 10 + r * math.sin(ang) * .8
                d.rectangle([x, y, x + 1, y + 1], fill=GOLDL if k % 2 else WHITE)
    return img

def one_in(p): return int(round(100 / p))

def lanes_text(c, T):
    W = c.t; yi = int(year_f(T) + 1e-6)
    for p in (5, 10, 15, 20):
        yy = (GND - p * PX) * 2
        W.rectangle([166, yy - 17, 194, yy - 2], fill=HUDBG); text(W, 180, yy - 18, f"{p}%", fill=INK2, align="c")
    for l in LANES:
        tx = LX[l] * 2; n, s, e = reign_at(l, yi); col = NAMECOL[l][n]
        sh = SHARE[(l, yi)]
        W.rectangle([tx - 80, 378, tx + 80, 470], fill=HUDBG); W.rectangle([tx - 80, 378, tx + 80, 380], fill=col)
        text(W, tx, 381, "#1 GIRL NAME" if l == "girl" else "#1 BOY NAME", fill=LANECOL[l], align="c")
        text(W, tx, 398, n.upper(), size=40, fill=col, align="c")
        text(W, tx, 434, f"{sh:.1f}% OF BABY {'GIRLS' if l == 'girl' else 'BOYS'}", fill=HUDINK, align="c")
        text(W, tx, 451, f"= 1 IN {one_in(sh)}", fill=HUDINK2, align="c")
        age = coronation_age(l, T)
        if age is not None and age < 1.4 and T < T_DROP + 1e-6:
            W.rectangle([tx - 36, 357, tx + 36, 376], fill=col); text(W, tx, 357, "NEW #1!", fill=WHITE, align="c")

def graph(c, T):
    W = c.t; x0, x1 = 24, 336; yf = year_f(T)
    W.rectangle([16, 508, 344, 636], fill=HUDBG); W.rectangle([16, 508, 344, 509], fill=HUDINK)
    text(W, 180, 512, "EVERY BEEP = ONE YEAR'S #1 NAME", fill=HUDINK, align="c")
    def X(y): return x0 + (x1 - x0) * (y - Y0Y) / (Y1Y + 1 - Y0Y)
    show = Y1Y if T >= T_DROP else (int(yf + 1e-6) if T >= T0 else Y0Y - 1)
    for l, yy in (("girl", 540), ("boy", 576)):
        if show < Y0Y: text(W, x0, yy - 1, "GIRLS" if l == "girl" else "BOYS", fill=LANECOL[l])
        for n, s, e in REIGNS[l]:
            if s > show: break
            e2 = min(e, show); col = NAMECOL[l][n]
            W.rectangle([X(s), yy, X(e2 + 1) - 1, yy + 22], fill=col)
            if X(e2 + 1) - X(s) >= len(n) * 8 + 6: text(W, X(s) + 3, yy + 1, n.upper(), fill=WHITE)
    text(W, x0, 604, "1900", fill=HUDINK2); text(W, X(1960), 604, "1960", fill=HUDINK2, align="c"); text(W, x1, 604, "2025", fill=HUDINK2, align="r")
    if T0 <= T:
        x = X(min(yf, Y1Y) + 1); W.rectangle([x, 534, x + 1, 602], fill=HUDINK)

def hud(c, T):
    W = c.t; yf = year_f(T)
    W.rectangle([16, 14, 344, 40], fill=HUDBG); W.rectangle([16, 40, 344, 41], fill=HUDINK)
    W.rectangle([24, 21, 29, 33], fill=BLEU); W.rectangle([30, 21, 35, 33], fill=WHITE); W.rectangle([36, 21, 41, 33], fill=ROUGE)
    text(W, 48, 17, "FRANCE · #1 BABY NAMES", fill=HUDINK2)
    text(W, 336, 17, f"YEAR {int(yf + 1e-6)}", fill=HUDINK, align="r")

def banner_box(W, yb, tt, sub, big, a, col):
    w = (16 if big else 8) * len(tt) + 30; w = min(328, max(w, 8 * len(sub) + 30))
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=HUDBG)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt, size=40, fill=HUDINK, align="c")
        if sub and a > 0.2: text(W, 180, yb + 40, sub, fill=col, align="c")
    else:
        text(W, 180, yb + 3, tt, fill=HUDINK, align="c")
        if sub and a > 0.2: text(W, 180, yb + 21, sub, fill=col, align="c")

BY = 52
G, B_ = LANECOL["girl"], LANECOL["boy"]
BANNERS = [   # t0, t1, title, sub, big, colour
    (tyr(1900), tyr(1900) + 2.4, "1900: MARIE & JEAN", "1 IN 5 BABY GIRLS IS A MARIE", True, G),
    (tyr(1918), tyr(1918) + 2.0, "STILL MARIE. STILL JEAN.", "BUT MARIE IS SHRINKING", False, GOLD2),
    (tyr(1943), tyr(1943) + 2.2, "JEAN PEAKS", "14% OF BABY BOYS (1943)", True, B_),
    (tyr(1955), tyr(1955) + 1.2, "MARTINE!", "ONE YEAR ONLY, THEN MARIE AGAIN", True, G),
    (tyr(1958), tyr(1958) + 1.3, "JEAN FALLS", "AFTER 58 YEARS IN A ROW", True, B_),
    (tyr(1958) + 1.3, tyr(1962) + .4, "3 NEW QUEENS IN 3 YEARS", "BRIGITTE · CATHERINE · SYLVIE", False, G),
    (tyr(1989), tyr(1989) + 2.2, "KEVIN!", "#1 FOR 6 YEARS (1989-1994)", True, B_),
    (tyr(1997), tyr(1997) + 2.0, "LÉA: 8 YEARS ON TOP", "1997-2004", False, G),
    (tyr(2014), tyr(2014) + 2.0, "THE CROWN IS TINY NOW", "1.3% OF GIRLS = 1 IN 79", False, GOLD2),
    (T_DROP, T_FIN + BAR * .8, "LOUISE & GABRIEL", "2025 · 1.1% OF GIRLS · 1.5% OF BOYS", True, GOLD2),
    (T_FIN + BAR * .8, T_END, "THE #1 SHRANK 19×", "20.6% (MARIE, 1900) -> 1.1% (2025)", True, G),
]
assert one_in(SHARE[("girl", 2014)]) == 79 and SHARE[("girl", 2014)] == 1.27
assert round(SHARE[("girl", 1900)] / SHARE[("girl", 2025)]) == 19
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
    W.rectangle([6, 52, 354, 152], fill=HUDBG); W.rectangle([6, 52, 354, 54], fill=BLEU)
    text(W, 180, 58, "FRANCE'S #1 BABY NAME", size=40, fill=HUDINK, align="c")
    text(W, 180, 92, "EVERY YEAR SINCE 1900", size=40, fill=ROUGE, align="c")
    if T > .6: text(W, 180, 130, "1 BEEP = 1 YEAR · HEIGHT = SHARE OF BABIES", fill=LANECOL["boy"], align="c")
    return c

def sc_years(name):
    def f(t):
        T = START[name] + t; c = frame(T); hud(c, T); banner(c, T); return c
    return f

def sc_outro(t):
    T = T_END + t; c = frame(T_END); W = c.t
    W.rectangle([16, 14, 344, 300], fill=HUDBG); W.rectangle([16, 14, 344, 16], fill=BLEU)
    text(W, 180, 22, "126 YEARS OF #1 NAMES IN FRANCE", fill=HUDINK2, align="c")
    if t > .2: text(W, 180, 42, "MARIE & JEAN:", size=40, fill=G, align="c"); text(W, 180, 76, "58 YEARS AT #1 EACH", size=40, fill=B_, align="c")
    if t > .9:
        text(W, 180, 122, "WAS YOUR NAME", size=40, fill=HUDINK, align="c")
        text(W, 180, 156, "EVER #1?", size=40, fill=HUDINK, align="c")
    if t > 1.6:
        text(W, 180, 206, "DATA: INSEE FICHIER DES PRÉNOMS 2025,", fill=HUDINK2, align="c")
        text(W, 180, 224, "CROSS-CHECKED WITH THINKR 'PRENOMS'", fill=HUDINK2, align="c")
        text(W, 180, 242, "+ INSEE YEARLY REPORTS. SHARE = % OF", fill=HUDINK2, align="c")
        text(W, 180, 260, "NAMES RECORDED THAT YEAR (BY SEX).", fill=HUDINK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for n in NAMES[1:-1]: SCENEFN[n] = sc_years(n)

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [tyr(y) for y in (1955, 1958, 1989)] + [T_FIN]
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

# ================= audio (synthesised from SCORE) =================
SR = 44100
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def render_audio(path, t_from=0.0, t_to=None):
    from scipy.io import wavfile
    from scipy.signal import butter, lfilter
    def lowpass(x, fc, o=2):
        b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
    def highpass(x, fc, o=2):
        b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
    def env(n, a, d):
        t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    def gate(n, a, r):
        t = np.arange(n) / SR; T = n / SR; return np.minimum(1, t / max(a, 1e-4)) * np.clip((T - t) / max(r, 1e-4), 0, 1)
    def noise(dur, fc, dec, seed, hp=None):
        n = int(dur * SR); s = lowpass(np.random.RandomState(seed).randn(n), fc)
        if hp: s = highpass(s, hp)
        return s * np.exp(-np.arange(n) / SR * dec)
    def tt_(dur): return np.arange(int(dur * SR)) / SR
    def kick(g):
        tt = tt_(.3); return g * np.sin(2 * np.pi * np.cumsum(85 * np.exp(-tt * 16) + 45) / SR) * np.exp(-tt * 12)
    def sq(f, dur, duty=.5): tt = tt_(dur); return np.where((f * tt) % 1 < duty, 1.0, -1.0)
    def saw(f, dur): tt = tt_(dur); return 2 * ((f * tt) % 1) - 1
    def tri(f, dur): tt = tt_(dur); return 2 * np.abs(2 * ((f * tt) % 1) - 1) - 1
    def sine(f, dur): return np.sin(2 * np.pi * f * tt_(dur))
    def accordion(f, dur):
        tt = tt_(dur); trem = 1 + .18 * np.sin(2 * np.pi * 6.2 * tt)
        x = (saw(f * .996, dur) + saw(f * 1.004, dur) + .5 * sq(f * 2, dur, .3)) * trem
        return lowpass(x, 2600) * gate(len(tt), .015, .05) * .35
    def voice(kind, f, dur):
        n = int(dur * SR); tt = tt_(dur)
        if kind == "lead": return lowpass(sq(f, dur, .25), 4200) * env(n, .004, min(.25, dur * .6)) * .6
        if kind == "chip": return lowpass(sq(f, dur, .125), 5000) * env(n, .003, min(.2, dur * .5)) * .55
        if kind == "harpsi":
            x = saw(f, dur) * np.exp(-tt * 7) + .4 * sq(f * 2, dur, .5) * np.exp(-tt * 12)
            return highpass(lowpass(x, 5200), 200) * gate(n, .001, .02) * .5
        if kind == "mallet":
            return (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * f * 3.99 * tt) * np.exp(-tt * 18)) * env(n, .002, .22) * .85
        if kind == "bell":
            return (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 4) + .3 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 8)) * env(n, .002, .5) * .6
        if kind == "epiano":
            return (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2 * tt) * np.exp(-tt * 6) + .15 * np.sin(2 * np.pi * f * 7 * tt) * np.exp(-tt * 30)) * env(n, .003, .45) * .75
        if kind == "horn":
            return lowpass(saw(f, dur), 900 + 1400 * np.exp(-0)) * gate(n, .03, .06) * .5
        if kind == "organ":
            return (np.sin(2 * np.pi * f * tt) + .6 * np.sin(2 * np.pi * f * 2 * tt) + .4 * np.sin(2 * np.pi * f * 3 * tt)) * gate(n, .006, .04) * .4
        if kind == "flute":
            vib = 1 + .006 * np.sin(2 * np.pi * 5 * tt)
            x = np.sin(2 * np.pi * np.cumsum(f * vib) / SR) + .08 * lowpass(np.random.RandomState(int(f)).randn(n), 3000)
            return x * gate(n, .04, .06) * .7
        raise ValueError(kind)
    t_to = TOTAL if t_to is None else t_to
    L = np.zeros((int((t_to - t_from + 3) * SR), 2))
    def put(t, sig, g=1.0, pan=0.0):
        i = int((t - t_from) * SR)
        if i < 0: sig = sig[-i:]; i = 0
        j = min(len(L), i + len(sig))
        if 0 <= i < len(L) and j > i:
            L[i:j, 0] += g * np.sqrt(.5 * (1 - pan)) * sig[:j - i]
            L[i:j, 1] += g * np.sqrt(.5 * (1 + pan)) * sig[:j - i]
    for q, (t, k, kw) in enumerate(SCORE):
        if t < t_from - 4 or t > t_to: continue
        v = kw.get("v", .5); pan = kw.get("pan", 0.0); d = kw.get("d", BEAT / 2)
        if k == "kick": put(t, kick(.32 * v))
        elif k == "brush": put(t, noise(.14, 7000, 22, 31 + q % 97, 1200), .09 * v)
        elif k == "hat": put(t, noise(.03, 10000, 160, 300 + q % 97, 7000), .05 * v)
        elif k == "crash": put(t, noise(1.4, 8000, 2.6, 77 + q % 13, 3000), .10 * v)
        elif k == "bass":
            n = int(d * SR); x = lowpass(tri(mtof(kw["m"]), d) + .25 * sq(mtof(kw["m"]), d, .5), 900) * env(n, .004, min(.5, d * .6))
            put(t, .16 * v * x)
        elif k == "acc":
            x = sum(accordion(mtof(m), d) for m in kw["ch"]); put(t, .07 * v * x, pan=.12)
        elif k == "acc1": put(t, .11 * v * accordion(mtof(kw["m"]), d), pan=.2)
        else: put(t, .13 * v * voice(k, mtof(kw["m"]), max(d, .12)), pan=pan)
    def reverb(x, mix=.16, size=.7):
        out = x.copy()
        for dl, g in [(.083, .5), (.127, .42), (.191, .35), (.263, .28), (.347, .22), (.461, .16), (.613, .11), (.83, .07)]:
            nn = int(dl * size * SR); out[nn:] += g * .6 * x[:-nn]
        return (1 - mix) * x + mix * np.stack([lowpass(out[:, q], 5000) for q in (0, 1)], 1)
    L = reverb(L)
    L = L[:int((t_to - t_from) * SR)]
    if t_to >= TOTAL - 1e-6:
        tt = np.arange(len(L)) / SR + t_from; L *= np.clip((TOTAL - tt) / 1.2, 0, 1)[:, None]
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
        a = [float(x) for x in sys.argv[3:5]]
        render_audio(out, *a); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print(round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES}, "drop", round(T_DROP, 2), "break", BREAK, "major", round(T_MAJ, 2))
        for l in LANES: print(l, [(n, s, e, round(tyr(s), 2), timbre(l, n)) for n, s, e in REIGNS[l]])
        from collections import Counter; print(Counter(k for _, k, _ in SCORE))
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
