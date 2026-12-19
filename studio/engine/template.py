"""Template Avel short: script (paragraphs) + plan (JSON) + voice → video.mp4, kapak.png, paylasim.txt.

Script paragraphs (blank-line separated) map to scenes:
  P0 hook (Avel's theory) · P1 "Olum mal mısın?" · P2..Pk facts (plan.facts, in order)
  · paragraph starting "Kural" → rule list · last paragraph → end card (roast line + follow CTA).
Anchors in the plan are words from the script ("kılavuz"); the chip pops when that word is spoken.
"""
import json, math, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = sys.argv[:1]

from PIL import Image  # noqa: E402
import engine as E  # noqa: E402
from engine import (paste, pop, clamp, big_text, avel_close, avel_full, shake_amt, stamp_in, end_card,  # noqa: E402
                    make_frame, setup_words, build_audio, YEL, WHITE, W, H, GREEN, RED, BLUE, DARK, AMBER, BG, R, FPS)
from common import olum, fit  # noqa: E402
from art import real_avel, chip, stamp, virus, snowflake, bus, rain_cloud, paper_plane  # noqa: E402
import props9, props4, props3, extra_props  # noqa: E402
from cover2 import make_cover  # noqa: E402
from align import align  # noqa: E402
import animate  # noqa: E402  # [CHANGED] puppet acting
import scenes as SL  # noqa: E402
import cards as CARDS  # noqa: E402  # [CHANGED] info cards for flow videos  # [CHANGED] scene library: locations, camera, mood, screen inserts

BG["winter"] = R.BG["winter"]
COL = {"green": GREEN, "red": RED, "blue": BLUE, "dark": DARK, "amber": AMBER, "yellow": YEL}
PROPS = {
    "car": props9.car, "plane": props9.plane, "cat": props9.cat, "cart": props9.cart, "price_tag": props9.price_tag,
    "gauge": props9.gauge, "money": props9.money, "house": props9.house, "contract": props9.contract,
    "headset": props9.headset, "wifi": props9.wifi, "brake": props9.brake, "fuel_icon": props9.fuel_icon,
    "calendar_page": props9.calendar_page, "balcony_net": props9.balcony_net,
    "phone_sms": props4.phone_sms, "phone_site": props4.phone_site, "phone_call": props4.phone_call,
    "credit_card": props4.credit_card, "fish_hook": props4.hook, "door": props4.door, "month_row": props4.month_row,
    "hand": props3.hand, "energy_can": props3.energy_can, "doctor": props3.doctor,
    "car3d": lambda model="sedan_red", view="q_front", sign=None: _car3d_prop(model, view, sign),  # [CHANGED] rendered 3D car
    "car_real": lambda view="q_front": _real_prop("car_real_" + view),
    "real": lambda name="dip_clean": _real_prop(name),  # [CHANGED] any still from our own 3D scenes (assets/props3d/<name>.png)  # [CHANGED] realistic 3D car (Blender EEVEE, CC BY 4.0 model)
    "virus": virus, "snowflake": snowflake, "bus": bus, "rain_cloud": rain_cloud, "paper_plane": paper_plane,
    "headphones": extra_props.headphones, "phone_batt": extra_props.phone_batt,
    "traffic_light": extra_props.traffic_light, "rice_bowl": extra_props.rice_bowl,
    "tire": extra_props.tire, "tire_label": extra_props.tire_label, "pressure_gauge": extra_props.pressure_gauge, "cell_tower": extra_props.cell_tower, "razor": extra_props.razor, "hair_diagram": extra_props.hair_diagram, "horoscope_card": extra_props.horoscope_card, "bull_head": extra_props.bull_head, "cape": extra_props.cape, "vision_compare": extra_props.vision_compare, "speaker_phone": extra_props.speaker_phone, "elevator": extra_props.elevator, "coffee_cup": extra_props.coffee_cup, "pareidolia": extra_props.pareidolia, "fortune_phone": extra_props.fortune_phone, "creatine_tub": extra_props.creatine_tub, "study_card": extra_props.study_card, "windshield": extra_props.windshield, "toothbrush": extra_props.toothbrush, "tooth_diagram": extra_props.tooth_diagram, "puffer_jacket": extra_props.puffer_jacket, "belt_diagram": extra_props.belt_diagram, "brake_pedal": extra_props.brake_pedal, "abs_diagram": extra_props.abs_diagram,  # [CHANGED] diş konuları  # [CHANGED] tyre props, windshield
}


def load_auto_props():
    """[CHANGED] props drawn by Claude in the cloud for a video (studio/engine/auto_props/<name>.py, function <name>)"""
    import importlib.util as _U, glob as _g
    for f in sorted(_g.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "auto_props", "*.py"))):
        n = os.path.basename(f)[:-3]
        try:
            sp = _U.spec_from_file_location("auto_" + n, f); m = _U.module_from_spec(sp); sp.loader.exec_module(m)
            PROPS[n] = getattr(m, n)
        except Exception as e:  # noqa: BLE001
            print("otomatik prop yüklenemedi:", n, e)


load_auto_props()


def _real_prop(name):
    """[CHANGED] pre-rendered realistic 3D prop (assets/props3d/<name>.png) as a white-outlined sticker like the other props"""
    from PIL import ImageFilter
    im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "props3d", name + ".png")).convert("RGBA")
    im = im.crop(im.getbbox())
    pad = 30
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad))
    a = big.getchannel("A").point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(1.5))
    st = Image.new("RGBA", big.size, (255, 255, 255, 255)); st.putalpha(a)
    ol = Image.new("RGBA", big.size, (14, 11, 32, 255)); ol.putalpha(a.filter(ImageFilter.MaxFilter(9)))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0)); out.alpha_composite(ol); out.alpha_composite(st); out.alpha_composite(big)
    return out


def _car3d_prop(model, view, sign=None):
    """[CHANGED] 3D car sprite; sign="HGS" hangs a toll-gantry sign over it (covers that need the context)"""
    from PIL import ImageDraw
    car = SL.car3d(model, view)
    if car is None:
        return props9.car()
    if not sign:
        return car
    from art import font
    f = font(78)
    tw = f.getlength(sign)
    w = max(car.width, int(tw + 160))
    im = Image.new("RGBA", (w, car.height + 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 30, w - 10, 84), 18, fill=(28, 24, 60), outline=(14, 11, 32), width=8)   # gantry beam
    sx = w / 2
    d.rounded_rectangle((sx - tw / 2 - 36, 0, sx + tw / 2 + 36, 120), 24, fill=(255, 201, 60), outline=(14, 11, 32), width=9)
    d.text((sx, 62), sign, font=f, fill=(14, 11, 32), anchor="mm")
    im.alpha_composite(car, ((w - car.width) // 2, 150))
    return im


def strip_tags(text):
    """[CHANGED] drop ElevenLabs audio tags ([laughs], [sarcastic] …) so they never reach subtitles or timing"""
    return re.sub(r"[ \t]*\[[^\]\n]*\][ \t]*", " ", text).strip()


def tr_low(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def norm(w):
    return re.sub(r"[^\wçğıöşü]", "", tr_low(w))


def _args(spec):
    args = dict(spec.get("args", {}))
    for k, v in list(args.items()):
        if isinstance(v, list):
            args[k] = tuple(v)
    args.pop("t", None)
    return args


def is_anim(spec):
    """[CHANGED] canlı sahne: fonksiyonun t (0→1) parametresi varsa sahne boyunca oynar"""
    import inspect
    try: return bool(spec) and "t" in inspect.signature(PROPS[spec["name"]]).parameters
    except Exception: return False


def make_prop(spec):
    if not spec:
        return None
    return PROPS[spec["name"]](**_args(spec), **({"t": 1.0} if is_anim(spec) else {}))


class Anim:
    """[CHANGED] canlı sahne kareleri: sahnenin başı→sonu t=0→1, 30 adımda önbellekli"""
    def __init__(self, spec, s0, s1):
        self.f, self.a, self.s0, self.s1, self.c = PROPS[spec["name"]], _args(spec), s0, max(s0 + 0.5, s1 - 0.25), {}
    def at(self, t):
        k = round(min(1.0, max(0.0, (t - self.s0) / (self.s1 - self.s0))) * 30)
        if k not in self.c: self.c[k] = self.f(t=k / 30, **self.a)
        return self.c[k]


def fitted(img, bw, bh, mul=1.0):
    return min(bw / img.width, bh / img.height) * mul


SAFE_BOTTOM = R.SUB_Y - 80  # [CHANGED] no chip may reach the subtitle band (the orange-chip error)
LAYOUT_WARN = []


def guard_y(y, img, what=""):
    """[CHANGED] keep a chip above the subtitles; logs every move so the QC report shows it"""
    lim = SAFE_BOTTOM - img.height / 2
    if y > lim:
        LAYOUT_WARN.append(f"{what}: y {int(y)} → {int(lim)} (altyazının üstüne alındı)")
        return lim
    return y


def fchip(text, col, icon=None, size=56, maxw=820):  # [CHANGED] 820: right rail stays clear
    c = chip(text, col, icon=icon, size=size)
    while c.width > maxw and size > 30:
        size -= 3
        c = chip(text, col, icon=icon, size=size)
    return c


class Timeline:
    def __init__(self, words, script):
        self.words = words
        paras = [p.split() for p in re.split(r"\n\s*\n", script.strip()) if p.strip()]
        self.ranges, i = [], 0
        for p in paras:
            self.ranges.append((i, i + len(p))); i += len(p)
        self.paras = paras

    def t(self, idx):
        idx = max(0, min(idx, len(self.words) - 1))
        return self.words[idx][0]

    def para_start(self, p):
        return self.t(self.ranges[p][0])

    def anchor(self, p, key, default_frac=0.3):
        """time of first word in paragraph p starting with key (normalised); falls back to a fraction of the paragraph"""
        a, b = self.ranges[p]
        if key:
            kk = norm(key)
            for i in range(a, b):
                if norm(self.words[i][2]).startswith(kk):
                    return self.t(i)
        return self.t(a + int((b - a) * default_frac))

    def find(self, p, key):
        """[CHANGED] time of the first word in paragraph p starting with key, or None (no fallback)"""
        if not key:
            return None
        a, b = self.ranges[p]
        kk = norm(key)
        for i in range(a, b):
            if norm(self.words[i][2]).startswith(kk):
                return self.t(i)
        return None

    def find_n(self, p, key, n=1):
        """[CHANGED] time of the n-th word (1-based) in paragraph p starting with key, or None"""
        a, b = self.ranges[p]
        kk, c = norm(key), 0
        for i in range(a, b):
            if norm(self.words[i][2]).startswith(kk):
                c += 1
                if c == n:
                    return self.t(i)
        return None

    def word_end(self, p, key):
        a, b = self.ranges[p]
        kk = norm(key)
        for i in range(a, b):
            if norm(self.words[i][2]).startswith(kk):
                return self.words[i][1]
        return None


def build(plan, script, voice, outdir, no=None, preview=None, log=print):
    os.makedirs(outdir, exist_ok=True)
    work = os.path.join(outdir, ".work"); os.makedirs(work, exist_ok=True)
    LAYOUT_WARN.clear()
    script = strip_tags(script)  # [CHANGED] tags are spoken direction, not on-screen text
    tempo = float(plan.get("tempo") or 1.0)  # [CHANGED] plan.tempo 1.08–1.15: faster speech, pitch kept (ffmpeg atempo)
    if abs(tempo - 1.0) > 0.005:
        fast = os.path.join(work, "voice_tempo.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-filter:a", f"atempo={tempo:.3f}", "-ac", "1", "-ar", "44100", fast], check=True)
        voice = fast
    log("Ses hizalanıyor…")
    words, dur = align(voice, script)
    holds = plan.get("holds") or []  # [CHANGED] {"p": 2, "sec": 0.8}: a beat of silence before paragraph p lets the previous moment land
    if holds:
        words = [list(w_) for w_ in words]
        starts, i = [], 0
        for para in re.split(r"\n\s*\n", script.strip()):
            n = len(re.sub(r"\[[^\]]*\]", " ", para).split())  # [FIX] ElevenLabs tags ([mischievously]…) are not spoken words
            if n:
                starts.append(i); i += n
        import numpy as _np
        raw_ = subprocess.run(["ffmpeg", "-v", "error", "-i", voice, "-ac", "1", "-ar", "44100", "-f", "s16le", "-"], capture_output=True).stdout
        pcm_ = _np.frombuffer(raw_, _np.int16).astype(_np.float32)
        def quiet_(tc):  # [FIX] the aligner's word edges can touch: cut at the quietest 20 ms near the boundary, never inside a word
            a_, b_ = int(max(0, tc - 0.12) * 44100), int(min(len(pcm_) / 44100, tc + 0.45) * 44100)  # aligner edges run early: look mostly ahead
            win_ = 882
            if b_ - a_ < win_ * 2:
                return tc
            seg_ = pcm_[a_:b_]
            n_ = len(seg_) // win_
            rms_ = _np.sqrt((seg_[:n_ * win_].reshape(n_, win_) ** 2).mean(axis=1))
            return (a_ + (int(rms_.argmin()) + 0.5) * win_) / 44100
        cuts_ = []
        for h_ in holds:
            pi = int(h_.get("p", 2)) - 1
            if h_.get("after"):  # [FIX] {"p": 1, "after": "ohh"}: stretch a real breath after that word — never split two joined words
                a0 = starts[pi] if 0 <= pi < len(starts) else 0
                b0 = starts[pi + 1] if pi + 1 < len(starts) else len(words)
                kk_ = re.sub(r"[^\wçğıöşü]", "", h_["after"].lower())
                wi = next((i + 1 for i in range(a0, b0) if re.sub(r"[^\wçğıöşü]", "", words[i][2].lower()).startswith(kk_)), None)
                if wi is None or wi >= len(words):
                    continue
                gap = (words[wi - 1][1], words[wi][0])
                a_, b_ = int((gap[0] - 0.03) * 44100), int((gap[1] + 0.12) * 44100)
                seg_ = pcm_[a_:b_]
                n_ = max(1, len(seg_) // 220)
                rms_ = _np.sqrt((seg_[:n_ * 220].reshape(n_, 220) ** 2).mean(axis=1)) if len(seg_) >= 220 else _np.zeros(1)
                cuts_.append(((a_ + (int(rms_.argmin()) + 0.5) * 220) / 44100, float(h_.get("sec", 0.8)), wi))
            elif "keep" in h_ and 0 < pi < len(starts) and starts[pi] < len(words):
                # [CHANGED] {"p": 2, "keep": 0.15}: tighten the recorded pause before paragraph p to `keep` s — cuts only digital silence
                wi = starts[pi]
                a_ = int(max(0, words[wi - 1][1] - 0.25) * 44100)
                b_ = int(min(len(pcm_) / 44100, words[wi][0] + 0.45) * 44100)
                n_ = (b_ - a_) // 220
                if n_ > 2:
                    rms_ = _np.sqrt((pcm_[a_:a_ + n_ * 220].reshape(n_, 220) ** 2).mean(axis=1))
                    best, cur = (0, 0), None
                    for i_, q_ in enumerate(rms_ < 40):
                        if q_ and cur is None:
                            cur = i_
                        if (not q_ or i_ == n_ - 1) and cur is not None:
                            end_ = i_ if not q_ else i_ + 1
                            if end_ - cur > best[1] - best[0]:
                                best = (cur, end_)
                            cur = None
                    r0, r1 = (a_ + best[0] * 220) / 44100, (a_ + best[1] * 220) / 44100
                    keep_ = float(h_["keep"])
                    if r1 - r0 > keep_ + 0.05:
                        cuts_.append((r0 + keep_ / 2, -(r1 - r0 - keep_), wi))
            elif 0 < pi < len(starts) and starts[pi] < len(words):
                wi = starts[pi]
                cuts_.append((quiet_((words[wi - 1][1] + words[wi][0]) / 2), float(h_.get("sec", 0.8)), wi))
        if cuts_:
            cuts_.sort()
            parts, prev, fl = [], 0.0, []
            for k_, (tc, sec, wi) in enumerate(cuts_):
                fin_ = ",afade=t=in:d=0.015" if k_ else ""
                fl.append(f"[0:a]atrim={prev}:{tc},asetpts=PTS-STARTPTS{fin_},afade=t=out:st={max(0.0, tc - prev - 0.015)}:d=0.015[a{k_}]")
                parts.append(f"[a{k_}]")
                if sec > 0:  # insert a beat of silence
                    fl.append(f"anullsrc=r=44100:cl=mono,atrim=0:{sec}[s{k_}]")
                    parts.append(f"[s{k_}]")
                    prev = tc
                else:  # [CHANGED] sec < 0: drop that much recorded silence
                    prev = tc - sec
            fl.append(f"[0:a]atrim={prev},asetpts=PTS-STARTPTS,afade=t=in:d=0.015[a{len(cuts_)}]")
            parts.append(f"[a{len(cuts_)}]")
            fc = ";".join(fl) + ";" + "".join(parts) + f"concat=n={len(parts)}:v=0:a=1[out]"
            held = os.path.join(work, "voice_held.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-filter_complex", fc, "-map", "[out]", "-ac", "1", "-ar", "44100", held], check=True)
            voice = held
            for tc, sec, wi in cuts_:
                for w_ in words[wi:]:
                    w_[0] += sec; w_[1] += sec
                dur += sec
    json.dump(words, open(os.path.join(work, "words.json"), "w"), ensure_ascii=False)
    setup_words(words, dur)
    TL = Timeline(words, script)
    actor = animate.Actor(plan, TL, words, voice, work)  # [CHANGED] animated Avel (lip-sync, gestures, legs)
    P = len(TL.paras)
    if P < 4:
        raise ValueError("Metin en az 4 paragraf olmalı (kanca, olum, gerçek, son).")
    rule_p = next((i for i in range(2, P - 1) if norm(TL.paras[i][0]).startswith("kural")), None)
    fact_ps = [i for i in range(2, P - 1) if i != rule_p]
    # end card starts at the sentence that holds "…avellere at gitsin"
    a, b = TL.ranges[P - 1]
    end_t = TL.para_start(P - 1)
    for i in range(a, b):
        if re.match(r"avell[ea]r", norm(words[i][2])):
            j = i
            while j > a and not re.search(r"[.!?]$", words[j - 1][2]):
                j -= 1
            end_t = TL.t(j)
            break

    CINE = plan.get("style") == "cine"  # [CHANGED] cine: every shot a 3D clip, top subtitles, hard cuts, no chips/cards/end card
    FLOW = plan.get("style") in ("flow", "cine")  # [CHANGED] flow: one moving world + cards, Avel only on the "olum" beat, no labels
    R.SUB_STYLE = "top" if CINE else "karaoke"
    LB = (lambda x: "") if FLOW else (lambda x: x)
    scenes = [(0.0, "city" if plan.get("bg") is None else plan["bg"], LB("AVEL'İN TEORİSİ"), ("hook", 0))]
    scenes.append((TL.para_start(1), "warn", LB("GERÇEK ŞU"), ("olum", 1)))
    facts = plan.get("facts", [])
    for n, p in enumerate(fact_ps):
        f = facts[n] if n < len(facts) else {}
        scenes.append((TL.para_start(p), f.get("bg", "lab" if n % 2 == 0 else "clinic"), LB(f.get("label", "BAK ŞİMDİ")), ("fact", p, f)))
    if rule_p is not None:
        scenes.append((TL.para_start(rule_p), "city", LB("KURAL BASİT"), ("rule", rule_p)))
    scenes.append((TL.para_start(P - 1), plan.get("bg") or "city", LB("SON SÖZ"), ("final", P - 1)))
    SCN = [(s[0], (scenes[k + 1][0] if k + 1 < len(scenes) else dur + 1), s[1], s[2]) for k, s in enumerate(scenes)]
    META = [s[3] for s in scenes]

    # ---- precompute sprites + cue times
    events = []
    hook_prop = make_prop(plan.get("hook_prop"))
    hook_anim = Anim(plan["hook_prop"], SCN[0][0], SCN[0][1]) if is_anim(plan.get("hook_prop")) else None   # [CHANGED]
    if hook_prop is not None and hook_anim:
        hook_sc = fitted(hook_prop, 900, 600, plan["hook_prop"].get("scale", 1.0))   # canlı sahne: Avel yok, sahne büyük
    elif hook_prop is not None:
        hs = plan.get("hook_prop", {})
        hook_sc = fitted(hook_prop, 520, 520, hs.get("scale", 1.0))
        actor.set_prop(hook_prop)
    hk = plan.get("hook_chip")
    hook_chip_t = TL.anchor(0, hk[0] if hk else None, 0.6) if hk else None
    if hook_chip_t:
        events.append((hook_chip_t, "pop", .55))
    om = plan.get("olum", {})
    t_olum = TL.para_start(1)
    swap_t = TL.word_end(1, "mısın") or (t_olum + 1.2)
    if om.get("hold", 1.0):  # [CHANGED] default 1 s; keep "OLUM MAL MISIN?!" on screen at least this long; the chip comes with the next shot
        swap_t = max(swap_t, t_olum + float(om.get("hold", 1.0)))  # [FIX] plans without "hold" crashed
    events += [(t_olum, "impact", .85), (swap_t, "pop", .55)]
    bottom = None
    if om.get("bottom"):
        bt = TL.anchor(1, om["bottom"][0], 0.6)
        bottom = (om["bottom"][1], COL.get(om["bottom"][2], RED), om["bottom"][3] if len(om["bottom"]) > 3 else None, bt)
        events.append((bt, "pop", .55))
    oc = list(om.get("chip") or [])
    if len(oc) >= 3 and oc[1] not in COL and oc[2] in COL: oc = oc[1:]   # [FIX] yazar bazen bottom gibi [ANCHOR, METİN, renk, ikon] veriyo → ilk kelime etikette çıkıyo, renk ikon sanılıyodu
    swap_chip = (oc[0], COL.get(oc[1], RED) if len(oc) > 1 else RED, oc[2] if len(oc) > 2 and oc[2] in ("check", "x") else None) if oc else None

    fact_cache = {}
    fact_rows = {}
    ANIM = {}
    for meta in META:
        if meta[0] != "fact":
            continue
        _, p, f = meta
        pr = make_prop(f.get("prop"))
        if is_anim(f.get("prop")):   # [CHANGED] canlı sahne: daha büyük, sahne boyunca oynar
            si_ = next(k for k, m in enumerate(META) if m is meta)
            ANIM[p] = Anim(f["prop"], SCN[si_][0], SCN[si_][1])
            sc = fitted(pr, 920, 600, f["prop"].get("scale", 1.0))
        else:
            sc = fitted(pr, 720, 430, f.get("prop", {}).get("scale", 1.0)) if pr is not None else None  # [CHANGED] smaller prop, safe zone
        items = []
        fact_rows[p] = [(TL.anchor(p, c[0], 0.25 + 0.25 * k), c[1], SL.CORAL if c[2] == "red" else SL.MINT if c[2] == "green"
                         else SL.YELLOW if c[2] == "amber" else SL.LILAC) for k, c in enumerate(f.get("chips", [])[:3])]
        for k, c in enumerate(f.get("chips", [])[:3]):
            t0 = TL.anchor(p, c[0], 0.25 + 0.25 * k)
            items.append((t0, fchip(c[1], COL.get(c[2], GREEN), c[3] if len(c) > 3 else None), 960 + k * 100))  # [CHANGED] chips above the subtitle band (safe zone)
            events.append((t0, "pop", .5))
        big = None
        if f.get("big"):
            bt = TL.anchor(p, f["big"][0], 0.2)
            big = (bt, f["big"][1]); events.append((bt, "pop", .55))
        st = None
        if f.get("stamp"):
            stt = TL.anchor(p, f["stamp"][0], 0.7)
            st = (stt, f["stamp"][1]); events.append((stt, "impact", .8))
        fact_cache[p] = (pr, sc, items, big, st)

    # [CHANGED] scene library: a scene with a "set" block gets a location/camera/mood (or a screen insert)
    sets = plan.get("sets", {}) or {}
    SET = {}
    for si, meta in enumerate(META):
        kind = meta[0]
        if kind == "fact":
            spec = meta[2].get("set")
        else:
            spec = sets.get({"hook": "hook", "olum": "olum", "rule": "rule", "final": "final"}[kind])
        if not spec:
            continue
        p = meta[1]
        defaults = {"hook": ("left", 700), "olum": ("center", 700), "fact": (None, 700), "rule": ("center", 600),
                    "final": ("center", 700)}[kind]
        if FLOW and kind != "olum" and "avel" not in spec:
            spec = dict(spec, avel=False)  # Avel only appears on the "olum" beat — unless the set casts him ([CHANGED] acting a line)
        if kind == "olum" and "cam" not in spec and "screen" not in spec:
            spec = dict(spec, cam="vertigo", focus="avel")  # [CHANGED] dolly zoom on the "olum" beat
        SET[si] = SL.make_set(spec, SCN[si][0], SCN[si][1], lambda w, p=p: TL.find(p, w), defaults[0], defaults[1])  # [CHANGED] shots
        subs_ = [r for _, r in SET[si].shots] if isinstance(SET[si], SL.MultiSet) else [SET[si]]
        for k_, r_ in enumerate(subs_):
            if k_:
                if not CINE:  # [CHANGED] cine: silent hard cuts (user: no "fiyu" on every cut)
                    events.append((r_.s0, "woosh", .45))  # [CHANGED] each new shot cuts on a whoosh
            for tb, ch in r_.beats:
                events.append((tb, "impact" if ch.get("cam") == "punch" else "woosh", .5))

    # [CHANGED] cards: (kind, spec, t_in, cue) per scene index
    CARD = {}
    for si, meta in enumerate(META):
        if meta[0] == "fact" and meta[2].get("card"):
            c, p = meta[2]["card"], meta[1]
        elif meta[0] == "rule" and FLOW and plan.get("rule"):
            p = meta[1]
            c = {"type": "checklist", "title": "KURAL BASİT",
                 "items": [[r[0], re.sub(r"^\s*\d+\)\s*", "", r[1]), r[2] if len(r) > 2 else ""] for r in plan["rule"][:5]]}
        else:
            continue
        if c.get("type") not in CARDS.KINDS:
            continue
        cue = (lambda w, p=p: TL.find(p, w) if w else None)
        t_in = cue(c.get("at")) or (SCN[si][0] + 0.35)
        c = dict(c, _out=cue(c.get("out")))  # [CHANGED] a card can leave mid-scene so Avel can act the next line
        CARD[si] = (c["type"], c, t_in, cue)
        events.append((t_in, "pop", .5))
        for key in ("steps", "items", "rows", "cols"):
            for it in c.get(key, []):
                ti = cue(it[0])
                if ti:
                    events.append((ti, "pop", .45))
        for key in ("total", "big"):
            v = c.get(key)
            if v:
                tc = cue(v[4] if key == "total" and len(v) > 4 else v[0]) if key == "big" or len(v) > 4 else t_in + 0.6
                for k in range(8):
                    events.append(((tc or t_in) + 0.25 + k * 0.13, "tick", .45))
        if c.get("type") == "stat":
            for k in range(8):
                events.append((t_in + 0.3 + k * 0.15, "tick", .45))
        if c.get("type") == "scan":
            events.append((t_in + 1.35, "beep", .6))
        if c.get("type") == "stack":
            for col_ in c.get("cols", []):
                tc_ = cue(col_[0])
                for b_ in range(int(col_[2]) if len(col_) > 2 else 1):
                    if tc_:
                        events.append((tc_ + 0.12 * b_ + 0.15, "tick", .5))
        if c.get("type") in ("alert", "hook"):
            events.append(((cue(c.get("verdict_at")) or t_in + 0.9), "impact", .6))

    rule_items = []
    if rule_p is not None:
        for k, r in enumerate(plan.get("rule", [])[:3]):
            t0 = TL.anchor(rule_p, r[0], 0.2 + 0.25 * k)
            rule_items.append((t0, fchip(r[1], GREEN, None, 54), 560 + k * 140))
            events.append((t0, "pop", .55))
    olum_chip_img = None
    BUB = []  # [CHANGED] speech bubbles next to Avel's head: (t0, t1, text, side, paragraph)
    for k_, b_ in enumerate(plan.get("bubbles", []) or []):
        p_ = int(b_.get("p", 1)) - 1
        if not 0 <= p_ < P:
            continue
        tb = TL.find_n(p_, b_.get("at"), int(b_.get("n", 1))) if b_.get("at") else None
        if tb is None:
            continue
        BUB.append((tb, tb + float(b_.get("dur", 0.9)), b_.get("text", "ÇIT!"), b_.get("side", 1 if k_ % 2 == 0 else -1), p_))
        events.append((tb, "pop", .7))

    def scene(t, si, cv):
        sh = (0, 0)
        kind = META[si][0]
        s0 = SCN[si][0]
        if SCN[si][2] == "winter":
            R.draw_snow(cv, t, 0.7)
        rs = SET.get(si)
        cb = (lambda c, x, y, h, k=kind: actor.full(c, t, k, cx=x, bottom=y, h=h)) if rs else None
        if rs:
            extra = None
            if kind == "fact" and rs.screen and rs.screen.get("type") == "phone":
                _, _, items_, big_, _ = fact_cache[META[si][1]]
                extra = {"rows": [(t0 - s0, txt_, col_) for t0, txt_, col_ in fact_rows[META[si][1]]],
                         "big": (big_[0] - s0, big_[1]) if big_ else None}
            rs.draw(cv, t, cb, extra)
            if rs.head:  # [CHANGED] sound words pop next to Avel's head
                hx, hy, hh = rs.head
                for t0_, t1_, txt_, side_, p_ in BUB:
                    if t0_ <= t < t1_ and SCN[si][0] <= t0_ < SCN[si][1]:
                        CARDS.speech(cv, txt_, hx + side_ * hh * 0.2, hy - hh * 0.05, (t - t0_) / (t1_ - t0_), side_,
                                     size=int(max(56, min(96, hh * 0.11))))
        if kind == "hook":
            hl = plan.get("hook", ["", ""])
            if rs and not (plan.get("sets", {}).get("hook", {}).get("prop")):
                pass  # [CHANGED] the location tells the story; floating hook prop only on request
            elif hook_anim:   # [CHANGED] canlı sahne: yanlışın yapıldığı an, Avel yerine
                paste(cv, hook_anim.at(t), W / 2, 1000, scale=hook_sc * pop(t, 0.0, 0.3))
            elif hook_prop is not None and not actor.holds_prop:  # [CHANGED] held props live in Avel's hand
                hs = plan.get("hook_prop", {})
                paste(cv, hook_prop, hs.get("x", 760), hs.get("y", 1080), scale=hook_sc * pop(t, 0.3), rot=hs.get("rot", 0))
            if not rs and not hook_anim:
                actor.full(cv, t, "hook", cx=270, bottom=1420, h=720, face=plan.get("hook_face", "smug"))  # [CHANGED]
            hh_ = plan.get("hook_hold") or (2.6 if (rs and isinstance(rs, SL.MultiSet)) else None)  # [CHANGED] story hooks: title leaves after the first beat
            if not CINE and (hh_ is None or t < hh_):  # [CHANGED] cine: the subtitle line is the hook
                out_ = 1.0 if hh_ is None else min(1.0, max(0.0, (hh_ - t) / 0.25))
                fit(cv, hl[0], W / 2, 420, 110, WHITE, pop(t, 0.0) * (0.6 + 0.4 * out_) if out_ < 1 else pop(t, 0.0))  # [CHANGED] below the label (safe zone)
                if out_ > 0.3:
                    fit(cv, hl[1], W / 2, 545, 104, YEL, pop(t, 0.15))
            if hook_chip_t and t >= hook_chip_t and not CINE:
                paste(cv, fchip(hk[1], DARK, None, 52), W / 2, 680, scale=pop(t, hook_chip_t))
        elif kind == "olum" and CINE:  # [CHANGED] the clip plays the beat; a short shake on the hit
            sh = shake_amt(t, t_olum, 0.25, 10)
        elif kind == "olum":
            sh = olum(cv, t, t_olum, swap_t, swap_chip, bottom, flash=om.get("flash", True),
                      draw_avel=(lambda c: None) if rs else (lambda c: actor.close(c, t, "olum", 540, 470, 1.55)))  # [CHANGED]
        elif kind == "fact" and si in CARD:  # [CHANGED] card over the softened world
            ck, cspec, t_in, cue = CARD[si]
            t_out = cspec.get("_out")
            ramp = min(1.0, max(0.0, (t - t_in + 0.15) / 0.4))
            if t_out is not None:
                ramp = min(ramp, max(0.0, 1 - (t - t_out) / 0.3))
            cv = CARDS.blur_bg(cv, cspec.get("blur", CARDS.BLUR.get(ck, 1.0)) * ramp)
            if t >= t_in and (t_out is None or t < t_out):
                CARDS.KINDS[ck](cv, cspec, t, t_in, cue)
        elif kind == "fact":
            pr, sc, items, big, st = fact_cache[META[si][1]]
            if rs and rs.screen and rs.screen.get("type") == "phone":
                items, big = [], None  # [CHANGED] drawn inside the phone screen
            has_big = big and t >= big[0]
            if META[si][1] in ANIM and not (rs and rs.screen):   # [CHANGED] canlı sahne
                paste(cv, ANIM[META[si][1]].at(t), W / 2, 640, scale=sc * pop(t, s0, 0.3))
            elif pr is not None and not (rs and rs.screen):
                paste(cv, pr, W / 2, META[si][2].get("prop", {}).get("y", 700 if has_big or big else 660),  # [CHANGED] optional prop y
                      scale=sc * pop(t, s0, 0.35))
            elif not rs:
                actor.close(cv, t, "fact", 540, 560, 0.9)  # [CHANGED]
            if has_big:
                fit(cv, big[1], W / 2, 430, 120, YEL, pop(t, big[0]))
            dy = 110 if rs and rs.screen else 0  # [CHANGED] chips under a thermostat/bill insert
            for k_, (t0, img, y) in enumerate(items):
                if t >= t0:
                    yy = (y - 30 * k_ if dy else y) + dy  # tighter rows under an insert
                    paste(cv, img, W / 2, guard_y(yy, img, "etiket") if t - t0 < 0.04 else min(yy, SAFE_BOTTOM - img.height / 2),
                          scale=pop(t, t0))
            if st and t >= st[0]:
                stamp_in(cv, st[1], W / 2, 820, t, st[0], size=78)
                sh = shake_amt(t, st[0], 0.22, 12)
        elif kind == "rule" and si in CARD:  # [CHANGED] rules build up as a numbered list
            ck, cspec, t_in, cue = CARD[si]
            cv = CARDS.blur_bg(cv, (0.0 if SET.get(si) and SET[si].avel else CARDS.BLUR.get(ck, 1.0))  # [CHANGED] Avel acting → keep him sharp
                               * min(1.0, max(0.0, (t - t_in + 0.15) / 0.4)))
            CARDS.KINDS[ck](cv, cspec, t, t_in, cue)
        elif kind == "rule":
            for t0, img, y in rule_items:
                if t >= t0:
                    paste(cv, img, W / 2, y - (90 if rs else 0), scale=pop(t, t0))  # [CHANGED] above Avel's head in a set
            if not rs:
                actor.close(cv, t, "rule", 540, 1000, 0.6)  # [CHANGED]
        elif CINE:  # [CHANGED] final clip runs to the end (choice + countdown), no end card
            pass
        else:  # final
            if t < end_t and not rs:
                actor.full(cv, t, "final", cx=540, bottom=1430, h=780)  # [CHANGED]
            else:
                cv = end_card(cv, t, end_t, plan.get("end", ["BUNU YAPAN", "AVELLERE", "AT GİTSİN"]),  # [CHANGED] no series badge
                              avel=not FLOW, world=cv if (FLOW and rs) else None)
        return cv, sh

    # [CHANGED] cinecode cut grammar (only for videos that use the scene library): varied transitions, never the same
    # designed one twice in a row; designed sounds only on the cuts that carry meaning; beds per place; stop-down before "olum"
    cuts, beds = None, None
    if SET:
        order = plan.get("cuts") or (["cut"] * 40 if CINE else None) or ["smash", "ink", "whip", "crosszoom", "swipe", "iris", "cut", "ink"]  # [CHANGED] wider cut vocabulary
        cuts, wdir = {}, 1
        for i in range(1, len(SCN)):
            kind = order[i - 1] if i - 1 < len(order) else "cut"
            if META[i][0] == "olum" and not CINE:
                kind = "smash"
            opt = {}
            if kind in ("whip", "swipe"):
                opt["dir"] = wdir; wdir = -wdir
                events.append((SCN[i][0] - 0.35, "swell", .55))       # swell peaks on the cut
            elif kind == "crosszoom":  # [CHANGED]
                events.append((SCN[i][0] - 0.3, "swell", .6))
            elif kind in ("iris", "ink"):
                rs_ = SET.get(i)
                at = (W / 2, H / 2)
                if rs_ and not rs_.screen and rs_.spec.get("focus") in rs_.focus_pts:
                    fx_, fy_ = rs_.focus_pts[rs_.spec["focus"]]
                    at = ((fx_ - SL.WW / 2) + W / 2, (fy_ - SL.WH / 2) + H / 2)
                opt["at"] = (min(max(at[0], 200), W - 200), min(max(at[1], 400), H - 500))
                events.append((SCN[i][0] - 0.1, "bloom", .5))
            cuts[i] = (kind, opt)
        events += [(0.05, "pop", .6)] + ([] if CINE else [(end_t - 0.35, "swell", .4)])  # [CHANGED] cine: no swell
        # foley locked to what the picture does
        for si, rs_ in SET.items():
            s0_, s1_ = SCN[si][0], min(SCN[si][1], end_t)
            for tb, ch in rs_.beats:
                if "flame" in ch.get("fx", []) and "flame" not in rs_.spec.get("fx", []):
                    events.append((tb, "ignite", .7))
            fxs = set(rs_.spec.get("fx", [])) | {f for _, ch in rs_.beats for f in ch.get("fx", [])}
            if "flame" in rs_.spec.get("fx", []):
                events.append((s0_ + 0.1, "ignite", .6))
            if "flash" in fxs:  # [CHANGED] shutter click on every camera flash
                k = 0
                while s0_ + k * 2.0 < s1_:
                    tf = math.ceil((s0_ + k * 2.0) / 2.0) * 2.0
                    if s0_ <= tf < s1_:
                        events.append((tf, "tick", .8))
                    k += 1
            if "drops" in fxs:
                k = 0
                while s0_ + 0.6 + k * 0.9 < s1_:
                    events.append((s0_ + 0.6 + k * 0.9, "drip" if k % 2 else "drip2", .5)); k += 1
            if "breath" in fxs:
                tb0 = next((tb for tb, ch in rs_.beats if "breath" in ch.get("fx", [])), s0_)
                k = 0
                while tb0 + 0.2 + k * 1.25 < s1_:
                    events.append((tb0 + 0.2 + k * 1.25, "exhale", .7)); k += 1
            sc = rs_.screen or {}
            if sc.get("type") == "thermostat":
                events.append((s0_ + 0.35, "beep", .6))
                steps = int(abs(float(sc.get("to", 0)) - float(sc.get("from", 0))))
                for k in range(steps):
                    events.append((s0_ + 0.4 + 1.6 * (k + 1) / (steps + 1), "beep_lo", .5))
            elif sc.get("type") == "bill":
                for k in range(10):
                    events.append((s0_ + 0.3 + k * 0.15, "tick", .5))
            elif sc.get("type") == "phone" and sc.get("notif"):
                events.append((s0_ + 0.5, "ding", .45))
        segs = []
        for si in range(len(SCN)):
            rs_ = SET.get(si)
            place = (rs_.spec.get("loc", "bedroom") if rs_ and not rs_.screen else "screen")
            t0_, t1_ = SCN[si][0], min(SCN[si][1], dur)
            mood = rs_.spec.get("mood") if rs_ else None
            marks = [(tb, ch["mood"]) for tb, ch in (rs_.beats if rs_ else []) if "mood" in ch]
            for tb, m2 in marks:
                segs.append((t0_, tb, place, mood, si * 7 + len(segs))); t0_, mood = tb, m2
            segs.append((t0_, t1_, place, mood, si * 7 + len(segs)))
        stops = [(t_olum, 0.35)]
        beds = E.sfx.build_beds(segs, dur, stops)
    else:
        events = [(s[0], "woosh", .55) for s in SCN[1:]] + [(0.05, "pop", .6), (end_t, "woosh", .55)] + events
    import common as _C
    _C.MIS.update(on=bool(SET), kick=t_olum)  # [CHANGED] misregistration on big text, kicks on the "olum" hit
    actor.twos = bool(SET)                     # [CHANGED] Avel animates on twos
    _frame0 = make_frame(scene, SCN, (dur + 1) if CINE else end_t, cuts, texture=bool(SET) and not CINE)  # [CHANGED] cine: subs to the end, no grain

    def frame(t):
        _C.MIS["t"] = t
        return _frame0(t)

    if preview:
        for tt in preview:
            random.seed(int(tt * 100))
            frame(tt).save(os.path.join(work, f"prev_{tt:05.2f}.png"))
        return {"words": words, "dur": dur, "scenes": [(s[0], s[3]) for s in SCN], "end_t": end_t}

    log("Ses efektleri karıştırılıyor…")
    build_audio(work, voice, events, dur, beds)
    out = os.path.join(outdir, "video.mp4")
    n = int(dur * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", os.path.join(work, "mix.wav"), "-map", "0:v", "-map", "1:a",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
                          "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    thumbs = []
    for i in range(n):
        random.seed(i)
        im = frame(i / FPS)
        p.stdin.write(im.tobytes())
        if i % 3 == 0:  # [CHANGED] tiny grey thumbs for the QC report
            thumbs.append((i / FPS, im.resize((54, 96)).convert("L")))
        if i % 150 == 0:
            log(f"Video çiziliyor… %{int(100 * i / n)}")
    p.stdin.close(); p.wait()
    try:
        rep_ = qc_report(thumbs, os.path.join(work, "mix.wav"), dur)
        open(os.path.join(work, "qc.txt"), "w").write(rep_)
        log("Kalite kontrol: " + rep_.splitlines()[0])
    except Exception as ex:  # noqa: BLE001  # QC never blocks a render
        log(f"Kalite kontrol yapılamadı: {ex}")
    log("Kapak hazırlanıyor…")
    cover(plan, os.path.join(outdir, "kapak.png"))
    return {"video": out, "dur": dur}


def qc_report(thumbs, mix, dur):
    """[CHANGED] cinecode-style checks: hook motion (0–2 s), freezes, black frames, loudness, layout moves"""
    import numpy as np
    arr = [(t, np.asarray(im, dtype=np.float32)) for t, im in thumbs]
    diffs = [(arr[k][0], float(np.abs(arr[k][1] - arr[k - 1][1]).mean())) for k in range(1, len(arr))]
    hook = np.mean([d for t, d in diffs if t <= 2.0]) if diffs else 0
    issues = []
    if hook < 0.5:
        issues.append(f"Kanca hareketsiz: ilk 2 sn hareket {hook:.2f} (en az 0.5 olmalı)")
    run = 0.0
    for t, d in diffs:
        run = run + 0.1 if d < 0.05 else 0.0
        if run >= 1.5:
            issues.append(f"Donmuş görüntü ~{t - run:.1f}. sn"); run = -99
    blacks = [t for t, a in arr if a.mean() < 8]
    if blacks:
        issues.append(f"Siyah kare: {blacks[0]:.1f}. sn")
    loud = None
    try:
        r = subprocess.run(["ffmpeg", "-nostats", "-i", mix, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
        loud = float(m[-1]) if m else None
        if loud is not None and abs(loud + 14) > 1.5:
            issues.append(f"Ses seviyesi {loud:.1f} LUFS (hedef -14)")
    except Exception:  # noqa: BLE001
        pass
    issues += LAYOUT_WARN[:5]
    head = "sorun yok ✓" if not issues else f"{len(issues)} uyarı"
    lines = [head, f"kanca hareketi {hook:.2f} · ses {loud if loud is not None else '?'} LUFS · süre {dur:.1f} sn"] + issues
    return "\n".join(lines) + "\n"


def cover(plan, out):
    c = plan.get("cover", {})
    hl = plan.get("hook", ["", ""])
    if c.get("style") == "clip":  # [CHANGED] cover from a frame of a 3D clip
        from cover2 import make_cover_still
        from PIL import Image as _I
        d_, fs_ = SL._clip_frames(c["clip"])
        f_ = fs_[min(len(fs_) - 1, int(c.get("t", 1.0) * 30))]
        return make_cover_still(out, _I.open(os.path.join(d_, f_)), c.get("l1", hl[0]), c.get("l2", hl[1]), tag=c.get("tag"), top=c.get("top"), safe34=c.get("safe34", False))  # [CHANGED] safe34: text inside TikTok's 3:4 grid crop
    if c.get("style") == "cctv":  # [CHANGED] gündem cover: news CCTV still, no Avel
        from cover2 import make_cover_cctv
        return make_cover_cctv(out, c.get("l1", hl[0]), c.get("l2", hl[1]), tag=c.get("tag"), top=c.get("top", "SON DAKİKA"),
                               cam=c.get("cam", "KAMERA 3"))
    pr_spec = c.get("prop") or plan.get("hook_prop")
    pr = make_prop(pr_spec)
    if pr is not None and c.get("style", "focus") == "focus":  # [CHANGED] v3 cover: the mistake is the hero + hotspot ring
        from cover2 import make_cover_focus
        return make_cover_focus(out, c.get("theme", "red"), c.get("l1", hl[0]), c.get("l2", hl[1]), pr,
                                tuple(c.get("focus", (0.5, 0.45))), tag=c.get("tag"), face=c.get("face", "shock"), top=c.get("top"), marks=c.get("marks", True))
    sc = fitted(pr, 520, 520, c.get("scale", 1.0)) if pr is not None else 1.0
    make_cover(out, c.get("theme", "red"), c.get("l1", hl[0]), c.get("l2", hl[1]), c.get("face", "shock"), pr,
               tuple(c.get("xy", (770, 950))), sc, c.get("rot", 0), tag=c.get("tag"), badge=c.get("badge"),
               arrow_on=c.get("arrow", True))  # [CHANGED] arrow can be turned off when it would cover prop text


def post_txt(post, no=None, title=""):
    p = post or {}
    L = [f"AVEL #{no} · {title}".strip(), "", "=== INSTAGRAM ===", "Açıklama:", p.get("ig_desc", ""), "",
         "Hashtag:", p.get("ig_tags", ""), "", "=== YOUTUBE SHORTS ===", "Başlık:", p.get("yt_title", ""), "",
         "Açıklama:", p.get("yt_desc", ""), "", "Etiketler:", p.get("yt_tags", ""), "", "Hashtag:", p.get("yt_hashtags", "")]
    # [CHANGED] TikTok section: searchable first line + 3–5 topic hashtags (no #fyp spam)
    tt_desc = p.get("tt_desc") or (p.get("yt_title", "").replace(" #shorts", "").strip() + "\n\n" + (p.get("ig_desc", "").split("\n\n")[1] if p.get("ig_desc", "").count("\n\n") >= 1 else ""))
    tt_tags = p.get("tt_tags") or " ".join([h for h in p.get("ig_tags", "").split() if h not in ("#reels", "#keşfet", "#keşfetbeniöneçıkar", "#türkiye", "#komik", "#mizah")][:5])
    L += ["", "=== TIKTOK ===", "Açıklama:", tt_desc.strip(), "", "Hashtag:", tt_tags]
    # [CHANGED] best time from the channel's Instagram stats (followers most active 18–21 every day)
    L += ["", "=== PAYLAŞIM SAATİ ===", "Hafta içi 18:00–18:30 (takipçiler 18–21 arası en aktif) · Hafta sonu 12:00 civarı"]
    return "\n".join(L).strip() + "\n"
