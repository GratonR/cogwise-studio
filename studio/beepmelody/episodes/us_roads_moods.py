"""BeepMelody · US roads (deaths per 100 million miles, 1921-2025) · co-pilot step 2: three 8 s mood excerpts.
Busiest passage = 1966 -> 1978: peak of the death count (1972), seat belts (1968), NHTSA (1970), the 1974 break
(4.12 -> 3.53: oil shock + 55 mph). One year = one beat, so each mood's tempo also sets the final length
(105 notes: A 96 BPM ~ 66 s, B 104 BPM ~ 61 s + intro/outro, C 90 BPM ~ 70 s).
Data -> degree inside the current chord (log of the rate: the safer, the higher), never a raw frequency.
A big yearly drop (> 8 %) = a leap + a fill; a milestone (us_roads_milestones.csv) = its own sound.
Usage: python3 us_roads_moods.py <outdir>"""
import sys, os, csv, math
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
OUT = sys.argv[1]
Y0, Y1 = 1966, 1978
rows = [r for r in csv.DictReader(open(os.path.join(HERE, "us_roads.csv"))) if r["date"].isdigit()]
RATE = {int(r["date"]): float(r["value"]) for r in rows}
MILE = {int(r["year"]) for r in csv.DictReader(open(os.path.join(HERE, "us_roads_milestones.csv")))}
LMAX, LMIN = math.log(max(RATE.values())), math.log(min(RATE.values()))
def level(v): return (LMAX - math.log(v)) / (LMAX - LMIN)          # 0 = 1921 (deadliest), 1 = 2014 (safest)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def lowpass(x, fc, o=2):
    b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
def highpass(x, fc, o=2):
    b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
def put(buf, t, sig, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf): buf[i:j] += g * sig[:j - i]
def reverb(x, mix=.35, size=1.0):
    out = x.copy()
    for d, g in [(.083, .5), (.127, .42), (.191, .35), (.263, .28), (.347, .22), (.461, .16), (.613, .11), (.83, .07)]:
        n = int(d * size * SR); out[n:] += g * .6 * x[:-n]
    return (1 - mix) * x + mix * lowpass(out, 4000)
def noise(dur, fc, dec, seed, hp=None):
    n = int(dur * SR); s = lowpass(np.random.RandomState(seed).randn(n), fc)
    if hp: s = highpass(s, hp)
    return s * np.exp(-np.arange(n) / SR * dec)
def kick(g=.26, f0=80, f1=46):
    n = int(.35 * SR); tt = np.arange(n) / SR
    return g * np.sin(2*np.pi*np.cumsum(f0*np.exp(-tt*16)+f1)/SR) * np.exp(-tt*12)
def marimba(f, d=.25):
    n = int(1.0 * SR); tt = np.arange(n) / SR
    return (np.sin(2*np.pi*f*tt) + .35*np.sin(2*np.pi*f*4*tt)*np.exp(-tt*30)) * env(n, .002, d)
def bell(f, d=.9, idx=1.6, ratio=3.5, dur=2.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    return np.sin(2*np.pi*f*tt + idx*np.exp(-tt*4)*np.sin(2*np.pi*f*ratio*tt)) * env(n, .003, d)
def saw(f, dur, det=(.995, 1.0, 1.005)):
    n = int(dur * SR); tt = np.arange(n) / SR
    return sum(2 * ((f * d * tt) % 1) - 1 for d in det) / len(det)
def piano(f, d=.8):
    n = int(2.5 * SR); tt = np.arange(n) / SR
    s = sum(a * np.sin(2*np.pi*f*h*tt) * np.exp(-tt * (1.5 + h)) for h, a in [(1, 1), (2, .45), (3, .2), (4, .1)])
    return s * env(n, .004, d * 2)
def pad(ms, dur, g=.01):
    n = int(dur * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for det in (.995, 1.0, 1.005): s += np.sin(2*np.pi*mtof(m)*det*tt)
    return g * s * np.minimum(1, tt / .25) * np.minimum(1, (dur - tt) / .25)

def chord_tones(chord, base_oct):
    """chord tones over 1.5 octaves, ascending, from (base_oct*12 + root)"""
    out, k = [], 0
    while len(out) < 6:
        for c in chord:
            out.append(base_oct * 12 + c + 12 * k)
        k += 1
    return sorted(out)[:6]
def data_note(year, chord, base_oct):
    """local zoom: the passage's own min..max level spread on the 6 chord tones, so the melody moves"""
    lv = [level(RATE[y]) for y in range(Y0, Y1 + 1)]
    p = (level(RATE[year]) - min(lv)) / (max(lv) - min(lv) + 1e-9)
    return chord_tones(chord, base_oct)[min(5, int(p * 6))]
def drop(year): return (RATE[year - 1] - RATE[year]) / RATE[year - 1]

def run(bpm, prog, base_oct, voice, groove, mile_snd, fill_snd, start=.3):
    beat = 60 / bpm
    years = list(range(Y0, Y1 + 1))
    dur = start + len(years) * beat + .6
    L = np.zeros(int(dur * SR))
    for k, y in enumerate(years):
        tm = start + k * beat
        chord = prog[(k // 4) % len(prog)]
        if k % 4 == 0: groove(L, tm, chord, beat)
        n = data_note(y, chord, base_oct)
        voice(L, tm, n, beat, k)
        if drop(y) > .08: fill_snd(L, tm, n, beat)
        if y in MILE: mile_snd(L, tm, chord, beat)
    return L, dur

# A · Road trip clair (dans l'esprit de « The Race to the Sky ») — 96 BPM, F–C–Dm–Bb, marimba = one year,
# soft bell for a milestone, a big drop = marimba leap + octave bell; brushed hat, round bass.
def mood_a():
    prog = [[5, 9, 12], [0, 4, 7], [2, 5, 9], [10, 14, 17]]
    def groove(L, tm, ch, beat):
        put(L, tm, pad([60 + c for c in ch], beat * 4, .006))
        for i in range(4):
            b = tm + i * beat
            put(L, b, kick(.12, 70, 44) if i % 2 == 0 else noise(.09, 5000, 28, i + int(tm * 10), 1500), 1 if i % 2 == 0 else .03)
            put(L, b + beat / 2, noise(.03, 9000, 140, 7 + i, 6000), .02)
            put(L, b, .07 * lowpass(np.sin(2*np.pi*mtof(36 + ch[0] % 12)*np.arange(int(beat*.9*SR))/SR), 300) * env(int(beat*.9*SR), .005, .3))
    def voice(L, tm, n, beat, k):
        put(L, tm, .13 * marimba(mtof(n), .22)); put(L, tm + beat * .75, .05 * marimba(mtof(n), .15))
    def mile(L, tm, ch, beat): put(L, tm, .10 * bell(mtof(84 + ch[0] % 12), .8))
    def fill(L, tm, n, beat):
        for i, d in enumerate((0, 4, 7, 12)): put(L, tm + beat * (.25 * i), .07 * marimba(mtof(n + d), .18))
    L, _ = run(96, prog, 5, voice, groove, mile, fill)
    return reverb(L, .28, 1.0), "A"

# B · Autoroute de nuit (synthwave qui roule) — 104 BPM, Am–F–C–G, 8th-note driving bass, gated pad,
# saw pluck = one year, milestone = brass-like stab, big drop = filter sweep + crash.
def mood_b():
    prog = [[9, 12, 16], [5, 9, 12], [0, 4, 7], [7, 11, 14]]
    def groove(L, tm, ch, beat):
        for i in range(4):
            b = tm + i * beat
            put(L, b, kick(.24))
            if i % 2: put(L, b, noise(.16, 6000, 22, 40 + i + int(tm * 7), 900), .08)
            for h in (0, .5):
                nn = int(beat * .42 * SR); tt = np.arange(nn) / SR
                put(L, b + h * beat, .09 * lowpass(saw(mtof(33 + ch[0] % 12), beat * .42), 650) * np.exp(-tt * 5))
                put(L, b + h * beat + beat / 4, noise(.03, 9000, 150, 60 + i, 6000), .03)
            put(L, b, pad([57 + c for c in ch], beat * .8, .005))
    def voice(L, tm, n, beat, k):
        nn = int(.3 * SR)
        put(L, tm, .09 * lowpass(saw(mtof(n), .3), 2600) * env(nn, .003, .12))
        put(L, tm + beat * .75, .04 * lowpass(saw(mtof(n + 12), .2), 2600) * env(int(.2 * SR), .003, .07))
    def mile(L, tm, ch, beat):
        nn = int(.5 * SR)
        for c in ch: put(L, tm, .035 * lowpass(saw(mtof(60 + c), .5, (.99, 1.0, 1.01)), 1800) * env(nn, .02, .25))
    def fill(L, tm, n, beat):
        nn = int(beat * 2 * SR); s = np.random.RandomState(5).randn(nn)
        put(L, tm - beat * 2, .05 * highpass(s, 1500) * np.linspace(0, 1, nn))
        put(L, tm, noise(1.4, 9000, 2.5, 77, 3000), .09)
    L, _ = run(104, prog, 5, voice, groove, mile, fill)
    return reverb(L, .18), "B"

# C · Grave et lent (piano americana) — 90 BPM, Dm–Bb–F–C, piano = one year, cello-like pad,
# brushes; milestone = low church bell; big drop = the piano answers with a rising phrase.
def mood_c():
    prog = [[2, 5, 9], [10, 14, 17], [5, 9, 12], [0, 4, 7]]
    def groove(L, tm, ch, beat):
        put(L, tm, pad([48 + ch[0] % 12, 55 + ch[0] % 12, 60 + ch[1] % 12], beat * 4, .008))
        put(L, tm, .10 * piano(mtof(38 + ch[0] % 12), 1.0))
        for i in range(4):
            put(L, tm + i * beat, noise(.25, 4000, 12, 11 + i + int(tm * 9), 800), .018)
            if i == 0: put(L, tm, kick(.09, 60, 38))
    def voice(L, tm, n, beat, k): put(L, tm, .14 * piano(mtof(n), .5))
    def mile(L, tm, ch, beat): put(L, tm, .10 * bell(mtof(50 + ch[0] % 12), 1.4, 2.0, 2.76, 3.0))
    def fill(L, tm, n, beat):
        for i, d in enumerate((2, 4, 7)): put(L, tm + beat * (.33 * (i + 1)), .08 * piano(mtof(n + d), .3))
    L, _ = run(90, prog, 5, voice, groove, mile, fill)
    return reverb(L, .4, 1.3), "C"

os.makedirs(OUT, exist_ok=True)
for fn in (mood_a, mood_b, mood_c):
    x, name = fn()
    x = x[:int(8.0 * SR)]
    fade = int(.6 * SR); x[-fade:] *= np.linspace(1, 0, fade)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    st = np.stack([x, np.roll(x, int(.011 * SR)) * .97], 1)
    wavfile.write(os.path.join(OUT, f"mood_{name}.wav"), SR, (st * 32767).astype(np.int16))
print("passage", Y0, "->", Y1, "milestones:", sorted(m for m in MILE if Y0 <= m <= Y1),
      "big drops:", [y for y in range(Y0, Y1 + 1) if drop(y) > .08])
