"""Canlı sahne: korka korka cımbızla tek beyaz teli koparma anı; kökü kızarır, "3 tane mi?" korkusu başlar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

SKIN = (247, 205, 165, 255)
DARK = (78, 50, 34, 255)
CARD = (250, 246, 240, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _white_hair(d, pts, w=26):
    for col, width in ((OL, w + 20), (WHITE, w)):
        d.line(pts, fill=col, width=width, joint="curve")
        ell(d, *pts[-1], width / 2, width / 2, fill=col)


def _label(d, cx, cy, text, size=80, color=OL):
    f = font(size)
    tw = f.getlength(text)
    d.rounded_rectangle((cx - tw / 2 - 40, cy - 70, cx + tw / 2 + 40, cy + 70), 60, fill=CARD, outline=OL, width=12)
    d.text((cx, cy), text, font=f, fill=color, anchor="mm")


def sac_beyazini_koparinca_c_kanca(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (92, 170, 205, 255))
    d = ImageDraw.Draw(im)

    reach = _e(t / 0.34)               # cımbız yaklaşır (titreyerek)
    pull = _e((t - 0.40) / 0.20)       # deri çekilir
    out = _e((t - 0.60) / 0.14)        # tel kopar
    fear = _e((t - 0.72) / 0.24)       # korku balonu

    # kafa
    hx = 640
    ell(d, hx - 440, 850, 70, 95, fill=SKIN, outline=OL, width=14)
    ell(d, hx + 440, 850, 70, 95, fill=SKIN, outline=OL, width=14)
    ell(d, hx, 850, 440, 470, fill=SKIN, outline=OL, width=16)
    d.chord((hx - 450, 370, hx + 450, 1110), 180, 360, fill=DARK, outline=OL, width=16)
    for k in range(6):                 # kâkül
        ell(d, hx - 325 + k * 130, 740, 82, 55, fill=DARK)

    # yüz: gözler cımbıza bakar
    for ex in (hx - 160, hx + 160):
        ell(d, ex, 900, 82, 92, fill=WHITE, outline=OL, width=12)
        ell(d, ex + 25, 865, 32 - 8 * pull, 32 - 8 * pull, fill=OL)
    d.line((hx - 250, 815, hx - 90, 775), fill=OL, width=20)
    d.line((hx + 90, 775, hx + 250, 815), fill=OL, width=20)
    if out <= 0:                       # titrek ağız
        d.line([(hx - 100 + i * 25, 1070 + (14 if i % 2 else -14)) for i in range(9)], fill=OL, width=16, joint="curve")
    else:                              # "ayy!"
        ell(d, hx, 1080, 55 + 20 * out, 30 + 45 * out, fill=(120, 30, 45, 255), outline=OL, width=14)
    for k, (sx, sy) in enumerate(((hx - 340, 850), (hx + 345, 920))):   # ter damlaları
        y = sy + 70 * ((t * 1.6 + k * 0.5) % 1.0)
        d.polygon([(sx, y - 65), (sx - 32, y + 5), (sx + 32, y + 5)], fill=(150, 220, 255, 255), outline=OL)
        ell(d, sx, y + 14, 34, 34, fill=(150, 220, 255, 255), outline=OL, width=8)
        ell(d, sx, y + 4, 24, 24, fill=(150, 220, 255, 255))

    # beyaz tel ve cımbız ucu
    rx, ry = 690, 440                  # kök
    shake = math.sin(t * 70) * 14 * (1 - pull)
    gx = 705 + 420 * (1 - reach) + shake + 40 * pull + 210 * out    # cımbızın tuttuğu nokta
    gy = 250 - 90 * (1 - reach) - 75 * pull - 15 * out

    if out > 0:                        # boş kalan kök kızarır
        red = _e((t - 0.62) / 0.3)
        ell(d, rx, ry + 10, 45 + 55 * red, 25 + 30 * red, fill=(235, 70, 70, 255), outline=OL, width=10)
        ell(d, rx, ry + 8, 16, 11, fill=(120, 30, 45, 255))
        for a in (-160, -125, -55, -20):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line((rx + c * 130, ry + s * 80, rx + c * (130 + 60 * red), ry + s * (80 + 50 * red)),
                   fill=(255, 225, 80, 255), width=18)

    if out <= 0:
        lift = 65 * pull
        if pull > 0:                   # saç dibi tenteleşir
            d.polygon([(rx - 80, ry + 10), (rx, ry - lift), (rx + 80, ry + 10)], fill=DARK, outline=OL)
        base = (rx, ry - lift)
        if reach < 1:
            pts = [base, (670, 360), (700, 270), (705, 180)]
        else:
            pts = [base, ((base[0] + gx) / 2 - 20 * (1 - pull), (base[1] + gy) / 2), (gx, gy), (gx - 15, gy - 70)]
        _white_hair(d, pts)
    else:                              # kopan tel + kök ucu
        base = (gx - 40, gy + 200)
        _white_hair(d, [base, (gx - 35, gy + 100), (gx, gy), (gx - 15, gy - 70)])
        ell(d, base[0], base[1] + 10, 26, 34, fill=(250, 225, 190, 255), outline=OL, width=10)

    # cımbız + onu tutan el
    ex, ey = gx + 440, gy + 30
    for off in (-1, 1):
        arm = [(gx - 5, gy + off * 18), (gx + 170, gy + off * 58 + 8), (ex, ey + off * 26)]
        d.line(arm, fill=OL, width=54, joint="curve")
        d.line(arm, fill=(205, 212, 225, 255), width=28, joint="curve")
        ell(d, gx - 3, gy + off * 18, 20, 16, fill=(205, 212, 225, 255), outline=OL, width=9)
    d.line((ex + 70, ey + 40, ex + 700, ey + 360), fill=OL, width=190)
    d.line((ex + 70, ey + 40, ex + 700, ey + 360), fill=SKIN, width=158)
    ell(d, ex + 45, ey + 30, 130, 112, fill=SKIN, outline=OL, width=14)
    d.rounded_rectangle((ex - 95, ey - 75, ex + 65, ey + 5), 40, fill=SKIN, outline=OL, width=14)   # işaret parmağı
    d.rounded_rectangle((ex - 70, ey + 20, ex + 80, ey + 105), 40, fill=SKIN, outline=OL, width=14)  # başparmak

    # korku balonu: üç beyaz tel
    if fear > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        bx, by = 1420, 810
        for px, py, r in ((1105, 1030, 26), (1150, 965, 40)):
            ell(gd, px, py, r, r, fill=CARD, outline=OL, width=10)
        ell(gd, bx, by, 300, 280, fill=CARD, outline=OL, width=14)
        gd.chord((bx - 200, by - 20, bx + 200, by + 140), 180, 360, fill=DARK, outline=OL, width=12)
        for k, dx in enumerate((-105, 0, 105)):
            h = 180 * _e((t - 0.76 - k * 0.05) / 0.12)
            if h > 5:
                y0 = by + abs(dx) * 0.12
                _white_hair(gd, [(bx + dx, y0), (bx + dx * 1.15 - 18, y0 - h * 0.4),
                                 (bx + dx * 1.3 + 12, y0 - h * 0.75), (bx + dx * 1.45, y0 - h)], 20)
        _label(gd, bx, by + 160, "3 TANE Mİ?!", 72, (215, 45, 55, 255))
        g.putalpha(g.getchannel("A").point(lambda a: int(a * fear)))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
    else:
        _label(d, 1420, 1040, "KOPARSAM MI?" if t < 0.4 else "ÇEEEK!", 78)

    # yuvarlak pencere: taşanı kırp, kontur çiz
    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    win = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    win.paste(im, (0, 0), msk)
    ImageDraw.Draw(win).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(win)
