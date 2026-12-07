"""BEEPMELODY — Tokyo's trains, one weekday  (tokyo-subway-day)  · co-pilote
Decisions: 1 = « total » (all rail in the Tokyo area, 1 person = 0.1 % of the day's arrivals) · 2 = « citypop »
(120 BPM, D major 7ths Gmaj7–F#m7–Em7–A7, e-piano = boardings, bells = arrivals, round bass, pop drums,
original 4-note platform chime).

Data: tokyo_subway_day_census.csv (MLIT 12th Metropolitan Transport Census 2015, Tokyo area, weekday,
share of the day's rail boardings / alightings per hour, purpose = total). Cross-check: MLIT congestion survey FY2025
(tokyo_subway_day_peak2025.csv): every measured subway line's busiest hour starts 7:30–8:00.

Music (rule 23/11): a fixed 4-bar loop runs start to end; 1 hour = 2 bars (1 bar for the flat midday 10 AM–4 PM,
shown as fast-forward). Per bar, notes on the 16th grid = share of that hour (21.0 % = 16 sixteenths = a full bar);
the data picks a degree inside the current chord (1.5 octaves max), never a raw frequency.
4 beats: (a) platform chime motif · (b) the chime back an octave up on the drop · (c) break: one beat of silence
after 9 AM · (d) the drop: 8 AM, crash + chime + arpeggio.
Scene: Tokyo skyline (sky follows the clock), a platform: the hour's station-style sign, a train pulls in each hour and
the hour's arrivals pour out (1 person = 0.1 % of the day's arrivals: 210 people at 8 AM). Bottom: both series per hour.

    python3 tokyo_subway_day.py info out | audio out/music.wav | at out <T> ... | render out | final out x.mp4
"""
import sys, os, math, random, subprocess, csv
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease)
from pi import Ctx

FXK = float(os.environ.get("PI_FX", "0.5"))

# ================= data =================
PCT = {}
for r in csv.DictReader(open(os.path.join(HERE, "tokyo_subway_day_census.csv"))):
    if r["purpose"] == "total":
        PCT[(r["hour"], r["kind"])] = float(r["pct_of_day"])
COMMUTE_8_ALIGHT = next(float(r["pct_of_day"]) for r in csv.DictReader(open(os.path.join(HERE, "tokyo_subway_day_census.csv")))
                        if r["purpose"] == "commute" and r["kind"] == "alight" and r["hour"] == "8")   # 48.373
HKEYS = ["<=6"] + [str(h) for h in range(7, 24)] + [">=24"]
PEAK = max(PCT.values())                      # 21.011 = alight 8h
FAST = {str(h) for h in range(10, 17)}        # flat midday: 1 bar per hour (fast-forward)

BPM = 120; BEAT = 60 / BPM; BAR = 4 * BEAT; S16 = BEAT / 4
INTRO_BARS, OUTRO_BARS = 2, 2
PLAN = []                                      # one entry per hour
b = INTRO_BARS
for h in HKEYS:
    nb = 1 if h in FAST else 2
    PLAN.append(dict(h=h, bar0=b, bars=nb, t0=b * BAR, t1=(b + nb) * BAR, pb=PCT[(h, "board")], pa=PCT[(h, "alight")],
                     people=int(round(PCT[(h, "alight")] * 10))))      # 1 person = 0.1 % of the day's arrivals
    b += nb
T_OUTRO = b * BAR
TOTAL = (b + OUTRO_BARS) * BAR + 0.5
NBARS = b + OUTRO_BARS

def hlabel(h, short=False):
    if h == "<=6": return "BEFORE 7 AM" if not short else "<7A"
    if h == ">=24": return "AFTER 12 AM" if not short else "12A+"
    x = int(h); f = lambda v: f"{(v % 12) or 12} {'AM' if v % 24 < 12 else 'PM'}"
    return f"{f(x)} - {f(x + 1)}" if not short else f"{(x % 12) or 12}{'A' if x < 12 else 'P'}"
def hnum(h): return 6.0 if h == "<=6" else 24.0 if h == ">=24" else float(h)
def plan_at(T):
    for p in PLAN:
        if p["t0"] <= T < p["t1"]: return p
    return None if T < PLAN[0]["t0"] else PLAN[-1]
def pc(v): return f"{v:.1f}%"

# ================= music: event list (Atelier timbres) =================
CH = [[55, 59, 62, 66], [54, 57, 61, 64], [52, 55, 59, 62], [57, 61, 64, 67]]   # Gmaj7 F#m7 Em7 A7
def chord_of_bar(k): return CH[(k + 2) % 4]          # the 8 AM drop lands on Gmaj7 (intro = Em7–A7, a ii–V)
KEY = 62
SCALE = [KEY + i for i in (0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 24)]
CHIME = [0, 2, 4, 7]                                  # original platform chime: 1-2-3-5 of D major

def nnotes(p, slots=16): return 0 if p < 0.3 else max(1, int(round(p / PEAK * slots)))
def chord_tones(chord, lo, n=10):
    res, m = [], lo
    while len(res) < n:
        if m % 12 in [c % 12 for c in chord]: res.append(m)
        m += 1
    return res
def data_line(chord, p, lo, t0, variant):
    n = nnotes(p)
    if n == 0: return []
    tones = chord_tones(chord, lo); base = int(round(p / PEAK * 4))
    idx = np.unique(np.round(np.linspace(0, 15, n)).astype(int))
    pat = [0, 1, 2, 1, 2, 3, 2, 3] if variant == 0 else [2, 1, 0, 1, 3, 2, 1, 2]
    return [(t0 + s * S16, tones[min(len(tones) - 1, base + pat[j % 8])]) for j, s in enumerate(idx)]

EV = []          # (t, kind, {m, d, v})
DATA_NOTES = []  # (t, voice, hour) for the picture
def ev(t, k, **kw): EV.append((t, k, kw))
# intro: chime on an empty platform, then the groove comes in
for i, d in enumerate(CHIME): ev(i * BEAT / 2, "bell", m=SCALE[d] + 12, d=1.4, v=.16)
for k in range(NBARS):
    t0 = k * BAR; ch = chord_of_bar(k)
    p = next((q for q in PLAN if q["bar0"] <= k < q["bar0"] + q["bars"]), None)
    outro = k >= INTRO_BARS + sum(q["bars"] for q in PLAN)
    dens = max(p["pb"], p["pa"]) / PEAK if p else (.15 if not outro else .1)
    brk = p is not None and p["h"] == "9" and k == p["bar0"] + 1         # (c) the break: last beat of 9 AM is silent
    # keys pad (soft, under everything)
    ev(t0, "pad", m=ch[0], d=BAR + .2, v=.03 + .05 * dens, ch=ch)
    if k == 0: continue                                                   # bar 1: chime + pad only
    last_bar = k == NBARS - 1
    for q in range(4):
        tq = t0 + q * BEAT
        if brk and q == 3: continue
        if last_bar and q > 0: break
        # round city-pop bass: root, root on the &, fifth
        ev(tq, "bass", m=ch[0] - 12 - (12 if ch[0] > 54 else 0), d=BEAT * .45, v=.22)
        if q in (1, 3): ev(tq + BEAT / 2, "bass", m=ch[0] - 12 - (12 if ch[0] > 54 else 0) + 7, d=BEAT * .4, v=.18)
        if k == 1 and q < 2: continue                                     # drums enter on beat 3 of bar 2
        ev(tq, "kick" if q % 2 == 0 else "snare", v=.55 if q % 2 == 0 else .45)
        for e in range(2):
            ev(tq + e * BEAT / 2, "ohat" if (e == 1 and q == 3) else "hat", v=.05 + .05 * dens)
        if dens > .6:                                                     # the wall: 16th hats
            for e in (1, 3): ev(tq + e * S16, "hat", v=.035)
    if p:
        var = k - p["bar0"]
        for tm, m in data_line(ch, p["pb"], KEY, t0, var):
            if not (brk and tm >= t0 + 3 * BEAT): ev(tm, "epiano", m=m, d=1.0, v=.085); DATA_NOTES.append((tm, "board", p["h"]))
        for tm, m in data_line(ch, p["pa"], KEY + 7, t0, var):
            if not (brk and tm >= t0 + 3 * BEAT): ev(tm, "bell", m=m, d=1.2, v=.085); DATA_NOTES.append((tm, "alight", p["h"]))
        if p["h"] == "8" and var == 0:                                    # (d) the drop: the record hour
            ev(t0, "crash", v=.13)
            for i, d in enumerate(CHIME + [9]): ev(t0 + i * BEAT / 2, "bell", m=SCALE[d] + 24 if d < 7 else SCALE[d] + 12, d=1.4, v=.12)
        if p["h"] == "8" and var == 1:                                    # arpeggio closing the wall
            for i, m in enumerate([62, 66, 69, 74, 78, 81]): ev(t0 + 2 * BEAT + i * S16 * 2, "epiano", m=m, d=.8, v=.07)
        if p["h"] == "18" and var == 0:                                   # evening: the chime, normal octave
            ev(t0, "crash", v=.06)
            for i, d in enumerate(CHIME): ev(t0 + i * BEAT / 2, "bell", m=SCALE[d] + 12, d=1.4, v=.1)
        if p["h"] == ">=24" and var == 1:                                 # last train: the chime, slow
            for i, d in enumerate(CHIME): ev(t0 + i * BEAT, "bell", m=SCALE[d] + 12, d=1.8, v=.1)
    if outro and k == NBARS - 2:
        for i, d in enumerate(reversed(CHIME)): ev(t0 + i * BEAT, "bell", m=SCALE[d] + 12, d=1.8, v=.09)
    if last_bar:
        ev(t0, "pad", m=62, d=BAR + .4, v=.06, ch=[50, 62, 66, 69, 73, 76])   # Dmaj9 rings out
        ev(t0, "bell", m=74, d=2.2, v=.08)
EV.sort(key=lambda e: e[0])
DATA_NOTES.sort()
ALIGHT_NOTES = {p["h"]: [t for t, v, h in DATA_NOTES if v == "alight" and h == p["h"]] for p in PLAN}

# ---- synth (same instruments as the step-2 excerpt « A · City pop ») ----
SR = 44100
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def tt(sec): return np.arange(int(sec * SR)) / SR
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def render_audio(path):
    from scipy.io import wavfile
    from scipy.signal import butter, lfilter
    def lowpass(x, fc, o=2): bb, aa = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(bb, aa, x)
    def highpass(x, fc, o=2): bb, aa = butter(o, fc / (SR / 2), "high"); return lfilter(bb, aa, x)
    def bell(f, d=1.4):
        t = tt(d); return (np.sin(2*np.pi*f*t) + .45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6) + .2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*14)) * env(len(t), .001, .7)
    def epiano(f, d=1.0):
        t = tt(d); return np.sin(2*np.pi*f*t + .9*np.sin(2*np.pi*f*t)*np.exp(-t*4)) * env(len(t), .003, .55)
    def kick(g):
        t = tt(.4); return g * np.sin(2*np.pi*np.cumsum(110*np.exp(-t*22)+45)/SR) * np.exp(-t*9)
    def snare(seed, g):
        t = tt(.18); return g * (highpass(np.random.RandomState(seed).randn(len(t)), 900) * np.exp(-t*22) * .6 + np.sin(2*np.pi*190*t)*np.exp(-t*30)*.4)
    def hat(seed, open_=False):
        t = tt(.25 if open_ else .05); return highpass(np.random.RandomState(seed).randn(len(t)), 6000) * np.exp(-t*(14 if open_ else 90))
    def bassnote(f, d):
        t = tt(d); s = np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*2*f*t); return s * np.minimum(1, t/.005) * np.clip((d - t) / .03, 0, 1)
    def pad(chord, d):
        t = tt(d); s = np.zeros(len(t))
        for m in chord:
            for k in (.995, 1.0, 1.006): s += np.sin(2*np.pi*mtof(m)*k*t)
        return lowpass(s, 2200) * np.minimum(1, t/.6) * np.clip((d - t)/.4, 0, 1)
    def crash(seed):
        t = tt(1.6); return highpass(np.random.RandomState(seed).randn(len(t)), 4000) * np.exp(-t*2.2)
    L = np.zeros(int((TOTAL + 2) * SR))
    def put(t, sig, g):
        i = int(t * SR); j = min(len(L), i + len(sig))
        if 0 <= i < len(L): L[i:j] += g * sig[:j - i]
    for n, (t, k, kw) in enumerate(EV):
        v = kw.get("v", .1)
        if k == "bell": put(t, bell(mtof(kw["m"]), kw.get("d", 1.4)), v)
        elif k == "epiano": put(t, epiano(mtof(kw["m"]), kw.get("d", 1.0)), v)
        elif k == "bass": put(t, bassnote(mtof(kw["m"]), kw["d"]), v)
        elif k == "kick": put(t, kick(v), 1)
        elif k == "snare": put(t, snare(n, v), 1)
        elif k == "hat": put(t, hat(n), v)
        elif k == "ohat": put(t, hat(n, True), v)
        elif k == "crash": put(t, crash(n), v)
        elif k == "pad": put(t, pad(kw["ch"], kw["d"]), v)
    out = L.copy()
    for d, g in [(.071, .5), (.113, .42), (.173, .35), (.241, .28), (.331, .22), (.443, .16), (.587, .11), (.79, .07)]:
        nn = int(d * SR); out[nn:] += g * .6 * L[:-nn]
    L = .72 * L + .28 * lowpass(out, 5000)
    L = lowpass(L, 7000)[: int(TOTAL * SR)]
    fade = int(.8 * SR); L[-fade:] *= np.linspace(1, 0, fade)
    L = L / (np.max(np.abs(L)) + 1e-9) * .89
    st = np.stack([L, np.roll(L, int(.012 * SR)) * .97], 1)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))

# ================= palette (light, Tokyo) =================
INK, INK2 = (36, 40, 62), (110, 114, 136)
CREAM, WHITE = (252, 248, 238), (255, 255, 255)
GREEN, GREEN2 = (120, 186, 60), (70, 140, 40)          # line-colour stripe of the station sign
BLUE = (60, 120, 200); RED = (214, 64, 60); AMBER, AMBER2 = (240, 170, 40), (196, 120, 20)
TILE, TILE2 = (232, 230, 224), (210, 206, 198)
HUDBG = CREAM; FRAME = TILE
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))
SKY = {0: ((16, 22, 52), (34, 44, 88)), 5: ((30, 36, 80), (110, 80, 120)), 6: ((96, 120, 190), (250, 170, 120)),
       8: ((120, 180, 236), (200, 228, 248)), 12: ((100, 170, 236), (190, 224, 250)), 17: ((110, 160, 220), (250, 200, 150)),
       19: ((70, 80, 150), (248, 140, 100)), 20: ((40, 44, 100), (120, 80, 130)), 21: ((20, 26, 64), (40, 48, 96)), 24: ((16, 22, 52), (34, 44, 88))}
def sky_cols(hf):
    ks = sorted(SKY); hf = min(24, max(0, hf))
    for a, b in zip(ks, ks[1:]):
        if a <= hf <= b:
            t = (hf - a) / (b - a); return mixc(SKY[a][0], SKY[b][0], t), mixc(SKY[a][1], SKY[b][1], t)
    return SKY[0]
def nightness(hf):
    h = hf % 24 if hf < 24 else 0
    if h < 5.5 or h >= 22: return 1.0
    if h < 7.0: return 1 - (h - 5.5) / 1.5
    if h < 19: return 0.0
    return (h - 19) / 3

def hour_float(T):
    if T < PLAN[0]["t0"]: return 5.6 + .4 * T / PLAN[0]["t0"]
    p = plan_at(T)
    if T >= T_OUTRO: return 24.6
    return hnum(p["h"]) + (T - p["t0"]) / (p["t1"] - p["t0"])

# ================= art layout (art px 180 x 320) =================
SKY_Y0, SKY_Y1 = 22, 100
STREET_Y = 100
HALL_Y0, HALL_Y1 = 112, 250
SIGN_Y0, SIGN_Y1 = 118, 146
PLAT_Y = 240
TRAIN_Y0, TRAIN_Y1 = 186, 238
GRAPH_Y0 = 252
random.seed(5)
SKYLINE = []
x = 0
while x < AW:
    w = random.randint(7, 15); h = random.randint(12, 30); SKYLINE.append((x, w, h)); x += w
WIN = [(random.random() < .45) for _ in range(600)]
PEOPLE_COL = [(40, 44, 60), (60, 64, 84), (90, 94, 110), (230, 230, 236), (40, 90, 170), (120, 60, 60), (70, 70, 74), (200, 200, 206)]
random.seed(11)
PSEED = [(random.randrange(8), random.random()) for _ in range(260)]
LAMPS_X = [22, 62, 102, 142]

def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    hf = hour_float(T); n = nightness(hf)
    top, bot = sky_cols(hf)
    for y in range(SKY_Y0, SKY_Y1):
        d.line([0, y, AW, y], fill=mixc(top, bot, (y - SKY_Y0) / (SKY_Y1 - SKY_Y0)))
    day = 6.0 <= hf <= 19.3
    if day:
        p = (hf - 6.0) / 13.3; sx = 10 + p * (AW - 20); sy = SKY_Y1 - 20 - math.sin(p * math.pi) * 46
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 214, 90)); d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 240, 170))
    else:
        random.seed(3)
        for _ in range(26):
            d.point([random.randrange(AW), random.randrange(SKY_Y0 + 2, SKY_Y1 - 34)], fill=(230, 230, 250))
        if hf > 19:
            p = min(1, (hf - 19.3) / 6); sx = 14 + p * (AW - 28); sy = SKY_Y1 - 28 - math.sin(p * math.pi) * 36
            d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(236, 236, 220)); d.ellipse([sx - 2, sy - 6, sx + 7, sy + 3], fill=top)
    bcol = mixc((96, 104, 134), (30, 34, 60), n)
    # Mount Fuji, far away
    fcol = mixc(mixc(top, bot, .6), (70, 80, 120), .35)
    d.polygon([(88, SKY_Y1 - 6), (112, SKY_Y1 - 30), (118, SKY_Y1 - 30), (142, SKY_Y1 - 6)], fill=fcol)
    d.polygon([(108, SKY_Y1 - 26), (112, SKY_Y1 - 30), (118, SKY_Y1 - 30), (122, SKY_Y1 - 26), (117, SKY_Y1 - 24), (113, SKY_Y1 - 26)], fill=mixc(WHITE, fcol, .25))
    k_ = 0
    for (x, w, h) in SKYLINE:
        if 30 <= x <= 52 or 146 <= x <= 160: continue
        d.rectangle([x, SKY_Y1 - h, x + w - 2, SKY_Y1], fill=bcol)
        for wy in range(SKY_Y1 - h + 3, SKY_Y1 - 2, 4):
            for wx in range(x + 2, x + w - 3, 3):
                k_ += 1
                if WIN[k_ % 600]: d.point([wx, wy], fill=mixc(mixc(bcol, WHITE, .25), (255, 220, 130), n))
    # Tokyo Tower (orange / white lattice)
    tx, ty = 41, SKY_Y1
    TOW, TOW2 = mixc((232, 90, 40), (150, 60, 50), n * .6), mixc((240, 236, 230), (120, 120, 140), n * .6)
    for j in range(62):
        w = max(0, int(11 * (1 - j / 62) ** 1.8))
        col = TOW if (j // 6) % 2 == 0 else TOW2
        d.point([tx - w, ty - j], fill=col); d.point([tx + w, ty - j], fill=col)
        if j % 6 == 0 or j < 3: d.line([tx - w, ty - j, tx + w, ty - j], fill=col)
    d.rectangle([tx - 5, ty - 22, tx + 5, ty - 20], fill=TOW2); d.rectangle([tx - 3, ty - 38, tx + 3, ty - 37], fill=TOW2)
    d.line([tx, ty - 62, tx, ty - 70], fill=TOW)
    if n > .5: d.point([tx, ty - 70], fill=(255, 90, 80))
    # Skytree (tall, pale)
    sx_ = 153; STC = mixc((214, 222, 236), (90, 96, 130), n)
    for j in range(78):
        w = 1 if j > 20 else 3 - j // 8
        d.line([sx_ - w, SKY_Y1 - j, sx_ + w, SKY_Y1 - j], fill=STC)
    d.rectangle([sx_ - 3, SKY_Y1 - 52, sx_ + 3, SKY_Y1 - 49], fill=STC); d.rectangle([sx_ - 2, SKY_Y1 - 64, sx_ + 2, SKY_Y1 - 62], fill=STC)
    if n > .5: d.point([sx_, SKY_Y1 - 78], fill=(255, 90, 80))
    # street + station entrance
    d.rectangle([0, STREET_Y, AW, HALL_Y0], fill=(150, 146, 140)); d.rectangle([0, STREET_Y, AW, STREET_Y + 1], fill=(120, 116, 112))
    for x in range(4, AW, 12): d.rectangle([x, STREET_Y + 6, x + 5, STREET_Y + 6], fill=(236, 232, 220))
    # hall wall
    d.rectangle([0, HALL_Y0, AW, HALL_Y1], fill=TILE)
    for y in range(HALL_Y0 + 4, TRAIN_Y0, 6): d.line([0, y, AW, y], fill=TILE2)
    d.rectangle([0, HALL_Y0, AW, HALL_Y0 + 3], fill=(180, 176, 168))
    for lx in LAMPS_X: d.rectangle([lx - 6, HALL_Y0 + 4, lx + 6, HALL_Y0 + 5], fill=(236, 240, 246))
    # station-style sign: white board, green line stripe
    d.rectangle([10, SIGN_Y0, 170, SIGN_Y1], fill=WHITE); d.rectangle([10, SIGN_Y0, 170, SIGN_Y0], fill=(160, 160, 160))
    d.rectangle([10, SIGN_Y1 - 8, 170, SIGN_Y1 - 4], fill=GREEN)
    d.rectangle([84, SIGN_Y1 - 10, 96, SIGN_Y1 - 2], fill=WHITE); d.rectangle([86, SIGN_Y1 - 9, 94, SIGN_Y1 - 3], fill=GREEN2)
    # train: pulls in from the left at the start of each hour, doors open
    p = plan_at(T) if T < T_OUTRO else None
    if p is None and T < PLAN[0]["t0"]:
        draw_train(d, 0, 0)
    if p is not None:
        age = T - p["t0"]
        x_off = -AW * (1 - ease(age / .35)) if age < .35 else 0
        if T >= p["t1"] - .3 and p is not PLAN[-1]: x_off = AW * ease((T - (p["t1"] - .3)) / .3)
        draw_train(d, x_off, age)
    # platform + yellow tactile line
    d.rectangle([0, PLAT_Y - 2, AW, HALL_Y1], fill=(160, 156, 150))
    d.rectangle([0, PLAT_Y - 2, AW, PLAT_Y - 1], fill=(236, 196, 60))
    # crowd: this hour's arrivals, released group by group on the arrival notes (1 person = 0.1 % of the day's arrivals)
    if p is not None:
        draw_crowd(d, T, p)
    d.rectangle([0, GRAPH_Y0, AW, AH], fill=TILE)
    return night_grade(img, n)

def draw_train(d, x_off, age):
    body = (236, 238, 240); stripe = GREEN; win = (120, 150, 180)
    for car in range(3):
        x0 = int(x_off) + car * 61 - 2; x1 = x0 + 58
        d.rectangle([x0, TRAIN_Y0, x1, TRAIN_Y1], fill=body)
        d.rectangle([x0, TRAIN_Y0 + 4, x1, TRAIN_Y0 + 6], fill=stripe)
        for dx in (8, 26, 44):
            op = 2 if (age > .45 and x_off == 0) else 0
            d.rectangle([x0 + dx - op, TRAIN_Y0 + 10, x0 + dx + 6 + op, TRAIN_Y1 - 2], fill=(150, 154, 160) if not op else (70, 74, 84))
        for wx in (1, 17, 35, 51):
            d.rectangle([x0 + wx, TRAIN_Y0 + 11, x0 + wx + 4, TRAIN_Y0 + 20], fill=win)
        d.rectangle([x0, TRAIN_Y1 - 3, x1, TRAIN_Y1], fill=(110, 114, 120))

def crowd_count(T, p):
    notes = ALIGHT_NOTES[p["h"]]
    if not notes: return 0
    k = sum(1 for t in notes if t <= T + 1e-6)
    return int(round(p["people"] * k / len(notes)))

def draw_crowd(d, T, p):
    n = crowd_count(T, p)
    notes = ALIGHT_NOTES[p["h"]]
    leave = ease((T - (p["t1"] - .3)) / .3) if p is not PLAN[-1] else 0
    for q in range(n):
        row, col = divmod(q, 32)
        x = 1 + col * 5.5 + (row % 2) * 2.5; yb = PLAT_Y - 2 - row * 6
        # when did this person step out? the note that released it
        k = math.ceil((q + 1) * len(notes) / max(p["people"], 1)) - 1
        age = T - notes[min(max(k, 0), len(notes) - 1)]
        drop = 1 - ease(age / .12)
        y = yb + 4 * drop - 30 * leave                  # steps out onto the platform (no one on the roof)
        if y < TRAIN_Y0 - 14: continue
        c1, ph = PSEED[q % 260]
        bob = 1 if ((T * 4 + ph * 4) % 2) < 1 and age > .5 else 0
        d.rectangle([x + 1, y - 10 - bob, x + 3, y - 8 - bob], fill=(30, 30, 36) if c1 % 3 else (236, 200, 166))   # hair / face
        d.rectangle([x, y - 7 - bob, x + 4, y - 3], fill=PEOPLE_COL[c1])
        d.rectangle([x + 1, y - 2, x + 1, y], fill=(40, 40, 50)); d.rectangle([x + 3, y - 2, x + 3, y], fill=(40, 40, 50))

NIGHT_TINT = np.array([26, 30, 66], np.float32)
def night_grade(img, n):
    if n <= 0: return img
    a = np.asarray(img).astype(np.float32)
    for (y0, y1, k) in [(STREET_Y, SIGN_Y0, .62), (SIGN_Y1, HALL_Y1, .42), (GRAPH_Y0, AH, .45)]:
        a[y0:y1] = a[y0:y1] * (1 - k * n) + NIGHT_TINT * (k * n)
    yy, xx = np.mgrid[0:AH, 0:AW].astype(np.float32)
    glow = np.zeros((AH, AW), np.float32)
    for lx in LAMPS_X: glow += np.exp(-(((xx - lx) / 18) ** 2 + ((yy - (HALL_Y0 + 8)) / 34) ** 2))
    glow[:HALL_Y0] = 0; glow[HALL_Y1:] = 0
    a += (glow * .4 * n)[..., None] * np.array([230, 236, 255], np.float32)[None, None] * .45
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ================= text layer (360 x 640) =================
def sign_text(c, T):
    W = c.t; p = plan_at(T) if T < T_OUTRO else PLAN[-1]
    if T < PLAN[0]["t0"] or T >= T_OUTRO:
        text(W, 180, 2 * SIGN_Y0 + 6, "TOKYO", size=40, fill=INK, align="c"); return
    i = PLAN.index(p)
    lab = hlabel(p["h"])
    text(W, 180, 2 * SIGN_Y0 + 4, lab, size=40 if len(lab) <= 14 else 20, fill=INK, align="c")
    if i > 0: text(W, 24, 2 * SIGN_Y1 - 30, "< " + hlabel(PLAN[i - 1]["h"], True), fill=INK2)
    if i < len(PLAN) - 1: text(W, 336, 2 * SIGN_Y1 - 30, hlabel(PLAN[i + 1]["h"], True) + " >", fill=INK2, align="r")

def card(c, T):
    """arrivals of the current hour, counting up with the notes"""
    W = c.t
    if T < PLAN[0]["t0"] or T >= T_OUTRO: return
    p = plan_at(T); n = nightness(hour_float(T)) >= .5
    shown = min(p["pa"], crowd_count(T, p) / 10)
    if crowd_count(T, p) >= p["people"]: shown = p["pa"]
    y = 2 * SIGN_Y1 + 4
    W.rectangle([12, y, 348, y + 52], fill=(30, 36, 78) if n else CREAM)
    W.rectangle([12, y + 52, 348, y + 53], fill=AMBER if n else TILE2)
    ink, ink2 = (CREAM, (196, 202, 230)) if n else (INK, INK2)
    # big number + caption
    text(W, 110, y + 2, pc(shown), size=40, fill=RED if p["h"] == "8" else ink, align="c")
    text(W, 262, y + 1, "OF THE DAY'S", fill=ink2, align="c"); text(W, 262, y + 17, "ARRIVALS", fill=ink2, align="c")
    text(W, 180, y + 34, f"BOARDING THIS HOUR {pc(p['pb'])}", fill=ink2, align="c")
    text(W, 352, 2 * PLAT_Y + 1, "1 PERSON = 0.1% OF THE DAY'S ARRIVALS", fill=(236, 230, 210), align="r")

def graph(c, T):
    W = c.t; y0, y1 = 2 * GRAPH_Y0 + 4, 636
    W.rectangle([10, y0, 350, y1], fill=HUDBG); W.rectangle([10, y0, 350, y0 + 1], fill=INK)
    text(W, 18, y0 + 3, "SHARE OF THE DAY, PER HOUR", fill=INK)
    W.rectangle([232, y0 + 24, 240, y0 + 30], fill=BLUE); text(W, 244, y0 + 19, "BOARD", fill=INK2)
    W.rectangle([290, y0 + 24, 298, y0 + 30], fill=RED); text(W, 302, y0 + 19, "ARRIVE", fill=INK2)
    base = y1 - 22; top = y0 + 30; bw = 17; x0 = 18
    cur = plan_at(T) if T >= PLAN[0]["t0"] else None
    ci = PLAN.index(cur) if cur else -1
    if T >= T_OUTRO: ci = len(PLAN)
    for q, p in enumerate(PLAN):
        x = x0 + q * bw
        if q <= ci:
            for j, (v, col) in enumerate([(p["pb"], BLUE), (p["pa"], RED)]):
                hgt = (base - top) * v / PEAK
                cc = col if q == ci or ci == len(PLAN) else mixc(col, CREAM, .35)
                W.rectangle([x + 1 + j * 7, base - hgt, x + 7 + j * 7, base], fill=cc)
        else:
            W.rectangle([x + 1, base - 1, x + bw - 3, base], fill=mixc(INK2, CREAM, .5))
        if q in (0, 2, 5, 8, 11, 14) or p["h"] == ">=24":
            text(W, x + bw / 2, base + 2, hlabel(p["h"], True), fill=AMBER2 if q == ci else INK2, align="c")
    if 0 <= ci < len(PLAN):
        x = x0 + ci * bw + bw / 2
        W.rectangle([x - 1, top - 8, x, top - 4], fill=AMBER2)

def hud(c, T):
    W = c.t
    W.rectangle([10, 10, 350, 40], fill=HUDBG); W.rectangle([10, 40, 350, 41], fill=INK)
    text(W, 18, 15, "TOKYO AREA TRAINS · WEEKDAY", fill=INK2)
    if PLAN[0]["t0"] <= T < T_OUTRO:
        p = plan_at(T)
        text(W, 342, 15, hlabel(p["h"], True).replace("A", " AM").replace("P", " PM"), fill=INK, align="r")
        if p["h"] in FAST:                                   # flat midday: 1 bar per hour instead of 2
            W.rectangle([250, 15, 284, 35], fill=AMBER); text(W, 267, 15, ">>", fill=INK, align="c")

def P(h): return next(p for p in PLAN if p["h"] == h)
BY = 50
BANNERS = [   # t0, t1, title, sub, big, colour
    (P("7")["t0"], P("7")["t0"] + 2.6, "7 AM", f"BOARDING PEAKS · {pc(P('7')['pb'])} OF THE DAY", True, BLUE),
    (P("8")["t0"], P("8")["t0"] + 2.0, "THE 8 AM WALL", f"{pc(P('8')['pa'])} OF THE DAY'S ARRIVALS IN 1 HOUR", True, RED),
    (P("8")["t0"] + 2.0, P("8")["t0"] + 4.0, f"{COMMUTE_8_ALIGHT:.1f}% OF COMMUTES", "END BETWEEN 8 AND 9 AM", True, RED),
    (P("10")["t0"], P("10")["t0"] + 2.0, "...AND IT'S GONE", f"10 AM · {pc(P('10')['pa'])}", False, INK2),
    (P("18")["t0"], P("18")["t0"] + 2.6, "6 PM RUSH", f"{pc(P('18')['pa'])} · NO WALL TONIGHT", True, BLUE),
    (P("23")["t0"], P("23")["t0"] + 2.0, "LAST TRAINS", "", False, INK2),
]
def banner_box(W, yb, tt_, sub, big, a, col):
    w = (16 if big else 8) * len(tt_) + 30; w = max(w, 8 * len(sub) + 30); w = min(w, 344)
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=HUDBG)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt_, size=40, fill=col if col == RED else INK, align="c")
        if sub and a > 0.12: text(W, 180, yb + 40, sub, fill=col if col != RED else INK, align="c")
    else:
        text(W, 180, yb + 3, tt_, fill=INK, align="c")
        if sub and a > 0.12: text(W, 180, yb + 21, sub, fill=col, align="c")
def banner(c, T):
    live = [b for b in BANNERS if b[0] <= T < b[1]]
    if live:
        t0, t1, tt_, sub, big, col = max(live, key=lambda b: b[0]); banner_box(c.t, BY, tt_, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); sign_text(c, T); card(c, T); graph(c, T); hud(c, T)
    return c

def scene(T):
    c = frame(T); W = c.t
    if T < PLAN[0]["t0"] + .2:
        W.rectangle([10, 46, 350, 136], fill=HUDBG); W.rectangle([10, 46, 350, 48], fill=RED)
        text(W, 180, 50, "TOKYO'S TRAINS", size=40, fill=INK, align="c")
        text(W, 180, 84, "HIT A WALL AT 8 AM", size=40, fill=RED, align="c")
        if T > .5: text(W, 180, 116, "1 PERSON = 0.1% OF THE DAY'S ARRIVALS", fill=INK2, align="c")
    else:
        banner(c, T)
    if T >= T_OUTRO:
        t = T - T_OUTRO
        W.rectangle([10, 46, 350, 250], fill=HUDBG); W.rectangle([10, 46, 350, 48], fill=RED)
        text(W, 180, 52, "SHARE OF THE DAY'S TRAIN ARRIVALS", fill=INK2, align="c")
        text(W, 180, 66, f"8-9 AM: {pc(P('8')['pa'])}", size=40, fill=RED, align="c")
        text(W, 180, 100, f"6-7 PM: {pc(P('18')['pa'])}", fill=INK, align="c")
        if t > .5: text(W, 180, 122, "STILL TRUE IN 2025:", fill=INK2, align="c"); text(W, 180, 138, "TOZAI LINE 7:50-8:50 AM = 160% FULL", fill=INK, align="c")
        if t > 1.0:
            text(W, 180, 172, "DATA: MLIT METROPOLITAN TRANSPORT", fill=INK2, align="c")
            text(W, 180, 188, "CENSUS 2015 (TOKYO AREA RAIL, WEEKDAY)", fill=INK2, align="c")
            text(W, 180, 204, "+ MLIT CONGESTION SURVEY FY2025", fill=INK2, align="c")
            text(W, 180, 224, "EVENING TRIPS LIKELY UNDERCOUNTED (MLIT)", fill=INK2, align="c")
    return c

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [P("8")["t0"], P("18")["t0"]]
def render_frame(T):
    random.seed(int(T * 1000))
    fr = compose_light(scene(T))
    for m in MOMENTS:
        if 0 <= T - m < 0.2:
            a = T - m; s = int(round(6 * FXK * math.exp(-a / 0.06) * math.sin(a * 90))); fr = np.roll(fr, s, axis=0)
    f = ease((T - (TOTAL - 0.8)) / 0.8)
    if f > 0: fr = (fr * (1 - f) + np.array(FRAME) * f).astype(np.uint8)
    return fr

# sections for rendering / Atelier
SEC = [("intro", 0.0, PLAN[0]["t0"]), ("dawn", PLAN[0]["t0"], P("8")["t0"]), ("wall", P("8")["t0"], P("10")["t0"]),
       ("midday", P("10")["t0"], P("17")["t0"]), ("evening", P("17")["t0"], P("21")["t0"]), ("night", P("21")["t0"], T_OUTRO),
       ("outro", T_OUTRO, TOTAL)]
NAMES = [s[0] for s in SEC]; START = {s[0]: s[1] for s in SEC}; DUR = {s[0]: s[2] - s[1] for s in SEC}
ATELIER_SECS = SEC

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
    if mode == "audio":
        render_audio(out); print(out, len(EV), "events"); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); Image.fromarray(render_frame(T)).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print("total", round(TOTAL, 2), "outro", T_OUTRO, {n: round(DUR[n], 2) for n in NAMES})
        for p in PLAN: print(p["h"], p["bars"], round(p["t0"], 1), p["pb"], p["pa"], p["people"], nnotes(p["pb"]), nnotes(p["pa"]))
        print("people", sum(p["people"] for p in PLAN), "notes", len(DATA_NOTES))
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
