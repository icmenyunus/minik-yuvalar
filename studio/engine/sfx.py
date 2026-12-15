"""Synthesized SFX (royalty-free by construction). All mono float32 @ 48 kHz."""
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(SR * d)) / SR


def _lp(x, a):  # one-pole lowpass, a in (0,1): higher = brighter
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc); y[i] = acc
    return y


def _bandsweep(n, f0, f1):
    """noise through a sweeping 2-pole resonator"""
    x = rng.standard_normal(n)
    y = np.zeros(n); y1 = y2 = 0.0
    fs = np.geomspace(f0, f1, n)
    r = 0.97
    for i in range(n):
        w = 2 * np.pi * fs[i] / SR
        b1, b2 = 2 * r * np.cos(w), -r * r
        yi = x[i] * (1 - r) + b1 * y1 + b2 * y2
        y[i] = yi; y2, y1 = y1, yi
    return y


def woosh(d=0.42):
    n = int(SR * d)
    up = _bandsweep(n // 2, 400, 3500)
    dn = _bandsweep(n - n // 2, 3500, 600)
    y = np.concatenate([up, dn])
    env = np.sin(np.linspace(0, np.pi, n)) ** 1.6
    y = y * env
    return (y / np.abs(y).max() * 0.55).astype(np.float32)


def pop(f0=950, f1=260, d=0.09):
    t = _t(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t * 38)
    y[:60] += rng.standard_normal(60) * np.linspace(0.6, 0, 60)
    return (y * 0.7).astype(np.float32)


def impact(d=0.55):
    t = _t(d)
    f = 95 * (40 / 95) ** (t / d)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    noise = _lp(rng.standard_normal(len(t)), 0.25) * np.exp(-t * 28) * 1.6
    y = np.tanh((body + noise) * 2.2)
    return (y / np.abs(y).max() * 0.85).astype(np.float32)


def crack():
    """knuckle crack: 3 sharp filtered clicks"""
    y = np.zeros(int(SR * 0.16))
    for k, (off, g) in enumerate(((0.0, 1.0), (0.028, 0.7), (0.061, 0.85))):
        n = int(SR * 0.006)
        c = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 4))
        c = np.diff(np.concatenate([[0], c]))  # brighten
        s = int(off * SR)
        y[s:s + n] += c * g
    return (y / np.abs(y).max() * 0.9).astype(np.float32)


def can_open():
    t = _t(0.35)
    click = np.zeros_like(t); click[:200] = rng.standard_normal(200) * np.linspace(1, 0, 200)
    hiss = rng.standard_normal(len(t))
    hiss = hiss - _lp(hiss, 0.3)  # highpass
    hiss *= np.exp(-t * 9) * (t > 0.01)
    y = click * 0.8 + hiss * 0.5
    return (y / np.abs(y).max() * 0.6).astype(np.float32)


def tick():
    t = _t(0.03)
    y = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 220)
    return (y * 0.35).astype(np.float32)


def ding():
    t = _t(0.9)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, a, dcy in
            ((1320, 1, 4), (2640, .4, 6), (3960, .2, 9)))
    return (y / np.abs(y).max() * 0.5).astype(np.float32)


BANK = {"woosh": woosh(), "pop": pop(), "impact": impact(), "crack": crack(), "can": can_open(),
        "tick": tick(), "ding": ding()}


def build_track(events, dur):
    out = np.zeros(int(SR * dur) + SR, dtype=np.float32)
    for t, kind, gain in events:
        s = BANK[kind] * gain
        i = int(t * SR)
        out[i:i + len(s)] += s[:max(0, len(out) - i)]
    return out[:int(SR * dur)]


# ----------------------------------------------------------------------------- [CHANGED] cinecode-style sound design
# Every place gets its own bed, every on-screen event its own sound; designed whooshes only on the cuts that matter.
def _band(n, lo, hi, seed, color="pink"):
    """seeded noise band-limited in the frequency domain (fast for long beds)"""
    r = np.random.default_rng(seed)
    x = r.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = ((f >= lo) & (f <= hi)).astype(float)
    if color == "pink":
        g = g / np.sqrt(np.maximum(f, 20) / 100)
    elif color == "brown":
        g = g / (np.maximum(f, 20) / 100)
    y = np.fft.irfft(X * g, n)
    return y / (np.abs(y).max() + 1e-9)


def swell(d=0.7):
    """a whoosh into a cut is a low swell, not air: body < 150 Hz + 150-300 Hz harmonics, air 26 dB down;
    peaks at d/2 (put that on the cut) and is gone 0.25 s after"""
    n = int(SR * d)
    t = np.arange(n) / SR
    pk = d / 2
    env = np.where(t < pk, (t / pk) ** 2.2, np.exp(-(t - pk) * 14))
    y = _band(n, 30, 150, 3, "brown") * 1.0 + _band(n, 150, 300, 4) * 0.45 + _band(n, 2000, 4000, 5) * 0.05
    y = np.tanh(y * env * 2.0)
    return (y / np.abs(y).max() * 0.8).astype(np.float32)


def bloom():
    """soft bell bloom for an iris (the next shot growing out of a point)"""
    t = _t(1.2)
    y = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((660, 1), (990, .5), (1320, .25)))
    y *= (1 - np.exp(-t * 30)) * np.exp(-t * 3.2)
    return (y / np.abs(y).max() * 0.35).astype(np.float32)


def ignite():
    """gas boiler lighting: soft 'fwump' (low burst) + rising roar"""
    t = _t(0.9)
    y = _band(len(t), 40, 400, 11, "brown") * np.exp(-t * 6) * (1 - np.exp(-t * 80))
    return (y / np.abs(y).max() * 0.7).astype(np.float32)


def drip(seed=0):
    t = _t(0.12)
    f = 1400 + 500 * np.random.default_rng(seed).random()
    y = np.sin(2 * np.pi * (f + 900 * t / 0.12) * t) * np.exp(-t * 60)
    return (y * 0.35).astype(np.float32)


def beep(f=2000, d=0.07):
    t = _t(d)
    y = np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t) * 0.7
    y *= np.minimum(1, np.minimum(t, d - t) / 0.004)
    return (y * 0.22).astype(np.float32)


def exhale():
    t = _t(0.6)
    y = _band(len(t), 500, 3000, 21) * np.sin(np.pi * t / 0.6) ** 2
    return (y * 0.18).astype(np.float32)


BANK.update({"swell": swell(), "bloom": bloom(), "ignite": ignite(), "drip": drip(), "drip2": drip(3),
             "beep": beep(), "beep_lo": beep(1500, 0.05), "exhale": exhale()})

# place → (layers [(lo, hi, color, level)], texture events per second, texture sound)
BEDS = {
    "bedroom": ([(60, 450, "pink", .05), (2000, 6000, "white", .004)], 1.0, "tick"),     # quiet room + the alarm clock
    "living": ([(60, 450, "pink", .055)], 0, None),
    "kitchen": ([(60, 450, "pink", .05), (95, 105, "white", .05), (195, 205, "white", .02)], 0.25, "drip"),  # boiler hum
    "bathroom": ([(150, 1800, "pink", .04)], 0.6, "drip"),
    "parking": ([(150, 1100, "pink", .09), (40, 120, "brown", .06)], 0, None),           # wind + distant traffic
    "street": ([(80, 1300, "pink", .09), (300, 1500, "pink", .03)], 0, None),
    "gym": ([(60, 450, "pink", .05), (200, 900, "pink", .03)], 0.3, "tick"),
    "bank": ([(300, 1500, "pink", .06), (60, 300, "pink", .03)], 0.15, "beep_lo"),      # murmur + an ATM now and then
    "market": ([(300, 1500, "pink", .065), (60, 300, "pink", .03)], 0.2, "beep_lo"),    # murmur + till scanner
    "screen": ([(60, 450, "pink", .035)], 0, None),
}
MOOD_LAYER = {"cold": [(150, 900, "pink", .05)],            # wind against the window
              "alarm": [(100, 120, "white", .06)],            # low alarm drone (pulsed below)
              "night": [], "warm": [], "day": [], "dark": []}


def build_beds(segments, dur, stops=()):
    """segments: [(t0, t1, place, mood, seed)] → mono bed track. Beds cross cuts (0.8 s), start 0.4 s early (J-cut);
    stops: [(t, len)] stop-downs where every bed drops out before a hit"""
    n = int(SR * dur)
    out = np.zeros(n, dtype=np.float32)
    for i, (t0, t1, place, mood, seed) in enumerate(segments):
        a, b = max(0.0, t0 - 0.4), min(dur, t1 + 0.4)
        ia, ib = int(a * SR), int(b * SR)
        m = ib - ia
        if m <= 0:
            continue
        layers, rate, tex = BEDS.get(place, BEDS["screen"])
        y = np.zeros(m)
        for k, (lo, hi, col, lev) in enumerate(list(layers) + MOOD_LAYER.get(mood or "", [])):
            y += _band(m, lo, hi, seed * 31 + k, col) * lev
        if mood == "alarm":
            tt = np.arange(m) / SR + a
            y *= 0.55 + 0.45 * np.sin(2 * np.pi * 2.2 * tt) ** 2      # pulses with the red light
        drift = 1 + 0.15 * np.sin(2 * np.pi * np.arange(m) / SR / 5.3 + seed)
        y *= drift
        if tex and rate:
            r = np.random.default_rng(seed + 99)
            tt = r.uniform(0, m / SR, int(rate * m / SR))
            for x in tt:
                s = BANK[tex] * 0.25
                j = int(x * SR)
                y[j:j + len(s)] += s[:max(0, m - j)]
        f = np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (0.4 * SR))  # 0.4 s fades → 0.8 s crossfade
        out[ia:ib] += (y * f).astype(np.float32)
    for t, ln in stops:  # stop-down: silence the room before the big hit, then let it back in
        i0, i1 = int((t - ln) * SR), int(t * SR)
        g = np.ones(n, dtype=np.float32)
        g[max(0, i0 - 2400):max(0, i0)] = np.linspace(1, 0, max(0, i0) - max(0, i0 - 2400))
        g[max(0, i0):i1] = 0
        g[i1:i1 + int(0.6 * SR)] = np.linspace(0, 1, len(g[i1:i1 + int(0.6 * SR)]))
        out *= g
    return out
