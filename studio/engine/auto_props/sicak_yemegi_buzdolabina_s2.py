"""Canlı sahne: büyük tencerdeki sıcak yemek kepçeyle üç küçük yayvan kaba bölünür, buhar azalır, kaplar soğur."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def sicak_yemegi_buzdolabina_s2(t=1.0, kap_sayisi=3):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(255, 236, 200, 255), outline=OL, width=16)
    cy = 900
    d.rectangle((24, cy, W - 24, H - 24), fill=(176, 120, 84, 255))
    d.line((24, cy, W - 24, cy), fill=OL, width=14)
    food = (226, 110, 50, 255)
    n = max(1, min(3, kap_sayisi))
    tx = {3: [1000, 1300, 1580], 2: [1150, 1480], 1: [1300]}[n]
    trip = 0.24
    start = 0.04
    lvl = [0.0] * n
    pot_drop = 0.0
    lad = None
    for k in range(n):
        u = (t - (start + k * trip)) / trip
        pot_drop += _e((u - 0.2) / 0.1) / n
        lvl[k] = _e((u - 0.5) / 0.15)
        if 0 <= u <= 1:
            lad = (k, u)
    cool = _e((t - 0.8) / 0.2)
    px = 430
    d.rounded_rectangle((px - 215, 500, px + 215, cy - 10), 50, fill=(150, 160, 175, 255), outline=OL, width=16)
    d.rounded_rectangle((px - 150, 600, px - 110, 840), 20, fill=(255, 255, 255, 90))
    d.rounded_rectangle((px - 300, 570, px - 205, 620), 24, fill=(110, 118, 135, 255), outline=OL, width=12)
    d.rounded_rectangle((px + 205, 570, px + 300, 620), 24, fill=(110, 118, 135, 255), outline=OL, width=12)
    ell(d, px, 500, 215, 46, fill=(70, 74, 90, 255), outline=OL, width=16)
    ell(d, px, 508 + 32 * pot_drop, 190, 32 - 8 * pot_drop, fill=food if pot_drop < 0.98 else (110, 60, 40, 255))
    for k, x in enumerate(tx):
        d.polygon([(x - 150, 830), (x + 150, 830), (x + 115, cy - 8), (x - 115, cy - 8)], fill=(70, 160, 225, 255), outline=OL, width=14)
        ell(d, x, 830, 150, 30, fill=(110, 190, 240, 255), outline=OL, width=14)
        if lvl[k] > 0.01:
            ell(d, x, 836, 128 * (0.5 + 0.5 * lvl[k]), 22 * lvl[k], fill=food)

    def steam(x, y0, a, sc):
        if a < 0.03:
            return
        for j in range(3):
            ph = (t * 3 + j * 0.33) % 1
            xx = x + (j - 1) * 70 * sc + math.sin(ph * 6) * 14
            yy = y0 - ph * 220 * sc
            r = (22 + 14 * ph) * sc
            ell(d, xx, yy, r, r * 1.3, fill=(255, 255, 255, int(235 * a * (1 - ph * 0.6))), outline=OL if a > 0.5 else None, width=6)
    steam(px, 440, 1 - 0.85 * _e(t / 0.75), 1.3)
    for k, x in enumerate(tx):
        steam(x, 780, lvl[k] * (1 - cool), 0.8)
    if cool > 0.02:
        for x in tx:
            for dx, dy in ((-80, -90), (60, -130), (110, -60)):
                r = 22 * cool
                cxx, cyy = x + dx, 760 + dy
                for a in (0, 60, 120):
                    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                    d.line((cxx - ca * r * 1.6, cyy - sa * r * 1.6, cxx + ca * r * 1.6, cyy + sa * r * 1.6), fill=(60, 140, 230, 255), width=8)
    if lad:
        k, u = lad
        s = math.sin(math.pi * _e(u))
        bx = px + (tx[k] - px) * s
        by = 430 - 140 * math.sin(math.pi * s)
        d.line((bx + 20, by, bx + 190, by - 230), fill=OL, width=36)
        d.line((bx + 20, by, bx + 190, by - 230), fill=(200, 205, 215, 255), width=16)
        d.pieslice((bx - 70, by - 50, bx + 70, by + 90), 0, 180, fill=(200, 205, 215, 255), outline=OL, width=12)
        if u < 0.55:
            ell(d, bx, by - 2, 62, 14, fill=food)
    f = font(76)
    lab = "KÜÇÜK KAPLARA BÖL" if t < 0.8 else "ÇABUK SOĞUR"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 50, W / 2 + tw / 2 + 40, 175), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 70), lab, font=f, fill=OL)
    return down(im)
