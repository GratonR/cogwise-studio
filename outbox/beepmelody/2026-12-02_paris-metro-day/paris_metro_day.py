"""BEEPMELODY — Paris metro, one weekday  (paris-metro-day)  · co-pilote, « partir de la musique »
Music: Guillaume's « Midi · la suite (version courte, 2 drops) » (music_first/midi-suite-courte.json, A minor, 132 BPM),
rendered with the Atelier synth by tools/render_score.js; its melody is re-voiced by the data (decision 2 = « motif »):
1 note = 1 metro station's entries during that hour (139 notes, top-N stations of each hour, rank kept in the contour
of Midi's motif). Section -> hours: wake 5-7h · rise 7h · drop 8h · breath 9-15h · rise2 16h · drop 2 17-18h · end 19h-1h.

Scene: a Paris street above (sky follows the clock, skyline), the metro hall below: the station's blue enamel
nameplate + its entries that hour, and a crowd on the platform (1 commuter = 250 entries). Bottom: the whole
network, entries per hour, filling hour by hour -> the evening bar beats the morning one.
Data: paris_metro_day_station_hour.csv (IDFM open data, T1 2026 working days, est. = daily avg x hourly profile).

    python3 paris_metro_day.py info out | at out <T> ... | render out | final out x.mp4
    (music: out/music.wav = render_score output, see METHOD « Partir de la musique »)
"""
import sys, os, math, random, subprocess, csv, json, collections
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx

FXK = float(os.environ.get("PI_FX", "0.5"))
OUTD = os.environ.get("PMD_OUT", os.path.join(HERE, "out_paris_metro_day"))

# ================= data =================
DATA = json.load(open(os.path.join(HERE, "paris_metro_day_data_motif.json")))
EVJ = json.load(open(os.path.join(OUTD, "events.json")))
NOTES = sorted([e for e in EVJ["events"] if "i" in e], key=lambda e: e["t"])
assert len(NOTES) == 139
RAW, LAB = DATA["raw"], DATA["labels"]
NICE = {"BOB.P.PICASSO": "BOBIGNY-PICASSO", "CH.D.VINCENNES": "CHATEAU DE VINCENNES", "CHATILLON-MON.": "CHATILLON-MONTROUGE",
        "ESPLANADE DEF.": "ESPLANADE DE LA DEFENSE", "F.D.ROOSEVELT": "FRANKLIN D. ROOSEVELT", "GARE D'AUSTER.": "GARE D'AUSTERLITZ",
        "LA MOTTE-PICQ.": "LA MOTTE-PICQUET", "M. MONTROUGE": "MAIRIE DE MONTROUGE", "MAIRIE D.MONT": "MAIRIE DE MONTREUIL",
        "MAIRIE ST-OUEN": "MAIRIE DE SAINT-OUEN", "PONT D.NEUILLY": "PONT DE NEUILLY", "PTE D'ORLEANS": "PORTE D'ORLEANS",
        "PTE D. VINCENN": "PORTE DE VINCENNES", "PTE DE CLICHY": "PORTE DE CLICHY", "ST-DENIS-UNIV.": "SAINT-DENIS UNIVERSITE",
        "ST-MANDE TOUR.": "SAINT-MANDE", "VILLEJ.L.ARAG.": "VILLEJUIF-LOUIS ARAGON", "CLICHY ST-OUEN": "CLICHY-SAINT-OUEN",
        "BIBLIOTHEQUE": "BIBLIOTHEQUE F. MITTERRAND", "MONTPARNASSE": "MONTPARNASSE-BIENVENUE", "LA COURNEUVE": "LA COURNEUVE",
        "CHATELET": "CHATELET", "REUILLY-DID.": "REUILLY-DIDEROT", "MARCEL SEMBAT": "MARCEL SEMBAT", "LES HALLES": "CHATELET-LES HALLES"}
def split(lab):
    st, h = lab.rsplit(" ", 1); a = int(h.split("H")[0]); return NICE.get(st, st), a
ST = [split(l) for l in LAB]
# rank of each station inside its hour (1 = busiest of that hour)
RANK, NH = {}, collections.Counter(h for _, h in ST)
for h in set(h for _, h in ST):
    idx = sorted([i for i in range(139) if ST[i][1] == h], key=lambda i: -RAW[i])
    for r, i in enumerate(idx): RANK[i] = r + 1
# network total per hour (sum of all 318 stations)
NET = collections.Counter()
for r in csv.DictReader(open(os.path.join(HERE, "paris_metro_day_station_hour.csv"))):
    if r["hour"] != "ND": NET[int(r["hour"].split("H")[0])] += float(r["entries"])
NET = {h: int(round(v)) for h, v in NET.items()}
HOURS = list(range(5, 24)) + [0]                      # the bars shown, 5 AM -> 1 AM
NETMAX = max(NET[h] for h in HOURS)

SECS = EVJ["secs"]
NAMES = ["wake", "rise", "drop", "breath", "rise2", "drop2", "end"]
LAST_NOTE = NOTES[-1]["t"]
T_OUTRO = 71.0                                        # right after the last note (70.96 s): longer outro (Guillaume, 2 déc.)
TOTAL = 75.0
CUTS = [0.0] + [s["t0"] for s in SECS[1:]] + [TOTAL]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}
BEAT = 60 / EVJ["bpm"]

def note_at(T):
    """index in NOTES of the last note played at T (or -1)"""
    k = -1
    for j, e in enumerate(NOTES):
        if e["t"] <= T + 1e-6: k = j
        else: break
    return k
def first_note_of_hour(h):
    return min(e["t"] for e in NOTES if ST[e["i"]][1] == h)
def hour_at(T):
    k = note_at(T)
    return ST[NOTES[max(k, 0)]["i"]][1]
def hfmt(h):
    a = h % 24; b = (h + 1) % 24
    f = lambda x: f"{(x % 12) or 12} {'AM' if x < 12 else 'PM'}"
    return f"{f(a)} - {f(b)}"
def num(v): return f"{int(round(v)):,}"

# ================= palette (light, Paris) =================
INK, INK2 = (36, 40, 62), (110, 114, 136)
CREAM, WHITE = (252, 248, 238), (255, 255, 255)
ENAMEL, ENAMEL2 = (22, 58, 140), (14, 38, 96)
METRO_G, METRO_G2 = (46, 110, 84), (30, 78, 58)
TILE, TILE2 = (236, 232, 222), (214, 208, 196)
AMBER, AMBER2 = (240, 170, 40), (196, 120, 20)
RED = (214, 64, 60)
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
random.seed(7)
SKYLINE = []
x = 0
while x < AW:
    w = random.randint(8, 16); h = random.randint(10, 22); SKYLINE.append((x, w, h)); x += w
WIN = [(random.random() < .45) for _ in range(400)]
PEOPLE_COL = [(214, 64, 60), (40, 90, 170), (60, 60, 70), (232, 170, 40), (90, 140, 80), (150, 90, 160), (200, 120, 90), (70, 150, 170)]
random.seed(11)
PSEED = [(random.randrange(8), random.randrange(8), random.random()) for _ in range(200)]

def hour_float(T):
    """smooth clock for the sky: hour of the current note + progress to the next note of another hour"""
    k = note_at(T)
    if k < 0: return 5.0
    h = ST[NOTES[k]["i"]][1]; h = h + 24 if h < 5 else h
    nxt = next((NOTES[j] for j in range(k + 1, len(NOTES)) if ST[NOTES[j]["i"]][1] != ST[NOTES[k]["i"]][1]), None)
    t0 = first_note_of_hour(ST[NOTES[k]["i"]][1])
    if nxt is None: return h + min(1, (T - t0) / 3)
    return h + max(0, min(1, (T - t0) / max(.1, nxt["t"] - t0)))

def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    hf = hour_float(T)
    top, bot = sky_cols(hf)
    for y in range(SKY_Y0, SKY_Y1):
        d.line([0, y, AW, y], fill=mixc(top, bot, (y - SKY_Y0) / (SKY_Y1 - SKY_Y0)))
    # sun / moon on an arc
    day = 6.5 <= (hf % 24) <= 19.5
    if day:
        p = ((hf % 24) - 6.5) / 13; sx = 12 + p * (AW - 24); sy = SKY_Y1 - 22 - math.sin(p * math.pi) * 48
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 214, 90)); d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 240, 170))
    else:
        hh = (hf - 19.5) % 24; p = hh / 11; sx = 12 + p * (AW - 24); sy = SKY_Y1 - 26 - math.sin(min(1, p) * math.pi) * 40
        d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(236, 236, 220)); d.ellipse([sx - 2, sy - 6, sx + 7, sy + 3], fill=top)
        random.seed(3)
        for _ in range(26):
            x, y = random.randrange(AW), random.randrange(SKY_Y0 + 2, SKY_Y1 - 30)
            d.point([x, y], fill=(230, 230, 250))
    night = 0 if day else 1
    bcol = mixc((92, 100, 130), (30, 34, 60), night if not (6 <= hf % 24 <= 7.5) else .4)
    # Eiffel tower
    ex, ey = 140, SKY_Y1
    for j in range(46):
        w = max(1, int(14 * (1 - j / 46) ** 2.2))
        d.line([ex - w, ey - j, ex + w, ey - j], fill=bcol)
    d.rectangle([ex - 9, ey - 12, ex + 9, ey - 11], fill=bcol); d.rectangle([ex - 5, ey - 26, ex + 5, ey - 25], fill=bcol)
    d.rectangle([ex - 5, ey - 6, ex + 5, ey], fill=mixc(bot, top, .3))
    if not day: d.point([ex, ey - 47], fill=(255, 220, 120))
    k_ = 0
    for (x, w, h) in SKYLINE:
        if 126 <= x <= 154: continue
        d.rectangle([x, SKY_Y1 - h, x + w - 2, SKY_Y1], fill=bcol)
        d.polygon([(x, SKY_Y1 - h), (x + w - 2, SKY_Y1 - h), (x + w - 4, SKY_Y1 - h - 3), (x + 2, SKY_Y1 - h - 3)], fill=mixc(bcol, (40, 50, 80), .4))
        for wy in range(SKY_Y1 - h + 3, SKY_Y1 - 2, 4):
            for wx in range(x + 2, x + w - 3, 3):
                k_ += 1
                if WIN[k_ % 400]: d.point([wx, wy], fill=(255, 220, 130) if night else mixc(bcol, WHITE, .25))
    # street + metro entrance (Guimard)
    d.rectangle([0, STREET_Y, AW, HALL_Y0], fill=(150, 146, 140)); d.rectangle([0, STREET_Y, AW, STREET_Y + 1], fill=(120, 116, 112))
    gx = 30
    d.rectangle([gx, STREET_Y - 16, gx + 1, STREET_Y], fill=METRO_G); d.rectangle([gx + 30, STREET_Y - 16, gx + 31, STREET_Y], fill=METRO_G)
    d.arc([gx - 2, STREET_Y - 24, gx + 33, STREET_Y - 6], 180, 360, fill=METRO_G, width=2)
    d.rectangle([gx + 4, STREET_Y - 20, gx + 27, STREET_Y - 15], fill=(244, 222, 140))
    d.ellipse([gx - 2, STREET_Y - 20, gx + 3, STREET_Y - 15], fill=(240, 140, 60)); d.ellipse([gx + 28, STREET_Y - 20, gx + 33, STREET_Y - 15], fill=(240, 140, 60))
    for s in range(6): d.rectangle([gx + 4 + s, STREET_Y + 2 + s * 2, gx + 27 - s, STREET_Y + 3 + s * 2], fill=(110, 106, 102))
    # hall: white tiles
    d.rectangle([0, HALL_Y0, AW, HALL_Y1], fill=TILE)
    for y in range(HALL_Y0, PLAT_Y, 4):
        off = 3 if (y // 4) % 2 else 0
        d.line([0, y, AW, y], fill=TILE2)
        for x in range(off, AW, 6): d.point([x, y + 1], fill=TILE2); d.point([x, y + 2], fill=TILE2)
    d.rectangle([0, HALL_Y0, AW, HALL_Y0 + 2], fill=(180, 170, 150))
    for lx in LAMPS_X: d.rectangle([lx - 5, HALL_Y0 + 3, lx + 5, HALL_Y0 + 4], fill=(200, 196, 186))
    d.rectangle([73, STREET_Y - 18, 74, STREET_Y], fill=(60, 62, 70)); d.rectangle([71, STREET_Y - 20, 76, STREET_Y - 18], fill=(200, 196, 186))
    # nameplate (enamel blue, white border)
    d.rectangle([14, 136, 166, 166], fill=WHITE); d.rectangle([16, 138, 164, 164], fill=ENAMEL)
    # platform + rails
    d.rectangle([0, PLAT_Y, AW, PLAT_Y + 3], fill=(196, 160, 90)); d.rectangle([0, PLAT_Y + 4, AW, HALL_Y1], fill=(70, 66, 70))
    for x in range(0, AW, 5): d.point([x, PLAT_Y + 1], fill=(240, 220, 120))
    # crowd: 1 commuter = 250 entries
    k = note_at(T)
    if k >= 0:
        e = NOTES[k]; v = RAW[e["i"]]; n = max(1, int(round(v / 250)))
        age = T - e["t"]
        for p in range(n):
            row, col = divmod(p, 28)
            x = 3 + col * 6.2 + (row % 2) * 3; yb = PLAT_Y - 1 - row * 7
            delay = (p / max(n, 1)) * .18
            drop = 1 - ease((age - delay) / .12)
            if age < delay: continue
            y = yb - 22 * drop
            c1, c2, ph = PSEED[p % 200]
            bob = 1 if ((T * 4 + ph * 4) % 2) < 1 and age > .5 else 0
            d.rectangle([x + 1, y - 10 - bob, x + 3, y - 8 - bob], fill=(236, 196, 160))      # head
            d.rectangle([x, y - 7 - bob, x + 4, y - 3], fill=PEOPLE_COL[c1])                  # body
            d.rectangle([x + 1, y - 2, x + 1, y], fill=(50, 50, 60)); d.rectangle([x + 3, y - 2, x + 3, y], fill=(50, 50, 60))
    # bottom panel
    d.rectangle([0, GRAPH_Y0, AW, AH], fill=TILE)
    return night_grade(img, hf)

# ---- day / night follows the hour of the data (decision 3, Guillaume: « faire varier jour nuit pour matcher la data ») ----
def nightness(hf):
    """0 = full day, 1 = full night, from the clock of the note being played"""
    h = hf % 24
    if h < 5.5 or h >= 22: return 1.0
    if h < 7.5: return 1 - (h - 5.5) / 2
    if h < 19: return 0.0
    return (h - 19) / 3
NIGHT_TINT = np.array([26, 30, 66], np.float32)
LAMPS_X = [22, 62, 102, 142]
def night_grade(img, hf):
    n = nightness(hf)
    if n <= 0: return img
    a = np.asarray(img).astype(np.float32)
    # street + hall + platform + bottom panel: dim toward a night blue (the nameplate stays enamel)
    for (y0, y1, k) in [(STREET_Y, HALL_Y1, .62), (GRAPH_Y0, AH, .5)]:
        a[y0:y1] = a[y0:y1] * (1 - k * n) + NIGHT_TINT * (k * n)
    # warm pools of light under the hall lamps
    yy, xx = np.mgrid[0:AH, 0:AW].astype(np.float32)
    glow = np.zeros((AH, AW), np.float32)
    for lx in LAMPS_X:
        glow += np.exp(-(((xx - lx) / 16) ** 2 + ((yy - (HALL_Y0 + 8)) / 30) ** 2))
    glow[:HALL_Y0] = 0; glow[HALL_Y1:] = 0
    a += (glow * .55 * n)[..., None] * np.array([255, 196, 110], np.float32)[None, None] * .5
    # street lamp next to the metro entrance
    sg = np.exp(-(((xx - 74) / 10) ** 2 + ((yy - (STREET_Y - 18)) / 10) ** 2)); sg[SKY_Y0:SKY_Y0 + 2] = 0
    a += (sg * .7 * n)[..., None] * np.array([255, 210, 120], np.float32)[None, None] * .6
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(out)
    lamp = mixc((200, 196, 186), (255, 232, 160), n)
    for lx in LAMPS_X: d.rectangle([lx - 5, HALL_Y0 + 3, lx + 5, HALL_Y0 + 4], fill=lamp)
    d.rectangle([73, STREET_Y - 18, 74, STREET_Y], fill=(60, 62, 70)); d.rectangle([71, STREET_Y - 20, 76, STREET_Y - 18], fill=lamp)
    return out

def plate_text(c, T):
    W = c.t; k = note_at(T)
    if k < 0: return
    e = NOTES[k]; i = e["i"]; st, h = ST[i]; age = T - e["t"]
    size = 40 if len(st) <= 17 else 20
    yy = 2 * 138 + (6 if size == 40 else 16)
    text(W, 180, yy, st, size=size, fill=WHITE, align="c")
    night = nightness(h + .5) >= .5                   # the label card flips to night colours on the note of a night hour
    ink, ink2 = (CREAM, (196, 202, 230)) if night else (INK, INK2)
    W.rectangle([12, 2 * 168 - 2, 348, 2 * 168 + 56], fill=(30, 36, 78) if night else CREAM)
    W.rectangle([12, 2 * 168 + 56, 348, 2 * 168 + 57], fill=AMBER if night else TILE2)
    text(W, 180, 2 * 168 + 2, f"{num(RAW[i])} ENTRIES", size=40, fill=ink, align="c")
    sub = f"{hfmt(h)} · #{RANK[i]} OF THIS HOUR'S TOP {NH[h]}" if NH[h] > 1 else f"{hfmt(h)} · BUSIEST STATION"
    text(W, 180, 2 * 168 + 36, sub, fill=ink2, align="c")
    if RANK[i] == 1 and age < 1.2:
        W.rectangle([180 - 80, 2 * 131, 180 + 80, 2 * 131 + 18], fill=AMBER); text(W, 180, 2 * 131, "BUSIEST THIS HOUR", fill=INK, align="c")
    text(W, 352, 2 * PLAT_Y + 9, "1 COMMUTER = 250 ENTRIES", fill=(236, 226, 200), align="r")

def graph(c, T):
    W = c.t; y0, y1 = 2 * GRAPH_Y0 + 4, 636
    W.rectangle([10, y0, 350, y1], fill=HUDBG); W.rectangle([10, y0, 350, y0 + 1], fill=INK)
    text(W, 180, y0 + 3, "WHOLE NETWORK · ENTRIES PER HOUR", fill=INK, align="c")
    base = y1 - 22; top = y0 + 46; bw = 16; x0 = 20
    k = note_at(T); cur = hour_at(T) if k >= 0 else None
    shown = set()
    if k >= 0:
        for j in range(k + 1): shown.add(ST[NOTES[j]["i"]][1])
    for q, h in enumerate(HOURS):
        x = x0 + q * bw
        if h in shown or (cur is not None and HOURS.index(h) < HOURS.index(cur)):
            hgt = (base - top) * NET[h] / NETMAX
            col = AMBER if h == cur else (ENAMEL if h in (8, 17, 18) else mixc(ENAMEL, CREAM, .45))
            W.rectangle([x + 1, base - hgt, x + bw - 2, base], fill=col)
        else:
            W.rectangle([x + 1, base - 1, x + bw - 2, base], fill=mixc(INK2, CREAM, .5))
        if h % 3 == 2:
            lab = f"{(h % 12) or 12}{'A' if h < 12 else 'P'}"
            text(W, x + bw / 2, base + 2, lab, fill=INK2, align="c")
    if cur is not None:
        q = HOURS.index(cur); x = x0 + q * bw + bw / 2; hgt = (base - top) * NET[cur] / NETMAX
        W.rectangle([x - 1, top - 6, x, top - 2], fill=AMBER2)
        text(W, 180, y0 + 21, f"{hfmt(cur)}: {num(NET[cur])}", fill=AMBER2, align="c")
    # morning-peak reference line once the evening starts
    if cur is not None and HOURS.index(cur) >= HOURS.index(17) or T >= T_OUTRO:
        yl = base - (base - top) * NET[8] / NETMAX
        for xx in range(20, 340, 6): W.rectangle([xx, yl, xx + 2, yl], fill=RED)
        text(W, 18, yl - 17, "8 AM", fill=RED)

def hud(c, T):
    W = c.t
    W.rectangle([10, 10, 350, 40], fill=HUDBG); W.rectangle([10, 40, 350, 41], fill=INK)
    text(W, 18, 15, "PARIS METRO · AVG WEEKDAY", fill=INK2)
    k = note_at(T)
    if k >= 0: text(W, 342, 15, hfmt(hour_at(T)), fill=INK, align="r")

def banner_box(W, yb, tt, sub, big, a, col):
    w = (16 if big else 8) * len(tt) + 30; w = max(w, 8 * len(sub) + 30); w = min(w, 344)
    hgt = (62 if big else 42) if sub else (44 if big else 24)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + hgt], fill=HUDBG)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col)
    if big:
        text(W, 180, yb + 4, tt, size=40, fill=INK, align="c")
        if sub and a > 0.15: text(W, 180, yb + 40, sub, fill=col, align="c")
    else:
        text(W, 180, yb + 3, tt, fill=INK, align="c")
        if sub and a > 0.15: text(W, 180, yb + 21, sub, fill=col, align="c")

I_MAX = max(range(139), key=lambda i: RAW[i])
T_MAX = next(e["t"] for e in NOTES if e["i"] == I_MAX)
BY = 50
BANNERS = [   # t0, t1, title, sub, big, colour
    (SECS[1]["t0"], SECS[1]["t0"] + 2.2, "7 AM", "PARIS WAKES UP", True, ENAMEL),
    (SECS[2]["t0"], SECS[2]["t0"] + 2.4, "MORNING RUSH", f"8-9 AM · {num(NET[8])} ENTRIES", True, ENAMEL),
    (T_MAX, T_MAX + 2.2, "SAINT-LAZARE", f"{num(RAW[I_MAX])} IN ONE HOUR · DAY'S BIGGEST", True, AMBER2),
    (SECS[3]["t0"] + .3, SECS[3]["t0"] + 2.4, "SO 8 AM IS THE RUSH?", "WAIT FOR IT", False, INK2),
    (SECS[4]["t0"], SECS[4]["t0"] + 2.2, "4 PM", "HERE IT COMES AGAIN", True, ENAMEL),
    (SECS[5]["t0"], SECS[5]["t0"] + 2.2, "5-6 PM", f"{num(NET[17])} · ALREADY ABOVE 8 AM", True, RED),
    (first_note_of_hour(18), first_note_of_hour(18) + 3.0, "6-7 PM", f"{num(NET[18])} · BUSIEST HOUR OF THE DAY", True, RED),
    (SECS[6]["t0"] + .2, SECS[6]["t0"] + 2.2, "NIGHT FALLS", "", False, INK2),
]
def banner(c, T):
    live = [b for b in BANNERS if b[0] <= T < b[1]]
    if live:                                          # one banner at a time: the latest one wins
        t0, t1, tt, sub, big, col = max(live, key=lambda b: b[0]); banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); plate_text(c, T); graph(c, T); hud(c, T)
    return c

def scene(T):
    c = frame(T); W = c.t
    if T < 4.2:
        W.rectangle([10, 46, 350, 136], fill=HUDBG); W.rectangle([10, 46, 350, 48], fill=RED)
        text(W, 180, 50, "PARIS METRO RUSH HOUR", size=40, fill=INK, align="c")
        text(W, 180, 84, "ISN'T IN THE MORNING", size=40, fill=RED, align="c")
        if T > .6: text(W, 180, 116, "1 BEEP = 1 STATION'S ENTRIES THAT HOUR", fill=INK2, align="c")
    else:
        banner(c, T)
    if T >= T_OUTRO:
        t = T - T_OUTRO
        W.rectangle([10, 46, 350, 248], fill=HUDBG); W.rectangle([10, 46, 350, 48], fill=RED)
        text(W, 180, 52, "BUSIEST HOUR:", fill=INK2, align="c")
        text(W, 180, 68, "6-7 PM", size=40, fill=RED, align="c")
        text(W, 180, 102, f"{num(NET[18])} VS {num(NET[8])} AT 8-9 AM", fill=INK, align="c")
        if t > .5: text(W, 180, 126, "EVENING > MORNING", size=40, fill=INK, align="c")
        if t > 1.0:
            text(W, 180, 170, "DATA: ILE-DE-FRANCE MOBILITES OPEN DATA", fill=INK2, align="c")
            text(W, 180, 188, "(TAP-INS, WORKING DAYS JAN-MAR 2026,", fill=INK2, align="c")
            text(W, 180, 206, "EST. FROM DAILY TOTALS X HOURLY PROFILES)", fill=INK2, align="c")
    return c

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [SECS[2]["t0"], SECS[5]["t0"], first_note_of_hour(18)]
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

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); Image.fromarray(render_frame(T)).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        print("total", TOTAL, {n: round(DUR[n], 2) for n in NAMES}, "last note", LAST_NOTE, "max", ST[I_MAX], RAW[I_MAX], round(T_MAX, 2))
        print({h: NET[h] for h in HOURS})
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
