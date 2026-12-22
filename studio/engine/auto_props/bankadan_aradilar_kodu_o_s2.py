"""Canlı sahne: telefonda bankanın numarası görünür; arkasında dolandırıcı aynı numarayı yazıp ekrana gönderir, maske düşer."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

RED = (230, 55, 60, 255)
BLUE = (70, 130, 220, 255)
GREEN = (80, 195, 110, 255)
SKIN = (250, 202, 165, 255)
CREAM = (250, 246, 240, 255)
NUM = "0850 000 00 00"


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, p):
    return tuple(int(x + (y - x) * p) for x, y in zip(a, b))


def _bank(d, cx, cy, s):
    d.polygon([(cx - 135 * s, cy - 35 * s), (cx, cy - 120 * s), (cx + 135 * s, cy - 35 * s)], fill=BLUE, outline=OL, width=12)
    for x in (-85, 0, 85):
        d.rectangle((cx + (x - 22) * s, cy - 35 * s, cx + (x + 22) * s, cy + 65 * s), fill=BLUE, outline=OL, width=10)
    d.rounded_rectangle((cx - 140 * s, cy + 60 * s, cx + 140 * s, cy + 108 * s), 14, fill=BLUE, outline=OL, width=12)


def _crook(d, cx, cy, s):
    """maskeli, kapüşonlu dolandırıcı kafası"""
    ell(d, cx, cy, 190 * s, 200 * s, fill=(75, 70, 95, 255), outline=OL, width=14)
    ell(d, cx, cy + 25 * s, 135 * s, 145 * s, fill=SKIN, outline=OL, width=12)
    d.rounded_rectangle((cx - 138 * s, cy - 45 * s, cx + 138 * s, cy + 40 * s), int(40 * s), fill=OL)
    for x in (-58, 58):
        ell(d, cx + x * s, cy - 3 * s, 30 * s, 23 * s, fill=WHITE)
        ell(d, cx + (x - 10) * s, cy - 1 * s, 12 * s, 14 * s, fill=OL)
    d.arc((cx - 70 * s, cy + 45 * s, cx + 70 * s, cy + 125 * s), 15, 140, fill=OL, width=14)


def _pill(d, cx, cy, text, size, fill, color):
    f = font(size)
    w = f.getlength(text)
    d.rounded_rectangle((cx - w / 2 - 45, cy - size * 0.85, cx + w / 2 + 45, cy + size * 0.85), int(size * 0.8),
                        fill=fill, outline=OL, width=12)
    d.text((cx, cy), text, font=f, fill=color, anchor="mm")


def bankadan_aradilar_kodu_o_s2(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)

    reveal = _e((t - 0.16) / 0.16)   # sağdaki banka görüntüsü iner, dolandırıcı çıkar
    fly = _e((t - 0.56) / 0.22)      # numara telefona uçar
    unmask = _e((t - 0.80) / 0.14)   # telefonda maske düşer
    label = "BANKA ARIYOR?" if t < 0.3 else "TAKLİT NUMARA" if t < 0.8 else "HEMEN İNANMA!"
    _pill(d, W / 2, 125, label, 86, RED if t >= 0.8 else CREAM, WHITE if t >= 0.8 else OL)

    # telefon (solda)
    shake = math.sin(t * 90) * 10 * (1 - _e((t - 0.12) / 0.1))
    x0, x1 = 120 + shake, 820 + shake
    d.rounded_rectangle((x0, 250, x1, 1145), 100, fill=(55, 65, 85, 255), outline=OL, width=16)
    screen = _mix((214, 244, 220, 255), (255, 196, 196, 255), unmask)
    d.rounded_rectangle((x0 + 40, 295, x1 - 40, 1100), 60, fill=screen, outline=OL, width=12)
    cx = (x0 + x1) / 2
    d.rounded_rectangle((cx - 90, 318, cx + 90, 352), 17, fill=OL)
    ell(d, cx, 540, 175, 175, fill=WHITE, outline=OL, width=12)
    if unmask < 0.5:
        _bank(d, cx, 550, 0.95 * (1 - unmask * 1.6))
    else:
        _crook(d, cx, 540, 0.8 * (0.4 + 0.6 * (unmask - 0.5) * 2))
    pulse = math.sin(math.pi * min(1, max(0, (t - 0.76) / 0.12)))
    _pill(d, cx, 810, NUM, int(66 + 8 * pulse), WHITE, OL)
    for bx, col in ((cx - 150, RED), (cx + 150, GREEN)):   # reddet / yanıtla
        ell(d, bx, 985, 75, 75, fill=col, outline=OL, width=12)
        d.arc((bx - 42, 968, bx + 42, 1038), 210, 330, fill=WHITE, width=24)

    # sağ taraf: dolandırıcı
    rx = 1320
    if reveal > 0:
        _crook(d, rx, 575, 1.15)
        d.rounded_rectangle((rx - 270, 790, rx + 270, 990), 100, fill=(75, 70, 95, 255), outline=OL, width=16,
                            corners=(True, True, False, False))
        # dizüstü
        d.rounded_rectangle((rx - 330, 870, rx + 330, 1100), 35, fill=(150, 160, 180, 255), outline=OL, width=16)
        d.rounded_rectangle((rx - 390, 1080, rx + 390, 1145), 28, fill=(110, 120, 140, 255), outline=OL, width=14)
        typed = NUM[:int(len(NUM) * min(1, max(0, (t - 0.26) / 0.28)) + 0.001)]
        d.rounded_rectangle((rx - 285, 915, rx + 285, 1035), 30, fill=WHITE, outline=OL, width=10)
        d.text((rx - 245, 975), typed + ("|" if t < 0.56 else ""), font=font(62), fill=OL, anchor="lm")
        for k, hx in enumerate((rx - 220, rx + 220)):   # tuşlayan eller
            dy = math.sin(t * 110 + k * math.pi) * 16 if 0.26 < t < 0.54 else 0
            ell(d, hx, 1085 + dy, 62, 45, fill=SKIN, outline=OL, width=12)

    # banka paravanı: başta önde durur, sonra aşağı iner
    if reveal < 1:
        dy = 900 * reveal
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.rounded_rectangle((960, 300 + dy, 1680, 1145 + dy), 60, fill=CREAM, outline=OL, width=16)
        _bank(gd, rx, 640 + dy, 1.9)
        ell(gd, rx, 960 + dy, 95, 95, fill=GREEN, outline=OL, width=14)
        gd.line([(rx - 48, 962 + dy), (rx - 12, 998 + dy), (rx + 52, 925 + dy)], fill=WHITE, width=30, joint="curve")
        g.paste((0, 0, 0, 0), (0, H - 24, W, H))       # pencere çerçevesinin dışına taşmasın
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)

    # kopya numara: dizüstünden telefona uçar
    if 0 < fly < 1:
        px = rx + (cx - rx) * fly
        py = 975 + (810 - 975) * fly - 260 * math.sin(math.pi * fly)
        for k in (3, 2, 1):   # iz
            q = max(0, fly - 0.09 * k)
            ell(d, rx + (cx - rx) * q, 975 - 165 * q - 260 * math.sin(math.pi * q), 30 - 6 * k, 30 - 6 * k, fill=RED)
        _pill(d, px, py, NUM, 66, (255, 224, 90, 255), OL)
    return down(im)
