"""Canlı sahne: saç yıkanmayınca dökülen teller kafada birikir, üç gün sonra el hepsini birden tutup çeker."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def saci_her_gun_yikamak_sac_s2(t=1.0, mode="normal"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 236, 255), outline=OL, width=16)
    for x in range(100, W - 60, 150):  # banyo fayansı
        d.line((x, 24, x, 700), fill=(170, 208, 218, 255), width=6)
    for y in range(120, 700, 150):
        d.line((24, y, W - 24, y), fill=(170, 208, 218, 255), width=6)
    cx, cy, R = 800, 1250, 640
    hair = (60, 40, 35, 255)
    pull = _e((t - 0.72) / 0.28)
    hand_in = _e((t - 0.5) / 0.22)
    n = 26
    strands = []
    for i in range(n):
        a = math.radians(205 + i * (130 / (n - 1)))
        strands.append((cx + math.cos(a) * R, cy + math.sin(a) * R, a))
    for i, (bx, by, a) in enumerate(strands):
        ln = 150 + (i % 4) * 25
        d.line((bx, by, bx + math.cos(a) * ln, by + math.sin(a) * ln), fill=hair, width=14)
    acc = _e(t / 0.5)
    cnt = int(1 + acc * 11)
    for k in range(min(cnt, 12)):
        a = math.radians(215 + k * 10.5)
        r0 = R + 60 + (k % 3) * 40
        px, py = cx + math.cos(a) * r0, cy + math.sin(a) * r0
        sgn = 1 if k % 2 else -1
        ox = pull * (200 if 3 <= k < 10 else 0)
        pts = []
        for j in range(12):
            u = j / 11 - 0.5
            pts.append((px + u * 240 * sgn + ox * (0.3 + j / 11), py + math.sin(u * 5 + k) * 22 - ox * 0.35 * (j / 11)))
        d.line(pts, fill=hair, width=10, joint="curve")
    d.pieslice((cx - R, cy - R, cx + R, cy + R), 0, 360, fill=(246, 196, 160, 255), outline=OL, width=16)
    d.ellipse((cx - R + 90, cy - R + 90, cx + R - 90, cy + R - 90), outline=(236, 170, 135, 255), width=10)
    for (bx, by, a) in strands[::2]:
        ell(d, bx - math.cos(a) * 40, by - math.sin(a) * 40, 22, 22, fill=(200, 100, 100, 255), outline=OL, width=6)
    if hand_in > 0:
        hx0, hy0 = 1700, 300
        tx, ty = 980, 330
        px = hx0 + (tx - hx0) * hand_in + pull * 460
        py = hy0 + (ty - hy0) * hand_in - pull * 120
        d.line((W + 100, 100, px + 70, py), fill=(240, 180, 140, 255), width=150)
        if pull > 0:
            for q in range(7):
                ex = px - 360 * pull - q * 30
                ey = py + 80 + q * 40 + 90 * pull
                d.line((px - 20, py + 10 + q * 8, ex, ey), fill=hair, width=12)
        ell(d, px, py, 110, 95, fill=(250, 190, 150, 255), outline=OL, width=14)
        for q in range(4):
            ell(d, px - 90 + q * 8, py - 50 + q * 32, 36, 24, fill=(250, 190, 150, 255), outline=OL, width=8)
    day = 1 + int(_e(t / 0.5) * 2.99)
    f = font(80)
    lab = f"{day}. GÜN" if t < 0.72 else "HEPSİ ELİNDE!"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 82), lab, font=f, fill=OL)
    if t >= 0.85:
        d.text((420, 330), "?", font=font(200), fill=(225, 50, 60, 255), anchor="mm")
    return down(im)
