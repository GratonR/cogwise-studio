"""BEEPMELODY — france-power-day, retravail r1 (Guillaume, 2 déc. : « autre visuel complet avec du mouvement à l'écran,
quitte à être kawaii »). Three moving, cute scene mock-ups on the SAME data / score / HUD / day curve:
  blob   — « France-chan »: France itself is a pixel character (same Natural Earth outline as the map version): sleeps at
           night, wakes up, bounces on every beep, glows warmer and puffs up with the load, sweats at the 6:45 PM peak.
  jar    — « 1 critter = 1 GW »: little electric critters hop into a big jar on every beep; how many sit inside = the load
           rounded to the GW (52 at 3:45 AM, 72 at 6:45 PM); they hop out when demand drops.
  street — « kawaii street »: five houses with faces; every beep switches an appliance on/off (kettle, TV, oven, lamp...),
           sparks run along the wire, faster when the load is high; windows = how much is on.
    python3 france_power_day_r1_mock.py <variant> <out_dir> <t0> <t1> [fps]   -> PNG frames 540x960
"""
import sys, os, math, json, random
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import france_power_day as B
from france_power_day import VAL, VMIN, VMAX, NOTES, note_at, hour_f, mixc, AW, AH, sky_at

G = json.load(open(os.path.join(HERE, "france_power_day", "map_geo.json")))
FR = np.array(G["fr"], np.uint8).astype(bool)
def frac(v): return (v - VMIN) / (VMAX - VMIN)
def daylight(h):
    if 8.3 <= h <= 17.0: return min(1, (h - 7.6) / 1.2, (17.7 - h) / 1.2)
    if 7.6 < h < 8.3: return (h - 7.6) / 1.2
    if 17.0 < h < 17.7: return (17.7 - h) / 1.2
    return 0.0
def state(T):
    k, i, age = note_at(T)
    if k < 0: i, age = 0, 9.0
    return k, i, age, VAL[i], hour_f(i)
def bounce(age): return math.exp(-age / 0.12) * math.cos(age * 30) if age < 0.6 else 0.0

PINK, PINK2 = (255, 150, 170), (255, 196, 206)
INK = (52, 40, 62)
def pastel_sky(a, h, y0=0, y1=AH):
    top, hor = sky_at(h); dl = daylight(h)
    top = mixc(top, (186, 214, 255), dl * .5); hor = mixc(hor, (255, 226, 236), dl * .6)
    for y in range(y0, y1): a[y, :] = mixc(top, hor, (y - y0) / max(1, y1 - y0))
def stars(d, T, h):
    if daylight(h) > .4: return
    rng = random.Random(7)
    for s in range(26):
        x, y = rng.randrange(AW), rng.randrange(60, 200); tw = .5 + .5 * math.sin(T * 3 + s)
        if tw > .4: d.point((x, y), fill=(255, 246, 200))
        if s % 6 == 0 and tw > .8: d.point((x - 1, y), fill=(255, 230, 160)); d.point((x + 1, y), fill=(255, 230, 160))

# ---------------- A. France-chan ----------------
ys, xs = np.nonzero(FR); FX0, FX1, FY0, FY1 = xs.min(), xs.max(), ys.min(), ys.max()
FR_IMG = Image.fromarray((FR[FY0:FY1 + 1, FX0:FX1 + 1] * 255).astype(np.uint8))
def scene_blob(img, T):
    k, i, age, v, h = state(T); f = frac(v); a = np.array(img)
    pastel_sky(a, h); im = Image.fromarray(a); d = ImageDraw.Draw(im); stars(d, T, h)
    awake = 6.0 <= h < 23.0
    b = bounce(age); sx = 1 + .05 * f + .04 * b; sy = 1 + .05 * f - .06 * b
    w0, h0 = FR_IMG.size; w, hh = int(w0 * sx * .66), int(h0 * sy * .66)
    m = np.array(FR_IMG.resize((w, hh), Image.NEAREST)) > 127
    cx, base = 90, 214; x0, y0 = cx - w // 2, base - hh
    body = mixc((120, 150, 230), (255, 214, 120), min(1, f * 1.1)); body = mixc(body, (255, 140, 110), max(0, (f - .8) * 4))
    a = np.array(im)
    # soft glow around her, grows with load
    YY, XX = np.mgrid[0:AH, 0:AW]
    gl = np.exp(-(((XX - cx) / (40 + 30 * f)) ** 2 + ((YY - (base - hh / 2)) / (50 + 30 * f)) ** 2)) * (.15 + .5 * f)
    a = (a * (1 - gl[..., None]) + np.array((255, 236, 170)) * gl[..., None]).astype(np.uint8)
    sub = a[y0:y0 + hh, x0:x0 + w]; sub[m] = body
    e = m & ~np.pad(m, 1)[2:, 1:-1] | m & ~np.pad(m, 1)[:-2, 1:-1] | m & ~np.pad(m, 1)[1:-1, 2:] | m & ~np.pad(m, 1)[1:-1, :-2]
    sub[e] = INK
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    fx, fy = cx, base - int(hh * .48)
    blink = (T * 1.3) % 3.1 < .12
    if not awake or blink:
        for ex in (fx - 13, fx + 7): d.line([ex, fy, ex + 6, fy], fill=INK)
        if not awake:
            zz = (T * .8) % 1.0
            d.text((fx + 22, fy - 20 - zz * 14), "z", fill=(240, 240, 255))
    else:
        for ex in (fx - 13, fx + 7):
            d.rectangle([ex, fy - 4, ex + 5, fy + 3], fill=INK); d.point((ex + 1, fy - 3), fill=(255, 255, 255)); d.point((ex + 2, fy - 3), fill=(255, 255, 255))
    d.rectangle([fx - 20, fy + 6, fx - 14, fy + 8], fill=PINK); d.rectangle([fx + 14, fy + 6, fx + 20, fy + 8], fill=PINK)
    if awake:
        mo = 2 + int(4 * max(0, b))
        d.ellipse([fx - 3, fy + 7, fx + 3, fy + 7 + mo], fill=(150, 50, 70))
    else:
        d.line([fx - 2, fy + 9, fx + 2, fy + 9], fill=INK)
    if f > .85:   # peak: sweat drops + sparkles
        for s in range(3):
            p = (T * 1.6 + s / 3) % 1
            d.ellipse([fx + 28 + s * 4, fy - 24 + p * 20, fx + 31 + s * 4, fy - 20 + p * 20], fill=(150, 210, 255))
    # sparkles pop out on each beep, more when the load is high
    if age < .5:
        rng = random.Random(k)
        for s in range(2 + int(6 * f)):
            ang = rng.random() * 6.28; r = 50 + age * 60
            px, py = cx + math.cos(ang) * r, base - hh / 2 + math.sin(ang) * r * .9
            d.point((px, py), fill=(255, 250, 200)); d.point((px + 1, py), fill=(255, 220, 120)); d.point((px, py + 1), fill=(255, 220, 120))
    # power cord tail with a plug on the ground
    d.line([cx + w // 2 - 6, base - 4, cx + w // 2 + 14, base + 8, 160, base + 8], fill=INK, width=1)
    d.rectangle([158, base + 4, 166, base + 12], fill=(230, 230, 236), outline=INK)
    d.rectangle([0, base + 13, AW, AH], fill=mixc((70, 80, 120), (170, 210, 150), daylight(h)))
    return im

# ---------------- B. jar of critters (1 critter = 1 GW) ----------------
JX0, JX1, JY1 = 28, 152, 212                 # jar inner box (bottom = JY1)
CW = 10; COLS = (JX1 - JX0) // CW            # 12 per row
def slot(n): r, c = divmod(n, COLS); c = c if r % 2 == 0 else COLS - 1 - c; return JX0 + c * CW + 1, JY1 - (r + 1) * CW + 1
def gwc(v): return int(round(v / 1000))
def critter(d, x, y, T, seed, col=(255, 214, 70), happy=True, blink_ok=True):
    bob = int(round(math.sin(T * 6 + seed) * .7))
    y += bob; o = (196, 132, 30)
    d.rectangle([x + 1, y, x + 6, y + 7], fill=col); d.rectangle([x, y + 1, x + 7, y + 6], fill=col)
    d.point([(x + 1, y), (x + 6, y), (x, y + 1), (x + 7, y + 1), (x, y + 6), (x + 7, y + 6), (x + 1, y + 7), (x + 6, y + 7)], fill=o)
    d.line([x + 3, y - 2, x + 4, y - 1], fill=o); d.point((x + 4, y - 3), fill=(255, 250, 210))   # tiny bolt antenna
    if blink_ok and (T * .9 + seed * .37) % 2.7 < .1:
        d.line([x + 2, y + 3, x + 3, y + 3], fill=INK); d.line([x + 5, y + 3, x + 6, y + 3], fill=INK)
    else:
        d.point([(x + 2, y + 3), (x + 2, y + 2), (x + 5, y + 3), (x + 5, y + 2)], fill=INK)
    d.point([(x + 1, y + 5), (x + 6, y + 5)], fill=PINK)
    if happy: d.point([(x + 3, y + 5), (x + 4, y + 5)], fill=(150, 50, 70))
def scene_jar(img, T):
    k, i, age, v, h = state(T); f = frac(v); a = np.array(img)
    pastel_sky(a, h); im = Image.fromarray(a); d = ImageDraw.Draw(im); stars(d, T, h)
    d.rectangle([0, 214, AW, AH], fill=mixc((86, 76, 120), (240, 214, 230), daylight(h)))
    n = gwc(v); n0 = gwc(VAL[NOTES[k - 1][1]]) if k > 0 else n
    # jar
    glass = (220, 236, 255)
    d.rectangle([JX0 - 3, 92, JX1 + 2, 215], outline=(255, 255, 255)); d.rectangle([JX0 - 4, 91, JX1 + 3, 216], outline=(150, 170, 210))
    d.rectangle([JX0 + 6, 84, JX1 - 7, 91], fill=(255, 170, 190), outline=INK)
    for g in (50, 60, 70):   # GW marks
        yy = JY1 - math.ceil(g / COLS) * CW + (CW - (g % COLS or COLS) * 0) - 0
        yy = JY1 - (g / COLS) * CW
        d.line([JX1 + 3, yy, JX1 + 8, yy], fill=(255, 255, 255))
    for s in range(min(n, n0)): x, y = slot(s); critter(d, x, y, T, s)
    p = min(1, age / .35)
    if n > n0:   # newcomers fly in from the top-right spout
        for s in range(n0, n):
            x, y = slot(s); sx, sy = 176, 60; q = min(1, max(0, p * 1.2 - (s - n0) * .05))
            critter(d, int(sx + (x - sx) * q), int(sy + (y - sy) * q - math.sin(q * math.pi) * 30), T, s)
    elif n < n0:  # leavers hop out
        for s in range(n, n0):
            x, y = slot(s); q = p
            if q < 1: critter(d, int(x + (s % 2 * 2 - 1) * q * 60), int(y - math.sin(q * math.pi) * 40 - q * 30), T, s, happy=False)
    # power line feeding the jar from the right
    d.line([AW, 60, 176, 64], fill=INK)
    if age < .3: d.text((JX0 + 4, 70), f"x{n}", fill=(255, 255, 255))
    else: d.text((JX0 + 4, 70), f"x{n}", fill=(255, 236, 160))
    return im

# ---------------- C. kawaii street ----------------
HOUSES = [(4, 34, 150, (255, 196, 206)), (38, 70, 132, (196, 220, 255)), (74, 106, 142, (255, 232, 170)),
          (110, 142, 128, (200, 240, 210)), (146, 176, 146, (230, 206, 255))]
APPS = ["kettle", "tv", "lamp", "oven", "heater"]
def scene_street(img, T):
    k, i, age, v, h = state(T); f = frac(v); a = np.array(img)
    pastel_sky(a, h); im = Image.fromarray(a); d = ImageDraw.Draw(im); stars(d, T, h)
    dl = daylight(h); ground = 214
    d.rectangle([0, ground, AW, AH], fill=mixc((70, 70, 100), (180, 220, 160), dl))
    # wire + sparks
    wy = 104
    d.line([0, wy, AW, wy], fill=INK)
    sp = 10 + 60 * f
    for s in range(3 + int(7 * f)):
        x = (T * sp + s * 37) % (AW + 20) - 10
        d.point([(x, wy - 1), (x + 1, wy - 1), (x, wy - 2)], fill=(255, 236, 90))
    on = f * .85 + .1
    rng = random.Random(3)
    for hi, (x0, x1, top, col) in enumerate(HOUSES):
        b = bounce(age) if (k % 5 == hi) else 0
        tt = top - int(3 * max(0, b))
        d.rectangle([x0, tt, x1, ground], fill=col, outline=INK)
        d.polygon([(x0 - 2, tt), ((x0 + x1) // 2, tt - 14), (x1 + 2, tt)], fill=mixc(col, (200, 90, 110), .5), outline=INK)
        d.line([(x0 + x1) // 2, tt - 14, (x0 + x1) // 2, wy], fill=INK)
        # face: windows are eyes, lit = open
        lit = rng.random() < on + (.2 if not dl else 0) or f > .9
        ex = [x0 + 7, x1 - 12]; ey = tt + 12
        awake = lit and 6 <= h < 23.5
        for e in ex:
            if awake: d.rectangle([e, ey, e + 5, ey + 6], fill=(255, 226, 120), outline=INK); d.point((e + 2, ey + 3), fill=INK); d.point((e + 3, ey + 3), fill=INK)
            else: d.line([e, ey + 4, e + 5, ey + 4], fill=INK)
        d.point([(x0 + 5, ey + 9), (x0 + 6, ey + 9), (x1 - 6, ey + 9), (x1 - 5, ey + 9)], fill=PINK)
        mx = (x0 + x1) // 2
        if awake: d.ellipse([mx - 2, ey + 9, mx + 2, ey + 12 + int(3 * max(0, b))], fill=(150, 50, 70))
        d.rectangle([mx - 4, ground - 14, mx + 4, ground], fill=mixc(col, INK, .35))
        # appliance pops above the house that took this beep
        if k % 5 == hi and age < .7 and k >= 0:
            yy = tt - 24 - int(10 * min(1, age / .15))
            app = APPS[(k // 5) % len(APPS)]
            up = k > 0 and VAL[i] >= VAL[NOTES[k - 1][1]]
            cc = (255, 236, 160) if up else (150, 170, 210)
            d.rectangle([mx - 6, yy, mx + 6, yy + 9], fill=cc, outline=INK)
            d.text((mx - 2, yy - 1), "+" if up else "-", fill=INK)
    return im

SCENES = {"blob": scene_blob, "jar": scene_jar, "street": scene_street}
B.BY = 436                                       # banners below the scene, like the map version

if __name__ == "__main__":
    var, out, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    fps = float(sys.argv[5]) if len(sys.argv) > 5 else 12
    B.draw_scene = SCENES[var]; os.makedirs(out, exist_ok=True)
    nf = int((t1 - t0) * fps)
    for j in range(nf):
        T = t0 + j / fps; idx = max(q for q, nm in enumerate(B.NAMES) if B.START[nm] <= T)
        Image.fromarray(B.render_frame(idx, T - B.START[B.NAMES[idx]])).resize((540, 960), Image.LANCZOS).save(f"{out}/f{j:04d}.png")
