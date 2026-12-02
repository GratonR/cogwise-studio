"""BeepMelody · US roads — full music track. REWORK r1 (2 Dec 2026): « Moteur » chosen by Guillaume (decision-us-roads-r1),
replacing the step-2 « Road trip clair » (F major, marimba). Remark: « not grave / rhythmic enough ».
Loop: Em - C - Am - B, 100 BPM, one year = one beat (clock from us_roads.py: same T0, tyr(), T_END, TOTAL).
Data -> degree inside the current chord: base index from log(rate) (the safer, the higher: 0 in 1921 -> 2 by the 1990s)
+ a 2-bar motif (0 1 2 1 | 0 1 3 2) over 6 chord tones = 1.5 octave; voice = brassy detuned saw. No glissando.
Groove grows with the curve: 1921 kick on 1 & 3 + bass in 8ths · 1946 kick 4/4 + motor bass in 16ths · 1970 claps on 2 & 4
· 1995 16th hats. Breaks: 1943 and 2020 (rate went UP) = drums cut for the bar, low flat-2nd brass note.
Big yearly drop (> 8 %) = the beat before is cut (the engine stalls), then crash + kick on the year (it starts again);
milestone = low brass chord; 2014 record low = crash + rising E-minor arpeggio, riser 2 bars before; 2025 (est.) = softer note.
    python3 us_roads_audio.py <music.wav>        (or: python3 us_roads.py audio <music.wav>)
"""
import sys, os
import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import us_roads as R
from us_roads_moods_lib import (SR, mtof, env, lowpass, highpass, put, reverb, noise, kick, bell, saw, pad)

BEAT, BAR, T0, TOTAL, T_END, T_REC = R.BEAT, R.BAR, R.T0, R.TOTAL, R.T_END, R.T_REC
YEARS, RATE = R.YEARS, R.RATE
MILE = {y for y, _ in R.MIL}
PROG = [[4, 7, 11], [0, 4, 7], [9, 12, 16], [11, 15, 18]]       # Em C Am B
MOTIF = [0, 1, 2, 1, 0, 1, 3, 2]
def chord_at(k): return PROG[(k // 4) % 4]                       # k = beat index from T0
def tones(ch, base=4):
    return sorted(base * 12 + c + 12 * o for o in range(3) for c in ch)[:6]
def data_note(y):
    k = y - R.Y0Y; ch = chord_at(k)
    b = min(2, int(R.level(RATE[y]) * 3))
    return tones(ch)[min(5, b + MOTIF[k % 8])]

STALL = {R.tyr(y) - BEAT for y in R.BIGDROP if y != R.REC_Y}    # beats cut before a big drop
def stalled(t): return any(abs(t - s) < BEAT * .5 and t >= s - 1e-6 for s in STALL)

EV = []          # (t, kind, {m, d, v}) — data layer, also the Atelier score
GROOVE = []      # (t, kind, {m|ch, d, v}) — loop rendered outside EV, rewritten for the Atelier
for y in YEARS:
    k = y - R.Y0Y; t = R.tyr(y); ch = chord_at(k)
    if y in R.RISE:
        EV.append((t, "brass", {"m": tones(ch)[0] - 11, "d": .9, "v": 1.0}))     # flat 2nd under the chord: the break
        continue
    est = y in R.EST
    EV.append((t, "brass", {"m": data_note(y), "d": .8, "v": .6 if est else 1.0}))
    if R.drop(y) > .08 and y != R.REC_Y:
        EV.append((t, "crash", {"v": .7})); EV.append((t, "kick", {"v": 1.2}))
    if y in MILE:
        for c in ch: EV.append((t, "brass_low", {"m": 48 + c % 12, "d": 1.5, "v": 1.0}))
    if y == R.REC_Y:
        for i, d in enumerate((0, 3, 7, 12, 15, 19, 24)): EV.append((t + i * BEAT / 4, "arp", {"m": 64 + d, "d": .3, "v": 1.0}))
        EV.append((t, "crash", {"v": 1.0}))
EV.append((0.05, "bell", {"m": 76, "d": 1.2, "v": .9}))                         # accroche: first sound at 0.05 s
EV.append((T_END - BAR, "bell", {"m": 64, "d": 1.6, "v": .7}))
EV.sort(key=lambda e: e[0])

RISE_BARS = {int((R.tyr(y) - T0) // BAR) for y in R.RISE}
nb = int(round(T_END / BAR))
for b in range(nb):
    tb = b * BAR; kb = b - 1
    ch = PROG[kb % 4] if kb >= 0 else PROG[0]
    yr = R.year_at(tb + 1e-3)
    GROOVE.append((tb, "pad", {"ch": [52 + c for c in ch], "d": BAR, "v": .8 if yr < 1970 else 1.0}))
    if kb < 0 or kb in RISE_BARS or tb >= T_END - BAR:
        if kb in RISE_BARS: GROOVE.append((tb, "bass", {"m": 28 + (ch[0] + 1) % 12, "d": BAR * .9, "v": 1.0}))
        if kb < 0: GROOVE.append((tb, "bass", {"m": 28 + 4, "d": BAR * .9, "v": .7}))
        continue
    for i in range(4):
        t = tb + i * BEAT
        if stalled(t): continue
        if yr >= 1946 or i % 2 == 0: GROOVE.append((t, "kick", {"v": 1.0}))
        if yr >= 1970 and i % 2: GROOVE.append((t, "clap", {"v": 1.0}))
        GROOVE.append((t + BEAT / 2, "hat", {"v": .7}))
        if yr >= 1995: GROOVE.append((t + BEAT / 4, "hat", {"v": .35})); GROOVE.append((t + 3 * BEAT / 4, "hat", {"v": .35}))
        subs = 4 if yr >= 1946 else 2
        for q in range(subs):
            GROOVE.append((t + q * BEAT / subs, "bass", {"m": 28 + ch[0] % 12, "d": BEAT * (.22 if subs == 4 else .45), "v": 1.0 if q == 0 else .6}))
GROOVE.append((T_REC - 2 * BAR, "riser", {"d": 2 * BAR, "v": .8}))
GROOVE.append((T_END, "pad", {"ch": [40, 52, 59, 64, 67], "d": TOTAL - T_END, "v": 1.0}))
GROOVE.sort(key=lambda e: e[0])

ATELIER_KIND = {"brass": "horn", "brass_low": "horn", "clap": "snare"}
ATELIER_SECS = [("intro", 0.0, T0), ("1921-1945", T0, R.tyr(1946)), ("1946-1969", R.tyr(1946), R.tyr(1970)),
                ("1970-1994", R.tyr(1970), R.tyr(1995)), ("1995-2025", R.tyr(1995), T_END), ("fin", T_END, TOTAL)]
def atelier_events():
    return [(t, k, kw) for t, k, kw in GROOVE]

def render_audio(path):
    L = np.zeros(int((TOTAL + 1.5) * SR))
    for t, k, kw in GROOVE:
        v = kw.get("v", 1.0)
        if k == "pad": put(L, t, pad(kw["ch"], kw["d"], .0045 * v))
        elif k == "kick": put(L, t, kick(.27 * v, 85, 45))
        elif k == "clap": put(L, t, noise(.12, 5000, 30, 30 + int(t * 50) % 97, 900), .10 * v)
        elif k == "hat": put(L, t, noise(.04, 9000, 120, int(t * 1000) % 977, 5000), .03 * v)
        elif k == "bass":
            n = int(kw["d"] * SR); tt = np.arange(n) / SR
            put(L, t, .08 * v * lowpass(saw(mtof(kw["m"]), kw["d"]), 420) * np.exp(-tt * 9))
        elif k == "riser":
            n = int(kw["d"] * SR); s = highpass(np.random.RandomState(3).randn(n), 2000)
            put(L, t, .03 * s * np.linspace(0, 1, n) ** 2)
    for t, k, kw in EV:
        v = kw.get("v", 1.0)
        if k == "brass":
            nn = int(BEAT * kw["d"] * SR)
            put(L, t, .085 * v * lowpass(saw(mtof(kw["m"]), BEAT * kw["d"], (.99, 1.0, 1.01)), 1700) * env(nn, .015, .25))
        elif k == "brass_low":
            nn = int(BEAT * kw["d"] * SR)
            put(L, t, .04 * v * lowpass(saw(mtof(kw["m"]), BEAT * kw["d"], (.99, 1.0, 1.01)), 1100) * env(nn, .03, .5))
        elif k == "kick": put(L, t, kick(.3 * v, 60, 35))
        elif k == "crash": put(L, t, noise(1.6, 9000, 2.2, 77, 2500), .10 * v)
        elif k == "bell": put(L, t, .10 * v * bell(mtof(kw["m"]), kw["d"]))
        elif k == "arp":
            nn = int(.3 * SR)
            put(L, t, .07 * v * lowpass(saw(mtof(kw["m"]), .3, (.99, 1.0, 1.01)), 2500) * env(nn, .01, .2))
            put(L, t, .05 * v * bell(mtof(kw["m"] + 12), .5))
    x = reverb(L, .2)[: int(TOTAL * SR)]
    f = int(.8 * SR); x[-f:] *= np.linspace(1, 0, f)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    st = np.stack([x, np.roll(x, int(.011 * SR)) * .97], 1)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))
    print(path, round(TOTAL, 2), "s", len(EV), "data events", len(GROOVE), "groove events")

if __name__ == "__main__":
    render_audio(sys.argv[1])
