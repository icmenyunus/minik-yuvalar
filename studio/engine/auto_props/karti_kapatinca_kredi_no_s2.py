"""Canlı sahne: makas kartı ikiye keser, taksit fişleri yerinde durur ve cüzdandan tek tek ödenir."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
BLUE, RED = (70, 130, 230, 255), (232, 62, 62, 255)
CREAM, GREY = (250, 246, 240, 255), (165, 165, 175, 255)
GREEN, GREEN_D = (95, 200, 130, 255), (45, 140, 85, 255)
BROWN, BROWN_D = (170, 105, 60, 255), (130, 78, 45, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _card():
    c = Image.new("RGBA", (660, 410), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((8, 8, 652, 402), 48, fill=BLUE, outline=OL, width=16)
    d.rectangle((16, 62, 644, 136), fill=OL)
    d.rounded_rectangle((70, 180, 196, 274), 18, fill=(255, 206, 70, 255), outline=OL, width=10)
    d.line((70, 227, 196, 227), fill=OL, width=6)
    for g in range(4):
        for k in range(4):
            ell(d, 82 + g * 144 + k * 28, 338, 11, 11, fill=WHITE)
    return c


def _half(card, left, k):
    """Kesilen kartın bir yarısı (zikzak kenarlı); k ayrılma miktarı."""
    edge = [(330 + (18 if i % 2 else -18), i * 41) for i in range(11)]
    side = [(0, 410), (0, 0)] if left else [(660, 410), (660, 0)]
    mask = Image.new("L", card.size, 0)
    ImageDraw.Draw(mask).polygon(edge + side, fill=255)
    h = Image.new("RGBA", card.size, (0, 0, 0, 0))
    h.paste(card, (0, 0), mask)
    if k > 0:
        line = Image.new("RGBA", card.size, (0, 0, 0, 0))
        ImageDraw.Draw(line).line(edge, fill=OL, width=22, joint="curve")
        line.putalpha(Image.composite(line.getchannel("A"), Image.new("L", card.size, 0), h.getchannel("A")))
        h.alpha_composite(line)
        grey = Image.new("RGBA", card.size, GREY)
        grey.putalpha(h.getchannel("A"))
        h = Image.blend(h, grey, 0.55 * k)
    return h.crop((0, 0, 350, 410) if left else (310, 0, 660, 410))


def _scissors(d, x, y, gap):
    """Uçları yukarı bakan makas; (x, y) vida noktası."""
    for s in (-1, 1):
        tip = (x + s * gap, y - 230)
        d.polygon([tip, (x - s * 36, y - 10), (x + s * 12, y + 24)], fill=(215, 220, 232, 255), outline=OL, width=12)
        hx, hy = x - s * (60 + gap * 0.6), y + 170
        d.line((x, y, hx, hy - 50), fill=OL, width=54)
        d.line((x, y, hx, hy - 50), fill=RED, width=28)
        ell(d, hx, hy, 70, 82, outline=OL, width=54)
        ell(d, hx, hy, 58, 70, outline=RED, width=30)
    ell(d, x, y, 24, 24, fill=CREAM, outline=OL, width=10)


def _note(d, x, y, s=1.0):
    d.rounded_rectangle((x - 105 * s, y - 60 * s, x + 105 * s, y + 60 * s), 18, fill=GREEN, outline=OL, width=12)
    ell(d, x, y, 32 * s, 32 * s, fill=GREEN_D, outline=OL, width=8)


def karti_kapatinca_kredi_no_s2(t=1.0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)

    cut = _e((t - 0.06) / 0.22)       # makas yukarı keser
    apart = _e((t - 0.27) / 0.14)     # yarılar ayrılır
    starts = [0.47 + 0.12 * i for i in range(4)]
    paid = [_e((t - s) / 0.13) for s in starts]

    # kart
    card = _card()
    cx, cy = 520, 460
    if apart <= 0:
        im.alpha_composite(card, (cx - 330, cy - 205))
        d = ImageDraw.Draw(im)
        if cut > 0:                   # kesik çizgisi alttan yukarı ilerler
            top = cy + 197 - 394 * cut
            d.line((cx, cy + 197, cx, top), fill=OL, width=20)
    else:
        for left in (True, False):
            s = -1 if left else 1
            h = _half(card, left, apart).rotate(-s * 11 * apart, Image.BICUBIC, expand=True)
            hx = cx + s * (155 + 85 * apart)
            hy = cy + 30 * apart
            im.alpha_composite(h, (int(hx - h.width / 2), int(hy - h.height / 2)))
        d = ImageDraw.Draw(im)

    # cüzdan: makas çekilince belirir, her ödemede içindeki para azalır
    show = _e((t - 0.36) / 0.10)
    if show > 0:
        wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wl)
        for i in range(4 - sum(1 for s in starts if t > s)):
            _note(wd, 455 + i * 30, 835 - i * 26)
        wd.rounded_rectangle((290, 840, 750, 1110), 50, fill=BROWN, outline=OL, width=16)
        wd.line((310, 900, 730, 900), fill=BROWN_D, width=14)
        wd.rounded_rectangle((600, 930, 765, 1030), 36, fill=BROWN_D, outline=OL, width=14)
        ell(wd, 650, 980, 22, 22, fill=(255, 206, 70, 255), outline=OL, width=8)
        wl.putalpha(wl.getchannel("A").point(lambda v: int(v * show)))
        im.alpha_composite(wl)
        d = ImageDraw.Draw(im)

    # taksit fişleri (takvim yaprakları): kart kesilse de yerinde
    hop = math.sin(math.pi * min(1.0, max(0.0, (t - 0.36) / 0.12)))
    spots = [(1175, 285), (1560, 285), (1175, 740), (1560, 740)]
    for i, (x, y0) in enumerate(spots):
        y = y0 - 30 * hop
        done = paid[i] >= 1
        d.rounded_rectangle((x - 165, y, x + 165, y + 370), 44, fill=CREAM, outline=OL, width=16)
        d.rounded_rectangle((x - 165, y, x + 165, y + 110), 44, fill=GREEN_D if done else RED, outline=OL, width=16)
        for rx in (-82, 82):
            d.rounded_rectangle((x + rx - 18, y - 35, x + rx + 18, y + 45), 18, fill=GREY, outline=OL, width=10)
        if done:
            pts = [(x - 90, y + 240), (x - 25, y + 305), (x + 100, y + 175)]
            d.line(pts, fill=OL, width=70, joint="curve")
            d.line(pts, fill=GREEN, width=40, joint="curve")
        else:
            d.text((x, y + 240), "₺", font=font(190), fill=OL, anchor="mm")

    # cüzdandan fişe uçan para
    for i, (x, y0) in enumerate(spots):
        p = paid[i]
        if 0 < p < 1:
            px = 500 + (x - 500) * p
            py = 830 + (y0 + 230 - 830) * p - 150 * math.sin(math.pi * p)
            _note(d, px, py, 1.25 - 0.25 * p)

    # makas: alttan girer, kartı keser, çekilir
    out = _e((t - 0.28) / 0.12)
    if out < 1:
        sc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gap = 20 + 75 * abs(math.cos(cut * math.pi * 3))
        _scissors(ImageDraw.Draw(sc), cx - 420 * out, 900 - 440 * cut + 200 * out, gap)
        sc.putalpha(sc.getchannel("A").point(lambda v: int(v * (1 - out))))
        clip = Image.new("L", (W, H), 0)
        ImageDraw.Draw(clip).rounded_rectangle((24, 24, W - 24, H - 24), 46, fill=255)
        sc.putalpha(Image.composite(sc.getchannel("A"), Image.new("L", (W, H), 0), clip))
        im.alpha_composite(sc)
        d = ImageDraw.Draw(im)

    lab = "KARTI KESTİN" if t < 0.45 else "TAKSİT DEVAM"
    f = font(88)
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 55, W / 2 + tw / 2 + 50, 205), 60,
                        fill=CREAM if t < 0.45 else RED, outline=OL, width=12)
    d.text((W / 2, 130), lab, font=f, fill=OL if t < 0.45 else WHITE, anchor="mm")
    return down(im)
