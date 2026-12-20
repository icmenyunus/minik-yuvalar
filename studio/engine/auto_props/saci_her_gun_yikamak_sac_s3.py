"""Canlı sahne: kafa derisi kesiti — yağ ve kepek birikir, deri kızarıp tahriş olur, kaşıntı işaretleri çıkar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def saci_her_gun_yikamak_sac_s3(t=1.0, mode="normal"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 236, 255), outline=OL, width=16)
    sk = 640
    oil = _e(t / 0.45)
    flake = _e((t - 0.3) / 0.35)
    red = _e((t - 0.6) / 0.4)
    skin = (int(246 - 14 * red), int(196 - 70 * red), int(160 - 60 * red), 255)
    d.rectangle((24, sk, W - 24, H - 24), fill=skin)
    d.rectangle((24, sk + 220, W - 24, H - 24), fill=(236, 170, 135, 255))
    hair = (60, 40, 35, 255)
    xs = (300, 600, 900, 1200, 1500)
    for i, x in enumerate(xs):  # saç telleri
        d.line((x, sk + 160, x, sk), fill=hair, width=20)
        d.line((x, sk, x + (-1) ** i * 40, 230), fill=hair, width=20)
        ell(d, x, sk + 190, 50, 60, fill=(150, 90, 70, 255), outline=OL, width=10)
    th = 60 * oil
    if oil > 0.02:  # yağ tabakası
        d.rounded_rectangle((24, sk - th, W - 24, sk + 6), 20, fill=(250, 214, 80, 255))
        for x in (450, 750, 1050, 1350):
            r = 55 * oil
            ell(d, x, sk - th - r * 0.4, r, r * 0.8, fill=(252, 224, 100, 255), outline=OL, width=8)
        for x in xs:
            ell(d, x, 300 + 260 * oil, 20 * oil + 2, 26 * oil + 2, fill=(250, 214, 80, 255), outline=OL, width=6)
    d.line((24, sk, W - 24, sk), fill=OL, width=14)
    for k in range(14):  # kepek pulları
        fx = 150 + k * 112
        fy = sk - th - 20 - 70 * ((k * 37) % 5) / 4 * flake
        s = 46 * flake
        if s > 2:
            c, sn = math.cos(math.radians((k * 53) % 90)), math.sin(math.radians((k * 53) % 90))
            pts = [(fx + c * s - sn * s * 0.6, fy + sn * s + c * s * 0.6), (fx - c * s - sn * s * 0.6, fy - sn * s + c * s * 0.6),
                   (fx - c * s + sn * s * 0.6, fy - sn * s - c * s * 0.6), (fx + c * s + sn * s * 0.6, fy + sn * s - c * s * 0.6)]
            d.polygon(pts, fill=WHITE, outline=OL)
    if red > 0:  # kızarıklık ve kaşıntı
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for x in (450, 750, 1050, 1350):
            for k in range(3, 0, -1):
                ell(gd, x, sk + 70, 60 * k * red, 30 * k * red, fill=(235, 50, 50, int(70 * red)))
        msk = Image.new("L", (W, H), 0)
        ImageDraw.Draw(msk).rectangle((24, sk + 8, W - 24, H - 24), fill=255)
        g.putalpha(Image.composite(g.getchannel("A"), Image.new("L", (W, H), 0), msk))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
        for x in (450, 750, 1050, 1350):
            for j in (-1, 0, 1):
                d.line((x + j * 40 - 14, sk + 50, x + j * 40 + 14, sk + 100), fill=(190, 40, 50, 255), width=8)
        for x, y in ((380, 480), (1450, 440), (900, 400)):
            for j in range(3):
                a = x + (j - 1) * 36
                d.line((a - 14, y + 30 * red, a + 14, y - 30 * red), fill=(225, 50, 60, 255), width=int(10 * red) + 2)
    f = font(78)
    lab = "YAĞ" if t < 0.35 else "KEPEK" if t < 0.65 else "KAŞINTI"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 82), lab, font=f, fill=OL)
    return down(im)
