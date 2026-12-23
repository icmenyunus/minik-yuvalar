"""Shared Avel shorts engine: subtitles, scene transitions, SFX mix, render loop (from Video 3/4 pipeline)."""
import json, math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw

import render as R  # noqa: E402
import render3 as V3  # noqa: E402
import sfx  # noqa: E402
from art import real_avel, chip, stamp, font, OL, WHITE, paper_plane  # noqa: E402

W, H, FPS = 1080, 1920, 30
YEL = R.YEL
GREEN, RED, BLUE, DARK, AMBER = (40, 170, 90, 255), (220, 50, 60, 255), (60, 120, 220, 255), (30, 30, 40, 255), (240, 150, 20, 255)
paste, pop, clamp, spring = R.paste, R.pop, R.clamp, R.spring  # [CHANGED] spring
avel_full, avel_close, big_text, shake_amt = V3.avel_full, V3.avel_close, V3.big_text, V3.shake_amt
BG = {"room": V3.BG["room"], "lab": R.BG["lab"], "clinic": V3.BG["clinic"], "warn": R.BG["warn"], "city": R.BG["city"]}


def setup_words(words, dur):
    R.WORDS = words
    R.GROUPS = R.build_groups()
    R.DUR = dur


def stamp_in(cv, text, x, y, t, t0, size=90, color=(225, 40, 50, 255)):
    if t >= t0:
        paste(cv, stamp(text, color=color, size=size), x, y, scale=1 + 1.2 * (1 - clamp((t - t0) / 0.18)))


def label_chip(cv, lab, t, s0):
    if not lab:  # [CHANGED] flow videos run without scene labels
        return
    paste(cv, chip(lab, YEL, fg=(20, 20, 26, 255), size=58), W / 2, 290, scale=pop(t, s0, 0.3))  # [CHANGED] below the top UI band


def end_card(cv_unused, t, t0, lines, series=None, avel=True, world=None):
    """[CHANGED] world: the last shot keeps running, blurred and dimmed, under the lines (flow videos); avel=False hides him"""
    if world is not None:
        import cards
        cv = cards.blur_bg(world, min(1.0, (t - t0) / 0.35))
    else:
        cv = BG["warn"].copy()
    k = pop(t, t0, 0.4)
    paste(cv, paper_plane(), 540 + 30 * math.sin(t * 3), 640, scale=k * 1.2, rot=8 * math.sin(t * 2))
    for i, line in enumerate(lines):
        size = min(92, int(92 * 960 / max(1, font(92).getlength(line))))  # [FIX] long lines shrink to fit
        big_text(cv, line, W / 2, 930 + i * 120, size, YEL if i == 1 else WHITE)
    if avel:
        avel_close(cv, real_avel("smug", False, False, ""), 540, 1250, 0.5)
    follow_btn(cv, pop(t, t0 + 0.6, 0.4))   # [CHANGED] görsel "+ Takip et" (Minik'teki gibi; sesli takip çağrısı yok)
    # [CHANGED] "ARKADAŞINA GÖNDER" chip removed: the voiceover already says "… avellere at gitsin"
    # [CHANGED] "AVEL'İN YANLIŞLARI #n" series badge removed
    return cv


def follow_btn(cv, k):
    """[CHANGED] üstte turuncu '+ Takip et' düğmesi + zil; k: 0→1 açılış (pop)"""
    if k <= 0.01: return
    from PIL import ImageDraw
    f = font(64); tw = f.getlength("Takip et"); bw, bh = int(tw + 190), 120
    im = Image.new("RGBA", (bw + 120, bh + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((7, 7, bw - 7, bh + 7), 60, fill=(255, 140, 26, 255), outline=(30, 24, 40, 255), width=14)
    cx, cy = 77, bh // 2 + 7
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(255, 255, 255, 255))
    d.line((cx - 18, cy, cx + 18, cy), fill=(255, 140, 26, 255), width=10); d.line((cx, cy - 18, cx, cy + 18), fill=(255, 140, 26, 255), width=10)
    d.text((132, cy), "Takip et", font=f, fill=(255, 255, 255, 255), anchor="lm")
    bx = bw + 60                                                    # zil
    d.chord((bx - 32, cy - 40, bx + 32, cy + 44), 180, 360, fill=(245, 196, 49, 255)); d.rectangle((bx - 32, cy + 1, bx + 32, cy + 22), fill=(245, 196, 49, 255))
    d.ellipse((bx - 10, cy + 20, bx + 10, cy + 40), fill=(245, 196, 49, 255))
    paste(cv, im, W / 2 + 30, 330, scale=k)


TRANS_DUR = {"whip": 0.3, "iris": 0.5, "ink": 0.55, "crosszoom": 0.4, "swipe": 0.42}  # [CHANGED] + 3 ported from gl-transitions (MIT)


def _whip(A, B, k, d):
    """[CHANGED] whip pan (cinecode): A streaks out, B streaks in, horizontal motion blur strongest mid-move"""
    e = k * k * (3 - 2 * k)
    off = int(e * W)
    out = Image.new("RGB", (W, H), (17, 14, 38))
    if d > 0:
        out.paste(A.crop((off, 0, W, H)), (0, 0)); out.paste(B.crop((0, 0, off, H)), (W - off, 0))
    else:
        out.paste(A.crop((0, 0, W - off, H)), (off, 0)); out.paste(B.crop((W - off, 0, W, H)), (0, 0))
    r = int(160 * math.sin(math.pi * k))
    if r > 2:
        a = np.asarray(out, dtype=np.float32)
        c = np.cumsum(np.pad(a, ((0, 0), (r + 1, r), (0, 0)), mode="edge"), axis=1)
        a = (c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)
        out = Image.fromarray(a[:, :W].clip(0, 255).astype(np.uint8))
    return out.convert("RGBA")


def _iris(A, B, k, at):
    """[CHANGED] iris: B opens inside a growing circle on a point"""
    e = k * k * (3 - 2 * k)
    cx, cy = at
    far = math.hypot(max(cx, W - cx), max(cy, H - cy))
    r = far * e
    m = Image.new("L", (W // 2, H // 2), 0)
    ImageDraw.Draw(m).ellipse(((cx - r) / 2, (cy - r) / 2, (cx + r) / 2, (cy + r) / 2), fill=255)
    out = A.copy()
    out.paste(B, (0, 0), m.resize((W, H)))
    return out


_INK = []


def _ink(A, B, k, at):
    """[CHANGED] ink spread (gl-transitions "perlin"/burn idea): B bleeds in through growing ink blobs seeded at the focus, inky rim"""
    if not _INK:
        rng = np.random.default_rng(7)
        n = sum(np.asarray(Image.fromarray((rng.random((g, g * 9 // 16 + 1)) * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BICUBIC),
                           np.float32) * w_ for g, w_ in ((6, 0.55), (14, 0.3), (40, 0.15)))
        n = (n - n.min()) / (n.max() - n.min())
        yy, xx = np.mgrid[0:H // 4, 0:W // 4]
        _INK.append((n, xx, yy))
    n, xx, yy = _INK[0]
    cx, cy = at[0] / 4, at[1] / 4
    d = np.hypot(xx - cx, yy - cy) / math.hypot(W / 4, H / 4)
    f = 0.6 * d + 0.4 * n  # distance from the focus, broken up by noise
    f = (f - f.min()) / (f.max() - f.min())  # [FIX] spread over the whole window
    k = min(1.0, max(0.0, k))
    e = k * k * (3 - 2 * k)
    thr = e * 1.05
    m = np.clip((thr - f) / 0.035, 0, 1)
    rim = np.clip(1 - np.abs(thr - f) / 0.02, 0, 1) * (0 < e < 1)
    m_im = Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    out = A.copy()
    out.paste(B, (0, 0), m_im)
    if rim.any():
        r_im = Image.fromarray((rim * 230).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        out.paste(Image.new("RGBA", (W, H), (14, 11, 32, 255)), (0, 0), r_im)
    return out


def _crosszoom(A, B, k):
    """[CHANGED] cross zoom (gl-transitions "CrossZoom"): A rushes into the lens with radial streaks, B lands from oversize"""
    e = k * k * (3 - 2 * k)
    def zoom(im, z, blur):
        im = im.convert("RGB")
        if z != 1:
            w_, h_ = W / z, H / z
            im = im.resize((W, H), Image.BILINEAR, box=((W - w_) / 2, (H - h_) / 2, (W + w_) / 2, (H + h_) / 2))
        if blur > 0.02:  # cheap radial blur: average of a few scaled copies
            acc = np.asarray(im, np.float32)
            for i in range(1, 4):
                zz = 1 + blur * 0.08 * i
                w_, h_ = W / zz, H / zz
                acc += np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - w_) / 2, (H - h_) / 2, (W + w_) / 2, (H + h_) / 2)), np.float32)
            im = Image.fromarray((acc / 4).astype(np.uint8))
        return im
    if e < 0.5:
        out = zoom(A, 1 + 0.6 * (e / 0.5) ** 2, e / 0.5)
    else:
        u = (e - 0.5) / 0.5
        out = zoom(B, 1 + 0.35 * (1 - u) ** 3, 1 - u)
    flash = int(110 * math.sin(math.pi * e))
    if flash > 2:
        out = Image.blend(out, Image.new("RGB", (W, H), (255, 236, 205)), flash / 255 * 0.6)
    return out.convert("RGBA")


def _swipe(A, B, k, d):
    """[CHANGED] angled swipe (gl-transitions "directionalwipe"): a coral band sweeps across at 12°, B behind it"""
    e = k * k * (3 - 2 * k)
    band = 90
    span = W + H * math.tan(math.radians(12)) + 2 * band
    x0 = -band + span * e
    m = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(m)
    sl = H * math.tan(math.radians(12))
    poly = lambda x: [(x, 0), (x - sl, H), (-W, H), (-W, 0)] if d > 0 else [(W - x, 0), (W - x + sl, H), (2 * W, H), (2 * W, 0)]
    dr.polygon(poly(x0 - band), fill=255)
    out = A.copy()
    out.paste(B, (0, 0), m)
    bm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(bm).polygon(poly(x0), fill=255)
    ImageDraw.Draw(bm).polygon(poly(x0 - band), fill=0)
    out.paste(Image.new("RGBA", (W, H), (255, 79, 94, 255)), (0, 0), bm)
    ImageDraw.Draw(out).line([poly(x0)[0], poly(x0)[1]], fill=(14, 11, 32, 255), width=10)
    return out


_GRAIN = []


def grain(cv, t, strength=10):
    """[CHANGED] subtle film grain (6 cycling tiles): breaks the flat digital look, never touches the subtitles"""
    if not _GRAIN:
        rng = np.random.default_rng(3)
        for _ in range(6):
            n = rng.normal(0, 1, (H // 2, W // 2))
            a = (np.abs(n) * strength).clip(0, 60).astype(np.uint8)
            v = np.where(n > 0, 255, 0).astype(np.uint8)
            g = np.dstack([v, v, v, a])
            _GRAIN.append(Image.fromarray(g, "RGBA").resize((W, H), Image.NEAREST))
    cv.alpha_composite(_GRAIN[int(t * 30) % len(_GRAIN)])


def make_frame(scene_fn, scenes, end_t, cuts=None, texture=False):
    """cuts (optional, [CHANGED]): {scene_index: ("cut"|"smash"|"whip"|"iris"|"zoom", opts)}; missing = old zoom punch
    texture (optional, [CHANGED]): film grain on scene-library videos"""
    cuts = cuts or {}

    def frame(t):
        si = max(i for i, s in enumerate(scenes) if t >= s[0])
        s0 = scenes[si][0]
        # [CHANGED] designed transition windows are centred on the cut
        nxt = si + 1 if si + 1 < len(scenes) else None
        win = None
        for j in (si, nxt):
            if j and j in cuts and cuts[j][0] in TRANS_DUR and abs(t - scenes[j][0]) < TRANS_DUR[cuts[j][0]] / 2:
                win = j
        if win:
            a_cv, _ = scene_fn(t, win - 1, BG[scenes[win - 1][2]].copy())
            b_cv, _ = scene_fn(t, win, BG[scenes[win][2]].copy())
            label_chip(a_cv, scenes[win - 1][3], t, scenes[win - 1][0])
            label_chip(b_cv, scenes[win][3], t, scenes[win][0])
            k = (t - scenes[win][0]) / TRANS_DUR[cuts[win][0]] + 0.5
            kind, opt = cuts[win]
            if kind == "whip":
                cv = _whip(a_cv, b_cv, k, opt.get("dir", 1))
            elif kind == "ink":  # [CHANGED]
                cv = _ink(a_cv, b_cv, k, opt.get("at", (W / 2, H / 2)))
            elif kind == "crosszoom":
                cv = _crosszoom(a_cv, b_cv, k)
            elif kind == "swipe":
                cv = _swipe(a_cv, b_cv, k, opt.get("dir", 1))
            else:
                cv = _iris(a_cv, b_cv, k, opt.get("at", (W / 2, H / 2)))
            if texture:
                grain(cv, t)
            if t < end_t:
                R.draw_subs(cv, t)
            return cv.convert("RGB")
        cv, sh = scene_fn(t, si, BG[scenes[si][2]].copy())
        label_chip(cv, scenes[si][3], t, s0)
        k = t - s0
        if si in cuts and cuts[si][0] != "zoom":  # hard / smash cuts: no punch, no white flash
            if sh != (0, 0):  # shake inside a 6% larger frame: no black edges
                mx, my = W * 0.03, H * 0.03
                box = (mx - sh[0], my - sh[1], W - mx - sh[0], H - my - sh[1])
                cv = cv.resize((W, H), Image.BILINEAR, box=box)
            if texture:
                grain(cv, t)
            if t < end_t:
                R.draw_subs(cv, t)
            return cv.convert("RGB")
        if si > 0 and k < 0.2:
            z = 1 + 0.08 * (1 - k / 0.2)
            cw, ch = int(W / z), int(H / z)
            cv = cv.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H))
        if sh != (0, 0):
            base = Image.new("RGBA", (W, H), (0, 0, 0, 255)); base.paste(cv, (int(sh[0]), int(sh[1]))); cv = base
        if texture:
            grain(cv, t)
        if t < end_t:
            R.draw_subs(cv, t)
        if si > 0 and k < 0.07:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - k / 0.07)))))
        return cv.convert("RGB")
    return frame


def _wav(path, tr):
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sfx.SR)
        w.writeframes((np.clip(tr, -1, 1) * 32767).astype(np.int16).tobytes())


def build_audio(here, voice, events, dur, beds=None):
    tr = sfx.build_track(events, dur)
    _wav(f"{here}/sfx.wav", tr)
    if beds is None:
        flt = ("[0:a]aresample=48000,highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2.5,"
               "acompressor=threshold=-20dB:ratio=3.5:attack=5:release=90:makeup=4[v];"
               "[1:a]volume=0.55[s];[v][s]amix=inputs=2:duration=first:normalize=0,"
               "loudnorm=I=-14:TP=-1.0:LRA=7[a]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-i", f"{here}/sfx.wav",
                        "-filter_complex", flt, "-map", "[a]", "-ar", "48000", f"{here}/mix.wav"], check=True)
        return
    # [CHANGED] place beds under the voice, ducked by the voice (sidechain) so the narration stays on top
    _wav(f"{here}/beds.wav", beds)
    flt = ("[0:a]aresample=48000,highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2.5,"
           "acompressor=threshold=-20dB:ratio=3.5:attack=5:release=90:makeup=4,asplit[v][vk];"
           "[2:a]aresample=48000,volume=1.0[b0];[b0][vk]sidechaincompress=threshold=0.04:ratio=6:attack=30:release=500[b];"
           "[1:a]volume=0.55[s];[v][s][b]amix=inputs=3:duration=first:normalize=0,"
           "loudnorm=I=-14:TP=-1.0:LRA=7[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-i", f"{here}/sfx.wav", "-i", f"{here}/beds.wav",
                    "-filter_complex", flt, "-map", "[a]", "-ar", "48000", f"{here}/mix.wav"], check=True)


def main(here, voice, frame, events, dur, out_name):
    args = sys.argv[1:]
    if args and args[0] == "preview":
        for tt in map(float, args[1:]):
            random.seed(int(tt * 100))
            frame(tt).save(f"{here}/prev_{tt:05.2f}.png")
        return
    build_audio(here, voice, events, dur)
    out = f"{here}/{out_name}"
    n = int(dur * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{here}/mix.wav", "-map", "0:v",
                          "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        random.seed(i)
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("done", out)
