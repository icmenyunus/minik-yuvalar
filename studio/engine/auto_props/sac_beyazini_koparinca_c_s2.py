"""Canlı sahne: saçlı deri kesiti — yaş ilerledikçe (kum saati akar) öbür köklerin boyası biter, teller kendiliğinden beyazlar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
SK = 690                                   # deri yüzeyi
RY = 990                                   # kök merkezi
TIP = 340                                  # tel ucu
DARK = (78, 50, 34, 255)
CARD = (250, 246, 240, 255)
GLOW = (255, 215, 60, 255)
XS = (260, 580, 900, 1220, 1540)
START = (0.50, 0.14, None, 0.32, 0.66)     # beyazlama başlangıcı (ortadaki zaten beyaz)
DUR = 0.27


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _line(d, pts, col, w):
    for p in pts:                              # sık daireler: çentiksiz pürüzsüz tel
        ell(d, *p, w / 2, w / 2, fill=col)


def _shape(x):
    """kökten uca hafif kıvrık tel"""
    pts = []
    for i in range(241):
        y = RY - 20 + (TIP - RY + 20) * i / 240
        u = max(0.0, (SK - y) / 360)
        pts.append((x + 55 * u * u, y))
    return pts


def _star(d, sx, sy, r):
    s = r * .28
    d.polygon([(sx, sy - r), (sx + s, sy - s), (sx + r, sy), (sx + s, sy + s),
               (sx, sy + r), (sx - s, sy + s), (sx - r, sy), (sx - s, sy - s)], fill=GLOW, outline=OL, width=6)


def _hourglass(d, cx, cy, p):
    glass, sand = (232, 246, 255, 255), (240, 180, 60, 255)
    top, bot = cy - 115, cy + 115
    d.polygon([(cx - 80, top), (cx + 80, top), (cx + 14, cy), (cx + 80, bot), (cx - 80, bot), (cx - 14, cy)], fill=glass)
    h = 90 * (1 - p)                       # üstte kalan kum
    if h > 4:
        hw = 14 + 60 * h / 108
        d.polygon([(cx - hw, cy - h), (cx + hw, cy - h), (cx + 10, cy - 4), (cx - 10, cy - 4)], fill=sand)
    b = 18 + 66 * p                        # altta biriken kum
    d.polygon([(cx - 70, bot - 8), (cx + 70, bot - 8), (cx, bot - 8 - b)], fill=sand)
    if 0 < p < 1:
        d.line((cx, cy - 8, cx, bot - 14), fill=sand, width=10)
    d.line([(cx - 80, top), (cx - 14, cy), (cx - 80, bot)], fill=OL, width=14, joint="curve")
    d.line([(cx + 80, top), (cx + 14, cy), (cx + 80, bot)], fill=OL, width=14, joint="curve")
    for y in (top, bot):
        d.rounded_rectangle((cx - 108, y - 24, cx + 108, y + 24), 22, fill=(190, 120, 70, 255), outline=OL, width=12)


def sac_beyazini_koparinca_c_s2(t=1.0):
    t = min(1.0, max(0.0, t))
    im = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, SK, W, H), fill=(246, 196, 160, 255))
    d.rectangle((0, 1115, W, H), fill=(236, 170, 135, 255))
    d.line((0, SK, W, SK), fill=OL, width=14)

    prog = [1.0 if s is None else _e((t - s) / DUR) for s in START]
    for x, p, s in zip(XS, prog, START):       # kanal + kök
        d.polygon([(x - 54, SK), (x + 54, SK), (x + 70, RY), (x - 70, RY)], fill=(222, 150, 118, 255), outline=OL, width=10)
        ell(d, x, RY + 10, 106, 96, fill=(214, 100, 105, 255), outline=OL, width=14)
        if s is not None and 0 < p < 1:        # sırası gelen kök parlar
            g = math.sin(math.pi * p)
            ell(d, x, RY + 10, 118 + 24 * g, 108 + 24 * g, outline=GLOW, width=int(10 + 12 * g))

    for x, p in zip(XS, prog):                 # teller: beyazlık kökten uca yürür
        pts = _shape(x)
        _line(d, pts, OL, 56)
        _line(d, pts, DARK, 34)
        n = int(round(p * 240))
        if n > 0:
            _line(d, pts[:n + 1], WHITE, 34)

    for x, p in zip(XS, prog):                 # kökteki boya tükenir
        r = 19 * (1 - min(1.0, p * 1.6))
        if r > 4:
            for dx, dy in ((-58, 20), (-30, 58), (22, 62), (60, 24), (-2, 30)):
                ell(d, x + dx, RY + dy, r, r, fill=DARK, outline=OL, width=5)

    for x, s in zip(XS, START):                # beyazlayan telin ucunda parıltı
        if s is not None:
            k = (t - s - DUR * 0.8) / 0.14
            if 0 < k < 1:
                _star(d, x + 125, TIP + 10, 58 * math.sin(math.pi * k))

    _hourglass(d, 190, 185, _e(t / 0.95))

    age = int(round(30 + 25 * _e(t / 0.93)))   # yaş sayacı
    d.rounded_rectangle((350, 90, 790, 240), 70, fill=CARD, outline=OL, width=12)
    d.text((570, 165), f"YAŞ {age}", font=font(90), fill=OL, anchor="mm")

    a = _e((t - 0.80) / 0.12)                  # sonuç etiketi
    if a > 0:
        f = font(78)
        tw = f.getlength("KENDİLİĞİNDEN")
        cx, cy = 1280, 165
        s = 0.6 + 0.4 * a
        hw, hh = (tw / 2 + 50) * s, 75 * s
        d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), hh - 4, fill=GLOW, outline=OL, width=12)
        if a > 0.7:
            d.text((cx, cy), "KENDİLİĞİNDEN", font=f, fill=OL, anchor="mm")

    # yuvarlak pencere: köşeleri kırp, kontur çiz
    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    win = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    win.paste(im, (0, 0), msk)
    ImageDraw.Draw(win).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(win)
