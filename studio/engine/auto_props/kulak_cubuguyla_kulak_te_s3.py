"""Canlı sahne: kulak kanalı kesiti — çubukla itilen kir tıkaç olur, dolgunluk ve çınlama başlar, dışarıdan gelen ses zayıflar."""
import math
from PIL import Image, ImageDraw
from art import OL, ell, down, font


def _e(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def kulak_cubuguyla_kulak_te_s3(t=1.0, mode="normal"):
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 60, fill=(206, 232, 244, 255), outline=OL, width=16)
    top, bot = 480, 840
    cy = (top + bot) // 2
    d.rounded_rectangle((24, 400, W - 24, 920), 40, fill=(246, 196, 160, 255))
    d.rectangle((24, top, 1380, bot), fill=(255, 226, 205, 255))
    d.line((24, top, 1380, top), fill=OL, width=14)
    d.line((24, bot, 1380, bot), fill=OL, width=14)
    swab = _e(t / 0.3) * (1 - _e((t - 0.3) / 0.12))   # çubuk girer, çıkar
    plug = _e((t - 0.15) / 0.25)
    full = _e((t - 0.42) / 0.25)
    ring = _e((t - 0.55) / 0.2)
    snd = _e((t - 0.68) / 0.3)
    drum = (250, 214, 196, 255)
    ell(d, 1410, cy, 70, 215, fill=drum, outline=OL, width=14)
    wax, wax2 = (226, 156, 40, 255), (246, 190, 70, 255)
    px = 1000 + 20 * plug
    if plug > 0:
        ell(d, px, cy, 40 + 130 * plug, 20 + 160 * plug, fill=wax, outline=OL, width=12)
        ell(d, px - 40 * plug, cy - 50 * plug, 12 + 22 * plug, 16 + 40 * plug, fill=wax2)
    # dolgunluk: duvarlara baskı okları
    if full > 0:
        for x in (820, 1000, 1180):
            for s in (-1, 1):
                y0 = (top - 70 * full) if s < 0 else (bot + 70 * full)
                y1 = top + 4 if s < 0 else bot - 4
                d.line((x, y0, x, y1 - s * 30), fill=(225, 50, 60, 255), width=14)
                d.polygon([(x - 26, y1 - s * 50), (x + 26, y1 - s * 50), (x, y1)], fill=(225, 50, 60, 255))
    # çubuk
    if swab > 0.01:
        sx = 60 + 780 * swab
        d.rounded_rectangle((sx - 700, cy - 22, sx, cy + 22), 22, fill=(250, 250, 252, 255), outline=OL, width=12)
        ell(d, sx - 4, cy, 44, 36, fill=(255, 255, 255, 255), outline=OL, width=12)
    # dışarıdan gelen ses dalgaları (tıkaca varınca zayıflar)
    if snd > 0:
        for k in range(3):
            x = 120 + 200 * k + 60 * snd
            d.arc((x - 80, cy - 110, x + 80, cy + 110), -55, 55, fill=(60, 120, 230, 255), width=16)
        for k in range(2):
            x = 640 + 100 * k
            d.arc((x - 50, cy - 70, x + 50, cy + 70), -55, 55, fill=(60, 120, 230, 90), width=10)
    # çınlama: zarın arkasında zikzak
    if ring > 0:
        for off in (-110, 0, 110):
            pts = [(1500 + i * 28 * ring, cy + off + (22 if i % 2 else -22) * ring) for i in range(6)]
            d.line(pts, fill=(160, 60, 200, 255), width=14, joint="curve")
    f = font(78)
    lab = "ÇUBUK İTTİ" if t < 0.25 else "TIKAÇ OLDU" if t < 0.42 else "DOLGUNLUK" if t < 0.68 else "ÇINLAMA, AZ DUYMA"
    tw = f.getlength(lab)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, 90, W / 2 + tw / 2 + 40, 220), 60, fill=(250, 246, 240, 255), outline=OL, width=12)
    d.text((W / 2 - tw / 2, 112), lab, font=f, fill=OL)
    return down(im)
