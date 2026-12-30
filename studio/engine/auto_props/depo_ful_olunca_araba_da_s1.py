"""Canlı sahne: araba deposu dolar (50 L), yük 40 kiloluk ağırlığa dönüşür, tüketim çubuğu yalnızca %1 uzar."""
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

FUEL = (255, 176, 30, 255)
RED = (228, 60, 60, 255)
CARD = (250, 246, 240, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _label(d, cx, cy, text, size=84, color=OL):
    f = font(size)
    w = f.getlength(text)
    d.rounded_rectangle((cx - w / 2 - 45, cy - 75, cx + w / 2 + 45, cy + 75), 55, fill=CARD, outline=OL, width=12)
    d.text((cx, cy), text, font=f, fill=color, anchor="mm")


def _car(im, d, sag, level):
    """yandan araba; sag: arkanın çökmesi (px), level: depo doluluğu 0–1"""
    body = (70, 160, 235, 255)
    s = sag
    # gövde (arka solda)
    d.polygon([(330, 500 + s), (450, 310 + s), (880, 310 + s * 0.6), (1060, 500 + s * 0.4)], fill=body, outline=OL, width=16)
    d.rounded_rectangle((150, 480 + s * 0.7, 1310, 730 + s * 0.5), 90, fill=body, outline=OL, width=16)
    glass = (205, 235, 250, 255)
    d.polygon([(420, 480 + s), (495, 355 + s), (650, 355 + s * 0.8), (650, 480 + s * 0.8)], fill=glass, outline=OL, width=10)
    d.polygon([(700, 480 + s * 0.7), (700, 355 + s * 0.7), (855, 355 + s * 0.6), (970, 480 + s * 0.5)], fill=glass, outline=OL, width=10)
    ell(d, 1275, 570 + s * 0.4, 26, 38, fill=(255, 232, 120, 255), outline=OL, width=10)
    # depo kesiti
    x0, y0, x1, y1 = 215, 505 + s * 0.8, 565, 625 + s * 0.8
    d.rounded_rectangle((x0, y0, x1, y1), 35, fill=WHITE)
    if level > 0.01:
        top = y1 - (y1 - y0) * level
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))                   # köşelerden taşmasın: tam depo şeklini üstten kes
        ImageDraw.Draw(g).rounded_rectangle((x0, y0, x1, y1), 35, fill=FUEL)
        g.paste((0, 0, 0, 0), (0, 0, g.width, int(top)))
        im.alpha_composite(g)
    d.rounded_rectangle((x0, y0, x1, y1), 35, outline=OL, width=14)
    # tekerler
    for wx in (400, 1070):
        ell(d, wx, 750, 120, 120, fill=(55, 55, 68, 255), outline=OL, width=16)
        ell(d, wx, 750, 55, 55, fill=(200, 205, 215, 255), outline=OL, width=12)


def depo_ful_olunca_araba_da_s1(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)
    d.rectangle((24, 866, W - 24, 920), fill=(120, 124, 140, 255))  # yol
    d.line((24, 866, W - 24, 866), fill=OL, width=14)

    fill = _e(t / 0.3)                 # 0–0.3: depo dolar
    weigh = _e((t - 0.34) / 0.24)      # 0.34–0.58: 40 kilo ağırlık belirir
    use = _e((t - 0.54) / 0.36)        # 0.54–0.90: tüketim kıyası
    level = 0.08 + 0.9 * fill
    sag = 34 * fill
    _car(im, d, sag, level)

    # pompa tabancası: dolum bitince geri çekilir
    away = _e((t - 0.3) / 0.14)
    if away < 1:
        ox, oy = -10 * away, -420 * away
        nx, ny = 235 + ox, 515 + sag * 0.8 + oy
        d.line([(nx - 30, ny - 70), (105 + ox, ny - 160), (70 + ox, ny - 330)], fill=OL, width=34, joint="curve")
        d.line([(nx + 25, ny + 10), (nx - 30, ny - 70)], fill=OL, width=36)
        d.rounded_rectangle((nx - 90, ny - 140, nx + 10, ny - 55), 28, fill=RED, outline=OL, width=12)

    # ağırlık (kettlebell), arabanın sağ üstüne düşer
    if weigh > 0:
        cx, cy = 1520, 150 + 460 * weigh
        k = 0.5 + 0.5 * weigh
        d.arc((cx - 105 * k, cy - 235 * k, cx + 105 * k, cy - 25 * k), 160, 380, fill=OL, width=int(52 * k))
        ell(d, cx, cy + 40 * k, 180 * k, 175 * k, fill=(105, 110, 135, 255), outline=OL, width=16)
        d.text((cx, cy + 45 * k), "40 KG", font=font(int(92 * k)), fill=WHITE, anchor="mm")

    # üst etiket
    _label(d, W / 2, 130, "50 LİTRE" if t < 0.34 else "50 LİTRE ≈ 40 KİLO")

    # alt panel: boş depo / dolu depo tüketim çubukları
    d.rounded_rectangle((80, 945, W - 80, 1160), 50, fill=CARD, outline=OL, width=12)
    if use <= 0:                       # kıyas başlamadan: litre sayacı
        d.rounded_rectangle((140, 1020, W - 140, 1085), 32, fill=WHITE)
        d.rounded_rectangle((140, 1020, 140 + (W - 280) * level, 1085), 32, fill=FUEL)
        d.rounded_rectangle((140, 1020, W - 140, 1085), 32, outline=OL, width=12)
    else:
        base = 800 * min(1.0, use * 1.8)
        extra = 16 * _e((use - 0.55) / 0.45)    # ~%1'lik küçücük fark (görünür olsun diye biraz kalın)
        for y, lv, add in ((1005, 0.08, 0), (1100, 1.0, extra)):
            # küçük depo simgesi: boş / dolu
            d.rectangle((135, y - 34, 215, y + 34), fill=WHITE)
            d.rectangle((135, y + 34 - 68 * lv, 215, y + 34), fill=FUEL)
            d.rounded_rectangle((135, y - 34, 215, y + 34), 10, outline=OL, width=10)
            d.rectangle((250, y - 28, 250 + base, y + 28), fill=(70, 160, 235, 255))
            if add > 0.5:
                d.rectangle((250 + base, y - 28, 250 + base + add, y + 28), fill=RED)
            d.rectangle((250, y - 28, 250 + base + add, y + 28), outline=OL, width=8)
        if use > 0.55:
            a = _e((use - 0.55) / 0.45)
            d.text((1400, 1025), "TÜKETİM", font=font(72), fill=OL, anchor="mm")
            d.text((1400, 1108), "~%1 YA DA AZ", font=font(int(50 + 26 * a)), fill=RED, anchor="mm")
    return down(im)
