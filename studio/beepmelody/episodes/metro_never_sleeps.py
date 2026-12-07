"""BEEPMELODY — New York subway, one average week, 168 hours  (metro-never-sleeps)  · co-pilote
Music (step 2, Guillaume: « inspire-toi du thème de la vidéo de Paris »): the Paris theme's skeleton
(A minor, 132 BPM, i–VI–III–VII, Atelier instruments and layer arc), see metro_never_sleeps_mkscore.py.
1 section = 1 day (4 bars) · 1 note = 1 hour (168 notes) · hours 0-7 = quarter notes, 8-23 = eighth notes
entries -> chord tone · Tue-Fri = drops, weekend = breath · drop = Wed 5 PM, the week's peak (bell arpeggio).

Scene: a New York street above (sky follows the clock, skyline, subway entrance with its two green globes),
the station below: black sign with the day + hour, the entries that hour, a crowd on the platform
(1 commuter = 5,000 entries). Bottom: the whole week, 168 bars, filling hour by hour (weekend in pink).
Data: metro_never_sleeps_week.csv (MTA Subway Hourly Ridership, data.ny.gov 5wq4-mkjj, avg week Q1 2026).

    python3 metro_never_sleeps.py info out | at out <T> ... | render out | final out x.mp4
    (music: out/music.wav = render_score of the score + peak arpeggio, -14 LUFS)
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
OUTD = os.environ.get("MNS_OUT", os.path.join(HERE, "out_metro_never_sleeps"))

# ================= data =================
ROWS = list(csv.DictReader(open(os.path.join(HERE, "metro_never_sleeps_week.csv"), encoding="utf-8")))
VAL = [int(r["entries"]) for r in ROWS]
assert len(VAL) == 168
DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
DAY3 = [d[:3] for d in DAYS]
EVJ = json.load(open(os.path.join(OUTD, "events.json")))
NOTES = sorted(e["t"] for e in EVJ["events"] if e["k"] in ("lead", "bell", "mallet"))   # 1 melody note = 1 hour
assert len(NOTES) == 168, len(NOTES)
SECS = EVJ["secs"]
NAMES = [s["name"] for s in SECS]                     # intro MON .. SUN end
T_OUTRO = SECS[-1]["t0"]
TOTAL = 64.5
CUTS = [0.0] + [s["t0"] for s in SECS[1:]] + [TOTAL]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}
BEAT = 60 / EVJ["bpm"]
PEAK = int(np.argmax(VAL)); LOW = int(np.argmin(VAL))
WEEK = sum(VAL)
DAYSUM = [sum(VAL[d * 24:(d + 1) * 24]) for d in range(7)]
# facts used on screen, checked against the CSV
assert (DAY3[PEAK // 24], PEAK % 24, VAL[PEAK]) == ("WED", 17, 454647)
assert (DAY3[LOW // 24], LOW % 24, VAL[LOW]) == ("TUE", 2, 5526)
assert VAL[5 * 24] == 45363 and VAL[0] == 18144 and round(VAL[5 * 24] / VAL[0], 1) == 2.5
assert VAL[8] == 399576 and DAYSUM[6] == 2075210 and DAYSUM[3] == 4354709 and WEEK == 25564232
assert min(VAL) > 0                                    # every hour of the week has riders

def note_at(T):
    k = -1
    for j, t in enumerate(NOTES):
        if t <= T + 1e-6: k = j
        else: break
    return k
def tnote(h): return NOTES[h]
def hfmt(h):
    a = h % 24; b = (h + 1) % 24
    f = lambda x: f"{(x % 12) or 12} {'AM' if x < 12 else 'PM'}"
    return f"{f(a)} - {f(b)}"
def num(v): return f"{int(round(v)):,}"

# ================= palette (light, New York) =================
INK, INK2 = (36, 40, 62), (110, 114, 136)
CREAM, WHITE = (252, 248, 238), (255, 255, 255)
SIGN, SIGN2 = (24, 24, 28), (60, 60, 66)
GLOBE = (70, 190, 110)
TILE, TILE2 = (238, 234, 224), (214, 208, 196)
TRIM, TRIM2 = (168, 62, 52), (226, 186, 90)          # mosaic band
AMBER, AMBER2 = (240, 170, 40), (196, 120, 20)
RED = (214, 64, 60)
WKND, WKND2 = (238, 112, 150), (200, 70, 110)
WEEKB = (70, 120, 200)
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

# ================= art layout (art px 180 x 320) =================
SKY_Y0, SKY_Y1 = 22, 104
STREET_Y = 104
HALL_Y0, HALL_Y1 = 118, 250
PLAT_Y = 238
GRAPH_Y0 = 252
LAMPS_X = [22, 62, 102, 142]
random.seed(5)
SKYLINE = []
x = 0
while x < AW:
    w = random.randint(7, 14); h = random.randint(14, 40); SKYLINE.append((x, w, h)); x += w
WIN = [(random.random() < .5) for _ in range(800)]
PEOPLE_COL = [(214, 64, 60), (40, 90, 170), (60, 60, 70), (232, 170, 40), (90, 140, 80), (150, 90, 160), (200, 120, 90), (70, 150, 170)]
random.seed(11)
PSEED = [(random.randrange(8), random.randrange(8), random.random()) for _ in range(200)]
PER = 5000                                             # 1 commuter = 5,000 entries

def hour_float(T):
    """smooth clock: hour of the current note + progress to the next one (0..168)"""
    k = note_at(T)
    if k < 0: return 0.0
    nxt = NOTES[k + 1] if k + 1 < 168 else NOTES[k] + BEAT
    return k + max(0, min(1, (T - NOTES[k]) / max(.05, nxt - NOTES[k])))

def nightness(hf):
    h = hf % 24
    if h < 5.5 or h >= 22: return 1.0
    if h < 7.5: return 1 - (h - 5.5) / 2
    if h < 19: return 0.0
    return (h - 19) / 3
NIGHT_TINT = np.array([26, 30, 66], np.float32)

def tower(d, x, w, h, col, kind):
    y1 = SKY_Y1
    if kind != "box": w = max(w, 12)
    if kind == "spire":                                # slim stepped tower with a needle
        d.rectangle([x, y1 - h, x + w, y1], fill=col)
        d.rectangle([x + 2, y1 - h - 6, x + w - 2, y1 - h], fill=col)
        d.rectangle([x + 4, y1 - h - 11, x + w - 4, y1 - h - 6], fill=col)
        d.line([x + w // 2, y1 - h - 22, x + w // 2, y1 - h - 11], fill=col)
    elif kind == "deco":                               # art-deco crown
        d.rectangle([x, y1 - h, x + w, y1], fill=col)
        for j in range(4):
            d.rectangle([x + 1 + j, y1 - h - 3 - 3 * j, x + w - 1 - j, y1 - h - 3 * j], fill=col)
        d.line([x + w // 2, y1 - h - 18, x + w // 2, y1 - h - 12], fill=col)
    else:
        d.rectangle([x, y1 - h, x + w - 2, y1], fill=col)

def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    hf = hour_float(T); hd = hf % 24
    top, bot = sky_cols(hd)
    for y in range(SKY_Y0, SKY_Y1):
        d.line([0, y, AW, y], fill=mixc(top, bot, (y - SKY_Y0) / (SKY_Y1 - SKY_Y0)))
    day = 6.5 <= hd <= 19.5
    if day:
        p = (hd - 6.5) / 13; sx = 12 + p * (AW - 24); sy = SKY_Y1 - 30 - math.sin(p * math.pi) * 42
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 214, 90)); d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 240, 170))
    else:
        hh = (hd - 19.5) % 24; p = hh / 11; sx = 12 + p * (AW - 24); sy = SKY_Y1 - 34 - math.sin(min(1, p) * math.pi) * 36
        d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(236, 236, 220)); d.ellipse([sx - 2, sy - 6, sx + 7, sy + 3], fill=top)
        random.seed(3)
        for _ in range(26):
            x, y = random.randrange(AW), random.randrange(SKY_Y0 + 2, SKY_Y1 - 44)
            d.point([x, y], fill=(230, 230, 250))
    night = nightness(hd)
    bcol = mixc((96, 104, 134), (30, 34, 60), night)
    k_ = 0
    for q, (x, w, h) in enumerate(SKYLINE):
        kind = "spire" if q == 5 else ("deco" if q == 11 else "box")
        hh = 52 if kind == "spire" else (44 if kind == "deco" else h)
        tower(d, x, w, hh, bcol if kind == "box" else mixc(bcol, (60, 66, 96), .3), kind)
        for wy in range(SKY_Y1 - hh + 3, SKY_Y1 - 2, 4):
            for wx in range(x + 2, x + w - 3, 3):
                k_ += 1
                if WIN[k_ % 800]: d.point([wx, wy], fill=(255, 220, 130) if night > .5 else mixc(bcol, WHITE, .25))
    # street + subway entrance (railings + two green globes)
    d.rectangle([0, STREET_Y, AW, HALL_Y0], fill=(150, 146, 140)); d.rectangle([0, STREET_Y, AW, STREET_Y + 1], fill=(120, 116, 112))
    gx = 26
    for xx in (gx, gx + 34):
        d.rectangle([xx, STREET_Y - 9, xx + 1, STREET_Y], fill=(40, 60, 50))
        d.rectangle([xx - 1, STREET_Y - 14, xx + 2, STREET_Y - 10], fill=(40, 60, 50))
        d.ellipse([xx - 3, STREET_Y - 21, xx + 4, STREET_Y - 14], fill=GLOBE)
    d.rectangle([gx, STREET_Y - 9, gx + 35, STREET_Y - 8], fill=(40, 60, 50))
    for s in range(6): d.rectangle([gx + 4 + s, STREET_Y + 2 + s * 2, gx + 31 - s, STREET_Y + 3 + s * 2], fill=(110, 106, 102))
    d.rectangle([120, STREET_Y - 18, 121, STREET_Y], fill=(60, 62, 70)); d.rectangle([118, STREET_Y - 20, 123, STREET_Y - 18], fill=(200, 196, 186))
    # station: white tiles + mosaic band
    d.rectangle([0, HALL_Y0, AW, HALL_Y1], fill=TILE)
    for y in range(HALL_Y0, PLAT_Y, 4):
        d.line([0, y, AW, y], fill=TILE2)
        off = 3 if (y // 4) % 2 else 0
        for x in range(off, AW, 6): d.point([x, y + 1], fill=TILE2); d.point([x, y + 2], fill=TILE2)
    d.rectangle([0, HALL_Y0, AW, HALL_Y0 + 2], fill=(180, 170, 150))
    for x in range(0, AW, 4):
        d.rectangle([x, 126, x + 1, 127], fill=TRIM if (x // 4) % 2 else TRIM2); d.rectangle([x + 2, 126, x + 3, 127], fill=TRIM2 if (x // 4) % 2 else TRIM)
    for lx in LAMPS_X: d.rectangle([lx - 5, HALL_Y0 + 3, lx + 5, HALL_Y0 + 4], fill=(200, 196, 186))
    # black station sign
    d.rectangle([12, 134, 168, 166], fill=SIGN); d.rectangle([12, 134, 168, 135], fill=SIGN2)
    # platform + rails
    d.rectangle([0, PLAT_Y, AW, PLAT_Y + 3], fill=(206, 176, 90)); d.rectangle([0, PLAT_Y + 4, AW, HALL_Y1], fill=(70, 66, 70))
    for x in range(0, AW, 5): d.point([x, PLAT_Y + 1], fill=(240, 220, 120))
    # crowd: 1 commuter = 5,000 entries
    k = note_at(T)
    if k >= 0:
        v = VAL[k]; n = max(1, int(round(v / PER)))
        age = T - NOTES[k]
        for p in range(n):
            row, col = divmod(p, 28)
            x = 3 + col * 6.2 + (row % 2) * 3; yb = PLAT_Y - 1 - row * 7
            delay = (p / max(n, 1)) * .12
            if age < delay: continue
            y = yb - 8 * (1 - ease((age - delay) / .1))
            c1, c2, ph = PSEED[p % 200]
            bob = 1 if ((T * 4 + ph * 4) % 2) < 1 and age > .4 else 0
            d.rectangle([x + 1, y - 10 - bob, x + 3, y - 8 - bob], fill=(236, 196, 160) if c2 % 3 else (150, 100, 70))
            d.rectangle([x, y - 7 - bob, x + 4, y - 3], fill=PEOPLE_COL[c1])
            d.rectangle([x + 1, y - 2, x + 1, y], fill=(50, 50, 60)); d.rectangle([x + 3, y - 2, x + 3, y], fill=(50, 50, 60))
    d.rectangle([0, GRAPH_Y0, AW, AH], fill=TILE)
    return night_grade(img, night)

def night_grade(img, n):
    if n <= 0: return img
    a = np.asarray(img).astype(np.float32)
    for (y0, y1, k) in [(STREET_Y, HALL_Y1, .58), (GRAPH_Y0, AH, .5)]:
        a[y0:y1] = a[y0:y1] * (1 - k * n) + NIGHT_TINT * (k * n)
    yy, xx = np.mgrid[0:AH, 0:AW].astype(np.float32)
    glow = np.zeros((AH, AW), np.float32)
    for lx in LAMPS_X:
        glow += np.exp(-(((xx - lx) / 16) ** 2 + ((yy - (HALL_Y0 + 8)) / 30) ** 2))
    glow[:HALL_Y0] = 0; glow[HALL_Y1:] = 0
    a += (glow * .5 * n)[..., None] * np.array([255, 196, 110], np.float32)[None, None] * .5
    for gx in (26, 60):                                # the green globes glow at night
        g = np.exp(-(((xx - gx) / 7) ** 2 + ((yy - (STREET_Y - 18)) / 7) ** 2)); g[:SKY_Y0] = 0
        a += (g * .8 * n)[..., None] * np.array([90, 255, 140], np.float32)[None, None] * .5
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(out)
    lamp = mixc((200, 196, 186), (255, 232, 160), n)
    for lx in LAMPS_X: d.rectangle([lx - 5, HALL_Y0 + 3, lx + 5, HALL_Y0 + 4], fill=lamp)
    d.rectangle([12, 134, 168, 166], fill=SIGN); d.rectangle([12, 134, 168, 135], fill=SIGN2)
    for xx in (26, 60): d.ellipse([xx - 3, STREET_Y - 21, xx + 4, STREET_Y - 14], fill=mixc(GLOBE, (150, 255, 180), n))
    return out

def sign_text(c, T):
    W = c.t; k = note_at(T)
    if k < 0:
        text(W, 180, 2 * 134 + 16, "NEW YORK CITY", size=40, fill=WHITE, align="c"); return
    dname = DAYS[k // 24]; h = k % 24
    text(W, 180, 2 * 134 + 4, dname, size=40, fill=WHITE, align="c")
    text(W, 180, 2 * 134 + 42, hfmt(h), fill=(220, 220, 220), align="c")
    nt = nightness(h + .5) >= .5
    ink, ink2 = (CREAM, (196, 202, 230)) if nt else (INK, INK2)
    W.rectangle([12, 2 * 168 + 2, 348, 2 * 168 + 58], fill=(30, 36, 78) if nt else CREAM)
    W.rectangle([12, 2 * 168 + 58, 348, 2 * 168 + 59], fill=AMBER if nt else TILE2)
    text(W, 180, 2 * 168 + 6, f"{num(VAL[k])} ENTRIES", size=40, fill=ink, align="c")
    text(W, 180, 2 * 168 + 38, "IN THIS ONE HOUR", fill=ink2, align="c")
    text(W, 352, 2 * PLAT_Y + 9, "1 COMMUTER = 5,000 ENTRIES", fill=(236, 226, 200), align="r")

def graph(c, T):
    W = c.t; y0, y1 = 2 * GRAPH_Y0 + 4, 636
    W.rectangle([10, y0, 350, y1], fill=HUDBG); W.rectangle([10, y0, 350, y0 + 1], fill=INK)
    text(W, 180, y0 + 3, "ONE WEEK · ENTRIES PER HOUR", fill=INK, align="c")
    base = y1 - 22; top = y0 + 44; bw = 2; x0 = 12
    k = note_at(T) if T < T_OUTRO else 167
    vmax = VAL[PEAK]
    for h in range(168):
        x = x0 + h * bw
        if h <= k:
            hgt = max(1, (base - top) * VAL[h] / vmax)
            col = AMBER if (h == k and T < T_OUTRO) else (WKND if h >= 120 else WEEKB)
            W.rectangle([x, base - hgt, x + bw - 1, base], fill=col)
        else:
            W.rectangle([x, base - 1, x + bw - 1, base], fill=mixc(INK2, CREAM, .55))
    for dd in range(7):
        xc = x0 + (dd * 24 + 12) * bw
        text(W, xc, base + 3, DAY3[dd], fill=(WKND2 if dd >= 5 else INK2), align="c")
        if dd: W.rectangle([x0 + dd * 24 * bw - 1, base - 4, x0 + dd * 24 * bw - 1, base + 2], fill=INK2)
    if k >= PEAK:
        x = x0 + PEAK * bw; W.rectangle([x - 1, top - 8, x + 2, top - 5], fill=RED)
    if 0 <= k:
        text(W, 348, y0 + 21, f"WEEK SO FAR: {num(sum(VAL[:k + 1]))}", fill=AMBER2, align="r")

def hud(c, T):
    W = c.t
    W.rectangle([10, 10, 350, 40], fill=HUDBG); W.rectangle([10, 40, 350, 41], fill=INK)
    text(W, 18, 15, "NYC SUBWAY · AVERAGE WEEK", fill=INK2)
    k = note_at(T)
    if 0 <= k and T < T_OUTRO: text(W, 342, 15, f"HOUR {k + 1}/168", fill=INK, align="r")

def banner_box(W, yb, tt, sub, big, a, col):
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30); w = min(w, 344)
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=HUDBG)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt, size=40, fill=INK, align="c")
        if sub and a > 0.12: text(W, 180, yb + 40, sub, fill=col, align="c")
    else:
        text(W, 180, yb + 3, tt, fill=INK, align="c")
        if sub and a > 0.12: text(W, 180, yb + 21, sub, fill=col, align="c")

BY = 50
H = lambda d, h: d * 24 + h
BANNERS = [   # t0, t1, title, sub, big, colour
    (tnote(H(0, 8)), tnote(H(0, 8)) + 2.0, "MONDAY 8 AM", f"{num(VAL[H(0, 8)])} IN ONE HOUR", True, WEEKB),
    (tnote(LOW), tnote(LOW) + 2.2, "2 AM: STILL OPEN", f"{num(VAL[LOW])} · QUIETEST HOUR OF THE WEEK", True, INK2),
    (tnote(PEAK), tnote(PEAK) + 2.4, "PEAK OF THE WEEK", f"WEDNESDAY 5 PM · {num(VAL[PEAK])}", True, RED),
    (tnote(H(4, 22)), tnote(H(4, 22)) + 1.6, "FRIDAY NIGHT...", "", False, INK2),
    (tnote(H(5, 0)), tnote(H(5, 0)) + 2.4, "SATURDAY 12 AM", f"{num(VAL[H(5, 0)])} · 2.5X A MONDAY AT 12 AM", True, WKND2),
    (tnote(H(5, 9)), tnote(H(5, 9)) + 2.2, "WEEKEND", "NO MORE RUSH HOUR", True, WKND2),
    (tnote(H(6, 13)), tnote(H(6, 13)) + 2.6, "SUNDAY", f"{DAYSUM[6] / 1e6:.2f}M ENTRIES · HALF A THURSDAY", True, WKND2),
]
def banner(c, T):
    live = [b for b in BANNERS if b[0] <= T < b[1]]
    if live:
        t0, t1, tt, sub, big, col = max(live, key=lambda b: b[0]); banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); sign_text(c, T); graph(c, T); hud(c, T)
    return c

T_TITLE = tnote(0) + 1.4
def scene(T):
    c = frame(T); W = c.t
    if T < T_TITLE:
        W.rectangle([10, 46, 350, 176], fill=HUDBG); W.rectangle([10, 46, 350, 48], fill=RED)
        text(W, 180, 52, "168 HOURS.", size=40, fill=INK, align="c")
        text(W, 180, 88, "THE SUBWAY", size=40, fill=RED, align="c")
        text(W, 180, 120, "NEVER STOPPED", size=40, fill=RED, align="c")
        if T > .5: text(W, 180, 154, "1 BEEP = 1 HOUR OF NYC SUBWAY ENTRIES", fill=INK2, align="c")
    else:
        banner(c, T)
    if T >= T_OUTRO:
        t = T - T_OUTRO
        W.rectangle([10, 46, 350, 262], fill=HUDBG); W.rectangle([10, 46, 350, 48], fill=RED)
        text(W, 180, 52, "168 HOURS OUT OF 168", size=40, fill=INK, align="c")
        text(W, 180, 88, "NEVER UNDER 5,500 AN HOUR", fill=RED, align="c")
        if t > .5:
            text(W, 180, 112, f"{WEEK / 1e6:.1f} MILLION", size=40, fill=INK, align="c")
            text(W, 180, 146, "ENTRIES IN ONE WEEK", fill=INK, align="c")
        if t > 1.0:
            text(W, 180, 180, "DATA: MTA SUBWAY HOURLY RIDERSHIP", fill=INK2, align="c")
            text(W, 180, 198, "(DATA.NY.GOV) · AVERAGE OF JAN-MAR 2026,", fill=INK2, align="c")
            text(W, 180, 216, "HOLIDAYS, SCHOOL BREAK & STORM DAYS OUT", fill=INK2, align="c")
            text(W, 180, 234, "DAY TOTALS CHECKED VS MTA DAILY RIDERSHIP", fill=INK2, align="c")
    return c

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [tnote(PEAK), tnote(H(5, 0))]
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

# Atelier score (METHOD « Partition ») : notes = EV, sections
EV = [(t, "lead", {"m": 0}) for t in NOTES]
ATELIER_SECS = [(s["name"], s["t0"], s["t1"]) for s in SECS]

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); Image.fromarray(render_frame(T)).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print("total", TOTAL, {n: round(DUR[n], 2) for n in NAMES}, "outro", T_OUTRO)
        print("peak", DAY3[PEAK // 24], PEAK % 24, VAL[PEAK], round(tnote(PEAK), 2), "low", DAY3[LOW // 24], LOW % 24, VAL[LOW], round(tnote(LOW), 2))
        print("week", WEEK, DAYSUM)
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
