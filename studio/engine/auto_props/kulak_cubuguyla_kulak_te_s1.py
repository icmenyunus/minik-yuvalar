"""Canlı sahne: kulak kanalı kesiti — kulak kiri nemi tutup korur, çiğneyip konuştukça yavaşça dışarı kayar."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def kulak_cubuguyla_kulak_te_s1(t=1.0, mode="normal"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(206, 232, 244, 255), outline=OL, width=16)
    top, bot = 330, 760
    d.rounded_rectangle((24, 250, W - 24, 840), 40, fill=(246, 196, 160, 255))
    d.rectangle((24, 250, W - 24, 300), fill=(236, 170, 135, 255))
    d.rectangle((24, 790, W - 24, 840), fill=(236, 170, 135, 255))
    d.rectangle((24, top, 1380, bot), fill=(255, 226, 205, 255))
    d.line((24, top, 1380, top), fill=OL, width=14)
    d.line((24, bot, 1380, bot), fill=OL, width=14)
    cy = (top + bot) // 2
    # kulak zarı
    ell(d, 1400, cy, 70, 215, fill=(250, 214, 196, 255), outline=OL, width=14)
    ell(d, 1400, cy, 24, 24, fill=(236, 150, 130, 255))
    # kulak kiri: duvar boyunca dışarı (sola) kayan amber topaklar
    wax = (226, 156, 40, 255)
    wax2 = (246, 190, 70, 255)
    slide = _e((t - 0.3) / 0.7)
    blobs = [(1250, 70, 0), (1060, 90, 1), (880, 75, 0), (700, 95, 1), (520, 70, 0), (340, 85, 1)]
    for x0, r, side in blobs:
        x = x0 - 520 * slide
        if x < 80:
            continue
        sgn = 1 if side == 0 else -1
        y = (top + 22 if side == 0 else bot - 22) + sgn * 8
        ell(d, x, y, r, 46, fill=wax, outline=OL, width=12)
        ell(d, x - r * 0.25, y - sgn * 4, r * 0.45, 14, fill=wax2)
    # nem damlaları
    wet = _e(t / 0.25) * (1 - 0.3 * _e((t - 0.6) / 0.4))
    blue = (70, 160, 235, 255)
    if wet > 0.05:
        for k, (x, y) in enumerate(((1150, cy - 40), (960, cy + 30), (780, cy - 30), (600, cy + 40), (430, cy - 20))):
            r = 24 * wet
            dy = 6 * math.sin(t * 10 + k)
            d.polygon([(x, y - 2.2 * r + dy), (x - r, y + dy), (x + r, y + dy)], fill=blue)
            ell(d, x, y + dy, r, r, fill=blue, outline=OL, width=6)
    # çiğneme / konuşma: yüz
    fx, fy = 300, 1010
    ell(d, fx, fy, 130, 130, fill=(255, 220, 185, 255), outline=OL, width=14)
    ell(d, fx - 45, fy - 35, 12, 14, fill=OL)
    ell(d, fx + 45, fy - 35, 12, 14, fill=OL)
    op = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 4)
    ell(d, fx, fy + 45, 40, 8 + 34 * op, fill=(190, 60, 70, 255), outline=OL, width=8)
    for k in range(3):
        a = -0.5 + k * 0.5
        d.line((fx + 150 + math.cos(a) * 20, fy + 40 + math.sin(a) * 60,
                fx + 200 + math.cos(a) * 40, fy + 40 + math.sin(a) * 100), fill=OL, width=10)
    # kayma oku
    if t > 0.25:
        al = _e((t - 0.25) / 0.2)
        ax = 1000
        c = (60, 190, 120, 255)
        d.line((ax, 920, ax - 360 * al, 920), fill=c, width=26)
        if al > 0.2:
            hx = ax - 360 * al
            d.polygon([(hx - 50, 920), (hx + 10, 875), (hx + 10, 965)], fill=c)
    f = font(78)
    lab = "NEM TUTAR" if t < 0.3 else "KORUR" if t < 0.6 else "DIŞARI KAYAR"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 82), lab, font=f, fill=OL)
    return down(im)
