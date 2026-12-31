"""Canlı sahne: kestirilmeyen çatallı uç yukarı ayrılıp kırılır, saç kısalır; arada uç aldırılan saç boyunu korur."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

HAIR = (150, 78, 36, 255)
SHINE = (214, 138, 72, 255)
CREAM = (250, 246, 240, 255)
RED = (225, 50, 60, 255)
GREEN = (50, 180, 100, 255)
W, H = 1800, 1200
TOP, END, TRIM = 270, 1040, 910
XS = (-130, 0, 130)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _lines(d, paths):
    """önce tüm konturlar, sonra dolgu: çatal tek parça görünür"""
    for wd, col in ((58, OL), (30, HAIR)):
        for p in paths:
            d.line(p, fill=col, width=wd, joint="curve")
            for x, y in (p[0], p[-1]):
                ell(d, x, y, wd / 2, wd / 2, fill=col)


def _hair(d, x, end, split):
    """tepeden end'e inen tel; alttaki split kadarı ikiye ayrık"""
    j = end - split
    paths = [[(x, TOP), (x, j)]]
    if split > 4:
        for s in (-1, 1):
            e = end - (18 if s > 0 else 0)
            paths.append([(x, j), (x + s * split * 0.13, j + (e - j) * 0.45), (x + s * min(58, split * 0.3), e)])
    _lines(d, paths)
    d.line((x - 4, TOP, x - 4, j - 10), fill=SHINE, width=8)


def _piece(im, x, y, length, p, turn, split):
    """kopan/kesilen parça: düşer, döner, solar"""
    if p <= 0 or p >= 1:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(lay)
    y0 = y + length / 2
    cy = y0 + max(0, 1060 - y0) * p * p                  # parça pencere içinde kalır
    cx = x + turn * 60 * p
    a = turn * 1.2 * p

    def rot(px, py):
        return (cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a))

    h = length / 2
    split = min(split, length)
    paths = [[rot(0, -h), rot(0, h - split)]]
    paths += [[rot(0, h - split), rot(s * min(58, split * 0.3), h)] for s in (-1, 1)]
    _lines(g, paths)
    lay.putalpha(lay.getchannel("A").point(lambda v: round(v * min(1.0, (1 - p) * 2.5))))
    im.alpha_composite(lay)


def _scissors(d, x, y, op):
    """uçları sağa bakan makas; x = bıçak ortası"""
    pink = (235, 70, 90, 255)
    for s in (-1, 1):
        d.line((x - 20, y, x - 120, y + s * 62), fill=OL, width=48)
        d.line((x - 20, y, x - 120, y + s * 62), fill=pink, width=24)
        ell(d, x - 145, y + s * 78, 52, 44, outline=OL, width=42)
        ell(d, x - 145, y + s * 78, 42, 34, outline=pink, width=22)
    for s in (-1, 1):
        d.polygon([(x - 40, y - 22), (x + 150, y + s * op), (x + 140, y + s * (op + 14)), (x - 40, y + 22)],
                  fill=(215, 222, 232, 255), outline=OL, width=10)
    ell(d, x - 26, y, 16, 16, fill=OL)


def saci_sik_kestirmek_daha_s3(t=1.0):
    t = min(1.0, max(0.0, t))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)
    d.line((W / 2, 40, W / 2, H - 40), fill=OL, width=14)

    for x in range(70, W - 100, 70):                     # başlangıç boyu çizgisi
        if not W / 2 - 60 < x + 20 < W / 2 + 40:
            d.line((x, END, x + 38, END), fill=(90, 110, 140, 255), width=12)

    lx, rx = 450, 1350
    falling = []
    # sol: çatal yukarı ilerler, iki kez kırılır
    for i, off in enumerate(XS):
        x, lag = lx + off, (0, 0.04, 0.02)[i]
        b1, b2 = 0.40 + lag, 0.66 + lag
        e1, e2 = (810, 850, 780)[i], (600, 670, 560)[i]
        if t < b1:
            end, split = END, 110 + (END - e1 - 110) * _e((t - 0.08) / (b1 - 0.08))
        elif t < b2:
            end, split = e1, (e1 - e2) * _e((t - b1 - 0.04) / (b2 - b1 - 0.04))
        else:
            end, split = e2, 100 * _e((t - b2 - 0.04) / 0.12)
        _hair(d, x, end, split)
        turn = (-1, 1, 1)[i]
        falling.append((x, e1, END - e1, (t - b1) / 0.3, turn, END - e1))
        falling.append((x, e2, e1 - e2, (t - b2) / 0.3, -turn, e1 - e2))

    # sağ: sadece çatallı uç alınır
    c = min(1.0, max(0.0, (t - 0.14) / 0.28))
    sx = 1000 + 620 * c
    for i, off in enumerate(XS):
        x = rx + off
        if c > 0 and sx + 120 > x:
            _hair(d, x, TRIM, 0)
            cut_t = 0.14 + 0.28 * max(0.0, x - 1120) / 620
            falling.append((x, TRIM, END - TRIM, (t - cut_t) / 0.3, (-1, 1, 1)[i], 90))
        else:
            _hair(d, x, END, 110)

    for f_ in falling:
        _piece(im, *f_)
    d = ImageDraw.Draw(im)

    for cx in (lx, rx):                                  # saç tutamının tepesi
        d.rounded_rectangle((cx - 230, 225, cx + 230, 320), 45, fill=(247, 205, 165, 255), outline=OL, width=16)

    if 0.08 < t < 0.46:
        _scissors(d, sx, TRIM, 6 + 44 * abs(math.sin(c * math.pi * 3)))

    f = font(74)
    for cx, lab in ((lx, "KESTİRMEZSEN"), (rx, "UÇ ALDIRIRSAN")):
        tw = f.getlength(lab)
        d.rounded_rectangle((cx - tw / 2 - 36, 55, cx + tw / 2 + 36, 185), 60, fill=CREAM, outline=OL, width=14)
        d.text((cx, 120), lab, font=f, fill=OL, anchor="mm")

    p = _e((t - 0.84) / 0.14)                            # sonuç işaretleri
    if p > 0:
        for cx, cy, r, col, ok in ((lx, 900, 100 * p, RED, False), (rx, 1105, 70 * p, GREEN, True)):
            ell(d, cx, cy, r, r, fill=col, outline=OL, width=min(14, max(1, int(r / 3))))
            k = r / 95
            wd = max(1, round(26 * k))
            if ok:
                d.line([(cx - 48 * k, cy), (cx - 12 * k, cy + 36 * k), (cx + 52 * k, cy - 34 * k)], fill=WHITE, width=wd, joint="curve")
            else:
                for s in (-1, 1):
                    d.line((cx - 40 * k, cy - s * 40 * k, cx + 40 * k, cy + s * 40 * k), fill=WHITE, width=wd)
    return down(im)
