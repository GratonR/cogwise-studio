"""BEEPMELODY — EARTH'S FEVER. Global surface air temperature vs 1850-1900 (ERA5, Copernicus C3S).
Every year 1940 -> 2025 = one note (1 beat). The value picks a degree inside the current chord (1.5 octave max).
The curve drives the arrangement: more layers as the running record climbs; the song modulates up a semitone
the first year above +1 °C (2010) and again the first year above +1.5 °C (2024): the song heats up with the planet.
Then November 2026: ten days in a row above +2 °C = ten notes over a heartbeat, a clock tick per day, drop on the
+2.3 °C peak (28 Nov, highest daily value on record, preliminary).
Picture: light palette that warms with the data, pixel globe whose oceans redden, thermometer, warming stripes +
annual bars at the bottom; in the finale the bottom panel becomes NOV 2026 day by day.
Data: earth_fever.csv (C3S bulletin CSV for the annual series; Climate Pulse daily CSV for the shape of the 10 days;
TIME + Copernicus/New Scientist for the 10-day streak and the +2.3 °C peak).

    python3 earth_fever.py info out | preview out <scene>:<s> ... | at out <T> ... | audio out/music.wav | render out | final out x.mp4
"""
import sys, os, math, random, subprocess, csv
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx, warp

FXK = float(os.environ.get("PI_FX", "0.5"))

# ================= data =================
ROWS = list(csv.DictReader(open(os.path.join(HERE, "earth_fever.csv"))))
A = {int(r["date"]): float(r["value"]) for r in ROWS if r["kind"] == "year"}
DAYS = [float(r["value"]) for r in ROWS if r["kind"] == "day"]          # ERA5 vs 1991-2020, shape only
Y0, Y1 = 1940, 2025
YEARS = list(range(Y0, Y1 + 1)); NY = len(YEARS)
ND = len(DAYS)
assert NY == 86 and ND == 10
PEAK = 2.3                                                                # press (TIME, Copernicus via New Scientist)
D_OFF = PEAK - DAYS[-1]                                                   # drawing only: dot heights, never printed
def fF(c): return c * 1.8
def fmt(c): return f"+{c:.2f}°C"
def fmtF(c): return f"+{fF(c):.2f}°F"
RUNMAX = {}
_m = -9
for y in YEARS: _m = max(_m, A[y]); RUNMAX[y] = _m

# ================= palette (light, warming) =================
INK = (40, 34, 52)
INK2 = (110, 100, 120)
CREAM = (252, 247, 238)
WHITE = (255, 255, 255)
COOL = (70, 130, 200)
HOT = (222, 64, 44)
GOLD = (236, 160, 40)
def heat(c):                                   # -> colour on a blue / white / red ramp (warming-stripes style)
    f = max(0.0, min(1.0, c / 1.7))
    if f < 0.35: return v2.mix((52, 110, 190), (226, 232, 240), f / 0.35)
    if f < 0.6: return v2.mix((226, 232, 240), (246, 176, 120), (f - 0.35) / 0.25)
    return v2.mix((246, 176, 120), (196, 36, 36), (f - 0.6) / 0.4)

# ================= timeline (all on the beat) =================
BPM = 116.0
BEAT = 60.0 / BPM
INTRO_B, BREAK_B, DAY_B, HOLD_B, OUTRO_B = 8, 4, 2, 6, 14
def b_year(y): return INTRO_B + (y - Y0)
def t_year(y): return b_year(y) * BEAT
B_BREAK = b_year(Y1) + 1
B_DAY0 = B_BREAK + BREAK_B
def t_day(k): return (B_DAY0 + DAY_B * k) * BEAT
B_HOLD = B_DAY0 + DAY_B * (ND - 1) + 1
B_OUTRO = B_HOLD + HOLD_B - 1
B_END = B_OUTRO + OUTRO_B
TOTAL = B_END * BEAT
SC = [("intro", t_year(Y0)), ("early", t_year(1980) - t_year(Y0)), ("rise", t_year(2010) - t_year(1980)),
      ("hot", B_DAY0 * BEAT - t_year(2010)), ("fever", B_OUTRO * BEAT - B_DAY0 * BEAT), ("outro", OUTRO_B * BEAT)]
START, acc_ = {}, 0.0
for n, d in SC: START[n] = acc_; acc_ += d
DUR = dict(SC); NAMES = [n for n, _ in SC]

def year_at(T):
    if T < t_year(Y0): return None
    return min(Y1, Y0 + int((T - t_year(Y0)) / BEAT))
def day_at(T):
    if T < t_day(0): return None
    return min(ND - 1, int((T - t_day(0)) / (DAY_B * BEAT)))
def level_at(T):                                     # what the planet "is at" right now (for colour / globe)
    k = day_at(T)
    if k is not None: return DAYS[k] + D_OFF
    y = year_at(T)
    return A[y] if y is not None else A[Y0]

# ================= music plan =================
# F minor i-VI-III-VII, up a semitone from the first bar after 2010 (first year > +1 °C), up again after 2024 (> +1.5 °C)
CH = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]           # Fm, Db, Ab, Eb as offsets from F
ROOT = 53                                                      # F3
def first_above(th): return min(y for y in YEARS if A[y] > th)
Y_UP1, Y_UP2 = first_above(1.0), first_above(1.5)
BAR_UP1 = math.ceil(b_year(Y_UP1) / 4); BAR_UP2 = math.ceil(b_year(Y_UP2) / 4)
def key_at_bar(bar): return 0 + (1 if bar >= BAR_UP1 else 0) + (1 if bar >= BAR_UP2 else 0)
def chord_at(beat):
    bar = int(beat // 4); k = key_at_bar(bar); c = CH[bar % 4]
    return [ROOT + k + x for x in c], ROOT - 12 + k + c[0]
def ladder(beat):                                              # 1.5 octave of chord tones above the chord root
    ch, _ = chord_at(beat); r = ch[0] + 12
    iv = [0, ch[1] - ch[0], ch[2] - ch[0]]
    return [r + o + i for o in (0, 12) for i in iv]            # 6 steps, span < 1.5 octave
VMAX = max(A.values())
def year_pitch(y):
    L = ladder(b_year(y)); i = int(round(max(0.0, A[y]) / VMAX * (len(L) - 1)))
    return L[i]
def day_pitch(k):
    L = ladder(B_DAY0 + DAY_B * k); lo, hi = min(DAYS), max(DAYS)
    i = 2 + int(round((DAYS[k] - lo) / (hi - lo) * 2))
    if k == ND - 1: i = 5
    return L[i]
def voice(y): return "mallet" if y < 1980 else ("bell" if y < 2010 else "lead")

EV = []
def ev(t, kind, **kw): EV.append((t, kind, kw))
def build():
    ev(0.08, "bell", m=ladder(0)[3], v=0.42)
    for b in range(B_END):
        t = b * BEAT; bar, pos = divmod(b, 4)
        ch, ro = chord_at(b)
        y = year_at(t + 1e-6)
        lv = RUNMAX[y] if (y is not None and b < B_BREAK) else (2.3 if b >= B_DAY0 else 1.6)
        in_break = B_BREAK <= b < B_DAY0
        outro = b >= B_HOLD
        main = INTRO_B - 4 <= b < B_BREAK or B_DAY0 <= b < B_HOLD
        if in_break:
            if b < B_BREAK + 2:
                if pos == 0 or b == B_BREAK: ev(t, "pad", ch=ch, d=2 * BEAT, v=0.14)
                ev(t, "tick", v=0.30); ev(t + BEAT / 2, "tick", v=0.18)
            elif b == B_DAY0 - 2:
                ev(t, "riser", d=2 * BEAT, v=0.14)
            continue
        if outro:
            if pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.13)
            if pos == 0 and b < B_END - 4: ev(t, "keys", ch=ch, d=1.6 * BEAT, v=0.13)
            if pos == 2 and b < B_END - 4: ev(t + BEAT / 2, "keys", ch=ch, d=0.5 * BEAT, v=0.08)
            continue
        if pos == 0: ev(t, "keys", ch=ch, d=1.4 * BEAT, v=0.18)
        if pos == 2 and lv > 0.5: ev(t + BEAT / 2, "keys", ch=ch, d=0.45 * BEAT, v=0.11)
        if lv > 1.5 and pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.10)
        if not main: continue
        # bass: quarter notes early, 8ths once the record passes +0.5 °C
        ev(t, "bass", m=ro, d=BEAT * (0.8 if lv <= 0.5 else 0.4), v=0.30)
        if lv > 0.5: ev(t + BEAT / 2, "bass", m=ro + (12 if pos % 2 else 7), d=BEAT * 0.35, v=0.20)
        if t >= t_year(Y0) - 1e-6:
            if b >= B_DAY0:                                         # fever: four on the floor + heartbeat
                ev(t, "kick", v=0.62)
                if pos in (1, 3): ev(t, "snare", v=0.30)
                for h in range(2): ev(t + h * BEAT / 2, "hat", v=0.09 if h else 0.06)
                ev(t + BEAT / 2, "ohat", v=0.06)
            else:
                if pos in (0, 2): ev(t, "kick", v=0.55)
                if lv > 0.5 and pos == 1: ev(t + BEAT / 2, "kick", v=0.32)
                if pos in (1, 3): ev(t, "snare", v=0.18 if lv <= 0.5 else 0.30)
                nh = 2 if lv <= 1.0 else 4
                for h in range(nh): ev(t + h * BEAT / nh, "hat", v=0.07 if h % 2 else 0.05)
            if lv > 1.0 and b < B_BREAK:                            # 16th arpeggio once a year passes +1 °C
                for h in range(4): ev(t + h * BEAT / 4, "arp", m=ch[h % 3] + 12 * (1 + (h == 3)), v=0.05)
        elif pos in (1, 3):
            ev(t, "hat", v=0.05)
    for y in YEARS:
        ev(t_year(y), voice(y), m=year_pitch(y), v=0.40 + 0.22 * min(1.0, A[y] / VMAX))
    for k in range(ND):
        t = t_day(k)
        ev(t, "bell", m=day_pitch(k), v=0.50); ev(t, "lead", m=day_pitch(k), v=0.30)
        ev(t, "tick", v=0.26)
        ev(t + BEAT, "heart", v=0.42); ev(t + BEAT * 1.25, "heart", v=0.30)
    tp = t_day(ND - 1)
    top = ladder(B_DAY0 + DAY_B * (ND - 1))
    for j, m in enumerate([top[0], top[2], top[3], top[4], top[5], top[5] + 5]):     # drop arpeggio on the peak
        ev(tp + BEAT + j * BEAT / 4, "bell", m=m, v=0.40)
    for y in (1980, Y_UP1, 2016, Y_UP2):
        ev(t_year(y), "crash", v=0.22)
    ev(BAR_UP1 * 4 * BEAT, "crash", v=0.20); ev(BAR_UP2 * 4 * BEAT, "crash", v=0.20)
    ev(t_day(0), "crash", v=0.26); ev(tp, "crash", v=0.34); ev(tp, "boom", v=0.5)
    EV.sort(key=lambda e: e[0])
build()
KICKS = sorted(t for t, k, _ in EV if k in ("kick", "boom"))

# ================= drawing =================
_land = np.load(os.path.join(ENGINE, "..", "geo", "land_clean.npy"))
GW, GH = 720, 360
LAND = _land.reshape(GH, 2, GW, 2).mean(axis=(1, 3)) > 0.5
GCX, GCY, GR = 82, 150, 44
_ys, _xs = np.mgrid[GCY - GR - 8:GCY + GR + 9, GCX - GR - 8:GCX + GR + 9]
_X = (_xs - GCX + 0.5) / GR; _Y = (GCY - _ys - 0.5) / GR; _R2 = _X * _X + _Y * _Y
_IN = _R2 <= 1
_Xi, _Yi = _X[_IN], _Y[_IN]; _Zi = np.sqrt(np.maximum(0, 1 - _Xi ** 2 - _Yi ** 2))
_LIGHT = np.clip(0.55 + 0.6 * (-0.45 * _Xi + 0.5 * _Yi + 0.75 * _Zi), 0.35, 1.12)[:, None]
_P0 = math.radians(18)
_LAT = np.degrees(np.arcsin(np.clip(_Zi * math.sin(_P0) + _Yi * math.cos(_P0), -1, 1)))
def globe(img, T, c):
    arr = np.array(img)
    lon0 = -20 - T * 9          # Earth spins eastward: seen with north up, the near side moves left to right
    lon = lon0 + np.degrees(np.arctan2(_Xi, _Zi * math.cos(_P0) - _Yi * math.sin(_P0)))
    lon = (lon + 180) % 360 - 180
    gi = np.clip(((90 - _LAT) / 0.5).astype(int), 0, GH - 1); gj = np.clip(((lon + 180) / 0.5).astype(int), 0, GW - 1)
    land = LAND[gi, gj] | (_LAT < -64)
    f = max(0.0, min(1.0, c / 2.3)) ** 1.3
    ocean = np.array(v2.mix((40, 98, 168), (196, 132, 88), f / 0.55) if f < 0.55 else v2.mix((196, 132, 88), (172, 46, 38), (f - 0.55) / 0.45), float)
    green = np.array(v2.mix((86, 140, 70), (196, 132, 64), f), float)
    ice = np.array(v2.mix((236, 240, 246), (240, 214, 196), f), float)
    lc = np.where(((_LAT < -64) | (_LAT > 72))[:, None], ice, green)
    col = np.where(land[:, None], lc, ocean) * _LIGHT
    dd = ((_xs[_IN] + _ys[_IN]) % 2 == 0)[:, None]
    col = np.where(~land[:, None] & dd, col * 0.95, col)
    sub = arr[GCY - GR - 8:GCY + GR + 9, GCX - GR - 8:GCX + GR + 9]
    # heat halo (thicker and redder as it warms)
    th = 1.0 + 6.0 * f
    halo = (_R2 > 1) & (_R2 <= (1 + th / GR) ** 2)
    hc = np.array(v2.mix((250, 236, 200), (240, 120, 70), f), float)
    w = np.clip(1 - (np.sqrt(_R2[halo]) - 1) * GR / th, 0, 1)[:, None] * (0.35 + 0.5 * f)
    sub[halo] = (sub[halo] * (1 - w) + hc * w).astype(np.uint8)
    sub[_IN] = np.clip(col, 0, 255).astype(np.uint8)
    rim = (_R2 > 1) & (_R2 <= (1 + 1.2 / GR) ** 2)
    sub[rim] = (sub[rim] * 0.55).astype(np.uint8)
    return Image.fromarray(arr)

def background(T, c):
    img = Image.new("RGB", (AW, AH)); d = ImageDraw.Draw(img)
    f = max(0.0, min(1.0, c / 2.3))
    top = v2.mix((206, 224, 242), (250, 196, 150), f); bot = v2.mix((244, 246, 248), (252, 232, 210), f)
    for y in range(AH):
        d.line([0, y, AW, y], fill=v2.mix(top, bot, min(1.0, y / 230)))
    # shimmer lines when hot
    if f > 0.55:
        rng = random.Random(int(T * 6))
        for _ in range(int(12 * (f - 0.5))):
            x = rng.randint(0, AW); yy = rng.randint(96, 226)
            d.line([x, yy, x + rng.randint(4, 10), yy], fill=v2.mix(top, (255, 255, 255), 0.5))
    return img

TH_X, TH_TOP, TH_BOT = 156, 96, 214
def thermo(d, W, c, hot_age):
    d.rounded_rectangle([TH_X - 4, TH_TOP - 4, TH_X + 4, TH_BOT + 2], radius=4, fill=WHITE, outline=INK2)
    d.ellipse([TH_X - 7, TH_BOT - 2, TH_X + 7, TH_BOT + 12], fill=HOT, outline=INK2)
    def yv(v): return TH_BOT - (TH_BOT - TH_TOP) * v / 2.4
    lvl = yv(max(0.0, c))
    d.rectangle([TH_X - 2, lvl, TH_X + 2, TH_BOT + 2], fill=heat(c) if c < 1.9 else HOT)
    for v, lab in ((0.0, "0"), (1.0, "1"), (1.5, "1.5"), (2.0, "2")):
        yy = yv(v); d.line([TH_X + 5, yy, TH_X + 8, yy], fill=INK2)
        text(W, 2 * TH_X - 18, 2 * yy - 10, lab, fill=INK2, align="r")
    if hot_age is not None and hot_age < 0.3:
        d.line([TH_X - 6, lvl, TH_X + 6, lvl], fill=WHITE)

CH_X0, CH_BASE, CH_H = 3, 298, 44
ST_Y0, ST_Y1 = 238, 246
def cy(v): return CH_BASE - CH_H * v / 2.4
def chart_years(c, T, yr):
    d = c.a; W = c.t
    d.rectangle([0, 234, AW, 302], fill=CREAM); d.line([0, 234, AW, 234], fill=INK2)
    for y in YEARS:
        if yr is None or y > yr: break
        x = CH_X0 + 2 * (y - Y0)
        d.rectangle([x, ST_Y0, x + 1, ST_Y1], fill=heat(A[y]))
        h = cy(max(0.0, A[y]))
        d.line([x, h, x, CH_BASE], fill=GOLD if y == yr else heat(A[y]))
    for v, lab in ((1.5, "+1.5°C"), (2.0, "+2°C")):
        for x in range(CH_X0, AW - 2, 3): d.point((x, int(cy(v))), fill=HOT if v == 2.0 else INK2)
        if v == 2.0: text(W, 8, 2 * cy(v) - 18, lab, fill=HOT)
        else: text(W, 352, 2 * cy(v) - 18, lab, fill=INK2, align="r")
    d.line([CH_X0, CH_BASE + 1, CH_X0 + 2 * NY, CH_BASE + 1], fill=INK2)
    for y, al in ((1940, "l"), (1980, "c"), (2010, "c"), (2025, "r")):
        x = CH_X0 + 2 * (y - Y0)
        text(W, 2 * x + (2 if al == "l" else 4 if al == "r" else 0), 2 * CH_BASE + 4, str(y), fill=INK2, align=al)
    text(W, 352, 2 * ST_Y1 + 4, "1 STRIPE = 1 YEAR", fill=INK2, align="r")

DX0, DDX = 22, 15
def dy(v): return 296 - 44 * (v - 1.9) / 0.5
def chart_days(c, T, k):
    d = c.a; W = c.t
    d.rectangle([0, 234, AW, 302], fill=CREAM); d.line([0, 234, AW, 234], fill=INK2)
    # the 86 stripes squeezed on the top line, then 2026
    for y in YEARS:
        x = 3 + 2 * (y - Y0); d.rectangle([x, ST_Y0, x + 1, ST_Y1], fill=heat(A[y]))
    d.rectangle([3 + 2 * NY, ST_Y0, 3 + 2 * NY + 2, ST_Y1], fill=(150, 20, 24))
    for x in range(4, AW - 2, 3): d.point((x, int(dy(2.0))), fill=HOT)
    text(W, 8, 2 * dy(2.0) + 2, "+2°C · +3.6°F", fill=HOT)
    text(W, 8, 2 * ST_Y1 + 4, "NOV 2026 · DAILY", fill=INK2)
    for j in range(ND):
        if k is None or j > k: break
        x = DX0 + DDX * j; v = DAYS[j] + D_OFF
        a = T - t_day(j)
        col = HOT if j < ND - 1 else (150, 20, 24)
        d.line([x, dy(2.0), x, dy(v)], fill=v2.mix(col, CREAM, 0.45))
        r = 3 if j == ND - 1 else 2
        if a < 0.2: r += 1
        d.ellipse([x - r, dy(v) - r, x + r, dy(v) + r], fill=col)
        text(W, 2 * x, 2 * CH_BASE - 2, str(j + 1), fill=INK2, align="c")
    if k == ND - 1 and T - t_day(ND - 1) > 0.15:
        x = DX0 + DDX * (ND - 1)
        text(W, 2 * x + 8, 2 * dy(DAYS[-1] + D_OFF) - 30, "+2.3°C", fill=(150, 20, 24), align="r")

def draw_scene(c, T):
    lvl = level_at(T)
    img = background(T, lvl)
    img = globe(img, T, lvl)
    c.art = img; c.a = ImageDraw.Draw(c.art); W = c.t
    yr = year_at(T); k = day_at(T)
    age = None
    if k is not None: age = T - t_day(k)
    elif yr is not None and T < B_BREAK * BEAT: age = T - t_year(yr)
    # pulse ring on each note
    if age is not None and age < 0.4:
        rr = GR + 2 + age * 30
        c.a.ellipse([GCX - rr, GCY - rr, GCX + rr, GCY + rr], outline=HOT if lvl > 1.5 else GOLD)
    thermo(c.a, W, lvl, age)
    if k is not None or T >= B_DAY0 * BEAT: chart_days(c, T, k)
    else: chart_years(c, T, yr)

NOTE = {1940: "EVERY NOTE = ONE YEAR", 1956: "COOLEST YEAR IN THE SERIES", 1980: "FIRST YEAR ABOVE +0.5°C",
        1998: "A NEW HIGH: +0.90°C", 2010: "FIRST YEAR ABOVE +1°C", 2016: "NEW RECORD: +1.32°C",
        2023: "NEW RECORD: +1.48°C", 2024: "HOTTEST YEAR: FIRST ABOVE +1.5°C", 2025: "3RD HOTTEST YEAR"}
def era_line(y): return "SLOW AND STEADY" if y < 1980 else ("THE CLIMB STARTS" if y < 2010 else "HOT DECADE")
def hud(c, T):
    W = c.t; yr = year_at(T); k = day_at(T)
    W.rectangle([16, 18, 344, 122], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 121, 344, 122], fill=INK)
    if k is not None:
        v_age = T - t_day(k)
        text(W, 28, 22, "WORLD, NOV 2026 · VS 1850-1900", fill=INK2)
        text(W, 28, 44, "ABOVE +2°C", size=40, fill=HOT)
        text(W, 334, 44, f"DAY {k + 1}", size=40, fill=GOLD, align="r")
        line = "+2.3°C · +4.1°F, HIGHEST ON RECORD" if k == ND - 1 else f"{k + 1} DAY{'S' if k else ''} IN A ROW"
        text(W, 28, 92, line, fill=(150, 20, 24) if k == ND - 1 else INK)
        W.rectangle([16, 128, 344, 160], fill=(250, 250, 252)); W.rectangle([16, 128, 19, 160], fill=HOT)
        sub = "OLD RECORD: 3 DAYS (FEB 2024)" if 2 <= k <= 6 else ("PRELIMINARY DATA · 28 NOV 2026" if k == ND - 1 else "THE PLANET'S DAILY MEAN")
        n = int(min(60, 3 + v_age * 200)); text(W, 28, 134, sub[:n], fill=INK)
        return
    if yr is None or T >= B_BREAK * BEAT:
        text(W, 28, 22, "WORLD TEMP VS 1850-1900", fill=INK2)
        if T >= B_BREAK * BEAT:
            text(W, 28, 44, "THEN...", size=40, fill=INK)
            text(W, 334, 44, "2026", size=40, fill=HOT, align="r")
            text(W, 28, 92, "NOVEMBER. DAY BY DAY.", fill=INK2)
        else:
            text(W, 28, 44, "...", size=40, fill=INK)
        return
    v = A[yr]; age = T - t_year(yr)
    text(W, 28, 22, "WORLD TEMP VS 1850-1900", fill=INK2)
    s = fmt(v)
    text(W, 28, 44, s, size=40, fill=GOLD if age < 0.25 else INK)
    text(W, 334, 44, str(yr), size=40, fill=GOLD, align="r")
    text(W, 28, 92, fmtF(v) + "  (YEAR AVERAGE)", fill=INK2)
    W.rectangle([16, 128, 344, 160], fill=(250, 250, 252)); W.rectangle([16, 128, 19, 160], fill=heat(v))
    line = NOTE.get(yr, era_line(yr))
    n = int(min(60, 3 + age * 200))
    text(W, 28, 134, line[:max(0, n)], fill=INK if yr in NOTE else INK2)

BANNERS = {1980: ("+0.5°C · +0.9°F", "FIRST TIME, 1980", False, 4),
           Y_UP1: ("+1°C", "+1.8°F · FIRST TIME, 2010", True, 4),
           Y_UP2: ("+1.60°C", "+2.88°F · HOTTEST YEAR", True, 4)}
def banner(c, T):
    W = c.t; k = day_at(T)
    if k is None and B_BREAK * BEAT <= T:
        a = T - B_BREAK * BEAT
        tt, sub, big = "2026", "NOW LISTEN DAY BY DAY", True
    elif k is not None and k in (0, ND - 1):
        a = T - t_day(k)
        if k == 0: tt, sub, big = "DAY 1 ABOVE +2°C", "+3.6°F, ACROSS THE PLANET", False
        else: tt, sub, big = "+2.3°C", "+4.1°F · 10 DAYS IN A ROW", True
        if a > (2 if k == 0 else HOLD_B + 1) * BEAT: return
    else:
        yr = year_at(T)
        if yr not in BANNERS or T >= B_BREAK * BEAT: return
        tt, sub, big, hb = BANNERS[yr]; a = T - t_year(yr)
        if not (0.05 < a < hb * BEAT): return
    yb, bx = 396, 160
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30)
    W.rectangle([bx - w / 2, yb, bx + w / 2, yb + (62 if big else 42)], fill=CREAM)
    W.rectangle([bx - w / 2, yb, bx + w / 2, yb + 2], fill=HOT)
    if big:
        text(W, bx, yb + 4, tt, size=40, fill=INK, align="c")
        if a > 0.25: text(W, bx, yb + 40, sub, fill=HOT, align="c")
    else:
        text(W, bx, yb + 3, tt, fill=INK, align="c")
        if a > 0.25: text(W, bx, yb + 21, sub, fill=HOT, align="c")

def frame_ctx(T):
    c = Ctx(np.zeros((AH, AW, 3), np.uint8)); draw_scene(c, T); return c

def sc_intro(t):
    T = t; c = frame_ctx(T); W = c.t
    W.rectangle([16, 18, 344, 172], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 171, 344, 172], fill=INK)
    text(W, 28, 26, "EARTH HAS", size=40, fill=INK)
    if t > 0.35: text(W, 28, 64, "A FEVER", size=40, fill=HOT)
    if t > 1.0: text(W, 28, 112, "EVERY NOTE = ONE YEAR SINCE 1940", fill=INK2)
    if t > 1.6: text(W, 28, 140, "HOTTER = HIGHER NOTE", fill=INK2)
    if t > 2.2:
        W.rectangle([30, 396, 290, 438], fill=CREAM); W.rectangle([30, 396, 290, 398], fill=GOLD)
        text(W, 160, 399, "WORLD AVERAGE TEMPERATURE", fill=INK, align="c")
        text(W, 160, 418, "VS 1850-1900 (PRE-INDUSTRIAL)", fill=INK2, align="c")
    return c

def sc_main(name):
    def f(t):
        T = START[name] + t
        c = frame_ctx(T); hud(c, T); banner(c, T)
        return c
    return f

def sc_outro(t):
    T = START["outro"] + t
    c = frame_ctx(T); W = c.t
    W.rectangle([16, 30, 344, 360], fill=CREAM); W.rectangle([16, 30, 344, 32], fill=HOT)
    text(W, 180, 40, "WORLD TEMP VS 1850-1900", fill=INK2, align="c")
    rows = [("1940", "+0.19°C", "+0.35°F · YEAR AVERAGE", COOL), ("2024", "+1.60°C", "+2.88°F · HOTTEST YEAR", GOLD),
            ("28 NOV 2026", "+2.3°C", "+4.1°F · HOTTEST DAY", HOT)]
    for j, (a, b, s, col) in enumerate(rows):
        if t > 0.3 + j * 0.7:
            y = 66 + j * 64
            text(W, 30, y, a, fill=col); text(W, 330, y - 6, b, size=40, fill=INK, align="r")
            text(W, 330, y + 32, s, fill=INK2, align="r")
    if t > 2.6:
        text(W, 180, 262, "10 DAYS IN A ROW ABOVE +2°C", fill=HOT, align="c")
        text(W, 180, 282, "(OLD RECORD: 3 DAYS)", fill=INK2, align="c")
    if t > 3.6:
        text(W, 180, 310, "NOT THE PARIS LIMIT YET:", fill=INK, align="c")
        text(W, 180, 330, "THAT ONE IS A ~20-YEAR AVERAGE", fill=INK, align="c")
    if t > 4.6:
        W.rectangle([0, 466, 360, 640], fill=CREAM)
        text(W, 180, 486, "WHERE WILL 2026 LAND?", fill=GOLD, align="c")
        text(W, 180, 526, "DATA: COPERNICUS C3S / ERA5", fill=INK2, align="c")
        text(W, 180, 546, "NOV 2026 = PRELIMINARY (CLIMATE PULSE),", fill=INK2, align="c")
        text(W, 180, 566, "STREAK + PEAK AS REPORTED 30 NOV", fill=INK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "early": sc_main("early"), "rise": sc_main("rise"), "hot": sc_main("hot"),
           "fever": sc_main("fever"), "outro": sc_outro}

def compose_light(c):
    art = np.array(c.art)
    big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt)
    tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    c = SCENEFN[name](t)
    fr = compose_light(c)
    ki = np.searchsorted(KICKS, T, side="right") - 1
    kp = math.exp(-(T - KICKS[ki]) / 0.08) if ki >= 0 else 0.0
    z = 1.0 + (0.010 + (0.012 if day_at(T) is not None else 0)) * kp * FXK
    if z > 1.0005: fr = warp(fr, z, 0, 0, z)
    k = day_at(T)
    if k is not None and 0 <= T - t_day(k) < 0.12:             # red flash on each fever day
        f = (1 - (T - t_day(k)) / 0.12) * (0.30 if k == ND - 1 else 0.16) * FXK * 2
        fr = (fr * (1 - f) + np.array((220, 40, 30)) * f).astype(np.uint8)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.8)) / 0.8)
        if f > 0: fr = (fr * (1 - f) + np.array(CREAM) * f).astype(np.uint8)
    if name == "intro":
        f = 1 - ease(t / 0.25)
        if f > 0: fr = (fr * (1 - f) + np.array(CREAM) * f).astype(np.uint8)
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
    n = int((TOTAL + 2.5) * SR)
    L = np.zeros(n); R = np.zeros(n); fxL = np.zeros(n); fxR = np.zeros(n)
    rng = np.random.default_rng(23)
    def add(buf, i, x):
        j = min(n, i + len(x)); buf[i:j] += x[:j - i]
    def put(t, x, pan=0.0, send=0.0):
        i = int(t * SR)
        if i >= n: return
        add(L, i, x * (1 - pan) ** 0.5 * 0.9); add(R, i, x * (1 + pan) ** 0.5 * 0.9)
        if send: add(fxL, i, x * send); add(fxR, i, x * send)
    for t, k, kw in EV:
        v = kw.get("v", 0.3)
        if k in ("keys", "pad"):
            d = kw["d"]; m_ = int((d + 0.6) * SR); tt = np.arange(m_) / SR
            for j, m in enumerate(kw["ch"]):
                f = mtof(m)
                if k == "keys":
                    e = env(m_, 0.004, 0.9) * np.clip((d + 0.12 - tt) / 0.12, 0, 1)
                    mod = np.sin(2 * np.pi * f * tt) * 1.2 * np.exp(-tt / 0.15)
                    x = (np.sin(2 * np.pi * f * tt + mod) + 0.2 * np.sin(4 * np.pi * f * tt) * np.exp(-tt / 0.3)) * e
                    put(t + j * 0.006, x * v * 0.5, pan=-0.35 + 0.23 * j, send=0.10)
                else:
                    e = np.minimum(1, tt / 0.6) * np.clip((d + 0.5 - tt) / 0.5, 0, 1)
                    x = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt)) * e
                    put(t, x * v * 0.4, pan=-0.4 + 0.27 * j, send=0.2)
        elif k == "arp":
            m_ = int(0.18 * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            x = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(6 * np.pi * f * tt)) * env(m_, 0.002, 0.06)
            put(t, x * v, pan=0.45, send=0.15)
        elif k == "bass":
            d = kw["d"]; m_ = int((d + 0.08) * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            x = np.tanh(2.0 * np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * env(m_, 0.004, 0.5) * np.clip((d + 0.04 - tt) / 0.05, 0, 1)
            put(t, x * v * 0.8)
        elif k in ("kick", "heart", "boom"):
            dur = {"kick": 0.38, "heart": 0.3, "boom": 1.6}[k]
            m_ = int(dur * SR); tt = np.arange(m_) / SR
            base, sw, dec = {"kick": (48, 110, 0.14), "heart": (52, 40, 0.10), "boom": (36, 90, 0.7)}[k]
            ph = 2 * np.pi * np.cumsum(base + sw * np.exp(-tt / 0.035)) / SR
            x = np.sin(ph) * env(m_, 0.001, dec)
            if k == "heart": b, a = butter(2, 300 / (SR / 2)); x = lfilter(b, a, x) * 1.6
            put(t, x * v, send=0.15 if k == "boom" else 0)
        elif k == "snare":
            m_ = int(0.28 * SR); tt = np.arange(m_) / SR
            b, a = butter(2, [1200 / (SR / 2), 7000 / (SR / 2)], "band")
            nz = lfilter(b, a, rng.standard_normal(m_)) * env(m_, 0.001, 0.08)
            x = nz * 1.4 + 0.4 * np.sin(2 * np.pi * 200 * tt) * env(m_, 0.001, 0.04)
            put(t, x * v * 0.8, send=0.2)
        elif k in ("hat", "ohat"):
            m_ = int((0.06 if k == "hat" else 0.3) * SR); b, a = butter(2, 8000 / (SR / 2), "high")
            put(t, lfilter(b, a, rng.standard_normal(m_)) * env(m_, 0.001, 0.016 if k == "hat" else 0.12) * v, pan=0.35)
        elif k == "tick":                                       # clock tick: short woody click
            m_ = int(0.05 * SR); tt = np.arange(m_) / SR
            x = (np.sin(2 * np.pi * 2400 * tt) * 0.6 + np.sin(2 * np.pi * 1200 * tt)) * env(m_, 0.0005, 0.008)
            put(t, x * v, pan=-0.4)
        elif k == "bell":
            m_ = int(3.0 * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            x = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt / 0.3)
                 + 0.10 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt / 0.05)) * env(m_, 0.002, 0.9)
            put(t, x * v * 0.55, pan=-0.25, send=0.3)
            put(t + BEAT * 0.75, x * v * 0.12, pan=0.3)
        elif k == "mallet":
            m_ = int(1.2 * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            x = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 4.0 * tt) * np.exp(-tt / 0.03)
                 + 0.2 * np.sin(2 * np.pi * f * 10.0 * tt) * np.exp(-tt / 0.01)) * env(m_, 0.001, 0.32)
            put(t, x * v * 0.62, pan=0.25, send=0.18)
            put(t + BEAT * 0.5, x * v * 0.14, pan=-0.3)
        elif k == "lead":
            m_ = int(1.4 * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            ph = 2 * np.pi * np.cumsum(f * (1 + 0.005 * np.sin(2 * np.pi * 5.5 * tt) * np.minimum(1, tt / 0.3))) / SR
            sq = np.sign(np.sin(ph)) * 0.5 + 0.5 * np.sin(ph)
            b, a = butter(1, 2600 / (SR / 2)); x = lfilter(b, a, sq) * env(m_, 0.01, 0.5)
            put(t, x * v * 0.40, pan=0.0, send=0.35)
            for e_ in (1, 2): put(t + e_ * BEAT * 0.75, x * v * 0.40 * 0.35 ** e_, pan=0.4 * (-1) ** e_)
        elif k == "crash":
            m_ = int(2.2 * SR); b, a = butter(2, 5000 / (SR / 2), "high")
            put(t, lfilter(b, a, rng.standard_normal(m_)) * env(m_, 0.002, 0.6) * v * 0.5, send=0.2)
        elif k == "riser":
            m_ = int(kw["d"] * SR); tt = np.arange(m_) / SR; b, a = butter(2, 2500 / (SR / 2), "high")
            put(t, lfilter(b, a, rng.standard_normal(m_)) * (tt / kw["d"]) ** 2 * v)
    def reverb(x):
        out = np.zeros_like(x)
        for dl, g in ((1557, 0.78), (1617, 0.77), (1491, 0.79), (1422, 0.78)):
            y = x.copy()
            for i in range(dl, len(y), dl): y[i:i + dl] += g * y[i - dl:i][:len(y[i:i + dl])]
            out += y * 0.25
        return out
    b, a = butter(1, 4500 / (SR / 2))
    L += lfilter(b, a, reverb(fxL)) * 0.32; R += lfilter(b, a, reverb(np.roll(fxR, 300))) * 0.32
    b, a = butter(2, 11000 / (SR / 2)); L = lfilter(b, a, L); R = lfilter(b, a, R)
    tt = np.arange(n) / SR; duck = np.ones(n)
    for kt in KICKS:
        i0 = int(kt * SR); i1 = min(n, i0 + int(0.25 * SR))
        if i0 < n: duck[i0:i1] = np.minimum(duck[i0:i1], 1 - 0.22 * np.exp(-np.arange(i1 - i0) / SR / 0.08))
    L *= duck; R *= duck
    fade = np.clip((TOTAL - tt) / 2.0, 0, 1); L *= fade; R *= fade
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
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.1f}.png")
    elif mode == "info":
        from collections import Counter
        print(round(TOTAL, 2), {n: round(d, 2) for n, d in SC}, Counter(k for _, k, _ in EV))
        print("key up bars", BAR_UP1, BAR_UP2, "years", Y_UP1, Y_UP2, "D_OFF", round(D_OFF, 3))
        print([(y, A[y], round(t_year(y), 2), year_pitch(y)) for y in YEARS][::5])
        print([(k, DAYS[k], round(t_day(k), 2), day_pitch(k)) for k in range(ND)])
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
