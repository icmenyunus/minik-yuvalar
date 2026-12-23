"""Canlı sahne: genetik ve hormon sakalın bölge ayarını yapar; sakal yağı sürülür ama ayar kıpırdamaz."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

SKIN = (247, 205, 165, 255)
HAIR = (70, 44, 32, 255)
CARD = (250, 246, 240, 255)
PINK = (235, 80, 140, 255)
BLUE = (60, 140, 235, 255)
GREEN = (60, 185, 120, 255)
OIL = (245, 175, 30, 255)
RED = (225, 50, 60, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _label(d, cx, text):
    f = font(82)
    tw = f.getlength(text)
    d.rounded_rectangle((cx - tw / 2 - 40, 48, cx + tw / 2 + 40, 184), 60, fill=CARD, outline=OL, width=12)
    d.text((cx, 116), text, font=f, fill=OL, anchor="mm")


def _dna(d, cx, cy, phase):
    a, b = [], []
    for i in range(41):
        y = cy - 110 + i * 5.5
        s = math.sin(i / 40 * math.pi * 2.6 + phase) * 55
        a.append((cx + s, y))
        b.append((cx - s, y))
    for i in range(3, 40, 6):
        d.line((a[i], b[i]), fill=OL, width=12)
    for pts, c in ((a, PINK), (b, BLUE)):
        d.line(pts, fill=OL, width=36, joint="curve")
        d.line(pts, fill=c, width=18, joint="curve")


def _hormone(d, cx, cy):
    pts = [(cx + 80 * math.cos(math.pi / 3 * k), cy + 80 * math.sin(math.pi / 3 * k)) for k in range(6)]
    d.line((pts[0], (cx + 125, cy - 50)), fill=OL, width=18)
    d.polygon(pts, fill=(170, 110, 230, 255))
    d.line(pts + pts[:2], fill=OL, width=16, joint="curve")
    for x, y in pts[::2] + [(cx + 125, cy - 50)]:
        ell(d, x, y, 28, 28, fill=GREEN, outline=OL, width=10)


def _stubble(d, x0, y0, x1, y1, step, grow, inside):
    """(x0..x1, y0..y1) alanına sabit ızgarada kıl çizer."""
    row, y = 0, y0
    while y <= y1:
        x = x0 + (row % 2) * step / 2
        while x <= x1:
            if inside(x, y):
                L = 34 * grow
                d.line((x, y, x + 5 * grow, y + L), fill=HAIR, width=11)
                ell(d, x, y, 6, 6, fill=HAIR)
            x += step
        y += step
        row += 1


def sakal_yagi_sakal_cikarir_s1(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)

    # ---- yüz (sol)
    cx, cy = 560, 690
    for sx in (-1, 1):  # kulaklar
        ell(d, cx + sx * 370, cy - 70, 70, 100, fill=SKIN, outline=OL, width=14)
    ell(d, cx, cy, 380, 440, fill=SKIN, outline=OL, width=16)
    d.chord((cx - 380, cy - 440, cx + 380, cy + 100), 200, 340, fill=HAIR, outline=OL, width=14)  # saç
    for sx in (-1, 1):
        ell(d, cx + sx * 140, cy - 130, 26, 32, fill=OL)
        d.line((cx + sx * 80, cy - 215, cx + sx * 205, cy - 220), fill=HAIR, width=28)
    d.line([(cx, cy - 100), (cx - 30, cy + 10), (cx + 20, cy + 20)], fill=OL, width=14, joint="curve")

    # ---- sakal: çene sık, bıyık orta, yanak seyrek (ayar belirler, yağla değişmez)
    g = _e((t - 0.14) / 0.28)
    if g > 0:
        _stubble(d, cx - 210, cy + 225, cx + 210, cy + 380, 46, g,
                 lambda x, y: ((x - cx) / 230) ** 2 + ((y - cy - 250) / 145) ** 2 <= 1)
        _stubble(d, cx - 130, cy + 60, cx + 130, cy + 105, 45, g, lambda x, y: True)
        for sx in (-1, 1):
            _stubble(d, cx + sx * 250 - 70, cy + 40, cx + sx * 250 + 70, cy + 180, 92, g, lambda x, y: True)
    d.arc((cx - 100, cy + 100, cx + 100, cy + 200), 25, 155, fill=OL, width=16)  # ağız

    # ---- ayar paneli (sağ)
    d.rounded_rectangle((1060, 220, 1740, 1140), 60, fill=CARD, outline=OL, width=16)
    pulse = math.sin(min(t, 0.42) / 0.42 * math.pi * 3) * 10 if t < 0.42 else 0
    _dna(d, 1220, 390 + pulse, min(t, 0.42) * 14)
    _hormone(d, 1530, 390 - pulse)
    move = _e((t - 0.08) / 0.32)
    for x, level, c in ((1190, 0.45, BLUE), (1400, 0.92, GREEN), (1610, 0.2, PINK)):  # bıyık, çene, yanak
        top, bot = 570, 1060
        d.rounded_rectangle((x - 22, top, x + 22, bot), 22, fill=(205, 200, 195, 255), outline=OL, width=10)
        ky = bot - 30 - (bot - top - 60) * level * move
        d.rounded_rectangle((x - 16, ky, x + 16, bot - 8), 14, fill=c)
        d.rounded_rectangle((x - 70, ky - 34, x + 70, ky + 34), 28, fill=c, outline=OL, width=14)

    # ---- yağ: şişe gelir, yanağa damlar, yanak parlar
    come = _e((t - 0.45) / 0.14)
    leave = _e((t - 0.80) / 0.12)
    ox, oy = cx - 250, cy + 110  # sol yanak
    shine = _e((t - 0.62) / 0.18)
    if shine > 0:
        g2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g2)
        ell(gd, ox, oy, 120 * shine + 10, 130 * shine + 10, fill=(255, 190, 30, 105))
        im.alpha_composite(g2)
        d = ImageDraw.Draw(im)
        d.arc((ox - 90, oy - 100, ox + 90, oy + 100), 195, 255, fill=WHITE, width=20)
    if come > 0 and leave < 1:
        b = Image.new("RGBA", (300, 440), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((50, 130, 250, 420), 50, fill=(150, 85, 35, 255), outline=OL, width=16)
        bd.rounded_rectangle((110, 70, 190, 140), 14, fill=(150, 85, 35, 255), outline=OL, width=14)
        bd.rounded_rectangle((95, 20, 205, 84), 18, fill=(50, 50, 60, 255), outline=OL, width=14)
        bd.rounded_rectangle((68, 210, 232, 340), 20, fill=CARD, outline=OL, width=10)
        bd.polygon([(150, 232), (118, 290), (182, 290)], fill=OIL)
        ell(bd, 150, 292, 33, 30, fill=OIL)
        b = b.rotate(-130, expand=True, resample=Image.BICUBIC)  # ağzı sağ alta bakar
        b = b.resize((b.width * 3 // 4, b.height * 3 // 4), Image.LANCZOS)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        layer.paste(b, (int(-360 + 400 * come - 420 * leave), 400))
        ImageDraw.Draw(layer).rectangle((0, 0, 23, H), fill=(0, 0, 0, 0))  # pencere konturunu aşmasın
        im.alpha_composite(layer)
        d = ImageDraw.Draw(im)
    for k in range(3):  # damlalar
        p = (t - 0.57 - k * 0.065) / 0.11
        if 0 < p < 1:
            x = 345 + (ox - 345) * p
            y = 735 + (oy + 40 - 735) * p * p
            d.polygon([(x, y - 66), (x - 28, y - 4), (x + 28, y - 4)], fill=OIL)
            ell(d, x, y, 30, 30, fill=OIL, outline=OL, width=8)

    # ---- sonuç: panel kilitli
    lock = _e((t - 0.78) / 0.16)
    if lock > 0:
        lx, ly, s = 1575, 750, 0.3 + 0.45 * lock
        d.arc((lx - 85 * s, ly - 170 * s, lx + 85 * s, ly + 20 * s), 180, 360, fill=OL, width=int(52 * s))
        for sx in (-1, 1):
            d.line((lx + sx * 60 * s, ly - 78 * s, lx + sx * 60 * s, ly), fill=OL, width=int(52 * s))
        d.rounded_rectangle((lx - 130 * s, ly - 20 * s, lx + 130 * s, ly + 180 * s), 40 * s, fill=RED, outline=OL, width=16)
        ell(d, lx, ly + 60 * s, 30 * s, 30 * s, fill=OL)
        d.line((lx, ly + 60 * s, lx, ly + 125 * s), fill=OL, width=int(26 * s))

    if t < 0.45:
        _label(d, W / 2, "GENETİK + HORMON")
    else:
        _label(d, W / 2, "YAĞ SÜRÜLDÜ" if t < 0.8 else "AYAR DEĞİŞMEDİ")
    return down(im)
