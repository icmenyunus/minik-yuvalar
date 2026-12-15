"""[CHANGED] Avel scene library: reusable flat-vector locations + camera moves + mood lighting + screen inserts.

A plan scene opts in with a "set" block (hook / olum / facts[i] / rule_set / final_set):
  "set": {"loc": "bedroom", "cam": "push", "focus": "radiator", "mood": "night", "fx": ["snow"],
          "avel": "left" | "center" | "right" | false,
          "then": [["sabah", {"mood": "cold", "fx": ["breath", "frost"], "cam": "punch"}]]}
or, instead of a location, a close-up insert:
  "set": {"screen": {"type": "thermostat", "from": 21, "to": 20, "flame": true, "unit": "°C"}}
  "set": {"screen": {"type": "phone", "app": "FATURA", "notif": "Doğalgaz faturan geldi"}}
  "set": {"screen": {"type": "bill", "title": "DOĞALGAZ", "from": 900, "to": 1400, "unit": "₺"}}
Everything is drawn in "world" units (1300x2300, frame = 1080x1920 at zoom 1) so the camera can pan/zoom.
"""
import math
import random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageOps

W, H = 1080, 1920
WW, WH = 1300, 2300          # world size in frame units
D = 1.25                     # layer pixels per world unit (keeps push-ins sharp)
FLOOR = 1640                 # world y where the floor starts
AVEL_FEET, AVEL_H = 1700, 760

# navy world palette (palette.py): accents have a fixed meaning
NAVY0, NAVY1, SKY = (17, 14, 38), (36, 27, 68), (34, 28, 79)
CORAL, MINT, YELLOW, LILAC = (255, 79, 94), (52, 211, 153), (255, 201, 60), (124, 108, 240)
INK = (19, 17, 46)
OUT = (14, 11, 32)


def _mix(a, b, k):
    return tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3))


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _inertia(x):
    """[CHANGED] cinecode camera easing: 35% linear + 65% smoothstep → already moving on frame 0 and still moving at the cut"""
    x = max(0.0, min(1.0, x))
    return 0.35 * x + 0.65 * x * x * (3 - 2 * x)


class Pen:
    """ImageDraw in world units"""

    def __init__(self, im):
        self.im, self.d = im, ImageDraw.Draw(im)

    @staticmethod
    def _b(b):
        return [v * D for v in b]

    def rect(self, b, fill, ol=None, w=0):
        self.d.rectangle(self._b(b), fill=fill, outline=ol, width=int(w * D))

    def rr(self, b, r, fill, ol=OUT, w=6):
        self.d.rounded_rectangle(self._b(b), int(r * D), fill=fill, outline=ol, width=int(w * D) if ol else 0)

    def ell(self, b, fill, ol=None, w=0):
        self.d.ellipse(self._b(b), fill=fill, outline=ol, width=int(w * D))

    def poly(self, pts, fill, ol=None, w=0):
        self.d.polygon([(x * D, y * D) for x, y in pts], fill=fill, outline=ol, width=int(w * D) if ol else 1)

    def line(self, pts, fill, w):
        self.d.line([(x * D, y * D) for x, y in pts], fill=fill, width=max(1, int(w * D)), joint="curve")

    def text(self, xy, s, size, fill, anchor="mm"):
        from art import font
        self.d.text((xy[0] * D, xy[1] * D), s, font=font(int(size * D)), fill=fill, anchor=anchor)


def _canvas(top, bot):
    im = Image.new("RGB", (1, int(WH * D)))
    for y in range(im.height):
        im.putpixel((0, y), _mix(top, bot, y / (im.height - 1)))
    return im.resize((int(WW * D), int(WH * D))).convert("RGBA")


def _glow(im, x, y, r, col, a=70):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse(((x - r) * D, (y - r) * D, (x + r) * D, (y + r) * D), fill=col[:3] + (a,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(int(r * D / 2))))


def _room(p, wall_top=(44, 36, 92), wall_bot=(31, 25, 66), floor=(46, 36, 70), planks=True):
    """wall + cornice + floor; returns nothing (draws in place)"""
    p.rect((0, 0, WW, FLOOR), _mix(wall_top, wall_bot, 0.4))
    for y in range(0, FLOOR, 8):  # soft vertical gradient on the wall
        p.rect((0, y, WW, y + 8), _mix(wall_top, wall_bot, y / FLOOR))
    p.rect((0, 360, WW, 390), _mix(wall_top, (255, 255, 255), 0.08))           # cornice
    p.rect((0, 0, WW, 360), _mix(wall_top, NAVY0, 0.45))                      # ceiling band
    p.poly([(0, 360), (90, 390), (90, FLOOR - 40), (0, FLOOR)], _mix(wall_bot, NAVY0, 0.35))  # left wall (corner)
    p.rect((0, FLOOR, WW, WH), floor)
    if planks:
        for k, y in enumerate(range(FLOOR + 40, WH, 70)):
            p.line([(0, y), (WW, y)], _mix(floor, NAVY0, 0.35), 4)
            off = 160 if k % 2 else 0
            for x in range(off, WW, 320):
                p.line([(x, y - 70), (x, y)], _mix(floor, NAVY0, 0.35), 4)
    p.rect((90, FLOOR - 40, WW, FLOOR), _mix(wall_bot, (255, 255, 255), 0.12))  # skirting


def _window(p, b, night=True, city=True, seed=3):
    x0, y0, x1, y1 = b
    p.rr((x0 - 22, y0 - 22, x1 + 22, y1 + 22), 10, (88, 76, 150), w=6)
    sky_t, sky_b = ((12, 12, 40), (40, 34, 96)) if night else ((120, 170, 230), (190, 215, 245))
    for y in range(int(y0), int(y1), 6):
        p.rect((x0, y, x1, min(y1, y + 6)), _mix(sky_t, sky_b, (y - y0) / (y1 - y0)))
    rnd = random.Random(seed)
    if night:
        for _ in range(18):
            sx, sy = rnd.uniform(x0 + 10, x1 - 10), rnd.uniform(y0 + 10, y0 + (y1 - y0) * 0.5)
            p.ell((sx - 3, sy - 3, sx + 3, sy + 3), (200, 195, 255))
        p.ell((x1 - 130, y0 + 50, x1 - 60, y0 + 120), (250, 240, 200))
    if city:
        x = x0
        while x < x1:
            bw, bh = rnd.randint(50, 100), rnd.randint(90, 260)
            p.rect((x, y1 - bh, min(x1, x + bw), y1), (24, 20, 58) if night else (120, 140, 190))
            for wy in range(int(y1 - bh + 16), int(y1 - 10), 34):
                for wx in range(int(x + 10), int(min(x1, x + bw) - 16), 26):
                    if rnd.random() < 0.35:
                        p.rect((wx, wy, wx + 12, wy + 16), YELLOW if night else (230, 240, 255))
            x += bw + rnd.randint(4, 12)
    mx = (x0 + x1) / 2
    p.rect((mx - 9, y0, mx + 9, y1), (88, 76, 150))
    p.rect((x0, (y0 + y1) / 2 - 9, x1, (y0 + y1) / 2 + 9), (88, 76, 150))
    p.rect((x0 - 40, y1 + 22, x1 + 40, y1 + 46), (110, 98, 175))  # sill


def _curtains(p, b, col=(124, 108, 240)):
    x0, y0, x1, y1 = b
    for side in (0, 1):
        xa = x0 - 90 if side == 0 else x1 - 10
        pts = [(xa, y0 - 60), (xa + 100, y0 - 60), (xa + 80 + (20 if side == 0 else -20), y1 + 120), (xa - 10, y1 + 140)]
        p.poly(pts, _mix(col, NAVY0, 0.25))
        for k in range(1, 4):
            p.line([(xa + k * 25, y0 - 50), (xa + k * 24, y1 + 120)], _mix(col, NAVY0, 0.45), 4)
    p.rect((x0 - 120, y0 - 78, x1 + 120, y0 - 62), (70, 60, 120))


def _radiator(p, b):
    x0, y0, x1, y1 = b
    p.rr(b, 14, (196, 198, 226), w=6)
    n = int((x1 - x0) / 42)
    for k in range(n):
        xx = x0 + 18 + k * (x1 - x0 - 36) / max(1, n - 1)
        p.rr((xx - 12, y0 + 18, xx + 12, y1 - 18), 10, (220, 222, 244), ol=(150, 150, 190), w=3)
    p.rect((x1 - 10, y1 - 30, x1 + 40, y1 - 14), (150, 150, 190))
    p.rect((x1 + 26, y1 - 22, x1 + 40, FLOOR), (150, 150, 190))


def _thermostat(p, cx, cy, label="21°"):
    p.rr((cx - 70, cy - 90, cx + 70, cy + 90), 22, (230, 232, 246), w=5)
    p.rr((cx - 48, cy - 62, cx + 48, cy + 4), 10, (20, 30, 50), ol=None)
    p.text((cx, cy - 29), label, 40, MINT)
    p.ell((cx - 26, cy + 22, cx + 26, cy + 74), (200, 202, 226), ol=(150, 150, 190), w=4)


def _boiler(p, cx, cy):
    """wall-mounted combi boiler (kombi)"""
    p.rect((cx - 70, cy + 230, cx - 50, FLOOR - 300), (150, 150, 190))
    p.rect((cx + 50, cy + 230, cx + 70, FLOOR - 300), (150, 150, 190))
    p.rr((cx - 140, cy - 230, cx + 140, cy + 230), 26, (232, 234, 248), w=7)
    p.rr((cx - 100, cy - 170, cx + 100, cy - 90), 12, (20, 30, 50), ol=None)
    p.rr((cx - 62, cy + 40, cx + 62, cy + 150), 14, (40, 34, 70), w=5)   # flame window
    for k, xx in enumerate((-60, 0, 60)):
        p.ell((cx + xx - 20, cy - 60, cx + xx + 20, cy - 20), (190, 192, 220), ol=(140, 140, 180), w=3)
    p.rect((cx - 140, cy + 196, cx + 140, cy + 206), (200, 202, 226))


def _sofa(p, x0, x1, col=(92, 70, 150)):
    y = FLOOR
    p.rr((x0, y - 360, x1, y - 140), 40, _mix(col, NAVY0, 0.15))
    p.rr((x0 - 30, y - 230, x0 + 90, y - 40), 30, col)
    p.rr((x1 - 90, y - 230, x1 + 30, y - 40), 30, col)
    p.rr((x0 + 60, y - 190, x1 - 60, y - 60), 26, _mix(col, (255, 255, 255), 0.1))
    mid = (x0 + x1) / 2
    p.line([(mid, y - 185), (mid, y - 65)], _mix(col, NAVY0, 0.3), 5)
    p.rect((x0 + 10, y - 60, x0 + 40, y), OUT)
    p.rect((x1 - 40, y - 60, x1 - 10, y), OUT)
    p.rr((x0 + 90, y - 300, x0 + 230, y - 180), 26, CORAL)  # cushion


def _lamp(p, x, top, on=True):
    p.rect((x - 6, top + 120, x + 6, FLOOR - 10), (60, 50, 100))
    p.ell((x - 60, FLOOR - 24, x + 60, FLOOR + 4), (60, 50, 100))
    p.poly([(x - 70, top + 130), (x + 70, top + 130), (x + 45, top), (x - 45, top)], (250, 220, 150) if on else (120, 110, 160),
           ol=OUT, w=5)


def _plant(p, x, y):
    p.poly([(x - 50, y), (x + 50, y), (x + 38, y + 100), (x - 38, y + 100)], CORAL, ol=OUT, w=5)
    for a in (-60, -30, 0, 30, 60):
        r = math.radians(a - 90)
        p.ell((x + 90 * math.cos(r) - 34, y + 90 * math.sin(r) - 20 - 20, x + 90 * math.cos(r) + 34,
               y + 90 * math.sin(r) + 20 - 20), MINT, ol=OUT, w=4)


def _shelf_items(p, x0, x1, y, seed):
    rnd = random.Random(seed)
    x = x0 + 10
    cols = [CORAL, MINT, YELLOW, LILAC, (255, 140, 60), (90, 170, 255)]
    while x < x1 - 60:
        w_, h_ = rnd.randint(46, 80), rnd.randint(80, 150)
        c = rnd.choice(cols)
        p.rr((x, y - h_, x + w_, y), 8, c, w=4)
        p.rect((x + 8, y - h_ * 0.6, x + w_ - 8, y - h_ * 0.4), _mix(c, (255, 255, 255), 0.55))
        x += w_ + rnd.randint(6, 14)


# ----------------------------------------------------------------------------- [CHANGED] 3D car sprites (Blender renders)
import os as _os
CAR3D_DIR = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "assets", "cars")
CAR3D_MODELS = {"red": "sedan_red", "blue": "sedan_blue", "white": "sedan_white", "black": "sedan_black", "yellow": "hatch_yellow",
                "green": "hatch_green", "grey": "hatch_grey", "suv_white": "suv_white", "suv_black": "suv_black",
                "suv_blue": "suv_blue", "taxi": "taxi_yellow", "truck": "truck_blue"}
_NAMED = {"red": (200, 40, 50), "blue": (70, 110, 200), "white": (235, 235, 245), "black": (40, 40, 52), "yellow": (230, 200, 60),
          "green": (90, 170, 120), "grey": (120, 120, 140)}


@lru_cache(maxsize=128)
def car3d(model, view):
    """RGBA sprite of a rendered 3D car, or None when the asset pack is missing"""
    f = _os.path.join(CAR3D_DIR, f"{model}_{view}.png")
    if not _os.path.exists(f):
        return None
    im = Image.open(f).convert("RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()  # tight box (the render may carry margins)
    return im.crop(bb) if bb else im


def _model_for(col):
    name = min(_NAMED, key=lambda k: sum((_NAMED[k][i] - col[i]) ** 2 for i in range(3)))
    return CAR3D_MODELS[name]


def _paste_world(p, spr, cx, bottom, width):
    """paste a sprite into a world layer (world units → layer px)"""
    k = width * D / spr.width
    im = spr.resize((max(1, int(spr.width * k)), max(1, int(spr.height * k))), Image.LANCZOS)
    x, y = int(cx * D - im.width / 2), int(bottom * D - im.height)
    p.im.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def _car_side(p, cx, by, col=(200, 40, 50), s=1.0):
    spr = car3d(_model_for(col), "side")
    if spr is not None:  # 3D render replaces the flat drawing
        return _paste_world(p, spr, cx, by + 50 * s, 720 * s)
    _car_side_flat(p, cx, by, col, s)


def _car_side_flat(p, cx, by, col=(200, 40, 50), s=1.0):
    def q(x, y):
        return (cx + x * s, by + y * s)
    body = [q(-330, -40), q(-320, -150), q(-200, -170), q(-120, -290), q(130, -290), q(230, -170), q(330, -150), q(340, -40)]
    p.poly(body, col, ol=OUT, w=7)
    p.poly([q(-100, -270), q(0, -270), q(0, -180), q(-180, -180)], (130, 190, 240), ol=OUT, w=5)
    p.poly([q(20, -270), q(120, -270), q(200, -180), q(20, -180)], (130, 190, 240), ol=OUT, w=5)
    for wx in (-200, 200):
        p.ell((cx + (wx - 75) * s, by + (-115) * s, cx + (wx + 75) * s, by + 35 * s), (30, 28, 40), ol=OUT, w=6)
        p.ell((cx + (wx - 34) * s, by + (-74) * s, cx + (wx + 34) * s, by + (-6) * s), (170, 170, 200))
    p.rect((cx + 300 * s, by - 130 * s, cx + 336 * s, by - 100 * s), YELLOW)


def _street_lamp(p, x, top):
    p.rect((x - 9, top, x + 9, FLOOR + 40), (40, 34, 80))
    p.rect((x - 9, top, x + 90, top + 16), (40, 34, 80))
    p.rr((x + 60, top + 10, x + 130, top + 40), 10, YELLOW, ol=OUT, w=4)


def _buildings(p, base, seed, night=True):
    rnd = random.Random(seed)
    x = -20
    while x < WW:
        bw, bh = rnd.randint(150, 260), rnd.randint(500, 1000)
        p.rect((x, base - bh, x + bw, base), (30, 25, 70))
        for wy in range(base - bh + 40, base - 40, 70):
            for wx in range(x + 22, x + bw - 36, 52):
                if rnd.random() < (0.32 if night else 0.0):
                    p.rect((wx, wy, wx + 24, wy + 34), YELLOW)
                else:
                    p.rect((wx, wy, wx + 24, wy + 34), (44, 38, 92))
        x += bw + rnd.randint(8, 22)


# ----------------------------------------------------------------------------- locations
def loc_bedroom():
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p)
    _window(p, (760, 560, 1150, 1030), night=True, seed=4)
    _curtains(p, (760, 560, 1150, 1030))
    _radiator(p, (790, 1260, 1120, 1520))
    _thermostat(p, 560, 1040)
    # framed poster above bed
    p.rr((190, 640, 450, 880), 8, (88, 76, 150), w=6); p.rr((215, 665, 425, 855), 4, (52, 211, 153), ol=None)
    p.poly([(215, 855), (300, 730), (350, 800), (425, 715), (425, 855)], (30, 120, 100))
    # bed
    y = FLOOR
    p.rr((40, y - 520, 120, y), 18, (96, 66, 120))                    # headboard
    p.rr((90, y - 280, 640, y - 150), 20, (230, 228, 245))            # mattress
    p.rr((80, y - 250, 650, y - 60), 30, (124, 108, 240))             # blanket
    p.line([(140, y - 200), (600, y - 210)], (100, 86, 210), 6)
    p.rr((120, y - 360, 330, y - 250), 40, (245, 243, 252))           # pillow
    p.rect((90, y - 60, 120, y), OUT); p.rect((610, y - 60, 640, y), OUT)
    # nightstand + clock
    p.rr((660, y - 260, 770, y), 10, (96, 66, 120))
    p.rr((675, y - 330, 755, y - 262), 12, (20, 30, 50), w=4); p.text((715, y - 296), "07:00", 22, CORAL)
    p.rr((140, FLOOR + 80, 760, FLOOR + 200), 40, (60, 46, 96), ol=None)  # rug
    return im, {"_window": (760, 560, 1150, 1030), "window": (955, 795), "radiator": (955, 1390), "thermostat": (560, 1040), "corner": (200, 450),
                "bed": (360, 1420), "clock": (715, FLOOR - 296), "pillow": (225, FLOOR - 330),
                "_pillow": (230, FLOOR - 320), "_bed_end": 640, "_blanket": (300, FLOOR - 290, 655, FLOOR - 60)}, {"left": 400, "center": 650, "right": 900}


def loc_living():
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p, (42, 34, 88), (30, 24, 62), (56, 42, 80))
    _window(p, (820, 540, 1200, 1060), night=True, seed=7)
    _radiator(p, (840, 1280, 1180, 1520))
    p.rr((180, 600, 640, 880), 8, (88, 76, 150), w=6)
    p.rr((205, 625, 615, 855), 4, (34, 28, 79), ol=None)
    p.ell((260, 660, 380, 780), YELLOW); p.poly([(205, 855), (360, 720), (460, 800), (615, 690), (615, 855)], (90, 80, 170))
    p.rr((100, FLOOR + 70, 900, FLOOR + 220), 50, (80, 50, 110), ol=None)
    _sofa(p, 110, 720)
    _lamp(p, 770, 960)
    _plant(p, 1180, FLOOR - 100)
    _thermostat(p, 760, 820)
    return im, {"_window": (820, 540, 1200, 1060), "window": (1010, 800), "radiator": (1010, 1400), "sofa": (420, 1400), "thermostat": (760, 820),
                "corner": (200, 470), "tv": (410, 740), "_tv": (205, 625, 615, 855)}, {"left": 380, "center": 650, "right": 950}


def loc_hallway():
    """[CHANGED] entrance hall: coat rack (portmanto) with coat + cap, shoe cabinet, mirror, front door"""
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p, (46, 38, 94), (32, 26, 68), (58, 44, 82))
    # front door (right)
    p.rr((820, 760, 1160, FLOOR + 6), 10, (74, 52, 96), w=7)
    p.rr((860, 810, 1120, 1170), 8, (86, 62, 112), ol=(60, 42, 82), w=4)
    p.rr((860, 1220, 1120, FLOOR - 40), 8, (86, 62, 112), ol=(60, 42, 82), w=4)
    p.ell((1100, 1210, 1130, 1240), YELLOW, ol=OUT, w=4)  # knob
    p.ell((978, 900, 1002, 924), (30, 26, 60), ol=OUT, w=3)  # peephole
    p.rr((1060, 1300, 1090, 1360), 6, (200, 190, 230), ol=OUT, w=3)  # key slot
    # door mat
    p.rr((800, FLOOR + 30, 1180, FLOOR + 110), 20, (120, 60, 70), ol=None)
    # coat rack (left)
    p.rect((228, 700, 252, FLOOR), (96, 66, 50), ol=OUT, w=5)
    p.poly([(240, FLOOR - 60), (140, FLOOR + 10), (340, FLOOR + 10)], (96, 66, 50), ol=OUT, w=5)
    for hx, hy, d in ((240, 720, -1), (240, 720, 1), (240, 800, -1), (240, 800, 1)):
        p.line([(hx, hy), (hx + 60 * d, hy - 40)], OUT, 12); p.line([(hx, hy), (hx + 60 * d, hy - 40)], (150, 110, 80), 6)
    # hanging coat (tan) + cap
    p.poly([(300, 760), (360, 760), (400, 1180), (260, 1180)], (176, 122, 72), ol=OUT, w=6)
    p.line([(330, 770), (330, 1170)], (140, 94, 54), 4)
    for by in (850, 930, 1010):
        p.ell((316, by, 330, by + 14), (90, 60, 40))
    p.ell((150, 650, 230, 700), (230, 79, 94), ol=OUT, w=5); p.rect((150, 676, 232, 700), (230, 79, 94))  # cap
    # shoe cabinet + mirror
    p.rr((430, 1360, 760, FLOOR), 10, (70, 58, 120), w=6)
    p.line([(595, 1370), (595, FLOOR - 10)], OUT, 4)
    p.ell((565, 1470, 585, 1490), YELLOW); p.ell((605, 1470, 625, 1490), YELLOW)
    p.rr((470, 820, 720, 1260), 120, (150, 170, 230), w=7)
    p.line([(520, 900), (600, 860)], (220, 230, 255), 8); p.line([(510, 960), (640, 890)], (220, 230, 255), 5)
    # wall lamp
    p.rr((760, 640, 800, 700), 8, (60, 50, 100), w=4)
    p.poly([(740, 700), (820, 700), (800, 760), (760, 760)], (255, 222, 140), ol=OUT, w=4)
    _glow(im, 780, 740, 200, (255, 210, 120), 50)
    return im, {"rack": (300, 980), "coat": (330, 960), "door": (990, 1200), "mirror": (595, 1040), "cabinet": (595, 1460)}, \
        {"left": 380, "center": 650, "right": 950}


def loc_site_night():
    """[CHANGED] Uskumruköy-style night: villa-site wall with gate + CCTV camera, street lamp, the woods right behind"""
    im = _canvas((10, 10, 34), (26, 22, 64)); p = Pen(im)
    rnd = random.Random(21)
    for _ in range(40):  # stars
        x, y = rnd.uniform(0, WW), rnd.uniform(40, 700)
        p.ell((x - 2.5, y - 2.5, x + 2.5, y + 2.5), (200, 195, 255))
    p.ell((1010, 210, 1110, 310), (250, 240, 200))  # moon
    # far woods: three layers of tree clumps, darker in front
    for layer, (col, y0, yb) in enumerate((((30, 34, 70), 560, 1180), ((22, 30, 52), 700, 1260), ((16, 24, 40), 860, 1330))):
        x = -60
        while x < WW + 80:
            rw = rnd.uniform(70, 140)
            top = y0 + rnd.uniform(-60, 80)
            p.ell((x - rw, top, x + rw, yb), col)
            p.ell((x - rw * 0.7, top - rw * 0.4, x + rw * 0.6, top + rw), col)
            x += rw * rnd.uniform(0.9, 1.4)
    # site wall (left two thirds) with gate
    p.rect((0, 1150, 820, 1500), (120, 112, 140), ol=OUT, w=6)
    for x in range(0, 820, 90):
        p.line([(x, 1150), (x, 1500)], (104, 96, 124), 4)
    p.rect((0, 1130, 830, 1160), (150, 142, 170), ol=OUT, w=5)  # coping
    p.rr((300, 1180, 520, 1500), 6, (58, 52, 86), w=6)  # gate
    for x in range(320, 520, 30):
        p.line([(x, 1190), (x, 1495)], (90, 84, 120), 6)
    p.rr((330, 1050, 490, 1110), 10, (40, 36, 70), w=5); p.text((410, 1080), "SİTE", 30, (220, 214, 240))
    # CCTV camera on the wall + red LED
    p.rect((700, 1080, 712, 1130), (70, 66, 96), ol=OUT, w=3)
    p.poly([(650, 1060), (730, 1050), (738, 1088), (652, 1096)], (210, 206, 226), ol=OUT, w=4)
    p.ell((646, 1068, 664, 1086), (30, 30, 50))
    p.ell((720, 1060, 732, 1072), (255, 60, 70))
    # street lamp with a pool of light
    p.rect((1000, 760, 1018, FLOOR), (60, 56, 90), ol=OUT, w=4)
    p.poly([(960, 760), (1060, 760), (1040, 800), (980, 800)], (60, 56, 90), ol=OUT, w=4)
    p.rect((985, 800, 1035, 812), (255, 226, 150))
    _glow(im, 1010, 820, 320, (255, 214, 140), 55)
    # road + curb
    p.rect((0, 1500, WW, FLOOR), (70, 64, 96))
    p.rect((0, FLOOR, WW, WH), (44, 40, 66))
    for x in range(40, WW, 240):
        p.rect((x, FLOOR + 160, x + 120, FLOOR + 180), (200, 196, 120))
    _glow(im, 1010, FLOOR + 40, 360, (255, 214, 140), 40)
    return im, {"wall": (410, 1300), "camera": (690, 1080), "lamp": (1010, 900), "trees": (1100, 1100), "gate": (410, 1340),
                "_eyes": (930, 1190)}, {"left": 380, "center": 650, "right": 950}


def loc_kitchen():
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p, (40, 40, 92), (28, 28, 66), (40, 36, 74), planks=False)
    for y in range(FLOOR, WH, 110):  # floor tiles
        for x in range(((y - FLOOR) // 110 % 2) * 55, WW, 110):
            p.rect((x, y, x + 106, y + 106), (48, 44, 86))
    for y in range(1010, 1310, 60):  # backsplash
        for x in range(90, WW, 80):
            p.rr((x + 2, y + 2, x + 78, y + 58), 4, (64, 70, 130), ol=(52, 56, 110), w=2)
    p.rr((100, 470, 660, 900), 12, (70, 56, 120), w=6)  # upper cabinets
    for x in (100, 380):
        p.rr((x + 16, 486, x + 264, 884), 10, (84, 68, 140), ol=(56, 44, 100), w=4)
        p.rect((x + 230, 650, x + 242, 720), YELLOW)
    _boiler(p, 960, 760)
    # counter + lower cabinets
    p.rr((90, 1300, WW, 1360), 8, (190, 190, 220), w=5)
    p.rect((90, 1360, WW, FLOOR), (70, 56, 120))
    for x in range(110, WW - 100, 260):
        p.rr((x, 1390, x + 240, FLOOR - 20), 10, (84, 68, 140), ol=(56, 44, 100), w=4)
        p.rect((x + 100, 1420, x + 140, 1432), YELLOW)
    # stove + pot
    p.rr((180, 1270, 520, 1310), 6, (40, 36, 70), ol=OUT, w=4)
    p.rr((250, 1150, 450, 1280), 20, (170, 172, 200), w=6)
    p.rect((220, 1170, 250, 1190), (170, 172, 200)); p.rect((450, 1170, 480, 1190), (170, 172, 200))
    p.rr((240, 1130, 460, 1160), 10, (140, 142, 180), w=5)
    return im, {"kombi": (960, 760), "stove": (350, 1200), "counter": (650, 1300)}, {"left": 380, "center": 650, "right": 900}


def loc_bathroom():
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p, (30, 52, 96), (22, 38, 74), (36, 50, 84), planks=False)
    for y in range(400, FLOOR, 90):
        for x in range(90, WW, 90):
            p.rect((x + 2, y + 2, x + 88, y + 88), (34, 62, 110))
    for y in range(FLOOR, WH, 100):
        for x in range(0, WW, 100):
            p.rect((x + 2, y + 2, x + 98, y + 98), (40, 52, 90))
    p.rr((720, 560, 1120, 1020), 30, (170, 210, 240), ol=(200, 200, 230), w=10)  # mirror
    p.line([(780, 640), (860, 580)], (230, 245, 255), 10); p.line([(790, 700), (920, 590)], (230, 245, 255), 6)
    p.rr((700, 1180, 1140, 1260), 20, (235, 236, 250), w=6)  # sink
    p.rect((880, 1260, 960, FLOOR), (210, 212, 236))
    p.rr((900, 1110, 920, 1180), 6, (180, 182, 210), w=3); p.rr((870, 1100, 960, 1120), 6, (180, 182, 210), w=3)
    p.rect((120, 420, 140, FLOOR), (180, 182, 210))  # shower rail
    p.rect((120, 420, 560, 440), (180, 182, 210))
    p.poly([(140, 440), (520, 440), (540, FLOOR - 60), (130, FLOOR - 60)], (52, 211, 153))
    for k in range(1, 6):
        p.line([(140 + k * 66, 450), (140 + k * 70, FLOOR - 70)], (30, 150, 110), 6)
    p.rr((1150, 1100, 1230, 1400), 12, CORAL, w=5)  # towel
    return im, {"mirror": (920, 790), "sink": (920, 1220), "shower": (330, 1000)}, {"left": 400, "center": 650, "right": 920}


def loc_parking():
    im = _canvas((10, 10, 34), (40, 32, 92)); p = Pen(im)
    rnd = random.Random(11)
    for _ in range(50):
        x, y = rnd.uniform(0, WW), rnd.uniform(0, 700)
        p.ell((x - 3, y - 3, x + 3, y + 3), (190, 185, 250))
    p.ell((980, 230, 1100, 350), (250, 240, 200))
    _buildings(p, 1250, 21)
    p.rect((0, 1250, WW, FLOOR), (36, 30, 70))  # wall of the car park
    p.rect((0, FLOOR, WW, WH), (34, 32, 52))
    for x in range(-100, WW, 330):
        p.poly([(x, FLOOR + 40), (x + 30, FLOOR + 40), (x - 60, WH), (x - 100, WH)], (220, 220, 235))
    _street_lamp(p, 160, 760)
    _glow(im, 260, 800, 260, YELLOW, 55)
    p = Pen(im)
    _car_side(p, 760, FLOOR + 120, (200, 40, 50), 1.0)
    _car_side(p, -150, FLOOR + 40, (70, 110, 200), 0.85)
    return im, {"car": (760, FLOOR - 40), "lamp": (220, 820)}, {"left": 300, "center": 600, "right": 1000}


def loc_street():
    im = _canvas((14, 12, 40), (52, 40, 110)); p = Pen(im)
    _buildings(p, 1100, 5)
    # shop fronts
    for k, (x0, col, name) in enumerate(((60, CORAL, "MARKET"), (690, MINT, "KAFE"))):
        p.rect((x0, 1000, x0 + 560, FLOOR), (44, 36, 92))
        p.rr((x0 + 30, 1040, x0 + 530, 1130), 10, (20, 18, 46), w=5); p.text((x0 + 280, 1086), name, 56, col)
        for s in range(8):
            p.poly([(x0 + s * 70, 1140), (x0 + s * 70 + 70, 1140), (x0 + s * 70 + 70, 1230), (x0 + s * 70, 1230)],
                   col if s % 2 == 0 else (240, 240, 250))
        p.rr((x0 + 40, 1260, x0 + 300, FLOOR - 20), 8, (250, 220, 150), w=6)
        p.rr((x0 + 340, 1260, x0 + 520, FLOOR), 8, (60, 50, 110), w=6)
    _glow(im, 330, 1400, 280, YELLOW, 40)
    p = Pen(im)
    p.rect((0, FLOOR, WW, FLOOR + 160), (70, 64, 110))   # sidewalk
    for x in range(0, WW, 140):
        p.line([(x, FLOOR), (x - 20, FLOOR + 160)], (56, 50, 92), 4)
    p.rect((0, FLOOR + 160, WW, WH), (30, 28, 46))
    for x in range(40, WW, 260):
        p.rect((x, FLOOR + 420, x + 150, FLOOR + 440), (220, 220, 235))
    _street_lamp(p, 640, 700)
    return im, {"_traffic": [{"kind": "side", "a": (-500, 2120, 520), "b": (1800, 2120, 520), "period": 5.0, "n": 1}],
                "shop": (340, 1300), "cafe": (970, 1300), "road": (650, 1900)}, {"left": 380, "center": 650, "right": 950}


def loc_gym():
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p, (34, 30, 64), (24, 20, 48), (30, 30, 40), planks=False)
    for y in range(FLOOR, WH, 140):
        for x in range(0, WW, 140):
            p.rect((x + 3, y + 3, x + 137, y + 137), (36, 36, 50))
    p.rr((100, 520, 1240, 1180), 6, (70, 90, 150), ol=(110, 110, 170), w=10)  # mirror wall
    for k in range(4):
        p.line([(220 + k * 280, 560), (340 + k * 280, 1140)], (110, 130, 190), 8)
    p.rr((520, 420, 820, 500), 10, CORAL, w=5); p.text((670, 460), "GYM", 50, (255, 255, 255))
    p.rect((160, 1240, 1180, 1270), (90, 90, 120))  # dumbbell rack
    p.rect((160, 1400, 1180, 1430), (90, 90, 120))
    for x in (180, 1150):
        p.rect((x, 1240, x + 20, FLOOR), (70, 70, 100))
    for k in range(9):
        x = 230 + k * 105
        for yy in (1240, 1400):
            p.rr((x - 40, yy - 70, x - 18, yy - 4), 8, (40, 40, 56), w=3)
            p.rr((x + 18, yy - 70, x + 40, yy - 4), 8, (40, 40, 56), w=3)
            p.rect((x - 20, yy - 44, x + 20, yy - 30), (160, 160, 190))
    return im, {"rack": (650, 1330), "mirror": (650, 850)}, {"left": 380, "center": 650, "right": 950}


def loc_bank():
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p, (36, 40, 90), (26, 28, 64), (50, 50, 84), planks=False)
    for y in range(FLOOR, WH, 120):
        for x in range(((y - FLOOR) // 120 % 2) * 60, WW, 120):
            p.rect((x + 2, y + 2, x + 118, y + 118), (58, 58, 96))
    p.rr((240, 440, 820, 560), 14, (20, 18, 46), w=6); p.text((530, 500), "BANKA", 64, MINT)
    p.rr((90, 1180, 860, FLOOR), 10, (80, 66, 130), w=6)          # counter
    p.rr((90, 1150, 860, 1200), 8, (200, 200, 225), w=5)
    p.rect((90, 700, 860, 1150), (120, 160, 210, 255)); p.rect((90, 700, 860, 1150), (110, 150, 200))
    for x in (90, 345, 600, 860):
        p.rect((x - 8, 700, x + 8, 1150), (200, 200, 225))
    p.rr((180, 1000, 300, 1150), 30, (90, 70, 140), ol=None)  # teller silhouette
    p.ell((200, 900, 280, 990), (90, 70, 140))
    p.rr((960, 860, 1220, FLOOR), 20, (70, 76, 130), w=7)        # ATM
    p.rr((1000, 920, 1180, 1080), 10, (40, 200, 170), w=5)
    p.text((1090, 1000), "ATM", 44, (16, 40, 50))
    p.rr((1010, 1120, 1170, 1240), 8, (40, 44, 80), w=4)
    p.rect((1030, 1270, 1150, 1284), OUT)
    for x in (200, 520, 840):
        p.rect((x - 8, FLOOR - 230, x + 8, FLOOR + 40), (200, 180, 120))
        p.ell((x - 18, FLOOR - 250, x + 18, FLOOR - 214), (230, 210, 140))
    p.line([(208, FLOOR - 210), (512, FLOOR - 210)], CORAL, 10); p.line([(528, FLOOR - 210), (832, FLOOR - 210)], CORAL, 10)
    return im, {"atm": (1090, 1000), "counter": (475, 1000), "sign": (530, 500)}, {"left": 380, "center": 650, "right": 820}


def loc_market():
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p, (40, 38, 84), (30, 28, 62), (60, 60, 90), planks=False)
    for y in range(FLOOR, WH, 110):
        for x in range(0, WW, 110):
            p.rect((x + 2, y + 2, x + 108, y + 108), (70, 70, 104) if (x // 110 + y // 110) % 2 else (64, 64, 98))
    for x0, x1 in ((100, 620), (700, 1220)):
        p.rect((x0, 500, x1, FLOOR), (60, 50, 104))
        for y in (720, 960, 1200, 1440):
            p.rect((x0, y, x1, y + 20), (190, 190, 220))
            _shelf_items(p, x0, x1, y, int(y + x0))
            for k in range(3):
                tx = x0 + 40 + k * 170
                p.rr((tx, y + 24, tx + 80, y + 60), 4, YELLOW, w=2)
    p.rr((420, 400, 880, 480), 10, CORAL, w=5); p.text((650, 440), "MARKET", 48, (255, 255, 255))
    return im, {"shelf": (360, 960), "price": (460, 1240)}, {"left": 650, "center": 650, "right": 650}


# ----------------------------------------------------------------------------- [CHANGED] car pack
def _road_persp(p, hy, vx=650, top_w=80, col=(44, 42, 62), lines=True, lanes=3):
    """road from the horizon (hy) to the bottom edge, vanishing at vx"""
    p.poly([(vx - top_w / 2, hy), (vx + top_w / 2, hy), (WW + 500, WH), (-500, WH)], col)
    if lines:
        for k in range(1, lanes):
            fx = k / lanes
            x_top = vx - top_w / 2 + top_w * fx
            x_bot = -500 + (WW + 1000) * fx
            for i in range(12):
                a, b = (i / 12) ** 1.8, ((i + 0.5) / 12) ** 1.8
                p.poly([(x_top + (x_bot - x_top) * a - 3 - 10 * a, hy + (WH - hy) * a),
                        (x_top + (x_bot - x_top) * a + 3 + 10 * a, hy + (WH - hy) * a),
                        (x_top + (x_bot - x_top) * b + 3 + 10 * b, hy + (WH - hy) * b),
                        (x_top + (x_bot - x_top) * b - 3 - 10 * b, hy + (WH - hy) * b)], (230, 230, 240))
    for side in (-1, 1):  # edge lines
        p.line([(vx + side * top_w / 2, hy), (650 + side * (WW / 2 + 500), WH)], (240, 200, 80), 6)


def _car_rear(p, cx, by, w, col=(70, 110, 200), lights=True):
    """small car seen from behind (for perspective roads)"""
    spr = car3d(_model_for(col), "rear")
    if spr is not None:
        return _paste_world(p, spr, cx, by + w * 0.12, w * 1.12)
    _car_rear_flat(p, cx, by, w, col, lights)


def _car_rear_flat(p, cx, by, w, col=(70, 110, 200), lights=True):
    h = w * 0.62
    p.rr((cx - w / 2, by - h, cx + w / 2, by), w * 0.12, col, w=max(3, w * 0.03))
    p.rr((cx - w * 0.36, by - h * 1.35, cx + w * 0.36, by - h * 0.8), w * 0.1, _mix(col, NAVY0, 0.25), w=max(3, w * 0.03))
    p.rr((cx - w * 0.3, by - h * 1.25, cx + w * 0.3, by - h * 0.9), w * 0.06, (130, 190, 240), ol=None)
    if lights:
        for sx in (-1, 1):
            p.rr((cx + sx * w * 0.42 - w * 0.07, by - h * 0.7, cx + sx * w * 0.42 + w * 0.07, by - h * 0.5), 6, CORAL, ol=None)
    p.rr((cx - w * 0.16, by - h * 0.42, cx + w * 0.16, by - h * 0.24), 4, (230, 230, 240), ol=None)
    for sx in (-1, 1):
        p.rect((cx + sx * w * 0.36 - w * 0.08, by - 4, cx + sx * w * 0.36 + w * 0.08, by + h * 0.18), OUT)


def loc_car_interior():
    """Avel at the wheel, seen through the windshield; fg = dashboard + wheel + pillars (Avel sits behind it)"""
    im = _canvas((26, 22, 58), (18, 15, 40)); p = Pen(im)
    # cabin behind Avel: seat backs, rear window with the night road
    p.rr((180, 560, 1120, 1150), 90, (40, 34, 80), ol=None)
    p.rr((260, 620, 1040, 980), 60, (24, 22, 56), ol=None)
    rnd = random.Random(8)
    for _ in range(14):
        x, y = rnd.uniform(300, 1000), rnd.uniform(660, 940)
        p.ell((x - 4, y - 4, x + 4, y + 4), YELLOW)
    p.rr((260, 930, 680, 1700), 80, (88, 60, 120))      # driver seat back (behind Avel)
    p.rr((370, 790, 570, 930), 44, (100, 70, 136))       # headrest
    p.rr((740, 960, 1100, 1700), 80, (80, 56, 112))      # passenger seat
    p.rr((820, 830, 1020, 960), 44, (92, 64, 128))
    fg = Image.new("RGBA", im.size, (0, 0, 0, 0)); f = Pen(fg)
    f.poly([(0, 0), (WW, 0), (WW, 420), (1180, 470), (120, 470), (0, 420)], (14, 12, 34))      # roof
    f.poly([(0, 380), (130, 470), (40, 1500), (0, 1500)], (14, 12, 34))                         # A-pillars
    f.poly([(WW, 380), (1170, 470), (1260, 1500), (WW, 1500)], (14, 12, 34))
    f.rr((560, 470, 740, 540), 14, (30, 28, 50), ol=None); f.rect((640, 430, 660, 480), (30, 28, 50))  # mirror
    f.poly([(0, 1450), (WW, 1450), (WW, WH), (0, WH)], (36, 30, 64))                            # dashboard
    f.poly([(0, 1400), (WW, 1400), (WW, 1490), (0, 1490)], (52, 44, 92))
    f.rr((780, 1520, 1080, 1620), 18, (20, 30, 50), w=5); f.text((930, 1570), "88 km/s", 34, MINT)  # dash screen
    f.rr((180, 1880, 1120, 2300), 40, (28, 24, 52), ol=None)                                     # hood edge glow
    # steering wheel in front of Avel's chest
    cx, cy = 470, 1400
    f.ell((cx - 230, cy - 170, cx + 230, cy + 170), None, ol=(24, 22, 40), w=40)
    f.rr((cx - 70, cy - 40, cx + 70, cy + 70), 26, (24, 22, 40), ol=None)
    f.rect((cx - 230, cy + 10, cx - 60, cy + 40), (24, 22, 40)); f.rect((cx + 60, cy + 10, cx + 230, cy + 40), (24, 22, 40))
    # glass reflection streaks over everything
    f.poly([(220, 470), (330, 470), (120, 1380), (40, 1380)], (255, 255, 255, 18))
    f.poly([(900, 470), (960, 470), (820, 1380), (770, 1380)], (255, 255, 255, 14))
    _glow(im, 470, 1250, 330, MINT, 30)  # dashboard light on Avel
    return im, {"wheel": (470, 1400), "dash": (930, 1570), "mirror": (650, 505), "rear": (650, 800)}, \
        {"left": 470, "center": 470, "right": 870}, fg


def loc_tollbooth():
    """motorway toll plaza at night: canopy, HGS lane signs, booth, barrier, camera pole"""
    im = _canvas((10, 10, 34), (40, 32, 92)); p = Pen(im)
    rnd = random.Random(31)
    for _ in range(40):
        x, y = rnd.uniform(0, WW), rnd.uniform(0, 520)
        p.ell((x - 3, y - 3, x + 3, y + 3), (190, 185, 250))
    p.rect((0, 1150, WW, FLOOR), (30, 26, 64))
    _road_persp(p, 1150, top_w=900, col=(46, 44, 64), lanes=4)
    # canopy
    p.rect((-20, 560, WW + 20, 700), (210, 212, 236)); p.rect((-20, 700, WW + 20, 730), (150, 150, 190))
    for k, x in enumerate((180, 500, 820, 1140)):
        p.rr((x - 110, 600, x + 110, 680), 10, MINT if k % 2 == 0 else (40, 120, 220), w=5)
        p.text((x, 641), "HGS" if k % 2 == 0 else "HGS · OGS", 40 if k % 2 == 0 else 30, (255, 255, 255))
        p.rect((x - 8, 730, x + 8, 1180), (150, 150, 190))
    _glow(im, 650, 760, 520, (255, 240, 200), 45)
    p = Pen(im)
    # booth + barrier in the centre lane
    p.rr((560, 900, 760, 1230), 16, (200, 202, 226), w=6)
    p.rr((585, 940, 735, 1050), 8, (120, 170, 220), ol=None)
    p.ell((620, 1080, 660, 1120), CORAL); p.ell((680, 1080, 720, 1120), MINT)
    p.rr((760, 1150, 790, 1240), 6, (200, 202, 226), w=4)
    for k in range(6):  # red/white boom
        p.rect((790 + k * 60, 1160, 850 + k * 60, 1180), CORAL if k % 2 == 0 else (245, 245, 250))
    # camera pole + reader
    p.rect((1180, 700, 1196, 1250), (150, 150, 190)); p.rr((1110, 760, 1190, 810), 10, (30, 30, 50), w=4)
    p.ell((1112, 772, 1138, 798), (90, 200, 255))
    _car_side(p, 430, FLOOR + 130, (200, 40, 50), 0.95)
    return im, {"_traffic": [{"kind": "rear", "a": (1000, 2300, 416), "b": (980, 1170, 70), "period": 5.5, "n": 2, "curve": 0.8}],
                "booth": (660, 1060), "barrier": (930, 1170), "camera": (1150, 785), "sign": (500, 640),
                "car": (430, FLOOR - 30)}, {"left": 230, "center": 650, "right": 1000}


def loc_gas_station():
    im = _canvas((12, 12, 36), (44, 36, 96)); p = Pen(im)
    _buildings(p, 1100, 44)
    p.rect((0, 1100, WW, FLOOR), (34, 30, 66))
    p.rect((0, FLOOR, WW, WH), (54, 52, 74))
    for x in range(-100, WW, 260):
        p.rect((x, FLOOR + 220, x + 160, FLOOR + 240), (220, 220, 235))
    p.rect((-20, 520, WW + 20, 640), (245, 245, 250)); p.rect((-20, 640, WW + 20, 670), CORAL)   # canopy
    _glow(im, 650, 700, 600, (255, 250, 230), 50)
    p = Pen(im)
    for x in (250, 1050):
        p.rect((x - 20, 670, x + 20, FLOOR), (200, 200, 220))
    for x in (420, 880):  # pumps
        p.rr((x - 90, 1050, x + 90, FLOOR), 16, (235, 236, 248), w=6)
        p.rr((x - 60, 1090, x + 60, 1200), 8, (20, 30, 50), w=4)
        p.text((x, 1130), "₺ ---", 30, MINT); p.text((x, 1170), "LT ---", 26, YELLOW)
        p.rect((x - 90, 1260, x + 90, 1290), CORAL)
        p.line([(x + 90, 1300), (x + 140, 1380), (x + 120, 1500)], OUT, 10)
        p.rr((x + 100, 1490, x + 150, 1560), 8, (60, 60, 80), w=4)
    p.rr((1080, 760, 1260, 1060), 14, (20, 18, 46), w=6)  # price board (no real numbers)
    for k, (lab, col) in enumerate((("BENZİN", YELLOW), ("MOTORİN", MINT), ("LPG", LILAC))):
        p.text((1170, 810 + k * 90), lab, 32, col)
    _car_side(p, 660, FLOOR + 170, (70, 110, 200), 0.9)
    return im, {"pump": (420, 1200), "board": (1170, 900), "nozzle": (530, 1520), "car": (660, FLOOR)}, \
        {"left": 260, "center": 650, "right": 1100}


def loc_garage():
    """car service / oto sanayi: lift with a raised car, tyre stack, tool wall"""
    im = _canvas((0, 0, 0), (0, 0, 0)); p = Pen(im)
    _room(p, (48, 44, 70), (34, 30, 54), (52, 52, 66), planks=False)
    for y in range(FLOOR, WH, 150):
        p.line([(0, y), (WW, y)], (44, 44, 58), 4)
    p.rr((120, 470, 640, 900), 10, (70, 64, 100), w=6)   # tool wall
    for k in range(6):
        x = 170 + k * 80
        p.rect((x, 520, x + 14, 640 + (k % 3) * 30), (190, 190, 210)); p.ell((x - 14, 500, x + 28, 540), (190, 190, 210))
    for k in range(4):
        p.rr((170 + k * 115, 720, 250 + k * 115, 860), 8, CORAL if k % 2 else YELLOW, w=4)
    p.rr((700, 430, 1220, 540), 10, (20, 18, 46), w=6); p.text((960, 486), "OTO SERVİS", 50, YELLOW)
    # lift + raised car
    for x in (700, 1180):
        p.rect((x - 18, 900, x + 18, FLOOR), (240, 180, 40)); p.rect((x - 40, FLOOR - 20, x + 40, FLOOR), (200, 140, 30))
    p.rect((680, 1060, 1200, 1090), (240, 180, 40))
    _car_side(p, 930, 1060, (200, 40, 50), 0.68)
    for k in range(4):  # tyre stack
        y = FLOOR - 60 - k * 92
        p.ell((80, y - 40, 300, y + 52), (30, 28, 40), ol=OUT, w=6); p.ell((150, y - 10, 230, y + 22), (70, 70, 90))
    p.rr((420, FLOOR - 200, 560, FLOOR), 10, CORAL, w=5)  # tool cart
    p.rect((440, FLOOR - 150, 540, FLOOR - 140), OUT); p.rect((440, FLOOR - 90, 540, FLOOR - 80), OUT)
    return im, {"car": (940, 960), "lift": (940, 1080), "tires": (190, FLOOR - 200), "tools": (380, 680)}, \
        {"left": 360, "center": 650, "right": 1000}


def loc_intersection():
    im = _canvas((60, 90, 170), (150, 180, 230)); p = Pen(im)
    _buildings(p, 1180, 77, night=False)
    p.rect((0, 1180, WW, 1290), (90, 86, 120))   # far sidewalk
    p.rect((0, 1290, WW, WH), (52, 50, 70))
    for k in range(9):  # zebra crossing
        y = 1700 + k * 0
        x = 40 + k * 140
        p.rect((x, 1700, x + 90, 1900), (235, 235, 245))
    p.rect((0, 1500, WW, 1514), (240, 200, 80))
    # traffic light
    p.rect((1080, 760, 1100, 1700), (40, 38, 60))
    p.rr((1020, 680, 1160, 1010), 20, (30, 28, 46), w=6)
    for k, col in enumerate(((255, 60, 60), (90, 70, 40), (40, 70, 50))):
        p.ell((1050, 700 + k * 100, 1130, 780 + k * 100), col, ol=OUT, w=4)
    _glow(im, 1090, 740, 120, (255, 60, 60), 90)
    p = Pen(im)
    _car_side(p, 470, 1640, (200, 40, 50), 0.9)
    _car_rear(p, 1000, 1360, 140, (230, 200, 60))
    return im, {"_traffic": [{"kind": "side", "a": (1700, 1420, 260), "b": (-400, 1420, 260), "period": 6.0, "n": 2, "flip": True}],
                "light": (1090, 840), "crossing": (650, 1800), "car": (470, 1500)}, {"left": 300, "center": 650, "right": 980}


def loc_highway():
    im = _canvas((8, 8, 30), (46, 34, 100)); p = Pen(im)
    rnd = random.Random(12)
    for _ in range(60):
        x, y = rnd.uniform(0, WW), rnd.uniform(0, 900)
        p.ell((x - 3, y - 3, x + 3, y + 3), (190, 185, 250))
    p.ell((180, 220, 300, 340), (250, 240, 200))
    for k in range(7):  # hills
        p.ell((k * 240 - 200, 960, k * 240 + 260, 1260), (26, 22, 60))
    _road_persp(p, 1100, top_w=40, col=(40, 38, 58), lanes=3)
    for side in (-1, 1):  # guard rails
        p.line([(650 + side * 30, 1100), (650 + side * 900, WH)], (180, 180, 200), 16)
        for i in range(10):
            a = (i / 10) ** 1.6
            x = 650 + side * (30 + 870 * a); y = 1100 + 1200 * a
            p.rect((x - 4 - 6 * a, y, x + 4 + 6 * a, y + 30 + 80 * a), (150, 150, 180))
    p.rr((820, 760, 1180, 900), 12, (30, 110, 70), w=6)   # green motorway sign
    p.text((1000, 812), "ÇIKIŞ 2 km", 40, (255, 255, 255)); p.text((1000, 860), "→", 40, (255, 255, 255))
    p.rect((990, 900, 1010, 1130), (150, 150, 180))
    _car_rear(p, 560, 1500, 300, (200, 40, 50))
    _car_rear(p, 760, 1220, 90, (70, 110, 200))
    _glow(im, 560, 1330, 200, CORAL, 40)
    return im, {"_traffic": [{"kind": "rear", "a": (380, 2400, 528), "b": (636, 1105, 12), "period": 6.0, "n": 2, "curve": 0.5},
                             {"kind": "rear", "a": (940, 2400, 528), "b": (664, 1105, 12), "period": 7.5, "n": 2, "curve": 0.75, "seed": 3}],
                "car": (560, 1350), "sign": (1000, 830), "road": (650, 1600)}, {"left": 350, "center": 650, "right": 950}



# ----------------------------------------------------------------------------- [CHANGED] living world: traffic
@lru_cache(maxsize=32)
def _car_sprite(kind, col):
    """one car sprite, drawn once at 1/D scale-free size; kind rear | side"""
    spr = car3d(_model_for(col), "side" if kind == "side" else "rear")
    if spr is not None:  # [CHANGED] 3D renders when the asset pack is installed
        return spr
    if kind == "side":
        im = Image.new("RGBA", (int(720 * D), int(360 * D)), (0, 0, 0, 0))
        _car_side(Pen(im), 360, 300, col, 1.0)
    else:
        im = Image.new("RGBA", (int(340 * D), int(300 * D)), (0, 0, 0, 0))
        _car_rear(Pen(im), 170, 250, 300, col)
    return im


TRAFFIC_COLS = [(200, 40, 50), (70, 110, 200), (235, 235, 245), (40, 40, 52), (230, 200, 60), (90, 170, 120)]


def _traffic(cv, v, t, lanes):
    """lanes: [{"kind": rear|side, "a": (x, y, w), "b": (x, y, w), "period": s, "n": cars, "seed": k}] in world units"""
    items = []
    for li, ln in enumerate(lanes):
        for k in range(ln.get("n", 2)):
            q = (t / ln.get("period", 6.0) + k / ln.get("n", 2) + 0.37 * li) % 1.0
            qq = q ** ln.get("curve", 1.0)
            (ax, ay, aw), (bx, by, bw) = ln["a"], ln["b"]
            x, y, w_ = ax + (bx - ax) * qq, ay + (by - ay) * qq, aw + (bw - aw) * qq
            col = TRAFFIC_COLS[(k * 3 + li + ln.get("seed", 0)) % len(TRAFFIC_COLS)]
            items.append((y, x, w_, ln["kind"], col, ln.get("flip", False)))
    for y, x, w_, kind, col, flip in sorted(items):  # far (small y) first
        spr = _car_sprite(kind, col)
        sw = w_ * v.z
        if sw < 6:
            continue
        sh = sw * spr.height / spr.width
        im = spr.resize((max(1, int(sw)), max(1, int(sh))), Image.BILINEAR)
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        sx, sy = v.to(x, y)
        cv.alpha_composite(im, (int(sx - sw / 2), int(sy - sh))) if 0 <= sx - sw / 2 and sx + sw / 2 <= W and 0 <= sy - sh and sy <= H \
            else _paste_clip(cv, im, int(sx - sw / 2), int(sy - sh))


def _paste_clip(cv, im, x, y):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + im.width), min(H, y + im.height)
    if x1 <= x0 or y1 <= y0:
        return
    cv.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))


def loc_tollbooth_wide():
    """toll plaza from high up (dusk): road runs into the distance, canopy across it, cars flow through the lanes"""
    im = _canvas((70, 62, 150), (200, 170, 210)); p = Pen(im)
    rnd0 = random.Random(61)
    x = -20
    while x < WW:  # low distant skyline
        bw, bh = rnd0.randint(60, 140), rnd0.randint(60, 230)
        p.rect((x, 720 - bh, x + bw, 720), (96, 84, 160))
        x += bw + rnd0.randint(4, 30)
    _glow(im, 900, 560, 260, (255, 200, 150), 60)
    p = Pen(im)
    p.rect((0, 700, WW, WH), (92, 120, 110))               # verge (muted green)
    rnd = random.Random(4)
    for _ in range(26):                                     # trees
        x = rnd.choice([rnd.uniform(-40, 230), rnd.uniform(1070, 1340)])
        y = rnd.uniform(760, 2200)
        r = 30 + 60 * (y - 700) / 1600
        p.rect((x - r * 0.12, y, x + r * 0.12, y + r * 0.9), (80, 60, 50))
        p.ell((x - r, y - r * 1.2, x + r, y + r * 0.4), (60, 140, 90), ol=OUT, w=3)
    p.poly([(520, 700), (780, 700), (1240, WH), (60, WH)], (66, 64, 84))   # road
    for k in range(1, 4):
        xt = 520 + 260 * k / 4; xb = 60 + 1180 * k / 4
        for i in range(14):
            a, b = i / 14, (i + 0.45) / 14
            p.poly([(xt + (xb - xt) * a - 2 - 6 * a, 700 + 1600 * a), (xt + (xb - xt) * a + 2 + 6 * a, 700 + 1600 * a),
                    (xt + (xb - xt) * b + 2 + 6 * b, 700 + 1600 * b), (xt + (xb - xt) * b - 2 - 6 * b, 700 + 1600 * b)],
                   (235, 235, 240))
    for side in (0, 1):
        p.line([(520 if side == 0 else 780, 700), (60 if side == 0 else 1240, WH)], (240, 200, 80), 6)
    # booths under the canopy (canopy roof itself is the foreground layer)
    for k in range(5):
        x = 330 + k * 160
        p.rr((x - 22, 1180, x + 22, 1290), 6, (220, 222, 240), w=3)
        for j in range(3):
            p.rect((x - 26 + j * 18, 1300, x - 18 + j * 18, 1320), YELLOW if j % 2 == 0 else OUT)
    fg = Image.new("RGBA", im.size, (0, 0, 0, 0)); f = Pen(fg)
    f.poly([(150, 1010), (1150, 1010), (1210, 1110), (90, 1110)], (240, 242, 250), ol=OUT, w=5)  # canopy roof
    f.rect((90, 1110, 1210, 1140), (40, 70, 160))
    f.text((650, 1060), "ÜCRETLİ OTOYOL", 46, (40, 70, 160))
    for k in range(6):
        x = 170 + k * 192
        f.rect((x - 8, 1140, x + 8, 1300), (200, 202, 226))
        if k < 5:
            f.rr((x + 46, 1150, x + 146, 1200), 6, MINT if k % 2 == 0 else (40, 120, 220), ol=None)
            f.text((x + 96, 1176), "HGS", 26, (255, 255, 255))
    focus = {"plaza": (650, 1160), "road": (650, 1700), "far": (650, 800), "booth": (650, 1240)}
    focus["_traffic"] = [
        {"kind": "rear", "a": (420, 2350, 368), "b": (610, 700, 30), "period": 7.0, "n": 3, "curve": 0.8, "seed": 1},
        {"kind": "rear", "a": (860, 2350, 368), "b": (690, 700, 30), "period": 8.5, "n": 3, "curve": 0.8, "seed": 4}]
    return im, focus, {"left": 360, "center": 650, "right": 940}, fg



def loc_bridge():
    """[CHANGED] suspension bridge at night with the toll gates in front (köprü gişesi) — the channel's own night look"""
    im = _canvas((8, 8, 30), (52, 38, 108)); p = Pen(im)
    rnd = random.Random(19)
    for _ in range(70):
        x, y = rnd.uniform(0, WW), rnd.uniform(0, 1000)
        p.ell((x - 3, y - 3, x + 3, y + 3), (200, 195, 255))
    p.ell((1010, 170, 1130, 290), (250, 240, 200))
    _glow(im, 1070, 230, 200, (250, 240, 200), 40)
    p = Pen(im)
    for k in range(9):  # far shore hills + city lights
        p.ell((k * 180 - 160, 1000, k * 180 + 200, 1160), (26, 22, 62))
    for _ in range(50):
        x, y = rnd.uniform(0, WW), rnd.uniform(1030, 1090)
        p.ell((x - 3, y - 3, x + 3, y + 3), YELLOW)
    p.rect((0, 1090, WW, 1300), (22, 26, 70))  # water
    for _ in range(40):
        x, y = rnd.uniform(0, WW), rnd.uniform(1100, 1290)
        p.rect((x, y, x + rnd.uniform(20, 70), y + 4), (70, 70, 140))
    # towers (H-shape) and cables, converging to the deck
    for tx, top, wdt in ((390, 330, 46), (910, 330, 46)):
        p.rect((tx - wdt - 34, top, tx - 34, 1180), (60, 52, 110), ol=OUT, w=4)
        p.rect((tx + 34, top, tx + wdt + 34, 1180), (60, 52, 110), ol=OUT, w=4)
        for yy in (400, 720, 1000):
            p.rect((tx - 40, yy, tx + 40, yy + 30), (60, 52, 110))
        p.ell((tx - 12, top - 24, tx + 12, top), CORAL)
        _glow(im, tx, top - 12, 40, CORAL, 90)
        p = Pen(im)
    for side in (-1, 1):
        cab = []
        for i in range(41):
            x = 390 + (910 - 390) * i / 40
            y = 340 + 440 * (1 - ((x - 650) / 260) ** 2)  # sags to its lowest point mid-span
            cab.append((x + side * 0, y))
        p.line(cab, (200, 196, 240), 6)
        p.line([(390, 340), (-80, 1130)], (200, 196, 240), 6)
        p.line([(910, 340), (1380, 1130)], (200, 196, 240), 6)
        for i in range(1, 40, 2):
            x, y = cab[i]
            p.line([(x, y), (x, 1150)], (150, 146, 200), 2)
    _road_persp(p, 1150, top_w=300, col=(40, 38, 60), lanes=4)
    for x in range(0, WW, 120):  # deck lamps
        p.rect((x, 1110, x + 6, 1150), (120, 116, 160)); p.ell((x - 6, 1100, x + 12, 1116), YELLOW)
    _glow(im, 650, 1360, 560, (255, 230, 170), 30)
    # toll gantry + booths in the foreground layer: far cars pass under it
    fg = Image.new("RGBA", im.size, (0, 0, 0, 0)); f = Pen(fg)
    f.rect((-20, 1300, WW + 20, 1380), (28, 24, 60), ol=OUT, w=5)
    for k in range(6):
        x = 70 + k * 236
        f.rr((x, 1310, x + 120, 1370), 10, (255, 201, 60) if k % 2 == 0 else (52, 211, 153), w=4)
        f.text((x + 60, 1341), "HGS", 30, OUT)
        f.rect((x + 50, 1380, x + 70, 1560), (120, 116, 160))
        f.rr((x + 20, 1450, x + 100, 1600), 10, (200, 202, 226), w=4)
        f.ell((x + 45, 1470, x + 75, 1500), MINT if k % 2 == 0 else CORAL)
    return im, {"_traffic": [{"kind": "rear", "a": (420, 2400, 544), "b": (610, 1150, 30), "period": 6.5, "n": 2, "curve": 0.8},
                             {"kind": "rear", "a": (900, 2400, 544), "b": (690, 1150, 30), "period": 8.0, "n": 2, "curve": 0.8, "seed": 2}],
                "_fg_behind_avel": True,
                "towers": (650, 700), "gate": (650, 1480), "deck": (650, 1150), "camera": (186, 1480)}, \
        {"left": 330, "center": 650, "right": 970}, fg



LOCS = {"bedroom": (loc_bedroom, "Yatak odası (pencere, petek, termostat, yatak, köşe)"),
        "living": (loc_living, "Salon (koltuk, pencere, petek, termostat; duvardaki çerçeve set.tv ile televizyon olur)"),
        "site_night": (loc_site_night, "Gece site sokağı: site duvarı + kapı + güvenlik kamerası, sokak lambası, hemen arkada orman (set.eyes ile ağaçlarda parlayan gözler, set.barrier ile jandarma bariyeri)"),
        "hallway": (loc_hallway, "Giriş koridoru (portmanto + asılı mont, kapı, ayakkabılık, ayna) — evden çıkma sahneleri"),
        "kitchen": (loc_kitchen, "Mutfak (duvar kombisi, ocak + tencere, tezgâh)"),
        "bathroom": (loc_bathroom, "Banyo (ayna, lavabo, duş)"),
        "parking": (loc_parking, "Gece otoparkı (kırmızı araba, sokak lambası)"),
        "street": (loc_street, "Sokak (market, kafe, kaldırım, yol)"),
        "gym": (loc_gym, "Spor salonu (dambıl rafı, ayna)"),
        "bank": (loc_bank, "Banka (gişe, ATM, kuyruk)"),
        "market": (loc_market, "Market reyonu (raflar, fiyat etiketleri)"),
        "car_interior": (loc_car_interior, "Araba içi: Avel direksiyonda, ön camdan görünüyo (gösterge, ayna)"),
        "tollbooth": (loc_tollbooth, "Otoyol/köprü gişesi gece (HGS şeritleri, gişe, bariyer, kamera)"),
        "gas_station": (loc_gas_station, "Benzinlik (pompa, tabela, araba)"),
        "garage": (loc_garage, "Oto servis / sanayi (lift üstünde araba, lastikler, takımlar)"),
        "intersection": (loc_intersection, "Kavşak gündüz (trafik ışığı, yaya geçidi, arabalar)"),
        "highway": (loc_highway, "Gece otoyol (şeritler, bariyer, tabela, öndeki araba)"),
        "bridge": (loc_bridge, "Gece asma köprü + önündeki HGS gişeleri (kuleler, kablolar, deniz, akan trafik)"),
        "tollbooth_wide": (loc_tollbooth_wide, "Otoyol gişesi yukarıdan geniş açı, akşamüstü (akan trafik, ÜCRETLİ OTOYOL çatısı)")}


LOC3D_DIR = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "assets", "locs")


def _bloom(im, thr=200, radius=18, k=0.55):
    """soft glow around the brightest pixels (lamps, signs, lights) — done once per plate"""
    import numpy as _np
    small = im.convert("RGB").resize((im.width // 4, im.height // 4), Image.BILINEAR)
    a = _np.asarray(small, dtype=_np.float32)
    lum = a.max(axis=2, keepdims=True)
    hi = _np.clip((lum - thr) / (255 - thr), 0, 1) * a
    g = Image.fromarray(hi.astype(_np.uint8)).filter(ImageFilter.GaussianBlur(radius / 4)).resize(im.size, Image.BILINEAR)
    base = _np.asarray(im.convert("RGB"), dtype=_np.float32)
    out = 255 - (255 - base) * (255 - _np.asarray(g, dtype=_np.float32) * k) / 255   # screen blend
    res = Image.fromarray(out.clip(0, 255).astype(_np.uint8)).convert("RGBA")
    return res


def _plate(name):
    """[CHANGED] 3D-rendered location plate (Blender) if installed: <name>_bg.png, optional _fg.png, _meta.json"""
    import json as _json
    bg = _os.path.join(LOC3D_DIR, f"{name}_bg.png")
    if not _os.path.exists(bg):
        return None
    im = Image.open(bg).convert("RGBA")
    if im.size != (int(WW * D), int(WH * D)):
        im = im.resize((int(WW * D), int(WH * D)), Image.LANCZOS)
    im = _bloom(im)
    fgp = _os.path.join(LOC3D_DIR, f"{name}_fg.png")
    fg = None
    if _os.path.exists(fgp):
        fg = Image.open(fgp).convert("RGBA").resize(im.size, Image.LANCZOS)
    meta = _json.load(open(_os.path.join(LOC3D_DIR, f"{name}_meta.json"))) if _os.path.exists(
        _os.path.join(LOC3D_DIR, f"{name}_meta.json")) else {}
    focus = {k: tuple(v) for k, v in meta.get("focus", {}).items()}
    if meta.get("traffic"):
        focus["_traffic"] = [dict(t, a=tuple(t["a"]), b=tuple(t["b"]), period=t.get("period", 6.0 + 1.3 * i), n=t.get("n", 2),
                                  curve=t.get("curve", 0.8), seed=i) for i, t in enumerate(meta["traffic"])]
    focus.update(meta.get("flags", {}))
    spots = {k: v for k, v in meta.get("spots", {"left": 380, "center": 650, "right": 920}).items()}
    return im, focus, spots, fg


@lru_cache(maxsize=12)
def location(name):
    p3 = _plate(name)
    if p3 is not None:
        return p3
    fn = LOCS.get(name, LOCS["bedroom"])[0]
    r = fn()
    return r[0], r[1], r[2], (r[3] if len(r) > 3 else None)  # [CHANGED] optional foreground layer


# ----------------------------------------------------------------------------- moods (screen space)
@lru_cache(maxsize=64)
def _overlay(kind, level):
    """cached full-frame overlay, level 0..10 = strength"""
    a = level / 10
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if kind == "night":
        im = Image.new("RGBA", (W, H), (6, 8, 40, int(115 * a)))
    elif kind == "cold":
        im = Image.new("RGBA", (W, H), (110, 190, 255, int(55 * a)))
    elif kind == "warm":
        im = Image.new("RGBA", (W, H), (255, 140, 50, int(40 * a)))
    elif kind == "day":
        im = Image.new("RGBA", (W, H), (255, 230, 190, int(18 * a)))
    elif kind == "dark":
        im = Image.new("RGBA", (W, H), (0, 0, 10, int(150 * a)))
    elif kind == "alarm":
        im = Image.new("RGBA", (W, H), (230, 20, 40, int(120 * a)))
    elif kind == "vignette":
        v = Image.new("L", (W // 4, H // 4), 0)
        ImageDraw.Draw(v).ellipse((-W // 10, -H // 14, W // 4 + W // 10, H // 4 + H // 14), fill=255)
        v = v.filter(ImageFilter.GaussianBlur(40)).resize((W, H))
        im = Image.new("RGBA", (W, H), (4, 2, 18, 0))
        im.putalpha(v.point(lambda x: int((255 - x) * 0.75 * a)))
    return im


def _apply_mood(cv, mood, k, t):
    if not mood or k <= 0:
        return
    if mood == "alarm":
        cv.alpha_composite(_overlay("dark", int(round(5 * k))))
        pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.2)
        cv.alpha_composite(_overlay("alarm", int(round(10 * k * (0.35 + 0.65 * pulse)))))
        # rotating beacon beam from the top centre
        beam = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
        ang = t * 4.0
        cx, cy = W // 8, 0
        pts = [(cx, cy)] + [(cx + 900 * math.cos(ang + d_), cy + 900 * math.sin(ang + d_) * 0.9 + 60) for d_ in (-0.18, 0.18)]
        ImageDraw.Draw(beam).polygon(pts, fill=(255, 60, 60, int(70 * k)))
        cv.alpha_composite(beam.filter(ImageFilter.GaussianBlur(6)).resize((W, H)))
    else:
        cv.alpha_composite(_overlay(mood, int(round(10 * k))))


# ----------------------------------------------------------------------------- camera
def _cam(kind, u, lt, focus, base=(WW / 2, WH / 2)):
    """→ (cx, cy, zoom, rot)"""
    fx, fy = focus if focus else base
    e = _inertia(u)  # [CHANGED] was smoothstep: the camera no longer starts or stops dead
    if kind == "push":
        z = 1.0 + 0.2 * e; cx = base[0] + (fx - base[0]) * 0.5 * e; cy = base[1] + (fy - base[1]) * 0.5 * e; r = 0
    elif kind == "focus":
        z = 1.0 + 0.85 * _inertia(u * 1.4); k = _inertia(u * 1.4)
        cx = base[0] + (fx - base[0]) * k; cy = base[1] + (fy - base[1]) * k; r = 0
    elif kind == "close":
        z = 2.3 + 0.15 * u; cx, cy, r = fx, fy + 95, 0
    elif kind == "pull":
        z = 1.45 - 0.45 * e; cx = fx + (base[0] - fx) * e; cy = fy + (base[1] - fy) * e; r = 0
    elif kind == "pan":
        z = 1.12; cx = base[0] - 110 + 220 * e; cy = base[1]; r = 0
    elif kind == "vertigo":  # [CHANGED] dolly zoom: Avel keeps his size, the room stretches behind him (once per video)
        z = 2.3; cx, cy, r = fx, fy + 95, 0
    elif kind == "tilt":  # [CHANGED] tilt down: discovery (from the ceiling to the subject)
        z = 1.25; cx = base[0] + (fx - base[0]) * 0.5; cy = (fy - 520) + 520 * e; r = 0
    elif kind == "dutch":
        z = 1.18 + 0.06 * u; cx = base[0] + (fx - base[0]) * 0.4; cy = base[1] + (fy - base[1]) * 0.4; r = 5 * _ease(lt / 0.4)
    else:  # wide
        z = 1.0 + 0.04 * u; cx, cy, r = base[0], base[1], 0
    cx += 6 * math.sin(lt * 1.3); cy += 5 * math.sin(lt * 1.7 + 1); r += 0.35 * math.sin(lt * 0.9)  # handheld drift
    return cx, cy, z, r


def _clamp_cam(cx, cy, z):
    z = max(1.0, z)
    hw, hh = W / 2 / z, H / 2 / z
    return min(max(cx, hw), WW - hw), min(max(cy, hh), WH - hh), z


class View:
    def __init__(self, cx, cy, z, r):
        self.cx, self.cy, self.z = _clamp_cam(cx, cy, z)
        self.r = r

    def to(self, x, y):
        return (x - self.cx) * self.z + W / 2, (y - self.cy) * self.z + H / 2

    def crop(self, layer):
        hw, hh = W / 2 / self.z, H / 2 / self.z
        box = ((self.cx - hw) * D, (self.cy - hh) * D, (self.cx + hw) * D, (self.cy + hh) * D)
        return layer.resize((W, H), Image.BILINEAR, box=box)


# ----------------------------------------------------------------------------- fx (world → screen)
def _fx(cv, names, v, t, u, focus, avel_head, win=None):
    d = ImageDraw.Draw(cv)
    rnd = random.Random(int(t * 30))
    if "snow" in names:
        for k in range(40):
            r0 = random.Random(k)
            x = r0.uniform(0, WW); y = (r0.uniform(0, WH) + t * (60 + 40 * r0.random())) % WH
            if win:  # indoors: only behind the window glass
                x = win[0] + (x / WW) * (win[2] - win[0]); y = win[1] + (y / WH) * (win[3] - win[1])
                if not (win[0] + 8 < x + 20 * math.sin(t + k) < win[2] - 8):
                    continue
            sx, sy = v.to(x + 20 * math.sin(t + k), y)
            s = (3 + 3 * r0.random()) * v.z
            d.ellipse((sx - s, sy - s, sx + s, sy + s), fill=(235, 240, 255))
    if "frost" in names:
        fr = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
        g = ImageDraw.Draw(fr)
        for cx_, cy_ in ((0, 0), (W // 4, 0), (0, H // 4), (W // 4, H // 4)):
            g.ellipse((cx_ - 70, cy_ - 70, cx_ + 70, cy_ + 70), fill=(200, 230, 255, 120))
        cv.alpha_composite(fr.filter(ImageFilter.GaussianBlur(12)).resize((W, H)))
    soft = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(soft)
    if "breath" in names and avel_head:
        hx, hy = avel_head
        ph = (t * 0.8) % 1.0
        for k in range(3):
            q = (ph + k / 3) % 1.0
            s = (20 + 60 * q) * v.z
            x, y = hx + (40 + 120 * q) * v.z, hy + (60 - 40 * q) * v.z
            sd.ellipse((x - s, y - s * 0.7, x + s, y + s * 0.7), fill=(235, 245, 255, int(150 * (1 - q))))
    if "mold" in names and focus:
        # stain that creeps out of the corner along the cornice and down the wall
        mx, my = focus
        grow = _ease(u * 1.5)
        r0 = random.Random(5)
        ml = Image.new("RGBA", (W, H), (0, 0, 0, 0)); md = ImageDraw.Draw(ml)
        for k in range(70):
            q = r0.random()
            if q > grow:
                continue
            ox = r0.uniform(-130, 40 + 260 * q); oy = r0.uniform(-90, -60 + 150 * q * r0.random())
            rr = r0.uniform(10, 34) * (1.2 - q * 0.6) * v.z
            sx, sy = v.to(mx + ox, my + oy)
            md.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=(22, 34, 26, 210))
            if r0.random() < 0.5:
                md.ellipse((sx - rr * 0.45, sy - rr * 0.45, sx + rr * 0.45, sy + rr * 0.45), fill=(58, 78, 48, 230))
        cv.alpha_composite(ml.filter(ImageFilter.GaussianBlur(3)))
    if "drops" in names and focus:
        mx, my = focus
        r0 = random.Random(9)
        for k in range(14):
            ox, oy = r0.uniform(-200, 200), r0.uniform(-60, 260)
            sy_ = (oy + (t * 40 * (0.5 + r0.random())) % 120)
            sx, sy = v.to(mx + ox, my + sy_)
            s = 7 * v.z
            sd.ellipse((sx - s * 0.7, sy - s, sx + s * 0.7, sy + s), fill=(170, 220, 255, 200))
    if "flame" in names and focus:
        fx_, fy_ = focus
        sx, sy = v.to(fx_, fy_ + 95)
        for k in range(3):
            fl = 0.75 + 0.25 * math.sin(t * 18 + k * 2.1)
            h_ = 40 * fl * v.z; w_ = 18 * v.z
            x = sx + (k - 1) * 34 * v.z
            d.polygon([(x - w_, sy + 20 * v.z), (x + w_, sy + 20 * v.z), (x, sy + 20 * v.z - h_ * 1.6)], fill=(255, 140, 40))
            d.polygon([(x - w_ * 0.5, sy + 20 * v.z), (x + w_ * 0.5, sy + 20 * v.z), (x, sy + 20 * v.z - h_)], fill=(255, 230, 120))
    if "flash" in names and focus:  # [CHANGED] plate camera / speed camera flash every 2 s
        q = (t * 0.5) % 1.0
        if q < 0.12:
            sx, sy = v.to(*focus)
            k = 1 - q / 0.12
            fl = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
            r_ = 160 * v.z / 4
            ImageDraw.Draw(fl).ellipse((sx / 4 - r_, sy / 4 - r_, sx / 4 + r_, sy / 4 + r_), fill=(255, 255, 255, int(230 * k)))
            cv.alpha_composite(fl.filter(ImageFilter.GaussianBlur(10)).resize((W, H)))
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(60 * k))))
    if "steam" in names and focus:
        fx_, fy_ = focus
        for k in range(4):
            q = ((t * 0.6) + k / 4) % 1.0
            sx, sy = v.to(fx_ + 30 * math.sin(t * 2 + k) + (k - 1.5) * 40, fy_ - 60 - 260 * q)
            s = (18 + 30 * q) * v.z
            sd.ellipse((sx - s, sy - s, sx + s, sy + s), fill=(235, 240, 255, int(120 * (1 - q))))
    cv.alpha_composite(soft.filter(ImageFilter.GaussianBlur(2)))


# ----------------------------------------------------------------------------- screens (close-up inserts)
@lru_cache(maxsize=8)
def _bg_info_cached(accent):
    from palette import bg_info
    return bg_info(accent + (255,), 4)


def screen_thermostat(cv, spec, u, lt):
    """big room-thermostat dial; number eases from→to, optional flame"""
    from art import font
    cx, cy, R0 = W / 2, 780, 205
    z = 1.0 + 0.06 * u
    R_ = R0 * z
    d = ImageDraw.Draw(cv)
    d.rounded_rectangle((cx - R_ - 60, cy - R_ - 60, cx + R_ + 60, cy + R_ + 60), int(70 * z), fill=(232, 234, 248),
                        outline=OUT, width=10)
    d.ellipse((cx - R_, cy - R_, cx + R_, cy + R_), fill=(26, 30, 56), outline=(200, 202, 226), width=14)
    a0, a1 = 135, 405
    lo, hi = float(spec.get("min", 10)), float(spec.get("max", 30))
    v0 = float(spec.get("from", 22)); v1 = float(spec.get("to", v0))
    val = v0 + (v1 - v0) * _ease((lt - 0.4) / 1.6)
    frac = (val - lo) / (hi - lo)
    col = MINT if v1 <= v0 else CORAL
    if spec.get("color"):
        col = {"red": CORAL, "green": MINT, "amber": YELLOW}.get(spec["color"], col)
    d.arc((cx - R_ + 30, cy - R_ + 30, cx + R_ - 30, cy + R_ - 30), a0, a1, fill=(60, 64, 100), width=int(26 * z))
    d.arc((cx - R_ + 30, cy - R_ + 30, cx + R_ - 30, cy + R_ - 30), a0, a0 + (a1 - a0) * max(0, min(1, frac)), fill=col,
          width=int(26 * z))
    unit = spec.get("unit", "°")
    txt = f"{val:.0f}{unit}" if abs(v1 - v0) >= 1 else f"{val:.1f}{unit}"
    d.text((cx, cy - 10), txt, font=font(int(150 * z)), fill=(255, 255, 255), anchor="mm")
    if spec.get("label"):
        d.text((cx, cy + R_ + 30), spec["label"], font=font(int(34 * z)), fill=(60, 56, 100), anchor="mm")
    if spec.get("flame"):
        fl = 0.8 + 0.2 * math.sin(lt * 16)
        x, y = cx, cy - 135 * z
        d.polygon([(x - 22, y + 20), (x + 22, y + 20), (x, y - 40 * fl)], fill=(255, 140, 40))
        d.polygon([(x - 11, y + 20), (x + 11, y + 20), (x, y - 16 * fl)], fill=(255, 230, 120))


def screen_phone(cv, spec, u, lt, rows=(), big=None):
    """phone held up to camera; app header, optional notification drop, rows = [(t_local, text, color)]"""
    from art import font
    rise = _ease(lt / 0.45)
    cx, top = W / 2, 330 + (1 - rise) * 500
    pw, ph = 640, 1040
    d = ImageDraw.Draw(cv)
    # hand + thumb under the phone
    d.rounded_rectangle((cx - pw / 2 - 30, top + ph - 300, cx + pw / 2 + 30, top + ph + 260), 160, fill=(245, 196, 160),
                        outline=OUT, width=8)
    d.rounded_rectangle((cx - pw / 2, top, cx + pw / 2, top + ph), 70, fill=(20, 18, 34), outline=OUT, width=10)
    sx0, sy0, sx1, sy1 = cx - pw / 2 + 24, top + 24, cx + pw / 2 - 24, top + ph - 24
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 52, fill=(244, 244, 252))
    d.rounded_rectangle((cx - 70, sy0 + 14, cx + 70, sy0 + 44), 15, fill=(20, 18, 34))
    d.rectangle((sx0, sy0 + 70, sx1, sy0 + 170), fill=_mix(LILAC, NAVY0, 0.1))
    d.text((cx, sy0 + 120), spec.get("app", "UYGULAMA"), font=font(46), fill=(255, 255, 255), anchor="mm")
    y = sy0 + 210
    if big:
        bt, btxt = big
        if lt >= bt:
            k = min(1.0, (lt - bt) / 0.25)
            s = min(110, int(110 * (pw - 90) / max(1, font(110).getlength(btxt))))
            d.text((cx, y + 70), btxt, font=font(max(10, int(s * (0.6 + 0.4 * k)))), fill=INK, anchor="mm")
        y += 170
    for rt, txt, col in rows:
        if lt < rt:
            continue
        k = _ease((lt - rt) / 0.25)
        x0 = sx0 + 30 + (1 - k) * 200
        d.rounded_rectangle((x0, y, x0 + (sx1 - sx0 - 60), y + 120), 26, fill=_mix(col, (255, 255, 255), 0.82),
                            outline=col, width=6)
        s = min(42, int(42 * (sx1 - sx0 - 140) / max(1, font(42).getlength(txt))))
        d.text((x0 + 30, y + 60), txt, font=font(s), fill=INK, anchor="lm")
        y += 145
    if spec.get("notif"):
        k = _ease((lt - 0.5) / 0.35)
        if k > 0:
            ny = sy0 + 60 - (1 - k) * 160
            d.rounded_rectangle((sx0 + 16, ny, sx1 - 16, ny + 130), 30, fill=(255, 255, 255), outline=(200, 200, 220), width=4)
            d.rounded_rectangle((sx0 + 36, ny + 30, sx0 + 106, ny + 100), 18, fill=CORAL)
            t_ = spec["notif"]
            s = min(36, int(36 * (sx1 - sx0 - 160) / max(1, font(36).getlength(t_))))
            d.text((sx0 + 128, ny + 65), t_, font=font(s), fill=INK, anchor="lm")
    if spec.get("chart"):
        up = spec["chart"] == "up"
        k = _ease((lt - 0.8) / 1.2)
        pts = []
        for i in range(9):
            q = i / 8
            if q > k:
                break
            yy = (sy1 - 80) - (q * 260 if up else (1 - q) * 260) - 30 * math.sin(q * 9)
            pts.append((sx0 + 50 + q * (sx1 - sx0 - 100), yy))
        if len(pts) > 1:
            d.line(pts, fill=CORAL if up else MINT, width=12, joint="curve")


CLIP_DIR = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "assets", "clips")


def _clip_frames(name):
    """[CHANGED] frames of assets/clips/<name>.mp4, extracted once to assets/clips/.cache/<name>/"""
    d = _os.path.join(CLIP_DIR, ".cache", name)
    fs = sorted(f for f in _os.listdir(d) if f.endswith(".jpg")) if _os.path.isdir(d) else []
    if not fs:
        import subprocess
        _os.makedirs(d, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", _os.path.join(CLIP_DIR, name + ".mp4"), "-q:v", "2",
                        _os.path.join(d, "%04d.jpg")], check=True)
        fs = sorted(f for f in _os.listdir(d) if f.endswith(".jpg"))
    return d, fs


def screen_clip(cv, spec, lt):
    """[CHANGED] {"type": "clip", "name": "tesla_reality", "start": 0 (s), "speed": 1, "frame": "full"|"screen", "kmh": 50}
    full: the clip fills the shot; screen: shown on a car's centre screen (dark cabin around it)"""
    d, fs = _clip_frames(spec["name"])
    i = int((spec.get("start", 0) + lt * spec.get("speed", 1.0)) * 30)
    i = i % len(fs) if spec.get("loop") else min(len(fs) - 1, max(0, i))
    im = Image.open(_os.path.join(d, fs[i])).convert("RGBA")
    if spec.get("frame") == "screen":
        cv.paste((14, 15, 20, 255), (0, 0, W, H))
        dr = ImageDraw.Draw(cv)
        sw, sh = 980, 1300
        x0, y0 = (W - sw) // 2, 330
        dr.rounded_rectangle((x0 - 22, y0 - 22, x0 + sw + 22, y0 + sh + 22), 46, fill=(6, 6, 8), outline=(60, 62, 70), width=4)
        k = sw / im.width
        sc_ = im.resize((sw, int(im.height * k)), Image.LANCZOS)
        sc_ = sc_.crop((0, (sc_.height - sh) // 2, sw, (sc_.height - sh) // 2 + sh))
        m = Image.new("L", (sw, sh), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, sh - 1), 30, fill=255)
        cv.paste(sc_, (x0, y0), m)
        dr.rounded_rectangle((x0 + 30, y0 + sh + 70, x0 + sw - 30, y0 + sh + 220), 40, fill=(30, 32, 38))  # dash below
    else:
        cv.paste(im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im, (0, 0))
    if spec.get("kmh") is not None:  # small speed readout like the car UI
        from art import font
        x, y = (60, 360) if spec.get("frame") == "screen" else (50, 330)
        dr = ImageDraw.Draw(cv)
        dr.rounded_rectangle((x, y, x + 200, y + 120), 28, fill=(10, 12, 18, 200))
        dr.text((x + 100, y + 50), str(spec["kmh"]), font=font(64), fill=(255, 255, 255), anchor="mm")
        dr.text((x + 100, y + 98), "km/s", font=font(26), fill=(180, 186, 200), anchor="mm")


def screen_bill(cv, spec, u, lt):
    from art import font
    cx, cy = W / 2, 760
    rot_k = _ease(lt / 0.4)
    paper = Image.new("RGBA", (620, 820), (0, 0, 0, 0))
    d = ImageDraw.Draw(paper)
    d.rounded_rectangle((10, 10, 610, 810), 26, fill=(250, 248, 240), outline=OUT, width=8)
    d.rectangle((10, 10, 610, 140), fill=_mix(LILAC, NAVY0, 0.15))
    d.text((310, 75), spec.get("title", "FATURA"), font=font(54), fill=(255, 255, 255), anchor="mm")
    for k in range(5):
        d.rounded_rectangle((60, 190 + k * 60, 360 + (k % 2) * 120, 216 + k * 60), 10, fill=(220, 218, 230))
    v0, v1 = float(spec.get("from", 0)), float(spec.get("to", 1000))
    val = v0 + (v1 - v0) * _ease((lt - 0.3) / 1.5)
    unit = spec.get("unit", "₺")
    txt = f"{val:,.0f} {unit}".replace(",", ".")
    s = min(110, int(110 * 520 / max(1, font(110).getlength(txt))))
    d.text((310, 640), txt, font=font(s), fill=CORAL if v1 >= v0 else MINT, anchor="mm")
    d.line((60, 540, 560, 540), fill=(200, 198, 210), width=6)
    paper = paper.rotate(-4 * (1 - rot_k) + 3, expand=True, resample=Image.BICUBIC)
    cv.alpha_composite(paper, (int(cx - paper.width / 2), int(cy - paper.height / 2 + (1 - rot_k) * 300)))


SCREENS = {"thermostat": "Termostat/kombi ekranı: from → to sayısı akar (min, max, unit, label, flame, color)",
           "phone": "Avel'in elinde telefon: app başlığı, notif bildirimi, chart up/down; big + chips ekranın İÇİNDE satır olur",
           "bill": "Fatura kâğıdı: title, from → to tutar sayar (unit)"}
CAMS = {"travel": "aynı dünyada odaktan 'to' odağına süzülür (spec.to, spec.zoom [z0, z1]) — akış modunun ana kamerası",
        "vertigo": "dolly zoom: Avel sabit, oda arkasında uzar (sadece olum, videoda bir kez)",
        "tilt": "yukarıdan aşağı süzülüp odağı keşfeder", "wide": "geniş, sabit", "push": "yavaşça içeri girer", "focus": "odak noktasına sert yaklaşır",
        "close": "odakta yakın çekim", "pull": "odaktan geniş açıya açılır", "pan": "yatay kaydırma",
        "dutch": "eğik açı (gerilim)", "punch": "sadece then içinde: ani yaklaşma vuruşu"}
MOODS = {"day": "gündüz", "night": "gece mavisi", "cold": "soğuk/buz mavisi", "warm": "sıcak turuncu",
         "dark": "karanlık/üzgün", "alarm": "kırmızı alarm, dönen tepe lambası"}
FX = {"snow": "kar yağışı", "frost": "kenarlarda buz", "breath": "Avel'in ağzından buhar (soğuk)", "mold": "odakta büyüyen küf",
      "drops": "odakta su damlaları/yoğuşma", "flash": "odakta kamera flaşı (gişe/radar plakayı çekiyo)", "flame": "odakta kombi alevi", "steam": "odakta buhar (tencere)"}


# ----------------------------------------------------------------------------- Avel lighting (motionmaxxing: key + rim + falloff + contact shadow)
# mood → (rim colour, light side: +1 from the right / -1 from the left, rim strength)
RIM = {None: ((255, 236, 205), -1, 0.55), "day": ((255, 236, 205), -1, 0.55), "warm": ((255, 170, 90), -1, 0.8),
       "night": ((150, 140, 255), 1, 0.7), "cold": ((150, 215, 255), 1, 0.7), "dark": ((124, 108, 240), 1, 0.5),
       "alarm": ((255, 120, 130), 1, 0.55)}


@lru_cache(maxsize=16)
def _contact(w):
    """soft ink ellipse under the feet (cached per width bucket)"""
    h = max(8, w // 7)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((20, 20, w + 20, h + 20), fill=(14, 11, 32, 150))
    return im.filter(ImageFilter.GaussianBlur(max(3, h // 4)))


def _lit_actor(cv, actor_cb, x, y, h, mood, t, rim=None, shadow=True):
    """[CHANGED] Avel used to be pasted flat; now he sits in the set: contact shadow, falloff to the feet, rim on the lit side"""
    import numpy as np
    col, side, k = rim or RIM.get(mood, RIM[None])
    sw = int(h * 0.36) // 8 * 8
    if sw > 16 and shadow:
        cs = _contact(sw)
        cv.alpha_composite(cs, (int(x - cs.width / 2), int(y - cs.height / 2 - h * 0.006)))
    layer = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    actor_cb(layer, x, y, h)
    bb = layer.getbbox()
    if not bb:
        return
    pad = 12
    bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(cv.width, bb[2] + pad), min(cv.height, bb[3] + pad))
    a = np.asarray(layer.crop(bb), dtype=np.float32)
    al = a[..., 3] / 255.0
    off = max(3, int(h * 0.007))  # thin: a light edge, not a sticker outline
    sh = np.zeros_like(al)  # alpha seen from the light side
    if side > 0:
        sh[:, :-off] = al[:, off:]
    else:
        sh[:, off:] = al[:, :-off]
    up = np.zeros_like(al); up[off:, :] = al[:-off, :]  # a little from above too (key is high)
    edge = np.clip(al * (1 - np.minimum(sh, 1.0)) + 0.35 * al * (1 - up), 0, 1)
    edge = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255 * al
    rgb = a[..., :3]
    ys = np.linspace(0, 1, rgb.shape[0])[:, None, None]
    rgb *= 1 - 0.16 * np.clip((ys - 0.45) / 0.55, 0, 1)  # falloff: feet sit in the set's shade
    e = (edge * k)[..., None]
    rgb[:] = rgb + (np.array(col, np.float32) - rgb) * e  # rim
    a[..., :3] = rgb
    cv.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"), (bb[0], bb[1]))


# ----------------------------------------------------------------------------- [CHANGED] 2D lioness (side view, walk cycle) in Avel's flat + ink style
def _crs(pts, n=8, closed=True):
    """Catmull-Rom spline through pts (closed loop by default)"""
    P = list(pts)
    m = len(P)
    out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        if not closed:
            p0, p3 = P[max(0, i - 1)], P[min(m - 1, i + 2)]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    if not closed:
        out.append(P[-1])
    return out


@lru_cache(maxsize=32)
def lioness(phase_q=0, S=3):
    """RGBA lioness facing right, ~600x360 at S=1; phase_q 0..15 = walk cycle step"""
    ph = phase_q / 16 * 2 * math.pi
    W_, H_ = 640 * S, 380 * S
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    INK_ = (14, 11, 32, 255)
    FUR, FUR_D, FUR_L, TUFT = (214, 160, 96, 255), (168, 118, 66, 255), (242, 210, 160, 255), (92, 58, 34, 255)
    X = lambda pts: [(x * S, y * S) for x, y in pts]
    bob = 4 * math.sin(2 * ph)

    def shape(pts, fill, w=6, closed=True):
        q = X(_crs(pts, 10, closed))
        d.polygon(q, fill=fill, outline=INK_, width=w * S)

    def leg(hip, knee_dx, swing, fill, front):
        hx, hy = hip
        fx = hx + swing * 22
        lift = max(0.0, swing) * 14
        if front:
            pts = [(hx - 26, hy), (hx + 24, hy), (hx + 18, hy + 60), (fx + 16, 322 - lift), (fx + 26, 336 - lift), (fx - 22, 338 - lift),
                   (fx - 16, 322 - lift), (hx - 20, hy + 60)]
        else:  # hind leg: thigh, hock bends back
            pts = [(hx - 40, hy - 10), (hx + 36, hy - 6), (hx + 26, hy + 50), (hx + knee_dx + 8, hy + 78), (fx + 18, 322 - lift),
                   (fx + 28, 336 - lift), (fx - 20, 338 - lift), (fx - 14, 318 - lift), (hx + knee_dx - 22, hy + 80), (hx - 34, hy + 40)]
        shape(pts, fill)
        d.line(X([(fx - 8, 330 - lift), (fx - 6, 337 - lift)]), fill=INK_, width=3 * S)  # toe lines
        d.line(X([(fx + 6, 330 - lift), (fx + 8, 337 - lift)]), fill=INK_, width=3 * S)

    s1, s2 = math.sin(ph), math.sin(ph + math.pi)
    # far legs (darker)
    leg((392, 210 + bob), 0, s2, FUR_D, True)
    leg((128, 198 + bob), -18, s1, FUR_D, False)
    # tail: swaying curve + dark tuft
    tw = 10 * math.sin(ph * 0.5)
    tail = [(90, 150 + bob), (52, 176 + bob), (34, 228 + bob + tw * 0.4), (44, 270 + tw), (64, 286 + tw)]
    q = X(_crs(tail, 10, closed=False))
    d.line(q, fill=INK_, width=20 * S, joint="curve"); d.line(q, fill=FUR, width=11 * S, joint="curve")
    tx, ty = tail[-1]
    shape([(tx - 14, ty - 8), (tx + 6, ty - 14), (tx + 18, ty + 4), (tx + 4, ty + 20), (tx - 12, ty + 12)], TUFT, 5)
    # body
    body = [(408, 122 + bob), (340, 110 + bob), (250, 114 + bob), (160, 118 + bob), (102, 134 + bob), (84, 170 + bob), (100, 208 + bob),
            (150, 226 + bob), (240, 228 + bob), (330, 226 + bob), (400, 220 + bob), (440, 186 + bob), (446, 146 + bob)]
    shape(body, FUR)
    shape([(210, 218 + bob), (280, 226 + bob), (360, 220 + bob), (300, 230 + bob), (230, 230 + bob)], FUR_L, 0)  # belly light
    # neck joins the head (drawn before the head, after the body)
    shape([(392, 118 + bob), (440, 88 + bob), (474, 96 + bob), (486, 150 + bob), (452, 196 + bob), (414, 176 + bob)], FUR, 5)
    # near legs
    leg((150, 198 + bob), -18, s2, FUR, False)
    leg((410, 208 + bob), 0, s1, FUR, True)
    # head (slight nod)
    hb = bob + 3 * math.sin(2 * ph + 0.6)
    ear = lambda cx, cy: shape([(cx - 18, cy + 10), (cx - 10, cy - 18), (cx + 8, cy - 20), (cx + 16, cy + 8)], FUR, 5)
    ear(452, 66 + hb); ear(486, 62 + hb)
    d.ellipse(X([(455, 58 + hb), (470, 72 + hb)]), fill=FUR_D)
    head = [(430, 96 + hb), (452, 66 + hb), (494, 60 + hb), (528, 82 + hb), (560, 108 + hb), (566, 132 + hb), (548, 150 + hb),
            (510, 156 + hb), (468, 150 + hb), (438, 132 + hb)]
    shape(head, FUR)
    shape([(512, 112 + hb), (560, 112 + hb), (566, 134 + hb), (546, 150 + hb), (512, 150 + hb), (498, 132 + hb)], FUR_L, 0)  # muzzle
    d.line(X(_crs([(498, 132 + hb), (512, 112 + hb), (548, 108 + hb)], 6, False)), fill=INK_, width=4 * S)
    shape([(552, 108 + hb), (566, 110 + hb), (564, 122 + hb), (554, 120 + hb)], (70, 36, 40, 255), 3)  # nose
    d.line(X([(560, 124 + hb), (556, 140 + hb), (540, 146 + hb)]), fill=INK_, width=4 * S)  # mouth
    shape([(498, 94 + hb), (516, 88 + hb), (528, 96 + hb), (512, 102 + hb)], (255, 214, 90, 255), 4)  # eye
    d.ellipse(X([(509, 91 + hb), (517, 99 + hb)]), fill=INK_)
    d.line(X([(494, 86 + hb), (514, 80 + hb), (530, 88 + hb)]), fill=INK_, width=4 * S)  # brow (alert)
    for k in range(3):  # whisker dots
        d.ellipse(X([(530 + k * 9, 128 + hb + (k % 2) * 5), (535 + k * 9, 133 + hb + (k % 2) * 5)]), fill=(120, 80, 50, 255))
    return im.resize((W_ // S, H_ // S), Image.LANCZOS)


# ----------------------------------------------------------------------------- [CHANGED] TV news broadcast (set.tv)
def _tv_frame(w, h, mode, t, ticker, story="lion"):
    """one frame of the TV picture: CCTV-style news footage + SON DAKİKA strap, or a full red warning"""
    im = Image.new("RGB", (w, h), (20, 26, 30))
    d = ImageDraw.Draw(im)
    from art import font as _font
    f = lambda sz: _font(max(8, int(sz)))
    if mode == "alert":
        on = int(t * 2.5) % 2 == 0
        d.rectangle((0, 0, w, h), fill=(196, 30, 48) if on else (150, 20, 36))
        d.polygon([(w * 0.5, h * 0.12), (w * 0.62, h * 0.36), (w * 0.38, h * 0.36)], fill=(255, 201, 60), outline=(14, 11, 32))
        d.text((w * 0.5, h * 0.3), "!", font=f(int(h * 0.16)), fill=(14, 11, 32), anchor="mm")
        d.text((w * 0.5, h * 0.55), ticker or "EVDEN ÇIKMAYIN", font=f(int(min(h * 0.16, w * 0.085))), fill=(255, 255, 255), anchor="mm")
        d.text((w * 0.5, h * 0.75), "VALİLİK UYARISI", font=f(int(h * 0.08)), fill=(255, 220, 220), anchor="mm")
        return im
    # CCTV street at night, greenish
    d.rectangle((0, int(h * 0.62), w, h), fill=(46, 56, 52))
    rt = random.Random(11)  # [CHANGED] irregular tree line (clumps of different size and depth)
    for i in range(16):
        x = rt.uniform(-40, w + 40); rw = rt.uniform(40, 95); top = h * rt.uniform(0.08, 0.3)
        col = (24 + rt.randint(0, 10), 36 + rt.randint(0, 12), 30 + rt.randint(0, 8))
        d.ellipse((x - rw, top, x + rw, h * 0.62), fill=col)
        d.ellipse((x - rw * 0.6, top - rw * 0.35, x + rw * 0.7, top + rw * 0.8), fill=col)
    d.rectangle((0, int(h * 0.55), w, int(h * 0.64)), fill=(58, 66, 62))  # wall of the site
    # lioness walking along the site wall (CCTV tint)  [CHANGED] proper 2D lioness, walk cycle on twos
    li = lioness(int(t * 8) % 16)
    lh = int(h * 0.46)
    li = li.resize((int(li.width * lh / li.height), lh), Image.LANCZOS)
    g = ImageOps.colorize(li.convert("L"), (18, 26, 22), (214, 230, 200))
    g.putalpha(li.getchannel("A"))
    lx = int(-li.width + ((t * 0.09) % 1) * (w + li.width * 1.2))
    im.paste(g, (lx, int(h * 0.74) - lh), g)
    # CCTV overlay: scanlines, REC, timestamp
    for y in range(0, h, 4):
        d.line([(0, y), (w, y)], fill=(0, 0, 0), width=1)
    if int(t * 2) % 2 == 0:
        d.ellipse((14, 14, 34, 34), fill=(230, 40, 50))
    d.text((44, 24), "REC", font=f(int(h * 0.07)), fill=(255, 255, 255), anchor="lm")
    d.text((w - 14, 24), "22.11  18:0%d" % (int(t) % 10), font=f(int(h * 0.06)), fill=(255, 255, 255), anchor="rm")
    # SON DAKİKA strap + scrolling ticker
    sh = int(h * 0.2)
    d.rectangle((0, h - sh, w, h), fill=(14, 11, 32))
    d.rectangle((0, h - sh, int(w * 0.3), h), fill=(220, 30, 48))
    d.text((w * 0.15, h - sh / 2), "SON DAKİKA", font=f(int(sh * 0.42)), fill=(255, 255, 255), anchor="mm")
    txt = ticker or "SARIYER'DE ASLAN GÖRÜLDÜ"
    fx = f(int(sh * 0.5))
    tw = fx.getlength(txt)
    x0 = int(w * 0.32)
    strip = Image.new("RGB", (w - x0, sh), (14, 11, 32))
    sw_ = w - x0
    if tw + 20 <= sw_:
        tx_ = (sw_ - tw) / 2
    else:  # [FIX] long headline scrolls right → left like a real news crawl
        spd = (tw + sw_ * 0.1) / 1.3  # [CHANGED] the whole headline crosses in view within ~1.3 s
        tx_ = sw_ - ((t * spd) % (tw + sw_ + 60))
    ImageDraw.Draw(strip).text((tx_, sh / 2), txt, font=fx, fill=(255, 201, 60), anchor="lm")
    im.paste(strip, (x0, h - sh))
    return im


def _draw_tv(cv, v, rect, mode, t, ticker):
    (x0, y0), (x1, y1) = v.to(rect[0], rect[1]), v.to(rect[2], rect[3])
    if x1 - x0 < 20:
        return
    fr = _tv_frame(int(x1 - x0), int(y1 - y0), mode, t, ticker)
    cv.paste(fr, (int(x0), int(y0)))
    gl = Image.new("RGBA", cv.size, (0, 0, 0, 0))  # screen glow on the wall
    col = (200, 40, 60) if mode == "alert" else (120, 170, 255)
    ImageDraw.Draw(gl).rectangle((x0 - 30, y0 - 30, x1 + 30, y1 + 30), outline=col + (60,), width=30)
    cv.alpha_composite(gl.filter(ImageFilter.GaussianBlur(18)))


# ----------------------------------------------------------------------------- [CHANGED] one paragraph, many shots
class MultiSet:
    """spec["shots"] = [[ANCHOR, {loc, cam, avel, …}], …] → a new place/framing on each sentence (hard cut).
    The first shot is the base spec itself (minus "shots"); each later shot inherits it and overrides."""

    def __init__(self, spec, s0, s1, anchor_fn, default_avel="center", avel_h=700):
        base = {k: v for k, v in spec.items() if k != "shots"}
        cuts = [(s0, base)]
        for a, sub in spec.get("shots", []) or []:
            ta = (s0 + a) if isinstance(a, (int, float)) else (anchor_fn(a) if a else None)  # [CHANGED] number = seconds after the scene start
            if ta is not None and s0 < ta < s1:
                m = dict(base); m.pop("then", None); m.pop("bed", None); m.pop("screen_beats", None)
                if sub.get("loc", base.get("loc")) != base.get("loc"):  # [FIX] a new place doesn't inherit the old room's TV
                    m.pop("tv", None)
                if "loc" in sub and "screen" not in sub:  # [CHANGED] back to a place after a clip shot
                    m.pop("screen", None)
                m.update(sub)
                cuts.append((ta - 0.05, m))
        cuts.sort(key=lambda x: x[0])
        self.shots = []
        for i, (ta, sp) in enumerate(cuts):
            tb = cuts[i + 1][0] if i + 1 < len(cuts) else s1
            self.shots.append((ta, SetRenderer(sp, ta, tb, anchor_fn, default_avel, avel_h)))
        self.cur = self.shots[0][1]

    def at(self, t):
        for ta, r in self.shots:
            if t >= ta:
                self.cur = r
        return self.cur

    def draw(self, cv, t, *a, **k):
        return self.at(t).draw(cv, t, *a, **k)

    def __getattr__(self, name):  # head, avel, spec … of the shot on screen
        return getattr(self.__dict__["cur"], name)


def make_set(spec, s0, s1, anchor_fn, default_avel="center", avel_h=700):
    return (MultiSet if (spec or {}).get("shots") else SetRenderer)(spec, s0, s1, anchor_fn, default_avel, avel_h)


# ----------------------------------------------------------------------------- the per-scene renderer
class SetRenderer:
    """one plan scene with a "set" block → draw(cv, t) paints the background (+ Avel via actor_cb) in screen space.
    anchor_fn(word) → absolute time (word in this scene's paragraph)"""

    def __init__(self, spec, s0, s1, anchor_fn, default_avel="center", avel_h=700):
        self.spec, self.s0, self.s1 = spec or {}, s0, s1
        self.avel_h = float(self.spec.get("avel_h", avel_h))
        self.screen = self.spec.get("screen")
        self.beats = []
        self._anchor = anchor_fn
        for b in self.spec.get("then", []) or []:
            try:
                tb = anchor_fn(b[0])
            except Exception:  # noqa: BLE001
                continue
            if tb is not None:
                self.beats.append((tb, dict(b[1])))
        self.beats.sort(key=lambda x: x[0])
        if not self.screen:
            self.layer, self.focus_pts, self.spots, self.fg = location(self.spec.get("loc", "bedroom"))
        av = self.spec.get("avel", default_avel)
        self.avel = av if av in ("left", "center", "right") else (None if av is False or av is None else "center")

    def state(self, t):
        st = {"cam": self.spec.get("cam", "wide"), "mood": self.spec.get("mood"), "fx": list(self.spec.get("fx", [])),
              "focus": self.spec.get("focus"), "punch": None, "mood_from": None, "mood_t": None, "avel": self.avel}
        for tb, ch in self.beats:
            if t < tb:
                break
            if ch.get("cam") == "punch":
                st["punch"] = tb
            elif "cam" in ch:
                st["cam"], st["cam_t"] = ch["cam"], tb
            if "mood" in ch:
                st["mood_from"], st["mood_t"], st["mood"] = st["mood"], tb, ch["mood"]
            if "fx" in ch:
                st["fx"] = list(ch["fx"])
            if "focus" in ch:
                st["focus"] = ch["focus"]
            for k_ in ("zoom", "to"):  # [CHANGED] a beat can reframe the travel camera: one new shot per sentence
                if k_ in ch:
                    st[k_] = ch[k_]
            if "avel" in ch:
                st["avel"] = ch["avel"] if ch["avel"] in ("left", "center", "right") else None
        return st

    def _bed_angle(self, t):
        """[CHANGED] spec.bed = {"until": ANCHOR, "rise": 0.5} → (angle, k) while lying / sitting up, else None"""
        b = self.spec.get("bed")
        if not b:
            return None
        if not hasattr(self, "_bed_t"):
            self._bed_t = self._anchor(b.get("until")) if b.get("until") else None
        tu = self._bed_t if self._bed_t is not None else self.s0 + 1.0
        rise = float(b.get("rise", 0.5))
        if t >= tu + rise:
            return None
        k = 1.0 if t < tu else 1 - _ease((t - tu) / rise)
        return 90.0 * k, k

    def focus_xy(self, name, avel_x):
        if name == "avel" or (name is None and avel_x is not None):
            return (avel_x, AVEL_FEET - self.avel_h * 0.86) if avel_x is not None else None
        return self.focus_pts.get(name) if name else None

    def _draw_lion(self, cv, v, t, ln):
        """[CHANGED] ln = {at, until, mode: walk|run|stand|hide, x: n | [x0, x1], y (ground, world), h (world), face: left|right}"""
        ta = self._anchor(ln["at"]) if ln.get("at") else self.s0
        if ta is None or t < ta:
            return
        tb = self._anchor(ln["until"]) if ln.get("until") else self.s1
        tb = tb if tb is not None and tb > ta else self.s1
        if t > tb + 0.05 and ln.get("until"):
            return
        mode = ln.get("mode", "walk")
        u = max(0.0, min(1.0, (t - ta) / max(0.3, tb - ta)))
        xs = ln.get("x", 900)
        x = xs[0] + (xs[1] - xs[0]) * (u if mode == "run" else _ease(u)) if isinstance(xs, (list, tuple)) else xs
        moving = isinstance(xs, (list, tuple)) and u < 1.0
        q = int(t * (16 if mode == "run" else 8)) % 16 if moving else 0
        im = lioness(q)
        h = ln.get("h", 360) * v.z
        if h < 20:
            return
        lw = int(im.width * h / im.height)
        im = im.resize((lw, int(h)), Image.LANCZOS)
        if mode == "run":  # stretch while running
            im = im.resize((int(lw * 1.12), int(h * 0.92)), Image.LANCZOS)
        if mode == "hide":  # crouched, stalking
            im = im.resize((im.width, int(im.height * 0.82)), Image.LANCZOS)
        if ln.get("face", "right") == "left":
            im = ImageOps.mirror(im)
        k = min(1.0, (t - ta) / 0.35)
        if k < 1:
            im.putalpha(im.getchannel("A").point(lambda a: int(a * k)))
        gy = ln.get("y", AVEL_FEET)
        sx, sy = v.to(x, gy)
        feet = im.height * 338 / 380
        px, py = int(sx - im.width / 2), int(sy - feet)
        sh = Image.new("RGBA", cv.size, (0, 0, 0, 0))  # ground shadow
        ImageDraw.Draw(sh).ellipse((px + im.width * 0.1, sy - h * 0.06, px + im.width * 0.9, sy + h * 0.06), fill=(0, 0, 0, int(120 * k)))
        cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2, h * 0.04))))
        cv.alpha_composite(im, (px, py))
        if mode == "hide":  # bushes in front of her: only the back and the head show
            d = ImageDraw.Draw(cv)
            rb = random.Random(5)
            for i in range(7):
                bx = x - 260 + i * 90 + rb.uniform(-20, 20)
                r = rb.uniform(70, 110)
                (a0, b0), (a1, b1) = v.to(bx - r, gy - ln.get("h", 360) * 0.32), v.to(bx + r, gy + 70)  # [FIX] legs only: back + head stay visible
                d.ellipse((a0, b0, a1, b1), fill=(28, 40, 62), outline=OUT, width=max(2, int(3 * v.z)))

    def draw(self, cv, t, actor_cb=None, extra=None):
        """returns the screen-space position of Avel's head (or None)"""
        lt = t - self.s0
        u = max(0.0, min(1.0, lt / max(0.5, self.s1 - self.s0)))
        st = self.state(t)
        if self.screen:
            self.head = None  # [FIX] screen shots have no Avel (bubbles skip them)
            cv.paste(_bg_info_cached(LILAC), (0, 0))
            kind = self.screen.get("type")
            if kind == "thermostat":
                screen_thermostat(cv, self.screen, u, lt)
            elif kind == "bill":
                screen_bill(cv, self.screen, u, lt)
            elif kind == "clip":  # [CHANGED] pre-rendered 3D clip (Blender) as the whole shot
                screen_clip(cv, self.screen, lt)
                cv.alpha_composite(_overlay("vignette", 6))
                return None
            elif kind == "phone":
                rows, big = (extra or {}).get("rows", ()), (extra or {}).get("big")
                screen_phone(cv, self.screen, u, lt, rows, big)
            _apply_mood(cv, st["mood"], 1.0, t)
            cv.alpha_composite(_overlay("vignette", 6))
            return None
        ax_ = self.spec.get("avel_x")
        if isinstance(ax_, (list, tuple)):  # [CHANGED] [x0, x1]: Avel walks across the shot (first 70 % of it)
            u_ = _ease(min(1.0, max(0.0, (t - self.s0) / max(0.3, (self.s1 - self.s0) * 0.7))))
            ax_ = ax_[0] + (ax_[1] - ax_[0]) * u_
        avel_x = (ax_ or self.spots.get(st["avel"])) if st["avel"] else None  # [CHANGED] avel_x: exact world x
        focus = self.focus_xy(st["focus"], avel_x)
        cam_u = u if "cam_t" not in st else max(0.0, min(1.0, (t - st["cam_t"]) / max(0.5, self.s1 - st["cam_t"])))
        cam_lt = lt if "cam_t" not in st else t - st["cam_t"]
        if st["cam"] == "travel":  # [CHANGED] glide from focus → "to" (one continuous world, no cut)
            f0 = focus or (WW / 2, WH / 2)
            f1 = self.focus_xy(st.get("to", self.spec.get("to")), avel_x) or (WW / 2, WH / 2)
            z0, z1 = (list(st.get("zoom", self.spec.get("zoom", [1.0, 1.4]))) + [1.4])[:2]
            e = _inertia(cam_u)
            cx, cy, z = f0[0] + (f1[0] - f0[0]) * e, f0[1] + (f1[1] - f0[1]) * e, z0 + (z1 - z0) * e
            cx += 6 * math.sin(cam_lt * 1.3); cy += 5 * math.sin(cam_lt * 1.7 + 1); r = 0.35 * math.sin(cam_lt * 0.9)
        else:
            cx, cy, z, r = _cam(st["cam"], cam_u, cam_lt, focus)
        if st["punch"] is not None:
            q = t - st["punch"]
            z *= 1 + 0.3 * math.exp(-max(0, q - 0.12) * 5) * min(1, q / 0.12)
        v = View(cx, cy, z, r)
        if st["cam"] == "vertigo":  # [CHANGED] background zooms out from 1.45x → 0.8x of Avel's scale over 1.3 s
            k = _ease(cam_lt / 1.3)
            vb = View(cx, cy, z * (1.45 - 0.65 * k), r)
            cv.paste(vb.crop(self.layer), (0, 0))
        else:
            cv.paste(v.crop(self.layer), (0, 0))
        head = None
        self.head = None  # [CHANGED] Avel's head on screen (speech bubbles anchor here)
        if self.focus_pts.get("_traffic"):  # [CHANGED] cars keep moving through the shot
            _traffic(cv, v, t, self.focus_pts["_traffic"])
        if self.fg is not None and self.focus_pts.get("_fg_behind_avel"):  # gantry etc. stays behind Avel
            cv.alpha_composite(v.crop(self.fg))
        tv = self.spec.get("tv")  # [CHANGED] {"rect": [...], "beats": [[ANCHOR, {"mode": "news"|"alert", "ticker": "…"}]]}
        if tv:
            if not hasattr(self, "_tv_beats"):
                self._tv_beats = sorted([(self._anchor(a) if a else self.s0, b) for a, b in tv.get("beats", [[None, {}]])
                                         if (self._anchor(a) if a else self.s0) is not None], key=lambda x: x[0])
            cur = {}
            for tb_, b_ in self._tv_beats:
                if t >= tb_:
                    cur = b_
            _draw_tv(cv, v, tv.get("rect", self.focus_pts.get("_tv", (205, 625, 615, 855))), cur.get("mode", "news"), t, cur.get("ticker"))
        ey = self.spec.get("eyes")  # [CHANGED] glowing eyes in the trees from an anchor on (blink every ~2.6 s)
        if ey:
            te = self._anchor(ey) if isinstance(ey, str) else self.s0
            if te is not None and t >= te and (t - te) % 2.6 > 0.12:
                ex, eyy = self.focus_pts.get("_eyes", (1120, 1180))
                k = min(1.0, (t - te) / 0.4)
                for dx in (-22, 22):
                    (sx, sy), r = v.to(ex + dx, eyy), max(3, int(9 * v.z))
                    gl = Image.new("RGBA", cv.size, (0, 0, 0, 0))
                    ImageDraw.Draw(gl).ellipse((sx - r * 3, sy - r * 3, sx + r * 3, sy + r * 3), fill=(255, 220, 80, int(90 * k)))
                    cv.alpha_composite(gl.filter(ImageFilter.GaussianBlur(r)))
                    ImageDraw.Draw(cv).ellipse((sx - r * 1.4, sy - r * 0.8, sx + r * 1.4, sy + r * 0.8), fill=(255, 236, 120, int(255 * k)))
        for ln in (self.spec.get("lion") or []):  # [CHANGED] the lioness inside the scene (walk / run / stand / hide in the bushes)
            self._draw_lion(cv, v, t, ln)
        if self.spec.get("barrier"):  # [CHANGED] gendarmerie road block across the street
            bx0, by = v.to(80, 1440)
            bx1, _ = v.to(1220, 1440)
            hh_ = max(8, int(36 * v.z))
            dr_ = ImageDraw.Draw(cv)
            for (px, py) in (v.to(150, 1440), v.to(1150, 1440)):
                dr_.rectangle((px - hh_ * 0.35, py, px + hh_ * 0.35, py + hh_ * 5), fill=(220, 220, 230), outline=OUT, width=3)
            seg = max(10, int((bx1 - bx0) / 12))
            for i_, x_ in enumerate(range(int(bx0), int(bx1), seg)):
                dr_.rectangle((x_, by, min(bx1, x_ + seg), by + hh_), fill=(230, 40, 50) if i_ % 2 == 0 else (245, 245, 245))
            dr_.rectangle((bx0, by, bx1, by + hh_), outline=OUT, width=4)
            sx_, sy_ = v.to(650, 1300)
            dr_.rounded_rectangle((sx_ - hh_ * 5, sy_ - hh_ * 1.2, sx_ + hh_ * 5, sy_ + hh_ * 1.2), hh_ // 2, fill=(230, 40, 50), outline=OUT, width=4)
            from art import font as _ft
            dr_.text((sx_, sy_), "JANDARMA • GİRİŞ YOK", font=_ft(max(10, int(hh_ * 0.9))), fill=(255, 255, 255), anchor="mm")
        bed = self._bed_angle(t)
        if avel_x is not None and actor_cb and bed is not None:  # [CHANGED] Avel lies in bed under the blanket, then sits up
            ang, k = bed
            hip = (avel_x, AVEL_FEET - self.avel_h * 0.45)
            pil = self.focus_pts.get("_pillow", (230, 1330))
            sc_ = 1 - 0.22 * k  # lying Avel shrinks a little so he fits the mattress
            dx, dy = (pil[0] + self.avel_h * 0.41 * sc_ - avel_x) * k, (pil[1] - hip[1]) * k
            ps, pt = v.to(*hip), v.to(hip[0] + dx, hip[1] + dy)
            cut_x = v.to(self.focus_pts.get("_bed_end", 640), 0)[0]
            def cb_bed(c, x, y, h, ang=ang, ps=ps, pt=pt, cut_x=cut_x, sc_=sc_):
                tmp = Image.new("RGBA", c.size, (0, 0, 0, 0))
                actor_cb(tmp, x, y, h)
                tmp = tmp.rotate(ang, center=ps, translate=(pt[0] - ps[0], pt[1] - ps[1]), resample=Image.BICUBIC)
                if sc_ < 0.999:  # scale about the hip target
                    bb = tmp.getbbox()
                    if bb:
                        part = tmp.crop(bb)
                        part = part.resize((max(1, int(part.width * sc_)), max(1, int(part.height * sc_))), Image.BICUBIC)
                        tmp = Image.new("RGBA", c.size, (0, 0, 0, 0))
                        tmp.alpha_composite(part, (int(pt[0] + (bb[0] - pt[0]) * sc_), int(pt[1] + (bb[1] - pt[1]) * sc_)))
                if ang > 30:  # legs past the foot of the bed are under the covers
                    tmp.paste((0, 0, 0, 0), (int(cut_x), 0, c.width, c.height))
                c.alpha_composite(tmp)
            fx_, fy_ = v.to(avel_x, AVEL_FEET)
            _lit_actor(cv, cb_bed, fx_, fy_, self.avel_h * v.z, st["mood"], t, self.focus_pts.get("_rim"), shadow=ang < 20)
            if ang > 40:  # blanket pulled up to his chest
                bl = self.focus_pts.get("_blanket", (300, 1340, 655, 1580))  # x0, top at the edges, x1, bottom
                x0w, topw, x1w, botw = bl
                hump = 95 * min(1.0, (ang - 40) / 30)  # the body under the covers
                pts = [v.to(x, topw - hump * math.sin(math.pi * (x - x0w) / (x1w - x0w)) ** 0.7) for x in
                       [x0w + (x1w - x0w) * i / 24 for i in range(25)]]
                pts += [v.to(x1w + 8, botw), v.to(x0w - 8, botw)]
                dr_ = ImageDraw.Draw(cv)
                dr_.polygon(pts, fill=(124, 108, 240), outline=OUT, width=max(3, int(5 * v.z)))
                dr_.line([v.to(x0w + 40, topw + 60), v.to(x1w - 50, topw + 40)], fill=(100, 86, 210), width=max(2, int(6 * v.z)))
        elif avel_x is not None and actor_cb:
            fx_, fy_ = v.to(avel_x, AVEL_FEET)
            _lit_actor(cv, actor_cb, fx_, fy_, self.avel_h * v.z, st["mood"], t, self.focus_pts.get("_rim"))  # [CHANGED] lit, grounded
        if self.spec.get("drive"):  # [CHANGED] night drive: street lights sweep across the cabin
            ph = (t * 0.85) % 1.0
            x = int(-cv.width * 0.6 + ph * cv.width * 2.2)
            sw = Image.new("RGBA", cv.size, (0, 0, 0, 0))
            ImageDraw.Draw(sw).polygon([(x, 0), (x + 260, 0), (x + 60, cv.height), (x - 200, cv.height)], fill=(255, 214, 140, 46))
            cv.alpha_composite(sw.filter(ImageFilter.GaussianBlur(40)))
        if avel_x is not None:  # [FIX] head anchor for every Avel shot (was only set in the drive branch → bubbles vanished)
            head = v.to(avel_x + 20, AVEL_FEET - self.avel_h * 0.80)
            self.head = (head[0], head[1], self.avel_h * v.z)
        if self.fg is not None and not self.focus_pts.get("_fg_behind_avel"):  # [CHANGED] dashboard / wheel etc. in front of Avel
            cv.alpha_composite(v.crop(self.fg))
        mood_focus = self.focus_pts.get(st["focus"]) if st["focus"] in self.focus_pts else focus
        _fx(cv, st["fx"], v, t, u, mood_focus, head, self.focus_pts.get("_window"))
        ms = self.focus_pts.get("_mood_scale", 1.0)  # [CHANGED] 3D plates are already lit: lighter mood tint
        if st["mood_from"] is not None and t - st["mood_t"] < 0.45:
            k = (t - st["mood_t"]) / 0.45
            _apply_mood(cv, st["mood_from"], (1 - k) * (1.0 if st["mood_from"] == "alarm" else ms), t)
            _apply_mood(cv, st["mood"], k * (1.0 if st["mood"] == "alarm" else ms), t)
        else:
            _apply_mood(cv, st["mood"], 1.0 if st["mood"] == "alarm" else ms, t)
        cv.alpha_composite(_overlay("vignette", 10))
        if abs(v.r) > 0.05:
            rot = cv.rotate(v.r, resample=Image.BILINEAR, expand=False)
            sc = 1 + abs(math.sin(math.radians(v.r))) * 1.9
            ww, hh = int(W / sc), int(H / sc)
            cv.paste(rot.resize((W, H), Image.BILINEAR, box=((W - ww) / 2, (H - hh) / 2, (W + ww) / 2, (H + hh) / 2)), (0, 0))
        return head


def library_sheet(out):
    """contact sheet of every location (for the panel / docs)"""
    from art import font
    names = list(LOCS)
    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * 5, (th + 60) * ((len(names) + 4) // 5)), NAVY0)
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        cv = Image.new("RGBA", (W, H))
        SetRenderer({"loc": n, "avel": None, "mood": None}, 0, 5, lambda w: None).draw(cv, 0.0)
        x, y = (i % 5) * tw, (i // 5) * (th + 60)
        sheet.paste(cv.convert("RGB").resize((tw - 10, th - 10)), (x + 5, y + 5))
        d.text((x + tw / 2, y + th + 25), n, font=font(30), fill=(255, 255, 255), anchor="mm")
    sheet.save(out)
