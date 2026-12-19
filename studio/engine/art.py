import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
"""Avel character + props, drawn at 2x and downsampled for clean edges."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OL = (28, 26, 38, 255)
SKIN = (247, 205, 165, 255)
SKIN_D = (230, 160, 120, 255)
HAIR = (78, 50, 34, 255)
WET_HAIR = (52, 48, 78, 255)
HOODIE = (255, 196, 54, 255)
HOODIE_D = (222, 160, 30, 255)
COAT = (46, 78, 132, 255)
COAT_D = (32, 56, 100, 255)
WHITE = (255, 255, 255, 255)
MOUTH = (120, 30, 45, 255)
RED_NOSE = (232, 84, 74, 255)
VIRUS = (124, 210, 76, 255)
VIRUS_D = (70, 150, 40, 255)

FONT_BLACK = _os.path.join(_HERE, "fonts", "InterDisplay-Black.otf")
FONT_BOLD = FONT_BLACK


def font(size):
    return _font(int(size))


@lru_cache(maxsize=64)
def _font(size):
    return ImageFont.truetype(FONT_BLACK, size)


def down(img):
    return img.resize((img.width // 2, img.height // 2), Image.LANCZOS)


def ell(d, cx, cy, rx, ry, **kw):
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), **kw)


# ---------------------------------------------------------------- Avel
@lru_cache(maxsize=32)
def avel(face="neutral", hair="wet", body="hoodie", sick=True, extra=""):
    """Returns RGBA sprite (500x660 at 1x). Anchor = bottom center."""
    W, H = 1000, 1320
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 12

    # body
    if body == "coat":
        d.rounded_rectangle((200, 790, 800, 1320), 170, fill=COAT, outline=OL, width=lw)
        for y in (900, 1010, 1120, 1230):
            d.arc((215, y - 60, 785, y + 60), 20, 160, fill=COAT_D, width=10)
        d.line((500, 830, 500, 1320), fill=COAT_D, width=10)
        # big collar
        d.rounded_rectangle((300, 740, 700, 860), 60, fill=COAT_D, outline=OL, width=lw)
    else:
        d.rounded_rectangle((250, 800, 750, 1320), 160, fill=HOODIE, outline=OL, width=lw)
        d.rounded_rectangle((360, 1080, 640, 1220), 40, fill=HOODIE_D, outline=OL, width=8)
        d.line((450, 820, 440, 960), fill=OL, width=8)
        d.line((550, 820, 560, 960), fill=OL, width=8)
        ell(d, 440, 968, 12, 12, fill=WHITE, outline=OL, width=5)
        ell(d, 560, 968, 12, 12, fill=WHITE, outline=OL, width=5)

    if extra == "shiver":  # arms hugging body
        d.rounded_rectangle((230, 960, 770, 1050), 45, fill=COAT if body == "coat" else HOODIE,
                            outline=OL, width=lw)
        ell(d, 250, 1005, 48, 48, fill=SKIN, outline=OL, width=lw)
        ell(d, 750, 1005, 48, 48, fill=SKIN, outline=OL, width=lw)

    # ears + head
    ell(d, 245, 540, 50, 62, fill=SKIN, outline=OL, width=lw)
    ell(d, 755, 540, 50, 62, fill=SKIN, outline=OL, width=lw)
    ell(d, 500, 520, 265, 280, fill=SKIN, outline=OL, width=lw)

    # hair
    hc = WET_HAIR if hair == "wet" else HAIR
    pts = []
    n = 15
    for i in range(n + 1):
        a = math.radians(195 + 150 * i / n)
        r = 300 if i % 2 == 0 else 250
        pts.append((500 + r * math.cos(a), 520 + r * 1.05 * math.sin(a)))
    pts += [(760, 430), (640, 360), (500, 340), (360, 360), (240, 430)]
    d.polygon(pts, fill=hc, outline=OL)
    d.line(pts[:n + 1], fill=OL, width=lw, joint="curve")
    if hair == "wet":  # strands stuck to forehead
        for x0, ln in ((330, 150), (410, 190), (500, 140), (590, 180), (670, 130)):
            d.polygon([(x0 - 34, 330), (x0 + 34, 330), (x0 + 6, 330 + ln), (x0 - 4, 330 + ln)],
                      fill=hc, outline=OL)
        # shine
        d.arc((300, 250, 700, 420), 200, 250, fill=(140, 140, 200, 255), width=10)

    # eyes
    if face == "sneeze":
        for cx, s in ((410, 1), (590, -1)):
            d.line((cx - 50 * s, 500, cx + 30 * s, 535, cx - 50 * s, 570), fill=OL, width=16, joint="curve")
    else:
        for cx, (px, py) in ((410, (-18, 22)), (590, (22, -12))):
            ell(d, cx, 540, 70, 80, fill=WHITE, outline=OL, width=lw)
            if face == "sad":
                px, py = 0, 30
            if face == "smug":
                px, py = 20, 10
            if face == "frozen":
                px, py = 0, 0
            ell(d, cx + px, 540 + py, 24, 24, fill=OL)
            ell(d, cx + px + 8, 540 + py - 9, 7, 7, fill=WHITE)
        if face == "sad":
            d.line((345, 480, 455, 450), fill=OL, width=14)
            d.line((655, 480, 545, 450), fill=OL, width=14)
        elif face == "smug":
            d.line((345, 470, 460, 455), fill=OL, width=14)
            d.line((540, 450, 655, 440), fill=OL, width=14)
            d.rectangle((335, 440, 485, 505), fill=SKIN)  # half-lid
            d.line((335, 505, 485, 505), fill=OL, width=12)
            d.rectangle((515, 440, 665, 505), fill=SKIN)
            d.line((515, 505, 665, 505), fill=OL, width=12)

    # cheeks
    blush = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    ell(bd, 330, 660, 55, 32, fill=(255, 120, 120, 110))
    ell(bd, 670, 660, 55, 32, fill=(255, 120, 120, 110))
    im.alpha_composite(blush)

    # nose
    if sick:
        ell(d, 500, 640, 44, 38, fill=RED_NOSE, outline=OL, width=10)
        ell(d, 488, 628, 10, 8, fill=(255, 190, 180, 255))
    else:
        ell(d, 500, 640, 30, 26, fill=SKIN_D, outline=OL, width=10)

    # mouth
    if face == "sneeze":
        ell(d, 500, 735, 70, 55, fill=MOUTH, outline=OL, width=lw)
    elif face == "sad":
        d.arc((430, 715, 570, 800), 200, 340, fill=OL, width=14)
    elif face == "frozen":
        d.line((445, 735, 470, 720, 500, 740, 530, 720, 555, 735), fill=OL, width=12)
    elif face == "smug":
        d.chord((430, 680, 580, 770), 0, 180, fill=MOUTH, outline=OL, width=lw)
        d.rectangle((478, 692, 524, 718), fill=WHITE, outline=OL, width=5)
        d.line((501, 692, 501, 718), fill=OL, width=4)
    else:
        d.chord((430, 680, 570, 775), 0, 180, fill=MOUTH, outline=OL, width=lw)
        d.rectangle((476, 690, 524, 720), fill=WHITE, outline=OL, width=5)
        d.line((500, 690, 500, 720), fill=OL, width=4)

    if extra == "cover":  # hand over mouth
        d.polygon([(700, 1080), (780, 1000), (600, 760), (540, 810)], fill=SKIN, outline=OL)
        d.line([(700, 1080), (780, 1000), (600, 760), (540, 810), (700, 1080)], fill=OL, width=lw)
        ell(d, 520, 740, 95, 75, fill=SKIN, outline=OL, width=lw)
        for i in range(3):
            d.arc((440 + i * 50, 690, 520 + i * 50, 790), 180, 270, fill=OL, width=8)

    if extra == "frozen":
        ice = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        idr = ImageDraw.Draw(ice)
        idr.rounded_rectangle((170, 180, 830, 860), 50, fill=(170, 230, 255, 140),
                              outline=(220, 250, 255, 255), width=14)
        idr.line((240, 260, 330, 230), fill=(255, 255, 255, 220), width=16)
        idr.line((240, 320, 280, 300), fill=(255, 255, 255, 220), width=16)
        idr.line((700, 760, 770, 700), fill=(255, 255, 255, 200), width=12)
        for x in range(230, 800, 90):
            idr.polygon([(x, 860), (x + 50, 860), (x + 25, 940 + (x % 3) * 25)], fill=(200, 240, 255, 230))
        im.alpha_composite(ice)

    return down(im)


# ---------------------------------------------------------------- props
@lru_cache(maxsize=16)
def virus(size=220, mood="evil", hue=0):
    S = 2 * size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    r = S * 0.30
    col = [(124, 210, 76, 255), (255, 120, 170, 255), (160, 120, 255, 255)][hue % 3]
    dark = tuple(int(v * 0.65) for v in col[:3]) + (255,)
    for i in range(10):
        a = 2 * math.pi * i / 10
        x1, y1 = c + r * math.cos(a), c + r * math.sin(a)
        x2, y2 = c + (r + S * 0.13) * math.cos(a), c + (r + S * 0.13) * math.sin(a)
        d.line((x1, y1, x2, y2), fill=OL, width=int(S * 0.05))
        d.line((x1, y1, x2, y2), fill=dark, width=int(S * 0.025))
        ell(d, x2, y2, S * 0.05, S * 0.05, fill=col, outline=OL, width=int(S * 0.018))
    ell(d, c, c, r, r, fill=col, outline=OL, width=int(S * 0.03))
    for (ox, oy, rr) in ((-0.12, -0.12, 0.05), (0.14, 0.1, 0.035), (-0.05, 0.16, 0.03)):
        ell(d, c + ox * S, c + oy * S, rr * S, rr * S, fill=dark)
    # face
    e = S * 0.07
    ell(d, c - e, c - S * 0.02, S * 0.04, S * 0.05, fill=WHITE, outline=OL, width=6)
    ell(d, c + e, c - S * 0.02, S * 0.04, S * 0.05, fill=WHITE, outline=OL, width=6)
    ell(d, c - e + 4, c - S * 0.01, S * 0.018, S * 0.018, fill=OL)
    ell(d, c + e - 4, c - S * 0.01, S * 0.018, S * 0.018, fill=OL)
    d.line((c - e - S * 0.05, c - S * 0.1, c - e + S * 0.04, c - S * 0.07), fill=OL, width=10)
    d.line((c + e + S * 0.05, c - S * 0.1, c + e - S * 0.04, c - S * 0.07), fill=OL, width=10)
    d.chord((c - S * 0.09, c + S * 0.02, c + S * 0.09, c + S * 0.14), 0, 180, fill=MOUTH, outline=OL, width=8)
    d.polygon([(c - S * 0.05, c + S * 0.08), (c - S * 0.03, c + S * 0.11), (c - S * 0.01, c + S * 0.08)], fill=WHITE)
    d.polygon([(c + S * 0.01, c + S * 0.08), (c + S * 0.03, c + S * 0.11), (c + S * 0.05, c + S * 0.08)], fill=WHITE)
    return down(im)


@lru_cache(maxsize=8)
def snowflake(size=200, color=(235, 248, 255, 255)):
    S = 2 * size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    for k in range(6):
        a = math.pi * k / 3
        x, y = c + 0.45 * S * math.cos(a), c + 0.45 * S * math.sin(a)
        d.line((c, c, x, y), fill=color, width=int(S * 0.06))
        for t in (0.25, 0.36):
            bx, by = c + t * S * math.cos(a), c + t * S * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.pi / 4
                d.line((bx, by, bx + 0.1 * S * math.cos(b), by + 0.1 * S * math.sin(b)), fill=color,
                       width=int(S * 0.045))
    ell(d, c, c, S * 0.06, S * 0.06, fill=color)
    return down(im)


@lru_cache(maxsize=4)
def thought_bubble(kind):
    W, H = 720, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (cx, cy, r) in ((360, 250, 220), (200, 280, 140), (520, 280, 140), (280, 150, 140), (450, 150, 140),
                        (360, 380, 140)):
        ell(d, cx, cy, r, r, fill=WHITE, outline=OL, width=12)
    for (cx, cy, r) in ((360, 250, 216), (200, 280, 136), (520, 280, 136), (280, 150, 136), (450, 150, 136),
                        (360, 380, 136)):
        ell(d, cx, cy, r, r, fill=WHITE)
    ell(d, 160, 520, 40, 40, fill=WHITE, outline=OL, width=10)
    ell(d, 100, 590, 22, 22, fill=WHITE, outline=OL, width=8)
    if kind == "rip":  # tombstone
        d.rounded_rectangle((250, 130, 470, 420), 100, fill=(160, 165, 180, 255), outline=OL, width=12)
        d.rectangle((250, 260, 470, 420), fill=(160, 165, 180, 255))
        d.line((250, 260, 250, 420), fill=OL, width=12)
        d.line((470, 260, 470, 420), fill=OL, width=12)
        d.line((210, 420, 510, 420), fill=OL, width=14)
        f = font(76)
        d.text((360, 260), "RIP", font=f, fill=OL, anchor="mm")
        d.text((360, 345), "AVEL", font=font(44), fill=OL, anchor="mm")
    else:  # tiny dry brain with cobweb
        ell(d, 360, 270, 60, 44, fill=(255, 160, 190, 255), outline=OL, width=10)
        d.arc((320, 245, 370, 290), 200, 360, fill=OL, width=6)
        d.arc((355, 240, 405, 290), 180, 330, fill=OL, width=6)
        # cobweb in corner
        for k in range(5):
            a = math.radians(-20 - k * 22)
            d.line((520, 110, 520 + 170 * math.cos(a + math.pi), 110 - 170 * math.sin(a + math.pi)),
                   fill=(120, 120, 130, 255), width=4)
        for rr in (50, 95, 140):
            d.arc((520 - rr, 110 - rr, 520 + rr, 110 + rr), 90, 200, fill=(120, 120, 130, 255), width=4)
        # magnifier arrow text
        d.text((360, 400), "kuru", font=font(54), fill=(120, 120, 130, 255), anchor="mm")
    return down(im)


@lru_cache(maxsize=4)
def bus():
    W, H = 2000, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 120, 1960, 820), 90, fill=(240, 90, 60, 255), outline=OL, width=16)
    d.rectangle((56, 640, 1944, 700), fill=(255, 255, 255, 255))
    skins = [(247, 205, 165), (198, 134, 66), (141, 85, 36), (255, 220, 190), (224, 172, 105)]
    hairs = [(40, 30, 30), (120, 70, 30), (230, 190, 90), (20, 20, 20), (160, 160, 160)]
    k = 0
    for x in range(110, 1900, 300):
        d.rounded_rectangle((x, 190, x + 260, 560), 30, fill=(170, 220, 255, 255), outline=OL, width=12)
        # packed faces
        for (dx, dy) in ((70, 260), (190, 290), (130, 380)):
            s = skins[k % 5]
            h = hairs[(k * 2) % 5]
            k += 1
            ell(d, x + dx, 190 + dy - 60, 70, 70, fill=s + (255,), outline=OL, width=8)
            d.chord((x + dx - 72, 190 + dy - 135, x + dx + 72, 190 + dy - 30), 180, 360, fill=h + (255,),
                    outline=OL, width=8)
            ell(d, x + dx - 22, 190 + dy - 55, 8, 10, fill=OL)
            ell(d, x + dx + 22, 190 + dy - 55, 8, 10, fill=OL)
            ell(d, x + dx, 190 + dy - 25, 14, 9, fill=MOUTH)
        d.rectangle((x - 2, 563, x + 262, 640), fill=(240, 90, 60, 255))
    for wx in (420, 1580):
        ell(d, wx, 830, 120, 120, fill=(40, 40, 50, 255), outline=OL, width=14)
        ell(d, wx, 830, 50, 50, fill=(180, 180, 190, 255))
    d.text((1000, 760), "OTOBÜS", font=font(90), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=OL)
    return down(im)


@lru_cache(maxsize=4)
def tumbleweed(size=180):
    S = 2 * size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    import random
    rnd = random.Random(3)
    for _ in range(26):
        r = rnd.uniform(0.25, 0.45) * S
        a0 = rnd.uniform(0, 360)
        ox, oy = rnd.uniform(-0.08, 0.08) * S, rnd.uniform(-0.08, 0.08) * S
        d.arc((c - r + ox, c - r + oy, c + r + ox, c + r + oy), a0, a0 + rnd.uniform(90, 200),
              fill=(170, 120, 60, 255), width=10)
    return down(im)


@lru_cache(maxsize=4)
def rain_cloud():
    W, H = 760, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (cx, cy, r) in ((250, 200, 130), (400, 160, 160), (540, 210, 120), (380, 260, 140)):
        ell(d, cx, cy, r, r, fill=(110, 115, 135, 255), outline=OL, width=12)
    for (cx, cy, r) in ((250, 200, 125), (400, 160, 155), (540, 210, 115), (380, 260, 135)):
        ell(d, cx, cy, r, r, fill=(110, 115, 135, 255))
    return down(im)


@lru_cache(maxsize=4)
def paper_plane():
    W, H = 600, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(40, 230), (560, 40), (250, 300)], fill=WHITE, outline=OL)
    d.polygon([(250, 300), (560, 40), (330, 440)], fill=(210, 220, 240, 255), outline=OL)
    d.polygon([(250, 300), (300, 420), (330, 440)], fill=(170, 180, 210, 255), outline=OL)
    d.line([(40, 230), (560, 40), (330, 440), (250, 300), (40, 230)], fill=OL, width=14, joint="curve")
    d.line([(250, 300), (560, 40)], fill=OL, width=10)
    return down(im)


def chip(text, bg, fg=(255, 255, 255, 255), icon=None, size=64):
    if icon not in ("check", "x"): icon = None   # [FIX] bilinmeyen ikon solda boş yer bırakıp yazıyı sağa itiyodu
    # [FIX] text (+icon) centered exactly inside the pill, using real glyph bbox (2x units)
    f2 = font(size * 2)
    l, t, r, b = f2.getbbox(text)
    tw, th = r - l, b - t
    pad = 70
    iw = int(size * 1.1) * 2 if icon else 0
    gap = int(size * 0.35) * 2 if icon else 0
    W2 = tw + iw + gap + pad * 2
    H2 = int(size * 1.7) * 2
    im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, W2 - 6, H2 - 6), H2 // 2, fill=bg, outline=OL, width=10)
    cy = H2 / 2
    x = (W2 - (tw + iw + gap)) / 2
    lw = int(size * 0.5)
    if icon == "check":
        d.line((x, cy, x + iw * 0.36, cy + iw * 0.36, x + iw, cy - iw * 0.42), fill=fg, width=lw, joint="curve")
    elif icon == "x":
        s = iw * 0.4
        c = x + iw / 2
        d.line((c - s, cy - s, c + s, cy + s), fill=fg, width=lw)
        d.line((c - s, cy + s, c + s, cy - s), fill=fg, width=lw)
    x += iw + gap
    _, ct, _, cb = f2.getbbox("H")  # cap-height centering: accents/cedillas don't shift the line
    d.text((x - l, cy - (ct + cb) / 2), text, font=f2, fill=fg)
    return down(im)


def stamp(text, color=(225, 40, 50, 255), size=150):
    f = font(size * 2)
    tw = int(f.getlength(text))
    W, H = tw + 120, int(size * 2 * 1.35)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, W - 10, H - 10), 40, outline=color, width=26)
    d.text((W / 2, H / 2 + 10), text, font=f, fill=color, anchor="mm")
    im = im.rotate(-12, expand=True, resample=Image.BICUBIC)
    return down(im)


# ================================================================ REAL AVEL (user's character)
_CUT = None
SK = (237, 189, 150, 255)
EYE_L, EYE_R, ER = (203, 154.5), (273, 152.5), 27
MOUTH_C = (243.5, 218)
NOSE_C = (235, 183)
GREEN = (52, 76, 58, 255)
GREEN_D = (36, 56, 42, 255)


def _cut():
    global _CUT
    if _CUT is None:
        _CUT = Image.open(_os.path.join(_HERE, "avel_cut.png")).convert("RGBA")
    return _CUT


@lru_cache(maxsize=48)
def real_avel(face="neutral", sick=False, wet=False, extra=""):
    """User's Avel with face/outfit overlays. Returns RGBA at cut resolution (486x1049)."""
    K = 3  # work at 3x for clean overlays
    base = _cut().resize((_cut().width * K, _cut().height * K), Image.LANCZOS)
    d = ImageDraw.Draw(base)
    s = lambda v: int(round(v * K))
    lw = 3 * K

    def erase_eyes():
        for (cx, cy) in (EYE_L, EYE_R):
            ell(d, s(cx), s(cy), s(ER + 3), s(ER + 3), fill=SK)

    def erase_mouth():
        ell(d, s(MOUTH_C[0]), s(MOUTH_C[1]), s(33), s(16), fill=SK)

    def erase_brows():
        d.rectangle((s(176), s(102), s(222), s(129)), fill=SK)
        d.rectangle((s(252), s(101), s(299), s(132)), fill=SK)

    def eyes(px=0, py=0, lid=0):
        for (cx, cy) in (EYE_L, EYE_R):
            ell(d, s(cx), s(cy), s(ER - 1), s(ER - 1), fill=(244, 243, 239, 255), outline=OL, width=lw)
            ell(d, s(cx + px), s(cy + py), s(4.5), s(4.5), fill=OL)
            if lid:
                d.chord((s(cx - ER + 1), s(cy - ER + 1), s(cx + ER - 1), s(cy + ER - 1)), 180, 360, fill=SK)
                d.line((s(cx - ER + 2), s(cy), s(cx + ER - 2), s(cy)), fill=OL, width=lw)

    if face == "sneeze":
        erase_eyes(); erase_mouth()
        for (cx, cy), sg in ((EYE_L, 1), (EYE_R, -1)):
            d.line((s(cx - 14 * sg), s(cy - 13), s(cx + 10 * sg), s(cy), s(cx - 14 * sg), s(cy + 13)),
                   fill=OL, width=s(4.5), joint="curve")
        ell(d, s(MOUTH_C[0]), s(MOUTH_C[1] + 4), s(20), s(17), fill=(85, 18, 12, 255), outline=OL, width=lw)
        ell(d, s(MOUTH_C[0]), s(MOUTH_C[1] + 13), s(11), s(6), fill=(214, 110, 110, 255))
    elif face == "sad":
        erase_eyes(); erase_mouth(); erase_brows()
        eyes(0, 9)
        d.line((s(180), s(124), s(220), s(110)), fill=OL, width=s(6))
        d.line((s(296), s(122), s(256), s(108)), fill=OL, width=s(6))
        d.arc((s(222), s(214), s(266), s(240)), 200, 340, fill=OL, width=s(4))
    elif face == "smug":
        erase_eyes(); erase_mouth(); erase_brows()
        eyes(5, 4, lid=1)
        d.line((s(180), s(118), s(220), s(116)), fill=OL, width=s(6))
        d.line((s(255), s(104), s(296), s(110)), fill=OL, width=s(6))
        d.arc((s(222), s(200), s(272), s(228)), 20, 150, fill=OL, width=s(4))
    elif face == "shock":
        erase_eyes(); erase_mouth()
        eyes(0, 0)
        ell(d, s(MOUTH_C[0]), s(MOUTH_C[1] + 3), s(9), s(12), fill=(85, 18, 12, 255), outline=OL, width=lw)
    elif face == "chatter":
        erase_mouth()
        d.rounded_rectangle((s(222), s(208), s(266), s(228)), s(6), fill=WHITE, outline=OL, width=lw)
        d.line((s(222), s(218), s(266), s(218)), fill=OL, width=s(2))
        for x in range(228, 266, 8):
            d.line((s(x), s(208), s(x), s(228)), fill=OL, width=s(1.5))

    if sick:
        ell(d, s(NOSE_C[0]), s(NOSE_C[1]), s(12), s(11), fill=RED_NOSE, outline=OL, width=s(2.5))
        ell(d, s(NOSE_C[0] - 4), s(NOSE_C[1] - 4), s(3), s(2.5), fill=(255, 190, 180, 255))

    if wet:  # glossy wet hair streaks
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for (x0, y0, x1, y1, a0, a1) in ((150, 20, 300, 120, 200, 260), (210, 10, 360, 100, 220, 290),
                                          (120, 60, 220, 180, 180, 230), (280, 40, 360, 160, 290, 340)):
            ld.arc((s(x0), s(y0), s(x1), s(y1)), a0, a1, fill=(150, 175, 230, 200), width=s(3))
        base.alpha_composite(layer)

    if extra == "winter":  # beanie + scarf
        d.chord((s(145), s(-5), s(345), s(150)), 180, 360, fill=(200, 45, 55, 255), outline=OL, width=lw)
        d.rounded_rectangle((s(138), s(60), s(352), s(92)), s(14), fill=(235, 235, 235, 255), outline=OL, width=lw)
        ell(d, s(245), s(-2), s(20), s(20), fill=(235, 235, 235, 255), outline=OL, width=lw)
        d.rounded_rectangle((s(150), s(258), s(345), s(300)), s(20), fill=(200, 45, 55, 255), outline=OL, width=lw)
        d.rounded_rectangle((s(285), s(280), s(325), s(400)), s(12), fill=(200, 45, 55, 255), outline=OL, width=lw)
        for y in (300, 330, 360):
            d.line((s(287), s(y), s(323), s(y)), fill=(150, 30, 40, 255), width=s(2))
    if extra == "cover":  # sleeve + hand over mouth
        d.polygon([(s(420), s(560)), (s(470), s(470)), (s(300), s(250)), (s(250), s(290))], fill=GREEN)
        d.line([(s(420), s(560)), (s(250), s(290))], fill=OL, width=lw)
        d.line([(s(470), s(470)), (s(300), s(250))], fill=OL, width=lw)
        ell(d, s(246), s(224), s(34), s(26), fill=SK, outline=OL, width=lw)
        for i in range(3):
            d.arc((s(214 + i * 18), s(200), s(240 + i * 18), s(236)), 180, 300, fill=OL, width=s(2))
    if extra == "frozen":
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle((s(110), s(-5), s(380), s(300)), s(22), fill=(170, 230, 255, 150),
                             outline=(225, 250, 255, 255), width=s(5))
        ld.line((s(135), s(30), s(175), s(15)), fill=(255, 255, 255, 230), width=s(6))
        ld.line((s(135), s(60), s(155), s(50)), fill=(255, 255, 255, 230), width=s(6))
        ld.line((s(330), s(260), s(360), s(230)), fill=(255, 255, 255, 210), width=s(5))
        for x in range(125, 370, 35):
            ld.polygon([(s(x), s(300)), (s(x + 20), s(300)), (s(x + 10), s(330 + (x % 3) * 10))],
                       fill=(205, 242, 255, 235))
        base.alpha_composite(layer)
    W, H = _cut().size
    return base.resize((W, H), Image.LANCZOS)
