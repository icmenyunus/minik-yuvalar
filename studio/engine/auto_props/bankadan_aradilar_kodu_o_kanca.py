"""Canlı sahne: telefondaki SMS kodu sahte bankacıya okunuyo, rakamlar ona uçuyo, hesap boşalıyo."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

SKIN = (247, 205, 165, 255)
RED = (228, 55, 60, 255)
GREEN = (70, 190, 110, 255)
CARD = (250, 246, 240, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(4))


def _note(d, x, y):  # banknot
    d.rounded_rectangle((x - 100, y - 58, x + 100, y + 58), 18, fill=GREEN, outline=OL, width=12)
    ell(d, x, y, 36, 36, fill=(180, 235, 190, 255), outline=OL, width=8)
    d.text((x, y), "₺", font=font(52), fill=OL, anchor="mm")


def bankadan_aradilar_kodu_o_kanca(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lost = _e((t - 0.68) / 0.27)
    bg = _mix((190, 224, 246, 255), (250, 180, 170, 255), lost)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=bg, outline=OL, width=16)

    # telefon + tutan el
    d.rounded_rectangle((60, 900, 260, 1184), 90, fill=SKIN, outline=OL, width=14)
    d.rounded_rectangle((130, 250, 670, 1130), 80, fill=(52, 56, 78, 255), outline=OL, width=16)
    d.rounded_rectangle((165, 300, 635, 1070), 40, fill=WHITE, outline=OL, width=10)
    d.rounded_rectangle((330, 320, 470, 355), 18, fill=OL)
    for y in (830, 940, 1050):  # parmaklar
        d.rounded_rectangle((610, y, 725, y + 100), 50, fill=SKIN, outline=OL, width=14)
    d.rounded_rectangle((75, 830, 250, 960), 62, fill=SKIN, outline=OL, width=14)  # başparmak

    # SMS balonu: 6 haneli kod
    d.rounded_rectangle((195, 420, 605, 750), 50, fill=(255, 226, 110, 255), outline=OL, width=12)
    d.polygon([(230, 744), (215, 810), (310, 744)], fill=(255, 226, 110, 255), outline=OL, width=10)
    d.text((400, 495), "SMS KODU", font=font(60), fill=OL, anchor="mm")
    code = "482913"
    start = [0.12 + i * 0.08 for i in range(6)]
    for i, ch in enumerate(code):
        x = 250 + i * 60
        d.text((x, 640), ch, font=font(96), fill=(205, 170, 80, 255) if t >= start[i] else OL, anchor="mm")

    # sahte bankacı
    cx, cy = 1390, 560
    d.rounded_rectangle((cx - 280, 800, cx + 280, 1184), 160, fill=(46, 62, 105, 255), outline=OL, width=16)
    d.polygon([(cx - 90, 808), (cx + 90, 808), (cx, 990)], fill=WHITE, outline=OL, width=10)
    d.polygon([(cx - 30, 825), (cx + 30, 825), (cx + 48, 950), (cx, 1000), (cx - 48, 950)], fill=RED, outline=OL, width=8)
    ell(d, cx, cy, 245, 265, fill=SKIN, outline=OL, width=16)
    d.chord((cx - 245, cy - 265, cx + 245, cy + 100), 180, 360, fill=(40, 34, 44, 255), outline=OL, width=12)
    d.rounded_rectangle((cx - 225, cy - 75, cx + 225, cy + 40), 56, fill=OL)  # hırsız maskesi
    grin = _e((t - 0.55) / 0.3)
    for s in (-1, 1):
        ell(d, cx + s * 90, cy - 18, 44, 34, fill=WHITE)
        ell(d, cx + s * 90 - 20, cy - 18, 18, 18, fill=OL)
    mh = 35 + 70 * grin
    mw = 85 + 60 * grin
    d.chord((cx - mw, cy + 120 - mh, cx + mw, cy + 120 + mh), 0, 180, fill=WHITE, outline=OL, width=14)
    # kulaklık + mikrofon
    d.arc((cx - 275, cy - 300, cx + 275, cy + 200), 180, 360, fill=OL, width=34)
    for s in (-1, 1):
        d.rounded_rectangle((cx + s * 250 - 50, cy - 90, cx + s * 250 + 50, cy + 90), 44, fill=(120, 128, 150, 255), outline=OL, width=14)
    d.line([(cx - 260, cy + 80), (cx - 235, cy + 180), (cx - 170, cy + 200)], fill=OL, width=20, joint="curve")
    ell(d, cx - 165, cy + 200, 34, 28, fill=OL)

    # hesap bakiyesi
    money = int(round(25000 * (1 - lost) / 100) * 100)
    d.rounded_rectangle((760, 940, 1150, 1130), 50, fill=CARD, outline=OL, width=14)
    d.text((955, 1035), "₺" + f"{money:,}".replace(",", "."), font=font(86),
           fill=_mix(OL, RED, lost), anchor="mm")

    # okunan rakamlar sahtekâra uçar
    for i, ch in enumerate(code):
        p = (t - start[i]) / 0.3
        if 0 < p < 1:
            q = _e(p)
            x = 250 + i * 60 + (1120 - 250 - i * 60) * q
            y = 640 + (560 - 640) * q - 260 * math.sin(math.pi * q)
            ell(d, x, y, 66, 66, fill=CARD, outline=OL, width=12)
            d.text((x, y), ch, font=font(88), fill=RED, anchor="mm")

    # paralar bakiyeden sahtekâra
    for k in range(5):
        p = (t - 0.68 - k * 0.045) / 0.2
        if p > 0:
            q = _e(p)
            ex, ey = 1220 + k * 90, 1080 - (k % 2) * 80
            x = 955 + (ex - 955) * q
            y = 970 + (ey - 970) * q - 250 * math.sin(math.pi * q)
            _note(d, x, y)

    late = t >= 0.75
    lab = "PARA GİTTİ" if late else "KODU OKUYO"
    f = font(90)
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 45, 50, W / 2 + tw / 2 + 45, 190), 60,
                        fill=RED if late else CARD, outline=OL, width=14)
    d.text((W / 2, 120), lab, font=f, fill=WHITE if late else OL, anchor="mm")
    return down(im)
