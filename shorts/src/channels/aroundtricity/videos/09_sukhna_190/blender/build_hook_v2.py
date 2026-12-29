"""H, the opening, version 2 (reel frames -18 to 150; file number = reel frame + 100): a wave of mud comes out of the hills towards Sukhna Lake; on the word "190" a dam that is the number 190 drops out of the sky and stops it; then the camera
rises and becomes the tracked camera of map E1, over the same real land.      blender -b --python build_hook_v2.py  ->  hook2.blend, hook_points_v2.json      (version 1, a dam in a green model world: build_hook.py)
"Chandigarh waalo, Sukhna Lake ko bachaane ke liye 190 baandh?"  Real: the land, its colours, the lake's outline and place. Everything else is a dramatisation and the picture says so: silt comes slowly with every monsoon, not as one wave, and there is no such dam."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, dam190
from lib import Mesh
from land import *
UP = 100; F0, F1 = -18 + UP, 150 + UP; SC, C = scene('H Hook', F0, F1); FR = range(F0, F1 + 1); r = np.random.default_rng(8); import real_land as RL; E1 = {int(k): v for k, v in json.load(open(os.path.join(HERE, 'e1_cam.json'))).items()}
HIT, OFF = 84 + UP, (121 + UP, 139 + UP)                         # the dam lands; everything that is not real sinks away
AZ = -27.0; DAM = Vector((.9, 4.1, 0)); ca, sa = math.cos(math.radians(AZ)), math.sin(math.radians(AZ)); SCALE = .92; uv = lambda x, y: (((x - DAM.x) * ca + (y - DAM.y) * sa) / SCALE, (-(x - DAM.x) * sa + (y - DAM.y) * ca) / SCALE); xy = lambda u, v: (DAM.x + SCALE * (u * ca - v * sa), DAM.y + SCALE * (u * sa + v * ca)); gone = lambda f: smooth((f - OFF[0]) / (OFF[1] - OFF[0]))
# ------------------------------------------------------------------ the real land, the lake, its promenade
BOX = (-60, 72, -50, 96); RL.ground(C['Land'], BOX); RL.lake(C['Water']); Q, N = RL.bank(); M['pitch'] = mat('Stone bank', S('#A79E8C'), .9, .35, 14.0, .6); M['walk'] = mat('Promenade walk', S('#E3CDB0'), .85, .10, 6.0)
RL.ribbon(C['Land'], 'Stone bank', Q, N, -.10, .26, -.10, .34, 'pitch'); RL.ribbon(C['Land'], 'Walk', Q, N, .26, .82, .34, .34, 'walk'); RL.ribbon(C['Land'], 'Kerb', Q, N, .24, .31, .39, .39, 'ivory'); RL.ribbon(C['Land'], 'Outer slope', Q, N, .82, 1.3, .34, -.05, 'walk')
near_bank = lambda a, b: np.min(np.hypot(a[:, None] - Q[None, ::4, 0], b[:, None] - Q[None, ::4, 1]), 1) < 1.25
def foot(a, b): u, v = uv(a, b); return (np.abs(u) < 10.6) & (v > -4.8) & (v < 1.9)
golf = lambda a, b: (b + .60 * a < -2.5) & (kit.fbm(a * .32, b * .32, 61, 3) < .43)      # the open lawns south-west of the lake
clear = lambda a, b: near_bank(a, b) | foot(a, b) | golf(a, b)
RL.forest(C['Plants'], r, 150000, (-30, 34, -30, 40), .60, .058, .092, clear, 'Forest near', sway=.02); RL.forest(C['Plants'], r, 210000, (-56, 68, -46, 92), .66, .044, .066, lambda a, b: ((a > -30) & (a < 34) & (b > -30) & (b < 40)) | golf(a, b), 'Forest far'); RL.forest(C['Plants'], r, 60000, (-30, 34, -34, 8), .36, .040, .070, lambda a, b: near_bank(a, b) | foot(a, b) | golf(a, b), 'Parkland', mask='park', sway=.02); RL.town(C['Plants'], r, 260000, (-58, 60, -46, 80), .33, drop=lambda a, b: near_bank(a, b) | foot(a, b))
n = 3000; u0, v0 = r.uniform(-10.5, 10.5, n), r.uniform(-4.8, 1.9, n); a, b = xy(u0, v0); k_ = RL.at(a, b, RL.wet) < .02; a, b = a[k_], b[k_]; q_ = np.floor(np.c_[a, b] / .55).astype(int); _, k_ = np.unique(q_[:, 0] * 1000 + q_[:, 1], return_index=True); a, b = a[k_], b[k_]; n = len(a); stand('Forest closes', C['Plants'], tree_types(), np.c_[a, b, RL.at(a, b) - .02], r.uniform(0, TAU, n), r.uniform(.058, .092, n), r.integers(0, 5, n), .02, t0=OFF[0] + 6 + r.uniform(0, 8, n))
i = np.arange(3, 238, 4); p_ = Q[i] + N[i] * 1.05; n = len(i); stand('Promenade trees', C['Plants'], tree_types(), np.c_[p_, np.full(n, .12)], r.uniform(0, TAU, n), r.uniform(.050, .066, n), r.integers(0, 5, n), .02)
# ------------------------------------------------------------------ the wave of mud: a curling front that runs down to the lake, breaks at the dam and stays behind it as brown water
CP = np.array([(-.06, 0), (.10, .05), (.23, .19), (.29, .40), (.25, .62), (.09, .81), (-.13, .92), (-.31, .90), (-.40, .80), (-.35, .95), (-.17, 1.04), (.13, 1.07), (.52, 1.0), (1.02, .87), (1.7, .72), (2.5, .60), (3.4, .50)], float); NS, NU = 150, 340
def catmull(P, n):
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.linspace(0, L[-1], n); out = []
    for x in t: k = min(int(np.searchsorted(L, x, 'right')) - 1, len(P) - 2); u = (x - L[k]) / (L[k + 1] - L[k]); a, b, c, d = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]; out.append(b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))))
    return np.array(out), t / L[-1]
PR, SS = catmull(CP, NS); UU = np.linspace(-1, 1, NU); LV = dam190.LEVEL; run = kit.pchip([F0, UP, 50 + UP, HIT, HIT + 60], [24.0, 10.0, 6.2, 1.35, 1.35]); tall = kit.pchip([F0, UP, 50 + UP, HIT - 6, HIT + 2, HIT + 10, HIT + 22, F1], [11.0, 18.5, 19.4, 18.0, 15.0, 9.4, 6.0, 5.4]); half = kit.pchip([F0, HIT - 6, HIT + 3, HIT + 12, F1], [25.0, 25.0, 12.0, 8.2, 7.6]); calm = lambda f: smooth((f - HIT + 1) / 20)
def wave(f):                                                     # (u, v, z) of every point, in the dam's own frame
    hw = half(f) + 3.0; u = UU * hw; e = 1 - kit.sm((np.abs(u) - half(f)) / 3.0); t = (f - UP) / 30.0; c = calm(f); big = kit.vn(u * .20 + 3.1, 0 * u + t * .35, 5); h = tall(f) * (.80 + .36 * big * (1 - c) + .10 * c) * e; lip = .45 + 1.15 * kit.vn(u * .62 + 9, 0 * u + t * .8, 11) + .35 * (kit.vn(u * 1.9, 0 * u + t * 1.4, 23) - .5)
    q, z = PR[:, 0][:, None] * np.ones(NU), PR[:, 1][:, None] * np.ones(NU); hang = (q < 0) & (SS[:, None] > .2); q = np.where(hang, q * lip, q); z = np.where(hang & (SS[:, None] < .42), 1 - (1 - z) * (.55 + .75 * lip), z); U = np.broadcast_to(u, q.shape); s = np.broadcast_to(SS[:, None], q.shape); L = s * 34
    n1, n2, n3 = kit.fbm(U * .30 + 4, L * .22 - t * 1.2, 21, 4) - .5, kit.fbm(U * .95 + n_(U, L, t), L * .62 - t * 2.4, 33, 4) - .5, np.abs(kit.fbm(U * 1.7, L * .55 - t * 2.0, 44, 3) - .5); amp = np.minimum(1, s * 14) * (1 - .85 * c); crest = np.exp(-((s - .24) / .10) ** 2); V = run(f) + q * h + amp * (3.6 * n1 + 1.9 * n2 - 1.5 * n3 * (1 + 1.6 * crest)) + 1.6 * (kit.vn(u * .35, 0 * u + t * .5, 71) - .5) * (1 - c); Z = z * h + amp * (1.6 * n2 + 1.5 * n1 + 1.8 * crest * n3) * e; Z = Z * (1 - .55 * kit.sm((s - .82) / .18))
    v1 = 1.35 + s * 21; heap = 1 - kit.sm(((np.abs(U) / 8.4) ** 2.6 + ((v1 - 1.35) / 17.0) ** 2 + .7 * (kit.fbm(U * .22, v1 * .22, 91, 3) - .5) - .55) / .5); V = V * (1 - c) + c * v1; Z = Z * (1 - c) + c * (np.minimum(np.clip(s / .12, 0, 1) * 9, 1) * LV * heap + .16 * n1 * heap - .4 * (1 - heap)); g = gone(f); return U, V, np.maximum(Z * (1 - g) - 2.6 * g, -2.6)
n_ = lambda U, L, t: 1.4 * (kit.vn(U * .5, L * .3 - t, 55) - .5)
def world(f): U, V, Z = wave(f); a, b = xy(U, V); base = np.maximum(RL.at(np.clip(a, -59, 70), np.clip(b, -49, 94)), 0) * (1 - calm(f)) * np.clip((V - run(f)) / 6, 0, 1); return np.stack([a, b, Z * SCALE + base * .6 * (Z > .3)], -1)
def mud():                                                       # wet clay: marbled browns drawn up the face, thin lines of froth, a broken crest
    m, g, b, o = node_mat('Mud wave'); F = value(g, 'Frame', lambda f: f - UP); u, s, h = sattr(g, 'u')[2], sattr(g, 's')[2], g.sep(pos(g))[2]; k = value(g, 'Calm', calm); L = g.m('MULTIPLY', s, 34.0); U = g.m('MULTIPLY', u, value(g, 'Half', lambda f: (half(f) + 3.0) / 13.0)); up_ = g.m('MULTIPLY', F, .055)
    big = noise(g, g.xyz(g.m('MULTIPLY', U, .20), g.m('SUBTRACT', g.m('MULTIPLY', L, .105), up_), g.m('MULTIPLY', F, .006)), 1.0, 7.0, .62, 1.5); st = noise(g, g.xyz(g.m('MULTIPLY', U, .85), g.m('SUBTRACT', g.m('MULTIPLY', L, .22), g.m('MULTIPLY', up_, 1.6)), 3.0), 1.0, 8.0, .66, .9); fine = noise(g, g.xyz(g.m('MULTIPLY', U, 3.2), g.m('SUBTRACT', g.m('MULTIPLY', L, 1.5), g.m('MULTIPLY', up_, 4.0)), 0.0), 1.0, 6.0, .62)
    c = ramp_of(g, g.m('ADD', g.m('MULTIPLY', st, .55), g.m('MULTIPLY', big, .45)), [(.30, '#3B2110'), (.43, '#6B4020'), (.53, '#935C2B'), (.63, '#B27A3C'), (.76, '#CF9C58')]); vein = g.m('SUBTRACT', 1.0, g.step(g.m('ABSOLUTE', g.m('SUBTRACT', st, .5)), .0, .030)); lipm = g.m('MULTIPLY', g.step(s, .15, .24), g.m('SUBTRACT', 1.0, g.step(s, .27, .44))); low = g.m('SUBTRACT', 1.0, g.step(s, .012, .05)); calm_ = g.m('SUBTRACT', 1.0, k)
    froth = g.m('MULTIPLY', calm_, g.m('MAXIMUM', g.m('MAXIMUM', g.m('MULTIPLY', lipm, g.step(g.m('ADD', g.m('MULTIPLY', fine, .6), g.m('MULTIPLY', st, .4)), .47, .60)), g.m('MULTIPLY', low, g.step(fine, .38, .56))), g.m('MULTIPLY', vein, g.m('MULTIPLY', g.step(fine, .45, .62), .55)))); c = mix(g, g.m('MULTIPLY', froth, .85), c, S('#E9CFA2')); c = g.v('SCALE', c, g.m('ADD', .62, g.m('MULTIPLY', g.step(h, -.5, 9.0), .48))); g.L.new(c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .33; b.inputs['Specular IOR Level'].default_value = .5; bump(g, b, g.m('ADD', st, g.m('MULTIPLY', fine, .55)), .8, .30); M['mudwave'] = m
mud(); W0 = world(F0); wv = mesh_from('Mud wave', W0.reshape(-1, 3), grid_faces(NS, NU, True), C['Water'], 'mudwave', attrs={'u': (UU[None] * np.ones((NS, 1)) * 13).ravel(), 's': (SS[:, None] * np.ones(NU)).ravel()}); T3 = list(range(F0, OFF[1] + 4, 3)); wv.shape_key_add(name='Basis'); KEYS = []
for f in T3: k = wv.shape_key_add(name=f'f{f}', from_mix=False); k.data.foreach_set('co', world(f).astype(np.float32).ravel()); KEYS.append(k)
def linear(o):
    a = o.animation_data.action
    for fc in (a.fcurves if hasattr(a, 'fcurves') else a.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for i, k in enumerate(KEYS):
    for j in (i - 1, i, i + 1):
        if 0 <= j < len(T3): k.value = float(i == j); k.keyframe_insert('value', frame=T3[j])
    if i == len(KEYS) - 1: k.value = 1.0; k.keyframe_insert('value', frame=F1)
linear(wv.data.shape_keys)
for f, h in ((F0, False), (OFF[1] + 2, False), (OFF[1] + 3, True)): wv.hide_render = h; wv.keyframe_insert('hide_render', frame=f)
# ------------------------------------------------------------------ what it carries: tree trunks and whole trees; drops that fly off the crest; the burst at the dam
q = random.Random(2); CA = []
for i, h in enumerate(('#5C4330', '#7A5B3E', '#3F2F24')): k = Mesh(); k.tube([Vector((-1.3, 0, 0)), Vector((0, .08 * i, .06)), Vector((1.3, 0, 0))], [.17, .19, .12], 9, 'stone', S(h)); CA.append(k.build(f'Trunk {i}', C['Things'], shade=True))
TR = tree_types(); PICK = []
for i in range(34):
    src = CA[i % 3].data if i % 5 else list(TR.objects)[i % 5].data; o = bpy.data.objects.new(f'Carried {i}', src); C['Things'].objects.link(o); PICK.append((o, q.uniform(-.42, .42), q.choice((.07, .10, .14, .19, .36, .42, .47, .53)) + q.uniform(-.015, .015), q.uniform(1.0, 1.7) * (1 if i % 5 else .11), [q.uniform(-.5, .5), q.uniform(-.6, .6), q.uniform(0, 6)], [q.uniform(-.012, .012), q.uniform(-.012, .012), q.uniform(-.05, .05)]))
[bpy.data.objects.remove(o) for o in CA]
for f in T3:
    P = world(f)
    for o, uu, ss, sc, ro, sp in PICK: i, j = int(np.argmin(np.abs(SS - ss))), int((uu + 1) / 2 * (NU - 1)); p = P[i, j]; o.location = (p[0], p[1], p[2] + .05); o.rotation_euler = [a + b * (f - F0) * (1 - .8 * calm(f)) for a, b in zip(ro, sp)]; o.scale = (sc * (1 - gone(f)) + 1e-3,) * 3; [o.keyframe_insert(x_, frame=f) for x_ in ('location', 'rotation_euler', 'scale')]
DR = ball_types('Mud drops', ('#8A5A2C', '#B9813F', '#E2BE86', '#6E4322'), .5, 'paint', 7, 5); L = []
for _ in range(1500): f = q.uniform(F0 - 20, HIT - 2); u = q.uniform(-13, 13); a, b = xy(u, run(max(F0, f)) - .33 * tall(max(F0, f)) * q.uniform(.6, 1.1)); s_ = q.uniform(3, 9); L.append(dict(p=(a, b, tall(max(F0, f)) * SCALE * q.uniform(.78, .98)), v=(sa * s_ + q.gauss(0, 1), -ca * s_ + q.gauss(0, 1), q.uniform(-1, 5)), t0=f, life=q.uniform(.6, 1.35), g=13, size=q.uniform(.06, .24), pick=q.randrange(4)))
for _ in range(1500): u = q.uniform(-9, 9); a, b = xy(u, q.uniform(.6, 2.2)); s_ = q.gauss(.8, 2.2); vz = q.uniform(5, 17); L.append(dict(p=(a, b, 5.2), v=(-sa * s_ + ca * q.gauss(0, 3), ca * s_ + sa * q.gauss(0, 3), vz), t0=HIT + q.uniform(-1, 9), life=min(1.35, 2 * vz / 17 + .2), g=17, size=q.uniform(.08, .34), pick=q.randrange(4)))
for _ in range(1500): f = q.uniform(F0 - 20, HIT - 1); g_ = max(F0, f); u = q.uniform(-14, 14); a, b = xy(u, run(g_) - q.uniform(.3, 2.0)); s_ = q.uniform(2, 7); vz = q.uniform(2, 8.5); L.append(dict(p=(a, b, .3), v=(sa * s_ + q.gauss(0, 1.2), -ca * s_ + q.gauss(0, 1.2), vz), t0=f, life=2 * vz / 13, g=13, size=q.uniform(.12, .46), pick=q.randrange(4)))
kit.fly('Mud drops', C['Things'], kit.flying('Mud drops', DR), L); DU = ball_types('Dust', ('#D9C6A4', '#C2A97F', '#EFE3CB'), .5, 'cloth', 9, 6); L = []
for _ in range(420): a_ = q.uniform(0, TAU); u, v = 9.4 * math.cos(a_), -1.0 + 1.9 * math.sin(a_); a, b = xy(u, v); s_ = q.uniform(3, 9); L.append(dict(p=(a, b, .2), v=(s_ * (math.cos(a_) * ca - math.sin(a_) * .5 * sa), s_ * (math.cos(a_) * sa + math.sin(a_) * .5 * ca), q.uniform(1.5, 6)), t0=HIT + q.uniform(0, 2), life=q.uniform(.4, .8), g=11, size=q.uniform(.12, .42), pick=q.randrange(3)))
kit.fly('Dust', C['Things'], kit.flying('Dust', DU), L)
# ------------------------------------------------------------------ the dam that is the number: it falls, lands with one short bounce, stands, and sinks away before the map
root = lib.empty('Dam', C['Things'], DAM); root.rotation_euler = (0, 0, math.radians(AZ)); FA = 11; before = set(C['Things'].objects); RD, HO, spots = dam190.build(C['Things'], root, FR, ends=9.7); WET = [o for o in C['Things'].objects if o not in before and any(w in o.name for w in ('all ', 'Foam', 'White water')) and 'wall' not in o.name.lower()]
def drop(f):
    if f < HIT - FA: return 60.0
    if f < HIT: return 36.0 * (1 - ((f - HIT + FA) / FA) ** 2)
    t = f - HIT; return .55 * abs(math.sin(t * .55)) * math.exp(-t * .30) if t < 14 else 0.0
for f in FR: sq = .10 * math.exp(-(f - HIT) * .28) * math.cos((f - HIT) * .9) if f >= HIT else 0.0; root.location.z = drop(f) - 10.5 * SCALE * gone(f); root.scale = (SCALE * (1 + .5 * sq), SCALE * (1 + .5 * sq), SCALE * (1 - sq)); [root.keyframe_insert(x_, frame=f) for x_ in ('location', 'scale')]
for o in WET + [o for o in C['Things'].objects if o in set(RD_[0] for RD_ in RD)]:
    if o in WET: [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=f)) for f, h in ((F0, True), (HIT + 5, True), (HIT + 6, False))]
# ------------------------------------------------------------------ BAANDH? : ivory letters that come up out of the lake on the word
font = bpy.data.fonts.load(os.path.join(HERE, 'ArchivoBlack-Regular.ttf'), check_existing=True); M['float'] = mat('Float', S('#E4452F'), .4, coat=.3); word = 'BAANDH?'; w = []; O = []; T0 = 96 + UP
for i, ch in enumerate(word):
    cu = bpy.data.curves.new(f'Letter {i}', 'FONT'); cu.body = ch; cu.font = font; cu.size = 2.75; cu.extrude = .32; cu.bevel_depth = .06; cu.bevel_resolution = 3; cu.resolution_u = 14; cu.materials.append(M['ivory']); o = bpy.data.objects.new(f'Letter {i}', cu); C['Things'].objects.link(o); bpy.context.view_layer.update(); xs = [p[0] for p in o.bound_box]; w.append((min(xs), max(xs))); O.append(o)
tot = sum(b - a for a, b in w) + .16 * (len(word) - 1); pos_ = -tot / 2
for i, (o, (a, b)) in enumerate(zip(O, w)):
    mid = pos_ + (b - a) / 2; e = lib.empty(f'Float {i}', C['Things'], xy(0, 0) + (0,)); o.parent = e; o.location = (-(a + b) / 2, 0, .10); o.rotation_euler = (math.pi / 2, 0, 0); pos_ += b - a + .16; k = Mesh(); k.box((-(b - a) / 2 - .04, -.58, -.22), ((b - a) / 2 + .04, .58, .15), 'float'); k.build(f'Raft {i}', C['Things'], bevel=.10).parent = e; X_, Y_ = xy(mid / SCALE, -7.2 + .2 * abs(mid) / 4)
    for f in FR: a_ = TAU * f / 38 + i * .9; up = lib.settle((f - T0 - 1.3 * i) / 11) if f > T0 + 1.3 * i else 0.0; e.location = (X_, Y_, .07 + .10 * math.sin(a_) - 2.9 * (1 - up)); e.rotation_euler = (math.radians(-3 + 3.0 * math.sin(a_ + .8)), math.radians(2.6 * math.sin(a_ * .7 + i)), math.radians(AZ)); e.scale = (max(1e-3, (f > T0 - 2) * (1 - smooth((f - OFF[0] - 4 - 1.2 * i) / 8))),) * 3; [e.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
# ------------------------------------------------------------------ the boats flee (they stay in the water, and none is where a letter comes up)
def track(u0, v0, du, dv, h): return lambda f: (*xy(u0 + du * (f - UP) / 30, v0 + dv * (f - UP) / 30), h + AZ)
B = [(swan(C['Things']), track(-3.4, -8.1, .15, -.52, -98), 1.7, 0), (pedal(C['Things']), track(3.6, -7.2, -.10, -.80, -84), 1.55, 2), (pedal(C['Things'], 'Boat 3', '#38A9C9', '#F29A2E'), track(-7.6, -4.9, .30, -.12, -40), 1.35, 4), (swan(C['Things'], 'Swan 2', '#2E9E8F'), track(.6, -5.3, .05, -1.0, -92), 1.35, 1)]
for o, p, s0, ph in B:
    afloat(o, FR, p, scale=s0, phase=ph, period=17, bob=.06)
    for f in FR: o.scale = (max(1e-3, s0 * (1 - smooth((f - OFF[1] + 4) / 8))),) * 3; o.keyframe_insert('scale', frame=f)
# ------------------------------------------------------------------ camera: above, down, the wave, the blow, the number, up into the tracked camera of map E1
TOP = lambda f: ((E1[f - UP][0], E1[f - UP][1], 0), E1[f - UP][2], 0, 89.95); ST = ((0, 0, 0), 37.39, 0, 89.95); T = lambda u, v, z: (*xy(u, v), z)
CAM = pose_of([(F0, *ST, 34), (F0 + 3, *ST, 34), (97, T(0, -2.0, 7.6), 20.6, AZ + 5, 4.0, 54), (UP + 50, T(0, -2.0, 7.6), 19.4, AZ + 1, 3.0, 54), (HIT - 8, T(0, -1.9, 6.6), 19.6, AZ - 1, 4.0, 54), (HIT + 2, T(0, -1.8, 4.3), 20.4, AZ - 1, 8.5, 52), (HIT + 26, T(0, -2.4, 2.9), 21.0, AZ + 3, 19.0, 46), (HIT + 35, T(0, -2.4, 2.8), 21.4, AZ + 4, 21.0, 46)] + [(f, *TOP(f), 34) for f in range(UP + 142, F1 + 1, 2)])
def cam(f): (a, b, c), D_, az, el, h, _ = CAM(f); k = .42 * math.exp(-(f - HIT) / 4.5) if f >= HIT else .035 * smooth((f - UP) / 60) * (f < HIT); return (a + k * math.sin(f * 2.3), b, c + k * math.cos(f * 2.9)), D_, az, el, h, D_
parts.bake('Camera H', SC, C['Studio'], cam, F0, F1, None, (.5, 4000)); soft_sky(SC, 'Storm light', .80, '#FFDCA8', '#A8C6C2', '#3B7486', .5); air('land', '#F3DDB6', 52, 104, .85, 60)
parts.light('Sun', SC, 'SUN', (-46, -30, 40), (0, 0, 0), 4.9, colour='#FFE3B4', angle=.9); parts.light('Rim', SC, 'SUN', (30, 60, 34), (0, 0, 0), 1.6, colour='#FFC480', angle=2.0); parts.light('Front', SC, 'AREA', (*xy(-3, -30), 15), (*xy(0, 0), 3.5), 1500, 14, '#FFF3DC', glossy=False)
key_values(FR); SC['blur'] = f'{F0}-95,{HIT - FA}-{HIT + 3},{OFF[0] + 2}-{UP + 141}'; px = {'digits': {f: [kit.pixel('Camera H', f, (*xy(p[0], p[1]), p[2] * SCALE)) for p in ((-8.3, -1, 0), (8.3, -1, 0), (-8.3, -1, 7.4), (8.3, -1, 7.4))] for f in range(HIT, OFF[0])}, 'lake': {f: [kit.pixel('Camera H', f, (p[0], p[1], 0)) for p in RL.LK.tolist()[::12]] for f in FR}}
json.dump(px, open(os.path.join(HERE, 'hook_points_v2.json'), 'w')); print('digits at the end', px['digits'][HIT + 26]); parts.finish([SC], 'hook2.blend', exposure=.08)
