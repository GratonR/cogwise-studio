"""metro-never-sleeps — final music: render_score output + bell arpeggio on the week's peak hour (Wed 5 PM), -14 LUFS.

    node tools/render_score.js --score metro_never_sleeps_score.json --wav out/raw.wav --events out/events.json
    python3 metro_never_sleeps_mkmusic.py out          -> out/music.wav (64.5 s, loudnorm 2 passes)
"""
import csv, json, os, sys, subprocess, wave
import numpy as np
from us_roads_moods_lib import SR, mtof, put, bell, reverb

HERE = os.path.dirname(os.path.abspath(__file__))
TOTAL = 64.5
out = sys.argv[1]
VAL = [int(r["entries"]) for r in csv.DictReader(open(os.path.join(HERE, "metro_never_sleeps_week.csv"), encoding="utf-8"))]
PEAK = int(np.argmax(VAL))
EV = json.load(open(os.path.join(out, "events.json")))
NOTES = sorted(e["t"] for e in EV["events"] if e["k"] in ("lead", "bell", "mallet"))
assert len(NOTES) == 168
tp = NOTES[PEAK]
ch = [e for e in EV["events"] if e["k"] == "pad" and e["t"] <= tp + 1e-6][-1]["ch"]
EIGHTH = 60 / EV["bpm"] / 2

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "raw.wav"), "-ac", "2", "-ar", str(SR),
                "-f", "f32le", os.path.join(out, "raw.f32")], check=True)
x = np.fromfile(os.path.join(out, "raw.f32"), dtype=np.float32).reshape(-1, 2).astype(np.float64)
n = int(TOTAL * SR); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
arp = np.zeros(n)
tones = sorted(set(m + 12 * o for o in (0, 1) for m in ch))[:6]
for j, m in enumerate(tones):
    put(arp, tp + (j + 1) * EIGHTH, bell(mtof(m), .5, .8, 2.0, 1.2))
arp = reverb(arp, .30)
arp = arp / (np.max(np.abs(arp)) + 1e-9) * np.max(np.abs(x)) * 0.32
x += arp[:, None]
fn = int(1.0 * SR); x[-fn:] *= np.linspace(1, 0, fn)[:, None]
x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
pre = os.path.join(out, "premix.wav")
with wave.open(pre, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
os.remove(os.path.join(out, "raw.f32"))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", af, "-ar", "48000", "-t", str(TOTAL), os.path.join(out, "music.wav")], check=True)
print("peak note", round(tp, 2), "chord", ch, "arp", tones)
