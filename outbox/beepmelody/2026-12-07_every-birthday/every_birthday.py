"""BEEPMELODY — every birthday of the year, as music. Christmas is almost silent  (every-birthday)
Redac 2026-12-06-1649 point p9, chosen by Guillaume, AUTONOMOUS mode.
Data: every_birthday.csv = average US births per calendar day (366 days), SSA 2000-2014 (FiveThirtyEight extract),
cross-checked day by day with CDC NCHS 1994-2003 (same extract repo). Holidays agree in both (Dec 25 -43 % / -37 %,
Jan 1 -32 % / -26 %, Dec 24 -29 % / -25 %, Jul 4 -22 % / -17 %); the peak is mid-September in both (Sep 12 #1 SSA, #3 CDC).
Screen values = SSA 2000-2014 averages, rounded.

Scene (DA claire, like « The Race to the Sky »): one endless birthday cake scrolls past; one candle per day of the year,
candle height = average births that day. Each candle lights on its 16th note (= one beep). Holidays (< -11.5 %) are holes:
the note is a rest, the candle stays unlit and puffs smoke. Christmas: the lights go down and the drums stop.
HUD = date + births; small graph of the 366 days at the bottom; banners on the holidays and the Sept 12 record.

Music (rule 23/11): loop D - Bm - G - A, 112 BPM, one bar = 16 days, one month = 2 bars (rests fill the month end).
Day -> marimba 16th; degree in the chord = 8-step motif + level of the day (low/avg/high); quiet days play softer.
Monthly average drives the groove (Jan/Apr sparse ... Aug/Sep full). Holes = rests. Sept 12 = drop (crash + bell arpeggio).
Dec 21-28: drums and bass cut (the break), kick returns on Dec 29, final D chord.

    python3 every_birthday.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
"""
import sys, os, math, random, subprocess, csv
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE); sys.path.insert(0, HERE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx

FXK = float(os.environ.get("PI_FX", "0.5"))

# ================= data =================
ROWS = list(csv.DictReader(open(os.path.join(HERE, "every_birthday.csv"))))
DAYS = [(int(r["month"]), int(r["day"]), int(r["value"]), float(r["pct_vs_avg"])) for r in ROWS]
assert len(DAYS) == 366
AVG = 11348                                   # mean of the 366 SSA day averages
VAL = {(m, d): v for m, d, v, p in DAYS}
PCT = {(m, d): p for m, d, v, p in DAYS}
assert VAL[(12, 25)] == 6438 and VAL[(9, 12)] == 12735 and VAL[(1, 1)] == 7735 and VAL[(7, 4)] == 8815
assert min(VAL, key=VAL.get) == (12, 25) and max(VAL, key=VAL.get) == (9, 12)
HOLE = {k for k, p in PCT.items() if p < -11.5}
assert HOLE == {(12, 25), (1, 1), (12, 24), (7, 4), (1, 2), (12, 26), (11, 23), (11, 25), (11, 27), (11, 24)}
REC = (9, 12)
MONTHS = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]
MON3 = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
MPCT = {}
for m in range(1, 13):
    vs = [v for (mm, d, v, p) in DAYS if mm == m]; MPCT[m] = 100 * (sum(vs) / len(vs) / AVG - 1)

# ================= clock =================
BPM = 112; BEAT = 60 / BPM; BAR = 4 * BEAT; S16 = BEAT / 4
T0 = 2 * BAR                                   # Jan 1 on the downbeat of bar 3
def tday(m, d): return T0 + (m - 1) * 2 * BAR + (d - 1) * S16
T_REC = tday(*REC)
T_XMAS = tday(12, 25)
T_END = T0 + 24 * BAR
OUTRO = 2 * BAR + 5.0
TOTAL = T_END + OUTRO
TIMES = [tday(m, d) for m, d, v, p in DAYS]
def day_at(T):
    """index of the last day whose beat has sounded (-1 before Jan 1)"""
    i = -1
    for k, t in enumerate(TIMES):
        if t <= T + 1e-6: i = k
        else: break
    return i
CUTS = [0, T0, tday(4, 1), tday(7, 1), tday(10, 1), T_END, TOTAL]
NAMES = ["intro", "q1", "q2", "q3", "q4", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}

# ================= palette (light, warm) =================
WALL0, WALL1 = (255, 236, 214), (255, 246, 232)
STRIPE = (250, 226, 204)
CAKE, CAKE2, CREAMC, PLATE, TABLE = (232, 170, 120), (206, 140, 98), (255, 250, 244), (226, 230, 240), (196, 150, 120)
INK, INK2 = (52, 44, 60), (120, 110, 126)
CREAM, WHITE = (255, 250, 238), (255, 255, 255)
HUDBG = CREAM
ACC = (214, 72, 92)            # quiet days / holes
GOOD = (40, 150, 110)
GOLD = (222, 160, 30)
BLUE = (70, 110, 200)
FLAME, FLAME2 = (255, 206, 70), (255, 140, 50)
MCOL = [(110, 170, 240), (240, 120, 160), (120, 200, 150), (250, 190, 90), (170, 140, 230), (90, 200, 210),
        (240, 110, 100), (250, 170, 70), (230, 150, 60), (200, 120, 70), (170, 120, 90), (80, 160, 110)]
FRAME = WALL1
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))

# ================= layout (art px; text layer = x2) =================
PANEL_Y1 = 66
CAKE_Y = 204                   # top of the cake = foot of the candles
HIT_X = 118
SPEED = 6.0 / S16              # one 16th = 6 art px
def cheight(v): return 3 + int(round(88 * max(0.0, min(1.0, (v - 6000) / 7000))))

# ================= scene =================
def xmas_dim(T):
    """lights down for Christmas: 0 -> 1 -> 0"""
    a, b, c = tday(12, 23), tday(12, 25) + S16, tday(12, 27)
    if T < a or T > c + .4: return 0.0
    if T < b: return .55 * ease((T - a) / (b - a))
    return .55 * (1 - ease((T - c) / .4)) if T > c else .55

def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    for y in range(PANEL_Y1, CAKE_Y, 2):
        d.rectangle([0, y, AW, y + 1], fill=mixc(WALL0, WALL1, (y - PANEL_Y1) / (CAKE_Y - PANEL_Y1)))
    for x in range(-20, AW + 20, 24):                         # wallpaper stripes, slow parallax
        xx = x - (T * 6) % 24
        d.rectangle([xx, PANEL_Y1, xx + 5, CAKE_Y], fill=STRIPE)
    # bunting garland (waves with the beat)
    ph = (T / BEAT) % 1
    for k in range(-1, 10):
        x0 = k * 22 - (T * 10) % 22
        yy = 80 + int(3 * math.sin(k * 1.3 + T * 1.5))
        col = MCOL[(k + int(T * 10 // 22)) % 12]
        sag = 2 if ph < .2 else 0
        d.polygon([(x0, yy), (x0 + 14, yy), (x0 + 7, yy + 11 + sag)], fill=col)
    d.line([(0, 80), (AW, 80)], fill=INK2)
    # table + plate
    d.rectangle([0, CAKE_Y + 34, AW, AH], fill=TABLE)
    d.rectangle([0, CAKE_Y + 30, AW, CAKE_Y + 35], fill=PLATE)
    # cake (one long scrolling cake)
    d.rectangle([0, CAKE_Y, AW, CAKE_Y + 30], fill=CAKE)
    d.rectangle([0, CAKE_Y + 14, AW, CAKE_Y + 17], fill=CREAMC)
    d.rectangle([0, CAKE_Y + 24, AW, CAKE_Y + 30], fill=CAKE2)
    d.rectangle([0, CAKE_Y, AW, CAKE_Y + 3], fill=CREAMC)
    off = (T * SPEED) % 10
    for k in range(-1, 20):                                   # frosting drips scroll with the candles
        x = k * 10 - off
        d.rectangle([x, CAKE_Y + 3, x + 3, CAKE_Y + 6 + (k * 7) % 4], fill=CREAMC)
    # candles
    if T >= T0 - 3:
        lo = HIT_X - 4; hi = AW + 8
        for i, (m, dd, v, p) in enumerate(DAYS):
            x = HIT_X + (TIMES[i] - T) * SPEED
            if x < -6 or x > hi: continue
            x = int(round(x)); h = cheight(v); top = CAKE_Y - h
            col = MCOL[m - 1]
            d.rectangle([x, top, x + 2, CAKE_Y - 1], fill=col)
            for yy in range(top + 2, CAKE_Y - 1, 5): d.rectangle([x, yy, x + 2, yy + 1], fill=mixc(col, WHITE, .5))
            d.rectangle([x + 1, top - 2, x + 1, top - 1], fill=INK)                 # wick
            a = T - TIMES[i]
            if dd == 1:                                                              # month flag
                d.rectangle([x - 1, CAKE_Y + 18, x + 15, CAKE_Y + 23], fill=WHITE)
            if a >= 0:
                if (m, dd) in HOLE:
                    if a < 1.2:                                                      # smoke puff, no flame
                        for s in range(3):
                            yy = top - 4 - int(a * 14) - s * 4; xx = x + int(2 * math.sin(a * 6 + s))
                            g = mixc((170, 166, 176), WALL1, a / 1.2)
                            d.rectangle([xx, yy, xx + 1 + (s % 2), yy + 1], fill=g)
                else:
                    fl = 3 + (1 if (int(T * 12) + i) % 3 == 0 else 0)
                    if a < .25:                                                      # ignition glow
                        r = int(7 - 20 * a)
                        d.ellipse([x + 1 - r, top - 3 - r, x + 1 + r, top - 3 + r], fill=mixc(FLAME, WALL1, .55))
                        fl += 2
                    d.rectangle([x, top - 2 - fl, x + 2, top - 2], fill=FLAME2)
                    d.rectangle([x + 1, top - 2 - fl, x + 1, top - 3], fill=FLAME)
                    if (m, dd) == REC and a < 1.5:                                   # record sparkles
                        for s in range(8):
                            ang = s * math.pi / 4 + a; rr = 6 + a * 30
                            sx, sy = x + 1 + rr * math.cos(ang), top - 6 + rr * math.sin(ang)
                            d.rectangle([sx, sy, sx + 1, sy + 1], fill=GOLD)
    # hit marker (a small arrow under the plate)
    d.polygon([(HIT_X - 2, CAKE_Y + 44), (HIT_X + 4, CAKE_Y + 44), (HIT_X + 1, CAKE_Y + 40)], fill=INK2)
    dim = xmas_dim(T)
    if dim > 0:
        a = np.array(img).astype(np.float32); a = a * (1 - dim) + np.array((30, 30, 60)) * dim
        img = Image.fromarray(a.astype(np.uint8))
    return img

def flags(c, T):
    """month name on the flag stuck in the cake (text layer)"""
    if T < T0 - 3: return
    for mi in range(12):
        t = tday(mi + 1, 1); x = HIT_X + (t - T) * SPEED
        if -16 < x < AW:
            text(c.t, 2 * x + 1, 2 * (CAKE_Y + 18) - 6, MON3[mi], fill=INK)

def fmt(n): return f"{n:,}"

def hud(c, T):
    W = c.t
    W.rectangle([0, 0, TW, 2 * PANEL_Y1], fill=HUDBG)
    i = day_at(T)
    if i < 0:
        text(W, 180, 14, "US BIRTHS PER DAY", size=40, fill=INK, align="c")
        text(W, 180, 60, "AVERAGE OF 2000-2014", fill=INK2, align="c")
        text(W, 180, 84, "366 DAYS = 366 BEEPS", fill=INK2, align="c")
        return
    m, dd, v, p = DAYS[i]
    W.rectangle([0, 2 * PANEL_Y1 - 4, TW, 2 * PANEL_Y1], fill=MCOL[m - 1])
    text(W, 180, 8, f"{MONTHS[m - 1]} {dd}", size=40, fill=INK, align="c")
    col = ACC if p < -5 else (GOLD if (m, dd) == REC else (GOOD if p > 5 else INK))
    text(W, 180, 48, f"{fmt(v)} BABIES", size=40, fill=col, align="c")
    sgn = "+" if p >= 0 else "-"
    text(W, 180, 94, f"{sgn}{abs(p):.0f}% VS AN AVERAGE DAY", fill=INK2, align="c")

GX0, GX1, GY0, GY1 = 40, 340, 540, 604
def gy(v): return GY1 - (v - 6000) / 7000 * (GY1 - GY0)
def gx(i): return GX0 + i * (GX1 - GX0) / 365
def graph(c, T):
    W = c.t
    W.rectangle([8, GY0 - 42, TW - 8, GY1 + 30], fill=(255, 250, 240, 230))
    text(W, 16, GY0 - 40, "BIRTHS/DAY", fill=INK2)
    text(W, TW - 16, GY0 - 40, "SSA 2000-2014 AVG", fill=INK2, align="r")
    for v in (7000, 10000, 13000):
        text(W, GX0 - 4, gy(v) - 10, f"{v // 1000}K", fill=INK2, align="r")
    ya = gy(AVG)
    for x in range(GX0, GX1, 6): W.rectangle([x, ya, x + 2, ya], fill=INK2)
    for mi in range(12):
        x = gx(sum(1 for (m, d, v, p) in DAYS if m < mi + 1))
        W.rectangle([x, GY1 + 2, x, GY1 + 5], fill=INK2)
        text(W, x + 1, GY1 + 6, MON3[mi][0], fill=INK2)
    i = day_at(T)
    for k in range(366):
        x = gx(k); y = gy(DAYS[k][2])
        if k <= i:
            m = DAYS[k][0]; col = ACC if (DAYS[k][0], DAYS[k][1]) in HOLE else MCOL[m - 1]
            W.rectangle([x, y, x + 1, GY1], fill=col + (255,))
        else:
            W.rectangle([x, y, x, y + 1], fill=(210, 200, 205, 255))
    if i >= 0:
        x = gx(i); y = gy(DAYS[i][2]); W.rectangle([x - 2, y - 2, x + 3, y + 3], fill=INK)
    for (m, d), lab in [((1, 1), "JAN 1"), ((7, 4), "JUL 4"), ((9, 12), "SEP 12"), ((12, 25), "DEC 25")]:
        k = [j for j, r in enumerate(DAYS) if (r[0], r[1]) == (m, d)][0]
        if k <= i:
            x = gx(k); y = gy(DAYS[k][2])
            if (m, d) == REC: text(W, x, y - 20, lab, fill=GOLD, align="c")
            elif x > 280: text(W, x - 4, y - 6, lab, fill=ACC, align="r")
            else: text(W, x + 4, y - 6, lab, fill=ACC)

# ================= banners =================
def banner_box(W, yb, tt, sub, big, a, col):
    s = ease(a / .12)
    w = 330 if big else 300
    x0 = 180 - w / 2 * s; x1 = 180 + w / 2 * s
    h = 70 if big else 56
    W.rectangle([x0, yb, x1, yb + h], fill=CREAM); W.rectangle([x0, yb, x1, yb + 3], fill=col)
    if s > .9:
        text(W, 180, yb + 6, tt, size=40 if big else 20, fill=col, align="c")
        text(W, 180, yb + (46 if big else 30), sub, fill=INK, align="c")

BY = 2 * PANEL_Y1 + 34
BANNERS = [   # t0, t1, title, sub, big, colour
    (tday(1, 1), tday(1, 1) + 1.6, "JAN 1: -32%", "NEW YEAR'S DAY · 7,735 BABIES", False, ACC),
    (tday(4, 1), tday(4, 1) + 1.3, "APR 1: -9%", "APRIL FOOLS' DAY", False, ACC),
    (tday(7, 4), tday(7, 4) + 1.6, "JUL 4: -22%", "INDEPENDENCE DAY · 8,815 BABIES", False, ACC),
    (T_REC, T_REC + 2.6, "SEPT 12", "THE BUSIEST BIRTHDAY · 12,735", True, GOLD),
    (tday(10, 31), tday(10, 31) + 1.3, "OCT 31: -10%", "HALLOWEEN", False, ACC),
    (tday(11, 23), tday(11, 23) + 1.6, "THANKSGIVING WEEK", "UP TO -13% (NOV 23-27)", False, ACC),
    (tday(12, 19), tday(12, 19) + .8, "DEC 19: +10%", "ONE OF THE BUSIEST DAYS", False, GOOD),
    (tday(12, 24), tday(12, 25) + 2.2, "DEC 25: -43%", "QUIETEST BIRTHDAY · DEC 24: -29%", True, ACC),
]
assert round(PCT[(4, 1)]) == -9 and round(PCT[(10, 31)]) == -10 and round(PCT[(12, 19)]) == 10 and round(PCT[(12, 24)]) == -29
assert round(PCT[(1, 1)]) == -32 and round(PCT[(7, 4)]) == -22 and round(PCT[(12, 25)]) == -43 and VAL[(12, 24)] == 8034
assert round(min(PCT[(11, d)] for d in range(23, 28))) == -13
def banner(c, T):
    cur = None
    for b in BANNERS:
        if b[0] <= T < b[1]: cur = b
    if cur:
        t0, tt, sub, big, col = cur[0], cur[2], cur[3], cur[4], cur[5]
        banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); flags(c, T); graph(c, T); hud(c, T)
    return c

def sc_intro(t):
    T = t; c = frame(T); W = c.t
    W.rectangle([16, 160, 344, 300], fill=HUDBG); W.rectangle([16, 160, 344, 163], fill=ACC)
    text(W, 180, 170, "CHRISTMAS IS", size=40, fill=INK, align="c")
    text(W, 180, 206, "ALMOST SILENT", size=40, fill=ACC, align="c")
    if t > .6:
        text(W, 180, 252, "EVERY BEEP = ONE BIRTHDAY", fill=INK, align="c")
        text(W, 180, 274, "CANDLE = BABIES BORN THAT DAY", fill=INK2, align="c")
    return c

def sc_year(name):
    def f(t):
        T = START[name] + t; c = frame(T); banner(c, T); return c
    return f

def sc_outro(t):
    T = T_END + t; c = frame(T_END - 1e-3); W = c.t
    W.rectangle([16, 150, 344, 470], fill=HUDBG); W.rectangle([16, 150, 344, 153], fill=GOLD)
    text(W, 180, 160, "MOST BIRTHDAYS", fill=INK2, align="c")
    if t > .1:
        text(W, 180, 180, "MID-SEPTEMBER", size=40, fill=GOLD, align="c")
        text(W, 180, 216, "SEPT 12: 12,735 BABIES A DAY", fill=INK, align="c")
    if t > .9:
        text(W, 180, 248, "FEWEST", fill=INK2, align="c")
        text(W, 180, 268, "CHRISTMAS DAY", size=40, fill=ACC, align="c")
        text(W, 180, 304, "DEC 25: 6,438 · ABOUT HALF", fill=INK, align="c")
    if t > 1.8:
        text(W, 180, 340, "WHEN IS YOURS?", size=40, fill=INK, align="c")
    if t > 2.4:
        text(W, 180, 394, "DATA: SSA 2000-2014 DAILY AVERAGES,", fill=INK2, align="c")
        text(W, 180, 412, "CHECKED WITH CDC NCHS 1994-2003", fill=INK2, align="c")
        text(W, 180, 430, "(FIVETHIRTYEIGHT BIRTHS DATA)", fill=INK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for n in NAMES[1:-1]: SCENEFN[n] = sc_year(n)

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [T_REC]
def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    fr = compose_light(SCENEFN[name](t))
    for m in MOMENTS:
        if 0 <= T - m < 0.2:
            a = T - m; s = int(round(6 * FXK * math.exp(-a / 0.06) * math.sin(a * 90))); fr = np.roll(fr, s, axis=0)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.6)) / 0.6)
        if f > 0: fr = (fr * (1 - f) + np.array(FRAME) * f).astype(np.uint8)
    return fr

def render_scene(args):
    idx, out = args; name = NAMES[idx]; dur = DUR[name]
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    nf = int(round((START[name] + dur) * FPS)) - int(round(START[name] * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    f0 = int(round(START[name] * FPS))
    for f in range(nf): p.stdin.write(render_frame(idx, max(0.0, (f0 + f) / FPS - START[name])).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, fin); return fin

# ================= music =================
from us_roads_moods_lib import (SR, mtof, env, lowpass, highpass, put, reverb, noise, kick, bell, marimba, pad)
PROG = [[2, 6, 9], [11, 14, 18], [7, 11, 14], [9, 13, 16]]           # D Bm G A
MOTIF = [0, 2, 1, 3, 2, 4, 3, 1]
def chord_bar(b): return PROG[b % 4]                                 # b = bar index from T0
def tones(ch):
    pcs = {c % 12 for c in ch}; return [n for n in range(59, 100) if n % 12 in pcs][:6]
def level(p): return 0 if p < -4 else (1 if p < 3 else 2)
def bar_of(t): return int((t - T0 + 1e-6) // BAR)
def groove_level(m):
    p = MPCT[m]; return 0 if p < -2.5 else (1 if p < 1 else (2 if p < 4 else 3))
BREAK0, BREAK1 = tday(12, 21), tday(12, 29)                          # drums/bass cut (Dec 21-28)

EV = []          # data layer (t, kind, {m, d, v})
for i, (m, dd, v, p) in enumerate(DAYS):
    t = TIMES[i]; b = bar_of(t); slot = int(round((t - T0 - b * BAR) / S16))
    if (m, dd) in HOLE: continue                                      # a hole = a rest
    ch = chord_bar(b); idx = max(0, min(5, MOTIF[slot % 8] + level(p) - 1))
    vel = .3 + .7 * max(0.0, min(1.0, (v - 6000) / 7000)) ** 1.5
    if BREAK0 - 1e-6 <= t < BREAK1 - 1e-6: vel *= .6                     # Christmas: the room goes quiet
    EV.append((t, "marimba", {"m": tones(ch)[idx], "d": S16 * 1.6, "v": round(vel, 3)}))
    if p > 8: EV.append((t, "bell", {"m": tones(ch)[idx] + 12, "d": .5, "v": .35}))
for k, dd in enumerate((0, 4, 7, 12, 16, 19, 24, 28)):
    EV.append((T_REC + k * S16, "bell", {"m": 62 + dd, "d": .6, "v": 1.0}))
EV.append((T_REC, "crash", {"v": 1.0}))
EV.append((0.05, "bell", {"m": 74, "d": 1.4, "v": .9}))                # accroche
EV.append((T_END, "bell", {"m": 62, "d": 2.5, "v": .8}))
EV.sort(key=lambda e: e[0])

GROOVE = []
for b in range(-2, 26):
    tb = T0 + b * BAR
    ch = chord_bar(b) if 0 <= b < 24 else PROG[0]
    out = b >= 24
    m = b // 2 + 1 if 0 <= b < 24 else None
    GROOVE.append((tb, "pad", {"ch": [50 + c for c in ch], "d": BAR, "v": .7 if (b < 0 or out) else (.45 if b == 23 else 1.0)}))
    root = 38 + ch[0] % 12
    if b < 0 or out:
        GROOVE.append((tb, "bass", {"m": root, "d": BAR * .9, "v": .7}))
        continue
    L = groove_level(m)
    for i in range(4):
        t = tb + i * BEAT
        if BREAK0 - 1e-6 <= t < BREAK1 - 1e-6: continue
        if L >= 2 or i % 2 == 0: GROOVE.append((t, "kick", {"v": 1.0 if i == 0 else .8}))
        if L >= 1 and i % 2: GROOVE.append((t, "clap", {"v": .6 + .2 * L}))
        if L == 0 and i % 2: GROOVE.append((t, "rim", {"v": .7}))
        GROOVE.append((t + BEAT / 2, "hat", {"v": .6}))
        if L >= 3:
            GROOVE.append((t + BEAT / 4, "hat", {"v": .3})); GROOVE.append((t + 3 * BEAT / 4, "hat", {"v": .3}))
        subs = 2 if L >= 2 else 1
        for q in range(subs):
            GROOVE.append((t + q * BEAT / subs, "bass", {"m": root, "d": BEAT / subs * .8, "v": 1.0 if q == 0 else .7}))
GROOVE.append((T_REC - 2 * BAR, "riser", {"d": 2 * BAR, "v": .8}))
GROOVE.append((tday(12, 1), "riser", {"d": BREAK0 - tday(12, 1), "v": .6}))
GROOVE.append((BREAK1, "kick", {"v": 1.0})); GROOVE.append((BREAK1, "crash", {"v": .5}))
GROOVE.append((T_END, "pad", {"ch": [38, 50, 57, 62, 66, 69], "d": TOTAL - T_END, "v": 1.0}))
GROOVE.append((T_END, "kick", {"v": 1.0})); GROOVE.append((T_END, "crash", {"v": .8}))
GROOVE.sort(key=lambda e: e[0])

ATELIER_KIND = {"marimba": "mallet", "clap": "snare", "rim": "tick", "crash": "crash"}
ATELIER_SECS = [("intro", 0.0, T0), ("jan-mar", T0, tday(4, 1)), ("apr-jun", tday(4, 1), tday(7, 1)),
                ("jul-sep", tday(7, 1), tday(10, 1)), ("oct-dec", tday(10, 1), T_END), ("fin", T_END, TOTAL)]
def atelier_events(): return list(GROOVE)

def render_audio(path):
    Lb = np.zeros(int((TOTAL + 2) * SR))
    for t, k, kw in GROOVE + EV:
        v = kw.get("v", 1.0)
        if k == "pad": put(Lb, t, pad(kw["ch"], kw["d"], .0042 * v))
        elif k == "kick": put(Lb, t, kick(.25 * v, 80, 44))
        elif k == "clap": put(Lb, t, noise(.12, 5000, 30, 30 + int(t * 50) % 97, 900), .08 * v)
        elif k == "rim": put(Lb, t, noise(.03, 3000, 120, int(t * 300) % 91, 1500), .07 * v)
        elif k == "hat": put(Lb, t, noise(.04, 9000, 120, int(t * 1000) % 977, 5000), .025 * v)
        elif k == "crash": put(Lb, t, noise(1.6, 9000, 2.2, 77, 2500), .08 * v)
        elif k == "riser":
            n = int(kw["d"] * SR); s = highpass(np.random.RandomState(3).randn(n), 2000)
            put(Lb, t, .022 * v * s * np.linspace(0, 1, n) ** 2)
        elif k == "bass":
            n = int(kw["d"] * SR); tt = np.arange(n) / SR
            sig = np.sin(2 * np.pi * mtof(kw["m"]) * tt) + .3 * np.sin(4 * np.pi * mtof(kw["m"]) * tt)
            put(Lb, t, .11 * v * sig * np.minimum(1, tt / .01) * np.exp(-tt * 3))
        elif k == "marimba": put(Lb, t, .075 * v * marimba(mtof(kw["m"]), .22))
        elif k == "bell": put(Lb, t, .06 * v * bell(mtof(kw["m"]), kw["d"]))
    x = reverb(Lb, .22)[: int(TOTAL * SR)]
    f = int(.8 * SR); x[-f:] *= np.linspace(1, 0, f)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    st = np.stack([x, np.roll(x, int(.011 * SR)) * .97], 1)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wavfile_write(path, st)
    print(path, round(TOTAL, 2), "s", len(EV), "data events", len(GROOVE), "groove events")
def wavfile_write(path, st):
    from scipy.io import wavfile
    wavfile.write(path, SR, (st * 32767).astype(np.int16))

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
        print(round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES}, "record", round(T_REC, 2), "xmas", round(T_XMAS, 2))
        print("holes", sorted(HOLE), "month levels", {m: groove_level(m) for m in MPCT})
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
