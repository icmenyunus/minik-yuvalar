"""Canlı sahne: deri kesiti — cımbız beyaz teli tekrar tekrar yolar, deri kızarır, kök zarar görür ve tel bir daha çıkmaz."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
SK = 690                                   # deri yüzeyi
RY = 990                                   # kök merkezi
FX = 1000                                  # yolunan telin yeri
TIP = 450                                 # tel ucu
CYC = 0.24                                 # bir yolma turu (3 tur)
CARD = (250, 246, 240, 255)
SILVER = (195, 204, 220, 255)
RED = (228, 55, 55, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, p):
    return tuple(int(a[i] + (b[i] - a[i]) * p) for i in range(3)) + (255,)


def _line(d, pts, col, w):
    for p in pts:
        ell(d, *p, w / 2, w / 2, fill=col)


def _hair(d, x, y0, y1, fill, w):
    """y0 (kök) → y1 (uç) arası hafif kıvrık tel"""
    pts = []
    for i in range(221):
        y = y0 + (y1 - y0) * i / 220
        u = max(0.0, (SK - y) / 360)
        pts.append((x + 45 * u * u, y))
    _line(d, pts, OL, w + 22)
    _line(d, pts, fill, w)


def _tweezers(d, gx, gy, gap):
    """sağ üstten gelen cımbız; (gx, gy) = uçların kavradığı nokta"""
    ux, uy = 0.64, -0.77                   # sapa doğru yön
    nx, ny = 0.77, 0.64

    def p(s, o):
        s = s * 0.7 if s > 0 else s        # sap kısa: pencereye sığsın
        return (gx + ux * s + nx * o, gy + uy * s + ny * o)

    for side in (-1, 1):
        g = side * gap
        d.polygon([p(-20, g + side * 4), p(-20, g + side * 26), p(170, side * (gap * .7 + 62)),
                   p(520, side * 58), p(520, side * 12), p(170, side * (gap * .7 + 24))],
                  fill=SILVER, outline=OL, width=12)
    d.polygon([p(490, -62), p(600, -40), p(600, 40), p(490, 62)], fill=(70, 160, 235, 255), outline=OL, width=12)


def sac_beyazini_koparinca_c_s3(t=1.0):
    t = min(1.0, max(0.0, t))
    irr = _e((t - 0.14) / 0.56)            # tahriş (kızarıklık) birikir
    dmg = _e((t - 0.56) / 0.26)            # kök zarar görür
    seal = _e((t - 0.76) / 0.14)           # delik kapanır

    im = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, SK, W, H), fill=(246, 196, 160, 255))
    d.rectangle((0, 1115, W, H), fill=(236, 170, 135, 255))

    if irr > 0:                            # deride yayılan kızarıklık
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for k in range(6, 0, -1):
            r = (180 + 330 * irr) * (0.4 + 0.1 * k)
            ell(gd, FX, SK + 70, r, r * 0.55, fill=(232, 45, 45, int(48 * irr)))
        g.paste((0, 0, 0, 0), (0, 0, W, SK))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)

    # kabaran deri yüzeyi
    bump = 62 * irr * (1 - 0.45 * seal)
    top = [(x, SK - bump * math.exp(-((x - FX) / 190.0) ** 2)) for x in range(0, W + 1, 10)]
    d.polygon(top + [(W, SK + 6), (0, SK + 6)], fill=_mix((246, 196, 160), (236, 110, 100), irr))
    d.line(top, fill=OL, width=14, joint="curve")
    mouth = SK - bump                      # delik ağzı

    for x in (280, 1550):                  # sağlam komşu kökler
        d.polygon([(x - 50, SK), (x + 50, SK), (x + 64, RY), (x - 64, RY)], fill=(222, 150, 118, 255), outline=OL, width=10)
        ell(d, x, RY + 10, 96, 86, fill=(214, 100, 105, 255), outline=OL, width=14)
        _hair(d, x, RY - 10, 450, (78, 50, 34, 255), 30)

    # yolunan telin kanalı ve kökü
    mw = 56 * (1 - seal)
    ch = _mix((222, 150, 118), (190, 105, 100), dmg)
    if mw > 3:
        d.polygon([(FX - mw, mouth), (FX + mw, mouth), (FX + 72, RY), (FX - 72, RY)], fill=ch, outline=OL, width=10)
    else:
        d.polygon([(FX, SK + 70), (FX + 66, RY), (FX - 66, RY)], fill=ch, outline=OL, width=10)
    rx, ry = 112 - 38 * dmg, 100 - 40 * dmg
    ell(d, FX, RY + 10, rx, ry, fill=_mix((214, 100, 105), (135, 112, 122), dmg), outline=OL, width=14)
    if dmg > 0.25:                         # kökte çatlak
        c = min(1.0, (dmg - 0.25) / 0.6)
        crack = [(FX - 8, RY + 10 - ry), (FX + 22, RY - 22), (FX - 18, RY + 8), (FX + 14, RY + 38), (FX - 4, RY + 10 + ry)]
        d.line(crack[:2 + int(round(3 * c))], fill=OL, width=14, joint="curve")

    # yolma turları
    k = int(t / CYC)
    if k < 3:
        u = t / CYC - k
        grow = 1.0 if k == 0 else _e(u / 0.3)          # yeni tel uzar
        pull = _e((u - 0.46) / 0.34)
        lift = 250 * pull
        width = (36, 30, 24)[k]                        # her turda incelir
        tip = RY - 80 + (TIP - RY + 80) * grow
        _hair(d, FX, RY - 10 - lift, tip - lift, WHITE, width)
        if pull > 0.05:                                # sökülen kök ucu
            ell(d, FX, RY - 6 - lift, 30, 38, fill=WHITE, outline=OL, width=10)
        gy = TIP + 50
        gx = FX + 45 * ((SK - gy) / 360) ** 2
        come = _e(u / 0.4)
        away = _e((u - 0.84) / 0.16)
        off = 190 * (1 - come) + 90 * away
        gap = 46 * (1 - _e((u - 0.36) / 0.1))
        _tweezers(d, gx + off * 0.64, gy - lift - off * 0.77, gap)
        if 0.46 < u < 0.8:                             # acı çizgileri
            r = 100 + 50 * pull
            for a in (150, 180, 210, 330, 0, 30):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                d.line((FX + ca * r, mouth - 20 + sa * r * .7, FX + ca * (r + 70), mouth - 20 + sa * (r + 70) * .7), fill=RED, width=18)
    else:
        away = _e((t - 3 * CYC) / 0.14)                # cımbız son teli alıp gider
        if away < 1:
            lift = 250 + 700 * away
            gy = TIP + 50
            _hair(d, FX + 500 * away, RY - 10 - lift, TIP - lift, WHITE, 24)
            _tweezers(d, FX + 4 + 500 * away, gy - lift, 0)
        a = _e((t - 0.86) / 0.1)                       # çıkmayan telin izi
        if a > 0:
            y = mouth - 24
            while y > mouth - 24 - 270 * a:
                x = FX + 45 * ((SK - y) / 360) ** 2
                d.line((x, y, x + 2, y - 32), fill=(95, 110, 135, 255), width=20)
                y -= 62
            r = 72 * a
            cx, cy = FX + 20, 290
            ell(d, cx, cy, r + 26, r + 26, fill=CARD, outline=OL, width=12)
            for s in (-1, 1):
                d.line((cx - r * .65, cy - s * r * .65, cx + r * .65, cy + s * r * .65), fill=RED, width=30)

    if t >= 0.18:                          # en fazla iki etiket: tahriş → sonuç
        lab, col = ("DERİ TAHRİŞ", (255, 190, 180, 255)) if t < 0.8 else ("TEL ÇIKMAYABİLİR", (255, 215, 60, 255))
        f = font(76)
        tw = f.getlength(lab)
        d.rounded_rectangle((70, 70, 70 + tw + 90, 210), 66, fill=col, outline=OL, width=12)
        d.text((115 + tw / 2, 140), lab, font=f, fill=OL, anchor="mm")

    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    win = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    win.paste(im, (0, 0), msk)
    ImageDraw.Draw(win).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(win)
