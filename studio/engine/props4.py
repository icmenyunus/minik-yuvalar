"""Video 4 props: phone screens, credit card, fishing hook, door. 2x drawn, downsampled."""
import math, sys
from functools import lru_cache
from PIL import Image, ImageDraw

from art import OL, WHITE, ell, down, font  # noqa: E402

PW, PH = 640, 1240  # phone at 2x


def _phone_base():
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, PW, PH), 90, fill=OL)
    d.rounded_rectangle((22, 22, PW - 22, PH - 22), 72, fill=(245, 246, 250, 255))
    d.rounded_rectangle((PW / 2 - 90, 40, PW / 2 + 90, 84), 22, fill=OL)  # island
    return im, d


def _t(d, xy, s, size, fill=OL, anchor="la"):
    d.text(xy, s, font=font(size), fill=fill, anchor=anchor)


@lru_cache(maxsize=4)
def phone_sms():
    im, d = _phone_base()
    _t(d, (PW / 2, 150), "Mesajlar", 40, (120, 120, 135, 255), "mm")
    ell(d, PW / 2, 250, 60, 60, fill=(200, 200, 210, 255))
    _t(d, (PW / 2, 250), "?", 64, WHITE, "mm")
    _t(d, (PW / 2, 345), "+90 5XX XXX XX XX", 30, (120, 120, 135, 255), "mm")
    d.rounded_rectangle((60, 420, PW - 70, 900), 46, fill=(229, 229, 234, 255))
    lines = ["TEBRİKLER!", "iPhone kazandınız.", "Sadece kargo ücreti:", "54 TL", "Hemen al:"]
    y = 460
    for i, s in enumerate(lines):
        _t(d, (95, y), s, 40 if i else 46, (225, 40, 50, 255) if i in (0, 3) else OL)
        y += 70 if i else 80
    _t(d, (95, y), "kazan-hediye.xyz", 40, (30, 110, 230, 255))
    d.line((95, y + 52, 430, y + 52), fill=(30, 110, 230, 255), width=4)
    return down(im)


@lru_cache(maxsize=24)
def phone_site(digits=0):
    im, d = _phone_base()
    d.rectangle((22, 110, PW - 22, 200), fill=(230, 232, 238, 255))
    _t(d, (PW / 2, 155), "kazan-hediye.xyz", 34, (90, 90, 105, 255), "mm")
    d.rectangle((22, 200, PW - 22, 330), fill=(255, 200, 0, 255))
    _t(d, (PW / 2, 265), "HEDİYE MERKEZİ", 50, OL, "mm")
    _t(d, (70, 380), "Kargo ücreti: 54 TL", 38)
    labels = ["Kart numarası", "Son kullanma", "CVV"]
    vals = ["4543 1287 6602 5454", "08/29", "317"]
    total = sum(len(v.replace(" ", "").replace("/", "")) for v in vals)
    left = digits
    y = 460
    for lab, v in zip(labels, vals):
        _t(d, (70, y), lab, 30, (110, 110, 125, 255))
        d.rounded_rectangle((60, y + 40, PW - 60, y + 130), 18, fill=WHITE, outline=(190, 190, 205, 255), width=4)
        raw = v.replace(" ", "").replace("/", "")
        k = max(0, min(len(raw), left)); left -= k
        shown, c = "", 0
        for ch in v:
            if ch in " /":
                if c < k: shown += ch
                continue
            if c < k: shown += ch
            c += 1
        _t(d, (85, y + 62), shown, 42)
        y += 190
    d.rounded_rectangle((60, 1060, PW - 60, 1160), 26, fill=(40, 170, 90, 255))
    _t(d, (PW / 2, 1110), "ÖDE VE KAZAN", 44, WHITE, "mm")
    return down(im)


@lru_cache(maxsize=2)
def phone_call(name="BANKAM", sub="aranıyor…"):  # [CHANGED] caller text configurable
    im, d = _phone_base()
    d.rounded_rectangle((22, 22, PW - 22, PH - 22), 72, fill=(30, 36, 52, 255))
    d.rounded_rectangle((PW / 2 - 90, 40, PW / 2 + 90, 84), 22, fill=OL)
    _t(d, (PW / 2, 300), name, 70, WHITE, "mm")
    _t(d, (PW / 2, 380), sub, 40, (170, 180, 200, 255), "mm")
    ell(d, PW / 2, 1020, 80, 80, fill=(40, 170, 90, 255))
    d.arc((PW / 2 - 40, 980, PW / 2 + 40, 1060), 200, 340, fill=WHITE, width=14)
    return down(im)


@lru_cache(maxsize=4)
def credit_card(locked=False):
    W, H = 860, 540
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W, H), 50, fill=(36, 52, 110, 255))
    # [FIX] decorative circle clipped to the card shape
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(deco).ellipse((480, -200, 1100, 360), fill=(56, 78, 150, 255))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W, H), 50, fill=255)
    im.paste(deco, (0, 0), Image.composite(deco.getchannel("A"), Image.new("L", (W, H), 0), mask))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W, H), 50, outline=OL, width=12)
    d.rounded_rectangle((80, 170, 200, 260), 16, fill=(230, 196, 90, 255), outline=OL, width=6)
    d.line((80, 215, 200, 215), fill=OL, width=4)
    d.line((140, 170, 140, 260), fill=OL, width=4)
    _t(d, (80, 320), "•••• •••• •••• 5454", 60, WHITE)
    _t(d, (80, 430), "AVEL", 46, (200, 210, 240, 255))
    _t(d, (80, 60), "KREDİ KARTI", 40, (200, 210, 240, 255))
    img = im
    if locked:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((0, 0, W, H), 50, fill=(20, 20, 30, 150))
        ld.rounded_rectangle((330, 230, 530, 400), 24, fill=(225, 40, 50, 255), outline=OL, width=10)
        ld.arc((360, 120, 500, 300), 180, 360, fill=OL, width=26)
        ld.arc((360, 120, 500, 300), 180, 360, fill=(225, 40, 50, 255), width=12)
        ell(ld, 430, 310, 18, 18, fill=OL)
        img = Image.alpha_composite(im, lay)
    return down(img)


@lru_cache(maxsize=2)
def hook(line_len=900):
    W, H = 260, line_len + 300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line((130, 0, 130, line_len), fill=(230, 230, 235, 255), width=6)
    d.line((130, line_len - 10, 130, line_len + 150), fill=OL, width=30)
    d.line((130, line_len - 10, 130, line_len + 150), fill=(170, 175, 190, 255), width=16)
    d.arc((40, line_len + 60, 220, line_len + 260), 0, 180, fill=OL, width=30)
    d.arc((40, line_len + 60, 220, line_len + 260), 0, 180, fill=(170, 175, 190, 255), width=16)
    d.polygon([(40, line_len + 160), (20, line_len + 110), (70, line_len + 150)], fill=(170, 175, 190, 255), outline=OL)
    return down(im)


@lru_cache(maxsize=2)
def door():
    W, H = 560, 1100
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H - 60), fill=(90, 60, 40, 255), outline=OL, width=14)
    d.rectangle((50, 50, W - 50, H - 110), fill=(150, 98, 60, 255), outline=OL, width=10)
    for y0 in (110, 560):
        d.rounded_rectangle((100, y0, W - 100, y0 + 380), 20, outline=(110, 72, 45, 255), width=10)
    ell(d, W - 110, 560, 26, 26, fill=(230, 196, 90, 255), outline=OL, width=8)
    d.rounded_rectangle((-20, H - 70, W + 20, H), 16, fill=(160, 40, 50, 255), outline=OL, width=10)
    return down(im)


@lru_cache(maxsize=4)
def month_row(label, amount):
    W, H = 760, 120
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, W - 6, H - 6), 30, fill=WHITE, outline=OL, width=8)
    _t(d, (50, H / 2), label, 50, OL, "lm")
    _t(d, (W - 50, H / 2), amount, 54, (225, 40, 50, 255), "rm")
    return down(im)
