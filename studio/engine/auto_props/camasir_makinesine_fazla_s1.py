"""Canlı sahne: iki kumaş sürtünüp kiri söker; araya fazla köpük yastık gibi girer, sürtünme düşer, kir kalır."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
BASE = 820                      # alttaki kumaşın yüzeyi
FOAM_OL = (110, 165, 210, 255)
DIRT = (135, 88, 45, 255)
RED = (230, 65, 65, 255)
GREEN = (60, 185, 110, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _cloth(d, x0, x1, y0, y1, edge, fill, stitch):
    """Kumaş şeridi; edge=+1 alt kenarı, -1 üst kenarı tırtıklı."""
    face = y1 if edge > 0 else y0
    n = int((x1 - x0) // 60)
    step = (x1 - x0) / n
    teeth = [(x0 + i * step / 2, face + (22 * edge if i % 2 else -6 * edge)) for i in range(2 * n + 1)]
    if edge > 0:
        pts = [(x0, y0), (x1, y0)] + teeth[::-1]
    else:
        pts = teeth + [(x1, y1), (x0, y1)]
    d.polygon(pts, fill=fill)
    d.line(pts + pts[:2], fill=OL, width=14, joint="curve")
    for y in (y0 + 55, y1 - 55):  # dikiş
        for x in range(int(x0) + 40, int(x1) - 70, 90):
            d.line((x, y, x + 45, y), fill=stitch, width=12)


def _arrow(d, x0, x1, y):
    """çift başlı hareket oku"""
    d.line((x0 + 40, y, x1 - 40, y), fill=OL, width=44)
    for tip, s in ((x0, 1), (x1, -1)):
        d.polygon([(tip, y), (tip + 80 * s, y - 55), (tip + 80 * s, y + 55)], fill=WHITE, outline=OL, width=12)
    d.line((x0 + 65, y, x1 - 65, y), fill=WHITE, width=22)


def camasir_makinesine_fazla_s1(t=1.0):
    t = min(1.0, max(0.0, t))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(190, 226, 244, 255))

    lift = _e((t - 0.4) / 0.45)                 # köpük üst kumaşı kaldırır
    gap = 230 * lift
    dx = 120 * math.sin(t * math.pi * 11 + 0.9)  # ileri geri sürtünme
    bottom = BASE - gap - 20

    _cloth(d, 110, W - 110, BASE, 1110, -1, (80, 130, 220, 255), (170, 200, 250, 255))
    _cloth(d, 300 + dx, 1500 + dx, bottom - 220, bottom, 1, (255, 160, 60, 255), (255, 220, 170, 255))
    _arrow(d, 690 + dx, 1110 + dx, bottom - 110)

    # kirler: ilk üçü sürtünmeyle sökülür, diğerleri köpük yüzünden kalır
    for x, when in ((520, 0.07), (1080, 0.17), (1340, 0.27), (380, None), (800, None), (1220, None), (1500, None)):
        k = 0 if when is None else _e((t - when) / 0.14)
        if k >= 1:
            continue
        side = -1 if x < W / 2 else 1
        px = x + side * 330 * k
        py = BASE + 4 - 150 * math.sin(k * math.pi * 0.7)
        r = 1 - 0.55 * k
        for ox, oy, rr in ((-32, 4, 30), (8, -8, 42), (42, 6, 26)):
            ell(d, px + ox * r, py + oy * r, (rr + 8) * r, (rr * 0.7 + 8) * r, fill=OL)
        for ox, oy, rr in ((-32, 4, 30), (8, -8, 42), (42, 6, 26)):
            ell(d, px + ox * r, py + oy * r, rr * r, rr * 0.7 * r, fill=DIRT)

    # sürtünme kıvılcımları (yalnız temas varken)
    if t < 0.42:
        for x, s in ((300 + dx - 35, -1), (1500 + dx + 35, 1)):
            for a in (-55, -20, 15):
                c, sn = math.cos(math.radians(a)) * s, math.sin(math.radians(a))
                p = (x + c * 25, BASE - 25 + sn * 25, x + c * 110, BASE - 25 + sn * 110)
                d.line(p, fill=OL, width=34)
                d.line(p, fill=(255, 225, 60, 255), width=16)

    # köpük: iki yandan girer, arayı yastık gibi doldurur
    bubbles = []
    for row, (frac, r0) in enumerate(((0.74, 66), (0.26, 74))):
        for i in range(12):
            x = 215 + i * 125 + row * 45
            edge = min(i, 11 - i) / 5                     # kenardakiler önce gelir
            k = _e((t - 0.36 - 0.2 * edge - 0.03 * row) / 0.24)
            if k <= 0:
                continue
            start = 90 if x < W / 2 else W - 90
            r = (r0 + (i * 37 % 29) - 14) * (0.35 + 0.65 * k) * (0.65 + 0.35 * lift)
            y = BASE - 10 - 45 * lift - max(gap, 70) * (1 - frac) + (i * 53 % 23) - 11
            bubbles.append((start + (x - start) * k, y, r))
    for x, y, r in bubbles:
        ell(d, x, y, r + 10, r + 10, fill=FOAM_OL)
        ell(d, x, y, r, r, fill=WHITE)
        d.arc((x - r * .65, y - r * .65, x + r * .65, y + r * .65), 190, 285, fill=FOAM_OL, width=10)

    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)

    # üst bant: durum etiketi + sürtünme göstergesi
    lab = "SÜRTÜNÜYO" if t < 0.4 else "KÖPÜK YASTIĞI"
    d.rounded_rectangle((60, 60, 860, 220), 70, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.text((460, 140), lab, font=font(84), fill=OL, anchor="mm")
    d.rounded_rectangle((920, 60, 1740, 300), 60, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.text((1330, 130), "SÜRTÜNME", font=font(74), fill=OL, anchor="mm")
    level = 1 - 0.82 * lift
    col = tuple(int(a + (b - a) * lift) for a, b in zip(RED, GREEN))
    d.rounded_rectangle((980, 190, 1680, 260), 35, fill=(214, 210, 204, 255))
    d.rounded_rectangle((980, 190, 980 + 700 * level, 260), 35, fill=col)
    d.rounded_rectangle((980, 190, 1680, 260), 35, outline=OL, width=10)
    return down(im)
