"""Canlı sahne: araba kırmızıya yaklaşıp yavaşlar, D vitesteyken frenle durur; vites D'de kalır."""
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def kirmizida_otomatik_vites_s1(t=1.0):
    W, H = 1800, 1200
    S = Image.new("RGBA", (W, H), (196, 228, 246, 255))
    d = ImageDraw.Draw(S)
    d.rectangle((0, 560, W, 700), fill=(150, 210, 140, 255))          # çim
    d.rectangle((0, 700, W, H), fill=(110, 115, 125, 255))            # yol
    d.line((0, 700, W, 700), fill=OL, width=12)
    for x in range(40, W, 260):
        d.rounded_rectangle((x, 990, x + 140, 1015), 12, fill=(250, 246, 240, 255))
    d.rectangle((1240, 705, 1275, 1100), fill=(250, 246, 240, 255))   # dur çizgisi

    # trafik lambası
    d.rectangle((1500, 300, 1530, 700), fill=(70, 75, 85, 255), outline=OL, width=8)
    d.rounded_rectangle((1440, 120, 1590, 440), 40, fill=(50, 55, 65, 255), outline=OL, width=14)
    st = "g" if t < 0.18 else "y" if t < 0.3 else "r"
    cols = {"r": (235, 55, 60, 255), "y": (250, 200, 50, 255), "g": (70, 200, 110, 255)}
    off = (90, 95, 105, 255)
    for i, k in enumerate("ryg"):
        ell(d, 1515, 190 + i * 100, 36, 36, fill=cols[k] if st == k else off, outline=OL, width=8)

    # araba
    p = _e(t / 0.6)
    cx = 380 + 520 * p
    stopped = t >= 0.6
    cy = 800
    blue = (60, 140, 235, 255)
    d.rounded_rectangle((cx - 250, cy - 80, cx + 250, cy + 60), 50, fill=blue, outline=OL, width=14)
    d.polygon([(cx - 150, cy - 80), (cx - 90, cy - 190), (cx + 90, cy - 190), (cx + 170, cy - 80)], fill=blue, outline=OL)
    d.polygon([(cx - 115, cy - 90), (cx - 70, cy - 170), (cx - 5, cy - 170), (cx - 5, cy - 90)], fill=(215, 240, 252, 255), outline=OL)
    d.polygon([(cx + 15, cy - 90), (cx + 15, cy - 170), (cx + 80, cy - 170), (cx + 135, cy - 90)], fill=(215, 240, 252, 255), outline=OL)
    ell(d, cx + 235, cy - 30, 20, 26, fill=(255, 235, 120, 255), outline=OL, width=6)
    braking = t > 0.3
    tl = (255, 40, 40, 255) if braking else (150, 40, 40, 255)
    d.rounded_rectangle((cx - 262, cy - 50, cx - 232, cy - 5), 10, fill=tl, outline=OL, width=6)
    if braking:
        for a in (-18, 0, 18):
            d.line((cx - 290, cy - 28 + a, cx - 340, cy - 28 + a * 1.6), fill=(255, 60, 60, 255), width=8)
    for wx in (cx - 140, cx + 140):
        ell(d, wx, cy + 70, 62, 62, fill=(45, 45, 55, 255), outline=OL, width=12)
        ell(d, wx, cy + 70, 26, 26, fill=(200, 205, 215, 255), outline=OL, width=6)
    if not stopped:                                                   # hız çizgileri
        for k in range(3):
            d.line((cx - 330 - k * 30, cy - 90 + k * 55, cx - 430 - k * 30, cy - 90 + k * 55), fill=(250, 246, 240, 255), width=8)

    # vites göstergesi (D hep seçili)
    d.rounded_rectangle((50, 50, 590, 290), 40, fill=(250, 246, 240, 255), outline=OL, width=12)
    for i, ch in enumerate("PRND"):
        x = 120 + i * 120
        sel = ch == "D"
        ell(d, x, 170, 50, 50, fill=(70, 200, 110, 255) if sel else (225, 222, 216, 255), outline=OL, width=8)
        d.text((x, 170), ch, font=font(64), fill=OL, anchor="mm")

    # fren pedalı + ayak
    press = _e((t - 0.25) / 0.35)
    px, py = 760, 70
    sh = 200 - 50 * press
    d.rounded_rectangle((px, py + 20, px + 190, py + 20 + sh), 20, fill=(235, 55, 60, 255) if press > 0.1 else (190, 70, 70, 255), outline=OL, width=12)
    for k in range(3):
        d.line((px + 40, py + 60 + k * 36 - 10 * press, px + 150, py + 60 + k * 36 - 10 * press), fill=OL, width=8)
    fy = 10 + 50 * press
    d.rounded_rectangle((px + 30, py - 60 + fy, px + 160, py + 20 + fy), 30, fill=(240, 190, 160, 255), outline=OL, width=10)
    d.text((px + 95, py + 20 + 200 + 40), "FREN", font=font(48), fill=OL, anchor="mm")

    # etiket
    lab = "KIRMIZI" if t < 0.6 else "D + FREN = YETER"
    f = font(80)
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 1030, W / 2 + tw / 2 + 40, 1150), 50, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2, 1090), lab, font=f, fill=(225, 50, 60, 255) if t < 0.6 else OL, anchor="mm")

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.paste(S, (0, 0), m)
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
