"""BEEPMELODY — WHO POWERS FRANCE AFTER SUNSET? (france-power-day, retouche « visuels seuls » du 5 déc.)
Remarque de Guillaume sur la v2 (3 couloirs) : « C'est pas beau, et pas assez de mouvement, change complètement le visuel ».
Nouvelle scène « THE GRID » : trois centrales au sol (nucléaire / solaire / gaz + barrages) envoient de l'énergie en
particules lumineuses le long des lignes haute tension jusqu'à une ville dont les fenêtres s'allument avec la demande.
  - densité des particules = GW réels (même quantum pour les trois sources : 1 particule = 1,5 GW·s) ;
  - fenêtres allumées = demande (51,7 -> 72,0 GW) ;
  - le ciel, le soleil et la lune suivent l'horloge réelle (lever ~8:20, coucher ~17:00 à Paris) ;
  - chaque note = un paquet lumineux qui part de sa centrale + flash.
MÊMES données (france_power_day_mix.csv), MÊME musique (« Midi », music.wav de l'outbox), même timeline que
france_power_day_relay.py (importé pour T, EV, START/DUR/NAMES, NOTE_T…), mêmes textes à l'écran.

    python3 france_power_day_grid.py info out | at out <t> ... | render out | final out x.mp4
"""
import sys, os, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx, warp
import france_power_day_relay as RL

FXK = float(os.environ.get("PI_FX", "0.8"))

# ================= data + timeline (identical to the validated v2) =================
N, T, ST, I_PEAK = RL.N, RL.T, RL.ST, RL.I_PEAK
NUC, SOL, REL, LOAD, CLOCK = RL.NUC, RL.SOL, RL.REL, RL.LOAD, RL.CLOCK
VAL, LANES, NAME = RL.VAL, RL.LANES, RL.NAME
EV, TOTAL, BEAT, KICKS = RL.EV, RL.TOTAL, RL.BEAT, RL.KICKS
START, DUR, NAMES, SC = RL.START, RL.DUR, RL.NAMES, RL.SC
NOTE_T = RL.NOTE_T
qidx, lane_val, last_note, hour_at = RL.qidx, RL.lane_val, RL.last_note, RL.hour_at

# ================= palette =================
NIGHT = (14, 16, 40)
CREAM = (252, 246, 230)
INK = (24, 26, 56)
MUTE = (170, 176, 214)
GOLD = (255, 196, 70)
CORAL = (255, 110, 84)
LCOL = {"nuc": (176, 120, 255), "sol": (255, 190, 40), "rel": (255, 92, 70)}
LHOT = {"nuc": (236, 214, 255), "sol": (255, 244, 170), "rel": (255, 214, 170)}

SKYK = [(0.0, (10, 12, 38), (34, 30, 78)), (7.2, (12, 14, 44), (46, 36, 90)), (8.0, (70, 70, 150), (255, 150, 120)),
        (8.8, (110, 170, 236), (250, 214, 170)), (10.0, (96, 168, 240), (200, 232, 252)), (15.4, (96, 168, 240), (200, 232, 252)),
        (16.4, (110, 120, 210), (255, 170, 110)), (17.2, (50, 40, 110), (230, 100, 110)), (18.0, (14, 16, 48), (52, 38, 96)),
        (24.0, (10, 12, 38), (34, 30, 78))]
def sky_at(h):
    for (h0, a0, b0), (h1, a1, b1) in zip(SKYK, SKYK[1:]):
        if h <= h1:
            f = ease((h - h0) / (h1 - h0))
            return tuple(lerp(a0[j], a1[j], f) for j in range(3)), tuple(lerp(b0[j], b1[j], f) for j in range(3))
    return SKYK[-1][1], SKYK[-1][2]
def daylight(h):
    top, _ = sky_at(h); return max(0.0, min(1.0, (sum(top) / 3 - 30) / 130))

# ================= geometry (art 180x320) =================
HOR = 172                      # horizon = city base
GROUND_END = 298               # legend strip starts at 300
PLANT = {"nuc": (34, 284), "sol": (90, 288), "rel": (146, 284)}
def _sag(p, q, n=14, s=4.0):
    pts = []
    for i in range(n + 1):
        f = i / n; pts.append((lerp(p[0], q[0], f), lerp(p[1], q[1], f) + s * math.sin(math.pi * f)))
    return pts
WAYPTS = {"nuc": [(34, 258), (44, 226), (62, 198), (70, 175)],
          "sol": [(90, 266), (90, 228), (90, 200), (90, 175)],
          "rel": [(146, 260), (136, 226), (118, 198), (110, 175)]}
PYLONS = {ln: w[1:3] for ln, w in WAYPTS.items()}
PATH = {}
for ln, w in WAYPTS.items():
    pts = []
    for a, b in zip(w, w[1:]): pts += _sag(a, b, 12, 2.5 if a[1] - b[1] > 20 else 1.5)[(1 if pts else 0):]
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    cum = np.concatenate([[0], np.cumsum(seg)])
    PATH[ln] = (np.array(pts), cum)
def along(ln, f):
    pts, cum = PATH[ln]; s = f * cum[-1]
    i = min(len(cum) - 2, int(np.searchsorted(cum, s, side="right") - 1)); i = max(0, i)
    g = (s - cum[i]) / max(1e-6, cum[i + 1] - cum[i])
    return pts[i][0] + (pts[i + 1][0] - pts[i][0]) * g, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * g

# ================= particles: density = real GW (same quantum for all three) =================
Q = 1.5           # GW·s per particle
TRAVEL = 2.4      # s from plant to city
_DT = 1 / 120
_tg = np.arange(-TRAVEL - 1, TOTAL + 0.01, _DT)
SPAWN = {}
for ln in LANES:
    gw = np.array([lane_val(ln, max(0.0, t)) for t in _tg])
    E = np.cumsum(gw) * _DT
    ks = np.arange(1, int(E[-1] / Q) + 1) * Q
    SPAWN[ln] = _tg[np.searchsorted(E, ks)]

# ================= static decor =================
rng = random.Random(7)
BUILD = []        # (x0, x1, top)
x = 12
while x < 168:
    w = rng.choice([7, 8, 9, 10, 12]); h = rng.choice([14, 18, 22, 26, 30, 36, 42])
    if 70 <= x <= 104: h += 10
    BUILD.append((x, min(168, x + w - 1), HOR - h)); x += w + rng.choice([0, 1, 1, 2])
WIN = []
for bx0, bx1, top in BUILD:
    for yy in range(top + 3, HOR - 2, 3):
        for xx in range(bx0 + 2, bx1 - 1, 2): WIN.append((xx, yy))
rng.shuffle(WIN)
STARS = [(rng.uniform(0, AW), rng.uniform(58, HOR - 10), rng.random()) for _ in range(140)]
CLOUDS = [(rng.uniform(0, AW + 60), rng.uniform(66, 140), rng.uniform(2.0, 5.0), rng.choice([14, 18, 24])) for _ in range(6)]
FIELD_ROWS = [HOR + 3 + int(1.5 * k * k) for k in range(1, 11)]

def win_frac(load): return 0.12 + 0.88 * max(0.0, min(1.0, (load - 51.0) / (72.1 - 51.0)))

# ================= drawing helpers =================
def mix(a, b, f): return tuple(int(a[j] * (1 - f) + b[j] * f) for j in range(3))

def sky(Tm):
    h = hour_at(Tm); top, hor = sky_at(h); dl = daylight(h)
    yy = np.clip((np.arange(AH) - 40) / (HOR - 40), 0, 1) ** 1.3
    col = np.array(top)[None, :] * (1 - yy[:, None]) + np.array(hor)[None, :] * yy[:, None]
    a = np.repeat(col[:, None, :], AW, 1).astype(np.float32)
    return a, h, dl, top, hor

def draw_sun_moon(d, h, Tm, hor):
    # sun on an arc between sunrise 8:20 and sunset 17:00 (Paris, 26 Nov)
    sr, ss = 8.33, 17.0
    if sr - 0.4 < h < ss + 0.4:
        f = (h - sr) / (ss - sr)
        sx = lerp(10, 170, f); sy = HOR + 6 - 80 * math.sin(math.pi * max(0.0, min(1.0, f)))
        low = 1 - math.sin(math.pi * max(0.0, min(1.0, f)))
        core = mix((255, 214, 70), (255, 130, 60), low)
        for r, c in ((14, mix(hor, (255, 236, 160), 0.3)), (10, mix(hor, (255, 226, 120), 0.6))):
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=c)
        for kk in range(10):
            an = kk / 10 * 2 * math.pi + Tm * 0.6
            d.line([sx + math.cos(an) * 9, sy + math.sin(an) * 9, sx + math.cos(an) * 13, sy + math.sin(an) * 13], fill=(255, 200, 60))
        d.ellipse([sx - 7, sy - 7, sx + 7, sy + 7], fill=core, outline=(240, 150, 40))
    hm = (h + 12) % 24          # moon: opposite side of the clock
    if 7.0 < hm < 17.5 and not (sr < h < ss):
        f = (hm - 7.0) / 10.5
        mx = lerp(160, 20, f); my = HOR - 20 - 60 * math.sin(math.pi * f)
        d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=(236, 236, 250))
        d.ellipse([mx - 1, my - 5, mx + 7, my + 3], fill=mix(sky_at(h)[0], (40, 40, 80), 0.2))

def draw_clouds(d, Tm, dl, top, hor):
    for cx0, cy, sp, w in CLOUDS:
        cx = (cx0 + Tm * sp) % (AW + 60) - 30
        c = mix(mix(top, hor, 0.5), (255, 255, 255) if dl > 0.5 else (90, 80, 140), 0.55)
        for k, (ox, oy, r) in enumerate([(0, 0, w * 0.32), (w * 0.3, -2, w * 0.26), (-w * 0.3, 1, w * 0.22), (w * 0.55, 2, w * 0.18)]):
            d.ellipse([cx + ox - r, cy + oy - r * 0.6, cx + ox + r, cy + oy + r * 0.6], fill=c)

def draw_city(d, Tm, dl, load, k):
    body = mix((26, 24, 56), (120, 136, 176), dl)
    edge = mix((48, 44, 96), (150, 166, 200), dl)
    for bx0, bx1, top in BUILD:
        d.rectangle([bx0, top, bx1, HOR], fill=body); d.line([bx0, top, bx1, top], fill=edge)
    # Eiffel-like antenna tower (generic lattice tower) on the tallest block
    tx = 88
    d.polygon([(tx - 7, HOR), (tx - 1, HOR - 46), (tx + 1, HOR - 46), (tx + 7, HOR)], outline=body)
    d.line([tx - 4, HOR - 14, tx + 4, HOR - 14], fill=body); d.line([tx - 2, HOR - 30, tx + 2, HOR - 30], fill=body)
    d.line([tx, HOR - 52, tx, HOR - 46], fill=body)
    if int(Tm * 2) % 2 == 0: d.point((tx, HOR - 53), fill=(255, 80, 80))
    n = int(len(WIN) * win_frac(load))
    lit = mix((255, 214, 120), (250, 236, 190), dl)
    for i, (wx, wy) in enumerate(WIN[:n]):
        fl = 1.0 if (i * 7919 + int(Tm * 3)) % 97 else 0.6
        d.point((wx, wy), fill=mix(body, lit, (0.95 - 0.55 * dl) * fl))

def draw_ground(d, Tm, dl, h):
    g_top = mix((18, 30, 34), (122, 176, 104), dl)
    g_bot = mix((10, 16, 22), (78, 132, 76), dl)
    for y in range(HOR, AH):
        f = (y - HOR) / (AH - HOR); d.line([0, y, AW, y], fill=mix(g_top, g_bot, f))
    row = mix((26, 42, 44), (100, 154, 88), dl)
    for y in FIELD_ROWS:
        if y < GROUND_END: d.line([0, y, AW, y], fill=row)
    for k in range(-6, 8):    # perspective furrows converging to the city
        x0 = 90 + k * 6; x1 = 90 + k * 60
        d.line([x0, HOR + 2, x1, AH], fill=row)
    # railway + TGV (decor, crosses every 11 s)
    ry = 206
    d.line([0, ry + 3, AW, ry + 3], fill=mix((40, 40, 60), (90, 90, 96), dl))
    tp = (Tm % 11.0) / 11.0; tx = lerp(-60, AW + 20, tp)
    d.rectangle([tx, ry - 2, tx + 40, ry + 2], fill=mix((70, 70, 96), (236, 236, 244), dl))
    d.polygon([(tx + 40, ry - 2), (tx + 46, ry + 2), (tx + 40, ry + 2)], fill=mix((70, 70, 96), (236, 236, 244), dl))
    d.line([tx, ry, tx + 44, ry], fill=(80, 110, 220))
    for wx in range(int(tx) + 2, int(tx) + 40, 3): d.point((wx, ry - 1), fill=mix((40, 50, 80), (255, 226, 140), 1 - dl))

def draw_pylon(d, x, y, dl):
    c = mix((80, 84, 120), (90, 96, 110), dl)
    d.line([x - 3, y + 12, x, y - 2], fill=c); d.line([x + 3, y + 12, x, y - 2], fill=c)
    d.line([x - 4, y, x + 4, y], fill=c); d.line([x - 2, y + 5, x + 2, y + 5], fill=c)

def draw_wires(d, dl):
    for ln in LANES:
        pts = [tuple(p) for p in PATH[ln][0]]
        d.line(pts, fill=mix(mix((40, 40, 70), (70, 74, 90), dl), LCOL[ln], 0.35))
        for (px, py) in PYLONS[ln]: draw_pylon(d, px, py, dl)

def draw_nuclear(d, Tm, hot, dl):
    x, y = PLANT["nuc"]
    for ox in (-9, 5):
        cx = x + ox
        body = mix((150, 150, 176), (226, 226, 236), dl)
        d.polygon([(cx - 6, y + 8), (cx + 6, y + 8), (cx + 4, y - 2), (cx + 5, y - 12), (cx - 5, y - 12), (cx - 4, y - 2)], fill=body, outline=mix((60, 60, 96), (130, 130, 150), dl))
        d.line([cx - 4, y - 9, cx + 4, y - 9], fill=LCOL["nuc"])
        for k in range(5):     # steam plume
            ph = (Tm * 0.5 + k / 5 + ox * 0.03) % 1.0
            r = 2.5 + ph * 7 + hot * 2
            sy = y - 14 - ph * 34; sx = cx + ph * 9 + math.sin(ph * 6 + k) * 1.5
            d.ellipse([sx - r, sy - r * 0.75, sx + r, sy + r * 0.75], fill=mix(mix((90, 90, 130), (248, 248, 252), dl), (255, 255, 255), 0.3 * (1 - ph)))
    d.rectangle([x - 3, y + 2, x + 3, y + 8], fill=mix((60, 60, 90), (190, 190, 200), dl))

def draw_solar(d, Tm, v, hot, dl):
    x, y = PLANT["sol"]
    glow = max(0.0, min(1.0, v / 6.8))
    for r in range(3):
        for c in range(4):
            px = x - 18 + c * 10 + (r - 1) * 2; py = y - 6 + r * 5
            base = mix((24, 34, 70), (40, 70, 150), dl)
            col = mix(base, (255, 224, 120), 0.75 * glow if (c + r + int(Tm * 4)) % 5 == 0 else 0.35 * glow)
            d.polygon([(px, py), (px + 8, py), (px + 9, py + 3), (px + 1, py + 3)], fill=col, outline=mix((60, 70, 110), (200, 210, 230), dl))
    if hot: d.line([x - 20, y + 10, x + 20, y + 10], fill=LHOT["sol"])

def draw_gas_dam(d, Tm, v, hot, dl):
    x, y = PLANT["rel"]
    # dam + reservoir on the right, water falls harder when relay grows
    dx = x + 8
    d.polygon([(dx, y - 10), (dx + 14, y - 10), (dx + 14, y + 8), (dx - 4, y + 8)], fill=mix((70, 72, 96), (170, 170, 176), dl))
    d.rectangle([dx + 6, y - 14, dx + 20, y - 10], fill=mix((30, 60, 120), (70, 140, 220), dl))
    fall = 3 + int(v * 0.6)
    for k in range(fall):
        yy = y - 8 + ((Tm * 30 + k * 4) % 16)
        d.point((dx - 1 - k % 3, yy), fill=mix((90, 150, 230), (210, 236, 255), 0.5))
    # gas stack with a flame sized by the relay GW
    gx = x - 8
    d.rectangle([gx - 3, y - 18, gx + 2, y + 8], fill=mix((60, 60, 84), (160, 150, 150), dl))
    d.rectangle([gx - 3, y - 12, gx + 2, y - 11], fill=LCOL["rel"])
    hgt = (3 + v * 1.4) * (1 + 0.18 * math.sin(Tm * 19)) * (1.35 if hot else 1.0)
    d.polygon([(gx - 3, y - 18), (gx + 2, y - 18), (gx + 1, y - 18 - hgt * 0.6), (gx - 0.5, y - 18 - hgt), (gx - 2, y - 18 - hgt * 0.6)], fill=(255, 120, 40))
    d.polygon([(gx - 2, y - 18), (gx + 1, y - 18), (gx - 0.5, y - 18 - hgt * 0.55)], fill=(255, 232, 120))

def draw_particles(d, Tm):
    for ln in LANES:
        sp = SPAWN[ln]
        lo, hi = np.searchsorted(sp, Tm - TRAVEL), np.searchsorted(sp, Tm)
        col = LCOL[ln]; hotc = LHOT[ln]
        for s in sp[lo:hi]:
            f = (Tm - s) / TRAVEL
            px, py = along(ln, f)
            d.point((px, py), fill=hotc)
            qx, qy = along(ln, max(0.0, f - 0.025)); d.point((qx, qy), fill=col)
    # note packets: bigger bright comet launched on every note of that lane
    for ln in LANES:
        for tn in NOTE_T[ln]:
            a = Tm - tn
            if 0 <= a < TRAVEL * 0.8:
                f = a / (TRAVEL * 0.8)
                sz = 1.0 if ln == "nuc" else min(1.0, 0.35 + lane_val(ln, tn) / 6.0)
                px, py = along(ln, f)
                for k in range(5):
                    qx, qy = along(ln, max(0.0, f - k * 0.018))
                    r = (2.2 - k * 0.4) * sz
                    d.ellipse([qx - r, qy - r, qx + r, qy + r], fill=mix(LHOT[ln], LCOL[ln], k / 5))
            elif a > TRAVEL * 0.8 and a < TRAVEL * 0.8 + 0.3:      # arrival spark at the city
                px, py = along(ln, 1.0); r = (2 + (a - TRAVEL * 0.8) * 22) * (1.0 if ln == "nuc" else min(1.0, 0.35 + lane_val(ln, tn) / 6.0))
                d.ellipse([px - r, py - r * 0.5, px + r, py + r * 0.5], outline=LHOT[ln])

def draw_scene(c, Tm):
    a, h, dl, top, hor = sky(Tm)
    img = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(img)
    if dl < 0.6:
        for sx, sy, r in STARS:
            q = (0.6 - dl) / 0.6 * (0.3 + 0.7 * r) * (0.6 + 0.4 * math.sin(Tm * 2.5 + r * 30))
            d.point((sx, sy), fill=mix(tuple(int(v) for v in a[int(sy), int(sx)]), (255, 255, 255), q))
    draw_sun_moon(d, h, Tm, hor)
    draw_clouds(d, Tm, dl, top, hor)
    k = max(0, qidx(Tm))
    draw_city(d, Tm, dl, LOAD[k] if qidx(Tm) >= 0 else LOAD[0], k)
    draw_ground(d, Tm, dl, h)
    draw_wires(d, dl)
    hot = {}
    for ln in LANES:
        lt = last_note(ln, Tm); hot[ln] = lt is not None and 0 <= Tm - lt < 0.16
    draw_nuclear(d, Tm, hot["nuc"], dl)
    draw_solar(d, Tm, lane_val("sol", Tm), hot["sol"], dl)
    draw_gas_dam(d, Tm, lane_val("rel", Tm), hot["rel"], dl)
    draw_particles(d, Tm)
    for ln in LANES:        # flash ring on each note
        lt = last_note(ln, Tm)
        if lt is not None and 0 <= Tm - lt < 0.25:
            x, y = PLANT[ln]; e = Tm - lt; rr = (4 + e * 70) * (1.0 if ln == "nuc" else min(1.0, 0.35 + lane_val(ln, lt) / 6.0))
            d.ellipse([x - rr, y - 6 - rr * 0.5, x + rr, y - 6 + rr * 0.5], outline=LHOT[ln] if e < 0.08 else LCOL[ln])
    c.art = img; c.a = d; c.dl = dl

# ================= text layer =================
def glass(W, x0, y0, x1, y1, accent=None):
    W.rectangle([x0, y0, x1, y1], fill=(14, 16, 40, 214))
    if accent: W.rectangle([x0, y0, x1, y0 + 1], fill=accent + (255,))

def hud(c, Tm):
    W = c.t; k = qidx(Tm); kk = max(0, k)
    glass(W, 12, 14, 348, 112, GOLD)
    text(W, 24, 18, "FRANCE · THU 26 NOV", fill=MUTE); text(W, 336, 18, "DEMAND", fill=MUTE, align="r")
    text(W, 24, 38, CLOCK[kk], size=40, fill=CREAM)
    pk = k >= 0 and LOAD[kk] >= 72.0
    text(W, 336, 38, f"{LOAD[kk]:.1f} GW", size=40, fill=CORAL if pk else CREAM, align="r")
    h = hour_at(Tm)
    text(W, 24, 84, "NIGHT" if h < 8.0 or h >= 17.5 else "SUNRISE" if h < 8.75 else "DAY" if h < 16.75 else "SUNSET", fill=GOLD)
    x0, x1, y0, y1 = 118, 336, 104, 84
    lo, hi = 50.0, 74.0
    pts = [(x0 + i * (x1 - x0) / (N - 1), y0 + (LOAD[i] - lo) / (hi - lo) * (y1 - y0)) for i in range(N)]
    W.line(pts, fill=(70, 74, 120, 255), width=1)
    if k >= 0:
        W.line(pts[:k + 1], fill=CREAM + (255,), width=2)
        W.ellipse([pts[k][0] - 2, pts[k][1] - 2, pts[k][0] + 2, pts[k][1] + 2], fill=CORAL + (255,))

def legend(c, Tm):
    W = c.t; k = qidx(Tm)
    glass(W, 0, 598, 360, 640)
    for ln in LANES:
        x = PLANT[ln][0] * 2
        lt = last_note(ln, Tm); hot = lt is not None and 0 <= Tm - lt < 0.16
        text(W, x, 600, NAME[ln], fill=LHOT[ln] if hot else LCOL[ln], align="c")
        v = lane_val(ln, Tm)
        s = f"{v:.1f} GW" if k >= 0 else "--"
        if ln == "sol" and k >= 0 and hour_at(Tm) >= 17.25 and v > 0.05: s = f"{v:.1f} EST."   # evening solar = Energy-Charts estimate
        text(W, x, 618, s, fill=CREAM, align="c")

BANNERS = RL.BANNERS
BY = 124
def banner(c, Tm):
    for i, big, lines in BANNERS:
        a = Tm - T[i]
        hold = 3.2 if big else 2.6
        if not (0.05 < a < hold): continue
        W = c.t
        hh = (40 if big else 0) + 20 * len(lines) + 10
        pop = ease(a / 0.12)
        x0, x1 = 180 - 120 * pop, 180 + 120 * pop
        glass(W, x0, BY, x1, BY + hh, CORAL if big else GOLD)
        if pop < 0.99: continue
        y = BY + 5
        if big: text(W, 180, y, big, size=40, fill=CREAM, align="c"); y += 40
        for j, ln in enumerate(lines):
            if a > 0.15 + 0.2 * j or (not big and j == 0):
                text(W, 180, y, ln, fill=(GOLD if (big or j > 0) else CREAM), align="c")
            y += 20

def frame_ctx(Tm):
    c = Ctx(np.zeros((AH, AW, 3), np.uint8)); draw_scene(c, Tm); legend(c, Tm); return c

def sc_intro(t):
    Tm = t; c = frame_ctx(Tm); W = c.t
    glass(W, 12, 14, 348, 170, GOLD)
    text(W, 180, 22, "WHO POWERS", size=40, fill=CREAM, align="c")
    if t > 0.35: text(W, 180, 60, "FRANCE AFTER SUNSET?", size=40, fill=GOLD, align="c")
    if t > 0.9: text(W, 180, 108, "EVERY BEEP = 15 MINUTES", fill=MUTE, align="c")
    if t > 1.5:
        text(W, 26, 138, "NUCLEAR", fill=LCOL["nuc"]); text(W, 92, 138, "·", fill=MUTE)
        text(W, 106, 138, "SOLAR", fill=LCOL["sol"]); text(W, 154, 138, "·", fill=MUTE)
        text(W, 168, 138, "GAS + HYDRO DAMS", fill=LCOL["rel"])
    if t > 2.2:
        glass(W, 70, 184, 290, 226, CORAL)
        text(W, 180, 187, "ONE THURSDAY", fill=CREAM, align="c"); text(W, 180, 205, "26 NOV 2026 · 96 BEEPS", fill=MUTE, align="c")
    return c

def sc_main(name):
    def f(t):
        Tm = START[name] + t; c = frame_ctx(Tm); hud(c, Tm); banner(c, Tm); return c
    return f

def sc_outro(t):
    Tm = START["outro"] + t
    c = frame_ctx(Tm); W = c.t
    glass(W, 8, 14, 352, 290, CORAL)
    text(W, 180, 22, "AFTER SUNSET, FRANCE RUNS ON", fill=MUTE, align="c")
    rows = [("NUCLEAR", "45 GW", "FLAT ALL DAY", "nuc"), ("GAS+HYDRO", "10.6 GW", "AT THE 18:45 PEAK", "rel"),
            ("SOLAR", "0.2 GW", "EST. AT 18:45 (6.8 AT 12:45)", "sol")]
    for j, (a, b, s, ln) in enumerate(rows):
        if t > 0.2 + j * 0.45:
            y = 52 + j * 66
            text(W, 30, y + 4, a, fill=LCOL[ln]); text(W, 330, y - 4, b, size=40, fill=CREAM, align="r")
            text(W, 330, y + 34, s, fill=MUTE, align="r")
    if t > 1.6: text(W, 180, 258, "WHO POWERS YOUR EVENINGS?", fill=GOLD, align="c")
    if t > 1.2:
        glass(W, 16, 520, 344, 590)
        text(W, 180, 524, "DATA: ENERGY-CHARTS", fill=MUTE, align="c")
        text(W, 180, 544, "(FRAUNHOFER ISE), ENTSO-E / RTE", fill=MUTE, align="c")
        text(W, 180, 564, "15-MIN VALUES, LOCAL TIME", fill=MUTE, align="c")
    return c

SCENEFN = {"intro": sc_intro, "night": sc_main("night"), "day": sc_main("day"), "relay": sc_main("relay"), "outro": sc_outro}

# ================= compositing: bloom + camera =================
def art_big(c):
    art = np.array(c.art).astype(np.float32)
    lum = art.mean(2)
    m = np.clip((lum - 150) / 90, 0, 1)[..., None]
    glow = gaussian_filter(art * m, sigma=(2.2, 2.2, 0))
    gk = 0.55 + 0.75 * (1 - c.dl)
    gi = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8)).resize((OW, OH), Image.BILINEAR)
    big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    return np.minimum(255, big + np.asarray(gi, np.float32) * gk).astype(np.uint8)

def over_text(fr, c):
    tx = np.array(c.txt)
    tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (fr * (1 - al) + tb[..., :3] * al).astype(np.uint8)

def render_frame(idx, t):
    name = NAMES[idx]; Tm = START[name] + t
    random.seed(int(Tm * 1000))
    c = SCENEFN[name](t)
    fr = art_big(c)
    ki = np.searchsorted(KICKS, Tm, side="right") - 1
    kp = math.exp(-(Tm - KICKS[ki]) / 0.08) if ki >= 0 else 0.0
    # camera moves the SCENE only (HUD, banners and legend stay put): slow drift + kick bounce + push-in on the peak
    pk = ease((Tm - (T[I_PEAK] - 6)) / 6) * (1 - ease((Tm - (T[I_PEAK] + 3)) / 3)) if Tm > T[I_PEAK] - 6 else 0.0
    z = 1.035 + 0.012 * math.sin(Tm * 0.21) + 0.010 * kp * FXK + 0.06 * pk
    dx = 18 * math.sin(Tm * 0.13) + 60 * pk; dy = 160 * pk
    fr = warp(fr, z, dx, dy, z)
    if 0 <= Tm - T[I_PEAK] < 0.15:
        sh = int(10 * (1 - (Tm - T[I_PEAK]) / 0.15))
        fr = np.roll(fr, sh if int(Tm * 90) % 2 else -sh, axis=1)
    fr = over_text(fr, c)
    if 0 <= Tm - T[I_PEAK] < 0.15:
        fr = np.minimum(255, fr.astype(np.int16) + int(80 * FXK * (1 - (Tm - T[I_PEAK]) / 0.15))).astype(np.uint8)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.8)) / 0.8)
        if f > 0: fr = (fr * (1 - f) + np.array(NIGHT) * f).astype(np.uint8)
    if name == "intro":
        f = 1 - ease(t / 0.25)
        if f > 0: fr = (fr * (1 - f) + np.array(NIGHT) * f).astype(np.uint8)
    return fr

def render_scene(args):
    idx, out = args; name = NAMES[idx]; dur = DUR[name]
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    f0 = int(round(START[name] * FPS)); nf = int(round((START[name] + dur) * FPS)) - f0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(nf): p.stdin.write(render_frame(idx, max(0.0, (f0 + f) / FPS - START[name])).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, fin); return fin

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            Tm = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= Tm)
            Image.fromarray(render_frame(idx, Tm - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{Tm:05.1f}.png")
    elif mode == "info":
        print(round(TOTAL, 2), {n: round(d, 2) for n, d in SC}, "peak", round(T[I_PEAK], 2),
              {ln: len(SPAWN[ln]) for ln in LANES}, "windows", len(WIN))
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n}'\n" for n in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), f"{out}/{sys.argv[3]}"], check=True)
    else:
        from multiprocessing import Pool
        with Pool(min(6, os.cpu_count() or 3)) as pool: print(pool.map(render_scene, [(i, out) for i in range(len(NAMES))]))
