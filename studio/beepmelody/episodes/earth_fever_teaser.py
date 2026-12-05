"""BEEPMELODY — short teaser of the long format "Earth's fever" (option A, chosen 5 Dec. 2026). ~72 s, 1080×1920.
Cut of earth_2100 (same data, same song, same drawing): intro + 1940-2025 (ERA5) + 2026 + the fork of the 5 futures,
then straight to "where are we headed" (UNEP, today's policies) and the final table of the 5 IPCC futures.
The five future blocks are skipped; the jump is bar-aligned (232 beats = 58 bars, 116 BPM).
Only change: the intro's last line and the outro's call to action point to the full video.
Engine and earth_2100 untouched (imported, re-timed).
    python3 earth_fever_teaser.py info | at out T... | audio out/music.wav | render out | final out x.mp4
"""
import sys, os, math, random, subprocess
import numpy as np
from PIL import Image
import earth_2100 as E
from earth_2100 import text, INK, INK2, CREAM, HOT, GOLD, SCOL, SSPS, TAB, NICK, fmt, fmtF, UNEP

BEAT = E.BEAT
CUT = E.b_s(0) - 2                       # 108: the fork ends here (last full bar)
SKIP = E.B_FIN - CUT                     # 232 beats skipped (= 58 bars)
assert SKIP % 4 == 0 and CUT % 4 == 0
TOTAL = (E.B_END - SKIP) * BEAT
SC = [("intro", 0, E.INTRO_B, "intro", 0), ("past1", E.INTRO_B, E.b_year(1983), "past1", 0),
      ("past2", E.b_year(1983), E.B26, "past2", 0), ("fork", E.B26, CUT, "fork", 0),
      ("finale", CUT, E.B_OUT - SKIP, "finale", SKIP), ("outro", E.B_OUT - SKIP, E.B_END - SKIP, "outro", SKIP)]
NAMES = [n for n, *_ in SC]; START = {n: a * BEAT for n, a, *_ in SC}; DUR = {n: (b - a) * BEAT for n, a, b, *_ in SC}
MAP = {n: (en, off * BEAT) for n, a, b, en, off in SC}

# ================= music: the long's events, minus the five futures =================
EV = sorted([e for e in E.EV if e[0] < CUT * BEAT - 1e-6 and not (e[1] == "riser" and e[0] >= (CUT - 2) * BEAT - 1e-6)] +
            [((CUT - 2) * BEAT, "riser", {"d": 2 * BEAT, "v": 0.14})] +
            [(t - SKIP * BEAT, k, kw) for t, k, kw in E.EV if t >= E.B_FIN * BEAT - 1e-6], key=lambda e: e[0])
KICKS = sorted(t for t, k, _ in EV if k in ("kick", "boom"))

# ================= text tweaks (intro + outro point to the full video) =================
def sc_intro(t):
    c = E.frame_ctx(t); W = c.t
    W.rectangle([16, 18, 344, 172], fill=CREAM); W.rectangle([16, 18, 344, 19], fill=INK); W.rectangle([16, 171, 344, 172], fill=INK)
    text(W, 28, 26, "EARTH HAS A FEVER", size=40, fill=INK)
    if t > 0.35: text(W, 28, 64, "WHERE DOES IT GO?", size=40, fill=HOT)
    if t > 1.0: text(W, 28, 112, "EVERY NOTE = ONE YEAR SINCE 1940", fill=INK2)
    if t > 1.6: text(W, 28, 140, "THEN: WHERE TODAY'S PATH ENDS", fill=INK2)
    if t > 2.2:
        W.rectangle([30, 396, 290, 438], fill=CREAM); W.rectangle([30, 396, 290, 398], fill=GOLD)
        text(W, 160, 399, "WORLD AVERAGE TEMPERATURE", fill=INK, align="c"); text(W, 160, 418, "VS 1850-1900 (PRE-INDUSTRIAL)", fill=INK2, align="c")
    return c
def sc_outro(t):
    T = E.START["outro"] + t; c = E.frame_ctx(T); W = c.t
    W.rectangle([16, 24, 344, 372], fill=CREAM); W.rectangle([16, 24, 344, 26], fill=HOT)
    text(W, 180, 32, "BY 2081-2100, VS 1850-1900", fill=INK2, align="c")
    for k, s in enumerate(SSPS):
        if t > 0.3 + k * 0.45:
            bb, lo, hi = TAB[s]["2081-2100"]; y = 58 + k * 50
            text(W, 28, y, s, fill=SCOL[k] if k != 2 else GOLD); text(W, 28, y + 20, NICK[s], fill=INK2)
            text(W, 334, y - 4, fmt(bb, 1), size=40, fill=INK, align="r")
    if t > 2.8:
        text(W, 180, 316, f"TODAY'S POLICIES: ABOUT {fmt(UNEP, 1)} · {fmtF(UNEP, 1)}", fill=HOT, align="c")
        text(W, 180, 340, "EVERY TENTH OF A DEGREE COUNTS", fill=INK, align="c")
    if t > 4.0:
        W.rectangle([0, 466, 360, 640], fill=CREAM)
        text(W, 180, 480, "HEAR ALL 5 FUTURES: FULL VIDEO", fill=GOLD, align="c")
        text(W, 180, 516, "DATA: COPERNICUS C3S / ERA5 (1940-2025),", fill=INK2, align="c")
        text(W, 180, 536, "IPCC AR6 WGI 2021 (TABLE SPM.1),", fill=INK2, align="c")
        text(W, 180, 556, "UNEP EMISSIONS GAP REPORT 2025.", fill=INK2, align="c")
        text(W, 180, 580, "LINES JOIN THE 20-YEAR AVERAGES", fill=INK2, align="c")
    return c
E.SCENEFN["intro"] = sc_intro; E.SCENEFN["outro"] = sc_outro
_strip = E.strip                          # the fork's strip promised "every note = 2 years": no future is played here
def _strip_teaser(W, s, col, age):
    _strip(W, "ALL 5 PLAYED IN THE FULL VIDEO" if s.startswith("EVERY NOTE = 2 YEARS") else s, col, age)
E.strip = _strip_teaser
E.KICKS[:] = KICKS                        # the kick pulse of the picture follows the teaser's own timeline...
def render_frame(name, t):
    T = START[name] + t; en, off = MAP[name]
    E.KICKS[:] = [k + off for k in KICKS]   # ...expressed in the long's time for the scene being drawn
    return E.render_frame(E.NAMES.index(en), T + off - E.START[en])

def render_scene(args):
    name, out = args; idx = NAMES.index(name)
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    f0 = int(round(START[name] * E.FPS)); nf = int(round((START[name] + DUR[name]) * E.FPS)) - f0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{E.OW}x{E.OH}", "-r", str(E.FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(nf): p.stdin.write(render_frame(name, max(0.0, (f0 + f) / E.FPS - START[name])).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, fin); return fin

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "info":
        from collections import Counter
        print(round(TOTAL, 2), "s", {n: (round(START[n], 2), round(DUR[n], 2)) for n in NAMES}, Counter(k for _, k, _ in EV)); sys.exit()
    out = sys.argv[2]
    if mode == "audio":
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        E.EV[:] = EV; E.KICKS[:] = KICKS; E.TOTAL = TOTAL; E.render_audio(out); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "at":
        for x in sys.argv[3:]:
            T = float(x); name = max((n for n in NAMES if START[n] <= T), key=lambda n: START[n])
            Image.fromarray(render_frame(name, T - START[name])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.1f}.png")
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n}'\n" for n in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{out}/{sys.argv[3]}"], check=True)
    else:
        from multiprocessing import Pool
        with Pool(min(6, os.cpu_count() or 3)) as pool: print(pool.map(render_scene, [(n, out) for n in NAMES]))
