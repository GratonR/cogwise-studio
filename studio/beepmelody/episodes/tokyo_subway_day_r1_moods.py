"""BeepMelody · Tokyo's trains (retravail r1, step 2): three 8 s music excerpts "in the spirit of the Paris metro video".
Skeleton = Guillaume's « Midi · la suite (version courte) » (music_first/midi-suite-courte.json), the song of paris-metro-day,
rendered with the Atelier synth (tools/render_score.js). Decision r1 = « tozai »: 1 note = 1 Tozai train.
Passage = the busiest one: Tozai Kiba -> Monzen-nakacho, 7:30-7:59 (12 trains), 8:00-8:29 (13), 8:30-8:59 (13)
(tokyo_subway_day_tozai.csv, MLIT 2015 Census). Each half hour = 2 bars; its trains = its melody notes, evenly on the
8th-note grid (more trains = denser bar); the pitch keeps the contour of Midi's own motif (as in Paris).
Usage: python3 tokyo_subway_day_r1_moods.py <outdir>"""
import sys, os, csv, json, subprocess, copy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)

TR = {r["band"]: int(r["trains"]) for r in csv.DictReader(open(os.path.join(HERE, "tokyo_subway_day_tozai.csv")))}
BANDS = [("7:30", "7:30～7:59"), ("8:00", "8:00～8:29"), ("8:30", "8:30～8:59")]
N = [TR[b] for _, b in BANDS]
assert N == [12, 13, 13], N

src = json.load(open(os.path.join(HERE, "..", "music_first", "midi-suite-courte.json")))
if "versions" in src: src = src["versions"][src.get("cur", 0)]["score"]
SEC = {s["name"]: s for s in src["sections"]}
MOT_RISE = [m[1] for m in SEC["montée"]["melody"]]
MOT_DROP = [m[1] for m in SEC["drop"]["melody"]]


def melody(n, motif, bars=2, off=0):
    slots = bars * 8                       # 8th notes
    pos = [round(j * slots / n) for j in range(n)]
    mel = []
    for j, p in enumerate(pos):
        nxt = pos[j + 1] if j + 1 < n else slots
        mel.append([p / 2, motif[(j + off) % len(motif)], max(.5, (nxt - p) / 2)])
    return mel


def sec(name, n, motif, base, off=0, **kw):
    s = {k: base[k] for k in ("arp", "bass", "drums", "keys", "lead", "pad", "riser")}
    s.update(name=name, bars=2, melody=melody(n, motif, off=off)); s.update(kw); return s


OPTS = {
    "paris": dict(label="A · Paris tel quel", bpm=132, scale="minor", root="A",
                  secs=[("rise", {}), ("drop", {}), ("drop", {})]),
    "quai": dict(label="B · Paris en majeur, cloches de quai", bpm=124, scale="major", root="A",
                 secs=[("rise", dict(lead="bell", drums=1, riser=True)), ("drop", dict(lead="mallet", drums=2)),
                       ("drop", dict(lead="bell", drums=2))]),
    "rush": dict(label="C · Paris en heure de pointe", bpm=150, scale="harmonic", root="A",
                 secs=[("rise", dict(lead="horn", drums=2, bass=2)), ("drop", dict(lead="lead", drums=3, bass=2)),
                       ("drop", dict(lead="horn", drums=3, bass=2))]),
}

rep = {}
for key, o in OPTS.items():
    sc = {"title": f"Tokyo trains · {o['label']}", "bpm": o["bpm"], "root": o["root"], "scale": o["scale"],
          "progression": src["progression"], "sections": []}
    for k, ((lab, _), n, (kind, kw)) in enumerate(zip(BANDS, N, o["secs"])):
        base = SEC["montée"] if kind == "rise" else SEC["drop"]
        mot = MOT_RISE if kind == "rise" else MOT_DROP
        sc["sections"].append(sec(lab, n, mot, base, off=k * 3, **kw))
    sp = os.path.join(OUT, f"{key}.score.json"); json.dump(sc, open(sp, "w"), ensure_ascii=False)
    wav = os.path.join(OUT, f"{key}_full.wav"); ev = os.path.join(OUT, f"{key}.events.json")
    r = subprocess.run(["node", os.path.join(ROOT, "tools", "render_score.js"), "--score", sp, "--wav", wav, "--events", ev],
                       capture_output=True, text=True, cwd=ROOT)
    if r.returncode: print(r.stderr); sys.exit(1)
    E = json.load(open(ev))
    t_drop = E["secs"][1]["t0"]
    t0 = max(0.0, t_drop - 3.0)
    notes = [e for e in E["events"] if e.get("k") in ("mallet", "bell", "lead", "horn", "harpsi", "epiano", "accordion")]
    inwin = [e for e in notes if t0 <= e["t"] < t0 + 8]
    x = os.path.join(OUT, f"{key}.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-t", "8", "-i", wav, "-af",
                    "afade=t=in:d=0.15,afade=t=out:st=7.4:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", x], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", x, "-vn", "-c:a", "libopus", "-b:a", "64k",
                    os.path.join(OUT, f"tokyo-r1-{key}.webm")], check=True)
    rep[key] = dict(label=o["label"], bpm=o["bpm"], scale=o["scale"], total_notes=len(notes), trains=sum(N),
                    window=[round(t0, 2), round(t0 + 8, 2)], drop_at=round(t_drop, 2), notes_in_window=len(inwin),
                    secs=E["secs"])
    assert len(notes) == sum(N), (key, len(notes))
json.dump(rep, open(os.path.join(OUT, "report.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(rep, indent=1, ensure_ascii=False))
