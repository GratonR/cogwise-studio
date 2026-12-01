"""Lave-vaisselle : récit d'un cycle (même méthode que lave-linge/make2.py). `python3 make.py [v] [preview]`
preview = sans voix (durées estimées à 2,6 mots/s) pour valider le placement avant le job de voix."""
import json, subprocess, os, sys
VERT = "v" in sys.argv[1:]; PREVIEW = "preview" in sys.argv[1:]
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(f"{H}/script.json"))["R"]
V = [("START","front",["panel"],[],"Press start",None),
 ("START","front",["carte"],[],"The brain",None),
 ("CHECK","door",["latch","latchC"],[],"Door check","click"),
 ("CHECK","cut",["drainpump","sump"],["fDrain"],"Empty first",None),
 ("FILL","cut",["valve"],["fIn"],"Electric valve",None),
 ("FILL","cut",["block"],["fIn","fBlock"],"The side block",None),
 ("FILL","cut",["softener"],["fBlock","fSoft"],"Softener",None),
 ("FILL","cut",["sump","filter"],["fSoft"],"About 4 liters",None),
 ("WASH","cut",["pump"],["fCirc"],"Wash pump",None),
 ("WASH","top",["arm","push"],[],"Spray arms","spin"),
 ("WASH","cut",["diverter","armLow","armUp","tubeUp"],["fCirc","fUp"],"Lower, then upper","alt"),
 ("WASH","cut",["filter","armLow"],["fJets","fBack","fCirc"],"Round and round",None),
 ("WASH","cut",["heater","pump"],["fCirc"],"Heater","hot"),
 ("WASH","cut",["heater"],["fCirc"],"50-65 °C · 120-150 °F","hot"),
 ("WASH","door",["dispenser"],[],"Detergent","open"),
 ("DRAIN","cut",["drainpump","sump"],["fDrain"],"Drain pump",None),
 ("DRAIN","cut",["hose"],["fDrain"],"The high loop",None),
 ("DRAIN","cut",["tray","float","leak"],[],"Leak guard","leak"),
 ("RINSE","cut",["valve","pump"],["fIn","fCirc","fJets"],"Rinse",None),
 ("RINSE","door",["rinseaid"],[],"Rinse aid",None),
 ("DRY","cut",["steam"],[],"No fan",None),
 ("DRY","cut",["steam","drops"],[],"Condensation",None),
 ("DRY","cut",["steam"],[],"Why plastic stays wet",None),
 ("DONE","front",["panel"],[],"Done",None)]
assert len(V) == len(S), (len(V), len(S))
if PREVIEW:
    st, t = [], 0.0
    for b in S: st.append(t); t += len(b["t"].split()) / 2.6 + 0.4
    dur = t
else:
    ST = json.load(open(f"{H}/voix_R/starts.json")); st, dur = ST["beat_starts"], ST["duration"]
    assert len(st) == len(S)
TL = []
for i, (step, sc, hi, fl, key, ex) in enumerate(V):
    t0 = 0 if i == 0 else st[i]; t1 = st[i+1] if i+1 < len(V) else dur + 1.0
    TL.append({"t0": t0, "t1": t1, "step": step, "scene": sc, "hi": hi, "fl": fl, "key": key, "ex": ex, "cap": S[i]["t"]})
TOTAL = dur + 1.0
if not PREVIEW:
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",f"{H}/voix_R/voice.mp3","-af",f"apad=whole_dur={TOTAL:.3f}","-ar","44100","-ac","2",f"{H}/audio_R.wav"],check=True)
html = open(f"{H}/tpl.html").read().replace("/*TL*/", json.dumps({"TL": TL, "TOTAL": TOTAL})).replace("/*VERT*/0", "1" if VERT else "0")
out = f"{H}/long_R{'v' if VERT else ''}.html"; open(out, "w").write(html)
print(os.path.basename(out), "total", round(TOTAL, 1), "mids", ",".join(str(round((x['t0']+x['t1'])/2, 2)) for x in TL))
