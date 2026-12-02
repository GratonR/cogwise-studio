"""BeepMelody · US roads · RETRAVAIL r1 (2 déc. 2026), co-pilote étape 2 reprise.
Remarque de Guillaume : « Pas assez de gravité et de rythme. » -> trois nouvelles ambiances, toutes en mineur, graves,
avec une vraie batterie qui pousse. Même passage que l'étape 2 (1966 -> 1978 : pic des morts 1972, ceintures 1968,
NHTSA 1970, cassure 1974), même règle : 1 année = 1 temps, donnée -> degré dans l'accord, jalon = son à part.
Tempos <= 100 BPM pour garder 105 notes dans 62-75 s (100 BPM = 63 s + intro/outro).
Usage : python3 us_roads_moods_r1.py <outdir>"""
import sys, os, csv, math
import numpy as np
from scipy.io import wavfile
from us_roads_moods_lib import (SR, mtof, env, lowpass, highpass, put, reverb, noise, kick, bell, saw, piano, pad)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
Y0, Y1 = 1966, 1978
rows = [r for r in csv.DictReader(open(os.path.join(HERE, "us_roads.csv"))) if r["date"].isdigit()]
RATE = {int(r["date"]): float(r["value"]) for r in rows}
MILE = {int(r["year"]) for r in csv.DictReader(open(os.path.join(HERE, "us_roads_milestones.csv")))}
LMAX, LMIN = math.log(max(RATE.values())), math.log(min(RATE.values()))
def level(v): return (LMAX - math.log(v)) / (LMAX - LMIN)
def drop(y): return (RATE[y - 1] - RATE[y]) / RATE[y - 1]

def chord_tones(chord, base_oct):
    out, k = [], 0
    while len(out) < 6:
        for c in chord: out.append(base_oct * 12 + c + 12 * k)
        k += 1
    return sorted(out)[:6]
def data_note(y, chord, base_oct):
    lv = [level(RATE[x]) for x in range(Y0, Y1 + 1)]
    p = (level(RATE[y]) - min(lv)) / (max(lv) - min(lv) + 1e-9)
    return chord_tones(chord, base_oct)[min(5, int(p * 6))]

def snare(g=.12, seed=3):
    n = int(.25 * SR); tt = np.arange(n) / SR
    body = np.sin(2*np.pi*190*tt) * np.exp(-tt*30)
    return g * (.5 * body + noise(.25, 7000, 18, seed, 1200)[:n])
def tom(f, g=.2, d=.35):
    n = int(.6 * SR); tt = np.arange(n) / SR
    return g * np.sin(2*np.pi*np.cumsum(f*(1 + .6*np.exp(-tt*25)))/SR) * np.exp(-tt/d)
def taiko(g=.32):
    n = int(.9 * SR); tt = np.arange(n) / SR
    s = np.sin(2*np.pi*np.cumsum(55*(1 + 1.2*np.exp(-tt*18)))/SR) * np.exp(-tt*5)
    return g * (s + .25 * noise(.9, 1800, 14, 9)[:n])
def sub(m, dur, g=.12):
    n = int(dur * SR); tt = np.arange(n) / SR
    return g * np.sin(2*np.pi*mtof(m)*tt) * env(n, .004, dur * .6)
def cello(m, dur, g=.05):
    n = int(dur * SR); tt = np.arange(n) / SR
    vib = 1 + .004 * np.sin(2*np.pi*5.2*tt)
    s = lowpass(sum(2 * ((mtof(m) * d * np.cumsum(vib) / SR) % 1) - 1 for d in (.997, 1.003)) / 2, 1400)
    return g * s * np.minimum(1, tt / .08) * np.minimum(1, (dur - tt) / .1)

def run(bpm, prog, base_oct, voice, groove, mile_snd, fill_snd, start=.3):
    beat = 60 / bpm; years = list(range(Y0, Y1 + 1))
    L = np.zeros(int((start + len(years) * beat + .8) * SR))
    for k, y in enumerate(years):
        tm = start + k * beat; chord = prog[(k // 4) % len(prog)]
        if k % 4 == 0: groove(L, tm, chord, beat)
        n = data_note(y, chord, base_oct); voice(L, tm, n, beat, k)
        if drop(y) > .08: fill_snd(L, tm, n, beat)
        if y in MILE: mile_snd(L, tm, chord, beat)
    return L

# A · Highway noir — 98 BPM, Dm–Bb–Gm–A (A majeur = tension), kick + caisse claire sur 2 et 4, basse en croches,
# piano grave = une année, violoncelle tenu ; jalon = glas grave ; grosse baisse = roulement de toms.
def mood_a():
    prog = [[2, 5, 9], [10, 14, 17], [7, 10, 14], [9, 13, 16]]
    def groove(L, tm, ch, beat):
        put(L, tm, cello(38 + ch[0] % 12, beat * 4, .045))
        for i in range(4):
            b = tm + i * beat
            put(L, b, kick(.26, 70, 42))
            if i % 2: put(L, b, snare(.13, 20 + i))
            for h in (0, .5):
                put(L, b + h * beat, sub(26 + ch[0] % 12, beat * .45, .10))
                put(L, b + h * beat + beat / 4, noise(.03, 9000, 150, 60 + i, 6000), .025)
    def voice(L, tm, n, beat, k):
        put(L, tm, .15 * piano(mtof(n), .45)); put(L, tm, .05 * piano(mtof(n - 12), .45))
    def mile(L, tm, ch, beat): put(L, tm, .11 * bell(mtof(45 + ch[0] % 12), 1.6, 2.2, 2.76, 3.0))
    def fill(L, tm, n, beat):
        for i, f in enumerate((180, 150, 120, 95)): put(L, tm + beat * .25 * i, tom(f, .16))
    return reverb(run(98, prog, 4, voice, groove, mile, fill), .3, 1.2), "A"

# B · Moteur — 100 BPM, Em–C–Am–B, basse « moteur » en doubles-croches, kick 4/4, claps ; synthé cuivré = une année,
# jalon = accord de cuivres grave ; grosse baisse = coupure d'un temps puis crash (le moteur repart).
def mood_b():
    prog = [[4, 7, 11], [0, 4, 7], [9, 12, 16], [11, 15, 18]]
    def groove(L, tm, ch, beat):
        put(L, tm, pad([52 + c for c in ch], beat * 4, .004))
        for i in range(4):
            b = tm + i * beat
            put(L, b, kick(.27, 85, 45))
            if i % 2: put(L, b, noise(.12, 5000, 30, 30 + i + int(tm * 5), 900), .10)
            for q in range(4):
                nn = int(beat * .22 * SR); tt = np.arange(nn) / SR
                acc = 1.0 if q == 0 else .6
                put(L, b + q * beat / 4, acc * .08 * lowpass(saw(mtof(28 + ch[0] % 12), beat * .22), 420) * np.exp(-tt * 9))
            put(L, b + beat / 2, noise(.04, 9000, 120, 80 + i, 5000), .03)
    def voice(L, tm, n, beat, k):
        nn = int(beat * .8 * SR)
        put(L, tm, .085 * lowpass(saw(mtof(n), beat * .8, (.99, 1.0, 1.01)), 1700) * env(nn, .015, .25))
    def mile(L, tm, ch, beat):
        nn = int(beat * 1.5 * SR)
        for c in ch: put(L, tm, .04 * lowpass(saw(mtof(48 + c), beat * 1.5, (.99, 1.0, 1.01)), 1100) * env(nn, .03, .5))
    def fill(L, tm, n, beat):
        put(L, tm, noise(1.6, 9000, 2.2, 77, 2500), .10); put(L, tm, kick(.3, 60, 35))
    return reverb(run(100, prog, 4, voice, groove, mile, fill), .2), "B"

# C · Tambours graves — 88 BPM, Cm–Ab–Eb–G, taiko et toms (rythme 3+3+2), orgue sombre ; cloche grave = une année,
# jalon = gong ; grosse baisse = ra de toms qui descend.
def mood_c():
    prog = [[0, 3, 7], [8, 12, 15], [3, 7, 10], [7, 11, 14]]
    def groove(L, tm, ch, beat):
        put(L, tm, pad([48 + ch[0] % 12, 55 + ch[0] % 12, 60 + ch[1] % 12], beat * 4, .007))
        put(L, tm, sub(24 + ch[0] % 12, beat * 4, .09))
        for m in range(2):
            b = tm + m * 2 * beat
            for j, (off, s) in enumerate([(0, "t"), (.75, "m"), (1.5, "m"), (1.75, "h")]):
                if s == "t": put(L, b + off * beat, taiko(.30))
                elif s == "m": put(L, b + off * beat, tom(110, .14, .25))
                else: put(L, b + off * beat, tom(160, .10, .18))
            put(L, b + beat, snare(.07, 40 + m))
    def voice(L, tm, n, beat, k): put(L, tm, .12 * bell(mtof(n), .7, 1.2, 2.0, 1.8))
    def mile(L, tm, ch, beat):
        n = int(3 * SR); tt = np.arange(n) / SR
        g = sum(np.sin(2*np.pi*f*tt) for f in (65, 97.5, 151, 233)) * np.exp(-tt * 1.2) * np.minimum(1, tt / .02)
        put(L, tm, .05 * g)
    def fill(L, tm, n, beat):
        for i, f in enumerate((200, 165, 135, 110, 90, 75)): put(L, tm + beat * i / 6, tom(f, .13, .2))
    return reverb(run(88, prog, 5, voice, groove, mile, fill), .32, 1.3), "C"

os.makedirs(OUT, exist_ok=True)
for fn in (mood_a, mood_b, mood_c):
    x, name = fn()
    x = x[:int(8.0 * SR)]
    fade = int(.6 * SR); x[-fade:] *= np.linspace(1, 0, fade)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    st = np.stack([x, np.roll(x, int(.011 * SR)) * .97], 1)
    wavfile.write(os.path.join(OUT, f"r1_mood_{name}.wav"), SR, (st * 32767).astype(np.int16))
print("passage", Y0, "->", Y1, "milestones:", sorted(m for m in MILE if Y0 <= m <= Y1),
      "big drops:", [y for y in range(Y0, Y1 + 1) if drop(y) > .08])
