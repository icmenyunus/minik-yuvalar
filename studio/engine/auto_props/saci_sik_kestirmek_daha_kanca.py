"""Canlı sahne: hızlı uzasın diye iki haftada bir berbere giden kişinin saçı her kesimde daha da kısalır."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

HAIR = (112, 66, 38, 255)
SKIN = (247, 205, 165, 255)
RED = (225, 55, 60, 255)
CUTS = ((0.14, 0.34, 370, 250), (0.45, 0.62, 285, 160), (0.73, 0.87, 195, 60))  # başla, bitir, önce, sonra


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _length(t):
    """saç boyu: kesimde kısalır, arada yalnızca azıcık uzar"""
    L, prev_end = 370, 0.0
    for a, b, before, after in CUTS:
        if t < a:
            return L + (before - L) * _e((t - prev_end) / (a - prev_end))
        if t < b:
            return before + (after - before) * _e((t - a) / (b - a))
        L, prev_end = after, b
    return L


def _tuft(d, x, y, ang):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(x + c * u - s * v, y + s * u + c * v) for u, v in ((-55, 0), (-15, -24), (55, -6), (10, 2), (45, 24), (-20, 18))]
    d.polygon(pts, fill=HAIR, outline=OL, width=8)


def _scissors(d, x, y, op):
    """makas: uçları sola bakar, (x, y) kesen ağız"""
    px, py = x + 150, y
    for sg in (-1, 1):
        a = sg * op
        c, s = math.cos(a), math.sin(a)
        rot = lambda u, v: (px + c * u - s * v, py + s * u + c * v)
        d.polygon([rot(-190, 0), rot(10, -30), rot(30, 0), rot(10, 14)], fill=(215, 222, 232, 255), outline=OL, width=12)
        hx, hy = rot(150, sg * 12)
        d.line((rot(10, 0), rot(100, sg * 10)), fill=OL, width=44)
        ell(d, hx, hy, 68, 52, outline=OL, width=50)
        ell(d, hx, hy, 56, 40, outline=RED, width=26)
    ell(d, px, py, 18, 18, fill=(150, 156, 170, 255), outline=OL, width=8)


def saci_sik_kestirmek_daha_kanca(t=1.0):
    t = min(1.0, max(0.0, t))
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(190, 226, 220, 255), outline=OL, width=16)

    cx, cy = 600, 470
    L = _length(t)
    bottom = cy + 110 + L
    sad = _e((t - 0.84) / 0.12)

    # berber önlüğü
    d.polygon([(cx - 130, 720), (cx + 130, 720), (cx + 430, 920), (cx + 500, 1184), (cx - 500, 1184), (cx - 430, 920)],
              fill=(245, 110, 100, 255), outline=OL, width=16)
    d.rectangle((cx - 90, 640, cx + 90, 760), fill=SKIN, outline=OL, width=14)
    # arka saç
    d.rounded_rectangle((cx - 310, cy - 310, cx + 310, bottom), 210 if L > 140 else 160, fill=HAIR, outline=OL, width=16)
    # kulaklar + yüz
    for sg in (-1, 1):
        ell(d, cx + sg * 232, cy + 40, 45, 62, fill=SKIN, outline=OL, width=14)
    ell(d, cx, cy + 20, 235, 255, fill=SKIN, outline=OL, width=16)
    # kahkül
    d.chord((cx - 250, cy - 260, cx + 250, cy + 60), 180, 360, fill=HAIR, outline=OL, width=14)
    for sg in (-1, 1):
        ex = cx + sg * 90
        ell(d, ex, cy + 30, 24 + 8 * sad, 28 + 10 * sad, fill=OL)
        ell(d, ex - 8, cy + 18, 8, 8, fill=WHITE)
        d.line((ex - 50, cy - 40 - sg * 24 * sad, ex + 50, cy - 40 + sg * 24 * sad), fill=OL, width=14)
        ell(d, cx + sg * 145, cy + 105, 40, 24, fill=(240, 150, 135, 255))
    if sad < 0.5:
        d.arc((cx - 90, cy + 50, cx + 90, cy + 180), 25, 155, fill=OL, width=16)
    else:
        ell(d, cx, cy + 165, 48, 20 + 40 * sad, fill=(120, 30, 45, 255), outline=OL, width=12)

    # yere düşen tutamlar (her kesimde birikir)
    for i, (a, b, _, _) in enumerate(CUTS):
        for k in range(5):
            start = a + (b - a) * k / 6
            p = (t - start) / 0.16
            if p <= 0:
                continue
            p = min(1.0, p)
            x0 = cx + 270 - 135 * k
            x1 = 1090 + 120 * k + (i % 2) * 55
            y0 = cy + 110 + _length(start)
            y1 = 1130 - 42 * i - (k % 2) * 14
            _tuft(d, x0 + (x1 - x0) * _e(p), y0 + (y1 - y0) * p * p, 0.5 * k + i + 4 * p)

    # makas: kesim sırasında saç ucunu sağdan sola biçer
    done = t > CUTS[-1][1]
    x, y, op = (170, 990, 0.3) if done else (930, 900, 0.3)        # bekleme yeri (takvime değmez)
    for i, (a, b, _, _) in enumerate(CUTS):
        w = _e(1 - max(a - t, t - b, 0) / 0.08)
        if w > 0 and not (done and i < len(CUTS) - 1):
            q = _e((t - a) / (b - a))
            x += (900 - 420 * q - x) * w
            y += (bottom - y) * w
            if a <= t <= b:
                op = 0.08 + 0.3 * abs(math.cos((t - a) * 70))
                d.line((cx - 340, bottom, cx + 340, bottom), fill=WHITE, width=10)
    _scissors(d, x, y, op)

    # takvim: her kesim iki hafta arayla
    day = "1" if t < 0.42 else "15" if t < 0.70 else "29"
    flip = max(0.0, 1 - abs(t - 0.42) / 0.04, 1 - abs(t - 0.70) / 0.04)
    d.rounded_rectangle((1200, 270, 1670, 750), 50, fill=(250, 246, 240, 255), outline=OL, width=16)
    d.rounded_rectangle((1200, 270, 1670, 400), 50, fill=RED, outline=OL, width=16)
    for rx in (1310, 1560):
        d.rounded_rectangle((rx - 22, 225, rx + 22, 330), 22, fill=(150, 156, 170, 255), outline=OL, width=10)
    d.text((1435, 575), day, font=font(230), fill=OL, anchor="mm")
    if flip > 0:
        d.rectangle((1216, 400, 1654, 400 + 320 * flip), fill=(225, 220, 212, 255), outline=OL, width=8)

    def label(cxl, y, s, fg, bg):
        f = font(78)
        w = f.getlength(s)
        d.rounded_rectangle((cxl - w / 2 - 36, y - 68, cxl + w / 2 + 36, y + 68), 55, fill=bg, outline=OL, width=12)
        d.text((cxl, y), s, font=f, fill=fg, anchor="mm")

    label(1385, 125, "2 HAFTADA BİR", OL, (255, 214, 70, 255))
    if t > 0.86:
        label(1385, 870, "YİNE KISA!", WHITE, RED)
    return down(im)
