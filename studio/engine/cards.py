"""[CHANGED] Avel info cards for "flow" videos — the channel's own sticker language (not a reference look):
thick ink outline, hard offset shadow, yellow tab title, cards pop in with a bounce and settle from a slight tilt.
Every row/number arrives on the word that says it.

A fact (or the rule scene) carries "card": {"type": ..., ...}; anchors are words of that paragraph.
  scan:      {"plate": "34 AVL 34", "rows": [[ANCHOR, "SMS GİDİYO", "dark"], [ANCHOR, "15 GÜN: CEZA YOK", "green"]], "at": ANCHOR}
  stack:     {"title": "GEÇİŞ ÜCRETİN NE OLUYO?", "cols": [[ANCHOR, "1–15 GÜN", 1, "SADECE ÜCRET", "green"], ...], "unit": "₺"}
  hook:      {"text": "HGS borcunuz var! Hemen ödeyin: hgs-xxx.com", "verdict": "OLTA!", "verdict_at": ANCHOR}
  checklist: {"title": "KURAL BASİT", "items": [[ANCHOR, "NUMARANI GÜNCELLE"], ...]}
  stat:      {"label": "1 DERECE KISINCA", "from": 0, "to": 7, "unit": "%", "color": "green", "sub": "...", "at": ANCHOR}
  doc:       {"title": "ÖDEME EMRİ", "rows": [["Geçiş borcu", "2.300 ₺"]], "total": ["Toplam", 2300, 21000, "₺", ANCHOR]}
  timeline:  {"title": "...", "steps": [[ANCHOR, "1–15 GÜN", "CEZA YOK", "green"], ...]}
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
INK = (14, 11, 32)
CARD = (34, 28, 79)
CARD2 = (46, 38, 104)
YEL = (255, 201, 60)
COL = {"green": (52, 211, 153), "amber": (255, 170, 40), "red": (255, 79, 94), "yellow": YEL,
       "lilac": (124, 108, 240), "dark": (30, 26, 60)}
TOP = 230  # below the top UI band; clear of the subtitles (SUB_Y 1330)


def _f(size):
    from art import font
    return font(int(max(8, size)))


def _cap(size):
    """cap height (baseline → top of 'H'): centre uppercase labels on this, not on the glyph box (İ/Ş dots shift it)"""
    return -_f(size).getbbox("H", anchor="ls")[1]


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _back(x):
    x = max(0.0, min(1.0, x))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def _fit(text, size, maxw):
    s = size
    while s > 18 and _f(s).getlength(text) > maxw:
        s -= 2
    return s


def _num(v, unit=""):
    s = f"{v:,.0f}".replace(",", ".")
    return "%" + s if unit == "%" else f"{s} {unit}".strip()


def _count(t, t0, a, b, dur=1.1):
    return a + (b - a) * _ease((t - t0) / dur) if t >= t0 else a


def sticker(w, h, title=None, fill=CARD):
    """navy card, thick ink outline, hard shadow, yellow tab with the title → (image, draw, inner top y)"""
    pad = 18
    im = Image.new("RGBA", (w + pad, h + pad + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    oy = 40 if title else 0
    d.rounded_rectangle((pad, oy + pad, w + pad - 1, h + oy + pad - 1), 40, fill=INK)          # hard shadow
    d.rounded_rectangle((0, oy, w - 1, h + oy - 1), 40, fill=fill, outline=INK, width=9)
    if title:
        s = _fit(title, 44, w - 160)
        tw = _f(s).getlength(title) + 70
        d.rounded_rectangle((40, 6, 40 + tw, 82), 38, fill=YEL, outline=INK, width=8)
        d.text((40 + tw / 2, 44 + _cap(s) / 2), title, font=_f(s), fill=INK, anchor="ms")  # [FIX] optical centre: baseline + cap height
    return im, d, oy + (64 if title else 30)


def pill(d, x, y, w, text, col, size=46, icon=None, a=255):
    h = int(size * 1.75)
    if a < 255:  # [FIX] faded pill: draw opaque on a layer, then blend — drawing alpha straight in replaced the card's pixels (see-through hole)
        base = d._image
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        pill(ImageDraw.Draw(lay), x, y, w, text, col, size, icon)
        lay.putalpha(lay.getchannel("A").point(lambda v: v * a // 255))
        base.alpha_composite(lay)
        return h
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=col + (a,), outline=INK + (a,), width=7)
    tx = x + 34
    if icon == "check":
        d.line((tx, y + h * .52, tx + 16, y + h * .68, tx + 40, y + h * .34), fill=(255, 255, 255, a), width=9, joint="curve")
        tx += 58
    elif icon == "x":
        d.line((tx, y + h * .32, tx + 32, y + h * .68), fill=(255, 255, 255, a), width=9)
        d.line((tx, y + h * .68, tx + 32, y + h * .32), fill=(255, 255, 255, a), width=9)
        tx += 56
    s = _fit(text, size, x + w - tx - 30)
    fg = INK if col in (YEL, COL["green"], COL["amber"]) else (255, 255, 255)
    if icon is None:  # [FIX] one line that fits → centred horizontally too (list rows with an icon stay left-aligned)
        tx = x + (w - _f(s).getlength(text)) / 2
    d.text((tx, y + h / 2 + _cap(s) / 2), text, font=_f(s), fill=fg + (a,), anchor="ls")  # [FIX] was "lt": text sat high
    return h


def _arrive(x, over=0.15):
    """[CHANGED] motionmaxxing: oversize → decelerate onto the mark"""
    return 1 + over * (1 - max(0.0, min(1.0, x))) ** 4


def _place(cv, im, x, y, k):
    """arrive slightly oversize + settle from a 4° tilt (no bounce)"""
    if k <= 0:
        return
    sc = _arrive(k)  # [CHANGED] was _back (overshoot from 5%)
    rot = 4 * (1 - _ease(k))
    if sc != 1 or rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    cx, cy = x + im.width / (2 * sc), y + im.height / (2 * sc)
    px, py = int(cx - im.width / 2), int(cy - im.height / 2)
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(W, px + im.width), min(H, py + im.height)
    if x1 > x0 and y1 > y0:
        cv.alpha_composite(im.crop((x0 - px, y0 - py, x1 - px, y1 - py)), (x0, y0))


# ----------------------------------------------------------------------------- marker marks (after anidoodle's pen: wobble, boil, taper, draw-on, retrace)
MARK = (255, 79, 94)  # coral felt-tip


def _cr(pts, n=10):
    """Catmull-Rom through pts → smooth polyline"""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def pen(im, pts, k, w=11, col=MARK, seed=1, t=0.0, wobble=5.0, boil=1.6):
    """felt-tip stroke drawn on up to k (0..1): seeded wobble, re-jittered on twos (boil), tapered tip, half-width retrace"""
    if k <= 0 or len(pts) < 2:
        return
    S = 2  # supersample for clean edges
    b = int(t * 12)  # boil changes 12×/s
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = w * 2 + wobble * 2 + 8
    x0, y0 = max(0, int(min(xs) - pad)), max(0, int(min(ys) - pad))
    x1, y1 = min(im.width, int(max(xs) + pad)), min(im.height, int(max(ys) + pad))
    if x1 <= x0 or y1 <= y0:
        return
    lay = Image.new("RGBA", ((x1 - x0) * S, (y1 - y0) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for rep, (ww, a, sd) in enumerate(((w, 255, seed), (w * 0.5, 100, seed * 577))):
        r1, r2 = random.Random(sd), random.Random(sd * 911 + b)
        base = [(x + (r1.random() - .5) * 2 * wobble, y + (r1.random() - .5) * 2 * wobble) for x, y in pts]
        if rep:
            base = [(x + (r2.random() - .5) * 2 * (boil + 3), y + (r2.random() - .5) * 2 * (boil + 3)) for x, y in base]
        line = _cr([(x + (r2.random() - .5) * 2 * boil, y + (r2.random() - .5) * 2 * boil) for x, y in base])
        n = max(2, int(len(line) * min(1, k)))
        for i in range(n - 1):
            f = i / max(1, len(line) - 1)
            taper = min(1, f / 0.12, (1 - f) / 0.18 + 0.35)  # nib lands and lifts
            rr = max(1.0, ww * (0.45 + 0.55 * taper)) * S / 2
            (ax, ay), (bx, by) = line[i], line[i + 1]
            ax, ay, bx, by = (ax - x0) * S, (ay - y0) * S, (bx - x0) * S, (by - y0) * S
            d.line((ax, ay, bx, by), fill=col + (a,), width=int(rr * 2))
            d.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=col + (a,))
    lay = lay.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    im.alpha_composite(lay, (x0, y0))


def ring(im, box, k, t, seed=3, w=11, col=MARK, tight=False):
    """hand-drawn loop around box (1.15 turns, so the ends overlap like a real circling)"""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    rx, ry = (box[2] - box[0]) / 2 * 1.3 + 16, (box[3] - box[1]) / 2 * 1.55 + 10  # [FIX] (1/1.3)²+(1/1.55)²≈1 → the box's corners stay inside the loop
    if tight:  # one line of body text: stay off the neighbouring lines
        rx, ry = (box[2] - box[0]) / 2 * 1.04 + 18, (box[3] - box[1]) / 2 + 8
    a0 = -2.4
    pts = [(cx + rx * math.cos(a0 + 2 * math.pi * 1.15 * i / 15) * (1 + 0.04 * (i / 15)),
            cy + ry * math.sin(a0 + 2 * math.pi * 1.15 * i / 15)) for i in range(16)]
    pen(im, pts, k, w, col, seed=seed, t=t)


def underline(im, x0, x1, y, k, t, seed=5, w=10):
    pen(im, [(x0, y + 4), ((x0 + x1) / 2, y - 3), (x1, y + 2)], k, w, seed=seed, t=t, wobble=3)


def _mk(t, t0, dur=0.45):
    """draw-on progress of a mark (fast, decelerating like a hand)"""
    return 0.0 if t0 is None or t < t0 else _ease((t - t0) / dur)


# ----------------------------------------------------------------------------- speech bubble (sound words next to Avel: "ÇIT!")
def speech(cv, text, x, y, k, side=1, size=78):
    """comic bubble whose tail points at (x, y); side +1 → bubble to the right of the point. k = 0..1 life (arrive, hold, leave)"""
    if k <= 0 or k >= 1:
        return
    size = min(size, _fit(text, size, int(cv.width * 0.62)))  # [FIX] long lines shrink so the bubble stays on screen
    f = _f(size)
    tw = f.getlength(text)
    cap = _cap(size)
    bw, bh = int(tw + 70), int(cap + 64)
    im = Image.new("RGBA", (bw + 60, bh + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bx, by = 30, 10
    tail = [(bx + bw * (0.22 if side > 0 else 0.78) - 18, by + bh - 8), (bx + bw * (0.22 if side > 0 else 0.78) + 18, by + bh - 8),
            (bx + (2 if side > 0 else bw - 2), by + bh + 50)]
    for grow, col in ((7, INK), (0, (255, 255, 255))):
        d.ellipse((bx - grow, by - grow, bx + bw + grow, by + bh + grow), fill=col)
        tt = [(tail[0][0] - grow, tail[0][1]), (tail[1][0] + grow, tail[1][1]), (tail[2][0] - side * grow, tail[2][1] + grow)]
        d.polygon(tt, fill=col)
    d.text((bx + bw / 2, by + bh / 2 + cap / 2), text, font=f, fill=INK, anchor="ms")
    sc = _arrive(k / 0.18, 0.35) if k < 0.85 else max(0.01, (1 - k) / 0.15)
    im = im.rotate(-6 * side, resample=Image.BICUBIC, expand=True)
    im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    # tail tip sits at (x, y)
    ox = x - (6 if side > 0 else im.width - 6)
    oy = y - im.height + 6
    ox = max(10, min(cv.width - im.width - 10, ox))
    if im.width > cv.width - 20:
        ox = (cv.width - im.width) // 2
    cv.alpha_composite(im, (int(ox), int(max(10, oy))))


# ----------------------------------------------------------------------------- card kinds
def scan(cv, spec, t, t_in, cue):
    """camera viewfinder reads a plate: corner brackets, sweeping scan line, then rows pop under it"""
    w = 900
    rows = spec.get("rows", [])[:3]
    shown = [r for r in rows if cue(r[0]) is not None and t >= cue(r[0])]
    h = 430 + 118 * len(shown)
    im, d, y0 = sticker(w, h, spec.get("title", "PLAKA OKUNUYO"))
    vx0, vy0, vx1, vy1 = 70, y0 + 30, w - 70, y0 + 300
    d.rounded_rectangle((vx0, vy0, vx1, vy1), 26, fill=(12, 14, 30))
    for (cx, cy, sx, sy) in ((vx0, vy0, 1, 1), (vx1, vy0, -1, 1), (vx0, vy1, 1, -1), (vx1, vy1, -1, -1)):
        d.line((cx + sx * 14, cy + sy * 64, cx + sx * 14, cy + sy * 14, cx + sx * 64, cy + sy * 14), fill=COL["green"], width=10)
    px0, py0, px1, py1 = w / 2 - 300, vy0 + 85, w / 2 + 300, vy0 + 215
    d.rounded_rectangle((px0, py0, px1, py1), 14, fill=(245, 245, 248), outline=INK, width=8)
    d.rectangle((px0 + 8, py0 + 8, px0 + 70, py1 - 8), fill=(30, 70, 190))
    d.text((px0 + 39, py1 - 26), "TR", font=_f(26), fill=(255, 255, 255), anchor="mm")
    plate_txt = spec.get("plate", "34 AVL 34")
    d.text(((px0 + 70 + px1) / 2, (py0 + py1) / 2), plate_txt, font=_f(_fit(plate_txt, 82, px1 - px0 - 110)), fill=INK, anchor="mm")
    k = (t - t_in - 0.3) / 1.0
    if 0 <= k < 1:
        sy = vy0 + 20 + (vy1 - vy0 - 40) * (0.5 - 0.5 * math.cos(k * math.pi * 2))
        d.rectangle((vx0 + 20, sy - 4, vx1 - 20, sy + 4), fill=COL["red"] + (230,))
    elif k >= 1:
        d.rounded_rectangle((px0 - 14, py0 - 14, px1 + 14, py1 + 14), 20, outline=COL["green"], width=8)
    y = vy1 + 34
    for r in shown:
        a = int(255 * min(1, (t - cue(r[0])) / 0.2))
        col = COL.get(r[2] if len(r) > 2 else "dark", COL["dark"])
        y += pill(d, 70, y, w - 140, r[1], col, 46, "check" if col == COL["green"] else None, a) + 26
    _place(cv, im, (W - w) / 2, TOP, (t - t_in) / 0.35)


def stack(cv, spec, t, t_in, cue):
    """the same toll grows: one column per stage, each block = one toll"""
    cols = spec.get("cols", [])[:3]
    w, h = 960, 720
    im, d, y0 = sticker(w, h, spec.get("title", "NE KADAR ÖDERSİN?"))
    n = max(1, len(cols))
    cw = (w - 120) / n
    base = y0 + 520
    bw, bh = cw * 0.72, 74
    for i, c in enumerate(cols):
        anchor, lab, blocks, sub, col = (list(c) + ["green"])[:5]
        ti = cue(anchor)
        cx = 60 + cw * (i + 0.5)
        lit = ti is not None and t >= ti
        d.text((cx, base + 52), lab, font=_f(_fit(lab, 40, cw - 16)), fill=(255, 255, 255) if lit else (110, 104, 160), anchor="mm")
        if not lit:
            d.rounded_rectangle((cx - bw / 2, base - bh, cx + bw / 2, base), 14, outline=(80, 74, 130), width=5)
            continue
        c_ = COL.get(col, COL["green"])
        for b in range(int(blocks)):
            kb = _ease((t - ti - 0.12 * b) / 0.28) if t >= ti + 0.12 * b else 0  # [CHANGED] blocks land, no bounce
            if kb <= 0:
                continue
            yb = base - (b + 1) * (bh + 8)
            drop = (1 - min(1, kb)) * 120
            d.rounded_rectangle((cx - bw / 2, yb - drop, cx + bw / 2, yb + bh - drop), 14,
                                fill=(YEL if b == 0 else c_), outline=INK, width=6)
            d.text((cx, yb + bh / 2 - drop), "₺" if b == 0 else "+1", font=_f(40), fill=INK, anchor="mm")
        top = base - int(blocks) * (bh + 8) - 44
        d.text((cx, top), sub, font=_f(_fit(sub, 40, cw - 16)), fill=c_, anchor="mm")
        if i == len(cols) - 1:  # [CHANGED] marker circles the worst stage
            sw_ = _f(_fit(sub, 40, cw - 16)).getlength(sub)
            ring(im, (cx - sw_ / 2, top - 22, cx + sw_ / 2, top + 22), _mk(t, ti + 0.12 * int(blocks) + 0.35), t, seed=11, w=9)
    _place(cv, im, (W - w) / 2, TOP - 20, (t - t_in) / 0.35)


def hook(cv, spec, t, t_in, cue):
    """a message on the phone; a fishing hook drops onto the link → 'OLTA!'"""
    w = 860
    words, lines, cur = spec.get("text", "").split(), [], ""
    for wd in words:
        if _f(42).getlength((cur + " " + wd).strip()) > w - 200:
            lines.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    lines = lines[:5]
    mh = 70 + 56 * len(lines)
    h = mh + 300
    im, d, y0 = sticker(w, h, spec.get("title", "MESAJ GELDİ"), fill=CARD2)
    d.rounded_rectangle((60, y0 + 30, w - 60, y0 + 30 + mh), 30, fill=(250, 250, 252), outline=INK, width=7)
    link_y = y0 + 85
    for i, ln in enumerate(lines):
        is_link = "." in ln and ("http" in ln or ".com" in ln or ".net" in ln or ".link" in ln)
        d.text((95, y0 + 85 + i * 56), ln, font=_f(42), fill=(40, 90, 230) if is_link else INK, anchor="lm")
        if is_link:
            link_y = y0 + 85 + i * 56
            d.line((95, link_y + 26, 95 + _f(42).getlength(ln), link_y + 26), fill=(40, 90, 230), width=4)
    tv = cue(spec.get("verdict_at")) if spec.get("verdict_at") else t_in + 1.0
    if tv is not None and t >= tv - 0.7:
        k = _ease((t - tv + 0.7) / 0.7)
        hx, hy = w * 0.62, link_y + 40 - (link_y + 140) * (1 - k)
        d.line((hx, 0, hx, hy - 70), fill=(235, 235, 245), width=7)                                  # fishing line
        d.ellipse((hx - 12, hy - 84, hx + 12, hy - 60), outline=(255, 201, 60), width=7)              # eye
        d.line((hx, hy - 62, hx, hy - 6), fill=(255, 201, 60), width=13)                              # shank
        d.arc((hx - 58, hy - 52, hx + 6, hy + 12), 0, 180, fill=(255, 201, 60), width=13)             # bend
        d.polygon([(hx - 58, hy - 22), (hx - 74, hy - 58), (hx - 42, hy - 42)], fill=(255, 201, 60), outline=INK)  # barb
    if tv is not None:
        lw = max((_f(42).getlength(ln) for ln in lines if ("http" in ln or ".com" in ln or ".net" in ln or ".link" in ln)), default=0)
        if lw:
            k_ = _mk(t, tv + 0.15, 0.35)  # [CHANGED] marker double-underlines the bait link (a ring would cut the lines above)
            underline(im, 88, 102 + lw, link_y + 34, k_, t, seed=21, w=8)
            underline(im, 100, 96 + lw, link_y + 44, _mk(t, tv + 0.4, 0.3), t, seed=22, w=6)
    if tv is not None and t >= tv:
        ks = _arrive((t - tv) / 0.3, 0.35)  # [CHANGED] stamp slams down oversize
        verdict = spec.get("verdict", "OLTA!")
        s = _fit(verdict, 110, w - 200) * ks
        d.text((w / 2, y0 + 30 + mh + 120), verdict, font=_f(s), fill=COL["red"], anchor="mm", stroke_width=12, stroke_fill=INK)
    _place(cv, im, (W - w) / 2, TOP, (t - t_in) / 0.35)


def checklist(cv, spec, t, t_in, cue):
    items = spec.get("items", [])[:5]
    w = 920
    shown = [it for it in items if cue(it[0]) is not None and t >= cue(it[0])]
    h = 70 + 128 * max(1, len(shown))
    im, d, y0 = sticker(w, h, spec.get("title", "KURAL BASİT"))
    y = y0 + 10
    for it in shown:
        a = int(255 * min(1, (t - cue(it[0])) / 0.2))
        y += pill(d, 50, y, w - 100, it[1], COL["green"], 48, "check", a) + 38
    if shown:  # [CHANGED] marker underlines the rule just said
        underline(im, 90, w - 90, y - 26, _mk(t, cue(shown[-1][0]) + 0.2), t, seed=len(shown))
    _place(cv, im, (W - w) / 2, TOP, (t - t_in) / 0.35)


def stat(cv, spec, t, t_in, cue):
    w, h = 880, 380
    im, d, y0 = sticker(w, h, spec.get("label", ""))
    c = COL.get(spec.get("color", "yellow"), YEL)
    v = _count(t, t_in + 0.3, float(spec.get("from", 0)), float(spec.get("to", 0)), 1.2)
    txt = _num(v, spec.get("unit", ""))
    k = _arrive((t - t_in - 0.2) / 0.35, 0.2) if t >= t_in + 0.2 else 0  # [CHANGED] no grow-from-zero
    s = _fit(txt, 190, w - 80)
    if k <= 0:
        txt = ""
    d.text((w / 2, y0 + 130), txt, font=_f(s * max(0.01, k)), fill=c, anchor="mm", stroke_width=10, stroke_fill=INK)
    if txt:  # [CHANGED] marker circles the number after it lands (no bare "stat slide")
        tw = _f(s).getlength(txt)
        if tw > w * 0.45:  # [FIX] a wide number ("25 KAT") would be cut by the loop → underline it instead
            underline(im, w / 2 - tw / 2, w / 2 + tw / 2, y0 + 130 + s * 0.42, _mk(t, t_in + 1.6), t)
        else:
            ring(im, (w / 2 - tw / 2, y0 + 130 - s * 0.32, w / 2 + tw / 2, y0 + 130 + s * 0.32), _mk(t, t_in + 1.6), t)
    if spec.get("sub"):
        d.text((w / 2, y0 + 270), spec["sub"], font=_f(_fit(spec["sub"], 40, w - 80)), fill=(220, 216, 245), anchor="mm")
    _place(cv, im, (W - w) / 2, TOP + 20, (t - t_in) / 0.35)


def doc(cv, spec, t, t_in, cue):
    w, h = 840, 600
    im, d, y0 = sticker(w, h, spec.get("title", "BELGE"), fill=(250, 247, 238))
    for k in range(3):
        d.rounded_rectangle((60, y0 + 40 + k * 56, w - 60 - (k % 2) * 140, y0 + 70 + k * 56), 10, fill=(214, 210, 222))
    y = y0 + 240
    for label, val in spec.get("rows", [])[:2]:
        d.text((60, y), label, font=_f(36), fill=(70, 66, 80), anchor="lm")
        d.text((w - 60, y), str(val), font=_f(36), fill=INK, anchor="rm")
        y += 60
    tot = spec.get("total")
    if tot:
        lab, a, b, unit = (list(tot) + ["₺"])[:4]
        tc = cue(tot[4]) if len(tot) > 4 else t_in + 0.6
        v = _count(t, tc or t_in + 0.6, float(a), float(b), 1.4)
        d.rounded_rectangle((40, h - 110, w - 40, h - 10), 24, fill=COL["red"], outline=INK, width=8)
        d.text((80, h - 60), lab, font=_f(40), fill=(255, 255, 255), anchor="lm")
        d.text((w - 80, h - 60), _num(v, unit), font=_f(60), fill=(255, 255, 255), anchor="rm")
        vw = _f(60).getlength(_num(float(b), unit))
        ring(im, (w - 80 - vw, h - 100, w - 80, h - 20), _mk(t, (tc or t_in + 0.6) + 1.5), t, w=10, col=YEL)  # [CHANGED] yellow: the total sits on coral
    _place(cv, im, (W - w) / 2, TOP + 20, (t - t_in) / 0.35)


def timeline(cv, spec, t, t_in, cue):
    steps = spec.get("steps", [])[:3]
    w = 960
    im, d, y0 = sticker(w, 120 + 140 * len(steps), spec.get("title", ""))
    y = y0 + 10
    for st in steps:
        anchor, lab, sub, col = (list(st) + ["green"])[:4]
        ti = cue(anchor)
        on = ti is not None and t >= ti
        c = COL.get(col, COL["green"]) if on else (60, 54, 110)
        a = 255 if on else 140
        y += pill(d, 50, y, w - 100, f"{lab}  ·  {sub}", c, 46, None, a) + 40
    _place(cv, im, (W - w) / 2, TOP, (t - t_in) / 0.35)


# ----------------------------------------------------------------------------- [CHANGED] explainer cards: the picture changes on every line
# spec["beats"] = {STAGE: ANCHOR}; spec["labels"] = [[ANCHOR, "CAPTION", colour], ...] → the newest caption sits under the picture
SKIN = (240, 190, 150)
BONE = (246, 236, 212)
FLUID = (96, 170, 255)
BLOOD = (226, 52, 72)


def _bt(spec, cue, key):
    a = (spec.get("beats") or {}).get(key)
    return cue(a) if a else None


def _kk(t, ta, dur=0.4):
    return 0.0 if ta is None or t < ta else _ease((t - ta) / dur)


def _caption(im, d, spec, t, cue, y, w):
    cur = None
    for lab in spec.get("labels", []):
        ti = cue(lab[0])
        if ti is not None and t >= ti:
            cur = (lab, ti)
    if cur:
        (lab, ti) = cur
        k = _kk(t, ti, 0.25)
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))  # [FIX] drawing a half-transparent pill straight onto the card punched a see-through hole
        pill(ImageDraw.Draw(lay), 50, y + int(18 * (1 - k)), w - 100, lab[1], COL.get(lab[2] if len(lab) > 2 else "lilac", COL["lilac"]), 48)
        if k < 1:
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * k)))
        im.alpha_composite(lay)


def _burst(d, cx, cy, r, text, k, S=1, col=YEL):
    """comic impact star with a word (ÇIT!)"""
    if k <= 0:
        return
    r = r * _arrive(k / 0.3, 0.4)
    pts = [(cx + (r if i % 2 == 0 else r * 0.62) * math.cos(i * math.pi / 8 + 0.2), cy + (r if i % 2 == 0 else r * 0.62) * math.sin(i * math.pi / 8 + 0.2))
           for i in range(16)]
    d.polygon(pts, fill=col, outline=INK, width=6 * S)
    fs = _fit(text, int(r * 0.62 / S), int(r * 1.15 / S)) * S
    d.text((cx, cy + _cap(fs) / 2), text, font=_f(fs), fill=INK, anchor="ms")


def joint(cv, spec, t, t_in, cue):
    """synovial joint: fluid → stretch → pressure drop → gas cavity → ÇIT → 20 min → gas dissolves"""
    w, ih, S = 900, 560, 2
    im, d, y0 = sticker(w, ih + 150, spec.get("title", "EKLEMİN İÇİ"))
    L = Image.new("RGBA", (w * S, ih * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(L)
    kf = _kk(t, _bt(spec, cue, "fluid"))
    ks = _kk(t, _bt(spec, cue, "stretch"), 0.6)
    kg = _kk(t, _bt(spec, cue, "gas"), 0.35)
    tc = _bt(spec, cue, "crack")
    kb = _kk(t, _bt(spec, cue, "back"), 1.6)
    cx = w / 2
    gap = 24 + 64 * ks
    mid = ih / 2 + 10
    top_end, bot_end = mid - gap / 2, mid + gap / 2
    X = lambda *v: [c * S for c in v]
    # capsule + fluid
    cap_col = FLUID + (int(70 + 120 * kf),)
    g.rounded_rectangle(X(cx - 190, top_end - 110, cx + 190, bot_end + 110), 80 * S, fill=cap_col if kf > 0 else (60, 54, 110, 140),
                        outline=(160, 150, 255, 255), width=7 * S)
    # bones
    g.ellipse(X(cx - 150, top_end - 130, cx + 150, top_end), fill=BONE, outline=INK, width=6 * S)  # knob first, shaft over it
    g.rectangle(X(cx - 105, -20, cx + 105, top_end - 70), fill=BONE, outline=INK, width=6 * S)
    g.rectangle(X(cx - 99, top_end - 90, cx + 99, top_end - 50), fill=BONE)
    g.ellipse(X(cx - 150, bot_end, cx + 150, bot_end + 130), fill=BONE, outline=INK, width=6 * S)
    g.rectangle(X(cx - 105, bot_end + 70, cx + 105, ih + 20), fill=BONE, outline=INK, width=6 * S)
    g.rectangle(X(cx - 99, bot_end + 50, cx + 99, bot_end + 90), fill=BONE)
    # stretch arrows
    if 0 < ks and (tc is None or t < tc + 0.6):
        for sgn, yy in ((-1, top_end - 170), (1, bot_end + 170)):
            ax = cx + 290
            g.line(X(ax, yy - 50 * sgn, ax, yy + 30 * sgn), fill=YEL, width=12 * S)
            g.polygon(X(ax - 28, yy + 30 * sgn, ax + 28, yy + 30 * sgn, ax, yy + 70 * sgn), fill=YEL)
    # gas cavity (shrinks back after ~20 min)
    r = 38 * kg * (1 - kb)
    if r > 2:
        g.ellipse(X(cx - r, mid - r, cx + r, mid + r), fill=(255, 255, 255, 235), outline=INK, width=5 * S)
        g.ellipse(X(cx - r * 0.45, mid - r * 0.55, cx - r * 0.1, mid - r * 0.2), fill=(255, 255, 255, 255))
    # ÇIT burst
    if tc is not None and tc <= t < tc + 1.4:
        _burst(g, (cx + 250) * S, (mid - 40) * S, 110 * S, "ÇIT!", (t - tc) / 1.4 * 4, S)
    # 20 min dial
    tt = _bt(spec, cue, "timer")
    if tt is not None and t >= tt:
        k = _kk(t, tt, 0.3)
        dx, dy, rr = cx - 300, mid, 92 * _arrive(k, 0.3)
        g.ellipse(X(dx - rr, dy - rr, dx + rr, dy + rr), fill=(255, 255, 255), outline=INK, width=7 * S)
        sweep = 360 * min(1, (t - tt) / 2.2)
        g.pieslice(X(dx - rr + 14, dy - rr + 14, dx + rr - 14, dy + rr - 14), -90, -90 + sweep, fill=YEL)
        fs = 44 * S
        g.text((dx * S, (dy + 14) * S), "20 DK", font=_f(fs), fill=INK, anchor="ms")
    L = L.resize((w, ih), Image.LANCZOS)
    im.alpha_composite(L, (0, y0))
    _caption(im, d, spec, t, cue, y0 + ih + 16, w)
    _place(cv, im, (W - w) / 2, TOP, (t - t_in) / 0.35)


def _hand(g, cx, cy, S, sk=SKIN, flip=1):
    """cartoon hand, palm facing the viewer, fingers up"""
    X = lambda *v: [c * S for c in v]
    for i, (dx, ln) in enumerate(((-54, 104), (-18, 124), (18, 118), (54, 96))):
        x = cx + dx * flip
        g.rounded_rectangle(X(x - 19, cy - 90 - ln, x + 19, cy - 60), 19 * S, fill=sk, outline=INK, width=6 * S)
    tx = cx - 92 * flip
    g.polygon(X(cx - 60 * flip, cy - 20, tx - 30 * flip, cy - 70, tx - 10 * flip, cy - 100, cx - 40 * flip, cy - 70), fill=sk, outline=INK, width=6 * S)
    g.rounded_rectangle(X(cx - 82, cy - 96, cx + 82, cy + 80), 46 * S, fill=sk, outline=INK, width=6 * S)
    g.rectangle(X(cx - 76, cy - 92, cx + 76, cy - 60), fill=sk)
    for i, dx in enumerate((-54, -18, 18, 54)):  # knuckle creases
        x = cx + dx * flip
        g.arc(X(x - 12, cy - 74, x + 12, cy - 58), 200, 340, fill=(190, 130, 100), width=4 * S)


def hands(cv, spec, t, t_in, cue):
    """the knuckle experiment: one hand cracked for years, the other never — neither got arthritis"""
    w, ih, S = 900, 470, 2
    im, d, y0 = sticker(w, ih + 150, spec.get("title", "DENEY"))
    L = Image.new("RGBA", (w * S, ih * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(L)
    tl, tr, tres = _bt(spec, cue, "left"), _bt(spec, cue, "right"), _bt(spec, cue, "result")
    for i, (cx, lab, tk) in enumerate(((235, "SOL EL", tl), (665, "SAĞ EL", tr))):
        on = tk is not None and t >= tk
        _hand(g, cx, 300, S, SKIN if on or tk is None else (150, 130, 140), 1 if i == 0 else -1)
        fs = 40 * S
        g.rounded_rectangle(X2(cx - 110, 20, cx + 110, 84, S), 32 * S, fill=YEL if on else (90, 84, 140), outline=INK, width=6 * S)
        g.text((cx * S, (52 + 14) * S), lab, font=_f(fs), fill=INK, anchor="ms")
        if i == 0 and on and (tres is None or t < tres):  # years of cracking: little ÇIT pops over the knuckles
            for j in range(4):
                ph = ((t - tk) * 1.6 + j * 0.25) % 1
                if ph < 0.35:
                    _burst(g, (cx - 54 + 36 * j) * S, (165 - 30 * (j % 2)) * S, 46 * S, "çıt", ph / 0.35 * 2, S)
        if tres is not None and t >= tres:  # verdict on both hands
            k = _kk(t, tres + 0.25 * i, 0.3)
            rr = 52 * _arrive(k, 0.35)
            if k > 0:
                g.ellipse(X2(cx + 60 - rr, 380 - rr, cx + 60 + rr, 380 + rr, S), fill=COL["green"], outline=INK, width=6 * S)
                g.line(X2(cx + 60 - 22, 382, cx + 60 - 4, 400, S) + X2(cx + 60 + 26, 358, S), fill=(255, 255, 255), width=10 * S, joint="curve")
    L = L.resize((w, ih), Image.LANCZOS)
    im.alpha_composite(L, (0, y0))
    _caption(im, d, spec, t, cue, y0 + ih + 16, w)
    _place(cv, im, (W - w) / 2, TOP, (t - t_in) / 0.35)


def X2(*v):
    S = v[-1]
    return [c * S for c in v[:-1]]


def _bez(p0, p1, p2, p3, n=40):
    return [tuple((1 - u) ** 3 * p0[j] + 3 * (1 - u) ** 2 * u * p1[j] + 3 * (1 - u) * u * u * p2[j] + u ** 3 * p3[j] for j in (0, 1))
            for u in (i / n for i in range(n + 1))]


def artery(cv, spec, t, t_in, cue):
    """neck arteries to the brain: flow → forced twist → tear → clot → stroke risk"""
    w, ih, S = 900, 600, 2
    im, d, y0 = sticker(w, ih + 150, spec.get("title", "BOYNUNDA NE VAR?"))
    L = Image.new("RGBA", (w * S, ih * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(L)
    tf, tw_, tt, tc, ts = (_bt(spec, cue, k) for k in ("flow", "twist", "tear", "clot", "stroke"))
    cx = 450
    SIL = (196, 188, 255)
    # shoulders + neck
    g.rounded_rectangle(X2(cx - 260, 470, cx + 260, 660, S), 110 * S, fill=SIL, outline=INK, width=6 * S)
    g.rectangle(X2(cx - 62, 270, cx + 62, 500, S), fill=SIL, outline=INK, width=6 * S)
    # head on its own layer so it can be twisted
    H_ = Image.new("RGBA", (w * S, ih * S), (0, 0, 0, 0))
    h = ImageDraw.Draw(H_)
    hx, hy = cx + 10, 170
    h.ellipse(X2(hx - 150, hy - 150, hx + 150, hy + 140, S), fill=SIL, outline=INK, width=6 * S)
    h.polygon(X2(hx + 140, hy - 10, hx + 178, hy + 40, hx + 136, hy + 52, S), fill=SIL, outline=INK, width=6 * S)  # nose
    h.ellipse(X2(hx + 62, hy - 30, hx + 86, hy - 6, S), fill=INK)  # eye
    h.ellipse(X2(hx - 40, hy - 10, hx + 2, hy + 44, S), fill=SIL, outline=INK, width=5 * S)  # ear
    stroke_k = _kk(t, ts, 0.5)
    bcol = tuple(int(255 * (1 - stroke_k) + 130 * stroke_k) if i == 0 else int(c * (1 - stroke_k) + 120 * stroke_k)
                 for i, c in enumerate((255, 150, 185)))
    h.ellipse(X2(hx - 105, hy - 120, hx + 95, hy - 10, S), fill=bcol, outline=INK, width=5 * S)  # brain
    for k_ in range(3):
        h.arc(X2(hx - 80 + 50 * k_, hy - 100, hx - 20 + 50 * k_, hy - 40, S), 200, 340, fill=INK, width=4 * S)
    if ts is not None and t >= ts and int(t * 4) % 2 == 0:
        h.ellipse(X2(hx - 30, hy - 100, hx + 60, hy - 30, S), outline=COL["red"], width=8 * S)
    rot = 0.0
    if tw_ is not None and t >= tw_:
        u = (t - tw_) / 0.9
        rot = 22 * math.sin(min(1, u) * math.pi) * (1 if u < 1 else 0)
    if rot:
        H_ = H_.rotate(rot, center=(cx * S, 290 * S), resample=Image.BICUBIC)
    L.alpha_composite(H_)
    # arteries (always drawn, glow red once "flow" is said)
    kf = _kk(t, tf, 0.5)
    paths = [_bez((cx - 22, 600), (cx - 22, 420), (cx - 30, 300), (hx - 40, hy - 70)),
             _bez((cx + 22, 600), (cx + 22, 420), (cx + 30, 300), (hx + 30, hy - 70))]
    for pts in paths:
        q = [(x * S, y * S) for x, y in pts]
        g.line(q, fill=INK, width=20 * S, joint="curve")
        g.line(q, fill=BLOOD if kf > 0 else (120, 90, 120), width=12 * S, joint="curve")
    tear_i = 18  # tear point index along the path (inside the neck)
    if kf > 0:  # blood cells flowing up
        stop = tc is not None and t >= tc
        for pts in paths:
            for j in range(6):
                u = ((t * 0.5 + j / 6) % 1)
                i = int(u * (len(pts) - 1))
                if stop and i > tear_i:
                    continue
                x, y = pts[i]
                g.ellipse(X2(x - 7, y - 7, x + 7, y + 7, S), fill=(255, 210, 215))
    tx_, ty_ = paths[0][tear_i]
    if tt is not None and t >= tt:  # tear: zigzag + flash
        k = _kk(t, tt, 0.25)
        zz = [(tx_ - 30 + 12 * i, ty_ + (-14 if i % 2 else 14)) for i in range(6)]
        g.line([(x * S, y * S) for x, y in zz], fill=YEL, width=int(8 * S * k) or 1)
        if t - tt < 0.5:
            rr = 30 + 90 * (t - tt) / 0.5
            g.ellipse(X2(tx_ - rr, ty_ - rr, tx_ + rr, ty_ + rr, S), outline=(255, 255, 255, int(255 * (1 - (t - tt) / 0.5))), width=6 * S)
    if tc is not None and t >= tc:  # clot grows at the tear
        rr = 26 * _kk(t, tc, 0.8)
        g.ellipse(X2(tx_ - rr, ty_ - rr * 1.2, tx_ + rr, ty_ + rr * 1.2, S), fill=(110, 12, 30), outline=INK, width=5 * S)
    L = L.resize((w, ih), Image.LANCZOS)
    im.alpha_composite(L, (0, y0))
    _caption(im, d, spec, t, cue, y0 + ih + 16, w)
    _place(cv, im, (W - w) / 2, TOP, (t - t_in) / 0.35)


# how much each card softens the world behind it
BLUR = {"joint": 0.8, "hands": 0.8, "artery": 0.8, "doc": 1.0, "hook": 0.9, "alert": 0.9, "stat": 0.7, "scan": 0.5, "stack": 0.6, "timeline": 0.2, "checklist": 0.3}

KINDS = {"scan": scan, "stack": stack, "hook": hook, "alert": hook, "checklist": checklist, "stat": stat, "doc": doc,
         "timeline": timeline, "joint": joint, "hands": hands, "artery": artery}
DOC = {"scan": "kamera vizörü plakayı okur (tarama çizgisi → yeşil çerçeve), altında rows [[ANCHOR, 'ETİKET', renk]] satırları çıkar",
       "stack": "aynı ücretin katlanması: cols [[ANCHOR, 'AŞAMA', blok sayısı, 'ALT YAZI', renk]] (her blok bir ücret; 1, 2, 5 gibi), title",
       "hook": "dolandırıcılık mesajı: telefonda mesaj, linke olta iner, 'OLTA!' damgası: text, verdict, verdict_at ANCHOR",
       "checklist": "kural listesi: yeşil tikli etiketler söylendikçe eklenir: title, items [[ANCHOR, 'MADDE']] (en fazla 5)",
       "stat": "büyük sayı sayarak artar: label, from, to, unit (%, ₺, °C…), color, sub, at ANCHOR",
       "doc": "belge (ödeme emri, fatura): title, rows [[etiket, değer]], total [etiket, from, to, birim, ANCHOR]",
       "timeline": "sıralı aşamalar (etiket satırları yanar): title, steps [[ANCHOR, 'AŞAMA', 'SONUÇ', renk]]",
       "joint": "eklemin içi (kemik uçları, sıvı, gaz boşluğu): beats {fluid, stretch, gas, crack, timer, back: ANCHOR}, labels [[ANCHOR, 'ALT YAZI', renk]]",
       "hands": "iki el deneyi (biri çıtlattı, biri çıtlatmadı, sonuç): beats {left, right, result: ANCHOR}, labels [[ANCHOR, 'ALT YAZI', renk]]",
       "artery": "baştan boyuna atardamar (akış, ani bükme, yırtık, pıhtı, beyin): beats {flow, twist, tear, clot, stroke: ANCHOR}, labels [[ANCHOR, 'ALT YAZI', renk]]"}


def blur_bg(cv, k):
    """soft depth of field behind a card (k 0..1), cheap: quarter-res blur"""
    if k <= 0.02:
        return cv
    small = cv.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2 + 4 * k))
    b = small.resize((W, H), Image.BILINEAR)
    if k < 1:
        b = Image.blend(cv, b, k)
    b.alpha_composite(Image.new("RGBA", (W, H), (8, 6, 24, int(70 * k))))
    return b
