"""Canlı sahne: yaş 22'den 32'ye ilerlerken seyrek sakal yeni tellerle dolar; yağ şişesine soru işareti düşer."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

SKIN = (247, 205, 165, 255)
CARD = (250, 246, 240, 255)
OIL = (246, 175, 25, 255)
RED = (225, 55, 60, 255)
GREEN = (60, 190, 120, 255)
HAIR = (105, 60, 34, 255)
NEW = (225, 105, 30, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def _h(i, k):  # sabit sözde rastgele, 0..1
    v = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return v - math.floor(v)


def _strands(cx):
    """(x, y, açı, boy, çıkış anı) — çıkış anı < 0 ise baştan var."""
    out = []
    i = 0
    for row in range(10):
        y = 690 + row * 36
        for col in range(-9, 10):
            i += 1
            x = cx + col * 44 + (row % 2) * 22 + (_h(i, 1) - 0.5) * 16
            yy = y + (_h(i, 2) - 0.5) * 14
            dx = x - cx
            if yy < 795 - 0.0017 * dx * dx or (dx / 390) ** 2 + ((yy - 500) / 510) ** 2 > 1:
                continue
            if (dx / 135) ** 2 + ((yy - 750) / 68) ** 2 < 1:  # ağız açık kalsın
                continue
            born = -1 if _h(i, 3) < 0.24 else 0.14 + 0.62 * _h(i, 4)
            out.append((x, yy, math.pi / 2 + dx / 430 * 0.55 + (_h(i, 5) - 0.5) * 0.35, 58 + 16 * _h(i, 6), born))
    for s in (-1, 1):  # bıyık
        for k in range(8):
            i += 1
            born = -1 if k % 3 == 0 else 0.2 + 0.5 * _h(i, 4)
            out.append((cx + s * (8 + k * 15), 662 + k * 3, math.pi / 2 - s * (0.75 + k * 0.05), 62, born))
    return out


def _bottle(d, x, y):
    """yağ şişesi, taban ortası (x, y)"""
    d.rounded_rectangle((x - 40, y - 330, x + 40, y - 250), 30, fill=(60, 55, 70, 255), outline=OL, width=14)
    d.rectangle((x - 50, y - 265, x + 50, y - 215), fill=(176, 104, 40, 255), outline=OL, width=14)
    d.rounded_rectangle((x - 105, y - 225, x + 105, y), 50, fill=OIL, outline=OL, width=16)
    d.rounded_rectangle((x - 75, y - 160, x + 75, y - 55), 20, fill=CARD, outline=OL, width=10)
    d.polygon([(x, y - 148), (x - 26, y - 104), (x + 26, y - 104)], fill=OIL)
    ell(d, x, y - 98, 28, 28, fill=OIL)


def sakal_yagi_sakal_cikarir_s3(t=1.0):
    W, H = 1800, 1200
    t = min(1.0, max(0.0, t))
    cx = 560
    im = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(im)

    # ---- yüz yakın planı
    d.rectangle((cx - 150, 900, cx + 150, 1120), fill=SKIN, outline=OL, width=14)
    d.rounded_rectangle((cx - 470, 1080, cx + 470, 1340), 130, fill=(90, 170, 110, 255), outline=OL, width=16)
    for s in (-1, 1):
        ell(d, cx + s * 445, 520, 70, 110, fill=SKIN, outline=OL, width=14)
    ell(d, cx, 500, 445, 540, fill=SKIN, outline=OL, width=16)
    for s in (-1, 1):
        ex = cx + s * 165
        ell(d, ex, 455, 28, 36, fill=OL)
        ell(d, ex + 8, 443, 9, 11, fill=WHITE)
        d.line((ex - 68, 380, ex + 68, 376), fill=(70, 44, 32, 255), width=28)
    d.line([(cx, 470), (cx - 36, 580), (cx + 24, 592)], fill=OL, width=16, joint="curve")
    d.chord((cx - 92, 690, cx + 92, 792), 10, 170, fill=(150, 50, 60, 255), outline=OL, width=14)

    full = _e((t - 0.3) / 0.55)  # sakal doldukça alttaki gölge koyulaşır
    if full > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        top = [(cx + dx, 800 - 0.0017 * dx * dx) for dx in range(-340, 341, 34)]
        bottom = [(cx + 385 * math.cos(math.radians(a)), 500 + 525 * math.sin(math.radians(a))) for a in range(28, 153, 4)]
        gd.polygon(top + bottom, fill=(120, 75, 48, int(190 * full)))
        ell(gd, cx, 750, 130, 68, fill=(0, 0, 0, 0))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
        d.chord((cx - 92, 690, cx + 92, 792), 10, 170, fill=(150, 50, 60, 255), outline=OL, width=14)

    # ---- sakal: yeni teller zamanla tek tek çıkar (çıkarken turuncu parlar)
    for x, y, ang, L, born in sorted(_strands(cx), key=lambda p: p[1]):
        g = 1.0 if born < 0 else _e((t - born) / 0.12)
        if g <= 0:
            ell(d, x, y, 5, 5, fill=(170, 125, 100, 255))  # boş kıl kökü
            continue
        col = HAIR if born < 0 else _mix(NEW, HAIR, _e((t - born - 0.1) / 0.14))
        ex, ey = x + math.cos(ang) * L * g, y + math.sin(ang) * L * g
        d.line((x, y, ex, ey), fill=OL, width=27)
        ell(d, ex, ey, 13, 13, fill=OL)
        d.line((x, y, ex, ey), fill=col, width=15)
        ell(d, ex, ey, 7, 7, fill=col)

    # ---- takvim: yaş ilerler
    age_f = 22 + 10 * min(1.0, max(0.0, (t - 0.1) / 0.72))
    age = int(age_f + 1e-6)
    kx = 1380
    box = (kx - 300, 110, kx + 300, 670)
    d.rounded_rectangle(box, 60, fill=CARD)
    d.rounded_rectangle((box[0], 110, box[2], 330), 60, fill=RED)
    d.rectangle((box[0], 290, box[2], 340), fill=CARD)
    d.line((box[0], 290, box[2], 290), fill=OL, width=14)
    d.rounded_rectangle(box, 60, outline=OL, width=16)
    for s in (-1, 1):  # halkalar
        d.rounded_rectangle((kx + s * 170 - 28, 60, kx + s * 170 + 28, 180), 28, fill=(200, 205, 215, 255), outline=OL, width=12)
    d.text((kx, 222), "YAŞ", font=font(90), fill=WHITE, anchor="mm")
    flip = (age_f - age) if 0.1 < t < 0.82 else 0  # kopan yaprak
    if flip > 0:
        a = int(255 * (1 - flip))
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        ox, oy = 130 * flip, 210 * flip
        gd.polygon([(kx - 284 + ox, 300 + oy), (kx + 284 + ox, 300 + oy + 90 * flip),
                    (kx + 260 + ox, 650 + oy + 60 * flip), (kx - 270 + ox, 650 + oy - 40 * flip)],
                   fill=(255, 255, 255, a), outline=(40, 30, 40, a), width=12)
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
    d.text((kx, 485), str(age), font=font(270), fill=OL, anchor="mm")  # sayı yaprağın üstünde, hep okunur

    # ---- saat: akrep yelkovan döner
    sx, sy, R = 1180, 900, 150
    ell(d, sx, sy, R, R, fill=WHITE, outline=OL, width=16)
    for k in range(12):
        a = k * math.pi / 6
        d.line((sx + math.cos(a) * 112, sy + math.sin(a) * 112, sx + math.cos(a) * 130, sy + math.sin(a) * 130), fill=OL, width=10)
    turn = _e((t - 0.05) / 0.85)
    for speed, L, w in ((6, 105, 16), (0.5, 72, 24)):
        a = -math.pi / 2 + turn * speed * 2 * math.pi
        d.line((sx, sy, sx + math.cos(a) * L, sy + math.sin(a) * L), fill=OL, width=w)
    ell(d, sx, sy, 20, 20, fill=RED, outline=OL, width=8)

    # ---- yağ şişesi: sonda soluklaşır, soru işareti
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _bottle(ImageDraw.Draw(b), 1570, 1100)
    fade = _e((t - 0.76) / 0.18)
    if fade > 0:
        grey = b.convert("LA").convert("RGBA")
        b = Image.blend(b, grey, 0.8 * fade)
    im.alpha_composite(b)
    d = ImageDraw.Draw(im)
    if fade > 0:
        d.text((1570, 725), "?", font=font(int(60 + 90 * fade)), fill=RED,
               anchor="mm", stroke_width=14, stroke_fill=OL)

    # ---- sonuç: sebep zaman
    glow = _e((t - 0.82) / 0.14)
    if glow > 0:
        r = R + 14 + 22 * glow
        d.ellipse((sx - r, sy - r, sx + r, sy + r), outline=GREEN, width=int(8 + 16 * glow))
        lab, f = "ZAMANDAN", font(86)
        tw = f.getlength(lab)
        y = 50 - (1 - glow) * 220
        d.rounded_rectangle((cx - tw / 2 - 44, y, cx + tw / 2 + 44, y + 134), 60, fill=GREEN, outline=OL, width=12)
        d.text((cx, y + 67), lab, font=f, fill=WHITE, anchor="mm")

    # ---- yuvarlak köşeli pencere
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    ImageDraw.Draw(out).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(out)
