"""Canlı sahne: kulak kanalı kesiti — çubuk kiri içeri itip tıkaç yapar, kulak zarına dayanır ve zarar riski doğar."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def kulak_cubuguyla_kulak_te_s2(t=1.0, mode="normal"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(206, 232, 244, 255), outline=OL, width=16)
    top, bot = 380, 800
    cy = (top + bot) // 2
    d.rounded_rectangle((24, 300, W - 24, 880), 40, fill=(246, 196, 160, 255))
    d.rectangle((24, 300, W - 24, 350), fill=(236, 170, 135, 255))
    d.rectangle((24, 830, W - 24, 880), fill=(236, 170, 135, 255))
    d.rectangle((24, top, 1380, bot), fill=(255, 226, 205, 255))
    d.line((24, top, 1380, top), fill=OL, width=14)
    d.line((24, bot, 1380, bot), fill=OL, width=14)
    push = _e((t - 0.1) / 0.6)          # çubuk içeri girer
    risk = _e((t - 0.7) / 0.3)
    # kulak zarı
    zc = (int(250 - 10 * risk), int(214 - 90 * risk), int(196 - 90 * risk), 255)
    ell(d, 1400 + 25 * risk, cy, 70, 215, fill=zc, outline=OL, width=14)
    # kir: çubuğun önünde itilir
    wax, wax2 = (226, 156, 40, 255), (246, 190, 70, 255)
    tipx = 150 + 1000 * push
    for x0, r, s in ((760, 70, -1), (900, 80, 1), (1020, 70, -1)):
        x = x0 if tipx < x0 - 60 else min(1250, tipx + 60 + (x0 - 760) * 0.2)
        y = cy + s * (cy - top - 60) if tipx < x0 - 60 else cy + s * (cy - top - 60) * (1 - _e((tipx - x0 + 60) / 300))
        ell(d, x, y, r, 50, fill=wax, outline=OL, width=12)
        ell(d, x - r * 0.25, y - 4, r * 0.45, 14, fill=wax2)
    plug = _e((t - 0.45) / 0.3)
    if plug > 0:
        ell(d, 1290, cy, 40 + 40 * plug, 30 + 150 * plug, fill=wax, outline=OL, width=12)
        ell(d, 1275, cy - 40 * plug, 14 + 10 * plug, 30 * plug + 4, fill=wax2)
    # çubuk
    sx = tipx
    d.rounded_rectangle((sx - 800, cy - 22, sx, cy + 22), 22, fill=(250, 250, 252, 255), outline=OL, width=12)
    ell(d, sx - 4, cy, 44, 36, fill=(255, 255, 255, 255), outline=OL, width=12)
    # uyarı
    if risk > 0:
        for k in range(5):
            a = math.pi * (-0.45 + 0.225 * k)
            r1, r2 = 250, 250 + 60 * risk
            cx0 = 1425 + 25 * risk
            d.line((cx0 + math.cos(a) * r1 * 0.45, cy + math.sin(a) * r1,
                    cx0 + math.cos(a) * r2 * 0.45, cy + math.sin(a) * r2),
                   fill=(225, 50, 60, 255), width=14)
        ex, ey = 1560, 240
        s = risk
        d.polygon([(ex, ey - 90 * s), (ex - 90 * s, ey + 70 * s), (ex + 90 * s, ey + 70 * s)],
                  fill=(255, 205, 50, 255), outline=OL)
        if s > 0.6:
            d.text((ex, ey + 20), "!", font=font(80), fill=OL, anchor="mm")
    f = font(78)
    lab = "İÇERİ İTER" if t < 0.45 else "TIKAÇ OLUR" if t < 0.75 else "ZARA RİSK"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 82), lab, font=f, fill=OL)
    # yüz
    fx, fy = 300, 1040
    ell(d, fx, fy, 100, 100, fill=(255, 220, 185, 255), outline=OL, width=12)
    ell(d, fx - 35, fy - 20, 9, 11, fill=OL)
    ell(d, fx + 35, fy - 20, 9, 11, fill=OL)
    ell(d, fx, fy + 40, 24, 10 + 10 * risk, fill=(190, 60, 70, 255), outline=OL, width=6)
    return down(im)
