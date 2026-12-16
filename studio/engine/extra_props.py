"""Extra props lifted from V5 / V7."""
import math
from PIL import Image, ImageDraw
from art import OL, WHITE, ell, down, font


def headphones(broken=False):
    Wd, Hd = 700, 640
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (150, 150, 160, 255) if broken else (230, 60, 90, 255)
    d.arc((90, 40, 610, 560), 180, 360, fill=OL, width=70)
    d.arc((90, 40, 610, 560), 180, 360, fill=col, width=46)
    for x in (60, 480):
        d.rounded_rectangle((x, 280, x + 160, 560), 60, fill=col, outline=OL, width=14)
        d.rounded_rectangle((x + 30, 320, x + 130, 520), 40, fill=(40, 40, 50, 255))
    if broken:
        d.line((350, 40, 330, 120, 370, 170, 340, 240), fill=OL, width=14)
        d.line((540, 300, 570, 380, 530, 430), fill=OL, width=10)
    return down(im)


def phone_batt(pct=50, plugged=True, stop=False):
    PW, PH = 640, 1240
    im = Image.new("RGBA", (PW, PH + (260 if plugged else 0)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, PW, PH), 90, fill=OL)
    d.rounded_rectangle((22, 22, PW - 22, PH - 22), 72, fill=(24, 28, 44, 255))
    d.rounded_rectangle((PW / 2 - 90, 40, PW / 2 + 90, 84), 22, fill=OL)
    bx0, by0, bx1, by1 = 170, 300, 470, 900
    d.rounded_rectangle((bx0, by0, bx1, by1), 40, outline=WHITE, width=16)
    d.rounded_rectangle((260, 260, 380, 300), 12, fill=WHITE)
    col = (60, 200, 100, 255) if pct > 20 else (230, 60, 60, 255)
    top = by1 - 20 - (by1 - by0 - 40) * pct / 100
    if pct > 0:
        d.rounded_rectangle((bx0 + 20, top, bx1 - 20, by1 - 20), 24, fill=col)
    d.text((PW / 2, 1010), f"%{pct}", font=font(110), fill=WHITE, anchor="mm")
    if stop:
        d.text((PW / 2, 1130), "şarj durdu", font=font(50), fill=(160, 230, 170, 255), anchor="mm")
    if plugged:
        d.rounded_rectangle((PW / 2 - 40, PH - 10, PW / 2 + 40, PH + 70), 10, fill=(220, 220, 225, 255), outline=OL, width=8)
        d.line((PW / 2, PH + 70, PW / 2, PH + 260), fill=(235, 235, 240, 255), width=26)
    return down(im)


def traffic_light(state="red", arrow=False):
    """vertical 3-lamp signal; state: red/yellow/green; arrow: green right-arrow lamp beside it"""
    Wd, Hd = 520 if arrow else 300, 760
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 580, 1380), 80, fill=(40, 40, 50, 255), outline=OL, width=16)
    d.rectangle((260, 1380, 340, 1500), fill=(60, 60, 70, 255), outline=OL, width=12)
    cols = {"red": (235, 50, 50, 255), "yellow": (255, 200, 30, 255), "green": (50, 200, 90, 255)}
    for k, name in enumerate(("red", "yellow", "green")):
        cy = 250 + k * 440
        on = name == state
        ell(d, 300, cy, 170, 170, fill=cols[name] if on else (80, 80, 90, 255), outline=OL, width=14)
        if on:
            ell(d, 250, cy - 60, 40, 30, fill=(255, 255, 255, 140))
    if arrow:
        d.rounded_rectangle((640, 900, 1020, 1280), 60, fill=(40, 40, 50, 255), outline=OL, width=16)
        g = (50, 200, 90, 255)
        d.polygon([(700, 1050), (860, 1050), (860, 960), (980, 1090), (860, 1220), (860, 1130), (700, 1130)], fill=g, outline=OL)
    return down(im)


def rice_bowl():
    Wd, Hd = 560, 420
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ell(d, 560, 330, 480, 160, fill=(250, 250, 245, 255), outline=OL, width=14)
    import random as _r
    rr = _r.Random(3)
    for _ in range(160):
        x = rr.uniform(140, 980); y = rr.uniform(220, 420)
        if ((x - 560) / 470) ** 2 + ((y - 330) / 150) ** 2 < 1:
            d.ellipse((x - 14, y - 7, x + 14, y + 7), fill=(225, 222, 210, 255))
    d.chord((80, 0, 1040, 820), 0, 180, fill=(90, 150, 220, 255), outline=OL, width=14)
    d.line((90, 410, 1030, 410), fill=OL, width=14)
    return down(im)


def tire(text="MAX 51 PSI"):
    """side view of a tyre with a rim and the max-pressure marking along the sidewall"""
    S = 1100
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    ell(d, c, c, 520, 520, fill=(34, 34, 40, 255), outline=OL, width=18)
    for k in range(36):  # tread blocks on the outer edge
        a = 2 * math.pi * k / 36
        x0, y0 = c + 470 * math.cos(a), c + 470 * math.sin(a)
        x1, y1 = c + 515 * math.cos(a + 0.05), c + 515 * math.sin(a + 0.05)
        d.line((x0, y0, x1, y1), fill=(70, 70, 80, 255), width=26)
    ell(d, c, c, 330, 330, fill=(200, 205, 215, 255), outline=OL, width=16)
    ell(d, c, c, 250, 250, fill=(165, 170, 185, 255), outline=OL, width=10)
    for k in range(5):  # spokes
        a = 2 * math.pi * k / 5 - math.pi / 2
        d.line((c + 70 * math.cos(a), c + 70 * math.sin(a), c + 245 * math.cos(a), c + 245 * math.sin(a)), fill=OL, width=44)
        d.line((c + 70 * math.cos(a), c + 70 * math.sin(a), c + 240 * math.cos(a), c + 240 * math.sin(a)), fill=(215, 220, 230, 255), width=26)
    ell(d, c, c, 70, 70, fill=(120, 125, 140, 255), outline=OL, width=10)
    # sidewall text along the lower arc, bright so it reads at phone size
    f = font(74)
    total = sum(f.getlength(ch) for ch in text) * 1.08
    r = 400
    ang = math.pi / 2 + (total / r) / 2
    for ch in text:
        w = f.getlength(ch) * 1.08
        ang -= (w / 2) / r
        g = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((60, 60), ch, font=f, fill=(255, 214, 10, 255), anchor="mm")
        g = g.rotate(-math.degrees(ang - math.pi / 2), resample=Image.BICUBIC)
        im.alpha_composite(g, (int(c + r * math.cos(ang) - 60), int(c + r * math.sin(ang) - 60)))
        ang -= (w / 2) / r
    return down(im)


def tire_label(front="2.3", rear="2.2"):
    """door-pillar tyre pressure sticker"""
    Wd, Hd = 760, 480
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, Hd * 2 - 10), 50, fill=(250, 250, 245, 255), outline=OL, width=16)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, 230), 50, fill=(40, 120, 220, 255), outline=OL, width=16)
    d.rectangle((26, 150, Wd * 2 - 26, 230), fill=(40, 120, 220, 255))
    d.line((10, 230, Wd * 2 - 10, 230), fill=OL, width=16)
    d.text((Wd, 125), "LASTİK BASINCI", font=font(96), fill=(255, 255, 255, 255), anchor="mm")
    for i, (lab, val) in enumerate((("ÖN", front), ("ARKA", rear))):
        y = 420 + i * 270
        d.text((120, y), lab, font=font(110), fill=OL, anchor="lm")
        d.rounded_rectangle((760, y - 100, 1420, y + 100), 40, fill=(255, 214, 10, 255), outline=OL, width=12)
        d.text((1090, y), f"{val} BAR", font=font(110), fill=OL, anchor="mm")
    return down(im)


def pressure_gauge(val=2.6, label="BAR"):
    """round tyre-pressure dial, 0–4 bar"""
    S = 900
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    ell(d, c, c, 420, 420, fill=(60, 64, 76, 255), outline=OL, width=18)
    ell(d, c, c, 360, 360, fill=(250, 250, 245, 255), outline=OL, width=12)
    a0, a1 = math.radians(135), math.radians(405)  # 270° sweep
    for k in range(0, 41):
        a = a0 + (a1 - a0) * k / 40
        big = k % 10 == 0
        r0 = 290 if big else 320
        d.line((c + r0 * math.cos(a), c + r0 * math.sin(a), c + 350 * math.cos(a), c + 350 * math.sin(a)), fill=OL, width=14 if big else 6)
        if big:
            d.text((c + 235 * math.cos(a), c + 235 * math.sin(a)), str(k // 10), font=font(80), fill=OL, anchor="mm")
    a = a0 + (a1 - a0) * max(0, min(4, val)) / 4
    d.line((c, c, c + 300 * math.cos(a), c + 300 * math.sin(a)), fill=(225, 50, 60, 255), width=26)
    ell(d, c, c, 44, 44, fill=OL)
    d.text((c, c + 120), label, font=font(70), fill=OL, anchor="mm")
    return down(im)


def cell_tower():
    """lattice phone mast with three antenna panels and signal arcs"""
    Wd, Hd = 640, 900
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, top, bot = Wd, 330, 1740
    lx0, rx0, lx1, rx1 = cx - 70, cx + 70, cx - 300, cx + 300
    gray, dark = (190, 196, 210, 255), (120, 126, 140, 255)
    d.polygon([(lx0, top), (rx0, top), (rx1, bot), (lx1, bot)], outline=OL, width=0)
    for side in ((lx0, lx1), (rx0, rx1)):
        d.line((side[0], top, side[1], bot), fill=OL, width=34)
        d.line((side[0], top, side[1], bot), fill=gray, width=18)
    n = 7
    for k in range(n + 1):  # cross bracing
        y = top + (bot - top) * k / n
        f = (y - top) / (bot - top)
        xl, xr = lx0 + (lx1 - lx0) * f, rx0 + (rx1 - rx0) * f
        d.line((xl, y, xr, y), fill=OL, width=22); d.line((xl, y, xr, y), fill=dark, width=10)
        if k < n:
            y2 = top + (bot - top) * (k + 1) / n; f2 = (y2 - top) / (bot - top)
            xl2, xr2 = lx0 + (lx1 - lx0) * f2, rx0 + (rx1 - rx0) * f2
            d.line((xl, y, xr2, y2), fill=dark, width=8); d.line((xr, y, xl2, y2), fill=dark, width=8)
    for k, x in enumerate((cx - 190, cx, cx + 190)):  # antenna panels
        d.rounded_rectangle((x - 50, top - 230, x + 50, top + 40), 20, fill=(245, 245, 250, 255), outline=OL, width=14)
    d.rectangle((cx - 230, top + 30, cx + 230, top + 60), fill=OL)
    for r in (290, 380, 470):  # signal arcs, outside the antenna panels
        for a0 in (-28, 152):
            box = (cx - r, top - 100 - r, cx + r, top - 100 + r)
            d.arc(box, a0, a0 + 56, fill=OL, width=34)
            d.arc(box, a0 + 3, a0 + 53, fill=(255, 214, 10, 255), width=18)
    return down(im)


def razor():
    """cartridge razor, head up"""
    Wd, Hd = 460, 900
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = Wd
    d.rounded_rectangle((cx - 70, 520, cx + 70, 1740), 70, fill=(40, 120, 220, 255), outline=OL, width=16)  # handle
    for y in range(900, 1600, 70):  # grip ribs
        d.rounded_rectangle((cx - 50, y, cx + 50, y + 28), 14, fill=(30, 90, 170, 255))
    d.polygon([(cx - 60, 560), (cx + 60, 560), (cx + 30, 420), (cx - 30, 420)], fill=(200, 205, 215, 255), outline=OL)  # neck
    d.rounded_rectangle((cx - 380, 160, cx + 380, 440), 60, fill=(235, 238, 245, 255), outline=OL, width=16)  # head
    for k in range(3):  # blades
        y = 230 + k * 60
        d.rectangle((cx - 330, y, cx + 330, y + 22), fill=(150, 156, 170, 255), outline=OL, width=6)
    d.rounded_rectangle((cx - 330, 175, cx + 330, 210), 16, fill=(90, 200, 160, 255), outline=OL, width=6)  # lube strip
    return down(im)


def hair_diagram(mode="root"):
    """mode='root': skin cross-section, razor line above the skin, root untouched
       mode='tips': natural tapered tip vs. blunt shaved tip"""
    Wd, Hd = 760, 620
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, Hd * 2 - 10), 60, fill=(250, 246, 240, 255), outline=OL, width=16)
    hair = (40, 30, 30, 255)
    if mode == "root":
        d.rectangle((26, 620, Wd * 2 - 26, 1214), fill=(240, 190, 160, 255))  # skin
        d.line((26, 620, Wd * 2 - 26, 620), fill=OL, width=14)
        for x in (420, 760, 1100):
            d.polygon([(x - 18, 620), (x + 18, 620), (x + 26, 920), (x - 26, 920)], fill=hair)  # hair inside skin
            ell(d, x, 960, 60, 70, fill=(200, 80, 90, 255), outline=OL, width=10)  # root
            d.rectangle((x - 18, 300, x + 18, 620), fill=hair)  # visible hair
        d.line((60, 570, Wd * 2 - 60, 570), fill=(225, 50, 60, 255), width=16)  # razor cut line
        f = font(92); tw = f.getlength("JİLET BURAYI KESER")
        d.rounded_rectangle((Wd - tw / 2 - 30, 400, Wd + tw / 2 + 30, 530), 30, fill=(255, 255, 255, 255), outline=(225, 50, 60, 255), width=8)
        d.text((Wd, 465), "JİLET BURAYI KESER", font=f, fill=(225, 50, 60, 255), anchor="mm")
        d.text((Wd, 1150), "KÖK: DOKUNULMAZ", font=font(88), fill=OL, anchor="mm")
    else:
        d.line((Wd, 60, Wd, Hd * 2 - 60), fill=(200, 196, 190, 255), width=8)
        # natural tapered hair
        d.polygon([(380, 1050), (440, 1050), (412, 260)], fill=hair)
        d.text((410, 1150), "DOĞAL UÇ", font=font(96), fill=OL, anchor="mm")
        # blunt cut hair
        d.rectangle((1080, 600, 1140, 1050), fill=hair)
        d.line((1040, 600, 1180, 600), fill=(225, 50, 60, 255), width=12)
        d.text((1110, 1150), "KESİLMİŞ UÇ", font=font(96), fill=OL, anchor="mm")
    return down(im)


def horoscope_card(sign="BOĞA", lines=("Bu hafta enerjin yüksek.", "Bazen yalnız kalmak istersin.", "İçinde keşfedilmemiş", "bir potansiyel var."), stamp_text=""):
    """magazine-style horoscope card: sign header with stars, generic reading lines"""
    Wd, Hd = 720, (760 if stamp_text else 560)
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, Hd * 2 - 10), 60, fill=(252, 248, 238, 255), outline=OL, width=16)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, 330), 60, fill=(120, 60, 200, 255), outline=OL, width=16)
    d.rectangle((26, 250, Wd * 2 - 26, 330), fill=(120, 60, 200, 255)); d.line((10, 330, Wd * 2 - 10, 330), fill=OL, width=16)
    for (x, y, r) in ((140, 110, 34), (1290, 90, 26), (1230, 250, 18), (220, 260, 20)):  # stars
        pts = [(x + (r if k % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5),
                y + (r if k % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
        d.polygon(pts, fill=(255, 214, 10, 255))
    d.text((Wd, 175), sign + " BURCU", font=font(120), fill=(255, 255, 255, 255), anchor="mm")
    f = font(78)
    for i, ln in enumerate(lines):
        s = 78
        while font(s).getlength(ln) > Wd * 2 - 160 and s > 40:
            s -= 4
        d.text((Wd, 470 + i * 150), ln, font=font(s), fill=OL, anchor="mm")
    if stamp_text:
        tw = font(110).getlength(stamp_text)
        g = Image.new("RGBA", (int(tw) + 120, 220), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.rounded_rectangle((8, 8, g.width - 8, 212), 40, fill=(225, 50, 60, 255), outline=OL, width=14)
        gd.text((g.width / 2, 110), stamp_text, font=font(110), fill=(255, 255, 255, 255), anchor="mm")
        g = g.rotate(-10, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(g, (int(Wd - g.width / 2), int(Hd * 2 - g.height - 40)))
    return down(im)


def bull_head(angry=True):
    """front view cartoon bull head: curved horns, ears, muzzle with nose ring, steam when angry"""
    S = 1200
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fur, dark, muz = (120, 72, 46, 255), (86, 50, 32, 255), (226, 170, 150, 255)
    horn = (245, 236, 210, 255)

    def horn_path(sgn):
        p0, p1, p2 = (600 + sgn * 230, 330), (600 + sgn * 470, 330), (600 + sgn * 430, 110)
        return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                 (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1], 62 * (1 - u) + 10) for u in [k / 40 for k in range(41)]]
    for sgn in (-1, 1):  # horns: outline pass then fill pass
        for x, y, r in horn_path(sgn):
            ell(d, x, y, r + 8, r + 8, fill=OL)
        for x, y, r in horn_path(sgn):
            ell(d, x, y, r, r, fill=horn)
    for sgn in (-1, 1):  # ears
        ell(d, 600 + sgn * 380, 440, 120, 60, fill=fur, outline=OL, width=14)
        ell(d, 600 + sgn * 385, 440, 70, 30, fill=muz)
    d.rounded_rectangle((300, 230, 900, 900), 260, fill=fur, outline=OL, width=16)  # head
    d.polygon([(520, 240), (600, 330), (680, 240)], fill=dark)  # forelock tuft
    for sgn in (-1, 1):  # eyes + brows
        ex = 600 + sgn * 150
        ell(d, ex, 530, 62, 62, fill=(255, 255, 255, 255), outline=OL, width=12)
        ell(d, ex - sgn * 10, 540, 26, 26, fill=OL)
        if angry:  # inner end low = angry
            d.line((ex - sgn * 80, 480, ex + sgn * 80, 420), fill=OL, width=28)
    ell(d, 600, 790, 250, 170, fill=muz, outline=OL, width=16)  # muzzle
    for sgn in (-1, 1):
        ell(d, 600 + sgn * 100, 780, 42, 56, fill=(120, 60, 60, 255), outline=OL, width=10)
    d.arc((510, 800, 690, 970), 20, 160, fill=OL, width=34)  # nose ring
    d.arc((510, 800, 690, 970), 22, 158, fill=(250, 210, 60, 255), width=20)
    if angry:  # steam blowing sideways out of the nostrils
        for sgn in (-1, 1):
            for k, r in enumerate((40, 32, 24)):
                ell(d, 600 + sgn * (300 + k * 75), 740 - k * 30, r, r, fill=(255, 255, 255, 235), outline=OL, width=8)
    return down(im)


def cape(color=(220, 40, 50)):
    """matador's cloth hanging from a stick"""
    Wd, Hd = 760, 620
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 90, 1460, 140), 25, fill=(150, 100, 60, 255), outline=OL, width=12)  # stick
    c = tuple(color) + (255,)
    pts = [(120, 140), (1400, 140), (1420, 600), (1300, 900), (1150, 1080), (900, 1180), (600, 1150), (330, 1050), (160, 860), (100, 500)]
    d.polygon(pts, fill=c, outline=OL, width=16)
    shade = tuple(max(0, v - 50) for v in color) + (255,)
    for x in (480, 820, 1150):  # folds
        d.line((x, 160, x - 60, 1080), fill=shade, width=22)
    return down(im)


def vision_compare():
    """same red cloth: what you see vs what a bull sees (dichromatic, dull)"""
    Wd, Hd = 900, 560
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, Hd * 2 - 10), 60, fill=(250, 246, 240, 255), outline=OL, width=16)
    d.line((Wd, 60, Wd, Hd * 2 - 60), fill=(200, 196, 190, 255), width=10)
    # [FIX] grammatical labels ("SEN GÖRÜYOR" was wrong); shrink to fit each half
    for i, (lab, col) in enumerate((("SENİN GÖRDÜĞÜN", (220, 40, 50)), ("BOĞANIN GÖRDÜĞÜ", (128, 120, 92)))):
        x0 = 120 + i * Wd
        d.rounded_rectangle((x0, 140, x0 + Wd - 240, 760), 50, fill=col + (255,), outline=OL, width=14)
        size = 92
        while font(size).getlength(lab) > Wd - 120 and size > 50:
            size -= 4
        d.text((x0 + (Wd - 240) / 2, 900), lab, font=font(size), fill=OL, anchor="mm")
    return down(im)


def speaker_phone(level=3):
    """phone blasting music: notes + sound waves on both sides"""
    Wd, Hd = 760, 760
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = Wd, Hd
    d.rounded_rectangle((cx - 230, cy - 460, cx + 230, cy + 460), 70, fill=(30, 30, 40, 255), outline=OL, width=16)
    d.rounded_rectangle((cx - 195, cy - 400, cx + 195, cy + 400), 40, fill=(90, 60, 200, 255))
    # big music note on screen
    ell(d, cx - 70, cy + 140, 70, 54, fill=(255, 255, 255, 255))
    ell(d, cx + 110, cy + 90, 70, 54, fill=(255, 255, 255, 255))
    d.rectangle((cx - 10, cy - 210, cx + 12, cy + 140), fill=(255, 255, 255, 255))
    d.rectangle((cx + 168, cy - 260, cx + 190, cy + 90), fill=(255, 255, 255, 255))
    d.polygon([(cx - 10, cy - 210), (cx + 190, cy - 260), (cx + 190, cy - 190), (cx - 10, cy - 140)], fill=(255, 255, 255, 255))
    d.rounded_rectangle((cx - 150, cy + 270, cx + 150, cy + 320), 25, fill=(255, 214, 10, 255))  # volume bar full
    for k in range(level):  # sound waves
        r = 300 + k * 110
        for a0 in (-35, 145):
            d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 70, fill=OL, width=40)
            d.arc((cx - r, cy - r, cx + r, cy + r), a0 + 2, a0 + 68, fill=(255, 214, 10, 255), width=24)
    return down(im)


def elevator(people=True, arrow=False):
    """elevator with open doors; optional people silhouettes inside and an 'out first' arrow"""
    Wd, Hd = 720, 880
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, Wd * 2 - 40, Hd * 2 - 40), 40, fill=(170, 176, 190, 255), outline=OL, width=16)  # frame
    d.rectangle((200, 300, Wd * 2 - 200, Hd * 2 - 40), fill=(245, 225, 170, 255), outline=OL, width=14)  # lit cabin
    d.rectangle((90, 300, 200, Hd * 2 - 40), fill=(205, 210, 222, 255), outline=OL, width=12)  # open door panels
    d.rectangle((Wd * 2 - 200, 300, Wd * 2 - 90, Hd * 2 - 40), fill=(205, 210, 222, 255), outline=OL, width=12)
    d.rounded_rectangle((Wd - 150, 110, Wd + 150, 230), 30, fill=(30, 30, 40, 255), outline=OL, width=10)  # floor display
    d.text((Wd, 170), "3", font=font(100), fill=(255, 90, 90, 255), anchor="mm")
    if people:
        for x, c in ((Wd - 270, (70, 110, 200, 255)), (Wd, (200, 90, 90, 255)), (Wd + 270, (60, 150, 110, 255))):
            d.rounded_rectangle((x - 115, 960, x + 115, Hd * 2 - 50), 80, fill=c, outline=OL, width=12)  # body behind head
            ell(d, x, 860, 80, 80, fill=(235, 190, 150, 255), outline=OL, width=12)
    if arrow:  # big "out first" arrow pointing toward viewer/down
        g = (255, 214, 10, 255)
        d.polygon([(Wd - 120, 1180), (Wd + 120, 1180), (Wd + 120, 1420), (Wd + 230, 1420), (Wd, 1640), (Wd - 230, 1420), (Wd - 120, 1420)], fill=g, outline=OL, width=14)
    return down(im)


def coffee_cup(shapes=True):
    """Turkish coffee cup seen from above: grounds (telve) with a heart, a bird and a road visible"""
    S = 1200
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    ell(d, c, c + 40, 560, 500, fill=(250, 250, 248, 255), outline=OL, width=16)  # saucer
    ell(d, c, c + 40, 470, 410, fill=(225, 225, 220, 255))
    ell(d, c, c, 400, 400, fill=(255, 255, 255, 255), outline=OL, width=16)  # cup rim
    ell(d, c, c, 350, 350, fill=(110, 70, 45, 255))  # grounds
    for (x, y, r) in ((-200, -120, 60), (150, 160, 70), (-120, 200, 50), (210, -150, 45), (0, -250, 40)):
        ell(d, c + x, c + y, r, r * 0.7, fill=(80, 50, 30, 255))  # darker blotches
    if shapes:
        light = (200, 160, 120, 255)
        hx, hy = c - 120, c - 40  # heart
        ell(d, hx - 45, hy - 20, 55, 55, fill=light); ell(d, hx + 45, hy - 20, 55, 55, fill=light)
        d.polygon([(hx - 98, hy), (hx + 98, hy), (hx, hy + 120)], fill=light)
        bx, by = c + 140, c - 80  # bird
        d.line((bx - 110, by, bx, by + 50, bx + 110, by), fill=light, width=26, joint="curve")
        d.line((c - 220, c + 220, c - 60, c + 120, c + 120, c + 200, c + 260, c + 100), fill=light, width=22, joint="curve")  # road
    d.arc((c + 330, c - 120, c + 520, c + 120), -80, 80, fill=OL, width=50)  # handle
    d.arc((c + 330, c - 120, c + 520, c + 120), -78, 78, fill=(255, 255, 255, 255), width=28)
    return down(im)


def pareidolia():
    """faces where there are none: a wall socket that looks surprised + a cloud with a face"""
    Wd, Hd = 900, 450
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 140, 760, 860), 90, fill=(250, 250, 245, 255), outline=OL, width=16)  # socket plate
    ell(d, 400, 500, 260, 260, fill=(230, 230, 225, 255), outline=OL, width=12)
    ell(d, 310, 450, 40, 40, fill=OL); ell(d, 490, 450, 40, 40, fill=OL)  # "eyes"
    ell(d, 400, 600, 50, 70, fill=OL)  # "mouth"
    cx, cy = 1320, 500  # cloud
    for (x, y, r) in ((-230, 40, 170), (-60, -80, 220), (150, -20, 200), (290, 70, 150), (40, 110, 190)):
        ell(d, cx + x, cy + y, r + 12, r + 12, fill=OL)
    for (x, y, r) in ((-230, 40, 170), (-60, -80, 220), (150, -20, 200), (290, 70, 150), (40, 110, 190)):
        ell(d, cx + x, cy + y, r, r, fill=(255, 255, 255, 255))
    ell(d, cx - 90, cy - 20, 30, 34, fill=(120, 140, 170, 255)); ell(d, cx + 110, cy - 20, 30, 34, fill=(120, 140, 170, 255))
    d.arc((cx - 110, cy - 10, cx + 130, cy + 150), 20, 160, fill=(120, 140, 170, 255), width=20)
    return down(im)


def fortune_phone(price="49,99 ₺"):
    """paid fortune-telling app screen"""
    Wd, Hd = 520, 900
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 20, Wd * 2 - 40, Hd * 2 - 20), 90, fill=(30, 30, 40, 255), outline=OL, width=16)
    d.rounded_rectangle((80, 90, Wd * 2 - 80, Hd * 2 - 90), 60, fill=(250, 244, 230, 255))
    d.rounded_rectangle((80, 90, Wd * 2 - 80, 330), 60, fill=(120, 60, 200, 255)); d.rectangle((80, 260, Wd * 2 - 80, 330), fill=(120, 60, 200, 255))
    d.text((Wd, 210), "KAHVE FALI", font=font(110), fill=(255, 255, 255, 255), anchor="mm")
    cup = coffee_cup().resize((560, 560), Image.LANCZOS)
    im.alpha_composite(cup, (Wd - 280, 380))
    for i, ln in enumerate(("Yolun görünüyor…", "Biri seni düşünüyor…")):
        d.text((Wd, 1020 + i * 110), ln, font=font(70), fill=OL, anchor="mm")
    d.rounded_rectangle((170, 1340, Wd * 2 - 170, 1540), 60, fill=(40, 170, 90, 255), outline=OL, width=12)
    d.text((Wd, 1440), "ÖDE " + price, font=font(92), fill=(255, 255, 255, 255), anchor="mm")
    return down(im)


def creatine_tub(label="KREATİN", sub="MONOHİDRAT"):  # [CHANGED] sub line is configurable (protein → WHEY)
    """supplement tub with a scoop"""
    Wd, Hd = 600, 760
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((180, 120, 1020, 300), 50, fill=(30, 30, 40, 255), outline=OL, width=16)  # lid
    for x in range(230, 1000, 60):
        d.line((x, 140, x, 280), fill=(60, 60, 75, 255), width=14)
    d.rounded_rectangle((150, 280, 1050, 1440), 90, fill=(245, 245, 250, 255), outline=OL, width=16)  # body
    d.rectangle((166, 560, 1034, 1100), fill=(40, 120, 220, 255))  # label band
    d.line((150, 560, 1050, 560), fill=OL, width=12); d.line((150, 1100, 1050, 1100), fill=OL, width=12)
    size = 150
    while font(size).getlength(label) > 780 and size > 70:
        size -= 6
    d.text((Wd, 760), label, font=font(size), fill=(255, 255, 255, 255), anchor="mm")
    if sub:
        d.text((Wd, 940), sub, font=font(80), fill=(255, 214, 10, 255), anchor="mm")
    d.text((Wd, 1270), "300 g", font=font(90), fill=OL, anchor="mm")
    return down(im)


def study_card(title="ARAŞTIRMA", lines=("…",), verdict="", verdict_ok=True):
    """research paper card: header, a few lines, optional verdict pill"""
    Wd = 720
    n = len(lines[:3])
    vy = 370 + n * 140 + 40  # verdict top, right under the lines
    Hd = (vy + (220 if verdict else 0) + 40) // 2
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, Hd * 2 - 10), 50, fill=(252, 250, 244, 255), outline=OL, width=16)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, 250), 50, fill=(40, 60, 90, 255), outline=OL, width=16)
    d.rectangle((26, 180, Wd * 2 - 26, 250), fill=(40, 60, 90, 255)); d.line((10, 250, Wd * 2 - 10, 250), fill=OL, width=16)
    s = 100
    while font(s).getlength(title) > Wd * 2 - 140 and s > 50:
        s -= 4
    d.text((Wd, 135), title, font=font(s), fill=(255, 255, 255, 255), anchor="mm")
    for i, ln in enumerate(lines[:3]):
        s = 96
        while font(s).getlength(ln) > Wd * 2 - 180 and s > 40:
            s -= 4
        ell(d, 110, 370 + i * 140, 16, 16, fill=OL)
        d.text((150, 370 + i * 140), ln, font=font(s), fill=OL, anchor="lm")
    if verdict:
        col = (40, 170, 90, 255) if verdict_ok else (225, 50, 60, 255)
        tw = font(90).getlength(verdict)
        d.rounded_rectangle((Wd - tw / 2 - 50, vy, Wd + tw / 2 + 50, vy + 180), 60, fill=col, outline=OL, width=12)
        d.text((Wd, vy + 90), verdict, font=font(90), fill=(255, 255, 255, 255), anchor="mm")
    return down(im)


def windshield(ice=True, water=False, crack=False):
    """[CHANGED] car seen from the front: frozen windscreen, optional kettle pouring hot water, optional crack"""
    import random
    rnd = random.Random(7)
    Wd, Hd = 900, 760
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = (200, 40, 40, 255)
    # body + wheels + lights
    for x in (300, 1500):
        d.rounded_rectangle((x - 110, 1180, x + 110, 1450), 50, fill=(40, 40, 50, 255), outline=OL, width=16)
    d.rounded_rectangle((120, 820, 1680, 1300), 120, fill=body, outline=OL, width=18)
    d.polygon([(330, 840), (1470, 840), (1330, 330), (470, 330)], fill=body, outline=OL)
    d.line([(330, 840), (470, 330), (1330, 330), (1470, 840)], fill=OL, width=18, joint="curve")
    for x in (330, 1470):
        ell(d, x, 1000, 110, 70, fill=(255, 236, 150, 255), outline=OL, width=14)
    d.rounded_rectangle((640, 1060, 1160, 1180), 30, fill=(60, 60, 70, 255), outline=OL, width=12)  # grille
    # glass
    g = [(400, 800), (1400, 800), (1280, 380), (520, 380)]
    d.polygon(g, fill=(170, 215, 245, 255))
    if ice:
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.polygon(g, fill=(236, 246, 255, 235))
        for _ in range(70):  # frost crystals
            x, y = rnd.randint(540, 1260), rnd.randint(400, 780)
            r = rnd.randint(14, 34)
            for a in range(0, 180, 60):
                ra = math.radians(a)
                od.line((x - r * math.cos(ra), y - r * math.sin(ra), x + r * math.cos(ra), y + r * math.sin(ra)), fill=(150, 200, 235, 255), width=5)
        im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
    d.line(g + [g[0]], fill=OL, width=18, joint="curve")
    if crack:
        cx, cy = 980, 560
        ell(d, cx, cy, 16, 16, fill=OL)
        for a in (10, 75, 140, 200, 260, 320):
            pts, x, y = [(cx, cy)], cx, cy
            for k in range(3):
                ra = math.radians(a + rnd.randint(-18, 18))
                x = min(1250, max(550, x + 62 * math.cos(ra)))
                y = min(770, max(410, y + 62 * math.sin(ra)))
                pts.append((x, y))
            d.line(pts, fill=OL, width=9, joint="curve")
    # wipers
    for x0 in (560, 960):
        d.line((x0, 790, x0 + 300, 740), fill=OL, width=22)
    if water:
        # kettle tilted over the glass + steaming stream
        kx, ky = 1300, 150
        d.polygon([(kx - 40, ky + 60), (kx - 210, ky + 150), (kx - 225, ky + 120), (kx - 60, ky + 20)], fill=(210, 215, 225, 255), outline=OL)
        d.rounded_rectangle((kx - 80, ky - 110, kx + 200, ky + 150), 70, fill=(225, 228, 236, 255), outline=OL, width=16)
        d.arc((kx + 120, ky - 90, kx + 300, ky + 110), 270, 90, fill=OL, width=26)
        d.rounded_rectangle((kx - 20, ky - 150, kx + 140, ky - 100), 20, fill=(60, 60, 70, 255), outline=OL, width=10)
        stream = [(kx - 220, ky + 135), (kx - 250, ky + 260), (kx - 300, ky + 420), (kx - 330, ky + 560)]
        d.line(stream, fill=(120, 190, 255, 255), width=46, joint="curve")
        d.line(stream, fill=(200, 235, 255, 255), width=18, joint="curve")
        for sx, sy in ((kx - 380, ky + 300), (kx - 210, ky + 380), (kx - 420, ky + 470)):  # steam
            d.arc((sx - 30, sy - 60, sx + 30, sy), 90, 270, fill=(255, 255, 255, 255), width=12)
            d.arc((sx - 30, sy - 120, sx + 30, sy - 60), 270, 90, fill=(255, 255, 255, 255), width=12)
    return down(im)


def toothbrush():
    """[CHANGED] toothbrush, head up, a blob of paste on the bristles"""
    Wd, Hd = 400, 900
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = Wd + 120
    d.rounded_rectangle((cx - 60, 560, cx + 60, 1760), 60, fill=(40, 170, 220, 255), outline=OL, width=16)  # handle
    d.rounded_rectangle((cx - 34, 1300, cx + 34, 1640), 34, fill=(255, 255, 255, 120))  # grip shine
    d.rounded_rectangle((cx - 90, 260, cx + 90, 620), 50, fill=(40, 170, 220, 255), outline=OL, width=16)  # head
    for k in range(5):  # bristle rows
        y = 300 + k * 62
        d.rounded_rectangle((cx - 190, y, cx - 86, y + 46), 16, fill=(245, 248, 252, 255), outline=OL, width=8)
    for (x, y, r) in ((cx - 270, 330, 80), (cx - 290, 440, 90), (cx - 255, 535, 70), (cx - 340, 385, 52)):  # paste blob
        ell(d, x, y, r, r * 0.9, fill=(255, 255, 255, 255), outline=OL, width=10)
    for (x, y, r) in ((cx - 270, 330, 66), (cx - 290, 440, 76), (cx - 255, 535, 56), (cx - 340, 385, 38)):
        ell(d, x, y, r, r * 0.9, fill=(255, 255, 255, 255))
    for (x, y) in ((cx - 280, 360), (cx - 295, 470)):  # mint stripes
        d.arc((x - 70, y - 40, x + 70, y + 40), 200, 340, fill=(80, 200, 140, 255), width=14)
    return down(im)


def _tooth(d, x, y, s=1.0, fill=(255, 255, 255, 255)):
    """molar silhouette centred at x, crown top at y (one closed outline)"""
    P = [(-150, 80), (-142, 22), (-100, 0), (-48, 14), (0, 30), (48, 14), (100, 0), (142, 22), (150, 80), (142, 190), (118, 255),
         (104, 390), (84, 420), (60, 400), (34, 292), (0, 270), (-34, 292), (-60, 400), (-84, 420), (-104, 390), (-118, 255), (-142, 190)]
    pts = [(x + px * s * 1.45, y + py * s * 1.45) for px, py in P]
    d.polygon(pts, fill=fill, outline=OL, width=16)


def tooth_diagram(mode="rinse"):
    """[CHANGED] mode='rinse': spit only (fluoride stays) vs. rinse with water (fluoride washed away)
       mode='foam': foam on the tooth = paste still working"""
    Wd, Hd = 760, 620
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, Hd * 2 - 10), 60, fill=(250, 246, 240, 255), outline=OL, width=16)
    green, blue = (60, 190, 120, 255), (70, 160, 235, 255)
    import random
    rnd = random.Random(7)
    if mode == "rinse":
        d.line((Wd, 60, Wd, Hd * 2 - 60), fill=(200, 196, 190, 255), width=8)
        for cx, n, water in ((Wd * 0.5, 26, False), (Wd * 1.5, 5, True)):
            _tooth(d, cx, 200)
            for _ in range(n):  # fluoride specks on the crown
                fx, fy = cx + rnd.uniform(-170, 170), 250 + rnd.uniform(0, 200)
                ell(d, fx, fy, 16, 16, fill=green, outline=OL, width=5)
            if water:
                for (wx, wy) in ((cx - 270, 200), (cx + 270, 260), (cx - 270, 560), (cx + 270, 620), (cx + 10, 130)):
                    d.polygon([(wx, wy - 46), (wx - 30, wy + 10), (wx + 30, wy + 10)], fill=blue)
                    ell(d, wx, wy + 14, 31, 31, fill=blue, outline=OL, width=6)
        d.text((Wd * 0.5, 1040), "TÜKÜRÜNCE", font=font(84), fill=OL, anchor="mm")
        d.text((Wd * 1.5, 1040), "ÇALKALAYINCA", font=font(84), fill=OL, anchor="mm")
        d.text((Wd * 0.5, 940), "FLOR KALIR", font=font(64), fill=green, anchor="mm")
        d.text((Wd * 1.5, 940), "FLOR GİDER", font=font(64), fill=(225, 50, 60, 255), anchor="mm")
    else:
        _tooth(d, Wd, 230, 1.2)
        for _ in range(14):
            fx, fy = Wd + rnd.uniform(-180, 180), 300 + rnd.uniform(0, 220)
            ell(d, fx, fy, 15, 15, fill=green, outline=OL, width=5)
        for _ in range(24):  # foam bubbles on top of the crown
            fx, fy, r = Wd + rnd.uniform(-230, 230), 220 + rnd.uniform(-60, 90), rnd.uniform(26, 58)
            ell(d, fx, fy, r, r, fill=(255, 255, 255, 255), outline=(170, 200, 220, 255), width=6)
        d.text((Wd, 1050), "KÖPÜK = FLOR ÇALIŞIYO", font=font(84), fill=OL, anchor="mm")
    return down(im)


def _card(Wd=760, Hd=620):
    im = Image.new("RGBA", (Wd * 2, Hd * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, Wd * 2 - 10, Hd * 2 - 10), 60, fill=(250, 246, 240, 255), outline=OL, width=16)
    return im, d


_COAT, _COAT_D, _BELT, _RED, _GRN = (230, 90, 60, 255), (190, 60, 40, 255), (60, 60, 70, 255), (225, 50, 60, 255), (60, 190, 120, 255)


def _puffer(d, x, y, w, h, squash=1.0):
    """puffy coat torso: stacked quilted rolls (squash <1 = flattened)"""
    n = 4; rh = h / n
    for k in range(n):
        yy = y + k * rh
        d.rounded_rectangle((x - w / 2 - 18 * squash, yy, x + w / 2 + 18 * squash, yy + rh + 6), int(rh / 2), fill=_COAT, outline=OL, width=12)
    d.line((x, y + 10, x, y + h - 6), fill=_COAT_D, width=10)  # zip


def puffer_jacket():
    """[CHANGED] kalın şişme mont, üstünden çapraz emniyet kemeri geçiyo"""
    im = Image.new("RGBA", (900, 1300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ell(d, 450, 170, 120, 70, fill=_COAT_D, outline=OL, width=12)  # collar
    _puffer(d, 450, 200, 520, 860)
    for sx in (-1, 1):  # sleeves
        d.rounded_rectangle((450 + sx * 300 - 80, 260, 450 + sx * 300 + 80, 980), 80, fill=_COAT, outline=OL, width=12)
    d.polygon([(250, 230), (330, 210), (700, 1010), (620, 1040)], fill=_BELT, outline=OL)  # diagonal belt over the coat
    d.rounded_rectangle((600, 960, 720, 1060), 20, fill=(200, 205, 215, 255), outline=OL, width=10)  # buckle
    return down(im)


def belt_diagram(mode="squash"):
    """[CHANGED] mont + kemer şemaları. mode='squash': mont hava dolu → kazada ezilir; 'gap': kemerle vücut arasında boşluk;
       'test': montlu sıkı / mont çıkınca aynı ayarda gevşek"""
    im, d = _card()
    W2, H2 = im.size
    if mode == "squash":
        d.line((W2 / 2, 60, W2 / 2, H2 - 60), fill=(200, 196, 190, 255), width=8)
        _puffer(d, W2 * 0.25, 160, 300, 640)
        for (bx, by) in ((W2 * 0.2, 300), (W2 * 0.3, 460), (W2 * 0.22, 620), (W2 * 0.31, 250)):  # air
            ell(d, bx, by, 26, 26, fill=(200, 230, 255, 255), outline=(90, 150, 210, 255), width=6)
        _puffer(d, W2 * 0.75, 440, 300, 360, squash=0.4)
        d.polygon([(W2 * 0.75 - 40, 200), (W2 * 0.75 + 40, 200), (W2 * 0.75 + 40, 300), (W2 * 0.75 + 90, 300),
                   (W2 * 0.75, 400), (W2 * 0.75 - 90, 300), (W2 * 0.75 - 40, 300)], fill=_RED, outline=OL)  # crash force arrow
        d.text((W2 * 0.25, 920), "HAVA DOLU", font=font(70), fill=(90, 150, 210, 255), anchor="mm")
        d.text((W2 * 0.75, 920), "EZİLİR", font=font(70), fill=_RED, anchor="mm")
        d.text((W2 * 0.25, 1030), "MONT", font=font(92), fill=OL, anchor="mm")
        d.text((W2 * 0.75, 1030), "KAZA ANI", font=font(92), fill=OL, anchor="mm")
    elif mode == "gap":
        # side view: seat back, body, coat layer, belt far away
        d.rounded_rectangle((200, 150, 330, 980), 50, fill=(90, 100, 120, 255), outline=OL, width=12)  # seat
        d.rounded_rectangle((340, 250, 620, 960), 120, fill=(240, 190, 160, 255), outline=OL, width=12)  # body
        d.rounded_rectangle((620, 280, 900, 930), 120, fill=(255, 210, 200, 160), outline=_RED, width=10)  # crushed coat space
        d.line((960, 200, 960, 1000), fill=_BELT, width=40)  # belt
        d.line((640, 600, 940, 600), fill=_RED, width=12)
        d.polygon([(640, 600), (680, 575), (680, 625)], fill=_RED); d.polygon([(940, 600), (900, 575), (900, 625)], fill=_RED)
        d.text((790, 200), "BOŞLUK", font=font(72), fill=_RED, anchor="mm")
        d.text((1080, 600), "KEMER", font=font(76), fill=OL, anchor="lm")
        d.text((470, 1000), "VÜCUT", font=font(76), fill=OL, anchor="mm")
        d.text((1150, 1000), "GÖRÜNMEZ", font=font(76), fill=_RED, anchor="mm")
    else:  # test
        d.line((W2 / 2, 60, W2 / 2, H2 - 60), fill=(200, 196, 190, 255), width=8)
        for cx, coat in ((W2 * 0.25, True), (W2 * 0.75, False)):
            ell(d, cx, 230, 90, 95, fill=(240, 190, 160, 255), outline=OL, width=12)  # head
            if coat:
                _puffer(d, cx, 340, 300, 460)
            else:
                d.rounded_rectangle((cx - 120, 340, cx + 120, 800), 80, fill=(90, 160, 220, 255), outline=OL, width=12)
            off = 0 if coat else 70
            for sx in (-1, 1):  # harness straps
                d.line((cx + sx * 100 - sx * (0 if coat else -off), 330, cx + sx * 80 - sx * (0 if coat else -off), 800), fill=_BELT, width=30)
            if not coat:
                for sx in (-1, 1):
                    d.line((cx + sx * 125, 560, cx + sx * 175, 560), fill=_RED, width=10)
        d.text((W2 * 0.25, 910), "SIKI", font=font(70), fill=_GRN, anchor="mm")
        d.text((W2 * 0.75, 910), "GEVŞEK", font=font(70), fill=_RED, anchor="mm")
        d.text((W2 * 0.25, 1030), "MONTLU", font=font(88), fill=OL, anchor="mm")
        d.text((W2 * 0.75, 1030), "MONTSUZ", font=font(88), fill=OL, anchor="mm")
    return down(im)


def brake_pedal(pump=True):
    """[CHANGED] fren pedalı + ayak; pump=True pompalama çizgileri"""
    im = Image.new("RGBA", (900, 1300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line((450, 80, 450, 700), fill=(120, 125, 135, 255), width=40)  # arm
    d.line((450, 80, 450, 700), fill=OL, width=6)
    d.rounded_rectangle((250, 680, 650, 900), 50, fill=(70, 72, 80, 255), outline=OL, width=14)  # pad
    for y in (730, 790, 850):
        d.line((290, y, 610, y), fill=(110, 112, 120, 255), width=12)
    d.rounded_rectangle((300, 880, 760, 1060), 70, fill=(40, 40, 50, 255), outline=OL, width=14)  # shoe
    d.rounded_rectangle((540, 900, 820, 1250), 60, fill=(40, 40, 50, 255), outline=OL, width=14)  # leg
    if pump:
        for k, y in enumerate((560, 640, 720)):
            d.arc((90 - k * 20, y - 60, 230 - k * 20, y + 60), 120, 240, fill=_RED, width=14)
        d.text((150, 470), "TAK", font=font(70), fill=_RED, anchor="mm")
    return down(im)


def abs_diagram(mode="hold"):
    """[CHANGED] ABS şemaları. 'hold': sabit bas → teker döner, pedal titrer; 'lock': pompala → teker kilitlenir, kayar;
       'steer': ABS'de direksiyon dinler ama duruş mesafesi uzar"""
    im, d = _card()
    W2, H2 = im.size
    ice = (215, 238, 250, 255)
    if mode in ("hold", "lock"):
        d.rounded_rectangle((40, 760, W2 - 40, 900), 30, fill=ice)  # ice road
        cx, cy = W2 / 2, 520
        ell(d, cx, cy, 230, 230, fill=(40, 40, 48, 255), outline=OL, width=14)
        ell(d, cx, cy, 110, 110, fill=(190, 195, 205, 255), outline=OL, width=10)
        for k in range(5):
            import math as _m
            a = k * 2 * _m.pi / 5
            d.line((cx, cy, cx + 100 * _m.cos(a), cy + 100 * _m.sin(a)), fill=OL, width=10)
        if mode == "hold":
            d.arc((cx - 320, cy - 320, cx + 320, cy + 320), 200, 330, fill=_GRN, width=22)
            d.polygon([(cx + 270, cy - 200), (cx + 330, cy - 120), (cx + 220, cy - 120)], fill=_GRN)
            d.text((W2 / 2, 140), "SABİT BAS", font=font(92), fill=OL, anchor="mm")
            d.text((W2 / 2, 980), "TEKER DÖNER", font=font(80), fill=_GRN, anchor="mm")
            d.text((W2 / 2, 1080), "PEDAL TİTRER = NORMAL", font=font(64), fill=(200, 130, 20, 255), anchor="mm")
        else:
            d.rounded_rectangle((cx - 70, cy - 40, cx + 70, cy + 70), 16, fill=(255, 214, 10, 255), outline=OL, width=10)  # lock
            d.arc((cx - 50, cy - 110, cx + 50, cy - 10), 180, 360, fill=OL, width=16)
            for k in range(3):
                d.line((cx - 500 + k * 40, 830, cx - 280 + k * 40, 830), fill=(120, 170, 210, 255), width=10)  # skid
            d.text((W2 / 2, 140), "POMPALARSAN", font=font(92), fill=OL, anchor="mm")
            d.text((W2 / 2, 980), "TEKER KİLİTLENİR", font=font(80), fill=_RED, anchor="mm")
            d.text((W2 / 2, 1080), "ARABA KAYAR", font=font(64), fill=_RED, anchor="mm")
    else:  # steer (top-down)
        d.rounded_rectangle((40, 120, W2 - 40, 1000), 40, fill=ice)
        d.rounded_rectangle((W2 / 2 - 90, 160, W2 / 2 + 90, 300), 20, fill=(255, 150, 40, 255), outline=OL, width=12)  # obstacle
        d.text((W2 / 2, 230), "!", font=font(100), fill=OL, anchor="mm")
        d.line([(W2 / 2, 880), (W2 / 2 + 40, 700), (W2 / 2 + 250, 480), (W2 / 2 + 280, 200)], fill=_GRN, width=18, joint="curve")
        d.rounded_rectangle((W2 / 2 - 70, 820, W2 / 2 + 70, 1000), 30, fill=(225, 60, 60, 255), outline=OL, width=12)  # car
        d.line((160, 300, 160, 900), fill=OL, width=8)
        d.line((130, 300, 190, 300), fill=OL, width=8); d.line((130, 900, 190, 900), fill=OL, width=8)
        d.text((W2 / 2 + 330, 700), "DİREKSİYON", font=font(64), fill=_GRN, anchor="mm")
        d.text((W2 / 2 + 330, 780), "DİNLER", font=font(64), fill=_GRN, anchor="mm")
        d.text((W2 / 2, 1040), "MESAFE UZAR", font=font(88), fill=_RED, anchor="mm")
    return down(im)
