"""BEEPMELODY — WORLD CUP SEMIS & FINALS ON PENALTIES (rework v2, 2026-12-01: "too fast, too many dates, music not hype").
The 8 men's World Cup semi-finals and finals decided on penalties (1982 -> 2022; none in 2026), 72 kicks, kick by kick,
in the order they were taken (subset of wc_shootouts.csv, built by wc_shootouts_data.py, 2 sources each).
Every kick = one BEAT at 128 BPM (0.47 s, was a 16th at 148). Four-on-the-floor stadium house in E minor (Em-C-G-D).
The team that kicks first is the brass voice (cyan), the other the bell voice (amber): each team's n-th kick climbs one
step up the current chord, so a shoot-out is a rising call-and-response. A miss = a WRONG note (detuned cluster).
Before the last kick: the band drops out for 2 beats, snare roll + riser (the build), then the drop: scored = stab + crash
+ crowd, missed = boom. Refrain: every time France go out (3 times), the same three falling notes.
Scene: night stadium, floodlit goal; TV-style shoot-out card; at the bottom a wall, one row per shoot-out.

    python3 wc_shootouts.py info out | preview out <scene>:<s> ... | at out <T> ... | audio out/music.wav | render out | final out x.mp4
"""
import sys, os, math, random, subprocess, csv
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "..", "this-melody-is", "engine")
sys.path.insert(0, ENGINE)
import v2
from v2 import (AW, AH, TW, TH, OW, OH, FPS, text, ease, lerp)
from pi import Ctx, warp
sys.path.insert(0, HERE)
from wc_shootouts_data import NAME

FXK = float(os.environ.get("PI_FX", "0.8"))

# ================= data =================
ROUNDS = ("SEMI-FINAL", "FINAL")
K = [k for k in csv.DictReader(open(os.path.join(HERE, "wc_shootouts.csv"))) if k["round"] in ROUNDS]
_ren = {}
for k in K:
    for f in ("so", "kick", "n_kicks", "score_a", "score_b", "decisive"): k[f] = int(k[f])
    k["so_all"] = k["so"]; k["so"] = _ren.setdefault(k["so_all"], len(_ren) + 1)
NSO = max(k["so"] for k in K); N = len(K)
SO = []
for i in range(1, NSO + 1):
    ks = [k for k in K if k["so"] == i]; f = ks[0]["first"]
    sec = ks[0]["team_b"] if f == ks[0]["team_a"] else ks[0]["team_a"]
    SO.append(dict(i=i, kicks=ks, year=ks[0]["year"], round=ks[0]["round"], a=ks[0]["team_a"], b=ks[0]["team_b"],
                   first=f, second=sec, n=len(ks)))
for s in SO:                                     # team kick index (0-based) for each kick
    c = {s["first"]: 0, s["second"]: 0}
    for k in s["kicks"]:
        k["ti"] = c[k["team"]]; c[k["team"]] += 1
        k["voice"] = 0 if k["team"] == s["first"] else 1
        k["sf"] = k["score_a"] if s["first"] == s["a"] else k["score_b"]
        k["ss"] = k["score_b"] if s["first"] == s["a"] else k["score_a"]
NMISS = sum(k["outcome"] != "s" for k in K)

# ================= timeline: 1 kick = one beat at 128 BPM =================
# slot unit = one 8th note (half a beat); every kick sits on a beat (2 slots)
BPM = 128.0; BEAT = 60.0 / BPM; S = BEAT / 2                 # 0.234 s
KS = 2                                                      # slots per kick (one beat)
G = 4                                                       # the build before the last kick: 2 beats
PRE = 4                                                     # 2 beats to show who's up next (not for the 1st)
INTRO_SL = 4                                                # 2 beats of title
REFRAIN = ("FRA",)
slot = INTRO_SL
for j, s in enumerate(SO):
    s["start"] = slot
    if j: slot += PRE
    for q, k in enumerate(s["kicks"]):
        if k["decisive"]: slot += G
        k["slot"] = slot; k["t"] = slot * S; slot += KS
    s["dec_t"] = s["kicks"][-1]["t"]
    s["loser_refrain"] = s["b"] in REFRAIN
    slot += 4 if s["round"] != "FINAL" else 10              # after the last kick: 3 beats, 6 for a final
    s["end"] = slot
DATA_END_SL = slot
OUTRO_SL = 24
TOTAL_SL = DATA_END_SL + OUTRO_SL
INTRO = INTRO_SL * S; T_END = DATA_END_SL * S; TOTAL = TOTAL_SL * S
KT = [k["t"] for k in K]
SOT = [s["start"] * S for s in SO]
def kick_index(T): return int(np.searchsorted(KT, T, side="right")) - 1
def so_index(T): return max(0, int(np.searchsorted(SOT, T, side="right")) - 1)

# scenes: intro, one per World Cup, outro
YEARS = sorted(set(s["year"] for s in SO))
SC = [("intro", INTRO)]
for y in YEARS:
    ss = [s for s in SO if s["year"] == y]
    SC.append((y, (ss[-1]["end"] - ss[0]["start"]) * S))
SC.append(("outro", OUTRO_SL * S))
START, acc_ = {}, 0.0
for n_, d in SC: START[n_] = acc_; acc_ += d
DUR = dict(SC); NAMES = [n_ for n_, _ in SC]

# running W/L records (after each shoot-out's last kick)
REC = {}
for s in SO:
    s["rec"] = {}
    for tm, w in ((s["a"], 1), (s["b"], 0)):
        r = REC.setdefault(tm, [0, 0]); r[0 if w else 1] += 1; s["rec"][tm] = tuple(r)

# ================= music plan =================
PROG = [(4, (4, 7, 11)), (0, (0, 4, 7)), (7, (7, 11, 2)), (2, (2, 6, 9))]   # Em  C  G  D  (1 bar each)
def chord_at(sl): return PROG[(sl // 8) % 4]
def ladder(pcs, base=55, n=10):
    out, m = [], base
    while len(out) < n:
        if m % 12 in pcs: out.append(m)
        m += 1
    return out
def kick_note(k):
    root, pcs = chord_at(k["slot"]); L = ladder(pcs)
    return L[min(k["ti"], 4) + k["voice"]]
EV = []
def ev(t, kind, **kw): EV.append((t, kind, kw))
GAPS = [(s["dec_t"] - G * S, s["dec_t"]) for s in SO]
def muted(x): return any(a - 1e-6 <= x < b - 1e-6 for a, b in GAPS)
H = S / 2                                                   # 16th note
def bass_m(root): return 28 + (root - 4) % 12                # E1.. range
def build():
    ev(0.0, "riser", d=INTRO - 0.02, v=0.10)
    ev(0.0, "kick", v=0.22); ev(0.0, "crash", v=0.06); ev(BEAT, "kick", v=0.22)
    for q in range(8): ev(q * (INTRO / 8), "snare", v=0.03 + 0.012 * q)
    for sl in range(INTRO_SL, DATA_END_SL + 16):
        t = sl * S; root, pcs = chord_at(sl); p = sl % 8            # p: 8th within the bar
        if muted(t): continue
        out = sl >= DATA_END_SL
        g = 1.12 if out else 1.0
        if p % 2 == 0: ev(t, "kick", v=0.22 * g)                   # four on the floor
        if p in (2, 6): ev(t, "clap", v=0.075 * g)                 # 2 and 4
        if p % 2 == 1: ev(t, "ohat", v=0.030 * g)                  # offbeat open hat
        ev(t, "hat", v=0.010); ev(t + H, "hat", v=0.007)           # 16th hats
        if p % 2 == 1: ev(t, "bass", m=bass_m(root) + 12 * (p in (3, 7)), v=0.10 * g)   # pumping offbeat bass
        if p == 0: ev(t, "pad", m=root, pcs=pcs, d=8 * S, v=0.022 * g)
        if p == 0 and (sl // 8) % 4 == 3 and not out:              # little fill into every 4th bar
            for r in range(4): ev(t + 4 * S + r * H, "snare", v=0.03 + 0.01 * r)
    for s in SO:
        b0 = s["dec_t"] - G * S
        for r in range(8):                                          # the build: 16th snare roll, rising
            ev(b0 + r * H, "snare", v=0.035 + 0.012 * r)
        for r in range(8):                                          # then 32nds on the last beat
            ev(b0 + 4 * H + r * H / 2, "snare", v=0.06 + 0.01 * r)
        ev(b0, "riser", d=G * S, v=0.07)
        for k in s["kicks"]:
            m = kick_note(k); o = k["outcome"]
            if o == "s":
                ev(k["t"], "note", m=m, voice=k["voice"], v=0.19 if not k["decisive"] else 0.24)
            else:
                ev(k["t"], "sour", m=m, v=0.19 if not k["decisive"] else 0.24)
                ev(k["t"], {"v": "thud", "p": "clang", "m": "whoosh"}[o], v=0.11)
            if k["decisive"]:
                root, pcs = chord_at(k["slot"])
                if o == "s":
                    ev(k["t"], "stab", m=root, pcs=pcs, v=0.14); ev(k["t"], "crash", v=0.10)
                    ev(k["t"], "roar", d=1.4 if s["round"] != "FINAL" else 2.8, v=0.06)
                else:
                    ev(k["t"], "boom", v=0.26); ev(k["t"], "crash", v=0.07)
                    ev(k["t"], "roar", d=1.4 if s["round"] != "FINAL" else 2.8, v=0.05)
                ev(k["t"], "kick", v=0.26)
                if s["round"] == "FINAL":                            # stadium horns for the champions
                    for r, mm in enumerate((64, 64, 67, 64)):
                        ev(k["t"] + (2 + r) * S, "horn", m=mm, d=S * 0.8, v=0.06)
        if s["loser_refrain"]:
            t0 = s["dec_t"] + 2 * S
            for q, mm in enumerate((71, 69, 67)):
                ev(t0 + q * S, "refrain", m=mm, d=S * (0.9 if q < 2 else 2.0), v=0.09)
    # the drop: outro arpeggio on E minor, then the final chord
    t0 = T_END + 8 * S
    for q, d in enumerate([0, 3, 7, 12, 15, 19, 24, 27]):
        ev(t0 + q * S, "note", m=52 + d, voice=q % 2, v=0.16)
    ev(T_END, "crash", v=0.10); ev(t0, "crash", v=0.08)
    ev(T_END + 16 * S, "stab", m=4, pcs=(4, 7, 11), v=0.15); ev(T_END + 16 * S, "kick", v=0.26)
    ev(T_END + 16 * S, "roar", d=2.0, v=0.05)
    EV.sort(key=lambda e: e[0])
build()
BEATS = sorted(t for t, k, _ in EV if k == "kick")

# ================= palette: night stadium =================
BG = (5, 6, 10); SKY2 = (12, 16, 30); GRASS = (14, 40, 24); GRASS2 = (18, 50, 30); LINE = (170, 190, 175)
WHITE = (250, 250, 250); NET = (70, 78, 92); INK = (236, 240, 248); INK2 = (120, 130, 150); PANEL = (10, 12, 20)
VC = [(90, 210, 255), (255, 190, 70)]                    # voice colours: first kicker / second kicker
RED = (255, 60, 70); GREEN = (90, 230, 120); GOLD = (255, 214, 90)

# goal geometry (art layer 180x320)
GL, GR_, GT, GB = 36, 144, 74, 128                        # posts x, crossbar y, goal line y
SPOT = (90, 196)

# real placement of every kick (wc_kick_placement.csv, sources per kick; "?" = not on record)
PL = {(int(r["so_all"]), int(r["kick"])): r for r in csv.DictReader(open(os.path.join(HERE, "wc_kick_placement.csv")))}
for k in K:
    p = PL[(k["so_all"], k["kick"])]; k["pl"] = p
    assert p["taker"][:4].lower() == k["taker"][:4].lower(), (p["taker"], k["taker"])
SIDE_X = {"L": 52, "C": 90, "R": 128, "?": 90}
HGT_Y = {"low": 121, "mid": 106, "high": 85, "?": 106}
def target(k):
    """where the ball ends up, from the real placement (taker's view: L = left of the screen)"""
    p = k["pl"]; x = SIDE_X[p["side"]]; y = HGT_Y[p["height"]]
    if p["miss"] == "over": return (x if p["side"] != "?" else 90, GT - 34)
    if p["miss"] == "wide": return ((GL - 14) if p["side"] == "L" else (GR_ + 14), y)
    if p["miss"] == "bar": return (x + 6, GT + 1)
    if p["save"] == "post_in": return (GL + 2, y)
    return (x, y)
def known(k): return k["pl"]["side"] != "?"
def dive_of(k):
    kp = k["pl"]["keeper"]
    return {"L": -1, "R": 1}.get(kp, 0), kp
def draw_stadium(c, T, dim=0.0):
    a = np.zeros((AH, AW, 3), np.float32); a[:] = BG
    yy = np.arange(AH)[:, None]
    glow = np.clip(1 - np.abs(yy - 60) / 90, 0, 1) * 0.6
    a += (np.array(SKY2) - np.array(BG))[None, None, :] * glow[..., None]
    gy = np.arange(GB - 6, 246)
    for y in gy:
        a[y, :] = GRASS2 if ((y - GB) // 9) % 2 == 0 else GRASS
    a[GB - 6:246] *= np.linspace(0.75, 1.0, len(gy))[:, None, None]
    if dim: a *= (1 - dim)
    c.art = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); c.a = ImageDraw.Draw(c.art)
    d = c.a
    d.line([0, GB, AW, GB], fill=LINE)
    d.line([18, GB + 30, 162, GB + 30], fill=tuple(int(v * 0.6) for v in LINE))     # 6-yard box (decor)
    d.line([18, GB, 18, GB + 30], fill=tuple(int(v * 0.6) for v in LINE)); d.line([162, GB, 162, GB + 30], fill=tuple(int(v * 0.6) for v in LINE))
    for x in range(GL + 4, GR_, 6): d.line([x, GT + 2, x, GB], fill=NET)          # net
    for y in range(GT + 4, GB, 6): d.line([GL + 2, y, GR_ - 2, y], fill=NET)
    d.rectangle([GL - 1, GT - 1, GL + 1, GB], fill=WHITE); d.rectangle([GR_ - 1, GT - 1, GR_ + 1, GB], fill=WHITE)
    d.rectangle([GL - 1, GT - 1, GR_ + 1, GT + 1], fill=WHITE)
    d.rectangle([SPOT[0] - 1, SPOT[1], SPOT[0] + 1, SPOT[1] + 1], fill=LINE)

def keeper(d0, x, y, col, dive=0.0, side=1, hold=False):
    """pixel keeper; dive 0..1 tilts him sideways"""
    class _D:
        def rectangle(self, xy, fill):
            x0, y0, x1, y1 = xy; d0.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=fill)
    d = _D()
    if dive < 0.3:
        d.rectangle([x - 3, y - 13, x + 3, y - 5], fill=col)              # shirt
        d.rectangle([x - 2, y - 17, x + 2, y - 14], fill=(230, 190, 150))   # head
        d.rectangle([x - 6, y - 13, x - 4, y - 8], fill=col); d.rectangle([x + 4, y - 13, x + 6, y - 8], fill=col)  # arms
        d.rectangle([x - 3, y - 4, x - 1, y], fill=(30, 30, 40)); d.rectangle([x + 1, y - 4, x + 3, y], fill=(30, 30, 40))
    else:
        cx = x + side * 10 * dive; cy = y - 9
        d.rectangle([cx - 7, cy - 3, cx + 7, cy + 2], fill=col)
        hx = cx + side * 9; d.rectangle([hx - 2, cy - 3, hx + 2, cy + 1], fill=(230, 190, 150))
        d.rectangle([hx + side * 2, cy - 6, hx + side * 7, cy - 4], fill=col)
        d.rectangle([cx - side * 11, cy - 1, cx - side * 7, cy + 2], fill=(30, 30, 40))
        if hold: d.rectangle([hx + side * 6, cy - 8, hx + side * 8, cy - 6], fill=WHITE)

def ghost(col): return tuple(int(v * 0.45 + b * 0.55) for v, b in zip(col, BG))
def taker(d, x, y, col, strike=0.0):
    """small pixel taker seen from behind; strike 0..1 swings the leg"""
    d.rectangle([x - 2, y - 11, x + 2, y - 5], fill=col)                  # shirt
    d.rectangle([x - 1, y - 14, x + 1, y - 12], fill=(60, 40, 30))           # hair (back of head)
    d.rectangle([x - 2, y - 4, x - 1, y], fill=(30, 30, 40))
    lx = x + 1 + int(round(3 * strike)); ly = y - int(round(3 * strike))
    d.rectangle([lx, ly - 4, lx + 1, ly], fill=(30, 30, 40))
def keeper_at(d, k, age, kc, fly):
    """keeper dives where he really went; '?' = not on record -> ghosted, stays on his line"""
    sd, kp = dive_of(k); o = k["outcome"]; p = k["pl"]; tx, ty = target(k)
    if kp == "?":
        keeper(d, 90, GB - 1, ghost(kc)); return
    if kp == "stay":
        keeper(d, 90, GB - 1 - (1 if age < 0.2 else 0), kc); return
    dv = min(1.0, age / 0.13)
    if o == "v" or (p["side"] != "?" and sd == (-1 if tx < 90 else 1 if tx > 90 else 0)):
        # went the right way: body travels toward the ball (reaches it on a save, falls just short on a goal)
        reach = 1.0 if o == "v" else 0.72
        bx = 90 + (tx - sd * 26 - 90) * reach; by = GB - 1 + (ty - (GB - 9)) * reach * 0.9
        x = lerp(90, bx, dv); y = lerp(GB - 1, by, dv)
        keeper(d, x, y, kc, dive=dv, side=sd, hold=False)
    else:
        keeper(d, lerp(90, 90 + sd * 12, dv), lerp(GB - 1, GB - 1 + (4 if p["height"] == "low" else -4), dv), kc, dive=dv, side=sd)

def draw_kick(c, T):
    d = c.a; i = kick_index(T); s = SO[so_index(T)]
    live = i >= 0 and K[i]["so"] == s["i"]
    breath = s["dec_t"] - G * S + S <= T < s["dec_t"]
    if not live or breath:
        nxt = s["kicks"][-1] if live else s["kicks"][0]
        kc = VC[1 - nxt["voice"]]
        bob = int(round(math.sin(T * 18) * 1))
        keeper(d, 90 + bob, GB - 1, kc)
        d.rectangle([SPOT[0] - 1, SPOT[1] - 3, SPOT[0] + 1, SPOT[1] - 1], fill=WHITE)
        taker(d, SPOT[0] - 5, SPOT[1] + 6, VC[nxt["voice"]])
        return
    k = K[i]; age = T - k["t"]; kc = VC[1 - k["voice"]]; o = k["outcome"]; p = k["pl"]
    nxt = K[i + 1] if i + 1 < N and K[i + 1]["so"] == s["i"] else None
    tx, ty = target(k)
    FL = 0.15; fly = min(1.0, age / FL)
    sx, sy = SPOT[0], SPOT[1] - 2
    if p["miss"] == "over":
        bx = lerp(sx, tx, fly); by = lerp(sy, ty, fly)
    else:
        bx = lerp(sx, tx, fly); by = lerp(sy, ty, fly)
    # after the flight: what really happened next
    a2 = max(0.0, age - FL)
    if fly >= 1:
        if o == "v" and p["save"] == "legs":                       # Pearce: off the legs, back upfield
            bx = tx + a2 * 20; by = ty + a2 * 420
        elif o == "v" and p["save"] == "body":                     # Serena: blocked by the body, drops in front
            bx = tx; by = ty + min(a2, 0.1) * 200
        elif o == "v":                                             # parried / tipped out, away from goal
            sd = -1 if tx < 90 else 1
            bx = tx + sd * a2 * 140; by = ty + a2 * 160
        elif p["miss"] == "bar":                                   # Trezeguet: bar, down, out
            bx = tx; by = ty + min(a2, 0.12) * 330 - max(0, a2 - 0.12) * 80
        elif p["miss"] == "over":
            by = ty - a2 * 120
        elif p["miss"] == "wide":
            bx = tx - a2 * 60; by = ty - a2 * 10
        elif p["save"] == "post_in":                               # Romario: in off the post
            bx = tx + min(a2, 0.06) * 160; by = ty + min(a2, 0.06) * 60
    keeper_at(d, k, age, kc, fly)
    # the taker: strikes, then walks off; the next one steps up near the end of the beat
    if age < 0.36:
        taker(d, SPOT[0] - 4 + int(min(age, 0.05) * 60), SPOT[1] + 5, VC[k["voice"]], strike=min(1.0, age / 0.05))
    elif nxt is not None:
        taker(d, SPOT[0] - 5, SPOT[1] + 6, VC[nxt["voice"]])
    if -4 < by < AH: d.rectangle([bx - 1, by - 1, bx + 1, by + 1], fill=WHITE if known(k) or fly < 1 else (200, 200, 200))
    if fly >= 1:
        if o == "s" and age < 0.42:                                # net ripple at the real spot
            rr = 2 + a2 * 40
            d.ellipse([tx - rr, ty - rr * 0.7, tx + rr, ty + rr * 0.7], outline=VC[k["voice"]])
        elif (p["miss"] == "bar" or p["save"] == "post_in") and age < 0.42:
            for q in range(6):
                ang = q * 1.047 + 0.3; sp = 3 + a2 * 30
                d.point((tx + math.cos(ang) * sp, ty + math.sin(ang) * sp), fill=GOLD)
        if o != "s" and age < 0.45 and k["decisive"]:
            rr = 4 + a2 * 70; d.ellipse([90 - rr, 100 - rr * 0.6, 90 + rr, 100 + rr * 0.6], outline=RED)

def unknown_note(c, T):
    """honesty line: when the side or the keeper's dive of this kick is not on record"""
    i = kick_index(T)
    if i < 0 or not (0 <= T - K[i]["t"] < BEAT): return
    k = K[i]; s = SO[so_index(T)]
    if k["so"] != s["i"] or banner_so(T) is not None: return
    p = k["pl"]
    if p["side"] == "?": msg = "SIDE NOT ON RECORD"
    elif p["keeper"] == "?": msg = "KEEPER'S DIVE NOT ON RECORD"
    else: return
    text(c.t, 180, 262, msg, fill=INK2, align="c")

def draw_card(c, T):
    """TV shoot-out card: two rows of kicks, first kicker on top"""
    d = c.a; W = c.t; s = SO[so_index(T)]; i = kick_index(T)
    y0 = 210
    d.rectangle([14, y0 - 6, 166, y0 + 30], fill=PANEL)
    d.line([14, y0 - 6, 166, y0 - 6], fill=INK2)
    for row, tm in enumerate((s["first"], s["second"])):
        y = y0 + 4 + row * 14
        text(W, 36, (y - 6) * 2 - 2, tm, fill=VC[row])
        ks = [k for k in s["kicks"] if k["team"] == tm]
        for q, k in enumerate(ks):
            x = 74 + q * 13
            done = i >= 0 and K.index(k) <= i
            if not done:
                d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=(60, 66, 80))
            elif k["outcome"] == "s":
                d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=VC[row])
            else:
                d.line([x - 3, y - 3, x + 3, y + 3], fill=RED); d.line([x - 3, y + 3, x + 3, y - 3], fill=RED)
                d.line([x - 2, y - 3, x + 3, y + 2], fill=RED); d.line([x - 3, y + 2, x + 2, y - 3], fill=RED)
    # sudden death marker after 5 kicks each
    if s["n"] > 10:
        d.line([74 + 4 * 13 + 6, y0 - 2, 74 + 4 * 13 + 6, y0 + 26], fill=INK2)

WALL_X, WALL_Y, CELL, ROWH = 42, 244, 8, 5
def draw_wall(c, T):
    """one row per shoot-out, kicks in order (no dates: the HUD carries the year)"""
    d = c.a; W = c.t; i = kick_index(T)
    d.rectangle([WALL_X - 4, WALL_Y - 3, WALL_X + 12 * CELL + 1, WALL_Y + NSO * ROWH + 1], fill=PANEL)
    for q, k in enumerate(K):
        x = WALL_X + (k["kick"] - 1) * CELL; y = WALL_Y + (k["so"] - 1) * ROWH
        if q <= i:
            col = GREEN if k["outcome"] == "s" else RED
            if q == i and T - k["t"] < 0.2: col = WHITE
        else:
            col = (22, 26, 36)
        d.rectangle([x, y, x + 5, y + 2], fill=col)
    n = i + 1; nm = sum(1 for q in range(n) if K[q]["outcome"] != "s")
    text(W, 36, 574, f"KICKS {n}", fill=INK)
    text(W, 180, 574, f"IN {n - nm}", fill=GREEN, align="c")
    text(W, 324, 574, f"MISSED {nm}", fill=RED if nm else INK2, align="r")
    text(W, 180, 597, "SEMI-FINALS & FINALS ON PENALTIES", fill=INK2, align="c")
    text(W, 180, 615, "MEN'S WORLD CUP · SINCE 1982", fill=INK2, align="c")

def hud(c, T):
    W = c.t; s = SO[so_index(T)]; i = kick_index(T)
    W.rectangle([16, 12, 344, 112], fill=PANEL); W.rectangle([16, 12, 344, 13], fill=INK2); W.rectangle([16, 111, 344, 112], fill=INK2)
    text(W, 28, 16, f"{s['year']} · {s['round']}", fill=GOLD)
    text(W, 334, 16, f"#{s['i']} OF {NSO}", fill=INK2, align="r")
    live = i >= 0 and K[i]["so"] == s["i"]
    sf = K[i]["sf"] if live else 0; ss_ = K[i]["ss"] if live else 0
    fresh = live and T - K[i]["t"] < 0.1
    text(W, 28, 38, s["first"], size=40, fill=VC[0])
    text(W, 332, 38, s["second"], size=40, fill=VC[1], align="r")
    sc = f"{sf} - {ss_}"
    text(W, 180, 38, sc, size=40, fill=INK, align="c")
    text(W, 28, 84, NAME[s["first"]], fill=INK2)
    text(W, 332, 84, NAME[s["second"]], fill=INK2, align="r")

def taker_line(c, T):
    W = c.t; s = SO[so_index(T)]; i = kick_index(T)
    if banner_so(T) is not None: return
    last = s["kicks"][-1]
    if s["i"] > 1 and T < s["kicks"][0]["t"]:               # next up
        text(W, 180, 286, f"{s['year']} {s['round']}", size=40, fill=GOLD, align="c")
        text(W, 180, 330, f"{NAME[s['first']]} v {NAME[s['second']]}", fill=INK, align="c")
        return
    if T >= last["t"] - G * S and T < last["t"]:            # held breath
        tag = "TO WIN IT" if last["outcome"] == "s" else "MUST SCORE"
        text(W, 180, 290, tag, size=40, fill=GOLD, align="c")
        text(W, 180, 330, f"{last['taker'].upper()} · {NAME[last['team']]}", fill=VC[last["voice"]], align="c")
        return
    if i >= 0 and K[i]["so"] == s["i"] and not K[i]["decisive"]:
        k = K[i]; o = k["outcome"]
        lab = {"s": "SCORED", "v": "SAVED", "p": "WOODWORK", "m": "MISSED"}[o]
        text(W, 180, 336, f"{k['taker'].upper()}  {lab}", fill=VC[k["voice"]] if o == "s" else RED, align="c")

def ordinal(n): return {1: "1ST", 2: "2ND", 3: "3RD"}.get(n, f"{n}TH")
BANNERS = {}
SO_BY = {(s["year"], s["a"], s["b"]): s["i"] for s in SO}
BANNERS[SO_BY[("1982", "FRG", "FRA")]] = ("THE FIRST ONE", "W. GERMANY BEAT FRANCE", GOLD)
BANNERS[SO_BY[("1990", "ARG", "ITA")]] = ("HOSTS ITALY OUT", "2 SAVED · ARGENTINA THROUGH", RED)
BANNERS[SO_BY[("1990", "FRG", "ENG")]] = ("WADDLE MISSES", "ENGLAND OUT", RED)
BANNERS[SO_BY[("1994", "BRA", "ITA")]] = ("BAGGIO OVER THE BAR", "BRAZIL WIN THE CUP", GOLD)
BANNERS[SO_BY[("1998", "BRA", "NED")]] = ("NETHERLANDS OUT", "2 SAVED · BRAZIL THROUGH", RED)
BANNERS[SO_BY[("2006", "ITA", "FRA")]] = ("ITALY: 5 OF 5", "ITALY WIN THE CUP", GOLD)
BANNERS[SO_BY[("2014", "ARG", "NED")]] = ("DUTCH OUT AGAIN", "2ND SEMI LOST ON PENS", RED)
BANNERS[SO_BY[("2022", "ARG", "FRA")]] = ("ARGENTINA CHAMPIONS", "3 OF 3 IN SEMIS & FINALS", GOLD)
BANNER_D = {s["i"]: (1.30 if s["round"] != "FINAL" else 2.70) for s in SO}
def banner_so(T):
    """the shoot-out whose banner is on screen (it may linger into the first kicks of the next one)"""
    for s in SO[max(0, so_index(T) - 1): so_index(T) + 1][::-1]:
        if s["i"] in BANNERS and 0.15 < T - s["dec_t"] < BANNER_D[s["i"]]: return s
    return None
def banner(c, T):
    s = banner_so(T)
    if s is None: return
    a = T - s["dec_t"]
    tt, sub, col = BANNERS[s["i"]]; W = c.t; yb = 276
    w = max(16 * len(tt), 8 * len(sub)) + 28
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 62], fill=PANEL)
    W.rectangle([180 - w / 2, yb, 180 + w / 2, yb + 2], fill=col); W.rectangle([180 - w / 2, yb + 60, 180 + w / 2, yb + 62], fill=col)
    text(W, 180, yb + 4, tt, size=40, fill=col if col == RED else INK, align="c")
    if a > 0.35: text(W, 180, yb + 40, sub, fill=col if col != RED else INK2, align="c")

def result_line(c, T):
    """after the last kick: who goes through"""
    s = SO[so_index(T)]; a = T - s["dec_t"]
    if s["i"] in BANNERS or not (0.05 < a < 2.0): return
    W = c.t; last = s["kicks"][-1]
    col = GOLD if last["outcome"] == "s" else RED
    lab = f"{last['taker'].upper()} " + ("SCORES" if last["outcome"] == "s" else {"v": "SAVED", "p": "HITS THE WOODWORK", "m": "MISSES"}[last["outcome"]])
    text(W, 180, 300, lab, fill=col, align="c")
    text(W, 180, 322, f"{NAME[s['a']]} THROUGH", fill=INK, align="c")

def frame_ctx(T, dim=0.0):
    c = Ctx(np.zeros((AH, AW, 3), np.uint8))
    draw_stadium(c, T, dim); draw_kick(c, T); draw_card(c, T); draw_wall(c, T)
    return c

def sc_intro(t):
    T = t; c = Ctx(np.zeros((AH, AW, 3), np.uint8)); draw_stadium(c, T)
    d = c.a; d.rectangle([SPOT[0] - 1, SPOT[1] - 3, SPOT[0] + 1, SPOT[1] - 1], fill=WHITE)
    keeper(d, 90 + int(round(math.sin(T * 18))), GB - 1, VC[1])
    draw_card(c, T); draw_wall(c, T); title(c, T)
    return c

def title(c, T):
    W = c.t
    W.rectangle([16, 12, 344, 112], fill=PANEL); W.rectangle([16, 12, 344, 13], fill=GOLD); W.rectangle([16, 111, 344, 112], fill=GOLD)
    text(W, 180, 18, "WORLD CUP SEMIS", size=40, fill=INK, align="c")
    text(W, 180, 54, "& FINALS ON PENS", size=40, fill=GOLD, align="c")
    if T > 0.3: text(W, 180, 90, f"ALL {NSO} SINCE 1982 · {N} KICKS", fill=INK2, align="c")

def rules(c, T):
    W = c.t
    if T > 0.3: text(W, 180, 276, "EVERY NOTE = ONE PENALTY", fill=INK, align="c")
    if T > 0.8: text(W, 180, 298, "WRONG NOTE = MISSED", fill=RED, align="c")
    if T > 1.2: text(W, 196, 384, "< 11 M · 12 YD", fill=INK2)

def sc_year(y):
    def f(t):
        T = START[y] + t; s = SO[so_index(T)]
        last = s["kicks"][-1]
        dim = 0.35 if last["t"] - G * S <= T < last["t"] else 0.0
        c = frame_ctx(T, dim)
        if T < INTRO + 1.4: title(c, T)
        else: hud(c, T)
        if s["i"] == 1 and T < s["kicks"][-1]["t"] - G * S: rules(c, T)
        else:
            if not os.environ.get("WC_CLEAN"): taker_line(c, T); banner(c, T); result_line(c, T); unknown_note(c, T)
        return c
    return f

OUT_REC = {tm: f"{w}-{l}" for tm, (w, l) in REC.items()}
assert OUT_REC["ARG"] == "3-0" and OUT_REC["BRA"] == "2-0" and OUT_REC["FRG"] == "2-0" and OUT_REC["FRA"] == "0-3"
def sc_outro(t):
    T = START["outro"] + t
    c = frame_ctx(T, 0.25); W = c.t
    W.rectangle([16, 12, 344, 392], fill=PANEL); W.rectangle([16, 12, 344, 14], fill=GOLD)
    text(W, 180, 20, f"{NSO} SHOOTOUTS", size=40, fill=INK, align="c")
    text(W, 180, 58, "WORLD CUP SEMIS & FINALS · 1982-2022", fill=INK2, align="c")
    rows = [(f"{N}", "KICKS TAKEN", INK), (f"{NMISS}", f"MISSED · {round(100 * NMISS / N)}%", RED),
            (OUT_REC["ARG"], "ARGENTINA", GOLD), (OUT_REC["BRA"], "BRAZIL & W. GERMANY", VC[0]), (OUT_REC["FRA"], "FRANCE · LOST ALL 3", RED)]
    for j, (b, a, col) in enumerate(rows):
        if t > 0.3 + j * 0.45:
            y = 84 + j * 44
            text(W, 30, y, b, size=40, fill=col); text(W, 110, y + 12, a, fill=INK)
    if t > 3.0:
        text(W, 180, 310, "WHO CRACKED HARDEST?", size=40, fill=GOLD, align="c")
    if t > 3.6:
        text(W, 180, 352, "DATA: RSSSF · DFB · MATCH REPORTS", fill=INK2, align="c")
        text(W, 180, 370, "W-L = SHOOTOUTS WON-LOST", fill=INK2, align="c")
    return c

SCENEFN = {"intro": sc_intro, "outro": sc_outro}
for y in YEARS: SCENEFN[y] = sc_year(y)

def compose(c):
    art = np.array(c.art)
    big = np.repeat(np.repeat(art, 6, 0), 6, 1)
    tb = np.repeat(np.repeat(np.array(c.txt), 3, 0), 3, 1)
    al = tb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + tb[..., :3] * al).astype(np.uint8)

DECS = [(s["dec_t"], s["kicks"][-1]["outcome"] != "s") for s in SO]
def render_frame(idx, t):
    name = NAMES[idx]; T = START[name] + t
    random.seed(int(T * 1000))
    fr = compose(SCENEFN[name](t))
    z = 1.0; dx = dy = 0.0
    so = SO[so_index(T)]
    if so["dec_t"] - G * S <= T < so["dec_t"] and name not in ("intro", "outro"):
        z = 1.0 + 0.03 * FXK * ease((T - (so["dec_t"] - G * S)) / (G * S))     # slow push-in during the held breath
    hit = [(d, m) for d, m in DECS if 0 <= T - d < 0.6]
    if hit:
        d0, miss = hit[-1]; a = T - d0
        if miss:
            amp = 22 * FXK * math.exp(-a / 0.12); dx = amp * math.sin(a * 90); dy = amp * 0.6 * math.cos(a * 70); z = max(z, 1.02)
        else:
            z = max(z, 1.0 + 0.025 * FXK * math.exp(-a / 0.1))
    if z > 1.0005 or dx or dy: fr = warp(fr, z, dx, dy, z)
    if hit:
        d0, miss = hit[-1]; a = T - d0
        if a < 0.22:
            f = (0.35 if miss else 0.22) * FXK * (1 - a / 0.22)
            fr = (fr * (1 - f) + np.array(RED if miss else GOLD) * f).astype(np.uint8)
    if name == "outro":
        f = ease((t - (DUR[name] - 0.6)) / 0.6)
        if f > 0: fr = (fr * (1 - f) + np.array(BG) * f).astype(np.uint8)
    return fr

# ================= audio =================
SR = 44100
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def render_audio(path):
    from scipy.io import wavfile
    from scipy.signal import butter, lfilter
    def env(n, a, d):
        t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    def lowpass(x, fc, o=2):
        b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
    def highpass(x, fc, o=2):
        b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
    def bandpass(x, lo, hi):
        b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x)
    def noise(dur, fc, dec, seed, hp=None):
        n = int(dur * SR); s = lowpass(np.random.RandomState(seed % 2 ** 31).randn(n), fc)
        if hp: s = highpass(s, hp)
        return s * np.exp(-np.arange(n) / SR * dec)
    def kick(g=.26, f0=90, f1=48):
        n = int(.3 * SR); tt = np.arange(n) / SR
        return g * np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-tt * 18) + f1) / SR) * np.exp(-tt * 13)
    def marimba(f, dec=.30):                       # low voice: woody mallet
        n = int(.7 * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * f * 3.99 * tt) * np.exp(-tt * 30) + .12 * np.sin(2 * np.pi * f * 10.1 * tt) * np.exp(-tt * 60)
        return s * env(n, .002, dec)
    def bell(f, dec=.35):                          # high voice: soft bell / glock
        n = int(.9 * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 8) + .15 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 14)
        return lowpass(s * env(n, .003, dec), 5000)
    def brass(f):                                  # first-kicker voice: punchy brass stab (2 detuned saws)
        n = int(.45 * SR); tt = np.arange(n) / SR
        s = sum(2 * ((f * d * tt) % 1) - 1 for d in (.996, 1.004)) / 2 + .4 * np.sin(2 * np.pi * f / 2 * tt)
        fc = 600 + 2600 * np.exp(-tt * 14)
        out = np.zeros(n); y = 0.0                 # one-pole filter with a falling cutoff (the "blat")
        a = 1 - np.exp(-2 * np.pi * fc / SR)
        for j in range(n): y += a[j] * (s[j] - y); out[j] = y
        return out * env(n, .006, .16) * 1.3
    def sour(f):                                   # wrong note: detuned cluster a semitone either side, buzzy
        n = int(.6 * SR); tt = np.arange(n) / SR
        s = 0
        for r, g in ((2 ** (1 / 12) * 1.008, 1.0), (2 ** (-1 / 12) * 0.993, .9), (1.0 * 1.03, .5)):
            ph = np.cumsum(np.full(n, f * r)) / SR
            s = s + g * np.tanh(3 * np.sin(2 * np.pi * ph))
        return lowpass(s, 2200) * env(n, .004, .22) / 2.4
    def saw(f, dur, det=(.995, 1.0, 1.005)):
        n = int(dur * SR); tt = np.arange(n) / SR
        return sum(2 * ((f * d * tt) % 1) - 1 for d in det) / len(det)
    def sq(f, dur, duty=.25):
        n = int(dur * SR); tt = np.arange(n) / SR
        return np.where((f * tt) % 1 < duty, 1.0, -1.0)
    n = int((TOTAL + 2.5) * SR); L = np.zeros(n)
    def put(t, sig, g=1.0):
        i = int(round(t * SR)); j = min(n, i + len(sig))
        if 0 <= i < n: L[i:j] += g * sig[:j - i]
    for t, k, kw in EV:
        v = kw.get("v", .2)
        if k == "kick": put(t, kick(v))
        elif k == "clap": put(t, noise(.14, 6500, 28, int(t * 997), 900), v)
        elif k == "hat": put(t, noise(.035, 10000, 140, int(t * 1009), 6000), v)
        elif k == "bass":
            nn = int(S * 1.8 * SR); tt = np.arange(nn) / SR
            put(t, v * lowpass(saw(mtof(kw["m"]), S * 1.8), 700) * np.exp(-tt * 7))
        elif k == "note":
            f = mtof(kw["m"]); put(t, v * (brass(f) if kw["voice"] == 0 else 0.9 * bell(f)))
        elif k == "snare":
            nn = int(.16 * SR); tt = np.arange(nn) / SR
            put(t, v * (bandpass(np.random.RandomState(int(t * 1013) % 99991).randn(nn), 1200, 7000) * np.exp(-tt * 26)
                        + .6 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 35)))
        elif k == "ohat": put(t, noise(.16, 11000, 22, int(t * 1021), 7000), v)
        elif k == "horn":
            dd = kw["d"]; nn = int(dd * SR); tt = np.arange(nn) / SR; s = 0
            for mm in (kw["m"], kw["m"] + 7, kw["m"] - 12):
                s = s + lowpass(saw(mtof(mm), dd, (.99, 1.0, 1.01)), 2400)
            put(t, v * s / 2 * np.minimum(1, tt / .02) * np.clip((dd - tt) / .05, 0, 1))
        elif k == "sour": put(t, v * sour(mtof(kw["m"])))
        elif k == "thud":
            nn = int(.18 * SR); tt = np.arange(nn) / SR
            put(t + .03, v * (np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 30) + .5 * lowpass(np.random.RandomState(5).randn(nn), 400) * np.exp(-tt * 25)))
        elif k == "clang":
            nn = int(.5 * SR); tt = np.arange(nn) / SR
            put(t + .03, v * .8 * sum(g * np.sin(2 * np.pi * 1630 * r * tt) for r, g in ((1, 1), (2.76, .6), (5.4, .3))) * np.exp(-tt * 9))
        elif k == "whoosh": put(t + .02, bandpass(noise(.25, 8000, 9, int(t * 31)), 900, 4000), v * .7)
        elif k == "stab":
            nn = int(.9 * SR); tt = np.arange(nn) / SR; s = 0
            for pc in kw["pcs"]:
                for o in (48, 60, 72):
                    m = o + (pc - o) % 12
                    s = s + lowpass(saw(mtof(m), .9), 2600)
            put(t, v * s / 4 * env(nn, .004, .35))
        elif k == "boom":
            nn = int(.9 * SR); tt = np.arange(nn) / SR
            s = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-tt * 3) + 30) / SR) * np.exp(-tt * 4)
            cl = sum(np.tanh(2.5 * np.sin(2 * np.pi * mtof(m) * tt)) for m in (38, 39, 44)) / 3 * np.exp(-tt * 3.5)
            put(t, v * (s + .5 * lowpass(cl, 1200)))
        elif k == "roar":
            nn = int(kw["d"] * SR); tt = np.arange(nn) / SR
            e = np.minimum(1, tt / .08) * np.clip((kw["d"] - tt) / (kw["d"] * .7), 0, 1)
            put(t, v * bandpass(np.random.RandomState(int(t * 77)).randn(nn), 400, 2600) * e * 2.2)
        elif k == "groan":
            nn = int(1.0 * SR); tt = np.arange(nn) / SR
            e = np.minimum(1, tt / .15) * np.exp(-tt * 2.5)
            put(t + .05, v * bandpass(np.random.RandomState(int(t * 91)).randn(nn), 150, 700) * e * 2.5)
        elif k == "refrain":
            dd = kw["d"]; nn = int(dd * SR); tt = np.arange(nn) / SR
            s = lowpass(sq(mtof(kw["m"]), dd, .5), 1500) * np.minimum(1, tt / .01) * np.clip((dd - tt) / .04, 0, 1)
            put(t, v * s)
        elif k == "pad":
            nn = int((kw["d"] + .3) * SR); tt = np.arange(nn) / SR
            e = np.minimum(1, tt / .25) * np.clip((kw["d"] + .3 - tt) / .3, 0, 1); s = 0
            for pc in kw["pcs"]:
                m = 57 + (pc - 57) % 12; s = s + lowpass(saw(mtof(m), kw["d"] + .3), 1100)
            put(t, v * s * e)
        elif k == "crash": put(t, noise(1.6, 12000, 1.7, 1234, 3000), v)
        elif k == "riser":
            nn = int(kw["d"] * SR); tt = np.arange(nn) / SR
            put(t, highpass(np.random.RandomState(3).randn(nn), 1500) * (tt / kw["d"]) ** 2 * v)
    out = L.copy()
    for dly, g in [(.071, .5), (.113, .42), (.173, .33), (.241, .25), (.331, .18)]:
        k_ = int(dly * SR); out[k_:] += g * .55 * L[:-k_]
    L = .86 * L + .14 * lowpass(out, 4200)
    tt = np.arange(n) / SR; L *= np.clip((TOTAL + 1.6 - tt) / 1.4, 0, 1)
    L = L / (np.percentile(np.abs(L), 99.95) + 1e-9)          # loud and punchy: soft limiter
    L = np.tanh(1.1 * L) / np.tanh(1.1 * np.max(np.abs(L))) * 0.89
    st = np.stack([L, np.roll(L, int(.009 * SR)) * .97], 1)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))
    print(path, round(n / SR, 2), "s")

def render_scene(args):
    idx, out = args; name = NAMES[idx]; dur = DUR[name]
    tmp, fin = f"{out}/{idx:02d}_{name}.tmp.mp4", f"{out}/{idx:02d}_{name}.mp4"
    f0 = int(round(START[name] * FPS)); nf = int(round((START[name] + dur) * FPS)) - f0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(nf): p.stdin.write(render_frame(idx, max(0.0, (f0 + f) / FPS - START[name])).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, fin); return fin

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "audio":
        render_audio(out); sys.exit()
    os.makedirs(out, exist_ok=True)
    if mode == "preview":
        for x in sys.argv[3:]:
            name, tt = x.split(":")
            Image.fromarray(render_frame(NAMES.index(name), float(tt))).resize((540, 960), Image.LANCZOS).save(f"{out}/{name}_{tt}.png")
    elif mode == "at":
        for x in sys.argv[3:]:
            T = float(x); idx = max(i for i, n_ in enumerate(NAMES) if START[n_] <= T)
            Image.fromarray(render_frame(idx, T - START[NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/t{T:05.2f}.png")
    elif mode == "info":
        from collections import Counter
        print("TOTAL", round(TOTAL, 2), "intro", round(INTRO, 2), "data end", round(T_END, 2), {n_: round(d, 2) for n_, d in SC})
        print("kicks", N, "missed", NMISS, Counter(k for _, k, _ in EV))
        for s in SO: print(s["i"], s["year"], s["first"], "v", s["second"], "start", round(s["start"] * S, 2), "dec", round(s["dec_t"], 2), BANNERS.get(s["i"], ("",))[0])
    elif mode == "final":
        names = sorted(f for f in os.listdir(out) if f[0].isdigit() and f.endswith(".mp4") and "tmp" not in f)
        open(f"{out}/list.txt", "w").write("".join(f"file '{n_}'\n" for n_ in names))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-i", f"{out}/music.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{out}/{sys.argv[3]}"], check=True)
    else:
        from multiprocessing import Pool
        only = sys.argv[3:]
        idxs = [i for i, n_ in enumerate(NAMES) if not only or n_ in only]
        with Pool(min(6, os.cpu_count() or 3)) as pool: print(pool.map(render_scene, [(i, out) for i in idxs]))
