"""Canlı sahne: deri kesiti — ters tıraşla kısa kesilen tüy uzar, geri kıvrılıp deriye batar, etrafı kızarıp kabarır."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ingrown_hair(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)
    sk = 560                                                       # deri yüzeyi
    d.rectangle((24, sk, W - 24, H - 24), fill=(246, 196, 160, 255))
    d.rectangle((24, sk + 170, W - 24, H - 24), fill=(236, 170, 135, 255))
    d.line((24, sk, W - 24, sk), fill=OL, width=14)
    fx, fy = 900, 1000                                             # tüy kökü
    d.polygon([(fx - 70, fy + 40), (fx + 70, fy + 40), (fx + 40, sk), (fx - 40, sk)], fill=(222, 150, 118, 255), outline=OL)
    ell(d, fx, fy + 20, 70, 50, fill=(150, 90, 70, 255), outline=OL, width=12)
    red = _e((t - 0.62) / 0.38)                                    # kızarıklık (ayrı katmanda, deriyi delmesin)
    if red > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        r = 120 + 200 * red
        for k in range(6, 0, -1):
            ell(gd, fx + 300, sk + 40, r * k / 6 + 40, r * 0.5 * k / 6 + 20, fill=(235, 50, 50, int(55 * red)))
        msk = Image.new("L", (W, H), 0); ImageDraw.Draw(msk).rectangle((24, sk, W - 24, H - 24), fill=255)
        g.putalpha(Image.composite(g.getchannel("A"), Image.new("L", (W, H), 0), msk))
        im.alpha_composite(g); d = ImageDraw.Draw(im)
    hw = 22
    d.line((fx, fy, fx, sk), fill=(60, 40, 35, 255), width=hw)          # deri altındaki gövde
    grow = _e(t / 0.35)                                            # 0–0.35: kısa kesik uç biraz uzar
    curl = _e((t - 0.35) / 0.35)                                   # 0.35–0.7: geri kıvrılıp deriye batar
    pts = [(fx, sk)]
    up = 40 + 110 * grow
    n = 30
    L = up + 330 * curl
    for i in range(1, n + 1):
        sgm = i / n
        ang = -math.pi / 2 + curl * math.pi * 0.85 * sgm   # yukarı çıkar, sağa kıvrılır, aşağı deriye döner
        x0, y0 = pts[-1]
        pts.append((x0 + math.cos(ang) * L / n, y0 + math.sin(ang) * L / n))
    d.line(pts, fill=(60, 40, 35, 255), width=hw, joint="curve")
    bump = 80 * red                                                # batan ucun üstünde kabarcık
    if bump > 2:
        bx = pts[-1][0]
        d.chord((bx - 150, sk - bump, bx + 150, sk + bump), 180, 360, fill=(240, 115, 105, 255), outline=OL, width=12)
    if t < 0.12:                                                   # kesik uç işareti
        d.line((fx - 50, sk - 40 - 4, fx + 50, sk - 40 + 4), fill=(255, 255, 255, 255), width=8)
    f = font(78)
    lab = "KISA KESİLDİ" if t < 0.35 else "GERİ KIVRILIYO" if t < 0.7 else "DERİYE BATTI"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 82), lab, font=f, fill=OL)
    return down(im)
