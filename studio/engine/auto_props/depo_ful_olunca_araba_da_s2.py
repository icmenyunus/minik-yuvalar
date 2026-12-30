"""Canlı sahne: dolu depo yakıtı azıcık artırır; asıl sert gaz, ani fren ve inik lastik yakıt çubuğunu fırlatır."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

BLUE = (70, 160, 235, 255)
RED = (228, 60, 60, 255)
FUEL = (255, 176, 30, 255)
CARD = (250, 246, 240, 255)
TYRE = (55, 55, 68, 255)
RIM = (205, 210, 220, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _wheel(d, x, ground, r, spin, flat=0.0):
    """flat 0–1: lastik iner, alt tarafı yere yayılır"""
    drop = 55 * flat
    cy = ground - r + drop
    pts = []                                          # inerken alt taraf düzleşir, yanlar pörtler
    for i in range(72):
        a = i * math.pi / 36
        sx = 1 + 0.4 * flat * max(0.0, math.sin(a)) ** 0.5
        pts.append((x + math.cos(a) * r * sx, min(ground, cy + math.sin(a) * r)))
    d.polygon(pts, fill=TYRE)
    d.line(pts + pts[:2], fill=OL, width=16, joint="curve")
    ell(d, x, cy, 58, 58, fill=RIM, outline=OL, width=12)
    for k in range(3):
        a = spin + k * math.pi / 3
        dx, dy = math.cos(a) * 46, math.sin(a) * 46
        d.line((x - dx, cy - dy, x + dx, cy + dy), fill=OL, width=10)


def _body(braking):
    g = Image.new("RGBA", (1100, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.polygon([(200, 300), (320, 110), (700, 110), (870, 300)], fill=BLUE)
    d.line([(200, 300), (320, 110), (700, 110), (870, 300)], fill=OL, width=16, joint="curve")
    glass = (205, 235, 250, 255)
    d.polygon([(275, 285), (355, 155), (495, 155), (495, 285)], fill=glass, outline=OL, width=10)
    d.polygon([(545, 285), (545, 155), (675, 155), (785, 285)], fill=glass, outline=OL, width=10)
    d.rounded_rectangle((50, 280, 1050, 500), 90, fill=BLUE, outline=OL, width=16)
    ell(d, 1010, 370, 26, 40, fill=(255, 232, 120, 255), outline=OL, width=10)
    d.rounded_rectangle((62, 325, 112, 420), 20, fill=RED if braking else (150, 60, 70, 255), outline=OL, width=10)
    # dolu depo penceresi
    d.rounded_rectangle((405, 340, 675, 440), 30, fill=FUEL, outline=OL, width=12)
    d.line((430, 365, 570, 365), fill=(255, 225, 130, 255), width=14)
    return g


def _pedal(d, cx, cy, press, color):
    """yakın plan: ayakkabı pedala basar"""
    d.rectangle((cx - 230, cy + 150, cx + 230, cy + 240), fill=(120, 124, 140, 255))
    px, py = cx + 25, cy + 20 + 85 * press
    d.line((px + 20, py + 30, cx + 80, cy + 170), fill=OL, width=44)
    d.rounded_rectangle((px - 95, py, px + 125, py + 55), 22, fill=color, outline=OL, width=12)
    d.line((px - 50, py - 90, px - 135, py - 260), fill=OL, width=120)          # bacak
    d.line((px - 50, py - 90, px - 135, py - 260), fill=(75, 85, 120, 255), width=88)
    d.rounded_rectangle((px - 125, py - 110, px + 110, py - 4), 50, fill=(240, 240, 245, 255), outline=OL, width=14)
    d.line((px - 115, py - 34, px + 100, py - 34), fill=OL, width=10)
    if press > 0.6:
        ax = cx - 130                                   # basma oku (pedalın solunda)
        d.line((ax, cy - 20, ax, cy + 70), fill=RED, width=34)
        d.polygon([(ax - 46, cy + 60), (ax + 46, cy + 60), (ax, cy + 130)], fill=RED)


def _inset(phase, p, flat):
    s = 460
    g = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rectangle((0, 0, s, s), fill=CARD)
    c = s / 2
    if phase == 0:                                    # dolu depo göstergesi
        cy = c + 90
        box = (c - 170, cy - 170, c + 170, cy + 170)
        d.pieslice(box, 180, 360, fill=WHITE, outline=OL, width=14)
        d.pieslice(box, 320, 360, fill=FUEL, outline=OL, width=10)
        a = math.radians(345)
        d.line((c, cy, c + math.cos(a) * 140, cy + math.sin(a) * 140), fill=RED, width=24)
        ell(d, c, cy, 30, 30, fill=OL)
    elif phase == 1:
        _pedal(d, c, c, _e(p / 0.4), (90, 190, 120, 255))
    elif phase == 2:
        _pedal(d, c, c, _e(p / 0.3), RED)
    else:                                             # inik lastik yakın plan
        _wheel(d, c, 370, 130, 0.4, flat)
        d.line((30, 376, s - 30, 376), fill=OL, width=16)
        if flat > 0.5:
            for sx in (-1, 1):
                for dy, ln in ((300, 34), (245, 30)):
                    d.line((c + sx * 165, dy, c + sx * (165 + ln), dy - 24), fill=RED, width=18)
    m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(m).ellipse((4, 4, s - 4, s - 4), fill=255)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    out.paste(g, (0, 0), m)
    ImageDraw.Draw(out).ellipse((4, 4, s - 4, s - 4), outline=OL, width=16)
    return out


def depo_ful_olunca_araba_da_s2(t=1.0):
    W, H = 1800, 1200
    t = min(1.0, max(0.0, t))
    starts = (0.0, 0.2, 0.47, 0.74, 1.0)
    phase = max(i for i in range(4) if t >= starts[i])
    p = (t - starts[phase]) / (starts[phase + 1] - starts[phase])   # sahne içi ilerleme
    flat = _e((t - 0.74) / 0.18)

    sc = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(sc)
    gy = 880
    d.rectangle((0, gy - 40, W, H), fill=(150, 152, 165, 255))
    d.line((0, gy - 40, W, gy - 40), fill=OL, width=14)

    # yol çizgileri: gazda hızlanır, frende durur
    dist = 500 * min(t, 0.2) + 2600 * max(0.0, min(t, 0.47) - 0.2)
    b = min(1.0, max(0.0, (t - 0.47) / 0.14))
    dist += 2600 * 0.14 * (b - b * b / 2) + 900 * max(0.0, t - 0.74)
    for x in range(-400, W + 400, 300):
        xx = x - dist % 300
        d.rounded_rectangle((xx, gy + 25, xx + 140, gy + 50), 12, fill=WHITE)

    x0, pitch, lift = 190.0, 0.0, 0.0
    if phase == 1:                  # sert gaz: öne fırlar, burun kalkar
        k = _e(p / 0.35)
        x0 += 200 * k
        pitch = 7 * k * (1 - _e((p - 0.85) / 0.15))
    elif phase == 2:                # ani fren: burun dalar
        x0 += 200 + 80 * _e(p / 0.4)
        pitch = -8 * _e(p / 0.25) * (1 - 0.3 * _e((p - 0.75) / 0.25))
    elif phase == 3:                # inik lastik: arka çöker
        x0 += 280 - 280 * _e(p / 0.4)
        pitch = -2.5 * flat
        lift = 22 * flat
    wx1, wx2 = x0 + 260, x0 + 820

    if phase == 2:                  # fren izleri
        k = _e(p / 0.35)
        for wx in (wx1, wx2):
            d.line((wx - 300 * k, gy - 4, wx, gy - 4), fill=OL, width=24)
    if phase == 1:                  # hız çizgileri + egzoz dumanı
        k = _e(p / 0.3)
        for y, ln in ((500, 150), (590, 220), (680, 120)):
            d.line((x0 - 20 - ln * k, y, x0 - 20, y), fill=WHITE, width=22)
        for i in range(4):
            q = (p * 2.2 + i / 4) % 1.0
            r = (30 + 65 * q) * k
            if r > 8:
                ell(d, x0 + 30 - 190 * q, 760 - 90 * q, r, r * 0.85, fill=(150, 150, 165, 255), outline=OL, width=10)

    body = _body(phase == 2).rotate(pitch, resample=Image.BICUBIC, center=(540, 450))
    sc.alpha_composite(body, (int(x0), int(300 + lift)))
    d = ImageDraw.Draw(sc)
    spin = dist / 120
    _wheel(d, wx1, gy, 120, spin, flat)
    _wheel(d, wx2, gy, 120, spin)

    # yakın plan büyüteci
    pop = 1.0 if phase == 0 else 0.7 + 0.3 * _e(p / 0.2)
    ins = _inset(phase, p, flat)
    n = int(460 * pop)
    sc.alpha_composite(ins.resize((n, n), Image.LANCZOS), (1500 - n // 2, 290 - n // 2))
    d = ImageDraw.Draw(sc)

    # neden etiketi
    lab = ("DOLU DEPO: AZ", "SERT GAZ", "ANİ FREN", "İNİK LASTİK")[phase]
    col = OL if phase == 0 else RED
    f = font(90)
    tw = f.getlength(lab)
    d.rounded_rectangle((70, 70, 70 + tw + 110, 230), 60, fill=CARD, outline=OL, width=14)
    d.text((125 + tw / 2, 150), lab, font=f, fill=col, anchor="mm")

    # yakıt tüketimi çubuğu: her olayda birikir
    level = 0.04 + 0.04 * _e(t / 0.15) + 0.32 * _e((t - 0.22) / 0.14) + 0.28 * _e((t - 0.50) / 0.14) + 0.30 * _e((t - 0.78) / 0.16)
    d.rounded_rectangle((60, 985, W - 60, 1150), 55, fill=CARD, outline=OL, width=14)
    d.text((270, 1068), "YAKIT", font=font(84), fill=OL, anchor="mm")
    bx0, bx1 = 480, W - 110
    d.rounded_rectangle((bx0, 1022, bx1, 1114), 36, fill=WHITE)
    col = FUEL if level < 0.4 else (245, 120, 40, 255) if level < 0.7 else RED
    d.rounded_rectangle((bx0, 1022, bx0 + max(80, (bx1 - bx0) * level), 1114), 36, fill=col)
    d.rounded_rectangle((bx0, 1022, bx1, 1114), 36, outline=OL, width=12)

    # yuvarlak köşeli pencere
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.paste(sc, (0, 0), m)
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
