import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from art import (real_avel, virus, snowflake, thought_bubble, bus, tumbleweed, rain_cloud, paper_plane,
                 chip, stamp, font, OL, WHITE, ell)

W, H, FPS = 1080, 1920, 30
AUDIO = "/mnt/user-data/attachments/5b84b0e1-cd25-580d-9c43-f0d8683988eb/81fb3d2e-avel.mp3"
DUR = 48.09
WORDS = json.load(open(_os.path.join(_HERE, "_r2_words.json")))
OUT = "avel_video2.mp4"
PREVIEW = []  # times -> png stills

YEL = (255, 214, 10, 255)


# ------------------------------------------------------------- easing / helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def back_out(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def arrive(x, over=0.22):
    """[CHANGED] motionmaxxing: arrive oversize and decelerate onto the mark (no grow-from-zero, no overshoot)"""
    return 1 + over * (1 - clamp(x)) ** 4


def pop(t, t0, dur=0.28):
    return arrive((t - t0) / dur) if t >= t0 else 0.0  # [CHANGED] was back_out (bounce on every element)


def spring(t, t0, dur=0.28):
    """the one bounce per video (the "olum" slam)"""
    return back_out((t - t0) / dur) if t >= t0 else 0.0


def paste(canvas, spr, cx, cy, scale=1.0, rot=0.0, anchor="c", alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BICUBIC)
    if rot:
        spr = spr.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1:
        a = spr.getchannel("A").point(lambda v: int(v * alpha))
        spr = spr.copy(); spr.putalpha(a)
    x = int(cx - spr.width / 2)
    y = int(cy - spr.height / 2) if anchor == "c" else int(cy - spr.height)
    canvas.alpha_composite(spr, (x, y)) if 0 <= x and 0 <= y and x + spr.width <= W and y + spr.height <= H \
        else _safe(canvas, spr, x, y)


def _safe(canvas, spr, x, y):
    l, t = max(0, -x), max(0, -y)
    r, b = min(spr.width, W - x), min(spr.height, H - y)
    if r <= l or b <= t:
        return
    canvas.alpha_composite(spr.crop((l, t, r, b)), (x + l, y + t))


def grad(top, bot):
    a = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a)
    arr = np.repeat(arr, W, axis=1).astype("uint8")
    return Image.fromarray(arr, "RGB").convert("RGBA")


# ------------------------------------------------------------- backgrounds
def bg_winter():
    im = grad((14, 22, 48), (52, 82, 130))
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    x = -20
    while x < W:  # skyline
        bw = rnd.randint(110, 200); bh = rnd.randint(260, 560)
        d.rectangle((x, 1330 - bh, x + bw, 1330), fill=(24, 34, 62))
        for wy in range(1330 - bh + 30, 1300, 60):
            for wx in range(x + 18, x + bw - 30, 48):
                if rnd.random() < 0.35:
                    d.rectangle((wx, wy, wx + 22, wy + 30), fill=(255, 214, 120))
        x += bw + rnd.randint(6, 20)
    d.rectangle((0, 1300, W, H), fill=(220, 232, 248))
    d.ellipse((-200, 1250, 700, 1400), fill=(220, 232, 248))
    d.ellipse((400, 1260, 1300, 1390), fill=(220, 232, 248))
    # lamp post
    d.rectangle((900, 640, 918, 1310), fill=(40, 44, 60))
    d.rounded_rectangle((860, 610, 960, 660), 20, fill=(40, 44, 60))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon([(870, 655), (950, 655), (1080, 1310), (740, 1310)], fill=(255, 230, 150, 45))
    im.alpha_composite(glow)
    return im


def bg_lab():
    im = grad((8, 48, 52), (20, 110, 98))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90):
        d.line((x, 0, x, H), fill=(40, 130, 120), width=2)
    for y in range(0, H, 90):
        d.line((0, y, W, y), fill=(40, 130, 120), width=2)
    vign = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vign)
    vd.ellipse((-300, 300, W + 300, 1500), fill=(255, 255, 255, 25))
    im.alpha_composite(vign.filter(ImageFilter.GaussianBlur(80)))
    return im


def bg_city():
    im = grad((70, 92, 140), (150, 168, 200))
    d = ImageDraw.Draw(im)
    rnd = random.Random(9)
    x = -10
    while x < W:
        bw = rnd.randint(120, 220); bh = rnd.randint(300, 700)
        d.rectangle((x, 1250 - bh, x + bw, 1250), fill=(95, 110, 150))
        x += bw + 10
    d.rectangle((0, 1250, W, H), fill=(60, 62, 72))
    for xx in range(0, W, 160):
        d.rectangle((xx, 1370, xx + 90, 1384), fill=(240, 240, 240))
    return im


def bg_warn():
    im = grad((60, 12, 28), (150, 40, 52))
    d = ImageDraw.Draw(im)
    for i in range(-H, W, 120):
        d.line((i, H, i + H, 0), fill=(170, 52, 62), width=36)
    return im


BG = {"winter": bg_winter(), "lab": bg_lab(), "city": bg_city(), "warn": bg_warn()}

# ------------------------------------------------------------- scenes
SCENES = [  # start, end, bg, top label
    (0.0, 6.95, "winter", "AVEL'İN TEORİSİ"),
    (6.95, 12.2, "winter", "GERÇEK ŞU"),
    (12.2, 18.3, "lab", "ASIL SEBEP"),
    (18.3, 25.3, "winter", "YALNIZLIĞIN FAYDASI"),
    (25.3, 34.4, "city", "ASIL SUÇLU"),
    (34.4, 41.6, "winter", "MONTUNU GİY AMA…"),
    (41.6, DUR + 1, "warn", "SON UYARI"),
]

rnd = random.Random(1)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 9), rnd.uniform(60, 160), rnd.uniform(0, 6))
        for _ in range(140)]


def draw_snow(cv, t, heavy=1.0):
    d = ImageDraw.Draw(cv)
    for i, (x0, y0, r, sp, ph) in enumerate(SNOW):
        if i > len(SNOW) * heavy:
            break
        y = (y0 + sp * t) % (H + 40) - 20
        x = x0 + 25 * math.sin(t * 1.3 + ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 210))


def label(cv, text, t, t0):
    s = pop(t, t0, 0.3)
    spr = chip(text, YEL, fg=(20, 20, 26, 255), size=58)
    paste(cv, spr, W / 2, 205, scale=s)


AV_H = 1049


def avel_at(cv, spr, cx, bottom, height, rot=0.0, dx=0.0, dy=0.0):
    sc = height / AV_H
    paste(cv, spr, cx + dx, bottom + dy, scale=sc, rot=rot, anchor="b")


def avel_close(cv, spr, cx, top, scale, dx=0.0, dy=0.0, rot=0.0):
    """upper-body close-up: crop head+torso"""
    c = spr.crop((0, 0, spr.width, 620))
    paste(cv, c, cx + dx, top + dy + c.height * scale / 2, scale=scale, rot=rot)


def drips(cv, t, cx, top, scale, n=5):
    d = ImageDraw.Draw(cv)
    for i in range(n):
        ph = (t * 0.9 + i * 0.37) % 1.0
        x = cx + (-150 + i * 75) * scale / 1.0
        y = top + (40 + ph * 260) * scale
        r = 9 * scale
        a = int(255 * (1 - ph))
        d.ellipse((x - r, y - r, x + r, y + r * 1.4), fill=(140, 200, 255, a))


def sneeze_burst(cv, t, t0, cx, cy):
    k = (t - t0) / 0.6
    if not 0 <= k <= 1:
        return
    d = ImageDraw.Draw(cv)
    rr = random.Random(int(t0 * 100))
    for i in range(26):
        ang = rr.uniform(-0.9, 0.9)
        sp = rr.uniform(250, 650)
        x = cx + math.cos(ang) * sp * k
        y = cy + math.sin(ang) * sp * k
        r = rr.uniform(6, 14) * (1 - k * 0.5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(170, 230, 120, int(230 * (1 - k))))
    d.text((cx + 120 + 60 * k, cy - 140), "HAPŞU!", font=font(96), fill=(255, 255, 255, int(255 * (1 - k * 0.7))),
           anchor="mm", stroke_width=8, stroke_fill=OL)


def scene_frame(t):
    si = max(i for i, s in enumerate(SCENES) if t >= s[0])
    s0, s1, bgk, lab = SCENES[si]
    cv = BG[bgk].copy()
    lt = t - s0
    shake = (0, 0)

    if si == 0:
        draw_snow(cv, t)
        face = "neutral"
        if 3.5 <= t < 4.5:
            face = "sneeze"
        elif t >= 5.0:
            face = "sad"
        spr = real_avel(face, True, True, "")
        bob = 8 * math.sin(t * 3)
        if 3.5 <= t < 4.1:
            shake = (random.uniform(-14, 14), random.uniform(-14, 14))
        sc = 1.0 + (0.06 * (1 - clamp((t - 3.5) / 0.4)) if 3.5 <= t < 3.9 else 0)
        avel_at(cv, spr, 470, 1395, 960 * sc, dy=bob)
        drips(cv, t, 470, 1395 - 960, 0.92)
        sneeze_burst(cv, t, 3.56, 600, 690)
        if t >= 5.05:
            paste(cv, thought_bubble("rip"), 780, 560, scale=pop(t, 5.05) * 0.95)
    elif si == 1:
        draw_snow(cv, t, 0.6)
        face = "neutral" if t < 9.5 else "smug"
        spr = real_avel(face, True, True, "")
        zoom = 1.75 + 0.05 * lt
        avel_close(cv, spr, 540, 470, zoom, dy=6 * math.sin(t * 2.5))
        drips(cv, t, 540, 470, zoom * 0.95, 6)
        if t >= 9.53:
            paste(cv, thought_bubble("brain"), 800, 520, scale=pop(t, 9.53) * 0.9)
        if t >= 7.6:
            paste(cv, chip("ISLAK SAÇ", (60, 120, 220, 255), icon="x", size=60), 300, 1300, scale=pop(t, 7.6))
    elif si == 2:
        for i, (vx, vy, sc, hue, ph) in enumerate(((270, 620, 1.3, 0, 0), (780, 560, 1.0, 1, 1.4),
                                                    (560, 900, 1.5, 0, 2.1), (180, 880, 0.9, 2, 3.3),
                                                    (850, 1080, 1.1, 1, 0.7))):
            a = pop(t, 12.36 + i * 0.12, 0.35)
            paste(cv, virus(200, hue=hue), vx + 18 * math.sin(t * 2 + ph), vy + 22 * math.cos(t * 2.4 + ph),
                  scale=sc * a, rot=10 * math.sin(t * 3 + ph))
        if t >= 12.36:
            paste(cv, chip("SOĞUK ALGINLIĞI = VİRÜS", (40, 170, 90, 255), size=62), W / 2, 380,
                  scale=pop(t, 12.36))
        if t >= 14.87:
            # dim viruses, show lonely snowflake
            dim = Image.new("RGBA", (W, H), (8, 30, 34, int(200 * clamp((t - 14.87) / 0.3))))
            cv.alpha_composite(dim)
        av = real_avel("shock" if t >= 14.87 else "neutral", True, False, "")  # [FIX] above dim, below chips
        avel_close(cv, av, 170, 1130, 0.5)
        if t >= 14.87:
            paste(cv, snowflake(240), W / 2, 820, scale=pop(t, 14.87, 0.4), rot=t * 20)
            if t >= 16.34:
                paste(cv, chip("TEK BAŞINA HASTA ETMEZ", (220, 50, 60, 255), icon="x", size=58), W / 2, 1020,
                      scale=pop(t, 16.34))
    elif si == 3:
        draw_snow(cv, t, 1.0)
        face = "chatter"
        if t >= 23.87:
            face = "sad"
        spr = real_avel(face, False, True, "")
        jx = 6 * math.sin(t * 60) if t < 23.87 else 0
        if t >= 22.31:  # spotlight
            sp = Image.new("RGBA", (W, H), (0, 0, 0, int(150 * clamp((t - 22.31) / 0.3))))
            hole = Image.new("L", (W, H), 0)
            ImageDraw.Draw(hole).ellipse((140, 380, 940, 1450), fill=255)
            hole = hole.filter(ImageFilter.GaussianBlur(60))
            sp.putalpha(Image.fromarray(np.minimum(np.array(sp.getchannel("A")),
                                                   255 - np.array(hole)).astype("uint8")))
            cv.alpha_composite(sp)
        avel_at(cv, spr, 540, 1395, 930, dx=jx)
        if 19.3 <= t:
            paste(cv, chip("ÜŞÜR", (40, 170, 90, 255), icon="check", size=64), 250, 1250 - 0, scale=pop(t, 19.3))
        if 20.79 <= t:
            paste(cv, chip("HASTA", (220, 50, 60, 255), icon="x", size=64), 830, 1250, scale=pop(t, 20.79))
        if t >= 23.87:
            paste(cv, rain_cloud(), 540, 470 + 10 * math.sin(t * 2), scale=pop(t, 23.87) * 1.1)
            d = ImageDraw.Draw(cv)
            for i in range(14):
                ph = (t * 1.6 + i * 0.13) % 1
                x = 380 + (i * 37) % 330
                y = 560 + ph * 380
                d.line((x, y, x - 6, y + 34), fill=(150, 200, 255, 220), width=6)
            tx = -150 + (t - 23.87) * 520
            paste(cv, tumbleweed(150), tx, 1340, rot=-(t - 23.87) * 400)
    elif si == 4:
        bx = 540 + 60 * math.sin(lt * 0.8)
        bounce = 6 * abs(math.sin(t * 7))
        paste(cv, bus(), bx, 1000 - bounce, scale=1.05)
        # viruses hopping between windows
        for i in range(6):
            ph = (t * 0.7 + i / 6) % 1
            x = 140 + ph * 800
            y = 640 - 260 * math.sin(ph * math.pi) + (i % 2) * 40
            paste(cv, virus(110, hue=i % 3), x, y, scale=pop(t, 27.41 + i * 0.1), rot=ph * 360)
        if t >= 25.57:
            paste(cv, chip("KAPALI + KALABALIK", (30, 30, 40, 255), size=60), W / 2, 380, scale=pop(t, 25.57))
        if t >= 31.23:
            paste(cv, stamp("SUÇLU", size=130), 540, 1000, scale=1 + 1.5 * (1 - clamp((t - 31.23) / 0.18)))
            if t < 31.45:
                shake = (random.uniform(-16, 16), random.uniform(-16, 16))
        av = real_avel("smug" if t >= 32.66 else "neutral", True, False, "")
        avel_close(cv, av, 900, 1180, 0.5)
    elif si == 5:
        draw_snow(cv, t, 0.7)
        if t < 38.9:
            spr = real_avel("neutral", False, False, "winter")
            avel_at(cv, spr, 540, 1395, 940, dy=6 * math.sin(t * 3))
            paste(cv, chip("MONT", (40, 170, 90, 255), icon="check", size=64), 240, 1250, scale=pop(t, 34.55))
            if t >= 37.06:
                paste(cv, chip("SOĞUK = SADECE ÜŞÜTÜR", (60, 120, 220, 255), size=56), W / 2, 380,
                      scale=pop(t, 37.06))
        else:
            spr = real_avel("shock", False, False, "frozen")
            avel_close(cv, spr, 540, 460, 1.8)
            paste(cv, chip("MANTIK: DONMUŞ", (60, 120, 220, 255), size=64), W / 2, 1300, scale=pop(t, 39.6))
            if t < 39.25:
                shake = (random.uniform(-10, 10), random.uniform(-10, 10))
    else:
        if t < 46.73:
            face = "neutral" if t < 43.56 else ("sneeze" if t < 44.6 else "smug")
            spr = real_avel(face if face != "sneeze" else "sneeze", True, False, "cover" if t >= 43.0 else "")
            avel_close(cv, spr, 540, 470, 1.75, dy=5 * math.sin(t * 3))
            if t >= 43.56:
                paste(cv, chip("AĞZINI KAPAT", (40, 170, 90, 255), icon="check", size=64), W / 2, 1300,
                      scale=pop(t, 43.56))
            if 43.56 <= t < 44.6:
                shake = (random.uniform(-10, 10), random.uniform(-10, 10))
                for i in range(5):  # blocked viruses bounce back
                    k = (t - 43.56) / 1.0
                    paste(cv, virus(80, hue=i % 3), 540 + (i - 2) * 90 * k, 880 + 200 * k, scale=1 - k * 0.6)
        else:
            k = pop(t, 46.73, 0.4)
            paste(cv, paper_plane(), 540 + 30 * math.sin(t * 3), 700, scale=k * 1.3, rot=8 * math.sin(t * 2))
            d = ImageDraw.Draw(cv)
            f = font(104)
            for i, line in enumerate(("DİĞER", "AVELLERE", "GÖNDER")):
                d.text((W / 2, 1000 + i * 120), line, font=f, fill=YEL if i == 1 else WHITE, anchor="mm",
                       stroke_width=10, stroke_fill=OL)
            av = real_avel("smug", True, False, "")
            avel_close(cv, av, 540, 1380, 0.6)

    label(cv, lab, t, s0)
    return cv, shake, si, s0


# ------------------------------------------------------------- subtitles
def build_groups():
    groups, cur = [], []
    for w in WORDS:
        cur.append(w)
        txt = " ".join(x[2] for x in cur)
        if len(cur) >= 3 or len(txt) > 16 or w[2][-1] in ".,:!?":
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    return groups


GROUPS = build_groups()
SUB_Y = 1330  # [CHANGED] Instagram safe zone: nothing below y=1440 (caption + buttons cover it)
SF = font(92)


def clean(w):
    return w.strip().upper().replace("I", "I").rstrip(",.:")


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


SUB_STYLE = "karaoke"  # [CHANGED] "top" = cine style: sentence case, 2–4 words in the upper third, spoken word orange
_TOP = {"src": None, "groups": [], "font": {}}


def _top_font(size):
    if size not in _TOP["font"]:
        from PIL import ImageFont
        import os as _os
        _TOP["font"][size] = ImageFont.truetype(_os.path.join(_os.path.dirname(__file__), "fonts", "Baloo2-ExtraBold.ttf"), size)  # OFL
    return _TOP["font"][size]


def _top_groups():
    if _TOP["src"] is not WORDS:
        groups, cur = [], []
        for w in WORDS:
            if cur and len(" ".join(x[2] for x in cur + [w])) > 24:  # [FIX] never grow a line past ~24 chars (no shrunken text)
                groups.append(cur); cur = []
            cur.append(w)
            if len(cur) >= 4 or w[2][-1] in ".,:!?…":
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
        _TOP["src"], _TOP["groups"] = WORDS, groups
    return _TOP["groups"]


def draw_subs_top(cv, t):
    """[CHANGED] cine subtitles (reference-style): one line at ~21% height, white words, the spoken word orange, soft shadow"""
    from PIL import ImageFilter
    gs = _top_groups()
    g = None
    for i, gr in enumerate(gs):
        nxt = gs[i + 1][0][0] if i + 1 < len(gs) else DUR + 1
        if gr[0][0] - 0.05 <= t < min(nxt, gr[-1][1] + 0.6):
            g = gr
    if not g:
        return
    toks = [w[2].strip('"“”') for w in g]
    size = 76
    f = _top_font(size)
    while size > 48 and f.getlength(" ".join(toks)) > 900:
        size -= 4; f = _top_font(size)
    space = f.getlength(" ")
    widths = [f.getlength(x) for x in toks]
    x = W / 2 - (sum(widths) + space * (len(toks) - 1)) / 2
    LH = 170
    lay = Image.new("RGBA", (W, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, w in enumerate(g):
        active = w[0] - 0.03 <= t < ((g[i + 1][0] - 0.03) if i + 1 < len(g) else w[1] + 0.6)  # one orange word at a time
        d.text((x, LH / 2), toks[i], font=f, fill=(255, 163, 40, 255) if active else (246, 243, 236, 255), anchor="lm")
        x += widths[i] + space
    a = lay.getchannel("A").filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.75))
    sh = Image.new("RGBA", (W, LH), (6, 12, 16, 0)); sh.putalpha(a)
    y0 = 400 - LH // 2
    cv.alpha_composite(sh, (0, y0 + 5))
    cv.alpha_composite(lay, (0, y0))


def draw_subs(cv, t):
    if SUB_STYLE == "top":
        return draw_subs_top(cv, t)
    g = None
    for i, gr in enumerate(GROUPS):
        nxt = GROUPS[i + 1][0][0] if i + 1 < len(GROUPS) else DUR
        if gr[0][0] - 0.05 <= t < min(nxt, gr[-1][1] + 0.5):
            g = gr
    if not g:
        return
    toks = [tr_upper(w[2]).rstrip(",.:").strip('"“”') for w in g]  # [FIX] quote marks never show in subtitles
    widths = [SF.getlength(x) for x in toks]
    space = SF.getlength(" ")
    total = sum(widths) + space * (len(toks) - 1)
    lines = [list(range(len(toks)))]
    if total > 800:  # [CHANGED] keep clear of the right-side action rail
        lines = [list(range(len(toks) - 1)), [len(toks) - 1]]
    d = ImageDraw.Draw(cv)
    for li, idxs in enumerate(lines):
        lw = sum(widths[i] for i in idxs) + space * (len(idxs) - 1)
        x = W / 2 - lw / 2
        y = SUB_Y + li * 112 - (len(lines) - 1) * 56
        for i in idxs:
            w = g[i]
            active = w[0] <= t < w[1] + 0.05 or (t >= w[1] and i == len(g) - 1)
            col = YEL if active else WHITE
            yy = y - (8 if active else 0)
            d.text((x, yy), toks[i], font=SF, fill=col, anchor="lm", stroke_width=11, stroke_fill=OL)
            x += widths[i] + space


# ------------------------------------------------------------- main
def frame(t):
    cv, shake, si, s0 = scene_frame(t)
    # scene-in punch
    k = t - s0
    if si > 0 and k < 0.2:
        z = 1 + 0.08 * (1 - k / 0.2)
        cw, ch = int(W / z), int(H / z)
        cv = cv.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H))
    if shake != (0, 0):
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        sh.paste(cv, (int(shake[0]), int(shake[1])))
        cv = sh
    if t < 46.73:
        draw_subs(cv, t)
    if si > 0 and k < 0.07:
        cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - k / 0.07)))))
    return cv.convert("RGB")


if __name__ == '__main__':
    if PREVIEW:
        for tt in PREVIEW:
            random.seed(int(tt * 100))
            frame(tt).save(f"/home/claude/avel2/prev_{tt:05.2f}.png")
        sys.exit()

    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", AUDIO, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                          "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        random.seed(i)
        p.stdin.write(frame(t).tobytes())
        if i % 150 == 0:
            print(i, "/", n, flush=True)
    p.stdin.close(); p.wait()
    print("done", OUT)
