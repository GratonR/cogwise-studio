"""BeepMelody · Christmas movies per year — full music track (christmas-movies, autonomous mode, 7 Dec 2026).
Loop: C - E7 - F - Fm (the « Christmas » chromatic turn: major IV then minor iv), 86 BPM, one year = one beat
(clock from christmas_movies.py: same T0, tyr(), T_END, TOTAL).
Data -> degree inside the current chord: base index from log(count) (1 movie -> 0, 158 -> 2) + a 2-bar motif
(0 1 2 1 | 0 1 3 2) over 6 chord tones = 1.5 octave; voice = music box / celesta. Empty years = rest (silence on the beat).
Count -> density: 2+ movies = one extra 16th sparkle, 10+ = two, 50+ = three (chord tones, an octave up, quieter).
Curve -> arrangement: 1938 music box + soft pad · 1977 (TV movies) sleigh bells in 8ths + pizzicato bass on 1 and 3 ·
1991 brushed kick/snare + walking bass · 2011 (the boom) kick on every beat + claps + sleigh bells in 16ths.
Breaks: 1989 (10 -> 6) and 2010 (37 -> 29) = drums and sleigh cut for that bar, low Ab under the chord (wrong note).
Drop: 2021 record (158) = crash + C-major arpeggio over 2 octaves + bell chord, riser 2 bars before. 2022 (154) softer.
    python3 christmas_movies_audio.py <music.wav>        (or: python3 christmas_movies.py audio <music.wav>)
"""
import sys, os
import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import christmas_movies as R
from us_roads_moods_lib import (SR, mtof, env, lowpass, highpass, put, reverb, noise, kick, bell, saw, pad)

BEAT, BAR, T0, TOTAL, T_END, T_REC = R.BEAT, R.BAR, R.T0, R.TOTAL, R.T_END, R.T_REC
YEARS, N = R.YEARS, R.N
PROG = [[0, 4, 7], [4, 8, 14], [5, 9, 12], [5, 8, 12]]          # C  E7(no 5th: E G# D)  F  Fm
MOTIF = [0, 1, 2, 1, 0, 1, 3, 2]
def chord_at(k): return PROG[(k // 4) % 4]                       # k = beat index from T0
def tones(ch, base=5):
    return sorted(base * 12 + c + 12 * o for o in range(2) for c in ch)[:6]
def data_note(y):
    k = y - R.Y0Y; ch = chord_at(k)
    b = min(2, int(R.level(N[y]) * 2.999))
    return tones(ch)[min(5, b + MOTIF[k % 8])]
def extra(n): return 0 if n < 2 else (1 if n < 10 else (2 if n < 50 else 3))
BREAK_BARS = {int((R.tyr(y) - T0) // BAR) for y in R.BREAKS}

EV = []          # (t, kind, {m, d, v}) — data layer, also the Atelier score
GROOVE = []      # (t, kind, {...}) — loop rendered outside EV, rewritten for the Atelier
for y in YEARS:
    k = y - R.Y0Y; t = R.tyr(y); ch = chord_at(k); n = N[y]
    if n == 0: continue                                            # silent beat: no movie that year
    v = .75 if y == R.Y1Y else 1.0
    m = data_note(y)
    EV.append((t, "box", {"m": m, "d": .9, "v": v}))
    tn = tones(ch, 5)
    for j in range(extra(n)):
        EV.append((t + (j + 1) * BEAT / 4, "box", {"m": tn[(MOTIF[(k + j + 1) % 8] + 2) % 6] + 0, "d": .35, "v": .42 * v}))
    if y in R.BREAKS:
        EV.append((t, "low", {"m": 44, "d": 1.6, "v": 1.0}))       # Ab2 under the chord: the break
    if y == R.REC_Y:
        for i, dd in enumerate((0, 4, 7, 12, 16, 19, 24, 28)): EV.append((t + i * BEAT / 4, "arp", {"m": 60 + dd, "d": .4, "v": 1.0}))
        EV.append((t, "crash", {"v": 1.0}))
        for c in (60, 64, 67, 72): EV.append((t, "bellchord", {"m": c, "d": 2.5, "v": 1.0}))
    if y in (1977, 2011):
        EV.append((t, "crash", {"v": .6}))
EV.append((0.05, "box", {"m": 72, "d": 1.2, "v": .9}))                        # accroche: first sound at 0.05 s
EV.append((0.05, "sleigh", {"v": .8}))
EV.append((T_END, "bellchord", {"m": 72, "d": 3.0, "v": .8}))
EV.sort(key=lambda e: e[0])

nb = int(round(T_END / BAR))
for b in range(nb):
    tb = b * BAR; kb = b - 1
    ch = PROG[kb % 4] if kb >= 0 else PROG[0]
    yr = R.year_at(tb + 1e-3)
    GROOVE.append((tb, "pad", {"ch": [55 + c for c in ch], "d": BAR, "v": .7 if yr < 1977 else 1.0}))
    if kb < 0 or tb >= T_END - BAR - 1e-6:
        continue
    brk = kb in BREAK_BARS
    root = 36 + ch[0] % 12
    for i in range(4):
        t = tb + i * BEAT
        if brk: continue
        # sleigh bells
        if yr >= 2011:
            for q in range(4): GROOVE.append((t + q * BEAT / 4, "sleigh", {"v": .8 if q % 2 == 0 else .45}))
        elif yr >= 1977:
            GROOVE.append((t, "sleigh", {"v": .7})); GROOVE.append((t + BEAT / 2, "sleigh", {"v": .45}))
        # drums
        if yr >= 2011 or (yr >= 1991 and i % 2 == 0): GROOVE.append((t, "kick", {"v": 1.0 if yr >= 2011 else .8}))
        if yr >= 1991 and i % 2: GROOVE.append((t, "snare", {"v": 1.0 if yr >= 2011 else .6}))
        if yr >= 2011 and i % 2: GROOVE.append((t, "clap", {"v": .8}))
        # bass
        if yr >= 1991:
            GROOVE.append((t, "bass", {"m": root + [0, 7, 12, 7][i], "d": BEAT * .8, "v": 1.0}))
        elif yr >= 1977 and i % 2 == 0:
            GROOVE.append((t, "bass", {"m": root + (0 if i == 0 else 7), "d": BEAT * .5, "v": .9}))
    if brk:
        GROOVE.append((tb, "bass", {"m": 32, "d": BAR * .9, "v": .8}))
GROOVE.append((T_REC - 2 * BAR, "riser", {"d": 2 * BAR, "v": .8}))
GROOVE.append((T_END - BAR, "pad", {"ch": [48, 55, 60, 64, 67], "d": TOTAL - T_END + BAR, "v": 1.0}))
GROOVE.sort(key=lambda e: e[0])

ATELIER_KIND = {"box": "bell", "low": "horn", "bellchord": "bell", "sleigh": "tick", "clap": "snare"}
ATELIER_SECS = [("intro", 0.0, T0), ("1938-1959", T0, R.tyr(1960)), ("1960-1984", R.tyr(1960), R.tyr(1985)),
                ("1985-2004", R.tyr(1985), R.tyr(2005)), ("2005-2022", R.tyr(2005), T_END), ("fin", T_END, TOTAL)]
def atelier_events():
    return [(t, k, kw) for t, k, kw in GROOVE]

def sleigh(g):
    """a shake of small bells: a cluster of inharmonic high partials + a little noise"""
    n = int(.16 * SR); tt = np.arange(n) / SR
    rng = np.random.RandomState(11)
    s = np.zeros(n)
    for f in rng.uniform(4200, 8600, 7):
        s += np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) * np.exp(-tt * rng.uniform(25, 45))
    s += .5 * highpass(rng.randn(n), 6000) * np.exp(-tt * 40)
    am = 1 + .5 * np.sin(2 * np.pi * 38 * tt)
    return g * s * am / 7

def musicbox(f, d):
    n = int(2.0 * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 6)
         + .25 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 18))
    return s * env(n, .002, d)

def render_audio(path):
    L = np.zeros(int((TOTAL + 1.5) * SR))
    for t, k, kw in GROOVE:
        v = kw.get("v", 1.0)
        if k == "pad": put(L, t, pad(kw["ch"], kw["d"], .0032 * v))
        elif k == "kick": put(L, t, kick(.22 * v, 80, 46))
        elif k == "snare": put(L, t, noise(.18, 6000, 22, 31 + int(t * 50) % 97, 1200), .07 * v)
        elif k == "clap": put(L, t, noise(.10, 5000, 30, 7 + int(t * 50) % 89, 900), .06 * v)
        elif k == "sleigh": put(L, t, sleigh(.10 * v))
        elif k == "bass":
            nn = int(kw["d"] * SR); tt = np.arange(nn) / SR
            put(L, t, .16 * v * (np.sin(2 * np.pi * mtof(kw["m"]) * tt) + .3 * np.sin(4 * np.pi * mtof(kw["m"]) * tt)) * np.exp(-tt * 6) * np.minimum(1, tt / .004))
        elif k == "riser":
            nn = int(kw["d"] * SR); s = highpass(np.random.RandomState(3).randn(nn), 3000)
            put(L, t, .025 * s * np.linspace(0, 1, nn) ** 2)
    for t, k, kw in EV:
        v = kw.get("v", 1.0)
        if k == "box": put(L, t, .11 * v * musicbox(mtof(kw["m"]), kw["d"] * .6))
        elif k == "low":
            nn = int(BEAT * kw["d"] * SR)
            put(L, t, .05 * v * lowpass(saw(mtof(kw["m"]), BEAT * kw["d"], (.99, 1.0, 1.01)), 700) * env(nn, .03, .6))
        elif k == "crash": put(L, t, noise(1.8, 9000, 2.0, 77, 3000), .07 * v)
        elif k == "sleigh": put(L, t, sleigh(.12 * v))
        elif k == "arp": put(L, t, .09 * v * musicbox(mtof(kw["m"]), .5)); put(L, t, .03 * v * bell(mtof(kw["m"]), .5))
        elif k == "bellchord": put(L, t, .06 * v * bell(mtof(kw["m"]), kw["d"] * .5, dur=3.0))
    x = reverb(L, .28)[: int(TOTAL * SR)]
    f = int(.8 * SR); x[-f:] *= np.linspace(1, 0, f)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    st = np.stack([x, np.roll(x, int(.011 * SR)) * .97], 1)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))
    print(path, round(TOTAL, 2), "s", len(EV), "data events", len(GROOVE), "groove events")

if __name__ == "__main__":
    render_audio(sys.argv[1])
