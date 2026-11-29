"""BeepMelody · Every #1 baby name since 1880 · co-pilot step 2: three 8 s mood excerpts on the busiest passage
(2007 -> 2025: Emma, Isabella, Sophia, Emma, Olivia / Jacob, Noah, Liam = 7 throne changes in 19 years).
Data -> music (same in the three moods; only tempo feel, metre, harmony and instruments change):
- one year = one step of the grid; 2.4 years/s in all moods (146 years -> ~61 s of data, + intro/outro = 64-70 s);
- two lanes: girls (high voice) and boys (low voice);
- each name owns a chord-tone offset (order of its first reign, mod 4): the name picks WHERE in the current chord its
  voice sits, the 2-bar motif (chord-tone steps 0-1-2-1) is the same for everybody -> same name = same tune,
  new name = the tune shifts (audible), always inside the chord, 1.5 octave max;
- a throne change = crown hit (bell + cymbal) + a 3-note rising flourish;
- length of the current reign (continuous) -> arrangement: the longer the reign, the softer/more filtered the voice
  (the 67-year Mary drone breathes), a new reign comes in bright;
- drop = last change (Olivia, 2019) then the final bar: arpeggio root-5th-octave-12th.
Usage: python3 baby_names_moods.py <baby_names.csv> <outdir>"""
import sys, csv, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 44100
ROWS = [(int(r["year"]), r["boy"], r["girl"]) for r in csv.DictReader(open(sys.argv[1]))]
OUT = sys.argv[2]
YPS = 2.4                      # years per second (all moods)
STEP = 1 / YPS
Y0 = 2007                      # excerpt window 2007 -> 2025
DUR = 8.0

def order(lane):
    seen = []
    for y, b, g in ROWS:
        n = b if lane == "boy" else g
        if n not in seen: seen.append(n)
    return {n: i for i, n in enumerate(seen)}
IDX = {"boy": order("boy"), "girl": order("girl")}

def events():
    """(t, lane, name, changed, reign_len) for the window, t snapped to the year grid"""
    ev, prev, start = [], {"boy": None, "girl": None}, {"boy": 0, "girl": 0}
    for y, b, g in ROWS:
        for lane, n in (("boy", b), ("girl", g)):
            ch = n != prev[lane]
            if ch: start[lane] = y
            prev[lane] = n
            if y >= Y0: ev.append(((y - Y0) * STEP, lane, n, ch and y > Y0, y - start[lane] + 1))
    return ev

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def lowpass(x, fc, o=2):
    b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
def highpass(x, fc, o=2):
    b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def put(buf, t, sig, g=1.0, pan=0.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf):
        buf[i:j, 0] += g * np.sqrt(.5 * (1 - pan)) * sig[:j - i]
        buf[i:j, 1] += g * np.sqrt(.5 * (1 + pan)) * sig[:j - i]
def reverb(x, mix=.35, size=1.0):
    out = x.copy()
    for d, g in [(.083, .5), (.127, .42), (.191, .35), (.263, .28), (.347, .22), (.461, .16), (.613, .11), (.83, .07)]:
        n = int(d * size * SR); out[n:] += g * .6 * x[:-n]
    return (1 - mix) * x + mix * np.stack([lowpass(out[:, k], 5000) for k in (0, 1)], 1)
def noise(dur, fc, dec, seed, hp=None):
    n = int(dur * SR); s = lowpass(np.random.RandomState(seed).randn(n), fc)
    if hp: s = highpass(s, hp)
    return s * np.exp(-np.arange(n) / SR * dec)
def kick(g=.3, f0=90, f1=45):
    n = int(.3 * SR); tt = np.arange(n) / SR
    return g * np.sin(2*np.pi*np.cumsum(f0*np.exp(-tt*16)+f1)/SR) * np.exp(-tt*12)

MOTIF = [0, 1, 2, 1]
def note(chord, lane, name, k, base):
    """chord = list of chord tones (midi, one octave); name offset + motif step -> chord tone"""
    i = IDX[lane][name] % 4 + MOTIF[k % 4]
    return chord[i % len(chord)] + 12 * (i // len(chord)) + base
def brightness(reign):            # long reign -> darker / softer
    return max(.45, 1 - .012 * reign)

def bell(f, dur=1.6):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2*np.pi*f*tt) + .5*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*4) + .3*np.sin(2*np.pi*f*5.4*tt)*np.exp(-tt*8)) * env(n, .002, .6)
def crown(L, t, top, seed):
    put(L, t, .10 * bell(mtof(top + 12)))
    put(L, t, noise(1.2, 9000, 3.5, seed, 3000), .05)

def finish(L, chord_at, drop_t, base, voice):
    for j, m in enumerate((0, 7, 12, 19)):
        put(L, drop_t + j * STEP / 2, voice(mtof(chord_at + base + m), 1.0), .15)

# A · Berceuse royale (6/8 lullaby, dotted-quarter = 48 -> one year per 8th): music box (girls) + harp (boys),
# warm pad, no drums, soft shaker. F – Dm – Bb – C, one chord per bar of 6 years.
def mood_a():
    L = np.zeros((int((DUR + 3) * SR), 2))
    prog = [[65, 69, 72], [62, 65, 69], [58, 62, 65], [60, 64, 67]]
    bar = 6 * STEP
    for i, b in enumerate(np.arange(0, DUR, bar)):
        ch = prog[i % 4]; n = int(bar * SR); tt = np.arange(n) / SR
        pad = sum(np.sin(2*np.pi*mtof(m - 12)*d*tt) for m in ch for d in (.997, 1.003))
        put(L, b, .02 * pad * np.minimum(1, tt / .5) * np.minimum(1, (n / SR - tt) / .5))
        put(L, b, .10 * np.sin(2*np.pi*mtof(ch[0] - 24)*tt) * env(n, .02, 1.8))
    def box(f, br):
        n = int(1.2 * SR); tt = np.arange(n) / SR
        return lowpass((np.sin(2*np.pi*f*tt) + .25*np.sin(2*np.pi*f*4*tt)*np.exp(-tt*9)) * env(n, .001, .45), 2500 + 5000 * br)
    def harp(f, br):
        n = int(1.4 * SR); tt = np.arange(n) / SR
        return lowpass(sum(g*np.sin(2*np.pi*f*h*tt) for h, g in ((1, 1), (2, .4), (3, .15))) * env(n, .004, .7), 1500 + 3000 * br)
    for k, (t, lane, name, ch, reign) in enumerate(events()):
        chord = prog[int(t / bar) % 4]; br = 1.0 if ch else brightness(reign)
        if lane == "girl": put(L, t, .13 * br * box(mtof(note(chord, lane, name, k // 2, 12)), br), pan=.3)
        else:              put(L, t + STEP / 2 * 0, .11 * br * harp(mtof(note(chord, lane, name, k // 2, -12)), br), pan=-.3)
        if ch:
            crown(L, t, chord[0] + 12, k)
            for j in range(3): put(L, t + (j + 1) * STEP / 3, .06 * box(mtof(chord[j] + 24), 1), pan=.5)
        put(L, t, noise(.05, 8000, 80, 900 + k, 4000), .012)
    finish(L, prog[0][0], DUR - 1.6, 12, lambda f, br: box(f, br))
    return reverb(L, .45, 1.3), "A", "Berceuse royale · 6/8 · F–Dm–B♭–C · boîte à musique + harpe"

# B · Fanfare 8-bit du couronnement (4/4, 144 BPM, one year per beat): square trumpets (girls), pulse bass voice (boys),
# noise drums, every change = fanfare + crash. D – Bm – G – A.
def mood_b():
    L = np.zeros((int((DUR + 3) * SR), 2))
    prog = [[62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64]]
    bar = 4 * STEP
    def sq(f, dur, duty=.5):
        n = int(dur * SR); tt = np.arange(n) / SR
        return np.where((f * tt) % 1 < duty, 1.0, -1.0)
    for k, b in enumerate(np.arange(0, DUR, STEP)):
        put(L, b, kick(.28 if k % 2 == 0 else .0))
        if k % 2: put(L, b, noise(.16, 7000, 18, k, 800), .13)
        put(L, b + STEP / 2, noise(.03, 10000, 160, 300 + k, 7000), .04)
        ch = prog[int(b / bar) % 4]
        for h in (0, .5):
            put(L, b + h * STEP, .07 * lowpass(sq(mtof(ch[0] - 24 + (12 if h else 0)), STEP * .45, .5), 1200) * env(int(STEP * .45 * SR), .002, .12))
    for k, (t, lane, name, ch, reign) in enumerate(events()):
        chord = prog[int(t / bar) % 4]; br = 1.0 if ch else brightness(reign)
        if lane == "girl":
            f = mtof(note(chord, lane, name, k // 2, 12)); s = lowpass(sq(f, STEP * .8, .25), 1800 + 4000 * br) * env(int(STEP * .8 * SR), .003, .18)
            put(L, t, .09 * br * s, pan=.25); put(L, t + .75 * STEP, .03 * s, pan=-.25)
        else:
            f = mtof(note(chord, lane, name, k // 2, -12)); s = lowpass(sq(f, STEP * .7, .125), 1200 + 2500 * br) * env(int(STEP * .7 * SR), .003, .15)
            put(L, t + STEP / 2, .08 * br * s, pan=-.25)
        if ch:
            crown(L, t, chord[0] + 12, k)
            for j in range(3):
                f = mtof(chord[j] + 24); put(L, t + j * STEP / 4, .06 * sq(f, .12, .5) * env(int(.12 * SR), .002, .08), pan=.4)
    finish(L, prog[0][0], DUR - 1.6, 12, lambda f, br: sq(f, .5, .25) * env(int(.5 * SR), .002, .2))
    return reverb(L, .18, .7), "B", "Fanfare 8-bit · 4/4 144 BPM · D–Bm–G–A · trompettes carrées + batterie"

# C · Valse de cour (3/4, 144 BPM, one year per beat, bar = 3 years): harpsichord (girls), pizzicato cello (boys),
# oom-pah-pah strings, change = trill. Em – B7 – Em – Am (then C–D in the full piece).
def mood_c():
    L = np.zeros((int((DUR + 3) * SR), 2))
    prog = [[64, 67, 71], [59, 63, 66, 69], [64, 67, 71], [57, 60, 64]]
    bar = 3 * STEP
    def pluck(f, dur, bright):
        n = int(dur * SR); tt = np.arange(n) / SR
        saw = sum(np.sin(2*np.pi*f*h*tt) / h * np.exp(-tt * h * (2.5 - bright)) for h in range(1, 9))
        return saw * env(n, .001, .5)
    for i, b in enumerate(np.arange(0, DUR, bar)):
        ch = prog[i % 4]; n = int(STEP * .9 * SR); tt = np.arange(n) / SR
        put(L, b, .13 * np.sin(2*np.pi*mtof(ch[0] - 24)*tt) * env(n, .005, .3))       # oom
        for j in (1, 2):                                                               # pah-pah
            s = sum(np.sin(2*np.pi*mtof(m - 12)*tt) for m in ch[:3]) * env(n, .01, .18)
            put(L, b + j * STEP, .035 * s)
    for k, (t, lane, name, ch, reign) in enumerate(events()):
        chord = prog[int(t / bar) % 4][:3]; br = 1.0 if ch else brightness(reign)
        if lane == "girl": put(L, t, .09 * br * lowpass(pluck(mtof(note(chord, lane, name, k // 2, 12)), .9, 1.5 * br), 6000), pan=.3)
        else:              put(L, t + STEP / 2, .10 * br * lowpass(pluck(mtof(note(chord, lane, name, k // 2, -12)), .6, .6), 1500), pan=-.3)
        if ch:
            crown(L, t, chord[0] + 12, k)
            top = chord[2] + 24
            for j in range(4): put(L, t + j * STEP / 6, .04 * pluck(mtof(top + (2 if j % 2 else 0)), .15, 1.5), pan=.5)
    finish(L, prog[0][0], DUR - 1.6, 12, lambda f, br: pluck(f, .8, 1.5))
    return reverb(L, .35, 1.1), "C", "Valse de cour · 3/4 144 BPM · Em–B7–Em–Am · clavecin + pizzicato"

os.makedirs(OUT, exist_ok=True)
for fn in (mood_a, mood_b, mood_c):
    x, name, label = fn()
    x = x[:int(DUR * SR) + int(.6 * SR)]
    fade = int(.6 * SR); x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    wavfile.write(os.path.join(OUT, f"mood_{name}.wav"), SR, (x * 32767).astype(np.int16))
    print(name, label)
ev = events()
print("window", Y0, "->", ROWS[-1][0], "| changes:", [(round(t, 2), l, n) for t, l, n, c, r in ev if c])
