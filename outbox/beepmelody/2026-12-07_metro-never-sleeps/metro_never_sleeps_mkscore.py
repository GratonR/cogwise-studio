"""metro-never-sleeps — the score (co-pilot step 2, Guillaume 7 Dec.: « inspire-toi du thème de la vidéo de Paris »).

Skeleton taken from the Paris episode's theme (music_first/midi-suite-courte.json, « Midi · la suite »):
same key (A minor), same tempo (132 BPM), same progression (i–VI–III–VII), same Atelier instruments and the
same arc of layers (bell wake-up -> rising mallet -> square-lead drops -> bell breath -> bell end).
What changes, from the data: 1 section = 1 day (4 bars), 1 note = 1 hour (168 notes).
  rhythm of a day (the subject's own musical thing): the 8 hours 0-7 h are quarter notes (the city is asleep,
  2 bars), the 16 hours 8-23 h are eighth notes (the city runs, 2 bars) -> every day speeds up at 8 AM.
  pitch: entries (sqrt scale 5,000..455,000) pick a chord tone of the bar's chord, E4..B5 (1.5 octave max).
  arrangement: Mon = montée (mallet, riser), Tue-Fri = drops (square lead, full kit), Sat-Sun = respiration
  (bell, light kit) = the break; drop = the week's peak hour (Wed 5 PM) inside the Wednesday drop.
usage: python3 metro_never_sleeps_mkscore.py <out_score.json>
"""
import csv, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = json.load(open(os.path.join(HERE, "..", "music_first", "midi-suite-courte.json")))
SRC = SRC["versions"][SRC.get("cur", 0)]["score"] if "versions" in SRC else SRC
SEC = {s["name"]: s for s in SRC["sections"]}
ROWS = list(csv.DictReader(open(os.path.join(HERE, "metro_never_sleeps_week.csv"), encoding="utf-8")))
VAL = [int(r["entries"]) for r in ROWS]
PROG = SRC["progression"]                     # [0, 5, 2, 6] scale degrees -> Am F C G
INTRO_BARS = 2
# rhythm of one day: hours 0-7 = quarter notes (beats 0..7), hours 8-23 = eighth notes (beats 8..15.5)
RHYTHM = [(float(h), 1.0) for h in range(8)] + [(8 + .5 * k, .5) for k in range(16)]
LO, HI = -3, 8                                # E4 .. B5 (R+24 = A4)

def x_of(v):
    return min(1, max(0, (math.sqrt(max(v, 5000)) - math.sqrt(5000)) / (math.sqrt(455000) - math.sqrt(5000))))

def chord_tones(cd):
    return sorted(d for k in range(-2, 4) for d in (cd + 7 * k, cd + 2 + 7 * k, cd + 4 + 7 * k) if LO <= d <= HI)

def degree(v, bar):
    t = chord_tones(PROG[bar % len(PROG)]); return t[int(round(x_of(v) * (len(t) - 1)))]

def sec(base, name, **o):
    s = {k: v for k, v in SEC[base].items() if k != "melody"}; s.update(name=name, melody=[]); s.update(o); return s

DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
LOOK = {"MON": ("montée", {}), "TUE": ("drop", {}), "WED": ("drop", {}), "THU": ("drop 2", {}), "FRI": ("drop 2", {}),
        "SAT": ("respiration", {"bass": 1}), "SUN": ("respiration", {})}

def build():
    secs = [sec("réveil", "intro", bars=INTRO_BARS, lead="none")]
    bar0 = INTRO_BARS
    for d, day in enumerate(DAYS):
        base, o = LOOK[day]
        mel = []
        for h, (bt, ln) in enumerate(RHYTHM):
            v = VAL[d * 24 + h]; bar = bar0 + int(bt // 4)
            mel.append([bt, degree(v, bar), ln])
        secs.append(sec(base, day, bars=4, melody=mel, **o)); bar0 += 4
    secs.append(sec("fin", "end", bars=4, lead="none"))
    return {"title": "168 hours (after « Midi · la suite »)", "bpm": SRC["bpm"], "root": SRC["root"], "scale": SRC["scale"],
            "progression": PROG, "sections": secs}

if __name__ == "__main__":
    sc = build(); json.dump(sc, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    for s in sc["sections"]: print(s["name"], s["bars"], s.get("lead"), "drums", s["drums"], [m[1] for m in s["melody"]])
