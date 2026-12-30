"""Canlı sahne: depo kesiti — yakıtın içindeki pompa serin çalışır; yakıt dibe inince ısınır, yorulur."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

CARD = (250, 246, 240, 255)
FUEL = (255, 184, 40, 255)
FUEL_L = (255, 220, 120, 255)
BLUE = (60, 150, 235, 255)
RED = (228, 60, 60, 255)
COOL = (120, 205, 240, 255)
METAL = (176, 184, 200, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(4))


def _car(d, level):
    """sol üstte küçük araba: deponun yeri"""
    d.polygon([(150, 250), (230, 130), (430, 130), (530, 250)], fill=BLUE, outline=OL, width=12)
    d.polygon([(215, 235), (258, 168), (405, 168), (465, 235)], fill=(205, 235, 250, 255), outline=OL, width=8)
    d.rounded_rectangle((70, 235, 610, 370), 55, fill=BLUE, outline=OL, width=14)
    for x in (180, 500):
        ell(d, x, 370, 62, 62, fill=(55, 55, 68, 255), outline=OL, width=12)
        ell(d, x, 370, 24, 24, fill=METAL, outline=OL, width=8)
    d.rounded_rectangle((250, 270, 405, 350), 20, fill=WHITE, outline=OL, width=10)   # depo
    top = 340 - 60 * level
    d.rectangle((260, top, 395, 340), fill=FUEL)


def _drop(d, x, y, r, color):
    if r < 6:
        return
    d.polygon([(x, y - r * 2), (x - r * 0.9, y - r * 0.3), (x + r * 0.9, y - r * 0.3)], fill=color, outline=OL, width=7)
    ell(d, x, y, r, r, fill=color, outline=OL, width=7)
    d.polygon([(x, y - r * 1.6), (x - r * 0.6, y - r * 0.3), (x + r * 0.6, y - r * 0.3)], fill=color)


def depo_ful_olunca_araba_da_s3(t=1.0):
    W, H = 1800, 1200
    t = min(1.0, max(0.0, t))
    drain = _e((t - 0.14) / 0.44)          # yakıt azalır
    heat = _e((t - 0.42) / 0.30)           # pompa ısınır
    tired = _e((t - 0.74) / 0.22)          # pompa yorulur

    sc = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(sc)

    # depo kesiti
    tank = (190, 450, 1450, 1130)
    tx0, ty0, tx1, ty1 = tank
    d.rounded_rectangle(tank, 130, fill=(226, 232, 242, 255))
    surf = 530 + 500 * drain
    liq = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(liq)
    wave = [(x, surf + 14 * math.sin(x / 90 + t * 22)) for x in range(tx0, tx1 + 21, 20)]
    ld.polygon(wave + [(tx1, ty1), (tx0, ty1)], fill=FUEL)
    ld.line(wave, fill=FUEL_L, width=22)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle(tank, 130, fill=255)
    sc.paste(liq, (0, 0), Image.composite(liq.getchannel("A"), Image.new("L", (W, H), 0), mask))
    d = ImageDraw.Draw(sc)
    d.rounded_rectangle(tank, 130, outline=OL, width=22)

    # yakıt borusu + akan damlalar
    px = 820 + 7 * tired * math.sin(t * 150)          # yorgun pompa titrer
    pipe = [(820, 640), (820, 330), (1010, 330), (1010, 0)]
    d.line(pipe, fill=OL, width=80, joint="curve")
    d.line(pipe, fill=METAL, width=50, joint="curve")
    flow = 9 * t - 5 * max(0.0, t - 0.72)             # yorulunca akış yavaşlar
    for i in range(3):
        s = ((flow + i / 3) % 1.0) * 610
        if s < 310:
            x, y = 820, 640 - s
        elif s < 500:
            x, y = 820 + (s - 310), 330
        else:
            x, y = 1010, 330 - (s - 500)
        ell(d, x, y, 19, 19, fill=FUEL, outline=OL, width=6)

    # serinlik dalgaları (yakıt pompayı sararken)
    cool = 1 - _e((drain - 0.25) / 0.45)
    if cool > 0.02:
        for side in (-1, 1):
            for k in range(3):
                y = 740 + k * 120
                x = px + side * (235 + 25 * ((t * 7 + k / 3) % 1.0))
                pts = [(x + side * (j * 14), y + 22 * math.sin(j * 1.1)) for j in range(9)]
                d.line(pts, fill=_mix(FUEL, WHITE, cool), width=24, joint="curve")

    # pompa
    body = _mix(_mix(COOL, RED, heat), (170, 75, 95, 255), tired)
    sag = 25 * tired
    d.rounded_rectangle((px - 90, 1030, px + 90, 1095), 24, fill=METAL, outline=OL, width=12)   # süzgeç
    d.rounded_rectangle((px - 170, 620 + sag, px + 170, 1040), 110, fill=body, outline=OL, width=18)
    d.rounded_rectangle((px - 110, 600 + sag, px + 110, 675 + sag), 26, fill=METAL, outline=OL, width=14)
    ey = 790 + sag
    for side in (-1, 1):
        ex = px + side * 68
        if tired > 0.5:                                # kapanan göz + düşük kaş
            d.line((ex - 34, ey - side * 10, ex + 34, ey + side * 10), fill=OL, width=18)
            d.line((ex - 40, ey - 45 - side * 16, ex + 40, ey - 45 + side * 16), fill=OL, width=14)
        else:
            ell(d, ex, ey, 24, 30 - 8 * heat, fill=OL)
            ell(d, ex + 7, ey - 9, 7, 7, fill=WHITE)
    my = 895 + sag
    if tired > 0.5:                                    # dili dışarıda soluyor
        ell(d, px, my + 10, 58, 45, fill=(120, 30, 45, 255), outline=OL, width=12)
        d.rounded_rectangle((px - 28, my + 18, px + 28, my + 90), 28, fill=(245, 130, 150, 255), outline=OL, width=10)
    elif heat > 0.4:
        d.line([(px - 70 + j * 20, my + 12 * math.sin(j * 1.6)) for j in range(8)], fill=OL, width=16, joint="curve")
    else:
        d.arc((px - 65, my - 70, px + 65, my + 25), 25, 155, fill=OL, width=18)

    # ısı dalgaları + ter
    if heat > 0.05:
        for dx, top in ((-245, 660), (235, 640), (330, 700)):
            ln = 190 * heat
            pts = [(px + dx + 26 * math.sin(j * 0.9 + t * 30), top + 130 - ln * j / 12) for j in range(13)]
            d.line(pts, fill=OL, width=38, joint="curve")
            d.line(pts, fill=RED, width=20, joint="curve")
        q = (t * 6) % 1.0
        _drop(d, px - 215, 860 + 80 * q, 30 * heat, BLUE)
        _drop(d, px + 220, 880 + 80 * ((q + 0.5) % 1.0), 34 * tired, BLUE)
    if tired > 0.1:                                    # duman
        for i in range(3):
            q = (t * 4 + i / 3) % 1.0
            r = (28 + 38 * q) * tired
            ell(d, px - 150 - 90 * q, 590 - 150 * q, r, r * 0.85, fill=(150, 150, 165, 255), outline=OL, width=10)

    _car(d, 1 - 0.9 * drain)

    # termometre
    cx = 1620
    d.rounded_rectangle((cx - 55, 450, cx + 55, 1030), 55, fill=WHITE, outline=OL, width=16)
    hot = _mix(BLUE, RED, heat)
    top = 900 - 380 * (0.08 + 0.64 * heat + 0.28 * tired)
    ell(d, cx, 1040, 92, 92, fill=hot, outline=OL, width=16)
    d.rounded_rectangle((cx - 27, top, cx + 27, 1010), 27, fill=hot)
    for y in range(540, 900, 80):
        d.line((cx - 55, y, cx - 18, y), fill=OL, width=10)

    # durum etiketi
    if t < 0.42:
        lab, col = "YAKIT SOĞUTUYO", OL
    elif t < 0.78:
        lab, col = "DİPTE: ISINIYO", RED
    else:
        lab, col = "POMPA YORULDU", RED
    f = font(84)
    tw = f.getlength(lab)
    rx = W - 70
    d.rounded_rectangle((rx - tw - 90, 70, rx, 220), 60, fill=CARD, outline=OL, width=14)
    d.text((rx - 45 - tw / 2, 145), lab, font=f, fill=col, anchor="mm")

    # yuvarlak köşeli pencere
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.paste(sc, (0, 0), m)
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
