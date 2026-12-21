"""Canlı sahne: telefonun içi (devre kartı) — ıslakken şarjda kısa devre kıvılcımı çıkar, sonra bakır yollar paslanır."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def islak_telefonu_pirince_k_s3(t=1.0, mode="sarj"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(60, 74, 100, 255), outline=OL, width=16)
    # devre kartı
    d.rounded_rectangle((120, 260, W - 120, H - 110), 40, fill=(50, 170, 110, 255), outline=OL, width=14)
    gold = (232, 190, 70, 255)
    for y in (400, 560, 720, 880):  # bakır yollar
        d.line((200, y, W - 200, y), fill=gold, width=22)
    for x in (360, 700, 1100, 1440):
        d.line((x, 330, x, H - 180), fill=gold, width=18)
    for (x, y) in ((360, 400), (700, 560), (1100, 720), (1440, 880), (700, 880), (1100, 400)):
        ell(d, x, y, 30, 30, fill=gold, outline=OL, width=8)
    # çip
    d.rounded_rectangle((760, 470, 1040, 650), 24, fill=(40, 44, 58, 255), outline=OL, width=12)
    ell(d, 800, 510, 12, 12, fill=(200, 200, 210, 255))
    # kablo (şarj) sol üstten
    d.line((0, 180, 360, 180, 360, 330), fill=OL, width=44, joint="curve")
    d.line((0, 180, 360, 180, 360, 330), fill=(240, 240, 245, 255), width=24, joint="curve")
    # su damlaları (0–0.3 düşer, sonra birikir)
    fall = _e(t / 0.3)
    for i, x in enumerate((620, 900, 1250)):
        y = 120 + (560 + (i % 2) * 180 - 120) * fall
        r = 40 - 6 * i
        d.polygon([(x, y - r * 1.8), (x - r * 0.85, y - r * 0.3), (x + r * 0.85, y - r * 0.3)], fill=(70, 160, 235, 255))
        ell(d, x, y, r, r, fill=(70, 160, 235, 255), outline=OL, width=8)
    pud = _e((t - 0.15) / 0.2)
    if pud > 0:
        for (x, y, rx, ry) in ((620, 560, 150, 55), (1250, 560, 150, 55), (900, 740, 190, 62)):
            ell(d, x, y, rx * pud, ry * pud, fill=(120, 195, 245, 255), outline=OL, width=8)
    # kıvılcım
    sp = _e((t - 0.33) / 0.1) * (1 - _e((t - 0.62) / 0.1))
    if sp > 0.02:
        for (cx, cy, s) in ((900, 740, 1.0), (620, 560, 0.7), (1250, 560, 0.7)):
            ss = s * (0.5 + 0.7 * sp)
            pts = [(cx - 90 * ss, cy - 150 * ss), (cx + 20 * ss, cy - 40 * ss), (cx - 30 * ss, cy - 20 * ss), (cx + 100 * ss, cy + 130 * ss)]
            d.line(pts, fill=OL, width=34, joint="curve")
            d.line(pts, fill=(255, 225, 60, 255), width=16, joint="curve")
            for a in range(6):
                an = a * math.pi / 3 + 0.4
                d.line((cx + math.cos(an) * 90 * ss, cy + math.sin(an) * 90 * ss,
                        cx + math.cos(an) * 150 * ss, cy + math.sin(an) * 150 * ss), fill=(255, 150, 40, 255), width=10)
    # pas
    rust = _e((t - 0.62) / 0.38)
    if rust > 0:
        for (x, y, r) in ((620, 560, 70), (900, 740, 90), (1250, 560, 70), (360, 400, 50), (1100, 720, 60), (700, 880, 55), (1440, 880, 50)):
            rr = r * rust
            ell(d, x, y, rr, rr * 0.85, fill=(176, 90, 40, 255), outline=OL, width=8)
            ell(d, x - rr * 0.25, y - rr * 0.2, rr * 0.4, rr * 0.3, fill=(214, 128, 60, 255))
        for y in (560, 720):
            d.line((300, y, 300 + 1200 * rust, y), fill=(150, 80, 40, 255), width=14)
    f = font(80)
    lab = "KISA DEVRE" if t < 0.62 else "PASLANMA"
    tw = f.getlength(lab)
    cx = W / 2 + 200
    d.rounded_rectangle((cx - tw / 2 - 40, 40, cx + tw / 2 + 40, 170), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((cx, 105), lab, font=f, fill=OL, anchor="mm")
    return down(im)
