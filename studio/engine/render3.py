import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
import json, math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw

import render as R  # noqa: E402  (shared helpers: paste, pop, chip layout, BG, subtitles)
from art import real_avel, chip, stamp, font, OL, WHITE, paper_plane  # noqa: E402
from props3 import hand, energy_can, joint, doctor, arrow_up, year_badge  # noqa: E402
import sfx  # noqa: E402

W, H, FPS = 1080, 1920, 30
HERE = _HERE
VOICE = f"{HERE}/voice.mp3"
DUR = 48.85
END_CARD = 46.43
WORDS = json.load(open(f"{HERE}/_r3_words.json"))
YEL = R.YEL
GREEN, RED, BLUE, AMBER = (40, 170, 90, 255), (220, 50, 60, 255), (60, 120, 220, 255), (240, 150, 20, 255)
paste, pop, clamp = R.paste, R.pop, R.clamp

# subtitles reuse Video 2 engine with this video's words
R.WORDS = WORDS
R.GROUPS = R.build_groups()
R.DUR = DUR


def wt(i):
    return WORDS[i][0]


# ------------------------------------------------------------- backgrounds
def bg_room():
    im = R.grad((34, 22, 62), (104, 58, 132))
    d = ImageDraw.Draw(im)
    for y in range(60, H, 120):
        for x in range(60 if (y // 120) % 2 else 120, W, 120):
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(130, 90, 170))
    return im


def bg_clinic():
    im = R.grad((18, 58, 86), (64, 132, 168))
    d = ImageDraw.Draw(im)
    for y in range(100, H, 220):
        for x in range(100 if (y // 220) % 2 else 210, W, 220):
            d.rectangle((x - 22, y - 7, x + 22, y + 7), fill=(80, 150, 185))
            d.rectangle((x - 7, y - 22, x + 7, y + 22), fill=(80, 150, 185))
    return im


BG = {"room": bg_room(), "lab": R.BG["lab"], "clinic": bg_clinic(), "warn": R.BG["warn"]}

SCENES = [
    (0.0, 5.3, "room", "AVEL'İN TEORİSİ"),
    (5.3, 12.8, "room", "GERÇEK ŞU"),
    (12.8, 22.9, "lab", "O SES NEREDEN GELİYOR?"),
    (22.9, 36.7, "clinic", "60 YILLIK DENEY"),
    (36.7, 42.5, "warn", "AMA ABARTMA"),
    (42.5, DUR + 1, "room", "SON SÖZ"),
]

# ------------------------------------------------------------- SFX cue sheet  (t, kind, gain)
SFX = [(s[0], "woosh", 0.55) for s in SCENES[1:]] + [
    (wt(3), "pop", 0.6), (wt(5), "pop", 0.5), (wt(8), "pop", 0.6),
    (wt(9), "impact", 0.8),
    (wt(16) + 0.1, "can", 0.6), (wt(17), "can", 0.6), (wt(18) + 0.15, "can", 0.6), (wt(19), "can", 0.7),
    (wt(19) + 0.25, "pop", 0.6),
    (wt(26), "pop", 0.6),
    (wt(36), "crack", 1.0), (wt(36) + 0.02, "impact", 0.35),
    (wt(39), "pop", 0.6),
    (wt(44), "pop", 0.6),
    (wt(56), "pop", 0.6), (wt(60), "impact", 0.85), (wt(62), "pop", 0.55),
    (wt(66), "pop", 0.5), (wt(71), "pop", 0.55),
    (wt(81), "pop", 0.55), (wt(87), "pop", 0.6),
    (wt(90), "ding", 0.5), (wt(93), "woosh", 0.4), (wt(96), "impact", 0.6),
    (END_CARD, "woosh", 0.55),
]
for k in range(13):  # year counter ticks
    SFX.append((wt(49) + k * (wt(55) - wt(49)) / 13, "tick", 0.5))

AV_H = 1049


def avel_full(cv, spr, cx=540, bottom=1395, h=930, dx=0, dy=0):
    paste(cv, spr, cx + dx, bottom + dy, scale=h / AV_H, anchor="b")


def avel_close(cv, spr, cx, top, scale, dx=0, dy=0):
    c = spr.crop((0, 0, spr.width, 620))
    paste(cv, c, cx + dx, top + dy + c.height * scale / 2, scale=scale)


def shake_amt(t, t0, dur=0.25, a=14):
    return (random.uniform(-a, a), random.uniform(-a, a)) if t0 <= t < t0 + dur else (0, 0)


def big_text(cv, txt, x, y, size, col=WHITE, sc=1.0):
    if sc <= 0.01:
        return
    f = font(int(size * sc))
    ImageDraw.Draw(cv).text((x, y), txt, font=f, fill=col, anchor="mm", stroke_width=max(2, int(10 * sc)),
                            stroke_fill=OL)


# ------------------------------------------------------------- scenes
def scene_frame(t):
    si = max(i for i, s in enumerate(SCENES) if t >= s[0])
    s0, s1, bgk, lab = SCENES[si]
    cv = BG[bgk].copy()
    sh = (0, 0)

    if si == 0:
        face = "smug" if wt(5) <= t < wt(8) else ("shock" if t >= wt(8) else "neutral")
        avel_full(cv, real_avel(face, False, False, ""), cx=400, dy=6 * math.sin(t * 3))
        if t >= wt(3):
            jit = (9 * math.sin(t * 70), 6 * math.cos(t * 55)) if t >= wt(8) else (0, 0)
            paste(cv, hand(), 820 + jit[0], 820 + jit[1], scale=pop(t, wt(3)) * 0.8,
                  rot=-8 + (6 * math.sin(t * 60) if t >= wt(8) else 0))
            if t >= wt(8):  # motion arcs
                d = ImageDraw.Draw(cv)
                for k in range(3):
                    r = 260 + k * 40
                    d.arc((820 - r, 820 - r, 820 + r, 820 + r), 300, 340, fill=WHITE, width=10)
                    d.arc((820 - r, 820 - r, 820 + r, 820 + r), 200, 240, fill=WHITE, width=10)
        if t >= wt(8):
            paste(cv, chip("ÇITLATMAK = TİTREME?", RED, size=60), W / 2, 380, scale=pop(t, wt(8)))
    elif si == 1:
        if t < wt(11):
            face = "shock"
        elif t < wt(16):
            face = "chatter"
        else:
            face = "chatter"
        jx = 7 * math.sin(t * 65) if t >= wt(11) else 0
        avel_close(cv, real_avel(face, False, False, ""), 540, 470, 1.55, dx=jx)
        sh = shake_amt(t, wt(9), 0.3, 16)
        if t >= wt(9) and t < wt(11):
            big_text(cv, "LAN AVEL!", W / 2, 400, 120, YEL, pop(t, wt(9)))
        if t >= wt(11):
            paste(cv, chip("TİTREMENİN SEBEBİ:", (30, 30, 40, 255), size=58), W / 2, 380, scale=pop(t, wt(11)))
        cans = [wt(16) + 0.1, wt(17), wt(18) + 0.15, wt(19)]
        for k, ct in enumerate(cans):
            if t >= ct:
                paste(cv, energy_can(k), 195 + k * 230, 1210 + 8 * math.sin(t * 4 + k), scale=pop(t, ct) * 0.85,
                      rot=6 * math.sin(t * 3 + k))
        if t >= wt(19) + 0.25:
            paste(cv, stamp("4. KUTU", color=(255, 214, 10, 255), size=80), 790, 980, scale=pop(t, wt(19) + 0.25))
    elif si == 2:
        if t < wt(36):
            b = clamp((t - wt(30)) / (wt(36) - wt(30))) if t >= wt(30) else 0.0
            jt = joint(bubble=b)
        else:
            jt = joint(popped=t < wt(36) + 0.5, bubble=0.0)
        paste(cv, jt, W / 2, 820, scale=1.18)
        sh = shake_amt(t, wt(36), 0.25, 12)
        if t >= wt(26):
            paste(cv, chip("KEMİK KIRILMASI", RED, icon="x", size=60), W / 2, 380, scale=pop(t, wt(26)))
        if wt(30) <= t < wt(36):
            big_text(cv, "GAZ KABARCIĞI", W / 2, 1180, 72, (180, 225, 255, 255), pop(t, wt(33)))
        if t >= wt(36):
            big_text(cv, "ÇIT!", W / 2, 560, 170, YEL, pop(t, wt(36), 0.2))
        if t >= wt(39):
            paste(cv, chip("TİTREMEYLE ALAKASI YOK", RED, icon="x", size=58), W / 2, 1230, scale=pop(t, wt(39)))
    elif si == 3:
        if t < wt(49):  # intro doctor
            paste(cv, doctor("neutral"), W / 2, 1360, scale=pop(t, wt(44)) * 1.25, anchor="b")
            if t >= wt(46):
                paste(cv, chip("Bİ DOKTOR", BLUE, size=60), W / 2, 380, scale=pop(t, wt(46)))
        elif t < wt(66):  # experiment
            paste(cv, doctor("neutral"), 540, 700, scale=0.62, anchor="b")
            n = int(round(60 * clamp((t - wt(49)) / (wt(55) - wt(49)))))
            paste(cv, year_badge(n) if n in (0, 60) else _year(n), 540, 800, scale=0.9)
            lj = (5 * math.sin(t * 40), 0) if t < wt(56) else (0, 0)
            paste(cv, hand(flip=True), 300 + lj[0], 1000, scale=0.7)
            paste(cv, hand(), 780, 1000, scale=0.7)
            big_text(cv, "SOL EL", 300, 1230, 54, YEL)
            big_text(cv, "SAĞ EL", 780, 1230, 54, WHITE)
            if t < wt(56) and int(t * 4) % 2 == 0:
                big_text(cv, "ÇIT!", 300, 760, 64, YEL)
            if t >= wt(60):
                paste(cv, stamp("SIFIR FARK", size=95), 540, 960, scale=1 + 1.2 * (1 - clamp((t - wt(60)) / 0.18)))
                sh = shake_amt(t, wt(60), 0.22, 14)
            if t >= wt(62):
                paste(cv, chip("İKİSİNDE DE ROMATİZMA YOK", GREEN, icon="check", size=52), W / 2, 1340,
                      scale=pop(t, wt(62)))
            if wt(56) <= t < wt(60):
                paste(cv, chip("SONUÇ?", (30, 30, 40, 255), size=62), W / 2, 380, scale=pop(t, wt(56)))
        else:  # 60 years vs 1 minute
            paste(cv, doctor("smug"), 300, 1300, scale=0.95, anchor="b")
            paste(cv, year_badge(60), 300, 470, scale=0.85 * pop(t, wt(66)))
            if t >= wt(71):
                avel_full(cv, real_avel("smug", False, False, ""), cx=790, bottom=1300, h=820)
                paste(cv, chip("SEN: 1 DAKİKA", YEL, fg=(20, 20, 26, 255), size=58), 790, 470 + 0,
                      scale=pop(t, wt(71)))
    elif si == 4:
        if t < wt(81):
            avel_close(cv, real_avel("shock", False, False, ""), 540, 470, 1.55)
            big_text(cv, "ABARTMA!", W / 2, 400, 120, YEL, pop(t, wt(79)))
        else:
            paste(cv, hand("swollen"), W / 2, 840, scale=pop(t, wt(81)) * 1.25, rot=3 * math.sin(t * 2))
            if t >= wt(84):
                paste(cv, chip("ÇOK SIK ÇITLATMA", AMBER, size=58), W / 2, 380, scale=pop(t, wt(84)))
            if t >= wt(87):
                paste(cv, chip("= ŞİŞLİK OLABİLİR", RED, size=58), W / 2, 1300, scale=pop(t, wt(87)))
    else:
        if t < END_CARD:
            face = "shock" if t >= wt(93) else "smug"
            avel_full(cv, real_avel(face, False, False, ""), cx=470, dy=5 * math.sin(t * 3))
            if t >= wt(90):
                paste(cv, chip("EKLEMLER", GREEN, icon="check", size=60), 470, 1040, scale=pop(t, wt(90)))
            if t >= wt(93):
                k = clamp((t - wt(93)) / 0.5)
                paste(cv, arrow_up(330), 880, 1080 - 260 * k, scale=1.0, alpha=k)
            if t >= wt(96):
                paste(cv, chip("SORUN BURADA", RED, size=60), 520, 380, scale=pop(t, wt(96)))
                sh = shake_amt(t, wt(96), 0.22, 12)
        else:
            cv = BG["warn"].copy()
            k = pop(t, END_CARD, 0.4)
            paste(cv, paper_plane(), 540 + 30 * math.sin(t * 3), 640, scale=k * 1.2, rot=8 * math.sin(t * 2))
            for i, line in enumerate(("PARMAK ÇITLATAN", "AVELLERE", "AT GİTSİN")):
                big_text(cv, line, W / 2, 930 + i * 120, 96, YEL if i == 1 else WHITE)
            avel_close(cv, real_avel("smug", False, False, ""), 540, 1330, 0.6)
            lab = "SON SÖZ"

    paste(cv, chip(lab, YEL, fg=(20, 20, 26, 255), size=58), W / 2, 205, scale=pop(t, s0, 0.3))
    return cv, sh, si, s0


_YCACHE = {}


def _year(n):
    if n not in _YCACHE:
        from props3 import year_badge as yb
        _YCACHE[n] = yb.__wrapped__(n)
    return _YCACHE[n]


def frame(t):
    cv, sh, si, s0 = scene_frame(t)
    k = t - s0
    if si > 0 and k < 0.2:
        z = 1 + 0.08 * (1 - k / 0.2)
        cw, ch = int(W / z), int(H / z)
        cv = cv.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H))
    if sh != (0, 0):
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255)); base.paste(cv, (int(sh[0]), int(sh[1]))); cv = base
    if t < END_CARD:
        R.draw_subs(cv, t)
    if si > 0 and k < 0.07:
        cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - k / 0.07)))))
    return cv.convert("RGB")


def build_audio(out_wav):
    tr = sfx.build_track(SFX, DUR)
    with wave.open(f"{HERE}/sfx.wav", "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sfx.SR)
        w.writeframes((np.clip(tr, -1, 1) * 32767).astype(np.int16).tobytes())
    flt = ("[0:a]aresample=48000,highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2.5,"
           "acompressor=threshold=-20dB:ratio=3.5:attack=5:release=90:makeup=4[v];"
           "[1:a]volume=0.55[s];[v][s]amix=inputs=2:duration=first:normalize=0,"
           "loudnorm=I=-14:TP=-1.0:LRA=7[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", VOICE, "-i", f"{HERE}/sfx.wav",
                    "-filter_complex", flt, "-map", "[a]", "-ar", "48000", out_wav], check=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "preview":
        for tt in map(float, args[1:]):
            random.seed(int(tt * 100))
            frame(tt).save(f"{HERE}/prev_{tt:05.2f}.png")
        sys.exit()
    out = args[0] if args else f"{HERE}/avel_video3.mp4"
    build_audio(f"{HERE}/mix.wav")
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{HERE}/mix.wav", "-map", "0:v",
                          "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        random.seed(i)
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 300 == 0:
            print(i, "/", n, flush=True)
    p.stdin.close(); p.wait()
    print("done", out)
