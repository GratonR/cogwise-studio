"""BEEPMELODY — LONG FORMAT v2. EARTH'S FEVER: 160,000 YEARS → 2100. ~4 min, 1080×1920.
Act 1  160,000 -> 24,000 years ago: one note per 4,000 years = average of 2 reconstructions (Snyder 2016, Hansen 2013),
       both drawn. The last interglacial (~125,000 years ago) and the slide into the last ice age.
Act 2  24,000 years ago -> 1850: one note per 400 years (Osman 2021, LGMR). Ice-age peak, the great thaw, the Holocene.
Bridge 1850 -> 1940, then the whole earth_2100 episode (1940-2025 ERA5, 2026, five IPCC futures, today's policies).
All paleo series as re-based to 1850-1900 by Kaufman & McKay 2022 (Climate of the Past): same baseline as the rest.
Engine untouched; earth_2100 is reused as is (imported, shifted in time).

    python3 earth_long.py info out | at out <T> ... | audio out/music.wav | render out | final out x.mp4
"""
import sys, os, math, random, subprocess, csv
import numpy as np
from PIL import Image, ImageDraw
import earth_2100 as E
from earth_2100 import v2, text, ease, AW, AH, OW, OH, FPS, Ctx, warp, INK, INK2, CREAM, WHITE, HOT, GOLD, COOL

HERE = os.path.dirname(os.path.abspath(__file__))
BEAT = E.BEAT
# ================= data =================
ROWS = list(csv.DictReader(open(os.path.join(HERE, "earth_long_paleo.csv"))))
def series(k): return sorted((float(r["age_bp"]), float(r["value"])) for r in ROWS if r["kind"] == k)
SNY, HAN, OSM = series("snyder"), series("hansen"), series("osman")
def interp(S, a):
    for (a0, v0), (a1, v1) in zip(S, S[1:]):
        if a0 <= a <= a1: return v0 + (v1 - v0) * (a - a0) / (a1 - a0)
    return S[0][1] if a < S[0][0] else S[-1][1]
A1 = list(range(160000, 23999, -4000)); N1 = len(A1)                 # 35 notes
V1 = [(interp(SNY, a) + interp(HAN, a)) / 2 for a in A1]
OD = sorted(OSM, reverse=True)[::2]; A2 = [a for a, _ in OD]; V2 = [v for _, v in OD]; N2 = len(A2)   # 60 notes, 23,900 -> 300
assert N1 == 35 and N2 == 60
def sgn(c, n=1): return f"{c:+.{n}f}°C"
def sgnF(c, n=1): return f"{c * 1.8:+.{n}f}°F"

# ================= timeline =================
INTRO = 8; B1 = INTRO; B2 = B1 + N1; BB = B2 + N2; BRIDGE = 4; PB = BB + BRIDGE
E_FROM = 8                                                       # earth_2100 starts at its own beat 8 (1940)
SHIFT = (PB - E_FROM) * BEAT
TOTAL = SHIFT + E.TOTAL
def act(T):
    b = T / BEAT
    if b < INTRO: return "intro", None
    if b < B2: return "a1", int(b - B1)
    if b < BB: return "a2", int(b - B2)
    if b < PB: return "bridge", None
    return "e", None
def level(T):
    a, j = act(T)
    if a == "intro": return V1[0]
    if a == "a1": return V1[j]
    if a == "a2": return V2[j]
    if a == "bridge": return 0.0
    return E.level_at(T - SHIFT)
SCB = [("intro", 0, INTRO), ("a1", B1, B2), ("a2a", B2, B2 + 30), ("a2b", B2 + 30, PB)]
PNAMES = [n for n, _, _ in SCB]; PSTART = {n: a * BEAT for n, a, _ in SCB}; PDUR = {n: (b - a) * BEAT for n, a, b in SCB}
NAMES = PNAMES + ["e_" + n for n in E.NAMES if n != "intro"]
START = dict(PSTART); DUR = dict(PDUR)
for n in E.NAMES:
    if n == "intro": continue
    s = max(E.START[n], E_FROM * BEAT)
    START["e_" + n] = s + SHIFT; DUR["e_" + n] = E.START[n] + E.DUR[n] - s

# ================= music =================
CH = E.CH; ROOT = E.ROOT
def pkey(v): return max(-5, min(0, int(round((v + 7.5) / 1.5)) - 5))     # cold = lower key, back to F minor by the Holocene
def pval_at_beat(b):
    if b < B2: return V1[max(0, min(N1 - 1, b - B1))]
    if b < BB: return V2[max(0, min(N2 - 1, b - B2))]
    return 0.0
def pchord(b):
    bar = b // 4; k = pkey(pval_at_beat(bar * 4)) if b < BB else 0; c = CH[bar % 4]
    return [ROOT + k + x for x in c], ROOT - 12 + k + c[0]
def pladder(b):
    ch, _ = pchord(b); r = ch[0] + 12; iv = [0, ch[1] - ch[0], ch[2] - ch[0]]
    return [r + o + i for o in (0, 12) for i in iv]
def ppitch(b, v):
    L = pladder(b); i = int(round((v + 7.5) / 10.0 * 5)); return L[max(0, min(5, i))]
PEV = []
def ev(t, k, **kw): PEV.append((t, k, kw))
def pbuild():
    ev(0.08, "bell", m=pladder(0)[3], v=0.40)
    for b in range(PB):
        t = b * BEAT; pos = b % 4; ch, ro = pchord(b)
        if b < INTRO:
            if pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.13)
            if b >= INTRO - 2: ev(t, "tick", v=0.2)
            continue
        if b >= BB:                                                        # bridge 1850 -> 1940
            if pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.14)
            ev(t, "tick", v=0.24); ev(t + BEAT / 2, "tick", v=0.14)
            continue
        v = pval_at_beat(b)
        if pos == 0: ev(t, "pad", ch=ch, d=4 * BEAT, v=0.11)
        if pos == 0: ev(t, "keys", ch=ch, d=1.6 * BEAT, v=0.14)
        if b >= B2:                                                        # act 2: the thaw builds the band
            if v > -5.5: ev(t, "bass", m=ro, d=BEAT * 0.8, v=0.24)
            if v > -3.0:
                if pos in (0, 2): ev(t, "kick", v=0.42)
                for h in range(2): ev(t + h * BEAT / 2, "hat", v=0.06 if h else 0.045)
            if v > -1.5:
                if pos in (1, 3): ev(t, "snare", v=0.18)
                if pos == 2: ev(t + BEAT / 2, "keys", ch=ch, d=0.45 * BEAT, v=0.10)
        else:                                                              # act 1: glacial, slow pulse
            if pos == 0: ev(t, "bass", m=ro, d=BEAT * 1.8, v=0.20)
            if v > 0: ev(t, "arp", m=ch[pos % 3] + 24, v=0.05)
    for j, (a, v) in enumerate(zip(A1, V1)):
        b = B1 + j; ev(b * BEAT, "bell" if v > -1 else "mallet", m=ppitch(b, v), v=0.36 + 0.06 * (v > 0))
    for j, (a, v) in enumerate(zip(A2, V2)):
        b = B2 + j; ev(b * BEAT, "mallet" if v < -1.5 else "bell", m=ppitch(b, v), v=0.36 + 0.04 * (v > -1))
    for a_mark in (124000,):
        j = A1.index(a_mark); ev((B1 + j) * BEAT, "crash", v=0.18)
    jl = min(range(N2), key=lambda j: V2[j]); ev((B2 + jl) * BEAT, "boom", v=0.28)
    jh = min(range(N2), key=lambda j: abs(A2[j] - 11700)); ev((B2 + jh) * BEAT, "crash", v=0.22)
    ev((BB + 2) * BEAT, "riser", d=2 * BEAT, v=0.12)
pbuild()
EV = sorted(PEV + [(t + SHIFT, k, kw) for t, k, kw in E.EV if t >= (E_FROM - 4) * BEAT], key=lambda e: e[0])
KICKS = sorted(t for t, k, _ in EV if k in ("kick", "boom"))

# ================= drawing (paleo part) =================
def globe_ice(img, T, c):
    """earth_2100's globe, with ice caps that grow when it is cold."""
    arr = np.array(img)
    lon0 = -20 - T * 9          # Earth spins eastward: seen with north up, the near side moves left to right
    lon = lon0 + np.degrees(np.arctan2(E._Xi, E._Zi * math.cos(E._P0) - E._Yi * math.sin(E._P0)))
    lon = (lon + 180) % 360 - 180
    gi = np.clip(((90 - E._LAT) / 0.5).astype(int), 0, E.GH - 1); gj = np.clip(((lon + 180) / 0.5).astype(int), 0, E.GW - 1)
    cold = max(0.0, -c) / 7.5
    nlat, slat = 72 - 26 * cold, -64 + 8 * cold
    land = E.LAND[gi, gj] | (E._LAT < slat)
    ocean = np.array(v2.mix((40, 98, 168), (70, 120, 170), cold), float)
    green = np.array(v2.mix((86, 140, 70), (120, 140, 110), cold), float)
    ice = np.array((236, 240, 246), float)
    capn = E._LAT > nlat
    lc = np.where((capn | (E._LAT < slat))[:, None], ice, green)
    col = np.where(land[:, None], lc, np.where(capn[:, None] & (cold > 0.3), ice * 0.94, ocean)) * E._LIGHT
    sub = arr[E.GCY - E.GR - 8:E.GCY + E.GR + 9, E.GCX - E.GR - 8:E.GCX + E.GR + 9]
    sub[E._IN] = np.clip(col, 0, 255).astype(np.uint8)
    rim = (E._R2 > 1) & (E._R2 <= (1 + 1.2 / E.GR) ** 2); sub[rim] = (sub[rim] * 0.55).astype(np.uint8)
    return Image.fromarray(arr)
def background(T, c):
    img = Image.new("RGB", (AW, AH)); d = ImageDraw.Draw(img)
    cold = max(0.0, -c) / 7.5; warm = max(0.0, c) / 2.3
    top = v2.mix(v2.mix((206, 224, 242), (170, 196, 226), cold), (250, 196, 150), warm); bot = v2.mix((244, 246, 248), (252, 232, 210), warm)
    for y in range(AH): d.line([0, y, AW, y], fill=v2.mix(top, bot, min(1.0, y / 230)))
    if cold > 0.4:                                                     # snow specks
        rng = random.Random(int(T * 4))
        for _ in range(int(30 * cold)):
            x = rng.randint(0, AW); yy = (rng.randint(0, 226) + int(T * 20)) % 226; d.point((x, yy), fill=(255, 255, 255))
    return img
TH_X, TH_TOP, TH_BOT = 156, 96, 214
def thermo(d, W, c, age):
    d.rounded_rectangle([TH_X - 4, TH_TOP - 4, TH_X + 4, TH_BOT + 2], radius=4, fill=WHITE, outline=INK2)
    d.ellipse([TH_X - 7, TH_BOT - 2, TH_X + 7, TH_BOT + 12], fill=COOL if c < 0 else HOT, outline=INK2)
    def yv(v): return TH_BOT - (TH_BOT - TH_TOP) * (v + 8) / 11
    lvl = yv(max(-8, min(3, c)))
    d.rectangle([TH_X - 2, lvl, TH_X + 2, TH_BOT + 2], fill=COOL if c < -1 else (E.heat(c) if c < 1.5 else HOT))
    for v in (-8, -6, -4, -2, 0, 2):
        yy = yv(v); d.line([TH_X + 5, yy, TH_X + 8, yy], fill=INK if v == 0 else INK2)
        text(W, 2 * TH_X - 18, 2 * yy - 10, f"{v:+d}" if v else "0", fill=INK2, align="r")
    if age is not None and age < 0.3: d.line([TH_X - 6, lvl, TH_X + 6, lvl], fill=WHITE)
def chart(c, T):
    d = c.a; W = c.t; a, j = act(T)
    d.rectangle([0, 234, AW, 302], fill=CREAM); d.line([0, 234, AW, 234], fill=INK2)
    span = 160000 if a in ("intro", "a1") else 24000
    def x(age): return 6 + (span - age) / span * 166
    def y(v): return 296 - (v + 8) / 11 * 56
    for xx in range(4, AW - 2, 3): d.point((xx, int(y(0))), fill=INK2)
    text(W, 352, 2 * y(0) - 18, "1850-1900", fill=INK2, align="r")
    if span == 160000:
        for S, col in ((SNY, (236, 190, 110)), (HAN, (120, 190, 180))):
            upto = A1[j] if j is not None else 160001
            pts = [(x(aa), y(vv)) for aa, vv in reversed(S) if aa <= 160000 and aa >= upto]
            if len(pts) > 1: d.line(pts, fill=col)
        if j is not None:
            for jj in range(j + 1): d.point((x(A1[jj]), y(V1[jj])), fill=INK)
            d.ellipse([x(A1[j]) - 2, y(V1[j]) - 2, x(A1[j]) + 2, y(V1[j]) + 2], fill=GOLD)
        for lab, age, al in (("160K", 160000, "l"), ("125K", 125000, "c"), ("24K YEARS AGO", 24000, "r")):
            text(W, 2 * x(age) + (-2 if al == "l" else 0), 2 * 299 + 2, lab, fill=INK2, align=al)
        text(W, 8, 2 * 236, "2 RECONSTRUCTIONS · NOTE = THEIR AVERAGE", fill=INK2)
    else:
        upto = j if j is not None else N2 - 1
        pts = [(x(A2[jj]), y(V2[jj])) for jj in range(upto + 1)]
        if len(pts) > 1: d.line(pts, fill=COOL, width=1)
        if pts: d.ellipse([pts[-1][0] - 2, pts[-1][1] - 2, pts[-1][0] + 2, pts[-1][1] + 2], fill=GOLD)
        for lab, age, al in (("24K", 24000, "l"), ("11.7K", 11700, "c"), ("1850", 100, "r")):
            text(W, 2 * x(age) + (-2 if al == "l" else 4 if al == "r" else 0), 2 * 299 + 2, lab, fill=INK2, align=al)
        text(W, 8, 2 * 236, "OSMAN ET AL. 2021 · 1 NOTE = 400 YEARS", fill=INK2)
def era(age):
    if age > 130000: return "THE PREVIOUS ICE AGE"
    if age > 115000: return "LAST INTERGLACIAL · IPCC: +0.5 TO +1.5°C"
    if age > 24000: return "THE ICE COMES BACK"
    if age > 19000: return "LAST ICE AGE PEAK"
    if age > 11700: return "THE GREAT THAW"
    return "THE HOLOCENE: STABLE AND MILD"
def hud(c, T):
    W = c.t; a, j = act(T)
    if a not in ("a1", "a2"): return
    ages, vals, b0 = (A1, V1, B1) if a == "a1" else (A2, V2, B2)
    age, v = ages[j], vals[j]; dt = T - (b0 + j) * BEAT
    W.rectangle([16, 18, 344, 122], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 121, 344, 122], fill=INK)
    text(W, 28, 22, "WORLD TEMP VS 1850-1900", fill=INK2)
    text(W, 28, 44, sgn(v), size=40, fill=GOLD if dt < 0.25 else (COOL if v < -1 else INK))
    text(W, 334, 44, (f"{age / 1000:.0f}K" if a == "a1" else f"{age / 1000:.1f}K"), size=40, fill=GOLD, align="r")
    text(W, 28, 92, sgnF(v) + "  ·  YEARS AGO", fill=INK2)
    W.rectangle([16, 128, 344, 160], fill=(250, 250, 252)); W.rectangle([16, 128, 19, 160], fill=COOL if v < 0 else HOT)
    text(W, 28, 134, era(age), fill=INK)
def banner(c, T):
    W = c.t; a, j = act(T); b = T / BEAT
    def show(tt, sub, big, b0, col=HOT, hold=6):
        dt = T - b0 * BEAT
        if 0.05 < dt < hold * BEAT: E.draw_banner(W, tt, sub, big, dt, col)
    if a == "a1":
        show("125,000 YEARS AGO", "AS WARM AS TODAY (IPCC)", False, B1 + A1.index(124000), HOT, 6)
    elif a == "a2":
        jl = min(range(N2), key=lambda k: V2[k]); jh = min(range(N2), key=lambda k: abs(A2[k] - 11700))
        show("ICE AGE PEAK", "ABOUT 6 TO 7°C COLDER", True, B2 + jl, COOL, 6)
        show("11,700 YEARS AGO", "THE HOLOCENE BEGINS", False, B2 + jh, GOLD, 6)
    elif a == "bridge":
        show("1850 TO 1940", "THE MACHINES START", False, BB, INK, 4)
def frame_ctx(T):
    lv = level(T); img = background(T, lv); img = globe_ice(img, T, lv)
    c = Ctx(np.zeros((AH, AW, 3), np.uint8)); c.art = img; c.a = ImageDraw.Draw(c.art)
    a, j = act(T); age = None
    if a == "a1": age = T - (B1 + j) * BEAT
    if a == "a2": age = T - (B2 + j) * BEAT
    if age is not None and age < 0.4:
        rr = E.GR + 2 + age * 30; c.a.ellipse([E.GCX - rr, E.GCY - rr, E.GCX + rr, E.GCY + rr], outline=COOL if lv < 0 else GOLD)
    thermo(c.a, c.t, lv, age); chart(c, T); return c
def sc_intro(t):
    c = frame_ctx(t); W = c.t
    W.rectangle([16, 18, 344, 172], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 171, 344, 172], fill=INK)
    text(W, 28, 26, "EARTH'S FEVER", size=40, fill=INK)
    if t > 0.35: text(W, 28, 64, "160,000 YEARS", size=40, fill=COOL)
    if t > 1.0: text(W, 28, 112, "ICE AGES, US, AND 5 FUTURES", fill=INK2)
    if t > 1.6: text(W, 28, 140, "HOTTER = HIGHER NOTE", fill=INK2)
    if t > 2.2:
        W.rectangle([30, 396, 290, 438], fill=CREAM); W.rectangle([30, 396, 290, 398], fill=GOLD)
        text(W, 160, 399, "WORLD AVERAGE TEMPERATURE", fill=INK, align="c"); text(W, 160, 418, "VS 1850-1900 (PRE-INDUSTRIAL)", fill=INK2, align="c")
    return c
def render_frame(name, t):
    T = START[name] + t
    if name.startswith("e_"):
        en = name[2:]; te = T - SHIFT
        return E.render_frame(E.NAMES.index(en), te - E.START[en])
    random.seed(int(T * 1000))
    if name == "intro": c = sc_intro(t)
    else: c = frame_ctx(T); hud(c, T); banner(c, T)
    fr = E.compose_light(c)
    ki = np.searchsorted(KICKS, T, side="right") - 1
    kp = math.exp(-(T - KICKS[ki]) / 0.08) if ki >= 0 else 0.0
    z = 1.0 + 0.010 * kp * E.FXK
    if z > 1.0005: fr = warp(fr, z, 0, 0, z)
    if name == "intro":
        f = 1 - ease(t / 0.25)
        if f > 0: fr = (fr * (1 - f) + np.array(CREAM) * f).astype(np.uint8)
    return fr

def render_scene(args):
    name, out = args; dur = DUR[name]; idx = NAMES.index(name)
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    f0 = int(round(START[name] * FPS)); nf = int(round((START[name] + dur) * FPS)) - f0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(nf): p.stdin.write(render_frame(name, max(0.0, (f0 + f) / FPS - START[name])).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, fin); return fin

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "audio":
        E.EV[:] = EV; E.KICKS[:] = KICKS; E.TOTAL = TOTAL; E.render_audio(out); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); name = max((n for n in NAMES if START[n] <= T), key=lambda n: START[n])
            Image.fromarray(render_frame(name, T - START[name])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.1f}.png")
    elif mode == "info":
        print(round(TOTAL, 1), "s · paleo", round(PB * BEAT, 1), "s · N1", N1, "N2", N2)
        print("act1", [(a, round(v, 2)) for a, v in zip(A1, V1)][::5]); print("act2", [(a, round(v, 2)) for a, v in zip(A2, V2)][::8])
        print({n: (round(START[n], 1), round(DUR[n], 1)) for n in NAMES})
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n}'\n" for n in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{out}/{sys.argv[3]}"], check=True)
    else:
        from multiprocessing import Pool
        with Pool(min(6, os.cpu_count() or 3)) as pool: print(pool.map(render_scene, [(n, out) for n in NAMES]))
