"""BeepMelody · Tokyo's trains (retravail r2) : full score.  1 note = 1 Tozai train (Kiba -> Monzen-nakacho, weekday).
Decisions : r1 = « tozai » (1 note = 1 train), r2 = « paris » (Midi · la suite, version courte, A minor 132 BPM, Paris instruments).
Clock : 1 hour of the day = 2 bars (constant scale), so the note density IS the train frequency (26 trains/h at the rush
-> 16th notes, ~12/h at midday -> 8th notes). Sections of Midi kept in order, their length set by the hours they cover :
  réveil 4 bars  first train-6:59     montée 2  7:00-7:59     drop 4  8:00-9:59     respiration 10  10:00-14:59
  re-montée 4  15:00-16:59             drop 2  6  17:00-19:59  fin 9  20:00-last train (24:00 band = half an hour = 1 bar)
Each band's trains are spread evenly (custom renderer tokyo_subway_day_render.js = render_score + free melody notes) on the 16th grid of its bars; the pitch keeps the contour of that section's Midi motif.
Usage : python3 tokyo_subway_day_r2_score.py <outdir>   -> score.json, events.json, music_raw.wav, plan.json"""
import sys, os, csv, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)

ROWS = list(csv.DictReader(open(os.path.join(HERE, "tokyo_subway_day_tozai.csv"))))
TR = {r["band"]: int(r["trains"]) for r in ROWS}
B = [r["band"] for r in ROWS]
# (section of Midi, [(band, bars)])
PLAN = [("réveil", [(B[0], 4)]),
        ("montée", [(B[1], 1), (B[2], 1)]),
        ("drop", [(B[3], 1), (B[4], 1), (B[5], 1), (B[6], 1)]),
        ("respiration", [(B[7], 2), (B[8], 4), (B[9], 4)]),
        ("re-montée", [(B[10], 4)]),
        ("drop 2", [(B[11], 2), (B[12], 2), (B[13], 2)]),
        ("fin", [(B[14], 2), (B[15], 2), (B[16], 2), (B[17], 2), (B[18], 1)])]
assert [b for _, g in PLAN for b, _ in g] == B
assert sum(TR.values()) == 291

src = json.load(open(os.path.join(HERE, "..", "music_first", "midi-suite-courte.json")))
if "versions" in src: src = src["versions"][src.get("cur", 0)]["score"]
SEC = {s["name"]: s for s in src["sections"]}

score = {"title": "Tokyo's trains · Midi la suite (Tozai, 1 note = 1 train)", "bpm": src["bpm"], "root": src["root"],
         "scale": src["scale"], "progression": src["progression"], "sections": []}
plan, notes_in, barg = [], [], 0
for si, (name, grp) in enumerate(PLAN):
    base = SEC[name]; motif = [m[1] for m in base["melody"]]
    mel, bar0, k = [], 0, 0
    for band, bars in grp:
        n = TR[band]; slots = bars * 16
        pos = [round(j * slots / n) for j in range(n)]
        for j, p in enumerate(pos):
            nxt = pos[j + 1] if j + 1 < n else slots
            notes_in.append({"b": (barg + bar0) * 4 + p / 4, "d": motif[k % len(motif)], "l": max(.25, (nxt - p) / 4),
                             "k": base["lead"], "sec": si, "i": len(notes_in), "v": .4 if slots / n >= 2 else .34})
            k += 1
        plan.append({"band": band, "trains": n, "section": name, "bar0": bar0, "bars": bars})
        bar0 += bars
    s = {kk: base[kk] for kk in ("arp", "bass", "drums", "keys", "lead", "pad", "riser")}
    s.update(name=name, bars=bar0, melody=[]); barg += bar0
    score["sections"].append(s)

sp = os.path.join(OUT, "score.json"); json.dump(score, open(sp, "w"), ensure_ascii=False)
npth = os.path.join(OUT, "notes.json"); json.dump(notes_in, open(npth, "w"))
wav, ev = os.path.join(OUT, "music_raw.wav"), os.path.join(OUT, "events.json")
r = subprocess.run(["node", os.path.join(HERE, "tokyo_subway_day_render.js"), "--score", sp, "--notes", npth, "--wav", wav, "--events", ev],
                   capture_output=True, text=True, cwd=ROOT)
print(r.stdout[-2000:], r.stderr[-2000:])
if r.returncode: sys.exit(1)
E = json.load(open(ev))
LEAD = ("mallet", "bell", "lead", "horn", "harpsi", "epiano", "accordion")
notes = sorted([e for e in E["events"] if e.get("k") in LEAD], key=lambda e: (e["t"], e.get("i", 0)))
assert len(notes) == 291, len(notes)
# train index per note, in time order = band order
order = [b for b, n in ((p["band"], p["trains"]) for p in plan) for _ in range(n)]
for i, e in enumerate(notes): e["train"] = i; e["band"] = order[i]
json.dump({"plan": plan, "secs": E["secs"], "bpm": E["bpm"], "total": E.get("total"),
           "notes": [{"t": e["t"], "train": e["train"], "band": e["band"], "m": e.get("m")} for e in notes]},
          open(os.path.join(OUT, "plan.json"), "w"), ensure_ascii=False)
print("secs", [(s["name"], round(s["t0"], 2), round(s["t1"], 2)) for s in E["secs"]], "last note", round(notes[-1]["t"], 2))
