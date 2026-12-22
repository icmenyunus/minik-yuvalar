"""Canlı sahne: telefonda 'banka' araması — SMS kodu ve kart şifresi belirir, ikisine de kırmızı çarpı iner."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

RED = (230, 55, 60, 255)
SKIN = (250, 202, 165, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _paste(im, layer, cx, cy, s):
    """katmanı (cx, cy) etrafında s ölçeğiyle yapıştır"""
    if s <= 0.02:
        return
    w, h = max(1, int(layer.width * s)), max(1, int(layer.height * s))
    im.alpha_composite(layer.resize((w, h), Image.LANCZOS), (int(cx - w / 2), int(cy - h / 2)))


def _bank(d, cx, cy):
    d.polygon([(cx - 135, cy - 35), (cx, cy - 115), (cx + 135, cy - 35)], fill=(70, 130, 220, 255), outline=OL, width=12)
    for x in (-85, 0, 85):
        d.rectangle((cx + x - 22, cy - 35, cx + x + 22, cy + 65), fill=(70, 130, 220, 255), outline=OL, width=10)
    d.rounded_rectangle((cx - 140, cy + 60, cx + 140, cy + 105), 14, fill=(70, 130, 220, 255), outline=OL, width=12)


def _sms():
    g = Image.new("RGBA", (500, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.polygon([(90, 300), (60, 405), (210, 320)], fill=(90, 200, 120, 255), outline=OL, width=14)
    d.rounded_rectangle((20, 40, 480, 340), 80, fill=(90, 200, 120, 255), outline=OL, width=16)
    for k in range(4):  # gizli kod haneleri
        x = 70 + k * 95
        d.rounded_rectangle((x, 135, x + 75, 250), 20, fill=WHITE, outline=OL, width=10)
        ell(d, x + 37, 192, 19, 19, fill=OL)
    return g


def _card():
    g = Image.new("RGBA", (500, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle((15, 50, 485, 360), 45, fill=(250, 180, 50, 255), outline=OL, width=16)
    d.rectangle((23, 100, 477, 160), fill=OL)
    d.rounded_rectangle((60, 195, 160, 265), 16, fill=(255, 232, 140, 255), outline=OL, width=9)
    for k in range(4):  # şifre yıldızları
        x, y = 105 + k * 95, 312
        for a in (90, 30, 150):
            dx, dy = 28 * math.cos(math.radians(a)), 28 * math.sin(math.radians(a))
            d.line((x - dx, y - dy, x + dx, y + dy), fill=OL, width=13)
    return g


def _cross(im, cx, cy, p):
    """p 0→1: büyükten küçülerek damga gibi inen kırmızı çarpı"""
    if p <= 0:
        return
    g = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for col, w in ((OL, 92), (RED, 60)):
        for a, b in (((70, 70), (350, 350)), ((350, 70), (70, 350))):
            d.line((a, b), fill=col, width=w)
            for x, y in (a, b):
                ell(d, x, y, w / 2 - 1, w / 2 - 1, fill=col)
    q = _e(p)
    g.putalpha(g.getchannel("A").point(lambda v: int(v * q)))
    _paste(im, g, cx, cy, 1.6 - 0.6 * q)


def bankadan_aradilar_kodu_o_s1(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)

    # arayan: banka balonu
    d.polygon([(250, 370), (330, 500), (370, 370)], fill=WHITE, outline=OL, width=14)
    d.rounded_rectangle((110, 90, 530, 390), 90, fill=WHITE, outline=OL, width=16)
    _bank(d, 320, 240)

    # insan (omuz, kafa)
    d.rounded_rectangle((100, 900, 540, H - 8), 160, fill=(130, 100, 210, 255), outline=OL, width=16,
                        corners=(True, True, False, False))            # gövde pencerenin alt kenarında biter
    ell(d, 320, 720, 210, 220, fill=SKIN, outline=OL, width=16)
    d.chord((110, 500, 530, 800), 180, 360, fill=(95, 60, 45, 255), outline=OL, width=14)
    calm = t >= 0.88
    for x in (245, 375):
        if calm:
            d.arc((x - 32, 705, x + 32, 760), 190, 350, fill=OL, width=14)
        else:
            ell(d, x, 725, 20, 24, fill=OL)
    if calm:
        d.chord((240, 760, 400, 865), 0, 180, fill=WHITE, outline=OL, width=14)
    else:
        ell(d, 320, 830, 36, 28, fill=(150, 60, 60, 255), outline=OL, width=12)

    # kulaktaki telefon ve el
    d.rounded_rectangle((470, 620, 590, 880), 40, fill=(55, 65, 85, 255), outline=OL, width=16)
    ell(d, 535, 885, 75, 65, fill=SKIN, outline=OL, width=14)
    if t < 0.88:  # arama dalgaları
        for k in range(3):
            r = 45 + 40 * ((k + t * 6) % 3)
            d.arc((590 - r, 690 - r, 590 + r, 690 + r), -35, 35, fill=OL, width=12)

    # iki istek: SMS kodu, sonra kart şifresi
    f = font(64)
    for cx, make, lab, t0, tx in ((930, _sms, "SMS KODU", 0.08, 0.26), (1475, _card, "KART ŞİFRESİ", 0.46, 0.76)):
        p = _e((t - t0) / 0.16)
        if p <= 0:
            d.rounded_rectangle((cx - 230, 300, cx + 230, 760), 60, fill=(170, 208, 232, 255))
            d.text((cx, 530), "?", font=font(220), fill=WHITE, anchor="mm")
            continue
        _paste(im, make(), cx, 500, 0.4 + 0.6 * p)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((cx - 260, 830, cx + 260, 970), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
        d.text((cx, 900), lab, font=f, fill=OL, anchor="mm")
        _cross(im, cx, 500, (t - tx) / 0.12)
        d = ImageDraw.Draw(im)
    return down(im)
