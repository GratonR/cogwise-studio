"""BEEPMELODY — America's #1 dog, every year since 1936  (top-dog)
Pitch pitches/p-mx5wkdkl0 chosen by Guillaume (mode autonome):
« This dog lost America's crown. 30 years later, it took it back ».
USA, American Kennel Club (AKC): the most registered purebred breed of every year, 1936 -> 2025. Only 5 breeds ever:
Cocker Spaniel 1936-1952, Beagle 1953-1959, Poodle 1960-1982, Cocker Spaniel AGAIN 1983-1990,
Labrador Retriever 1991-2021, French Bulldog 2022-2025.

Scene: a dog show. The five dogs stand on a shelf at the top (the hook: « which one comes back? ») with their
years at #1 counting up; the reigning dog stands on the #1 podium, a paw print is stamped every year (= one beep).
When the #1 changes, the old dog slides off, the new one hops on, the crown drops.

Music (rule 2026-11-23, musicality first):
  loop F - Dm - Bb - C, 4/4, 96 BPM shuffle, one year = one beat (4 years per bar). Kick/snare/swung hats + bouncy bass.
  every breed has its own timbre: cocker = marimba, beagle = hunting-horn pulse, poodle = harpsichord,
  lab = soft electric piano, french bulldog = accordion.  data -> degree: each breed plays its motif inside the chord.
  THE HOOK: the cocker's 8-note phrase opens the video (intro, 2 bars) and its first reign. Its second reign lasts
  exactly 8 years = 8 beats = the same phrase, note for note: the comeback is the opening phrase heard again.
  break: 1982 + one silent beat (drums out, « 30 years gone ») so that 1983 lands on the downbeat of F, like 1936.
  continuous data -> arrangement: the longer the current reign, the more layers (10 yrs: counter-arpeggio,
  20 yrs: 16th hats + off-beat stabs, 30 yrs: high pad) -> the Lab's 31 years swell, the Frenchie cuts back to bare.
  while the cocker is gone, a ghost of its phrase comes back every 10 years (1963, 1973), quiet, far away.
  every throne change = bell + woof + 3-note fanfare.  drop: 2025, then the arpeggio root-5th-8ve-12th.
Data: top_dog.csv (year, breed, source; each range on >= 2 sources).

    python3 top_dog.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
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
ROWS = [(int(r["year"]), r["breed"]) for r in csv.DictReader(open(os.path.join(HERE, "top_dog.csv")))]
Y0Y, Y1Y = ROWS[0][0], ROWS[-1][0]
assert (Y0Y, Y1Y, len(ROWS)) == (1936, 2025, 90)
BREED = dict(ROWS)
KEY = {"Cocker Spaniel": "cocker", "Beagle": "beagle", "Poodle": "poodle", "Labrador Retriever": "lab", "French Bulldog": "frenchie"}
ORDER = ["cocker", "beagle", "poodle", "lab", "frenchie"]
SHORT = {"cocker": "COCKER", "beagle": "BEAGLE", "poodle": "POODLE", "lab": "LAB", "frenchie": "FRENCHIE"}
FULL = {"cocker": "COCKER SPANIEL", "beagle": "BEAGLE", "poodle": "POODLE", "lab": "LABRADOR", "frenchie": "FRENCH BULLDOG"}
def reigns():
    out, prev, st = [], None, None
    for y, b in ROWS:
        k = KEY[b]
        if k != prev:
            if prev: out.append((prev, st, y - 1))
            prev, st = k, y
    out.append((prev, st, Y1Y)); return out
REIGNS = reigns()
assert REIGNS == [("cocker", 1936, 1952), ("beagle", 1953, 1959), ("poodle", 1960, 1982), ("cocker", 1983, 1990),
                  ("lab", 1991, 2021), ("frenchie", 2022, 2025)]
CHANGES = [s for k, s, e in REIGNS[1:]]
def reign_at(y):
    for k, s, e in REIGNS:
        if s <= y <= e: return k, s, e
    return REIGNS[0] if y < Y0Y else REIGNS[-1]
def years_at_top(k, y):
    return sum(max(0, min(e, y) - s + 1) for kk, s, e in REIGNS if kk == k)
assert years_at_top("cocker", Y1Y) == 25 and years_at_top("lab", Y1Y) == 31 and years_at_top("poodle", Y1Y) == 23
assert years_at_top("beagle", Y1Y) == 7 and years_at_top("frenchie", Y1Y) == 4
assert 1983 - 1953 == 30                                     # « 30 years later »

# ================= clock =================
BPM = 96; BEAT = 60 / BPM; BAR = 4 * BEAT       # one year = one beat
T0 = 2 * BAR                                       # 1936
PAUSE_Y = 1983                                     # one silent beat before the comeback -> 1983 on the downbeat
def tyr(y): return T0 + (y - Y0Y) * BEAT + (BEAT if y >= PAUSE_Y else 0)
assert abs((tyr(1983) - T0) / BAR - 12) < 1e-9 and abs((tyr(1991) - T0) / BAR - 14) < 1e-9
T_PAUSE = tyr(1982) + BEAT
T_DROP = tyr(Y1Y)                                  # 2025
T_END = T_DROP + 2 * BAR
OUTRO = 4.0
TOTAL = T_END + OUTRO
def year_at(T):
    if T < T0: return Y0Y
    y = Y0Y
    for yy, _ in ROWS:
        if tyr(yy) <= T + 1e-6: y = yy
    return y
CUTS = [0, T0, tyr(1960), tyr(1983), tyr(2005), T_END, TOTAL]
NAMES = ["intro", "a", "b", "c", "d", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}

# ================= palette (light, dog show) =================
WALL, WALL2 = (240, 232, 214), (226, 214, 192)
CURT, CURT2, CURT3 = (70, 112, 172), (54, 90, 146), (98, 140, 196)
FLOOR, FLOOR2 = (206, 176, 132), (190, 158, 114)
GOLD, GOLD2, GOLDL = (232, 178, 52), (184, 132, 30), (255, 222, 120)
INK, INK2 = (50, 40, 52), (118, 106, 118)
CREAM, WHITE = (255, 249, 236), (255, 255, 255)
FRAME = WALL; HUDBG = CREAM; HUDINK = INK; HUDINK2 = INK2
COL = {"cocker": (214, 118, 30), "beagle": (46, 140, 86), "poodle": (148, 78, 190), "lab": (50, 96, 186), "frenchie": (204, 58, 96)}
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))

# ================= dog sprites (drawn at native art px, facing right, 36 x 30, ground y = 29) =================
DW, DH = 36, 30
OUTLINE = (58, 40, 36, 255)
def _dog(kind):
    im = Image.new("RGBA", (DW, DH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    oy = 4
    def E(x0, y0, x1, y1, c): d.ellipse([x0, y0 + oy, x1, y1 + oy], fill=c)
    def R(x0, y0, x1, y1, c): d.rectangle([x0, y0 + oy, x1, y1 + oy], fill=c)
    def P(pts, c): d.polygon([(x, y + oy) for x, y in pts], fill=c)
    K = (40, 34, 40, 255)
    if kind == "cocker":
        C, D, L = (204, 140, 66, 255), (164, 100, 44, 255), (230, 182, 112, 255)
        R(9, 16, 11, 24, D); R(22, 16, 24, 24, D)                      # far legs
        P([(4, 8), (6, 4), (8, 5), (8, 10)], C)                          # docked tail, up
        E(5, 8, 27, 19, C)                                               # body
        P([(7, 15), (26, 15), (26, 21), (23, 22), (20, 21), (17, 22), (14, 21), (11, 22), (8, 21)], C)  # feathered skirt
        R(11, 17, 13, 25, C); R(24, 17, 26, 25, C); R(11, 24, 14, 25, L); R(24, 24, 27, 25, L)
        E(22, 0, 31, 9, C); E(23, 0, 29, 4, L)                           # domed head
        R(28, 5, 34, 9, C); R(33, 5, 34, 6, K)                           # muzzle + nose
        d.point((29, 3 + oy), fill=K)
        E(21, 3, 26, 16, D); P([(21, 12), (26, 12), (26, 17), (24, 16), (22, 17)], D)   # long wavy ear
        d.line([(8, 9 + oy), (22, 9 + oy)], fill=L)
    elif kind == "beagle":
        W_, T_, D = (250, 248, 242, 255), (198, 128, 56, 255), (160, 98, 40, 255)
        R(9, 16, 11, 24, (226, 222, 214, 255)); R(22, 16, 24, 24, (226, 222, 214, 255))
        d.line([(7, 9 + oy), (4, 1 + oy)], fill=K, width=2); E(3, -1, 6, 2, W_)   # tail up, white tip
        E(5, 8, 27, 18, W_)
        E(7, 7, 23, 13, K); R(8, 10, 22, 12, K)                          # black saddle
        R(11, 16, 13, 25, W_); R(24, 16, 26, 25, W_)
        E(22, 0, 31, 9, T_); R(28, 4, 34, 9, W_); R(26, 0, 27, 5, W_)    # tan head, white muzzle + blaze
        R(33, 4, 34, 5, K); d.point((29, 3 + oy), fill=K)
        E(21, 3, 26, 13, D)                                              # ear
    elif kind == "poodle":
        W_, S, P_ = (252, 252, 255, 255), (214, 214, 226, 255), (236, 206, 212, 255)
        R(9, 15, 10, 24, S); R(23, 15, 24, 24, S); E(7, 20, 12, 25, (236, 236, 244, 255)); E(21, 20, 26, 25, (236, 236, 244, 255))
        d.line([(7, 10 + oy), (5, 2 + oy)], fill=S, width=2); E(2, -3, 8, 3, W_)   # tail + pompom
        E(6, 9, 18, 16, S); E(4, 7, 11, 14, W_)                          # clipped hindquarters + hip pompom
        E(14, 4, 28, 18, W_)                                             # mane
        R(11, 15, 12, 25, S); R(25, 15, 26, 25, S); E(9, 20, 14, 25, W_); E(23, 20, 28, 25, W_)   # legs + pompoms
        E(22, -4, 30, 3, W_)                                             # topknot
        E(23, -1, 31, 6, S); R(28, 2, 35, 5, S); R(34, 2, 35, 3, K); d.point((28, 1 + oy), fill=K)
        E(21, 1, 26, 11, W_)                                             # curly ear
    elif kind == "lab":
        B, H = (44, 42, 50, 255), (86, 84, 100, 255)
        R(9, 16, 12, 24, (30, 28, 34, 255)); R(22, 16, 25, 24, (30, 28, 34, 255))
        P([(7, 10), (0, 14), (0, 16), (8, 14)], B)                       # otter tail
        E(4, 7, 28, 19, B)
        R(11, 16, 14, 25, B); R(24, 16, 27, 25, B)
        E(22, -1, 31, 9, B); R(27, 3, 35, 9, B); R(33, 3, 35, 4, (20, 16, 20, 255))
        d.point((28, 2 + oy), fill=(226, 190, 90, 255))                  # eye catch-light
        E(22, 2, 26, 9, (30, 28, 34, 255))                               # short ear
        d.line([(8, 8 + oy), (22, 8 + oy)], fill=H); d.line([(24, 0 + oy), (28, 0 + oy)], fill=H)
    elif kind == "frenchie":
        F, D, P_ = (220, 182, 132, 255), (188, 146, 98, 255), (236, 160, 160, 255)
        R(11, 18, 14, 24, D); R(22, 18, 25, 24, D)
        E(7, 10, 13, 15, F)                                              # rump (stub tail)
        E(8, 9, 27, 21, F)
        R(12, 18, 15, 25, F); R(24, 18, 27, 25, F)
        P([(22, 5), (23, -4), (27, 3)], F); P([(23, 3), (23, -1), (25, 3)], P_)      # bat ears
        P([(28, 3), (32, -4), (33, 6)], F); P([(30, 3), (31, 0), (32, 5)], P_)
        E(21, 1, 34, 14, F)                                              # big round head
        R(28, 8, 35, 13, K); R(34, 8, 35, 9, (20, 14, 20, 255))           # flat black mask
        d.point((27, 5 + oy), fill=K); d.point((31, 5 + oy), fill=K)
        E(17, 11, 25, 19, (236, 206, 168, 255))                          # chest
    a = np.array(im); al = a[..., 3] > 0
    ring = np.zeros_like(al)
    ring[1:, :] |= al[:-1, :]; ring[:-1, :] |= al[1:, :]; ring[:, 1:] |= al[:, :-1]; ring[:, :-1] |= al[:, 1:]
    ring &= ~al
    a[ring] = OUTLINE
    return Image.fromarray(a)
SPR = {k: _dog(k) for k in ORDER}
def paste_dog(img, k, x, y, s=1, dim=0.0, flip=False):
    """x, y = top-left in art px; sprite is DW x DH native, scaled by s"""
    sp = SPR[k]
    if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    if s != 1: sp = sp.resize((DW * s, DH * s), Image.NEAREST)
    if dim > 0:
        a = np.array(sp).astype(np.float32); a[..., :3] = a[..., :3] * (1 - dim) + np.array(WALL) * dim; sp = Image.fromarray(a.astype(np.uint8))
    img.paste(sp, (int(round(x)), int(round(y))), sp)

CROWN = ["Y...Y...Y", "YY.YYY.YY", "YYYYYYYYY", "YRYYBYYRY", "YYYYYYYYY"]
CROWNPAL = {"Y": GOLD, "R": (214, 50, 60), "B": (60, 120, 220)}
PAW = [".X.X.", "X...X", "..X..", ".XXX.", ".XXX."]
def put_sprite(d, x, y, rows, pal, s=1):
    x, y = int(round(x)), int(round(y))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != "." and ch in pal:
                d.rectangle([x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1], fill=pal[ch])

# ================= layout (art px; text layer = x2) =================
SHELF_Y0, SHELF_Y1 = 58, 106          # lineup shelf (dogs stand on y = SHELF_Y1 - 14)
SLOT_X = [i * 36 for i in range(5)]    # dog top-left x in the lineup
STAGE_Y0 = 118
POD_X0, POD_X1, POD_Y0, POD_Y1 = 14, 166, 196, 230   # plate ends above the floor: the paw trail stays visible (retouche 2 dec)
FLOOR_Y = 232
DOG_S = 2
DOG_CX = 90                            # podium centre
def beat_phase(T): return ((T - T0) / BEAT) % 1.0 if T >= T0 else (T / BEAT) % 1.0

def change_age(T):
    """seconds since the last throne change (None before the first change / in intro)"""
    if T < T0: return None
    k, s, e = reign_at(year_at(T))
    if s == Y0Y: return None
    return T - tyr(s)

def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    yi = year_at(T)
    cur = reign_at(yi)[0] if T >= T0 else None
    # --- shelf of the five (hook) ---
    d.rectangle([0, SHELF_Y0, AW, SHELF_Y1], fill=WALL)
    d.rectangle([0, SHELF_Y1 - 14, AW, SHELF_Y1 - 12], fill=GOLD2)
    for i, k in enumerate(ORDER):
        hop = 0
        if T < T0:                                              # intro: each dog hops on its own beat
            bt = T / BEAT
            if i <= bt < i + .35 and bt < 5: hop = -3
            dim = 0.0
        else:
            if k == cur and beat_phase(T) < .22: hop = -2
            dim = 0.0 if k == cur else .45
        paste_dog(img, k, SLOT_X[i], SHELF_Y1 - 14 - DH + 1 + hop, 1, dim)
        if k == cur:
            put_sprite(d, SLOT_X[i] + 22, SHELF_Y1 - 14 - DH - 2 + hop, CROWN, CROWNPAL, 1)
    # --- stage ---
    d.rectangle([0, STAGE_Y0, AW, FLOOR_Y], fill=CURT)
    for x in range(0, AW, 12):
        d.rectangle([x, STAGE_Y0, x + 3, FLOOR_Y], fill=CURT2); d.line([x + 7, STAGE_Y0, x + 7, FLOOR_Y], fill=CURT3)
    for x in range(0, AW, 12):                                  # scalloped valance
        d.ellipse([x - 2, STAGE_Y0 - 4, x + 14, STAGE_Y0 + 8], fill=(176, 52, 66))
    d.rectangle([0, STAGE_Y0 - 2, AW, STAGE_Y0 + 1], fill=GOLD2)
    d.rectangle([0, FLOOR_Y, AW, 256], fill=FLOOR)
    d.rectangle([0, FLOOR_Y, AW, FLOOR_Y + 1], fill=FLOOR2)
    for yy in (240, 248): d.line([0, yy, AW, yy], fill=FLOOR2)
    # paw prints: one stamped per year (one beep)
    if T >= T0:
        for j in range(12):
            y = yi - j
            if y < Y0Y: break
            a = T - tyr(y)
            if a < 0: continue
            n = y - Y0Y; px = 4 + (n * 13) % 164; py = 234 + (10 if n % 2 else 0)
            fade = max(0, 1 - a / 4.0)
            if fade <= 0: continue
            col = mixc(FLOOR, mixc(COL[reign_at(y)[0]], INK, .25), fade)
            if a < .15: py -= 2                                   # stamp pop on the beat
            put_sprite(d, px, py, PAW, {"X": col}, 2)
            if a < .12: d.rectangle([px - 1, py - 1, px + 10, py + 10], outline=WHITE)
    # podium
    d.rectangle([POD_X0 + 18, POD_Y0 - 8, POD_X1 - 18, POD_Y0], fill=GOLD)
    d.rectangle([POD_X0, POD_Y0, POD_X1, POD_Y1], fill=CREAM)
    d.rectangle([POD_X0, POD_Y0, POD_X1, POD_Y0 + 2], fill=GOLD2); d.rectangle([POD_X0, POD_Y1 - 2, POD_X1, POD_Y1], fill=GOLD2)
    # dog(s) on the podium
    ground = POD_Y0 - 8 - DH * DOG_S + 2 * DOG_S
    base_x = DOG_CX - DW * DOG_S // 2
    if T < T0:
        # empty podium, a big "?" hovers (drawn in text layer)
        return img
    k, s, e = reign_at(yi)
    age = change_age(T)
    hop = -3 if beat_phase(T) < .22 else 0
    if age is not None and age < .5:
        f = ease(age / .5)
        prev = reign_at(s - 1)[0]
        paste_dog(img, prev, lerp(base_x, -DW * DOG_S - 4, f), ground, DOG_S)
        paste_dog(img, k, lerp(AW + 4, base_x, f), ground + (0 if f > .95 else -int(6 * math.sin(math.pi * f))), DOG_S)
    else:
        paste_dog(img, k, base_x, ground + hop, DOG_S)
    cy = ground - 9 + hop + 4
    if age is not None and age < .6: cy -= int(50 * (1 - ease(min(1, age / .6))))
    put_sprite(d, base_x + 47, cy, CROWN, CROWNPAL, 2)
    if age is not None and age < 1.2:                            # sparkles
        rnd = random.Random(yi * 31)
        for j in range(16):
            ang = rnd.uniform(0, 2 * math.pi); r = 8 + age * rnd.uniform(20, 46)
            if rnd.random() < age / 1.2: continue
            x = DOG_CX + r * math.cos(ang); y = 168 + r * math.sin(ang) * .8
            d.rectangle([x, y, x + 1, y + 1], fill=GOLDL if j % 2 else WHITE)
    return img

def shelf_text(c, T):
    W = c.t; yi = year_at(T); cur = reign_at(yi)[0] if T >= T0 else None
    for i, k in enumerate(ORDER):
        cx = SLOT_X[i] * 2 + 36
        col = COL[k] if (cur is None or k == cur) else mixc(COL[k], HUDBG, .45)
        text(W, cx, 2 * (SHELF_Y1 - 12) + 4, SHORT[k], fill=col, align="c")
        if T >= T0:
            n = years_at_top(k, yi)
            text(W, cx, 2 * (SHELF_Y1 - 12) + 21, f"{n} YR" + ("S" if n != 1 else ""), fill=col if n else HUDINK2, align="c")

def plate_text(c, T):
    W = c.t
    if T < T0:
        text(W, 180, 2 * POD_Y0 + 14, "?", size=40, fill=HUDINK2, align="c"); return
    yi = year_at(T); k, s, e = reign_at(yi)
    text(W, 180, 2 * POD_Y0 + 5, FULL[k], size=40, fill=COL[k], align="c")
    ry = yi - s + 1
    text(W, 180, 2 * POD_Y0 + 39, f"#1 IN {yi} · REIGN: {ry} YR" + ("S" if ry > 1 else ""), fill=HUDINK, align="c")
    age = change_age(T)
    if age is not None and .5 <= age < 1.6 and T < T_DROP + 1e-6:          # once the new dog has landed (never over a sliding dog)
        W.rectangle([22, 2 * STAGE_Y0 + 60, 102, 2 * STAGE_Y0 + 79], fill=COL[k]); text(W, 62, 2 * STAGE_Y0 + 60, "NEW #1!", fill=WHITE, align="c")

def graph(c, T):
    W = c.t; x0, x1 = 24, 336
    W.rectangle([16, 514, 344, 636], fill=HUDBG); W.rectangle([16, 514, 344, 515], fill=HUDINK)
    text(W, 180, 518, "EVERY BEEP = ONE YEAR'S #1 DOG", fill=HUDINK, align="c")
    def X(y): return x0 + (x1 - x0) * (y - Y0Y) / (Y1Y + 1 - Y0Y)
    show = (Y1Y if T >= T_DROP else year_at(T)) if T >= T0 else Y0Y - 1
    for k, s, e in REIGNS:
        if s > show: break
        e2 = min(e, show)
        W.rectangle([X(s), 542, X(e2 + 1) - 1, 566], fill=COL[k])
        lab = SHORT[k]
        if X(e2 + 1) - X(s) >= len(lab) * 8 + 6: text(W, X(s) + 3, 544, lab, fill=WHITE)
    text(W, x0, 572, "1936", fill=HUDINK2); text(W, X(1983), 572, "1983", fill=HUDINK2, align="c"); text(W, x1, 572, "2025", fill=HUDINK2, align="r")
    if T >= T0:
        x = X(min(year_at(T), Y1Y) + 1); W.rectangle([x, 538, x + 1, 570], fill=HUDINK)
    # the cocker's absence counter
    yi = year_at(T)
    if T >= T0 and 1953 <= yi <= 1982:
        g = yi - 1953 + 1
        text(W, 180, 598, f"COCKER OFF THE THRONE: {g} YR" + ("S" if g > 1 else ""), fill=COL["cocker"], align="c")
    elif T >= tyr(1983) and yi <= 1990:
        text(W, 180, 598, "COCKER: BACK AFTER 30 YEARS", fill=COL["cocker"], align="c")
    elif T >= tyr(1991) and T < T_DROP:
        g = yi - 1990
        text(W, 180, 598, f"COCKER OFF THE THRONE AGAIN: {g} YR" + ("S" if g > 1 else ""), fill=COL["cocker"], align="c")

def hud(c, T):
    W = c.t
    W.rectangle([16, 14, 344, 40], fill=HUDBG); W.rectangle([16, 40, 344, 41], fill=HUDINK)
    text(W, 24, 17, "USA · #1 AKC DOG BREED", fill=HUDINK2)
    if T >= T0: text(W, 336, 17, f"YEAR {year_at(T)}", fill=HUDINK, align="r")
    else: text(W, 336, 17, "1936-2025", fill=HUDINK, align="r")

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

BY = 50
BANNERS = [   # t0, t1, title, sub, big, colour
    (tyr(1936), tyr(1936) + 2.4, "1936: COCKER SPANIEL", "AMERICA'S #1 DOG", True, COL["cocker"]),
    (tyr(1945), tyr(1945) + 1.8, "10 YEARS ON TOP", "STILL THE COCKER", False, COL["cocker"]),
    (tyr(1953), tyr(1953) + 2.4, "COCKER FALLS", "AFTER 17 YEARS · BEAGLE TAKES IT", True, COL["beagle"]),
    (tyr(1960), tyr(1960) + 2.2, "POODLE!", "THE 1960s BELONG TO IT", True, COL["poodle"]),
    (tyr(1972), tyr(1972) + 2.0, "COCKER GONE 20 YEARS", "IS IT OVER?", False, COL["cocker"]),
    (tyr(1982), tyr(1983), "1982...", "30 YEARS WITHOUT THE COCKER", True, COL["cocker"]),
    (tyr(1983), tyr(1983) + 2.6, "COCKER IS BACK!", "30 YEARS LATER · SAME TUNE", True, COL["cocker"]),
    (tyr(1991), tyr(1991) + 2.2, "LABRADOR TAKES OVER", "1991", True, COL["lab"]),
    (tyr(2000), tyr(2000) + 1.8, "LAB: 10 YEARS", "", False, COL["lab"]),
    (tyr(2010), tyr(2010) + 1.8, "LAB: 20 YEARS", "", False, COL["lab"]),
    (tyr(2020), tyr(2020) + 1.6, "LAB: 30 YEARS", "", True, COL["lab"]),
    (tyr(2022), tyr(2022) + 2.2, "FRENCH BULLDOG!", "ENDS THE LAB'S 31-YEAR REIGN", True, COL["frenchie"]),
    (T_DROP, T_DROP + 2.2, "2025: FRENCH BULLDOG", "4 YEARS IN A ROW", True, COL["frenchie"]),
    (T_DROP + 2.2, T_END, "ONLY ONE CAME BACK", "COCKER: 1936-52 + 1983-90", True, COL["cocker"]),
]
def banner(c, T):
    for t0, t1, tt, sub, big, col in BANNERS:
        if t0 <= T < t1: banner_box(c.t, BY, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); shelf_text(c, T); plate_text(c, T); graph(c, T)
    return c

def sc_intro(t):
    T = t; c = frame(T); W = c.t
    hud(c, T)
    W.rectangle([16, 46, 344, 116], fill=HUDBG); W.rectangle([16, 46, 344, 48], fill=GOLD2)
    text(W, 180, 50, "AMERICA'S #1 DOG", size=40, fill=HUDINK, align="c")
    text(W, 180, 84, "EVERY YEAR SINCE 1936", fill=GOLD2, align="c")
    if T > .5:
        W.rectangle([180 - 120, 2 * STAGE_Y0 + 24, 180 + 120, 2 * STAGE_Y0 + 64], fill=HUDBG)
        text(W, 180, 2 * STAGE_Y0 + 28, "ONLY 5 DOGS EVER.", fill=HUDINK, align="c")
        text(W, 180, 2 * STAGE_Y0 + 44, "WHICH ONE COMES BACK?", fill=COL["frenchie"], align="c")
    if T > 2.2:
        W.rectangle([180 - 120, 2 * STAGE_Y0 + 74, 180 + 120, 2 * STAGE_Y0 + 94], fill=HUDBG)
        text(W, 180, 2 * STAGE_Y0 + 76, "1 BEEP = 1 YEAR", fill=HUDINK2, align="c")
    return c

def sc_years(name):
    def f(t):
        T = START[name] + t; c = frame(T); hud(c, T); banner(c, T); return c
    return f

def sc_outro(t):
    T = T_END + t; c = frame(T_END - 1e-3); W = c.t
    W.rectangle([16, 14, 344, 310], fill=HUDBG); W.rectangle([16, 14, 344, 16], fill=GOLD2)
    text(W, 180, 22, "90 YEARS OF #1 DOGS, ONLY 5 BREEDS", fill=HUDINK2, align="c")
    if t > .2:
        text(W, 180, 44, "LAB: 31 YEARS", size=40, fill=COL["lab"], align="c")
        text(W, 180, 74, "IN A ROW (1991-2021)", fill=COL["lab"], align="c")
    if t > .7:
        text(W, 180, 96, "COCKER: THE ONLY COMEBACK", fill=COL["cocker"], align="c")
        text(W, 180, 114, "(25 YEARS AT #1 IN TOTAL)", fill=COL["cocker"], align="c")
    if t > 1.3:
        text(W, 180, 138, "CAN THE LAB", size=40, fill=HUDINK, align="c")
        text(W, 180, 172, "COME BACK TOO?", size=40, fill=HUDINK, align="c")
    if t > 1.9:
        text(W, 180, 218, "DATA: AMERICAN KENNEL CLUB (AKC)", fill=HUDINK2, align="c")
        text(W, 180, 236, "PUREBRED REGISTRATION RANKINGS,", fill=HUDINK2, align="c")
        text(W, 180, 254, "CROSS-CHECKED WITH NPR, CBS NEWS,", fill=HUDINK2, align="c")
        text(W, 180, 272, "STACKER AND THE INQUIRER.", fill=HUDINK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for n in NAMES[1:-1]: SCENEFN[n] = sc_years(n)

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [tyr(y) for y in CHANGES] + [T_DROP]
def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    fr = compose_light(SCENEFN[name](t))
    for m in MOMENTS:
        if 0 <= T - m < 0.2:
            a = T - m; s = int(round(6 * FXK * math.exp(-a / 0.06) * math.sin(a * 90))); fr = np.roll(fr, s, axis=0)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.8)) / 0.8)
        if f > 0: fr = (fr * (1 - f) + np.array(FRAME) * f).astype(np.uint8)
    return fr

# ================= music plan =================
PROG = [[65, 69, 72], [62, 65, 69], [58, 62, 65], [60, 64, 67]]     # F, Dm, Bb, C
def bar_index(t):
    if t < T0: return int(t // BAR) - 2                               # intro bars -2, -1
    if t >= T_PAUSE - 1e-6 and t < tyr(1983) - 1e-6: return int((tyr(1982) - T0) // BAR)
    tt = t - T0 - (BEAT if t >= tyr(1983) - 1e-6 else 0)
    return int((tt + 1e-6) // BAR) + (1 if t >= tyr(1983) - 1e-6 else 0) * 0
FINAL = [67, 71, 74, 79]                     # G major (after the key change)
KEYUP_T = tyr(2022)                          # retouche 2 dec: the French bulldog lifts the song a whole tone (G - Em - C - D)
def _chord_at(t):
    if t < T0: return PROG[(int(t // BAR)) % 4]                       # intro: F, Dm (same as 1936 and 1983)
    if t >= tyr(1983) - 1e-6:
        return PROG[(12 + int((t - tyr(1983) + 1e-6) // BAR)) % 4]
    return PROG[int((t - T0 + 1e-6) // BAR) % 4]
def chord_at(t):
    ch = _chord_at(t)
    return [m + 2 for m in ch] if t >= KEYUP_T - 1e-6 else ch
def deg(ch, i, base=0): return ch[i % 3] + 12 * (i // 3) + base
PHRASE = [0, 1, 2, 4, 3, 2, 1, 2]           # the cocker's 8-note hook (F: F A C A' | Dm: D' A F A)
PHRASE_B = [0, 2, 1, 3, 2, 1, 0, 1]         # its variation (years 9-17 of the first reign)
MOTIF = {"beagle": [2, 1, 2, 0], "poodle": [0, 2, 4, 2], "lab": [1, 0, 1, 2], "frenchie": [2, 3, 1, 2]}
MOTIF_ALT = {"beagle": [0, 2, 3, 2], "poodle": [4, 3, 2, 3], "lab": [2, 1, 3, 1], "frenchie": [1, 2, 0, 1]}
BASE = {"cocker": 0, "beagle": 0, "poodle": 0, "lab": -12, "frenchie": -12}
RHYTHMS = [[(0, .8)], [(0, .45), (.5, .4)], [(0, .3), (.75, .22)], [(0, .25), (.5, .25), (.75, .2)]]
def note_for(y):
    """(breed, list of (offset_beats, dur_beats, midi)) for year y"""
    k, s, e = reign_at(y); ry = y - s + 1; t = tyr(y); ch = chord_at(t)
    if k == "cocker":
        if s == 1983 or ry <= 8: ph = PHRASE
        else: ph = PHRASE_B
        i = ph[(ry - 1) % 8]
        notes = [(0, .8, deg(ch, i, BASE[k]))]
        if s == 1936 and ry > 8: notes.append((.5, .35, deg(ch, PHRASE_B[ry % 8], BASE[k])))
        return k, notes
    dec = (ry - 1) // 10
    mot = MOTIF[k] if dec % 2 == 0 else MOTIF_ALT[k]
    rhy = RHYTHMS[min(dec + (1 if k in ("beagle", "frenchie") else 0), len(RHYTHMS) - 1)]
    out = []
    for q, (off, du) in enumerate(rhy):
        out.append((off, du, deg(ch, mot[(ry - 1 + q) % 4], BASE[k])))
    return k, out
EV = []
def ev(t, kind, **kw): EV.append((t, kind, kw))
for y, _ in ROWS:
    k, notes = note_for(y)
    for off, du, m in notes: ev(tyr(y) + off * BEAT, k, m=m, d=du * BEAT, v=.8)
for j, i in enumerate(PHRASE): ev(j * BEAT, "cocker", m=deg(chord_at(j * BEAT), i), d=.8 * BEAT, v=.8)
EV.sort(key=lambda e: e[0])


# ================= groove plan (retouche 2 dec: "la musique pourrait être plus travaillée") =================
# One list of events drives both the WAV and the Atelier score. Each reign gets its own groove on the same loop:
#   cocker  = swing shuffle, walking bass, charleston chord stabs          (1936-52 and the 1983 comeback)
#   beagle  = hunting gallop: da-da-DUM hats, tom pickups, octave bass
#   poodle  = baroque: straight 8ths, harpsichord Alberti, walking bass, light kit
#   lab     = soul: tight kick/rim, syncopated bass, e-piano stabs on 2 and 4 (+ the 10/20/30-year layers)
#   frenchie= musette oom-pah: bass on 1-3, accordion chords on 2-4, key change up a tone
# + a 1-beat fill at the end of every 4-bar phrase, a tom run into every throne change, a soft chord bed under all of it.
def voicing(ch, lo=55):
    out = []
    for m in ch:
        pc = m % 12; v = lo + ((pc - lo) % 12); out.append(v)
    return sorted(out)
def beat_list():
    b = T0; out = []
    while b < T_END - 1e-6:
        if not (T_PAUSE - 1e-6 <= b < tyr(1983) - 1e-6): out.append(b)
        b += BEAT
    return out
def groove():
    G = []
    def g(t, k, **kw): G.append((t, k, kw))
    SW = BEAT * 2 / 3                                   # swung off-beat
    beats = beat_list()
    change_t = [tyr(s) for s in CHANGES]
    for n, b in enumerate(beats):
        y = year_at(b + 1e-6); k, s, e = reign_at(min(y, Y1Y)); rl = min(y, Y1Y) - s + 1
        ch = chord_at(b); nxt = chord_at(b + BEAT + 1e-6)
        br = tyr(1982) - 1e-6 <= b < tyr(1983) - 1e-6
        ref = T0 if b < tyr(1983) - 1e-6 else tyr(1983)
        bib = int(round((b - ref) / BEAT)) % 4
        phrase_end = int(round((b - ref) / BEAT)) % 16 == 15
        ending = b >= T_DROP + 1e-6
        fade = 1.0 if b < T_DROP + BAR else max(.45, 1 - (b - T_DROP - BAR) / BAR)
        if br:
            g(b, "bass", m=ch[0] - 24, d=BEAT * .9, v=.5); continue
        style = "frenchie" if ending else k
        root = ch[0] - 24
        pre_change = any(abs(b + BEAT - c) < 1e-6 for c in change_t) or abs(b + BEAT - T_DROP) < 1e-6
        # ---- drums ----
        if style == "cocker":
            if bib in (0, 2): g(b, "kick", v=.85 * fade)
            if bib in (1, 3): g(b, "snare", v=.7 * fade)
            g(b, "hat", v=.35 * fade); g(b + SW, "hat", v=.5 * fade)
            if bib == 3: g(b + SW, "ghost", v=.25 * fade)
        elif style == "beagle":
            g(b, "kick", v=(.85 if bib in (0, 2) else .45) * fade)
            if bib in (1, 3): g(b, "snare", v=.7)
            for q, vv in ((0, .3), (.5, .4), (.75, .55)): g(b + q * BEAT, "hat", v=vv)
            if bib == 3: g(b + .5 * BEAT, "tom", m=50, v=.45); g(b + .75 * BEAT, "tom", m=45, v=.5)
        elif style == "poodle":
            if bib == 0: g(b, "kick", v=.7)
            if bib == 2: g(b, "kick", v=.55)
            if bib in (1, 3): g(b, "snare", v=.45)
            g(b, "hat", v=.25); g(b + BEAT / 2, "hat", v=.32)
        elif style == "lab":
            if bib == 0: g(b, "kick", v=.9)
            if bib == 2: g(b, "kick", v=.7); g(b + BEAT / 2, "kick", v=.5)
            if bib in (1, 3): g(b, "snare", v=.75); g(b, "rim", v=.3)
            g(b, "hat", v=.3); g(b + BEAT / 2, "hat", v=.42)
            if rl >= 21 and not ending:
                for q in (.25, .75): g(b + q * BEAT, "hat", v=.22)
        else:  # frenchie / ending
            if bib in (0, 2): g(b, "kick", v=.8 * fade)
            if bib in (1, 3): g(b, "snare", v=.45 * fade)
            g(b + BEAT / 2, "hat", v=.35 * fade)
            if bib in (1, 3): g(b + BEAT / 2, "ohat", v=.18 * fade)
        # ---- fills ----
        if pre_change:
            for q, m in enumerate((52, 48, 45, 41)): g(b + q * BEAT / 4, "tom", m=m, v=.55 + .08 * q)
        elif phrase_end and not ending:
            g(b + BEAT / 2, "ghost", v=.35); g(b + .75 * BEAT, "snare", v=.5); g(b + .75 * BEAT, "ohat", v=.2)
        # ---- bass ----
        if style == "cocker" or style == "poodle":
            walk = [ch[0], ch[1], ch[2], nxt[0] - 1 if (nxt[0] - ch[2]) % 12 not in (0,) else ch[1]]
            m = walk[bib] - 24
            if bib == 3 and nxt[0] != ch[0]: m = (nxt[0] - 24) + (1 if (ch[2] - nxt[0]) % 12 < 6 else -1)
            while m < 38: m += 12
            while m > 52: m -= 12
            g(b, "bass", m=m, d=BEAT * (.85 if style == "poodle" else .7), v=.8 * fade)
            if style == "cocker": g(b + SW, "bass", m=m, d=BEAT * .2, v=.3 * fade)
        elif style == "beagle":
            g(b, "bass", m=root, d=BEAT * .4, v=.8); g(b + BEAT / 2, "bass", m=root + 12, d=BEAT * .3, v=.55)
        elif style == "lab":
            if bib == 0: g(b, "bass", m=root, d=BEAT * .7, v=.85)
            if bib == 1: g(b + .75 * BEAT, "bass", m=root + 12, d=BEAT * .2, v=.5)
            if bib == 2: g(b + BEAT / 2, "bass", m=root + 7, d=BEAT * .45, v=.7)
            if bib == 3: g(b + BEAT / 2, "bass", m=root + (10 if ch[1] - ch[0] == 3 else 12) - (0 if bib else 0), d=BEAT * .3, v=.55)
        else:
            if bib in (0, 2): g(b, "bass", m=root + (0 if bib == 0 else 7), d=BEAT * .6, v=.8 * fade)
        # ---- comping ----
        vc = voicing(ch)
        if style == "cocker" and bib in (1, 3): g(b + SW, "comp", ch=vc, d=BEAT * .25, v=.5 * fade)
        elif style == "cocker" and bib == 0: g(b, "comp", ch=vc, d=BEAT * .5, v=.4 * fade)
        elif style == "beagle" and bib == 0: g(b, "comp", ch=vc, d=BEAT * .9, v=.45)
        elif style == "poodle":
            alb = [vc[0], vc[2], vc[1], vc[2]]
            for q in range(2): g(b + q * BEAT / 2, "alberti", m=alb[(2 * bib + q) % 4], d=BEAT * .45, v=.4)
        elif style == "lab" and bib in (1, 3): g(b, "comp", ch=vc, d=BEAT * .45, v=.55)
        elif style == "lab" and bib == 2 and rl >= 11: g(b + .75 * BEAT, "comp", ch=vc, d=BEAT * .2, v=.35)
        elif style == "frenchie" and bib in (1, 3): g(b, "squeeze", ch=vc, d=BEAT * .45, v=.55 * fade)
        # ---- chord bed (whole bar, every style; grows with the reign) ----
        if bib == 0 and not ending:
            g(b, "bed", ch=[m + 12 for m in vc] if rl >= 30 else vc, d=BAR, v=.25 + .25 * min(1, rl / 30))
    return sorted(G, key=lambda e: e[0])
GROOVE_EV = groove()

# ================= Atelier musique export (dump_events.py) =================
# EV only holds the data voices; the groove (drums, bass, fills) is synthesised in render_audio.
# atelier_events() rewrites that groove as Atelier events so the score in the Atelier sounds like the video.
ATELIER_KIND = {"cocker": "mallet", "beagle": "horn", "poodle": "harpsi", "lab": "epiano", "frenchie": "accordion"}
ATELIER_SECS = [("intro", 0.0, T0)] + [(f"{k} {s}" + (f"-{e}" if e != s else ""), tyr(s), (tyr(e) + BEAT) if e < Y1Y else T_END) for k, s, e in REIGNS] + [("fin", T_END, TOTAL)]
def atelier_events():
    out = []
    def ev2(t, k, **kw): out.append((t, k, kw))
    for j in range(8):                                              # intro: light kick + swung hat from beat 5
        if j >= 4 and j % 2 == 0: ev2(j * BEAT, "kick", v=.4)
        if j >= 4: ev2(j * BEAT + BEAT * 2 / 3, "hat", v=.05)
    ev2(T0 - BEAT, "snare", v=.2); ev2(T0 - BEAT / 2, "snare", v=.25)
    SCALE = {"kick": .65, "snare": .4, "ghost": .15, "rim": .2, "hat": .14, "ohat": .2, "tom": .35, "bass": .35,
             "comp": .12, "alberti": .1, "squeeze": .12, "bed": .14}
    MAPK = {"ghost": "snare", "rim": "tick", "tom": "snare", "comp": "keys", "alberti": "harpsi", "squeeze": "accordion", "bed": "pad"}
    for t, k, kw in GROOVE_EV:                                       # the same groove plan as the WAV
        v = round(kw.get("v", .5) * SCALE[k], 3); kk = MAPK.get(k, k)
        if k in ("comp", "squeeze"):
            for m in kw["ch"]: ev2(t, kk, m=m, d=kw["d"], v=v)
        elif k == "bed": ev2(t, kk, ch=kw["ch"], d=kw["d"], v=v)
        elif "m" in kw: ev2(t, kk, m=kw["m"], d=kw.get("d", BEAT / 2), v=v)
        else: ev2(t, kk, v=v)
    for k, s, e in REIGNS[1:]:                                       # a new #1: crash + bell
        ev2(tyr(s), "crash", v=.3); ev2(tyr(s), "bell", m=chord_at(tyr(s))[0] + 24, d=1.0, v=.3)
    ev2(T_DROP, "crash", v=.35); ev2(T_DROP, "kick", v=.6)
    for j in range(16):
        t = T_DROP + BEAT / 2 + j * BEAT / 2; m = chord_at(t)[0] + [0, 7, 12, 19][j % 4]
        ev2(t, "mallet" if j % 2 else "accordion", m=m if j % 2 else m - 12, d=BEAT / 2, v=.4 * (1 - j / 30))
    ev2(T_END, "pad", ch=FINAL, d=3.6, v=.12); ev2(T_END, "bell", m=FINAL[-1], d=2.0, v=.35)
    return sorted(out, key=lambda e: e[0])

# ================= audio =================
SR = 44100
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def render_audio(path):
    from scipy.io import wavfile
    from scipy.signal import butter, lfilter
    def lowpass(x, fc, o=2):
        b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
    def highpass(x, fc, o=2):
        b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
    def env(n, a, d):
        t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    def noise(dur, fc, dec, seed, hp=None):
        n = int(dur * SR); s = lowpass(np.random.RandomState(seed).randn(n), fc)
        if hp: s = highpass(s, hp)
        return s * np.exp(-np.arange(n) / SR * dec)
    def kick(g=.3, f0=90, f1=45):
        n = int(.3 * SR); tt = np.arange(n) / SR
        return g * np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-tt * 16) + f1) / SR) * np.exp(-tt * 12)
    def sq(f, dur, duty=.5):
        n = int(dur * SR); tt = np.arange(n) / SR
        return np.where((f * tt) % 1 < duty, 1.0, -1.0)
    def tt_(dur): return np.arange(int(dur * SR)) / SR
    # ---- the five timbres ----
    def marimba(f, dur):
        dur = max(dur, .5); t = tt_(dur)
        return (np.sin(2*np.pi*f*t) * np.exp(-t/.32) + .35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/.05) + .15*np.sin(2*np.pi*f*10*t)*np.exp(-t/.01)) * np.minimum(1, t/.002)
    def horn(f, dur):
        t = tt_(dur); s = lowpass(sq(f, dur, .25), 2600) * env(len(t), .012, max(.12, dur * .7))
        return .8 * s
    def harpsi(f, dur):
        dur = max(dur, .35); t = tt_(dur)
        saw = sum(((-1) ** (h + 1)) * np.sin(2*np.pi*f*h*t) / h for h in range(1, 9))
        return .9 * highpass(saw, 300) * np.exp(-t/.22) * np.minimum(1, t/.001) + .25 * np.sin(2*np.pi*2*f*t) * np.exp(-t/.12)
    def epiano(f, dur):
        dur = max(dur, .5); t = tt_(dur)
        return (np.sin(2*np.pi*f*t + .8*np.sin(2*np.pi*f*t)*np.exp(-t/.15)) + .2*np.sin(2*np.pi*2*f*t)) * np.minimum(1, t/.006) * np.exp(-t/.45)
    def accordion(f, dur):
        t = tt_(dur); vib = 1 + .003 * np.sin(2*np.pi*5.5*t)
        ph1 = np.cumsum(f * .996 * vib) / SR; ph2 = np.cumsum(f * 1.004 * vib) / SR
        s = np.where(ph1 % 1 < .5, 1., -1.) + .8 * np.where(ph2 % 1 < .3, 1., -1.)
        return .45 * lowpass(s, 2400) * np.minimum(1, t/.03) * np.clip((dur - t) / .05, 0, 1)
    VOICE = {"cocker": (marimba, .19, .1), "beagle": (horn, .15, .25), "poodle": (harpsi, .16, -.2),
             "lab": (epiano, .17, -.1), "frenchie": (accordion, .11, .2)}
    def bell(f, dur=1.6):
        t = tt_(dur)
        return (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4) + .3*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*8)) * env(len(t), .002, .6)
    def woof(seed):
        n = int(.16 * SR); t = np.arange(n) / SR
        f = 170 * np.exp(-t * 4)                                     # short percussive bark (pitch drop over 0.16 s)
        body = np.sin(2*np.pi*np.cumsum(f)/SR) + .5 * np.sin(2*np.pi*np.cumsum(2*f)/SR)
        nz = lowpass(np.random.RandomState(seed).randn(n), 1800)
        return lowpass(body + .35 * nz, 1400) * np.minimum(1, t/.004) * np.exp(-t/.05)
    L = np.zeros((int((TOTAL + 2) * SR), 2))
    def put(t, sig, g=1.0, pan=0.0):
        i = int(round(t * SR)); j = min(len(L), i + len(sig))
        if 0 <= i < len(L):
            L[i:j, 0] += g * np.sqrt(.5 * (1 - pan)) * sig[:j - i]
            L[i:j, 1] += g * np.sqrt(.5 * (1 + pan)) * sig[:j - i]
    def fanfare(t, chord, g=.05):
        for j in range(3):
            f = mtof(chord[j] + 24); put(t + j * BEAT / 4, g * sq(f, .12, .5) * env(int(.12 * SR), .002, .08), pan=.4)
    def in_break(t): return tyr(1982) - 1e-6 <= t < tyr(1983) - 1e-6
    def reign_len_at(t):
        y = year_at(t); k, s, e = reign_at(y); return y - s + 1
    # --- intro: the hook phrase on marimba, light drums building in bar 2 ---
    for j, i in enumerate(PHRASE):
        t = j * BEAT; ch = chord_at(t)
        put(t, VOICE["cocker"][1] * 1.1 * marimba(mtof(deg(ch, i)), .8 * BEAT), pan=.1)
        put(t + .75 * BEAT, .04 * marimba(mtof(deg(ch, i) + 12), .3), pan=-.3)
        if j >= 4:
            put(t, kick(.2 if j % 2 == 0 else 0)); put(t + BEAT * 2 / 3, noise(.03, 10000, 160, 300 + j, 7000), .035)
        if j < 5: put(t, .03 * bell(mtof(deg(ch, 2) + 12), .5), pan=-.5 + .25 * j)     # each shelf dog lights up
    put(T0 - BEAT, noise(.16, 7000, 18, 51, 800), .08); put(T0 - BEAT / 2, noise(.16, 7000, 18, 52, 800), .1)
    # --- the groove 1936 -> 2025 (+ 2 ending bars), from the shared plan GROOVE_EV ---
    def kick2(v):
        n = int(.42 * SR); tt = np.arange(n) / SR
        body = np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-tt * 28)) / SR) * np.exp(-tt * 7.5)
        click = lowpass(np.random.RandomState(7).randn(n), 3500) * np.exp(-tt * 300)
        return v * .34 * (body + .25 * click)
    def snare2(v, seed):
        n = int(.25 * SR); tt = np.arange(n) / SR
        tone = np.sin(2 * np.pi * 185 * tt) * np.exp(-tt * 30) + .5 * np.sin(2 * np.pi * 330 * tt) * np.exp(-tt * 40)
        nz = highpass(lowpass(np.random.RandomState(seed).randn(n), 8000), 1200) * np.exp(-tt * 17)
        return v * .16 * (.7 * tone + nz)
    def rim(v):
        n = int(.06 * SR); tt = np.arange(n) / SR
        return v * .2 * (np.sin(2 * np.pi * 1700 * tt) + .6 * np.sin(2 * np.pi * 820 * tt)) * np.exp(-tt * 90)
    def hat2(v, seed, open_=False):
        d_ = .28 if open_ else .045
        return v * .075 * noise(d_, 12000, 9 if open_ else 110, seed, 7500)
    def tom(v, m):
        n = int(.3 * SR); tt = np.arange(n) / SR; f = mtof(m)
        return v * .3 * np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * np.exp(-tt * 25))) / SR) * np.exp(-tt * 9)
    def bass2(m, d_, v):
        f = mtof(m); n = int(d_ * SR); tt = np.arange(n) / SR
        body = lowpass(sq(f, d_, .5), 700 + 900 * v) + 1.2 * np.sin(2 * np.pi * f * tt)
        return v * .085 * body * np.minimum(1, tt / .004) * np.exp(-tt / max(.12, d_ * .8)) * np.clip((d_ - tt) / .02, 0, 1)
    def keys(chd, d_, v):
        n = int(max(d_, .12) * SR); tt = np.arange(n) / SR; out = np.zeros(n)
        for m in chd:
            f = mtof(m); out += np.sin(2*np.pi*f*tt + .6*np.sin(2*np.pi*f*tt)*np.exp(-tt/.1)) + .15*np.sin(2*np.pi*2*f*tt)
        return v * .028 * out * np.minimum(1, tt / .004) * np.exp(-tt / .3) * np.clip((n / SR - tt) / .03, 0, 1)
    def squeeze(chd, d_, v):
        return v * .03 * sum(accordion(mtof(m), d_) for m in chd)
    def bed(chd, d_, v):
        n = int(d_ * SR); tt = np.arange(n) / SR
        saw = sum(2 * ((mtof(m) * dd * tt) % 1) - 1 for m in chd for dd in (.996, 1.004))
        return v * .016 * lowpass(saw, 1400, 2) * np.minimum(1, tt / .25) * np.clip((d_ - tt) / .3, 0, 1)
    for q, (t, kind, kw) in enumerate(GROOVE_EV):
        v = kw.get("v", .5)
        if kind == "kick": put(t, kick2(v))
        elif kind == "snare": put(t, snare2(v, 2000 + q), pan=.05)
        elif kind == "ghost": put(t, .35 * snare2(v, 2000 + q), pan=.05)
        elif kind == "rim": put(t, rim(v), pan=.15)
        elif kind == "hat": put(t, hat2(v, 3000 + q), pan=-.25)
        elif kind == "ohat": put(t, hat2(v, 3000 + q, True), pan=-.25)
        elif kind == "tom": put(t, tom(v, kw["m"]), pan=(kw["m"] - 46) / 14)
        elif kind == "bass": put(t, bass2(kw["m"], kw["d"], v))
        elif kind == "comp": put(t, keys(kw["ch"], kw["d"], v), pan=-.2)
        elif kind == "alberti": put(t, .3 * harpsi(mtof(kw["m"]), kw["d"]) * v * .25, pan=-.4)
        elif kind == "squeeze": put(t, squeeze(kw["ch"], kw["d"], v), pan=-.3)
        elif kind == "bed": put(t, bed(kw["ch"], kw["d"], v), pan=0)
    # --- curve -> arrangement: 10+ years on the throne adds a counter-arpeggio (as before) ---
    for k_, b in enumerate(beat_list()):
        if b >= T_DROP or in_break(b): continue
        if reign_len_at(b) >= 11:
            ch = chord_at(b)
            for q in range(2):
                m = deg(ch, (k_ * 2 + q) % 4, 12)
                put(b + q * BEAT / 2 + BEAT / 4, .02 * lowpass(sq(mtof(m), .08, .125), 3200) * env(int(.08 * SR), .002, .05), pan=-.45)
    # --- data voices: one note (or a few) per year, in the reigning breed's timbre ---
    for y, _ in ROWS:
        kk, notes = note_for(y); fn, g, pan = VOICE[kk]; t = tyr(y)
        rs = reign_at(y)[1]; changed = (rs == y and y > Y0Y)
        for q, (off, du, m) in enumerate(notes):
            gg = g * (1.25 if (kk == "cocker" and rs == 1983) else 1.0) * (1.0 if q == 0 else .75)
            if y == 1982: gg *= .7
            put(t + off * BEAT, gg * fn(mtof(m), du * BEAT), pan=pan)
        if changed:
            ch = chord_at(t)
            put(t, .09 * bell(mtof(ch[0] + 24)), pan=.3); put(t, noise(1.2, 9000, 3.5, y, 3000), .045)
            put(t + BEAT / 2, .22 * woof(y)); put(t + BEAT * 3 / 4, .16 * woof(y + 1))
            fanfare(t + BEAT / 4, ch)
        ry = y - rs + 1
        if ry > 1 and ry % 10 == 1 and t < T_DROP:                        # decade fill: "10 more years"
            for j in range(4):
                put(t - BEAT + j * BEAT / 4, noise(.07, 6000 + 600 * j, 30, 5000 + y * 4 + j, 600), .05 + .015 * j)
            put(t, .03 * bell(mtof(chord_at(t)[0] + 24), .8))
    # --- ghost of the cocker's phrase while it is gone (10 and 20 years without it) ---
    for gy in (1962, 1972):
        for j, i in enumerate(PHRASE[:4]):
            t = tyr(gy) + j * BEAT + BEAT / 2; ch = chord_at(t)
            put(t, .05 * marimba(mtof(deg(ch, i) + 12), .5), pan=-.6)
    # --- the break: 1982 then one silent beat, a single far marimba note asks the question ---
    put(T_PAUSE, .06 * marimba(mtof(65 + 12), .5), pan=-.5)
    # --- 1983 the comeback: crash + kick ---
    put(tyr(1983), noise(2.0, 11000, 1.8, 83, 4000), .08); put(tyr(1983), kick(.32))
    # --- drop 2025: crash, accordion + marimba arpeggio over the 2 ending bars, final chord ---
    put(T_DROP, noise(2.4, 11000, 1.6, 77, 4000), .09); put(T_DROP, kick(.34))
    arp = [0, 7, 12, 19]
    for j in range(16):
        t = T_DROP + BEAT / 2 + j * BEAT / 2; ch = chord_at(t)
        m = ch[0] + arp[j % 4]
        put(t, .10 * (1 - j / 30) * (marimba(mtof(m), .3) if j % 2 else accordion(mtof(m - 12), .2)), pan=(.3 if j % 2 else -.3))
    n = int(3.6 * SR); t = np.arange(n) / SR
    fin = sum(lowpass(sq(mtof(m), 3.6, .25), 2200) for m in FINAL) * env(n, .005, 1.2)
    put(T_END, .045 * fin); put(T_END, .08 * bell(mtof(FINAL[-1])), pan=.2); put(T_END + BEAT / 2, .2 * woof(5))
    def reverb(x, mix=.18, size=.7):
        out = x.copy()
        for dl, g in [(.083, .5), (.127, .42), (.191, .35), (.263, .28), (.347, .22), (.461, .16), (.613, .11), (.83, .07)]:
            nn = int(dl * size * SR); out[nn:] += g * .6 * x[:-nn]
        return (1 - mix) * x + mix * np.stack([lowpass(out[:, q], 5000) for q in (0, 1)], 1)
    L = reverb(L)
    L = L / (np.max(np.abs(L)) + 1e-9); L = np.tanh(1.6 * L) / np.tanh(1.6)
    tt = np.arange(len(L)) / SR; L *= np.clip((TOTAL - tt) / 1.2, 0, 1)[:, None]
    L = L[:int(TOTAL * SR)]
    L = L / (np.max(np.abs(L)) + 1e-9) * .89
    wavfile.write(path, SR, (L * 32767).astype(np.int16)); print(path, round(len(L) / SR, 2), "s")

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
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "sprites":
        im = Image.new("RGB", (DW * 5 * 4 + 40, DH * 4 + 8), WALL)
        for i, k in enumerate(ORDER):
            sp = SPR[k].resize((DW * 4, DH * 4), Image.NEAREST); im.paste(sp, (i * (DW * 4 + 8), 4), sp)
        im.save(f"{out}/sprites.png")
    elif mode == "info":
        print(round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES}, "drop", round(T_DROP, 2), "1983 at", round(tyr(1983), 2))
        print([(k, s, e, round(tyr(s), 2)) for k, s, e in REIGNS])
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
