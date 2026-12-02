"""Export an episode's music (event list) for the Atelier musique: python3 dump_events.py <module> <title> <out.json>"""
import sys, json, importlib
mod, title, out = sys.argv[1:4]
M = importlib.import_module(mod)
def r(x): return round(x, 3) if isinstance(x, float) else x
ev = []
KIND = getattr(M, "ATELIER_KIND", {})                  # episode-specific timbre -> Atelier timbre
SRC = list(M.EV) + (list(M.atelier_events()) if hasattr(M, "atelier_events") else [])   # + the groove rendered outside EV
for t, k, kw in SRC:
    k = KIND.get(k, k)
    o = {"t": round(t, 3), "k": k}
    for key, v in kw.items():
        if key in ("m", "d", "v"): o[key] = r(float(v)) if key != "m" else int(v)
        elif key == "ch": o["ch"] = [int(x) for x in v]
    ev.append(o)
total = float(getattr(M, "TOTAL", 0) or (max(e["t"] for e in ev) + 2))
if hasattr(M, "ATELIER_SECS"):
    secs = [{"name": n, "t0": round(a, 2), "t1": round(b, 2)} for n, a, b in M.ATELIER_SECS]
else:
  try:
    starts, durs, names = M.START, M.DUR, M.NAMES
    secs = [{"name": n, "t0": round(starts[n], 2), "t1": round(starts[n] + durs[n], 2)} for n in names]
  except Exception:
    secs = [{"name": "track", "t0": 0.0, "t1": round(total, 2)}]
beat = getattr(M, "BEAT", None)
bpm = round(60 / beat) if isinstance(beat, (int, float)) and beat > 0 else getattr(M, "BPM", 116)
ev.sort(key=lambda e: e["t"])
json.dump({"title": title, "bpm": bpm, "total": round(total + 2, 2), "secs": secs, "events": ev}, open(out, "w"), separators=(",", ":"))
print(out, len(ev), "events")
