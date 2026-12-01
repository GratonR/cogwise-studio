"""BEEPMELODY — LONG FORMAT. EARTH'S FEVER → 2100. ~3 min 10, 1080×1920.
Past: every year 1940 -> 2025 = one note (ERA5, C3S, vs 1850-1900), same song as earth_fever.
2026: C3S statistical prediction (+1.56 to +1.61 °C), shown as an estimate.
Then the five IPCC AR6 futures (Table SPM.1), one after the other, from the lowest to the highest emissions.
Each future = one note per 2 years, 2026 -> 2100, on a line that joins the IPCC 20-year averages
(2021-2040 -> 2030, 2041-2060 -> 2050, 2081-2100 -> 2090) starting from the observed 2006-2025 ERA5 average (2016).
Only the IPCC numbers are ever printed for the future; the joining line is a drawing (said on screen).
Finale: where today's policies lead, ~+2.8 °C this century (UNEP Emissions Gap Report 2025).
Data: earth_2100.csv (2 sources per figure). Engine untouched (v2 / pi).

    python3 earth_2100.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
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
SOLO = False                                                   # True in the one-future shorts: hide the other futures

# ================= data =================
ROWS = list(csv.DictReader(open(os.path.join(HERE, "earth_2100.csv"))))
A = {int(r["date"]): float(r["value"]) for r in ROWS if r["kind"] == "year"}
Y0, Y1 = 1940, 2025
YEARS = list(range(Y0, Y1 + 1)); NY = len(YEARS)
assert NY == 86
PER = ("2021-2040", "2041-2060", "2081-2100"); PMID = (2030, 2050, 2090)
SSPS = ["SSP1-1.9", "SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]
TAB = {s: {} for s in SSPS}
for r in ROWS:
    if r["kind"] == "ssp": TAB[r["label"]][r["date"]] = (float(r["value"]), float(r["lo"]), float(r["hi"]))
assert all(len(TAB[s]) == 3 for s in SSPS)
NICK = {"SSP1-1.9": "VERY LOW EMISSIONS", "SSP1-2.6": "LOW EMISSIONS", "SSP2-4.5": "MIDDLE OF THE ROAD",
        "SSP3-7.0": "HIGH EMISSIONS", "SSP5-8.5": "VERY HIGH EMISSIONS"}
UNEP = [float(r["value"]) for r in ROWS if r["kind"] == "unep"][0]
P26 = [r for r in ROWS if r["kind"] == "c3s2026"][0]; E26, E26LO, E26HI = float(P26["value"]), float(P26["lo"]), float(P26["hi"])
AVG20 = sum(A[y] for y in range(2006, 2026)) / 20                     # observed 20-year average, centred on 2016
def path(s, y):                                                       # drawing line joining the IPCC 20-yr averages
    pts = [(2016, AVG20)] + [(m, TAB[s][p][0]) for m, p in zip(PMID, PER)]
    if y >= pts[-1][0]: return pts[-1][1]
    for (x0, v0), (x1, v1) in zip(pts, pts[1:]):
        if x0 <= y <= x1: return v0 + (v1 - v0) * (y - x0) / (x1 - x0)
    return AVG20
FY = list(range(2026, 2101, 2)); NF = len(FY)                          # 38 notes per future
assert NF == 38
def fF(c): return c * 1.8
def fmt(c, n=2): return f"+{c:.{n}f}°C"
def fmtF(c, n=2): return f"+{fF(c):.{n}f}°F"
RUNMAX = {}
_m = -9
for y in YEARS: _m = max(_m, A[y]); RUNMAX[y] = _m

# ================= palette =================
INK = (40, 34, 52); INK2 = (110, 100, 120); CREAM = (252, 247, 238); WHITE = (255, 255, 255)
COOL = (70, 130, 200); HOT = (222, 64, 44); GOLD = (236, 160, 40); DARK = (150, 20, 24)
SCOL = [(60, 150, 110), (70, 130, 200), (236, 160, 40), (222, 64, 44), (150, 20, 24)]   # one colour per future
def heat(c):
    f = max(0.0, min(1.0, c / 1.7))
    if f < 0.35: return v2.mix((52, 110, 190), (226, 232, 240), f / 0.35)
    if f < 0.6: return v2.mix((226, 232, 240), (246, 176, 120), (f - 0.35) / 0.25)
    return v2.mix((246, 176, 120), (196, 36, 36), (f - 0.6) / 0.4)

# ================= timeline (beats) =================
BPM = 116.0; BEAT = 60.0 / BPM
INTRO_B = 8
def b_year(y): return INTRO_B + (y - Y0)
def t_year(y): return b_year(y) * BEAT
B26 = b_year(Y1) + 1; B26_N = 8                                        # 2026 bridge
B_FORK = B26 + B26_N; FORK_N = 8
S_LAB, S_HOLD = 4, 4; SB = S_LAB + NF + S_HOLD                          # one future = 46 beats
def b_s(k): return B_FORK + FORK_N + k * SB
def b_note(k, j): return b_s(k) + S_LAB + j
B_FIN = b_s(5); FIN_N = 16
B_OUT = B_FIN + FIN_N; OUT_N = 16
B_END = B_OUT + OUT_N; TOTAL = B_END * BEAT
SCB = [("intro", 0, INTRO_B), ("past1", INTRO_B, b_year(1983)), ("past2", b_year(1983), B26), ("fork", B26, b_s(0))] + \
      [(f"f{k}", b_s(k), b_s(k) + SB) for k in range(5)] + [("finale", B_FIN, B_OUT), ("outro", B_OUT, B_END)]
NAMES = [n for n, _, _ in SCB]; START = {n: a * BEAT for n, a, _ in SCB}; DUR = {n: (b - a) * BEAT for n, a, b in SCB}

def year_at(T):
    if T < t_year(Y0) or T >= B26 * BEAT: return None
    return min(Y1, Y0 + int((T - t_year(Y0)) / BEAT))
def fut_at(T):                                                        # -> (k, j or None) inside a future block
    b = T / BEAT
    for k in range(5):
        if b_s(k) <= b < b_s(k) + SB:
            j = int(b - b_s(k) - S_LAB)
            return k, (min(NF - 1, j) if j >= 0 else None)
    return None
def level_at(T):
    b = T / BEAT; y = year_at(T)
    if y is not None: return A[y]
    if b < INTRO_B: return A[Y0]
    if b < B_FORK: return E26
    f = fut_at(T)
    if f: k, j = f; return path(SSPS[k], FY[j]) if j is not None else path(SSPS[k], 2026)
    if b < B_OUT: return UNEP
    return UNEP

# ================= music plan =================
CH = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]           # Fm, Db, Ab, Eb
ROOT = 53
def first_above(th): return min(y for y in YEARS if A[y] > th)
Y_UP1, Y_UP2 = first_above(1.0), first_above(1.5)
BAR_UP1 = math.ceil(b_year(Y_UP1) / 4); BAR_UP2 = math.ceil(b_year(Y_UP2) / 4)
def fut_raw(b):
    for k in range(5):
        if b_s(k) <= b < b_s(k) + SB: return k, int(b - b_s(k) - S_LAB)
    return None
def fut_val(k, jr): return path(SSPS[k], FY[max(0, min(NF - 1, jr))])
def fut_key(v): return 2 + (v > 2.0) + (v > 3.0) + (v > 4.0)
def key_at_bar(bar):
    b = bar * 4
    if b < B_FORK: return (1 if bar >= BAR_UP1 else 0) + (1 if bar >= BAR_UP2 else 0)
    if b >= B_FIN: return 3
    f = fut_raw(b)
    if f: return fut_key(fut_val(*f)) if f[1] >= 0 else 2
    return 2
def chord_at(beat):
    bar = int(beat // 4); k = key_at_bar(bar); c = CH[bar % 4]
    return [ROOT + k + x for x in c], ROOT - 12 + k + c[0]
def ladder(beat):
    ch, _ = chord_at(beat); r = ch[0] + 12; iv = [0, ch[1] - ch[0], ch[2] - ch[0]]
    return [r + o + i for o in (0, 12) for i in iv]
VMAX = max(A.values())
def year_pitch(y):
    L = ladder(b_year(y)); return L[int(round(max(0.0, A[y]) / VMAX * (len(L) - 1)))]
MOTIF = [0, 1, 0, 2]
def fut_pitch(k, j):
    b = b_note(k, j); L = ladder(b); v = fut_val(k, j)
    i = int(round((v - 1.0) / 3.6 * 4)); i = max(0, min(5, i + MOTIF[j % 4] // (1 if v > 1.8 else 2)))
    return L[i]
def pvoice(y): return "mallet" if y < 1980 else ("bell" if y < 2010 else "lead")
FVOICE = ["mallet", "mallet", "bell", "lead", "lead"]

EV = []
def ev(t, kind, **kw): EV.append((t, kind, kw))
def drums(t, pos, lv, b):
    if lv > 3.0:
        ev(t, "kick", v=0.6)
        if pos in (1, 3): ev(t, "snare", v=0.32)
        for h in range(4): ev(t + h * BEAT / 4, "hat", v=0.08 if h % 2 else 0.05)
        ev(t + BEAT / 2, "ohat", v=0.05)
    else:
        if pos in (0, 2): ev(t, "kick", v=0.55)
        if lv > 0.5 and pos == 1: ev(t + BEAT / 2, "kick", v=0.32)
        if pos in (1, 3): ev(t, "snare", v=0.18 if lv <= 0.5 else 0.30)
        nh = 2 if lv <= 1.0 else 4
        for h in range(nh): ev(t + h * BEAT / nh, "hat", v=0.07 if h % 2 else 0.05)
def build():
    ev(0.08, "bell", m=ladder(0)[3], v=0.42)
    for b in range(B_END):
        t = b * BEAT; bar, pos = divmod(b, 4); ch, ro = chord_at(b)
        if b < B26:                                                       # the past, as in the short
            y = year_at(t + 1e-6); lv = RUNMAX[y] if y is not None else 0.2
            if pos == 0: ev(t, "keys", ch=ch, d=1.4 * BEAT, v=0.18)
            if pos == 2 and lv > 0.5: ev(t + BEAT / 2, "keys", ch=ch, d=0.45 * BEAT, v=0.11)
            if lv > 1.5 and pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.10)
            if b < INTRO_B - 4: continue
            ev(t, "bass", m=ro, d=BEAT * (0.8 if lv <= 0.5 else 0.4), v=0.30)
            if lv > 0.5: ev(t + BEAT / 2, "bass", m=ro + (12 if pos % 2 else 7), d=BEAT * 0.35, v=0.20)
            if t >= t_year(Y0) - 1e-6:
                drums(t, pos, lv, b)
                if lv > 1.0:
                    for h in range(4): ev(t + h * BEAT / 4, "arp", m=ch[h % 3] + 12 * (1 + (h == 3)), v=0.05)
            continue
        if b < B_FORK:                                                     # 2026: the clock, one estimated note
            if pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.14)
            ev(t, "tick", v=0.28); ev(t + BEAT / 2, "tick", v=0.16)
            continue
        if b < b_s(0):                                                     # the fork: five roads
            if pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.15); ev(t, "keys", ch=ch, d=1.6 * BEAT, v=0.15)
            if b >= b_s(0) - 4: ev(t, "bass", m=ro, d=BEAT * 0.8, v=0.26)
            if b == b_s(0) - 2: ev(t, "riser", d=2 * BEAT, v=0.14)
            continue
        f = fut_raw(b)
        if f:
            k, jr = f
            if jr < 0:                                                     # label: back to 2026, sparse
                if pos == 0: ev(t, "keys", ch=ch, d=1.6 * BEAT, v=0.16)
                ev(t, "tick", v=0.22)
                if jr == -1: ev(t, "riser", d=BEAT, v=0.10)
                continue
            if jr >= NF:                                                   # hold on the 2081-2100 value
                if jr == NF: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.16)
                if pos == 0 or jr == NF: ev(t, "keys", ch=ch, d=1.6 * BEAT, v=0.14)
                if k == 4: ev(t, "heart", v=0.40); ev(t + BEAT * 0.25, "heart", v=0.28)
                continue
            lv = fut_val(k, jr)
            if pos == 0: ev(t, "keys", ch=ch, d=1.4 * BEAT, v=0.18)
            if pos == 2: ev(t + BEAT / 2, "keys", ch=ch, d=0.45 * BEAT, v=0.11)
            if lv > 1.5 and pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.10 + 0.02 * min(3, lv - 1.5))
            ev(t, "bass", m=ro, d=BEAT * (0.8 if lv <= 2.0 else 0.4), v=0.30)
            if lv > 2.0: ev(t + BEAT / 2, "bass", m=ro + (12 if pos % 2 else 7), d=BEAT * 0.35, v=0.20)
            drums(t, pos, lv if lv > 3.0 else min(lv, 1.2), b)
            if lv > 2.5:
                for h in range(4): ev(t + h * BEAT / 4, "arp", m=ch[h % 3] + 12 * (1 + (h == 3)), v=0.05)
            if lv > 4.0 and pos in (1, 3): ev(t + BEAT * 0.5, "heart", v=0.34)
            continue
        if b < B_OUT:                                                      # finale: today's policies
            fb = b - B_FIN
            if pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.15); ev(t, "keys", ch=ch, d=1.4 * BEAT, v=0.16)
            if fb >= 4:
                ev(t, "bass", m=ro, d=BEAT * 0.4, v=0.26); ev(t + BEAT / 2, "bass", m=ro + 7, d=BEAT * 0.3, v=0.16)
                if pos in (0, 2): ev(t, "kick", v=0.45)
                if pos in (1, 3): ev(t, "snare", v=0.22)
            continue
        if pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.13)              # outro
        if pos == 0 and b < B_END - 4: ev(t, "keys", ch=ch, d=1.6 * BEAT, v=0.13)
        if pos == 2 and b < B_END - 4: ev(t + BEAT / 2, "keys", ch=ch, d=0.5 * BEAT, v=0.08)
    for y in YEARS: ev(t_year(y), pvoice(y), m=year_pitch(y), v=0.40 + 0.22 * min(1.0, A[y] / VMAX))
    L26 = ladder(B26); ev(B26 * BEAT, "bell", m=L26[5], v=0.46)
    for k in range(5):
        for j in range(NF):
            v = fut_val(k, j); ev(b_note(k, j) * BEAT, FVOICE[k], m=fut_pitch(k, j), v=0.38 + 0.24 * min(1.0, (v - 1.0) / 3.4))
            if FY[j] in PMID: ev(b_note(k, j) * BEAT, "crash", v=0.16)
        ev(b_s(k) * BEAT, "crash", v=0.20)
        tf = (b_s(k) + S_LAB + NF) * BEAT; top = ladder(b_s(k) + S_LAB + NF)
        for i, m in enumerate([top[0], top[2], top[3], top[min(5, 2 + k)]]): ev(tf + i * BEAT / 4, "bell", m=m, v=0.34)
        if k >= 3: ev(tf, "boom", v=0.30 + 0.1 * (k - 3))
    for y in (1980, Y_UP1, 2016, Y_UP2): ev(t_year(y), "crash", v=0.22)
    ev(BAR_UP1 * 4 * BEAT, "crash", v=0.20); ev(BAR_UP2 * 4 * BEAT, "crash", v=0.20)
    tu = (B_FIN + 4) * BEAT; Lf = ladder(B_FIN + 4)
    ev(tu, "boom", v=0.5); ev(tu, "crash", v=0.3)
    for i, m in enumerate([Lf[0], Lf[2], Lf[3], Lf[5]]): ev(tu + i * BEAT / 4, "bell", m=m, v=0.40)
    EV.sort(key=lambda e: e[0])
build()
KICKS = sorted(t for t, k, _ in EV if k in ("kick", "boom"))

# ================= drawing (globe + sky from earth_fever) =================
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
def thermo(d, W, c, hot_age, tmax):
    d.rounded_rectangle([TH_X - 4, TH_TOP - 4, TH_X + 4, TH_BOT + 2], radius=4, fill=WHITE, outline=INK2)
    d.ellipse([TH_X - 7, TH_BOT - 2, TH_X + 7, TH_BOT + 12], fill=HOT, outline=INK2)
    def yv(v): return TH_BOT - (TH_BOT - TH_TOP) * v / tmax
    lvl = yv(max(0.0, min(tmax, c)))
    d.rectangle([TH_X - 2, lvl, TH_X + 2, TH_BOT + 2], fill=heat(c) if c < 1.9 else (HOT if c < 3.0 else DARK))
    marks = ((0.0, "0"), (1.0, "1"), (1.5, "1.5"), (2.0, "2")) if tmax < 3 else ((0.0, "0"), (1.5, "1.5"), (2.0, "2"), (3.0, "3"), (4.0, "4"), (5.0, "5"))
    for v, lab in marks:
        yy = yv(v); d.line([TH_X + 5, yy, TH_X + 8, yy], fill=INK2)
        text(W, 2 * TH_X - 18, 2 * yy - 10, lab, fill=INK2, align="r")
    if hot_age is not None and hot_age < 0.3: d.line([TH_X - 6, lvl, TH_X + 6, lvl], fill=WHITE)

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
        d.line([x, cy(max(0.0, A[y])), x, CH_BASE], fill=GOLD if y == yr else heat(A[y]))
    for v, lab in ((1.5, "+1.5°C"), (2.0, "+2°C")):
        for x in range(CH_X0, AW - 2, 3): d.point((x, int(cy(v))), fill=HOT if v == 2.0 else INK2)
        if v == 2.0: text(W, 8, 2 * cy(v) - 18, lab, fill=HOT)
        else: text(W, 352, 2 * cy(v) - 18, lab, fill=INK2, align="r")
    d.line([CH_X0, CH_BASE + 1, CH_X0 + 2 * NY, CH_BASE + 1], fill=INK2)
    for y, al in ((1940, "l"), (1980, "c"), (2010, "c"), (2025, "r")):
        x = CH_X0 + 2 * (y - Y0); text(W, 2 * x + (2 if al == "l" else 4 if al == "r" else 0), 2 * CH_BASE + 4, str(y), fill=INK2, align=al)
    text(W, 352, 2 * ST_Y1 + 4, "1 STRIPE = 1 YEAR", fill=INK2, align="r")

FB = 299; FS = 10.4                                                    # future chart: 0 -> 5.5 °C
def fx(y): return 6 + (y - 1940) * 166 / 160
def fy(v): return FB - FS * v
def chart_future(c, T, k, j, finale=False):
    d = c.a; W = c.t
    d.rectangle([0, 234, AW, 302], fill=CREAM); d.line([0, 234, AW, 234], fill=INK2)
    for y in YEARS: d.line([fx(y), fy(max(0.0, A[y])), fx(y), FB], fill=heat(A[y]))
    for v, col in ((1.5, INK2), (2.0, HOT)):
        for x in range(4, AW - 2, 3): d.point((x, int(fy(v))), fill=col)
    text(W, 8, 2 * fy(2.0) - 18, "+2°C", fill=HOT)
    for kk in range(5):
        s = SSPS[kk]
        if not finale and (k is None or kk > k or (SOLO and kk != k)): continue
        upto = NF - 1 if (finale or kk < k or j is None and kk < k) else (j if j is not None else -1)
        if not finale and kk == k and j is None: upto = -1
        col = SCOL[kk] if (finale or kk == k) else v2.mix(SCOL[kk], CREAM, 0.55)
        pts = [(fx(2016), fy(AVG20))] + [(fx(FY[i]), fy(path(s, FY[i]))) for i in range(upto + 1)]
        if len(pts) > 1: d.line(pts, fill=col, width=1)
        for m, p in zip(PMID, PER):
            if FY[upto] >= m if upto >= 0 else False:
                b_, lo, hi = TAB[s][p]
                if finale and p != "2081-2100": continue
                xx = fx(m) + (kk - 2) * (1 if p == "2081-2100" else 0)
                d.line([xx, fy(lo), xx, fy(hi)], fill=col); d.line([xx - 1, fy(lo), xx + 1, fy(lo)], fill=col); d.line([xx - 1, fy(hi), xx + 1, fy(hi)], fill=col)
                d.point((xx, fy(b_)), fill=INK)
        if upto >= 0 and (finale or kk == k):
            x, y = pts[-1]; d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=col)
    d.line([4, FB + 1, AW - 4, FB + 1], fill=INK2)
    for y, al in ((1940, "l"), (2025, "c"), (2100, "r")):
        text(W, 2 * fx(y) + (-2 if al == "l" else 6 if al == "r" else 0), 2 * FB + 2, str(y), fill=INK2, align=al)
    text(W, 8, 2 * 236, "IPCC 20-YEAR AVERAGES, JOINED", fill=INK2)
    if finale:
        yy = fy(UNEP); d.line([fx(2100) - 30, yy, fx(2100) - 3, yy], fill=INK)
        d.polygon([(fx(2100) - 3, yy - 2), (fx(2100), yy), (fx(2100) - 3, yy + 2)], fill=INK)

def draw_scene(c, T):
    lvl = level_at(T); img = background(T, lvl); img = globe(img, T, lvl)
    c.art = img; c.a = ImageDraw.Draw(c.art); W = c.t
    b = T / BEAT; yr = year_at(T); f = fut_raw(int(b)) if B_FORK <= b < B_FIN else None
    age = None
    if yr is not None: age = T - t_year(yr)
    elif f and 0 <= f[1] < NF: age = T - b_note(f[0], f[1]) * BEAT
    elif B26 <= b < B26 + 1: age = T - B26 * BEAT
    if age is not None and age < 0.4:
        rr = GR + 2 + age * 30; c.a.ellipse([GCX - rr, GCY - rr, GCX + rr, GCY + rr], outline=HOT if lvl > 1.5 else GOLD)
    thermo(c.a, W, lvl, age, 2.4 if b < B_FORK else 5.0)
    if b < B_FORK: chart_years(c, T, yr if yr is not None else (Y1 if b >= B26 else None))
    elif b < b_s(0): chart_future(c, T, None, None)
    elif f: chart_future(c, T, f[0], (min(NF - 1, f[1]) if f[1] >= 0 else None))
    else: chart_future(c, T, None, None, finale=True)

NOTE = {1940: "EVERY NOTE = ONE YEAR", 1956: "COOLEST YEAR IN THE SERIES", 1980: "FIRST YEAR ABOVE +0.5°C",
        1998: "A NEW HIGH: +0.90°C", 2010: "FIRST YEAR ABOVE +1°C", 2016: "NEW RECORD: +1.32°C",
        2023: "NEW RECORD: +1.48°C", 2024: "HOTTEST YEAR: FIRST ABOVE +1.5°C", 2025: "3RD HOTTEST YEAR"}
def era_line(y): return "SLOW AND STEADY" if y < 1980 else ("THE CLIMB STARTS" if y < 2010 else "HOT DECADE")
def box(W): W.rectangle([16, 18, 344, 122], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 121, 344, 122], fill=INK)
def strip(W, s, col, age):
    W.rectangle([16, 128, 344, 160], fill=(250, 250, 252)); W.rectangle([16, 128, 19, 160], fill=col)
    n = int(min(60, 3 + age * 200)); text(W, 28, 134, s[:max(0, n)], fill=INK)
def per_of(y): return 0 if y <= 2040 else (1 if y <= 2060 else 2)
def hud(c, T):
    W = c.t; b = T / BEAT; yr = year_at(T)
    if yr is not None:
        v = A[yr]; age = T - t_year(yr); box(W)
        text(W, 28, 22, "WORLD TEMP VS 1850-1900", fill=INK2)
        text(W, 28, 44, fmt(v), size=40, fill=GOLD if age < 0.25 else INK); text(W, 334, 44, str(yr), size=40, fill=GOLD, align="r")
        text(W, 28, 92, fmtF(v) + "  (YEAR AVERAGE)", fill=INK2)
        strip(W, NOTE.get(yr, era_line(yr)), heat(v), age); return
    if b < INTRO_B: return
    if b < B_FORK:
        age = T - B26 * BEAT; box(W)
        text(W, 28, 22, "2026 · NOT OVER YET", fill=INK2)
        text(W, 28, 44, "ON TRACK", size=40, fill=INK); text(W, 334, 44, "2026", size=40, fill=HOT, align="r")
        text(W, 28, 92, f"FOR {fmt(E26LO)} TO {fmt(E26HI)}", fill=HOT)
        strip(W, "C3S PREDICTION · LIKELY 2ND HOTTEST", HOT, age); return
    if b < b_s(0):
        age = T - B_FORK * BEAT; box(W)
        text(W, 28, 22, "WHAT HAPPENS NEXT?", fill=INK2)
        text(W, 28, 44, "5 FUTURES", size=40, fill=INK); text(W, 334, 44, "2100", size=40, fill=GOLD, align="r")
        text(W, 28, 92, "IPCC 2021 · IT DEPENDS ON EMISSIONS", fill=INK2)
        strip(W, "EVERY NOTE = 2 YEARS · 20-YEAR AVERAGES", GOLD, age); return
    f = fut_raw(int(b))
    if f:
        k, jr = f; s = SSPS[k]; box(W)
        text(W, 28, 22, f"FUTURE {k + 1} OF 5 · {s}", fill=SCOL[k] if k != 2 else INK2)
        if jr < 0:
            age = T - b_s(k) * BEAT
            text(W, 28, 44, NICK[s].split(" EMISSIONS")[0] if len(NICK[s]) > 16 else NICK[s], size=40, fill=SCOL[k])
            text(W, 28, 92, "BACK TO 2026...", fill=INK2); strip(W, "EVERY NOTE = 2 YEARS", SCOL[k], age); return
        if jr >= NF:
            age = T - (b_s(k) + S_LAB + NF) * BEAT; bb, lo, hi = TAB[s]["2081-2100"]
            text(W, 28, 44, fmt(bb, 1), size=40, fill=SCOL[k] if k != 2 else GOLD); text(W, 334, 44, "2100", size=40, fill=INK, align="r")
            text(W, 28, 92, fmtF(bb, 1) + " · 2081-2100 AVERAGE", fill=INK2)
            strip(W, f"VERY LIKELY RANGE: +{lo}°C TO +{hi}°C", SCOL[k], age); return
        y = FY[jr]; v = path(s, y); age = T - b_note(k, jr) * BEAT; anchor = y in PMID
        text(W, 28, 44, fmt(v, 1), size=40, fill=GOLD if (anchor and age < 0.6) else INK)
        text(W, 334, 44, str(y), size=40, fill=GOLD, align="r")
        text(W, 28, 92, NICK[s], fill=INK2)
        p = PER[per_of(y)]; bb, lo, hi = TAB[s][p]
        strip(W, f"IPCC {p}: +{bb}°C ({lo} TO {hi})", SCOL[k], age if anchor else 1.0); return
    if b < B_OUT:
        age = T - (B_FIN + 4) * BEAT; box(W)
        text(W, 28, 22, "AND WHERE ARE WE HEADED?", fill=INK2)
        if age >= 0:
            text(W, 28, 44, fmt(UNEP, 1), size=40, fill=HOT); text(W, 334, 44, "2100", size=40, fill=INK, align="r")
            text(W, 28, 92, "ABOUT " + fmtF(UNEP, 1) + " · TODAY'S POLICIES", fill=INK)
            strip(W, "UN EMISSIONS GAP REPORT 2025", HOT, age)
        else: text(W, 28, 44, "...", size=40, fill=INK)

BANNERS = {1980: ("+0.5°C · +0.9°F", "FIRST TIME, 1980", False, 4),
           Y_UP1: ("+1°C", "+1.8°F · FIRST TIME, 2010", True, 4),
           Y_UP2: ("+1.60°C", "+2.88°F · HOTTEST YEAR", True, 4)}
def draw_banner(W, tt, sub, big, a, col=HOT):
    yb, bx = 396, 160
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30)
    W.rectangle([bx - w / 2, yb, bx + w / 2, yb + (62 if big else 42)], fill=CREAM); W.rectangle([bx - w / 2, yb, bx + w / 2, yb + 2], fill=col)
    if big:
        text(W, bx, yb + 4, tt, size=40, fill=INK, align="c")
        if a > 0.25: text(W, bx, yb + 40, sub, fill=col, align="c")
    else:
        text(W, bx, yb + 3, tt, fill=INK, align="c")
        if a > 0.25: text(W, bx, yb + 21, sub, fill=col, align="c")
def banner(c, T):
    W = c.t; b = T / BEAT; yr = year_at(T)
    if yr is not None:
        if yr in BANNERS:
            tt, sub, big, hb = BANNERS[yr]; a = T - t_year(yr)
            if 0.05 < a < hb * BEAT: draw_banner(W, tt, sub, big, a)
        return
    if B26 <= b < B26 + 6: draw_banner(W, "2026", "SO FAR: HOTTER THAN 2025", True, T - B26 * BEAT); return
    if B_FORK + 2 <= b < b_s(0): draw_banner(W, "FROM LOWEST", "TO HIGHEST EMISSIONS", False, T - (B_FORK + 2) * BEAT, GOLD); return
    f = fut_raw(int(b))
    if f:
        k, jr = f; s = SSPS[k]
        if jr < 0: draw_banner(W, f"FUTURE {k + 1}", s, True, T - b_s(k) * BEAT, SCOL[k]); return
        if jr >= NF:
            bb, lo, hi = TAB[s]["2081-2100"]
            draw_banner(W, fmt(bb, 1), f"{fmtF(bb, 1)} BY 2081-2100", True, T - (b_s(k) + S_LAB + NF) * BEAT, SCOL[k]); return
        j50 = FY.index(2050)
        if j50 <= jr < j50 + 3:
            bb, lo, hi = TAB[s]["2041-2060"]
            draw_banner(W, f"2050s: {fmt(bb, 1)}", f"{fmtF(bb, 1)} · RANGE {lo}-{hi}°C", False, T - b_note(k, j50) * BEAT, SCOL[k])
        return
    if B_FIN + 4 <= b < B_FIN + 12: draw_banner(W, fmt(UNEP, 1), "TODAY'S POLICIES, BY 2100", True, T - (B_FIN + 4) * BEAT, HOT)

def frame_ctx(T):
    c = Ctx(np.zeros((AH, AW, 3), np.uint8)); draw_scene(c, T); return c
def sc_intro(t):
    T = t; c = frame_ctx(T); W = c.t
    W.rectangle([16, 18, 344, 172], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 171, 344, 172], fill=INK)
    text(W, 28, 26, "EARTH HAS A FEVER", size=40, fill=INK)
    if t > 0.35: text(W, 28, 64, "WHERE DOES IT GO?", size=40, fill=HOT)
    if t > 1.0: text(W, 28, 112, "EVERY NOTE = ONE YEAR SINCE 1940", fill=INK2)
    if t > 1.6: text(W, 28, 140, "THEN 5 POSSIBLE FUTURES, TO 2100", fill=INK2)
    if t > 2.2:
        W.rectangle([30, 396, 290, 438], fill=CREAM); W.rectangle([30, 396, 290, 398], fill=GOLD)
        text(W, 160, 399, "WORLD AVERAGE TEMPERATURE", fill=INK, align="c"); text(W, 160, 418, "VS 1850-1900 (PRE-INDUSTRIAL)", fill=INK2, align="c")
    return c
def sc_main(name):
    def f(t):
        T = START[name] + t; c = frame_ctx(T); hud(c, T); banner(c, T); return c
    return f
def sc_outro(t):
    T = START["outro"] + t; c = frame_ctx(T); W = c.t
    W.rectangle([16, 24, 344, 372], fill=CREAM); W.rectangle([16, 24, 344, 26], fill=HOT)
    text(W, 180, 32, "BY 2081-2100, VS 1850-1900", fill=INK2, align="c")
    for k, s in enumerate(SSPS):
        if t > 0.3 + k * 0.45:
            bb, lo, hi = TAB[s]["2081-2100"]; y = 58 + k * 50
            text(W, 28, y, s, fill=SCOL[k] if k != 2 else GOLD); text(W, 28, y + 20, NICK[s], fill=INK2)
            text(W, 334, y - 4, fmt(bb, 1), size=40, fill=INK, align="r")
    if t > 2.8:
        text(W, 180, 316, f"TODAY'S POLICIES: ABOUT {fmt(UNEP, 1)} · {fmtF(UNEP, 1)}", fill=HOT, align="c")
        text(W, 180, 340, "EVERY TENTH OF A DEGREE COUNTS", fill=INK, align="c")
    if t > 4.0:
        W.rectangle([0, 466, 360, 640], fill=CREAM)
        text(W, 180, 480, "WHICH FUTURE DO YOU HEAR?", fill=GOLD, align="c")
        text(W, 180, 516, "DATA: COPERNICUS C3S / ERA5 (1940-2025),", fill=INK2, align="c")
        text(W, 180, 536, "IPCC AR6 WGI 2021 (TABLE SPM.1),", fill=INK2, align="c")
        text(W, 180, 556, "UNEP EMISSIONS GAP REPORT 2025.", fill=INK2, align="c")
        text(W, 180, 580, "LINES JOIN THE 20-YEAR AVERAGES", fill=INK2, align="c")
    return c
SCENEFN = {n: sc_main(n) for n in NAMES}; SCENEFN["intro"] = sc_intro; SCENEFN["outro"] = sc_outro

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)
def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000)); c = SCENEFN[name](t); fr = compose_light(c)
    ki = np.searchsorted(KICKS, T, side="right") - 1
    kp = math.exp(-(T - KICKS[ki]) / 0.08) if ki >= 0 else 0.0
    z = 1.0 + 0.010 * kp * FXK
    if z > 1.0005: fr = warp(fr, z, 0, 0, z)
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
        print(round(TOTAL, 2), {n: round(d, 2) for n, d in DUR.items()}, Counter(k for _, k, _ in EV))
        print("AVG20", round(AVG20, 3), "fork at", round(B_FORK * BEAT, 1), "finale at", round(B_FIN * BEAT, 1))
        for k, s in enumerate(SSPS): print(s, [round(fut_val(k, j), 2) for j in range(0, NF, 6)], [fut_pitch(k, j) for j in range(0, NF, 6)])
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
