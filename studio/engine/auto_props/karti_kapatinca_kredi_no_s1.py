"""Canlı sahne: boş kart kapatılır, toplam limit çubuğunun yarısı kopup düşer, aynı borç limiti daha dolu gösterir."""
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
BLUE, PURPLE = (70, 130, 230, 255), (150, 95, 215, 255)
RED, CREAM = (232, 62, 62, 255), (250, 246, 240, 255)
GREEN, GREY = (120, 215, 150, 255), (165, 165, 175, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def _card(color, debt):
    """Kredi kartı; debt=True ise sol yarısında kırmızı borç dolgusu."""
    c = Image.new("RGBA", (620, 390), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((8, 8, 612, 382), 46, fill=color)
    if debt:
        m = c.copy()
        ImageDraw.Draw(m).rectangle((0, 0, 310, 390), fill=RED)
        m.putalpha(c.getchannel("A"))
        c = m
        d = ImageDraw.Draw(c)
    d.rectangle((16, 58, 604, 128), fill=OL)
    d.rounded_rectangle((60, 170, 180, 260), 18, fill=(255, 206, 70, 255), outline=OL, width=10)
    d.line((60, 215, 180, 215), fill=OL, width=6)
    for g in range(4):
        for k in range(4):
            ell(d, 72 + g * 136 + k * 27, 322, 10, 10, fill=WHITE)
    d.rounded_rectangle((8, 8, 612, 382), 46, outline=OL, width=16)
    return c


def _pill(d, x, y, text, size, fg, bg):
    f = font(size)
    tw = f.getlength(text)
    d.rounded_rectangle((x - tw / 2 - 50, y - size * 0.8, x + tw / 2 + 50, y + size * 0.8), 56,
                        fill=bg, outline=OL, width=12)
    d.text((x, y), text, font=f, fill=fg, anchor="mm")


def karti_kapatinca_kredi_no_s1(t=1.0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)

    cross = _e((t - 0.18) / 0.18)     # çarpı basılır
    gone = _e((t - 0.50) / 0.32)      # kart ve limit parçası düşer
    full = _e((t - 0.80) / 0.15)      # sonuç: daha dolu

    # borçlu kart (kalır)
    im.alpha_composite(_card(BLUE, True), (180, 100))

    # kapatılan kart: çarpı, grileşme, küçülüp düşme
    c = _card(_mix(PURPLE, GREY, cross), False)
    if cross > 0:
        x = Image.new("RGBA", c.size, (0, 0, 0, 0))
        xd = ImageDraw.Draw(x)
        r = 150 * (1.5 - 0.5 * cross)
        for s in (-1, 1):
            a, b = (310 - r, 195 - s * r), (310 + r, 195 + s * r)
            for col, w in ((OL, 84), (RED, 52)):
                xd.line((a, b), fill=col, width=w)
                for p in (a, b):
                    ell(xd, p[0], p[1], w / 2, w / 2, fill=col)
        x.putalpha(x.getchannel("A").point(lambda v: int(v * cross)))
        c.alpha_composite(x)
    if gone < 1:
        k = 1 - 0.5 * gone
        c = c.resize((int(620 * k), int(390 * k)), Image.LANCZOS).rotate(-35 * gone, Image.BICUBIC, expand=True)
        c.putalpha(c.getchannel("A").point(lambda v: int(v * (1 - gone ** 3))))
        cx, cy = 1310 + 100 * gone, 295 + 330 * gone
        im.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
    d = ImageDraw.Draw(im)

    _pill(d, W / 2, 615, "TOPLAM LİMİT", 82, OL, CREAM)

    # toplam limit çubuğu: mavi kartın payı + mor kartın payı
    x0, xm, x1, y0, y1 = 150, 900, 1650, 740, 930
    mid = (x0 + xm) // 2              # borç = mavi kartın yarısı
    if gone > 0:                      # kaybolan limitin kesik çizgili izi
        for x in range(xm + 30, x1, 80):
            for y in (y0, y1):
                d.line((x, y, min(x + 44, x1), y), fill=OL, width=10)
        for y in range(y0, y1, 66):
            d.line((x1, y, x1, min(y + 38, y1)), fill=OL, width=10)
    d.rectangle((x0, y0, xm, y1), fill=GREEN)
    d.rectangle((x0, y0, mid, y1), fill=RED)
    d.rectangle((x0, y0, xm, y0 + 36), fill=BLUE)
    d.line((x0, y0 + 36, xm, y0 + 36), fill=OL, width=8)
    d.rectangle((x0, y0, xm, y1), outline=OL, width=16)

    if gone < 1:                      # mor kartın payı koparak düşer
        s = Image.new("RGBA", (x1 - xm + 20, y1 - y0 + 20), (0, 0, 0, 0))
        sd = ImageDraw.Draw(s)
        box = (10, 10, x1 - xm + 10, y1 - y0 + 10)
        sd.rectangle(box, fill=_mix(GREEN, GREY, cross))
        sd.rectangle((10, 10, box[2], 46), fill=_mix(PURPLE, GREY, cross))
        sd.line((10, 46, box[2], 46), fill=OL, width=8)
        sd.rectangle(box, outline=OL, width=16)
        s = s.rotate(-16 * gone, Image.BICUBIC, expand=True)
        s.putalpha(s.getchannel("A").point(lambda v: int(v * (1 - gone ** 3))))
        cx, cy = (xm + x1) / 2 + 30 * gone, (y0 + y1) / 2 + 170 * gone
        im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
        d = ImageDraw.Draw(im)

    # doluluk oranı: %25 → %50
    pct = int(round(25 + 25 * gone))
    px = W / 2 + (mid + 75 - W / 2) * gone
    _pill(d, px, 1065, f"%{pct} DOLU", 90, _mix(OL, WHITE, full), _mix(CREAM, RED, full))

    if full > 0:                      # yeni limitin yarısı dolu: vurgu çizgileri
        for sx, s in ((x0 + 10, -1), (xm - 10, 1)):
            for dy in (-55, 0, 55):
                ax, ay = sx + s * 35, (y0 + y1) / 2 + dy
                d.line((ax, ay, ax + s * 70 * full, ay + dy * 0.5 * full), fill=OL, width=16)
    return down(im)
