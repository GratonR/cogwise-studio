"""16:9 (YouTube) version of earth_2100 WITHOUT touching the engine: the 9:16 render sits in the middle,
two panels drawn here (same timeline, same data) fill the sides: a wide chart 1940 -> 2100 on the left,
the five IPCC futures (+ today's policies) and the sources on the right.
    python3 earth_2100_wide.py <vertical.mp4> <music.wav> <out.mp4> [T ...  -> preview PNGs instead]
"""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import earth_2100 as E

WW, WH, FPS = 1920, 1080, 30
CROP = 1400                                                  # keep the vertical's top (HUD, globe, thermometer): its small chart is redrawn large on the left
VW = round(1080 * WH / CROP); VX = (WW - VW) // 2
FONT = os.path.join(E.ENGINE, "vt323.ttf")
def F(s): return ImageFont.truetype(FONT, s)
F28, F34, F44, F64, F22 = F(28), F(34), F(44), F(64), F(24)
BG = E.CREAM; INK, INK2 = E.INK, E.INK2

# wide chart geometry (left panel)
CX0, CX1, CY0, CY1 = 74, VX - 40, 330, 960
def cx(y): return CX0 + (y - 1940) * (CX1 - CX0) / 160
def cyv(v): return CY1 - (CY1 - CY0) * v / 5.5

def state(T):
    b = T / E.BEAT
    if b < E.B_FORK: return "past", E.year_at(T), None
    if b < E.b_s(0): return "fork", None, None
    f = E.fut_raw(int(b))
    if f: return "fut", f[0], f[1]
    return ("finale" if b < E.B_OUT else "outro"), None, None

def left(d, T):
    ph, a, j = state(T)
    d.text((40, 50), "EARTH'S FEVER", font=F64, fill=INK)
    d.text((40, 114), "TO 2100", font=F64, fill=E.HOT)
    d.text((40, 196), "WORLD TEMP VS 1850-1900", font=F28, fill=INK2)
    d.text((40, 228), "1 NOTE = 1 YEAR, THEN 2 YEARS", font=F28, fill=INK2)
    if ph == "outro": d.text((40, 270), "WHICH FUTURE DO YOU HEAR?", font=F34, fill=E.GOLD)
    # axes and guides
    for v in (0, 1, 2, 3, 4, 5):
        y = cyv(v); d.line([CX0, y, CX1, y], fill=(232, 224, 210) if v else INK2)
        d.text((CX0 - 12, y - 14), f"{v}", font=F28, fill=INK2, anchor="ra")
    for v, col in ((1.5, INK2), (2.0, E.HOT)):
        y = cyv(v)
        for x in range(CX0, CX1, 8): d.line([x, y, x + 3, y], fill=col)
    d.text((CX1, cyv(2.0) - 30), "+2°C", font=F28, fill=E.HOT, anchor="ra")
    d.text((CX1, cyv(1.5) + 2), "+1.5°C", font=F28, fill=INK2, anchor="ra")
    for y in (1940, 1980, 2025, 2100): d.text((cx(y), CY1 + 10), str(y), font=F28, fill=INK2, anchor="ma")
    d.text((CX0, CY1 + 46), "°C · LINES JOIN IPCC 20-YEAR AVERAGES", font=F22, fill=INK2)
    # past bars
    last = a if ph == "past" else 2025
    for y in E.YEARS:
        if last is None or y > last: break
        x = cx(y); d.rectangle([x, cyv(max(0, E.A[y])), x + 1, CY1], fill=E.GOLD if (ph == "past" and y == a) else E.heat(E.A[y]))
    if ph == "past": return
    if T / E.BEAT >= E.B26:
        x = cx(2026); d.rectangle([x, cyv(E.E26HI), x + 1, CY1], fill=(200, 170, 150))
    for k, s in enumerate(E.SSPS):
        if ph == "fut" and k > a: break
        if ph == "fork": break
        upto = E.NF - 1 if (ph in ("finale", "outro") or k < a) else (j if j >= 0 else -1)
        cur = ph == "fut" and k == a
        col = E.SCOL[k] if (cur or ph in ("finale", "outro")) else E.v2.mix(E.SCOL[k], BG, 0.55)
        pts = [(cx(2016), cyv(E.AVG20))] + [(cx(E.FY[i]), cyv(E.path(s, E.FY[i]))) for i in range(min(upto, E.NF - 1) + 1)]
        if len(pts) > 1: d.line(pts, fill=col, width=4 if cur else 3)
        for m, p in zip(E.PMID, E.PER):
            if upto >= 0 and E.FY[min(upto, E.NF - 1)] >= m:
                bb, lo, hi = E.TAB[s][p]; xx = cx(m) + (k - 2) * 5
                d.line([xx, cyv(lo), xx, cyv(hi)], fill=col, width=2)
                for vv in (lo, hi): d.line([xx - 5, cyv(vv), xx + 5, cyv(vv)], fill=col, width=2)
                d.ellipse([xx - 4, cyv(bb) - 4, xx + 4, cyv(bb) + 4], fill=INK)
        if upto >= 0 and cur:
            x, y = pts[-1]; d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=col)
    if ph in ("finale", "outro"):
        y = cyv(E.UNEP); x = cx(2100)
        d.line([x - 120, y, x - 12, y], fill=INK, width=4); d.polygon([(x - 14, y - 9), (x + 2, y), (x - 14, y + 9)], fill=INK)
        d.rectangle([x - 300, y + 14, x - 10, y + 48], fill=BG); d.text((x - 12, y + 16), "TODAY'S POLICIES", font=F28, fill=INK, anchor="ra")

def right(d, T):
    ph, a, j = state(T); X = VX + VW + 40; RX = WW - 40
    d.text((X, 60), "5 FUTURES", font=F64, fill=INK)
    d.text((X, 130), "IPCC 2021 · BY 2081-2100", font=F28, fill=INK2)
    for k, s in enumerate(E.SSPS):
        y = 190 + k * 118; shown = ph in ("finale", "outro") or (ph == "fut" and k <= a)
        cur = ph == "fut" and k == a
        if cur: d.rectangle([X - 14, y - 10, RX + 12, y + 98], fill=(255, 255, 255), outline=E.SCOL[k], width=3)
        d.rectangle([X, y + 4, X + 18, y + 22], fill=E.SCOL[k] if (shown or ph == "fork") else (220, 212, 198))
        d.text((X + 32, y - 4), s, font=F34, fill=INK if (shown or ph == "fork") else (200, 190, 175))
        d.text((X + 32, y + 30), E.NICK[s], font=F28, fill=INK2 if (shown or ph == "fork") else (205, 196, 182))
        bb, lo, hi = E.TAB[s]["2081-2100"]
        if shown and (not cur or j >= E.NF):
            d.text((RX, y - 10), E.fmt(bb, 1), font=F44, fill=INK, anchor="ra")
            d.text((RX, y + 58), f"{E.fmtF(bb, 1)} · RANGE {lo}-{hi}", font=F22, fill=INK2, anchor="ra")
        elif cur and j >= 0:
            d.text((RX, y - 10), E.fmt(E.path(s, E.FY[j]), 1), font=F44, fill=E.GOLD, anchor="ra")
            d.text((RX, y + 58), str(E.FY[j]), font=F22, fill=INK2, anchor="ra")
        else:
            d.text((RX, y - 10), "?", font=F44, fill=(210, 200, 186), anchor="ra")
    y = 790
    if ph in ("finale", "outro"):
        d.line([X, y - 14, RX, y - 14], fill=E.HOT, width=3)
        d.text((X, y), "TODAY'S POLICIES", font=F34, fill=E.HOT)
        d.text((X, y + 34), "UN EMISSIONS GAP REPORT 2025", font=F28, fill=INK2)
        d.text((RX, y - 6), E.fmt(E.UNEP, 1), font=F64, fill=E.HOT, anchor="ra")
        d.text((RX, y + 62), "ABOUT · " + E.fmtF(E.UNEP, 1), font=F22, fill=INK2, anchor="ra")
    d.text((X, 940), "DATA: COPERNICUS C3S / ERA5,", font=F22, fill=INK2)
    d.text((X, 968), "IPCC AR6 WGI (TABLE SPM.1),", font=F22, fill=INK2)
    d.text((X, 996), "UNEP EMISSIONS GAP 2025", font=F22, fill=INK2)

def panel(T):
    img = Image.new("RGB", (WW, WH), BG); d = ImageDraw.Draw(img)
    left(d, T); right(d, T)
    d.rectangle([VX - 4, 0, VX + VW + 3, WH], fill=(40, 34, 52))
    return img

if __name__ == "__main__":
    vert, music, out = sys.argv[1:4]
    if len(sys.argv) > 4:
        for t in sys.argv[4:]:
            T = float(t); p = panel(T)
            fr = subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", vert, "-frames:v", "1", "-vf", f"crop=1080:{CROP}:0:0,scale={VW}:{WH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            p.paste(Image.frombytes("RGB", (VW, WH), fr), (VX, 0)); p.save(f"{out}_{T:05.1f}.png")
        sys.exit()
    n = int(round(E.TOTAL * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WW}x{WH}", "-r", str(FPS), "-i", "-",
           "-i", vert, "-i", music, "-filter_complex", f"[1:v]crop=1080:{CROP}:0:0,scale={VW}:{WH}[v];[0:v][v]overlay={VX}:0[o]", "-map", "[o]", "-map", "2:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(panel(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(out)
