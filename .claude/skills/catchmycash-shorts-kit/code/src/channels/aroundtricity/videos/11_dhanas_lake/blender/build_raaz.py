"""R, the hook of the short version "Raaz" (reel frames 0-322). Night on the lake. A big sign with bulbs, CHANDIGARH in three scripts, goes out: power cut. Then lightning shoots UP out of the middle of the lake and switches the letters on, one after the other. A dam rises out of the water: no. A power house: no. The camera flies over the letters into the mist, where a golden "?" lights up.
The answer (the floating solar plant) is not in this scene at all. Real: the shape of the lake and its banks. Illustration: everything else; sign, lightning, dam and power house are symbols.
Word times of the voice (frames, v2/audio/place_raaz.py): Chandigarh 5, jiska 50, bijli 126, banti 134, na kisi dam 191-203, hai 221, na kisi power house 237-249, se 262, toh 280, kahan 299, se 308.
  blender -b --python build_raaz.py  ->  raaz.blend, raaz_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, real, lake, spray, town, storm, suspects
from lib import Mesh, settle
from kit import NG
from parts import node_mat, sattr, mix
from land import *
from real import *
F0, F1 = 0, 322; SC, C = land.scene('R Raaz', F0, F1); FR = range(F0, F1 + 1); setup(); ground_mat(); water_mat(film=lambda f: .5, ior=1.5, calm=.60, tint='#123038', green='#1E4A4A', deep='#0E2C38'); town.materials(); suspects.materials(); storm.materials(20.0, 10.0); spray.spray_mat(); foam_mat()
UP, OFF = 125, 160                                                  # lightning: first frame, last frame
DAM, POWER, ASK = (187, 228), (234, 271), 297                       # comes up, goes down; the "?" starts to light up
DAMX, POWX = 214, 258                                               # the red crosses
CY, XF, BX, BY = 6.0, 46.0, 68.0, 7.75;      # middle and place of the sign; foot of the lightning: in front of the sign, in line with the gap between D and I
NEAR = lambda a, b: 84 < a < 190 and abs(b - 8) < 70
flick = lambda f: .80 + .20 * math.sin(f * 2.4) * math.sin(f * 1.13 + 1) + (.50 if f in (134, 141, 142, 150) else 0)
def power(f): return 0.0 if f < UP or f > OFF + 4 else (1.9 * math.exp(-(f - UP) / 4.0) + 1.0) * flick(f) * (1 - smooth((f - OFF + 5) / 8))
hint = lambda f: smooth((f - 50) / 8) * (.35 + .95 * max(0.0, math.sin((f - 52) * math.pi / 25)) ** 2) * (1 - smooth((f - 108) / 8)) + 1.5 * smooth((f - 108) / 17) * (1 + .2 * math.sin(f * 2.1)) * (1 - smooth((f - UP - 6) / 24))      # the light deep in the lake: it pulses while nobody knows the name, swells before the strike
ring(lambda f: 1.0 + 2.6 * max(0, f - UP), lambda f: 2.4 * smooth((f - UP) / 2) * math.exp(-max(0, f - UP) / 16), width=1.2, tail=9.0, colour='#5FC8FF', centre=(BX, BY))
lake.plant = lambda home, **k: (0, []); lake.bridge = lambda home, **k: None      # the secret is not in the picture: no panel, no footbridge
lake.world(C, F0, F1, (243.0, 3.0), box=((-345, 150), (-330, 130)), lower=True, life=False, clear=NEAR)
# ------------------------------------------------------------------ the sign
SIGN = json.load(open(os.path.join(HERE, 'sign.json'), encoding='utf-8')); TALL, Z1, Z2, LOW = 1.28, 7.9, 1.75, 1.95      # letters a little taller; base lines of the two rows; size of the lower row
def enamel(name, base, glow, e, rough=.22, metal=0.0):
    m, g, b, o = node_mat(name); on = g.sep(g.n('ShaderNodeObjectInfo').outputs['Color'])[0]; n = noise(g, obj(g), .55, 5.0, .6); g.L.new(g.v('SCALE', tuple(S(base)), g.m('ADD', .72, g.m('MULTIPLY', n, .5))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = .8; b.inputs['Emission Color'].default_value = (*S(glow), 1); g.L.new(g.m('MULTIPLY', on, g.m('ADD', e * .6, g.m('MULTIPLY', n, e * .8))), b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'; M[name] = m
def bulbs_mat(name, colour, e):
    """Col = (order along the letter, place in the chase); the object's colour = (how many are on, brightness, chase)"""
    m, g, b, o = node_mat(name); u, k, _ = g.sep(sattr(g, 'Col')[0]); fr, br, ph = g.sep(g.n('ShaderNodeObjectInfo').outputs['Color']); ch = g.m('LESS_THAN', g.m('ABSOLUTE', g.m('SUBTRACT', k, ph)), .1); on = g.m('MULTIPLY', g.m('LESS_THAN', u, fr), g.m('MULTIPLY', br, g.m('ADD', .62, g.m('MULTIPLY', ch, .75)))); b.inputs['Base Color'].default_value = (*S('#C9B79A'), 1); b.inputs['Roughness'].default_value = .12; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Emission Color'].default_value = (*S(colour), 1); g.L.new(g.m('MULTIPLY', on, e), b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'; M[name] = m
enamel('enamel', '#C20A12', '#FF1206', .42); enamel('trim', '#E9E2D0', '#FFC878', .30, .35); enamel('neon', '#F4EFE0', '#FFD58A', 3.2, .3); enamel('gold', '#FFA400', '#FF9400', .26, .24, .35); enamel('goldtrim', '#FFF1CF', '#FFDE96', .5, .3); bulbs_mat('bulb', '#FFB23C', 7.5); bulbs_mat('askbulb', '#FFC23E', 7.0)
M['board'] = mat('Board', S('#0B2C38'), .35, coat=.7); M['steel'] = mat('Steel', S('#4C565C'), .42, metal=.7); M['deck'] = mat('Deck', S('#3A4145'), .6, noise=.3, nscale=2.0); M['edge'] = mat('Deck edge', S('#E8A31C'), .45, coat=.4)
def plate(name, home, shape, at, sx, sz, m, half, offset=0.0, bevel=.05, parent=None):
    """a flat drawing (polygons with holes, metres) as a standing plate that faces the viewer (+x)"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = half; cu.bevel_depth = bevel; cu.bevel_resolution = 2; cu.offset = offset
    for poly in shape:
        for ring_ in poly:
            s = cu.splines.new('POLY'); s.points.add(len(ring_) - 1); s.use_cyclic_u = True
            for p, (a, b) in zip(s.points, ring_): p.co = (a * sx, b * sz, 0, 1)
    cu.materials.append(M[m]); o = bpy.data.objects.new(name, cu); home.objects.link(o); o.location = at; o.rotation_euler = (math.pi / 2, 0, math.pi / 2); o.parent = parent; return o
def bulbs(name, home, P, at, sx, sz, r, m, order, parent=None):
    """order: 0 = from left to right, 1 = from the bottom to the top"""
    k = Mesh(); V = [(a * sx, b * sz) for a, b in P]; lo, hi = min(v[order] for v in V), max(v[order] for v in V)
    for i, (a, b) in enumerate(V): k.ball((0, a, b), r, m, 10, 6, (.02 + .96 * (V[i][order] - lo) / (hi - lo + 1e-6), (i % 4) / 4, 0))
    o = k.build(name, home, shade=True); o.location = at; o.parent = parent; o.visible_shadow = False; return o
T_ON = [.5 + .7 * i for i in range(10)]; T_CUT = [43 + .8 * (9 - i) for i in range(10)]; T_HIT = [UP + 4 + 2 * i for i in range(10)]
def lit(i, f):
    if f < T_CUT[i]: return (.66 + .34 * smooth((f - T_ON[i]) / 2)) * (.93 + .07 * math.sin(f * 1.7 + i * 2.1))
    if f < T_CUT[i] + 7: return (.15, .75, .0, .45, .08, .22, .0)[int(f - T_CUT[i])]
    if f < T_HIT[i]: return .16 if (i, f) in ((4, 70), (4, 71), (4, 74), (7, 92), (7, 93), (1, 104)) else 0.0
    return (1.0 + .9 * math.exp(-(f - T_HIT[i]) / 3.5)) * (.95 + .05 * math.sin(f * 1.3 + i))
def keyed(o, fn):
    for f in FR: o.color = (*fn(f), 1.0); o.keyframe_insert('color', frame=f)
tops, pts = [], {}
for i, L in enumerate(SIGN['letters']):
    x0, x1 = L['x']; cx = (x0 + x1) / 2; at = (XF, CY, Z1); a = plate(f'Letter {i} {L["c"]}', C['Things'], L['shape'], at, 1, TALL, 'enamel', .42); b = plate(f'Trim {i}', C['Things'], L['shape'], (XF - .34, CY, Z1), 1, TALL, 'trim', .30, .16, .04); u = bulbs(f'Bulbs {i}', C['Things'], L['bulbs'], (XF + .56, CY, Z1), 1, TALL, .19, 'bulb', 0)
    for o in (a, b): keyed(o, lambda f, i=i: (lit(i, f), 0, 0))
    keyed(u, lambda f, i=i: (1.01 if f < T_HIT[i] else clamp((f - T_HIT[i] + 1) / 4, 0, 1.01), lit(i, f), (f // 3 % 4) / 4)); tops.append(Vector((XF, CY + cx, Z1 + SIGN['cap'] * TALL + .2))); pts[f'L{i}'] = (XF, CY + cx, Z1 + SIGN['cap'] * TALL / 2)
    l = parts.light(f'Letter light {i}', SC, 'POINT', (XF + 5.0, CY + cx, Z1 + 3.0), (0, 0, 0), 1.0, 1, '#FFA24E', glossy=False); l.data.shadow_soft_size = 1.4; l.visible_camera = False
    for f in FR: l.data.energy = 800.0 * lit(i, f); l.data.keyframe_insert('energy', frame=f)
ROW = [(SIGN['hindi'], -14.5), (SIGN['punjabi'], 14.5)]; row = lambda f: sum(lit(i, f) for i in (3, 4, 5, 6)) / 4
for q, (w, y) in enumerate(ROW): o = plate(f'Word {q}', C['Things'], w['shape'], (XF + .75, CY + y, Z2), LOW, LOW, 'neon', .16, 0, .03); keyed(o, lambda f: (row(f), 0, 0))
k = Mesh(); k.box((XF - .45, CY - 24.5, .95), (XF + .45, CY + 24.5, 7.25), 'board'); o = k.build('Board', C['Things'], bevel=.18); P = [(y, z) for y in np.arange(-24.0, 24.1, 1.2) for z in (1.35, 6.85)] + [(y, z) for z in np.arange(2.45, 6.0, 1.1) for y in (-24.0, 24.0)]; o = bulbs('Board bulbs', C['Things'], P, (XF + .55, CY, 0), 1, 1, .11, 'bulb', 0); keyed(o, lambda f: (1.01, .55 * row(f), (f // 3 % 4) / 4))
q_ = []                                                            # a rose of bulbs between the two words: Chandigarh, the city of the Rose Garden
for n_, (rr, m_) in enumerate(((.18, 1), (.62, 6), (1.16, 11), (1.72, 16))): q_ += [(rr * (1 + .10 * math.cos(5 * a_)) * math.cos(a_), rr * (1 + .10 * math.cos(5 * a_)) * math.sin(a_)) for a_ in np.linspace(0, TAU, m_, endpoint=False) + n_ * .5]
bulbs_mat('rosebulb', '#FF3E62', 7.0); o = bulbs('Rose', C['Things'], q_, (XF + .55, CY, 4.1), 1, 1, .15, 'rosebulb', 1); keyed(o, lambda f: (1.01, row(f), (f // 3 % 4) / 4))
k = Mesh(); k.box((XF - 4.6, CY - 35.0, -.6), (XF + 2.4, CY + 35.0, .55), 'deck'); k.box((XF + 2.35, CY - 35.0, .12), (XF + 2.47, CY + 35.0, .40), 'edge'); k.build('Deck', C['Things'], bevel=.05); k = Mesh()
for z in (Z1 - .32,): k.box((XF - .55, CY - 34.4, z - .22), (XF + .55, CY + 34.4, z + .22), 'steel')
for i in range(21):
    y = CY - 33.6 + i * 67.2 / 20; k.tube([Vector((XF - .3, y, .5)), Vector((XF - .3, y, Z1 - .3))], [.14, .14], 8, 'steel'); k.tube([Vector((XF - 4.0, y, .5)), Vector((XF - .5, y, Z1 + 5.6))], [.10, .10], 8, 'steel')
    if i < 20: k.tube([Vector((XF - .3, y, .6)), Vector((XF - .3, y + 3.36, Z1 - .5))], [.07, .07], 6, 'steel')
k.build('Frame', C['Things'])
# ------------------------------------------------------------------ the golden question mark in the middle of the lake; hidden until the camera has passed the letters
A = SIGN['ask']; AX, AY, AZ = 0.0, 3.0, 1.3; E = [lib.empty('Ask', C['Things'], (AX, AY, AZ))]; W_ = [plate('Ask face', C['Things'], A['shape'], (0, 0, 0), 1, 1, 'gold', .75, 0, .12, E[0]), plate('Ask trim', C['Things'], A['shape'], (-.6, 0, 0), 1, 1, 'goldtrim', .5, .22, .06, E[0]), bulbs('Ask bulbs', C['Things'], A['bulbs'], (.98, 0, 0), 1, 1, .34, 'askbulb', 1, E[0])]
ask = lambda f: smooth((f - ASK) / 4) * (.55 + .45 * smooth((f - 306) / 5)) * (1 + .5 * math.exp(-max(0, f - 308) / 4.0) * (f >= 308))
for o in W_[:2]: keyed(o, lambda f: (ask(f), 0, 0))
keyed(W_[2], lambda f: (clamp((f - ASK + 1) / 11, 0, 1.01) if f >= ASK else 0.0, 1.0 + .6 * math.exp(-max(0, f - 308) / 4.0) * (f >= 308), (f // 3 % 4) / 4)); k = Mesh(); k.lathe([(.01, .55), (4.6, .55), (4.9, .35), (4.9, -.6)], 48, 'deck'); k.lathe([(4.93, .12), (4.99, .26), (4.93, .40)], 48, 'edge'); o = k.build('Ask float', C['Things']); o.location = (AX, AY, 0); W_.append(o)
for o in W_:
    for f, h in ((F0, True), (289, True), (290, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
for f in range(283, F1 + 1):                                        # it comes up out of the water while the camera flies over the letters
    up_ = -19.5 * (1 - settle((f - 290) / 16)) if f > 290 else -19.5; E[0].rotation_euler[2] = .10 * math.sin((f - 300) * .09); E[0].location.z = AZ + up_ + .12 * math.sin(f * .12); o.location.z = up_; E[0].keyframe_insert('rotation_euler', index=2, frame=f); E[0].keyframe_insert('location', index=2, frame=f); o.keyframe_insert('location', index=2, frame=f)
storm.skirt('Up 2', C['Water'], (AX - 5, AX + 5, AY - 5, AY + 5), 292, 20000, 26, (.5, 5.0), (2.5, 9.0), .011, 10, whole=True)
for nm, at, e_ in (('Ask light', (AX + 8, AY, AZ + 9), 1700.0), ('Ask back', (AX - 5, AY, AZ + 8), 7000.0)):
    l = parts.light(nm, SC, 'POINT', at, (0, 0, 0), 1.0, 1, '#FFB552', glossy=False); l.data.shadow_soft_size = 2.0; l.visible_camera = False
    for f in FR: l.data.energy = e_ * ask(f); l.data.keyframe_insert('energy', frame=f)
# ------------------------------------------------------------------ the strike: out of the middle of the lake, an arm for every letter
K = Vector((BX - 1, BY - .5, 36.0)); HM = C['Things']; storm.bolt('Trunk', HM, (BX, BY, -.4), K, 11, .36, .24, .085, 17, UP, OFF, grow=2, flick=flick)
for j, (dx, dy, dz) in enumerate(((-5, -16.5, 11.5), (-3, 14.5, 14.5), (-9, 2, 18), (2, 8, 10.5), (0, -7.5, 15.5))): storm.bolt(f'Crown {j}', HM, K, K + Vector((dx, dy, dz)), 50 + j, .17, .02, .16, 7, UP + 2, OFF, grow=4, lev=5, bright=.75, hold=.5, flick=flick)
for i, p in enumerate(tops): storm.bolt(f'Arm {i}', HM, K, p, 100 + i, .15, .10, .085, 6, T_HIT[i] - 2, OFF, grow=2, arch=3.0, lev=6, hold=.45, flick=flick); storm.burst(f'Sparks {i}', C['Water'], p, T_HIT[i], 300 + i, 420, 15, r=(.035, .095))
WET = [storm.crown('Crown of water', C['Water'], BX, BY, UP, 15000, 4, v=(6, 13), r=.016), spray.splashes('Boiling', C['Water'], (BX, BY), 7.0, 3500, UP - 14, 9, v=(1.5, 5.0), r=(.015, .045))]; WET[1].hide_render = False
storm.deep_glow(C['Water'], 'Deep glow', BX, BY, lambda f: 1.15 * hint(f), r=44, wide=10.5, core=2.6, ragged=14.0)
for nm, at, e_, s_ in (('Bolt low', (BX, BY, 6), 15000, 2.0), ('Bolt high', (BX, BY, 27), 70000, 5.0), ('Bolt wet', (BX - 7, BY, 5), 2600, 1.5)):
    l = parts.light(nm, SC, 'POINT', at, (0, 0, 0), 1.0, 1, '#9CD4FF', glossy=False); l.data.shadow_soft_size = s_; l.visible_camera = False
    for f in FR: l.data.energy = e_ * (power(f) + (.42 * hint(f) if nm == 'Bolt low' else 0)); l.data.keyframe_insert('energy', frame=f)
storm.only(['Bolt low', 'Bolt high'], WET, False); storm.only(['Bolt wet'], WET, True)
mist(C['Water'], 'Mist', box=(-120, 36, -95, 105), top=15.0, density=.016, h=5.0, scale=.030, clear=.30, colour='#DCEBFF')
# ------------------------------------------------------------------ the two wrong answers: each comes up out of the water, is struck out, goes down again
def family(e): return [o for o in bpy.data.objects if o.parent is e]
def show(obs, a, b):
    for o in obs:
        for f, h in ((F0, True), (a - 1, True), (a, False), (b, False), (b + 1, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
def rise(e, at, t, deep):
    e.location = (*at, -deep)
    for f in range(t[0] - 1, t[1] + 14): e.location.z = -deep * (1 - settle((f - t[0]) / 15)) - deep * smooth((f - t[1]) / 12) ** 1.25; e.keyframe_insert('location', frame=f)
    show(family(e), t[0], t[1] + 12)
DX = 84.0; d, foam = suspects.dam(HM); rise(d, (DX, CY), DAM, 15.5); foam.location = (DX, CY, 0); show(family(foam), DAM[0] + 7, DAM[1] + 5)
p, py = suspects.power_house(HM), CY - 1.2; rise(p, (DX, py), POWER, 31.0)
for n_, (box, t) in enumerate((((DX - 2, DX + 9.5, CY - 12.6, CY + 12.6), DAM), ((DX - 7.5, DX + 5.6, py - 11.5, py + 12.5), POWER))): storm.skirt(f'Up {n_}', C['Water'], box, t[0] + 1, 52000, 6 + n_, (.6, 5.5), (2.0, 11.0), .0115, 9); storm.boil(f'Down {n_}', C['Water'], (box[0] + 1, box[1] - 1, box[2] + 2, box[3] - 2), t[1] + 4, 26000, 16 + n_)
for n_, (hit, t, x, y) in enumerate(((DAMX, DAM, DX + 13.0, CY), (POWX, POWER, DX + 9.5, CY))):
    e = suspects.cross(f'Cross {n_}', HM, (x, y, 7.2), 13.5, 1.75)
    for f in range(hit - 6, t[1] + 14): u = clamp((f - hit + 6) / 6); v = f - hit; s = lerp(2.7, 1.0, u * u) if v < 0 else 1.0 + .13 * math.exp(-v / 3.0) * math.cos(v * 1.1); e.scale = (s, s, s); e.location = (x + 9 * (1 - u), y, 7.2 - 22 * smooth((f - t[1]) / 12) ** 1.25); e.rotation_euler[0] = .10 * math.exp(-max(0, v) / 4.0) * math.sin(v * 1.3) * (v >= 0) + .5 * (1 - u); [e.keyframe_insert(c_, frame=f) for c_ in ('scale', 'location', 'rotation_euler')]
    show(family(e), hit - 5, t[1] + 12); storm.burst(f'Clang {n_}', C['Water'], (x + .6, y, 7.2), hit, 700 + n_, 900, 17, r=(.018, .05), up=-1.2, life=(.15, .50)); pts[f'X{n_}'] = (x, y, 7.2)
# ------------------------------------------------------------------ sky and light
storm.night(SC, power, glow=.70, stars=1.0); mo = parts.light('Moon', SC, 'SUN', (80, -60, 90), (40, 0, 0), .9, 1, '#9FC4FF', 1.5)
fl = parts.light('Front light', SC, 'AREA', (150, -30, 46), (80, 6, 5), 15000.0, 46.0, '#A9C6FF', glossy=False); fl.visible_camera = False; wl = parts.light('Warm light', SC, 'AREA', (128, 46, 20), (84, 6, 6), 1.0, 20.0, '#FFC58A', glossy=False); wl.visible_camera = False
for f in FR: up_ = smooth((f - DAM[0]) / 10) * (1 - smooth((f - POWER[1] - 2) / 10)); fl.data.energy = 15000 + 30000 * up_; wl.data.energy = 12000 * up_; fl.data.keyframe_insert('energy', frame=f); wl.data.keyframe_insert('energy', frame=f)
haze(('leaf', 'bark', 'ground'), lambda f: .9, 243.0, 3.0, 900.0, sunny=(.03, .07, .11), shade=(.022, .05, .085), most=.86)
# ------------------------------------------------------------------ camera: low over the water before the sign; thrown back by the strike; up, so that the letters stand over the dam; then over the letters into the mist
HITS = [(UP, 1.5, 6.0)] + [(t, .22, 2.5) for t in T_HIT] + [(DAM[0] + 4, .5, 5.0), (DAMX, .7, 3.5), (POWER[0] + 4, .5, 5.0), (POWX, .7, 3.5), (308, .25, 4.0)]
sh = lambda f: sum(a * math.exp(-(f - t) / d_) for t, a, d_ in HITS if f >= t)
KEYS = [(0, (121.5, 6.0, 5.2), (XF, 6.0, 11.5), 56.0), (40, (119.0, 6.0, 4.8), (XF, 6.0, 12.0), 55.5), (UP - 1, (115.5, 6.0, 4.4), (XF, 6.0, 14.0), 55.5), (UP + 8, (121.5, 6.0, 6.5), (XF, 6.0, 23.0), 59.0), (158, (121.5, 6.0, 8.5), (XF, 6.0, 19.0), 58.0), (190, (121.5, 4.0, 18.5), (DX, 6.0, 8.0), 55.0), (226, (121.0, 8.5, 18.0), (DX, 6.0, 8.0), 54.0), (250, (121.0, 7.0, 18.0), (DX, 6.0, 9.5), 55.0), (273, (119.5, 4.5, 18.5), (DX - 2, 6.0, 9.5), 55.0), (296, (58.0, 5.0, 25.0), (6.0, 4.0, 10.0), 59.0), (307, (34.0, 4.2, 14.5), (0.0, 3.0, 9.6), 56.0), (F1, (23.5, 3.6, 10.2), (0.0, 3.0, 9.3), 54.0)]
pose = lake.path(KEYS)
def shaken(f): t, D_, az, el, h, fo = pose(f); s = sh(f) * .55; return (t[0], t[1] + s * math.sin(f * 2.9), t[2] + s * math.sin(f * 3.7 + 1)), D_, az, el, h, fo
parts.bake('Camera R', SC, C['Studio'], shaken, F0, F1, None, (.3, 5000))
pts.update(foot=(BX, BY, 0.0), knot=tuple(K), dam=(DX + 2, CY, 13.5), house=(DX - 5, py - 6, 18.0), ask=(AX, AY, AZ + 7.5), askt=(AX, AY, AZ + 15.0)); json.dump({n_: {f: [round(v) for v in kit.pixel('Camera R', f, p_)[:2]] for f in FR} for n_, p_ in pts.items()}, open(os.path.join(HERE, 'raaz_points.json'), 'w'), separators=(',', ':'))
key_values(FR); wet.bloom(SC, 1.6, .28, .62); SC['blur'] = f'{F0}-{F1}'; parts.finish([SC], 'raaz.blend', view='AgX', look='AgX - Medium High Contrast', shutter=.18, clear=24)
