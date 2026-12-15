"""Shared scene helpers for V9+ (hook opening, 'olum mal mısın' beat, chip lists)."""
import math
from engine import *  # noqa: F401,F403
from engine import paste, pop, spring, clamp, big_text, avel_close, avel_full, shake_amt, YEL, WHITE, W
from art import real_avel, chip


def hook(cv, t, l1, l2, until, size1=110, size2=110):
    if t < until:  # [FIX] auto-fit long hook lines
        fit(cv, l1, W / 2, 360, size1, WHITE, pop(t, 0.0))
        fit(cv, l2, W / 2, 485, size2, YEL, pop(t, 0.15))


def olum(cv, t, t_olum, swap_t=None, swap_chip=None, bottom=None, draw_avel=None, flash=True):
    """close-up shock + 'OLUM MAL MISIN?' then optional chip at top and chip at bottom.
    bottom: (text, color, icon, t0). draw_avel(cv) draws the animated Avel instead of the still one."""
    if draw_avel:  # [CHANGED]
        draw_avel(cv)
    else:
        avel_close(cv, real_avel("shock", False, False, ""), 540, 470, 1.55)
    sh = shake_amt(t, t_olum, 0.45, 30)  # [CHANGED] angrier beat: harder shake + red flash
    if flash and t_olum <= t < t_olum + 0.3:  # [CHANGED] plan.olum.flash=false → no red siren flash
        from PIL import Image as _I
        cv.alpha_composite(_I.new("RGBA", cv.size, (230, 20, 30, int(150 * (1 - (t - t_olum) / 0.3)))))
    if swap_t is None or t < swap_t:
        fit(cv, "OLUM MAL MISIN?!", W / 2, 400, 116, YEL, spring(t, t_olum), maxw=960)  # [CHANGED] the only spring
    elif swap_chip:
        txt, col, icon = swap_chip
        paste(cv, chip(txt, col, icon=icon, size=58), W / 2, 430, scale=pop(t, swap_t))  # [CHANGED] clear of the label
    if bottom and t >= bottom[3]:
        txt, col, icon, t0 = bottom
        paste(cv, chip(txt, col, icon=icon, size=58), W / 2, 1120, scale=pop(t, t0))  # [FIX] was 1300: hid behind the subtitles (SUB_Y 1330)
    return sh


def chips(cv, t, items, size=56):
    """items: [(t0, text, color, icon, x, y)]"""
    for t0, txt, col, icon, x, y in items:
        if t >= t0:
            paste(cv, chip(txt, col, icon=icon, size=size), x, y, scale=pop(t, t0))


def std_events(scenes, end_t, extra):
    return [(s[0], "woosh", 0.55) for s in scenes[1:]] + [(0.05, "pop", 0.6), (end_t, "woosh", 0.55)] + extra


MIS = {"on": False, "t": 0.0, "kick": None}  # [CHANGED] set by the template for scene-library videos


def fit(cv, text, x, y, size, col=WHITE, sc=1.0, maxw=980):
    """big_text that shrinks long lines to fit the frame width"""
    from art import font as _f
    s = min(size, int(size * maxw / max(1, _f(size).getlength(text) + 20)))
    if MIS["on"] and sc > 0.05:  # [CHANGED] print misregistration: coral + mint copies, kicks harder on the "olum" hit
        from PIL import ImageDraw
        t = MIS["t"]
        off = 5 + 3 * math.sin(t * 7.0)
        if MIS["kick"] is not None and 0 <= t - MIS["kick"] < 0.6:
            off += 11 * (1 - (t - MIS["kick"]) / 0.6)
        f = _f(int(s * sc))
        d = ImageDraw.Draw(cv)
        d.text((x - off, y - off * 0.5), text, font=f, fill=(255, 79, 94, 255), anchor="mm")
        d.text((x + off, y + off * 0.5), text, font=f, fill=(52, 211, 153, 255), anchor="mm")
    big_text(cv, text, x, y, s, col, sc)
