"""Canlı sahne: aynada yanaktaki sivilce iki parmakla sıkılır, patlar, geriye kızarık bir iz kalır."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


SKIN = (247, 205, 165, 255)


def _finger(d, tip, base):
    """tip -> base yönünde kalın, konturlu, tırnaklı parmak"""
    for r, col in ((86, OL), (72, (238, 184, 142, 255))):
        d.line((tip, base), fill=col, width=r * 2)
        for p in (tip, base):
            ell(d, p[0], p[1], r, r, fill=col)
    dx, dy = base[0] - tip[0], base[1] - tip[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    a = (tip[0] + ux * 5, tip[1] + uy * 5)
    b = (tip[0] + ux * 80, tip[1] + uy * 80)
    for r, col in ((42, OL), (32, (255, 222, 205, 255))):      # tırnak
        d.line((a, b), fill=col, width=r * 2)
        for p in (a, b):
            ell(d, p[0], p[1], r, r, fill=col)
    for k in (210, 245):                                       # boğum çizgisi
        cx, cy = tip[0] + ux * k, tip[1] + uy * k
        d.line((cx - uy * 40, cy + ux * 40, cx + uy * 40, cy - ux * 40), fill=OL, width=9)


def sivilceyi_sikmak_iz_bira_kanca(t=1.0):
    """Aynada sivilce sıkma anı ve kalan iz."""
    t = min(1.0, max(0.0, t))
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (178, 222, 238, 255))       # banyo / ayna
    d = ImageDraw.Draw(im)
    for x in (200, 1620):                                      # ayna parıltısı
        d.line((x - 110, 480, x + 70, 300), fill=(228, 245, 252, 255), width=44)
        d.line((x - 60, 570, x + 40, 470), fill=(228, 245, 252, 255), width=26)

    near = _e(t / 0.20)                                        # parmaklar yaklaşır
    squeeze = _e((t - 0.18) / 0.28)                            # sıkar
    leave = _e((t - 0.72) / 0.18)                              # çekilir
    mark = _e((t - 0.70) / 0.30)                               # iz büyür
    popped = t >= 0.56

    # yüz (yakın plan)
    cx = 860
    for ex in (cx - 560, cx + 560):
        ell(d, ex, 660, 90, 130, fill=SKIN, outline=OL, width=16)
    ell(d, cx, 800, 560, 640, fill=SKIN, outline=OL, width=16)
    d.chord((cx - 560, 160, cx + 560, 640), 180, 360, fill=(120, 76, 46, 255), outline=OL, width=16)  # saç
    pain = squeeze > 0.2 and t < 0.75
    for ex in (cx - 230, cx + 170):
        if pain:                                               # acıyla kısılmış göz
            s = 1 if ex < cx else -1
            d.line([(ex - 50 * s, 470), (ex + 40 * s, 510), (ex - 50 * s, 550)], fill=OL, width=22, joint="curve")
        else:
            ell(d, ex, 510, 36, 44, fill=OL)
            ell(d, ex + 12, 494, 11, 11, fill=WHITE)
        sad = 36 * mark
        inner = 1 if ex < cx else -1
        d.line((ex - 70 * inner, 425, ex + 70 * inner, 425 - sad), fill=OL, width=22)
    d.line([(cx - 30, 560), (cx - 80, 700), (cx - 10, 715)], fill=OL, width=14, joint="curve")  # burun
    mx, my = cx - 190, 920
    if pain:
        d.rounded_rectangle((mx - 100, my - 36, mx + 100, my + 36), 30, fill=WHITE, outline=OL, width=14)
        d.line((mx - 96, my, mx + 96, my), fill=OL, width=8)
    elif mark > 0.3:
        d.arc((mx - 100, my - 10, mx + 100, my + 130), 210, 330, fill=OL, width=18)
    else:
        d.arc((mx - 100, my - 100, mx + 100, my + 30), 40, 140, fill=OL, width=18)

    # sivilce / iz
    px, py = 1140, 750
    red = max(0.6 * squeeze, mark)
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    for k in range(6, 0, -1):
        ell(hd, px, py, 100 + 18 * k * (0.4 + red), 90 + 14 * k * (0.4 + red), fill=(232, 60, 60, int(20 + 30 * red)))
    im.alpha_composite(halo)
    d = ImageDraw.Draw(im)
    if not popped:
        ry = 80 + 30 * squeeze
        ell(d, px, py, 92 - 40 * squeeze, ry, fill=(232, 90, 85, 255), outline=OL, width=13)
        hr = 26 + 20 * squeeze
        ell(d, px, py - 14 - 24 * squeeze, hr, hr, fill=(255, 236, 140, 255), outline=OL, width=9)
    else:
        g = 0.8 + 0.3 * mark
        pts = []
        for k in range(24):                                    # düzensiz yara
            a = k * math.tau / 24
            w = 1 + 0.14 * math.sin(3 * a + 1) + 0.07 * math.sin(7 * a)
            pts.append((px + math.cos(a) * 92 * g * w, py + math.sin(a) * 82 * g * w))
        d.polygon(pts, fill=(176, 52, 62, 255))
        d.line(pts + pts[:2], fill=OL, width=13, joint="curve")
        ell(d, px + 4, py + 6, 36 * g, 30 * g, fill=(104, 30, 44, 255))
        ell(d, px - 30, py - 30, 15, 11, fill=(255, 190, 180, 255))

    # parmaklar
    if t < 0.90:
        gap = 290 - 150 * near - 48 * squeeze + 420 * leave
        drop = 40 * (1 - near) + 300 * leave
        for s in (-1, 1):
            tip = (px + s * gap, py + 20 + drop)
            _finger(d, tip, (tip[0] + s * 210, tip[1] + 600))

    # patlama sıçraması
    sp = (t - 0.56) / 0.22
    if 0 <= sp < 1:
        r = 150 + 170 * _e(sp)
        for ang, sz in ((-160, 30), (-125, 46), (-90, 56), (-55, 44), (-20, 32)):
            a = math.radians(ang)
            x, y = px + math.cos(a) * r, py + math.sin(a) * r
            d.line((px + math.cos(a) * 115, py + math.sin(a) * 115, x, y), fill=OL, width=14)
            ell(d, x, y, sz, sz, fill=(255, 236, 140, 255), outline=OL, width=10)

    lab = "SIKIYO" if t < 0.80 else "İZ KALDI"
    f = font(90)
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 50, W / 2 + tw / 2 + 50, 200), 60, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.text((W / 2, 125), lab, font=f, fill=(205, 40, 50, 255) if t >= 0.80 else OL, anchor="mm")

    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(out)
