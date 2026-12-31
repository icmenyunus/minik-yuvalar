"""Minik Yuvalar 2D engine (cairo, CPU only → runs on GitHub's free runners).
An episode is one file, scene.py, that defines:
    camera(t, T) -> (cx, cy, zoom)      world point at the screen centre + zoom (1 = whole 1080x1920 world)
    draw(c, t, T)                       draw the world at time t (world coordinates, cairo context)
    SFX(T) -> [(time, kind), ...]        optional: 'pop' 'thump' 'splash' 'tick' 'bad' 'chime'
    COVER_T                              optional: time used for the cover frame (default 1.0)
    ANIMAL_BOX(t, T) -> (x0, y0, x1, y1) optional: animal's world box, keeps captions/labels off the animal
The engine adds: captions (word by word), the 'Geri saralım' rewinds (the previous sentence plays backwards),
labels from scene.LABELS(T) [(t0, t1, text, world_x, world_y, '#hex')], sound, encoding, cover and checks."""
import math, os, re, json, random, subprocess
import cairocffi as cairo

# [FIX] boyu tam 0 olan çizim (ör. pop animasyonunun ilk karesi) cairo'yu çökertiyordu
_scale = cairo.Context.scale
def _safe_scale(self, sx, sy=None):
    sy = sx if sy is None else sy
    return _scale(self, sx if abs(sx) > 1e-4 else 1e-4, sy if abs(sy) > 1e-4 else 1e-4)
if _scale.__name__ != "_safe_scale": cairo.Context.scale = _safe_scale
W, H, FPS = 1080, 1920, 30
OUT = (0.08, 0.08, 0.1)
LW = 6

# ---------------- drawing helpers (use these in scene.py) ----------------
def rgb(h):
    if isinstance(h, tuple): return h[:3]
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def back_out(x):
    x = clamp(x); k = 1.9
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def pop(t, t0, d=0.35):
    """0 before t0, overshooting scale-in, 1 after — for props that appear on their word"""
    return 0.0 if t < t0 else back_out((t - t0) / d)

def _fill(c, fill, stroke, lw, alpha=1.0):
    col = rgb(fill) if isinstance(fill, str) else fill[:3]
    a = alpha if isinstance(fill, str) or len(fill) < 4 else fill[3]
    c.set_source_rgba(*col, a)
    if stroke:
        c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    else: c.fill()
def poly(c, pts, fill, stroke=True, lw=LW, alpha=1.0):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); _fill(c, fill, stroke, lw, alpha)
def ell(c, x, y, rx, ry, fill, stroke=True, lw=LW, alpha=1.0):
    c.save(); c.translate(x, y); c.scale(max(rx, 0.01), max(ry, 0.01)); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); _fill(c, fill, stroke, lw, alpha)
def rrect(c, x, y, w, h, r, fill, stroke=True, lw=LW, alpha=1.0):
    r = min(r, w / 2, h / 2); c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path(); _fill(c, fill, stroke, lw, alpha)
def line(c, pts, col, lw=LW, alpha=1.0):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(*rgb(col), alpha); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
def font(c, size): c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
def scaled(c, x, y, s, fn):
    """draw fn() scaled by s around (x, y): for pop-in props: scaled(c, x, y, pop(t, T.w(3,'çark')), lambda: wheel(c))"""
    if s <= 0.001: return
    c.save(); c.translate(x, y); c.scale(s, s); c.translate(-x, -y); fn(); c.restore()

def stress(c, x, y, t):
    """red '!!' marks above a head at (x, y)"""
    for i in range(2):
        xx = x + (i - 0.5) * 34; yy = y - 10 - 6 * math.sin(t * 18 + i)
        line(c, [(xx, yy - 46), (xx + 4, yy - 12)], '#E03A3A', 10); ell(c, xx + 5, yy + 4, 6, 6, '#E03A3A', stroke=False)
def zzz(c, x, y, t):
    font(c, 50)
    for i in range(3):
        ph = (t * 0.6 + i / 3) % 1
        c.move_to(x + ph * 80, y - ph * 160); c.set_font_size(36 + ph * 36); c.text_path('Z')
        c.set_source_rgba(*OUT, 1 - ph); c.set_line_width(7); c.stroke_preserve(); c.set_source_rgba(1, 1, 1, 1 - ph); c.fill()
def hearts(c, x, y, t):
    for i in range(3):
        ph = (t * 0.7 + i / 3) % 1; s = 16 * (1 - ph * 0.3); xx = x + (i - 1) * 40 + 10 * math.sin(t * 3 + i); yy = y - ph * 140
        c.save(); c.translate(xx, yy); c.move_to(0, s); c.curve_to(-2 * s, -0.4 * s, -s, -1.6 * s, 0, -0.6 * s); c.curve_to(s, -1.6 * s, 2 * s, -0.4 * s, 0, s); c.restore()
        _fill(c, '#F0607A', True, 3, 1 - ph)
def puff(c, x, y, age, size=1.0):
    """cartoon smoke ball when something appears (age = t - appear time, 0..0.6 s)"""
    if not 0 <= age < 0.6: return
    rnd = random.Random(int(x * 7 + y))
    for i in range(9):
        a = i / 9 * math.tau + rnd.random(); u = age / 0.6; d = (40 + 70 * u) * size
        ell(c, x + math.cos(a) * d, y + math.sin(a) * d * 0.6, (26 + 14 * rnd.random()) * size * (1 - u), (26 + 14 * rnd.random()) * size * (1 - u), '#FFFFFF', lw=4)

# ---------------- timing from the aligned voice ----------------
class Timeline:
    def __init__(self, words, script_sentences, dur):
        self.words, self.dur = words, dur
        self.sent = []; k = 0
        for s in script_sentences:
            n = len(s.split()); ws = words[k:k + n]; k += n
            self.sent.append(dict(text=s, start=ws[0][0], end=ws[-1][1], words=ws))
        self.n = len(self.sent)
        self.rewinds = [i for i, s in enumerate(self.sent) if re.sub(r'[^a-zçğıöşü ]', '', s['text'].lower()).strip() == 'geri saralım']
        self.TOTAL = dur + 0.6
    def s(self, i): return self.sent[i]['start']
    def e(self, i): return self.sent[i]['end']
    def span(self, i): return (self.cut(i), self.cut(i + 1) if i + 1 < self.n else self.TOTAL)
    def cut(self, i): return 0.0 if i == 0 else max(0.0, self.sent[i]['start'] - 0.08)
    def w(self, i, word, nth=0):
        """time a word starts inside sentence i (prefix match, Turkish-insensitive)"""
        norm = lambda x: x.lower().replace('İ', 'i').replace('I', 'ı').strip('.,!?:;"\'')
        c = 0
        for s, e, x in self.sent[i]['words']:
            if norm(x).startswith(norm(word)):
                if c == nth: return s
                c += 1
        return self.sent[i]['start']
    def at(self, t):
        for i in range(self.n - 1, -1, -1):
            if t >= self.cut(i): return i
        return 0
    def source_time(self, t):
        """inside a rewind sentence the previous sentence plays backwards (fast, eased)"""
        i = self.at(t)
        if i in self.rewinds and i > 0:
            a, b = self.span(i); u = ease((t - a) / max(0.01, b - a)); pa, pb = self.span(i - 1)
            return pb - (pb - pa) * u, True, (t - a) / max(0.01, b - a)
        return t, False, 0.0

# ---------------- overlays added by the engine ----------------
def to_screen(cam, x, y):
    cx, cy, z = cam; return (x - cx) * z + W / 2, (y - cy) * z + H / 2

def caption(c, T, t, avoid=None):   # [FIX] uzun kelime çifti ekrana sığacak kadar küçülür
    i = T.at(t); ws = T.sent[i]['words']
    if i in T.rewinds: return
    groups, g = [], []
    for wd in ws:
        g.append(wd)
        if len(g) == 2 or len(' '.join(x[2] for x in g)) > 14 or wd[2][-1] in '.,!?': groups.append(g); g = []
    if g: groups.append(g)
    cur = None
    for k, gg in enumerate(groups):
        nxt = groups[k + 1][0][0] if k + 1 < len(groups) else T.span(i)[1]
        if gg[0][0] - 0.05 <= t < nxt: cur = gg
    if not cur: return
    y = 1420
    if avoid and avoid[1] < y + 40 and avoid[3] > y - 90: y = 330      # [rule] captions never cover the animal
    text = ' '.join(x[2] for x in cur).replace('İ', 'i').replace('I', 'ı').lower().strip('.,!?:;')   # [FIX] Turkish lower-case
    font(c, 76); font(c, 76 * min(1, 920 / max(1, c.text_extents(text)[2]))); ext = c.text_extents(text); p = clamp((t - cur[0][0] + 0.05) / 0.16)
    c.save(); c.translate(W / 2, y); s = lerp(0.82, 1, back_out(p)); c.scale(s, s); x = -ext[2] / 2 - ext[0]
    c.move_to(x + 4, 6); c.text_path(text); c.set_source_rgba(0, 0, 0, 0.4); c.fill()
    c.move_to(x, 0); c.text_path(text); c.set_source_rgb(*OUT); c.set_line_width(14); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgb(1, 1, 1); c.fill(); c.restore()

def label(c, text, x, y, col, p, size=84, rot=-0.08):
    if p <= 0: return
    font(c, size); ext = c.text_extents(text)
    x = clamp(x, ext[2] / 2 + 40, W - ext[2] / 2 - 40); y = clamp(y, 260, H - 380)
    c.save(); c.translate(x, y); c.rotate(rot); s = back_out(p); c.scale(s, s); tx = -ext[2] / 2 - ext[0]
    dark = tuple(v * 0.55 for v in rgb(col))
    for d in range(9, 0, -1): c.move_to(tx + d * 0.8, d); c.text_path(text); c.set_source_rgb(*dark); c.fill()
    c.move_to(tx, 0); c.text_path(text); c.set_source_rgb(*OUT); c.set_line_width(6); c.stroke_preserve(); c.set_source_rgb(*rgb(col)); c.fill(); c.restore()

def rewind_fx(c, surf, f, k):
    surf.flush(); snap = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); sc = cairo.Context(snap); sc.set_source_surface(surf); sc.paint()
    rnd = random.Random(f)
    for _ in range(7):
        y = rnd.randint(0, H - 120); h = rnd.randint(20, 110); dx = rnd.randint(-90, 90)
        c.save(); c.rectangle(0, y, W, h); c.clip(); c.set_source_surface(snap, dx, 0); c.paint(); c.set_source_rgba(1, 1, 1, 0.12); c.paint(); c.restore()
    c.set_source_rgba(0.1, 0.1, 0.2, 0.12); c.paint()
    c.save(); c.translate(W / 2 - 200, 150)
    for dx in (0, 46):
        c.move_to(dx + 50, 0); c.line_to(dx, 30); c.line_to(dx + 50, 60); c.close_path(); _fill(c, '#F5C431', True, 5)
    font(c, 70); c.move_to(125, 55); c.text_path('Geri Sar'); c.set_source_rgb(*OUT); c.set_line_width(10); c.stroke_preserve(); c.set_source_rgb(1, 1, 1); c.fill(); c.restore()

# ---------------- frame ----------------
def frame(scene, T, t, surf, f=0, overlays=True):
    c = cairo.Context(surf); c.set_source_rgb(1, 1, 1); c.paint()
    ts, rew, k = T.source_time(t)
    cam = scene.camera(ts, T)
    if not rew and T.at(t) > 0:                       # every sentence is a cut; ease 0.25 s into the new framing only after a rewind
        pass
    cx, cy, z = cam
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy); scene.draw(c, ts, T); c.restore()
    if not overlays: return cam
    box = None
    if hasattr(scene, 'ANIMAL_BOX'):
        x0, y0, x1, y1 = scene.ANIMAL_BOX(ts, T); (a, b), (d, e) = to_screen(cam, x0, y0), to_screen(cam, x1, y1); box = (a, b, d, e)
    for (t0, t1, text, x, y, col) in (scene.LABELS(T) if hasattr(scene, 'LABELS') else []):
        if t0 <= ts < t1:
            sx, sy = to_screen(cam, x, y)
            if box and box[0] - 60 < sx < box[2] + 60 and box[1] - 60 < sy < box[3] + 60: sy = box[1] - 110   # never on the animal
            label(c, text, sx, sy, col, (ts - t0) / 0.3)
    if rew: rewind_fx(c, surf, f, k)
    caption(c, T, t, box)
    if t >= T.dur - 2.6: follow_button(c, min(1.0, (t - (T.dur - 2.6)) / 0.3))   # [CHANGED] sesli çağrı yerine son 2,5 sn'de görsel "Takip et"
    return cam

def follow_button(c, a):
    """[CHANGED] üstte turuncu '+ Takip et' düğmesi + zil (kedikopekbakimicom kapanışı gibi); a: 0→1 açılış"""
    import math
    s = 0.6 + 0.4 * a + 0.06 * math.sin(a * math.pi)   # hafif zıplayarak büyür
    c.save(); c.translate(W / 2, 330); c.scale(s, s); font(c, 64)
    txt = 'Takip et'; e = c.text_extents(txt); bw, bh = e[2] + 190, 120; x0, r = -bw / 2, 60
    c.new_path(); c.arc(x0 + r, 0, r, math.pi / 2, 3 * math.pi / 2); c.arc(x0 + bw - r, 0, r, -math.pi / 2, math.pi / 2); c.close_path()
    c.set_source_rgb(*OUT); c.set_line_width(14); c.stroke_preserve(); c.set_source_rgb(*rgb('#FF8C1A')); c.fill()
    cx = x0 + 70; c.arc(cx, 0, 34, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()       # + dairesi
    c.set_source_rgb(*rgb('#FF8C1A')); c.set_line_width(10); c.move_to(cx - 18, 0); c.line_to(cx + 18, 0); c.move_to(cx, -18); c.line_to(cx, 18); c.stroke()
    c.move_to(x0 + 125 - e[0], -(e[1] + e[3] / 2)); c.text_path(txt); c.set_source_rgb(1, 1, 1); c.fill()
    bx = bw / 2 + 70; c.set_source_rgb(*rgb('#F5C431'))                                    # zil
    c.move_to(bx - 32, 22); c.curve_to(bx - 32, -40, bx + 32, -40, bx + 32, 22); c.close_path(); c.fill()
    c.arc(bx, 30, 10, 0, 2 * math.pi); c.fill()
    c.restore()


# ---------------- sound ----------------
def mix(voice_mp3, T, events, out_wav):
    import numpy as np, wave
    SR = 44100
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', voice_mp3, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = int((T.TOTAL + 0.5) * SR); m = np.zeros(n, np.float32); m[:len(v)] += v[:n]
    tt = lambda d: np.arange(int(d * SR)) / SR
    def tone(f0, f1, d, a=0.35):
        x = tt(d); f = np.linspace(f0, f1, len(x)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9) * a).astype(np.float32)
    lib = dict(pop=tone(380, 1300, 0.16, 0.25), tick=tone(2400, 2400, 0.04, 0.15), thump=tone(160, 50, 0.18, 0.5),
               bad=tone(233, 220, 0.3, 0.25), chime=tone(1046, 1568, 0.9, 0.18), splash=(np.random.RandomState(1).randn(int(0.4 * SR)) * np.exp(-tt(0.4) * 9) * 0.15).astype(np.float32))
    for i in T.rewinds:
        a, b = T.span(i); x = tt(b - a); f = 900 - 500 * x / max(0.01, b - a) + 120 * np.sin(2 * np.pi * 14 * x)
        events = list(events) + [(a, np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32) * 0.12)]
    for t0, kind in events:
        s = lib.get(kind) if isinstance(kind, str) else kind
        if s is None: continue
        k = int(max(0, t0) * SR); s = s[:max(0, n - k)]; m[k:k + len(s)] += s
    m = m / max(1e-6, np.abs(m).max()) * 0.9
    with wave.open(out_wav, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())

def render(scene, T, voice_mp3, out_mp4, workdir):
    wav = os.path.join(workdir, 'mix.wav'); mix(voice_mp3, T, scene.SFX(T) if hasattr(scene, 'SFX') else [], wav)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                          '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out_mp4], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for f in range(int(T.TOTAL * FPS)):
        frame(scene, T, f / FPS, surf, f); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError('ffmpeg failed')

def stills(scene, T, times, out_png):
    """contact sheet of frames (for review)"""
    from PIL import Image
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ims = []
    for t in times:
        frame(scene, T, t, surf, int(t * FPS)); surf.flush()
        ims.append(Image.frombuffer('RGBA', (W, H), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').resize((270, 480)))
    cols = 6; sheet = Image.new('RGB', (270 * cols, 480 * ((len(ims) + cols - 1) // cols)), 'white')
    for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(out_png)

def cover(scene, T, hook, color, out_png):
    """cover: hook frame + question at the top (never over the animal, no arrows/marks)
    [CHANGED] hook = [konu (beyaz), vurgulu soru (renkli), cevap vermeyen ipucu (sarı, koyu şeritte, isteğe bağlı)]"""
    from PIL import Image
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); t = getattr(scene, 'COVER_T', 1.0)
    frame(scene, T, t, surf, overlays=False); c = cairo.Context(surf)
    cols = {'sarı': '#F5C431', 'turuncu': '#FF8C1A', 'yesil': '#6BD14A', 'yeşil': '#6BD14A', 'mavi': '#4AB0F5', 'kırmızı': '#F0504A', 'pembe': '#F06AA8', 'mor': '#A47CF0'}
    hl = color if str(color).startswith('#') and len(str(color)) == 7 else cols.get(color, '#F5C431')   # [FIX] yazar HEX veriyo
    def line(txt, size, col, y):
        font(c, size); e = c.text_extents(txt)
        if e[2] > W - 90: font(c, size * (W - 90) / e[2]); e = c.text_extents(txt)
        x = W / 2 - e[2] / 2 - e[0]
        for d in range(12, 0, -1): c.move_to(x + d * .5, y + d); c.text_path(txt); c.set_source_rgb(*OUT); c.fill()
        c.move_to(x, y); c.text_path(txt); c.set_source_rgb(*OUT); c.set_line_width(18); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*rgb(col)); c.fill()
        return e
    if hook and hook[0]: line(hook[0], 130, '#FFFFFF', 330)
    if len(hook) > 1 and hook[1]: line(hook[1], 160, hl, 510)
    if len(hook) > 2 and hook[2]:   # ipucu: koyu yarı saydam şeridin içinde sarı, daha küçük
        txt = hook[2]; font(c, 70); e = c.text_extents(txt)
        if e[2] > W - 160: font(c, 70 * (W - 160) / e[2]); e = c.text_extents(txt)
        bw, bh, by = e[2] + 70, 110, 600
        c.new_path(); r = 30; x0 = W / 2 - bw / 2
        c.arc(x0 + r, by + r, r, 3.1416, 4.712); c.arc(x0 + bw - r, by + r, r, 4.712, 6.283); c.arc(x0 + bw - r, by + bh - r, r, 0, 1.571); c.arc(x0 + r, by + bh - r, r, 1.571, 3.1416); c.close_path()
        c.set_source_rgba(0.08, 0.08, 0.1, 0.82); c.fill()
        c.move_to(W / 2 - e[2] / 2 - e[0], by + bh / 2 - (e[1] + e[3] / 2)); c.text_path(txt); c.set_source_rgb(*rgb('#FFD23F')); c.fill()
    surf.flush(); Image.frombuffer('RGBA', (W, H), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').save(out_png)

def flicker(mp4):
    """share of pixels that flip A→B→A between consecutive frames (karıncalanma); ~0 is clean"""
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', 'scale=270:480,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270).astype(np.int16)
    if len(fr) < 3: return 0.0
    a = np.abs(fr[2:] - fr[:-2]) < 3; b = np.abs(fr[1:-1] - fr[:-2]) > 12
    return float((a & b).mean())
