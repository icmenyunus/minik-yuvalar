"""Canlı sahne: makas yıpranmış, çatallı uçları keser; saç daha dolgun, parlak ve canlı görünür."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font

SKIN = (247, 205, 165, 255)
CREAM = (250, 246, 240, 255)
DULL, LIVE = (132, 104, 88), (150, 78, 36)
DRY, GLOSS = (176, 150, 130), (255, 190, 110)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, p):
    return tuple(round(i + (j - i) * p) for i, j in zip(a, b)) + (255,)


def _star(d, x, y, r):
    if r < 6:
        return
    pts = []
    for k in range(8):
        a, q = k * math.pi / 4, r if k % 2 == 0 else r * 0.28
        pts.append((x + q * math.cos(a), y + q * math.sin(a)))
    d.polygon(pts, fill=(255, 244, 150, 255))
    d.line(pts + pts[:2], fill=OL, width=8, joint="curve")


def _scissors(d, x, y, snip):
    """uçları sağa bakan makas; x = bıçak ortası"""
    op = 8 + 40 * snip
    for s in (-1, 1):
        d.line((x - 20, y, x - 140, y + s * 75), fill=OL, width=54)
        d.line((x - 20, y, x - 140, y + s * 75), fill=(235, 70, 90, 255), width=28)
        ell(d, x - 170, y + s * 92, 62, 52, outline=OL, width=48)
        ell(d, x - 170, y + s * 92, 50, 40, outline=(235, 70, 90, 255), width=24)
    for s in (-1, 1):
        d.polygon([(x - 45, y - 24), (x + 160, y + s * op), (x + 150, y + s * op + s * 14), (x - 45, y + 24)],
                  fill=(215, 222, 232, 255), outline=OL, width=10)
    ell(d, x - 30, y, 18, 18, fill=OL)


def saci_sik_kestirmek_daha_s2(t=1.0):
    t = min(1.0, max(0.0, t))
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)

    c = min(1.0, max(0.0, (t - 0.18) / 0.42))      # kesim ilerlemesi
    full = _e((t - 0.6) / 0.24)                    # dolgunlaşma
    hair, shade = _mix(DULL, LIVE, full), _mix(DRY, GLOSS, full)

    hx, cut = 560, 860
    wid = 250 + 85 * full
    sx = 150 + 850 * c                             # makasın kestiği yer

    # gövde
    d.rounded_rectangle((hx - 230, 800, hx + 230, 1260), 150, fill=(70, 170, 160, 255), outline=OL, width=16)
    d.rectangle((0, H - 8, W, H), fill=(0, 0, 0, 0))
    d.line((60, H - 16, W - 60, H - 16), fill=OL, width=16)

    # yıpranmış uçlar: ince, seyrek, çatallı
    lens = (150, 205, 120, 225, 165, 110, 215, 140, 190, 125, 220, 155)
    for k, ln in enumerate(lens):
        x = hx - 225 + 450 * k / 11
        bend = (-1) ** k * 26
        p = [(x, cut - 20), (x + bend, cut + ln * 0.55), (x - bend * 0.4, cut + ln)]
        fall = 0.0
        if x < sx and c > 0:                       # kesilen parça düşer ve kaybolur
            fall = min(1.0, (sx - x) / 260 + max(0.0, t - 0.6) * 5)
        if fall >= 1:
            continue
        dy, dx = 260 * fall * fall, bend * 1.6 * fall
        q = [(px + dx, py + dy + (24 if fall else 0)) for px, py in p]
        a = round(255 * (1 - fall))
        col = _mix(DULL, DRY, 0.45)[:3] + (a,)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g = ImageDraw.Draw(lay)
        for w, fc in ((34, OL[:3] + (a,)), (16, col)):
            g.line(q, fill=fc, width=w, joint="curve")
            ex, ey = q[-1]
            for s in (-1, 1):
                g.line((q[1][0], q[1][1], ex + s * 34, ey - 6), fill=fc, width=w - 6)
        im.alpha_composite(lay)
    d = ImageDraw.Draw(im)

    # arka saç (kesim çizgisine kadar)
    d.rounded_rectangle((hx - wid, 250, hx + wid, cut + 6), 210, fill=hair, outline=OL, width=16)
    d.rectangle((hx - wid + 8, 560, hx + wid - 8, cut - 60), fill=hair)
    d.line((hx - wid + 7, 460, hx - wid + 7, cut - 60), fill=OL, width=16)
    d.line((hx + wid - 8, 460, hx + wid - 8, cut - 60), fill=OL, width=16)
    for s in (-1, 1):                              # tel çizgileri
        for off in (50, 105):
            x = hx + s * (wid - off)
            d.line([(x - s * 20, 470), (x + s * 8, 640), (x - s * 6, cut - 30)], fill=shade, width=16 + round(10 * full), joint="curve")

    # yüz
    d.rectangle((hx - 55, 690, hx + 55, 820), fill=SKIN, outline=OL, width=14)
    ell(d, hx, 550, 180, 200, fill=SKIN, outline=OL, width=16)
    d.chord((hx - 190, 320, hx + 190, 600), 180, 360, fill=hair)    # kakül
    d.arc((hx - 190, 320, hx + 190, 600), 180, 360, fill=OL, width=14)
    d.line([(hx - 188, 462), (hx - 60, 440), (hx + 40, 405), (hx + 188, 462)], fill=OL, width=14, joint="curve")
    for s in (-1, 1):
        ex = hx + s * 72
        if full > 0.6:
            d.arc((ex - 34, 525, ex + 34, 585), 200, 340, fill=OL, width=18)
        else:
            ell(d, ex, 545, 20, 24, fill=OL)
        if full > 0.05:
            ell(d, hx + s * 115, 620, 36 * full, 22 * full, fill=(245, 140, 130, 255))
    if full < 0.5:
        d.arc((hx - 55, 655, hx + 55, 715), 210, 330, fill=OL, width=14)
    else:
        d.chord((hx - 70, 590, hx + 70, 690), 15, 165, fill=(150, 40, 55, 255), outline=OL, width=12)

    if full > 0:                                   # parlaklık
        a = round(255 * full)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g = ImageDraw.Draw(lay)
        g.arc((hx - 230, 280, hx + 230, 620), 215, 265, fill=(255, 225, 170, a), width=34)
        g.arc((hx - 230, 280, hx + 230, 620), 280, 298, fill=(255, 225, 170, a), width=34)
        im.alpha_composite(lay)
        d = ImageDraw.Draw(im)

    # büyüteç: uçların yakın planı
    mx, my, r = 1340, 670, 350
    mcut = 730
    lens_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(lens_im)
    ell(g, mx, my, r, r, fill=CREAM)
    msx = mx - 370 + 740 * c
    for i in range(4):
        x = mx - 195 + 130 * i
        half = 30 + 29 * full
        g.rectangle((x - half, my - r - 20, x + half, mcut), fill=hair, outline=OL, width=14)
        g.line((x - half * 0.4, my - r, x - half * 0.4, mcut - 40), fill=shade, width=12 + round(12 * full))
        fall = 0.0
        if x < msx and c > 0:
            fall = min(1.0, (msx - x) / 220 + max(0.0, t - 0.6) * 5)
        if fall < 1:                               # çatallı uç
            y = mcut - 6 + 420 * fall * fall + (26 if fall else 0)
            forks = ([(x - 8, y), (x - 40, y + 80), (x - 70, y + 150 + 22 * (i % 2))],
                     [(x + 6, y), (x + 26, y + 90), (x + 62, y + 180 - 34 * (i % 2))],
                     [(x, y), (x - 4, y + 70), (x + 8, y + 112)])
            for w, fc in ((34, OL), (16, _mix(DULL, DRY, 0.45))):
                for fk in forks:
                    g.line(fk, fill=fc, width=w, joint="curve")
    mask = Image.new("L", (W, H), 0)
    ell(ImageDraw.Draw(mask), mx, my, r, r, fill=255)
    ky = cut + 30 - 75 * _e((c - 0.7) / 0.3)       # işaret halkası kesimden sonra yeni uçlara çıkar
    d.line((hx + 200, ky + 8, mx - r + 60, my + 190), fill=OL, width=12)
    ell(d, hx + 160, ky, 44, 44, outline=OL, width=12)
    im.paste(lens_im, (0, 0), mask)
    d = ImageDraw.Draw(im)
    ell(d, mx, my, r + 12, r + 12, outline=OL, width=30)

    if 0 < c < 1:                                  # makaslar
        snip = abs(math.sin(c * math.pi * 6))
        _scissors(d, sx, cut + 55, snip)
        _scissors(d, msx, mcut + 30, snip)

    for x, y, rr, st in ((170, 330, 75, 0.66), (950, 300, 60, 0.72), (150, 700, 55, 0.8),
                         (940, 720, 62, 0.76), (1660, 320, 70, 0.84), (1090, 320, 48, 0.88)):
        _star(d, x, y, rr * _e((t - st) / 0.1))

    lab, bg = ("YIPRANMIŞ UÇLAR", CREAM) if t < 0.66 else ("DOLGUN VE CANLI", (255, 214, 70, 255))
    f = font(90)
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 50, W / 2 + tw / 2 + 50, 200), 70, fill=bg, outline=OL, width=14)
    d.text((W / 2, 125), lab, font=f, fill=OL, anchor="mm")
    return down(im)
