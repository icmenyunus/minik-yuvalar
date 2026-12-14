"""Civciv: every moment tied to a spoken word. Produces per-frame 3D states (states.json) + overlay specs (overlays.json)."""
import json, math

FPS, SPEED = 30, 1.05
raw = json.load(open('words.json'))
WORDS = [(s / SPEED, e / SPEED, w) for s, e, w in raw]
TXT = [w for _, _, w in WORDS]
def norm(w): return w.lower().strip('.,!?"\':;').replace('İ', 'i').replace('I', 'ı')

# ---- sentence / shot boundaries (sequential search) ----
SHOT_WORDS = ['Civcivleri', 'Her', 'Ama', 'Çünkü', 'Yumurtadan', 'O', 'Lambanın', 'Sonra', 'İşte', 'Ertesi', 'Bu', 'O', 'Böylece', 'Civciv',
              'İşte', 'Sonra', 'Çünkü', 'O', 'Talaş', 'İşte', 'Bir', 'Civcivler', 'O', 'İçine', 'İşte', 'Biri', 'Ekmek', 'O', 'Taneleri', 'İşte',
              'Artık', 'Lamba', 'Ama', 'O', 'Civcivler', 'İşte', 'Bir', 'Kanatları', 'İlk', 'Dur', 'Civcivler', 'Bazen', 'Önce', 'İnip', 'Kural',
              'Civcivin', 'Uyuyorsa', 'Sıradaki']
SI = []; k = 0
for sw in SHOT_WORDS:
    while TXT[k].strip('.,!?"\':;') != sw: k += 1   # [FIX] case-sensitive: sentence starts are capitalised
    SI.append(k); k += 1
START = [WORDS[i][0] - 0.08 for i in SI]; START[0] = 0.0
TOTAL = WORDS[-1][1] + 1.2
END = START[1:] + [TOTAL]
NS = len(SI)

def W(shot, word, nth=0):
    """time of a word inside a shot (search from the shot's first word)"""
    j = SI[shot]; last = SI[shot + 1] if shot + 1 < NS else len(WORDS)
    c = 0
    for i in range(j, last):
        if norm(TXT[i]).startswith(norm(word)):
            if c == nth: return WORDS[i][0]
            c += 1
    raise KeyError((shot, word))

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def lerp3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
def pop(t, t0, d=0.35):        # scale with overshoot
    u = clamp((t - t0) / d)
    if u <= 0: return 0.0
    return 1 + 0.18 * math.sin(u * math.pi) * (1 - u) * 2 if u >= 1 else ease(u) * (1 + 0.25 * math.sin(u * math.pi))

# ---- named cues ----
C = dict(
    chicks_in=W(0, 'koydun'), bowl=W(0, 'kap'),
    lamp=W(5, 'lambası'), lamp_on=W(5, 'asarsın'),
    lamp_move=W(11, 'köşesine'),
    shav=W(17, 'talaş'),
    waterer=W(22, 'suluğu'), stones=W(23, 'taş'),
    bread=W(25, 'ekmek'), feeder=W(27, 'yemi'),
    grow=W(32, 'büyüyor'), lid=W(33, 'kapak'), perch=W(33, 'tünek'),
    end_puff=W(47, 'Sıradaki') + 1.4,
)

# ---- persistent props as a function of absolute time ----
def props(t):
    P = dict(news=1, shav=0, bag=0, pour=0, lamp=0, lampOn=0, lampX=0.0, lampZ=0.0, bowl=0, waterer=0, stones=0, bread=0, feeder=0, lid=0, perch=0)
    P['bowl'] = pop(t, C['bowl']) * (1 - clamp((t - C['waterer'] + 0.1) / 0.2))
    P['lamp'] = pop(t, C['lamp']); P['lampOn'] = clamp((t - C['lamp_on']) / 0.3)
    m = ease((t - C['lamp_move']) / 0.8); P['lampX'] = lerp(0.0, -0.3, m); P['lampZ'] = lerp(0.0, -0.08, m)
    ts = C['shav']; P['bag'] = clamp((t - ts + 0.4) / 0.4) * (1 - clamp((t - ts - 2.2) / 0.4)); P['pour'] = clamp((t - ts) / 2.0); P['shav'] = clamp((t - ts) / 2.0)
    P['waterer'] = pop(t, C['waterer']); P['stones'] = clamp((t - C['stones']) / 0.6)
    P['bread'] = pop(t, C['bread']) * (1 - clamp((t - C['feeder'] + 0.1) / 0.25))
    P['feeder'] = pop(t, C['feeder']); P['lid'] = pop(t, C['lid']); P['perch'] = pop(t, C['perch'])
    if t > C['end_puff']:      # back to the empty box so the Short loops
        P = dict(news=1, shav=0, bag=0, pour=0, lamp=0, lampOn=0, lampX=0.0, lampZ=0.0, bowl=0, waterer=0, stones=0, bread=0, feeder=0, lid=0, perch=0)
    return P

# ---- chick helpers ----
HOME = [(-0.16, 0.06, 0.3), (0.04, -0.08, -0.4), (0.14, 0.12, 2.6), (-0.3, 0.16, 0.9)]
def ch(x, z, ry, t, **kw):
    d = dict(x=x, z=z, ry=ry, t=t); d.update(kw); return d
def idle(i, t, x=None, z=None, ry=None, peck=True):
    hx, hz, hry = HOME[i]
    x = hx if x is None else x; z = hz if z is None else z; ry = hry if ry is None else ry
    ph = t * 1.7 + i * 1.3
    pk = max(0.0, math.sin(ph * 2.3)) ** 6 if peck else 0.0
    return ch(x, z, ry + 0.25 * math.sin(ph * 0.6), t, peck=pk, look=0.1 * math.sin(ph * 1.1))
def walk(i, t, a, b, t0, t1):
    u = ease((t - t0) / (t1 - t0)); x, z = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
    ry = math.atan2(-(b[1] - a[1]), b[0] - a[0]); moving = 0 < (t - t0) < (t1 - t0)
    return ch(x, z, ry, t, walk=(t * 14 if moving else 0))
def drop_in(c, t, t0):         # chick placed into the box from above
    u = clamp((t - t0) / 0.35)
    c['y'] = (1 - u) ** 2 * 0.35; return c
def scale_all(lst, s):
    for c in lst: c['s'] = c.get('s', 1) * s
    return lst

# ---- shots: one per sentence. cam = (pos0, tgt0, pos1, tgt1, fov) ----
WIDE = ([0.55, 1.05, 2.55], [0.0, 0.12, 0.0])
def cam(p0, t0, p1, t1, fov=36): return (p0, t0, p1, t1, fov)

SHOTS = [None] * NS
def shot(i, camspec, fn, grade=None, **fx): SHOTS[i] = dict(cam=camspec, fn=fn, grade=grade, fx=fx)

# 0 hook: box, bowl, chicks in
shot(0, cam([0.6, 1.45, 3.7], [0.0, 0.32, -0.1], [0.5, 1.1, 3.0], [0.0, 0.1, 0.0]),
     lambda t, lt: [drop_in(idle(i, t), t, C['chicks_in'] + i * 0.12) if t >= C['chicks_in'] + i * 0.12 - 0.35 else dict(vis=0) for i in range(4)])
shot(1, cam([0.5, 1.1, 3.0], [0, 0.1, 0], [0.2, 0.6, 1.6], [-0.05, 0.08, 0]), lambda t, lt: [idle(i, t) for i in range(4)])
HUD = [(-0.4, -0.2), (-0.34, -0.22), (-0.38, -0.15), (-0.36, -0.19)]
def huddle(t, lt, pile=True):
    out = []
    for i, (x, z) in enumerate(HUD):
        c = ch(x + 0.025 * (i % 2), z + 0.02 * (i // 2), 0.6 + i * 1.4, t, jit=1, open=0.5 * (math.sin(t * 9 + i) > 0.3), tuck=1)
        if pile and i == 3: c['y'] = 0.06; c['x'] = -0.37; c['z'] = -0.19
        out.append(c)
    return out
shot(2, cam([-0.05, 0.55, 0.9], [-0.37, 0.07, -0.19], [-0.15, 0.42, 0.7], [-0.37, 0.07, -0.19]), huddle, grade=[0.88, 0.94, 1.08], marks='alarm')
shot(3, cam([-0.2, 0.3, 0.45], [-0.37, 0.08, -0.19], [-0.24, 0.26, 0.38], [-0.37, 0.08, -0.19]), huddle, grade=[0.84, 0.92, 1.12], bubble=('cold', 1))
shot(4, cam([-0.08, 0.22, 0.18], [-0.37, 0.08, -0.19], [-0.12, 0.2, 0.14], [-0.37, 0.08, -0.19]), huddle, grade=[0.86, 0.93, 1.1], bubble=('egg', 2))
def under_lamp(t, lt, x0=0.0, z0=0.0):
    out = []
    for i in range(4):
        a = i / 4 * math.tau + 0.4; tx, tz = x0 + 0.11 * math.cos(a), z0 + 0.09 * math.sin(a)
        c = walk(i, t, HUD[i], (tx, tz), C['lamp_on'] + 0.3 + i * 0.1, C['lamp_on'] + 1.3 + i * 0.1)
        if t > C['lamp_on'] + 1.4 + i * 0.1: c = idle(i, t, tx, tz, a + math.pi)
        out.append(c)
    return out
shot(5, cam([0.4, 1.0, 1.7], [0.0, 0.4, 0.0], [0.25, 0.85, 1.5], [0.0, 0.3, 0.0]), lambda t, lt: huddle(t, lt) if t < C['lamp_on'] + 0.3 else under_lamp(t, lt), puff=('lamp', C['lamp']))
shot(6, cam([0.3, 0.35, 0.75], [0.0, 0.2, 0.0], [0.2, 0.45, 0.8], [0.0, 0.25, 0.0]), under_lamp, label=('35°C', 'spot', W(6, '35'), '#E8502E'))
shot(7, cam([0.2, 0.45, 0.8], [0.0, 0.25, 0.0], [0.1, 0.5, 0.85], [0.0, 0.3, 0.0]), under_lamp, label=('−3°C / hafta', 'spot', W(7, '3'), '#2F7FD0'))
shot(8, cam([0.6, 0.9, 1.6], [0.0, 0.35, 0.0], [0.45, 0.8, 1.45], [0.0, 0.35, 0.0]), under_lamp, tag=('ısı lambası', 'lamp', '#FF7A1A'))
FAR = [(0.38, -0.2), (0.43, -0.1), (0.3, -0.23), (0.43, -0.23)]
def hot(t, lt):
    return [ch(x, z, math.pi + 0.3 * i, t, open=0.9 if math.sin(t * 14 + i) > -0.2 else 0.3, wingOut=0.45, lean=-0.1) for i, (x, z) in enumerate(FAR)]
shot(9, cam([0.6, 0.75, 1.3], [0.3, 0.08, -0.12], [0.55, 0.65, 1.15], [0.33, 0.08, -0.15]), hot, grade=[1.08, 0.98, 0.86], timelabel='ertesi gün', marks='sweat')
shot(10, cam([0.02, 0.3, 0.16], [0.38, 0.07, -0.18], [0.06, 0.28, 0.13], [0.38, 0.07, -0.18]), hot, grade=[1.1, 0.96, 0.84], bubble=('hot', 0), heat=1)
SPREAD = [(-0.25, 0.0), (0.05, -0.12), (0.3, 0.1), (0.2, -0.05)]
def spread(t, lt):
    out = []
    for i in range(4):
        c = walk(i, t, FAR[i], SPREAD[i], C['lamp_move'] + 0.4 + i * 0.15, C['lamp_move'] + 1.5 + i * 0.15)
        if t > C['lamp_move'] + 1.6 + i * 0.15: c = idle(i, t, *SPREAD[i])
        out.append(c)
    return out
shot(11, cam([0.3, 1.0, 1.6], [-0.05, 0.35, 0.0], [0.15, 0.95, 1.5], [-0.1, 0.3, 0.0]), lambda t, lt: hot(t, lt) if t < C['lamp_move'] + 0.4 else spread(t, lt))
shot(12, cam([0.1, 1.2, 1.25], [0.0, 0.05, 0.0], [0.0, 1.25, 1.1], [0.0, 0.05, -0.02]), spread, labels2=True)
shot(13, cam([-0.1, 0.5, 1.05], [0.0, 0.08, 0.0], [0.05, 0.45, 1.0], [0.0, 0.08, 0.0]), spread)
shot(14, cam([0.55, 0.75, 1.3], [-0.15, 0.2, 0.0], [0.4, 0.7, 1.2], [-0.2, 0.2, 0.0]), spread, tag=('sıcak köşe', 'spot', '#E8502E'))
def splay_scene(t, lt, fixed=False):
    out = [idle(i, t, *SPREAD[i]) for i in range(4)]
    s = 0.0 if fixed else ease(lt / 0.6)
    c = ch(0.06, 0.12, 0.4, t, splay=s, open=0.4 if s > 0.5 and math.sin(t * 8) > 0 else 0)
    if fixed: c['splay'] = max(0.0, 1 - ease((t - C['shav'] - 1.6) / 0.5))
    out[2] = c; return out
shot(15, cam([0.45, 0.27, 0.55], [0.06, 0.06, 0.12], [0.4, 0.25, 0.5], [0.06, 0.05, 0.12]), splay_scene, marks='question2')
shot(16, cam([-0.05, 0.27, 0.55], [0.06, 0.05, 0.12], [0.0, 0.26, 0.52], [0.06, 0.04, 0.12]), splay_scene, bubble=('slip', 2))
shot(17, cam([0.55, 0.95, 1.45], [0.0, 0.15, 0.0], [0.45, 0.85, 1.3], [0.0, 0.12, 0.0]), lambda t, lt: splay_scene(t, lt, True))
shot(18, cam([0.05, 0.15, 0.26], [-0.25, 0.05, 0.0], [0.02, 0.14, 0.25], [-0.25, 0.05, 0.0]), lambda t, lt: [idle(i, t, *SPREAD[i]) for i in range(4)])
shot(19, cam([-0.4, 0.6, 1.2], [0.0, 0.05, 0.0], [-0.3, 0.55, 1.1], [0.0, 0.05, 0.0]), lambda t, lt: [idle(i, t, *SPREAD[i]) for i in range(4)], tag=('talaş yatak', 'floor', '#D9A520'))
BOWLP = (0.28, 0.08)
def fall_in(t, lt):
    out = [idle(i, t, *SPREAD[i]) for i in range(4)]
    u = clamp((lt - 0.5) / 0.5)
    c = ch(lerp(0.17, 0.27, ease(u)), lerp(0.08, 0.08, u), 0.0, t, y=lerp(0.0, 0.04, ease(u)) if u < 0.6 else 0.03, wet=clamp((lt - 0.9) / 0.4), flap=1 if 0.3 < u < 1 else 0, open=0.6)
    if lt < 0.5: c = walk(2, t, (0.1, 0.1), (0.17, 0.08), 0.0, 0.5); c['t'] = t
    out[2] = c; return out
shot(20, cam([0.65, 0.32, 0.62], [0.27, 0.06, 0.08], [0.58, 0.28, 0.56], [0.27, 0.06, 0.08]), fall_in, splash=W(20, 'düşüp'))
def wet_sit(t, lt):
    out = [idle(i, t, *SPREAD[i]) for i in range(4)]; out[2] = ch(0.17, 0.14, 0.3, t, wet=1, tuck=1, jit=1); return out
def doze(t, lt):
    out = wet_sit(t, lt); nod = max(0.0, math.sin(lt * 2.2)); out[1] = ch(0.2, -0.04, 0.2, t, peck=0.6 * nod, sleep=1 if nod > 0.5 else 0); return out
shot(21, cam([-0.1, 0.25, 0.27], [0.2, 0.07, -0.03], [-0.07, 0.24, 0.25], [0.2, 0.07, -0.03]), doze, bubble=('sleepdrop', 1))
shot(22, cam([0.7, 0.45, 0.8], [0.3, 0.08, 0.06], [0.6, 0.4, 0.72], [0.3, 0.08, 0.06]), wet_sit, puff=('waterer', C['waterer']))
shot(23, cam([0.25, 0.42, 0.5], [0.32, 0.05, 0.06], [0.24, 0.4, 0.47], [0.32, 0.03, 0.06]), wet_sit)
shot(24, cam([0.75, 0.55, 0.9], [0.3, 0.1, 0.06], [0.65, 0.5, 0.8], [0.3, 0.1, 0.06]), lambda t, lt: [idle(i, t, *SPREAD[i]) if i != 2 else idle(2, t, 0.2, 0.08, 0.0) for i in range(4)], tag=('civciv suluğu', 'waterer', '#2F9BE8'))
BREADP = (-0.12, 0.12)
def bread_peck(t, lt):
    out = [idle(i, t, *SPREAD[i]) for i in range(4)]
    out[0] = ch(-0.2, 0.12, 0.0, t, peck=max(0.0, math.sin(t * 9)) ** 3)
    out[3] = ch(-0.05, 0.18, math.pi, t, peck=max(0.0, math.sin(t * 9 + 1.5)) ** 3); return out
shot(25, cam([-0.05, 0.27, 0.6], [-0.12, 0.05, 0.13], [-0.1, 0.2, 0.55], [-0.12, 0.05, 0.13]), bread_peck)
shot(26, cam([-0.4, 0.3, 0.55], [-0.12, 0.06, 0.13], [-0.35, 0.27, 0.5], [-0.12, 0.06, 0.13]), bread_peck, bubble=('bread', 0))
shot(27, cam([0.2, 0.55, 0.95], [-0.1, 0.08, 0.12], [0.15, 0.5, 0.88], [-0.1, 0.08, 0.12]), bread_peck, puff=('feeder', C['feeder']))
def feed_peck(t, lt):
    out = [idle(i, t, *SPREAD[i]) for i in range(4)]
    out[0] = ch(-0.15, 0.24, -1.5, t, peck=max(0.0, math.sin(t * 10)) ** 3); out[3] = ch(-0.02, 0.24, -1.6, t, peck=max(0.0, math.sin(t * 10 + 2)) ** 3); return out
shot(28, cam([-0.1, 0.36, 0.62], [-0.1, 0.05, 0.17], [-0.06, 0.35, 0.6], [-0.1, 0.05, 0.17]), feed_peck)
shot(29, cam([0.3, 0.6, 1.0], [-0.08, 0.08, 0.12], [0.25, 0.55, 0.92], [-0.08, 0.08, 0.12]), feed_peck, tag=('civciv yemi', 'feeder', '#E8A20C'))
HAPPY = [(-0.2, 0.02), (0.08, -0.1), (0.2, 0.1), (-0.05, 0.22)]
shot(30, cam([0.6, 1.1, 1.9], [0.0, 0.15, 0.0], [0.5, 1.0, 1.75], [0.0, 0.15, 0.0]), lambda t, lt: [idle(i, t, *HAPPY[i]) for i in range(4)], ticks=1)
shot(31, cam([0.5, 1.0, 1.75], [0.0, 0.15, 0.0], [0.4, 0.95, 1.6], [0.0, 0.15, 0.0]), lambda t, lt: [idle(i, t, *HAPPY[i]) for i in range(4)], ticks=2)
def grown(t, lt, fly=True):
    out = scale_all([idle(i, t, *HAPPY[i]) for i in range(4)], 1 + 0.45 * ease((t - C['grow']) / 0.8))
    if fly:
        u = clamp((t - C['grow'] - 1.0) / 0.9)
        if u > 0: out[1] = ch(lerp(0.08, 0.1, u), lerp(-0.1, -0.3, u), -1.57, t, y=math.sin(u * math.pi * 0.5) * 0.3, flap=1 if u < 1 else 0, s=1.45)
    return out
shot(32, cam([0.75, 0.75, 1.5], [0.05, 0.18, -0.1], [0.65, 0.7, 1.35], [0.05, 0.2, -0.1]), grown, grade=[1.0, 0.98, 0.95], timelabel='2 hafta sonra')
def roost(t, lt):
    out = scale_all([idle(i, t, *HAPPY[i]) for i in range(4)], 1.45)
    if t > C['perch'] + 0.5:
        for i, x in enumerate([-0.25, -0.1, 0.05, 0.18]):
            u = clamp((t - C['perch'] - 0.5 - i * 0.15) / 0.5)
            if u > 0: out[i] = ch(lerp(HAPPY[i][0], x, u), lerp(HAPPY[i][1], -0.16, u), 0.0, t, y=0.105 * ease(u) + math.sin(u * math.pi) * 0.06, flap=1 if u < 1 else 0, s=1.45)
    return out
shot(33, cam([0.6, 0.9, 1.6], [0.0, 0.2, 0.0], [0.5, 0.85, 1.45], [0.0, 0.2, 0.0]), roost)
shot(34, cam([0.1, 0.3, 0.75], [-0.05, 0.2, -0.16], [0.05, 0.28, 0.7], [-0.05, 0.2, -0.16]), lambda t, lt: [dict(c, sleep=1 if lt > 1.0 else 0, tuck=1) for c in roost(t, lt)], grade=[1.0, 0.9, 0.82])
shot(35, cam([0.8, 0.85, 1.6], [0.0, 0.25, 0.0], [0.7, 0.8, 1.45], [0.0, 0.25, 0.0]), lambda t, lt: roost(t, lt), grade=[0.98, 0.88, 0.8], tag=('minik kümes', 'lid', '#3FA34D'))
NIGHT = [0.78, 0.84, 1.06]  # [CHANGED] lighter blue night, keeps the chicks yellow
def night(t, lt, flop_t=None):
    out = [dict(c, sleep=1, tuck=1) for c in roost(t, lt)]
    c = ch(0.12, 0.12, 0.5, t, s=1.45)
    if flop_t is not None:
        u = ease((lt - flop_t) / 0.25); c['flop'] = u; c['sleep'] = 1 if u > 0.5 else 0
    else: c['flop'] = 1; c['sleep'] = 1
    out[2] = c; return out
shot(36, cam([0.45, 0.3, 0.7], [0.12, 0.06, 0.12], [0.4, 0.26, 0.62], [0.12, 0.06, 0.12]), lambda t, lt: night(t, lt, flop_t=(W(36, 'yığılıyor') - START[36])), grade=NIGHT, shake=W(36, 'yığılıyor'))
shot(37, cam([0.12, 0.42, 0.5], [0.12, 0.04, 0.12], [0.15, 0.38, 0.45], [0.12, 0.04, 0.12]), night, grade=NIGHT, marks='question')
def poke(t, lt):
    out = night(t, lt); u = clamp((lt - 0.6) / 0.5); k = math.sin(clamp((lt - 1.1) / 0.3) * math.pi)
    out[2] = dict(out[2], flop=max(0.0, 1 - clamp((lt - 1.2) / 0.3)), sleep=0 if lt > 1.15 else 1, flap=1 if 1.2 < lt < 1.8 else 0)
    return out
shot(38, cam([0.5, 0.35, 0.75], [0.12, 0.08, 0.12], [0.45, 0.32, 0.7], [0.12, 0.08, 0.12]), poke, grade=NIGHT, finger=1, marks='alarm2', xbadge=1)
shot(39, None, None, rewind=38)
def all_sleep(t, lt):
    out = night(t, lt)
    out[0] = dict(ch(-0.2, 0.05, 0.3, t, s=1.45), side=1, sleep=1); out[3] = dict(ch(-0.02, 0.2, 2.2, t, s=1.45), flop=1, sleep=1)
    out[1] = dict(ch(0.33, 0.17, 2.8, t, s=1.45), sleep=1, tuck=1)
    return out
shot(40, cam([0.6, 0.65, 1.2], [0.0, 0.08, 0.05], [0.5, 0.6, 1.1], [0.0, 0.08, 0.05]), all_sleep, grade=NIGHT, zzz=1)
shot(41, cam([-0.3, 0.25, 0.6], [-0.1, 0.06, 0.1], [-0.25, 0.22, 0.55], [-0.1, 0.06, 0.1]), all_sleep, grade=NIGHT, zzz=1)
shot(42, cam([0.5, 0.33, 0.56], [0.12, 0.05, 0.12], [0.47, 0.32, 0.54], [0.12, 0.05, 0.12]), all_sleep, grade=NIGHT)
shot(43, cam([0.47, 0.32, 0.54], [0.12, 0.05, 0.12], [0.45, 0.31, 0.52], [0.12, 0.05, 0.12]), all_sleep, grade=NIGHT, breathe=1, okbadge=1)
shot(44, cam([0.6, 1.0, 1.7], [0.0, 0.12, 0.0], [0.55, 0.95, 1.6], [0.0, 0.12, 0.0]), all_sleep, grade=[0.86, 0.88, 1.03])
shot(45, cam([0.55, 0.95, 1.6], [0.0, 0.12, 0.0], [0.5, 0.9, 1.5], [0.0, 0.12, 0.0]), all_sleep, grade=[0.85, 0.86, 1.0])
shot(46, cam([0.5, 0.9, 1.5], [0.0, 0.12, 0.0], [0.5, 0.95, 1.7], [0.0, 0.12, 0.0]), all_sleep, grade=[0.9, 0.9, 1.0])
shot(47, cam([0.5, 1.1, 2.9], [0.0, 0.12, 0.0], [0.6, 1.45, 3.7], [0.0, 0.32, -0.1]), lambda t, lt: [idle(i, t, *HAPPY[i]) for i in range(4)] if t < C['end_puff'] else [dict(vis=0)] * 4, bigpuff=C['end_puff'])


# [FIX] every sentence is a real cut: consecutive shots must change angle (side, height or distance)
_CAM_FIX = {
    1: cam([-0.95, 1.05, 1.5], [0.0, 0.08, 0.0], [-0.75, 0.85, 1.25], [0.0, 0.08, 0.0]),
    3: cam([-0.28, 0.8, 0.1], [-0.37, 0.05, -0.19], [-0.3, 0.72, 0.05], [-0.37, 0.05, -0.19]),
    7: cam([0.38, 1.0, 0.55], [0.0, 0.03, 0.0], [0.33, 0.92, 0.48], [0.0, 0.03, 0.0]),
    9: cam([-1.1, 0.7, 0.85], [0.3, 0.08, -0.12], [-0.95, 0.62, 0.75], [0.32, 0.08, -0.14]),
    12: cam([0.02, 1.6, 0.28], [0.0, 0.0, 0.0], [0.02, 1.5, 0.24], [0.0, 0.0, 0.0]),
    15: cam([-0.3, 0.22, 0.48], [0.06, 0.06, 0.12], [-0.26, 0.2, 0.44], [0.06, 0.06, 0.12]),
    25: cam([-0.5, 0.27, 0.38], [-0.12, 0.05, 0.13], [-0.45, 0.25, 0.35], [-0.12, 0.05, 0.13]),
    26: cam([0.2, 0.24, 0.3], [-0.14, 0.05, 0.13], [0.17, 0.22, 0.28], [-0.14, 0.05, 0.13]),
    29: cam([-0.12, 0.62, 0.6], [-0.1, 0.04, 0.14], [-0.12, 0.57, 0.55], [-0.1, 0.04, 0.14]),
    31: cam([-1.2, 0.95, 1.4], [0.0, 0.12, 0.0], [-1.05, 0.85, 1.25], [0.0, 0.12, 0.0]),
    33: cam([-0.85, 1.0, 0.95], [0.0, 0.18, 0.0], [-0.75, 0.92, 0.85], [0.0, 0.18, 0.0]),
    35: cam([-0.95, 0.85, 1.35], [0.0, 0.22, 0.0], [-0.85, 0.8, 1.2], [0.0, 0.22, 0.0]),
    43: cam([0.36, 0.2, -0.16], [0.12, 0.05, 0.11], [0.34, 0.19, -0.14], [0.12, 0.05, 0.11]),
    45: cam([-0.95, 0.9, 1.35], [0.0, 0.1, 0.0], [-0.85, 0.85, 1.2], [0.0, 0.1, 0.0]),
    46: cam([1.15, 0.8, 0.65], [0.0, 0.1, 0.0], [1.05, 0.75, 0.6], [0.0, 0.1, 0.0]),
}
for _k, _c in _CAM_FIX.items(): SHOTS[_k]['cam'] = _c

def is_cut(k):
    """True when shot k starts from a clearly different camera than shot k-1 ended on"""
    if k == 0 or SHOTS[k]['cam'] is None or SHOTS[k - 1]['cam'] is None: return True
    a, b = SHOTS[k - 1]['cam'], SHOTS[k]['cam']
    d0 = [x - y for x, y in zip(a[2], a[3])]; d1 = [x - y for x, y in zip(b[0], b[1])]
    n0, n1 = math.sqrt(sum(x * x for x in d0)), math.sqrt(sum(x * x for x in d1))
    ang = math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(d0, d1)) / (n0 * n1)))))
    return ang > 20 or not (0.75 < n1 / n0 < 1.33) or math.dist(a[3], b[1]) > 0.12

# ---- anchors (world points) ----
def anchors(P):
    return dict(lamp=[P['lampX'], 0.62, P['lampZ']], spot=[P['lampX'], 0.05, P['lampZ']], floor=[0.0, 0.03, 0.18], waterer=[0.32, 0.2, 0.06],
                feeder=[-0.1, 0.07, 0.16], lid=[0.0, 0.34, 0.0], hotside=[-0.32, 0.03, 0.0], coldside=[0.32, 0.03, 0.0], bowl=[0.28, 0.08, 0.08],
                center=[0.0, 0.05, 0.0], bread=[-0.12, 0.03, 0.12], chick2=[0.12, 0.06, 0.12])


# [FIX] chicks never pass through each other or the props: push apart every frame (deterministic, depends only on t)
HUDDLE_SHOTS = {2, 3, 4}
def obstacles(P):
    ob = []
    if P['bowl'] > 0.5: ob.append((0.28, 0.08, 0.1))
    if P['waterer'] > 0.5: ob.append((0.32, 0.06, 0.095))
    if P['feeder'] > 0.5: ob += [(-0.21, 0.16, 0.045), (-0.1, 0.16, 0.045), (0.01, 0.16, 0.045)]
    if P['perch'] > 0.5: ob += [(-0.33, -0.16, 0.05), (0.23, -0.16, 0.05)]
    return ob
def relax(chicks, P, tight=False):
    live = [c for c in chicks if c.get('vis', 1) != 0 and 'x' in c]
    ground = [c for c in live if c.get('y', 0) < 0.03 and not c.get('flap') and not c.get('wet')]
    ob = obstacles(P)
    for _ in range(8):
        for i in range(len(ground)):
            for j in range(i + 1, len(ground)):
                a, b = ground[i], ground[j]
                md = (0.072 if tight else 0.1) * 0.5 * (a.get('s', 1) + b.get('s', 1))
                dx, dz = b['x'] - a['x'], b['z'] - a['z']; d = math.hypot(dx, dz)
                if d < md:
                    if d < 1e-6: dx, dz, d = 1.0, 0.3, 1.04
                    push = (md - d) / 2; a['x'] -= dx / d * push; a['z'] -= dz / d * push; b['x'] += dx / d * push; b['z'] += dz / d * push
        for c in ground:
            r = 0.05 * c.get('s', 1)
            for ox, oz, orad in ob:
                dx, dz = c['x'] - ox, c['z'] - oz; d = math.hypot(dx, dz); md = orad + r
                if d < md:
                    if d < 1e-6: dx, dz, d = -1.0, 0.0, 1.0
                    c['x'] = ox + dx / d * md; c['z'] = oz + dz / d * md
            c['x'] = clamp(c['x'], -0.5 + r, 0.5 - r); c['z'] = clamp(c['z'], -0.31 + r, 0.31 - r)
    return chicks
def face_camera(chicks, pos):
    """[FIX] in close shots the idle chicks turn toward the lens instead of showing their backs"""
    for c in chicks:
        if c.get('vis', 1) == 0 or 'x' not in c or c.get('walk') or c.get('flop') or c.get('side') or c.get('y', 0) > 0.03: continue
        want = math.atan2(-(pos[2] - c['z']), pos[0] - c['x'])
        d = (want - c['ry'] + math.pi) % math.tau - math.pi
        c['ry'] = c['ry'] + d * 0.75
    return chicks

def shot_at(t):
    k = 0
    while k + 1 < NS and t >= START[k + 1]: k += 1
    return k

def state(t):
    k = shot_at(t); sh = SHOTS[k]; lt = t - START[k]; src_t = t
    if sh.get('fx', {}).get('rewind') is not None or 'rewind' in sh.get('fx', {}):
        pass
    rew = sh['fx'].get('rewind') if sh['fn'] is None else None
    if sh['fn'] is None:         # rewind shot: play the previous shot backwards
        kk = 38; d = END[39] - START[39]; u = lt / d
        src_t = START[kk] + (END[kk] - START[kk]) * (1 - ease(u)); k2 = kk; sh2 = SHOTS[kk]; lt2 = src_t - START[kk]
    else:
        k2, sh2, lt2 = k, sh, lt
    d2 = END[k2] - START[k2]; u = ease(lt2 / d2) if d2 > 0 else 0
    p0, t0, p1, t1, fov = sh2['cam']
    pos, tgt = lerp3(p0, p1, u), lerp3(t0, t1, u)
    shake = sh2['fx'].get('shake')
    if shake is not None and 0 < src_t - shake < 0.25:
        a = 0.012 * (1 - (src_t - shake) / 0.25); pos = [pos[0] + a * math.sin(src_t * 90), pos[1] + a * math.cos(src_t * 77), pos[2]]
    P = props(src_t)
    chicks = relax(sh2['fn'](src_t, lt2), P, tight=k2 in HUDDLE_SHOTS)
    if math.dist(pos, tgt) < 0.75: chicks = face_camera(chicks, pos)
    S = dict(cam=dict(pos=pos, tgt=tgt, fov=fov), props=P, chicks=chicks, grade=sh2['grade'] or [1, 1, 1], anchors=anchors(P))
    if sh2['fx'].get('finger'):
        uu = clamp((lt2 - 0.5) / 0.6); jab = math.sin(clamp((lt2 - 1.0) / 0.35) * math.pi) * 0.03
        S['finger'] = [0.12 + 0.05 + 0.3 * (1 - uu), 0.12 + 0.5 * (1 - uu) - jab, 0.14]
    puffs = []
    for key in ('puff',):
        if key in sh2['fx']:
            nm, tp = sh2['fx'][key]; age = src_t - tp
            if 0 <= age < 0.6:
                A = S['anchors'][nm]; puffs.append([A[0], A[1] - 0.05, A[2], age, 0.12])
    # pop-in puffs for items that arrive inside other shots
    for nm, tp, A in (('bowl', C['bowl'], [0.28, 0.05, 0.08]), ('stones', C['stones'], [0.32, 0.05, 0.06]), ('bread', C['bread'], [-0.12, 0.03, 0.12]),
                      ('lid', C['lid'], [0.0, 0.33, 0.0]), ('perch', C['perch'], [-0.05, 0.1, -0.16])):
        age = src_t - tp
        if 0 <= age < 0.6: puffs.append([*A, age, 0.12])
    if 'bigpuff' in sh2['fx']:
        age = src_t - sh2['fx']['bigpuff'] + 0.25
        if 0 <= age < 0.8: puffs += [[0.0, 0.1, 0.0, age, 0.45], [-0.25, 0.15, 0.1, age - 0.05, 0.35], [0.25, 0.12, -0.05, age - 0.08, 0.35]]
    S['puffs'] = [p for p in puffs if p[3] >= 0]
    meta = dict(shot=k, src=k2, lt=lt2, t=src_t, rewind=sh['fn'] is None, rew_u=(lt / (END[39] - START[39])) if sh['fn'] is None else 0)
    return S, meta

if __name__ == '__main__':
    n = int(TOTAL * FPS)
    states, metas = [], []
    for f in range(n):
        S, M = state(f / FPS); states.append(S); metas.append(M)
    json.dump(states, open('states.json', 'w'))
    json.dump(dict(metas=metas, START=START, END=END, TOTAL=TOTAL, SI=SI, C=C), open('meta.json', 'w'))
    print('frames', n, 'total', round(TOTAL, 2), 'shots', NS)
