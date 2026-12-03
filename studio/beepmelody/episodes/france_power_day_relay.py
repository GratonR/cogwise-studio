"""BEEPMELODY — WHO POWERS FRANCE AFTER SUNSET? (france-power-day, r7 = co-pilot step 3/4 visuals)
Three lanes like the pilot (THE RACE TO THE SKY): nuclear / solar / gas + hydro reservoirs, one thursday (26 Nov 2026),
96 quarter-hours. Each lane = a glowing column whose height = GW, topped by its icon; the sky follows the real clock
(sunrise ~8:20, sunset ~17:00 in Paris). Broken axis (0-12 GW, then 40-50 GW) with the SAME px per GW on both sides.
Music: decision r6 = A « Midi » (france_power_day_r6_music.py, mood A, unchanged), cut at 74.2 s.
Data: france_power_day_mix.csv (Energy-Charts / Fraunhofer ISE, ENTSO-E + RTE relay).

    python3 france_power_day_relay.py info out | at out <t> ... | audio out/music.wav | render out | final out x.mp4
"""
import sys, os, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx, warp
import france_power_day_r6_music as MUS

FXK = float(os.environ.get("PI_FX", "0.5"))
MOOD = "A"

# ================= data =================
R = MUS.R; N = MUS.N
NUC, SOL, REL = MUS.NUC, MUS.SOL, MUS.REL
LOAD = [float(r["load_MW"]) / 1e3 for r in R]
CLOCK = [r["date"][11:16] for r in R]
I_PEAK = MUS.I_PEAK                                    # 18:45
LANES = ["nuc", "sol", "rel"]
VAL = {"nuc": NUC, "sol": SOL, "rel": REL}
NAME = {"nuc": "NUCLEAR", "sol": "SOLAR", "rel": "GAS+HYDRO"}

# ================= timeline = the music =================
EVM, T, TOTAL_MUS, BEAT, M = MUS.build(MOOD)
ST = T[1] - T[0]
TOTAL = 74.2                                            # cut (75.23 s piece -> 62-75 s rule), fade 0.8 s
EV = EVM
NOTE_T = {"nuc": [T[i] for i in range(N) if i % 4 == 0],
          "sol": [T[i] for i in range(N) if SOL[i] > 0.15],
          "rel": [T[i] + ST / 2 for i in range(N)]}
KICKS = sorted(t for t, k, _ in EVM if k == "kick")
SC = [("intro", T[0]), ("night", T[32] - T[0]), ("day", T[68] - T[32]), ("relay", T[N - 1] + 0.3 - T[68]),
      ("outro", TOTAL - (T[N - 1] + 0.3))]
START, acc_ = {}, 0.0
for n_, d_ in SC: START[n_] = acc_; acc_ += d_
DUR = dict(SC); NAMES = [n for n, _ in SC]

def qidx(Tm):
    """index of the quarter-hour being played at time Tm (-1 before the first)"""
    if Tm < T[0]: return -1
    return min(N - 1, int((Tm - T[0]) / ST))

def lane_val(ln, Tm):
    k = qidx(Tm)
    if k < 0: return VAL[ln][0]
    a = VAL[ln][k - 1] if k > 0 else VAL[ln][0]
    t0 = T[k] + (ST / 2 if ln == "rel" else 0)
    if Tm < t0:   # relay plays on the off-beat: still on the previous value
        return VAL[ln][k - 1] if k > 0 else VAL[ln][0]
    return lerp(a, VAL[ln][k], ease(min(1.0, (Tm - t0) / 0.14)))

def last_note(ln, Tm):
    ts = [t for t in NOTE_T[ln] if t <= Tm]
    return ts[-1] if ts else None

def hour_at(Tm):
    if Tm < T[0]: return 0.0
    return min(23.99, (Tm - T[0]) / ST * 0.25)

# ================= palette =================
INK = (34, 44, 78)
INK2 = (92, 104, 140)
CORAL = (232, 92, 70)
GOLD = (236, 168, 52)
CREAM = (252, 248, 238)
WHITE = (255, 255, 255)
LCOL = {"nuc": (112, 70, 196), "sol": (238, 150, 28), "rel": (226, 84, 62)}
# sky by clock hour: (hour, top colour, horizon colour)
SKYK = [(0.0, (22, 30, 70), (48, 58, 110)), (7.3, (26, 36, 80), (60, 66, 120)), (8.1, (120, 150, 210), (246, 184, 150)),
        (9.0, (178, 210, 242), (232, 244, 250)), (15.6, (178, 210, 242), (232, 244, 250)), (16.6, (130, 140, 206), (250, 170, 120)),
        (17.4, (52, 58, 120), (150, 100, 140)), (18.3, (22, 30, 70), (48, 58, 110)), (24.0, (22, 30, 70), (48, 58, 110))]
def sky_at(h):
    for (h0, a0, b0), (h1, a1, b1) in zip(SKYK, SKYK[1:]):
        if h <= h1:
            f = (h - h0) / (h1 - h0)
            return tuple(lerp(a0[j], a1[j], f) for j in range(3)), tuple(lerp(b0[j], b1[j], f) for j in range(3))
    return SKYK[-1][1], SKYK[-1][2]
def daylight(h):
    top, _ = sky_at(h); return (sum(top) / 3 - 40) / 150     # ~0 night, ~1 day

# ================= axis (broken, same px per GW both sides) =================
PX = 7.0
Y0 = 284.0                        # 0 GW (ground)
Y_LO_TOP = Y0 - 12 * PX           # 12 GW -> 200
Y_HI_BOT = Y_LO_TOP - 14          # 40 GW -> 186 (gap 14 px = the break)
def y_of(gw):
    if gw <= 12: return Y0 - gw * PX
    if gw < 40: return Y_LO_TOP - (gw - 12) / 28 * 14      # never used by the data (none between 12 and 40)
    return Y_HI_BOT - (gw - 40) * PX                         # 50 GW -> 116
AXX = 30
LX = {"nuc": 64, "sol": 104, "rel": 144}

_STARS = [(random.Random(s).uniform(0, AW), random.Random(s + 999).uniform(70, 270), random.Random(s + 7).random()) for s in range(160)]
def background(Tm):
    h = hour_at(Tm); top, hor = sky_at(h); dl = max(0.0, min(1.0, daylight(h)))
    a = np.zeros((AH, AW, 3), np.float32)
    for y in range(AH):
        f = max(0.0, min(1.0, (y - 60) / 230))
        a[y, :] = [lerp(top[j], hor[j], f) for j in range(3)]
    img = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(img)
    if dl < 0.6:
        for x, y, r in _STARS:
            q = (0.6 - dl) / 0.6 * (0.4 + 0.6 * r) * (0.75 + 0.25 * math.sin(Tm * 3 + r * 20))
            c = tuple(int(lerp(a[int(y), int(x), j], 240, q)) for j in range(3))
            d.point((int(x), int(y)), fill=c)
    g1 = tuple(int(lerp(c * 0.45, c, dl)) for c in (132, 190, 112)); g2 = tuple(int(lerp(c * 0.45, c, dl)) for c in (104, 160, 96))
    for x in range(AW):
        hh = Y0 + 2 + 2 * math.sin(x / 13.0) + 1.5 * math.sin(x / 5.3 + 1)
        d.line([x, hh, x, AH], fill=g1); d.line([x, hh + 5 + 2 * math.sin(x / 9.0), x, AH], fill=g2)
    return img, dl

def mix(c, bg, a): return tuple(int(c[j] * a + bg[j] * (1 - a)) for j in range(3))

def tower(d, x, y, Tm, puff):                  # nuclear: cooling tower + steam
    d.polygon([(x - 6, y + 6), (x + 6, y + 6), (x + 4, y - 1), (x + 5, y - 7), (x - 5, y - 7), (x - 4, y - 1)], fill=(214, 216, 226), outline=INK2)
    d.line([x - 4, y - 5, x + 4, y - 5], fill=LCOL["nuc"])
    for k in range(3):
        ph = (Tm * 0.9 + k / 3) % 1.0
        r = 2 + ph * 4 + puff * 2
        cy = y - 9 - ph * 14; cx = x + math.sin(ph * 5 + k) * 2
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=(244, 244, 250))

def sun(d, x, y, v, Tm):                       # solar: sun, size + rays follow the GW
    r = 3 + v * 0.9
    col = (252, 206, 64) if v > 0.3 else (150, 140, 120)
    if v > 0.3:
        n = 8
        for k in range(n):
            a = k / n * 2 * math.pi + Tm * 0.8
            r1, r2 = r + 2, r + 3 + v * 0.7
            d.line([x + math.cos(a) * r1, y + math.sin(a) * r1, x + math.cos(a) * r2, y + math.sin(a) * r2], fill=(250, 180, 40))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(214, 120, 20) if v > 0.3 else INK2)

def flame(d, x, y, v, Tm):                     # gas + hydro: flame + water drop
    f = 1 + 0.15 * math.sin(Tm * 17)
    hgt = (6 + v * 0.5) * f
    d.polygon([(x - 6, y + 4), (x - 2, y + 4), (x - 1, y - 1), (x - 4, y - hgt), (x - 7, y - 1)], fill=(250, 120, 50))
    d.polygon([(x - 5, y + 4), (x - 3, y + 4), (x - 3, y + 1), (x - 4, y - hgt * 0.5)], fill=(255, 214, 90))
    d.ellipse([x + 1, y - 1, x + 7, y + 5], fill=(80, 160, 230)); d.polygon([(x + 1, y + 1), (x + 7, y + 1), (x + 4, y - 5)], fill=(80, 160, 230))
    d.point((x + 3, y + 1), fill=WHITE)

def draw_scene(c, Tm):
    img, dl = background(Tm); c.art = img; c.a = ImageDraw.Draw(img); d = c.a; W = c.t
    bgc = tuple(int(v) for v in sky_at(hour_at(Tm))[1])
    axc = INK if dl > 0.5 else (200, 206, 232)
    labc = INK if dl > 0.5 else (226, 230, 246)
    # axis with its break
    d.line([AXX, Y0, AXX, Y_LO_TOP - 2], fill=axc); d.line([AXX, Y_HI_BOT + 2, AXX, y_of(50)], fill=axc)
    for k in range(2):
        yb = Y_LO_TOP - 4 - k * 5
        d.line([AXX - 4, yb + 2, AXX + 4, yb - 2], fill=axc)
    for gw in (0, 5, 10, 40, 45, 50):
        y = y_of(gw); d.line([AXX - 3, y, AXX + 2, y], fill=axc)
        text(W, AXX * 2 - 8, int(y * 2) - 10, f"{gw} GW" if gw else "0", fill=labc, align="r")
    for gw in range(1, 13):
        y = y_of(gw); d.point((AXX - 1, int(y)), fill=axc)
    for gw in range(41, 50):
        y = y_of(gw); d.point((AXX - 1, int(y)), fill=axc)
    k = qidx(Tm)
    for ln in LANES:
        x = LX[ln]; col = LCOL[ln]
        # lane guide
        for yy in range(int(y_of(50)), int(Y0), 4): d.point((x, yy), fill=mix(col, bgc, 0.35))
        v = lane_val(ln, Tm); yv = y_of(v)
        lt = last_note(ln, Tm); hot = lt is not None and 0 <= Tm - lt < 0.18
        fill = mix(col, bgc, 0.55 if not hot else 0.85)
        edge = col if not hot else WHITE
        if v > 12:   # nuclear column crosses the break
            d.rectangle([x - 7, Y_LO_TOP, x + 7, Y0], fill=fill)
            d.rectangle([x - 7, yv, x + 7, Y_HI_BOT], fill=fill)
            d.line([x - 7, Y_LO_TOP - 1, x + 7, Y_HI_BOT + 1], fill=bgc)
        elif v > 0.02:
            d.rectangle([x - 7, yv, x + 7, Y0], fill=fill)
        d.line([x - 7, yv, x + 7, yv], fill=edge)
        # max so far (gold tick)
        if k >= 0:
            mx = max(VAL[ln][:k + 1]); ym = y_of(mx)
            if ym < yv - 1: d.line([x - 8, ym, x + 8, ym], fill=GOLD)
        # icon
        yi = int(yv) - 10
        if ln == "nuc": tower(d, x, yi, Tm, 1.0 if hot else 0.0)
        elif ln == "sol": sun(d, x, yi - 2, v, Tm)
        else: flame(d, x, yi - 1, v, Tm)
        if hot:
            a = Tm - lt; rr = 6 + a * 60
            d.ellipse([x - rr, yi - rr, x + rr, yi + rr], outline=WHITE if a < 0.08 else GOLD)

def hud(c, Tm):
    W = c.t; k = qidx(Tm)
    W.rectangle([16, 18, 344, 122], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 121, 344, 122], fill=INK)
    text(W, 28, 22, "FRANCE · THU 26 NOV", fill=INK2); text(W, 334, 22, "DEMAND", fill=INK2, align="r")
    kk = max(0, k)
    age = Tm - T[kk] if k >= 0 else 9
    text(W, 28, 44, CLOCK[kk], size=40, fill=INK)
    pk = k == I_PEAK and age < 1.2
    text(W, 334, 44, f"{LOAD[kk]:.1f} GW", size=40, fill=CORAL if pk or (k >= 0 and LOAD[kk] >= 72.0) else INK, align="r")
    h = hour_at(Tm)
    text(W, 28, 92, "NIGHT" if h < 8.0 or h >= 17.5 else "SUNRISE" if h < 8.75 else "DAY" if h < 16.75 else "SUNSET", fill=INK2)
    # demand sparkline (small landmark, not the point of the picture)
    x0, x1, y0, y1 = 120, 334, 114, 92
    lo, hi = 50.0, 74.0
    pts = [(x0 + i * (x1 - x0) / (N - 1), y0 + (LOAD[i] - lo) / (hi - lo) * (y1 - y0)) for i in range(N)]
    W.line(pts, fill=(206, 208, 220), width=1)
    if k >= 0: W.line(pts[:k + 1], fill=INK2, width=2); W.ellipse([pts[k][0] - 2, pts[k][1] - 2, pts[k][0] + 2, pts[k][1] + 2], fill=CORAL)

def legend(c, Tm):
    W = c.t; k = qidx(Tm)
    W.rectangle([0, 600, 360, 640], fill=CREAM); W.rectangle([0, 600, 360, 601], fill=INK2)
    for ln in LANES:
        x = LX[ln] * 2
        text(W, x, 603, NAME[ln], fill=LCOL[ln], align="c")
        v = lane_val(ln, Tm)
        s = f"{v:.1f} GW" if k >= 0 else "--"
        if ln == "sol" and k >= 0 and hour_at(Tm) >= 17.25 and v > 0.05: s = f"{v:.1f} EST."   # evening solar = Energy-Charts estimate
        text(W, x, 620, s, fill=INK, align="c")
    text(W, 4, 612, "GW", fill=INK2)

BANNERS = [  # (quarter-hour index, big title or None, small lines) -- box over the empty upper part of the solar/relay lanes
    (8, None, ["NUCLEAR =", "A FLAT LINE", "44.3 TO 45.6 GW"]),
    (33, None, ["SUNRISE", "SOLAR WAKES UP"]),
    (51, None, ["SOLAR PEAK", "6.8 GW AT 12:45"]),
    (68, "SUNSET", ["WHO TAKES OVER?"]),
    (I_PEAK, "PEAK!", ["DEMAND 72.0 GW", "GAS+HYDRO 10.6 GW"]),
]
BX0, BX1, BY = 168, 346, 236
def banner(c, Tm):
    for i, big, lines in BANNERS:
        a = Tm - T[i]
        hold = 3.2 if big else 2.6
        if not (0.05 < a < hold): continue
        W = c.t
        hh = (40 if big else 0) + 20 * len(lines) + 8
        W.rectangle([BX0, BY, BX1, BY + hh], fill=CREAM); W.rectangle([BX0, BY, BX1, BY + 2], fill=CORAL)
        xc = (BX0 + BX1) / 2; y = BY + 4
        if big: text(W, xc, y, big, size=40, fill=INK, align="c"); y += 40
        for j, ln in enumerate(lines):
            if a > 0.15 + 0.2 * j or (not big and j == 0):
                text(W, xc, y, ln, fill=(CORAL if big or j > 0 else INK), align="c")
            y += 20

def frame_ctx(Tm):
    c = Ctx(np.zeros((AH, AW, 3), np.uint8)); draw_scene(c, Tm); legend(c, Tm); return c

def sc_intro(t):
    Tm = t; c = frame_ctx(Tm); W = c.t
    W.rectangle([16, 18, 344, 172], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 171, 344, 172], fill=INK)
    text(W, 180, 26, "WHO POWERS", size=40, fill=INK, align="c")
    if t > 0.35: text(W, 180, 64, "FRANCE AFTER SUNSET?", size=40, fill=CORAL, align="c")
    if t > 0.9: text(W, 180, 112, "EVERY BEEP = 15 MINUTES", fill=INK2, align="c")
    if t > 1.5:
        text(W, 28, 140, "NUCLEAR", fill=LCOL["nuc"]); text(W, 92, 140, "·", fill=INK2)
        text(W, 108, 140, "SOLAR", fill=LCOL["sol"]); text(W, 156, 140, "·", fill=INK2)
        text(W, 172, 140, "GAS + HYDRO DAMS", fill=LCOL["rel"])
    if t > 2.2:
        W.rectangle([70, 300, 290, 342], fill=CREAM); W.rectangle([70, 300, 290, 302], fill=GOLD)
        text(W, 180, 303, "ONE THURSDAY", fill=INK, align="c"); text(W, 180, 322, "26 NOV 2026 · 96 BEEPS", fill=INK2, align="c")
    return c

def sc_main(name):
    def f(t):
        Tm = START[name] + t; c = frame_ctx(Tm); hud(c, Tm); banner(c, Tm); return c
    return f

def sc_outro(t):
    Tm = START["outro"] + t
    c = frame_ctx(Tm); W = c.t
    W.rectangle([4, 18, 356, 290], fill=CREAM); W.rectangle([4, 18, 356, 20], fill=CORAL)
    text(W, 180, 26, "AFTER SUNSET, FRANCE RUNS ON", fill=INK2, align="c")
    rows = [("NUCLEAR", "45 GW", "FLAT ALL DAY", "nuc"), ("GAS+HYDRO", "10.6 GW", "AT THE 18:45 PEAK", "rel"),
            ("SOLAR", "0.2 GW", "EST. AT 18:45 (6.8 AT 12:45)", "sol")]
    for j, (a, b, s, ln) in enumerate(rows):
        if t > 0.2 + j * 0.45:
            y = 56 + j * 66
            text(W, 30, y + 4, a, fill=LCOL[ln]); text(W, 330, y - 4, b, size=40, fill=INK, align="r")
            text(W, 330, y + 34, s, fill=INK2, align="r")
    if t > 1.6: text(W, 180, 262, "WHO POWERS YOUR EVENINGS?", fill=GOLD, align="c")
    if t > 1.2:
        W.rectangle([16, 520, 344, 590], fill=CREAM)
        text(W, 180, 526, "DATA: ENERGY-CHARTS", fill=INK2, align="c")
        text(W, 180, 546, "(FRAUNHOFER ISE), ENTSO-E / RTE", fill=INK2, align="c")
        text(W, 180, 566, "15-MIN VALUES, LOCAL TIME", fill=INK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "night": sc_main("night"), "day": sc_main("day"), "relay": sc_main("relay"), "outro": sc_outro}

def compose_light(c):
    art = np.array(c.art)
    big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt)
    tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

def render_frame(idx, t):
    name = NAMES[idx]; Tm = START[name] + t
    random.seed(int(Tm * 1000))
    c = SCENEFN[name](t)
    fr = compose_light(c)
    ki = np.searchsorted(KICKS, Tm, side="right") - 1
    kp = math.exp(-(Tm - KICKS[ki]) / 0.08) if ki >= 0 else 0.0
    z = 1.0 + 0.008 * kp * FXK
    if z > 1.0005: fr = warp(fr, z, 0, 0, z)
    if abs(Tm - T[I_PEAK]) < 0.12 and Tm >= T[I_PEAK]:
        fr = np.minimum(255, fr.astype(np.int16) + int(70 * FXK * (1 - (Tm - T[I_PEAK]) / 0.12))).astype(np.uint8)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.8)) / 0.8)
        if f > 0: fr = (fr * (1 - f) + np.array(CREAM) * f).astype(np.uint8)
    if name == "intro":
        f = 1 - ease(t / 0.25)
        if f > 0: fr = (fr * (1 - f) + np.array(CREAM) * f).astype(np.uint8)
    return fr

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
        MUS.render(MOOD, out, 0, TOTAL); print(out, TOTAL); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            Tm = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= Tm)
            Image.fromarray(render_frame(idx, Tm - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{Tm:05.1f}.png")
    elif mode == "info":
        print(round(TOTAL, 2), {n: round(d, 2) for n, d in SC}, "peak", round(T[I_PEAK], 2),
              {i: (CLOCK[i], round(T[i], 2)) for i, *_ in BANNERS})
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n}'\n" for n in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), f"{out}/{sys.argv[3]}"], check=True)
    else:
        from multiprocessing import Pool
        with Pool(min(6, os.cpu_count() or 3)) as pool: print(pool.map(render_scene, [(i, out) for i in range(len(NAMES))]))
