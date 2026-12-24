"""Canlı sahne: saçlı deri kesiti — her telin kökü ayrı; beyaz tel koparılır, aynı kökten yine beyaz tel çıkar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
SK = 640                                   # deri yüzeyi
RY = 970                                   # kök merkezi
DARK = (78, 50, 34, 255)
CARD = (250, 246, 240, 255)
STEEL = (205, 212, 225, 255)
GLOW = (255, 215, 60, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _hair(d, pts, col, w=34):
    for c, width in ((OL, w + 22), (col, w)):
        d.line(pts, fill=c, width=width, joint="curve")
        for p in (pts[0], pts[-1]):
            ell(d, *p, width / 2, width / 2, fill=c)


def _shape(x, top, bottom=RY):
    """kökten (bottom) uca (top) hafif kıvrık tel"""
    pts = []
    for i in range(25):
        y = bottom + (top - bottom) * i / 24
        u = max(0.0, (SK - y) / 360)
        pts.append((x + 55 * u * u, y))
    return pts


def sac_beyazini_koparinca_c_s1(t=1.0):
    im = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, SK, W, H), fill=(246, 196, 160, 255))
    d.rectangle((0, 1090, W, H), fill=(236, 170, 135, 255))
    d.line((0, SK, W, SK), fill=OL, width=14)

    xs = (380, 900, 1420)
    for x in xs:                               # kanal + kök (her tele ayrı)
        d.polygon([(x - 62, SK), (x + 62, SK), (x + 80, RY), (x - 80, RY)], fill=(222, 150, 118, 255), outline=OL, width=10)
        ell(d, x, RY + 10, 112, 100, fill=(214, 100, 105, 255), outline=OL, width=14)
    for x in (xs[0], xs[2]):                   # koyu tellerin kökünde boya
        for dx, dy in ((-60, 15), (-30, 55), (25, 60), (62, 20), (0, 30)):
            ell(d, x + dx, RY + dy, 18, 18, fill=DARK, outline=OL, width=5)

    for k, x in enumerate(xs):                 # başta kökler sırayla parlar
        s = (t - 0.02 - k * 0.07) / 0.14
        if 0 < s < 1:
            g = math.sin(math.pi * s)
            ell(d, x, RY + 10, 125 + 25 * g, 112 + 25 * g, outline=GLOW, width=int(10 + 14 * g))
    if t < 0.02:
        for x in xs:
            ell(d, x, RY + 10, 135, 122, outline=GLOW, width=16)

    _hair(d, _shape(xs[0], 270), DARK)
    _hair(d, _shape(xs[2], 290), DARK)

    pull = _e((t - 0.34) / 0.20)               # tel çekilip deriden çıkar
    away = _e((t - 0.62) / 0.16)               # cımbız teli götürür
    reach = _e((t - 0.14) / 0.17)              # cımbız yaklaşır

    ang = math.radians(68) * pull              # çıkan tel yana yatar
    bx = xs[1] + 210 * pull + 900 * away
    by = RY - 420 * pull - 80 * away

    def moved(p):
        dx, dy = p[0] - xs[1], p[1] - RY
        return (bx + dx * math.cos(ang) - dy * math.sin(ang), by + dx * math.sin(ang) + dy * math.cos(ang))

    pts = [moved(p) for p in _shape(xs[1], 280)]
    gx = pts[17][0] + 560 * (1 - reach)        # tutma noktası
    gy = pts[17][1] - 90 * (1 - reach)

    if away < 1:
        _hair(d, pts, WHITE)
        if pull > 0:                           # kopan ucu
            ell(d, *pts[0], 32, 42, fill=(250, 225, 190, 255), outline=OL, width=10)

    grow = _e((t - 0.62) / 0.32)               # aynı kökten yeni beyaz tel
    if grow > 0:
        _hair(d, _shape(xs[1], RY - 20 - (RY - 300) * grow), WHITE)
    if t > 0.55:                               # kök yerinde: parlar
        g = 0.5 + 0.5 * math.sin((t - 0.55) * 28)
        ell(d, xs[1], RY + 10, 132 + 16 * g, 118 + 16 * g, outline=GLOW, width=18)

    if 0 < reach and away < 1:                 # cımbız
        for off in (-1, 1):
            arm = [(gx - 8, gy + off * 24), (gx + 180, gy + off * 70), (gx + 520, gy - 20 + off * 22)]
            d.line(arm, fill=OL, width=56, joint="curve")
            d.line(arm, fill=STEEL, width=30, joint="curve")
            ell(d, gx - 6, gy + off * 24, 24, 20, fill=STEEL, outline=OL, width=9)
        ell(d, gx + 525, gy - 20, 45, 45, fill=STEEL, outline=OL, width=12)

    if t > 0.9:                                # sonuç parıltısı
        a = _e((t - 0.9) / 0.1)
        for sx, sy in ((760, 330), (1120, 420), (770, 520)):
            r = 55 * a
            d.polygon([(sx, sy - r), (sx + r * .28, sy - r * .28), (sx + r, sy), (sx + r * .28, sy + r * .28),
                       (sx, sy + r), (sx - r * .28, sy + r * .28), (sx - r, sy), (sx - r * .28, sy - r * .28)],
                      fill=GLOW, outline=OL, width=6)

    lab = "HER TELE AYRI KÖK" if t < 0.62 else "YİNE BEYAZ!"
    f = font(84)
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 45, 55, W / 2 + tw / 2 + 45, 195), 60, fill=CARD, outline=OL, width=12)
    d.text((W / 2, 125), lab, font=f, fill=OL, anchor="mm")

    # yuvarlak pencere: köşeleri kırp, kontur çiz
    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    win = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    win.paste(im, (0, 0), msk)
    ImageDraw.Draw(win).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(win)
