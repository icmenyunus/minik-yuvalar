"""Video 3 props: hands, energy can, joint diagram, doctor, arrow. Drawn at 2x, downsampled."""
import math, sys
from functools import lru_cache
from PIL import Image, ImageDraw

from art import OL, WHITE, ell, down, font, SK  # noqa: E402

SKIN = SK
SKIN_D = (215, 160, 120, 255)


def _union(d, shapes, fill, lw):
    """shapes: list of ('rr', box, radius) | ('el', box). Draws merged silhouette with one outline."""
    for kind, box, *r in shapes:
        x0, y0, x1, y1 = box
        e = (x0 - lw, y0 - lw, x1 + lw, y1 + lw)
        if kind == "rr":
            d.rounded_rectangle(e, r[0] + lw, fill=OL)
        else:
            d.ellipse(e, fill=OL)
    for kind, box, *r in shapes:
        if kind == "rr":
            d.rounded_rectangle(box, r[0], fill=fill)
        else:
            d.ellipse(box, fill=fill)


@lru_cache(maxsize=8)
def hand(kind="open", flip=False):
    """[CHANGED] chunky cartoon palm, fingers up, single merged outline. kind: open | swollen"""
    W, H = 620, 820
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sw = 1.18 if kind == "swollen" else 1.0
    col = (240, 172, 150, 255) if kind == "swollen" else SKIN
    fingers = [(205, 230, 300), (290, 175, 355), (375, 195, 335), (455, 265, 270)]
    shapes = []
    for (x, top, ln) in fingers:
        fw = 84 * sw
        shapes.append(("rr", (x - fw / 2, top, x + fw / 2, top + ln + 120), int(fw / 2)))
    pad = 30 * (sw - 1) * 5
    shapes.append(("rr", (150 - pad, 400, 505 + pad, 720), 120))
    shapes.append(("rr", (60, 420, 230, 520), 50))   # thumb
    shapes.append(("rr", (240, 660, 420, 810), 30))   # wrist
    _union(d, shapes, col, 12)
    # [CHANGED] finger separation lines instead of knuckle arcs; no palm crease
    for (x1, t1, _), (x2, t2, _) in zip(fingers, fingers[1:]):
        mx = (x1 + x2) / 2
        d.line((mx, max(t1, t2) + 60, mx, 470), fill=OL, width=9)
    if kind == "swollen":
        for (x, top, ln) in fingers:
            ell(d, x, top + ln * 0.42, 40, 30, fill=(225, 100, 95, 255))
    img = down(im)
    return img.transpose(Image.FLIP_LEFT_RIGHT) if flip else img


@lru_cache(maxsize=4)
def energy_can(variant=0):
    W, H = 260, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = [(30, 30, 30, 255), (20, 60, 140, 255), (120, 20, 40, 255), (40, 40, 40, 255)][variant % 4]
    acc = [(140, 255, 60, 255), (80, 220, 255, 255), (255, 200, 40, 255), (255, 90, 200, 255)][variant % 4]
    d.rounded_rectangle((20, 40, 240, 500), 40, fill=body, outline=OL, width=12)
    d.rounded_rectangle((40, 14, 220, 64), 18, fill=(190, 195, 205, 255), outline=OL, width=10)
    d.polygon([(150, 120), (80, 290), (130, 290), (100, 430), (190, 230), (140, 230), (175, 120)], fill=acc,
              outline=OL)
    d.line([(150, 120), (80, 290), (130, 290), (100, 430), (190, 230), (140, 230), (175, 120), (150, 120)],
           fill=OL, width=8)
    d.line((60, 80, 60, 460), fill=(255, 255, 255, 70), width=14)
    return down(im)


def joint(bubble=0.0, popped=False):
    """finger joint cross-section. bubble 0..1 size; popped -> burst lines"""
    W, H = 1700, 900
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bone = (246, 236, 210, 255)
    # capsule + fluid
    d.ellipse((520, 170, 1180, 730), fill=(110, 190, 255, 170), outline=(40, 90, 170, 255), width=14)
    # bones  [FIX] merged silhouette, no crossing lines
    _union(d, [("rr", (40, 330, 700, 570), 120), ("el", (560, 280, 830, 620))], bone, 14)
    _union(d, [("rr", (1000, 330, 1660, 570), 120), ("el", (870, 280, 1140, 620))], bone, 14)
    # gap fluid between heads
    d.rectangle((844, 360, 856, 540), fill=(110, 190, 255, 255))
    if bubble > 0 and not popped:
        r = 30 + 95 * bubble
        ell(d, 850, 450, r, r, fill=(255, 255, 255, 230), outline=(40, 90, 170, 255), width=10)
        ell(d, 850 - r * 0.35, 450 - r * 0.35, r * 0.2, r * 0.2, fill=(255, 255, 255, 255))
    if popped:
        for k in range(12):
            a = 2 * math.pi * k / 12
            d.line((850 + 70 * math.cos(a), 450 + 70 * math.sin(a), 850 + 170 * math.cos(a),
                    450 + 170 * math.sin(a)), fill=(255, 214, 10, 255), width=18)
    f = font(56)
    d.text((280, 270), "KEMİK", font=f, fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=OL)
    d.text((1420, 270), "KEMİK", font=f, fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=OL)
    d.text((850, 790), "EKLEM SIVISI", font=f, fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=OL)
    return down(im)


@lru_cache(maxsize=4)
def doctor(face="neutral"):
    """original old-doctor character: bald top, gray side hair, round glasses, white coat"""
    W, H = 700, 1100
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 12
    coat = (245, 247, 250, 255)
    d.rounded_rectangle((110, 560, 590, 1100), 150, fill=coat, outline=OL, width=lw)
    d.polygon([(350, 600), (270, 560), (350, 800)], fill=(90, 140, 200, 255))
    d.polygon([(350, 600), (430, 560), (350, 800)], fill=(90, 140, 200, 255))
    d.line((350, 600, 350, 1100), fill=OL, width=8)
    d.line((200, 600, 280, 880), fill=OL, width=8)
    d.line((500, 600, 420, 880), fill=OL, width=8)
    # stethoscope
    d.arc((220, 560, 480, 860), 20, 160, fill=(60, 60, 70, 255), width=14)
    ell(d, 470, 760, 30, 30, fill=(180, 185, 195, 255), outline=OL, width=8)
    # head
    ell(d, 155, 370, 40, 50, fill=SKIN, outline=OL, width=lw)
    ell(d, 545, 370, 40, 50, fill=SKIN, outline=OL, width=lw)
    ell(d, 350, 350, 200, 230, fill=SKIN, outline=OL, width=lw)
    # gray side hair
    for sx in (-1, 1):
        ell(d, 350 + sx * 170, 300, 55, 90, fill=(215, 215, 220, 255), outline=OL, width=10)
    d.arc((260, 150, 440, 230), 200, 340, fill=(220, 175, 140, 255), width=8)  # head shine
    # glasses + eyes
    for cx in (275, 425):
        ell(d, cx, 360, 60, 60, fill=(255, 255, 255, 255), outline=OL, width=10)
        ell(d, cx, 362, 12, 12, fill=OL)
    d.line((335, 360, 365, 360), fill=OL, width=10)
    # brows + mustache
    d.line((225, 280, 320, 290), fill=(200, 200, 205, 255), width=18)
    d.line((380, 290, 475, 280), fill=(200, 200, 205, 255), width=18)
    d.chord((270, 430, 430, 510), 180, 360, fill=(220, 220, 225, 255), outline=OL, width=8)
    if face == "smug":
        d.arc((300, 470, 400, 530), 20, 160, fill=OL, width=10)
    else:
        d.line((315, 500, 385, 500), fill=OL, width=10)
    ell(d, 350, 420, 22, 18, fill=(225, 165, 130, 255), outline=OL, width=6)
    return down(im)


def arrow_up(length=300, color=(225, 40, 50, 255)):
    W, H = 220, length * 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((80, 140, 140, H - 10), fill=color, outline=OL, width=10)
    d.polygon([(110, 10), (210, 170), (10, 170)], fill=color, outline=OL)
    d.line([(110, 10), (210, 170), (10, 170), (110, 10)], fill=OL, width=10)
    return down(im)


@lru_cache(maxsize=2)
def year_badge(n):
    W, H = 520, 260
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(30, 30, 40, 255), outline=(255, 214, 10, 255), width=12)
    d.text((W / 2, H / 2), f"{n} YIL", font=font(150), fill=(255, 214, 10, 255), anchor="mm")
    return down(im)
