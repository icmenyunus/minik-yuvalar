"""Canlı sahne: mutfakta elle taşınan buhar tüten sıcak tencere buzdolabına konur, dolabın içi ısınıp kızarır."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _pot(d, cx, cy, s=1.0):
    """cy = tencere tabanı."""
    w, h = 190 * s, 190 * s
    d.rounded_rectangle((cx - w - 70 * s, cy - h * 0.8, cx - w + 10, cy - h * 0.6), 14, fill=(150, 156, 170, 255), outline=OL, width=10)
    d.rounded_rectangle((cx + w - 10, cy - h * 0.8, cx + w + 70 * s, cy - h * 0.6), 14, fill=(150, 156, 170, 255), outline=OL, width=10)
    d.rounded_rectangle((cx - w, cy - h, cx + w, cy), 30, fill=(214, 66, 60, 255), outline=OL, width=14)
    d.rounded_rectangle((cx - w - 14, cy - h - 30, cx + w + 14, cy - h + 20), 20, fill=(236, 238, 245, 255), outline=OL, width=12)
    d.rounded_rectangle((cx - w + 40, cy - h + 50, cx - w + 70, cy - 40), 14, fill=(255, 255, 255, 110))


def _steam(d, cx, top, amt, ph):
    for k, dx in enumerate((-90, 0, 90)):
        pts = []
        for i in range(14):
            pts.append((cx + dx + math.sin(i * 0.7 + ph + k) * 18, top - i * 22 * amt))
        d.line(pts, fill=(190, 205, 220, 255), width=18, joint="curve")


def sicak_yemegi_buzdolabina_kanca(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(255, 236, 190, 255), outline=OL, width=16)
    d.rectangle((24, 1020, W - 24, H - 40), fill=(226, 190, 140, 255))
    d.line((24, 1020, W - 24, 1020), fill=OL, width=10)
    # tezgah
    d.rectangle((24, 800, 700, 1020), fill=(150, 110, 80, 255), outline=OL, width=12)
    d.rectangle((24, 770, 700, 820), fill=(235, 225, 210, 255), outline=OL, width=12)
    # buzdolabı
    fx0, fx1, fy0, fy1 = 1000, 1620, 130, 1020
    d.rounded_rectangle((fx0, fy0, fx1, fy1), 40, fill=(235, 242, 250, 255), outline=OL, width=16)
    ix0, ix1 = fx0 + 60, fx1 - 50
    d.rounded_rectangle((ix0, fy0 + 50, ix1, fy1 - 50), 24, fill=(206, 232, 248, 255), outline=OL, width=12)
    sh1, sh2 = 640, 880
    for y in (sh1, sh2):
        d.rectangle((ix0 + 6, y, ix1 - 6, y + 22), fill=(180, 200, 215, 255), outline=OL, width=8)
    d.rounded_rectangle((ix0 + 60, sh2 - 150, ix0 + 170, sh2), 14, fill=(255, 255, 255, 255), outline=OL, width=10)
    d.polygon([(ix0 + 60, sh2 - 150), (ix0 + 170, sh2 - 150), (ix0 + 150, sh2 - 190), (ix0 + 80, sh2 - 190)], fill=(70, 160, 235, 255), outline=OL)
    ell(d, ix0 + 290, sh2 - 55, 55, 55, fill=(232, 70, 60, 255), outline=OL, width=10)
    ell(d, ix0 + 410, sh2 - 45, 45, 45, fill=(250, 220, 90, 255), outline=OL, width=10)
    ell(d, ix0 + 230, sh1 - 55, 55, 55, fill=(80, 190, 120, 255), outline=OL, width=10)
    # açık kapı
    d.polygon([(fx0 + 8, fy0 + 40), (fx0 - 90, fy0 + 90), (fx0 - 90, fy1 - 60), (fx0 + 8, fy1 - 40)], fill=(220, 230, 242, 255), outline=OL)
    d.line((fx0 - 90, fy0 + 90, fx0 - 90, fy1 - 60), fill=OL, width=12)

    # hareket: tezgah -> kaldır -> dolaba
    a = _e(t / 0.3)
    b = _e((t - 0.3) / 0.4)
    c = _e((t - 0.7) / 0.3)
    sx, sy = 360, 770
    ex, ey = 1300, sh1
    px = sx + (ex - sx) * b
    py = sy + (ey - sy) * b - 120 * a * (1 - b) - 90 * math.sin(math.pi * b)
    sc = 1.0 - 0.2 * b

    heat = _e((t - 0.72) / 0.28)
    _pot(d, px, py, sc)
    hx = 190 * sc + 40
    for sgn in (-1, 1):
        ell(d, px + sgn * hx, py - 190 * sc * 0.7, 36, 36, fill=(247, 205, 165, 255), outline=OL, width=10)
    _steam(d, px, py - 230 * sc, 0.6 + 0.4 * (1 - c), t * 9)
    if heat > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle((ix0 + 6, fy0 + 56, ix1 - 6, fy1 - 56), 20, fill=(255, 60, 40, int(90 * heat)))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
        tx, ty = 1710, 300
        d.rounded_rectangle((tx - 22, ty, tx + 22, ty + 400), 22, fill=(255, 255, 255, 255), outline=OL, width=10)
        ell(d, tx, ty + 420, 48, 48, fill=(225, 50, 60, 255), outline=OL, width=10)
        hh = 40 + 320 * heat
        d.rounded_rectangle((tx - 10, ty + 400 - hh, tx + 10, ty + 420), 10, fill=(225, 50, 60, 255))
    f = font(78)
    lab = "SICAK TENCERE" if t < 0.7 else "DOLAP ISINDI"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 40, W / 2 + tw / 2 + 40, 150), 50, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2, 95), lab, font=f, fill=OL, anchor="mm")
    return down(im)
