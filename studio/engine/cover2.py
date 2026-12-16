"""Cover template v2 — punchier thumbnail, Avel unchanged.
Layout (1080x1920): radial burst bg in a bold colour, giant Avel head bottom-left with white sticker outline + drop shadow,
prop top-right with outline, 2-line headline (white + yellow, heavy stroke) inside a slanted dark band,
red 'answer tease' tag, hand-drawn arrow from tag to prop."""
import math, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

from engine import W, H, YEL, WHITE
from art import real_avel, font, OL, chip

THEMES = {
    "red": ((230, 40, 60), (150, 10, 30)),
    "blue": ((40, 120, 240), (10, 40, 130)),
    "purple": ((140, 70, 230), (60, 20, 120)),
    "green": ((30, 170, 110), (10, 80, 50)),
    "orange": ((250, 130, 30), (170, 60, 10)),
    "teal": ((20, 160, 180), (5, 70, 90)),
}


def burst_bg(theme):
    c1, c2 = THEMES[theme]
    im = Image.new("RGBA", (W, H), c2 + (255,))
    d = ImageDraw.Draw(im)
    cx, cy = W * 0.5, H * 0.55
    n = 24
    for k in range(n):
        a0 = 2 * math.pi * k / n
        a1 = a0 + math.pi / n
        R = 2600
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))],
                  fill=c1 + (255,))
    # vignette
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse((-300, 100, W + 300, H + 300), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(200))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 150))
    dark.putalpha(ImageChops.invert(v).point(lambda x: int(x * 0.6)))
    im.alpha_composite(dark)
    return im


def sticker(spr, border=18, shadow=True):
    """white outline + soft drop shadow around a sprite"""
    a = spr.getchannel("A")
    pad = border * 2 + 30
    big = Image.new("L", (spr.width + pad * 2, spr.height + pad * 2), 0)
    big.paste(a, (pad, pad))
    grown = big.filter(ImageFilter.MaxFilter(border * 2 + 1))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", big.size, (0, 0, 0, 160))
        sh.putalpha(grown.filter(ImageFilter.GaussianBlur(14)).point(lambda x: int(x * 0.6)))
        out.alpha_composite(sh, (12, 18))
    wl = Image.new("RGBA", big.size, (255, 255, 255, 255))
    wl.putalpha(grown)
    out.alpha_composite(wl)
    out.alpha_composite(spr, (pad, pad))
    return out


def headline(cv, l1, l2, y=150):
    d = ImageDraw.Draw(cv)
    band = Image.new("RGBA", (W + 200, 420), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle((0, 0, W + 200, 420), fill=(20, 18, 30, 235))
    band = band.rotate(-4, expand=True, resample=Image.BICUBIC)
    cv.alpha_composite(band, (-100 - (band.width - W - 200) // 2, y - 60))
    for i, (txt, col, base) in enumerate(((l1, WHITE, 150), (l2, YEL, 165))):
        f = font(base)
        s = min(base, int(base * 1000 / max(1, f.getlength(txt))))
        d.text((W / 2, y + 90 + i * 175), txt, font=font(s), fill=col, anchor="mm", stroke_width=14, stroke_fill=OL)


def arrow(cv, p0, p1, color=(255, 214, 10, 255)):
    d = ImageDraw.Draw(cv)
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2 + 120, (y0 + y1) / 2 - 60
    pts = [((1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1)
           for u in [i / 30 for i in range(31)]]
    d.line(pts, fill=OL, width=34, joint="curve")
    d.line(pts, fill=color, width=20, joint="curve")
    ang = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    tip = (x1, y1)
    L = 70
    a = (x1 - L * math.cos(ang - 0.5), y1 - L * math.sin(ang - 0.5))
    b = (x1 - L * math.cos(ang + 0.5), y1 - L * math.sin(ang + 0.5))
    d.polygon([tip, a, b], fill=color, outline=OL)
    d.line([tip, a, b, tip], fill=OL, width=10)


def make_cover(out, theme, l1, l2, face, prop=None, prop_xy=(780, 980), prop_scale=1.0, prop_rot=0,
               tag=None, wet=False, sick=False, extra="", arrow_on=True, badge=None):
    cv = burst_bg(theme)
    if prop is not None:
        p = prop
        if prop_scale != 1.0:
            p = p.resize((int(p.width * prop_scale), int(p.height * prop_scale)), Image.LANCZOS)
        if prop_rot:
            p = p.rotate(prop_rot, expand=True, resample=Image.BICUBIC)
        ps = sticker(p, 14)
        cv.alpha_composite(ps, (int(prop_xy[0] - ps.width / 2), int(prop_xy[1] - ps.height / 2)))
    av = real_avel(face, sick, wet, extra).crop((0, 0, 486, 640))
    av = av.resize((int(av.width * 1.9), int(av.height * 1.9)), Image.LANCZOS)
    st = sticker(av, 20)
    cv.alpha_composite(st, (-150, H - st.height + 120))
    headline(cv, l1, l2)
    if tag:
        tg = chip(tag, (225, 40, 50, 255), size=74)
        tg = tg.rotate(5, expand=True, resample=Image.BICUBIC)
        cv.alpha_composite(tg, (int(W - tg.width - 40), 1480))
        if arrow_on and prop is not None:
            arrow(cv, (W - tg.width / 2 - 20, 1470), (prop_xy[0] + 40, prop_xy[1] + 160))
    if badge:
        d = ImageDraw.Draw(cv)
        d.ellipse((W - 290, 600, W - 40, 850), fill=(255, 214, 10, 255), outline=OL, width=12)
        d.text((W - 165, 725), badge, font=font(100), fill=OL, anchor="mm")
    cv.convert("RGB").save(out, quality=95)


def make_cover_focus(out, theme, l1, l2, prop, focus=(0.5, 0.5), tag=None, face="shock", top=None, marks=True):  # [CHANGED] marks=False: kırmızı halka, "?" ve kırmızı etiket yok
    """[CHANGED] cover v3: the mistake itself is the hero. Big prop in the middle, red ring on the moment that matters
    (curiosity hotspot, never the result), animated-rig Avel reacting at the bottom, tag chip, optional top label."""
    import puppet as pp
    cv = burst_bg(theme)
    # hero prop
    if prop is not None:
        k = min(840 / prop.width, 700 / prop.height)
        p = prop.resize((int(prop.width * k), int(prop.height * k)), Image.LANCZOS)
        ps = sticker(p, 16)
        px, py = int(W / 2 + 40 - ps.width / 2), int(930 - ps.height / 2)
        cv.alpha_composite(ps, (px, py))
        # hotspot ring + '?' sticker
        if marks:
            fx = px + (ps.width - p.width) / 2 + focus[0] * p.width
            fy = py + (ps.height - p.height) / 2 + focus[1] * p.height
            d = ImageDraw.Draw(cv)
            for wdt, col in ((34, OL), (20, (235, 35, 45, 255))):
                d.ellipse((fx - 120, fy - 120, fx + 120, fy + 120), outline=col, width=wdt)
            q = chip("?", (255, 214, 10, 255), size=110)
            cv.alpha_composite(q, (int(fx - 120 - q.width), int(fy - 150)))
    # Avel reacting (hands up, shocked) bottom-left
    g = pp.gesture("shock", 0.8, 1.6) if face == "shock" else {"expr": face}
    g.pop("hop", None); g.pop("squash", None); g["expr"] = face; g["lean"] = 0
    av = pp.draw(g).crop((pp.PAD - 20, 0, pp.PAD + 506, pp.TOP + 640))
    av = av.resize((int(av.width * 1.05), int(av.height * 1.05)), Image.LANCZOS)
    st = sticker(av, 18)
    cv.alpha_composite(st, (-60, H - st.height + 80))
    headline(cv, l1, l2, y=170)
    if top:  # small label above the band
        tl = chip(top, (255, 214, 10, 255), size=56)
        cv.alpha_composite(tl, (int(W / 2 - tl.width / 2), 40))
    if tag and marks:
        tg = chip(tag, (225, 40, 50, 255), size=76).rotate(5, expand=True, resample=Image.BICUBIC)
        cv.alpha_composite(tg, (int(W - tg.width - 30), 1560))
    cv.convert("RGB").save(out, quality=95)


def make_cover_cctv(out, l1, l2, tag=None, top="SON DAKİKA", cam="KAMERA 3 · SARIYER"):
    """[CHANGED] gündem cover: the news itself is the hero — night CCTV still with a big 2D lioness (glowing eye),
    eyes in the trees, REC overlay; headline band on top, answer-tease tag at the bottom. No Avel needed."""
    import random
    from scenes import lioness
    cv = Image.new("RGBA", (W, H), (10, 14, 20, 255))
    d = ImageDraw.Draw(cv)
    # sky → ground gradient
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(12 + 10 * k), int(18 + 16 * k), int(28 + 6 * k), 255))
    # moon glow
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse((700, 640, 960, 900), fill=(200, 220, 255, 90))
    cv.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
    d.ellipse((780, 720, 880, 820), fill=(225, 235, 245, 255))
    # irregular forest (two depths)
    rt = random.Random(7)
    for depth, (base, cols) in enumerate(((1250, (22, 34, 34)), (1330, (14, 24, 24)))):
        for i in range(14):
            x = rt.uniform(-80, W + 80); rw = rt.uniform(90, 190); top_ = rt.uniform(780, 1000) + depth * 80
            c = tuple(v + rt.randint(0, 8) for v in cols) + (255,)
            d.ellipse((x - rw, top_, x + rw, base + 200), fill=c)
            d.ellipse((x - rw * 0.6, top_ - rw * 0.4, x + rw * 0.7, top_ + rw), fill=c)
    # ground + site wall
    d.rectangle((0, 1440, W, H), fill=(30, 36, 36, 255))
    d.rectangle((0, 1360, W, 1450), fill=(52, 58, 58, 255))
    for x in range(0, W, 120):
        d.line([(x, 1360), (x, 1450)], fill=(40, 46, 46, 255), width=4)
    # glowing eyes in the trees
    eg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ge = ImageDraw.Draw(eg)
    for ex, ey in ((170, 1150), (930, 1080)):
        for dx in (0, 46):
            ge.ellipse((ex + dx - 14, ey - 8, ex + dx + 14, ey + 8), fill=(255, 220, 80, 255))
    cv.alpha_composite(eg.filter(ImageFilter.GaussianBlur(10)))
    cv.alpha_composite(eg)
    # flashlight beam from a gawker's phone (bottom-right) onto the lioness
    bm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(bm).polygon([(W + 40, 1900), (W + 40, 1820), (160, 1120), (60, 1640)], fill=(255, 240, 200, 70))
    cv.alpha_composite(bm.filter(ImageFilter.GaussianBlur(40)))
    # CCTV look: cool tint, scanlines, vignette, REC + timestamp
    tint = Image.new("RGBA", (W, H), (40, 90, 70, 38)); cv.alpha_composite(tint)
    sl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
    for y in range(0, H, 6):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, 40), width=2)
    cv.alpha_composite(sl)
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse((-250, 300, W + 250, H + 200), fill=255)
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 200))
    dark.putalpha(ImageChops.invert(v.filter(ImageFilter.GaussianBlur(180))).point(lambda x: int(x * 0.7)))
    cv.alpha_composite(dark)
    # hero lioness walking on the road, with a ground shadow and a faint rim light
    li = lioness(3, S=3)
    k = 1120 / li.width
    li = li.resize((int(li.width * k), int(li.height * k)), Image.LANCZOS)
    lx, ly = -60, 1700 - li.height
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((lx + 120, 1660, lx + li.width - 60, 1730), fill=(0, 0, 0, 170))
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    rim = Image.new("RGBA", li.size, (190, 215, 255, 0)); rim.putalpha(li.getchannel("A").filter(ImageFilter.MaxFilter(9)).point(lambda a: int(a * 0.5)))
    cv.alpha_composite(rim.filter(ImageFilter.GaussianBlur(6)), (lx, ly))
    cv.alpha_composite(li, (lx, ly))
    d = ImageDraw.Draw(cv)
    d.ellipse((50, 712, 92, 754), fill=(235, 40, 50, 255))
    d.text((108, 733), "REC", font=font(52), fill=WHITE, anchor="lm", stroke_width=6, stroke_fill=OL)
    d.text((W - 50, 733), cam, font=font(40), fill=WHITE, anchor="rm", stroke_width=6, stroke_fill=OL)
    for (x, y, sx, sy) in ((40, 690, 1, 1), (W - 40, 690, -1, 1), (40, 1820, 1, -1), (W - 40, 1820, -1, -1)):  # viewfinder corners
        d.line([(x, y + sy * 70), (x, y), (x + sx * 70, y)], fill=WHITE, width=8)
    headline(cv, l1, l2, y=170)
    if top:
        tl = chip(top, (225, 40, 50, 255), size=60)
        cv.alpha_composite(tl, (int(W / 2 - tl.width / 2), 40))
    if tag:
        sz = 66
        while sz > 40 and chip(tag, (255, 214, 10, 255), fg=OL, size=sz).width > W - 100:  # [FIX] tag must fit the frame
            sz -= 2
        tg = chip(tag, (255, 214, 10, 255), fg=OL, size=sz).rotate(-3, expand=True, resample=Image.BICUBIC)
        cv.alpha_composite(tg, (int(W / 2 - tg.width / 2), 1745))
    cv.convert("RGB").save(out, quality=95)


def make_cover_still(out, bg, l1, l2, tag=None, top=None, safe34=False):
    """[CHANGED] cover over a still (e.g. a frame of a 3D clip): darkened top for the headline, red top chip, yellow tag
    safe34 ([CHANGED]): everything inside the centre 3:4 crop (y 240–1680) — TikTok's profile grid cuts top and bottom"""
    oy = 260 if safe34 else 0
    cv = bg.convert("RGBA").resize((W, H), Image.LANCZOS)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for y in range(0, 760 + oy):
        d.line([(0, y), (W, y)], fill=(8, 8, 20, int(210 * (1 - y / (760 + oy)) ** 0.8)))
    cv.alpha_composite(sh)
    headline(cv, l1, l2, y=170 + oy)
    if top:
        tl = chip(top, (225, 40, 50, 255), size=60)
        cv.alpha_composite(tl, (int(W / 2 - tl.width / 2), 40 + oy))
    if tag:
        sz = 66
        while sz > 40 and chip(tag, (255, 214, 10, 255), fg=OL, size=sz).width > W - 100:
            sz -= 2
        tg = chip(tag, (255, 214, 10, 255), fg=OL, size=sz).rotate(-3, expand=True, resample=Image.BICUBIC)
        cv.alpha_composite(tg, (int(W / 2 - tg.width / 2), 1520 if safe34 else 1745))
    cv.convert("RGB").save(out, quality=95)
