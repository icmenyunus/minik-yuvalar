"""Canlı sahne: duştan çıkan kişinin kulağına kulak çubuğu dalıyor — çubuk kulak kanalına doğru ilerleyip derine giriyor."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def kulak_cubuguyla_kulak_te_kanca(t=1.0, etiket=True):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)
    for x in range(24, W - 24, 200):  # banyo karoları
        d.line((x, 24, x, H - 24), fill=(170, 208, 232, 255), width=6)
    for y in range(24, H - 24, 200):
        d.line((24, y, W - 24, y), fill=(170, 208, 232, 255), width=6)
    skin, skin_d = (246, 196, 160, 255), (226, 150, 120, 255)
    hx, hy = 1250, 700
    ell(d, hx, hy, 640, 760, fill=skin, outline=OL, width=16)  # kafa
    d.pieslice((hx - 640, hy - 760, hx + 640, hy + 760), 190, 330, fill=(52, 48, 78, 255), outline=OL, width=14)
    for (x, y) in ((700, 330), (820, 470), (640, 560)):  # su damlaları
        d.polygon([(x, y - 46), (x - 28, y + 8), (x + 28, y + 8)], fill=(70, 160, 235, 255))
        ell(d, x, y + 12, 29, 29, fill=(70, 160, 235, 255), outline=OL, width=6)
    ex, ey = 1130, 700  # kulak
    ell(d, ex, ey, 190, 270, fill=skin, outline=OL, width=16)
    ell(d, ex + 10, ey + 6, 125, 195, fill=skin_d, outline=OL, width=10)
    cx, cy = ex - 30, ey + 40  # kulak kanalı
    ell(d, cx, cy, 52, 62, fill=(110, 50, 55, 255), outline=OL, width=10)
    ux, uy = -0.86, 0.5  # çubuğun geldiği yön
    ins = _e((t - 0.1) / 0.8)
    dist = 520 * (1 - ins) - 40 * ins
    tx, ty = cx + ux * dist, cy + uy * dist
    ex2, ey2 = tx + ux * 520, ty + uy * 520
    d.line((tx, ty, ex2, ey2), fill=OL, width=44)
    d.line((tx, ty, ex2, ey2), fill=(248, 248, 252, 255), width=26)
    ell(d, ex2, ey2, 62, 62, fill=(255, 255, 255, 255), outline=OL, width=12)
    ell(d, tx, ty, 58, 66, fill=(255, 255, 255, 255), outline=OL, width=12)
    ell(d, tx - 6, ty - 8, 22, 26, fill=(238, 214, 150, 255))  # kir izi
    p = _e((t - 0.6) / 0.35)  # acı çizgileri
    if p > 0:
        for a in (-60, -20, 20):
            r1, r2 = 330, 330 + 130 * p
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line((cx + 80 + r1 * c * 0.6, cy - 180 + r1 * s, cx + 80 + r2 * c * 0.6, cy - 180 + r2 * s),
                   fill=(225, 50, 60, 255), width=18)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", (W, H), 0), m))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    if etiket:
        f = font(80)
        lab = "ÇUBUK GELİYO" if t < 0.4 else "İÇERİ DALIYO" if t < 0.75 else "DİBİNE KADAR!"
        tw = f.getlength(lab)
        d.rounded_rectangle((60, 60, 60 + tw + 80, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
        d.text((100, 80), lab, font=f, fill=OL)
    return down(im)
