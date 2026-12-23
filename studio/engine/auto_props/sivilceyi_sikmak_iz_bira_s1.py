"""Canlı sahne: deri kesiti — sivilce sıkılınca iltihap derine itilir, gözenek duvarı yırtılır, şişlik büyür."""
import math
from PIL import Image, ImageChops, ImageDraw
from art import OL, WHITE, ell, down, font

PUS = (255, 221, 80, 255)
WALL = (214, 92, 104, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return a + (b - a) * k


def _finger(d, tip, side):
    """side: -1 soldan, +1 sağdan gelen parmak"""
    x, y = tip
    end = (x + side * 620, y - 430)
    for r, col in ((112, OL), (96, (250, 205, 170, 255))):
        d.line((tip, end), fill=col, width=r * 2)
        ell(d, x, y, r, r, fill=col)
        ell(d, end[0], end[1], r, r, fill=col)
    nx, ny = x + side * 90, y - 112                                # tırnak
    ell(d, nx, ny, 62, 40, fill=(255, 228, 220, 255), outline=OL, width=10)


def sivilceyi_sikmak_iz_bira_s1(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255))

    press = _e((t - 0.04) / 0.34)          # parmaklar bastırır
    push = _e((t - 0.14) / 0.34)           # iltihap derine itilir
    tear = _e((t - 0.45) / 0.18)           # duvar yırtılır
    swell = _e((t - 0.62) / 0.36)          # şişlik büyür
    lift = _e((t - 0.72) / 0.24)           # parmaklar çekilir

    cx, base = 900, 480
    amp = 90 + 140 * swell
    spread = 190 + 180 * swell

    def surf(x):
        return base - amp * math.exp(-((x - cx) / spread) ** 2)

    top = [(x, surf(x)) for x in range(0, W + 1, 12)]
    skin = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s = ImageDraw.Draw(skin)
    s.polygon(top + [(W, H), (0, H)], fill=(246, 196, 160, 255))
    s.rectangle((0, 900, W, H), fill=(236, 170, 135, 255))

    # kızarıklık
    red = 0.25 + 0.75 * swell
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for k in range(8, 0, -1):
        ell(gd, cx, 650 + 80 * swell, (260 + 330 * swell) * k / 8 + 60, (180 + 210 * swell) * k / 8 + 40,
            fill=(232, 50, 55, int(16 + 26 * red)))
    glow.putalpha(ImageChops.multiply(glow.getchannel("A"), skin.getchannel("A")))
    skin.alpha_composite(glow)
    s = ImageDraw.Draw(skin)
    s.line(top, fill=OL, width=16, joint="curve")
    im.alpha_composite(skin)
    d = ImageDraw.Draw(im)

    # derine yayılan iltihap (yırtıktan sonra)
    bottom = _mix(750, 820, push)
    if tear > 0:
        g = 0.55 * tear + 0.45 * swell
        blobs = ((0, 40, 125, 80), (-105, 70, 85, 62), (100, 85, 95, 66), (10, 110, 100, 60))
        for extra, col in ((14, OL), (0, PUS)):
            for dx, dy, rx, ry in blobs:
                ell(d, cx + dx * g * 1.5, bottom + dy * g, rx * g + extra, ry * g + extra, fill=col)

    # gözenek kesesi: yanlardan sıkışır, aşağı uzar
    nx = _mix(52, 30, press * (1 - lift))             # ağız
    rx = _mix(190, 115, push)
    ytop = surf(cx) + 4 + (amp - 90) * _e((t - 0.66) / 0.2)   # şişince ağız derinde kalır, üstü kapanır
    cy = _mix(615, 660, push)
    right = [(cx + nx, ytop), (cx + nx * 0.9, ytop + 60)]
    for i in range(0, 19):
        a = math.radians(-60 + i * 150 / 18)          # -60° → 90°
        ry = (cy - ytop - 60) if a < 0 else (bottom - cy)
        right.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    left = [(2 * cx - x, y) for x, y in right]
    sac = right + left[::-1][1:]
    d.polygon(sac, fill=PUS)
    ell(d, cx - rx * 0.45, cy - 20, 22, 46, fill=(255, 245, 180, 255))

    if tear <= 0:
        d.line(left[::-1] + right[1:], fill=OL, width=46, joint="curve")
        d.line(left[::-1] + right[1:], fill=WALL, width=22, joint="curve")
    else:
        cut = len(right) - 1 - int(round(1 + 4 * tear))           # alttan açılan yırtık
        for side, sg in ((right, 1), (left, -1)):
            seg = side[:cut]
            x, y = seg[-1]
            seg = seg + [(x + sg * 30 * tear, y + 22 * tear), (x + sg * 4 * tear, y + 40 * tear),
                         (x + sg * 40 * tear, y + 70 * tear)]
            d.line(seg, fill=OL, width=46, joint="curve")
            d.line(seg, fill=WALL, width=22, joint="curve")

    shut = _e((t - 0.72) / 0.2)                                    # ağız kapanır
    if shut > 0:
        ell(d, cx, ytop, (nx + 30) * shut, 22 * shut, fill=WALL, outline=OL, width=min(10, int(20 * shut)))

    # yüzeyden çıkan küçük kısım
    out = press * (1 - lift)
    if out > 0.05:
        ell(d, cx, ytop - 46 * out, 34 * out + 8, 46 * out + 8, fill=PUS, outline=OL, width=12)
    elif press < 0.05:
        ell(d, cx, ytop + 6, 58, 34, fill=WHITE, outline=OL, width=12)
        ell(d, cx, ytop + 8, 34, 18, fill=PUS)

    # aşağı itme okları
    if 0.16 < t < 0.64:
        off = 50 * _e((t - 0.16) / 0.4)
        for ax in (cx - 270, cx + 270):
            y = 620 + off
            d.polygon([(ax - 30, y), (ax + 30, y), (ax + 30, y + 110), (ax + 70, y + 110), (ax, y + 210),
                       (ax - 70, y + 110), (ax - 30, y + 110)], fill=(230, 50, 60, 255), outline=OL, width=12)

    # parmaklar
    gap = _mix(_mix(520, 205, press), 560, lift)
    tipy = _mix(_mix(230, 340, press), 180, lift)
    fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    _finger(fd, (cx - gap, tipy), -1)
    _finger(fd, (cx + gap, tipy), 1)
    im.alpha_composite(fl)
    d = ImageDraw.Draw(im)

    # yırtılma parıltısı
    if 0.48 < t < 0.8:
        for ang in (25, 55, 125, 155):
            a = math.radians(ang)
            d.line((cx + 230 * math.cos(a), bottom - 20 + 140 * math.sin(a),
                    cx + 320 * math.cos(a), bottom - 20 + 210 * math.sin(a)), fill=OL, width=18)

    lab = None if t < 0.2 else "DERİNE İTİLİYO" if t < 0.56 else "DUVAR YIRTILDI"
    if lab:
        f = font(84)
        tw = f.getlength(lab)
        d.rounded_rectangle((cx - tw / 2 - 44, 1030, cx + tw / 2 + 44, 1160), 60,
                            fill=(250, 246, 240, 255), outline=OL, width=12)
        d.text((cx, 1095), lab, font=f, fill=OL, anchor="mm")

    # yuvarlak köşeli pencere + kontur
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
