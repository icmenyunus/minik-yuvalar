"""Canlı sahne: pompada 'ful depo çok yakar' diye düşünüp yine yüz liralık benzin alan sürücü; ibre zar zor kımıldar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

SKIN = (247, 205, 165, 255)
RED = (228, 62, 62, 255)
YELLOW = (255, 196, 54, 255)
BLUE = (60, 140, 225, 255)
CREAM = (250, 246, 240, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _wheel(d, x, y, r):
    ell(d, x, y, r, r, fill=(55, 55, 68, 255), outline=OL, width=14)
    ell(d, x, y, r * 0.45, r * 0.45, fill=(210, 215, 225, 255), outline=OL, width=10)


def _car(d, x, y):
    """x: arka (sol) uç, y: yer"""
    d.polygon([(x + 170, y - 270), (x + 270, y - 440), (x + 620, y - 440), (x + 760, y - 270)], fill=BLUE, outline=OL)
    d.line([(x + 170, y - 270), (x + 270, y - 440), (x + 620, y - 440), (x + 760, y - 270)], fill=OL, width=14, joint="curve")
    glass = (200, 232, 250, 255)
    d.polygon([(x + 235, y - 285), (x + 300, y - 405), (x + 430, y - 405), (x + 430, y - 285)], fill=glass, outline=OL)
    d.polygon([(x + 470, y - 285), (x + 470, y - 405), (x + 600, y - 405), (x + 700, y - 285)], fill=glass, outline=OL)
    d.rounded_rectangle((x, y - 285, x + 890, y - 80), 80, fill=BLUE, outline=OL, width=16)
    ell(d, x + 850, y - 215, 26, 34, fill=YELLOW, outline=OL, width=10)
    d.rounded_rectangle((x + 500, y - 235, x + 580, y - 205), 14, fill=CREAM, outline=OL, width=8)
    for wx in (x + 220, x + 680):
        _wheel(d, wx, y - 80, 100)


def _thought(k):
    """düşünce balonu: ful depo arabayı ezer, benzin fışkırır"""
    g = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle((10, 10, 630, 470), 180, fill=WHITE, outline=OL, width=14)
    # araba üstünde dev dolu depo
    d.rounded_rectangle((190, 65, 460, 285), 40, fill=YELLOW, outline=OL, width=14)
    d.rounded_rectangle((220, 40, 290, 75), 12, fill=RED, outline=OL, width=10)
    cx, cy = 325, 180
    d.polygon([(cx, cy - 80), (cx - 46, cy + 5), (cx + 46, cy + 5)], fill=OL)
    ell(d, cx, cy + 20, 50, 50, fill=OL)
    d.rounded_rectangle((150, 285, 500, 385), 45, fill=BLUE, outline=OL, width=14)
    for wx in (225, 425):
        ell(d, wx, 390, 48, 40, fill=(55, 55, 68, 255), outline=OL, width=10)
    for i, (x, y) in enumerate(((110, 300), (75, 220), (125, 145))):  # fışkıran damlalar
        r = 24 + 6 * math.sin(k * 30 + i * 2)
        d.polygon([(x - r * 1.9, y - r * 1.3), (x - r * 0.2, y - r), (x + r * 0.3, y + r * 0.6)], fill=RED)
        ell(d, x, y, r, r, fill=RED, outline=OL, width=7)
    for x in (530, 580):  # ağırlık okları
        d.line((x, 140, x, 290), fill=RED, width=26)
        d.polygon([(x - 32, 275), (x + 32, 275), (x, 335)], fill=RED)
    return g


def depo_ful_olunca_araba_da_kanca(t=1.0):
    W, H = 1800, 1200
    t = min(1.0, max(0.0, t))
    sc = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(sc)
    gy = 990
    d.rectangle((0, gy, W, H), fill=(150, 152, 165, 255))
    d.line((0, gy, W, gy), fill=OL, width=14)

    # pompa
    d.rounded_rectangle((70, 330, 450, gy), 40, fill=RED, outline=OL, width=16)
    d.rounded_rectangle((45, 260, 475, 360), 30, fill=CREAM, outline=OL, width=16)
    d.rounded_rectangle((105, 410, 415, 580), 24, fill=(35, 55, 50, 255), outline=OL, width=12)
    pour = min(1.0, max(0.0, (t - 0.42) / 0.43))
    d.text((260, 495), f"{int(round(100 * pour))} TL", font=font(92), fill=(120, 255, 150, 255), anchor="mm")
    d.rounded_rectangle((140, 650, 380, 850), 30, fill=CREAM, outline=OL, width=12)
    d.polygon([(260, 680), (215, 760), (305, 760)], fill=YELLOW)
    ell(d, 260, 775, 48, 48, fill=YELLOW)

    # araba sağdan yanaşır
    car_x = 800 + int(520 * (1 - _e(t / 0.22)))
    _car(d, car_x, gy + 10)
    capx, capy = car_x + 90, gy - 215
    ell(d, capx, capy, 34, 34, fill=(40, 40, 52, 255), outline=OL, width=10)

    # sürücü
    px = 610
    for lx in (px - 45, px + 45):
        d.line((lx, 800, lx, gy - 10), fill=OL, width=66)
        d.line((lx, 800, lx, gy - 20), fill=(75, 85, 120, 255), width=38)
        d.rounded_rectangle((lx - 40, gy - 30, lx + 60, gy + 15), 22, fill=OL)
    d.rounded_rectangle((px - 100, 600, px + 100, 830), 70, fill=(70, 185, 120, 255), outline=OL, width=16)
    hy = 510
    ell(d, px, hy, 108, 108, fill=SKIN, outline=OL, width=14)
    d.chord((px - 108, hy - 108, px + 108, hy + 108), 180, 340, fill=(110, 70, 45, 255), outline=OL, width=12)
    for ex in (px + 5, px + 65):
        ell(d, ex, hy + 2, 13, 15, fill=OL)
    if t < 0.85:
        d.arc((px + 5, hy + 38, px + 75, hy + 80), 20, 160, fill=OL, width=11)
    else:  # kendinden emin sırıtış
        d.chord((px - 2, hy + 18, px + 80, hy + 78), 0, 180, fill=WHITE, outline=OL, width=10)

    # tabanca + hortum: pompadan ele, depoya girer, sonda çekilir
    go = _e((t - 0.24) / 0.16) * (1 - _e((t - 0.88) / 0.12))
    hx = 690 + (capx - 105 - 690) * go
    hhy = 740 + (capy - 740) * go
    pts = []
    for i in range(31):  # bezier hortum
        s = i / 30
        p = [(450, 620), (500, 1010), (hx - 110, 960), (hx - 20, hhy + 20)]
        w = ((1 - s) ** 3, 3 * s * (1 - s) ** 2, 3 * s * s * (1 - s), s ** 3)
        pts.append((sum(a * q[0] for a, q in zip(w, p)), sum(a * q[1] for a, q in zip(w, p))))
    d.line(pts, fill=OL, width=36, joint="curve")
    d.line((px + 50, 665, hx, hhy), fill=OL, width=66)
    d.line((px + 50, 665, hx, hhy), fill=(70, 185, 120, 255), width=36)
    d.line((hx + 10, hhy - 5, hx + 80, hhy - 5, capx, capy) if go > 0.6 else (hx + 10, hhy - 5, hx + 100, hhy + 10),
           fill=OL, width=28, joint="curve")
    d.rounded_rectangle((hx - 40, hhy - 34, hx + 45, hhy + 30), 18, fill=YELLOW, outline=OL, width=12)
    ell(d, hx, hhy + 8, 34, 34, fill=SKIN, outline=OL, width=10)

    # yakıt göstergesi: ibre boştan yalnız azıcık yükselir
    gx, gyy, r = 1455, 410, 250
    d.rounded_rectangle((gx - 295, 75, gx + 295, 505), 60, fill=CREAM, outline=OL, width=14)
    box = (gx - r, gyy - r - 40, gx + r, gyy + r - 40)
    cy = gyy - 40
    d.pieslice(box, 180, 360, fill=WHITE)
    d.pieslice(box, 180, 225, fill=RED)
    d.pieslice(box, 315, 360, fill=(70, 185, 120, 255))
    d.arc(box, 180, 360, fill=OL, width=14)
    d.line((gx - r, cy, gx + r, cy), fill=OL, width=14)
    for k in range(5):
        a = math.radians(180 + 45 * k)
        d.line((gx + math.cos(a) * (r - 55), cy + math.sin(a) * (r - 55), gx + math.cos(a) * (r - 8), cy + math.sin(a) * (r - 8)), fill=OL, width=12)
    ang = math.radians(188 + 37 * _e(pour))
    d.line((gx, cy, gx + math.cos(ang) * 215, cy + math.sin(ang) * 215), fill=OL, width=26)
    ell(d, gx, cy, 38, 38, fill=OL)
    ell(d, gx, 470, 18, 18, fill=YELLOW, outline=OL, width=6)  # benzin damlası
    d.polygon([(gx, 434), (gx - 15, 462), (gx + 15, 462)], fill=YELLOW)
    d.line([(gx - 16, 462), (gx, 434), (gx + 16, 462)], fill=OL, width=6, joint="curve")

    # düşünce balonu
    k = _e((t - 0.14) / 0.17)
    for i, (bx, by, br) in enumerate(((612, 385, 15), (627, 357, 21))):
        if k > i * 0.3:
            ell(d, bx + 50, by, br, br, fill=WHITE, outline=OL, width=10)
    if k > 0.05:
        g = _thought(t)
        s = 0.7 * (0.3 + 0.7 * k)
        g = g.resize((int(640 * s), int(480 * s)), Image.LANCZOS)
        sc.alpha_composite(g, (int(720 - g.width / 2), int(368 - g.height)))
        d = ImageDraw.Draw(sc)

    # sonuç etiketi
    a = _e((t - 0.82) / 0.14)
    if a > 0:
        f = font(86)
        lab = "YİNE 100 LİRALIK"
        tw = f.getlength(lab) / 2
        y = 1025 + int(200 * (1 - a))
        d.rounded_rectangle((900 - tw - 50, y, 900 + tw + 50, y + 140), 60, fill=YELLOW, outline=OL, width=14)
        d.text((900, y + 70), lab, font=f, fill=OL, anchor="mm")

    # yuvarlak köşeli pencere
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.paste(sc, (0, 0), m)
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
