"""Canlı sahne: acele baskısıyla panikleyen biri mesajdaki koda bakar, neyi onayladığını (50.000 TL gönderimi) okumaz."""
import math
from PIL import Image, ImageDraw, ImageFilter
from art import OL, WHITE, ell, down, font

RED = (230, 55, 60, 255)
SKIN = (250, 202, 165, 255)
CREAM = (250, 246, 240, 255)
YELLOW = (255, 214, 70, 255)
SWEAT = (90, 180, 245, 255)
GREY = (185, 190, 205, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _face(d, cx, cy, panic, look, shock):
    d.rounded_rectangle((cx - 230, cy + 210, cx + 230, 1176), 110, fill=(120, 100, 190, 255), outline=OL, width=16,
                        corners=(True, True, False, False))
    for s in (-1, 1):
        ell(d, cx + s * 262, cy + 20, 50, 65, fill=SKIN, outline=OL, width=14)
    ell(d, cx, cy, 265, 275, fill=SKIN, outline=OL, width=16)
    d.chord((cx - 265, cy - 275, cx + 265, cy + 275), 210, 330, fill=(78, 50, 34, 255), outline=OL, width=14)
    for s in (-1, 1):
        ex = cx + s * 100
        ell(d, ex, cy - 15, 62, 50 + 25 * panic, fill=WHITE, outline=OL, width=12)
        pr = 27 - 11 * panic
        ell(d, ex + 28 * look, cy - 15 + 8 * look, pr, pr, fill=OL)
        d.line((ex - s * 60, cy - 110 - 55 * panic, ex + s * 60, cy - 110 - 5 * panic), fill=OL, width=20)
    if shock > 0.4:      # sonda: ağız açık
        ell(d, cx, cy + 140, 55, 30 + 45 * shock, fill=(120, 30, 45, 255), outline=OL, width=14)
    else:                # titrek ağız
        pts = [(cx - 90 + 30 * i, cy + 135 + (18 * panic if i % 2 else -8 * panic)) for i in range(7)]
        d.line(pts, fill=OL, width=16, joint="curve")


def _drop(d, x, y, s):
    d.polygon([(x, y - 60 * s), (x - 27 * s, y), (x + 27 * s, y)], fill=SWEAT)
    ell(d, x, y + 6 * s, 30 * s, 30 * s, fill=SWEAT, outline=OL, width=8)


def bankadan_aradilar_kodu_o_s3(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bg = (255, 224, 196, 255)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=bg, outline=OL, width=16)

    panic = _e(t / 0.3)
    arrive = _e((t - 0.14) / 0.17)    # mesaj ekrana iner
    gaze = _e((t - 0.38) / 0.14)      # gözler koda kilitlenir
    tap = _e((t - 0.52) / 0.14)       # parmak koda gider
    found = _e((t - 0.76) / 0.2)      # büyüteç tutar satırını açar

    # telefon (sağda)
    d.rounded_rectangle((900, 60, 1720, 1140), 100, fill=(55, 65, 85, 255), outline=OL, width=16)
    d.rounded_rectangle((940, 105, 1680, 1095), 65, fill=(214, 232, 250, 255), outline=OL, width=12)
    d.rounded_rectangle((1220, 130, 1400, 164), 17, fill=OL)

    # başta: arayan bastırıyor (çalan arama ekranı)
    if arrive < 1:
        for k in range(3):
            r = 150 + 45 * ((t * 12 + k) % 3)
            ell(d, 1310, 500, r, r, outline=(70, 130, 220, 255), width=10)
        ell(d, 1310, 500, 135, 135, fill=(75, 70, 95, 255), outline=OL, width=14)
        d.text((1310, 500), "?", font=font(170), fill=WHITE, anchor="mm")
        for bx, col in ((1150, RED), (1470, (80, 195, 110, 255))):
            ell(d, bx, 920, 80, 80, fill=col, outline=OL, width=12)
            d.arc((bx - 45, 902, bx + 45, 977), 210, 330, fill=WHITE, width=26)

    # mesaj balonu
    msg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(msg)
    dy = -960 * (1 - arrive)
    md.rounded_rectangle((980, 215 + dy, 1640, 1040 + dy), 55, fill=WHITE, outline=OL, width=14)
    ell(md, 1065, 295 + dy, 45, 45, fill=(70, 130, 220, 255), outline=OL, width=10)
    md.rounded_rectangle((1135, 275 + dy, 1500, 315 + dy), 20, fill=GREY)

    # tutar satırı: panikte bulanık, büyüteçle netleşir
    line = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(line)
    if found > 0.35:
        ld.rounded_rectangle((1005, 385 + dy, 1615, 625 + dy), 40, fill=YELLOW, outline=RED, width=16)
    ld.text((1310, 455 + dy), "50.000 TL", font=font(108), fill=RED if found > 0.35 else OL, anchor="mm")
    ld.text((1310, 565 + dy), "GÖNDERİLECEK", font=font(64), fill=OL, anchor="mm")
    blur = 11 * panic * (1 - _e(found / 0.6))
    if blur > 0.3:
        line = line.filter(ImageFilter.GaussianBlur(blur))
    msg.alpha_composite(line)
    md = ImageDraw.Draw(msg)

    # onay kodu: gözün gördüğü tek şey
    glow = gaze * (1 - found)
    if glow > 0:
        p = 14 + 14 * glow
        md.rounded_rectangle((1025 - p, 690 + dy - p, 1595 + p, 870 + dy + p), 50, fill=(255, 214, 70, int(255 * glow)))
    for k, ch in enumerate("4829"):
        x = 1040 + k * 138
        md.rounded_rectangle((x, 705 + dy, x + 124, 855 + dy), 30, fill=CREAM, outline=OL, width=12)
        md.text((x + 62, 780 + dy), ch, font=font(108), fill=OL, anchor="mm")
    for y, x1 in ((925, 1560), (975, 1400)):
        md.rounded_rectangle((1040, y + dy, x1, y + 24 + dy), 12, fill=GREY)
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).rounded_rectangle((946, 111, 1674, 1089), 60, fill=255)
    im.paste(msg, (0, 0), Image.composite(msg.getchannel("A"), Image.new("L", (W, H), 0), clip))
    d = ImageDraw.Draw(im)

    # yüz (solda), titrer
    shake = math.sin(t * 95) * 11 * panic * (1 - found)
    cx, cy = 440 + shake, 710
    _face(d, cx, cy, panic, gaze, found)
    for k, (sx, sy) in enumerate(((-310, -170), (315, -110), (-300, 90))):
        if panic > 0.3 + 0.25 * k:
            _drop(d, cx + sx, cy + sy + 50 * ((t * 3 + k * 0.33) % 1), 1.0)

    # bakış çizgisi: gözlerden koda
    if gaze > 0 and found < 0.3:
        x0, y0, x1, y1 = cx + 190, cy, 1005, 780
        for i in range(8):
            a, b = i / 8, (i + 0.55) / 8
            if a <= gaze:
                d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=RED, width=18)

    # parmak: aceleyle koda basar
    if tap > 0 and found < 0.5:
        away = _e(found / 0.5)
        fx, fy = 1500, 850 + 500 * (1 - tap) + 500 * away
        hand = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hand)
        hd.rounded_rectangle((fx - 50, fy, fx + 50, fy + 260), 50, fill=SKIN, outline=OL, width=14)
        hd.rounded_rectangle((fx - 70, fy + 170, fx + 150, fy + 500), 80, fill=SKIN, outline=OL, width=14)
        hand.paste((0, 0, 0, 0), (0, H - 24, W, H))
        im.alpha_composite(hand)
        d = ImageDraw.Draw(im)

    # büyüteç: tutar satırının üstüne gelir
    if found > 0:
        mx, my = 1622, 325 + 700 * (1 - found)
        d.line((mx + 40, my + 40, mx + 105, my + 105), fill=OL, width=52)
        d.line((mx + 45, my + 45, mx + 100, my + 100), fill=(160, 110, 70, 255), width=24)
        lens = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ell(ImageDraw.Draw(lens), mx, my, 75, 75, fill=(190, 230, 255, 110), outline=OL, width=22)
        im.alpha_composite(lens)
        d = ImageDraw.Draw(im)
        d.arc((mx - 40, my - 40, mx + 40, my + 40), 190, 260, fill=WHITE, width=14)

    # üstteki baskı balonu / sonuç etiketi
    late = t >= 0.82
    label = "OKUMADIN!" if late else "ÇABUK OL!"
    pulse = 0 if late else abs(math.sin(t * 28))
    f = font(int(88 + 8 * pulse))
    tw = f.getlength(label)
    lx, ly = 440, 190
    fill = RED if late else YELLOW
    if late:
        d.rounded_rectangle((lx - tw / 2 - 55, ly - 90, lx + tw / 2 + 55, ly + 90), 80, fill=fill, outline=OL, width=14)
    else:       # bağıran, dikenli balon
        pts = []
        for i in range(28):
            a = 2 * math.pi * i / 28
            r = 1.0 if i % 2 else 0.83
            pts.append((lx + math.cos(a) * 390 * r, ly + math.sin(a) * 155 * r))
        d.polygon(pts, fill=fill)
        d.line(pts + pts[:2], fill=OL, width=14, joint="curve")
    d.text((lx, ly), label, font=f, fill=WHITE if late else OL, anchor="mm")
    return down(im)
