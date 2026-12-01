"""BEEPMELODY — EVERY EL NIÑO SINCE 1950. NOAA CPC's Oceanic Niño Index (ONI), one winter (Nov–Jan) per year,
1950 -> 2025, then 2026 = the latest season on file (Jul–Sep 2026, still rising). Data: enso.csv (built by enso_data.py).
Song: loop Dm – Bb – F – C at 100 BPM, one year = one beat. The ONI value picks a degree inside the current chord
(7 chord tones, G3..E5): La Niña = low marimba, El Niño = high bell, neutral = soft pluck. Strong years add an echo,
very strong years a 3-note arpeggio + crash. The 3-year activity (mean |ONI|) drives the arrangement (hats, claps,
extra kicks); cold years darken the bass (low octave drone), warm years add a shimmer pad.
Break: the band stops for one bar before 2026. Drop: 2026 + arpeggio, then the daily record (+3.11 °C, 21 Sep 2026).
Ending: unresolved chord — the season is not over.
Scene (light DA): pixel map of the tropical Pacific with the Niño 3.4 box (warm/cold patch = drawn, its strength = data),
HUD on top, ONI bar graph at the bottom.

    python3 enso.py info out | preview out <scene>:<s> ... | at out <T> ... | audio out/music.wav | render out | final out x.mp4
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

FXK = float(os.environ.get("PI_FX", "0.8"))

# ================= data =================
R = list(csv.DictReader(open(os.path.join(HERE, "enso.csv"))))
for r in R:
    r["year"] = int(r["year"]); r["v"] = float(r["oni_c"])
N = len(R)                       # 77: 1950..2025 (NDJ) + 2026 (JAS)
V = [r["v"] for r in R]
LAST = R[-1]

# ================= timeline: 1 year = 1 beat at 100 BPM =================
BPM = 100.0; BEAT = 60.0 / BPM; S = BEAT / 4            # 0.6 s / 0.15 s
INTRO_B = 4
for i, r in enumerate(R[:-1]): r["beat"] = INTRO_B + i  # beats 4..79
BREAK_B = INTRO_B + N - 1                               # 80..83: the band stops
LAST["beat"] = BREAK_B + 4                              # 84: the drop
CLIMAX_B = LAST["beat"]; OUTRO_B = CLIMAX_B + 16; TOTAL_B = OUTRO_B + 12
for r in R: r["t"] = r["beat"] * BEAT
INTRO = INTRO_B * BEAT; T_BREAK = BREAK_B * BEAT; T_DROP = CLIMAX_B * BEAT; T_OUT = OUTRO_B * BEAT; TOTAL = TOTAL_B * BEAT
T_DAILY = T_DROP + 8 * BEAT                             # daily record banner
YT = [r["t"] for r in R]
def yidx(T): return int(np.searchsorted(YT, T, side="right")) - 1

SC = [("intro", INTRO), ("y1950", (INTRO_B + 25) * BEAT - INTRO), ("y1975", 25 * BEAT), ("y2000", 26 * BEAT),
      ("break", 4 * BEAT), ("climax", 16 * BEAT), ("outro", 12 * BEAT)]
START, acc_ = {}, 0.0
for n_, d in SC: START[n_] = acc_; acc_ += d
DUR = dict(SC); NAMES = [n_ for n_, _ in SC]
assert abs(acc_ - TOTAL) < 1e-6

# ================= music plan =================
PROG = [(2, (2, 5, 9, 0)), (10, (10, 2, 5, 9)), (5, (5, 9, 0, 4)), (0, (0, 4, 7, 2))]   # Dm7  Bbmaj7  Fmaj7  Cadd9
def chord_at(beat): return PROG[int(beat // 4) % 4]
def ladder(pcs, base=55, n=7):
    out, m = [], base
    while len(out) < n:
        if m % 12 in pcs: out.append(m)
        m += 1
    return out
VMIN, VMAX = -2.1, 2.6
def deg(v): return int(round((min(max(v, VMIN), VMAX) - VMIN) / (VMAX - VMIN) * 6))
def note_of(v, beat):
    L = ladder(chord_at(beat)[1]); return L[deg(v)], L
def activity(i):
    a = [abs(V[j]) for j in range(max(0, i - 2), i + 1)]; return sum(a) / len(a)

EV = []
def ev(t, kind, **kw): EV.append((t, kind, kw))
def build():
    ev(0.0, "riser", d=INTRO - 0.05, v=0.05)
    m0, _ = note_of(LAST["v"], 0)
    ev(0.04, "bell", m=m0, v=0.20); ev(0.04, "kick", v=0.20)                 # hook: the 2026 note, first
    for sl in range(0, TOTAL_B * 4):
        t = sl * S; b = sl / 4; bar_sl = sl % 16; root, pcs = chord_at(b)
        if b < INTRO_B:
            if bar_sl in (0, 8) and sl: ev(t, "kick", v=0.13)
            if bar_sl % 4 == 2: ev(t, "hat", v=0.015)
            if bar_sl == 0: ev(t, "pad", m=root, pcs=pcs, d=16 * S, v=0.018)
            continue
        if BREAK_B <= b < CLIMAX_B:                                          # (c) the break: heartbeat only
            if bar_sl % 4 == 0: ev(t, "kick", v=0.10 + 0.03 * (bar_sl // 4))
            if bar_sl == 0: ev(t, "drone", m=26, d=16 * S, v=0.07)
            continue
        if b >= TOTAL_B - 2: continue
        if b < BREAK_B:
            i = yidx(t + 1e-6); i = max(i, 0); A = activity(i); cold = V[i] <= -0.5; warm = V[i] >= 0.5
        elif b < OUTRO_B:
            A = 2.2; cold = False; warm = True
        else:
            A = 0.8 if b < OUTRO_B + 8 else 0.3; cold = False; warm = True
        # drums: activity drives density
        if bar_sl in (0, 8): ev(t, "kick", v=0.19)
        if A > 1.4 and bar_sl == 10: ev(t, "kick", v=0.15)
        if A > 1.0 and bar_sl in (4, 12): ev(t, "clap", v=0.055)
        if A > 0.55 and bar_sl % 2 == 0: ev(t, "hat", v=0.016 if bar_sl % 4 else 0.022)
        elif bar_sl % 4 == 2: ev(t, "hat", v=0.014)
        if A > 1.8 and bar_sl % 2 == 1: ev(t, "hat", v=0.008)
        # (a) bass motif: 3+3+2 feel, root / fifth / octave; (b) variation after 1976: last hit jumps up
        late = b >= INTRO_B + 27
        pat = {0: 0, 3: 0, 6: 7, 8: 0, 11: 12, 14: (10 if late else 7)}
        if bar_sl in pat:
            base = 26 + (root - 2) % 12
            if cold: base -= 12 if pat[bar_sl] != 12 else 0
            ev(t, "bass", m=base + pat[bar_sl], v=0.085 if not cold else 0.10)
        if bar_sl == 0:
            ev(t, "pad", m=root, pcs=pcs, d=16 * S, v=0.022)
            if warm: ev(t, "shimmer", m=root, pcs=pcs, d=16 * S, v=0.010 + 0.004 * min(A, 2.5))
    # data notes
    for i, r in enumerate(R):
        v = r["v"]; t = r["t"]; m, L = note_of(v, r["beat"]); k = deg(v)
        voice = "bell" if v >= 0.5 else "marimba" if v <= -0.5 else "pluck"
        g = 0.13 + 0.05 * min(abs(v), 2.6) / 2.6
        if i == N - 1: g = 0.24
        ev(t, voice, m=m, v=g if voice != "pluck" else 0.09)
        if abs(v) >= 1.5:                                                    # strong: echo one chord tone further out
            k2 = min(6, k + 1) if v > 0 else max(0, k - 1)
            ev(t + 2 * S, voice, m=L[k2], v=g * 0.7)
    # very strong years: crash + 4-note arpeggio on the next beat (up for El Niño, down for La Niña)
    for r in R[:-1]:
        v = r["v"]
        if abs(v) >= 2.0:
            ev(r["t"], "crash", v=0.07)
            m, L = note_of(v, r["beat"])
            seq = [L[3], L[4], L[5], L[6]] if v > 0 else [L[3], L[2], L[1], L[0]]
            for q, mm in enumerate(seq):
                ev(r["t"] + BEAT + q * S, "bell" if v > 0 else "marimba", m=mm, v=0.10)
    # (d) the drop: 2026 — stab, boom, rising arpeggio over 2 beats
    root, pcs = chord_at(CLIMAX_B)
    ev(T_DROP, "stab", m=root, pcs=pcs, v=0.12); ev(T_DROP, "crash", v=0.10); ev(T_DROP, "boom", v=0.16)
    L = ladder(pcs)
    for q, mm in enumerate(L + [L[-3] + 12, L[-2] + 12]):
        if mm > 81: break
        ev(T_DROP + BEAT + q * S, "bell", m=mm, v=0.11)
    # daily record: second hit
    root, pcs = chord_at(T_DAILY / BEAT); L = ladder(pcs)
    ev(T_DAILY, "stab", m=root, pcs=pcs, v=0.12); ev(T_DAILY, "crash", v=0.09)
    for q, mm in enumerate([L[2], L[4], L[6], L[4], L[6], L[5]]):
        ev(T_DAILY + q * 2 * S, "bell", m=mm, v=0.12)
    # ending: unresolved — C sus4 held, no return to D minor
    ev(T_OUT + 8 * BEAT, "pad", m=0, pcs=(0, 5, 7, 2), d=4 * BEAT + 1.2, v=0.035)
    ev(T_OUT + 8 * BEAT, "bell", m=ladder((0, 5, 7, 2))[5], v=0.13)
    EV[:] = [e for e in EV if e[2].get("v", 1) > 0]
    EV.sort(key=lambda e: e[0])
build()

# ================= palette: light, ocean =================
BG = (226, 238, 246); PANEL = (250, 252, 253); INK = (22, 32, 52); INK2 = (104, 118, 142)
OCEAN = (150, 196, 226); OCEAN2 = (136, 184, 218); LANDC = (214, 200, 160); LAND2 = (186, 172, 132)
WARM = (226, 64, 44); WARM2 = (246, 150, 60); COOL = (36, 112, 214); COOL2 = (110, 190, 240); NEUT = (150, 160, 176)
GOLD = (222, 150, 20)
def vcol(v):
    if v >= 0.5: return WARM
    if v <= -0.5: return COOL
    return NEUT

# ================= Pacific map (art layer) =================
GW, GH = 720, 360
_land = np.load(os.path.join(HERE, "..", "..", "this-melody-is", "geo", "land_clean.npy"))
LAND = _land.reshape(GH, 2, GW, 2).mean(axis=(1, 3)) > 0.5
MX0, MY0, MW = 0, 88, 180
LON0, LON1, LAT0, LAT1 = 100.0, 290.0, 36.0, -36.0          # lon east (290 = 70 W)
MH = int(round(MW * (LAT0 - LAT1) / (LON1 - LON0)))         # 68 px
_lon = LON0 + (np.arange(MW) + 0.5) * (LON1 - LON0) / MW
_lat = LAT0 - (np.arange(MH) + 0.5) * (LAT0 - LAT1) / MH
_li = ((_lon + 180) % 360) / 0.5; _lj = (90 - _lat) / 0.5
MLAND = LAND[_lj.astype(int)[:, None], _li.astype(int)[None, :]]
LONG, LATG = np.meshgrid(_lon, _lat)
PATCH = np.exp(-((LATG / 7.5) ** 2) - (((LONG - 228) / 34) ** 2))   # drawn pattern, centred on Niño 3.4 / eastern Pacific
PATCH = np.where(LONG > 160, PATCH, 0) * (~MLAND)
def lon2x(lo): return MX0 + (lo - LON0) / (LON1 - LON0) * MW
def lat2y(la): return MY0 + (LAT0 - la) / (LAT0 - LAT1) * MH

def draw_map(c, v, pulse=0.0):
    a = np.zeros((MH, MW, 3), np.float32)
    a[:] = OCEAN
    a[(np.arange(MH)[:, None] + np.arange(MW)[None, :]) % 7 == 0] = OCEAN2
    s = min(abs(v), 2.8) / 2.6
    if abs(v) >= 0.15:
        hot, mid = (WARM, WARM2) if v > 0 else (COOL, COOL2)
        k = np.clip(PATCH * (0.25 + 0.95 * s + 0.25 * pulse), 0, 1)[..., None]
        col = np.where(k > 0.55, 1.0, 0.0) * np.array(hot) + np.where(k > 0.55, 0.0, 1.0) * np.array(mid)
        k2 = np.clip(k * 1.6, 0, 1)
        k2 = np.round(k2 * 4) / 4                                              # posterised, pixel look
        a = a * (1 - k2) + col * k2
    a[MLAND] = LANDC
    edge = MLAND & ~np.roll(MLAND, 1, 0)
    a[edge] = LAND2
    c.art.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (MX0, MY0))
    d = c.a
    x0, x1, y0, y1 = lon2x(190), lon2x(240), lat2y(5), lat2y(-5)
    for x in range(int(x0), int(x1) + 1, 2): d.point((x, int(y0)), fill=INK); d.point((x, int(y1)), fill=INK)
    for y in range(int(y0), int(y1) + 1, 2): d.point((int(x0), y), fill=INK); d.point((int(x1), y), fill=INK)
    ye = lat2y(0)
    for x in range(MX0, MX0 + MW, 4): d.point((x, int(ye)), fill=(230, 240, 248))
    d.line([0, MY0 - 1, AW, MY0 - 1], fill=INK2); d.line([0, MY0 + MH, AW, MY0 + MH], fill=INK2)

def map_labels(c):
    W = c.t
    text(W, 12, (MY0 + 4) * 2, "ASIA", fill=INK2)
    text(W, 14, (MY0 + MH - 13) * 2, "AUSTRALIA", fill=INK2)
    text(W, 348, (MY0 + 50) * 2, "SOUTH", fill=INK2, align="r"); text(W, 348, (MY0 + 50) * 2 + 16, "AMERICA", fill=INK2, align="r")
    text(W, lon2x(215) * 2, (lat2y(5) - 10) * 2, "NIÑO 3.4", fill=INK, align="c")
    text(W, 180, (MY0 + MH) * 2 + 2, "PACIFIC OCEAN · PATCH DRAWN, STRENGTH = DATA", fill=INK2, align="c")

# ================= graph (art layer) =================
GX0, GY0 = 22, 236; PXC = 17.0; BW = 2
GTOP, GBOT = 182, 284
def gx(i): return GX0 + i * BW
def gy(v): return GY0 - v * PXC
def draw_graph(c, T, upto):
    d = c.a; W = c.t
    d.rectangle([4, GTOP, AW - 5, GBOT], fill=PANEL)
    for lv in (-2, -1, 1, 2):
        y = int(round(gy(lv)))
        for x in range(GX0, gx(N), 3): d.point((x, y), fill=(206, 214, 226))
    for lv in (0.5, -0.5):
        y = int(round(gy(lv)))
        for x in range(GX0, gx(N), 2): d.point((x, y), fill=(178, 188, 204))
    d.line([GX0 - 1, GY0, gx(N), GY0], fill=INK2)
    for i in range(upto + 1):
        v = V[i]; x = gx(i); y = gy(v)
        col = vcol(v)
        age = T - R[i]["t"]
        if 0 <= age < 0.12: col = INK
        d.rectangle([x, int(round(min(y, GY0))), x, int(round(max(y, GY0)))], fill=col)
    if upto >= 0:
        x = gx(upto); y = gy(V[upto])
        d.rectangle([x - 1, int(round(y)) - 1, x + 1, int(round(y)) + 1], fill=INK)
    text(W, 14, GTOP * 2 + 4, "OCEANIC NIÑO INDEX · °C", fill=INK2)
    text(W, 346, GTOP * 2 + 4, "NOV–JAN", fill=INK2, align="r")
    text(W, 12, (gy(2) - 5) * 2, "+2", fill=INK2); text(W, 12, (gy(-2) - 5) * 2, "-2", fill=INK2); text(W, 20, (GY0 - 5) * 2, "0", fill=INK2)
    text(W, 180, 584, "UP = EL NIÑO", fill=WARM, align="r"); text(W, 180, 584, " · DOWN = LA NIÑA", fill=COOL)
    for y_, lab in ((1950, "1950"), (1975, "1975"), (2000, "2000"), (2026, "2026")):
        i = y_ - 1950; text(W, gx(i) * 2 + 1, (GBOT - 9) * 2, lab, fill=INK2, align="c" if 0 < i < N - 1 else ("l" if i == 0 else "r"))

# ================= HUD (text layer) =================
def fmt(v):
    if abs(v) < 0.05: return "0.0"
    return f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v):.1f}"
def phase(v):
    if v >= 0.5: return ("EL NIÑO", WARM)
    if v <= -0.5: return ("LA NIÑA", COOL)
    return ("NEUTRAL", NEUT)
STRN = {"weak": "WEAK", "moderate": "MODERATE", "strong": "STRONG", "very strong": "VERY STRONG"}
def hud(c, T, i, fresh=0.0):
    W = c.t; r = R[i]; v = r["v"]
    W.rectangle([16, 12, 344, 112], fill=PANEL); W.rectangle([16, 12, 344, 13], fill=INK2); W.rectangle([16, 111, 344, 112], fill=INK2)
    y = r["year"]
    when = f"NOV {y}–JAN {y + 1}" if r["season"] == "NDJ" else f"JUL–SEP {y} · LATEST"
    text(W, 28, 16, str(y), size=40, fill=INK)
    text(W, 332, 24, when, fill=INK2, align="r")
    ph, col = phase(v)
    st = "strong" if (r["strength"] == "very strong" and v < 0) else r["strength"]     # NOAA classes stop at "strong" for La Niña
    lab = ph if st == "neutral" else f"{STRN[st]} {ph}"
    text(W, 28, 56, f"{fmt(v)} °C", size=40, fill=col)
    text(W, 332, 56, f"{fmt(v * 1.8)} °F", size=40, fill=col, align="r")
    text(W, 180, 90, lab, fill=col, align="c")

# ================= banners =================
BAN = {1973: ("DEEPEST LA NIÑA", "−2.0 °C · −3.7 °F · LOWEST SINCE 1950", COOL),
       1982: ("THE 1982 MONSTER", "+2.1 °C · +3.8 °F", WARM),
       1997: ("1997: EVEN BIGGER", "+2.4 °C · +4.3 °F", WARM),
       2015: ("2015: NEW RECORD", "+2.6 °C · +4.7 °F · HIGHEST SINCE 1950", WARM)}
def banner(c, T):
    i = yidx(T)
    for j in range(max(0, i - 3), i + 1):
        y = R[j]["year"]
        if y in BAN and 0.05 < T - R[j]["t"] < 1.9:
            tt, sub, col = BAN[y]; W = c.t; yb = 118
            w = max(16 * len(tt), 8 * len(sub)) + 28
            W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 54], fill=PANEL)
            W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col); W.rectangle([180 - w / 2, yb + 52, 180 + w / 2, yb + 54], fill=col)
            text(W, 180, yb + 1, tt, size=40, fill=col, align="c")
            if T - R[j]["t"] > 0.2: text(W, 180, yb + 32, sub, fill=INK, align="c")
            return True
    return False

def base_ctx(T, v, pulse, upto):
    c = Ctx(np.zeros((AH, AW, 3), np.uint8))
    c.art.paste(Image.new("RGB", (AW, AH), BG), (0, 0)); c.a = ImageDraw.Draw(c.art)
    draw_map(c, v, pulse); map_labels(c); draw_graph(c, T, upto)
    return c

def footer(c, txt, col=INK2):
    text(c.t, 180, 606, txt, fill=col, align="c")

def title(c, T):
    W = c.t
    W.rectangle([16, 12, 344, 112], fill=PANEL); W.rectangle([16, 12, 344, 14], fill=WARM); W.rectangle([16, 110, 344, 112], fill=WARM)
    text(W, 180, 18, "EVERY EL NIÑO", size=40, fill=INK, align="c")
    text(W, 180, 52, "SINCE 1950", size=40, fill=WARM, align="c")
    if T > 0.5: text(W, 180, 88, "...AND 2026 ISN'T DONE", fill=INK2, align="c")

def rules(c, T):
    W = c.t
    if T > 0.6:
        W.rectangle([40, 120, 320, 166], fill=PANEL)
        text(W, 180, 124, "EVERY NOTE = ONE PACIFIC WINTER", fill=INK, align="c")
        if T > 1.1: text(W, 180, 144, "HIGH = EL NIÑO · LOW = LA NIÑA", fill=INK2, align="c")

def sc_intro(t):
    T = t
    c = base_ctx(T, LAST["v"] * ease(1 - t / 1.2) if t < 1.2 else 0.0, 0.0, -1)
    title(c, T); rules(c, T)
    footer(c, "DATA: NOAA · OCEANIC NIÑO INDEX")
    return c

def sc_years(name):
    def f(t):
        T = START[name] + t; i = max(0, yidx(T)); age = T - R[i]["t"]
        pulse = math.exp(-max(age, 0) / 0.18)
        c = base_ctx(T, V[i], pulse, i)
        if T < R[0]["t"] + 2.2 and T < INTRO + 2.2:
            title(c, T) if T < R[0]["t"] + 0.6 else hud(c, T, i)
            if not banner(c, T): rules(c, 2.0)
        else:
            hud(c, T, i, pulse)
            banner(c, T)
        footer(c, "EVERY NOTE = ONE WINTER · NOV–JAN")
        return c
    return f

def sc_break(t):
    T = START["break"] + t; i = N - 2
    c = base_ctx(T, V[i] * (1 - ease(t / 1.0)), 0.0, i)
    W = c.t
    W.rectangle([16, 12, 344, 112], fill=PANEL); W.rectangle([16, 12, 344, 13], fill=INK2); W.rectangle([16, 111, 344, 112], fill=INK2)
    text(W, 180, 22, "AND NOW...", size=40, fill=INK2, align="c")
    if t > 0.6: text(W, 180, 62, "2026", size=40, fill=WARM, align="c")
    if t > 1.2: text(W, 180, 94, "JULY–SEPTEMBER · LATEST DATA", fill=INK2, align="c")
    footer(c, "EVERY NOTE = ONE WINTER · NOV–JAN")
    return c

def thermo(c, t, val, col):
    """vertical thermometer on the map's right edge for the daily record"""
    d = c.a; x = 160; yb = 150; ytop = 92
    d.rectangle([x - 4, ytop - 2, x + 4, yb + 4], fill=PANEL)
    frac = min(1.0, val / 3.4)
    yv = yb - frac * (yb - ytop)
    d.rectangle([x - 1, int(yv), x + 1, yb], fill=col)
    d.ellipse([x - 3, yb - 1, x + 3, yb + 5], fill=col)
    y8 = yb - 3.08 / 3.4 * (yb - ytop)
    d.line([x - 5, int(y8), x + 5, int(y8)], fill=INK)

def sc_climax(t):
    T = START["climax"] + t; i = N - 1; age = T - LAST["t"]
    pulse = math.exp(-max(age, 0) / 0.3)
    dly = T - T_DAILY
    v = V[i] if dly < 0 else 3.11
    c = base_ctx(T, v, pulse if dly < 0 else math.exp(-max(dly, 0) / 0.3), i)
    W = c.t
    if dly < 0:
        hud(c, T, i, pulse)
        if age > 0.4:
            W.rectangle([16, 118, 344, 172], fill=PANEL); W.rectangle([16, 118, 344, 120], fill=WARM)
            text(W, 180, 120, "2026: STILL RISING", size=40, fill=WARM, align="c")
        if age > 1.4: text(W, 180, 152, "NOAA: \"EL NIÑO CONTINUES TO STRENGTHEN\"", fill=INK, align="c")
    else:
        W.rectangle([16, 12, 344, 112], fill=PANEL); W.rectangle([16, 12, 344, 14], fill=WARM); W.rectangle([16, 110, 344, 112], fill=WARM)
        text(W, 180, 16, "DAILY RECORD", size=40, fill=INK, align="c")
        text(W, 180, 52, "+3.11 °C · +5.60 °F", size=40, fill=WARM, align="c")
        text(W, 180, 90, "NIÑO 3.4 · SEPT 21, 2026", fill=INK2, align="c")
        if dly > 1.0:
            W.rectangle([30, 120, 330, 170], fill=PANEL); W.rectangle([30, 120, 330, 122], fill=INK2)
            text(W, 180, 126, "OLD RECORD: +3.08 °C · +5.54 °F", fill=INK, align="c")
            text(W, 180, 148, "NOV 18, 2015", fill=INK2, align="c")
    footer(c, "DAILY VALUE · NOT THE 3-MONTH INDEX" if dly >= 0 else "EVERY NOTE = ONE WINTER · NOV–JAN")
    return c

def sc_outro(t):
    T = START["outro"] + t; i = N - 1
    c = base_ctx(T, V[i], 0.0, i); W = c.t; d = c.a
    y15 = int(round(gy(2.59)))
    for x in range(GX0, gx(N) + 1, 2): d.point((x, y15), fill=GOLD)
    W.rectangle([16, 12, 344, 170], fill=PANEL); W.rectangle([16, 12, 344, 14], fill=GOLD)
    text(W, 180, 18, "THE 3-MONTH PEAK", size=40, fill=INK, align="c")
    text(W, 180, 52, "LANDS THIS WINTER", size=40, fill=INK, align="c")
    if t > 0.6:
        text(W, 180, 92, "RECORD TO BEAT: +2.6 °C · +4.7 °F", fill=GOLD, align="c")
        text(W, 180, 112, "(NOV 2015–JAN 2016)", fill=INK2, align="c")
    if t > 1.6: text(W, 180, 134, "WILL 2026 BEAT IT?", size=40, fill=WARM, align="c")
    if t > 2.2:
        W.rectangle([0, 580, 360, 640], fill=BG)
        text(W, 180, 590, "DATA: NOAA CPC (ONI) · CARBON BRIEF", fill=INK2, align="c")
        text(W, 180, 610, "TIME · GOLDEN GATE WEATHER", fill=INK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "y1950": sc_years("y1950"), "y1975": sc_years("y1975"), "y2000": sc_years("y2000"),
           "break": sc_break, "climax": sc_climax, "outro": sc_outro}

def compose(c):
    art = np.array(c.art)
    big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tb = np.repeat(np.repeat(np.array(c.txt), 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

HITS = [(r["t"], abs(r["v"])) for r in R if abs(r["v"]) >= 1.5] + [(T_DAILY, 3.0)]
def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    fr = compose(SCENEFN[name](t))
    z = 1.0; dx = dy = 0.0
    h = [(d0, s) for d0, s in HITS if 0 <= T - d0 < 0.5]
    if h:
        d0, s = h[-1]; a = T - d0
        z = 1.0 + 0.012 * s * FXK * math.exp(-a / 0.12)
        if s >= 2.0: amp = 8 * FXK * math.exp(-a / 0.1); dx = amp * math.sin(a * 80); dy = amp * 0.5 * math.cos(a * 60)
    if z > 1.0005 or dx or dy: fr = warp(fr, z, dx, dy, z)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.7)) / 0.7)
        if f > 0: fr = (fr * (1 - f) + np.array(BG) * f).astype(np.uint8)
    return fr

# ================= audio =================
SR = 44100
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def render_audio(path):
    from scipy.io import wavfile
    from scipy.signal import butter, lfilter
    def env(n, a, d):
        t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    def lowpass(x, fc, o=2):
        b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
    def highpass(x, fc, o=2):
        b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
    def noise(dur, fc, dec, seed, hp=None):
        n = int(dur * SR); s = lowpass(np.random.RandomState(seed % 2 ** 31).randn(n), fc)
        if hp: s = highpass(s, hp)
        return s * np.exp(-np.arange(n) / SR * dec)
    def kick(g=.26, f0=85, f1=46):
        n = int(.3 * SR); tt = np.arange(n) / SR
        return g * np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-tt * 18) + f1) / SR) * np.exp(-tt * 12)
    def marimba(f, dec=.40):
        n = int(.9 * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * f * 3.99 * tt) * np.exp(-tt * 30) + .10 * np.sin(2 * np.pi * f * 10.1 * tt) * np.exp(-tt * 60)
        return s * env(n, .002, dec)
    def bell(f, dec=.55):
        n = int(1.2 * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * tt) + .28 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 7) + .12 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 13)
        return lowpass(s * env(n, .003, dec), 4200)
    def pluck(f):
        n = int(.4 * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt)
        return lowpass(s * env(n, .003, .12), 2500)
    def saw(f, dur, det=(.995, 1.0, 1.005)):
        n = int(dur * SR); tt = np.arange(n) / SR
        return sum(2 * ((f * d * tt) % 1) - 1 for d in det) / len(det)
    n = int((TOTAL + 2.5) * SR); L = np.zeros(n)
    def put(t, sig, g=1.0):
        i = int(round(t * SR)); j = min(n, i + len(sig))
        if 0 <= i < n: L[i:j] += g * sig[:j - i]
    for t, k, kw in EV:
        v = kw.get("v", .2)
        if k == "kick": put(t, kick(v))
        elif k == "clap": put(t, noise(.14, 6000, 28, int(t * 997), 900), v)
        elif k == "hat": put(t, noise(.035, 10000, 140, int(t * 1009), 6000), v)
        elif k == "bass":
            nn = int(S * 2.2 * SR); tt = np.arange(nn) / SR
            put(t, v * lowpass(saw(mtof(kw["m"]), S * 2.2), 600) * np.exp(-tt * 5))
        elif k == "drone":
            nn = int(kw["d"] * SR); tt = np.arange(nn) / SR
            e = np.minimum(1, tt / .3) * np.clip((kw["d"] - tt) / .3, 0, 1)
            put(t, v * lowpass(saw(mtof(kw["m"]), kw["d"]), 300) * e)
        elif k == "bell": put(t, v * bell(mtof(kw["m"])))
        elif k == "marimba": put(t, v * marimba(mtof(kw["m"])))
        elif k == "pluck": put(t, v * pluck(mtof(kw["m"])))
        elif k == "stab":
            nn = int(.9 * SR); s = 0
            for pc in kw["pcs"]:
                for o in (48, 60):
                    s = s + lowpass(saw(mtof(o + (pc - o) % 12), .9), 2200)
            put(t, v * s / 4 * env(nn, .004, .35))
        elif k == "boom":
            nn = int(1.0 * SR); tt = np.arange(nn) / SR
            put(t, v * np.sin(2 * np.pi * np.cumsum(65 * np.exp(-tt * 3) + 30) / SR) * np.exp(-tt * 3.5))
        elif k == "pad":
            nn = int((kw["d"] + .3) * SR); tt = np.arange(nn) / SR
            e = np.minimum(1, tt / .25) * np.clip((kw["d"] + .3 - tt) / .3, 0, 1); s = 0
            for pc in kw["pcs"]:
                m = 57 + (pc - 57) % 12; s = s + lowpass(saw(mtof(m), kw["d"] + .3), 1000)
            put(t, v * s * e)
        elif k == "shimmer":
            nn = int((kw["d"] + .2) * SR); tt = np.arange(nn) / SR
            e = np.minimum(1, tt / .3) * np.clip((kw["d"] + .2 - tt) / .3, 0, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 6 * tt))
            s = 0
            for pc in kw["pcs"][:3]:
                m = 69 + (pc - 69) % 12; s = s + np.sin(2 * np.pi * mtof(m) * tt)
            put(t, v * s * e)
        elif k == "crash": put(t, noise(1.6, 11000, 1.8, 1234, 3000), v)
        elif k == "riser":
            nn = int(kw["d"] * SR); tt = np.arange(nn) / SR
            put(t, highpass(np.random.RandomState(3).randn(nn), 1500) * (tt / kw["d"]) ** 2 * v)
    out = L.copy()
    for dly, g in [(.071, .5), (.113, .42), (.173, .33), (.241, .25), (.331, .18), (.45, .12)]:
        k_ = int(dly * SR); out[k_:] += g * .55 * L[:-k_]
    L = .84 * L + .16 * lowpass(out, 4000)
    tt = np.arange(n) / SR; L *= np.clip((TOTAL - 0.05 - tt) / 1.6, 0, 1)
    L = L / (np.max(np.abs(L)) + 1e-9) * 0.89
    st = np.stack([L, np.roll(L, int(.009 * SR)) * .97], 1)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))
    print(path, round(n / SR, 2), "s")

def render_scene(args):
    idx, out = args; name = NAMES[idx]; dur = DUR[name]
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    f0 = int(round(START[name] * FPS)); nf = int(round((START[name] + dur) * FPS)) - f0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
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
            T = float(x); idx = max(i for i, n_ in enumerate(NAMES) if START[n_] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        from collections import Counter
        print("TOTAL", round(TOTAL, 2), {n_: round(d, 2) for n_, d in SC})
        print("years", N, Counter(k for _, k, _ in EV))
        for y in BAN: print(y, round(R[y - 1950]["t"], 2))
        print("drop", round(T_DROP, 2), "daily", round(T_DAILY, 2), "outro", round(T_OUT, 2))
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n_}'\n" for n_ in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{out}/{sys.argv[3]}"], check=True)
    else:
        from multiprocessing import Pool
        only = sys.argv[3:]
        idxs = [i for i, n_ in enumerate(NAMES) if not only or n_ in only]
        with Pool(min(4, os.cpu_count() or 2)) as pool: print(pool.map(render_scene, [(i, out) for i in idxs]))
