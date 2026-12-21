"""Canlı sahne: telefonun şarj girişi yakın plan — pirinç tozu ve nişasta girişe kaçar, giriş tıkanıp kirlenir."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def islak_telefonu_pirince_k_s2(t=1.0, mode="toz"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(206, 232, 240, 255), outline=OL, width=16)
    for x in range(24, W - 24, 150):
        d.line((x, 24, x, H - 24), fill=(184, 214, 226, 255), width=6)
    for y in range(24, H - 24, 150):
        d.line((24, y, W - 24, y), fill=(184, 214, 226, 255), width=6)
    # telefonun alt kenarı (büyütülmüş)
    px0, px1, py0 = 260, 1540, 700
    d.rounded_rectangle((px0, py0, px1, H + 200), 90, fill=(70, 80, 105, 255), outline=OL, width=16)
    d.rounded_rectangle((px0 + 40, py0 + 40, px1 - 40, py0 + 130), 40, fill=(100, 112, 140, 255))
    # şarj girişi
    sx0, sx1, sy0, sy1 = 740, 1060, 790, 900
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 55, fill=(20, 20, 28, 255), outline=OL, width=14)
    d.rounded_rectangle((sx0 + 40, sy0 + 40, sx1 - 40, sy0 + 60), 8, fill=(200, 175, 80, 255))
    fill = _e((t - 0.35) / 0.35)
    dirty = _e((t - 0.7) / 0.3)
    if fill > 0:
        c = (int(245 - 90 * dirty), int(240 - 100 * dirty), int(225 - 120 * dirty), 255)
        w = (sx1 - sx0 - 60) * fill
        d.rounded_rectangle((sx0 + 30, sy0 + 22, sx0 + 30 + w, sy1 - 22), 30, fill=c)
        for i in range(5):
            bx = sx0 + 60 + i * 55
            if bx < sx0 + 30 + w - 10:
                ell(d, bx, sy0 + 55, 14, 14, fill=(255, 255, 255, 200 - int(120 * dirty)))
    # tozlar/nişasta taneleri girişe doğru akar
    mv = _e(t / 0.5)
    srcs = [(300, 160), (560, 260), (860, 120), (1180, 230), (1480, 150), (700, 380), (1050, 400), (420, 400)]
    tx, ty = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    for i, (x, y) in enumerate(srcs):
        p = min(1.0, max(0.0, mv * 1.3 - i * 0.04))
        if p >= 1.0:
            continue
        gx = x + (tx - x) * p + math.sin(p * 6 + i) * 25 * (1 - p)
        gy = y + (ty - y) * p
        r = 26 - 8 * p
        ell(d, gx, gy, r, r * 0.85, fill=(250, 248, 240, 255), outline=OL, width=8)
    # pirinç tanesi (bağlam)
    for (x, y) in ((330, 950), (470, 1020), (1330, 980), (1460, 920)):
        ell(d, x, y, 44, 20, fill=(252, 250, 244, 255), outline=OL, width=8)
    if dirty > 0:  # kirli lekeler
        for (x, y) in ((820, 760), (980, 930), (900, 770)):
            ell(d, x, y, 18 * dirty + 2, 12 * dirty + 2, fill=(150, 120, 80, 255))
        s = 90 * dirty
        cx, cy = 1300, 460
        d.line((cx - s, cy - s, cx + s, cy + s), fill=(225, 50, 60, 255), width=26)
        d.line((cx - s, cy + s, cx + s, cy - s), fill=(225, 50, 60, 255), width=26)
    f = font(80)
    lab = "PİRİNÇ TOZU" if t < 0.5 else "GİRİŞ TIKANDI" if t < 0.8 else "KİRLENDİ"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 82), lab, font=f, fill=OL)
    return down(im)
