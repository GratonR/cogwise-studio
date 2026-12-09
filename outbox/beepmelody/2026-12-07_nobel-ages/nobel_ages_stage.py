"""BEEPMELODY — THE YOUNGEST WAS 17. THE OLDEST, 97.  ·  step-3 rework (Guillaume, 8 Dec: « Pas des points pas de graphs »)
Same data, same music, same timeline as nobel_ages.py; only the picture changes: no dots, no chart.

Scene: the Nobel stage. Each note = one laureate who pops onto the stage (1 pixel person = 1 laureate, jacket in the
colour of the discipline, age above the head). The look follows the age: dark hair when young, grey from 65, white
hair + cane from 80. Each year (1 beat) the stage fills with that year's laureates. Two pedestals: YOUNGEST (left)
and OLDEST (right): a new record holder jumps onto its pedestal ("NEW YOUNGEST!" / "NEW OLDEST!").
Below the stage: the typical (median) age of the decade, as a big number.

    python3 nobel_ages_stage.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
    NOBEL_PAL=light -> light variant
"""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nobel_ages import *            # data, timeline, EV (music), hud, banner, legend, render, audio
import nobel_ages as NB
from v2 import text, ease, lerp, AW, AH

LIGHT = NB.PAL == "light"
if LIGHT:
    WALL0, WALL1, PLEAT = (206, 222, 240), (178, 198, 226), (192, 210, 234)
    FLOOR, FLOOR2, EDGE, PIT = (214, 176, 120), (198, 160, 106), (150, 110, 70), (246, 242, 230)
    MEDAL, MEDAL2 = (220, 160, 40), (244, 200, 90)
    SUIT_LEG = (60, 60, 80)
else:
    WALL0, WALL1, PLEAT = (20, 34, 86), (12, 20, 56), (28, 44, 104)
    FLOOR, FLOOR2, EDGE, PIT = (120, 84, 52), (104, 72, 44), (70, 48, 30), NB.BG
    MEDAL, MEDAL2 = (220, 170, 50), (255, 214, 100)
    SUIT_LEG = (40, 40, 56)
SKINS = [(240, 200, 170), (226, 180, 140), (198, 146, 104), (150, 102, 70), (110, 74, 50)]
HAIR_YOUNG = [(60, 40, 30), (40, 34, 30), (90, 62, 36)]
GREY, WHITE = (150, 150, 158), (240, 240, 244)

WALL_Y0, STAGE_Y, FRONT_Y, PIT_Y = 68, 168, 198, 210
FEET = 192
PED_W, PED_TOP = 30, 150
PL = (3, 3 + PED_W)                 # left pedestal x-range (youngest)
PR = (AW - 3 - PED_W, AW - 3)       # right pedestal (oldest)
CX0, CX1 = PL[1] + 6, PR[0] - 6     # centre stage, between pedestals

def skin(i): return SKINS[1]      # one neutral tone for all: no guessing about real people
def hair(i, a):
    if a >= 80: return WHITE
    if a >= 65: return GREY
    if a >= 55 and random.Random(i).random() < 0.5: return GREY
    return HAIR_YOUNG[random.Random(i * 3 + 1).randrange(len(HAIR_YOUNG))]

def person(d, x, y, i, scale_up=0):
    """pixel laureate, feet at (x, y), 6 px wide; look follows the age"""
    r = NB.ROWS[i]; a = r["age"]; col = NB.CCOL[r["category"]]
    old = a >= 80; lean = 1 if old else 0; h = 0 if old else 1          # the old ones stoop a little
    d.rectangle([x + 1, y - 5, x + 2, y], fill=SUIT_LEG); d.rectangle([x + 4, y - 5, x + 5, y], fill=SUIT_LEG)
    d.rectangle([x, y - 13 - h, x + 6, y - 6], fill=col)                  # jacket = discipline colour
    d.rectangle([x + 3, y - 13 - h, x + 3, y - 9], fill=(255, 255, 255) if not LIGHT else (250, 250, 250))
    d.rectangle([x + 2, y - 9, x + 4, y - 8], fill=MEDAL2)                # the medal
    hx = x + 1 + lean; hy = y - 18 - h
    d.rectangle([hx, hy, hx + 4, hy + 4], fill=skin(i))
    hc = hair(i, a)
    d.rectangle([hx, hy - 1, hx + 4, hy], fill=hc)
    if a < 80: d.rectangle([hx, hy + 1, hx, hy + 2], fill=hc)
    else: d.point((hx + 4, hy + 1), fill=hc)
    d.point((hx + 1, hy + 2), fill=(30, 30, 40)); d.point((hx + 3, hy + 2), fill=(30, 30, 40))
    if a < 30: d.point((hx + 2, hy + 3), fill=(200, 90, 90))               # a grin for the very young
    if old:                                                                # cane
        d.line([x + 7, y - 8, x + 7, y], fill=(150, 100, 50)); d.point((x + 6, y - 8), fill=(150, 100, 50))

def person2(img, x, y, i):
    """same laureate at 2x (champions on the pedestals), feet centred at (x, y)"""
    tmp = Image.new("RGBA", (10, 22), (0, 0, 0, 0)); person(ImageDraw.Draw(tmp), 1, 21, i)
    big = tmp.resize((20, 44), Image.NEAREST); img.paste(big, (int(x) - 9, int(y) - 43), big)

def stage_bg(d, T, dark=False):
    for y in range(WALL_Y0, STAGE_Y):
        f = (y - WALL_Y0) / (STAGE_Y - WALL_Y0)
        d.line([0, y, AW, y], fill=tuple(int(WALL0[k] + (WALL1[k] - WALL0[k]) * f) for k in range(3)))
    for x in range(4, AW, 9): d.line([x, WALL_Y0, x, STAGE_Y - 1], fill=PLEAT)
    # the big medal on the back wall
    mx, my, R = AW // 2, 118, 17
    d.ellipse([mx - R, my - R, mx + R, my + R], fill=MEDAL); d.ellipse([mx - R + 3, my - R + 3, mx + R - 3, my + R - 3], fill=MEDAL2)
    d.ellipse([mx - 6, my - 9, mx + 6, my + 5], fill=MEDAL)                 # a profile-less head, just a disc
    for k in range(-1, 2, 2):
        for j in range(5):
            d.point((mx + k * (R - 5 + j // 2), my + 6 + j), fill=MEDAL)
    # floor
    d.rectangle([0, STAGE_Y, AW, FRONT_Y], fill=FLOOR)
    for y in range(STAGE_Y + 3, FRONT_Y, 5): d.line([0, y, AW, y], fill=FLOOR2)
    d.rectangle([0, FRONT_Y, AW, PIT_Y], fill=EDGE)
    # flowers along the edge of the stage (as in Stockholm)
    rng = random.Random(11)
    for x in range(0, AW, 3):
        d.rectangle([x, FRONT_Y - 2, x + 1, FRONT_Y - 1], fill=(60, 140, 70))
        if rng.random() < 0.7: d.point((x + rng.randrange(2), FRONT_Y - 3), fill=rng.choice([(230, 60, 70), (250, 210, 80), (255, 255, 255)]))
    d.rectangle([0, PIT_Y, AW, 300], fill=PIT)
    # pedestals
    for (x0, x1), col in ((PL, NB.YNGC), (PR, NB.OLDC)):
        d.rectangle([x0, PED_TOP, x1, FRONT_Y - 3], fill=NB.PANEL if not LIGHT else (255, 252, 244))
        d.rectangle([x0, PED_TOP, x1, PED_TOP + 1], fill=col); d.rectangle([x0, PED_TOP, x0, FRONT_Y - 3], fill=col)
        d.rectangle([x1, PED_TOP, x1, FRONT_Y - 3], fill=col)

def spotlight(img, x, y_top, y_bot, w0, w1, k):
    if k <= 0: return img
    a = np.array(img).astype(np.float32); m = np.zeros(a.shape[:2], np.float32)
    for y in range(max(0, int(y_top)), min(AH, int(y_bot))):
        f = (y - y_top) / max(1, y_bot - y_top); w = w0 + (w1 - w0) * f
        m[y, max(0, int(x - w)):min(AW, int(x + w) + 1)] = 1
    a = a + m[..., None] * (255 - a) * 0.28 * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

DEC_MED = {}
for dec in range(1900, 2030, 10):
    w = [r["age"] for r in NB.ROWS if dec <= r["year"] < dec + 10]
    if w: DEC_MED[dec] = int(round(float(np.median(w))))
assert DEC_MED[1900] == 58 and DEC_MED[2020] == 70, DEC_MED

def year_now(T): return min(NB.Y1, NB.Y0 + int(max(0, T - NB.year_t(NB.Y0)) / NB.BEAT))

def draw_scene(c, T, dim=0.0):
    img = Image.new("RGB", (AW, AH), NB.BG); d = ImageDraw.Draw(img); W = c.t
    stage_bg(d, T)
    yr = year_now(T)
    played = NB.year_t(NB.Y0) <= T <= NB.T_END + NB.HOLD_B * NB.BEAT
    labels = []
    # champions on their pedestals
    sc = NB.score_at(T)
    jumps = []; champs = []
    if sc:
        yg, og, iy, io = sc
        for idx, (x0, x1) in ((iy, PL), (io, PR)):
            a = T - NB.RT[idx]; j = 0
            if idx in NB.REC and 0 <= a < 0.5: j = int(6 * math.sin(min(1, a / 0.5) * math.pi)); jumps.append((x0 + x1) / 2)
            champs.append(((x0 + x1) / 2, PED_TOP - j, idx))
    # this year's laureates on stage, popping in on their note
    if played and T >= NB.year_t(NB.Y0):
        ii = [i for i in NB.by_year.get(yr, []) if NB.RT[i] <= T + 1e-6] if T < NB.T_END else []
        if T >= NB.T_END and T < NB.T_END + NB.HOLD_B * NB.BEAT:
            ii = list(NB.by_year.get(NB.Y1, []))
        n = len(ii)
        if n:
            pitch = min(12.0, (CX1 - CX0 - 7) / max(1, n - 1)) if n > 1 else 0
            x_start = (CX0 + CX1) / 2 - (pitch * (n - 1) + 7) / 2
            for k, i in enumerate(sorted(ii, key=lambda j: (NB.RT[j], j))):
                x = int(round(x_start + k * pitch)); a = T - NB.RT[i]
                drop = 1 - ease(min(1, a / 0.10)) if a >= 0 else 1
                yy = int(FEET - 30 * drop)
                person(d, x, yy, i)
                labels.append((x * 2 + 7, (yy - 21 - (6 if (n > 8 and k % 2) else 0)) * 2 - 14, i, a))
    if dim:
        a_ = np.array(img).astype(np.float32); a_ = a_ * (1 - dim) + np.array(NB.BG) * dim
        img = Image.fromarray(a_.astype(np.uint8))
    for (xx, yy, idx) in champs: person2(img, xx, yy, idx)
    # spotlights on fresh records
    for xm in jumps: img = spotlight(img, xm, WALL_Y0, FRONT_Y - 3, 3, 16, 1.0)
    c.art = img; c.a = ImageDraw.Draw(img)
    # text layer: ages above heads, pedestal plates, typical age
    for (tx, ty, i, a) in labels:
        r = NB.ROWS[i]; col = NB.CCOL[r["category"]] if a < 0.25 else NB.INK
        text(W, tx, ty, str(r["age"]), fill=col, align="c")
    if sc and not dim:
        yg, og, iy, io = sc
        for (x0, x1), lab, val, col in ((PL, "YOUNGEST", yg, NB.YNGC), (PR, "OLDEST", og, NB.OLDC)):
            cx = (x0 + x1)  # in text px (x2 /2)
            text(W, cx, PED_TOP * 2 + 6, lab, fill=col, align="c")
            text(W, cx, PED_TOP * 2 + 24, str(val), size=40, fill=col, align="c")
    if played and not dim:
        dec = (yr // 10) * 10
        if dec in DEC_MED:
            text(W, 180, PIT_Y * 2 + 10, f"TYPICAL AGE · {dec}s", fill=NB.INK2, align="c")
            text(W, 180, PIT_Y * 2 + 30, str(DEC_MED[dec]), size=40, fill=NB.GOLD, align="c")
            text(W, 180, PIT_Y * 2 + 70, "(MEDIAN)", fill=NB.INK2, align="c")

NB.draw_scene = draw_scene              # frame_ctx() in nobel_ages picks it up

if __name__ == "__main__":
    NB.__name__  # noqa
    import runpy
    sys.argv[0] = os.path.join(HERE, "nobel_ages.py")
    mode = sys.argv[1]
    # reuse nobel_ages' CLI with the patched scene
    exec(compile(open(os.path.join(HERE, "nobel_ages.py"), encoding="utf-8").read().split('if __name__ == "__main__":', 1)[1]
                 .replace("\n    ", "\n"), "nobel_cli", "exec"), {**NB.__dict__, "draw_scene": draw_scene})
