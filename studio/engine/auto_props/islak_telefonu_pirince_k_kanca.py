"""Canlı sahne: ıslak telefon damlayarak pirinç dolu kaseye gömülür, pirinç üstünü örter."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def islak_telefonu_pirince_k_kanca(t=1.0, mode="normal"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(206, 232, 240, 255), outline=OL, width=16)
    # mutfak tezgahı
    d.rectangle((24, 860, W - 24, H - 24), fill=(196, 150, 110, 255))
    d.line((24, 860, W - 24, 860), fill=OL, width=12)
    for x in range(120, W, 260):
        d.line((x, 870, x - 30, H - 24), fill=(176, 130, 94, 255), width=8)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, outline=OL, width=16)

    cx = 900
    rim_y = 700
    bowl_top = (cx - 480, rim_y - 50, cx + 480, rim_y + 50)
    # kase arka kısmı
    d.pieslice((cx - 480, rim_y - 280, cx + 480, rim_y + 280), 0, 180, fill=(70, 130, 220, 255), outline=OL, width=14)
    d.rounded_rectangle((cx - 380, rim_y + 120, cx - 330, rim_y + 220), 25, fill=(130, 180, 240, 255))
    ell(d, cx, rim_y, 480, 80, fill=(60, 110, 195, 255), outline=OL, width=14)
    # pirinç yüzeyi
    ell(d, cx, rim_y + 6, 440, 58, fill=(250, 244, 226, 255), outline=OL, width=8)

    # telefon: yukarıdan pirince iner
    p = _e(t / 0.7)
    tilt = 8 * (1 - p)
    top_y = 210 + 400 * p          # telefonun üst kenarı
    ph_w, ph_h = 250, 480
    ph = Image.new("RGBA", (ph_w + 80, ph_h + 80), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ph)
    pd.rounded_rectangle((40, 40, 40 + ph_w, 40 + ph_h), 44, fill=(40, 44, 60, 255), outline=OL, width=14)
    pd.rounded_rectangle((64, 90, 16 + ph_w, ph_h - 10), 20, fill=(120, 200, 240, 255))
    # ekranda çatlak/ıslak parıltı
    pd.line((90, 130, 150, 250), fill=(255, 255, 255, 200), width=10)
    ell(pd, 40 + ph_w // 2, 70, 30, 7, fill=(20, 22, 30, 255))
    ph = ph.rotate(tilt, resample=Image.BICUBIC, expand=False)
    px = cx - (ph_w + 80) // 2
    py = int(top_y - 40)
    # telefon pirinçle örtülen kısım: kase ön yüzeyinin üstünde kalan kısmı kırp
    cut = Image.new("L", im.size, 0)
    cd = ImageDraw.Draw(cut)
    cd.rectangle((0, 0, W, rim_y + 6), fill=255)
    cd.ellipse((cx - 440, rim_y + 6 - 58, cx + 440, rim_y + 6 + 58), fill=0)
    cd.ellipse((cx - 440, rim_y + 6 - 58, cx + 440, rim_y + 6 + 58), fill=0)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    layer.alpha_composite(ph, (px, py))
    # pirinç yüzeyi çizgisinden aşağısı gizlenir (gömülme)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rectangle((0, 0, W, rim_y + 20), fill=255)
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", im.size, 0), mask))
    im.alpha_composite(layer)
    d = ImageDraw.Draw(im)

    # pirinç taneleri yüzeyde (pirinç telefonu sarar)
    cover = _e((t - 0.55) / 0.45)
    for i in range(18):
        a = i / 18 * math.pi * 2
        rx = cx + math.cos(a) * (300 + 90 * ((i * 7) % 3) / 2)
        ry = rim_y + 20 + math.sin(a) * 28
        ell(d, rx, ry, 30, 12, fill=WHITE, outline=OL, width=5)
    # telefonun girdiği yerde pirinç yığını
    bump = 40 + 60 * cover
    d.chord((cx - 220, rim_y + 30 - bump, cx + 220, rim_y + 30 + bump), 180, 360, fill=(250, 244, 226, 255), outline=OL, width=8)
    for i in range(10):
        gx = cx - 190 + i * 42
        ell(d, gx, rim_y + 30 - bump * 0.35 * (1 - abs(i - 4.5) / 6), 28, 11, fill=WHITE, outline=OL, width=5)

    # su damlaları (telefondan damlıyor)
    for k in range(5):
        ph_t = (t * 1.4 + k * 0.2) % 1.0
        if t < 0.75:
            x = cx - 110 + k * 55
            y = top_y + 250 + ph_t * (rim_y - top_y - 120)
            if y < rim_y - 40 and y > 100:
                d.polygon([(x, y - 34), (x - 16, y), (x + 16, y)], fill=(70, 160, 235, 255))
                ell(d, x, y + 4, 16, 16, fill=(70, 160, 235, 255), outline=OL, width=4)

    # kabın etrafında su sıçraması
    sp = _e((t - 0.5) / 0.3) * (1 - _e((t - 0.8) / 0.2))
    if sp > 0.05:
        for sx in (-1, 1):
            x = cx + sx * (230 + 60 * sp)
            y = rim_y - 60 - 110 * sp
            ell(d, x, y, 18, 18, fill=(70, 160, 235, 255), outline=OL, width=5)

    f = font(80)
    lab = "ISLAK TELEFON" if t < 0.5 else "PİRİNÇ KASESİ"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 40, W / 2 + tw / 2 + 40, 170), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 58), lab, font=f, fill=OL)
    return down(im)
