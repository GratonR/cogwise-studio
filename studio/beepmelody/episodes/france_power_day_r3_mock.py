"""BEEPMELODY — france-power-day, retravail r3 (Guillaume, 2 déc. : « oublie le kawaii mais marrant en vrai » → « 3 scènes
toutes neuves »). Three moving, funny, NON-kawaii scenes (no faces, no eyes, no cute critters) on the SAME data / score /
HUD / day curve / banners:
  pedal  — « the dynamo cyclist »: one rider pedals a dynamo bike that powers the country; crank speed = the load.
           03:45 AM: lazy, head down. 6:45 PM: legs are a blur, sweat flies, the bulb is blinding, the cap flies off.
  meter  — « the old meter »: a giant electromechanical meter; the disc spins with the load, the odometer rolls the GWh
           used since midnight (sum of the CSV quarter hours), the box rattles harder and harder; at the peak a screw pops.
  birds  — « birds on the wire »: pigeons (silhouettes) sleep on the power line at night; every beep is a pulse along the
           wire; the more power flows, the more birds get zapped off (8 birds at the 51.7 GW low, 1 left at the 72.0 GW peak); at the peak only one
           stubborn bird is left, feathers standing straight up. They come back as demand drops at night.
    python3 france_power_day_r3_mock.py <variant> <out_dir> <T> [<T> ...]   -> PNG frames 540x960
    python3 france_power_day_r3_mock.py <variant> <out_dir> anim <t0> <t1> [fps] -> PNG sequence
"""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import france_power_day as B
from france_power_day import VAL, VMIN, VMAX, NOTES, note_at, hour_f, mixc, sky_at, AW, AH, T_PEAK, INK, VOLT, WHITE

GROUND = 206
def frac(v): return (v - VMIN) / (VMAX - VMIN)
def state(T):
    k, i, age = note_at(T)
    if k < 0: i, age = 0, 9.0
    return k, i, age, VAL[i], hour_f(i)
def daylight(h):                                  # Paris 26/11: sunrise ~8:20, sunset ~17:00
    if 8.3 <= h <= 17.0: return min(1, (h - 7.6) / 1.2, (17.7 - h) / 1.2)
    if 7.6 < h < 8.3: return (h - 7.6) / 1.2
    if 17.0 < h < 17.7: return (17.7 - h) / 1.2
    return 0.0
def sky(d, h, y1=GROUND):
    top, hor = sky_at(h)
    for y in range(0, y1): d.line([0, y, AW, y], fill=mixc(top, hor, (y / y1) ** 1.6))
    if daylight(h) < .3:
        rng = random.Random(5)
        for s in range(30): d.point((rng.randrange(AW), rng.randrange(24, 120)), fill=(220, 222, 244))
def ground(d, h, col_n=(52, 56, 78), col_d=(120, 150, 110)):
    d.rectangle([0, GROUND, AW, AH], fill=mixc(col_n, col_d, daylight(h)))
    d.line([0, GROUND, AW, GROUND], fill=mixc((40, 42, 60), (90, 116, 84), daylight(h)))

# speed integral: phase(T) = ∫ (a + b·frac(load)) dt, so rotations stay smooth and deterministic for any T
DT = 0.005; TT = np.arange(0, B.TOTAL + 1, DT)
FR_T = np.array([frac(state(t)[3]) for t in TT])
def phase_tab(a, b): return np.concatenate([[0], np.cumsum((a + b * FR_T) * DT)])[:-1]
def at(tab, T): return float(np.interp(T, TT, tab))

# ---------------- A. the dynamo cyclist ----------------
CRANK = phase_tab(1.2, 22.0)                      # rad: ~0.2 rev/s at the low, ~3.7 rev/s at the peak
CHAIN_OFF = (1e9, 1e9)                            # (chain gag dropped: the bulb must stay at its brightest on the peak)
CAP_OFF = T_PEAK                                   # gag: the cap flies off on the highest note
def wheel(d, cx, cy, r, ph, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col); d.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], outline=col)
    for s in range(4):
        a = ph + s * math.pi / 4
        d.line([cx - math.cos(a) * (r - 1), cy - math.sin(a) * (r - 1), cx + math.cos(a) * (r - 1), cy + math.sin(a) * (r - 1)], fill=mixc(col, WHITE, .4))
def leg(d, hip, foot, col, knee_fwd=True):
    (hx, hy), (fx, fy) = hip, foot; L = 15.0
    dx, dy = fx - hx, fy - hy; dist = max(1e-3, math.hypot(dx, dy)); dist2 = min(dist, 2 * L - .1)
    mx, my = hx + dx / 2, hy + dy / 2; off = math.sqrt(max(0, L * L - (dist2 / 2) ** 2))
    nx, ny = -dy / dist, dx / dist
    if not knee_fwd: nx, ny = -nx, -ny
    kx, ky = mx + nx * off, my + ny * off
    if kx < mx: kx, ky = mx - nx * off, my - ny * off
    d.line([hx, hy, kx, ky], fill=col, width=3); d.line([kx, ky, fx, fy], fill=col, width=3)
    d.line([fx - 2, fy + 1, fx + 3, fy + 1], fill=col, width=2)
def scene_pedal(img, T):
    k, i, age, v, h = state(T); f = frac(v); d = ImageDraw.Draw(img)
    sky(d, h); ground(d, h)
    th = at(CRANK, T)
    chain_off = CHAIN_OFF[0] <= T < CHAIN_OFF[1]
    rx, fxw, wy, cr = 40, 92, 186, 15             # rear / front wheel, crank
    ccx, ccy = 62, 186
    frame_c = (196, 52, 52); rider = (34, 36, 54); dark = mixc(rider, (70, 74, 100), daylight(h) * .3)
    # bulb (the whole country), fed by the dynamo cable
    bx, by = 146, 92
    glow = .15 + .85 * f
    if k >= 0 and age < .12: glow = min(1.2, glow + .25)
    if chain_off: glow = .15 + .2 * (1 - min(1, (T - CHAIN_OFF[0]) / .4))
    rr = 14 + 36 * glow
    a = np.array(img).astype(np.float32); YY, XX = np.mgrid[0:AH, 0:AW]
    g = np.exp(-((XX - bx) ** 2 + (YY - by) ** 2) / (2 * (rr * .55) ** 2)) * min(1, glow)
    a = a * (1 - g[..., None] * .85) + np.array((255, 236, 150)) * g[..., None] * .85
    img.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8))); d = ImageDraw.Draw(img)
    bulb = mixc((120, 116, 96), (255, 250, 210), min(1, glow))
    d.ellipse([bx - 12, by - 14, bx + 12, by + 10], fill=bulb, outline=INK)
    d.rectangle([bx - 6, by + 10, bx + 6, by + 18], fill=(170, 170, 180), outline=INK)
    for yy in (by + 12, by + 15): d.line([bx - 6, yy, bx + 6, yy], fill=INK)
    d.line([bx - 4, by + 2, bx - 2, by - 4, bx, by + 2, bx + 2, by - 4, bx + 4, by + 2], fill=mixc((80, 70, 60), (255, 160, 40), glow))
    # cable from the rear-wheel dynamo up to the bulb, a spark runs on every beep
    cab = [(rx + 6, wy - 12)] + [(rx + 6 + (bx - rx - 6) * s / 16, wy - 12 + (by + 18 - wy + 12) * s / 16 + 10 * math.sin(math.pi * s / 16)) for s in range(1, 17)]
    d.line(cab, fill=INK)
    if k >= 0 and age < .35 and not chain_off:
        p = cab[min(16, int(age / .35 * 16))]; d.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=VOLT)
    d.rectangle([rx + 3, wy - 15, rx + 9, wy - 9], fill=(150, 150, 160), outline=INK)       # dynamo
    # stand under the rear wheel (it's a home trainer: the bike doesn't go anywhere)
    d.line([rx - 10, GROUND, rx, wy], fill=INK, width=2); d.line([rx + 10, GROUND, rx, wy], fill=INK, width=2)
    wph = th * 2.6 if not chain_off else th * 2.6 + (T - CHAIN_OFF[0]) * 40   # free-spinning wheel when the chain is off
    wheel(d, rx, wy, 13, wph, INK); wheel(d, fxw, wy, 13, th * .4, INK)
    # frame
    seat = (54, 152); bars = (86, 150)
    d.line([rx, wy, ccx, ccy], fill=frame_c, width=2); d.line([rx, wy, seat[0], seat[1] + 4], fill=frame_c, width=2)
    d.line([seat[0], seat[1] + 4, ccx, ccy], fill=frame_c, width=2); d.line([seat[0] + 2, seat[1] + 4, bars[0] - 4, bars[1] + 6], fill=frame_c, width=2)
    d.line([ccx, ccy, bars[0] - 4, bars[1] + 6], fill=frame_c, width=2); d.line([bars[0] - 4, bars[1] + 6, fxw, wy], fill=frame_c, width=2)
    d.line([bars[0] - 4, bars[1] + 6, bars[0], bars[1]], fill=INK, width=2); d.line([bars[0] - 2, bars[1], bars[0] + 5, bars[1]], fill=INK, width=2)
    d.rectangle([seat[0] - 5, seat[1], seat[0] + 4, seat[1] + 2], fill=INK)
    # chain (or the chain flying off)
    if not chain_off:
        d.line([rx, wy - 4, ccx, ccy - 5], fill=(90, 90, 100)); d.line([rx, wy + 4, ccx, ccy + 5], fill=(90, 90, 100))
    else:
        q = (T - CHAIN_OFF[0]) / (CHAIN_OFF[1] - CHAIN_OFF[0])
        pts = [(ccx - 10 + s * 3 + q * 30, ccy + 6 - math.sin(s * .9 + q * 9) * 4 + q * 18 - (1 - q) * 20 * math.sin(q * math.pi)) for s in range(9)]
        d.line(pts, fill=(90, 90, 100), width=1)
        if q < .3:
            for s in range(8):
                an = s * .8; r = 4 + q * 40
                d.point((ccx + math.cos(an) * r, ccy + math.sin(an) * r), fill=VOLT)
    # rider: silhouette, no face. Body leans forward more with the load; head drops when the load is low (night).
    lean = .25 + .45 * f
    hip = (seat[0] + 1, seat[1] - 1)
    sh = (hip[0] + 22 * math.sin(lean + .5), hip[1] - 22 * math.cos(lean + .5) * .9)
    d.line([hip, sh], fill=dark, width=5)
    hdrop = 3 * (1 - f) if h < 7 or h > 22 else 0
    hx, hy = sh[0] + 5, sh[1] - 6 + hdrop
    d.ellipse([hx - 5, hy - 5, hx + 5, hy + 5], fill=dark)
    if T < CAP_OFF: d.rectangle([hx - 6, hy - 6, hx + 4, hy - 3], fill=(230, 200, 40))   # cycling cap
    else:
        q = T - CAP_OFF; cx_ = hx - 6 - q * 40; cy_ = hy - 6 - 60 * q + 70 * q * q
        if cy_ > GROUND - 3: cy_ = GROUND - 3
        if cx_ > -12: d.rectangle([cx_, cy_, cx_ + 10, cy_ + 3], fill=(230, 200, 40))
        if q < .5:
            for s in range(3): d.line([hx - 3 + s * 3, hy - 7, hx - 4 + s * 3, hy - 10], fill=dark)   # hair standing up
    d.line([sh, (bars[0] + 1, bars[1] - 1)], fill=dark, width=3)
    # legs: when pedalling fast, ghost legs = motion blur
    ph = th if not chain_off else CRANK_AT_OFF + (T - CHAIN_OFF[0]) * 60
    nghost = 0 if f < .55 else (1 if f < .8 else 3)
    for gidx in range(nghost, -1, -1):
        p = ph - gidx * .55
        col = dark if gidx == 0 else mixc(dark, mixc(sky_at(h)[1], (200, 200, 220), .5), .45 + .15 * gidx)
        for side in (0, math.pi):
            fx, fy = ccx + math.cos(p + side) * 8, ccy + math.sin(p + side) * 8
            d.line([ccx, ccy, fx, fy], fill=(70, 70, 80) if gidx == 0 else col)
            leg(d, hip, (fx, fy), col)
    if f > .62:                                    # sweat flies off the back
        for s in range(2 + int(6 * (f - .62) / .38)):
            q = (T * 1.7 + s * .37) % 1
            sx_, sy_ = hx - 6 - q * 26 - s * 2, hy - 2 + q * q * 30 - s; d.rectangle([sx_, sy_, sx_ + 1, sy_ + 2], fill=(150, 200, 255))
    # GW gauge on the bulb post
    d.line([bx, by + 18, bx, GROUND], fill=INK, width=2)
    return img
CRANK_AT_OFF = at(CRANK, CHAIN_OFF[0])

# ---------------- B. the old meter ----------------
DISC = phase_tab(.6, 16.0)
def gwh_to(i): return sum(VAL[:i + 1]) * .25 / 1000     # energy since midnight, from the CSV quarter hours
SCREW_POP = T_PEAK
def scene_meter(img, T):
    k, i, age, v, h = state(T); f = frac(v); d = ImageDraw.Draw(img)
    sky(d, h); ground(d, h, (60, 54, 64), (176, 160, 140))
    # wall
    d.rectangle([0, 30, AW, GROUND], fill=mixc((70, 62, 76), (214, 196, 170), daylight(h) * .8 + .1))
    for y in range(36, GROUND, 10):
        for x in range((y // 10) % 2 * 10, AW, 20): d.rectangle([x, y, x + 18, y + 8], outline=mixc((60, 54, 66), (196, 176, 150), daylight(h) * .8 + .1))
    rng = random.Random(int(T * 30))
    sh = f ** 2.2 * 2.6 + (1.5 if (k >= 0 and age < .08) else 0)
    jx, jy = int(round(rng.uniform(-sh, sh))), int(round(rng.uniform(-sh, sh) * .6))
    x0, y0, x1, y1 = 26 + jx, 62 + jy, 154 + jx, 202 + jy
    d.rectangle([x0 + 3, y0 + 3, x1 + 3, y1 + 3], fill=(30, 26, 36))
    d.rounded_rectangle([x0, y0, x1, y1], 8, fill=(30, 34, 44), outline=INK)
    d.rounded_rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 30], 6, fill=(236, 232, 218), outline=(90, 96, 110))
    # odometer: GWh since midnight
    e = gwh_to(i) if k >= 0 else 0.0
    s = f"{e:07.1f}".replace(".", "")
    ox, oy = x0 + 18, y0 + 16
    roll = min(1, age / .18) if k >= 0 else 1
    prev = f"{(gwh_to(NOTES[k - 1][1]) if k > 0 else 0):07.1f}".replace(".", "")
    for n, ch in enumerate(s):
        cx = ox + n * 13
        d.rectangle([cx, oy, cx + 11, oy + 16], fill=(20, 20, 26) if n < 6 else (170, 40, 40))
        rolling = ch != prev[n] and roll < 1
        _digit(d, cx + 3, oy + 3, int(prev[n]) if rolling else int(ch), (240, 240, 240),
               int(roll * 16) if rolling else 0, int(ch), oy)
    # spinning disc, seen edge-on through a slot
    dx0, dx1, dy = x0 + 18, x1 - 18, y0 + 66
    d.rectangle([dx0 - 3, dy - 8, dx1 + 3, dy + 8], fill=(20, 20, 26))
    d.rectangle([dx0, dy - 3, dx1, dy + 3], fill=(196, 200, 210))
    ph = at(DISC, T); cx, rw = (dx0 + dx1) / 2, (dx1 - dx0) / 2
    for m in range(2):
        a = ph + m * math.pi
        if math.sin(a) > 0:
            mx = cx + math.cos(a) * rw; d.rectangle([mx - 2, dy - 3, mx + 2, dy + 3], fill=(200, 40, 40))
    if f > .6:                                     # motion streaks on the disc
        for s in range(int(6 * f)):
            q = (ph * 3 + s * 1.3) % (2 * math.pi); mx = cx + math.cos(q) * rw
            d.line([mx - 3, dy, mx + 3, dy], fill=(240, 240, 250))
    # analog needle: load
    nx, ny = (x0 + x1) / 2, y0 + 106
    d.pieslice([nx - 30, ny - 30, nx + 30, ny + 30], 200, 340, fill=(248, 246, 236), outline=(110, 110, 120))
    d.pieslice([nx - 30, ny - 30, nx + 30, ny + 30], 310, 340, fill=(236, 120, 110))
    ang = math.radians(200 + 140 * f + (6 * math.sin(T * 40) * f ** 3))
    d.line([nx, ny, nx + math.cos(ang) * 27, ny + math.sin(ang) * 27], fill=INK, width=2)
    d.ellipse([nx - 3, ny - 3, nx + 3, ny + 3], fill=INK)
    # screws: the top-right one pops out on the highest note and bounces away
    for n, (sx, sy) in enumerate([(x0 + 4, y0 + 4), (x1 - 6, y0 + 4), (x0 + 4, y1 - 6), (x1 - 6, y1 - 6)]):
        if n == 1 and T >= SCREW_POP:
            q = T - SCREW_POP
            if q < 2.5:
                px = sx + q * 34; py = sy - 40 * q + 90 * q * q
                if py > GROUND - 3: py = GROUND - 3 - abs(math.sin(q * 8)) * 8 * max(0, 1 - q / 2.5)
                d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(200, 200, 210), outline=INK)
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=(10, 10, 14))
            continue
        d.ellipse([sx - 1, sy - 1, sx + 3, sy + 3], fill=(200, 200, 210), outline=INK)
    # steam puffs when it works hard
    if f > .7:
        for s in range(int(5 * (f - .7) / .3) + 1):
            q = (T * .9 + s * .23) % 1
            r = 2 + q * 7; px = x1 - 4 + q * 10 + s * 3; py = y0 - q * 34
            d.ellipse([px - r, py - r, px + r, py + r], outline=mixc((230, 230, 236), sky_at(h)[1], q))
    # cables into the box
    d.line([x0 + 40, y1, x0 + 40, GROUND], fill=INK, width=3); d.line([x1 - 40, y1, x1 - 40, GROUND], fill=INK, width=3)
    return img
DIG = {0: "111101101101111", 1: "010110010010111", 2: "111001111100111", 3: "111001111001111", 4: "101101111001001",
       5: "111100111001111", 6: "111100111101111", 7: "111001010010010", 8: "111101111101111", 9: "111101111001111"}
def _digit(d, x, y, n, col, yo=0, nxt=None, clip_top=None):
    def put(nn, oy):
        for r in range(5):
            for c in range(3):
                if DIG[nn][r * 3 + c] == "1":
                    yy = y + oy + r * 2
                    if clip_top is not None and not (clip_top + 1 <= yy <= clip_top + 14): continue
                    d.rectangle([x + c * 2, yy, x + c * 2 + 1, yy + 1], fill=col)
    put(n, -yo)
    if yo and nxt is not None: put(nxt, 16 - yo)

# ---------------- C. birds on the wire ----------------
NB = 8                                            # birds on the wire at the quietest quarter hour
P0, P1 = 8, 172
def wire_y(x): return 120 + 26 * math.sin(math.pi * (x - P0) / (P1 - P0))
BIRDS = [P0 + 14 + j * 20 for j in range(NB)]
ORDER = list(range(NB)); random.Random(4).shuffle(ORDER)
ORDER.remove(4); ORDER.insert(0, 4); LAST = 4          # the stubborn one sits in the middle of the wire
def n_birds(v): return max(1, int(round(1 + (NB - 1) * (1 - frac(v)) ** 1.1)))
def bird(d, x, y, col, puff=0.0, flap=None, k=1.6):
    def L(pts, width=1, **kw): d.line([(x + a * k, y + b * k) for a, b in pts], width=max(1, int(round(width))), **kw)
    def E(a0, b0, a1, b1, **kw): d.ellipse([x + a0 * k, y + b0 * k, x + a1 * k, y + b1 * k], **kw)
    if flap is not None:                           # flying: two wing strokes
        w = 5 if math.sin(flap) > 0 else -2
        L([(-6, -w), (0, 0), (6, -w)], fill=col, width=2 * k); E(-1.5, -1.5, 1.5, 1.5, fill=col); return
    E(-4, -7, 4, 0, fill=col)                      # body
    E(1, -11, 6, -6, fill=col)                     # head (no eye)
    L([(6, -9), (8.5, -8)], fill=(230, 170, 60), width=k)          # beak
    L([(-4, -4), (-8, -1)], fill=col, width=2 * k)                 # tail
    L([(-1, 0), (-1, 2)], fill=(90, 80, 70), width=k); L([(2, 0), (2, 2)], fill=(90, 80, 70), width=k)
    if puff > 0:                                   # feathers standing straight up: spikes
        for s in range(8):
            a = math.pi * (1.0 + s / 7); r0, r1 = 4.5, 4.5 + 5 * puff
            L([(math.cos(a) * r0, -4 + math.sin(a) * r0), (math.cos(a) * r1, -4 + math.sin(a) * r1)], fill=col, width=k)

def scene_birds(img, T):
    k, i, age, v, h = state(T); f = frac(v); d = ImageDraw.Draw(img)
    sky(d, h); ground(d, h)
    pc = (40, 42, 60)
    for px in (P0, P1):
        d.line([px, 108, px - 7, GROUND], fill=pc, width=2); d.line([px, 108, px + 7, GROUND], fill=pc, width=2)
        d.line([px - 10, 114, px + 10, 114], fill=pc, width=2)
        for yy in range(120, GROUND, 12): d.line([px - 5, yy, px + 5, yy + 8], fill=pc)
    wc = mixc((30, 30, 44), (255, 180, 40), max(0, f - .3) / .7)
    pts = [(x, wire_y(x)) for x in range(P0, P1 + 1, 4)]
    d.line(pts, fill=wc, width=2 if f > .7 else 1)
    if f > .75:                                    # the wire hums: little zigzags
        for s in range(5):
            x = P0 + ((T * 70 + s * 33) % (P1 - P0)); y = wire_y(x)
            d.line([x - 2, y - 2, x, y + 2, x + 2, y - 2], fill=(255, 236, 140))
    # pulse on each beep, left to right
    if k >= 0 and age < .45:
        x = P0 + (P1 - P0) * age / .45; y = wire_y(x)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=VOLT); d.point((x, y), fill=WHITE)
    n = n_birds(v); n0 = n_birds(VAL[NOTES[k - 1][1]]) if k > 0 else n
    col = mixc((24, 24, 34), (60, 64, 80), daylight(h) * .5)
    pulse_x = P0 + (P1 - P0) * age / .45 if (k >= 0 and age < .45) else -99
    for r, b in enumerate(ORDER):
        x = BIRDS[b]; y = wire_y(x)
        on_now = r < n; on_before = r < n0
        if on_now:
            hop = 0
            if abs(x - pulse_x) < 10: hop = 4 + int(6 * f)          # zap: the bird jumps as the current passes under it
            puff = max(0, (f - .55) / .45) if b == LAST else 0
            if b == LAST and f > .9: hop += int(abs(math.sin(T * 25)) * 2)
            if not on_before and age < .4:                         # coming back: glides in
                q = age / .4; bird(d, x - (1 - q) * 60, y - (1 - q) * 50, col, flap=T * 30) if q < 1 else None
                if q >= 1: bird(d, x, y - hop, col, puff)
            else: bird(d, x, y - hop, col, puff)
        elif on_before and age < 1.2:                             # just got zapped off: tumbles up and away, feathers fly
            q = age / 1.2
            bird(d, x + q * 70 * (1 if b % 2 else -1), y - 8 - q * 90, col, flap=T * 40)
            if q < .35:
                for s in range(5):
                    a = s * 1.3 + b; r2 = 3 + q * 30
                    d.point((x + math.cos(a) * r2, y - 6 + math.sin(a) * r2), fill=(220, 220, 230))
    return img

SCENES = {"pedal": scene_pedal, "meter": scene_meter, "birds": scene_birds}
B.BY = 436                                         # banners below the scene, like the map version

def render_at(var, T):
    B.draw_scene = SCENES[var]
    idx = max(q for q, nm in enumerate(B.NAMES) if B.START[nm] <= T)
    return Image.fromarray(B.render_frame(idx, T - B.START[B.NAMES[idx]])).resize((540, 960), Image.LANCZOS)

if __name__ == "__main__":
    var, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    if sys.argv[3] == "anim":
        t0, t1 = float(sys.argv[4]), float(sys.argv[5]); fps = float(sys.argv[6]) if len(sys.argv) > 6 else 15
        for j in range(int((t1 - t0) * fps)): render_at(var, t0 + j / fps).save(f"{out}/f{j:04d}.png")
    else:
        for x in sys.argv[3:]: render_at(var, float(x)).save(f"{out}/{var}_t{float(x):05.2f}.png")
