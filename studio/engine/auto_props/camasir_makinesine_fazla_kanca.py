"""Canlı sahne: çamaşır makinesine şişeyle bol deterjan boca edilir, köpük camı doldurup dışarı taşar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
FLOOR = 1010
SKIN = (247, 205, 165, 255)
SHIRT = (255, 150, 60, 255)
GEL = (60, 120, 235, 255)
FOAM = (255, 255, 255, 255)
FOAM_OL = (120, 175, 215, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _foam(d, blobs, grow):
    """blobs: (x, y, r, gecikme) — kabarcıklar sırayla büyür."""
    live = []
    for x, y, r, lag in blobs:
        k = _e((grow - lag) / max(0.05, 1 - lag))
        if k > 0.02:
            live.append((x, y, r * k))
    for x, y, r in live:  # dış kontur
        ell(d, x, y, r + 11, r + 11, fill=OL)
    for x, y, r in live:
        ell(d, x, y, r, r, fill=FOAM)
    for x, y, r in live:  # kabarcık parıltıları
        if r > 30:
            d.arc((x - r * .65, y - r * .65, x + r * .65, y + r * .65), 190, 285, fill=FOAM_OL, width=10)


def _person(d, t):
    hx, hy = 290, 500
    shock = t > 0.68
    d.rounded_rectangle((150, 640, 430, 1090), 110, fill=SHIRT, outline=OL, width=16)
    ell(d, hx, hy, 150, 160, fill=SKIN, outline=OL, width=16)
    d.chord((hx - 150, hy - 162, hx + 150, hy + 60), 180, 360, fill=(90, 55, 35, 255), outline=OL, width=14)
    for ex in (hx - 30, hx + 80):
        if shock:
            ell(d, ex, hy, 34, 40, fill=WHITE, outline=OL, width=10)
            ell(d, ex, hy, 12, 14, fill=OL)
        else:
            ell(d, ex, hy, 17, 20, fill=OL)
    if shock:
        ell(d, hx + 35, hy + 90, 38, 46, fill=(120, 30, 45, 255), outline=OL, width=10)
    else:  # keyifli sırıtış
        d.chord((hx - 40, hy + 25, hx + 110, hy + 120), 0, 180, fill=(120, 30, 45, 255), outline=OL, width=10)


def _machine(d, t):
    d.rounded_rectangle((780, 420, 1500, 1080), 50, fill=(236, 240, 246, 255), outline=OL, width=16)
    d.line((788, 570, 1492, 570), fill=OL, width=12)
    for x in (1270, 1390):
        ell(d, x, 495, 42, 42, fill=(150, 160, 178, 255), outline=OL, width=10)
        d.line((x, 495, x + 20, 470), fill=OL, width=10)
    # açık deterjan çekmecesi
    d.rounded_rectangle((810, 450, 1070, 540), 20, fill=(180, 190, 205, 255), outline=OL, width=12)
    d.rounded_rectangle((835, 464, 1045, 500), 14, fill=(80, 90, 110, 255))
    level = _e(t / 0.35)
    if level > 0.05:
        d.rounded_rectangle((835, 500 - 36 * level, 1045, 500), 14, fill=GEL)
    # kapak
    cx, cy = 1140, 815
    ell(d, cx, cy, 215, 215, fill=(150, 160, 178, 255), outline=OL, width=16)
    ell(d, cx, cy, 165, 165, fill=(130, 200, 240, 255), outline=OL, width=14)
    spin = _e((t - 0.25) / 0.75) * math.pi * 5
    for k, col in enumerate(((230, 70, 80, 255), (90, 180, 100, 255), (250, 200, 60, 255))):
        a = spin + k * 2.1 + 0.6
        ell(d, cx + 75 * math.cos(a), cy + 75 * math.sin(a), 62, 48, fill=col, outline=OL, width=10)


def _drum_foam(im, t):
    fill = _e((t - 0.3) / 0.35)
    if fill <= 0:
        return
    cx, cy, R = 1140, 815, 158
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    top = cy + R - (2 * R + 30) * fill
    d.rectangle((cx - R, top, cx + R, cy + R), fill=FOAM)
    for k in range(6):
        x = cx - R + k * 64
        ell(d, x, top, 48, 48, fill=FOAM, outline=FOAM_OL, width=8)
    for x, y, r in ((-80, 60, 30), (50, 30, 42), (10, 110, 26), (95, 100, 22), (-40, -40, 24), (70, -70, 30)):
        if cy + y > top + 30:
            ell(d, cx + x, cy + y, r, r, outline=FOAM_OL, width=8)
    mask = Image.new("L", (W, H), 0)
    ell(ImageDraw.Draw(mask), cx, cy, R, R, fill=255)
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (W, H), 0), mask))
    im.alpha_composite(layer)
    ImageDraw.Draw(im).arc((cx - 120, cy - 120, cx + 120, cy + 120), 195, 250, fill=(190, 225, 250, 255), width=18)


def _bottle(im, t):
    """Deterjan şişesi: eğilip döker, sonra geri çekilir. Ağzı çekmecenin üstünde."""
    tilt = 0.7 + 0.3 * _e(t / 0.1) - _e((t - 0.45) / 0.15)
    s = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.rounded_rectangle((170, 170, 430, 530), 60, fill=(150, 80, 200, 255), outline=OL, width=16)
    d.rounded_rectangle((250, 90, 350, 185), 16, fill=(250, 200, 60, 255), outline=OL, width=14)
    d.rounded_rectangle((200, 280, 400, 440), 30, fill=WHITE, outline=OL, width=10)
    for x, y, r in ((265, 370, 36), (325, 340, 28), (340, 400, 22)):
        ell(d, x, y, r, r, fill=(170, 215, 250, 255), outline=OL, width=8)
    ang = 25 + 100 * tilt  # saat yönünde derece
    rot = s.rotate(-ang, resample=Image.BICUBIC)
    a = math.radians(ang)
    # ağız, şişe merkezinden 210 px yukarıda
    mx, my = 900, 390 - 30 * (1 - tilt)
    bx, by = mx - 210 * math.sin(a), my + 210 * math.cos(a)
    d = ImageDraw.Draw(im)
    if t < 0.48:  # akan deterjan
        d.line((mx, my, mx + 22, my + 50, mx + 30, 480), fill=OL, width=62, joint="curve")
        d.line((mx, my, mx + 22, my + 50, mx + 30, 480), fill=GEL, width=40, joint="curve")
    im.alpha_composite(rot, (int(bx) - 300, int(by) - 300))
    d = ImageDraw.Draw(im)
    # kol ve el
    arm = [(370, 730), (540, 700), (bx - 60, by + 20)]
    d.line(arm, fill=OL, width=112, joint="curve")
    d.line(arm, fill=SHIRT, width=82, joint="curve")
    ell(d, *arm[0], 52, 52, fill=SHIRT)
    ell(d, bx - 50, by + 20, 70, 66, fill=SKIN, outline=OL, width=14)


def camasir_makinesine_fazla_kanca(t=1.0):
    t = min(1.0, max(0.0, t))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 236, 255))
    for x in range(200, W - 8, 200):
        d.line((x, 16, x, FLOOR), fill=(170, 208, 220, 255), width=8)
    for y in range(230, FLOOR, 200):
        d.line((16, y, W - 16, y), fill=(170, 208, 220, 255), width=8)
    d.rectangle((16, FLOOR, W - 16, H - 70), fill=(214, 170, 120, 255))
    d.rounded_rectangle((16, H - 130, W - 16, H - 16), 52, fill=(214, 170, 120, 255))
    d.line((16, FLOOR, W - 16, FLOOR), fill=OL, width=14)

    _person(d, t)
    _machine(d, t)
    _drum_foam(im, t)
    _bottle(im, t)
    d = ImageDraw.Draw(im)

    # köpük taşması: çekmece, kapak çevresi, sonra yer
    _foam(d, [(860, 470, 75, 0), (950, 430, 105, .1), (1050, 455, 85, .2), (830, 560, 60, .3),
              (1140, 420, 70, .45), (815, 650, 48, .5)], _e((t - 0.45) / 0.35))
    _foam(d, [(980, 960, 70, 0), (1060, 1015, 85, .1), (1210, 1020, 75, .2), (1330, 960, 55, .35),
              (930, 1060, 100, .2), (1130, 1080, 110, .3), (1320, 1070, 105, .35), (790, 1090, 85, .45),
              (1490, 1085, 95, .5), (650, 1110, 65, .65), (1620, 1110, 70, .7)], _e((t - 0.4) / 0.5))
    _foam(d, [(1560, 420, 44, 0), (1640, 620, 30, .3), (700, 330, 34, .4), (1600, 850, 52, .2)],
          _e((t - 0.75) / 0.25))

    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    lab = "BOL DETERJAN!" if t < 0.6 else "KÖPÜK TAŞTI!"
    f = font(90)
    tw = f.getlength(lab)
    lx = 1320  # etiket sağda: şişe solda kalır
    d.rounded_rectangle((lx - tw / 2 - 50, 60, lx + tw / 2 + 50, 210), 70,
                        fill=(250, 246, 240, 255), outline=OL, width=14)
    d.text((lx, 135), lab, font=f, fill=OL, anchor="mm")
    return down(im)
