"""Canlı sahne: seyrek yanağa sakal yağı boca edilir; yağ akıp damlar, sakal aynı kalır, sivilce başlar."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

SKIN = (247, 205, 165, 255)
HAIR = (70, 45, 32, 255)
OIL = (246, 170, 20, 225)
OIL_L = (255, 222, 110, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return a + (b - a) * k


def _drop(d, x, y, r):
    d.polygon([(x, y - r * 2.1), (x - r * 0.93, y - r * 0.35), (x + r * 0.93, y - r * 0.35)], fill=OL)
    ell(d, x, y, r + 8, r + 8, fill=OL)
    d.polygon([(x, y - r * 1.8), (x - r * 0.8, y - r * 0.4), (x + r * 0.8, y - r * 0.4)], fill=OIL[:3] + (255,))
    ell(d, x, y, r, r, fill=OIL[:3] + (255,))
    ell(d, x - r * 0.35, y - r * 0.2, r * 0.22, r * 0.32, fill=OIL_L)


def _bottle(level):
    """dik duran şişe (ağzı yukarıda) ve onu tutan el"""
    im = Image.new("RGBA", (640, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 320
    d.rounded_rectangle((cx - 55, 60, cx + 55, 200), 20, fill=(60, 45, 50, 255), outline=OL, width=14)  # ağız
    d.rounded_rectangle((cx - 150, 170, cx + 150, 660), 80, fill=(176, 104, 40, 255), outline=OL, width=16)
    top = _mix(600, 250, level)
    d.rounded_rectangle((cx - 126, top, cx + 126, 636), 50, fill=(232, 150, 30, 255))
    d.rounded_rectangle((cx - 150, 300, cx + 150, 490), 16, fill=(250, 246, 240, 255), outline=OL, width=14)
    # etikette bıyık
    for s in (-1, 1):
        d.chord((cx + s * 55 - 65, 345, cx + s * 55 + 65, 445), 0, 180, fill=HAIR)
    ell(d, cx, 395, 26, 22, fill=HAIR)
    for k in range(3):  # parmaklar
        y = 505 + k * 58
        d.rounded_rectangle((cx - 185, y, cx + 60, y + 62), 31, fill=SKIN, outline=OL, width=12)
    return im


def sakal_yagi_sakal_cikarir_kanca(t=1.0):
    W, H = 1800, 1200
    t = min(1.0, max(0.0, t))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(190, 228, 232, 255))
    for x in range(200, W, 220):  # banyo fayansı
        d.line((x, 16, x, H - 16), fill=(166, 210, 216, 255), width=8)
    for y in range(220, H, 220):
        d.line((16, y, W - 16, y), fill=(166, 210, 216, 255), width=8)

    pour = _e((t - 0.08) / 0.2)          # şişe devrilir
    flow = _e((t - 0.22) / 0.65)         # yağ birikir
    sad = _e((t - 0.72) / 0.2)           # sonuç

    hx, hy = 690, 640
    # omuz, boyun, kafa
    d.rounded_rectangle((hx - 470, 1040, hx + 470, 1300), 140, fill=(90, 170, 110, 255), outline=OL, width=16)
    d.rectangle((hx - 130, 920, hx + 130, 1090), fill=SKIN, outline=OL, width=14)
    for s in (-1, 1):
        ell(d, hx + s * 420, hy + 20, 70, 100, fill=SKIN, outline=OL, width=14)
    ell(d, hx, hy, 420, 430, fill=SKIN, outline=OL, width=16)
    d.chord((hx - 420, hy - 430, hx + 420, hy + 110), 208, 332, fill=(40, 34, 44, 255), outline=OL, width=14)  # saç

    # yüz
    for ex in (hx - 160, hx + 130):
        ell(d, ex, hy - 90, 32, 40 - 6 * sad, fill=OL)
        ell(d, ex + 10, hy - 104, 9, 11, fill=WHITE)
        k = 22 * sad if ex < hx else -22 * sad            # iç uçlar kalkar: üzgün kaş
        d.line((ex - 65, hy - 180 + k, ex + 65, hy - 180 - k), fill=OL, width=20)
    d.arc((hx - 60, hy - 60, hx + 30, hy + 80), 20, 150, fill=OL, width=14)  # burun
    my = hy + 200
    if sad < 0.5:
        d.chord((hx - 150, my - 90, hx + 90, my + 70), 10, 170, fill=(120, 30, 45, 255), outline=OL, width=14)
    else:
        d.arc((hx - 140, my, hx + 80, my + 130), 200, 340, fill=OL, width=18)

    # yanakta yağ (yarı saydam katman)
    cx, cy = hx + 230, hy + 130
    if flow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        rx, ry = 60 + 120 * flow, 40 + 120 * flow
        ell(gd, cx, cy, rx, ry, fill=(246, 176, 30, 170))
        for dx, ln, w in ((-90, 260, 34), (0, 360, 44), (95, 210, 30)):
            k = _e((flow - 0.2) / 0.8)
            if k > 0:
                x, y0, y1 = cx + dx * min(1, rx / 150), cy + ry * 0.4, cy + ry * 0.4 + ln * k
                gd.rounded_rectangle((x - w, y0, x + w, y1), w, fill=(246, 176, 30, 200))
                ell(gd, x, y1, w * 1.25, w * 1.25, fill=(246, 176, 30, 235))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
        d.arc((cx - rx + 25, cy - ry + 25, cx + rx - 25, cy + ry - 25), 190, 250, fill=(255, 245, 190, 255), width=18)

    # seyrek sakal: sayı ve boy hiç değişmez
    for x, y, a in ((-110, -10, -8), (-20, 70, 6), (60, -30, 12), (100, 80, -10), (-70, 140, 10),
                    (30, 180, -6), (-250, 210, 8), (-330, 160, -10)):
        px, py = cx + x, cy + y
        d.line((px, py, px + a, py + 38), fill=HAIR, width=12)

    # sivilceler
    for k, (x, y, r) in enumerate(((-40, 10, 30), (90, 30, 24), (20, 120, 27))):
        p = _e((t - 0.72 - k * 0.06) / 0.14)
        if p > 0:
            ell(d, cx + x, cy + y, r * p + 6, r * p + 6, fill=(232, 74, 70, 255), outline=OL, width=7)
            ell(d, cx + x - 6 * p, cy + y - 8 * p, 7 * p, 7 * p, fill=(255, 190, 180, 255))

    # şişe: ağız ucu (tx, ty) sabit noktaya gelir
    ang = _mix(25, 128, pour)            # saat yönünün tersine derece
    tx, ty = _mix(1190, cx + 30, pour), _mix(360, 560, pour)
    b = _bottle(1 - 0.92 * flow)
    rot = b.rotate(ang, resample=Image.BICUBIC, expand=True)
    a = math.radians(ang)
    vx, vy = 0, 60 - 380                 # ağzın şişe merkezine göre yeri
    mx = rot.width / 2 + vx * math.cos(a) + vy * math.sin(a)
    my2 = rot.height / 2 - vx * math.sin(a) + vy * math.cos(a)
    ox, oy = int(tx - mx), int(ty - my2)

    # akan yağ
    s = _e((t - 0.2) / 0.1)
    if s > 0:
        end = _mix(ty, cy, s)
        w = 34 * (1 - 0.45 * _e((t - 0.85) / 0.15))
        n = 24
        pts = [(tx + 8 * math.sin(i * 0.7 + t * 25) * i / n, _mix(ty - 5, end, i / n)) for i in range(n + 1)]
        d.line(pts, fill=OL, width=int(w * 2 + 22), joint="curve")
        d.line(pts, fill=OIL[:3] + (255,), width=int(w * 2), joint="curve")
        d.line([(x - w * 0.4, y) for x, y in pts], fill=OIL_L, width=12)
        ell(d, pts[-1][0], end, w * 1.7, w * 1.1, fill=OIL[:3] + (255,), outline=OL, width=10)
        if s >= 1:  # sıçramalar
            for k, (dx, dy) in enumerate(((-150, -100), (140, -120), (190, -20))):
                ph = (t * 4 + k * 0.33) % 1
                _drop(d, cx + 40 + dx * (0.4 + ph * 0.7), cy + dy * math.sin(ph * math.pi), 17)

    # kol + şişe
    bx, by = ox + rot.width / 2, oy + rot.height / 2
    gx, gy = bx + 230 * math.sin(a) * 0.6, by + 230 * math.cos(a) * 0.6
    d.line((gx, gy, W + 80, gy + 230), fill=OL, width=166)
    d.line((gx, gy, W + 80, gy + 230), fill=SKIN, width=138)
    ell(d, gx, gy, 76, 76, fill=SKIN, outline=OL, width=14)
    im.alpha_composite(rot, (ox, oy))
    d = ImageDraw.Draw(im)

    # damlalar ve birikinti
    for k, (dx, t0) in enumerate(((0, 0.55), (-80, 0.66), (85, 0.76))):
        p = (t - t0) / 0.2
        if p > 0:
            _drop(d, cx + dx, _mix(cy + 330, 1100, _e(min(p, 1))), 26)
    pud = _e((t - 0.68) / 0.32)
    if pud > 0:
        ell(d, cx, 1125, 70 + 170 * pud, 20 + 30 * pud, fill=OIL[:3] + (255,), outline=OL, width=12)
        ell(d, cx - 60 * pud, 1112, 40 * pud, 9 * pud, fill=OIL_L)

    # etiket
    lab = "BOCA ET!" if t < 0.72 else "SAKAL AYNI"
    col = OL if t < 0.72 else (210, 40, 50, 255)
    f = font(88)
    tw = f.getlength(lab)
    lx = 1450
    d.rounded_rectangle((lx - tw / 2 - 40, 990, lx + tw / 2 + 40, 1130), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((lx, 1060), lab, font=f, fill=col, anchor="mm")

    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    # köşe dışını temizle
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return down(out)
