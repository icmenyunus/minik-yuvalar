"""Canlı sahne: eski kartın yıllık ödeme kayıtları tik tik dolar, sonra terazide en ağır basan o olur."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
CREAM, GREY = (250, 246, 240, 255), (165, 165, 175, 255)
GREEN, RED = (80, 195, 120, 255), (232, 62, 62, 255)
YELLOW, WOOD = (255, 206, 70, 255), (190, 125, 75, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _card():
    """Yıpranmış eski kart."""
    c = Image.new("RGBA", (660, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((8, 8, 652, 412), 48, fill=(85, 135, 185, 255), outline=OL, width=16)
    d.rectangle((16, 62, 644, 132), fill=OL)
    d.rounded_rectangle((70, 180, 196, 274), 18, fill=YELLOW, outline=OL, width=10)
    d.line((70, 227, 196, 227), fill=OL, width=6)
    for g in range(4):
        for k in range(4):
            ell(d, 82 + g * 144 + k * 28, 344, 11, 11, fill=WHITE)
    for pts in ([(250, 190), (300, 215), (285, 245), (340, 262)], [(640, 300), (585, 285), (560, 310)]):
        d.line(pts, fill=(190, 215, 235, 255), width=10, joint="curve")   # çizikler
    d.polygon([(520, 390), (590, 260), (655, 295), (585, 420)], fill=(240, 220, 160, 255), outline=OL, width=8)  # bant
    return c


def _sheet(n):
    """4 yıllık ödeme kaydı; n tane ay tiklenmiş."""
    s = Image.new("RGBA", (680, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.rounded_rectangle((8, 30, 672, 632), 44, fill=CREAM, outline=OL, width=16)
    d.rounded_rectangle((8, 30, 672, 150), 44, fill=RED, outline=OL, width=16)
    for x in (170, 510):
        d.rounded_rectangle((x - 20, 8, x + 20, 90), 20, fill=GREY, outline=OL, width=10)
    for i in range(20):
        x, y = 88 + (i % 5) * 126, 218 + (i // 5) * 114
        on = i < n
        d.rounded_rectangle((x - 50, y - 46, x + 50, y + 46), 20, fill=GREEN if on else (225, 222, 216, 255), outline=OL, width=8)
        if on:
            d.line([(x - 27, y), (x - 7, y + 21), (x + 30, y - 20)], fill=WHITE, width=18, joint="curve")
    return s


def _put(im, layer, cx, cy, s):
    l = layer.resize((int(layer.width * s), int(layer.height * s)), Image.LANCZOS)
    im.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))


def karti_kapatinca_kredi_no_s3(t=1.0):
    t = min(1.0, max(0.0, t))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)

    n = min(20, 2 + int(18 * min(1.0, t / 0.42)))
    app = _e((t - 0.46) / 0.12)                     # terazi belirir
    fly = _e((t - 0.54) / 0.22)                     # kart + kayıtlar kefeye gider
    tip = _e((t - 0.74) / 0.14)                     # ağır kefe iner
    wob = 2.5 * math.sin((t - 0.88) / 0.12 * 2 * math.pi) * (1 - (t - 0.88) / 0.12) if t > 0.88 else 0
    ang = math.radians(-6 + 19 * tip + wob)         # + : sol aşağı

    px, py, arm = 900, 360, 500
    dx, dy = arm * math.cos(ang), arm * math.sin(ang)
    ends = [(px - dx, py + dy), (px + dx, py - dy)]
    drop = 520
    if app > 0:
        sc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sc)
        sd.rounded_rectangle((px - 34, py, px + 34, 1110), 20, fill=WOOD, outline=OL, width=14)
        sd.rounded_rectangle((px - 220, 1070, px + 220, 1145), 34, fill=WOOD, outline=OL, width=14)
        sd.line((ends[0], ends[1]), fill=OL, width=58)
        sd.line((ends[0], ends[1]), fill=YELLOW, width=30)
        ell(sd, px, py, 46, 46, fill=YELLOW, outline=OL, width=14)
        for ex, ey in ends:
            for s in (-1, 1):
                sd.line((ex, ey, ex + s * 260, ey + drop), fill=OL, width=12)
            ell(sd, ex, ey, 24, 24, fill=CREAM, outline=OL, width=10)
            sd.chord((ex - 280, ey + drop - 60, ex + 280, ey + drop + 60), 0, 180, fill=YELLOW, outline=OL, width=14)
        rx, ry = ends[1][0], ends[1][1] + drop      # öteki etkenler: küçük ağırlıklar
        for ox, w, h, col in ((-95, 150, 130, GREY), (95, 130, 100, (170, 130, 220, 255))):
            sd.rounded_rectangle((rx + ox - w / 2, ry - h, rx + ox + w / 2, ry + 4), 24, fill=col, outline=OL, width=14)
            ell(sd, rx + ox, ry - h - 14, 28, 22, outline=OL, width=14)
        sc.putalpha(sc.getchannel("A").point(lambda v: int(v * app)))
        im.alpha_composite(sc)

    # kayıtlar ve eski kart: önce büyük, sonra sol kefeye yığılır
    lx, ly = ends[0][0], ends[0][1] + drop
    arc = math.sin(math.pi * fly)
    s = 1.06 - 0.46 * fly                            # kefede 408x384
    sx = 1250 + (lx + 30 - 1250) * fly
    sy = 670 + (ly - 312 * 0.6 - 670) * fly - 90 * arc
    _put(im, _sheet(n), sx, sy, s)
    card = _card().rotate(7 - 15 * fly, Image.BICUBIC, expand=True)
    cx = 470 + (lx - 150 - 470) * fly
    cy = 670 + (ly - 80 - 670) * fly - 170 * arc
    _put(im, card, cx, cy, 1.05 - 0.63 * fly)         # kayıtları örtmesin diye küçülür
    d = ImageDraw.Draw(im)

    heavy = t >= 0.54
    lab = "EN AĞIR: ÖDEME" if heavy else "YILLARCA ÖDEME"
    f = font(90)
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 55, W / 2 + tw / 2 + 50, 205), 60,
                        fill=RED if heavy else CREAM, outline=OL, width=12)
    d.text((W / 2, 130), lab, font=f, fill=WHITE if heavy else OL, anchor="mm")
    return down(im)
