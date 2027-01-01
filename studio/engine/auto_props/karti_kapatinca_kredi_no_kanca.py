"""Canlı sahne: makas kredi kartını ortadan keser, kart ikiye ayrılır, kredi notu göstergesi kırmızıya düşer."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
CX, CY, CW, CH = 600, 860, 760, 460                     # kartın merkezi ve boyu
SKIN = (247, 205, 165, 255)
RED = (230, 60, 60, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _card():
    c = Image.new("RGBA", (CW + 20, CH + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((10, 10, CW + 10, CH + 10), 50, fill=(80, 90, 210, 255), outline=OL, width=16)
    d.rectangle((24, 70, CW - 4, 150), fill=(50, 56, 140, 255))
    d.rounded_rectangle((80, 200, 210, 300), 20, fill=(255, 206, 70, 255), outline=OL, width=10)
    d.line((80, 250, 210, 250), fill=OL, width=6)
    for g in range(4):  # kart numarası noktaları
        for k in range(4):
            ell(d, 95 + g * 165 + k * 30, 365, 11, 11, fill=WHITE)
    d.rounded_rectangle((80, 405, 340, 433), 14, fill=(190, 196, 250, 255))
    ell(d, 590, 250, 55, 55, fill=(235, 70, 70, 255), outline=OL, width=8)
    ell(d, 660, 250, 55, 55, fill=(255, 170, 40, 255), outline=OL, width=8)
    return c


def _half(left, sep):
    """Kartın yarısı + onu tutan el; sep 0→1 iken yana ayrılıp devrilir."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c = _card()
    mid = c.width // 2
    zig = [(mid + (14 if i % 2 else -14), i * c.height / 10) for i in range(11)]
    msk = Image.new("L", c.size, 0)
    corners = [(0, 0), (0, c.height)] if left else [(c.width, 0), (c.width, c.height)]
    ImageDraw.Draw(msk).polygon([corners[0]] + zig + [corners[1]], fill=255)
    part = Image.composite(c, Image.new("RGBA", c.size, (0, 0, 0, 0)), msk)
    if sep > 0:
        ImageDraw.Draw(part).line(zig, fill=OL, width=12)
    g.alpha_composite(part, (CX - c.width // 2, CY - c.height // 2))
    d = ImageDraw.Draw(g)
    if left:  # kartı tutan el
        d.rounded_rectangle((-40, 880, 210, 1040), 70, fill=SKIN, outline=OL, width=14)
        d.rounded_rectangle((140, 880, 340, 960), 40, fill=SKIN, outline=OL, width=14)
    s = -1 if left else 1
    return g.rotate(-s * 13 * sep, resample=Image.BICUBIC, center=(CX + s * 190, CY),
                    translate=(s * 55 * sep, 45 * sep))


def _scissors(d, px, py, a):
    """Uçları aşağı bakan makas; a: ağız açıklığı (radyan)."""
    for s in (-1, 1):
        ux, uy = math.sin(a) * s, math.cos(a)
        nx, ny = uy, -ux
        tip = (px + ux * 340, py + uy * 340)
        blade = [(px + nx * 46, py + ny * 46), tip, (px - nx * 46, py - ny * 46)]
        hx, hy = px - ux * 190 - s * 40, py - uy * 190
        d.line((px, py, hx, hy), fill=OL, width=70)
        d.line((px, py, hx, hy), fill=RED, width=42)
        d.polygon(blade, fill=(208, 216, 228, 255))
        d.line(blade + [blade[0]], fill=OL, width=14, joint="curve")
        ell(d, hx - s * 30, hy - 40, 82, 94, outline=OL, width=62)
        ell(d, hx - s * 30, hy - 40, 68, 80, outline=RED, width=34)
    ell(d, px, py, 26, 26, fill=(255, 206, 70, 255), outline=OL, width=10)


def _label(d, x, y, text, size, color):
    f = font(size)
    tw = f.getlength(text)
    d.rounded_rectangle((x - tw / 2 - 36, y - size * 0.75, x + tw / 2 + 36, y + size * 0.75), 40,
                        fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((x, y), text, font=f, fill=color, anchor="mm")


def karti_kapatinca_kredi_no_kanca(t=1.0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(255, 226, 150, 255), outline=OL, width=16)

    # kredi notu göstergesi
    gx, gy, r = 1380, 640, 320
    _label(d, gx, 170, "KREDİ NOTU", 80, OL)
    d.pieslice((gx - r, gy - r, gx + r, gy + r), 180, 360, fill=OL)
    for a0, col in ((180, RED), (240, (255, 196, 54, 255)), (300, (70, 190, 110, 255))):
        d.pieslice((gx - r + 16, gy - r + 16, gx + r - 16, gy + r - 16), a0, a0 + 60, fill=col, outline=OL, width=8)
    d.pieslice((gx - 150, gy - 150, gx + 150, gy + 150), 180, 360, fill=(250, 246, 240, 255), outline=OL, width=12)
    drop = _e((t - 0.62) / 0.33)
    ang = math.radians(325 - 120 * drop)
    tip = (gx + math.cos(ang) * 260, gy + math.sin(ang) * 260)
    nx, ny = -math.sin(ang) * 30, math.cos(ang) * 30
    d.polygon([(gx + nx, gy + ny), tip, (gx - nx, gy - ny)], fill=OL)
    ell(d, gx, gy, 48, 48, fill=WHITE, outline=OL, width=16)

    if drop > 0.05:  # aşağı ok
        k = _e((t - 0.65) / 0.3)
        y = 710 + 30 * k
        h = 50 + 100 * k
        arrow = [(gx - 55, y), (gx + 55, y), (gx + 55, y + h), (gx + 125, y + h), (gx, y + h + 110),
                 (gx - 125, y + h), (gx - 55, y + h)]
        d.polygon(arrow, fill=RED)
        d.line(arrow + arrow[:2], fill=OL, width=14, joint="curve")

    # kart: kesim ilerledikçe yarık uzar, sonra yarılar ayrılır
    sep = _e((t - 0.54) / 0.28)
    adv = _e((t - 0.08) / 0.46)                           # makas 0.08–0.54 arasında iner
    py = 330 + 420 * adv
    halves = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for left in (True, False):
        halves.alpha_composite(_half(left, sep))
    inside = Image.new("L", (W, H), 0)                    # el pencerenin dışına taşmasın
    ImageDraw.Draw(inside).rounded_rectangle((24, 24, W - 24, H - 24), 48, fill=255)
    im.paste(Image.alpha_composite(im, halves), (0, 0), inside)
    d = ImageDraw.Draw(im)
    top = CY - CH / 2
    cut = min(py + 250, CY + CH / 2)
    if sep == 0 and cut > top + 10:
        pts = [(CX, top)]
        y, i = top, 0
        while y < cut:
            y, i = min(cut, y + 40), i + 1
            pts.append((CX + (13 if i % 2 else -13), y))
        d.line(pts, fill=OL, width=18, joint="curve")

    # makas: şak şak kapanarak iner, kesince yukarı çekilir
    away = _e((t - 0.60) / 0.22)
    if away < 1:
        a = 0.09 + 0.24 * abs(math.cos(adv * math.pi * 2.5)) if t < 0.54 else 0.09 + 0.25 * away
        s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _scissors(ImageDraw.Draw(s), CX, py - 520 * away, a)
        s.putalpha(s.getchannel("A").point(lambda v: int(v * (1 - away))))
        im.paste(Image.alpha_composite(im, s), (0, 0), inside)
        d = ImageDraw.Draw(im)

    if sep > 0 and t < 0.9:  # kesme kıvılcımı
        for k in range(5):
            a = math.radians(-150 + 30 * k)
            r0, r1 = 60 + 60 * sep, 110 + 90 * sep
            d.line((CX + math.cos(a) * r0, top + math.sin(a) * r0, CX + math.cos(a) * r1, top + math.sin(a) * r1),
                   fill=OL, width=16)
    if t > 0.78:
        _label(d, gx, 1085, "DÜŞTÜ!", 90, RED)
    return down(im)
