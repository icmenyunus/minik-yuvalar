"""Avel full puppet (built on the user's own cut-out so the character stays the same).

Layers: lower body (fixed) · upper body (leans) · head (tilts / nods / turns, features redrawn every frame)
· two IK arms with posable hands (fist, point, open, palm, peace, thumb) that can hold props.

pose = dict(expr="neutral", look=(0,0), blink=0..1, talk=0..1, tilt=deg, nod=px, turn=px, lean=deg,
            shrug=0..1, extras=("blush","sweat","vein","tears"), R=arm, L=arm)
arm  = dict(at=(x,y) cut coords, hand="fist|point|open|palm|peace|thumb", rot=deg, upright=bool,
            bend=±1, prop=RGBA, prop_rot=deg, prop_off=(x,y), prop_front=False, hs=hand scale)
R = arm on the viewer's right, L = viewer's left. at=None → arm hanging."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from art import _cut, ell, OL, SK, EYE_L, EYE_R, ER, MOUTH_C, GREEN, GREEN_D

K = 2                 # supersampling
PAD, TOP = 330, 90    # transparent margins (cut units) so hands can leave the body outline
ANCHOR = (243 + PAD, 1049 + TOP)   # feet centre inside the returned image (cut units)
SHOULDER = {"R": (382, 304), "L": (104, 304)}
REST = {"R": (452, 640), "L": (34, 640)}
BEND = {"R": 1, "L": -1}
L1, L2, W_ARM = 150, 175, 78
NECK = (243, 252)
WAIST = (243, 640)
WHITE_E = (244, 243, 239, 255)
MOUTH_D = (85, 18, 12, 255)
TONGUE = (214, 110, 110, 255)
SK_D = (205, 148, 112, 255)


def s(v):
    return int(round(v * K))


def P(x, y):
    return (s(x + PAD), s(y + TOP))


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


# ----------------------------------------------------------------------------- base layers
@lru_cache(maxsize=1)
def _layers():
    c = _cut()
    big = Image.new("RGBA", (s(c.width + 2 * PAD), s(c.height + TOP)), (0, 0, 0, 0))
    big.alpha_composite(c.resize((s(c.width), s(c.height)), Image.LANCZOS), (s(PAD), s(TOP)))
    a = np.array(big).astype(np.int16)
    hh, ww = a.shape[:2]
    ys, xs = np.mgrid[0:hh, 0:ww]
    yc, xc = ys / K - TOP, xs / K - PAD
    R_, G_, B_, A_ = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    greenish = (G_ > R_ + 8) & (G_ > B_ + 4)
    face = ((xc - 243) / 108) ** 2 + ((yc - 170) / 92) ** 2 <= 1
    head_m = (A_ > 0) & ~greenish & ((yc < 200) | face) & (yc < 266)
    head = np.zeros_like(a)
    head[head_m] = a[head_m]
    body = a.copy()
    body[head_m] = 0
    fill_neck = head_m & (yc >= 200) & (xc > 182) & (xc < 304)
    fill_hood = head_m & (yc >= 200) & ~fill_neck
    body[fill_neck] = SK_D
    body[fill_hood] = GREEN_D
    head_im = Image.fromarray(head.astype(np.uint8), "RGBA")
    body_im = Image.fromarray(body.astype(np.uint8), "RGBA")
    # erase baked features from the head (redrawn per frame)
    d = ImageDraw.Draw(head_im)
    for (cx, cy) in (EYE_L, EYE_R):
        ell(d, *P(cx, cy), s(ER + 3), s(ER + 3), fill=SK)
    for cx in (199, 277):
        ell(d, *P(cx, 116), s(25), s(11), fill=SK)
    ell(d, *P(235, 182), s(16), s(12), fill=SK)
    ell(d, *P(*MOUTH_C), s(35), s(19), fill=SK)
    # remove both arms from the body
    edges = {"R": [(374, 262), (381, 330), (386, 420), (389, 520), (392, 600), (394, 646)],
             "L": [(112, 262), (105, 335), (98, 420), (91, 500), (87, 570), (89, 646)]}
    mask = Image.new("L", body_im.size, 0)
    md = ImageDraw.Draw(mask)
    md.polygon([P(*p) for p in edges["R"] + [(560, 646), (560, 230), (400, 245)]], fill=255)
    md.polygon([P(*p) for p in edges["L"] + [(-80, 646), (-80, 230), (86, 245)]], fill=255)
    body_im.putalpha(Image.composite(Image.new("L", body_im.size, 0), body_im.getchannel("A"), mask))
    bd = ImageDraw.Draw(body_im)
    for e in edges.values():
        bd.line([P(*p) for p in e[1:]], fill=OL, width=s(3.2), joint="curve")
    # split body: upper (leans) / lower (fixed). Pants are extended up under the hoodie hem.
    cut_y = s(646 + TOP)
    lower = Image.new("RGBA", body_im.size, (0, 0, 0, 0))
    lower.alpha_composite(body_im.crop((0, cut_y, body_im.width, body_im.height)), (0, cut_y))
    row = body_im.crop((0, s(660 + TOP), body_im.width, s(661 + TOP)))
    lower.alpha_composite(row.resize((body_im.width, s(60))), (0, s(600 + TOP)))
    upper = body_im.crop((0, 0, body_im.width, s(662 + TOP)))
    hb = (s(120 + PAD), 0, s(372 + PAD), s(275 + TOP))
    return head_im.crop(hb), hb[:2], upper, lower


# ----------------------------------------------------------------------------- hands
FQ = 6


def _hand_canvas():
    R = 72
    im = Image.new("RGBA", (2 * R * FQ, 2 * R * FQ), (0, 0, 0, 0))
    q = lambda x, y: (R * FQ + x * FQ, R * FQ + y * FQ)
    return im, ImageDraw.Draw(im), q


def _shape(d, q, sh, col, g):
    if sh[0] == "rr":
        _, x0, y0, x1, y1, r = sh
        d.rounded_rectangle((*q(x0 - g, y0 - g), *q(x1 + g, y1 + g)), radius=(r + g) * FQ, fill=col)
    else:  # capsule
        _, (x0, y0), (x1, y1), w = sh
        rw = (w / 2 + g) * FQ
        d.line((*q(x0, y0), *q(x1, y1)), fill=col, width=int(2 * rw))
        for (x, y) in ((x0, y0), (x1, y1)):
            cx, cy = q(x, y)
            d.ellipse((cx - rw, cy - rw, cx + rw, cy + rw), fill=col)


def _union(d, q, shapes):
    for g, col in ((3.2, OL), (0, SK)):
        for sh in shapes:
            _shape(d, q, sh, col, g)


def _cap(p0, ang, ln, w):
    return ("cap", p0, (p0[0] + ln * math.cos(math.radians(ang)), p0[1] + ln * math.sin(math.radians(ang))), w)


@lru_cache(maxsize=16)
def hand_sprite(kind):
    """hand with fingers along +x, thumb on the -y side, origin = grip / palm centre"""
    im, d, q = _hand_canvas()
    line = lambda pts, w=1.8: d.line([q(*p) for p in pts], fill=OL, width=int(w * FQ))
    crease = (200, 145, 110, 255)
    if kind in ("fist", "point"):
        fingers = [("rr", -3, -20 + 10.5 * i, 24 - (2 if i in (0, 3) else 0), -9.5 + 10.5 * i, 5.2) for i in range(4)]
        if kind == "point":
            fingers[0] = ("cap", (-2, -14.8), (46, -14.8), 10.4)
        _union(d, q, [("rr", -30, -21, 8, 21, 15)] + fingers)
        for i in range(1, 4):
            y = -20 + 10.5 * i
            line([(4, y), (21 - (2 if i in (1, 3) else 0), y)])
        for i, f in enumerate(fingers):
            if f[0] == "rr":
                d.arc((*q(f[3] - 9, f[2] + 1.5), *q(f[3] - 1, f[4] - 1.5)), 90, 270, fill=crease, width=int(1.2 * FQ))
        if kind == "point":
            d.arc((*q(38, -19), *q(44, -10.5)), 270, 90, fill=crease, width=int(1.1 * FQ))
        _union(d, q, [("rr", -20, -30, 14, -18, 6)])
        d.arc((*q(-26, -30), *q(-6, -14)), 270, 330, fill=OL, width=int(1.6 * FQ))
    elif kind == "thumb":
        _union(d, q, [("rr", -26, -17, 13, 20, 12)])
        for x in (-16.5, -7, 2.5):
            line([(x, -6), (x, 18)])
        for x in (-21, -11.7, -2.3, 7.5):
            d.arc((*q(x - 4.5, 10), *q(x + 4.5, 19)), 0, 180, fill=crease, width=int(1.2 * FQ))
        _union(d, q, [("cap", (-4, -12), (30, -12), 12.5)])
        d.arc((*q(23, -16.5), *q(31, -7.5)), 300, 60, fill=crease, width=int(1.2 * FQ))
        line([(-10, -6), (2, -6)], 1.5)
    else:  # open / palm / peace
        if kind == "open":
            spec = [(-14.5, -13, 27), (-4.8, -4, 31), (4.8, 4, 30), (14.5, 12, 24)]
            thumb = _cap((-14, -15), -58, 22, 11)
        elif kind == "palm":
            spec = [(-14.4, -2, 27), (-4.8, 0, 31), (4.8, 0, 30), (14.4, 2, 24)]
            thumb = _cap((-14, -15), -35, 18, 11)
        else:  # peace
            spec = [(-14.5, -16, 30), (-4.8, 2, 32), (4.8, 0, 9), (14.5, 4, 8)]
            thumb = _cap((-14, -13), -20, 14, 11)
        fingers = [_cap((2, y), a, ln, 9.6) for (y, a, ln) in spec]
        _union(d, q, [("rr", -28, -19, 6, 19, 12)] + fingers + [thumb])
        for (y1, a1, _), (y2, a2, _) in zip(spec, spec[1:]):
            ym = (y1 + y2) / 2
            ln = 14 if kind == "palm" else 7
            line([(1, ym), (1 + ln, ym + ln * math.sin(math.radians((a1 + a2) / 2)))], 1.6)
        d.arc((*q(-20, -9), *q(-2, 13)), 120, 200, fill=crease, width=int(1.2 * FQ))
    return im


@lru_cache(maxsize=16)
def _hand_small(kind):
    """[CHANGED] hand pre-scaled to render size once (rotating the big sprite every frame was slow)"""
    h = hand_sprite(kind)
    return h.resize((s(h.width / FQ * 1.2), s(h.height / FQ * 1.2)), Image.LANCZOS)


def _put_hand(im, kind, center, ang, rot, upright, side, scale):
    spr = _hand_small(kind)
    if upright:
        spr = spr.rotate(90 - rot, resample=Image.BICUBIC)
        if side == "L":
            spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    else:
        if math.cos(ang) < 0:
            spr = spr.transpose(Image.FLIP_TOP_BOTTOM)
        spr = spr.rotate(-math.degrees(ang) + rot, resample=Image.BICUBIC)
    if scale < 0.99:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    c = P(*center)
    im.alpha_composite(spr, (int(c[0] - spr.width / 2), int(c[1] - spr.height / 2)))


# ----------------------------------------------------------------------------- arms
def ik(side, target, bend):
    sx, sy = SHOULDER[side]
    dx, dy = target[0] - sx, target[1] - sy
    dist = max(30, min(L1 + L2 - 1, math.hypot(dx, dy)))
    a = math.atan2(dy, dx)
    b = math.acos(clamp((L1 ** 2 + dist ** 2 - L2 ** 2) / (2 * L1 * dist), -1, 1))
    if bend is None:  # elbow goes outward / downward, never across the face
        sgn = 1 if side == "R" else -1
        bend = max((1, -1), key=lambda bb: sgn * math.cos(a - bb * b) + 0.8 * math.sin(a - bb * b))
    ua = a - bend * b
    return (sx + L1 * math.cos(ua), sy + L1 * math.sin(ua)), (sx + dist * math.cos(a), sy + dist * math.sin(a))


def _tube(d, pts, w, fill):
    pp = [P(*p) for p in pts]
    for col, ww in ((OL, w + 7), (fill, w)):
        d.line(pp, fill=col, width=s(ww), joint="curve")
        for p in pp:
            r = s(ww) / 2
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)


def draw_arm(im, side, spec):
    spec = spec or {}
    at = spec.get("at")
    elbow, hd = ik(side, at or REST[side], spec.get("bend") if at else BEND[side])
    ang = math.atan2(hd[1] - elbow[1], hd[0] - elbow[0])
    wrist = (hd[0] - 34 * math.cos(ang), hd[1] - 34 * math.sin(ang))
    sgn = 1 if side == "R" else -1
    sh = (SHOULDER[side][0] + 4 * sgn, SHOULDER[side][1] + 6)
    kind = spec.get("hand", "fist")
    upright = spec.get("upright", kind in ("open", "palm", "peace", "thumb"))
    rot = spec.get("rot", 0)
    if upright and at is not None:  # palm sits on the cuff, fingers point "up" turned by rot
        u = math.radians(-90 + rot * sgn)
        hd = (wrist[0] + 30 * math.cos(u), wrist[1] + 30 * math.sin(u))
    prop = spec.get("prop")

    def put_prop():
        th = math.radians(spec.get("prop_rot", 0))
        ox, oy = spec.get("prop_off", (0, 0))
        ox, oy = ox * math.cos(th) + oy * math.sin(th), -ox * math.sin(th) + oy * math.cos(th)
        p = prop.resize((s(prop.width), s(prop.height)), Image.LANCZOS).rotate(spec.get("prop_rot", 0), expand=True, resample=Image.BICUBIC)
        c = P(hd[0] + ox, hd[1] + oy)
        im.alpha_composite(p, (int(c[0] - p.width / 2), int(c[1] - p.height / 2)))

    if prop is not None and not spec.get("prop_front"):
        put_prop()
    d = ImageDraw.Draw(im)
    _tube(d, [sh, elbow, wrist], W_ARM, GREEN)
    ell(d, *P(sh[0] - 6 * sgn, sh[1] + 2), s(W_ARM / 2 - 2), s(W_ARM / 2 - 2), fill=GREEN)
    d.line([P(*elbow), P(*wrist)], fill=GREEN, width=s(W_ARM - 1))
    nx, ny = -math.sin(ang), math.cos(ang)
    for col, ww in ((OL, 24), (GREEN_D, 17)):
        a1 = (wrist[0] + nx * (W_ARM / 2 + 1), wrist[1] + ny * (W_ARM / 2 + 1))
        a2 = (wrist[0] - nx * (W_ARM / 2 + 1), wrist[1] - ny * (W_ARM / 2 + 1))
        d.line([P(*a1), P(*a2)], fill=col, width=s(ww))
    if prop is not None and spec.get("prop_front"):
        put_prop()
    if at is not None and spec.get("hs", 1) > 0.05:
        _put_hand(im, kind, hd, ang, rot, upright, side, spec.get("hs", 1))


# ----------------------------------------------------------------------------- face
#           eyes (L, R)                         brows (raise, tilt) L,R        mouth       extras
EXPR = {
    "neutral":  (("open", "open"),               ((0, 0), (0, 0)),             "smile",    ()),
    "happy":    (("happy", "happy"),             ((3, -1), (3, -1)),           "grin",     ()),
    "laugh":    (("happy", "happy"),             ((5, -3), (5, -3)),           "laugh",    ()),
    "smug":     (("half", "half"),               ((-1, 3), (6, -4)),           "smirk",    ()),
    "shock":    (("wide", "wide"),               ((9, -3), (9, -3)),           "O",        ()),
    "sad":      (("sad", "sad"),                 ((2, -9), (2, -9)),           "frown",    ()),
    "cry":      (("happy_down", "happy_down"),   ((2, -10), (2, -10)),         "sad_open", ("tears",)),
    "angry":    (("angry", "angry"),             ((-4, 11), (-4, 11)),         "grit",     ("vein",)),
    "disgust":  (("squint", "squint"),           ((-3, 7), (2, -2)),           "wavy",     ()),
    "confused": (("open", "open"),               ((-2, 4), (8, -5)),           "flat",     ()),
    "thinking": (("open", "open"),               ((1, 1), (7, -4)),            "smirk",    ()),
    "bored":    (("bored", "bored"),             ((-2, 0), (-2, 0)),           "flat",     ()),
    "scared":   (("wide", "wide"),               ((7, -9), (7, -9)),           "wavy",     ("sweat",)),
    "wink":     (("happy", "open"),              ((1, 0), (6, -3)),            "grin",     ()),
    "shy":      (("happy", "happy"),             ((2, -5), (2, -5)),           "wavy",     ("blush", "sweat")),
    "pain":     (("pain", "pain"),               ((-2, 8), (-2, 8)),           "wavy",     ()),
    "idea":     (("wide", "wide"),               ((8, -2), (8, -2)),           "grin",     ()),
    "closed":   (("closed", "closed"),           ((0, -3), (0, -3)),           "flat",     ()),
    "drink":    (("closed", "closed"),           ((2, -2), (2, -2)),           "o",        ()),
    "cough":    (("pain", "pain"),               ((-2, 6), (-2, 6)),           "O",        ()),
    "nope":     (("half", "half"),               ((-1, 4), (4, -2)),           "flat",     ()),
}
#               lid_outer, lid_inner (0..1 from top), bottom lid
EYE_LIDS = {"open": (0, 0, 0), "half": (0.42, 0.42, 0), "bored": (0.52, 0.52, 0.08), "sad": (0.22, 0.02, 0),
            "angry": (0.05, 0.38, 0), "squint": (0.34, 0.34, 0.22), "wide": (0, 0, 0)}


def _eye(d, side, kind, look, blink, tx):
    cx, cy = (EYE_L if side == "L" else EYE_R)
    cx += tx
    inner = 1 if side == "L" else -1
    if blink > 0.4 and kind in EYE_LIDS:
        kind = "closed"
    if kind == "happy":
        d.arc((*P(cx - 18, cy - 4), *P(cx + 18, cy + 22)), 200, 340, fill=OL, width=s(4.5))
        return
    if kind == "happy_down":
        d.arc((*P(cx - 18, cy - 18), *P(cx + 18, cy + 6)), 20, 160, fill=OL, width=s(4.5))
        return
    if kind == "closed":
        d.arc((*P(cx - ER + 4, cy - 8), *P(cx + ER - 4, cy + 10)), 20, 160, fill=OL, width=s(4))
        return
    if kind == "pain":
        sg = inner
        d.line([P(cx - 13 * sg, cy - 12), P(cx + 10 * sg, cy), P(cx - 13 * sg, cy + 12)], fill=OL, width=s(5), joint="curve")
        return
    r = ER + 2 if kind == "wide" else ER - 1
    ell(d, *P(cx, cy), s(r), s(r), fill=WHITE_E, outline=OL, width=s(3))
    pr = 4.5 if kind == "wide" else 6
    lx, ly = look
    ell(d, *P(cx + 2 + lx, cy + 2 + ly), s(pr), s(pr), fill=OL)
    lo, li, lb = EYE_LIDS[kind]
    if lo or li:
        xo, xi = cx - inner * (r + 2), cx + inner * (r + 2)
        yo, yi = cy - r + 2 * r * lo, cy - r + 2 * r * li
        d.polygon([P(xo, cy - r - 4), P(xi, cy - r - 4), P(xi, yi), P(xo, yi if False else yo)], fill=SK)
        pts = []
        for k in range(41):
            x = xo + (xi - xo) * k / 40
            y = yo + (yi - yo) * k / 40
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                pts.append(P(x, y))
        if len(pts) > 1:
            d.line(pts, fill=OL, width=s(3.4))
    if lb:
        yb = cy + r - 2 * r * lb
        d.rectangle((*P(cx - r - 2, yb), *P(cx + r + 2, cy + r + 4)), fill=SK)
        w = math.sqrt(max(0, r * r - (yb - cy) ** 2))
        d.line((*P(cx - w, yb), *P(cx + w, yb)), fill=OL, width=s(3))


def _brow(d, side, raise_, tilt, tx):
    if side == "L":
        O, I = (180, 120), (218, 112)
    else:
        O, I = (296, 120), (258, 111)
    O = (O[0] + tx, O[1] - raise_ - tilt / 3)
    I = (I[0] + tx, I[1] - raise_ + tilt)
    M = ((O[0] + I[0]) / 2, (O[1] + I[1]) / 2 - 3)
    pts = [P(*O), P(*M), P(*I)]
    d.line(pts, fill=OL, width=s(8), joint="curve")
    for p in (O, I):
        ell(d, *P(*p), s(4), s(4), fill=OL)


def _mouth(d, shape, talk, tx):
    mx, my = MOUTH_C
    mx += tx
    if talk > 0.08:
        if shape in ("grit",):
            h = 6 + 10 * talk
            d.rounded_rectangle((*P(mx - 24, my - 6), *P(mx + 24, my - 6 + h * 2)), radius=s(6), fill=MOUTH_D, outline=OL, width=s(3))
            d.rectangle((*P(mx - 20, my - 4), *P(mx + 20, my + 1)), fill=WHITE_E)
            return
        if shape in ("frown", "sad_open", "wavy"):
            h = 4 + 14 * talk
            d.chord((*P(mx - 22, my - 2), *P(mx + 22, my - 2 + h * 2)), 180, 360, fill=MOUTH_D, outline=OL, width=s(3))
            return
        big = 1.2 if shape in ("grin", "laugh") else 1.0
        h = (4 + 16 * talk) * big
        d.chord((*P(mx - 23 * big, my - 10), *P(mx + 23 * big, my - 10 + h * 2)), 0, 180, fill=MOUTH_D, outline=OL, width=s(3))
        if talk > 0.4:
            ell(d, *P(mx, my - 10 + h * 1.65), s(10), s(5), fill=TONGUE)
        return
    if shape == "smile":
        d.arc((*P(mx - 22, my - 14), *P(mx + 22, my + 8)), 25, 155, fill=OL, width=s(4))
    elif shape == "flat":
        d.line((*P(mx - 15, my), *P(mx + 15, my)), fill=OL, width=s(4))
    elif shape == "frown":
        d.arc((*P(mx - 20, my - 2), *P(mx + 20, my + 22)), 205, 335, fill=OL, width=s(4))
    elif shape == "smirk":
        d.line([P(mx - 18, my + 2), P(mx, my + 2), P(mx + 20, my - 7)], fill=OL, width=s(4), joint="curve")
    elif shape == "o":
        ell(d, *P(mx, my + 2), s(9), s(11), fill=MOUTH_D, outline=OL, width=s(3))
    elif shape == "O":
        ell(d, *P(mx, my + 6), s(15), s(20), fill=MOUTH_D, outline=OL, width=s(3))
        ell(d, *P(mx, my + 18), s(9), s(5), fill=TONGUE)
    elif shape in ("grin", "laugh"):
        w, h = (27, 22) if shape == "grin" else (31, 34)
        top = my - 12
        d.chord((*P(mx - w, top - h), *P(mx + w, top + h)), 0, 180, fill=MOUTH_D, outline=OL, width=s(3))
        ell(d, *P(mx, top + h * 0.72), s(w * 0.5), s(h * 0.22), fill=TONGUE)
        d.chord((*P(mx - w + 3, top - h * 0.38), *P(mx + w - 3, top + h * 0.38)), 0, 180, fill=WHITE_E)
        d.arc((*P(mx - w, top - h), *P(mx + w, top + h)), 0, 180, fill=OL, width=s(3))
        d.line((*P(mx - w, top), *P(mx + w, top)), fill=OL, width=s(3))
    elif shape == "grit":
        d.rounded_rectangle((*P(mx - 24, my - 7), *P(mx + 24, my + 9)), radius=s(5), fill=WHITE_E, outline=OL, width=s(3))
        d.line((*P(mx - 22, my + 1), *P(mx + 22, my + 1)), fill=OL, width=s(2))
        for k in (-12, 0, 12):
            d.line((*P(mx + k, my - 6), *P(mx + k, my + 8)), fill=OL, width=s(2))
    elif shape == "wavy":
        d.line([P(mx - 24 + i * 8, my + (4 if i % 2 else -4)) for i in range(7)], fill=OL, width=s(4), joint="curve")
    elif shape == "sad_open":
        d.chord((*P(mx - 22, my - 6), *P(mx + 22, my + 26)), 180, 360, fill=MOUTH_D, outline=OL, width=s(3))
    elif shape == "tongue":
        d.arc((*P(mx - 22, my - 14), *P(mx + 22, my + 8)), 25, 155, fill=OL, width=s(4))
        d.chord((*P(mx - 6, my - 4), *P(mx + 14, my + 22)), 0, 180, fill=TONGUE, outline=OL, width=s(3))


def _extras(im, extras, tx):
    if not extras:
        return
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if "blush" in extras:
        for x in (182, 304):
            ell(d, *P(x + tx, 192), s(17), s(8), fill=(238, 110, 120, 130))
    if "tears" in extras:
        for (cx, cy) in (EYE_L, EYE_R):
            d.rounded_rectangle((*P(cx + tx - 6, cy + 4), *P(cx + tx + 6, cy + 70)), radius=s(6), fill=(110, 180, 255, 210))
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    if "sweat" in extras:
        x, y = 330, 92
        d.polygon([P(x, y - 22), P(x - 11, y + 2), P(x + 11, y + 2)], fill=(150, 210, 255, 255))
        ell(d, *P(x, y + 4), s(11), s(11), fill=(150, 210, 255, 255), outline=OL, width=s(2.5))
        d.line([P(x - 11, y + 2), P(x, y - 22), P(x + 11, y + 2)], fill=OL, width=s(2.5))
        ell(d, *P(x - 3, y + 2), s(3), s(4), fill=(255, 255, 255, 255))
    if "vein" in extras:
        x, y = 312, 70
        for a in (45, 135, 225, 315):
            ra = math.radians(a)
            d.arc((*P(x + 9 * math.cos(ra) - 8, y + 9 * math.sin(ra) - 8), *P(x + 9 * math.cos(ra) + 8, y + 9 * math.sin(ra) + 8)),
                  a + 100, a + 260, fill=(230, 40, 50, 255), width=s(4.5))


def draw_head(p):
    head0, (hx, hy), _, _ = _layers()
    im = Image.new("RGBA", _layers()[2].size, (0, 0, 0, 0))
    im.paste(head0, (hx, hy))
    d = ImageDraw.Draw(im)
    eyes, brows, mouth, extras = EXPR.get(p.get("expr", "neutral"), EXPR["neutral"])
    tx = p.get("turn", 0)
    look = p.get("look", (0, 0))
    eyes = p.get("eyes", eyes)
    for side, kind in zip(("L", "R"), eyes):
        _eye(d, side, kind, look, p.get("blink", 0), tx)
    for side, (r, t) in zip(("L", "R"), p.get("brows", brows)):
        _brow(d, side, r, t, tx)
    # nose
    nx = 232 + tx * 1.2
    d.arc((*P(nx - 9, 172), *P(nx + 9, 190)), 90, 235, fill=OL, width=s(3))
    d.line([P(nx, 190), P(nx + 8, 190.5), P(nx + 15, 188)], fill=OL, width=s(3), joint="curve")
    _mouth(d, p.get("mouth", mouth), p.get("talk", 0), tx)
    _extras(im, tuple(extras) + tuple(p.get("extras", ())), tx)
    return im



# ----------------------------------------------------------------------------- legs  # [CHANGED] rigged legs
PANTS, PANTS_OL, PANTS_SH = (34, 34, 34, 255), (8, 8, 10, 255), (22, 22, 24, 255)
HIP = {"L": (170, 694), "R": (316, 694)}
FOOT = {"L": (156, 938), "R": (328, 938)}       # ankle, rest
T1, T2 = 124, 124
SHOE_BOX = {"L": (40, 930, 216, 1049), "R": (268, 930, 446, 1049)}


@lru_cache(maxsize=1)
def _shoes():
    c = _cut()
    out = {}
    for side, bx in SHOE_BOX.items():
        im = c.crop(bx)
        a = np.array(im)
        # drop the trouser cuff above the shoe (very dark, low-saturation pixels in the top rows)
        top = a[:26].astype(np.int16)
        keep = (top[..., 0] > top[..., 1] + 30) | (top[..., :3].min(-1) > 170)
        a[:12][~keep[:12], 3] = 0  # only the very top rows; the rest hides under the cuff
        im = Image.fromarray(a, "RGBA")
        out[side] = (im.resize((s(im.width), s(im.height)), Image.LANCZOS), (FOOT[side][0] - bx[0], FOOT[side][1] - bx[1]))
    return out


def _taper(d, p0, p1, w0, w1, col, g=0, cap1=True, cap0=True):
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    a, b = w0 / 2 + g, w1 / 2 + g
    d.polygon([P(p0[0] + nx * a, p0[1] + ny * a), P(p1[0] + nx * b, p1[1] + ny * b),
               P(p1[0] - nx * b, p1[1] - ny * b), P(p0[0] - nx * a, p0[1] - ny * a)], fill=col)
    for (x, y), r, on in ((p0, a, cap0), (p1, b, cap1)):
        if on:
            ell(d, *P(x, y), s(r), s(r), fill=col)


def leg_ik(side, hip, foot, knee=None, fs=1.0):
    if knee is not None:
        return knee
    t1 = T1 * fs
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    dist = max(10, min(t1 + T2 - 0.5, math.hypot(dx, dy)))
    a = math.atan2(dy, dx)
    b = math.acos(clamp((t1 ** 2 + dist ** 2 - T2 ** 2) / (2 * t1 * dist), -1, 1))
    sgn = -1 if side == "L" else 1
    best = max((1, -1), key=lambda bb: sgn * math.cos(a - bb * b))  # knees point outward
    return (hip[0] + t1 * math.cos(a - best * b), hip[1] + t1 * math.sin(a - best * b))


def draw_legs(im, p):
    """draws pelvis + both legs + shoes onto im (2x canvas). p: hip=(dx,dy), LL/LR leg specs"""
    hx, hy = p.get("hip", (0, 0))
    d = ImageDraw.Draw(im)
    joints = {}
    for side in ("L", "R"):
        spec = p.get("leg" + side) or {}
        hip = (HIP[side][0] + hx, HIP[side][1] + hy)
        foot = spec.get("foot", FOOT[side])
        knee = leg_ik(side, hip, foot, spec.get("knee"), spec.get("fs", 1.0))
        joints[side] = (hip, knee, foot, spec)
    # shoes first: trouser cuffs overlap them
    order = p.get("leg_order", ("L", "R"))
    for side in order:
        hip, knee, foot, spec = joints[side]
        spr, (ax, ay) = _shoes()[side]
        rot = spec.get("foot_rot", 0)
        if rot:
            spr = spr.rotate(rot, center=(s(ax), s(ay)), resample=Image.BICUBIC)
        c = P(*foot)
        im.alpha_composite(spr, (int(c[0] - s(ax)), int(c[1] - s(ay))))
    pel = (97 + hx, 628 + hy, 389 + hx, 728 + hy)
    for side in order:
        hip, knee, foot, spec = joints[side]
        for g, col in ((3.2, PANTS_OL), (0, PANTS)):
            _taper(d, hip, knee, 140, 122, col, g)
            _taper(d, knee, (foot[0], foot[1] + 14), 122, 112, col, g, cap1=False)
            if side == order[0]:  # pelvis joins both thighs, drawn with the first leg
                d.rounded_rectangle((*P(pel[0] - g, pel[1] - g), *P(pel[2] + g, pel[3] + g)), radius=s(40 + g), fill=col)
        # gathered jogger cuff  # [CHANGED]
        ang = math.atan2(foot[1] - knee[1], foot[0] - knee[0])
        c0 = (foot[0] - 16 * math.cos(ang), foot[1] - 16 * math.sin(ang))
        c1 = (foot[0] + 12 * math.cos(ang), foot[1] + 12 * math.sin(ang))
        for g, col in ((3.2, PANTS_OL), (0, PANTS)):
            _taper(d, c0, c1, 118, 112, col, g, cap1=False, cap0=False)
        nx, ny = -math.sin(ang), math.cos(ang)
        cx, cy = foot[0] - 12 * math.cos(ang), foot[1] - 12 * math.sin(ang)
        d.line([P(cx + nx * 52, cy + ny * 52), P(cx - nx * 52, cy - ny * 52)], fill=PANTS_SH, width=s(3))
    # crotch line between legs (from pelvis down) when legs are apart
    d.line([P(243 + hx, 700 + hy), P(243 + hx, 728 + hy)], fill=PANTS_SH, width=s(3))

# ----------------------------------------------------------------------------- full figure
def draw(p=None):
    """RGBA of Avel in pose p at cut-out scale, with PAD/TOP margins (feet at ANCHOR)."""
    p = p or {}
    _, _, upper0, lower0 = _layers()
    up = upper0.copy()
    head = draw_head(p)
    tilt, nod, shrug = p.get("tilt", 0), p.get("nod", 0), p.get("shrug", 0)
    hb = (s(PAD + 40), 0, s(PAD + 450), s(TOP + 320))  # [CHANGED] transform only the head region (speed)
    hc = head.crop(hb)
    turn = p.get("turn", 0)
    if abs(turn) > 4:  # [CHANGED] 3/4 head turn: squeeze the head a little toward the turn side
        k = 1 - 0.004 * abs(turn)
        sq = hc.resize((int(hc.width * k), hc.height), Image.BILINEAR)
        hc2 = Image.new("RGBA", hc.size, (0, 0, 0, 0))
        hc2.alpha_composite(sq, (int((hc.width - sq.width) * (0.5 + 0.5 * (1 if turn > 0 else -1))), 0))
        hc = hc2
    if tilt:
        hc = hc.rotate(tilt, center=(P(*NECK)[0] - hb[0], P(*NECK)[1] - hb[1]), resample=Image.BILINEAR)
    if shrug:  # shoulders rise: shift torso up, head stays
        up2 = Image.new("RGBA", up.size, (0, 0, 0, 0))
        up2.alpha_composite(up, (0, -s(8 * shrug)))
        up = up2
    up.alpha_composite(hc, (hb[0], s(nod + 10 * shrug) - 0)) if s(nod + 10 * shrug) >= 0 else \
        up.alpha_composite(hc.crop((0, -s(nod + 10 * shrug), hc.width, hc.height)), (hb[0], 0))
    for side in p.get("arm_order", ("L", "R")):
        spec = p.get(side)
        if shrug and not (spec and spec.get("at")):
            spec = dict(spec or {}, at=(REST[side][0], REST[side][1] - 8 * shrug), hs=0, bend=BEND[side])
        draw_arm(up, side, spec)
    rigged = "legL" in p or "legR" in p or p.get("hip", (0, 0)) != (0, 0)
    if rigged:  # [CHANGED] legs move → draw them, upper body rides on the pelvis
        out = Image.new("RGBA", lower0.size, (0, 0, 0, 0))
        draw_legs(out, p)
    else:
        out = lower0.copy()
    hx, hy = p.get("hip", (0, 0))
    ox, oy = s(hx), s(hy)
    lean = p.get("lean", 0)
    if lean:  # [CHANGED] rotate only the occupied area (speed)
        bb = up.getbbox()
        bb = (max(0, bb[0] - 80), max(0, bb[1] - 80), min(up.width, bb[2] + 80), up.height)
        c = up.crop(bb).rotate(lean, center=(P(*WAIST)[0] - bb[0], P(*WAIST)[1] - bb[1]), resample=Image.BILINEAR)
        _paste2(out, c, bb[0] + ox, bb[1] + oy)
    else:
        _paste2(out, up, ox, oy)
    if p.get("flip"):
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    return out.reduce(K)


def _paste2(dst, src, x, y):
    l, t = max(0, -x), max(0, -y)
    r, b = min(src.width, dst.width - x), min(src.height, dst.height - y)
    if r > l and b > t:
        dst.alpha_composite(src.crop((l, t, r, b)), (x + l, y + t))


def place(cv, img, cx, bottom, scale, hop=0, squash=0.0, dx=0):
    """paste a draw() result so Avel's feet sit at (cx, bottom); hop = px up, squash -1..1"""
    sx, sy = scale * (1 + 0.12 * squash), scale * (1 - 0.12 * squash)
    im = img.resize((int(img.width * sx), int(img.height * sy)), Image.BILINEAR)
    x = int(cx + dx - ANCHOR[0] * sx)
    y = int(bottom - hop - ANCHOR[1] * sy)
    cv.alpha_composite(im, (x, y)) if x >= 0 and y >= 0 and x + im.width <= cv.width and y + im.height <= cv.height \
        else _safe(cv, im, x, y)


def _safe(cv, im, x, y):
    l, t = max(0, -x), max(0, -y)
    r, b = min(im.width, cv.width - x), min(im.height, cv.height - y)
    if r > l and b > t:
        cv.alpha_composite(im.crop((l, t, r, b)), (x + l, y + t))


# ----------------------------------------------------------------------------- gestures
def _ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def _w(t, f, a=1.0):
    return a * math.sin(t * f)


def _attack(t, a=0.09, r=0.30):
    """[CHANGED] motion-design (Disney 2 + 5): a small wind-up against the move (−12 %), then the move overshoots ~8 % and settles"""
    if t <= 0:
        return 0.0
    if t < a:
        return -0.12 * math.sin(math.pi * t / a)
    u = min(1.0, (t - a) / r)
    c1 = 0.9  # gentle back-out: ~8 % overshoot
    return 1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2


def gesture(name, t, dur=1.6, **kw):
    """pose fragment for a gesture at local time t (0..dur). kw: prop, target, …"""
    g = GESTURES[name](t, dur, kw)
    e = min(_attack(t), _ease((dur - t) / 0.28))  # [CHANGED] Disney: anticipation → overshoot → settle (was a plain ease in/out)
    eh = min(_attack(t - 0.07), _ease((dur - t + 0.07) / 0.28))  # overlapping action: the head arrives a beat after the body
    out = dict(g)
    base = kw.get("base") or {}  # [CHANGED] arms already posed (e.g. holding a prop) blend from there
    for side in ("L", "R"):
        b = base.get(side)
        if side in g and g[side]:
            arm = dict(g[side])
            st = b["at"] if b else REST[side]
            tx_, ty_ = arm["at"]
            dx_, dy_ = tx_ - st[0], ty_ - st[1]
            bow = 0.16 * math.sin(math.pi * clamp(e)) * (1 if side == "R" else -1)  # arcs: hands travel on a curve, not a ruler line
            arm["at"] = (st[0] + dx_ * e - dy_ * bow, st[1] + dy_ * e + dx_ * bow)
            arm["hs"] = (1 if b else clamp((e - 0.15) / 0.3)) * arm.get("hs", 1)
            arm["rot"] = arm.get("rot", 0) * e
            if b and b.get("prop") is not None and arm.get("prop") is None:
                arm["prop"], arm["prop_off"] = b["prop"], b.get("prop_off", (0, 0))
                arm.setdefault("prop_front", b.get("prop_front", False))
                if arm.get("hand") in ("open", "palm", "peace"):  # a hand holding something stays a fist
                    arm["hand"], arm["upright"] = "fist", False
            out[side] = arm
        elif b:
            out[side] = b
    for side in ("L", "R"):  # [CHANGED] legs blend from the rest stance
        lg = g.get("leg" + side)
        if lg:
            lg = dict(lg)
            f = lg.get("foot", FOOT[side])
            lg["foot"] = tuple(FOOT[side][i] + (f[i] - FOOT[side][i]) * e for i in (0, 1))
            if "knee" in lg:
                lg["knee"] = tuple(lg["knee"][i] for i in (0, 1)) if e > 0.99 else None
                if lg["knee"] is None:
                    lg.pop("knee")
            lg["fs"] = 1 + (lg.get("fs", 1) - 1) * e
            lg["foot_rot"] = lg.get("foot_rot", 0) * e
            out["leg" + side] = lg
    if "hip" in g:
        out["hip"] = (g["hip"][0] * e, g["hip"][1] * e)
    for k in ("tilt", "nod", "turn"):  # head keys ride the late curve
        if k in g:
            out[k] = g[k] * eh
    for k in ("lean", "shrug", "hop", "squash"):
        if k in g:
            out[k] = g[k] * e
    if "look" in g:
        out["look"] = (g["look"][0] * eh, g["look"][1] * eh)
    if e < 0.35:
        out.pop("expr", None)
        out.pop("mouth", None)
    return out


GESTURES = {
    "wave": lambda t, D, k: dict(R=dict(at=(462, 160), hand="open", rot=_w(t, 11, 22)), expr="happy", tilt=4),
    "point_right": lambda t, D, k: dict(R=dict(at=(700, 285), hand="point"), look=(8, 1), turn=5, expr="smug"),
    "point_left": lambda t, D, k: dict(L=dict(at=(-214, 285), hand="point"), look=(-8, 1), turn=-5, expr="smug"),
    "point_up": lambda t, D, k: dict(R=dict(at=(430, 120), hand="point"), look=(3, -9), expr="idea", tilt=-3),
    "shrug": lambda t, D, k: dict(R=dict(at=(505, 430), hand="open", rot=75), L=dict(at=(-19, 430), hand="open", rot=75),
                                  shrug=1, tilt=7, expr="confused"),
    "facepalm": lambda t, D, k: dict(R=dict(at=(258, 150), hand="palm"), nod=6, lean=3, expr="closed"),
    "think": lambda t, D, k: dict(R=dict(at=(268, 262), hand="fist", rot=-10), look=(6, -9), tilt=-5, expr="thinking"),
    "thumbs_up": lambda t, D, k: dict(R=dict(at=(445, 330), hand="thumb"), expr="wink", tilt=5),
    "thumbs_down": lambda t, D, k: dict(R=dict(at=(445, 400), hand="thumb", rot=180), expr="disgust", tilt=-4),
    "peace": lambda t, D, k: dict(R=dict(at=(440, 190), hand="peace", rot=-10), expr="wink", tilt=6),
    "laugh": lambda t, D, k: dict(R=dict(at=(305, 470), hand="fist"), L=dict(at=(181, 470), hand="fist"),
                                  lean=-4 + _w(t, 18, 1.5), tilt=-6 + _w(t, 22, 3), hop=abs(_w(t, 18, 8)), expr="laugh"),
    "angry": lambda t, D, k: dict(R=dict(at=(462 + _w(t, 38, 5), 225 + _w(t, 31, 5)), hand="fist"), L=dict(at=(70, 575), hand="fist"),
                                  lean=3, nod=3, expr="angry"),
    "shock": lambda t, D, k: dict(R=dict(at=(478, 175), hand="open", rot=18), L=dict(at=(8, 175), hand="open", rot=18),
                                  lean=-5, hop=40 * max(0, math.sin(min(t, 0.5) / 0.5 * math.pi)), expr="shock"),
    "no_no": lambda t, D, k: dict(R=dict(at=(438 + _w(t, 15, 14), 230), hand="point", rot=_w(t, 15, 10)),
                                  turn=_w(t, 15, 4), expr="nope"),
    "clap": lambda t, D, k: dict(R=dict(at=(262 + abs(_w(t, 13, 16)), 380), hand="palm", rot=-20),
                                 L=dict(at=(224 - abs(_w(t, 13, 16)), 380), hand="palm", rot=-20), expr="happy", hop=abs(_w(t, 13, 4))),
    "nod": lambda t, D, k: dict(nod=5 + _w(t, 12, 5), expr="smug"),
    "head_shake": lambda t, D, k: dict(turn=_w(t, 13, 7), tilt=_w(t, 13, 2), expr="nope"),
    "sigh": lambda t, D, k: dict(shrug=-0.6, nod=5, expr="bored"),
    "hips": lambda t, D, k: dict(R=dict(at=(430, 560), hand="fist"), L=dict(at=(56, 560), hand="fist"),
                                 lean=-2, expr="smug"),
    "scratch_head": lambda t, D, k: dict(R=dict(at=(318 + _w(t, 20, 6), 62), hand="fist"), tilt=-6, look=(4, -6), expr="confused"),
    "oops": lambda t, D, k: dict(R=dict(at=(250, 236), hand="palm"), expr="shy", lean=-2),
    "explain": lambda t, D, k: dict(R=dict(at=(455 + _w(t, 6, 10), 420 + _w(t, 9, 12)), hand="open", rot=55 + _w(t, 6, 15)),
                                    expr="neutral"),
    "cry": lambda t, D, k: dict(R=dict(at=(250, 160), hand="fist"), nod=6, expr="cry", hop=abs(_w(t, 14, 3))),
    "scared": lambda t, D, k: dict(R=dict(at=(300 + _w(t, 45, 2), 300), hand="fist"), L=dict(at=(186 + _w(t, 45, 2), 300), hand="fist"),
                                   lean=-3, expr="scared"),
    "drink": lambda t, D, k: dict(R=dict(at=(348 + 3 * math.sin(t * 40) * (t > 0.6), 280), hand="fist", prop=k.get("prop"),
                                         prop_rot=62 * clamp((t - 0.25) / 0.4), prop_off=(0, -36)),
                                  expr="drink", nod=-3),
    "hold": lambda t, D, k: dict(R=dict(at=(488, 540), hand="fist", prop=k.get("prop"), prop_off=(0, -58), prop_front=True)),
    "show": lambda t, D, k: dict(R=dict(at=(455, 360), hand="fist", prop=k.get("prop"), prop_off=(0, -66), prop_front=True), expr="smug", tilt=4),
}

# [CHANGED] full-body / leg gestures
def _walk(t, D, k, f=1.7, lift=34, run=False):
    ph = t * 2 * math.pi * f
    sl, sr = max(0, math.sin(ph)), max(0, -math.sin(ph))
    g = dict(legL=dict(foot=(FOOT["L"][0], FOOT["L"][1] - lift * sl)), legR=dict(foot=(FOOT["R"][0], FOOT["R"][1] - lift * sr)),
             hip=(0, -5 * abs(math.sin(ph))), walk=k.get("speed", 140 if not run else 260) * t)
    if run:
        g.update(R=dict(at=(432, 470 - 40 * math.sin(ph)), hand="fist"), L=dict(at=(54, 470 + 40 * math.sin(ph)), hand="fist"),
                 lean=4, expr=k.get("expr", "angry" if k.get("angry") else "neutral"))
    else:
        g.update(R=dict(at=(452, 625 - 14 * math.sin(ph)), hs=0), L=dict(at=(34, 625 + 14 * math.sin(ph)), hs=0), expr=k.get("expr", "neutral"))
    return g


def _jump(t, D, k):
    u = t / D
    if u < 0.25:
        c = math.sin(u / 0.25 * math.pi / 2)
        return dict(hip=(0, 40 * c), expr="smug")
    if u < 0.75:
        a = (u - 0.25) / 0.5
        return dict(hop=190 * math.sin(a * math.pi), legL=dict(foot=(150, 905)), legR=dict(foot=(334, 905)),
                    R=dict(at=(478, 170), hand="open", rot=15), L=dict(at=(8, 170), hand="open", rot=15), expr="happy")
    a = (u - 0.75) / 0.25
    return dict(hip=(0, 34 * math.sin(a * math.pi)), squash=0.6 * math.sin(a * math.pi), expr="happy")


ARMS_CROSS = dict(R=dict(at=(176, 440), hand="fist", hs=0), L=dict(at=(310, 440), hand="fist", hs=0), arm_order=("L", "R"))

GESTURES.update({
    "arms_cross": lambda t, D, k: dict(ARMS_CROSS, expr="smug", tilt=3),
    "walk": lambda t, D, k: _walk(t, D, k),
    "run": lambda t, D, k: _walk(t, D, k, f=3.0, lift=60, run=True),
    "jump": _jump,
    "squat": lambda t, D, k: dict(hip=(0, 78), R=dict(at=(345, 430), hand="fist"), L=dict(at=(141, 430), hand="fist"), expr="pain"),
    "sit": lambda t, D, k: dict(hip=(0, 108), legL=dict(fs=0.3), legR=dict(fs=0.3), expr=k.get("expr", "neutral")),
    "stomp": lambda t, D, k: dict(legR=dict(foot=(336, 938 - 70 * max(0, math.sin(t * 7)) ** 2)), hip=(0, 6 * abs(math.sin(t * 7))),
                                  R=dict(at=(440, 560), hand="fist"), L=dict(at=(46, 560), hand="fist"), expr="angry", lean=2),
    "tap_foot": lambda t, D, k: dict(ARMS_CROSS, legR=dict(foot_rot=14 * max(0, math.sin(t * 13))), expr="bored", tilt=-4),
    "dance": lambda t, D, k: dict(hip=(26 * math.sin(t * 6), -6 * abs(math.sin(t * 6))),
                                  legL=dict(foot=(150 + 20 * math.sin(t * 6), 938 - 30 * max(0, math.sin(t * 6)))),
                                  legR=dict(foot=(334 + 20 * math.sin(t * 6), 938 - 30 * max(0, -math.sin(t * 6)))),
                                  R=dict(at=(478, 175 + 30 * math.sin(t * 12)), hand="open", rot=20 * math.sin(t * 6)),
                                  L=dict(at=(8, 175 - 30 * math.sin(t * 12)), hand="open", rot=-20 * math.sin(t * 6)),
                                  tilt=8 * math.sin(t * 6), expr="happy"),
    "knees_shake": lambda t, D, k: dict(hip=(0, 22), legL=dict(knee=(196 + 7 * math.sin(t * 40), 818)),
                                        legR=dict(knee=(290 - 7 * math.sin(t * 40), 818)),
                                        R=dict(at=(300, 300), hand="fist"), L=dict(at=(186, 300), hand="fist"), expr="scared"),
    "kick": lambda t, D, k: dict(legR=dict(foot=(530, 830), foot_rot=35), lean=-7, L=dict(at=(-30, 420), hand="open", rot=70),
                                 R=dict(at=(470, 520), hand="fist"), expr="angry"),
    "sneak": lambda t, D, k: dict(hip=(0, 30), legL=dict(foot=(156, 938 - 18 * max(0, math.sin(t * 5)))),
                                  legR=dict(foot=(328, 938 - 18 * max(0, -math.sin(t * 5)))),
                                  R=dict(at=(330, 420), hand="fist"), L=dict(at=(156, 420), hand="fist"),
                                  look=(8, 0), turn=10, expr="smug", walk=60 * t),
    "cool": lambda t, D, k: dict(ARMS_CROSS, legR=dict(foot=(196, 938)), leg_order=("L", "R"), expr="smug", tilt=5),
    "look_side": lambda t, D, k: dict(turn=20, look=(10, 0), expr="thinking"),
})


# [CHANGED] body-care beats (neck / back cracking, waking up) — each one acts out a line of the script
def _seg(u, pts):
    """piecewise-linear value over u 0..1 through (u, v) points"""
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u <= u1:
            return v0 + (v1 - v0) * _ease((u - u0) / max(1e-6, u1 - u0))
    return pts[-1][1]


def _wake(t, D, k):
    u = t / D
    up = _seg(u, [(0, 1), (0.45, 1), (0.8, 0)])  # sitting on the bed edge → stands up
    arms = _seg(u, [(0, 0), (0.15, 1), (0.45, 1), (0.6, 0)])  # yawn-stretch while still sitting
    g = dict(hip=(0, 108 * up), legL=dict(fs=1 - 0.7 * up), legR=dict(fs=1 - 0.7 * up),
             expr="cough" if arms > 0.5 else "bored")
    if arms > 0.05:
        g.update(R=dict(at=(452 - 22 * arms, 640 - 600 * arms), hand="open", rot=20 * arms),
                 L=dict(at=(34 + 22 * arms, 640 - 600 * arms), hand="open", rot=20 * arms))
    return g


def _neck(t, D, k, side):
    u = t / D
    tl = _seg(u, [(0, 0), (0.35, 14), (0.5, 24), (0.62, 17), (1, 17)])  # lean in, snap at the "çıt", settle
    sgn = -1 if side == "R" else 1
    hand = (362, 128) if side == "R" else (124, 128)
    return {side: dict(at=hand, hand="palm", rot=sgn * 25), "tilt": sgn * tl, "look": (-sgn * 4, 2),
            "expr": "pain" if u < 0.55 else "closed"}


def _back(t, D, k):
    u = t / D
    ln = _seg(u, [(0, 0), (0.2, -18), (0.35, 15), (0.55, -15), (0.75, 12), (1, 0)])  # three twists = three cracks
    return dict(R=dict(at=(430, 590), hand="fist"), L=dict(at=(56, 590), hand="fist"), lean=ln, tilt=-0.5 * ln,
                expr="pain" if u < 0.8 else "closed")


GESTURES.update({
    "wake": _wake,
    "neck_right": lambda t, D, k: _neck(t, D, k, "R"),
    "neck_left": lambda t, D, k: _neck(t, D, k, "L"),
    "back_crack": _back,
    "relief": lambda t, D, k: dict(shrug=-0.5, tilt=5, nod=-3, expr="drink"),
    "stretch": lambda t, D, k: dict(R=dict(at=(400, 40), hand="open", rot=10), L=dict(at=(86, 40), hand="open", rot=10),
                                    lean=5 * math.sin(t * 1.6), tilt=3 * math.sin(t * 1.6), expr="closed"),
    "neck_pain": lambda t, D, k: dict(R=dict(at=(335, 262), hand="palm", rot=-30), tilt=-7, expr="pain"),
    "back_pain": lambda t, D, k: dict(R=dict(at=(440, 600), hand="palm", rot=60), lean=7, nod=3, expr="pain"),
})

GESTURES.update({"sleep": lambda t, D, k: dict(expr="closed", nod=-2 + 1.5 * math.sin(t * 2.2))})  # [CHANGED] asleep in bed (breathing)


# ----------------------------------------------------------------------------- [CHANGED] outfits + hand items + everyday actions
OUTFITS = {"coat": 28}  # target hue (deg) for the hoodie: tan winter coat


def recolor(img, outfit):
    """swap the green hoodie for another garment colour (hue shift on green pixels only; skin, eyes, shoes untouched)"""
    if not outfit or outfit not in OUTFITS:
        return img
    import numpy as np
    a = img.getchannel("A")
    hsv = np.asarray(img.convert("RGB").convert("HSV"), dtype=np.int16).copy()
    h, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = (h > 60) & (h < 120) & (sat > 25)  # PIL hue 0..255 → green ≈ 70..115
    h[m] = int(OUTFITS[outfit] / 360 * 255)
    sat[m] = np.clip(sat[m] * 1.6 + 30, 0, 255)
    val[m] = np.clip(val[m] * 2.1 + 20, 0, 255)
    out = Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGBA")
    out.putalpha(a)
    return out


@lru_cache(maxsize=8)
def item(name):
    """procedural props Avel can hold: coat, phone_pb (phone on a power bank), keys"""
    S = 2
    if name == "coat":
        im = Image.new("RGBA", (180 * S, 260 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(60 * S, 10 * S), (120 * S, 10 * S), (170 * S, 250 * S), (10 * S, 250 * S)], fill=(176, 122, 72), outline=OL, width=6 * S)
        d.line([(90 * S, 20 * S), (90 * S, 245 * S)], fill=(140, 94, 54), width=4 * S)
        for by in (80, 130, 180):
            d.ellipse((80 * S, by * S, 94 * S, (by + 14) * S), fill=(90, 60, 40))
    elif name == "phone_pb":
        im = Image.new("RGBA", (200 * S, 220 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((10 * S, 120 * S, 130 * S, 210 * S), 14 * S, fill=(40, 44, 70), outline=OL, width=5 * S)  # power bank
        for i in range(4):
            d.ellipse(((24 + i * 16) * S, 190 * S, (32 + i * 16) * S, 198 * S), fill=(52, 211, 153) if i < 3 else (70, 76, 100))
        d.line([(120 * S, 150 * S), (160 * S, 150 * S), (160 * S, 110 * S)], fill=(230, 230, 240), width=5 * S)  # cable
        d.rounded_rectangle((110 * S, 10 * S, 190 * S, 120 * S), 12 * S, fill=(20, 18, 34), outline=OL, width=5 * S)  # phone
        d.rounded_rectangle((118 * S, 20 * S, 182 * S, 110 * S), 8 * S, fill=(34, 40, 70))
        d.rounded_rectangle((132 * S, 50 * S, 168 * S, 78 * S), 4 * S, outline=(255, 255, 255), width=3 * S)  # battery icon, charging
        d.rectangle((135 * S, 53 * S, 146 * S, 75 * S), fill=(255, 79, 94))
        d.polygon([(152 * S, 52 * S), (144 * S, 66 * S), (152 * S, 66 * S), (148 * S, 78 * S), (160 * S, 62 * S), (152 * S, 62 * S)], fill=(255, 201, 60))
    elif name == "phone":
        im = Image.new("RGBA", (90 * S, 150 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((6 * S, 6 * S, 84 * S, 144 * S), 14 * S, fill=(20, 18, 34), outline=OL, width=5 * S)
        d.rounded_rectangle((14 * S, 18 * S, 76 * S, 128 * S), 8 * S, fill=(52, 60, 110))
        d.ellipse((34 * S, 60 * S, 56 * S, 82 * S), fill=(255, 79, 94))  # REC dot
    elif name == "keys":
        im = Image.new("RGBA", (120 * S, 120 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((10 * S, 10 * S, 60 * S, 60 * S), outline=(220, 220, 230), width=8 * S)
        d.rounded_rectangle((50 * S, 50 * S, 110 * S, 72 * S), 6 * S, fill=(255, 201, 60), outline=OL, width=4 * S)
    else:
        return None
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def _stand_up(t, D, k):
    u = _seg(t / D, [(0, 1), (0.25, 1), (0.75, 0)])
    return dict(hip=(0, 108 * u), legL=dict(fs=1 - 0.7 * u), legR=dict(fs=1 - 0.7 * u), lean=-6 * math.sin(math.pi * min(1, t / D)),
                expr=k.get("expr", "smug"))


def _wear_coat(t, D, k):
    """swing the coat over the shoulders: right hand lifts it from the side, over the head, down behind the back"""
    u = t / D
    up = _seg(u, [(0, 0), (0.35, 1), (0.7, 1), (1, 0)])
    R = dict(at=(452 - 40 * up, 600 - 520 * up), hand="fist", rot=-30 * up)
    if u < 0.55:
        R.update(prop=item("coat"), prop_off=(0, -60), prop_front=u < 0.3)
    return dict(R=R, L=dict(at=(60 + 30 * up, 600 - 380 * up), hand="open"), tilt=-6 * up, expr="smug")


def _drive(t, D, k):
    sw = 10 * math.sin(t * 1.7)
    return dict(R=dict(at=(350, 560 + sw), hand="fist"), L=dict(at=(136, 560 - sw), hand="fist"), lean=2 * math.sin(t * 1.7),
                tilt=3 * math.sin(t * 0.9), look=(0, -2), expr=k.get("expr", "smug"))


GESTURES.update({
    "stand_up": _stand_up,
    "watch_tv": lambda t, D, k: dict(hip=(0, 108), legL=dict(fs=0.3), legR=dict(fs=0.3), R=dict(at=(420, 650), hand="fist"), L=dict(at=(66, 650), hand="fist"),
                                     tilt=-4, look=(-6, -2), expr=k.get("expr", "bored")),
    "wear_coat": _wear_coat,
    "plug_phone": lambda t, D, k: dict(R=dict(at=(330, 420), hand="fist", prop=item("phone_pb"), prop_off=(0, -40), prop_front=True),
                                       L=dict(at=(210, 470), hand="fist"), nod=6, look=(2, 6), expr="smug"),
    "drive": _drive,
    "phone_call": lambda t, D, k: dict(R=dict(at=(372, 170), hand="fist", prop=item("phone"), prop_off=(-10, -20), prop_front=True, rot=-20),
                                       tilt=-8, look=(-4, 0), expr=k.get("expr", "scared")),
    "film": lambda t, D, k: dict(R=dict(at=(360, 300 + 4 * math.sin(t * 3)), hand="fist", prop=item("phone"), prop_off=(0, -60), prop_front=True),
                                 L=dict(at=(140, 380), hand="peace"), tilt=5, expr=k.get("expr", "smug")),
    # [CHANGED] searching the sky: hand shading the eyes, head back, scanning left ↔ right
    "look_up": lambda t, D, k: dict(R=dict(at=(330, 128), hand="open", rot=-95), look=(6 * math.sin(t * 2.2), -10), nod=-5,
                                    turn=6 * math.sin(t * 2.2), expr=k.get("expr", "confused")),
})
