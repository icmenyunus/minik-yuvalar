"""Canlı sahne: hava soğudukça termometre düşer, lastiğin içindeki hava yavaşlar, lastik çöker, basınç saati her 10 derecede 0,1 bar iner."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)) + (255,)


def _label(d, cx, text, col):
    d.rounded_rectangle((cx - 230, 1010, cx + 230, 1150), 50, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.text((cx, 1080), text, font=font(84), fill=col, anchor="mm")


def kisin_lastik_basinci_ken_s1(t=1.0):
    W, H = 1800, 1200
    a, b = _e((t - 0.10) / 0.23), _e((t - 0.45) / 0.21)    # iki kademe: 20→10→0 derece
    cold = (a + b) / 2
    temp = round(20 - 20 * cold)
    bar = 2.3 - 0.2 * cold
    red, blue = (232, 70, 60), (40, 120, 225)
    heat = _mix(red, blue, cold)

    im = Image.new("RGBA", (W, H), _mix((255, 222, 160), (150, 196, 236), cold))
    d = ImageDraw.Draw(im)
    gy = 920                                                 # zemin
    d.rectangle((0, gy, W, H), fill=_mix((150, 140, 136), (232, 244, 252), cold))
    d.line((0, gy, W, gy), fill=OL, width=14)
    for i in range(46):                                      # kar taneleri
        if cold > 0.05:
            x = (i * 397 + 90) % 1740 + 30 + 18 * math.sin(t * 9 + i)
            y = (i * 233 + t * 900) % 880 + 20
            r = (8 + i % 4 * 3) * min(1.0, cold * 1.6)
            ell(d, x, y, r, r, fill=WHITE)

    # lastik: basınç düştükçe alt kısmı yayılır (görünsün diye abartılı)
    cx, R = 900, 390
    sag = 10 + 90 * cold
    cy = gy - R + sag

    def ring(r, floor, spread):
        pts = []
        for i in range(180):
            an = i * math.pi / 90
            x, y = cx + r * math.cos(an), cy + r * math.sin(an)
            low = max(0.0, math.sin(an)) ** 4
            x += spread * low * math.cos(an) * 2.2
            pts.append((x, min(y, floor)))
        return pts

    def shape(pts, fill, width):
        d.polygon(pts, fill=fill)
        d.line(pts + pts[:2], fill=OL, width=width, joint="curve")

    shape(ring(R, gy, sag * 0.8), (52, 50, 62, 255), 16)
    shape(ring(R - 80, gy - 55, sag * 0.6), _mix((255, 214, 170), (196, 226, 250), cold), 12)   # kesit: hava boşluğu
    shape(ring(180, gy, 0), (196, 204, 216, 255), 16)        # jant
    for k in range(5):
        an = -math.pi / 2 + k * 2 * math.pi / 5
        ell(d, cx + 98 * math.cos(an), cy + 98 * math.sin(an), 46, 46, fill=(120, 128, 146, 255), outline=OL, width=10)
    ell(d, cx, cy, 38, 38, fill=(235, 238, 245, 255), outline=OL, width=10)

    # hava tanecikleri: sıcakken hızlı ve yaygın, soğukken yavaş
    amp = 26 - 19 * cold
    phase = t * 46 - 22 * cold * t
    for i in range(18):
        an = i * math.pi / 9 + 0.1
        rr = 245 + (18 if i % 2 else -18)
        x = cx + rr * math.cos(an) + amp * math.sin(phase + i * 2.3)
        y = cy + rr * math.sin(an) + amp * math.cos(phase * 1.2 + i * 1.7)
        y = min(y, gy - 90)
        if amp > 9:                                          # hız izi
            dx, dy = math.cos(phase + i * 2.3), -math.sin(phase * 1.2 + i * 1.7)
            d.line((x - dx * amp * 2, y - dy * amp * 2, x, y), fill=heat, width=10)
        ell(d, x, y, 24, 24, fill=heat, outline=OL, width=8)

    # termometre
    tx = 270

    def level(v):
        return 720 - (v + 10) / 40 * 500

    d.rounded_rectangle((tx - 62, 140, tx + 62, 800), 62, fill=WHITE, outline=OL, width=16)
    ell(d, tx, 830, 115, 115, fill=WHITE, outline=OL, width=16)
    ell(d, tx, 830, 82, 82, fill=heat)
    d.rectangle((tx - 30, level(20 - 20 * cold), tx + 30, 800), fill=heat)
    for v in (0, 10, 20):
        d.line((tx + 62, level(v), tx + 120, level(v)), fill=OL, width=14)
    _label(d, tx, f"{temp}°C", heat)

    # basınç saati
    gx, gcy, gr = 1530, 450, 220
    d.line((gx, gcy + gr, gx, gcy + gr + 110), fill=OL, width=56)
    ell(d, gx, gcy, gr, gr, fill=(250, 246, 240, 255), outline=OL, width=22)

    def ang(v):                                              # 2,0 sol alt … 2,4 sağ alt
        return math.radians(150 + (v - 2.0) / 0.4 * 240)

    d.arc((gx - 188, gcy - 188, gx + 188, gcy + 188), 150, math.degrees(ang(2.15)), fill=(232, 70, 60, 255), width=26)
    for k in range(5):
        an = ang(2.0 + k * 0.1)
        d.line((gx + 148 * math.cos(an), gcy + 148 * math.sin(an), gx + 188 * math.cos(an), gcy + 188 * math.sin(an)), fill=OL, width=16)
    an = ang(bar)
    d.line((gx, gcy, gx + 160 * math.cos(an), gcy + 160 * math.sin(an)), fill=heat, width=28)
    ell(d, gx, gcy, 36, 36, fill=OL)
    _label(d, gx, f"{bar:.1f}".replace(".", ",") + " BAR", heat)

    # yuvarlak köşeli pencere
    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.putalpha(msk)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
