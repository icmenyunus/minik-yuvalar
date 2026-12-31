"""Canlı sahne: deri kesiti — saç kökten uzar (ayda ~1 cm), sonra hızını genetik, yaş ve sağlık etkiler."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

HAIR = (112, 66, 38, 255)
NEW = (232, 140, 50, 255)      # yeni uzayan kısım
SKIN = (246, 196, 160, 255)
RED = (225, 55, 60, 255)
CREAM = (250, 246, 240, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _label(d, cx, cy, s, size, bg):
    f = font(size)
    w = f.getlength(s)
    d.rounded_rectangle((cx - w / 2 - 40, cy - 70, cx + w / 2 + 40, cy + 70), 60, fill=bg, outline=OL, width=12)
    d.text((cx, cy), s, font=f, fill=OL, anchor="mm")


def _dna(d, x, y):
    a = [(x + 42 * math.sin(k / 20 * 2 * math.pi), y - 70 + 7 * k) for k in range(21)]
    b = [(2 * x - px, py) for px, py in a]
    for k in range(2, 20, 3):
        d.line((a[k], b[k]), fill=OL, width=12)
    d.line(a, fill=(70, 160, 235, 255), width=22, joint="curve")
    d.line(b, fill=(160, 90, 210, 255), width=22, joint="curve")


def _cake(d, x, y):
    d.rounded_rectangle((x - 72, y - 8, x + 72, y + 68), 16, fill=(240, 130, 160, 255), outline=OL, width=12)
    d.rounded_rectangle((x - 72, y - 8, x + 72, y + 22), 14, fill=WHITE, outline=OL, width=10)
    d.rectangle((x - 9, y - 52, x + 9, y - 8), fill=(70, 160, 235, 255), outline=OL, width=6)
    ell(d, x, y - 68, 15, 21, fill=(255, 190, 40, 255), outline=OL, width=7)


def _heart(d, x, y):
    pts = []
    for k in range(60):
        a = k / 60 * 2 * math.pi
        px = 16 * math.sin(a) ** 3
        py = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((x + px * 4.6, y - py * 4.6 - 6))
    d.polygon(pts, fill=RED)
    d.line(pts + pts[:2], fill=OL, width=12, joint="curve")


def saci_sik_kestirmek_daha_s1(t=1.0):
    t = min(1.0, max(0.0, t))
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)

    sk, hx = 700, 480                      # deri yüzeyi, saç ekseni
    d.rounded_rectangle((16, sk, W - 16, H - 16), 52, fill=SKIN)
    d.rectangle((16, sk, W - 16, sk + 60), fill=SKIN)
    d.rounded_rectangle((16, sk + 220, W - 16, H - 16), 52, fill=(236, 170, 135, 255))
    d.line((16, sk, W - 16, sk), fill=OL, width=14)
    for x in (130, 870, 1130, 1400, 1660):   # deri dokusu
        ell(d, x, sk + 120 + (x % 3) * 30, 26, 14, fill=(230, 160, 128, 255))

    # kök kesesi
    d.polygon([(hx - 70, sk + 7), (hx + 70, sk + 7), (hx + 105, 990), (hx - 105, 990)], fill=(222, 140, 112, 255), outline=OL)
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 7)
    ell(d, hx, 1010, 135 + 18 * pulse, 115 + 18 * pulse, fill=(255, 226, 110, 255))   # kök parlar
    ell(d, hx, 1010, 110, 95, fill=(200, 80, 90, 255), outline=OL, width=14)

    g = _e((t - 0.1) / 0.5)                # 1 aylık uzama
    old, cm = 190, 230
    base, tip = 990, sk - old - cm * g
    mid = sk - cm * g                      # yeni kısmın üst sınırı (deri üstünde)
    d.rounded_rectangle((hx - 40, tip - 14, hx + 40, base + 20), 36, fill=HAIR, outline=OL, width=14)
    if g > 0.02:
        d.rectangle((hx - 26, mid, hx + 26, sk - 7), fill=NEW)
        d.line((hx - 33, mid, hx + 33, mid), fill=OL, width=10)
    d.rectangle((hx - 26, sk + 7, hx + 26, base), fill=NEW)
    for k in range(4):                     # kökten yukarı itilen hücreler
        p = (t * 4 + k / 4) % 1
        ell(d, hx, 1010 - 270 * p, 17, 22, fill=(255, 226, 110, 255), outline=OL, width=6)

    # cetvel: 1 cm
    rx = 660
    d.rounded_rectangle((rx, sk - old - cm - 60, rx + 120, sk - old + 60), 24, fill=(255, 214, 70, 255), outline=OL, width=12)
    for k in range(11):
        y = sk - old - cm * k / 10
        d.line((rx, y, rx + (70 if k in (0, 10) else 45 if k == 5 else 28), y), fill=OL, width=12 if k in (0, 10) else 7)
    for y in (sk - old, sk - old - cm):
        for x in range(hx + 55, rx, 40):
            d.line((x, y, x + 22, y), fill=OL, width=9)
    if g > 0.05:                           # büyüme oku
        x = 330
        y0, y1 = sk - old, tip
        d.line((x, y0, x, y1 + 30), fill=RED, width=30)
        h = min(60, y0 - y1)
        d.polygon([(x, y1), (x - 48, y1 + h), (x + 48, y1 + h)], fill=RED, outline=OL, width=8)

    if t > 0.42:
        _label(d, 500, 125, "AYDA ~1 CM", 90, (255, 214, 70, 255))

    out = _e((t - 0.66) / 0.08)
    if out < 1:                            # takvim: günler akar
        s = 1 - out
        cx, cy = 1340, 380
        box = lambda a, b, c, e: (cx + a * s, cy + b * s, cx + c * s, cy + e * s)
        d.rounded_rectangle(box(-260, -240, 260, 260), 50 * s, fill=CREAM, outline=OL, width=14)
        d.rounded_rectangle(box(-260, -240, 260, -100), 50 * s, fill=RED, outline=OL, width=14)
        for a in (-140, 140):
            d.rounded_rectangle(box(a - 24, -290, a + 24, -180), 22 * s, fill=(150, 156, 170, 255), outline=OL, width=8)
        if s > 0.1:
            d.text((cx, cy + 80 * s), str(1 + round(29 * g)), font=font(230 * s), fill=OL, anchor="mm")
    if t > 0.69:                           # hız göstergesi + etkenler
        a_in = _e((t - 0.69) / 0.07)
        cx, cy, r = 1340, 450, 290 * (0.4 + 0.6 * a_in)
        py = cy - 40
        ell(d, cx, py, r + 30, r + 30, fill=CREAM, outline=OL, width=14)
        box = (cx - r + 30, py - r + 30, cx + r - 30, py + r - 30)
        for a0, a1, col in ((150, 230, (240, 100, 90, 255)), (230, 310, (255, 200, 60, 255)), (310, 390, (70, 195, 120, 255))):
            d.arc(box, a0, a1, fill=col, width=int(r * 0.22))
        # ibre: her etkende oynar
        ang = 270 - 75 * _e((t - 0.75) / 0.06) + 135 * _e((t - 0.84) / 0.06) - 60 * _e((t - 0.93) / 0.06)
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d.polygon([(cx + c * r * 0.72, py + s * r * 0.72), (cx - s * 28, py + c * 28), (cx + s * 28, py - c * 28)], fill=OL)
        ell(d, cx, py, 42, 42, fill=RED, outline=OL, width=12)
        d.text((cx, py + r * 0.6), "HIZ", font=font(90), fill=OL, anchor="mm")
        for i, (icon, start) in enumerate(((_dna, 0.73), (_cake, 0.82), (_heart, 0.91))):
            p = _e((t - start) / 0.07)
            if p <= 0:
                continue
            x, y = 1080 + 260 * i, 920 + 120 * (1 - p)
            active = start <= t < start + 0.09 and t < 0.99
            ell(d, x, y, 115, 115, fill=(255, 236, 150, 255) if active else CREAM, outline=OL, width=14)
            icon(d, x, y)
    return down(im)
