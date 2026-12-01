"""BEEPMELODY — 5 shorts recycled from earth_2100: 1940 -> 2025 (ERA5), then ONE IPCC future to 2100 (72 s each).
Engine untouched; earth_2100 is imported and its blocks re-timed (intro + past, then the chosen future block).
    python3 earth_future_short.py <k 0-4> info | at out T... | audio out/music.wav | render out | final out x.mp4
"""
import sys, os, math, random, subprocess
import numpy as np
from PIL import Image
import earth_2100 as E
E.SOLO = True
K = int(sys.argv[1]); BEAT = E.BEAT
PAST_END = E.B26                                   # beats 0 .. B26 = intro + 1940-2025
FB0, FB1 = E.b_s(K), E.b_s(K) + E.SB               # the future block in earth_2100
SHIFT = (PAST_END - FB0) * BEAT                    # future block moved right after 2025
TAIL = 2
TOTAL = (PAST_END + E.SB + TAIL) * BEAT
EV = sorted([e for e in E.EV if e[0] < PAST_END * BEAT] + [(t + SHIFT, k, kw) for t, k, kw in E.EV if FB0 * BEAT <= t < FB1 * BEAT], key=lambda e: e[0])
KICKS = sorted(t for t, k, _ in EV if k in ("kick", "boom"))
SC = [("intro", 0, E.INTRO_B, "intro", 0), ("past1", E.INTRO_B, E.b_year(1983), "past1", 0), ("past2", E.b_year(1983), PAST_END, "past2", 0),
      ("fut", PAST_END, PAST_END + E.SB + TAIL, f"f{K}", -SHIFT)]
NAMES = [n for n, *_ in SC]; START = {n: a * BEAT for n, a, *_ in SC}; DUR = {n: (b - a) * BEAT for n, a, b, *_ in SC}
MAP = {n: (en, off) for n, a, b, en, off in SC}
def render_frame(name, t):
    T = START[name] + t; en, off = MAP[name]; te = T + off
    te = min(te, (FB1 - 0.01) * BEAT) if name == "fut" else te
    fr = E.render_frame(E.NAMES.index(en), te - E.START[en])
    if name == "fut":
        f = E.ease((T - (TOTAL - 0.8)) / 0.8)
        if f > 0: fr = (fr * (1 - f) + np.array(E.CREAM) * f).astype(np.uint8)
    return fr
def render_scene(args):
    name, out = args; idx = NAMES.index(name)
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    f0 = int(round(START[name] * E.FPS)); nf = int(round((START[name] + DUR[name]) * E.FPS)) - f0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{E.OW}x{E.OH}", "-r", str(E.FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(nf): p.stdin.write(render_frame(name, max(0.0, (f0 + f) / E.FPS - START[name])).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, fin); return fin
if __name__ == "__main__":
    mode = sys.argv[2]
    if mode == "info": print(E.SSPS[K], round(TOTAL, 1), "s"); sys.exit()
    out = sys.argv[3]; os.makedirs(os.path.dirname(out) if mode == "audio" else out, exist_ok=True)
    if mode == "audio": E.EV[:] = EV; E.KICKS[:] = KICKS; E.TOTAL = TOTAL; E.render_audio(out)
    elif mode == "at":
        for x in sys.argv[4:]:
            T = float(x); name = max((n for n in NAMES if START[n] <= T), key=lambda n: START[n])
            Image.fromarray(render_frame(name, T - START[name])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.1f}.png")
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n}'\n" for n in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{out}/{sys.argv[4]}"], check=True)
    else:
        from multiprocessing import Pool
        with Pool(min(4, os.cpu_count() or 2)) as pool: print(pool.map(render_scene, [(n, out) for n in NAMES]))
