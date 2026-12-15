"""Props for V9–V17. All original drawings, 2x then downsampled."""
import math, sys
from functools import lru_cache
from PIL import Image, ImageDraw

from art import OL, WHITE, ell, down, font  # noqa: E402
from props3 import _union  # noqa: E402

RED_C = (225, 50, 60, 255)
YEL_C = (255, 214, 10, 255)
GRN_C = (40, 170, 90, 255)
BLU_C = (60, 120, 220, 255)


def _img(W, H):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


@lru_cache(maxsize=8)
def car(color=(220, 60, 60), frost=False, smoke=False):
    im, d = _img(1400, 700)
    c = color + (255,)
    _union(d, [("rr", (60, 300, 1340, 560), 90), ("rr", (300, 120, 1060, 380), 120)], c, 14)
    for (x0, x1) in ((370, 660), (700, 990)):
        d.rounded_rectangle((x0, 170, x1, 330), 40, fill=(200, 230, 255, 255) if not frost else (235, 245, 255, 255),
                            outline=OL, width=10)
        if frost:
            for k in range(5):
                xx = x0 + 30 + k * 55
                d.line((xx, 190, xx + 30, 310), fill=(180, 210, 240, 255), width=6)
    d.rounded_rectangle((1240, 360, 1330, 420), 20, fill=(255, 240, 160, 255), outline=OL, width=8)
    d.rounded_rectangle((70, 360, 150, 420), 20, fill=(255, 120, 120, 255), outline=OL, width=8)
    for wx in (330, 1070):
        ell(d, wx, 560, 120, 120, fill=(40, 40, 50, 255), outline=OL, width=14)
        ell(d, wx, 560, 55, 55, fill=(180, 180, 195, 255), outline=OL, width=8)
    if smoke:
        for k, (sx, sy, r) in enumerate(((40, 480, 40), (-10, 430, 55), (-50, 360, 70))):
            pass
    return down(im)


def exhaust(cv, t, x, y, scale=1.0):
    d = ImageDraw.Draw(cv)
    for k in range(4):
        ph = (t * 0.8 + k * 0.25) % 1
        r = (20 + 40 * ph) * scale
        a = int(180 * (1 - ph))
        d.ellipse((x - 80 * ph * scale - r, y - 60 * ph * scale - r, x - 80 * ph * scale + r, y - 60 * ph * scale + r),
                  fill=(220, 220, 230, a))


@lru_cache(maxsize=2)
def plane():
    im, d = _img(1500, 700)
    body = (245, 245, 250, 255)
    _union(d, [("rr", (100, 260, 1400, 440), 90)], body, 14)
    d.polygon([(560, 330), (900, 330), (700, 640), (600, 640)], fill=body, outline=OL)
    d.line([(560, 330), (900, 330), (700, 640), (600, 640), (560, 330)], fill=OL, width=12)
    d.polygon([(130, 300), (300, 300), (190, 80), (110, 80)], fill=RED_C, outline=OL)
    d.line([(130, 300), (300, 300), (190, 80), (110, 80), (130, 300)], fill=OL, width=12)
    for x in range(500, 1200, 90):
        ell(d, x, 320, 22, 22, fill=(150, 200, 255, 255), outline=OL, width=6)
    d.pieslice((1250, 270, 1420, 430), 270, 90, fill=(150, 200, 255, 255), outline=OL, width=10)
    return down(im)


@lru_cache(maxsize=4)
def cat(pose="sit"):
    """original orange tabby cat"""
    im, d = _img(700, 700)
    fur = (245, 160, 70, 255)
    if pose == "fall":
        _union(d, [("el", (170, 260, 530, 520)), ("el", (230, 120, 470, 330))], fur, 12)
        for (x0, y0, x1, y1) in ((150, 470, 250, 620), (450, 470, 550, 620), (200, 230, 280, 120), (420, 230, 500, 120)):
            d.line((x0, y0, x1, y1), fill=OL, width=44); d.line((x0, y0, x1, y1), fill=fur, width=26)
    else:
        _union(d, [("el", (180, 330, 520, 640)), ("el", (220, 120, 480, 360))], fur, 12)
        d.line((520, 560, 640, 420), fill=OL, width=44); d.line((520, 560, 640, 420), fill=fur, width=26)
    cy = 230 if pose != "fall" else 220
    d.polygon([(240, cy - 70), (270, cy - 170), (330, cy - 90)], fill=fur, outline=OL)
    d.polygon([(460, cy - 70), (430, cy - 170), (370, cy - 90)], fill=fur, outline=OL)
    for sx in (-1, 1):
        ell(d, 350 + sx * 60, cy, 30, 34, fill=WHITE, outline=OL, width=8)
        ell(d, 350 + sx * 60, cy + 4, 12, 16, fill=OL)
    d.polygon([(335, cy + 50), (365, cy + 50), (350, cy + 68)], fill=(240, 120, 140, 255))
    for sx in (-1, 1):
        for k in (-1, 0, 1):
            d.line((350 + sx * 40, cy + 62 + k * 8, 350 + sx * 130, cy + 50 + k * 22), fill=OL, width=4)
    for k in range(3):
        d.arc((300 + k * 30, cy - 120, 340 + k * 30, cy - 60), 200, 340, fill=(200, 110, 40, 255), width=10)
    return down(im)


@lru_cache(maxsize=2)
def balcony_net():
    im, d = _img(900, 700)
    d.rectangle((0, 560, 900, 620), fill=(170, 170, 185, 255), outline=OL, width=10)
    for x in range(30, 900, 90):
        d.line((x, 300, x, 560), fill=(170, 170, 185, 255), width=16)
    d.line((0, 300, 900, 300), fill=(170, 170, 185, 255), width=20)
    for x in range(0, 900, 50):
        d.line((x, 0, x, 300), fill=(230, 230, 240, 200), width=4)
    for y in range(0, 300, 50):
        d.line((0, y, 900, y), fill=(230, 230, 240, 200), width=4)
    return down(im)


@lru_cache(maxsize=2)
def cart(full=False):
    im, d = _img(900, 800)
    d.line((60, 100, 170, 100, 260, 520, 760, 520), fill=OL, width=22, joint="curve")
    d.polygon([(190, 180), (820, 180), (750, 450), (250, 450)], fill=(200, 210, 230, 255), outline=OL)
    d.line([(190, 180), (820, 180), (750, 450), (250, 450), (190, 180)], fill=OL, width=14)
    for x in range(290, 780, 90):
        d.line((x, 190, x - 20, 440), fill=(140, 150, 170, 255), width=8)
    for wx in (330, 700):
        ell(d, wx, 640, 60, 60, fill=(50, 50, 60, 255), outline=OL, width=10)
    if full:
        for (x0, y0, x1, y1, c) in ((260, 40, 420, 190, (240, 90, 90)), (430, 0, 580, 190, (90, 160, 240)),
                                    (590, 60, 760, 190, (250, 200, 60)), (330, 100, 480, 190, (120, 200, 120))):
            d.rounded_rectangle((x0, y0, x1, y1), 16, fill=c + (255,), outline=OL, width=10)
    return down(im)


@lru_cache(maxsize=8)
def price_tag(old, new):
    im, d = _img(720, 400)
    d.polygon([(80, 40), (680, 40), (680, 360), (80, 360), (10, 200)], fill=YEL_C, outline=OL)
    d.line([(80, 40), (680, 40), (680, 360), (80, 360), (10, 200), (80, 40)], fill=OL, width=14)
    ell(d, 90, 200, 24, 24, fill=WHITE, outline=OL, width=8)
    if old:
        d.text((400, 130), old, font=font(90), fill=(110, 110, 120, 255), anchor="mm")
        d.line((260, 130, 540, 130), fill=RED_C, width=14)
    d.text((400, 260), new, font=font(130), fill=OL, anchor="mm")
    return down(im)


@lru_cache(maxsize=32)
def gauge(val):
    """credit score dial 0..1"""
    im, d = _img(900, 560)
    cols = [(225, 50, 60), (240, 150, 20), (250, 210, 40), (120, 200, 80), (40, 170, 90)]
    for i, c in enumerate(cols):
        d.arc((60, 60, 840, 840), 180 + i * 36, 180 + (i + 1) * 36, fill=c + (255,), width=90)
    d.arc((60, 60, 840, 840), 180, 360, fill=OL, width=6)
    a = math.radians(180 + 180 * val)
    d.line((450, 450, 450 + 300 * math.cos(a), 450 + 300 * math.sin(a)), fill=OL, width=24)
    ell(d, 450, 450, 40, 40, fill=OL)
    d.text((450, 530), str(int(300 + 1600 * val)), font=font(90), fill=WHITE, anchor="mm", stroke_width=8,
           stroke_fill=OL)
    return down(im)


@lru_cache(maxsize=16)
def money(melt=0.0):
    """stack of banknotes melting (0..1)"""
    im, d = _img(800, 700)
    h = int(360 * (1 - 0.75 * melt))
    for k in range(6):
        y = 560 - k * (h / 6)
        d.rounded_rectangle((140, y - 70, 660, y), 18, fill=(110, 190, 110, 255), outline=OL, width=10)
        ell(d, 400, y - 35, 26, 22, fill=(80, 150, 80, 255))
    if melt > 0:
        d.ellipse((60, 560, 740, 660), fill=(110, 190, 110, int(200 * melt)), outline=OL, width=8)
        for k in range(4):
            x = 200 + k * 120
            d.ellipse((x - 18, 600, x + 18, 600 + 60 * melt), fill=(110, 190, 110, 255), outline=OL, width=6)
    return down(im)


@lru_cache(maxsize=2)
def house():
    im, d = _img(900, 900)
    d.polygon([(450, 60), (860, 400), (40, 400)], fill=RED_C, outline=OL)
    d.line([(450, 60), (860, 400), (40, 400), (450, 60)], fill=OL, width=16)
    d.rectangle((120, 400, 780, 860), fill=(250, 230, 200, 255), outline=OL, width=16)
    d.rectangle((380, 600, 520, 860), fill=(150, 98, 60, 255), outline=OL, width=12)
    for x0 in (170, 590):
        d.rectangle((x0, 480, x0 + 140, 600), fill=(170, 220, 255, 255), outline=OL, width=10)
        d.line((x0 + 70, 480, x0 + 70, 600), fill=OL, width=8)
    return down(im)


@lru_cache(maxsize=2)
def contract():
    im, d = _img(700, 900)
    d.rounded_rectangle((40, 40, 660, 860), 30, fill=WHITE, outline=OL, width=14)
    d.text((350, 130), "KİRA", font=font(80), fill=OL, anchor="mm")
    d.text((350, 220), "SÖZLEŞMESİ", font=font(60), fill=OL, anchor="mm")
    for y in range(320, 720, 60):
        d.line((110, y, 590, y), fill=(190, 190, 200, 255), width=12)
    d.line((380, 790, 600, 760), fill=BLU_C, width=10)
    return down(im)


@lru_cache(maxsize=2)
def headset():
    im, d = _img(700, 640)
    col = (60, 64, 80, 255)
    d.arc((90, 40, 610, 560), 180, 360, fill=OL, width=70)
    d.arc((90, 40, 610, 560), 180, 360, fill=col, width=46)
    for x in (60, 480):
        d.rounded_rectangle((x, 280, x + 160, 560), 60, fill=col, outline=OL, width=14)
    d.line((140, 520, 260, 600, 330, 590), fill=OL, width=20, joint="curve")
    ell(d, 340, 590, 30, 30, fill=col, outline=OL, width=8)
    return down(im)


def static_lines(cv, t, cx, cy, r=180):
    d = ImageDraw.Draw(cv)
    import random as _r
    rr = _r.Random(int(t * 20))
    for _ in range(10):
        a = rr.uniform(0, 2 * math.pi)
        x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
        pts = [(x0, y0)]
        for k in range(3):
            pts.append((pts[-1][0] + rr.uniform(-40, 40) + 30 * math.cos(a), pts[-1][1] + rr.uniform(-40, 40) + 30 * math.sin(a)))
        d.line(pts, fill=YEL_C, width=8)


@lru_cache(maxsize=2)
def wifi():
    im, d = _img(500, 420)
    for k, r in enumerate((360, 250, 140)):
        d.arc((250 - r, 380 - r, 250 + r, 380 + r), 225, 315, fill=OL, width=64)
        d.arc((250 - r, 380 - r, 250 + r, 380 + r), 225, 315, fill=BLU_C, width=40)
    ell(d, 250, 360, 40, 40, fill=BLU_C, outline=OL, width=10)
    return down(im)


@lru_cache(maxsize=2)
def brake(hot=False):
    im, d = _img(600, 600)
    c = (255, 120, 40, 255) if hot else (170, 170, 185, 255)
    ell(d, 300, 300, 260, 260, fill=c, outline=OL, width=14)
    ell(d, 300, 300, 90, 90, fill=(110, 110, 120, 255), outline=OL, width=10)
    for k in range(6):
        a = k * math.pi / 3
        ell(d, 300 + 150 * math.cos(a), 300 + 150 * math.sin(a), 20, 20, fill=OL)
    d.rounded_rectangle((420, 120, 560, 480), 40, fill=RED_C, outline=OL, width=12)
    return down(im)


@lru_cache(maxsize=2)
def fuel_icon(cut=False):
    im, d = _img(420, 520)
    d.rounded_rectangle((60, 60, 300, 480), 30, fill=GRN_C if cut else RED_C, outline=OL, width=14)
    d.rounded_rectangle((100, 110, 260, 230), 16, fill=WHITE, outline=OL, width=8)
    d.line((300, 160, 370, 200, 370, 400, 330, 420), fill=OL, width=18, joint="curve")
    if cut:
        d.line((40, 500, 380, 40), fill=OL, width=40); d.line((40, 500, 380, 40), fill=RED_C, width=24)
    return down(im)


@lru_cache(maxsize=2)
def calendar_page(text):
    im, d = _img(560, 600)
    d.rounded_rectangle((20, 40, 540, 580), 40, fill=WHITE, outline=OL, width=14)
    d.rounded_rectangle((20, 40, 540, 200), 40, fill=RED_C, outline=OL, width=14)
    d.rectangle((34, 150, 526, 200), fill=RED_C)
    d.text((280, 125), "ÖDEME", font=font(64), fill=WHITE, anchor="mm")
    d.text((280, 390), text, font=font(180), fill=OL, anchor="mm")
    return down(im)
