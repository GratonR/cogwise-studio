"""BEEPMELODY — US roads: one death every ... miles, 1921 -> 2025  (us-roads)
Pitch v-v-20261129-0440-5, co-pilot mode. Title: « In 1921, every 4 million miles killed someone ».
Data: us_roads.csv = NHTSA CDAN « Motor Vehicle Traffic Fatalities and Fatality Rates, 1899-2024 », cross-checked with
FHWA Highway Statistics table FI-200; 2025 = NHTSA early estimate (DOT HS 813 800 / 813 829), shown « EST. ».
Milestones: us_roads_milestones.csv (2 sources each where available).

Scene (DA claire, like « The Race to the Sky »): a pixel car drives a sunny US road. One roadside post per year passes the car
on the beat (= one beep). The big counter on top is the anomaly: « 1 DEATH EVERY 6.7 MILLION KM · 4.2 MILLION MILES »
and it grows to 149 M km (2014, record low). The car changes with the decades (cosmetic, no model named). Safety milestones
pin a badge under the road. Small log graph at the bottom.

REWORK r1 (2 Dec, Guillaume: « not grave / rhythmic enough; show the vehicles changing; big infrastructure/product advances
as yardsticks on the graph »): music = « Moteur » (decision-us-roads-r1): 100 BPM, Em - C - Am - B, motor bass in 16ths,
kick 4/4 + claps, brassy synth = one year, low brass chord = milestone, big drop = one-beat cut then crash (us_roads_audio.py).
Visuals r1: 6 clearly different cars (1921 tourer, 1946 finned sedan, 1964 muscle car, 1980 boxy sedan, 1997 SUV, 2015 EV),
the new car pushes the old one off screen with a tag; milestones (incl. 1956 Interstates) = coloured yardstick lines on the graph.

    python3 us_roads.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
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
PALETTE = os.environ.get("ROADS_PAL", "sunset")       # sunset (chosen at step 3, 2 Dec) | day

# ================= data =================
ROWS = [r for r in csv.DictReader(open(os.path.join(HERE, "us_roads.csv"))) if r["date"].isdigit()]
YEARS = [int(r["date"]) for r in ROWS]
RATE = {int(r["date"]): float(r["value"]) for r in ROWS}
DEATHS = {int(r["date"]): int(r["deaths"]) for r in ROWS}
EST = {int(r["date"]) for r in ROWS if "estimate" in r["kind"]}
Y0Y, Y1Y = YEARS[0], YEARS[-1]
assert (Y0Y, Y1Y, len(YEARS)) == (1921, 2025, 105) and EST == {2025}
MIL = [(int(r["year"]), r["label"]) for r in csv.DictReader(open(os.path.join(HERE, "us_roads_milestones.csv")))]
KM = 1.609344
def mi_per_death(y): return 100.0 / RATE[y]               # million miles
REC_Y = min(RATE, key=RATE.get)
assert REC_Y == 2014 and RATE[REC_Y] == 1.08
assert max(DEATHS, key=DEATHS.get) == 1972 and DEATHS[1972] == 54589
LMAX, LMIN = math.log(max(RATE.values())), math.log(min(RATE.values()))
def level(v): return (LMAX - math.log(v)) / (LMAX - LMIN)  # 0 = 1921, 1 = 2014
def drop(y): return (RATE[y - 1] - RATE[y]) / RATE[y - 1] if y > Y0Y else 0.0
BIGDROP = [y for y in YEARS if drop(y) > .08]
RISE = [y for y in YEARS if drop(y) < -.08]                # 1943, 2020

# ================= clock =================
BPM = 100; BEAT = 60 / BPM; BAR = 4 * BEAT                  # one year = one beat
T0 = BAR                                                   # 1921 on the downbeat of bar 2
def tyr(y): return T0 + (y - Y0Y) * BEAT
T_REC = tyr(REC_Y)
T_LAST = tyr(Y1Y)
T_END = T_LAST + BAR
OUTRO = 3.0
TOTAL = T_END + OUTRO
def year_at(T):
    if T < T0: return Y0Y
    return min(Y1Y, Y0Y + int((T - T0 + 1e-6) // BEAT))
CUTS = [0, T0, tyr(1946), tyr(1970), tyr(1995), T_END, TOTAL]
NAMES = ["intro", "a", "b", "c", "d", "outro"]
START = {n: CUTS[k] for k, n in enumerate(NAMES)}
DUR = {n: CUTS[k + 1] - CUTS[k] for k, n in enumerate(NAMES)}

# ================= palette =================
if PALETTE == "dusk":
    SKY0, SKY1 = (70, 58, 110), (196, 110, 104)
    HILL1, HILL2 = (64, 50, 86), (92, 64, 96)
    GRASS, GRASS2 = (74, 78, 62), (58, 62, 50)
    SUN = (255, 170, 110)
elif PALETTE == "sunset":
    SKY0, SKY1 = (255, 178, 120), (255, 226, 170)
    HILL1, HILL2 = (170, 104, 120), (206, 128, 110)
    GRASS, GRASS2 = (150, 140, 70), (122, 116, 58)
    SUN = (255, 244, 200)
else:
    SKY0, SKY1 = (120, 190, 240), (204, 232, 250)
    HILL1, HILL2 = (122, 176, 128), (92, 156, 104)
    GRASS, GRASS2 = (120, 186, 92), (98, 160, 74)
    SUN = (255, 236, 140)
ROAD, ROAD2, LINE = (88, 90, 100), (70, 72, 82), (250, 222, 90)
CLOUD = (255, 255, 255)
INK, INK2 = (44, 44, 60), (110, 110, 130)
CREAM, WHITE = (255, 250, 238), (255, 255, 255)
HUDBG, HUDINK, HUDINK2 = CREAM, INK, INK2
ACC = (226, 92, 62)            # deaths / red accents
GOOD = (40, 150, 110)          # safer
GOLD = (226, 170, 40)
BLUE = (58, 110, 196)
FRAME = SKY1
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))

# ================= layout (art px; text layer = x2) =================
PANEL_Y1 = 70            # counter panel bottom (art)
HORIZON = 146
ROAD_Y0, ROAD_Y1 = 178, 228
BADGE_Y = 236            # art; badges row 236..250
CAR_X = 22               # car top-left (art px)
SPEED = 112.0            # art px per second (posts are 55 px apart)
HIT_X = CAR_X + 84       # a post « hits » the car's nose on its beat

# ================= car sprites (native art px, facing right, 46 x 22, ground = 21) =================
CW, CH = 46, 22
OUTL = (36, 34, 44, 255)
def _car(era):
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    K = (30, 30, 36, 255); G = (186, 226, 246, 255); CH_ = (210, 212, 220, 255)
    def R(*b, c): d.rectangle(b, fill=c)
    def P(pts, c): d.polygon(pts, fill=c)
    def wheels(xs, r=4, hub=CH_, y=17):
        for cx in xs:
            d.ellipse([cx - r, y - r, cx + r, y + r], fill=K); d.ellipse([cx - r + 2, y - r + 2, cx + r - 2, y + r - 2], fill=hub)
    LAMP = (255, 240, 160, 255)
    if era == 0:      # 1921: tall black tourer, upright windshield, spoked wheels, running board
        B, B2 = (40, 40, 48, 255), (70, 70, 84, 255)
        R(6, 10, 40, 16, c=B); R(28, 6, 40, 11, c=B)
        R(10, 1, 24, 2, c=B); R(10, 2, 11, 10, c=B); R(23, 2, 24, 10, c=B)
        R(12, 3, 22, 9, c=G); R(25, 3, 26, 9, c=G)
        R(40, 8, 42, 15, c=CH_); R(6, 15, 42, 16, c=B2); R(41, 6, 43, 7, c=LAMP)
        for cx in (12, 35):
            d.ellipse([cx - 5, 12, cx + 5, 21], fill=K); d.ellipse([cx - 3, 14, cx + 3, 19], fill=(200, 196, 180, 255))
            d.line([cx - 3, 16, cx + 3, 16], fill=K); d.line([cx, 13, cx, 19], fill=K)
    elif era == 1:    # 1946: rounded two-tone sedan with tail fins and chrome
        B, B2 = (98, 200, 186, 255), (240, 244, 236, 255)
        d.rounded_rectangle([3, 9, 44, 17], 4, fill=B)
        P([(1, 4), (3, 4), (9, 10), (2, 11)], B)                      # tail fin
        P([(12, 9), (16, 3), (30, 3), (35, 9)], B2)
        P([(15, 9), (18, 5), (23, 5), (23, 9)], G); P([(25, 9), (25, 5), (29, 5), (32, 9)], G)
        R(3, 13, 44, 13, c=CH_); R(41, 15, 45, 16, c=CH_); R(42, 10, 44, 11, c=LAMP); R(1, 6, 2, 8, c=(240, 70, 70, 255))
        wheels((11, 35), 4)
    elif era == 2:    # 1964: long low muscle car, hood scoop, racing stripes, fat rear tyres
        B, S = (204, 40, 40, 255), (250, 250, 250, 255)
        R(0, 10, 45, 17, c=B)
        P([(12, 10), (17, 4), (27, 4), (34, 10)], B)                  # fastback roof
        P([(16, 10), (19, 6), (26, 6), (30, 10)], G)
        R(36, 8, 41, 9, c=(30, 30, 36, 255))                           # hood scoop
        R(0, 12, 45, 12, c=S); R(0, 14, 45, 14, c=S)                   # stripes
        R(0, 8, 4, 9, c=B); R(44, 11, 45, 12, c=LAMP)                  # spoiler + lamp
        wheels((9,), 5, (200, 200, 210, 255), 16); wheels((36,), 4)
    elif era == 3:    # 1980: long boxy sedan, vinyl roof, square lamps, bumpers
        B, B2 = (196, 150, 90, 255), (110, 70, 40, 255)
        R(1, 9, 45, 17, c=B)
        P([(11, 9), (13, 3), (31, 3), (34, 9)], B2)
        R(14, 5, 21, 9, c=G); R(24, 5, 31, 9, c=G)
        R(1, 13, 45, 13, c=(150, 105, 60, 255)); R(43, 10, 45, 12, c=LAMP); R(0, 16, 46, 17, c=CH_)
        wheels((10, 36), 4)
    elif era == 4:    # 1997: tall boxy SUV, roof rack, spare wheel, high clearance
        B, B2 = (52, 110, 70, 255), (34, 80, 50, 255)
        R(3, 2, 42, 15, c=B); R(42, 7, 45, 15, c=B)
        R(5, 0, 38, 0, c=(40, 40, 48, 255)); R(8, 1, 8, 1, c=K); R(34, 1, 34, 1, c=K)   # roof rack
        R(6, 4, 15, 8, c=G); R(17, 4, 27, 8, c=G); R(29, 4, 39, 8, c=G)
        R(3, 12, 45, 13, c=B2); R(44, 9, 45, 10, c=LAMP)
        d.ellipse([0, 6, 5, 13], fill=K)                                  # spare wheel
        wheels((11, 36), 5, (170, 170, 180, 255), 16)
    else:             # 2015: sleek EV, smooth roof curve, light strip, aero wheels
        B, B2 = (226, 232, 240, 255), (60, 140, 230, 255)
        d.rounded_rectangle([1, 9, 45, 17], 4, fill=B)
        d.pieslice([6, 2, 42, 22], 180, 360, fill=B)
        P([(13, 9), (18, 4), (30, 4), (37, 9)], (40, 60, 90, 255))     # panoramic glass
        R(2, 14, 44, 14, c=B2); R(41, 11, 45, 11, c=(160, 230, 255, 255)); R(1, 11, 2, 12, c=(255, 60, 80, 255))
        wheels((11, 35), 4, (120, 200, 255, 255))
    a = np.array(im); al = a[..., 3] > 0
    ring = np.zeros_like(al)
    ring[1:, :] |= al[:-1, :]; ring[:-1, :] |= al[1:, :]; ring[:, 1:] |= al[:, :-1]; ring[:, :-1] |= al[:, 1:]
    ring &= ~al; a[ring] = OUTL
    return Image.fromarray(a)
CARS = [_car(e) for e in range(6)]
CARS2 = [c.resize((CW * 2, CH * 2), Image.NEAREST) for c in CARS]
ERA_START = [1921, 1946, 1964, 1980, 1997, 2015]
ERA_TAG = ["1920S TOURER", "1950S FINS", "1960S MUSCLE CAR", "1980S BOXY SEDAN", "1990S SUV BOOM", "2010S ELECTRIC"]
def era_of(y): return max(i for i, s in enumerate(ERA_START) if y >= s)

# ================= badges (one per milestone; text + colour) =================
PURP = (128, 84, 176)
# yardsticks on the graph: short label, colour, label row (staggered so nothing overlaps)
GMIL = {1956: ("HWYS", PURP, 0), 1968: ("BELTS", BLUE, 1), 1970: ("NHTSA", INK, 2), 1974: ("55 MPH", GOLD, 0),
        1984: ("BELT LAW", BLUE, 3), 1998: ("AIRBAGS", ACC, 1), 2012: ("ESC", GOOD, 2)}
assert sorted(GMIL) == [y for y, _ in MIL]
BANNER_MIL = {1956: ("1956: INTERSTATE HIGHWAYS", "66,000 KM · 41,000 MI OF FREEWAYS"),
              1968: ("1968: SEAT BELTS", "REQUIRED IN NEW CARS"),
              1970: ("1970: NHTSA", "FEDERAL ROAD SAFETY AGENCY"),
              1974: ("1974: 55 MPH LIMIT", "NATIONWIDE · RATE -14% IN ONE YEAR"),
              1984: ("1984: FIRST BELT LAW", "NEW YORK · + DRINKING AGE 21 ACT"),
              1998: ("1998: AIRBAGS", "IN EVERY NEW CAR"),
              2012: ("2012: STABILITY CONTROL", "IN EVERY NEW CAR")}
assert round(100 * drop(1974)) == 14

def beat_phase(T): return ((T - T0) / BEAT) % 1.0 if T >= T0 else (T / BEAT) % 1.0
def since_year(T):
    """seconds since the current year's beat"""
    return T - tyr(year_at(T)) if T >= T0 else 99

# ================= scene =================
def draw_scene(img, T):
    d = ImageDraw.Draw(img)
    yi = year_at(T)
    # sky gradient
    for y in range(PANEL_Y1, HORIZON + 1, 2):
        d.rectangle([0, y, AW, y + 1], fill=mixc(SKY0, SKY1, (y - PANEL_Y1) / (HORIZON - PANEL_Y1)))
    d.rectangle([0, 0, AW, PANEL_Y1], fill=SKY0)
    # sun
    d.ellipse([134, 92, 154, 112], fill=SUN)
    # clouds (slow parallax)
    for i, (cx0, cy, w) in enumerate([(20, 112, 26), (110, 120, 34), (190, 108, 22), (260, 124, 30)]):
        x = (cx0 - T * 4.0) % 280 - 50
        d.ellipse([x, cy, x + w, cy + 8], fill=CLOUD); d.ellipse([x + w * .25, cy - 4, x + w * .7, cy + 6], fill=CLOUD)
    # hills (2 parallax layers)
    for layer, (col, amp, base, sp, fr) in enumerate([(HILL1, 10, HORIZON - 4, 8.0, .045), (HILL2, 8, HORIZON + 8, 20.0, .07)]):
        off = T * sp
        pts = [(x, base - amp * (0.6 * math.sin((x + off) * fr) + 0.4 * math.sin((x + off) * fr * 2.3 + 1))) for x in range(0, AW + 4, 4)]
        d.polygon(pts + [(AW, ROAD_Y0), (0, ROAD_Y0)], fill=col)
    d.rectangle([0, HORIZON + 14, AW, ROAD_Y0], fill=GRASS)
    # roadside fence posts (fast)
    for k in range(-1, 12):
        x = (k * 18 - T * SPEED * .8) % (18 * 11) - 10
        d.rectangle([x, ROAD_Y0 - 7, x + 1, ROAD_Y0 - 1], fill=GRASS2)
    d.rectangle([0, ROAD_Y0 - 5, AW, ROAD_Y0 - 5], fill=GRASS2)
    # road
    d.rectangle([0, ROAD_Y0, AW, ROAD_Y1], fill=ROAD)
    d.rectangle([0, ROAD_Y0, AW, ROAD_Y0 + 1], fill=ROAD2); d.rectangle([0, ROAD_Y1 - 1, AW, ROAD_Y1], fill=ROAD2)
    off = (T * SPEED) % 24
    for k in range(-1, 10):
        x = k * 24 - off
        d.rectangle([x, (ROAD_Y0 + ROAD_Y1) // 2 - 1, x + 11, (ROAD_Y0 + ROAD_Y1) // 2], fill=LINE)
    d.rectangle([0, ROAD_Y1 + 1, AW, AH], fill=GRASS)
    # year posts: post of year y is at the car's nose on its beat
    if T >= T0 - 2:
        for y in range(max(Y0Y, yi - 2), min(Y1Y, yi + 3) + 1):
            x = HIT_X + (tyr(y) - T) * SPEED
            if -12 < x < AW + 12:
                a = T - tyr(y)
                hot = 0 <= a < .25
                d.rectangle([x, ROAD_Y0 - 16, x + 1, ROAD_Y0 - 2], fill=(120, 110, 100))
                col = WHITE if not hot else (GOOD if drop(y) > 0 else ACC)
                d.rectangle([x - 10, ROAD_Y0 - 26, x + 11, ROAD_Y0 - 16], fill=col)
                d.rectangle([x - 10, ROAD_Y0 - 26, x + 11, ROAD_Y0 - 26], fill=INK2)
    # car
    if T >= T0 - BEAT:
        e = era_of(yi)
        bob = -1 if beat_phase(T) < .2 else 0
        hop = 0
        sy = since_year(T)
        if yi in BIGDROP and sy < .35: hop = -int(round(5 * math.sin(math.pi * sy / .35)))
        cy = ROAD_Y1 - 8 - 2 * CH + 2 * (bob + hop)
        sp = CARS2[e]
        if yi in ERA_START[1:] and sy < .5:          # the new car pushes the old one off screen
            f = ease(sy / .5); old = CARS2[e - 1]
            img.paste(old, (int(CAR_X + f * (AW + 10)), cy), old)
            img.paste(sp, (int(lerp(-2 * CW - 6, CAR_X, f)), cy), sp)
        else:
            img.paste(sp, (CAR_X, cy), sp)
        # era change: dust puff
        if yi in ERA_START[1:] and sy < .5:
            rnd = random.Random(yi)
            for j in range(10):
                r = 3 + sy * rnd.uniform(14, 30); ang = rnd.uniform(math.pi * .6, math.pi * 1.4)
                d.ellipse([CAR_X + 4 + r * math.cos(ang), ROAD_Y1 - 14 + r * math.sin(ang) * .5,
                           CAR_X + 10 + r * math.cos(ang), ROAD_Y1 - 8 + r * math.sin(ang) * .5], fill=(236, 230, 214))
        # speed lines on a big drop (the safer leap)
        if yi in BIGDROP and sy < .5:
            for j in range(4):
                yy = cy + 8 + j * 7; L = int(22 * (1 - sy / .5))
                d.rectangle([CAR_X - 4 - L, yy, CAR_X - 4, yy], fill=WHITE)
    else:
        # intro: the car arrives from the left
        f = ease(T / (T0 - BEAT))
        x = int(lerp(-2 * CW - 4, CAR_X, f)); sp = CARS2[0]
        img.paste(sp, (x, ROAD_Y1 - 8 - 2 * CH), sp)
    return img

def post_text(c, T):
    W = c.t; yi = year_at(T)
    if T < T0 - 2: return
    for y in range(max(Y0Y, yi - 2), min(Y1Y, yi + 3) + 1):
        x = HIT_X + (tyr(y) - T) * SPEED
        if -12 < x < AW + 12:
            a = T - tyr(y); hot = 0 <= a < .25
            text(W, 2 * x + 1, 2 * (ROAD_Y0 - 26) + 2, str(y), fill=WHITE if hot else INK, align="c")

def era_tag(c, T):
    """the car's era, tagged above the car; flashes when a new car arrives"""
    W = c.t
    if T < T0: return
    yi = year_at(T); e = era_of(yi); tag = ERA_TAG[e]; a = T - tyr(ERA_START[e])
    pop = e > 0 and 0 <= a < 1.2
    w = 8 * len(tag) + 12; x0, y0 = 2 * CAR_X, 326
    W.rectangle([x0, y0, x0 + w, y0 + 18], fill=GOLD if pop else HUDBG)
    text(W, x0 + 6, y0 - 1, tag, fill=INK if pop else HUDINK2)

def fmt_m(x):
    return f"{x:.0f}" if x >= 100 else f"{x:.1f}"

def counter(c, T):
    W = c.t
    yi = year_at(T)
    W.rectangle([16, 46, 344, 2 * PANEL_Y1 - 4], fill=HUDBG); W.rectangle([16, 46, 344, 47], fill=ACC)
    mi = mi_per_death(yi); km = mi * KM
    sy = since_year(T)
    pop = T >= T0 and sy < .18
    text(W, 180, 49, "1 DEATH EVERY", fill=HUDINK2, align="c")
    text(W, 180, 66, f"{fmt_m(km)} MILLION KM", size=40, fill=(GOOD if (pop and drop(yi) > 0) else (ACC if pop else HUDINK)), align="c")
    text(W, 180, 100, f"{fmt_m(mi)} MILLION MILES", fill=HUDINK, align="c")
    est = " (EST.)" if yi in EST else ""
    if T >= T0:
        text(W, 180, 116, f"{DEATHS[yi]:,} DEATHS IN {yi}{est}", fill=ACC, align="c")
    else:
        text(W, 180, 116, "OF DRIVING IN THE USA", fill=ACC, align="c")

def graph(c, T):
    W = c.t; x0, x1, gy0, gy1 = 30, 336, 550, 612
    W.rectangle([16, 462, 344, 636], fill=HUDBG); W.rectangle([16, 462, 344, 463], fill=HUDINK)
    text(W, 180, 465, "DEATHS PER 161 M KM · 100 M MI (LOG)", fill=HUDINK, align="c")
    def X(y): return x0 + (x1 - x0) * (y - Y0Y) / (Y1Y - Y0Y)
    def Y(v): return gy0 + (gy1 - gy0) * level(v)     # top = more deaths
    for v in (20, 10, 5, 2, 1.08):
        W.line([x0, Y(v), x1, Y(v)], fill=(232, 226, 210))
    text(W, x0 - 2, Y(24.08) - 9, "24", fill=HUDINK2, align="r")
    text(W, x0 - 2, Y(1.08) - 9, "1", fill=HUDINK2, align="r")
    show = Y1Y if T >= T_END else (year_at(T) if T >= T0 else Y0Y - 1)
    # yardsticks: one coloured line per milestone, label staggered on 3 rows above the curve
    for my, (lab, col, row) in GMIL.items():
        if show < my: continue
        xm = int(X(my)); ly = 484 + 13 * row
        a = T - tyr(my); pop = 0 <= a < .4
        for yy in range(ly + 14, gy1 + 3, 3): W.line([xm, yy, xm, yy + 1], fill=col)
        if pop: W.rectangle([xm + 1, ly + 2, xm + 5 + 8 * len(lab), ly + 15], fill=col)
        text(W, xm + 3, ly - 2, lab, fill=HUDBG if pop else col)
    pts = [(X(y), Y(RATE[y])) for y in YEARS if y <= show]
    if len(pts) > 1:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): W.line([ax, ay, bx, by], fill=ACC, width=2)
    if pts:
        x, y = pts[-1]; W.rectangle([x - 3, y - 3, x + 3, y + 3], fill=INK)
    for yy in (1921, 1972, 2014, 2025):
        if (show >= yy or yy == 1921):
            al = {1921: "l", 1972: "c", 2014: "r", 2025: "r"}[yy]
            text(W, X(yy) - (2 if yy == 2014 else 0), 616, str(yy), fill=HUDINK2 if yy != 2014 else GOOD, align=al)

def hud(c, T):
    W = c.t
    W.rectangle([16, 14, 344, 40], fill=HUDBG); W.rectangle([16, 40, 344, 41], fill=HUDINK)
    text(W, 24, 17, "USA · ROAD DEATHS VS MILES", fill=HUDINK2)
    if T >= T0: text(W, 336, 17, f"{year_at(T)}", fill=HUDINK, align="r")
    else: text(W, 336, 17, "1921-2025", fill=HUDINK, align="r")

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

BY = 2 * PANEL_Y1 + 8
r2014 = RATE[2014]; r2024 = RATE[2024]
assert round(RATE[1921] / RATE[1938], 1) >= 2.0 and round(RATE[1921] / RATE[1957], 1) >= 4.0 and RATE[1921] / RATE[1988] >= 10
assert round(100 * (RATE[2020] / RATE[2019] - 1)) == 21
BANNERS = [   # t0, t1, title, sub, big, colour
    (tyr(1921), tyr(1921) + 2.2, "1921", "EVERY BEEP = ONE YEAR", True, ACC),
    (tyr(1938), tyr(1938) + 1.8, "HALF THE 1921 RATE", "1938 · 11.46 DEATHS PER 100 M MI", False, GOOD),
    (tyr(1943), tyr(1943) + 1.4, "1943: THE RATE GOES UP", "", False, ACC),
    (tyr(1956), tyr(1956) + 2.0) + BANNER_MIL[1956] + (False, PURP),
    (tyr(1957), tyr(1957) + 1.8, "4X SAFER THAN 1921", "1957", False, GOOD),
    (tyr(1968), tyr(1968) + 1.6) + BANNER_MIL[1968] + (False, BLUE),
    (tyr(1970), tyr(1970) + 1.2) + BANNER_MIL[1970] + (False, INK),
    (tyr(1972), tyr(1972) + 1.2, "1972: 54,589 DEATHS", "MOST IN ANY YEAR", False, ACC),
    (tyr(1974), tyr(1974) + 2.0) + BANNER_MIL[1974] + (True, GOLD),
    (tyr(1984), tyr(1984) + 1.8) + BANNER_MIL[1984] + (False, BLUE),
    (tyr(1988), tyr(1988) + 1.8, "10X SAFER THAN 1921", "1988", True, GOOD),
    (tyr(1998), tyr(1998) + 1.8) + BANNER_MIL[1998] + (False, ACC),
    (tyr(2012), tyr(2012) + 1.2) + BANNER_MIL[2012] + (False, GOOD),
    (T_REC, T_REC + 2.6, "2014: RECORD LOW", "1.08 DEATHS PER 100 M MI", True, GOOD),
    (tyr(2020), tyr(2020) + 2.0, "2020: +21%", "FEWER MILES, MORE DEATHS PER MILE", True, ACC),
    (T_LAST, T_END, "22X SAFER", "2025 (EST.) VS 1921 · 1.10 PER 100 M MI", True, GOOD),
]
assert round(RATE[1921] / RATE[2025]) == 22
def banner(c, T):
    """milestones in a second slot under the first; in each slot the latest banner wins"""
    slot = {}
    for t0, t1, tt, sub, big, col in BANNERS:
        k = 1 if (tt[:4].isdigit() and int(tt[:4]) in GMIL and tt[4] == ":") else 0
        if t0 <= T < t1: slot[k] = (t0, tt, sub, big, col)
    for k, (t0, tt, sub, big, col) in slot.items():
        banner_box(c.t, BY + 72 * k, tt, sub, big, T - t0, col)

def frame(T):
    a = np.zeros((AH, AW, 3), np.uint8); a[:] = FRAME
    img = draw_scene(Image.fromarray(a), T)
    c = Ctx(np.array(img)); post_text(c, T); era_tag(c, T); graph(c, T); counter(c, T); hud(c, T)
    return c

def sc_intro(t):
    T = t; c = frame(T); W = c.t
    W.rectangle([16, 136, 344, 236], fill=HUDBG); W.rectangle([16, 136, 344, 138], fill=ACC)
    text(W, 180, 142, "IN 1921, EVERY", size=40, fill=HUDINK, align="c")
    text(W, 180, 176, "4 MILLION MILES", size=40, fill=ACC, align="c")
    text(W, 180, 210, "KILLED SOMEONE", fill=HUDINK, align="c")
    return c

def sc_years(name):
    def f(t):
        T = START[name] + t; c = frame(T); banner(c, T); return c
    return f

def sc_outro(t):
    T = T_END + t; c = frame(T_END - 1e-3); W = c.t
    W.rectangle([16, 46, 344, 348], fill=HUDBG); W.rectangle([16, 46, 344, 48], fill=ACC)
    text(W, 180, 54, "1 DEATH EVERY", fill=HUDINK2, align="c")
    if t > .1:
        text(W, 180, 74, "1921: 6.7 M KM", size=40, fill=ACC, align="c")
        text(W, 180, 106, "4.2 MILLION MILES", fill=ACC, align="c")
    if t > .5:
        text(W, 180, 128, "2024: 135 M KM", size=40, fill=GOOD, align="c")
        text(W, 180, 160, "84 MILLION MILES", fill=GOOD, align="c")
    if t > 1.0:
        text(W, 180, 188, "STILL 39,254 DEATHS IN 2024", fill=HUDINK, align="c")
        text(W, 180, 210, "WHAT SAVED THE MOST LIVES?", fill=HUDINK, align="c")
    if t > 1.4:
        text(W, 180, 246, "DATA: NHTSA (CDAN, FATALITY RATES", fill=HUDINK2, align="c")
        text(W, 180, 264, "1899-2024), FHWA HIGHWAY STATISTICS", fill=HUDINK2, align="c")
        text(W, 180, 282, "FI-200. 2025 = NHTSA ESTIMATE.", fill=HUDINK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for n in NAMES[1:-1]: SCENEFN[n] = sc_years(n)

def compose_light(c):
    art = np.array(c.art); big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tx = np.array(c.txt); tb = np.repeat(np.repeat(tx, 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

MOMENTS = [tyr(1974), T_REC, tyr(2020)] + [tyr(y) for y in ERA_START[1:]]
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

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "audio":
        from us_roads_audio import render_audio
        render_audio(out); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(i for i, n in enumerate(NAMES) if START[n] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "cars":
        im = Image.new("RGB", (CW * 4 * 6 + 48, CH * 4 + 8), SKY1)
        for i in range(6):
            sp = CARS[i].resize((CW * 4, CH * 4), Image.NEAREST); im.paste(sp, (i * (CW * 4 + 8), 4), sp)
        im.save(f"{out}/cars.png")
    elif mode == "info":
        print(round(TOTAL, 2), {n: round(DUR[n], 2) for n in NAMES}, "record", round(T_REC, 2), "last", round(T_LAST, 2))
        print("big drops", BIGDROP, "rises", RISE)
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
