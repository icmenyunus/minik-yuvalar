"""Canlı sahne: tezgâhtaki sıcak yemekte saat ilerledikçe bakteriler çoğalır; yemek buzdolabına konunca bakteriler biter."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _bact(d, x, y, r):
    for k in range(8):
        a = k * math.pi / 4
        d.line((x + math.cos(a) * r, y + math.sin(a) * r, x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5), fill=OL, width=7)
    ell(d, x, y, r, r, fill=(120, 200, 70, 255), outline=OL, width=8)
    ell(d, x - r * 0.3, y - r * 0.15, r * 0.14, r * 0.18, fill=OL)
    ell(d, x + r * 0.3, y - r * 0.15, r * 0.14, r * 0.18, fill=OL)


def sicak_yemegi_buzdolabina_s1(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(255, 232, 190, 255))
    ty = 900
    d.rectangle((24, ty, W - 24, H - 24), fill=(170, 120, 80, 255))
    d.line((24, ty, W - 24, ty), fill=OL, width=14)

    # buzdolabı
    fx0, fx1, fy0 = 1180, 1650, 250
    open_ = _e((t - 0.5) / 0.15)
    d.rounded_rectangle((fx0, fy0, fx1, ty + 10), 40, fill=(190, 215, 240, 255), outline=OL, width=14)
    if open_ > 0.05:
        d.rounded_rectangle((fx0 + 30, fy0 + 30, fx1 - 30, ty - 20), 20, fill=(235, 248, 255, 255), outline=OL, width=10)
        for sy in (520, 720):
            d.line((fx0 + 40, sy, fx1 - 40, sy), fill=OL, width=12)
        dw = int(150 * open_)
        d.polygon([(fx0, fy0 + 10), (fx0 - dw, fy0 + 60), (fx0 - dw, ty - 40), (fx0, ty)], fill=(160, 190, 225, 255), outline=OL)
    else:
        d.line((fx0 + 20, 570, fx1 - 20, 570), fill=OL, width=12)
        d.rounded_rectangle((fx1 - 90, 330, fx1 - 66, 480), 12, fill=OL)
        d.rounded_rectangle((fx1 - 90, 620, fx1 - 66, 770), 12, fill=OL)

    # tencere
    mv = _e((t - 0.55) / 0.3)
    px = 480 + (1415 - 480) * mv
    py = ty - 20 - 200 * mv
    heat = 1 - _e((t - 0.6) / 0.3)
    if heat > 0.05:
        for k in (-60, 0, 60):
            for j in range(3):
                yy = py - 300 - j * 70
                d.arc((px + k - 25, yy - 30, px + k + 25, yy + 30), 100 + 180 * (j % 2), 280 + 180 * (j % 2), fill=(255, 255, 255, int(255 * heat)), width=12)
    d.rounded_rectangle((px - 190, py - 230, px + 190, py), 40, fill=(215, 70, 60, 255), outline=OL, width=14)
    d.rounded_rectangle((px - 215, py - 270, px + 215, py - 220), 25, fill=(170, 175, 190, 255), outline=OL, width=12)
    d.rounded_rectangle((px - 20, py - 310, px + 20, py - 270), 14, fill=OL)
    d.rounded_rectangle((px - 150, py - 190, px - 110, py - 60), 20, fill=(255, 255, 255, 110))

    # bakteriler (ılık yerde çoğalır, buzdolabında yok olur)
    spots = [(-300, -60), (-250, -260), (260, -120), (300, -300), (-120, -400), (120, -420), (340, -30), (-340, -380)]
    grow = _e(t / 0.5) * (1 - _e((t - 0.55) / 0.12))
    for i, (ox, oy) in enumerate(spots):
        s = _e((grow * 9 - i) / 1.5)
        if s > 0.05:
            _bact(d, 480 + ox, ty - 20 + oy, 12 + 24 * s)
    if mv >= 1:
        for (sx, sy) in ((fx0 + 120, 330), (fx1 - 120, 380), (fx0 + 120, 600)):
            ell(d, sx, sy, 22, 22, fill=(150, 215, 255, 255), outline=OL, width=6)

    # saat
    cx, cy, R = 800, 250, 130
    ell(d, cx, cy, R, R, fill=(255, 255, 255, 255), outline=OL, width=14)
    for k in range(12):
        a = k * math.pi / 6
        d.line((cx + math.sin(a) * (R - 30), cy - math.cos(a) * (R - 30), cx + math.sin(a) * (R - 14), cy - math.cos(a) * (R - 14)), fill=OL, width=8)
    prog = _e(t / 0.5)
    ang = prog * 4 * math.pi
    d.line((cx, cy, cx + math.sin(ang) * (R - 40), cy - math.cos(ang) * (R - 40)), fill=(225, 50, 60, 255), width=12)
    ha = prog * math.pi / 3
    d.line((cx, cy, cx + math.sin(ha) * (R - 80), cy - math.cos(ha) * (R - 80)), fill=OL, width=14)
    ell(d, cx, cy, 14, 14, fill=OL)

    f = font(80)
    lab = "2 SAAT" if t < 0.55 else "BUZDOLABI"
    tw = f.getlength(lab)
    lx = 520
    d.rounded_rectangle((lx - tw / 2 - 40, 1010, lx + tw / 2 + 40, 1140), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((lx, 1075), lab, font=f, fill=OL, anchor="mm")

    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
