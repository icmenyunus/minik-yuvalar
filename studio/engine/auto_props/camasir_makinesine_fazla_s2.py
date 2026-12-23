"""Canlı sahne: temiz görünen tişörtte büyüteçle deterjan kalıntısı çıkar, kir ona yapışır, kumaş hassas cildi kızartıp kaşındırır."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
GEL = (120, 215, 235, 255)
GEL_OL = (30, 125, 170, 255)
DIRT = (135, 88, 45, 255)
SHIRT = (255, 160, 60, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _window():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(190, 226, 244, 255))
    return im


def _label(d, text):
    f = font(88)
    tw = f.getlength(text)
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 55, W / 2 + tw / 2 + 50, 215), 70, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.text((W / 2, 135), text, font=f, fill=OL, anchor="mm")


def _star(d, x, y, r):
    pts = [(x + math.cos(i * math.pi / 4) * (r if i % 2 == 0 else r * 0.3),
            y + math.sin(i * math.pi / 4) * (r if i % 2 == 0 else r * 0.3)) for i in range(8)]
    d.polygon(pts, fill=WHITE, outline=OL, width=8)


def _shirt_view(t):
    im = _window()
    d = ImageDraw.Draw(im)
    pts = [(700, 270), (500, 340), (300, 560), (470, 700), (590, 600), (590, 1100), (1210, 1100),
           (1210, 600), (1330, 700), (1500, 560), (1300, 340), (1100, 270), (1020, 350), (900, 385), (780, 350)]
    d.polygon(pts, fill=SHIRT)
    d.line(pts + pts[:2], fill=OL, width=16, joint="curve")
    d.arc((700, 160, 1100, 385), 30, 150, fill=OL, width=14)
    for x, y, r, ph in ((330, 330, 90, 0), (1480, 300, 70, 2), (1520, 920, 85, 4), (330, 940, 65, 1)):
        _star(d, x, y, r * (0.85 + 0.15 * math.sin(t * 30 + ph)))
    _label(d, "TERTEMİZ?")
    return im


def _zoom_view(t):
    im = _window()
    d = ImageDraw.Draw(im)
    drop = _e((t - 0.66) / 0.14)                 # kumaş cilde değer
    red = _e((t - 0.76) / 0.2)
    rub = 45 * math.sin((t - 0.8) * math.pi * 22) if t > 0.8 else 0
    fy = 450 + 265 * drop                        # lif merkezi
    sk = 910

    # cilt
    d.rectangle((0, sk, W, H), fill=(246, 196, 160, 255))
    d.rectangle((0, sk + 150, W, H), fill=(236, 170, 135, 255))
    if red > 0:
        for k in range(6):
            a = 1 - k / 6
            col = tuple(int(c0 + (c1 - c0) * red * (k + 1) / 6) for c0, c1 in zip((246, 196, 160), (232, 62, 62)))
            ell(d, 900, sk, 800 * (0.4 + 0.6 * red) * (a * 0.8 + 0.2), 190 * (a * 0.8 + 0.2), fill=col + (255,))
        d.rectangle((0, sk - 200, W, sk - 1), fill=(190, 226, 244, 255))
    d.line((0, sk, W, sk), fill=OL, width=14)
    for i, x in enumerate((330, 620, 900, 1190, 1470)):   # kabarcıklar
        r = 58 * _e((red - 0.25 - 0.08 * (i % 3)) / 0.55)
        if r > 6:
            d.chord((x - r * 1.3, sk - r, x + r * 1.3, sk + r), 180, 360, fill=(240, 95, 90, 255), outline=OL, width=10)

    # kumaş lifleri
    xs = [150 + i * 214 for i in range(8)]
    d.rectangle((0, fy - 110, W, fy - 20), fill=(230, 130, 40, 255))
    d.line((0, fy - 110, W, fy - 110), fill=OL, width=14)
    for i, x0 in enumerate(xs):
        x = x0 + rub
        ell(d, x, fy - 20 + (i % 2) * 24, 122, 112, fill=SHIRT, outline=OL, width=14)
        d.arc((x - 75, fy - 90 + (i % 2) * 24, x + 75, fy + 45 + (i % 2) * 24), 195, 285, fill=(255, 215, 165, 255), width=16)

    # yapışkan deterjan kalıntısı
    gels = (330, 750, 1070, 1500)
    pulse = 1 + 0.1 * math.sin(t * 40) * (1 - _e((t - 0.4) / 0.1))
    for x0 in gels:
        x, y = x0 + rub, fy + 80
        parts = ((-52, 0, 52), (0, 20, 72), (56, -2, 48), (8, 82, 28))
        for ox, oy, r in parts:
            ell(d, x + ox * pulse, y + oy, r * pulse + 12, r * pulse + 12, fill=GEL_OL)
        for ox, oy, r in parts:
            ell(d, x + ox * pulse, y + oy, r * pulse, r * pulse, fill=GEL)
        ell(d, x - 28, y + 4, 20, 14, fill=WHITE)

    # kir gelip kalıntıya yapışır
    specks = ((0, -40, 30, 60, 850), (0, 42, 48, 760, 870), (1, -30, 46, 200, 830), (1, 50, 20, 900, 880),
              (2, -38, 25, 1000, 860), (2, 34, 45, 1760, 780), (3, -44, 44, 1200, 880), (3, 36, 22, 1740, 870))
    for i, (g, ox, oy, sx, sy) in enumerate(specks):
        k = _e((t - 0.42 - 0.022 * i) / 0.1)
        if t < 0.4:
            continue
        ex, ey = gels[g] + ox + rub, fy + 80 + oy
        x = sx + (ex - sx) * k
        y = sy + (ey - sy) * k + (1 - k) * 12 * math.sin(t * 40 + i)
        for dx, dy, r in ((-13, 3, 23), (12, -7, 28), (15, 14, 19)):
            ell(d, x + dx, y + dy, r + 8, r + 8, fill=OL)
        for dx, dy, r in ((-13, 3, 23), (12, -7, 28), (15, 14, 19)):
            ell(d, x + dx, y + dy, r, r, fill=DIRT)

    # kaşıntı işaretleri
    if red > 0.3:
        for x, y in ((190, 1045), (760, 1070), (1330, 1045)):
            x += rub * 0.6
            for j in range(3):
                p = [(x + j * 75, y - 55), (x + j * 75 + 35, y - 15), (x + j * 75 + 15, y + 20), (x + j * 75 + 50, y + 70)]
                d.line(p, fill=(190, 35, 45, 255), width=20, joint="curve")

    _label(d, "DETERJAN KALINTISI" if t < 0.42 else "KİRİ TUTUYO" if t < 0.72 else "KAŞINDIRIYO")
    return im


def camasir_makinesine_fazla_s2(t=1.0):
    t = min(1.0, max(0.0, t))
    zoom = _e((t - 0.12) / 0.16)                 # büyüteç açılıp pencereyi kaplar
    if zoom >= 1:
        im = _zoom_view(t)
    else:
        im = _shirt_view(t)
        appear = _e((t - 0.04) / 0.07)
        if appear > 0:
            cx, cy = 900 + 120 * (1 - zoom), 700 - 100 * zoom
            r = 190 * appear + 1000 * zoom
            msk = Image.new("L", (W, H), 0)
            ell(ImageDraw.Draw(msk), cx, cy, r, r, fill=255)
            im.paste(_zoom_view(t), (0, 0), msk)
            d = ImageDraw.Draw(im)
            hx, hy = cx + r * 0.72, cy + r * 0.72
            d.line((hx, hy, hx + 230, hy + 230), fill=OL, width=90)
            d.line((hx + 20, hy + 20, hx + 215, hy + 215), fill=(150, 90, 60, 255), width=56)
            ell(d, cx, cy, r, r, outline=OL, width=36)
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), clip)
    ImageDraw.Draw(out).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(out)
