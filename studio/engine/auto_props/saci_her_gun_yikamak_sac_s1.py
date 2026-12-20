"""Canlı sahne: başından tek tek saç telleri dökülür, yerde tutam birikir, sonda yeşil onay 'NORMAL' çıkar."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def saci_her_gun_yikamak_sac_s1(t=1.0, etiket=True):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(255, 236, 205, 255), outline=OL, width=16)
    fl = 1000
    d.rounded_rectangle((24, fl, W - 24, H - 24), 40, fill=(226, 190, 150, 255))
    d.line((24, fl, W - 24, fl), fill=OL, width=12)
    skin, hair = (246, 196, 160, 255), (80, 48, 34, 255)
    cx, cy = 560, 620
    # gövde + kafa
    d.rounded_rectangle((cx - 190, cy + 200, cx + 190, fl + 40), 80, fill=(90, 170, 230, 255), outline=OL, width=14)
    d.rectangle((cx - 55, cy + 150, cx + 55, cy + 240), fill=skin, outline=OL, width=12)
    ell(d, cx - 235, cy + 20, 40, 56, fill=skin, outline=OL, width=14)
    ell(d, cx + 235, cy + 20, 40, 56, fill=skin, outline=OL, width=14)
    ell(d, cx, cy, 240, 260, fill=skin, outline=OL, width=16)
    ell(d, cx - 85, cy + 20, 17, 22, fill=OL)
    ell(d, cx + 85, cy + 20, 17, 22, fill=OL)
    d.arc((cx - 80, cy + 80, cx + 80, cy + 190), 20, 160, fill=OL, width=12)
    # saç (kafa üstü)
    d.chord((cx - 252, cy - 285, cx + 252, cy + 40), 180, 360, fill=hair, outline=OL, width=14)
    # tek tek dökülen teller
    n = 7
    for i in range(n):
        s0 = 0.06 + i * 0.1
        k = (t - s0) / 0.2
        sx = cx - 150 + i * 50
        sy = cy - 230 + 60 * math.sin(i)
        tx = 1050 + i * 85 + (i % 2) * 30
        ty = fl + 70 + (i % 3) * 25
        if k <= 0:
            continue
        k = min(1.0, k)
        x = sx + (tx - sx) * _e(k) + 40 * math.sin(k * math.pi * 2 + i)
        y = sy + (ty - sy) * k * k
        ang = k * 2.2 + i
        if k >= 1:
            x, y, ang = tx, ty, 0.15 * (i - 3)
        L = 120
        dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
        pts = [(x - dx, y - dy), (x - dx * 0.2 + 10, y - dy * 0.2 - 18), (x + dx * 0.2 - 6, y + dy * 0.2 + 12), (x + dx, y + dy)]
        d.line(pts, fill=OL, width=18, joint="curve")
        d.line(pts, fill=hair, width=9, joint="curve")
    if etiket:
        f = font(80)
        lab = "50-100 TEL"
        tw = f.getlength(lab)
        d.rounded_rectangle((1250 - tw / 2 - 40, 70, 1250 + tw / 2 + 40, 200), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
        d.text((1250 - tw / 2, 92), lab, font=f, fill=OL)
        ok = _e((t - 0.8) / 0.18)
        if ok > 0:
            lab2 = "NORMAL"
            f2 = font(int(60 + 30 * ok))
            tw2 = f2.getlength(lab2)
            gx, gy = 1250, 470
            r = 100 * ok
            ell(d, gx, gy - 20, r + 20, r + 20, fill=(60, 190, 120, 255), outline=OL, width=12)
            d.line((gx - 0.5 * r, gy - 20, gx - 0.12 * r, gy + 0.35 * r - 20, gx + 0.55 * r, gy - 0.4 * r - 20),
                   fill=(255, 255, 255, 255), width=int(8 + 20 * ok), joint="curve")
            d.text((gx - tw2 / 2, gy + 120), lab2, font=f2, fill=(30, 140, 85, 255))
    return down(im)
