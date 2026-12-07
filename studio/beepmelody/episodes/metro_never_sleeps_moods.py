"""metro-never-sleeps (week, 168 h) — co-pilot step 2: three ~8 s mood excerpts on the busiest passage
(Wednesday 06:00 -> Thursday 04:00: morning rush, the week's peak hour Wed 17:00, the night).

Musical plan (shared by the 3 moods, from the data):
  grid: 12/8, 1 hour = 1 eighth note, 1 bar = 12 hours, 1 day = 2 bars (168 h = 14 bars ~ 58 s at 58 BPM dotted-quarter)
        -> the subject's own musical thing: a 24-hour day is two bars of 12/8, the city's shuffle.
  each hour = one note; entries -> degree inside the current chord (square-root scale 5,000..455,000 -> 6 chord tones, 1.5 octave)
  curve -> arrangement: night (< 30k/h) = bass + note only; day = + hats; rush (> 250k/h) = full kit + doubling an octave below
  break = the weekend (no rush: the kit thins out, chords brighten); drop = the week's peak hour (Wed 17:00, arpeggio + crash)
  accident = Friday night: past midnight the notes keep coming (Sat 00:00 > 45k/h)
usage: python3 metro_never_sleeps_moods.py <outdir>
"""
import csv, os, sys, wave, math
import numpy as np
from us_roads_moods_lib import (SR, mtof, env, lowpass, highpass, put, reverb, noise, kick,
                                marimba, bell, saw, piano, pad)

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = list(csv.DictReader(open(os.path.join(HERE, "metro_never_sleeps_week.csv"), encoding="utf-8")))
VAL = [int(r["entries"]) for r in ROWS]          # 168 values, Mon 00h .. Sun 23h
PEAK = int(np.argmax(VAL))                       # Wed 17h
H0, H1 = 2 * 24 + 6, 3 * 24 + 4                  # Wed 06h .. Thu 04h (23 hours)
EIGHTH = 60 / 174.0                              # dotted quarter = 58 BPM

def deg(v):
    x = (math.sqrt(max(v, 5000)) - math.sqrt(5000)) / (math.sqrt(455000) - math.sqrt(5000))
    return int(round(min(1, x) * 5))

def tone(chord, d):
    t = []; o = 0
    while len(t) < 10:
        t += [m + 12 * o for m in chord]; o += 1
    return t[d]

MOODS = {
    # Dm7 Gm7 Bbmaj7 A7 — night jazz, upright bass, brushes, Rhodes, vibraphone
    "jazz":   [[62, 65, 69, 72], [55, 58, 62, 65], [58, 62, 65, 69], [57, 61, 64, 67]],
    # Am F C G — boom-bap shuffle, saw bass, punchy kit, square lead
    "boombap": [[57, 60, 64], [53, 57, 60], [60, 64, 67], [55, 59, 62]],
    # Fmaj7 G/F Em7 Am7 — airy: pads, marimba, soft pulses
    "airy":   [[53, 57, 60, 64], [55, 59, 62, 67], [52, 55, 59, 62], [57, 60, 64, 67]],
}

def sq(f, dur, duty=.25):
    n = int(dur * SR); tt = np.arange(n) / SR
    return np.where((f * tt) % 1 < duty, 1., -1.) * env(n, .002, dur * .5)

def pluck(f, dur=.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2*np.pi*f*tt) + .3*np.sin(4*np.pi*f*tt)) * env(n, .005, .18)

def render(mood, out):
    prog = MOODS[mood]
    nh = H1 - H0 + 1
    dur = nh * EIGHTH + 1.6
    n = int(dur * SR)
    lead = np.zeros(n); bed = np.zeros(n); drums = np.zeros(n)
    for k in range(nh):
        g_h = H0 + k; t = k * EIGHTH; v = VAL[g_h]
        bar = g_h // 12; pos = g_h % 12
        ch = prog[bar % len(prog)]
        night, rush = v < 30000, v > 250000
        # --- bed (bass + chords), on the dotted-quarter beats
        if pos % 3 == 0:
            beat = pos // 3
            if mood == "jazz":
                walk = [ch[0], ch[2], ch[1] + 12 if beat == 2 else ch[3], ch[0] + 7][beat] - 24
                put(bed, t, .22 * pluck(mtof(walk), .6))
                if beat in (0, 2): put(bed, t + EIGHTH * 2, sum(.035 * piano(mtof(m - 12), .35) for m in ch))
            elif mood == "boombap":
                put(bed, t, .07 * lowpass(saw(mtof(ch[0] - 24), EIGHTH * 2.6), 700) * env(int(EIGHTH * 2.6 * SR), .005, .5))
            else:
                if pos == 0: put(bed, t, pad([m - 12 for m in ch], 12 * EIGHTH + .2, .009))
                put(bed, t, .08 * np.sin(2*np.pi*mtof(ch[0]-24)*np.arange(int(EIGHTH*3*SR))/SR) * env(int(EIGHTH*3*SR), .02, .6))
        # --- drums: density follows the curve
        if mood == "jazz":
            if not night: put(drums, t, (.05 if pos % 3 == 0 else .025) * noise(.18, 6000, 14, g_h, hp=2500))  # brushes
            if rush and pos % 6 == 3: put(drums, t, .09 * noise(.15, 3000, 20, 500 + g_h, hp=700))        # snare
            if pos % 6 == 0 and not night: put(drums, t, kick(.12, 60, 44))
        elif mood == "boombap":
            if pos % 6 == 0: put(drums, t, kick(.26 if not night else .14))
            if not night and pos % 6 == 3: put(drums, t, .16 * noise(.18, 5000, 18, 700 + g_h, hp=800))
            if not night: put(drums, t, .022 * noise(.04, 7000, 70, 900 + g_h, hp=4500))
            if rush:  # 16th triplet hats
                put(drums, t + EIGHTH / 2, .014 * noise(.03, 7000, 80, 1300 + g_h, hp=5000))
                if pos % 3 == 2: put(drums, t + EIGHTH * .66, kick(.12))
        else:
            if not night and pos % 6 == 0: put(drums, t, kick(.10, 55, 40))
            if not night: put(drums, t + .02, .015 * noise(.06, 9000, 50, 1500 + g_h, hp=5000))
        # --- the data note (1 hour = 1 note)
        m = tone(ch, deg(v))
        if mood == "jazz":   s = bell(mtof(m), .5, 1.0, 4.0, 1.4); g = .20
        elif mood == "boombap": s = sq(mtof(m), .2, .25); g = .07
        else:                s = marimba(mtof(m), .35); g = .20
        gain = g * (0.55 + 0.45 * deg(v) / 5)
        put(lead, t, gain * s)
        if rush:  # octave doubling (below) at rush hour
            put(lead, t + .01, .5 * gain * (marimba(mtof(m - 12), .3) if mood != "boombap" else sq(mtof(m - 12), .12, .125)))
        if g_h == PEAK:  # the week's peak hour: arpeggio over the chord + crash
            for j, d in enumerate((0, 2, 4, 5, 6)):
                mm = tone(ch, d) + (12 if mood == "airy" else 0)
                tj = t + (j + 1) * EIGHTH / 2
                s2 = sq(mtof(mm), .14, .5) * .4 if mood == "boombap" else bell(mtof(mm), .5, .8, 2.0, 1.2)
                put(lead, tj, .14 * s2)
            put(drums, t, .10 * noise(1.4, 9000, 2.5, 4242, hp=2500))
    if mood == "boombap": lead = lowpass(lead, 2600)  # soft square, nothing shrill
    mix = reverb(lead, .40 if mood == "airy" else (.30 if mood == "jazz" else .15)) + bed + drums
    mix = highpass(mix, 30)
    fade = np.ones(n); fn = int(1.0 * SR); fade[-fn:] = np.linspace(1, 0, fn); mix *= fade
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    wav = os.path.join(out, f"metro_{mood}.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return wav

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    print("peak:", ROWS[PEAK]["day"], ROWS[PEAK]["hour"], VAL[PEAK], "| excerpt hours:", H1 - H0 + 1)
    print("degrees:", [deg(VAL[h]) for h in range(H0, H1 + 1)])
    for m in MOODS: print(render(m, out))
