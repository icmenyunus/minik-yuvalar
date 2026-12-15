"""[CHANGED] Avel palette (from the reference reels): one deep navy-violet world, few accents with a fixed meaning.
coral = wrong / danger · mint = right / rule · yellow = numbers + key word · lilac = neutral info."""
import random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
NAVY0, NAVY1 = (17, 14, 38), (36, 27, 68)
SKY = (34, 28, 79)
CORAL, MINT, YELLOW, LILAC = (255, 79, 94, 255), (52, 211, 153, 255), (255, 201, 60, 255), (124, 108, 240, 255)
INK = (19, 17, 46, 255)


def grad(top, bot):
    im = Image.new("RGB", (1, H))
    for y in range(H):
        a = y / (H - 1)
        im.putpixel((0, y), tuple(int(top[i] * (1 - a) + bot[i] * a) for i in range(3)))
    return im.resize((W, H)).convert("RGBA")


def glow(im, x, y, r, col, a=70):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((x - r, y - r, x + r, y + r), fill=col[:3] + (a,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(r // 2)))


def stars(d, seed, n=60):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.randint(0, W), rnd.randint(0, 900)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(150, 140, 210))


def skyline(d, seed, base, col=(28, 23, 66), win=True):
    rnd = random.Random(seed)
    x = -20
    while x < W:
        bw, bh = rnd.randint(110, 210), rnd.randint(260, 620)
        d.rectangle((x, base - bh, x + bw, base), fill=col)
        if win:
            for wy in range(base - bh + 34, base - 30, 62):
                for wx in range(x + 18, x + bw - 30, 48):
                    if rnd.random() < 0.3:
                        d.rectangle((wx, wy, wx + 20, wy + 28), fill=YELLOW[:3])
        x += bw + rnd.randint(6, 18)


def bg_city():
    im = grad(NAVY0, SKY); d = ImageDraw.Draw(im)
    stars(d, 1); skyline(d, 9, 1250)
    d.rectangle((0, 1250, W, H), fill=(23, 19, 47))
    for xx in range(0, W, 160):
        d.rectangle((xx, 1370, xx + 90, 1382), fill=(60, 52, 120))
    glow(im, 860, 500, 260, LILAC, 40)
    return im


def bg_winter():
    im = grad(NAVY0, SKY); d = ImageDraw.Draw(im)
    stars(d, 2); skyline(d, 5, 1300)
    d.rectangle((0, 1300, W, H), fill=(77, 71, 150))
    d.ellipse((-200, 1250, 700, 1400), fill=(77, 71, 150)); d.ellipse((400, 1260, 1300, 1390), fill=(77, 71, 150))
    glow(im, 909, 640, 220, YELLOW, 45)
    d = ImageDraw.Draw(im)
    d.rectangle((900, 640, 918, 1310), fill=(23, 19, 47)); d.rounded_rectangle((860, 610, 960, 660), 20, fill=(23, 19, 47))
    return im


def bg_info(accent, seed):
    im = grad(NAVY0, NAVY1); d = ImageDraw.Draw(im)
    for x in range(0, W, 90):
        d.line((x, 0, x, H), fill=(32, 26, 66), width=2)
    for y in range(0, H, 90):
        d.line((0, y, W, y), fill=(32, 26, 66), width=2)
    rnd = random.Random(seed)
    glow(im, rnd.randint(150, 400), 500, 380, accent, 55)
    glow(im, rnd.randint(700, 950), 1200, 420, LILAC, 45)
    return im


def bg_warn():
    im = grad((30, 12, 40), (78, 20, 58)); d = ImageDraw.Draw(im)
    for i in range(-H, W, 120):
        d.line((i, H, i + H, 0), fill=(96, 26, 66), width=36)
    glow(im, 540, 700, 420, CORAL, 60)
    return im


def bg_room():
    im = grad(NAVY0, NAVY1); d = ImageDraw.Draw(im)
    for y in range(60, H, 120):
        for x in range(60 if (y // 120) % 2 else 120, W, 120):
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(52, 44, 104))
    glow(im, 540, 600, 400, LILAC, 40)
    return im


def all_bgs():
    return {"room": bg_room(), "lab": bg_info(MINT, 3), "clinic": bg_info(LILAC, 7), "warn": bg_warn(),
            "city": bg_city(), "winter": bg_winter()}


# cover themes: (burst ray, base) – every theme now lives in the navy world, with its accent in the rays
THEMES = {"red": ((70, 22, 60), (26, 14, 44)), "blue": ((40, 34, 104), (17, 14, 38)), "purple": ((52, 36, 110), (19, 14, 44)),
          "green": ((18, 70, 72), (14, 22, 40)), "orange": ((90, 52, 40), (30, 16, 38)), "teal": ((20, 64, 90), (14, 18, 42))}
