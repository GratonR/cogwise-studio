"""BEEPMELODY — one day of electricity in France  (france-power-day)
« Partir de la musique » : Guillaume's track « Midi » (128 BPM, intro / montée / drop / fin) is the skeleton; its melody is
re-played by the data (tools/render_score.js, tessiture complète 0-15, co-pilote step 2).
Data: France electricity load, Thursday 26 Nov 2026, every 15 min (96 values), france_power_day.csv.
Sections: intro = 00:00-06:00 (1 note = 1 quarter hour), montée = 06:00-09:00, drop = 09:00-21:00 (the 18:45 peak),
fin = 21:00-24:00.  The picture follows events.json: every melody note = one quarter hour lighting up.

Scene: a French city at the hour of the note. The sky follows the clock (night, dawn, day, dusk), the number of lit
windows follows the load, every note sends a spark along the power line and lights the next point of the day curve.

    python3 france_power_day.py info out | at out <T> ... | render out | final out x.mp4
"""
import sys, os, math, random, subprocess, json
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease)
from pi import Ctx

FXK = float(os.environ.get("PI_FX", "0.5"))

# ================= data + score =================
DATA = json.load(open(os.path.join(HERE, "france_power_day", "data_full.json")))
VAL = [float(v) for v in DATA["values"]]; LAB = DATA["labels"]
N = len(VAL); VMIN, VMAX = min(VAL), max(VAL)
I_MIN, I_MAX = VAL.index(VMIN), VAL.index(VMAX)
SCORE = json.load(open(os.path.join(HERE, "france_power_day", "events.json")))
EV = [(e["t"], e["k"], e) for e in SCORE["events"]]
NOTES = sorted((e["t"], e["i"]) for e in SCORE["events"] if "i" in e)
SECS = SCORE["secs"]
T0 = NOTES[0][0]
TOTAL = 75.0                                     # the track's last bar ends at 75.05 s; video cut at 75.0 with a fade
T_PEAK = [t for t, i in NOTES if i == I_MAX][0]
T_MIN = [t for t, i in NOTES if i == I_MIN][0]
CUTS = [0.0] + [s["t0"] for s in SECS[1:]] + [SECS[-1]["t1"] - 6.0, TOTAL]
NAMES = ["intro", "montee", "drop", "fin", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}
BPM = SCORE["bpm"]; BEAT = 60 / BPM

def note_at(T):
    """(index of the last note played, its data index, age of that note in s)"""
    k = -1
    for j, (t, i) in enumerate(NOTES):
        if t <= T + 1e-6: k = j
        else: break
    if k < 0: return -1, 0, 9.0
    return k, NOTES[k][1], T - NOTES[k][0]

def gw(v): return f"{v / 1000:.1f} GW"
def hhmm(i): return LAB[i]
def ampm(i):
    h, m = map(int, LAB[i].split(":")); s = "AM" if h < 12 else "PM"; h12 = h % 12 or 12
    return f"{h12}:{m:02d} {s}" if m else f"{h12} {s}"
def hour_f(i): h, m = map(int, LAB[i].split(":")); return h + m / 60

# ================= palette (clear DA, like altitude-race) =================
CREAM, WHITE = (255, 249, 236), (255, 255, 255)
INK, INK2 = (40, 44, 62), (110, 116, 138)
VOLT, VOLT2 = (255, 196, 40), (236, 140, 20)
PEAKC = (226, 62, 70)
LOWC = (60, 110, 200)
HUDBG, HUDINK, HUDINK2 = CREAM, INK, INK2
SKY_KEYS = [  # hour, top colour, horizon colour
    (0, (18, 24, 58), (40, 48, 96)), (6.5, (30, 40, 90), (120, 90, 140)), (8.3, (120, 170, 226), (250, 190, 150)),
    (10, (110, 176, 236), (196, 226, 248)), (15.5, (110, 176, 236), (200, 228, 248)), (16.9, (90, 110, 190), (250, 150, 90)),
    (18, (30, 36, 86), (90, 70, 130)), (24, (18, 24, 58), (40, 48, 96))]
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))
def sky_at(h):
    for (h0, a0, b0), (h1, a1, b1) in zip(SKY_KEYS, SKY_KEYS[1:]):
        if h0 <= h <= h1:
            f = (h - h0) / (h1 - h0); return mixc(a0, a1, f), mixc(b0, b1, f)
    return SKY_KEYS[0][1], SKY_KEYS[0][2]
def is_dark(h): return h < 7.9 or h > 17.3

# ================= city (built once) =================
SKY_Y1 = 212                     # ground line of the buildings (art px)
WIRE_Y = 234
rng = random.Random(26)
BUILD = []                        # (x0, x1, top, colour, roof)
x = -4
while x < AW:
    w = rng.choice([18, 22, 26, 30]); h = rng.choice([46, 54, 62, 70, 78])
    if 60 < x < 110: h += 14
    col = rng.choice([(226, 214, 190), (214, 198, 172), (204, 190, 166), (232, 222, 200)])
    BUILD.append((x, x + w, SKY_Y1 - h, col, rng.random() < .6)); x += w + rng.choice([0, 0, 2])
WINS = []                         # every window: (x, y, rank)
for (x0, x1, top, col, roof) in BUILD:
    for wy in range(top + 10, SKY_Y1 - 8, 8):
        for wx in range(x0 + 3, x1 - 4, 5):
            if 0 <= wx < AW - 2: WINS.append((wx, wy))
order = list(range(len(WINS))); rng.shuffle(order)
RANK = {k: r for r, k in enumerate(order)}
NW = len(WINS)
def lit_count(v): return int(NW * (0.12 + 0.86 * (v - VMIN) / (VMAX - VMIN)))
STARS = [(rng.randrange(AW), rng.randrange(28, 150)) for _ in range(40)]
PYLONS = [16, 76, 136, 196]

def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    k, i, age = note_at(T)
    h = hour_f(i) if k >= 0 else 0.0
    top, hor = sky_at(h)
    for y in range(0, SKY_Y1):
        d.line([0, y, AW, y], fill=mixc(top, hor, (y / SKY_Y1) ** 1.6))
    dark = is_dark(h)
    if dark:
        for sx, sy in STARS:
            if (sx * 7 + sy) % 3 or h > 20 or h < 5: d.point((sx, sy), fill=(230, 230, 250) if (sx + int(T * 2)) % 9 else (160, 160, 200))
    # sun / moon on an arc: sun 7:45 -> 17:00, moon otherwise
    if 8.3 <= h <= 17.0:
        f = (h - 8.3) / (17.0 - 8.3); cx = 14 + f * (AW - 28); cy = 170 - math.sin(f * math.pi) * 70
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 226, 120)); d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 244, 190))
    else:
        hh = h if h >= 17.0 else h + 24
        f = (hh - 17.0) / (32.3 - 17.0); cx = 14 + f * (AW - 28); cy = 118 - math.sin(f * math.pi) * 60
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(236, 236, 214)); d.ellipse([cx - 3, cy - 8, cx + 9, cy + 4], fill=top)
    # buildings
    v = VAL[i] if k >= 0 else VAL[0]
    nl = lit_count(v)
    prev_nl = lit_count(VAL[NOTES[k - 1][1]]) if k > 0 else nl
    for (x0, x1, tp, col, roof) in BUILD:
        c = col if not dark else mixc(col, (60, 62, 96), .62)
        d.rectangle([x0, tp, x1 - 1, SKY_Y1], fill=c)
        if roof: d.polygon([(x0 - 1, tp), (x1, tp), (x1 - 4, tp - 6), (x0 + 3, tp - 6)], fill=mixc(c, (70, 80, 110), .45))
        d.line([x0, tp, x1 - 1, tp], fill=mixc(c, INK, .35))
    for w, (wx, wy) in enumerate(WINS):
        r = RANK[w]
        if r < nl:
            new = r >= prev_nl and age < .35
            fill = WHITE if new else ((255, 214, 100) if dark else (255, 236, 160))
        else:
            fill = (44, 48, 80) if dark else (150, 170, 196)
        d.rectangle([wx, wy, wx + 2, wy + 3], fill=fill)
    # street + power line
    d.rectangle([0, SKY_Y1, AW, AH], fill=(70, 74, 96) if dark else (150, 154, 170))
    d.rectangle([0, SKY_Y1, AW, SKY_Y1 + 2], fill=(52, 56, 76) if dark else (120, 124, 140))
    pc = (40, 42, 60)
    for px in PYLONS:
        d.line([px, WIRE_Y - 18, px - 6, SKY_Y1 + 40], fill=pc); d.line([px, WIRE_Y - 18, px + 6, SKY_Y1 + 40], fill=pc)
        d.line([px - 8, WIRE_Y - 12, px + 8, WIRE_Y - 12], fill=pc); d.line([px - 5, WIRE_Y - 2, px + 5, WIRE_Y - 2], fill=pc)
        for yy in range(WIRE_Y - 10, SKY_Y1 + 36, 8): d.line([px - 4, yy, px + 4, yy + 6], fill=pc)
    for a, b in zip(PYLONS, PYLONS[1:]):
        for yo in (-12, -2):
            pts = [(a + (b - a) * s / 20, WIRE_Y + yo + 5 * math.sin(math.pi * s / 20)) for s in range(21)]
            d.line(pts, fill=(30, 30, 44))
    # spark: every note runs along the wire, left to right
    if k >= 0 and age < .5:
        f = age / .5; sx = PYLONS[0] + (PYLONS[-1] - PYLONS[0]) * f
        seg = min(2, int((sx - PYLONS[0]) // 60)); a = PYLONS[seg]; s = (sx - a) / 60
        sy = WIRE_Y - 12 + 5 * math.sin(math.pi * s)
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=VOLT); d.point((sx, sy), fill=WHITE)
    return img

# ================= text layer =================
def hud(c, T):
    W = c.t
    W.rectangle([16, 14, 344, 40], fill=HUDBG); W.rectangle([16, 40, 344, 41], fill=HUDINK)
    text(W, 24, 17, "FRANCE · POWER DEMAND", fill=HUDINK2)
    text(W, 336, 17, "THU 26 NOV 2026", fill=HUDINK, align="r")

def meter(c, T):
    W = c.t; k, i, age = note_at(T)
    if k < 0: return
    v = VAL[i]; col = PEAKC if i == I_MAX else (LOWC if i == I_MIN else HUDINK)
    W.rectangle([16, 46, 344, 104], fill=HUDBG)
    W.rectangle([16, 46, 344, 48], fill=VOLT2 if i != I_MAX else PEAKC)
    text(W, 40, 52, hhmm(i), size=40, fill=HUDINK)
    text(W, 40, 82, ampm(i), fill=HUDINK2)
    text(W, 320, 52, gw(v), size=40, fill=col, align="r")
    text(W, 320, 82, f"{v:,.0f} MW".replace(",", " "), fill=HUDINK2, align="r")
    # bar meter, 50 -> 75 GW
    x0, x1 = 160, 196
    W.rectangle([166, 54, 186, 98], outline=HUDINK2)
    f = (v - 50000) / 25000; yy = 97 - f * 42
    W.rectangle([168, yy, 184, 96], fill=VOLT if i != I_MAX else PEAKC)

def graph(c, T):
    W = c.t; k, i, age = note_at(T)
    W.rectangle([16, 514, 344, 636], fill=HUDBG); W.rectangle([16, 514, 344, 515], fill=HUDINK)
    text(W, 180, 518, "EVERY BEEP = 15 MINUTES OF THE DAY", fill=HUDINK, align="c")
    x0, x1, y0, y1 = 44, 332, 548, 606                # y0 = 75 GW, y1 = 50 GW
    def X(j): return x0 + (x1 - x0) * j / N
    def Y(v): return y1 - (y1 - y0) * (v - 50000) / 25000
    for g in (50, 60, 70):
        yy = Y(g * 1000); W.line([x0, yy, x1, yy], fill=(226, 220, 206)); text(W, x0 - 4, yy - 10, f"{g}", fill=HUDINK2, align="r")
    text(W, x0 - 4, 534, "GW", fill=HUDINK2, align="r")
    for hh, lab in ((0, "0H"), (6, "6H"), (12, "12H"), (18, "18H"), (24, "24H")):
        text(W, X(hh * 4), 610, lab, fill=HUDINK2, align="c")
    if k < 0: return
    hi = max(NOTES[j][1] for j in range(k + 1))       # how far the day has been played
    pts = [(X(j), Y(VAL[j])) for j in range(hi + 1)]
    if len(pts) > 1: W.line(pts, fill=VOLT2, width=2)
    if hi >= I_MIN: W.rectangle([X(I_MIN) - 2, Y(VMIN) - 2, X(I_MIN) + 2, Y(VMIN) + 2], fill=LOWC)
    if hi >= I_MAX: W.rectangle([X(I_MAX) - 2, Y(VMAX) - 2, X(I_MAX) + 2, Y(VMAX) + 2], fill=PEAKC)
    r = 4 if age < .15 else 3
    W.ellipse([X(i) - r, Y(VAL[i]) - r, X(i) + r, Y(VAL[i]) + r], fill=PEAKC if i == I_MAX else INK)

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

def t_of(i): return [t for t, j in NOTES if j == i][0]
BY = 112
RISE = VMAX - VMIN
BANNERS = [   # t0, t1, title, sub, big, colour
    (T_MIN, T_MIN + 2.6, f"{ampm(I_MIN)}: LOWEST", f"{gw(VMIN)} · FRANCE IS ASLEEP", True, LOWC),
    (START["montee"], START["montee"] + 2.6, "6 AM", "FRANCE WAKES UP", True, VOLT2),
    (START["drop"], START["drop"] + 2.6, "9 AM", f"+{RISE / 1000 * (VAL[36] - VMIN) / RISE:.1f} GW SINCE {ampm(I_MIN)}", True, VOLT2),
    (t_of(50), t_of(50) + 2.2, "LUNCH PLATEAU", f"{ampm(50)} · {gw(VAL[50])}", False, VOLT2),
    (t_of(65), t_of(65) + 2.2, "AFTERNOON DIP", f"{ampm(65)} · {gw(VAL[65])}", False, LOWC),
    (t_of(68), t_of(68) + 2.4, "NIGHT FALLS", "EVERY LIGHT COMES ON", False, VOLT2),
    (T_PEAK, T_PEAK + 3.2, f"{ampm(I_MAX)}: PEAK", f"{gw(VMAX)} · HIGHEST OF THE DAY", True, PEAKC),
    (START["fin"], START["fin"] + 2.4, "9 PM", "AND IT FALLS BACK", False, LOWC),
]
def banner(c, T):
    for t0, t1, tt, sub, big, col in BANNERS:
        if t0 <= T < t1: banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8)
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); graph(c, T); return c

def sc_intro(t):
    T = t; c = frame(T); W = c.t; hud(c, T)
    if T < 4.0:
        W.rectangle([16, 46, 344, 150], fill=HUDBG); W.rectangle([16, 46, 344, 48], fill=PEAKC)
        text(W, 180, 52, "FRANCE HITS 72 GW", size=40, fill=HUDINK, align="c")
        text(W, 180, 86, "AT 6:45 PM", size=40, fill=PEAKC, align="c")
        if T > 1.0: text(W, 180, 124, "ONE DAY OF ELECTRICITY, 15 MIN BY 15 MIN", fill=HUDINK2, align="c")
    else:
        meter(c, T); banner(c, T)
    return c

def sc_day(name):
    def f(t):
        T = START[name] + t; c = frame(T); hud(c, T); meter(c, T); banner(c, T); return c
    return f

def sc_outro(t):
    T = START["outro"] + t; c = frame(T); W = c.t; hud(c, T)
    W.rectangle([16, 46, 344, 300], fill=HUDBG); W.rectangle([16, 46, 344, 48], fill=VOLT2)
    text(W, 180, 54, "ONE THURSDAY IN FRANCE", fill=HUDINK2, align="c")
    if t > .2:
        text(W, 180, 76, f"LOW  {gw(VMIN)}", size=40, fill=LOWC, align="c")
        text(W, 180, 110, f"AT {ampm(I_MIN)}", fill=LOWC, align="c")
    if t > .8:
        text(W, 180, 134, f"PEAK {gw(VMAX)}", size=40, fill=PEAKC, align="c")
        text(W, 180, 168, f"AT {ampm(I_MAX)}", fill=PEAKC, align="c")
    if t > 1.4:
        text(W, 180, 194, f"+{(VMAX / VMIN - 1) * 100:.0f}% IN 15 HOURS", size=40, fill=HUDINK, align="c")
    if t > 2.0:
        text(W, 180, 240, "DATA: ENERGY-CHARTS (FRAUNHOFER ISE),", fill=HUDINK2, align="c")
        text(W, 180, 258, "ENTSO-E / RTE LOAD, 15-MIN VALUES", fill=HUDINK2, align="c")
        text(W, 180, 276, "LOCAL TIME (CET)", fill=HUDINK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "montee": sc_day("montee"), "drop": sc_day("drop"), "fin": sc_day("fin"), "outro": sc_outro}

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [T_PEAK]
def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    fr = compose_light(SCENEFN[name](t))
    for m in MOMENTS:
        if 0 <= T - m < 0.25:
            a = T - m; s = int(round(6 * FXK * math.exp(-a / 0.08) * math.sin(a * 90))); fr = np.roll(fr, s, axis=0)
            if a < .06: fr = np.clip(fr.astype(np.int16) + 70, 0, 255).astype(np.uint8)
    if name == "outro":
        f = ease((t - (DUR[name] - 1.0)) / 1.0)
        if f > 0: fr = (fr * (1 - f) + np.array((18, 24, 58)) * f).astype(np.uint8)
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

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print(round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES}, "notes", len(NOTES), "peak", round(T_PEAK, 2), "min", round(T_MIN, 2), "windows", NW)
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
