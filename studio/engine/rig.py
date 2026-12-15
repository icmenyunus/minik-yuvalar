"""Avel 2D puppet rig: blinking eyes, talking mouth driven by voice loudness, and a movable left arm
(viewer's right) that can hold a prop. Works on the user's own cut-out so Avel stays the same character."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from art import _cut, ell, OL, SK, EYE_L, EYE_R, ER, MOUTH_C, GREEN, GREEN_D

K = 2  # draw at 2x, return at cut size
PAD = 220                   # transparent margin left/right so the arm can reach outside the body
S_PIVOT = (382, 304)        # shoulder pivot (cut coords)
L1, L2 = 150, 175           # upper arm / forearm+hand (target = hand centre)
W_ARM = 78                  # sleeve width
REST_HAND = (452, 640)


def s(v):
    return int(round(v * K))


def P(x, y):
    return (s(x + PAD), s(y))


@lru_cache(maxsize=1)
def _base():
    """padded cut-out at 2x with eyes + mouth erased (drawn per frame) and the viewer-right arm removed"""
    c = _cut()
    im = Image.new("RGBA", (s(c.width + 2 * PAD), s(c.height)), (0, 0, 0, 0))
    im.alpha_composite(c.resize((s(c.width), s(c.height)), Image.LANCZOS), (s(PAD), 0))
    d = ImageDraw.Draw(im)
    for (cx, cy) in (EYE_L, EYE_R):
        ell(d, *P(cx, cy), s(ER + 3), s(ER + 3), fill=SK)
    ell(d, *P(*MOUTH_C), s(34), s(18), fill=SK)
    edge = [(374, 262), (381, 330), (386, 420), (389, 520), (392, 600), (394, 646)]
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon([P(*p) for p in edge + [(520, 646), (520, 240), (400, 250)]], fill=255)
    im.putalpha(Image.composite(Image.new("L", im.size, 0), im.getchannel("A"), mask))
    ImageDraw.Draw(im).line([P(*p) for p in edge[1:]], fill=OL, width=s(3.2), joint="curve")
    return im


def ik(target, bend=1):
    """two-bone IK from the shoulder to the hand target → (elbow, hand)"""
    sx, sy = S_PIVOT
    dx, dy = target[0] - sx, target[1] - sy
    dist = max(30, min(L1 + L2 - 1, math.hypot(dx, dy)))
    a = math.atan2(dy, dx)
    b = math.acos(max(-1, min(1, (L1 ** 2 + dist ** 2 - L2 ** 2) / (2 * L1 * dist))))
    ua = a - bend * b
    elbow = (sx + L1 * math.cos(ua), sy + L1 * math.sin(ua))
    return elbow, (sx + dist * math.cos(a), sy + dist * math.sin(a))


def _tube(d, pts, w, fill):
    """sleeve as a round-jointed thick polyline with an outline"""
    pp = [P(*p) for p in pts]
    for col, ww in ((OL, w + 7), (fill, w)):
        d.line(pp, fill=col, width=s(ww), joint="curve")
        for p in pp:
            r = s(ww) / 2
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)


FQ = 6  # fist sprite: px per cut unit


@lru_cache(maxsize=2)
def _fist(flip):
    """fist seen from the back, arm along +x, centred on the grip point (cut units × FQ)"""
    R = 64
    im = Image.new("RGBA", (2 * R * FQ, 2 * R * FQ), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = lambda x, y: (R * FQ + x * FQ, R * FQ + y * FQ)

    def rr(x0, y0, x1, y1, r, fill, grow=0):
        a, b = q(x0 - grow, y0 - grow), q(x1 + grow, y1 + grow)
        d.rounded_rectangle((*a, *b), radius=(r + grow) * FQ, fill=fill)

    palm = (-30, -21, 8, 21, 15)
    fingers = [(-3, -20 + 10.5 * i, 24 - (2 if i in (0, 3) else 0), -20 + 10.5 * i + 10.5, 5.2) for i in range(4)]
    for g, col in ((3.2, OL), (0, SK)):
        rr(*palm, col, g)
        for f in fingers:
            rr(*f, col, g)
    for i in range(1, 4):  # gaps between fingers
        y = -20 + 10.5 * i
        d.line((*q(4, y), *q(21 - (2 if i in (1, 3) else 0), y)), fill=OL, width=int(1.8 * FQ))
    for f in fingers:  # knuckle crease
        d.arc((*q(f[2] - 9, f[1] + 1.5), *q(f[2] - 1, f[3] - 1.5)), 90, 270, fill=(200, 145, 110, 255), width=int(1.2 * FQ))
    # thumb wrapping over the top
    for g, col in ((3.2, OL), (0, SK)):
        rr(-20, -30, 14, -18, 6, col, g)
    d.arc((*q(-26, -30), *q(-6, -14)), 270, 330, fill=OL, width=int(1.6 * FQ))
    return im.transpose(Image.FLIP_TOP_BOTTOM) if flip else im


def draw(blink=0.0, mouth=0.0, face="normal", hand=None, prop=None, prop_rot=0.0, prop_off=(0, 0),
         look=(0, 0), bend=1, prop_front=False):
    """Avel RGBA, padded by PAD px left/right (cut-out scale).
    blink 0..1, mouth 0..1, face normal|grimace|drink|cough, hand = hand target (None = rest),
    prop RGBA held at the hand (centre + prop_off), look = pupil offset."""
    im = _base().copy()
    d = ImageDraw.Draw(im)
    # eyes
    if face in ("grimace", "cough"):
        for (cx, cy), sg in ((EYE_L, 1), (EYE_R, -1)):
            d.line([P(cx - 13 * sg, cy - 12), P(cx + 10 * sg, cy), P(cx - 13 * sg, cy + 12)], fill=OL, width=s(5), joint="curve")
    else:
        for (cx, cy) in (EYE_L, EYE_R):
            if blink > 0.4:
                d.arc((*P(cx - ER + 4, cy - 8), *P(cx + ER - 4, cy + 10)), 20, 160, fill=OL, width=s(4))
                continue
            ell(d, *P(cx, cy), s(ER - 1), s(ER - 1), fill=(244, 243, 239, 255), outline=OL, width=s(3))
            ell(d, *P(cx + 2 + look[0], cy + 2 + look[1]), s(6), s(6), fill=OL)
            if False:
                h = (ER - 1) * 2 * blink
                d.chord((*P(cx - ER + 1, cy - ER + 1), *P(cx + ER - 1, cy + ER - 1)), 180, 360, fill=SK)
                d.rectangle((*P(cx - ER + 1, cy - ER), *P(cx + ER - 1, cy - ER + h)), fill=SK)
                d.line((*P(cx - ER + 4, cy - ER + h), *P(cx + ER - 4, cy - ER + h)), fill=OL, width=s(3))
                d.ellipse((*P(cx - ER + 1, cy - ER + 1), *P(cx + ER - 1, cy + ER - 1)), outline=OL, width=s(3))
    # mouth
    mx, my = MOUTH_C
    if face == "grimace":
        d.line([P(mx - 24 + i * 8, my + (4 if i % 2 else -4)) for i in range(7)], fill=OL, width=s(4), joint="curve")
    elif face == "drink":
        ell(d, *P(mx, my + 2), s(10), s(12), fill=(85, 18, 12, 255), outline=OL, width=s(3))
    elif face == "cough":
        ell(d, *P(mx, my + 4), s(20), s(16), fill=(85, 18, 12, 255), outline=OL, width=s(3))
    else:
        o = max(0.0, min(1.0, mouth))
        if o < 0.08:
            d.arc((*P(mx - 22, my - 14), *P(mx + 22, my + 8)), 25, 155, fill=OL, width=s(4))
        else:
            hgt = 4 + 16 * o
            d.chord((*P(mx - 23, my - 10), *P(mx + 23, my - 10 + hgt * 2)), 0, 180, fill=(85, 18, 12, 255), outline=OL, width=s(3))
            if o > 0.4:
                ell(d, *P(mx, my - 10 + hgt * 1.65), s(10), s(5), fill=(214, 110, 110, 255))
    # arm
    elbow, hd = ik(hand or REST_HAND, bend)
    ang = math.atan2(hd[1] - elbow[1], hd[0] - elbow[0])
    wrist = (hd[0] - 34 * math.cos(ang), hd[1] - 34 * math.sin(ang))
    sh = (S_PIVOT[0] + 4, S_PIVOT[1] + 6)

    def paste_prop():
        if prop is None:
            return
        p = prop.resize((s(prop.width), s(prop.height)), Image.LANCZOS).rotate(prop_rot, expand=True, resample=Image.BICUBIC)
        th = math.radians(prop_rot)  # [CHANGED] grip offset is in the prop's own frame, turns with it
        ox = prop_off[0] * math.cos(th) + prop_off[1] * math.sin(th)
        oy = -prop_off[0] * math.sin(th) + prop_off[1] * math.cos(th)
        c = P(hd[0] + ox, hd[1] + oy)
        im.alpha_composite(p, (int(c[0] - p.width / 2), int(c[1] - p.height / 2)))

    if not prop_front:
        paste_prop()
        d = ImageDraw.Draw(im)
    _tube(d, [sh, elbow, wrist], W_ARM, GREEN)
    # shoulder blends into the torso: green cap without the inner outline
    ell(d, *P(sh[0] - 6, sh[1] + 2), s(W_ARM / 2 - 2), s(W_ARM / 2 - 2), fill=GREEN)
    d.line([P(*elbow), P(*wrist)], fill=GREEN, width=s(W_ARM - 1))
    # cuff
    nx, ny = -math.sin(ang), math.cos(ang)
    for col, ww in ((OL, 24), (GREEN_D, 17)):
        a1 = (wrist[0] + nx * (W_ARM / 2 + 1), wrist[1] + ny * (W_ARM / 2 + 1))
        a2 = (wrist[0] - nx * (W_ARM / 2 + 1), wrist[1] - ny * (W_ARM / 2 + 1))
        d.line([P(*a1), P(*a2)], fill=col, width=s(ww))
    if prop_front:
        paste_prop()
        d = ImageDraw.Draw(im)
    # hand (fist) on top  # [CHANGED] real gripping hand: palm + 4 curled fingers + thumb
    if hand is not None:
        fs = _fist(math.cos(ang) < 0)
        fs = fs.rotate(-math.degrees(ang), expand=True, resample=Image.BICUBIC)
        fs = fs.resize((s(fs.width / FQ * 1.2), s(fs.height / FQ * 1.2)), Image.LANCZOS)
        c = P(*hd)
        im.alpha_composite(fs, (int(c[0] - fs.width / 2), int(c[1] - fs.height / 2)))
    return im.resize((im.width // K, im.height // K), Image.LANCZOS)


def loudness_track(wav_path, fps=30):
    """per-frame 0..1 mouth openness from a mono 16-bit wav"""
    import wave
    with wave.open(wav_path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    hop = sr // fps
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    if rms.max() > 0:
        rms = rms / np.percentile(rms, 95)
    rms = np.clip((rms - 0.12) / 0.75, 0, 1)
    # light smoothing + quantise to 3 shapes so it reads like cartoon lip flap
    sm = np.convolve(rms, [0.25, 0.5, 0.25], mode="same")
    return np.where(sm < 0.15, 0.0, np.where(sm < 0.55, 0.45, 0.9))


def blink_at(t, every=3.3, dur=0.16):
    ph = (t + 0.7) % every
    if ph > dur:
        return 0.0
    x = ph / dur
    return 1 - abs(2 * x - 1)
