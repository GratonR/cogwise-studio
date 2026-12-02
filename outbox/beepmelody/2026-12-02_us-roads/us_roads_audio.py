"""BeepMelody · US roads — full music track (co-pilot step 2 = A · Road trip clair, step 3 = sunset palette).
Loop: F - C - Dm - Bb, 96 BPM, one year = one beat (clock from us_roads.py: same T0, tyr(), T_END, TOTAL).
Data -> degree inside the current chord: base index from log(rate) (the safer, the higher: 0 in 1921 -> 2 by the 1990s)
+ a 2-bar hummable motif (0 1 2 1 | 0 1 3 2), over 6 chord tones = 1.5 octave. No raw frequency, no glissando.
Four beats: (a) motif from 1921 · (b) same motif, octave echo + walking bass from 1946 · (c) breaks: 1943 and 2020
(rates went UP) = the groove drops out for the bar and the marimba plays a flat 2nd under the chord ·
(d) drop: 2014 record low = crash + rising arpeggio over 2 octaves, then the full groove. 2025 (est.) = last, softer note.
Big yearly drop (> 8 %) = the next 3 chord tones up (fill); milestone = soft bell.
    python3 us_roads_audio.py <music.wav>        (or: python3 us_roads.py audio <music.wav>)
"""
import sys, os, math
import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import us_roads as R
from us_roads_moods_lib import (SR, mtof, env, lowpass, highpass, put, reverb, noise, kick, marimba, bell, pad)

BEAT, BAR, T0, TOTAL, T_END, T_REC = R.BEAT, R.BAR, R.T0, R.TOTAL, R.T_END, R.T_REC
YEARS, RATE = R.YEARS, R.RATE
MILE = {y for y, _ in R.MIL}
PROG = [[5, 9, 12], [0, 4, 7], [2, 5, 9], [10, 14, 17]]       # F C Dm Bb
MOTIF = [0, 1, 2, 1, 0, 1, 3, 2]
def chord_at(k): return PROG[(k // 4) % 4]                     # k = beat index from T0
def tones(ch, base=5):
    out = sorted(base * 12 + c + 12 * o for o in range(3) for c in ch)
    return out[:6]
def data_note(y):
    k = y - R.Y0Y; ch = chord_at(k)
    b = min(2, int(R.level(RATE[y]) * 3))
    return tones(ch)[min(5, b + MOTIF[k % 8])]

EV = []          # (t, kind, {m, d, v}) — data layer, also the Atelier score
GROOVE = []      # (t, kind, {m|ch, d, v}) — loop rendered outside EV, rewritten for the Atelier
for y in YEARS:
    k = y - R.Y0Y; t = R.tyr(y); ch = chord_at(k)
    if y in R.RISE:
        EV.append((t, "marimba", {"m": tones(ch)[0] - 11, "d": .5, "v": .9}))   # flat 2nd under the chord: the break
        continue
    est = y in R.EST
    n = data_note(y)
    EV.append((t, "marimba", {"m": n, "d": .25, "v": .6 if est else 1.0}))
    if y >= 1946 and not est: EV.append((t + BEAT * .75, "marimba_echo", {"m": n + 12 if n + 12 <= 86 else n - 12, "d": .15, "v": .4}))
    if R.drop(y) > .08 and y != R.REC_Y:
        up = [m for m in sorted(5 * 12 + c + 12 * o for o in range(4) for c in ch) if m > n][:3]   # next chord tones up
        for i, m in enumerate(up): EV.append((t + BEAT * .25 * (i + 1), "marimba", {"m": m, "d": .18, "v": .55}))
    if y in MILE: EV.append((t, "bell", {"m": 84 + ch[0] % 12, "d": .8, "v": .8}))
    if y == R.REC_Y:
        root = 65                                                                   # the drop: arpeggio F A C F A C F
        for i, d in enumerate((0, 4, 7, 12, 16, 19, 24)): EV.append((t + i * BEAT / 4, "arp", {"m": root + d, "d": .3, "v": 1.0}))
        EV.append((t, "crash", {"v": 1.0}))
# accroche: first sound at 0.05 s (title on screen) + end chord
EV.append((0.05, "bell", {"m": 77, "d": 1.2, "v": .9}))
EV.append((T_END - BAR, "bell", {"m": 77, "d": 1.6, "v": .7}))
EV.sort(key=lambda e: e[0])

# ---- groove: bars from 0 (intro bar) to T_END, then the outro pad
RISE_BARS = {int((R.tyr(y) - T0) // BAR) for y in R.RISE}
nb = int(round((T_END) / BAR))
for b in range(nb):
    tb = b * BAR; kb = b - 1                                     # bar index in the year grid (-1 = intro)
    ch = PROG[kb % 4] if kb >= 0 else PROG[0]
    yr = R.year_at(tb + 1e-3)
    GROOVE.append((tb, "pad", {"ch": [60 + c for c in ch], "d": BAR, "v": .8 if yr < 1995 else 1.0}))
    if kb < 0 or kb in RISE_BARS or tb >= T_END - BAR:         # intro, breaks, last bar: no drums
        if kb in RISE_BARS: GROOVE.append((tb, "bass", {"m": 36 + (ch[0] + 1) % 12, "d": BAR * .9, "v": .8}))
        continue
    for i in range(4):
        t = tb + i * BEAT
        if i % 2 == 0: GROOVE.append((t, "kick", {"v": 1.0}))
        elif yr >= 1970: GROOVE.append((t, "snare", {"v": .8}))
        GROOVE.append((t + BEAT / 2, "hat", {"v": .6}))
        if yr >= 1995: GROOVE.append((t + BEAT / 4, "hat", {"v": .35})); GROOVE.append((t + 3 * BEAT / 4, "hat", {"v": .35}))
        if yr >= 1946:                                            # walking bass: root, 5th, octave, 5th
            GROOVE.append((t, "bass", {"m": 36 + ch[0] % 12 + (0, 7, 12, 7)[i], "d": BEAT * .85, "v": .9}))
        elif i == 0:
            GROOVE.append((t, "bass", {"m": 36 + ch[0] % 12, "d": BAR * .9, "v": .9}))
# riser into the drop (2 bars before 2014)
GROOVE.append((T_REC - 2 * BAR, "riser", {"d": 2 * BAR, "v": .8}))
GROOVE.append((T_END, "pad", {"ch": [53, 60, 65, 69], "d": TOTAL - T_END, "v": 1.0}))
GROOVE.sort(key=lambda e: e[0])

ATELIER_KIND = {"marimba": "mallet", "marimba_echo": "mallet"}
ATELIER_SECS = [("intro", 0.0, T0), ("1921-1945", T0, R.tyr(1946)), ("1946-1969", R.tyr(1946), R.tyr(1970)),
                ("1970-1994", R.tyr(1970), R.tyr(1995)), ("1995-2025", R.tyr(1995), T_END), ("fin", T_END, TOTAL)]
def atelier_events():
    return [(t, k, kw) for t, k, kw in GROOVE]

def render_audio(path):
    L = np.zeros(int((TOTAL + 1.5) * SR))
    for t, k, kw in GROOVE:
        v = kw.get("v", 1.0)
        if k == "pad": put(L, t, pad(kw["ch"], kw["d"], .006 * v))
        elif k == "kick": put(L, t, kick(.12 * v, 70, 44))
        elif k == "snare": put(L, t, noise(.12, 5000, 24, int(t * 100), 1200), .045 * v)
        elif k == "hat": put(L, t, noise(.03, 9000, 140, int(t * 1000) % 977, 6000), .025 * v)
        elif k == "bass":
            n = int(kw["d"] * SR); tt = np.arange(n) / SR
            put(L, t, .08 * v * lowpass(np.sin(2 * np.pi * mtof(kw["m"]) * tt) + .3 * np.sin(4 * np.pi * mtof(kw["m"]) * tt), 400) * env(n, .005, max(.2, kw["d"] / 2)))
        elif k == "riser":
            n = int(kw["d"] * SR); s = highpass(np.random.RandomState(3).randn(n), 2000)
            put(L, t, .03 * s * np.linspace(0, 1, n) ** 2)
    for t, k, kw in EV:
        v = kw.get("v", 1.0)
        if k in ("marimba", "marimba_echo"):
            put(L, t, (.13 if k == "marimba" else .12) * v * marimba(mtof(kw["m"]), kw["d"]))
        elif k == "bell": put(L, t, .10 * v * bell(mtof(kw["m"]), kw["d"]))
        elif k == "arp": put(L, t, .12 * v * marimba(mtof(kw["m"]), .3)); put(L, t, .05 * v * bell(mtof(kw["m"] + 12), .5))
        elif k == "crash": put(L, t, noise(1.6, 9000, 2.2, 77, 3000), .07 * v)
    x = reverb(L, .28, 1.0)[: int(TOTAL * SR)]
    f = int(.8 * SR); x[-f:] *= np.linspace(1, 0, f)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    st = np.stack([x, np.roll(x, int(.011 * SR)) * .97], 1)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))
    print(path, round(TOTAL, 2), "s", len(EV), "data events", len(GROOVE), "groove events")

if __name__ == "__main__":
    render_audio(sys.argv[1])
