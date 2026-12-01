"""16:9 (YouTube) of earth_long: same recipe as earth_2100_wide (cropped vertical in the middle, panels on the sides).
Paleo part: big chart of the reconstructions on the left, the eras on the right. Then earth_2100_wide's panels, shifted.
    python3 earth_long_wide.py <vertical.mp4> <music.wav> <out.mp4> [T ... -> preview PNGs]
"""
import sys, subprocess
from PIL import Image, ImageDraw
import earth_long as L
import earth_2100_wide as WD
E = L.E
WW, WH, FPS, VW, VX, CROP = WD.WW, WD.WH, WD.FPS, WD.VW, WD.VX, WD.CROP
INK, INK2, BG = E.INK, E.INK2, E.CREAM
F28, F34, F44, F64, F22 = WD.F28, WD.F34, WD.F44, WD.F64, WD.F22
CX0, CX1, CY0, CY1 = WD.CX0, WD.CX1, WD.CY0, WD.CY1
def yv(v): return CY1 - (CY1 - CY0) * (v + 8) / 11

ERAS = [("THE PREVIOUS ICE AGE", 160000, 130000, ""), ("LAST INTERGLACIAL", 130000, 115000, "+0.5 TO +1.5°C (IPCC)"),
        ("THE ICE COMES BACK", 115000, 24000, ""), ("ICE AGE PEAK", 24000, 19000, "6 TO 7°C COLDER"),
        ("THE GREAT THAW", 19000, 11700, ""), ("THE HOLOCENE", 11700, 100, "FROM 11,700 YEARS AGO"), ("1850 TO 1940", 100, -90, "THE MACHINES START")]

def left(d, T):
    a, j = L.act(T)
    d.text((40, 50), "EARTH'S FEVER", font=F64, fill=INK)
    d.text((40, 114), "160,000 YEARS", font=F64, fill=E.COOL)
    d.text((40, 196), "WORLD TEMP VS 1850-1900", font=F28, fill=INK2)
    d.text((40, 228), "HOTTER = HIGHER NOTE", font=F28, fill=INK2)
    span = 160000 if a in ("intro", "a1") else 24000
    def cx(age): return CX0 + (span - age) / span * (CX1 - CX0)
    for v in (-8, -6, -4, -2, 0, 2):
        y = yv(v); d.line([CX0, y, CX1, y], fill=INK2 if v == 0 else (232, 224, 210))
        d.text((CX0 - 12, y - 14), f"{v:+d}" if v else "0", font=F28, fill=INK2, anchor="ra")
    d.text((CX1, yv(0) - 30), "1850-1900", font=F22, fill=INK2, anchor="ra")
    if span == 160000:
        upto = L.A1[j] if j is not None else 160001
        for S, col in ((L.SNY, (230, 170, 80)), (L.HAN, (90, 170, 160))):
            pts = [(cx(aa), yv(vv)) for aa, vv in reversed(S) if 24000 <= aa <= 160000 and aa >= upto]
            if len(pts) > 1: d.line(pts, fill=col, width=3)
        if j is not None:
            x, y = cx(L.A1[j]), yv(L.V1[j]); d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=E.GOLD)
        for lab, age in (("160K", 160000), ("125K", 125000), ("80K", 80000), ("24K", 24000)): d.text((cx(age), CY1 + 10), lab, font=F28, fill=INK2, anchor="ma")
        d.text((CX0, CY1 + 46), "GOLD: SNYDER 2016 · TEAL: HANSEN 2013", font=F22, fill=INK2)
    else:
        upto = j if (a == "a2" and j is not None) else L.N2 - 1
        pts = [(cx(L.A2[k]), yv(L.V2[k])) for k in range(upto + 1)]
        if len(pts) > 1: d.line(pts, fill=E.COOL, width=4)
        if pts: x, y = pts[-1]; d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=E.GOLD)
        for lab, age in (("24K", 24000), ("11.7K", 11700), ("1850", 100)): d.text((cx(age), CY1 + 10), lab, font=F28, fill=INK2, anchor="ma")
        d.text((CX0, CY1 + 46), "YEARS AGO · OSMAN ET AL. 2021", font=F22, fill=INK2)

def right(d, T):
    a, j = L.act(T); X = VX + VW + 40; RX = WW - 40
    age = L.A1[j] if a == "a1" else (L.A2[j] if a == "a2" else (161000 if a == "intro" else -10))
    d.text((X, 60), "THE ERAS", font=F64, fill=INK)
    d.text((X, 130), "2 RECONSTRUCTIONS, THEN 1", font=F28, fill=INK2)
    for k, (name, a0, a1, sub) in enumerate(ERAS):
        y = 190 + k * 100; cur = a1 < age <= a0; past = age <= a1
        if cur: d.rectangle([X - 14, y - 10, RX + 12, y + 80], fill=(255, 255, 255), outline=E.COOL if a0 > 11700 else E.GOLD, width=3)
        col = INK if (cur or past) else (200, 190, 175)
        d.text((X, y - 4), name, font=F34, fill=col)
        if sub: d.text((X, y + 34), sub, font=F28, fill=INK2 if (cur or past) else (205, 196, 182))
    d.text((X, 968), "DATA: KAUFMAN & MCKAY 2022 (CLIM. PAST),", font=F22, fill=INK2)
    d.text((X, 996), "RE-BASED TO 1850-1900 · IPCC AR6", font=F22, fill=INK2)

def panel(T):
    if T >= L.SHIFT: return WD.panel(T - L.SHIFT)
    img = Image.new("RGB", (WW, WH), BG); d = ImageDraw.Draw(img)
    left(d, T); right(d, T); d.rectangle([VX - 4, 0, VX + VW + 3, WH], fill=(40, 34, 52)); return img

if __name__ == "__main__":
    vert, music, out = sys.argv[1:4]
    if len(sys.argv) > 4:
        for t in sys.argv[4:]:
            T = float(t); p = panel(T)
            fr = subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", vert, "-frames:v", "1", "-vf", f"crop=1080:{CROP}:0:0,scale={VW}:{WH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            p.paste(Image.frombytes("RGB", (VW, WH), fr), (VX, 0)); p.save(f"{out}_{T:05.1f}.png")
        sys.exit()
    n = int(round(L.TOTAL * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WW}x{WH}", "-r", str(FPS), "-i", "-",
           "-i", vert, "-i", music, "-filter_complex", f"[1:v]crop=1080:{CROP}:0:0,scale={VW}:{WH}[v];[0:v][v]overlay={VX}:0[o]", "-map", "[o]", "-map", "2:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(panel(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(out)
