"""Canlı sahne: kuru, dağınık sakala yağ damlar; teller yumuşar, düzene girer, parlar ve daha gür görünür."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

SKIN = (247, 205, 165, 255)
CARD = (250, 246, 240, 255)
OIL = (246, 175, 25, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def _h(i, k):  # sabit sözde rastgele, -1..1
    v = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return (v - math.floor(v)) * 2 - 1


def _strands(cx):
    """(x, y, düzgün açı, boy, no) — tel sayısı her karede aynı."""
    out = []
    i = 0
    for row in range(10):
        y0 = 500 + row * 48
        for col in range(-10, 11):
            i += 1
            x = cx + col * 46 + (row % 2) * 23 + _h(i, 1) * 10
            y = y0 + _h(i, 2) * 12
            dx = x - cx
            if y < 735 - 0.0012 * dx * dx or (dx / 500) ** 2 + ((y - 330) / 610) ** 2 > 1:
                continue
            if (dx / 175) ** 2 + ((y - 665) / 85) ** 2 < 1:  # ağız açık kalsın
                continue
            out.append((x, y, math.pi / 2 + dx / 520 * 0.55, 92 + 14 * _h(i, 3), i))
    for s in (-1, 1):  # bıyık
        for k in range(9):
            i += 1
            out.append((cx + s * (8 + k * 17), 570 + k * 3, math.pi / 2 - s * (0.75 + k * 0.05), 90, i))
    return out


def _hair(d, x, y, ang, L, i, tidy, col, shine):
    mess = 1 - tidy
    a = ang + mess * _h(i, 4) * 2.1
    pts = []
    for j in range(13):
        s = j / 12
        kink = mess * math.sin(s * math.pi * 2.6 + _h(i, 5) * 3) * 22
        bend = tidy * math.sin(s * math.pi) * 9 * (1 if x > 900 else -1)
        px = x + math.cos(a) * L * s - math.sin(a) * (kink + bend)
        py = y + math.sin(a) * L * s + math.cos(a) * (kink + bend)
        pts.append((px, py))
    d.line(pts, fill=OL, width=int(17 + 13 * tidy), joint="curve")
    d.line(pts, fill=col, width=int(8 + 12 * tidy), joint="curve")
    ell(d, pts[-1][0], pts[-1][1], 5 + 4 * tidy, 5 + 4 * tidy, fill=col)
    if shine > 0 and i % 3 == 0:
        d.line(pts[3:8], fill=_mix(col, (255, 232, 170, 255), shine), width=7, joint="curve")


def _spark(d, x, y, r):
    if r < 6:
        return
    k = r * 0.24
    pts = [(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r), (x - k, y + k), (x - r, y), (x - k, y - k)]
    d.polygon(pts, fill=WHITE)
    d.line(pts + pts[:2], fill=OL, width=8, joint="curve")


def _drop(d, x, y, r):
    d.polygon([(x, y - r * 2.2), (x - r * 0.95, y - r * 0.3), (x + r * 0.95, y - r * 0.3)], fill=OL)
    ell(d, x, y, r + 8, r + 8, fill=OL)
    d.polygon([(x, y - r * 1.85), (x - r * 0.78, y - r * 0.4), (x + r * 0.78, y - r * 0.4)], fill=OIL)
    ell(d, x, y, r, r, fill=OIL)
    ell(d, x - r * 0.35, y - r * 0.15, r * 0.22, r * 0.34, fill=(255, 230, 140, 255))


def sakal_yagi_sakal_cikarir_s2(t=1.0):
    W, H = 1800, 1200
    t = min(1.0, max(0.0, t))
    cx = 900
    im = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(im)

    # ---- yüz yakın planı
    d.rectangle((cx - 180, 880, cx + 180, 1120), fill=SKIN, outline=OL, width=14)  # boyun
    d.rounded_rectangle((cx - 620, 1060, cx + 620, 1340), 150, fill=(90, 170, 110, 255), outline=OL, width=16)  # omuz
    for s in (-1, 1):
        ell(d, cx + s * 540, 350, 80, 125, fill=SKIN, outline=OL, width=14)
    ell(d, cx, 330, 540, 660, fill=SKIN, outline=OL, width=16)
    happy = _e((t - 0.78) / 0.16)
    for s in (-1, 1):
        ex = cx + s * 190
        if happy < 0.5:
            ell(d, ex, 300, 30, 38, fill=OL)
            ell(d, ex + 9, 287, 9, 11, fill=WHITE)
        else:
            d.arc((ex - 48, 280, ex + 48, 350), 200, 340, fill=OL, width=20)
        d.line((ex - 75, 222, ex + 75, 215 + s * 4), fill=(70, 44, 32, 255), width=28)
    d.line([(cx, 320), (cx - 40, 455), (cx + 25, 470)], fill=OL, width=16, joint="curve")

    # ---- sakal: yağ değdikçe yukarıdan aşağı düzelir
    wave = (t - 0.38) / 0.46
    soft = _e(wave * 1.2)
    base = _mix((190, 150, 125, 255), (112, 70, 45, 255), soft)
    if soft > 0:  # düzene girince dolgun görünen zemin
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        top = [(cx + dx, 748 - 0.0012 * dx * dx) for dx in range(-430, 431, 43)]
        bottom = [(cx + 455 * math.cos(math.radians(a)), 500 + 505 * math.sin(math.radians(a))) for a in range(8, 173, 6)]
        gd.polygon(top + bottom, fill=(96, 58, 38, int(245 * soft)))
        ell(gd, cx, 665, 160, 72, fill=(0, 0, 0, 0))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)

    d.chord((cx - 105, 590, cx + 105, 710), 10, 170, fill=(150, 50, 60, 255), outline=OL, width=14)  # ağız

    col = _mix((150, 120, 100, 255), (105, 60, 34, 255), soft)
    for x, y, ang, L, i in sorted(_strands(cx), key=lambda p: p[1]):
        tidy = _e((wave - (y - 480) / 500 * 0.55) / 0.45)
        c = _mix(col, base, 0.25 if i % 4 == 0 else 0)
        _hair(d, x, y, ang, L, i, tidy, c, _e((t - 0.68) / 0.22) * tidy)

    # ---- damlalık ve yağ damlaları
    come = _e((t - 0.08) / 0.16)
    leave = _e((t - 0.56) / 0.14)
    px = 1440 + (1 - come) * 520 + leave * 640
    if come > 0 and leave < 1:
        b = Image.new("RGBA", (220, 640), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.ellipse((50, 10, 170, 190), fill=(60, 55, 70, 255), outline=OL, width=14)  # lastik
        bd.polygon([(70, 200), (150, 200), (150, 500), (124, 610), (96, 610), (70, 500)], fill=(215, 240, 250, 255))
        bd.polygon([(84, 320), (136, 320), (136, 495), (118, 590), (102, 590), (84, 495)], fill=OIL)
        bd.line([(70, 200), (150, 200), (150, 500), (124, 610), (96, 610), (70, 500), (70, 200)], fill=OL, width=14, joint="curve")
        bd.rounded_rectangle((48, 165, 172, 235), 20, fill=(176, 104, 40, 255), outline=OL, width=14)
        b = b.rotate(-48, expand=True, resample=Image.BICUBIC)  # ucu sol alta bakar
        im.alpha_composite(b, (int(px - 210), 200))
        d = ImageDraw.Draw(im)
    for k, (tx, ty) in enumerate(((1170, 700), (940, 800), (690, 710))):
        p = (t - 0.22 - k * 0.09) / 0.14
        if 0 < p < 1:
            sx, sy = 1225, 650
            x = sx + (tx - sx) * p
            y = sy + (ty - sy) * p - math.sin(p * math.pi) * (90 + 110 * k)
            _drop(d, x, y, 36)
        elif 1 <= p < 1.9:  # değdiği yerde yayılan yağ
            q = p - 1
            ell(d, tx, ty, 40 + 110 * q, 20 + 55 * q, outline=OIL, width=int(22 * (1 - q / 0.9)) + 3)

    # ---- parlaklık bandı ve parıltılar
    gloss = _e((t - 0.72) / 0.2)
    if gloss > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.arc((cx - 370, 500, cx + 370, 925), 40, 140, fill=(255, 240, 200, int(150 * gloss)), width=34)
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
    for k, (x, y, r) in enumerate(((600, 740, 62), (1185, 800, 54), (890, 905, 46), (1290, 600, 42), (505, 570, 40))):
        _spark(d, x, y, r * _e((t - 0.74 - k * 0.035) / 0.1))

    # ---- etiket
    lab = "KURU, DAĞINIK" if t < 0.55 else "YUMUŞAK, DÜZENLİ"
    f = font(84)
    tw = f.getlength(lab)
    d.rounded_rectangle((cx - tw / 2 - 44, 46, cx + tw / 2 + 44, 180), 60, fill=CARD, outline=OL, width=12)
    d.text((cx, 113), lab, font=f, fill=OL, anchor="mm")

    # ---- yuvarlak köşeli pencere
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    ImageDraw.Draw(out).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(out)
