"""Canlı sahne: vites kutusu kesiti — N'ye alıp D'ye alınca debriyaj plakaları her seferinde kenetlenir, aşınma çubuğu dolar."""
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def kirmizida_otomatik_vites_s2(t=1.0):
    W, H = 1800, 1200
    S = Image.new("RGBA", (W, H), (214, 222, 232, 255))
    d = ImageDraw.Draw(S)
    c = min(max(t, 0.0), 1.0) * 3
    cyc = min(int(c), 2)
    f = c - cyc
    # 0-.2 D, .2-.4 D->N, .4-.6 N, .6-.8 N->D, .8-1 D
    if f < 0.6:
        eng = 1 - _e((f - 0.2) / 0.2)
    else:
        eng = _e((f - 0.6) / 0.2)
    if t >= 1.0:
        eng = 1.0
    wear = min(1.0, max(0.0, t))
    inD = eng > 0.5

    # gövde
    d.rounded_rectangle((80, 330, 1200, 1080), 60, fill=(120, 130, 150, 255), outline=OL, width=14)
    d.rounded_rectangle((130, 380, 1150, 1030), 40, fill=(235, 238, 245, 255), outline=OL, width=10)
    # plakalar
    gap = 46 * (1 - eng)
    x0 = 330
    for i in range(6):
        x = x0 + i * (64 + gap)
        col = (150, 156, 170, 255) if i % 2 == 0 else (
            int(235 - 90 * wear), int(170 - 70 * wear), int(80 - 30 * wear), 255)
        d.rounded_rectangle((x, 470, x + 52, 940), 14, fill=col, outline=OL, width=10)
        for k in range(1, 6):
            if wear > 0.1 * k + 0.1 * (i % 2):
                ell(d, x + 26, 470 + k * 78, 6 + 8 * wear, 6, fill=(90, 60, 40, 255))
    # tahrik milleri
    d.rounded_rectangle((170, 660, 330, 750), 20, fill=(240, 190, 60, 255), outline=OL, width=10)
    xr = x0 + 6 * (64 + gap)
    d.rounded_rectangle((xr, 660, xr + 160, 750), 20, fill=(240, 190, 60, 255), outline=OL, width=10)
    if inD:
        for k in range(3):
            d.arc((xr + 20 + k * 25, 560, xr + 120 + k * 25, 650), 200, 340, fill=(70, 200, 110, 255), width=10)
    # basınç oku
    d.polygon([(x0 - 40, 395), (x0 + 60, 395), (x0 + 10, 395 + 60 * eng + 1)],
              fill=(235, 55, 60, 255) if eng > 0.5 else (170, 175, 185, 255))

    # vites seçici
    d.rounded_rectangle((1280, 330, 1700, 770), 50, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.rounded_rectangle((1440, 400, 1540, 700), 50, fill=(60, 66, 80, 255), outline=OL, width=10)
    ky = 440 + 220 * (1 - eng)
    ell(d, 1490, ky, 62, 62, fill=(235, 55, 60, 255), outline=OL, width=10)
    d.text((1380, 440), "D", font=font(80), fill=(70, 200, 110, 255) if inD else OL, anchor="mm")
    d.text((1380, 660), "N", font=font(80), fill=(225, 50, 60, 255) if not inD else OL, anchor="mm")

    # aşınma çubuğu
    d.rounded_rectangle((1280, 830, 1700, 1080), 50, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.rounded_rectangle((1330, 900, 1650, 960), 28, fill=(225, 222, 216, 255), outline=OL, width=8)
    if wear > 0.02:
        w = 320 * wear
        col = (int(70 + 165 * wear), int(200 - 150 * wear), 70, 255)
        d.rounded_rectangle((1330, 900, 1330 + max(w, 30), 960), 28, fill=col, outline=OL, width=8)
    d.text((1490, 1020), "AŞINMA", font=font(70), fill=OL, anchor="mm")

    # başlık
    lab = "N → D → N → D"
    fo = font(80)
    tw = fo.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 70, W / 2 + tw / 2 + 40, 200), 50, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2, 135), lab, font=fo, fill=OL, anchor="mm")

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    im.paste(S, (0, 0), m)
    ImageDraw.Draw(im).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(im)
