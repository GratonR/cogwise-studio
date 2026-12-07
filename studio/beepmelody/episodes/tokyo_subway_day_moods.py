"""BeepMelody · Tokyo's trains, one weekday · co-pilot step 2: three 8 s mood excerpts on the busiest passage
(hours <=6h, 7h, 8h, 9h: the 8 AM wall). Data: MLIT Census 2015, share of the day's rail boardings / alightings
per hour (tokyo_subway_day_census.csv, purpose = total).
Two data voices: BOARD (people getting on, peak 7h) and ALIGHT (people arriving, peak 8h, 21.0 %).
1 hour = 1 bar. Notes per bar = share of the day (21.0 % -> 16 sixteenths = a full bar: the wall).
The data picks a degree inside the current chord (1.5 octaves max), never a raw frequency.
Subject element: an original 4-note "platform chime" motif (Tokyo stations play a short tune before departures);
it opens the excerpt on a quiet platform and comes back an octave up on the drop (8h, the record hour).
Usage: python3 tokyo_subway_day_moods.py <outdir>"""
import sys, csv, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
DUR = 8.0
OUT = sys.argv[1]

PCT = {}
for r in csv.DictReader(open(os.path.join(HERE, "tokyo_subway_day_census.csv"))):
    if r["purpose"] == "total":
        PCT[(r["hour"], r["kind"])] = float(r["pct_of_day"])
HOURS = ["<=6", "7", "8", "9"]
PEAK = max(PCT.values())  # 21.011 (alight, 8h)


def nnotes(p, slots=16):
    return 0 if p < 0.3 else max(1, int(round(p / PEAK * slots)))


def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def lowpass(x, fc, o=2):
    b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
def highpass(x, fc, o=2):
    b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
def put(buf, t, sig, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf): buf[i:j] += g * sig[:j - i]
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def reverb(x, mix=.3):
    out = x.copy()
    for d, g in [(.071, .5), (.113, .42), (.173, .35), (.241, .28), (.331, .22), (.443, .16), (.587, .11), (.79, .07)]:
        n = int(d * SR); out[n:] += g * .6 * x[:-n]
    return (1 - mix) * x + mix * lowpass(out, 5000)
def tt(sec): return np.arange(int(sec * SR)) / SR


def chord_notes(chord, lo, n=10):
    """chord tones (pitch classes) from MIDI lo upward, n notes (≈1.5 octaves)"""
    res, m = [], lo
    while len(res) < n:
        if m % 12 in [c % 12 for c in chord]: res.append(m)
        m += 1
    return res


def data_line(chord, p, k_slots, lo, bar_t, s16, slots=16, start=0):
    """notes of one data voice in one bar: which 16th slots and which chord degree.
    More share of the day -> more notes AND a higher starting degree (rising wall)."""
    n = nnotes(p, slots)
    if n == 0: return []
    tones = chord_notes(chord, lo)
    base = int(round(p / PEAK * 4))           # higher share -> starts higher in the chord (max +4 degrees)
    idx = np.unique(np.round(np.linspace(0, slots - 1, n)).astype(int))
    pat = [0, 1, 2, 1, 2, 3, 2, 3]            # a small wave inside the chord, not a ramp: no siren
    return [(bar_t + (start + s) * s16, tones[min(len(tones) - 1, base + pat[j % len(pat)])]) for j, s in enumerate(idx)]


# ---- instruments
def bell(f, d=1.4):      # glockenspiel / station chime
    t = tt(d); return (np.sin(2*np.pi*f*t) + .45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6) + .2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*14)) * env(len(t), .001, .7)
def epiano(f, d=1.0):
    t = tt(d); return (np.sin(2*np.pi*f*t + .9*np.sin(2*np.pi*f*t)*np.exp(-t*4)) ) * env(len(t), .003, .55)
def pluck(f, d=.35, duty=.25):  # soft square pluck, filtered
    t = tt(d); s = np.where((t * f) % 1 < duty, 1.0, -1.0); return lowpass(s * env(len(t), .001, .09), 3200)
def kalimba(f, d=1.0):
    t = tt(d); return (np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*f*5.9*t)*np.exp(-t*22)) * env(len(t), .001, .45)
def kick(g=1.0):
    t = tt(.4); return g * np.sin(2*np.pi*np.cumsum(110*np.exp(-t*22)+45)/SR) * np.exp(-t*9)
def snare(seed, g=1.0):
    t = tt(.18); return g * (highpass(np.random.RandomState(seed).randn(len(t)), 900) * np.exp(-t*22) * .6 + np.sin(2*np.pi*190*t)*np.exp(-t*30)*.4)
def hat(seed, open_=False):
    t = tt(.25 if open_ else .05); return highpass(np.random.RandomState(seed).randn(len(t)), 6000) * np.exp(-t*(14 if open_ else 90))
def bassnote(f, d, kind="round"):
    t = tt(d)
    if kind == "saw": s = lowpass(2 * ((t * f) % 1) - 1, 600)
    else: s = np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*2*f*t)
    return s * np.minimum(1, t/.005) * np.clip((d - t) / .03, 0, 1)
def pad(chord, d, det=(.995, 1.0, 1.006)):
    t = tt(d); s = np.zeros(len(t))
    for m in chord:
        for k in det: s += np.sin(2*np.pi*mtof(m)*k*t)
    return lowpass(s, 2200) * np.minimum(1, t/.6) * np.clip((d - t)/.4, 0, 1)
def crash(seed):
    t = tt(1.6); return highpass(np.random.RandomState(seed).randn(len(t)), 4000) * np.exp(-t*2.2)


CHIME = [0, 2, 4, 7]  # original 4-note platform chime: scale degrees of the key (1-2-3-5), up then answer


def render(bpm, key, chords, lo, voice_board, voice_alight, beats_per_bar=4, drums="pop", bass="round", padmix=.0, chime_inst=bell, rev=.3):
    L = np.zeros(int(DUR * SR) + SR)
    beat = 60 / bpm; bar = beats_per_bar * beat; slots = beats_per_bar * 4; s16 = beat / 4
    scale = [key + i for i in (0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19)]
    # 1) platform chime on the quiet first hour (<=6h): the motif
    for i, d in enumerate(CHIME):
        put(L, i * beat / 2, chime_inst(mtof(scale[d] + 12)), .16)  # D5..A5 for key D
    for b, h in enumerate(HOURS):
        t0 = b * bar
        ch = chords[b % len(chords)]
        pb, pa = PCT[(h, "board")], PCT[(h, "alight")]
        dens = max(pb, pa) / PEAK
        # bass + drums: the loop never stops; the data only adds layers
        for k in range(beats_per_bar):
            if bass == "round":
                put(L, t0 + k * beat, bassnote(mtof(ch[0] - 12), beat * .9), .22)
            elif bass == "octaves":
                for e in range(2):
                    put(L, t0 + k * beat + e * beat / 2, bassnote(mtof(ch[0] - 12 + 12 * e), beat * .45, "saw"), .28)
            else:  # waltz: root on 1, fifth on 2 and 3
                put(L, t0 + k * beat, bassnote(mtof(ch[0] - 12 + (7 if k else 0)), beat * .8), .2)
        if drums == "pop":
            for k in range(beats_per_bar):
                put(L, t0 + k * beat, kick(.55) if k % 2 == 0 else snare(b * 7 + k, .45))
                for e in range(2):
                    put(L, t0 + k * beat + e * beat / 2, hat(b * 31 + k * 3 + e, open_=(e == 1 and k == 3)), .05 + .05 * dens)
        elif drums == "four":
            for k in range(beats_per_bar):
                put(L, t0 + k * beat, kick(.75))
                put(L, t0 + k * beat + beat / 2, hat(b * 13 + k, True), .07)
                if k % 2 == 1: put(L, t0 + k * beat, snare(b * 5 + k, .35 + .25 * dens))
                if dens > .6:  # the wall: 16th hats
                    for e in range(4): put(L, t0 + k * beat + e * s16, hat(900 + b * 50 + k * 4 + e), .04)
        else:  # waltz: soft brush on 1, rim on 2 and 3, taiko-like swell at the wall
            for k in range(beats_per_bar):
                put(L, t0 + k * beat, kick(.35) if k == 0 else hat(b * 9 + k, True), 1 if k == 0 else .04)
            if dens > .6: put(L, t0, kick(.6))
        if padmix:
            put(L, t0, pad(ch, bar + .3), padmix * (.5 + dens))
        # 2) the two data voices
        for tm, m in data_line(ch, pb, slots, lo, t0, s16, slots):
            put(L, tm, voice_board(mtof(m)), .085)
        for tm, m in data_line(ch, pa, slots, lo + 7, t0, s16, slots):
            put(L, tm, voice_alight(mtof(m)), .085)
        # 3) the drop: 8h = record hour (21.0 % of the day's arrivals) -> crash + chime an octave up + arpeggio
        if h == "8":
            put(L, t0, crash(3), .12)
            for i, d in enumerate(CHIME + [CHIME[-1] + 2]):
                put(L, t0 + i * beat / 2, chime_inst(mtof(scale[d] + 24 if d < 7 else scale[d] + 12)), .12)
    L = reverb(L, rev)[: int(DUR * SR)]
    return L


def finish(x, name):
    x = lowpass(x, 7000)  # nothing shrill
    fade = int(.6 * SR); x[-fade:] *= np.linspace(1, 0, fade)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    st = np.stack([x, np.roll(x, int(.012 * SR)) * .97], 1)
    wavfile.write(os.path.join(OUT, f"mood_{name}.wav"), SR, (st * 32767).astype(np.int16))


os.makedirs(OUT, exist_ok=True)
# A · City pop commute — 120 BPM, D major 7ths (Gmaj7–F#m7–Em7–A7), e-piano + bells, slap-ish round bass, pop drums
A_CH = [[55, 59, 62, 66], [54, 57, 61, 64], [52, 55, 59, 62], [57, 61, 64, 67]]
finish(render(120, 62, A_CH, 62, epiano, bell, drums="pop", bass="round", padmix=.0, chime_inst=bell, rev=.28), "A")
# B · Rush-hour chiptune — 128 BPM, A minor (Am–F–C–G... here Am–F–Dm–E), square plucks, octave bass, four-on-the-floor
B_CH = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]
finish(render(128, 57, B_CH, 57, lambda f: pluck(f, duty=.25), lambda f: pluck(f, duty=.125), drums="four", bass="octaves", chime_inst=lambda f: pluck(f, .5, .5), rev=.18), "B")
# C · Dawn waltz — 90 BPM in 3/4 (1 hour = 1 bar of 3), Eb Lydian (Ebmaj7–F/Eb–Cm7–Bbsus), kalimba + music-box bells over a pad
C_CH = [[51, 55, 58, 62], [53, 57, 60, 63], [48, 51, 55, 58], [46, 51, 53, 58]]
finish(render(90, 63, C_CH, 63, kalimba, bell, beats_per_bar=3, drums="waltz", bass="waltz", padmix=.02, chime_inst=bell, rev=.45), "C")
print({h: (PCT[(h, 'board')], PCT[(h, 'alight')], nnotes(PCT[(h, 'board')]), nnotes(PCT[(h, 'alight')])) for h in HOURS})
