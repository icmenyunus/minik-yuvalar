"""Canlı sahne: duşta saç yıkarken elinde saç tutamı kalıyor, başta saç dökülmüş yer açılıyor."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _lp(a, b, k):
    return a + (b - a) * k


def saci_her_gun_yikamak_sac_kanca(t=1.0, etiket=True):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)
    for x in range(200, W, 200):                               # banyo fayansı
        d.line((x, 24, x, H - 24), fill=(170, 208, 232, 255), width=6)
    for y in range(200, H, 200):
        d.line((24, y, W - 24, y), fill=(170, 208, 232, 255), width=6)
    skin, hair = (246, 196, 160, 255), (110, 62, 40, 255)
    # duş başlığı
    d.line((120, 24, 120, 170), fill=OL, width=44)
    d.line((120, 24, 120, 170), fill=(170, 176, 190, 255), width=22)
    d.polygon([(40, 170), (260, 170), (320, 250), (-20 + 20, 250)], fill=(200, 205, 215, 255), outline=OL)
    wa = 1 - _e((t - 0.55) / 0.2)                              # su kesilir
    if wa > 0.02:
        for i in range(7):
            x0 = 40 + i * 42
            for j in range(3):
                yy = 290 + ((j * 150 + t * 900 + i * 37) % 450)
                xx = x0 + (yy - 290) * 0.9
                d.line((xx, yy, xx + 8, yy + 36), fill=(70, 160, 235, int(255 * wa)), width=10)
    # kafa
    cx, cy = 820, 650
    ell(d, cx - 270, cy + 40, 50, 70, fill=skin, outline=OL, width=14)
    ell(d, cx, cy, 290, 330, fill=skin, outline=OL, width=16)
    ell(d, cx + 140, cy + 30, 22, 28, fill=OL)                 # göz
    d.arc((cx + 80, cy + 170, cx + 210, cy + 230), 190, 350, fill=OL, width=12)
    ell(d, cx + 292, cy + 70, 38, 30, fill=skin, outline=OL, width=12)
    ell(d, cx - 20, cy - 190, 320, 250, fill=hair, outline=OL, width=16)   # saç
    for k in range(6):                                         # saç çizgileri
        d.arc((cx - 20 - 250, cy - 190 - 190, cx - 20 + 250, cy - 190 + 190), 200 + k * 22, 215 + k * 22, fill=(80, 42, 28, 255), width=10)
    rx, ry = cx - 40, cy - 420                                 # tutamın koptuğu yer
    pull = _e((t - 0.3) / 0.4)
    brk = t >= 0.7
    if brk:                                                    # saç dökülen yer
        k = _e((t - 0.7) / 0.15)
        ell(d, rx, ry + 10, 110 * k, 40 * k, fill=skin, outline=OL, width=10)
    # köpük
    fa = 1 - _e((t - 0.6) / 0.3)
    for (bx, by, r) in ((cx - 200, cy - 330, 50), (cx + 120, cy - 360, 44), (cx - 90, cy - 250, 40), (cx + 200, cy - 250, 38), (cx - 280, cy - 200, 34)):
        if fa > 0.05:
            ell(d, bx, by, r * fa, r * fa, fill=(255, 255, 255, 255), outline=(150, 190, 215, 255), width=6)
    # el ve tutam
    hx, hy = _lp(rx + 20, 1280, pull), _lp(ry - 60, 330, pull)
    if not brk:
        for i in range(-3, 4):
            d.line((rx + i * 22, ry + 10, hx + i * 6, hy + 40), fill=hair, width=16)
    else:
        fall = _e((t - 0.7) / 0.3)
        d.polygon([(hx - 50, hy + 40), (hx + 50, hy + 40), (hx + 70, hy + 220), (hx + 20, hy + 330), (hx - 30, hy + 250), (hx - 75, hy + 200)], fill=hair, outline=OL)
        for i in range(-2, 3):
            d.line((hx + i * 18, hy + 60, hx + i * 24, hy + 250), fill=(80, 42, 28, 255), width=8)
        for i in range(4):                                     # dökülen teller
            sx = 900 + i * 170
            sy = 450 + fall * (350 + i * 40)
            d.arc((sx - 40, sy - 20, sx + 40, sy + 40), 180, 340, fill=hair, width=14)
    d.line((hx, hy, 1900, hy - 160), fill=OL, width=100)
    d.line((hx, hy, 1900, hy - 160), fill=skin, width=72)
    ell(d, hx, hy, 80, 70, fill=skin, outline=OL, width=14)
    for i in range(3):
        ell(d, hx - 50 + i * 38, hy + 48, 24, 24, fill=skin, outline=OL, width=10)
    if etiket:
        f = font(80)
        lab = "HER GÜN YIKAMAK" if t < 0.4 else "TUTAM KALDI" if t >= 0.7 else "ÇEKİNCE KOPTU"
        tw = f.getlength(lab)
        d.rounded_rectangle((W / 2 - tw / 2 - 40, 1010, W / 2 + tw / 2 + 40, 1140), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
        d.text((W / 2 - tw / 2, 1030), lab, font=f, fill=OL)
    return down(im)
