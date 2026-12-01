"""Version récit (un cycle de lavage suivi de bout en bout), sans cartes de chapitre."""
import json, subprocess, os, sys
VERT = len(sys.argv) > 1 and sys.argv[1] == "v"
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(f"{H}/script.json"))["R"]; ST = json.load(open(f"{H}/voix_R/starts.json")); SC = json.load(open(f"{H}/scenes.json"))
V = [("START","front",["selecteur","boutons"],[],"Press start",None),
 ("START","front",["carteF"],[],"The brain",None),
 ("LOCK","front",["porte","gache"],[],"Door locks",None),
 ("FILL","top",["electrovanne"],["fIn"],"Electric valve",None),
 ("FILL","top",["electrovanne","tremie"],["fHose"],"Through the drawer",None),
 ("FILL","top",["tremie"],["fHopper"],"Hopper → tub",None),
 ("FILL","top",["pressostat","cuve"],["fAir"],"Pressure switch",None),
 ("HEAT","back",["resistance"],[],"Heating element","hot"),
 ("HEAT","back",["resistance"],[],"Temperature sensor",None),
 ("WASH","back",["poulie","courroie","moteur"],["fBelt"],"Motor + belt","spin"),
 ("WASH","back",["poulie","dd"],[],"Direct drive","spin"),
 ("WASH","axe",["axe","roulements","joint"],[],"Shaft + bearings",None),
 ("WASH","float",[],[],"Back and forth","tumble"),
 ("DRAIN","front",["pumpX","sump"],["fSump"],"Drain pump",None),
 ("DRAIN","front",["trappe","pumpX"],[],"The filter",None),
 ("DRAIN","back",["vidange"],["fDrain"],"Out of the house",None),
 ("RINSE","top",["electrovanne","tremie"],["fHose"],"Rinse",None),
 ("SPIN","float",[],[],"","ramp"),
 ("SPIN","float",[],[],"The heavy lump","lump"),
 ("SPIN","float",[],[],"A tub that floats","calm"),
 ("DRY","top",["tunnel"],["fAirHot"],"Fan + heater",None),
 ("DRY","back",["condenseur"],["fCondB"],"Condenser",None),
 ("DONE","front",["gache"],[],"Door unlocks",None),
 ("DONE","front",[],[],"Next: the dishwasher",None)]
assert len(V) == len(S) == len(ST["beat_starts"]), (len(V), len(S), len(ST["beat_starts"]))
st, dur = ST["beat_starts"], ST["duration"]
TL = []
for i, (step, sc, hi, fl, key, ex) in enumerate(V):
    t0 = 0 if i == 0 else st[i]; t1 = st[i+1] if i+1 < len(V) else dur + 1.0
    TL.append({"k":"beat","t0":t0,"t1":t1,"ch":0,"title":"","step":step,"scene":sc,"hi":hi,"fl":fl,"key":key,"ex":ex,"cap":S[i]["t"]})
TOTAL = dur + 1.0
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",f"{H}/voix_R/voice.mp3","-af",f"apad=whole_dur={TOTAL:.3f}","-ar","44100","-ac","2",f"{H}/audio_R.wav"],check=True)
html = open(f"{H}/long_tpl.html").read().replace("/*SCENES*/", json.dumps(SC)).replace("/*TL*/", json.dumps({"TL":TL,"TOTAL":TOTAL})).replace("/*VERT*/0", "1" if VERT else "0")
open(f"{H}/long_R{'v' if VERT else ''}.html","w").write(html); print("R total", round(TOTAL,1))
