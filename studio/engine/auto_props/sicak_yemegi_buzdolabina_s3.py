"""Canlı sahne: buzdolabı kesiti — sıkışık kaplar aralanır, aralarından soğuk hava dolaşır, kaplar soğur."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)) + (255,)


def sicak_yemegi_buzdolabina_s3(t=1.0, kap_sayisi=4):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(206, 232, 248, 255), outline=OL, width=16)
    d.rounded_rectangle((150, 270, W - 150, H - 80), 40, fill=(236, 246, 252, 255), outline=OL, width=16)
    n = max(2, min(5, kap_sayisi))
    sp = _e((t - 0.25) / 0.3)          # kaplar aralanır
    cool = _e((t - 0.6) / 0.4)         # soğuma
    kw, gap0, gap1 = 200, 6, 90
    gap = gap0 + (gap1 - gap0) * sp
    total = n * kw + (n - 1) * gap
    x0 = W / 2 - total / 2
    shelves = (560, 920)
    for sy in shelves:
        d.rounded_rectangle((190, sy, W - 190, sy + 30), 12, fill=(150, 160, 175, 255), outline=OL, width=10)
    warm, cold = (240, 110, 60), (90, 170, 235)
    col = _mix(warm, cold, cool)
    for sy in shelves:
        for i in range(n):
            x = x0 + i * (kw + gap)
            d.rounded_rectangle((x, sy - 190, x + kw, sy), 30, fill=col, outline=OL, width=14)
            d.rounded_rectangle((x - 8, sy - 215, x + kw + 8, sy - 175), 18, fill=(250, 246, 240, 255), outline=OL, width=12)
            d.rounded_rectangle((x + 24, sy - 150, x + 50, sy - 40), 12, fill=(255, 255, 255, 90))
    heat = 1 - _e(t / 0.6)
    if heat > 0.05:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for sy in shelves:
            for i in range(n):
                x = x0 + i * (kw + gap) + kw / 2
                for k in range(2):
                    yy = sy - 250 - k * 60
                    gd.arc((x - 30 + 40 * k, yy - 40, x + 30 + 40 * k, yy + 40), 90, 270, fill=(235, 60, 50, int(230 * heat)), width=12)
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
    air = _e((t - 0.5) / 0.2)
    if air > 0:
        for sy in shelves:
            for i in range(n - 1):
                x = x0 + (i + 1) * kw + i * gap + gap / 2
                ph = (t * 3 + i * 0.3) % 1.0
                yb, yt = sy - 20, sy - 200
                yc = yb - (yb - yt) * ph
                a = int(255 * air * math.sin(math.pi * ph))
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ld = ImageDraw.Draw(lay)
                ld.line((x, yc + 60, x, yc), fill=(40, 120, 230, a), width=14)
                ld.polygon([(x - 26, yc + 4), (x + 26, yc + 4), (x, yc - 36)], fill=(40, 120, 230, a))
                im.alpha_composite(lay)
        d = ImageDraw.Draw(im)
    f = font(78)
    lab = "SIKIŞTIRMA" if t < 0.45 else "HAVA DOLAŞSIN"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 82), lab, font=f, fill=OL)
    return down(im)
