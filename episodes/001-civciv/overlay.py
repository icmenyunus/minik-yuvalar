"""2D layer for the civciv film: captions, typed name tags, thought bubbles, labels, ticks, marks, rewind."""
import cairocffi as cairo, math, json, random
import timeline as T

W, H = 1080, 1920
OUT = (0.1, 0.07, 0.05)
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def lower_tr(s): return s.replace('I', 'ı').replace('İ', 'i').lower()
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def back(t):
    t = clamp(t); s = 1.9; t -= 1; return t * t * ((s + 1) * t + s) + 1
def font(c, size): c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)

def outlined(c, s, x, y, size, fill, stroke=OUT, lw=None, center=True, alpha=1.0):
    font(c, size); e = c.text_extents(s)
    tx = x - e[2] / 2 - e[0] if center else x
    c.move_to(tx, y); c.text_path(s)
    c.set_source_rgba(*stroke, alpha); c.set_line_width(lw or size * 0.22); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*fill, alpha); c.fill()
    return e

# ---------- captions: 1-3 words, each word pops when spoken ----------
CAPS = []
def build_caps():
    for k in range(T.NS):
        j0 = T.SI[k]; j1 = T.SI[k + 1] if k + 1 < T.NS else len(T.WORDS)
        ws = T.WORDS[j0:j1]; i = 0
        while i < len(ws):
            n = 1
            while n < 3 and i + n < len(ws) and sum(len(w[2]) for w in ws[i:i + n + 1]) < 17 and ws[i + n - 1][2][-1] not in '.,!?:': n += 1
            CAPS.append(ws[i:i + n]); i += n
build_caps()
CAP_Y = 1330
def captions(c, t):
    for k, grp in enumerate(CAPS):
        a = grp[0][0]; b = CAPS[k + 1][0][0] if k + 1 < len(CAPS) else T.TOTAL
        if not (a <= t < b): continue
        words = [lower_tr(w[2].strip('.,!?:;"')) for w in grp]
        font(c, 76); sp = c.text_extents(' ')[4]
        widths = [c.text_extents(w)[4] for w in words]; tot = sum(widths) + sp * (len(words) - 1); x = W / 2 - tot / 2
        for (s, e, _), w, wd in zip(grp, words, widths):
            if t >= s - 0.02:
                p = back((t - s + 0.02) / 0.14); c.save(); c.translate(x + wd / 2, CAP_Y); c.scale(p, p)
                outlined(c, w, 0, 0, 76, (1, 1, 1), lw=17); c.restore()
            x += wd + sp

# ---------- typed name tag ----------
def tag(c, text, x, y, col, k):
    n = int(round(len(text) * clamp(k))); s = text[:n]
    if not s: return
    font(c, 92); e = c.text_extents(text); x = clamp(x, e[2] / 2 + 40, W - e[2] / 2 - 40); y = clamp(y, 250, 1180)
    c.save(); c.translate(x, y); c.rotate(-0.05)
    font(c, 92); full = c.text_extents(text); x0 = -full[2] / 2 - full[0]
    c.move_to(x0, 0); c.text_path(s); c.set_source_rgb(*OUT); c.set_line_width(20); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgb(*rgb(col)); c.fill()
    if k < 1:   # caret
        cx = x0 + c.text_extents(s)[4] + 6; c.rectangle(cx, -70, 8, 80); c.set_source_rgb(1, 1, 1); c.fill()
    c.restore()

# ---------- pictograms (in a 1x1 box centred at 0) ----------
def picto(c, kind, t):
    lw = 0.06; c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def stroke_fill(col):
        c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_source_rgb(*OUT); c.stroke()
    if kind == 'cold':
        c.set_source_rgb(*rgb('#4FA3E0')); c.set_line_width(0.07)
        for a in range(6):
            ang = a * math.pi / 3 + 0.2 * math.sin(t * 3)
            c.move_to(0, 0); c.line_to(math.cos(ang) * 0.38, math.sin(ang) * 0.38); c.stroke()
            for s in (-1, 1):
                bx, by = math.cos(ang) * 0.24, math.sin(ang) * 0.24
                c.move_to(bx, by); c.line_to(bx + math.cos(ang + s * 0.7) * 0.12, by + math.sin(ang + s * 0.7) * 0.12); c.stroke()
    elif kind == 'egg':
        c.save(); c.translate(-0.05, 0.05)
        c.move_to(-0.3, 0.0); c.curve_to(-0.3, 0.32, 0.3, 0.32, 0.3, 0.0); c.line_to(0.2, -0.06); c.line_to(0.1, 0.02); c.line_to(0.0, -0.08); c.line_to(-0.1, 0.02); c.line_to(-0.2, -0.06); c.close_path(); stroke_fill('#F7F1E3')
        c.arc(0, -0.15, 0.17, 0, 2 * math.pi); stroke_fill('#F7D23E')
        c.arc(0.06, -0.18, 0.025, 0, 2 * math.pi); c.set_source_rgb(*OUT); c.fill()
        c.move_to(0.15, -0.15); c.line_to(0.24, -0.12); c.line_to(0.15, -0.09); c.close_path(); stroke_fill('#F08A24')
        c.restore()
        c.set_source_rgb(*rgb('#4FA3E0')); c.set_line_width(0.05)
        for s in (-1, 1): c.move_to(s * 0.36, -0.25); c.line_to(s * 0.42, -0.1); c.stroke()
    elif kind == 'hot':
        c.arc(-0.1, 0, 0.2, 0, 2 * math.pi); stroke_fill('#F5B82E')
        for a in range(8):
            ang = a * math.pi / 4; c.move_to(-0.1 + math.cos(ang) * 0.27, math.sin(ang) * 0.27); c.line_to(-0.1 + math.cos(ang) * 0.36, math.sin(ang) * 0.36)
        c.set_source_rgb(*rgb('#E8502E')); c.set_line_width(0.06); c.stroke()
        c.move_to(0.3, 0.05); c.curve_to(0.22, 0.18, 0.38, 0.22, 0.3, 0.32); c.curve_to(0.24, 0.22, 0.36, 0.18, 0.3, 0.05); stroke_fill('#7FC8F2')
    elif kind == 'slip':
        c.rectangle(-0.38, 0.1, 0.76, 0.22); stroke_fill('#EFECE2')
        c.set_source_rgb(*rgb('#9A978E')); c.set_line_width(0.03)
        for k in range(3): c.move_to(-0.3, 0.16 + k * 0.05); c.line_to(0.3, 0.16 + k * 0.05); c.stroke()
        c.set_line_width(0.06)
        for s in (-1, 1):
            c.move_to(0, -0.15); c.line_to(s * 0.3, 0.08); c.set_source_rgb(*rgb('#E9892A')); c.stroke()
        c.set_source_rgb(*OUT); c.set_line_width(0.04)
        for s in (-1, 1):
            for k in range(2): c.move_to(s * (0.36 + k * 0.08), -0.02 - k * 0.06); c.line_to(s * (0.44 + k * 0.08), -0.02 - k * 0.06); c.stroke()
    elif kind == 'sleepdrop':
        c.move_to(0.1, -0.3); c.curve_to(-0.12, 0.0, -0.08, 0.28, 0.1, 0.28); c.curve_to(0.28, 0.28, 0.32, 0.0, 0.1, -0.3); stroke_fill('#7FC8F2')
        font(c, 0.26); c.move_to(-0.42, -0.05); c.text_path('z'); c.set_source_rgb(*rgb('#4A5A8A')); c.fill()
        font(c, 0.2); c.move_to(-0.32, -0.25); c.text_path('z'); c.fill()
    elif kind == 'bread':
        c.move_to(-0.32, 0.18); c.line_to(-0.32, -0.02); c.curve_to(-0.36, -0.25, 0.36, -0.25, 0.32, -0.02); c.line_to(0.32, 0.18); c.close_path(); stroke_fill('#E8C58C')
        c.set_source_rgb(*rgb('#E03A3A')); c.set_line_width(0.09)
        c.move_to(-0.28, -0.28); c.line_to(0.28, 0.28); c.move_to(0.28, -0.28); c.line_to(-0.28, 0.28); c.stroke()

def bubble(c, kind, hx, hy, p, t):
    if p <= 0: return
    s = back(p); bx, by = hx + 120, hy - 260
    bx = clamp(bx, 190, W - 190); by = clamp(by, 300, 1100)
    for k, (dx, dy, r) in enumerate(((0.2, 0.78, 14), (0.42, 0.55, 22))):
        x, y = hx + (bx - hx) * dx, hy + (by - hy) * dx * 1.05
        c.arc(x, y, r * s, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(6); c.stroke()
    c.save(); c.translate(bx, by); c.scale(s, s)
    c.arc(0, 0, 135, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(8); c.stroke()
    c.scale(190, 190); picto(c, kind, t); c.restore()

def label(c, text, x, y, col, p, size=90):
    if p <= 0: return
    s = back(p); c.save(); c.translate(clamp(x, 220, W - 220), clamp(y, 260, 1180)); c.scale(s, s)
    outlined(c, text, 0, 0, size, rgb(col), lw=20); c.restore()

def tick(c, x, y, p, ok=True, r=46):
    if p <= 0: return
    r *= back(p)
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgb(*rgb('#3FBF6A' if ok else '#E03A3A')); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(6); c.stroke()
    c.set_source_rgb(1, 1, 1); c.set_line_width(r * 0.26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if ok: c.move_to(x - r * 0.45, y); c.line_to(x - r * 0.1, y + r * 0.38); c.line_to(x + r * 0.5, y - r * 0.38)
    else: c.move_to(x - r * 0.4, y - r * 0.4); c.line_to(x + r * 0.4, y + r * 0.4); c.move_to(x + r * 0.4, y - r * 0.4); c.line_to(x - r * 0.4, y + r * 0.4)
    c.stroke()

def mark(c, kind, x, y, t, k=0):
    c.save(); c.translate(x, y - 85 + 6 * math.sin(t * 8 + k))  # [FIX] marks sit above the head, not on the eyes
    if kind in ('alarm', 'alarm2'):
        for j, dx in enumerate((-16, 16)):
            c.save(); c.translate(dx, 0); c.rotate((j - 0.5) * 0.4)
            c.move_to(-9, -60); c.line_to(9, -60); c.line_to(5, -12); c.line_to(-5, -12); c.close_path()
            c.set_source_rgb(*rgb('#E8402E')); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(5); c.stroke()
            c.arc(0, 2, 7, 0, 2 * math.pi); c.set_source_rgb(*rgb('#E8402E')); c.fill_preserve(); c.set_source_rgb(*OUT); c.stroke(); c.restore()
    elif kind == 'sweat':
        for j, (dx, dy) in enumerate(((-34, 0), (30, -12))):
            ph = ((t * 1.3 + j * 0.5) % 1); yy = dy + ph * 40
            c.move_to(dx, yy - 22); c.curve_to(dx - 14, yy, dx - 10, yy + 14, dx, yy + 14); c.curve_to(dx + 10, yy + 14, dx + 14, yy, dx, yy - 22)
            c.set_source_rgba(*rgb('#7FC8F2'), 1 - ph); c.fill_preserve(); c.set_source_rgba(*OUT, 1 - ph); c.set_line_width(4); c.stroke()
    elif kind in ('question', 'question2'):
        outlined(c, '?', 0, 0, 96, rgb('#F5C431'), lw=18)
    elif kind == 'zzz':
        for j in range(3):
            ph = ((t * 0.6 + j / 3) % 1)
            font(c, 40 + 16 * ph); c.move_to(20 + ph * 50, -ph * 90); c.text_path('z')
            c.set_source_rgba(1, 1, 1, 1 - ph); c.fill_preserve(); c.set_source_rgba(*OUT, 1 - ph); c.set_line_width(4); c.stroke()
    c.restore()

def heat_arrows(c, x, y, t, p):
    for j, dx in enumerate((-110, 0, 110)):
        ph = (t * 0.9 + j * 0.33) % 1
        c.save(); c.translate(x + dx, y + 80 + ph * 160)
        c.move_to(0, -60)
        for k in range(6): c.line_to(14 * math.sin(k * 1.3 + t * 6), -60 + k * 20)
        c.set_source_rgba(*rgb('#E8502E'), p * (1 - ph * 0.6)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.move_to(-18, 30); c.line_to(0, 56); c.line_to(18, 30); c.stroke(); c.restore()

def breathe(c, x, y, t, p):
    u = math.sin(t * 5)
    for s in (-1, 1):
        c.save(); c.translate(x + 120, y + s * (40 + 10 * u * s))
        c.move_to(0, -s * 30); c.line_to(0, s * 30); c.move_to(-16, s * 12); c.line_to(0, s * 30); c.line_to(16, s * 12)
        c.set_source_rgba(*rgb('#3FBF6A'), p); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()

def splash(c, x, y, age):
    if not (0 <= age < 0.7): return
    random.seed(4)
    for _ in range(10):
        a = random.uniform(-2.6, -0.5); v = random.uniform(250, 520)
        px = x + math.cos(a) * v * age; py = y + math.sin(a) * v * age + 900 * age * age
        c.arc(px, py, 11 * (1 - age), 0, 2 * math.pi); c.set_source_rgb(*rgb('#7FC8F2')); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()

def timelabel(c, text, lt):
    p = back(lt / 0.3)
    if lt > 2.2: p = 1 - ease((lt - 2.2) / 0.3)
    if p <= 0: return
    font(c, 64); e = c.text_extents(text); w = e[2] + 70
    c.save(); c.translate(W / 2, 260); c.scale(p, p)
    c.rectangle(-w / 2, -60, w, 92); c.set_source_rgb(*OUT); c.fill()
    c.move_to(-e[2] / 2 - e[0], 8); c.text_path(text); c.set_source_rgb(1, 1, 1); c.fill(); c.restore()

def glitch(c, surf, f, amount):
    surf.flush(); snap = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); sc = cairo.Context(snap); sc.set_source_surface(surf); sc.paint()
    random.seed(f)
    for _ in range(int(6 * amount) + 1):
        y = random.randint(0, H - 120); h = random.randint(20, 110); dx = random.randint(-80, 80) * amount
        c.save(); c.rectangle(0, y, W, h); c.clip(); c.set_source_surface(snap, dx, 0); c.paint(); c.set_source_rgba(1, 1, 1, 0.12 * amount); c.paint(); c.restore()

# ---------- main per-frame overlay ----------
TAGS = {8: 'ısı lambası', 14: 'sıcak köşe', 19: 'talaş yatak', 24: 'civciv suluğu', 29: 'civciv yemi', 35: 'minik kümes'}
def overlay(c, surf, f, M, A):
    t = M['t']; k = M['src']; lt = M['lt']; sh = T.SHOTS[k]; fx = sh['fx']; real_t = f / T.FPS
    heads = A.get('heads', [])
    def an(n): return A[n][:2]
    if 'marks' in fx:
        kind = fx['marks']
        if kind == 'alarm': [mark(c, 'alarm', *heads[i], lt, i) for i in (0, 2)]
        elif kind == 'alarm2' and lt > 1.15: mark(c, 'alarm', *heads[2], lt)
        elif kind == 'sweat': [mark(c, 'sweat', *heads[i], lt, i) for i in (0, 1)]
        elif kind in ('question', 'question2'): mark(c, 'question', *heads[2], lt)
    if fx.get('zzz'): [mark(c, 'zzz', *heads[i], lt, i) for i in (0, 2, 3)]
    if 'bubble' in fx:
        kind, idx = fx['bubble']; p = clamp((lt - 0.15) / 0.3) * (1 - clamp((lt - (T.END[k] - T.START[k]) + 0.15) / 0.15))
        bubble(c, kind, *heads[idx], p, lt)
    if fx.get('heat'): heat_arrows(c, *an('lamp'), lt, clamp(lt / 0.3))
    if 'label' in fx:
        txt, anc, t0, col = fx['label']; x, y = an(anc); label(c, txt, x, y - 330, col, (t - t0) / 0.3)
    if fx.get('labels2'):
        x, y = an('hotside'); label(c, 'sıcak', x, y - 120, '#E8502E', (lt - (T.W(12, 'sıcak') - T.START[12])) / 0.3, 80)
        x, y = an('coldside'); label(c, 'serin', x, y - 120, '#2F9BE8', (lt - (T.W(12, 'serin') - T.START[12])) / 0.3, 80)
    if 'tag' in fx:
        txt, anc, col = fx['tag']; x, y = an(anc); t0 = T.W(k, 'bu') + 0.1
        tag(c, txt, x, y - 150, col, (t - t0) / (0.045 * len(txt)))
    if fx.get('ticks'):
        names = ['lamp', 'floor', 'waterer', 'feeder']; words = ['Lamba', 'talaş', 'suluk', 'yem']
        for j, n in enumerate(names):
            x, y = an(n); yy = y - 70
            if k == 30: p = (t - T.W(30, 'tamam') - j * 0.12) / 0.3
            else: p = 1 + 0.35 * math.sin(clamp((t - T.W(31, words[j])) / 0.3) * math.pi)
            tick(c, x, yy, p)
    if 'splash' in fx: splash(c, *an('bowl'), t - fx['splash'])
    if fx.get('xbadge') and lt > 1.1: tick(c, heads[2][0] + 150, heads[2][1] - 60, (lt - 1.1) / 0.25, ok=False, r=60)
    if fx.get('okbadge'): tick(c, heads[2][0] - 160, heads[2][1] - 80, (lt - 0.6) / 0.3, r=60)
    if fx.get('breathe'): breathe(c, *an('chick2'), lt, clamp(lt / 0.3))
    if 'timelabel' in fx: timelabel(c, fx['timelabel'], lt)
    if k == 36: timelabel(c, 'gece', lt)
    tl_glitch = ('timelabel' in fx or k == 36) and lt < 0.35
    if M['rewind'] or tl_glitch:
        glitch(c, surf, f, 1.0 if M['rewind'] else 1 - lt / 0.35)
    if M['rewind']:
        c.set_source_rgba(0.1, 0.1, 0.25, 0.15); c.paint()
        p = M['rew_u']; c.save(); c.translate(W / 2, 260)
        # [FIX] arrows drawn by hand, Poppins has no ◀ glyph
        font(c, 70); s = 'geri sar'; e = c.text_extents(s); w = e[2] + 190
        c.rectangle(-w / 2, -62, w, 94); c.set_source_rgb(*OUT); c.fill(); x0 = -w / 2 + 30
        for j in range(2): c.move_to(x0 + j * 45 + 42, -42); c.line_to(x0 + j * 45, -15); c.line_to(x0 + j * 45 + 42, 12); c.close_path()
        c.set_source_rgb(1, 1, 1); c.fill(); c.move_to(x0 + 120 - e[0], 8); c.text_path(s); c.fill(); c.restore()
    captions(c, real_t)
