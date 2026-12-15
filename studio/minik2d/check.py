"""Run inside an episode folder: python check.py → imports scene.py, renders a contact sheet (sheet.png) of every sentence
and a cover (cover_preview.png), and prints problems. Used by Claude while writing scene.py."""
import json, sys, os, importlib, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2d as E
d = json.load(open('timing.json'))
T = E.Timeline([tuple(w) for w in d['words']], d['sentences'], d['duration'])
try:
    sys.path.insert(0, os.getcwd()); import importlib.util as U; sp = U.spec_from_file_location('scene', 'scene.py'); S = U.module_from_spec(sp); sp.loader.exec_module(S)
except Exception:
    traceback.print_exc(); sys.exit('scene.py import hatası')
probs = []
for need in ('camera', 'draw'):
    if not hasattr(S, need): probs.append(f'{need}() eksik')
times = []
for i in range(T.n):
    a, b = T.span(i); times += [a + 0.15, (a + b) / 2] if b - a > 2.5 else [(a + b) / 2]
try:
    E.stills(S, T, times, 'sheet.png'); print('sheet.png:', len(times), 'kare (her cümleden)')
    E.cover(S, T, d.get('hook', ['', '']), d.get('color', 'sarı'), 'cover_preview.png'); print('cover_preview.png yazıldı')
except Exception:
    traceback.print_exc(); probs.append('çizim hatası (yukarıda)')
if hasattr(S, 'ANIMAL_BOX'):
    for t in times:
        x0, y0, x1, y1 = S.ANIMAL_BOX(t, T); cam = S.camera(T.source_time(t)[0], T)
        (a, b), (c, e) = E.to_screen(cam, x0, y0), E.to_screen(cam, x1, y1)
        if c < 0 or a > 1080 or e < 0 or b > 1920: probs.append(f't={t:.1f}: hayvan kadraj dışında')
print('SORUNLAR:', probs or 'yok')
