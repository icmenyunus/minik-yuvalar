"""Canlı sahne: yazın bir kez bakıp "inmez" diyen sürücü; kış gelir, basınç düşer, lastik yere yayılır, sürücü hâlâ bakmaz."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)) + (255,)


def kisin_lastik_basinci_ken_kanca(t=1.0):
    W, H = 1800, 1200
    cold = _e((t - 0.22) / 0.33)                    # yazdan kışa
    drop = _e((t - 0.40) / 0.45)                    # basınç düşer
    flat = _e((t - 0.52) / 0.42)                    # lastik yayılır
    im = Image.new("RGBA", (W, H), _mix((150, 214, 250), (156, 172, 198), cold))
    d = ImageDraw.Draw(im)
    gy = 1070                                       # yer

    # güneş batar gider
    if cold < 1:
        sx, sy = 1580, 230 + 1000 * cold
        for k in range(10):
            a = k * math.pi / 5
            d.line((sx + math.cos(a) * 125, sy + math.sin(a) * 125, sx + math.cos(a) * 170, sy + math.sin(a) * 170), fill=(255, 190, 40, 255), width=22)
        ell(d, sx, sy, 100, 100, fill=(255, 214, 60, 255), outline=OL, width=14)

    d.rectangle((0, gy, W, H), fill=_mix((130, 136, 146), (232, 240, 250), cold))
    d.line((0, gy, W, gy), fill=OL, width=14)

    # lastik: alt taraf yere yapışır, yanaklar taşar; jant ve kaporta aşağı iner
    wx, R = 500, 290
    sink = 105 * flat
    cy = gy - R + sink

    # kaporta (çamurluk)
    by = sink * 0.9
    body = (232, 72, 62, 255)
    d.rounded_rectangle((-120, 330 + by, 960, 800 + by), 150, fill=body, outline=OL, width=16)
    d.chord((wx - 345, 790 + by - 345, wx + 345, 790 + by + 345), 180, 360, fill=(52, 46, 58, 255), outline=OL, width=16)
    d.rounded_rectangle((760, 520 + by, 900, 590 + by), 30, fill=(255, 220, 90, 255), outline=OL, width=12)

    pts = []
    for i in range(120):
        a = 2 * math.pi * i / 120
        x, y = math.cos(a) * R, math.sin(a) * R
        low = max(0.0, math.sin(a))
        x *= 1 + 0.30 * flat * low ** 0.6
        pts.append((wx + x, min(gy, cy + y)))
    d.polygon(pts, fill=(48, 48, 56, 255))
    d.line(pts + pts[:2], fill=OL, width=16, joint="curve")
    ell(d, wx, cy, 180, 180, fill=(205, 212, 224, 255), outline=OL, width=14)
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        ell(d, wx + math.cos(a) * 105, cy + math.sin(a) * 105, 42, 42, fill=(120, 128, 145, 255), outline=OL, width=10)
    ell(d, wx, cy, 46, 46, fill=(150, 158, 175, 255), outline=OL, width=12)

    # basınç saati, hortumla supaba bağlı
    gx, gyy, gr = 1090, 520, 205
    hose = [(wx + 130, cy - 100), (800, cy - 190), (880, 760), (gx, 780), (gx, gyy + gr)]
    d.line(hose, fill=OL, width=44, joint="curve")
    d.line(hose, fill=(255, 190, 40, 255), width=20, joint="curve")
    ell(d, wx + 130, cy - 100, 28, 28, fill=(255, 190, 40, 255), outline=OL, width=10)
    pulse = 1 + 0.05 * math.sin(t * 40) * drop
    r = gr * pulse
    ell(d, gx, gyy, r, r, fill=(250, 246, 240, 255), outline=OL, width=18)
    box = (gx - r + 34, gyy - r + 34, gx + r - 34, gyy + r - 34)
    d.arc(box, 150, 250, fill=(230, 55, 55, 255), width=48)
    d.arc(box, 250, 290, fill=(250, 180, 40, 255), width=48)
    d.arc(box, 290, 390, fill=(60, 190, 110, 255), width=48)
    ang = math.radians(335 - 150 * drop)
    d.line((gx, gyy, gx + math.cos(ang) * 150, gyy + math.sin(ang) * 150), fill=OL, width=26)
    ell(d, gx, gyy, 32, 32, fill=OL)
    d.text((gx, gyy + 105), "PSI", font=font(58), fill=OL, anchor="mm")

    # sürücü: gözler kapalı, başparmak havada, lastiğe bakmıyor
    px, py = 1510, 650
    skin = (246, 196, 160, 255)
    coat = _mix((255, 190, 40), (50, 110, 200), cold)
    d.rounded_rectangle((px - 190, py + 130, px + 190, gy + 60), 130, fill=coat, outline=OL, width=16)
    ell(d, px, py, 165, 165, fill=skin, outline=OL, width=16)
    for ex in (px - 60, px + 60):
        d.arc((ex - 36, py - 40, ex + 36, py + 24), 200, 340, fill=OL, width=16)
        ell(d, ex + (ex - px) * 0.5, py + 40, 28, 18, fill=(240, 130, 120, 255))
    d.chord((px - 70, py + 5, px + 70, py + 105), 0, 180, fill=(150, 50, 60, 255), outline=OL, width=12)
    if cold < 0.5:                                   # yazlık saç
        d.chord((px - 168, py - 172, px + 168, py + 60), 195, 345, fill=(90, 55, 40, 255), outline=OL, width=14)
    else:                                            # bere ve atkı
        d.chord((px - 178, py - 220, px + 178, py + 90), 190, 350, fill=(225, 60, 70, 255), outline=OL, width=14)
        d.rounded_rectangle((px - 180, py - 112, px + 180, py - 50), 30, fill=WHITE, outline=OL, width=12)
        ell(d, px, py - 232, 48, 48, fill=WHITE, outline=OL, width=12)
        d.rounded_rectangle((px - 130, py + 142, px + 130, py + 222), 40, fill=(225, 60, 70, 255), outline=OL, width=14)
    # başparmak
    hx, hy = px - 180, py + 300
    d.line((px - 120, py + 340, hx, hy + 30), fill=OL, width=104)
    d.line((px - 120, py + 340, hx, hy + 30), fill=coat, width=72)
    d.rounded_rectangle((hx - 36, hy - 150, hx + 30, hy), 33, fill=skin, outline=OL, width=14)
    d.rounded_rectangle((hx - 75, hy - 50, hx + 65, hy + 70), 45, fill=skin, outline=OL, width=14)
    for k in (-10, 27):
        d.line((hx - 70, hy + k, hx - 5, hy + k), fill=OL, width=10)

    # kar taneleri
    for i in range(int(60 * cold)):
        x = (i * 397 + 60 * math.sin(t * 6 + i)) % (W - 80) + 40
        y = (i * 251 + t * 700) % (gy - 60) + 40
        ell(d, x, y, 11 + i % 3 * 4, 11 + i % 3 * 4, fill=WHITE)

    lab = "YAZIN BAKTIM" if t < 0.3 else "KIŞIN AYNI!" if t < 0.75 else "LASTİK İNDİ"
    f = font(90)
    tw = f.getlength(lab)
    col = (230, 55, 55, 255) if t >= 0.75 else OL
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 60, W / 2 + tw / 2 + 50, 210), 60, fill=(250, 246, 240, 255), outline=OL, width=14)
    d.text((W / 2, 135), lab, font=f, fill=col, anchor="mm")

    # yuvarlak köşeli pencere
    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), msk)
    ImageDraw.Draw(out).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(out)
