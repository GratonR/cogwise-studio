"""BEEPMELODY — france-power-day, variante « carte » (co-pilote étape 3, demandée par Guillaume le 2 déc.) :
France seen from the sky at night; the load of each quarter hour = how much the country glows (light pollution).
Same data, same score (events.json), same HUD / meter / day curve / banners as france_power_day.py: only the scene changes.
Map: Natural Earth 50m outlines (world-atlas) + GeoNames cities > 15 000 inhabitants, built by france_power_day/build_map_geo.py.

    python3 france_power_day_map.py info out | at out <T> ... | render out | final out x.mp4
"""
import sys, os, math, json, random
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import france_power_day as B
from france_power_day import VAL, VMIN, VMAX, NOTES, note_at, hour_f, mixc, AW, AH

G = json.load(open(os.path.join(HERE, "france_power_day", "map_geo.json")))
FR = np.array(G["fr"], np.uint8).astype(bool); NB = np.array(G["nb"], np.uint8).astype(bool)
def edge(m):
    e = np.zeros_like(m); e[1:, :] |= m[1:, :] & ~m[:-1, :]; e[:-1, :] |= m[:-1, :] & ~m[1:, :]
    e[:, 1:] |= m[:, 1:] & ~m[:, :-1]; e[:, :-1] |= m[:, :-1] & ~m[:, 1:]; return e
FR_E, NB_E = edge(FR), edge(NB) & ~edge(FR)
YY, XX = np.mgrid[0:AH, 0:AW].astype(np.float32)

# light sources: cities (sqrt(pop) weight) + rural speckle; each gets a rank, lit in rank order as the load rises
CITIES = [(x, y, p) for x, y, p, n in G["cities"]]
SPECK = [(x + .5, y + .5) for x, y in G["speck"]]
rng = random.Random(26)
SRC = []                                     # (x, y, weight, sigma, rank-key)
for x, y, p in CITIES: SRC.append((x, y, math.sqrt(p) / 1000, .55 + (p / 2e6) ** .35 * 2.2, -p + rng.random()))
for x, y in SPECK: SRC.append((x, y, .055 + rng.random() * .05, .5, 1e9 + rng.random()))
SRC.sort(key=lambda s: s[4]); NS = len(SRC)
N_CITY = len(CITIES)
def frac(v): return (v - VMIN) / (VMAX - VMIN)
def lit_n(v):                                 # biggest cities always on; towns and countryside light up with the load
    f = frac(v); return int(80 + (NS - 80) * (0.10 + 0.90 * f) ** 1.15)

_cache = {}
def field(n, gain):
    key = (n, round(gain, 3))
    if key in _cache: return _cache[key]
    L = np.zeros((AH, AW), np.float32)
    for x, y, w, s, _ in SRC[:n]:
        r = int(s * 3) + 1; x0, x1 = max(0, int(x) - r), min(AW, int(x) + r + 1); y0, y1 = max(0, int(y) - r), min(AH, int(y) + r + 1)
        L[y0:y1, x0:x1] += w * np.exp(-((XX[y0:y1, x0:x1] - x) ** 2 + (YY[y0:y1, x0:x1] - y) ** 2) / (2 * s * s))
    L *= gain
    if len(_cache) > 400: _cache.clear()
    _cache[key] = L; return L

GLOW = [(0.00, None), (0.05, (64, 40, 30)), (0.12, (120, 64, 26)), (0.24, (190, 104, 30)), (0.42, (240, 160, 48)),
        (0.70, (255, 210, 110)), (1.10, (255, 240, 196)), (1.80, (255, 255, 255))]
OCEAN_N, OCEAN_D = (6, 10, 28), (22, 40, 78)
LAND_N, LAND_D = (22, 26, 46), (46, 56, 86)
NBL_N, NBL_D = (14, 17, 32), (32, 40, 66)
def daylight(h):                               # Paris 26/11: sunrise ~8:20, sunset ~17:00, soft twilight
    if 8.3 <= h <= 17.0: return min(1, (h - 7.6) / 1.2, (17.7 - h) / 1.2)
    if 7.6 < h < 8.3: return (h - 7.6) / 1.2
    if 17.0 < h < 17.7: return (17.7 - h) / 1.2
    return 0.0

def draw_scene(img, T):
    k, i, age = note_at(T)
    h = hour_f(i) if k >= 0 else 0.0
    v = VAL[i] if k >= 0 else VAL[0]
    dl = max(0.0, daylight(h)) * .8
    a = np.zeros((AH, AW, 3), np.uint8)
    a[:] = mixc(OCEAN_N, OCEAN_D, dl)
    a[NB] = mixc(NBL_N, NBL_D, dl); a[FR] = mixc(LAND_N, LAND_D, dl)
    a[NB_E] = mixc((30, 36, 62), (60, 72, 108), dl); a[FR_E] = mixc((70, 80, 124), (110, 124, 170), dl)
    n = lit_n(v); gain = 0.55 + 0.75 * frac(v)
    L = field(n, gain)
    for th, col in GLOW[1:]:
        a[(L >= th) & (FR | (L >= .24))] = col
    # quarter hour just played: the towns that came on flash white
    if k > 0 and age < .35:
        n0 = lit_n(VAL[NOTES[k - 1][1]])
        for x, y, w, s, _ in SRC[n0:n]: a[int(y), int(x)] = (255, 255, 255)
    # a small moon / sun in the corner tells day or night
    cx, cy = 12, 248
    dd = (XX - cx) ** 2 + (YY - cy) ** 2
    if dl > .3:
        a[dd <= 20] = (255, 214, 110); a[dd <= 6] = (255, 244, 190)
    else:
        a[(dd <= 20) & ((XX - cx - 2.5) ** 2 + (YY - cy + 1.5) ** 2 > 14)] = (226, 226, 210)
    return Image.fromarray(a)

B.draw_scene = draw_scene                      # same timing, HUD, curve, banners and render pipeline as the city version

# Banners moved below the map (Guillaume, 2 Dec: they must not hide France). Mainland France ends at art y 212 (text y 424);
# below that only Corsica (text x >= 332). Free band: text y 430-512, x < 320, above the day curve (y 514).
B.BY = 436
def sc_intro(t):                               # title kept above the map (ends at text y 122 < France top 130), tagline in the free band
    T = t; c = B.frame(T); W = c.t; B.hud(c, T)
    if T < 4.0:
        W.rectangle([16, 46, 344, 122], fill=B.HUDBG); W.rectangle([16, 46, 344, 48], fill=B.PEAKC)
        B.text(W, 180, 52, "FRANCE HITS 72 GW", size=40, fill=B.HUDINK, align="c")
        B.text(W, 180, 84, "AT 6:45 PM", size=40, fill=B.PEAKC, align="c")
        if T > 1.0:
            W.rectangle([16, B.BY, 326, B.BY + 24], fill=B.HUDBG); W.rectangle([16, B.BY, 326, B.BY + 2], fill=B.VOLT2)
            B.text(W, 171, B.BY + 5, "ONE DAY OF POWER, 15 MIN BY 15 MIN", fill=B.HUDINK2, align="c")
    else:
        B.meter(c, T); B.banner(c, T)
    return c
B.SCENEFN["intro"] = sc_intro

def sc_outro(t):                               # recap split above / below the map so France stays visible while it fades
    T = B.START["outro"] + t; c = B.frame(T); W = c.t; B.hud(c, T)
    W.rectangle([16, 46, 344, 122], fill=B.HUDBG); W.rectangle([16, 46, 344, 48], fill=B.VOLT2)
    if t > .2:
        B.text(W, 28, 52, f"LOW  {B.gw(VMIN)}", size=40, fill=B.LOWC)
        B.text(W, 334, 62, f"AT {B.ampm(B.I_MIN)}", fill=B.LOWC, align="r")
    if t > .8:
        B.text(W, 28, 84, f"PEAK {B.gw(VMAX)}", size=40, fill=B.PEAKC)
        B.text(W, 334, 94, f"AT {B.ampm(B.I_MAX)}", fill=B.PEAKC, align="r")
    if t > 1.4:
        W.rectangle([16, B.BY - 6, 326, 510], fill=B.HUDBG); W.rectangle([16, B.BY - 6, 326, B.BY - 4], fill=B.VOLT2)
        B.text(W, 171, B.BY - 2, f"+{(VMAX / VMIN - 1) * 100:.0f}% IN 15 HOURS", size=40, fill=B.HUDINK, align="c")
    if t > 2.0:
        B.text(W, 171, 474, "DATA: ENERGY-CHARTS · ENTSO-E / RTE", fill=B.HUDINK2, align="c")
        B.text(W, 171, 490, "15-MIN LOAD · LOCAL TIME (CET)", fill=B.HUDINK2, align="c")
    return c
B.SCENEFN["outro"] = sc_outro
render_frame, render_scene, NAMES, START = B.render_frame, B.render_scene, B.NAMES, B.START

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(j for j, nm in enumerate(NAMES) if START[nm] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print("sources", NS, "cities", N_CITY, "lit min/max", lit_n(VMIN), lit_n(VMAX))
    else:
        sys.argv = [sys.argv[0]] + sys.argv[1:]
        if mode == "render":
            from multiprocessing import Pool
            only = sys.argv[3:]; idxs = [j for j, nm in enumerate(NAMES) if not only or nm in only]
            with Pool(min(6, os.cpu_count() or 3)) as pool: print(pool.map(render_scene, [(j, out) for j in idxs]))
        else:
            import runpy; runpy.run_path(os.path.join(HERE, "france_power_day.py"), run_name="__main__")
