"""Canlı sahne: çamaşır makinesinin kapak lastiğinde deterjan artığı birikir, küflenir ve kötü koku yayar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
GEL = (120, 215, 235, 255)
GEL_OL = (30, 125, 170, 255)
GUNK = (176, 180, 120, 255)
MOLD = (52, 82, 48, 255)
MOLD_L = (104, 138, 70, 255)
RUBBER = (150, 156, 170, 255)
STINK = (125, 180, 50)
ZX, ZY, ZR = 1310, 730, 390          # büyüteç


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def _blobs(d, parts, fill, line, lw=12):
    for x, y, rx, ry in parts:
        ell(d, x, y, rx + lw, ry + lw, fill=line)
    for x, y, rx, ry in parts:
        ell(d, x, y, rx, ry, fill=fill)


def _machine(d, t):
    sick = _e((t - 0.45) / 0.35)
    body = _mix((250, 246, 240, 255), (218, 226, 188, 255), sick)
    for x in (190, 710):
        d.rounded_rectangle((x, 1100, x + 100, 1150), 16, fill=OL)
    d.rounded_rectangle((130, 280, 870, 1115), 60, fill=body, outline=OL, width=16)
    d.line((130, 500, 870, 500), fill=OL, width=14)
    # panelde yüz: rahat -> endişeli -> iğrenmiş
    for x in (370, 630):
        ell(d, x, 390, 48, 52, fill=WHITE, outline=OL, width=12)
        ell(d, x, 398 + 8 * sick, 20, 22, fill=OL)
    if t > 0.35:
        k = _e((t - 0.35) / 0.2)
        d.line((310, 325, 425, 325 - 30 * k), fill=OL, width=16)
        d.line((690, 325, 575, 325 - 30 * k), fill=OL, width=16)
    if t < 0.4:
        d.arc((455, 370, 545, 450), 20, 160, fill=OL, width=14)
    else:
        pts = [(440 + i * 15, 440 + (14 * sick) * (1 if i % 2 else -1)) for i in range(9)]
        d.line(pts, fill=OL, width=14, joint="curve")
    # kapak: lastik + cam
    cx, cy = 500, 800
    ell(d, cx, cy, 270, 270, fill=(190, 196, 208, 255), outline=OL, width=16)
    ell(d, cx, cy, 215, 215, fill=RUBBER, outline=OL, width=14)
    ell(d, cx, cy, 145, 145, fill=(120, 190, 232, 255), outline=OL, width=14)
    d.arc((cx - 105, cy - 105, cx + 105, cy + 105), 190, 265, fill=WHITE, width=22)
    # lastiğin altındaki birikinti
    build = _e(t / 0.4)
    mold = _e((t - 0.4) / 0.3)
    for i, a in enumerate((90, 68, 112, 48, 132)):
        k = _e(build * 1.8 - i * 0.2)
        if k > 0.05:
            x, y = cx + 180 * math.cos(math.radians(a)), cy + 180 * math.sin(math.radians(a))
            _blobs(d, [(x, y, 38 * k, 29 * k)], _mix(GEL, GUNK, mold), OL, 7)
            if mold > 0.1 * i:
                m = _e((mold - 0.1 * i) / 0.6)
                ell(d, x - 8, y - 3, 21 * m, 18 * m, fill=MOLD)
                ell(d, x + 18, y + 8, 12 * m, 11 * m, fill=MOLD)


def _zoom(t):
    """kapak lastiği kıvrımının kesiti"""
    im = Image.new("RGBA", (W, H), (222, 238, 248, 255))
    d = ImageDraw.Draw(im)
    build = _e(t / 0.4)
    mold = _e((t - 0.4) / 0.32)
    # lastik kıvrım (U biçimli oluk)
    top = [(880, 620), (1010, 610), (1070, 650), (1100, 790), (1180, 875), (1310, 900),
           (1440, 875), (1520, 790), (1550, 650), (1610, 610), (1740, 620)]
    d.polygon(top + [(1740, 1180), (880, 1180)], fill=RUBBER)
    d.line(top, fill=OL, width=18, joint="curve")
    d.line([(x, y + 75) for x, y in top], fill=(112, 118, 134, 255), width=26, joint="curve")

    # artık: tabakalar halinde yükselir
    if build > 0.02:
        col = _mix(GEL, GUNK, mold)
        line = _mix(GEL_OL, OL, mold)
        h = build
        parts = [(1310, 885 - 55 * h, 180 * h, 75 * h), (1190, 850 - 35 * h, 90 * h, 60 * h),
                 (1430, 850 - 35 * h, 90 * h, 60 * h), (1270, 850 - 90 * h, 90 * h, 62 * h),
                 (1375, 855 - 75 * h, 75 * h, 55 * h)]
        _blobs(d, parts, col, line)
        if mold < 0.5:
            ell(d, 1245, 835 - 90 * h, 32 * h, 17 * h, fill=WHITE)
    # damlalar oluğa düşer
    for i in range(5):
        k = (t - 0.01 - 0.065 * i) / 0.11
        if 0 < k < 1:
            x = 1310 + (-110, 60, -30, 120, 10)[i]
            y = 370 + 420 * k * k
            d.polygon([(x, y - 75), (x - 30, y - 8), (x + 30, y - 8)], fill=GEL_OL)
            ell(d, x, y, 38, 38, fill=GEL, outline=GEL_OL, width=10)
    # küf lekeleri büyür
    spots = ((1300, 790, 52), (1190, 835, 40), (1420, 820, 46), (1250, 865, 34), (1365, 870, 38),
             (1090, 735, 30), (1530, 725, 34), (1365, 755, 28), (1225, 765, 26))
    for i, (x, y, r) in enumerate(spots):
        k = _e((mold - 0.07 * i) / 0.42)
        if k <= 0:
            continue
        r *= k
        petals = [(x + r * 0.85 * math.cos(j * 1.047 + i), y + r * 0.75 * math.sin(j * 1.047 + i),
                   r * 0.42, r * 0.42) for j in range(6)]
        _blobs(d, petals + [(x, y, r, r * 0.85)], MOLD, MOLD_L, 9)
        ell(d, x - r * 0.3, y - r * 0.2, r * 0.18, r * 0.18, fill=MOLD_L)
        ell(d, x + r * 0.3, y + r * 0.2, r * 0.13, r * 0.13, fill=MOLD_L)
    return im


def _stink(im, t):
    s = _e((t - 0.68) / 0.24)
    if s <= 0:
        return
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for i, (x, y, L) in enumerate(((1150, 690, 390), (1320, 650, 380), (1490, 690, 390),
                                   (930, 800, 420), (75, 780, 420))):
        n = 36
        amp = 34 if 1000 < x else 24
        pts = [(x + amp * math.sin(j / n * math.pi * 3 + t * 14 + i), y - L * s * j / n) for j in range(n + 1)]
        for col, wd in ((OL, 48), (STINK + (255,), 26)):
            d.line(pts, fill=col, width=wd, joint="curve")
            for px, py in (pts[0], pts[-1]):
                ell(d, px, py, wd / 2, wd / 2, fill=col)
    g.putalpha(g.getchannel("A").point(lambda a: int(a * min(1, s * 1.6))))
    im.alpha_composite(g)


def camasir_makinesine_fazla_s3(t=1.0):
    t = min(1.0, max(0.0, t))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(190, 226, 244, 255))
    d.rectangle((16, 1140, W - 16, 1150), fill=OL)
    _machine(d, t)

    # büyüteç: bağlantı çizgileri + daire
    d.line((500, 922, ZX - 180, ZY + 345), fill=OL, width=12)
    d.line((500, 1038, ZX - 180, ZY + 345), fill=OL, width=12)
    ell(d, 500, 980, 120, 58, outline=OL, width=14)
    msk = Image.new("L", (W, H), 0)
    ell(ImageDraw.Draw(msk), ZX, ZY, ZR, ZR, fill=255)
    im.paste(_zoom(t), (0, 0), msk)
    d = ImageDraw.Draw(im)
    ell(d, ZX, ZY, ZR, ZR, outline=OL, width=30)

    _stink(im, t)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    lab = "ARTIK BİRİKİYO" if t < 0.4 else "KÜFLENİYO" if t < 0.7 else "KÖTÜ KOKU"
    f = font(88)
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 55, W / 2 + tw / 2 + 50, 215), 70, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.text((W / 2, 135), lab, font=f, fill=OL, anchor="mm")
    return down(im)
