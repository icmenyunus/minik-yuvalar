"""Canlı sahne: az inik lastik gözle normal görünür, saat düşüğü gösterir; sonra araba geç durur, yalpalar, yakıtı çok yakar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
CREAM, RED, GREEN, YEL = (250, 246, 240, 255), (232, 64, 56, 255), (60, 185, 110, 255), (255, 198, 50, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _label(d, text, col):
    f = font(90)
    tw = f.getlength(text)
    d.rounded_rectangle((W / 2 - tw / 2 - 55, 55, W / 2 + tw / 2 + 55, 205), 65, fill=CREAM, outline=OL, width=14)
    d.text((W / 2, 130), text, font=f, fill=col, anchor="mm")


def _wheel(d, cx, gy, R, sag, turn=0.0):
    """alt tarafı hafif yayılan lastik; merkez sag kadar iner"""
    cy = gy - R + sag
    pts = []
    for i in range(120):
        a = i * math.pi / 60
        low = max(0.0, math.sin(a))
        x = cx + R * math.cos(a) * (1 + sag / R * 1.3 * low ** 3)
        pts.append((x, min(gy, cy + R * math.sin(a))))
    d.polygon(pts, fill=(50, 50, 60, 255))
    d.line(pts + pts[:2], fill=OL, width=16, joint="curve")
    ell(d, cx, cy, R * 0.62, R * 0.62, fill=(205, 212, 224, 255), outline=OL, width=14)
    for k in range(5):
        a = turn + k * 2 * math.pi / 5 - math.pi / 2
        ell(d, cx + R * 0.36 * math.cos(a), cy + R * 0.36 * math.sin(a), R * 0.13, R * 0.13, fill=(110, 118, 138, 255), outline=OL, width=8)
    ell(d, cx, cy, R * 0.14, R * 0.14, fill=(150, 158, 175, 255), outline=OL, width=10)


def _look(t):
    """1. bölüm: göz bakar, normal sanır; basınç saati düşüğü gösterir"""
    im = Image.new("RGBA", (W, H), (178, 218, 242, 255))
    d = ImageDraw.Draw(im)
    gy = 1070
    d.rectangle((0, gy, W, H), fill=(140, 140, 150, 255))
    d.line((0, gy, W, gy), fill=OL, width=14)
    reveal = _e((t - 0.16) / 0.14)
    wx = 560
    _wheel(d, wx, gy, 360, 34)

    # yüz: önce memnun, sonra şaşkın
    px, py = 1400, 500
    d.rounded_rectangle((px - 210, py + 170, px + 210, gy + 90), 150, fill=(70, 130, 215, 255), outline=OL, width=16)
    ell(d, px, py, 210, 210, fill=(247, 205, 165, 255), outline=OL, width=16)
    d.chord((px - 214, py - 220, px + 214, py + 60), 195, 345, fill=(90, 55, 40, 255), outline=OL, width=14)
    look = 1 - reveal
    for ex in (px - 80, px + 80):
        ell(d, ex, py - 10, 52, 46 + 14 * reveal, fill=WHITE, outline=OL, width=12)
        ell(d, ex - 20, py - 10 + 6 * look, 23, 23, fill=OL)
    if reveal < 0.5:
        d.arc((px - 75, py + 30, px + 75, py + 130), 20, 160, fill=OL, width=18)
    else:
        ell(d, px, py + 115, 42, 52, fill=(150, 50, 60, 255), outline=OL, width=12)

    if reveal > 0:                                        # basınç saati büyüyerek gelir
        gx, gyy, r = 960, 560, 230 * reveal
        ell(d, gx, gyy, r, r, fill=CREAM, outline=OL, width=18)
        if reveal > 0.6:
            box = (gx - r + 30, gyy - r + 30, gx + r - 30, gyy + r - 30)
            d.arc(box, 150, 250, fill=RED, width=52)
            d.arc(box, 250, 290, fill=YEL, width=52)
            d.arc(box, 290, 390, fill=GREEN, width=52)
            a = math.radians(325 - 100 * _e((t - 0.24) / 0.12))
            d.line((gx, gyy, gx + math.cos(a) * r * 0.72, gyy + math.sin(a) * r * 0.72), fill=OL, width=28)
            ell(d, gx, gyy, 36, 36, fill=OL)
            d.text((gx, gyy + 115), "BAR", font=font(64), fill=OL, anchor="mm")
    _label(d, "NORMAL GİBİ..." if t < 0.24 else "AMA İNİK!", OL if t < 0.24 else RED)
    return im


def _drive(t):
    """2. bölüm: fren mesafesi uzar, araba yalpalar, yakıt hızla azalır"""
    im = Image.new("RGBA", (W, H), (178, 218, 242, 255))
    d = ImageDraw.Draw(im)
    gy = 990
    d.rectangle((0, gy - 30, W, H), fill=(105, 105, 118, 255))
    d.line((0, gy - 30, W, gy - 30), fill=OL, width=14)
    for x in range(60, W, 300):
        d.rounded_rectangle((x, 1110, x + 150, 1140), 14, fill=WHITE)

    p = min(1.0, max(0.0, (t - 0.45) / 0.47))
    s = 1 - (1 - p) ** 2                                  # yavaşlayarak durur
    cx = 330 + 1050 * s

    # normal durma çizgisi
    sx = 1110
    for y in range(520, gy, 80):
        d.line((sx, y, sx, y + 45), fill=GREEN, width=24)
    d.polygon([(sx, 410), (sx + 160, 462), (sx, 515)], fill=GREEN, outline=OL)
    d.line((sx, 400, sx, 540), fill=OL, width=16)

    # fazladan giden mesafe ve yalpalı fren izi
    front = cx + 210
    if front > sx + 20:
        d.rounded_rectangle((sx, 1045, front, 1085), 18, fill=RED, outline=OL, width=8)
    if t > 0.55:
        end = cx - 210
        pts = [(x, gy + 12 + 26 * math.sin(x / 55)) for x in range(360, int(end), 12)]
        if len(pts) > 1:
            d.line(pts, fill=OL, width=24, joint="curve")

    # araba (ayrı katmanda, yalpalasın diye döndürülür)
    car = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c = ImageDraw.Draw(car)
    c.polygon([(cx - 190, 690), (cx - 110, 530), (cx + 110, 530), (cx + 230, 690)], fill=RED, outline=OL)
    c.line([(cx - 190, 690), (cx - 110, 530), (cx + 110, 530), (cx + 230, 690)], fill=OL, width=16, joint="curve")
    c.polygon([(cx - 130, 670), (cx - 80, 570), (cx + 85, 570), (cx + 160, 670)], fill=(200, 232, 250, 255), outline=OL)
    c.rounded_rectangle((cx - 330, 670, cx + 340, 880), 90, fill=RED, outline=OL, width=16)
    c.rounded_rectangle((cx + 270, 725, cx + 332, 785), 20, fill=YEL, outline=OL, width=10)
    brake = 0.55 < t
    c.rounded_rectangle((cx - 326, 720, cx - 270, 800), 20, fill=(255, 40, 40, 255) if brake else (150, 40, 40, 255), outline=OL, width=10)
    for wx in (cx - 200, cx + 210):
        _wheel(c, wx, gy, 130, 20, turn=s * 14)
    wob = math.sin(p * math.pi * 5) * 4.5 * math.sin(p * math.pi) ** 0.5 if 0 < p < 1 else 0
    im.alpha_composite(car.rotate(wob, resample=Image.BICUBIC, center=(cx, gy)))
    d = ImageDraw.Draw(im)
    if 0.6 < t:                                           # yalpa çizgileri
        for k in (0, 1):
            d.arc((cx - 420 - k * 60, 500, cx - 250 - k * 60, 670), 130, 230, fill=OL, width=16)

    # yakıt göstergesi: pompa + boşalan çubuk
    fuel = 0.9 - 0.72 * _e((t - 0.48) / 0.48)
    d.rounded_rectangle((420, 232, 1380, 382), 55, fill=CREAM, outline=OL, width=16)
    d.rounded_rectangle((480, 252, 570, 362), 16, fill=YEL, outline=OL, width=12)
    d.rectangle((498, 270, 552, 305), fill=WHITE, outline=OL, width=8)
    d.line([(570, 287), (608, 302), (608, 345), (628, 345), (628, 270), (604, 250)], fill=OL, width=14, joint="curve")
    d.rounded_rectangle((680, 262, 1320, 352), 40, fill=(215, 212, 208, 255))
    col = GREEN if fuel > 0.55 else YEL if fuel > 0.32 else RED
    d.rounded_rectangle((680, 262, 680 + 640 * fuel, 352), 40, fill=col)
    d.rounded_rectangle((680, 262, 1320, 352), 40, outline=OL, width=12)

    lab = "FREN UZAR" if t < 0.68 else "YOL TUTUŞ BOZULUR" if t < 0.86 else "YAKIT ARTAR"
    _label(d, lab, RED)
    return im


def kisin_lastik_basinci_ken_s2(t=1.0):
    k = _e((t - 0.42) / 0.10)
    im = _look(t) if k <= 0 else _drive(t) if k >= 1 else Image.blend(_look(t), _drive(t), k)
    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), msk)
    ImageDraw.Draw(out).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(out)
