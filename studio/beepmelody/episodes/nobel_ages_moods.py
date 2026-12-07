"""nobel-ages — co-pilot step 2: three 8 s mood excerpts on the busiest passage (2005-2020).

Musical plan (shared by the 3 moods, from the data):
  grid: 1 year = 1 beat at 120 BPM (1901-2026 = 126 beats ≈ 63 s + intro/outro)
  each year = a quick strum of its laureates (6-per-beat grid; shared prizes stack as chords)
  age -> degree inside the current chord: young = high, old = low (1.5 octave max: 6 chord tones)
  the record range: a new youngest/oldest record = accent + arpeggio over the widened span
  break = 1940-42 (no prize: drums drop out); drop = 2014 Malala 17 / 2018 Ashkin 96 / 2019 Goodenough 97
usage: python3 nobel_ages_moods.py <outdir>
"""
import csv, os, sys
import numpy as np
from collections import defaultdict
from us_roads_moods_lib import (SR, mtof, env, lowpass, highpass, put, reverb, noise, kick,
                                marimba, bell, saw, piano, pad)

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = list(csv.DictReader(open(os.path.join(HERE, "nobel_ages.csv"), encoding="utf-8")))
Y0, Y1 = 2005, 2020  # excerpt window: 16 years = 16 beats = 8 s at 120 BPM
BPM = 120.0; BEAT = 60 / BPM

# records (youngest / oldest so far), from the CSV
REC = {}
lo, hi = 999, 0
for i, r in enumerate(ROWS):
    a = int(r["value"])
    if i == 0: lo = hi = a; continue
    if a < lo: lo = a; REC[i] = "young"
    if a > hi: hi = a; REC[i] = "old"

by_year = defaultdict(list)
for i, r in enumerate(ROWS): by_year[int(r["date"][:4])].append(i)

def age_deg(a):  # 17..97 -> 0..5 (0 = oldest = lowest), 6 chord tones ~ 1.5 octave
    return int(round((97 - a) / 80 * 5))

def chord_notes(root_tones, deg):
    """deg 0..9 over chord tones stacked from the root, ~1.5 octave"""
    tones = []
    o = 0
    while len(tones) < 10:
        for t in root_tones:
            tones.append(t + 12 * o)
        o += 1
    return tones[deg]

def strum_times(t0, n):
    slots = BEAT / 6
    return [t0 + min(k, 5) * slots for k in range(n)]

def render(mood, out):
    dur = (Y1 - Y0 + 1) * BEAT + 1.2
    n = int(dur * SR)
    lead = np.zeros(n); bed = np.zeros(n); drums = np.zeros(n)
    if mood == "waltz":
        # 3/4, D major: D - Bm - G - A (1 bar = 3 years)
        prog = [[62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64]]; bar = 3
    elif mood == "arcade":
        prog = [[57, 60, 64], [53, 57, 60], [60, 64, 67], [55, 59, 62]]; bar = 4  # Am F C G
    else:
        prog = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]; bar = 4  # Fmaj7 Em7 Dm7 Cmaj7
    nbeats = Y1 - Y0 + 1
    for b in range(nbeats + 1):
        t = b * BEAT
        ch = prog[(b // bar) % len(prog)]
        pos = b % bar
        if mood == "waltz":
            if pos == 0:
                put(bed, t, 0.22 * piano(mtof(ch[0] - 24), .6))
                put(drums, t, kick(.16, 70, 44))
            else:
                for m in ch: put(bed, t, 0.05 * piano(mtof(m - 12), .25))
                put(drums, t, 0.05 * noise(.08, 7000, 40, b, hp=3000))
        elif mood == "arcade":
            put(bed, t, 0.10 * lowpass(np.sign(np.sin(2*np.pi*mtof(ch[0]-24)*np.arange(int(BEAT*SR))/SR)), 1200) * env(int(BEAT*SR), .002, .3))
            put(bed, t + BEAT/2, 0.08 * lowpass(np.sign(np.sin(2*np.pi*mtof(ch[0]-12)*np.arange(int(BEAT*SR/2))/SR)), 1200) * env(int(BEAT*SR/2), .002, .15))
            if pos in (0, 2): put(drums, t, kick(.24))
            else: put(drums, t, 0.13 * noise(.18, 5000, 18, b, hp=800))
            for h in range(4): put(drums, t + h * BEAT / 4, 0.03 * noise(.04, 9000, 70, 100 + b * 4 + h, hp=5000))
        else:
            if pos == 0: put(bed, t, pad([m - 12 for m in ch], bar * BEAT + .1, .010))
            if pos == 0: put(drums, t, kick(.20, 60, 42))
            if pos == 2: put(drums, t, 0.08 * noise(.2, 3500, 14, b, hp=600))
            put(drums, t + BEAT / 2 + .03, 0.025 * noise(.05, 8000, 60, 300 + b, hp=4000))
            put(bed, t, 0.10 * np.sin(2*np.pi*mtof(ch[0]-24)*np.arange(int(BEAT*SR))/SR) * env(int(BEAT*SR), .01, .4))
    for b, y in enumerate(range(Y0, Y1 + 1)):
        t = b * BEAT
        ch = prog[(b // bar) % len(prog)]
        idx = by_year[y]
        # group by category (shared prize -> chord)
        cats = []
        for i in idx:
            c = ROWS[i]["category"]
            if not cats or cats[-1][0] != c: cats.append((c, [i]))
            else: cats[-1][1].append(i)
        for k, ((c, ii), ts) in enumerate(zip(cats, strum_times(t, len(cats)))):
            for i in ii:
                a = int(ROWS[i]["value"]); m = chord_notes(ch, age_deg(a))
                rec = REC.get(i)
                g = .9 if rec else .45
                if mood == "waltz": s = bell(mtof(m), .5 if not rec else 1.2, 1.2, 3.5, 1.6)
                elif mood == "arcade":
                    nn = int(.12 * SR); tt = np.arange(nn) / SR
                    s = (np.where((mtof(m) * tt) % 1 < .25, 1., -1.) * env(nn, .002, .07))
                    g *= .35
                else: s = marimba(mtof(m), .3 if not rec else .8)
                put(lead, ts, g * .22 * s)
                if rec:  # arpeggio over the widened span + accent
                    span = [chord_notes(ch, d) for d in (0, 2, 4, 5)]
                    if rec == "old": span = span[::-1]
                    for j, mm in enumerate(span):
                        tj = ts + BEAT / 2 + j * BEAT / 4
                        if mood == "arcade":
                            nn = int(.11 * SR); tt = np.arange(nn) / SR
                            put(lead, tj, .12 * np.where((mtof(mm + 12) * tt) % 1 < .5, 1., -1.) * env(nn, .002, .08))
                        else:
                            put(lead, tj, .16 * bell(mtof(mm + 12), .5, .8, 2.0, 1.2))
                    put(drums, ts, 0.10 * noise(1.2, 9000, 3, 999 + i, hp=2500))  # crash
    mix = reverb(lead, .35 if mood != "arcade" else .15) + bed + drums
    mix = highpass(mix, 30)
    fade = np.ones(n); fn = int(.8 * SR); fade[-fn:] = np.linspace(1, 0, fn)
    mix *= fade
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    import wave
    wav = os.path.join(out, f"nobel_{mood}.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return wav

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    print("records:", [(ROWS[i]["date"][:4], ROWS[i]["value"], ROWS[i]["label"], k) for i, k in REC.items()])
    for m in ("waltz", "arcade", "softsynth"): print(render(m, out))
