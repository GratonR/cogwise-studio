"""BEEPMELODY — Christmas movies per year, 1938 -> 2022  (christmas-movies)
Chosen by Guillaume at the Rédac meeting 2026-12-06-1649 (point p15), mode AUTONOME.
Data: christmas_movies.csv = IMDb non-commercial datasets via TidyTuesday 2023-12-12 (holiday_movies.csv): feature films,
video and TV movies whose title contains « Christmas » / « Xmas », with at least 10 IMDb votes, counted by release year.
Cross-checked: recount from the IMDb dumps of 2026-12-07 with the same filter (column imdb_2026_recount: same shape, same
2021 peak, +0..+19 per year because old titles gained votes). Trend confirmed outside IMDb: TMDB keyword count
(M. Pugliese, 2022), BBC (Dec 2021: IMDb listings doubled since 2016, x4 since 2011), Bloomberg (Hallmark 23 -> 31 -> 40,
2020-2022). 2023 is incomplete in the snapshot: the series stops at 2022.

Scene (DA claire, like « The Race to the Sky »): a snowy square at dusk, one big pixel tree. One year = one beat.
Every movie of that year = one light that pops onto the tree on the beat; snowfall = that year's count. Empty years stay
dark (rest in the music). The star on top lights up on the record (2021: 158). Counter on top, small bar graph below.

    python3 christmas_movies.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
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
ROWS = list(csv.DictReader(open(os.path.join(HERE, "christmas_movies.csv"))))
YEARS = [int(r["date"]) for r in ROWS]
N = {int(r["date"]): int(r["value"]) for r in ROWS}
TV = {int(r["date"]): int(r["tvMovie"]) for r in ROWS}
VID = {int(r["date"]): int(r["video"]) for r in ROWS}
Y0Y, Y1Y = YEARS[0], YEARS[-1]
assert (Y0Y, Y1Y, len(YEARS)) == (1938, 2022, 85)
REC_Y = max(N, key=N.get)
assert REC_Y == 2021 and N[2021] == 158 and N[2022] == 154 and N[1938] == 1
CUM = {}; s = 0
for y in YEARS: s += N[y]; CUM[y] = s
TOTALN = CUM[Y1Y]
assert TOTALN == 1835
ZERO = [y for y in YEARS if N[y] == 0]
BREAKS = [1989, 2010]                       # count falls sharply (10 -> 6, 37 -> 29): the music breaks
assert N[1988] == 10 and N[1989] == 6 and N[2009] == 37 and N[2010] == 29
LMAX = math.log(N[REC_Y])
def level(v): return math.log(v) / LMAX if v > 0 else 0.0        # 0 = one movie, 1 = the record

# ================= clock =================
BPM = 86; BEAT = 60 / BPM; BAR = 4 * BEAT                       # one year = one beat
T0 = BAR                                                       # 1938 on the downbeat of bar 2
def tyr(y): return T0 + (y - Y0Y) * BEAT
T_REC = tyr(REC_Y)
T_LAST = tyr(Y1Y)
T_END = T_LAST + BAR
OUTRO = 3.2
TOTAL = T_END + OUTRO
def year_at(T):
    if T < T0: return Y0Y
    return min(Y1Y, Y0Y + int((T - T0 + 1e-6) // BEAT))
CUTS = [0, T0, tyr(1960), tyr(1985), tyr(2005), T_END, TOTAL]
NAMES = ["intro", "a", "b", "c", "d", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}

# ================= palette (DA claire: winter dusk) =================
SKY0, SKY1 = (150, 176, 226), (238, 214, 226)
HILL1, HILL2 = (196, 206, 236), (222, 230, 246)
SNOW, SNOW2 = (250, 252, 255), (214, 224, 242)
TREE1, TREE2, TREE3 = (34, 112, 78), (46, 136, 92), (26, 90, 64)
TRUNK = (110, 74, 50)
HOUSE, HOUSE2, ROOF, WIN = (196, 120, 104), (150, 132, 170), (250, 252, 255), (255, 214, 120)
INK, INK2 = (44, 44, 66), (110, 112, 140)
CREAM, WHITE = (255, 250, 240), (255, 255, 255)
HUDBG, HUDINK, HUDINK2 = CREAM, INK, INK2
RED = (214, 52, 64)
GREEN = (30, 140, 90)
GOLD = (230, 170, 30)
BLUE = (60, 110, 210)
FRAME = SKY1
LIGHTC = [(255, 70, 80), (255, 206, 60), (90, 160, 255), (255, 140, 40), (240, 90, 220), (120, 240, 150)]
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))

# ================= layout (art px; text layer = x2) =================
PANEL_Y1 = 72          # counter panel bottom (art)
TREE_TOP, TREE_BOT = 122, 222
TCX = 90
GROUND = 220
TIERS = [(122, 158, 16, 42), (146, 190, 22, 60), (176, 222, 30, 80)]   # (y0, y1, half-width at top, half-width at bottom)

def _tree_mask():
    m = Image.new("L", (AW, AH), 0); d = ImageDraw.Draw(m)
    for y0, y1, w0, w1 in TIERS:
        d.polygon([(TCX, y0 - 2), (TCX + w1, y1), (TCX - w1, y1)], fill=255)
    return np.array(m) > 0
MASK = _tree_mask()
def _lights():
    """one fixed spot per movie, 1835 spots spread over the whole tree (inner pixels only)"""
    er = MASK.copy()
    er[1:, :] &= MASK[:-1, :]; er[:-1, :] &= MASK[1:, :]; er[:, 1:] &= MASK[:, :-1]; er[:, :-1] &= MASK[:, 1:]
    ys, xs = np.nonzero(er)
    rng = np.random.default_rng(25)
    idx = rng.permutation(len(xs))
    pts = []
    k = 0
    while len(pts) < TOTALN:                    # cycle if needed (not expected: ~4000 inner pixels)
        i = idx[k % len(idx)]; pts.append((int(xs[i]), int(ys[i]))); k += 1
    return pts
LIGHTS = _lights()
assert len(set(LIGHTS)) == TOTALN, "a light spot is shared"
LYEAR = []                                      # light index -> (year, rank in year)
for y in YEARS:
    for r in range(N[y]): LYEAR.append((y, r))

def light_time(i):
    y, r = LYEAR[i]
    return tyr(y) + (r / max(1, N[y])) * BEAT * .85      # a year's lights pop across its beat

LT = np.array([light_time(i) for i in range(TOTALN)])

def beat_phase(T): return ((T - T0) / BEAT) % 1.0 if T >= T0 else (T / BEAT) % 1.0
def since_year(T): return T - tyr(year_at(T)) if T >= T0 else 99

# ================= scene =================
def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    yi = year_at(T)
    for y in range(PANEL_Y1, GROUND + 1, 2):
        d.rectangle([0, y, AW, y + 1], fill=mixc(SKY0, SKY1, (y - PANEL_Y1) / (GROUND - PANEL_Y1)))
    d.rectangle([0, 0, AW, PANEL_Y1], fill=SKY0)
    # moon
    d.ellipse([140, 84, 156, 100], fill=(255, 250, 230))
    # snowy hills
    for col, amp, base, fr, ph in [(HILL1, 8, 176, .05, 0), (HILL2, 6, 196, .08, 2)]:
        pts = [(x, base - amp * (0.6 * math.sin(x * fr + ph) + 0.4 * math.sin(x * fr * 2.1 + 1))) for x in range(0, AW + 4, 4)]
        d.polygon(pts + [(AW, GROUND), (0, GROUND)], fill=col)
    # houses left and right, windows lit
    for hx, hw, hh, col in [(4, 26, 22, HOUSE), (32, 18, 16, HOUSE2), (132, 20, 18, HOUSE2), (152, 26, 24, HOUSE)]:
        d.rectangle([hx, GROUND - hh, hx + hw, GROUND], fill=col)
        d.polygon([(hx - 3, GROUND - hh), (hx + hw / 2, GROUND - hh - 10), (hx + hw + 3, GROUND - hh)], fill=ROOF)
        for wx in range(hx + 4, hx + hw - 4, 8):
            d.rectangle([wx, GROUND - hh + 5, wx + 3, GROUND - hh + 9], fill=WIN)
    # ground
    d.rectangle([0, GROUND, AW, AH], fill=SNOW)
    d.rectangle([0, GROUND, AW, GROUND], fill=SNOW2)
    # tree
    d.rectangle([TCX - 6, 222, TCX + 6, 232], fill=TRUNK)
    for (y0, y1, w0, w1), col in zip(TIERS, (TREE2, TREE1, TREE3)):
        d.polygon([(TCX, y0 - 2), (TCX + w1, y1), (TCX - w1, y1)], fill=col)
        for k in range(-w1, w1 + 1, 8):                       # snow on the tier edge
            d.rectangle([TCX + k, y1 - 1, TCX + k + 4, y1], fill=SNOW)
    # lights: every movie released so far
    n_on = int(np.searchsorted(LT, T, side="right"))
    px = img.load()
    for i in range(n_on):
        x, y = LIGHTS[i]
        a = T - LT[i]
        tw = (math.sin(T * 5.0 + i * 1.7) > -.6)              # gentle twinkle
        col = LIGHTC[i % len(LIGHTC)] if tw else mixc(LIGHTC[i % len(LIGHTC)], TREE1, .55)
        if a < .25:                                           # a new light: white flash + halo
            col = WHITE
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < AW and 0 <= y + dy < AH: px[x + dx, y + dy] = (255, 246, 200)
        px[x, y] = col
    # star: grey until the record, gold after
    lit = T >= T_REC
    sc = GOLD if lit else (170, 170, 190)
    star(d, TCX, TREE_TOP - 7, 9 if lit else 5, sc)
    if lit and T - T_REC < 1.2:                               # burst
        f = (T - T_REC) / 1.2
        for k in range(12):
            ang = k * math.pi / 6; r = 8 + 40 * ease(f)
            d.rectangle([TCX + r * math.cos(ang) - 1, TREE_TOP - 7 + r * math.sin(ang) - 1,
                         TCX + r * math.cos(ang) + 1, TREE_TOP - 7 + r * math.sin(ang) + 1], fill=mixc(GOLD, SKY1, f))
    # snow: density = that year's count
    n = 4 + int(.75 * N[yi]) if T >= T0 else 4
    for j in range(n):
        rnd = random.Random(j * 7919)
        sx = rnd.uniform(0, AW); sp = rnd.uniform(9, 18); ph = rnd.uniform(0, 400)
        yy = PANEL_Y1 + ((T * sp + ph) % (GROUND - PANEL_Y1 + 10))
        xx = (sx + 4 * math.sin(T * 1.3 + j)) % AW
        d.rectangle([xx, yy, xx, yy], fill=WHITE)
    return img

def star(d, cx, cy, r, col):
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * .45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col)

def counter(c, T):
    W = c.t; yi = year_at(T)
    W.rectangle([16, 46, 344, 2 * PANEL_Y1 - 4], fill=HUDBG); W.rectangle([16, 46, 344, 47], fill=RED)
    pop = T >= T0 and since_year(T) < .2
    if T < T0:
        return
    n = N[yi]
    text(W, 180, 49, f"CHRISTMAS MOVIES IN {yi}", fill=HUDINK2, align="c")
    col = (RED if pop else HUDINK) if n else INK2
    text(W, 180, 66, f"{n}", size=40, fill=col, align="c")
    text(W, 180, 100, "NONE THAT YEAR" if n == 0 else ("NEW MOVIE" if n == 1 else "NEW MOVIES"), fill=HUDINK2 if n == 0 else HUDINK, align="c")
    cum = int(np.searchsorted(LT, T, side="right"))
    text(W, 180, 118, f"TOTAL SINCE 1938: {cum:,}", fill=GREEN, align="c")

def graph(c, T):
    W = c.t; x0, x1, gy0, gy1 = 30, 336, 500, 606
    W.rectangle([16, 462, 344, 636], fill=HUDBG); W.rectangle([16, 462, 344, 463], fill=HUDINK)
    text(W, 180, 465, "MOVIES WITH CHRISTMAS IN THE TITLE", fill=HUDINK, align="c")
    text(W, 180, 481, "PER YEAR · IMDB (10+ VOTES)", fill=HUDINK2, align="c")
    def X(y): return x0 + (x1 - x0) * (y - Y0Y) / (Y1Y - Y0Y + 1)
    def Y(v): return gy1 - (gy1 - gy0) * v / 160
    for v in (50, 100, 150):
        W.line([x0, Y(v), x1, Y(v)], fill=(234, 228, 216))
        text(W, x0 - 2, Y(v) - 9, str(v), fill=HUDINK2, align="r")
    W.line([x0, gy1, x1, gy1], fill=HUDINK2)
    show = Y1Y if T >= T_END else (year_at(T) if T >= T0 else Y0Y - 1)
    bw = (x1 - x0) / (Y1Y - Y0Y + 1)
    for y in YEARS:
        if y > show or N[y] == 0: continue
        hot = y == show and since_year(T) < .25 and T < T_END
        col = GOLD if y == REC_Y else (RED if hot else GREEN)
        W.rectangle([X(y), Y(N[y]), X(y) + max(1, bw - 1), gy1], fill=col)
    for yy, al in ((1938, "l"), (1977, "c"), (2021, "r")):
        if show >= yy or yy == 1938:
            text(W, X(yy) + (bw if yy == 2021 else 0), 610, str(yy), fill=GOLD if yy == REC_Y else HUDINK2, align=al)

def hud(c, T):
    W = c.t
    W.rectangle([16, 14, 344, 40], fill=HUDBG); W.rectangle([16, 40, 344, 41], fill=HUDINK)
    text(W, 24, 17, "EVERY CHRISTMAS MOVIE", fill=HUDINK2)
    text(W, 336, 17, f"{year_at(T)}" if T >= T0 else "1938-2022", fill=HUDINK, align="r")

def banner_box(W, yb, tt, sub, big, a, col):
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30); w = min(w, 340)
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=HUDBG)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt, size=40, fill=HUDINK, align="c")
        if sub and a > 0.15: text(W, 180, yb + 40, sub, fill=col, align="c")
    else:
        text(W, 180, yb + 3, tt, fill=HUDINK, align="c")
        if sub and a > 0.15: text(W, 180, yb + 21, sub, fill=col, align="c")

BY = 2 * PANEL_Y1 + 6
assert TV[1977] == 13 == N[1977]
assert VID[1995] == 11 and N[1995] == 19
assert N[2017] < 100 <= N[2018] and min(N[y] for y in range(2018, 2023)) > 100
assert N[2020] > 2 * N[2016] and N[2016] == 70 and N[2020] == 155
assert CUM[1985] == 155 < N[2021]
assert round(N[2021] / 52) == 3
BANNERS = [   # t0, t1, title, sub, big, colour
    (tyr(1938), tyr(1938) + 2.6, "1938", "EVERY BEEP = 1 YEAR · 1 LIGHT = 1 MOVIE", True, RED),
    (tyr(1942), tyr(1942) + 1.6, "1938: A CHRISTMAS CAROL", "THE ONLY ONE THAT YEAR", False, GREEN),
    (tyr(1947), tyr(1947) + 1.6, "1947: 5 IN ONE YEAR", "2 OF THEM: A CHRISTMAS CAROL", False, GREEN),
    (tyr(1960), tyr(1960) + 1.2, "1960: NONE", "THE LAST EMPTY YEAR", False, INK2),
    (tyr(1977), tyr(1977) + 2.2, "1977: TV TAKES OVER", "13 MOVIES · ALL 13 MADE FOR TV", True, BLUE),
    (tyr(1989), tyr(1989) + 1.4, "1989: DOWN TO 6", "", False, RED),
    (tyr(1995), tyr(1995) + 2.0, "1995: STRAIGHT TO VIDEO", "11 OF THE 19 · VHS ERA", False, BLUE),
    (tyr(2010), tyr(2010) + 1.2, "2010: A DIP", "37 TO 29", False, RED),
    (tyr(2011), tyr(2011) + 2.0, "2011: THE BOOM", "47 · THEN IT NEVER STOPS", True, GREEN),
    (tyr(2018), tyr(2018) + 2.0, "OVER 100 A YEAR", "2018: 117", True, GREEN),
    (tyr(2020), tyr(2020) + 1.4, "2020: 155", "MORE THAN DOUBLE 2016 (70)", False, GREEN),
    (T_REC, T_END, "2021: 158", "THE RECORD · 3 A WEEK", True, GOLD),
]
def banner(c, T):
    cur = None
    for t0, t1, tt, sub, big, col in BANNERS:
        if t0 <= T < t1 and tt: cur = (t0, tt, sub, big, col)
    if cur:
        t0, tt, sub, big, col = cur
        banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); graph(c, T); counter(c, T); hud(c, T)
    return c

def sc_intro(t):
    T = t; c = frame(T); W = c.t
    W.rectangle([16, 46, 344, 140], fill=HUDBG); W.rectangle([16, 46, 344, 48], fill=RED)
    text(W, 180, 52, "1 CHRISTMAS MOVIE", size=40, fill=HUDINK, align="c")
    text(W, 180, 86, "IN 1938.", size=40, fill=RED, align="c")
    if t > .9: text(W, 180, 118, "THEN THIS HAPPENED", fill=HUDINK2, align="c")
    return c

def sc_years(name):
    def f(t):
        T = START[name] + t; c = frame(T); banner(c, T); return c
    return f

def sc_outro(t):
    T = T_END + t; c = frame(T_END - 1e-3); W = c.t
    W.rectangle([16, 46, 344, 300], fill=HUDBG); W.rectangle([16, 46, 344, 48], fill=GOLD)
    if t > .05:
        text(W, 180, 54, "1938: 1 MOVIE", size=40, fill=HUDINK, align="c")
    if t > .4:
        text(W, 180, 88, "2021: 158", size=40, fill=GOLD, align="c")
    if t > .8:
        text(W, 180, 126, "2021 ALONE > 1938-1985 COMBINED", fill=GREEN, align="c")
        text(W, 180, 144, f"{TOTALN:,} SINCE 1938", fill=GREEN, align="c")
        text(W, 180, 162, "WHICH ONE DO YOU REWATCH?", fill=HUDINK, align="c")
    if t > 1.2:
        text(W, 180, 194, "DATA: IMDB NON-COMMERCIAL DATASETS", fill=HUDINK2, align="c")
        text(W, 180, 212, "VIA TIDYTUESDAY (2023). MOVIE, VIDEO", fill=HUDINK2, align="c")
        text(W, 180, 230, "& TV MOVIE TITLES WITH CHRISTMAS", fill=HUDINK2, align="c")
        text(W, 180, 248, "OR XMAS, 10+ VOTES. 2023 INCOMPLETE.", fill=HUDINK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for n in NAMES[1:-1]: SCENEFN[n] = sc_years(n)

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [tyr(1977), tyr(2011), tyr(2018), T_REC]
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

# music events for the Atelier (dump_events.py) live in the audio module
try:
    from christmas_movies_audio import EV, atelier_events, ATELIER_KIND, ATELIER_SECS   # noqa: E402
except ImportError:
    pass

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "audio":
        from christmas_movies_audio import render_audio
        render_audio(out); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print(round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES}, "record", round(T_REC, 2), "last", round(T_LAST, 2))
        print("zero years", ZERO, "breaks", BREAKS, "total movies", TOTALN)
        for y in (1947, 1960, 1977, 1989, 1995, 2010, 2011, 2018, 2020, 2021, 2022): print(y, round(tyr(y), 2))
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
