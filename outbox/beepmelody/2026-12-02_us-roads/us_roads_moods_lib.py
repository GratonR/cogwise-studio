"""Synth helpers shared by us_roads_moods.py (step-2 excerpts) and us_roads_audio.py (full track)."""
import numpy as np
from scipy.signal import butter, lfilter
SR = 44100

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

