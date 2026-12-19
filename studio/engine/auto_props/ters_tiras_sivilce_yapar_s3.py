"""Canlı sahne: deri kesiti — kirli, körelmiş jilet ters yönde kayar, deri kızarıp tahriş olur, kabarcıklar çıkar."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ters_tiras_sivilce_yapar_s3(t=1.0, mode="kirli"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)
    for x in range(100, W - 60, 150):  # banyo fayansı
        d.line((x, 24, x, 560), fill=(170, 205, 228, 255), width=6)
    for y in range(190, 700, 150):
        d.line((24, y, W - 24, y), fill=(170, 205, 228, 255), width=6)
    sk = 720
    mv = _e(t / 0.7)
    red = _e((t - 0.25) / 0.65)
    bx = 1500 - 1100 * mv  # jilet ucunun x konumu (sağdan sola = ters yön)
    d.rectangle((24, sk, W - 24, H - 24), fill=(246, 196, 160, 255))
    d.rectangle((24, sk + 200, W - 24, H - 24), fill=(236, 170, 135, 255))
    if red > 0:  # kızarıklık (jiletin geçtiği bölge)
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        x0 = bx - 60
        gd.rectangle((x0, sk, 1580, sk + 230), fill=(235, 50, 50, int(150 * red)))
        gd.rectangle((x0, sk + 230, 1580, sk + 330), fill=(235, 50, 50, int(70 * red)))
        msk = Image.new("L", (W, H), 0)
        ImageDraw.Draw(msk).rectangle((24, sk, W - 24, H - 24), fill=255)
        g.putalpha(Image.composite(g.getchannel("A"), Image.new("L", (W, H), 0), msk))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
    d.line((24, sk, W - 24, sk), fill=OL, width=14)
    hair = (60, 40, 35, 255)
    for i, x in enumerate(range(200, 1560, 130)):
        d.line((x, sk + 120, x + 6, sk), fill=hair, width=16)
        if x < bx - 40:
            d.line((x + 6, sk, x + 60, sk - 190), fill=hair, width=16)
        elif x < bx + 40:
            d.line((x + 6, sk, x + 30, sk - 60), fill=hair, width=16)
        else:
            d.line((x + 6, sk, x + 14, sk - 22), fill=hair, width=16)
            b = _e((t - 0.55 - (i % 3) * 0.08) / 0.3)
            if b > 0.05:
                r = 34 * b + 6
                ell(d, x + 14, sk - 4, r + 16, r, fill=(240, 90, 90, 255), outline=OL, width=8)
                ell(d, x + 14, sk - r * 0.3, r * 0.4, r * 0.35, fill=(255, 235, 225, 255))
    # jilet (yandan)
    hx0, hx1 = bx - 40, bx + 330
    shake = math.sin(t * 60) * 4 * (1 if t < 0.7 else 0)
    jy = sk - 110 + shake
    d.line((hx1 - 30, jy + 20, hx1 + 290, jy - 350), fill=OL, width=76)
    d.line((hx1 - 30, jy + 20, hx1 + 290, jy - 350), fill=(120, 130, 150, 255), width=48)
    d.rounded_rectangle((hx0, jy - 20, hx1, jy + 100), 30, fill=(235, 238, 245, 255), outline=OL, width=16)
    d.rectangle((hx0 + 20, jy + 98, hx0 + 140, sk - 6), fill=(200, 205, 215, 255), outline=OL, width=6)
    for (dx, dy, r, c) in ((70, 20, 20, (120, 85, 50, 255)), (160, 55, 16, (150, 100, 55, 255)),
                           (250, 20, 22, (110, 130, 80, 255)), (300, 62, 14, (120, 85, 50, 255)),
                           (210, 70, 12, (190, 110, 50, 255))):
        ell(d, hx0 + dx, jy + dy, r, r * 0.8, fill=c, outline=OL, width=4)
    for k in range(3):  # körelmiş bıçak çentikleri
        d.polygon([(hx0 + 30 + k * 36, jy + 98), (hx0 + 50 + k * 36, jy + 98), (hx0 + 40 + k * 36, jy + 84)],
                  fill=(250, 246, 240, 255))
    if t < 0.75:  # hareket yönü oku
        ax, ay = bx + 140, sk + 130
        d.line((ax + 160, ay, ax - 40, ay), fill=(225, 50, 60, 255), width=22)
        d.polygon([(ax - 110, ay), (ax - 30, ay - 50), (ax - 30, ay + 50)], fill=(225, 50, 60, 255))
    f = font(78)
    lab = "KÖRELMİŞ JİLET" if t < 0.5 else "DERİ TAHRİŞ OLDU"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 82), lab, font=f, fill=OL)
    return down(im)
