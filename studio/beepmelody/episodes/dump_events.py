"""Export an episode's music (event list) for the Atelier musique: python3 dump_events.py <module> <title> <out.json>"""
import sys, json, importlib
mod, title, out = sys.argv[1:4]
M = importlib.import_module(mod)
def r(x): return round(x, 3) if isinstance(x, float) else x
ev = []
for t, k, kw in M.EV:
    o = {"t": round(t, 3), "k": k}
    for key, v in kw.items():
        if key in ("m", "d", "v"): o[key] = r(float(v)) if key != "m" else int(v)
        elif key == "ch": o["ch"] = [int(x) for x in v]
    ev.append(o)
starts = getattr(M, "START"); durs = getattr(M, "DUR")
names = getattr(M, "NAMES")
secs = [{"name": n, "t0": round(starts[n], 2), "t1": round(starts[n] + durs[n], 2)} for n in names]
json.dump({"title": title, "bpm": 116, "total": round(M.TOTAL + 2, 2), "secs": secs, "events": ev}, open(out, "w"), separators=(",", ":"))
print(out, len(ev), "events")
