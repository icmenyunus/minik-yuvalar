"""Canlı sahne: yolda dönen lastik ısınıp kızarır, basınç saati yükselir; sıcakken okunan 2,3 aslında soğukta 2,0'dır."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font

W, H = 1800, 1200
CREAM, RED, GREEN, BLUE = (250, 246, 240, 255), (232, 64, 56, 255), (60, 185, 110, 255), (40, 120, 225, 255)


def _e(x):  # ease in-out
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)) + (255,)


def _pill(d, cx, cy, text, size, col, edge=OL):
    f = font(size)
    tw = f.getlength(text)
    d.rounded_rectangle((cx - tw / 2 - 50, cy - 72, cx + tw / 2 + 50, cy + 72), 62, fill=CREAM, outline=edge, width=14)
    d.text((cx, cy), text, font=f, fill=col, anchor="mm")


def kisin_lastik_basinci_ken_s3(t=1.0):
    heat = _e((t - 0.08) / 0.60)                             # ısınma ve basınç artışı
    p = min(1.0, max(0.0, t / 0.72))
    roll = 1 - (1 - p) ** 1.6                                # sona doğru yavaşlayıp durur
    speed = math.sin(p * math.pi) ** 0.5 if 0 < p < 1 else 0.0
    end = _e((t - 0.74) / 0.18)

    im = Image.new("RGBA", (W, H), _mix((178, 218, 242), (255, 218, 170), heat))
    d = ImageDraw.Draw(im)
    gy = 1040
    d.rectangle((0, gy, W, H), fill=(105, 105, 118, 255))
    d.line((0, gy, W, gy), fill=OL, width=14)
    for k in range(-1, 8):                                   # akan yol çizgileri
        x = k * 300 - (roll * 2400) % 300
        d.rounded_rectangle((x, 1100, x + 150, 1132), 14, fill=WHITE)

    # lastik
    R, cx = 330, 500
    cy = gy - R
    ell(d, cx, cy, R, R, fill=_mix((52, 52, 64), (215, 62, 45), heat), outline=OL, width=18)
    turn = roll * 22
    for k in range(16):                                      # diş izleri
        a = turn + k * math.pi / 8
        d.line((cx + (R - 58) * math.cos(a), cy + (R - 58) * math.sin(a),
                cx + (R - 18) * math.cos(a), cy + (R - 18) * math.sin(a)), fill=OL, width=20)
    ell(d, cx, cy, 210, 210, fill=(205, 212, 224, 255), outline=OL, width=16)
    for k in range(5):
        a = turn + k * 2 * math.pi / 5 - math.pi / 2
        ell(d, cx + 122 * math.cos(a), cy + 122 * math.sin(a), 48, 48, fill=(110, 118, 138, 255), outline=OL, width=10)
    ell(d, cx, cy, 48, 48, fill=(150, 158, 175, 255), outline=OL, width=12)

    if speed > 0.1:                                          # hız çizgileri
        for y, ln in ((560, 100), (710, 130), (860, 90)):
            d.line((140 - ln * speed, y, 140, y), fill=OL, width=16)

    if heat > 0.08:                                          # yükselen sıcaklık dalgaları
        for i, x in enumerate((cx - 190, cx, cx + 190)):
            base = cy - R - 20 + abs(x - cx) * 0.35
            hh = 120 * min(1.0, heat * 1.5)
            pts = [(x + 24 * math.sin(j / 3 + t * 20 + i), base - j * hh / 18) for j in range(19)]
            d.line(pts, fill=OL, width=36, joint="curve")
            d.line(pts, fill=(255, 130, 40, 255), width=18, joint="curve")

    # basınç saati: soğuk 2,0 → sıcak 2,3
    gx, gcy, gr = 1320, 590, 320

    def ang(v):
        return math.radians(150 + (v - 1.8) / 0.7 * 240)

    if end > 0:                                              # ölçüm hortumu (lastikten saate uzar)
        hose = [(cx, cy), (720, 920), (930, 990), (1130, 950), (gx - 80, gcy + gr - 20)]
        seg = end * (len(hose) - 1)
        i = min(len(hose) - 2, int(seg))
        (x0, y0), (x1, y1) = hose[i], hose[i + 1]
        pts = hose[:i + 1] + [(x0 + (x1 - x0) * (seg - i), y0 + (y1 - y0) * (seg - i))]
        d.line(pts, fill=OL, width=46, joint="curve")
        d.line(pts, fill=(255, 198, 50, 255), width=22, joint="curve")
        ell(d, cx, cy, 34, 34, fill=(255, 198, 50, 255), outline=OL, width=12)

    ell(d, gx, gcy, gr, gr, fill=CREAM, outline=OL, width=24)
    box = (gx - gr + 40, gcy - gr + 40, gx + gr - 40, gcy + gr - 40)
    d.arc(box, 150, math.degrees(ang(2.2)), fill=RED, width=46)
    d.arc(box, math.degrees(ang(2.2)), 390, fill=GREEN, width=46)
    for k in range(8):
        a = ang(1.8 + k * 0.1)
        d.line((gx + 225 * math.cos(a), gcy + 225 * math.sin(a), gx + 275 * math.cos(a), gcy + 275 * math.sin(a)), fill=OL, width=14)
    bar = 2.0 + 0.3 * heat

    if end > 0:                                              # gerçek (soğuk) değer: kesik mavi ibre
        a = ang(2.0)
        L = 250 * end
        for s in range(0, int(L), 52):
            d.line((gx + s * math.cos(a), gcy + s * math.sin(a),
                    gx + min(L, s + 32) * math.cos(a), gcy + min(L, s + 32) * math.sin(a)), fill=BLUE, width=30)

    a = ang(bar)
    d.line((gx, gcy, gx + 245 * math.cos(a), gcy + 245 * math.sin(a)), fill=OL, width=34)
    ell(d, gx, gcy, 46, 46, fill=OL)
    d.text((gx, gcy + 150), f"{bar:.1f}".replace(".", ","), font=font(130), fill=OL, anchor="mm")

    if end > 0.4:
        _pill(d, gx, 1040, "GERÇEK: 2,0", 88, BLUE, BLUE)

    lab, col = (("YOLA ÇIKTIN", OL) if t < 0.22 else ("LASTİK ISINIYOR", RED) if t < 0.5
                else ("BASINÇ YÜKSELİYOR", RED) if t < 0.78 else ("RAKAM KANDIRIYOR!", RED))
    _pill(d, W / 2, 130, lab, 90, col)

    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, 0), msk)
    ImageDraw.Draw(out).rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)
    return down(out)
