#!/usr/bin/env python3
"""Contrôle qualité d'un épisode rendu, AVANT la carte de validation (Guillaume, 30/11).

Mesure ce qui a causé le plus de retouches (30 sur 108) : rythme lent, pas assez d'infos,
répétitions, accroche floue, voix instable, durée. Ne juge pas le goût : il signale.

Usage : python3 tools/qc.py outbox/cogwise/YYYY-MM-DD_<slug> [--json out.json]
Sortie : un résumé lisible + un JSON {ok, score, flags[], metrics{}}.
Code de sortie 1 si un point BLOQUANT est trouvé (la tâche corrige avant d'envoyer la carte).
"""
import json, re, subprocess, sys, statistics as st
from pathlib import Path

STOP = set("""a an the and or but if so of to in on at by for with from into onto over under up down out off is are was were be been being
it its it's this that these those there here what which who whom whose when where why how than then too very just only also even
you your yours we our us they their them he his she her i me my mine not no nor can can't cannot will would could should may might
must do does did done have has had having get gets got make makes made one two three as about all any each every more most other some
such own same s t don't doesn't isn't aren't that's what's here's there's let's like into back still now""".split())
WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*|\d+(?:[.,]\d+)?")

# Seuils calés sur les retouches passées (voir METHOD.md, « Contrôle qualité »).
WPS_SLOW, WPS_FAST = 2.15, 2.75          # débit global (mots / s de voix)
BEAT_WPS_SLOW = 1.7                      # un beat qui traîne
GAP_MAX = 1.1                            # silence max entre deux phrases (s)
NOVELTY_MIN = 0.58                       # part des mots pleins jamais dits avant
NEW_PER_BEAT_MIN = 3                     # mots pleins nouveaux par beat
REPEAT_JACCARD = 0.38                    # deux phrases trop proches
HOOK_END_MAX, SECRET_START_MAX = 7.0, 8.5   # fin de la 1re PHRASE (pas du 1er sous-titre) ; méthode : accroche ≤ 3 s
LOUD_SPREAD_MAX = 7.0                    # écart de volume entre phrases (LU)
DUR_MIN, DUR_MAX = 62.0, 75.0

def srt(path):
    cues = []
    for blk in re.split(r"\n\s*\n", path.read_text(encoding="utf-8").strip()):
        lines = [l for l in blk.strip().splitlines() if l.strip()]
        if len(lines) < 2: continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", lines[1] if "-->" in lines[1] else lines[0])
        if not m: continue
        g = list(map(int, m.groups()))
        a = g[0]*3600 + g[1]*60 + g[2] + g[3]/1000; b = g[4]*3600 + g[5]*60 + g[6] + g[7]/1000
        text = " ".join(lines[2:] if "-->" in lines[1] else lines[1:])
        cues.append({"a": a, "b": b, "text": text})
    return cues

def content(text):
    out = []
    for w in WORD.findall(text.lower()):
        w = w.strip("'-")
        if not w or w in STOP or len(w) < 3 and not w[0].isdigit(): continue
        if w.endswith("ies") and len(w) > 4: w = w[:-3] + "y"
        elif w.endswith("es") and len(w) > 4 and w[-3] in "sxz": w = w[:-2]
        elif w.endswith("s") and len(w) > 3 and not w.endswith("ss"): w = w[:-1]
        out.append(w)
    return out

def loudness(audio, cues):
    """Volume intégré (LUFS) de chaque phrase, via ffmpeg ebur128. None si ffmpeg ou le fichier manque."""
    vals = []
    for c in cues:
        d = max(0.4, c["b"] - c["a"])
        try:
            r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{c['a']:.2f}", "-t", f"{d:.2f}", "-i", str(audio),
                                "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, timeout=60)
            m = re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", r.stderr)
            vals.append(float(m[-1]) if m else None)
        except Exception:
            vals.append(None)
    return vals

def run(folder):
    folder = Path(folder); slug = folder.name.split("_", 1)[-1]
    meta = json.loads((folder / f"{slug}_meta.json").read_text()) if (folder / f"{slug}_meta.json").exists() else {}
    cues = srt(folder / f"{slug}.srt")
    flags, M = [], {}
    def flag(level, code, msg): flags.append({"level": level, "code": code, "msg": msg})
    if not cues:
        return {"ok": False, "flags": [{"level": "bloquant", "code": "srt", "msg": "Sous-titres introuvables : impossible de contrôler."}], "metrics": {}}
    # durée
    dur = meta.get("duration")
    if dur is None:
        try:
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(folder / f"{slug}.mp4")], capture_output=True, text=True).stdout.strip())
        except Exception: dur = None
    M["duree_s"] = round(dur, 1) if dur else None
    if dur and not (DUR_MIN <= dur <= DUR_MAX): flag("bloquant", "duree", f"Durée {dur:.1f} s hors de {DUR_MIN:.0f}–{DUR_MAX:.0f} s.")
    # débit
    words = [len(WORD.findall(c["text"])) for c in cues]; speech = sum(max(.1, c["b"] - c["a"]) for c in cues)
    wps = sum(words) / speech; M["mots"] = sum(words); M["debit_mots_s"] = round(wps, 2)
    if wps < WPS_SLOW: flag("bloquant", "lent", f"Débit {wps:.2f} mots/s : ça traîne (retouches « trop lent » sous ~{WPS_SLOW}). Resserre des phrases ou ajoute de l'info, pas des pauses.")
    if wps > WPS_FAST: flag("bloquant", "rapide", f"Débit {wps:.2f} mots/s : trop rapide (au-delà de {WPS_FAST}, retour ISS). Coupe des mots.")
    slow = [i + 1 for i, c in enumerate(cues[:-1]) if words[i] / max(.1, c["b"] - c["a"]) < BEAT_WPS_SLOW and (c["b"] - c["a"]) > 2.5]   # la dernière phrase (récap) a le droit de poser
    if slow: flag("attention", "beats_lents", f"Beat(s) {', '.join(map(str, slow))} au débit < {BEAT_WPS_SLOW} mots/s.")
    gaps = [(i + 1, round(cues[i + 1]["a"] - cues[i]["b"], 2)) for i in range(len(cues) - 1)]
    big = [f"{i}→{i+1} ({g} s)" for i, g in gaps if g > GAP_MAX]
    M["silence_max_s"] = max([g for _, g in gaps] or [0])
    if big: flag("attention", "trous", "Silence long entre " + ", ".join(big) + ".")
    # densité / répétition
    seen, new_per, allc = set(), [], []
    for c in cues:
        cw = content(c["text"]); allc += cw; n = [w for w in dict.fromkeys(cw) if w not in seen]; new_per.append(len(n)); seen.update(cw)
    nov = len(set(allc)) / max(1, len(allc)); M["nouveaute"] = round(nov, 2); M["mots_pleins_nouveaux_par_beat"] = new_per
    if nov < NOVELTY_MIN: flag("bloquant", "peu_info", f"Seulement {nov:.0%} de mots pleins nouveaux : ça répète plus que ça n'apprend (retouches « pas assez d'infos »).")
    thin = [i + 1 for i, n in enumerate(new_per) if n < NEW_PER_BEAT_MIN and i not in (0, len(cues) - 1)]
    if len(thin) >= 2: flag("attention", "beats_vides", f"Beats {', '.join(map(str, thin))} : moins de {NEW_PER_BEAT_MIN} mots pleins nouveaux.")
    sets = [set(content(c["text"])) for c in cues]; reps = []
    for i in range(len(sets)):
        for j in range(i + 1, len(sets) - 1):          # la dernière phrase (récap) a le droit de répéter
            if sets[i] and sets[j] and len(sets[i] & sets[j]) / len(sets[i] | sets[j]) > REPEAT_JACCARD: reps.append(f"{i+1}/{j+1}")
    if reps: flag("attention", "repetition", "Phrases trop proches : " + ", ".join(reps) + ".")
    # accroche
    c0 = cues[0]; s1 = re.split(r"(?<=[.!?…])\s+", c0["text"].strip())[0]; frac = len(WORD.findall(s1)) / max(1, len(WORD.findall(c0["text"])))
    hook = c0["a"] + frac * (c0["b"] - c0["a"])
    M["accroche_fin_s"] = round(hook, 1); M["secret_debut_s"] = round(cues[1]["a"], 1) if len(cues) > 1 else None
    if hook > HOOK_END_MAX: flag("attention", "accroche_longue", f"La 1re phrase finit à {hook:.1f} s (vise ≤ {HOOK_END_MAX} s : l'accroche tient en une phrase courte).")
    if len(cues) > 1 and cues[1]["a"] > SECRET_START_MAX: flag("attention", "secret_tard", f"La révélation commence à {cues[1]['a']:.1f} s (vise < {SECRET_START_MAX:.0f} s).")
    title = re.sub(r"#\w+|[^\w\s']", " ", meta.get("title", "")); tw = set(content(title)); hw = set(content(cues[0]["text"]))
    M["accroche_mots_du_titre"] = sorted(tw & hw)
    if tw and not (tw & hw): flag("attention", "accroche_floue", "La première phrase ne reprend aucun mot du titre : on ne capte pas tout de suite de quoi on parle (retouche « ruban téflon »).")
    # voix
    audio = next((p for p in [folder / f"{slug}_voice.mp3", folder / "stems" / "voice.wav", folder / "stems" / "voice.mp3"] if p.exists()), None)
    if audio:
        L = loudness(audio, cues); ok = [v for v in L if v is not None and v > -60]
        if len(ok) >= 4:
            spread = max(ok) - min(ok); med = st.median(ok); M["voix_ecart_LU"] = round(spread, 1)
            weak = [i + 1 for i, v in enumerate(L) if v is not None and v < med - LOUD_SPREAD_MAX / 2 - 1]
            if spread > LOUD_SPREAD_MAX or weak: flag("attention", "voix_instable", f"Volume de la voix irrégulier (écart {spread:.1f} LU)" + (f", phrases {', '.join(map(str, weak))} nettement plus faibles" if weak else "") + " (retouches « voix pas stable »).")
    # chiffres à sourcer (la tâche les coche contre ses sources)
    nums = sorted(set(re.findall(r"\b\d[\d,.]*\s*(?:%|percent|km|m|cm|mm|kg|g|kpa|psi|bar|°|degrees|ft|feet|inches|mph|km/h|years?|times)?", " ".join(c["text"] for c in cues), flags=re.I)))
    M["chiffres_a_sourcer"] = [n.strip() for n in nums if n.strip()]
    bloq = [f for f in flags if f["level"] == "bloquant"]
    score = max(0, 100 - 25 * len(bloq) - 8 * (len(flags) - len(bloq)))
    return {"ok": not bloq, "score": score, "flags": flags, "metrics": M}

def summary(r):
    m = r["metrics"]; parts = []
    if m.get("duree_s"): parts.append(f"{m['duree_s']} s")
    if m.get("debit_mots_s"): parts.append(f"{m['debit_mots_s']} mots/s")
    if m.get("nouveaute") is not None: parts.append(f"{int(m['nouveaute']*100)} % d'info nouvelle")
    if m.get("voix_ecart_LU") is not None: parts.append(f"voix ±{m['voix_ecart_LU']} LU")
    head = ("OK" if r["ok"] and not r["flags"] else "OK avec remarques" if r["ok"] else "À CORRIGER") + f" ({r.get('score', 0)}/100)"
    return "Contrôle qualité : " + head + " · " + " · ".join(parts) + ("" if not r["flags"] else " · " + " ; ".join(f["msg"] for f in r["flags"]))

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    r = run(sys.argv[1])
    if "--json" in sys.argv: Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(summary(r))
    sys.exit(0 if r["ok"] else 1)
