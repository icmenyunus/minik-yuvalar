import numpy as np, soundfile as sf, subprocess
from scipy.signal import butter, sosfilt
import timeline as T
SR = 48000
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'src.mp3', '-af', f'atempo={T.SPEED}', '-ar', str(SR), '-ac', '1', 'sped.wav'], check=True)
v, _ = sf.read('sped.wav', dtype='float32')
mix = np.zeros(int((T.TOTAL + 0.5) * SR), 'float32')
rng = np.random.default_rng(3)
def put(x, t, g=1.0):
    k = int(max(0, t) * SR); x = x[:len(mix) - k]; mix[k:k + len(x)] += x * g
def env(n, a, r): tt = np.arange(n) / SR; return np.minimum(1, tt / a) * np.exp(-tt / r)
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def tone(f, d, a=0.002, r=0.05):
    n = int(d * SR); tt = np.arange(n) / SR; ff = f(tt) if callable(f) else np.full(n, f)
    return (np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, a, r)).astype('float32')
pop = lambda: tone(lambda t: 380 + 900 * np.minimum(1, t / 0.06), 0.16, r=0.045)
tick = lambda: tone(2400, 0.04, 0.001, 0.01) * 0.5
def whoosh(d):
    n = int(d * SR); return (band(rng.standard_normal(n), 300, 3000) * np.sin(np.pi * np.arange(n) / n) ** 2 * 0.5).astype('float32')
def cheep(loud=1.0):
    return tone(lambda t: 3200 + 1400 * np.sin(np.minimum(1, t / 0.09) * np.pi), 0.09, 0.004, 0.035) * 0.45 * loud
def pour(d):
    n = int(d * SR); tt = np.arange(n) / SR
    return (band(rng.standard_normal(n), 1500, 6000) * (0.5 + 0.5 * np.abs(np.sin(tt * 37))) * np.minimum(1, np.minimum(tt / 0.1, (d - tt) / 0.3)) * 0.25).astype('float32')
def splashs():
    n = int(0.5 * SR); return (band(rng.standard_normal(n), 600, 5000) * env(n, 0.005, 0.12) * 0.7).astype('float32')
thump = lambda: tone(lambda t: 110 * np.exp(-t * 12) + 55, 0.14, r=0.04) * 0.9
def rewind(d):
    n = int(d * SR); tt = np.arange(n) / SR; f = 900 - 500 * tt / d + 120 * np.sin(2 * np.pi * 14 * tt)
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + whoosh(d) * 0.8) * np.minimum(1, np.minimum(tt / 0.05, (d - tt) / 0.15))).astype('float32')
def glitch():
    n = int(0.3 * SR); x = band(rng.standard_normal(n), 800, 4000) * (np.sin(np.arange(n) / SR * 2 * np.pi * 30) > 0) * 0.35
    return (x * env(n, 0.002, 0.15)).astype('float32')
def chime():
    n = int(1.2 * SR); tt = np.arange(n) / SR; x = 0
    for k, fr in enumerate((1046.5, 1318.5, 1568.0)): x = x + np.sin(2 * np.pi * fr * tt) * np.exp(-(tt - k * 0.09).clip(0) * 3) * (tt >= k * 0.09)
    return (x * 0.25).astype('float32')
def bad():
    return (tone(220, 0.25, 0.005, 0.12) + tone(233, 0.25, 0.005, 0.12)) * 0.4

G = 0.32
put(v, 0)
for k in range(1, T.NS):
    if T.is_cut(k): put(whoosh(0.35), T.START[k] - 0.12, G * 0.25)   # [FIX] whoosh only on a real camera change
C = T.C
for key in ('bowl', 'lamp', 'waterer', 'bread', 'feeder', 'lid', 'perch'): put(pop(), C[key], G)
put(tick() * 2, C['lamp_on'], G); put(pour(2.0), C['shav'], G)
for j in range(9): put(tick(), C['stones'] + j * 0.06, G * 0.6)
for j in range(4): put(thump() * 0.3, C['chicks_in'] + j * 0.12 + 0.3, G)
# typed name tags
for k in range(T.NS):
    fx = T.SHOTS[k]['fx']
    if 'tag' in fx:
        t0 = T.W(k, 'bu') + 0.1; n = len(fx['tag'][0])
        for j in range(n): put(tick(), t0 + j * 0.045, G * 0.7)
    if 'label' in fx: put(pop(), fx['label'][2], G * 0.8)
    if 'bubble' in fx: put(pop() * 0.6, T.START[k] + 0.15, G)
    if 'timelabel' in fx or k == 36: put(glitch(), T.START[k], G)
# ticks for 'everything'
for j in range(4): put(pop(), T.W(30, 'tamam') + j * 0.12, G * 0.7)
for w in ('Lamba', 'talaş', 'suluk', 'yem'): put(tick() * 2, T.W(31, w), G)
put(splashs(), T.SHOTS[20]['fx']['splash'], G)
put(thump(), T.SHOTS[36]['fx']['shake'], G * 1.2)
put(bad(), T.START[38] + 1.1, G)
put(rewind(T.END[39] - T.START[39]), T.START[39], G)
put(tick() * 2, T.START[43] + 0.6, G)
put(whoosh(0.8), C['end_puff'] - 0.3, G * 0.9); put(chime(), C['end_puff'] + 0.1, G * 0.6)
# cheeps: loud in the huddle, soft elsewhere while chicks are awake
for k in range(T.NS):
    if k in (36, 37, 39, 40, 41, 42, 43, 44, 45, 46): continue
    a, b = T.START[k], T.END[k]; dens = 7 if k == 2 or k == 3 else 1.6; loud = 1.0 if k in (2, 3) else 0.35
    t = a + rng.uniform(0, 0.3)
    while t < b:
        put(cheep(loud), t, G); t += rng.exponential(1 / dens) + 0.08
mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
sf.write('mix.wav', mix, SR)
print('ok', len(mix) / SR)
