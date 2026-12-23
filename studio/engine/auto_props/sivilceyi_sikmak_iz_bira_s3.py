"""Canlı sahne: deri kesiti — kirli parmaktaki mikroplar açık yaraya girer, çoğalır; tek sivilce enfeksiyona döner."""
import math
from PIL import Image, ImageChops, ImageDraw
from art import OL, WHITE, ell, down, font

PUS = (255, 221, 80, 255)
SKIN = (246, 196, 160, 255)
HOLE = (165, 52, 68, 255)
GERM = (110, 200, 70, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return a + (b - a) * k


def _germ(d, x, y, r, rot=0.0):
    """dikenli, kaşları çatık yeşil mikrop"""
    if r < 8:
        return
    for i in range(8):
        a = rot + i * math.pi / 4
        ex, ey = x + 1.45 * r * math.cos(a), y + 1.45 * r * math.sin(a)
        d.line((x, y, ex, ey), fill=OL, width=max(6, int(r * 0.28)))
        ell(d, ex, ey, r * 0.2, r * 0.2, fill=GERM, outline=OL, width=max(3, int(r * 0.1)))
    ell(d, x, y, r, r, fill=GERM, outline=OL, width=max(5, int(r * 0.18)))
    for s in (-1, 1):
        ell(d, x + s * r * 0.36, y - r * 0.05, r * 0.15, r * 0.18, fill=OL)
        d.line((x + s * r * 0.62, y - r * 0.5, x + s * r * 0.14, y - r * 0.26), fill=OL, width=max(4, int(r * 0.13)))
    d.arc((x - r * 0.42, y + r * 0.22, x + r * 0.42, y + r * 0.82), 200, 340, fill=OL, width=max(4, int(r * 0.13)))


def sivilceyi_sikmak_iz_bira_s3(t=1.0):
    W, H = 1800, 1200
    cx, base = 900, 560
    im = Image.new("RGBA", (W, H), (196, 228, 246, 255))

    reach = _e(t / 0.26)                   # kirli parmak yaraya dokunur
    lift = _e((t - 0.50) / 0.18)           # parmak çekilir
    sick = _e((t - 0.60) / 0.36)           # enfeksiyon büyür

    amp = 50 + 210 * sick

    def surf(x):
        return (base - amp * math.exp(-((x - cx) / (250 + 160 * sick)) ** 2)
                + (100 - 10 * sick) * math.exp(-((x - cx) / 125) ** 4))

    top = [(x, surf(x)) for x in range(0, W + 1, 10)]
    skin = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s = ImageDraw.Draw(skin)
    s.polygon(top + [(W, H), (0, H)], fill=SKIN)
    s.rectangle((0, 1060, W, H), fill=(236, 170, 135, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for k in range(8, 0, -1):
        ell(gd, cx, 800, (300 + 480 * sick) * k / 8 + 60, (210 + 220 * sick) * k / 8 + 40,
            fill=(232, 45, 50, int(14 + 32 * sick)))
    glow.putalpha(ImageChops.multiply(glow.getchannel("A"), skin.getchannel("A")))
    skin.alpha_composite(glow)
    im.alpha_composite(skin)
    d = ImageDraw.Draw(im)
    d.line(top, fill=OL, width=16, joint="curve")

    # yaranın altındaki boşluk; enfeksiyonla büyür ve iltihapla dolar
    floor = surf(cx)
    rx, ry = 260 + 140 * sick, 190 + 50 * sick
    cy = floor + 260
    ell(d, cx, cy, rx, ry, fill=HOLE, outline=OL, width=16)

    # açık yara ağzı: yüzeyden boşluğa inen kanal
    mouth = 90
    low = cy - ry + 45
    lip = [(x, surf(x) - 14) for x in range(cx - mouth, cx + mouth + 1, 5)]
    d.polygon(lip + [(cx + 75, low), (cx - 75, low)], fill=HOLE)
    for sg in (-1, 1):
        x = cx + sg * mouth
        d.line((x, surf(x), cx + sg * 75, low - 24), fill=OL, width=16)
        ell(d, x, surf(x), 20, 20, fill=(214, 70, 80, 255), outline=OL, width=8)

    if sick > 0.05:
        ell(d, cx, cy + ry * 0.08, (rx - 34) * sick, (ry - 36) * sick, fill=PUS)
        ell(d, cx, floor - 40 * sick, 120 * sick, 82 * sick, fill=PUS, outline=OL, width=12)
        ell(d, cx - 38 * sick, floor - 64 * sick, 28 * sick, 18 * sick, fill=WHITE)

    # parmak (sağ üstten gelir, ucu mikroplu, sonra çekilip çıkar)
    tipx = _mix(_mix(1280, cx + 40, reach), 1950, lift)
    tipy = _mix(_mix(290, 480, reach), -200, lift)
    if lift < 1:
        end = (tipx + 700, tipy - 590)
        for r, col in ((134, OL), (118, (250, 205, 170, 255))):
            d.line(((tipx, tipy), end), fill=col, width=r * 2)
            ell(d, tipx, tipy, r, r, fill=col)
        ell(d, tipx + 115, tipy - 42, 68, 52, fill=(255, 228, 220, 255), outline=OL, width=10)

    # parmaktaki mikroplar yaradan içeri atlar
    germs = (  # parmaktaki yer, boşluktaki yer (rx, ry oranı), atlama anı
        ((-62, 40), (-0.48, -0.10), 0.24),
        ((50, 68), (0.48, 0.08), 0.31),
        ((-18, -62), (-0.06, 0.48), 0.38),
    )
    for i, ((ox, oy), (gx, gy), t0) in enumerate(germs):
        go = _e((t - t0) / 0.22)
        ax, ay = tipx + ox, tipy + oy
        bx, by = cx + gx * rx, cy + gy * ry
        neck = (cx, floor + 20)
        if go <= 0:
            x, y = ax, ay
        elif go < 0.5:
            k = go * 2
            x, y = _mix(ax, neck[0], k), _mix(ay, neck[1], k) - 90 * math.sin(math.pi * k)
        else:
            k = go * 2 - 1
            x, y = _mix(neck[0], bx, k), _mix(neck[1], by, k)
        _germ(d, x, y, 70, i + t * 4)

    # çoğalma: yeni mikroplar birer birer belirir
    extra = ((-0.70, 0.34, 0.64), (0.72, -0.30, 0.68), (0.36, 0.58, 0.72), (-0.46, 0.62, 0.76),
             (0.76, 0.34, 0.80), (-0.70, -0.36, 0.84), (0.02, -0.06, 0.88))
    for i, (gx, gy, t0) in enumerate(extra):
        pop = _e((t - t0) / 0.10)
        _germ(d, cx + gx * rx, cy + gy * ry, 62 * pop, i * 0.7 + t * 4)

    # ağrı çizgileri
    if sick > 0.4:
        L = 90 * _e((sick - 0.4) / 0.5)
        for ang in (-150, -130, -50, -30):
            a = math.radians(ang)
            x0, y0 = cx + 350 * math.cos(a), 430 + 200 * math.sin(a)
            d.line((x0, y0, x0 + L * math.cos(a), y0 + L * math.sin(a)), fill=(225, 40, 50, 255), width=24)

    lab = "TEK SİVİLCE" if t < 0.3 else "ENFEKSİYON!" if t >= 0.74 else None
    if lab:
        f = font(90)
        tw = f.getlength(lab)
        lx = 500 if t < 0.3 else cx
        col = OL if t < 0.3 else (215, 35, 50, 255)
        d.rounded_rectangle((lx - tw / 2 - 46, 60, lx + tw / 2 + 46, 205), 60,
                            fill=(250, 246, 240, 255), outline=OL, width=12)
        d.text((lx, 132), lab, font=f, fill=col, anchor="mm")

    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.putalpha(mask)
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
