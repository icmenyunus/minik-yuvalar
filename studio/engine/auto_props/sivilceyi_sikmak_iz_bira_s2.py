"""Canlı sahne: deri kesiti — beyaz uç çıkar, iş bitti sanılır; içeride hasar kalır, yerinde leke ve çukur oluşur."""
import math
from PIL import Image, ImageChops, ImageDraw
from art import OL, WHITE, ell, down, font

PUS = (255, 221, 80, 255)
WALL = (214, 92, 104, 255)
SKIN = (246, 196, 160, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return a + (b - a) * k


def _finger(d, tip, side):
    """side: -1 soldan, +1 sağdan gelen parmak"""
    x, y = tip
    end = (x + side * 620, y - 430)
    for r, col in ((112, OL), (96, (250, 205, 170, 255))):
        d.line((tip, end), fill=col, width=r * 2)
        ell(d, x, y, r, r, fill=col)
        ell(d, end[0], end[1], r, r, fill=col)
    ell(d, x + side * 90, y - 112, 62, 40, fill=(255, 228, 220, 255), outline=OL, width=10)


def sivilceyi_sikmak_iz_bira_s2(t=1.0):
    W, H = 1800, 1200
    cx, base = 900, 500
    im = Image.new("RGBA", (W, H), (196, 228, 246, 255))

    pop = _e((t - 0.08) / 0.20)            # beyaz uç fırlar
    lift = _e((t - 0.18) / 0.15)           # parmaklar çekilir
    see = _e((t - 0.42) / 0.18)            # içerideki hasar görünür
    scar = _e((t - 0.70) / 0.25)           # leke + çukur

    bump = _mix(_mix(170, 55, pop), 0, scar)
    pit = 150 * scar

    def surf(x):
        return base - bump * math.exp(-((x - cx) / 230) ** 2) + pit * math.exp(-((x - cx) / 160) ** 4)

    top = [(x, surf(x)) for x in range(0, W + 1, 10)]
    skin = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s = ImageDraw.Draw(skin)
    s.polygon(top + [(W, H), (0, H)], fill=SKIN)
    s.rectangle((0, 930, W, H), fill=(236, 170, 135, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    red = _mix(0.5 + 0.5 * see, 0.45, scar)
    for k in range(8, 0, -1):
        ell(gd, cx, 700, 500 * k / 8 + 60, 270 * k / 8 + 40, fill=(232, 50, 55, int(34 * red)))
    glow.putalpha(ImageChops.multiply(glow.getchannel("A"), skin.getchannel("A")))
    skin.alpha_composite(glow)
    im.alpha_composite(skin)
    d = ImageDraw.Draw(im)

    # içerideki yırtık kese (hasar)
    ytop = surf(cx)
    cy = _mix(710, 790, scar)
    sx = _mix(1.0, 0.8, scar)
    sy = _mix(1.0, 0.55, scar)
    jag = (1.0, .92, 1.12, .84, 1.3, .9, 1.04, .82, 1.24, .95, 1.1, .8, 1.32, .9, 1.02, .86, 1.2, .94)
    n = len(jag)
    hole = []
    for i, j in enumerate(jag):
        a = 2 * math.pi * i / n
        j = _mix(1 + (j - 1) * 0.3, j, max(pop * 0.4, see))
        hole.append((cx + 185 * sx * j * math.cos(a), cy + 135 * sy * j * math.sin(a)))
    neck = 46 * (1 - scar)
    if neck > 6:                                                   # boşalan kanal
        d.polygon([(cx - neck, ytop), (cx + neck, ytop), (cx + neck * 1.3, cy - 80), (cx - neck * 1.3, cy - 80)],
                  fill=(150, 50, 65, 255), outline=OL, width=12)
    d.polygon(hole, fill=(165, 52, 68, 255))
    d.line(hole + hole[:2], fill=OL, width=44, joint="curve")
    d.line(hole + hole[:2], fill=WALL, width=20, joint="curve")
    left = 1 - pop                                                 # kese dolu → boşalır, dipte artık kalır
    if left > 0.02:
        ell(d, cx, cy - 10, 140 * left, 100 * left, fill=PUS)
        if neck > 6:
            d.rectangle((cx - neck * 0.6, ytop + 10, cx + neck * 0.6, cy - 60), fill=PUS)
    for dx, dy, r in ((-75, 55, 34), (20, 75, 42), (95, 35, 26)):
        ell(d, cx + dx * sx, cy + dy * sy, r, r * 0.7, fill=PUS, outline=OL, width=8)

    # leke: çukurun üstünde kahverengi iz
    if scar > 0:
        st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        seg = [(x, surf(x) + 26) for x in range(cx - 230, cx + 231, 10)]
        sd.line(seg, fill=(128, 66, 48, int(255 * scar)), width=70, joint="curve")
        for x, y in (seg[0], seg[-1]):
            ell(sd, x, y, 35, 35, fill=(128, 66, 48, int(255 * scar)))
        im.alpha_composite(st)
        d = ImageDraw.Draw(im)
    d.line(top, fill=OL, width=16, joint="curve")

    # beyaz uç: yerinde durur, sonra fırlayıp gider
    if t < 0.52:
        fly = _e((t - 0.10) / 0.28)
        bx = cx + 400 * fly
        by = surf(cx) - 10 - 270 * fly + 40 * _e((t - 0.38) / 0.14)
        r = 1 - _e((t - 0.42) / 0.10)
        if r > 0.05:
            if pop > 0.3:
                for k, rr in ((0.35, 16), (0.65, 24)):
                    ell(d, _mix(cx, bx, k), _mix(base - 80, by, k) - 30 * k, rr * r, rr * r, fill=WHITE, outline=OL, width=8)
            ell(d, bx, by, 66 * r, 50 * r, fill=WHITE, outline=OL, width=12)
            ell(d, bx + 8 * r, by + 8 * r, 32 * r, 22 * r, fill=PUS)

    # parmaklar
    if lift < 1:
        press = _e(t / 0.12)
        gap = _mix(_mix(350, 250, press), 900, lift)
        tipy = _mix(_mix(280, 350, press), 60, lift)
        fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fl)
        _finger(fd, (cx - gap, tipy), -1)
        _finger(fd, (cx + gap, tipy), 1)
        im.alpha_composite(fl)
        d = ImageDraw.Draw(im)

    # "bitti" sanılan an: yeşil onay
    ok = _e((t - 0.24) / 0.08) * (1 - _e((t - 0.42) / 0.08))
    if ok > 0.05:
        ox, oy, r = 420, 250, 140 * ok
        ell(d, ox, oy, r, r, fill=(60, 190, 110, 255), outline=OL, width=14)
        d.line([(ox - .5 * r, oy), (ox - .12 * r, oy + .38 * r), (ox + .54 * r, oy - .34 * r)],
               fill=WHITE, width=max(1, int(34 * ok)), joint="curve")

    # hasarı gösteren kesik çizgili halka
    ring = see * (1 - _e((t - 0.70) / 0.08))
    if ring > 0.05:
        rx, ry = 330 - 40 * ring, 265 - 35 * ring
        for k in range(16):
            d.arc((cx - rx, cy - ry, cx + rx, cy + ry), k * 22.5, k * 22.5 + 13,
                  fill=(225, 40, 55, int(255 * ring)), width=24)

    lab = "HASAR İÇERİDE" if 0.46 <= t < 0.78 else "LEKE + ÇUKUR" if t >= 0.78 else None
    if lab:
        f = font(88)
        tw = f.getlength(lab)
        d.rounded_rectangle((cx - tw / 2 - 46, 80, cx + tw / 2 + 46, 220), 60,
                            fill=(250, 246, 240, 255), outline=OL, width=12)
        d.text((cx, 150), lab, font=f, fill=OL, anchor="mm")
        if t >= 0.78:                                              # etiketten çukura ok
            d.line((cx, 260, cx, 530), fill=OL, width=24)
            d.polygon([(cx - 55, 510), (cx + 55, 510), (cx, 600)], fill=OL)

    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.putalpha(mask)
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
