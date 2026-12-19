"""Canlı sahne: kırmızı ışıkta sürücü vites kolunu D→N→D→N oynatır, kolda tık tık işaretleri çıkar."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def kirmizida_otomatik_vites_kanca(t=1.0, light=(235, 40, 45, 255)):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)
    d.rectangle((24, 1000, W - 24, H - 24), fill=(120, 124, 140, 255))
    d.line((24, 1000, W - 24, 1000), fill=OL, width=12)
    # sağ: trafik lambası
    tx = 1400
    d.rectangle((tx - 20, 560, tx + 20, 1000), fill=(70, 72, 86, 255), outline=OL, width=10)
    d.rounded_rectangle((tx - 130, 160, tx + 130, 620), 50, fill=(50, 52, 66, 255), outline=OL, width=16)
    pulse = 0.5 + 0.5 * math.sin(t * math.pi * 8)
    for k, c in enumerate(((235, 40, 45), (250, 190, 40), (60, 200, 100))):
        cy = 270 + k * 140
        if k == 0:
            for g in range(4, 0, -1):
                ell(d, tx, cy, 62 + g * 14, 62 + g * 14, fill=c + (int(30 + 20 * pulse),))
            ell(d, tx, cy, 62, 62, fill=light, outline=OL, width=10)
        else:
            ell(d, tx, cy, 62, 62, fill=(80, 80, 92, 255), outline=OL, width=10)
    # sol: vites paneli
    d.rounded_rectangle((200, 180, 800, 1040), 60, fill=(64, 68, 84, 255), outline=OL, width=16)
    d.rounded_rectangle((470, 280, 570, 920), 50, fill=(20, 20, 28, 255), outline=OL, width=10)
    ys = {"P": 340, "R": 480, "N": 620, "D": 760}
    yN, yD = ys["N"], ys["D"]
    y = yD                          # D→N→D→N→D→N
    y += (yN - yD) * _e(t / 0.15)
    y += (yD - yN) * _e((t - 0.3) / 0.15)
    y += (yN - yD) * _e((t - 0.5) / 0.15)
    y += (yD - yN) * _e((t - 0.7) / 0.15)
    y += (yN - yD) * _e((t - 0.85) / 0.15)
    active = "N" if abs(y - yN) < abs(y - yD) else "D"
    for k, yy in ys.items():
        if k == active:
            ell(d, 680, yy, 52, 52, fill=(235, 40, 45, 255) if k == "N" else (60, 200, 100, 255), outline=OL, width=8)
            d.text((680, yy), k, font=font(80), fill=(255, 255, 255, 255), anchor="mm")
        else:
            d.text((680, yy), k, font=font(80), fill=(230, 232, 240, 255), anchor="mm")
    # kol, topuz, el
    d.line((520, y, 520, 960), fill=(170, 175, 190, 255), width=36)
    ell(d, 520, y - 30, 70, 80, fill=(30, 30, 40, 255), outline=OL, width=14)
    ell(d, 470, y - 20, 95, 75, fill=(246, 196, 160, 255), outline=OL, width=14)
    for i in range(3):
        ell(d, 410 - i * 6, y - 55 + i * 38, 42, 22, fill=(246, 196, 160, 255), outline=OL, width=10)
    d.rounded_rectangle((60, y - 70, 400, y + 20), 40, fill=(240, 150, 60, 255), outline=OL, width=14)
    # tık tık işaretleri
    for c in (0.15, 0.45, 0.65, 1.0):
        a = max(0.0, 1 - abs(t - c) / 0.06)
        if a > 0:
            r = 30 + 30 * (1 - a)
            for s in (-1, 1):
                d.line((520 + s * (90 + r), y - 120, 520 + s * (130 + r), y - 160), fill=(255, 200, 40, 255), width=14)
                d.line((520 + s * (110 + r), y - 60, 520 + s * (170 + r), y - 60), fill=(255, 200, 40, 255), width=14)
    f = font(80)
    lab = "KIRMIZI"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 40, W / 2 + tw / 2 + 40, 150), 50, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 55), lab, font=f, fill=(225, 50, 60, 255))
    return down(im)
