"""EXAMPLE episode for the Minik Yuvalar 2D engine: hamster.
Shows the contract: camera(t, T), draw(c, t, T), LABELS(T), SFX(T), ANIMAL_BOX(t, T), COVER_T.
World = 1080 x 1920 coordinates; T gives sentence/word times from the real voice (T.s(i), T.e(i), T.w(i, 'word'))."""
import math, random
import cairocffi as cairo
from m2d import rgb, clamp, ease, back_out, lerp, pop, poly, ell, line, scaled, stress, zzz, hearts, puff, OUT, LW, W, H

# ---------- world geometry ----------
TFL, TFR, TFB, TFT = 140, 940, 1185, 760     # tank front left/right/bottom/top
DX, DY = 70, -110                              # depth offset
FLOOR_MID = TFB + DY*0.45                      # y where objects stand (mid depth)

random.seed(4)
FLAKES = [(random.uniform(0, 1), random.uniform(0, 1), random.uniform(6, 14), random.uniform(0, 3.14),
           random.choice(['#E9D3A6', '#D9BD86', '#F4E4C1', '#C9A66B'])) for _ in range(420)]

def room(c):
    c.set_source_rgb(*rgb('#CFE3D6')); c.paint()
    # floor
    poly(c, [(-400, 1640), (1480, 1640), (1480, 2400), (-400, 2400)], '#9FB3C4', stroke=False)
    c.set_source_rgb(*OUT); c.set_line_width(4); c.move_to(-400, 1640); c.line_to(1480, 1640); c.stroke()
    # rug
    poly(c, [(-100, 1760), (1180, 1760), (1300, 2300), (-220, 2300)], '#C7B9A0')
    # picture frame
    poly(c, [(110, 230), (390, 230), (390, 450), (110, 450)], '#5A3A22')
    poly(c, [(130, 250), (370, 250), (370, 430), (130, 430)], '#1F4E8C', lw=3)
    ell(c, 270, 345, 70, 60, '#F28C28', lw=4)
    ell(c, 245, 345, 30, 30, '#1F4E8C', stroke=False)
    # window
    poly(c, [(730, 210), (1100, 210), (1100, 660), (730, 660)], '#F4F1E8')
    poly(c, [(755, 235), (1075, 235), (1075, 635), (755, 635)], '#BFE3F2', lw=4)
    ell(c, 840, 600, 110, 70, '#7DBE6A', lw=4)
    ell(c, 1010, 610, 90, 55, '#6AAE5A', lw=4)
    poly(c, [(755, 560), (1075, 560), (1075, 635), (755, 635)], '#8CC97A', stroke=False)
    c.set_source_rgb(*OUT); c.set_line_width(6)
    c.move_to(915, 235); c.line_to(915, 635); c.move_to(755, 430); c.line_to(1075, 430); c.stroke()
    poly(c, [(720, 655), (1110, 655), (1110, 685), (720, 685)], '#FFFFFF')

def cabinet(c):
    poly(c, [(80, 1195), (1000, 1195), (1000, 1660), (80, 1660)], '#D8A877')
    poly(c, [(80, 1195), (1000, 1195), (1070, 1085), (150, 1085)], '#B98A5E')
    poly(c, [(1000, 1195), (1070, 1085), (1070, 1560), (1000, 1660)], '#C2915F')
    for x0 in (105, 405, 705):
        poly(c, [(x0, 1225), (x0+270, 1225), (x0+270, 1635), (x0, 1635)], '#D9AC7C', lw=4)
    # plant on cabinet back-right
    poly(c, [(1000, 1080), (1050, 1080), (1042, 1125), (1008, 1125)], '#C46A3A', lw=4)
    for a in (-0.7, -0.3, 0.1, 0.5):
        c.move_to(1025, 1082); c.curve_to(1025+math.sin(a)*40, 1040, 1025+math.sin(a)*70, 1010, 1025+math.sin(a)*80, 990)
        c.set_source_rgb(*rgb('#4E8F4A')); c.set_line_width(10); c.stroke()

def tank_back(c):
    bl, br = (TFL+DX, TFT+DY), (TFR+DX, TFT+DY)
    poly(c, [bl, br, (TFR+DX, TFB+DY), (TFL+DX, TFB+DY)], (0.75, 0.88, 0.92, 0.55), stroke=False)
    poly(c, [(TFL, TFB), (TFR, TFB), (TFR+DX, TFB+DY), (TFL+DX, TFB+DY)], '#7A6048', stroke=False)
    c.set_source_rgba(*OUT, 0.55); c.set_line_width(4)
    c.move_to(TFL+DX, TFT+DY); c.line_to(TFR+DX, TFT+DY); c.line_to(TFR+DX, TFB+DY); c.line_to(TFL+DX, TFB+DY); c.close_path(); c.stroke()

def bedding(c, b, t):
    if b <= 0: return
    h = 85*b
    top = [(TFL, TFB-h), (TFR, TFB-h), (TFR+DX, TFB+DY-h), (TFL+DX, TFB+DY-h)]
    poly(c, top, '#EBD7AC', stroke=False)
    for fx, fy, s, a, col in FLAKES[:300]:
        x = lerp(TFL, TFR, fx) + DX*fy; y = TFB - h + DY*fy
        c.save(); c.translate(x, y); c.rotate(a); c.rectangle(-s/2, -s/4, s, s/2)
        c.set_source_rgb(*rgb(col)); c.fill(); c.restore()

def bedding_front(c, b):
    if b <= 0: return
    h = 85*b
    poly(c, [(TFL, TFB-h), (TFR, TFB-h), (TFR, TFB), (TFL, TFB)], '#E2C58F', stroke=False)
    for fx, fy, s, a, col in FLAKES[300:]:
        x = lerp(TFL+6, TFR-6, fx); y = TFB - fy*h
        c.save(); c.translate(x, y); c.rotate(a); c.rectangle(-s/2, -s/4, s, s/2)
        c.set_source_rgb(*rgb(col)); c.fill(); c.restore()

def tank_front(c):
    poly(c, [(TFL, TFT), (TFR, TFT), (TFR, TFB), (TFL, TFB)], (0.8, 0.92, 0.96, 0.18), stroke=False)
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for x0 in (230, 280):
        c.move_to(x0, 830); c.line_to(x0-50, 930); c.stroke()
    c.move_to(820, 820); c.line_to(790, 870); c.stroke()
    c.set_source_rgb(*OUT); c.set_line_width(9); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.rectangle(TFL, TFT, TFR-TFL, TFB-TFT); c.stroke()
    c.move_to(TFL, TFT); c.line_to(TFL+DX, TFT+DY); c.line_to(TFR+DX, TFT+DY); c.line_to(TFR, TFT)
    c.move_to(TFR+DX, TFT+DY); c.line_to(TFR+DX, TFB+DY); c.line_to(TFR, TFB); c.stroke()

def hamster(c, x, y, s=1.0, face=1, phase=0.0, run=0.0, sleep=False, squash=0.0):
    c.save(); c.translate(x, y); c.scale(face*s, s)
    bob = -abs(math.sin(phase*2))*8*run
    c.translate(0, bob)
    sq = 1 + squash
    # feet
    for i, fx in enumerate((-30, 25)):
        off = math.sin(phase*2 + i*math.pi)*10*run
        ell(c, fx+off, -6, 16, 9, '#E79A9A', lw=4)
    c.save(); c.scale(1/sq, sq)
    # tail
    ell(c, -62, -38, 10, 8, '#E8A35A', lw=4)
    # body
    ell(c, 0, -45, 68, 46, '#E8A35A')
    c.save(); c.translate(0, -45); c.scale(68, 46); c.arc(0, 0, 1, 0, 2*math.pi); c.restore()
    c.save(); c.clip()
    ell(c, 18, -18, 50, 26, '#FFF1DC', stroke=False)
    ell(c, -20, -78, 30, 14, '#D98C45', stroke=False)
    c.restore()
    c.save(); c.translate(0, -45); c.scale(68, 46); c.arc(0, 0, 1, 0, 2*math.pi); c.restore()
    c.set_source_rgb(*OUT); c.set_line_width(LW); c.stroke()
    # ears
    ell(c, 18, -88, 14, 13, '#E8A35A', lw=4); ell(c, 18, -88, 7, 6, '#F3B3B3', stroke=False)
    ell(c, 42, -82, 13, 12, '#E8A35A', lw=4); ell(c, 42, -82, 6, 5, '#F3B3B3', stroke=False)
    # cheek
    ell(c, 50, -38, 14, 9, '#F6B9A8', stroke=False)
    # eye
    if sleep:
        c.set_source_rgb(*OUT); c.set_line_width(4); c.arc(44, -60, 8, 0.2, math.pi-0.2); c.stroke()
    else:
        ell(c, 46, -60, 9, 10, '#151515', stroke=False); ell(c, 49, -64, 3, 3, '#FFFFFF', stroke=False)
    # nose
    ell(c, 67, -48, 6, 5, '#E77A8A', lw=3)
    c.set_source_rgb(*OUT); c.set_line_width(2)
    for dy in (-4, 4):
        c.move_to(66, -46+dy); c.line_to(90, -48+dy*2); c.stroke()
    c.restore(); c.restore()

WHEEL = (770, 900, 135)
def wheel_back(c, sc, ang):
    if sc <= 0: return
    x, y, r = WHEEL
    c.save(); c.translate(x, FLOOR_MID-20); c.scale(sc, sc); c.translate(-x, -(FLOOR_MID-20))
    poly(c, [(x-10, y), (x+10, y), (x+60, FLOOR_MID-10), (x+30, FLOOR_MID-10)], '#4A90C8', lw=4)
    ell(c, x, y, r, r, '#9DD0F0', lw=7)
    ell(c, x, y, r-22, r-22, '#CBE7F7', lw=4)
    c.set_source_rgb(*rgb('#4A90C8')); c.set_line_width(7)
    for i in range(8):
        a = ang + i*math.pi/4
        c.move_to(x, y); c.line_to(x+math.cos(a)*(r-22), y+math.sin(a)*(r-22)); c.stroke()
    ell(c, x, y, 14, 14, '#4A90C8', lw=4)
    c.restore()

def wheel_front(c, sc):
    if sc <= 0: return
    x, y, r = WHEEL
    c.save(); c.translate(x, FLOOR_MID-20); c.scale(sc, sc); c.translate(-x, -(FLOOR_MID-20))
    poly(c, [(x-10, y), (x+10, y), (x-30, FLOOR_MID+5), (x-60, FLOOR_MID+5)], '#4A90C8', lw=4)
    c.restore()

HOUSE = (330,)
def house(c, sc, by):
    if sc <= 0: return
    x = 330
    c.save(); c.translate(x, by); c.scale(sc, sc)
    c.move_to(-120, 0); c.line_to(-120, -60); c.curve_to(-120, -150, 120, -150, 120, -60); c.line_to(120, 0); c.close_path()
    c.set_source_rgb(*rgb('#A0683E')); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(LW); c.stroke()
    c.move_to(-60, 0); c.line_to(-60, -45); c.curve_to(-60, -100, 60, -100, 60, -45); c.line_to(60, 0); c.close_path()
    c.set_source_rgb(*rgb('#3B2416')); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(4); c.stroke()
    c.set_source_rgba(*rgb('#7E4E2C'), 1); c.set_line_width(5)
    for xx in (-95, 85):
        c.move_to(xx, -30); c.line_to(xx, -90); c.stroke()
    c.restore()

def house_front_arch(c, sc, by):
    if sc <= 0: return
    c.save(); c.translate(330, by); c.scale(sc, sc)
    c.move_to(-120, 0); c.line_to(-60, 0); c.line_to(-60, -45); c.curve_to(-60, -100, 60, -100, 60, -45); c.line_to(60, 0)
    c.line_to(120, 0); c.line_to(120, -60); c.curve_to(120, -150, -120, -150, -120, -60); c.close_path()
    c.set_source_rgb(*rgb('#A0683E')); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(LW); c.stroke()
    c.set_source_rgb(*rgb('#7E4E2C')); c.set_line_width(5)
    for xx in (-95, 85):
        c.move_to(xx, -30); c.line_to(xx, -90); c.stroke()
    c.restore()

def bottle(c, yoff):
    if yoff is None: return
    x = 560
    c.save(); c.translate(0, yoff+60)
    poly(c, [(x-30, 700), (x+30, 700), (x+30, 880), (x-30, 880)], (0.75, 0.9, 1.0, 0.9))
    poly(c, [(x-26, 760), (x+26, 760), (x+26, 876), (x-26, 876)], '#5BB4E8', stroke=False)
    poly(c, [(x-34, 690), (x+34, 690), (x+34, 712), (x-34, 712)], '#E05A47', lw=4)
    poly(c, [(x-8, 880), (x+8, 880), (x+5, 950), (x-5, 950)], '#B8C4CC', lw=4)
    ell(c, x, 952, 7, 7, '#B8C4CC', lw=3)
    c.restore()

def bowl(c, sc, by):
    if sc <= 0: return
    c.save(); c.translate(560, by); c.scale(sc, sc)
    c.move_to(-60, -35); c.line_to(60, -35); c.line_to(48, 0); c.line_to(-48, 0); c.close_path()
    c.set_source_rgb(*rgb('#F1F1EE')); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(5); c.stroke()
    ell(c, 0, -35, 60, 12, '#C9A15C', lw=5)
    for i in range(9):
        ell(c, -40+i*10, -38-(i % 3)*3, 6, 4, ['#E0B56A', '#B8863E', '#D9C27A'][i % 3], stroke=False)
    c.restore()


# ---------------- episode logic ----------------
# sentence index → what happens. 0 hook, 1 problem, 2 'Geri saralım', 3 cause+fix, 4 follow CTA, 5-6 fixes,
# 7 happy, 8 twist, 9 its cost, 10 'Geri saralım', 11 fix, 12 payoff, 13 share CTA
def state(t, T):
    S = dict(wheel=0, wscale=1.0, bed=0, house=0, bottle=None, hx=520, hy=FLOOR_MID, face=1, phase=0, run=0, squash=0,
             inwheel=False, ang=0, night=0, stress=False, sleep=False, hearts=False, hidden=0)
    i = T.at(t)
    S['wheel'] = pop(t, T.w(3, 'çark'))
    S['bed'] = ease((t - T.w(5, 'talaş')) / 1.2)
    S['house'] = pop(t, T.w(6, 'yuva')); S['bottle'] = None if t < T.w(6, 'su') else lerp(-500, 0, back_out((t - T.w(6, 'su')) / 0.6))
    if i == 0:                                          # dropped into the empty tank
        k = clamp((t - 0.4) / 0.55); S['hy'] = lerp(500, FLOOR_MID, k * k); land = t - 0.95
        S['squash'] = 0.22 * math.exp(-land * 6) * math.cos(land * 18) if land > 0 else -0.1
    elif i == 1:                                        # night: tries to climb out
        lt = t - T.s(1); p = lt * 1.6; S['hx'] = 520 + math.sin(p * math.pi) * 300; S['face'] = 1 if math.cos(p * math.pi) > 0 else -1
        S['phase'] = lt * 14; S['run'] = 1; S['stress'] = True; S['night'] = ease(lt / 0.6)
        S['hy'] = FLOOR_MID - max(0, abs(math.sin(p * math.pi)) - 0.85) / 0.15 * 120
    elif i in (3, 4):                                   # runs into the new wheel and keeps running
        t0 = T.w(3, 'çark') + 0.3
        if t < t0 + 1.0: S['hx'] = lerp(400, WHEEL[0], ease((t - t0) / 1.0)); S['phase'] = t * 10; S['run'] = 1 if t > t0 else 0
        else: S['inwheel'] = True; S['hx'] = WHEEL[0]; S['hy'] = WHEEL[1] + WHEEL[2] - 14; S['phase'] = t * 16; S['run'] = 1; S['ang'] = -(t - t0) * 5
    elif i in (5, 6):
        S['hx'] = lerp(520, 330, ease((t - T.s(6)) / 1.5)); S['face'] = -1; S['phase'] = t * 10; S['run'] = 1 if T.s(6) < t < T.s(6) + 1.5 else 0
    elif i == 7:
        S['hx'] = 470; S['hearts'] = True
    elif i in (8, 9):                                   # twist: tiny wheel, back bent
        S['wscale'] = lerp(1.0, 0.62, ease((t - T.s(8)) / 0.5)); S['inwheel'] = True; S['hx'] = WHEEL[0]
        S['hy'] = WHEEL[1] + WHEEL[2] * S['wscale'] - 14; S['squash'] = 0.18; S['phase'] = t * 8; S['run'] = 0.6; S['stress'] = True
    elif i >= 11:
        S['wscale'] = lerp(0.62, 1.0, back_out((t - T.w(11, 'büyük')) / 0.5)) if i == 11 else 1.0
        S['inwheel'] = True; S['hx'] = WHEEL[0]; S['hy'] = WHEEL[1] + WHEEL[2] * S['wscale'] - 14; S['phase'] = t * 16; S['run'] = 1; S['ang'] = -t * 5
        if i == 13: S['inwheel'] = False; S['hx'] = 330; S['hy'] = FLOOR_MID - 85; S['sleep'] = True; S['run'] = 0
    return S

def draw(c, t, T):
    S = state(t, T)
    room(c); cabinet(c); tank_back(c); bedding(c, S['bed'], t)
    fy = FLOOR_MID - 85 * S['bed']
    bottle(c, S['bottle'])
    if S['wheel'] > 0:
        x, y, r = WHEEL
        c.save(); c.translate(x, FLOOR_MID - 20); c.scale(S['wscale'], S['wscale']); c.translate(-x, -(FLOOR_MID - 20)); wheel_back(c, S['wheel'], S['ang']); c.restore()
    if S['house'] > 0: house(c, S['house'], fy + 18)
    if S['sleep']: hamster(c, S['hx'], fy + 10, 0.85, 1, 0, 0, True, 0.05)
    else: hamster(c, S['hx'], S['hy'] if S['inwheel'] else S['hy'] - (FLOOR_MID - fy), 1.0, S['face'], S['phase'], S['run'], False, S['squash'])
    if S['wheel'] > 0:
        x = WHEEL[0]; c.save(); c.translate(x, FLOOR_MID - 20); c.scale(S['wscale'], S['wscale']); c.translate(-x, -(FLOOR_MID - 20)); wheel_front(c, 1); c.restore()
    bedding_front(c, S['bed']); tank_front(c)
    if S['stress']: stress(c, S['hx'], S['hy'] - 120, t)
    if S['hearts']: hearts(c, S['hx'], fy - 150, t)
    if S['sleep']: zzz(c, 400, fy - 110, t)
    puff(c, WHEEL[0], WHEEL[1], t - T.w(3, 'çark')); puff(c, 330, fy - 60, t - T.w(6, 'yuva'))
    if S['night'] > 0:                                  # night tint in world space
        c.rectangle(-2000, -2000, 6000, 6000); c.set_source_rgba(0.04, 0.07, 0.22, 0.55 * S['night']); c.fill()

# every sentence gets its own framing (cx, cy, zoom); a slow push inside the sentence
CAMS = {0: (520, 1000, 1.55), 1: (560, 960, 1.15), 3: (740, 920, 1.5), 4: (600, 1000, 1.25), 5: (560, 1060, 1.4), 6: (380, 1000, 1.45),
        7: (520, 1000, 1.1), 8: (770, 940, 1.7), 9: (700, 960, 1.35), 11: (770, 930, 1.45), 12: (620, 980, 1.2), 13: (560, 980, 1.0)}
def camera(t, T):
    i = T.at(t); a, b = T.span(i); cx, cy, z = CAMS.get(i, (560, 980, 1.0))
    return cx, cy, z * (1 + 0.04 * ease((t - a) / max(0.1, b - a)))

def ANIMAL_BOX(t, T):
    S = state(t, T); return (S['hx'] - 110, S['hy'] - 140, S['hx'] + 110, S['hy'] + 20)

def LABELS(T):
    return [(T.w(3, 'çark'), T.e(4), 'ÇARK', 820, 690, '#8E6CF0'), (T.w(5, 'talaş'), T.e(5), 'TALAŞ', 560, 860, '#3FBF6A'),
            (T.w(6, 'yuva'), T.e(6), 'YUVA', 330, 800, '#F08A24'), (T.w(8, 'küçük'), T.e(9), 'KÜÇÜK ÇARK', 770, 700, '#E8502E')]

def SFX(T):
    return [(0.95, 'thump'), (T.w(3, 'çark'), 'pop'), (T.w(5, 'talaş'), 'pop'), (T.w(6, 'yuva'), 'pop'), (T.w(6, 'su'), 'pop'),
            (T.s(8) + 0.3, 'bad'), (T.w(11, 'büyük'), 'pop'), (T.s(13), 'chime')]

COVER_T = 0.9
