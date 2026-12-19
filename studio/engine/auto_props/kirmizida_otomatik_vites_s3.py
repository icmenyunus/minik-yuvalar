"""Canlı sahne: yokuşta N viteste ayak frenden kayınca araba geri kayar; D'de araba yerinde durur."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _car(d, cx, cy, body):
    """Yandan araba (yokuşa göre dönmüş katmana çizilir)."""
    d.rounded_rectangle((cx - 230, cy - 90, cx + 230, cy + 40), 40, fill=body, outline=OL, width=14)
    d.polygon([(cx - 120, cy - 90), (cx - 70, cy - 200), (cx + 80, cy - 200), (cx + 150, cy - 90)],
              fill=body, outline=OL)
    d.polygon([(cx - 95, cy - 98), (cx - 58, cy - 180), (cx + 0, cy - 180), (cx + 0, cy - 98)],
              fill=(190, 230, 250, 255), outline=OL)
    d.polygon([(cx + 20, cy - 98), (cx + 20, cy - 180), (cx + 70, cy - 180), (cx + 125, cy - 98)],
              fill=(190, 230, 250, 255), outline=OL)
    for wx in (cx - 140, cx + 140):
        ell(d, wx, cy + 50, 58, 58, fill=(60, 60, 70, 255), outline=OL, width=12)
        ell(d, wx, cy + 50, 24, 24, fill=(200, 205, 215, 255))


def kirmizida_otomatik_vites_s3(t=1.0, mode="N"):
    """Canlı sahne: yokuşta N'de ayak frenden kayınca araba geri gider; mode='D' ise yerinde kalır."""
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(196, 228, 246, 255), outline=OL, width=16)
    # yokuş (sağa doğru yukarı)
    ang = math.radians(14)
    base_y = 960
    x0 = 100
    def gy(x):
        return base_y - (x - x0) * math.tan(ang) * 0.55 + 120
    hill = [(24, gy(24))] + [(x, gy(x)) for x in range(24, W - 24, 40)] + [(W - 24, gy(W - 24)), (W - 24, H - 24), (24, H - 24)]
    d.polygon(hill, fill=(110, 190, 110, 255))
    d.line([(x, gy(x)) for x in range(24, W - 24, 40)] + [(W - 24, gy(W - 24))], fill=OL, width=14)

    slip = _e((t - 0.35) / 0.2)            # ayak kayar
    if mode == "N":
        roll = _e((t - 0.5) / 0.5)
    else:
        roll = 0.0
    cx = 1250 - 420 * roll
    slope = -math.tan(ang) * 0.55
    ang_d = math.degrees(math.atan(-slope))
    ground = gy(cx)
    # araba katmanı
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(L)
    _car(ld, 600, 600, (235, 60, 60, 255))
    L = L.rotate(ang_d, center=(600, 650), resample=Image.BICUBIC)
    sx = cx - 600
    sy = ground - 650 - 55
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.paste(L, (int(sx), int(sy)), L)
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)

    # pedal kutusu (sol üst köşe) – ayak ve fren
    px, py = 330, 440
    d.rounded_rectangle((px - 200, py - 150, px + 200, py + 150), 40, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.rounded_rectangle((px - 90, py + 20 + 0, px + 90, py + 90), 20, fill=(70, 70, 80, 255), outline=OL, width=10)  # fren pedalı
    press = 1 - slip
    fy = py - 60 + 60 * press
    fxo = -slip * -70
    d.rounded_rectangle((px - 120 + fxo, fy - 60, px + 40 + fxo, fy + 10 + (0 if press else 0)), 30,
                        fill=(60, 90, 200, 255), outline=OL, width=10)  # ayakkabı
    d.rounded_rectangle((px - 90 + fxo, fy - 140, px - 20 + fxo, fy - 55), 20, fill=(246, 196, 160, 255), outline=OL, width=10)
    if slip > 0.1:
        d.line((px + 70, py - 90, px + 130, py - 60), fill=(225, 50, 60, 255), width=12)
        d.line((px + 70, py - 60, px + 130, py - 90), fill=(225, 50, 60, 255), width=12)
    # geri ok
    if roll > 0.05:
        ax = cx + 330
        ay = gy(ax) - 60
        d.line((ax + 100, ay - 40, ax - 20, ay + 10), fill=(225, 50, 60, 255), width=16)
        d.polygon([(ax - 60, ay + 40), (ax - 20, ay - 30), (ax + 10, ay + 40)], fill=(225, 50, 60, 255))
    # vites etiketi
    f = font(84)
    lab = "N: GERİ GİDER" if mode == "N" else "D: YERİNDE KALIR"
    if t < 0.35:
        lab = "N" if mode == "N" else "D"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 60, W / 2 + tw / 2 + 40, 190), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 78), lab, font=f, fill=OL)
    return down(im)
