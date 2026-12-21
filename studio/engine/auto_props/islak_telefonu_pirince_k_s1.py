"""Canlı sahne: ıslak telefon pirinç kasesine batırılır, pirinç suyu çekmez — damlalar telefonda kalır, kırmızı çarpı çıkar."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def islak_telefonu_pirince_k_s1(t=1.0, mode="pirinc"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(206, 232, 240, 255), outline=OL, width=16)
    for x in range(24, W - 24, 150):  # banyo fayansı
        d.line((x, 24, x, 640), fill=(184, 214, 226, 255), width=6)
    for y in range(24, 640, 150):
        d.line((24, y, W - 24, y), fill=(184, 214, 226, 255), width=6)
    d.rectangle((24, 640, W - 24, H - 24), fill=(226, 196, 150, 255))
    d.line((24, 640, W - 24, 640), fill=OL, width=12)

    cx = 900
    drop = _e(t / 0.4)            # 0–0.4: telefon kaseye iner
    stay = _e((t - 0.4) / 0.3)    # 0.4–0.7: pirinç çekmeye çalışır, su yerinde
    bad = _e((t - 0.7) / 0.3)     # 0.7–1: kırmızı çarpı
    by = 680
    top = 70 + 270 * drop
    pw, ph = 300, 560
    d.rounded_rectangle((cx - pw / 2, top, cx + pw / 2, top + ph), 50, fill=(60, 70, 90, 255), outline=OL, width=16)
    d.rounded_rectangle((cx - pw / 2 + 28, top + 60, cx + pw / 2 - 28, top + ph - 60), 22, fill=(150, 210, 240, 255))
    for (dx, dy, r) in ((-60, 90, 34), (50, 200, 42), (-30, 320, 30)):  # telefondaki su
        ell(d, cx + dx, top + 60 + dy, r, r * 1.1, fill=(60, 150, 235, 255), outline=OL, width=6)

    # kase (ön yarım daire telefonu örter)
    d.pieslice((cx - 470, by - 330, cx + 470, by + 330), 0, 180, fill=(238, 120, 80, 255), outline=OL, width=16)
    d.arc((cx - 380, by - 250, cx + 380, by + 250), 30, 150, fill=(255, 210, 120, 255), width=18)
    ell(d, cx, by, 470, 70, fill=(250, 246, 232, 255), outline=OL, width=12)  # pirinç yüzeyi
    d.rectangle((cx - 470, by - 8, cx + 470, by + 8), fill=(250, 246, 232, 255))
    # telefon yüzeyin üstünde kalan kısım
    seeds = [(-340, 4), (-250, 22), (-150, -2), (-60, 24), (40, 4), (140, 22), (240, -4), (330, 14), (-200, -18), (0, -22), (200, -18)]
    for i, (sx, sy) in enumerate(seeds):
        a = math.radians((i * 37) % 60 - 30)
        ex, ey = cx + sx, by + sy
        pts = []
        for q in range(12):
            c, s = math.cos(q / 12 * 2 * math.pi), math.sin(q / 12 * 2 * math.pi)
            pts.append((ex + math.cos(a) * 34 * c - math.sin(a) * 14 * s, ey + math.sin(a) * 34 * c + math.cos(a) * 14 * s))
        d.polygon(pts, fill=(255, 252, 240, 255), outline=OL)

    if stay > 0:  # pirincin çekme denemesi
        a = int(230 * stay)
        for ox in (-250, 250):
            sg = -1 if ox < 0 else 1
            d.line((cx + ox, by - 40, cx + ox + sg * 50, by - 40 - 200 * stay), fill=(120, 120, 130, a), width=12)
        ell(d, cx - 420, 280, 60, 60, fill=(250, 246, 232, 255), outline=OL, width=8)
        d.text((cx - 420, 280), "?", font=font(80), fill=OL, anchor="mm")

    if bad > 0:
        s = 150 * bad
        px, py = cx + 440, 330
        ell(d, px, py, s + 20, s + 20, fill=(255, 255, 255, 255), outline=OL, width=14)
        d.line((px - s * 0.6, py - s * 0.6, px + s * 0.6, py + s * 0.6), fill=(225, 50, 60, 255), width=32)
        d.line((px - s * 0.6, py + s * 0.6, px + s * 0.6, py - s * 0.6), fill=(225, 50, 60, 255), width=32)

    f = font(80)
    lab = "ISLAK TELEFON" if t < 0.4 else "SU ÇEKİLMİYOR" if t < 0.7 else "KANIT YOK"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 1010, W / 2 + tw / 2 + 40, 1140), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2, 1075), lab, font=f, fill=OL, anchor="mm")
    return down(im)
