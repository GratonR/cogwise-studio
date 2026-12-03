"""France power day · r6 (co-pilot step 2/4, ambiance) : 3 musical moods for the 3 lanes, 8 s extracts.

Data: france_power_day_mix.csv (Energy-Charts, 26 Nov 2026, 96 quarter-hours).
Lanes (decision r5 = B, "la relève"): nuclear (flat, held low bell), solar (marimba), gas + hydro reservoir (synth).
Rule 2026-11-23: fixed loop, every quarter-hour snapped to the grid, the value picks a degree in the current chord
(1.5 octave max), the curve drives density; drop = 18:45 peak (highest relay value) + arpeggio.

python3 france_power_day_r6_music.py <mood A|B|C> <out.wav> [full]
"""
import csv, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open(os.path.join(HERE, "france_power_day_mix.csv"))))
N = len(R)
NUC = [float(r["nuclear_MW"]) / 1e3 for r in R]
SOL = [float(r["solar_MW"]) / 1e3 for r in R]
REL = [(float(r["gas_MW"]) + float(r["hydro_reservoir_MW"])) / 1e3 for r in R]
I_PEAK = max(range(N), key=lambda i: REL[i])  # 18:45

MOODS = {
    # Guillaume's "Midi" skeleton: 128 BPM, A minor, i-VI-III-VII, dotted-quarter per quarter-hour (3 against 4)
    "A": dict(name="Midi", bpm=128, step=1.5, root=57, minor=True, prog=[0, 5, 2, 6], drums="pop",
              voices=("bell", "mallet", "lead")),
    # pilot (THE RACE TO THE SKY): chill-pop, D major IV-V-iii-vi, one beat per quarter-hour
    "B": dict(name="Pilote clair", bpm=92, step=1.0, root=62, minor=False, prog=[3, 4, 2, 5], drums="soft",
              voices=("bell", "mallet", "lead")),
    # sunset: F major by day, D minor after sunset (solar < 0.5 GW), warm pad + horn for the relay, no hats
    "C": dict(name="Coucher de soleil", bpm=76, step=0.75, root=65, minor=False, prog=[0, 3, 5, 4], drums="dark",
              voices=("bell", "mallet", "horn")),
}
MAJ = [0, 2, 4, 5, 7, 9, 11]; MIN = [0, 2, 3, 5, 7, 8, 10]
SR = 44100
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a, dec):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / dec)

def build(mood):
    M = MOODS[mood]; beat = 60 / M["bpm"]; st = M["step"] * beat
    intro_b = 8; t0 = intro_b * beat
    T = [t0 + i * st for i in range(N)]
    total = T[-1] + 10 * beat
    ev = []
    def chord_at(t, i=None):
        bar = int(t / (4 * beat))
        minor = M["minor"]; root = M["root"]; prog = M["prog"]
        if mood == "C" and i is not None and i >= 68:        # after sunset: relative minor (D minor), i-VI-III-VII
            minor, root, prog = True, 62, [0, 5, 2, 6]
        sc = MIN if minor else MAJ
        deg = prog[bar % 4]
        tri = [root - 12 + sc[(deg + k) % 7] + 12 * ((deg + k) // 7) for k in (0, 2, 4, 6)]
        return tri, sc, root, deg
    def scale_note(sc, root, deg, k):  # k-th chord tone above the chord root, chord tones only
        tones = [0, 2, 4]
        o, j = divmod(k, 3)
        d = deg + tones[j]
        return root + sc[d % 7] + 12 * (d // 7) + 12 * o
    nb = int(total / beat) + 1
    for b in range(nb):
        t = b * beat; bar, pos = divmod(b, 4)
        i_here = min(N - 1, max(0, int((t - t0) / st)))
        tri, sc, root, deg = chord_at(t, i_here)
        groove = t >= t0 - 2 * beat and t < T[-1] + 4 * beat
        if pos == 0:
            ev.append((t, "pad" if M["drums"] == "dark" else "keys", dict(ch=tri, d=4 * beat if M["drums"] == "dark" else 1.4 * beat, v=0.17)))
        if M["drums"] != "dark" and pos in (1, 3):
            ev.append((t + beat / 2, "keys", dict(ch=tri, d=0.45 * beat, v=0.10)))
        if groove:
            ro = tri[0] - 12
            if M["drums"] == "pop":
                ev.append((t, "bass", dict(m=ro, d=beat * 0.45, v=0.30))); ev.append((t + beat / 2, "bass", dict(m=ro + 12 * (pos % 2), d=beat * 0.4, v=0.22)))
                ev.append((t, "kick", dict(v=0.62)))
                if pos in (1, 3): ev.append((t, "snare", dict(v=0.36)))
                for h in range(4): ev.append((t + h * beat / 4, "hat", dict(v=0.08 if h % 2 == 0 else 0.05)))
            elif M["drums"] == "soft":
                if pos == 0: ev.append((t, "bass", dict(m=ro, d=beat * 0.8, v=0.32)))
                if pos == 2: ev.append((t, "bass", dict(m=ro + 7, d=beat * 0.6, v=0.26)))
                if pos == 3: ev.append((t + beat / 2, "bass", dict(m=ro, d=beat * 0.4, v=0.22)))
                if pos in (0, 2): ev.append((t, "kick", dict(v=0.55)))
                if pos in (1, 3): ev.append((t, "snare", dict(v=0.30)))
                for h in range(2): ev.append((t + h * beat * 0.54, "hat", dict(v=0.08 if h == 0 else 0.05)))
            else:
                if pos == 0: ev.append((t, "bass", dict(m=ro, d=beat * 1.8, v=0.34)))
                if pos == 2: ev.append((t, "bass", dict(m=ro + 7, d=beat * 1.4, v=0.24)))
                if pos == 0: ev.append((t, "kick", dict(v=0.5)))
                if pos == 2 and bar % 2 == 1: ev.append((t + beat / 2, "kick", dict(v=0.32)))
                if pos == 2: ev.append((t, "snare", dict(v=0.22)))
    vn, vs, vr = M["voices"]
    smax = max(SOL); rlo, rhi = min(REL), max(REL)
    for i, t in enumerate(T):
        tri, sc, root, deg = chord_at(t, i)
        if i % 4 == 0:   # nuclear: one held low bell per hour, always the same chord tone -> the flat line you hear
            ev.append((t, vn, dict(m=scale_note(sc, root, deg, 0) - 12, v=0.28, hold=True)))
        if SOL[i] > 0.15:   # solar: marimba, degree = GW (0..6), louder with more sun
            k = int(round(5 * SOL[i] / smax))
            ev.append((t, vs, dict(m=scale_note(sc, root, deg, k), v=0.30 + 0.25 * SOL[i] / smax)))
        k = int(round(4 * (REL[i] - rlo) / (rhi - rlo)))   # relay: synth, degree = GW, doubled when high
        ev.append((t + st / 2, vr, dict(m=scale_note(sc, root, deg, 2 + k), v=0.22 + 0.25 * (REL[i] - rlo) / (rhi - rlo))))
        if REL[i] > rlo + 0.8 * (rhi - rlo):
            ev.append((t + st * 0.75, vr, dict(m=scale_note(sc, root, deg, 1 + k), v=0.16)))
    tp = T[I_PEAK]
    tri, sc, root, deg = chord_at(tp, I_PEAK)
    for j, k in enumerate([3, 4, 5, 6, 7, 8]):
        ev.append((tp + (j + 1) * beat / 4, "bell", dict(m=scale_note(sc, root, deg, k), v=0.36)))
    ev.append((tp, "crash", dict(v=0.30))); ev.append((tp - 4 * beat, "riser", dict(d=4 * beat, v=0.12)))
    ev.sort(key=lambda e: e[0])
    return ev, T, total, beat, M

def render(mood, path, a=None, b=None):
    ev, T, total, beat, M = build(mood)
    a = 0 if a is None else a; b = total + 2 if b is None else b
    n = int((b - a + 2.5) * SR)
    L = np.zeros(n); Rr = np.zeros(n); fx = np.zeros(n)
    rng = np.random.default_rng(7)
    def put(t, x, pan=0.0, send=0.0):
        i = int((t - a) * SR)
        if i < -len(x) or i >= n: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x))
        L[i:j] += x[:j - i] * (1 - pan) ** 0.5 * 0.9; Rr[i:j] += x[:j - i] * (1 + pan) ** 0.5 * 0.9
        if send: fx[i:j] += x[:j - i] * send
    for t, k, kw in ev:
        if t < a - 4 or t > b: continue
        v = kw.get("v", 0.3)
        if k in ("keys", "pad"):
            d = kw["d"]; m_ = int((d + 0.6) * SR); tt = np.arange(m_) / SR
            for j, m in enumerate(kw["ch"]):
                f = mtof(m)
                if k == "keys":
                    e = env(m_, 0.004, 0.9) * np.clip((d + 0.12 - tt) / 0.12, 0, 1)
                    mod = np.sin(2 * np.pi * f * tt) * 1.4 * np.exp(-tt / 0.15)
                    put(t + j * 0.006, np.sin(2 * np.pi * f * tt + mod) * e * v * 0.5, pan=-0.35 + 0.23 * j, send=0.1)
                else:
                    e = np.minimum(1, tt / 0.6) * np.clip((d + 0.5 - tt) / 0.5, 0, 1)
                    put(t, (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.004 * tt)) * e * v * 0.45, pan=-0.4 + 0.27 * j, send=0.25)
        elif k == "bass":
            d = kw["d"]; m_ = int((d + 0.08) * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            x = np.tanh(2.0 * np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * env(m_, 0.004, 0.5) * np.clip((d + 0.04 - tt) / 0.05, 0, 1)
            put(t, x * v * 0.8)
        elif k == "kick":
            m_ = int(0.38 * SR); tt = np.arange(m_) / SR
            put(t, np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-tt / 0.035)) / SR) * env(m_, 0.001, 0.14) * v)
        elif k == "snare":
            m_ = int(0.28 * SR); tt = np.arange(m_) / SR
            bb, aa = butter(2, [1200 / (SR / 2), 7000 / (SR / 2)], "band")
            put(t, (lfilter(bb, aa, rng.standard_normal(m_)) * env(m_, 0.001, 0.08) * 1.4 + 0.4 * np.sin(2 * np.pi * 200 * tt) * env(m_, 0.001, 0.04)) * v * 0.8, send=0.2)
        elif k == "hat":
            m_ = int(0.06 * SR); bb, aa = butter(2, 8000 / (SR / 2), "high")
            put(t, lfilter(bb, aa, rng.standard_normal(m_)) * env(m_, 0.001, 0.016) * v, pan=0.35)
        elif k == "bell":
            hold = kw.get("hold"); m_ = int(3.5 * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            x = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt / 0.3)
                 + 0.12 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt / 0.06)) * env(m_, 0.002, 2.2 if hold else 1.1)
            put(t, x * v * 0.55, pan=-0.3, send=0.3)
        elif k == "mallet":
            m_ = int(1.2 * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            x = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 4.0 * tt) * np.exp(-tt / 0.03)
                 + 0.2 * np.sin(2 * np.pi * f * 10.0 * tt) * np.exp(-tt / 0.01)) * env(m_, 0.001, 0.32)
            put(t, x * v * 0.6, pan=0.3, send=0.18)
        elif k == "lead":
            m_ = int(1.2 * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            ph = 2 * np.pi * np.cumsum(f * (1 + 0.005 * np.sin(2 * np.pi * 5.5 * tt) * np.minimum(1, tt / 0.3))) / SR
            sq = np.sign(np.sin(ph)) * 0.5 + 0.5 * np.sin(ph)
            bb, aa = butter(1, 2600 / (SR / 2))
            put(t, lfilter(bb, aa, sq) * env(m_, 0.01, 0.4) * v * 0.40, send=0.35)
        elif k == "horn":
            m_ = int(1.1 * SR); tt = np.arange(m_) / SR; f = mtof(kw["m"])
            ph = 2 * np.pi * f * tt
            x = np.tanh(1.6 * (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)))
            bb, aa = butter(2, 1800 / (SR / 2))
            e = np.minimum(1, tt / 0.06) * np.exp(-tt / 0.55)
            put(t, lfilter(bb, aa, x) * e * v * 0.45, pan=0.15, send=0.35)
        elif k == "crash":
            m_ = int(2.2 * SR); bb, aa = butter(2, 5000 / (SR / 2), "high")
            put(t, lfilter(bb, aa, rng.standard_normal(m_)) * env(m_, 0.002, 0.6) * v * 0.5, send=0.2)
        elif k == "riser":
            m_ = int(kw["d"] * SR); tt = np.arange(m_) / SR; bb, aa = butter(2, 2500 / (SR / 2), "high")
            put(t, lfilter(bb, aa, rng.standard_normal(m_)) * (tt / kw["d"]) ** 2 * v)
    out = np.zeros_like(fx)
    for dl, g in ((1557, 0.78), (1617, 0.77), (1491, 0.79), (1422, 0.78)):
        y = fx.copy()
        for i in range(dl, len(y), dl): y[i:i + dl] += g * y[i - dl:i][:len(y[i:i + dl])]
        out += y * 0.25
    bb, aa = butter(1, 4500 / (SR / 2)); rv = lfilter(bb, aa, out) * 0.3
    L += rv; Rr += np.roll(rv, 300)
    L = L[:int((b - a) * SR)]; Rr = Rr[:int((b - a) * SR)]
    tt = np.arange(len(L)) / SR
    fade = np.clip(tt / 0.3, 0, 1) * np.clip((b - a - tt) / 0.8, 0, 1)
    L *= fade; Rr *= fade
    st = np.stack([L, Rr], 1); st = st / np.abs(st).max() * 0.89
    wavfile.write(path, SR, (st * 32767).astype(np.int16))
    return total, T

if __name__ == "__main__":
    mood, path = sys.argv[1], sys.argv[2]
    ev, T, total, beat, M = build(mood)
    if len(sys.argv) > 3 and sys.argv[3] == "full":
        render(mood, path); print(mood, "full", round(total, 1), "s")
    else:   # 8 s on the busiest passage: sunset -> relay peak at 18:45
        b_ = T[I_PEAK] + 2.2; a_ = b_ - 8.0
        render(mood, path, a_, b_)
        print(mood, M["name"], "total %.1f s" % total, "extract %.1f-%.1f s" % (a_, b_),
              "from", R[max(0, int((a_ - T[0]) / (T[1] - T[0])))]["date"][11:16])
