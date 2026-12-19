"""Canlı sahne: banyo aynası, yakın plan yanak — jilet tüy yönüne TERS (aşağıdan yukarı) kayar, geçtiği yer kızarır."""
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def shave_against_grain(t=1.0):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(210, 232, 238, 255), outline=OL, width=16)   # banyo duvarı
    for x in range(24, W - 24, 150):                                                                 # fayans
        d.line((x, 24, x, H - 24), fill=(190, 214, 222, 255), width=6)
    for y in range(24, H - 24, 150):
        d.line((24, y, W - 24, y), fill=(190, 214, 222, 255), width=6)
    d.rounded_rectangle((260, 70, 1540, 1130), 80, fill=(232, 246, 252, 255), outline=(150, 160, 170, 255), width=18)  # ayna
    skin, cx, cy = (246, 200, 165, 255), 900, 640
    ell(d, cx, cy, 430, 520, fill=skin, outline=OL, width=16)                                         # yüz
    ell(d, cx - 430, cy, 70, 120, fill=skin, outline=OL, width=14)                                   # kulak
    ell(d, cx - 160, cy - 200, 26, 30, fill=OL)                                                      # göz
    ell(d, cx + 160, cy - 200, 26, 30, fill=OL)
    d.arc((cx - 120, cy + 180, cx + 120, cy + 300), 200, 340, fill=OL, width=14)                    # endişeli ağız
    # sakal bölgesi: tüyler AŞAĞI doğru (oklar), jilet aşağıdan YUKARI çıkar
    ry = 1060 - 520 * _e(t / 0.8)                                                                    # jiletin y'si
    red = _e((t - 0.15) / 0.85)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    ell(gd, cx + 210, (ry + 1080) / 2, 170, max(10, (1080 - ry) / 2), fill=(235, 60, 60, int(150 * red)))
    msk = Image.new("L", (W, H), 0); ell(ImageDraw.Draw(msk), cx, cy, 420, 510, fill=255)
    g.putalpha(Image.composite(g.getchannel("A"), Image.new("L", (W, H), 0), msk))
    im.alpha_composite(g); d = ImageDraw.Draw(im)
    for x in range(cx - 320, cx + 330, 55):                                                          # sakal kılları (kesilmeyenler)
        for y in range(cy + 40, cy + 470, 55):
            if (x - cx) ** 2 / 400 ** 2 + (y - cy) ** 2 / 500 ** 2 > 1: continue
            if abs(x - (cx + 210)) < 150 and y > ry + 40: continue                                   # jiletin geçtiği şerit
            d.line((x, y, x + 6, y + 20), fill=(70, 50, 45, 255), width=8)
    a = int(255 * (1 - _e((t - 0.25) / 0.2)))                                                        # "TÜY YÖNÜ ↓" ipucu, sonra kaybolur
    if a > 10:
        ar = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ad = ImageDraw.Draw(ar)
        ad.line((cx - 470 - 140, cy + 60, cx - 470 - 140, cy + 380), fill=(40, 150, 90, a), width=22)
        ad.polygon([(cx - 670, cy + 360), (cx - 550, cy + 360), (cx - 610, cy + 450)], fill=(40, 150, 90, a))
        im.alpha_composite(ar); d = ImageDraw.Draw(im)
    rx = cx + 210                                                                                    # jilet
    d.rounded_rectangle((rx - 170, ry - 50, rx + 170, ry + 50), 30, fill=(235, 238, 245, 255), outline=OL, width=14)
    d.rectangle((rx - 140, ry - 14, rx + 140, ry + 6), fill=(150, 156, 170, 255), outline=OL, width=5)
    d.rounded_rectangle((rx - 40, ry + 40, rx + 40, ry + 520), 40, fill=(40, 120, 220, 255), outline=OL, width=14)
    if t > 0.12:                                                                                     # yukarı ok: ters yön
        d.line((rx + 260, ry + 260, rx + 260, ry - 40), fill=(225, 45, 50, 255), width=24)
        d.polygon([(rx + 205, ry - 20), (rx + 315, ry - 20), (rx + 260, ry - 110)], fill=(225, 45, 50, 255))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)   # çerçeve dışına taşma yok
    im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", (W, H), 0), m)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    f = font(80); lab = "TERS YÖNDE" if t < 0.6 else "YÜZ KIZARDI"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 30, W / 2 + tw / 2 + 40, 160), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 52), lab, font=f, fill=OL)
    return down(im)
