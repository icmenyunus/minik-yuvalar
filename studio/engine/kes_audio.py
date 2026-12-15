"""Kes Usta — ses sentezi + paylaşım metni.
Kaydedici sayfa olay listesini (kesim anları, tur başları, küp dökülme yoğunluğu) yollar; burada numpy ile WAV üretilir,
ffmpeg ile sessiz videoya eklenir. Dışarıdan ses dosyası yok → lisans derdi yok.
"""
import json, os, subprocess, wave
import numpy as np

SR = 44100


def _rng(seed):
    return np.random.default_rng(seed)


def _burst(n, decay, rng, hp=True):
    x = rng.standard_normal(n)
    if hp:  # birinci dereceden yüksek geçiren: "şık" sesi
        x = np.diff(x, prepend=0.0)
    return x * np.exp(-np.arange(n) / (decay * SR))


def _tone(f, n, decay, amp=1.0):
    t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * f * t) * np.exp(-t / decay)


def _add(buf, sig, t):
    i = int(t * SR)
    if i >= len(buf) or i + len(sig) <= 0:
        return
    j = min(len(buf), i + len(sig))
    buf[max(i, 0):j] += sig[max(0, -i):j - i]


def synth(ev, seed=7):
    rng = _rng(seed)
    n = int((ev["dur"] + 0.5) * SR)
    out = np.zeros(n)

    # --- kesimler: ince "şık" + dikey kesimlerde tepsiye "tık" + bakır tepsiden hafif çınlama
    cuts = ev["cuts"]
    shk = [_burst(int(0.045 * SR), 0.012, rng) for _ in range(6)]
    for k, (t, horiz, rn) in enumerate(cuts):
        rate = rn / 4.0  # [CHANGED] kısa video: o turdaki yaklaşık kesim/sn
        a = min(1.0, (3.0 / max(rate, 0.5)) ** 0.7)
        _add(out, shk[k % 6] * 0.28 * a * (0.8 + 0.4 * rng.random()), t - 0.03)
        if not horiz:
            _add(out, _tone(150 + 30 * rng.random(), int(0.08 * SR), 0.018, 0.30 * a), t)
            if rate < 20:
                _add(out, _tone(2150, int(0.25 * SR), 0.07, 0.035 * a) + _tone(3420, int(0.25 * SR), 0.05, 0.02 * a), t)

    # --- dökülme: küp yere düşme tıkırtıları (tur ilerledikçe küp küçülür → ses incelir) + kum hışırtısı
    for ri, f in enumerate(ev["fall"]):
        vals = np.asarray(f["vals"], dtype=float)
        if not len(vals) or vals.sum() <= 0:
            continue
        land = 0.32  # düşme süresi kadar gecikme
        env = vals / vals.max()
        dens = np.clip(vals * min(f["n"], 4000), 0, 60)  # 10 ms başına tıkırtı sayısı
        lo, hi = [(500, 1400), (700, 1900), (900, 2600), (1200, 3400), (1600, 4200), (2000, 5200), (2400, 6000)][min(ri, 6)]
        for b, d in enumerate(dens):
            k = rng.poisson(d)
            for _ in range(k):
                t = f["t0"] + land + (b + rng.random()) * f["dt"]
                fr = lo + (hi - lo) * rng.random()
                ln = int(SR * (0.012 + 0.03 * rng.random()))
                _add(out, _tone(fr, ln, 0.006 + 0.006 * rng.random(), 0.05 + 0.05 * rng.random()), t)
        # hışırtı: zarf yumuşatılmış gürültü
        e = np.repeat(env, int(f["dt"] * SR))
        e = np.convolve(e, np.ones(2205) / 2205, mode="same")
        noise = np.diff(rng.standard_normal(len(e)), prepend=0.0)
        _add(out, noise * e * (0.05 + 0.012 * ri), f["t0"] + land)

    # --- tur başı: yumuşak "pop"; kapanış: iki notalı çan
    for t in ev["rounds"]:
        ln = int(0.09 * SR); tt = np.arange(ln) / SR
        _add(out, 0.18 * np.sin(2 * np.pi * (380 * tt + 2600 * tt * tt)) * np.exp(-tt / 0.03), t + 0.05)
    for i, f0 in enumerate((1318.5, 1975.5)):
        _add(out, _tone(f0, int(1.2 * SR), 0.35, 0.16) + _tone(f0 * 2, int(1.2 * SR), 0.2, 0.04), ev["end"] + 0.15 + i * 0.16)

    out = np.tanh(out * 1.6) / np.tanh(1.6)
    out *= 0.89 / max(1e-6, np.abs(out).max())
    return out


def write_wav(x, path):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    st = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())


def mux(silent_mp4, events_json, out_mp4, work):
    with open(events_json, encoding="utf-8") as f:
        ev = json.load(f)
    wav = os.path.join(work, "ses.wav")
    write_wav(synth(ev), wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent_mp4, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4], check=True)


def post_txt(title):  # [CHANGED] Instagram'da en fazla 5 hashtag (Aralık 2025 kuralı): marka + obje + 3 geniş format etiketi
    t = title.strip()
    tag = "".join(t.lower().replace("i̇", "i").replace("I", "ı").split())   # "Diyarbakır Karpuzu" -> diyarbakırkarpuzu
    return f"""INSTAGRAM / TIKTOK AÇIKLAMA
{t} kaç kesime dayanır? 🔪
10 kesimden 1000 kesime kadar tatmin edici kesme videosu. Sence en tatmin edici tur hangisiydi? Sıradaki ne kesilsin, yorumlara yaz 👇

#kesusta #{tag} #oddlysatisfying #satisfying #asmr

YOUTUBE SHORTS
Başlık: {t} kaç kesime dayanır? 🔪 #shorts
Açıklama: 10 kesimden 1000 kesime kadar tatmin edici kesme videosu. Sence en tatmin edici tur hangisiydi? Sıradaki ne kesilsin, yorumlara yaz.
Etiketler: kes usta, {t.lower()}, 1000 kesim, tatmin edici, oddly satisfying, satisfying video, asmr, kesme videosu
"""
