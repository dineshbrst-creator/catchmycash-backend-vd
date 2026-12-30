"""H, the opening, version 3 (reel frames -18 to 150; file number = reel frame + 100). The owner's wish: clearer. One idea in one picture, seen from above:
a flood of mud runs down a green valley towards Sukhna Lake (its name floats on it) and begins to turn it brown; on the word "190" a dam that is the number 190 lands in the mouth of the valley: brown stays behind it, the lake in front is clear again;
the letters SUKHNA turn over and say BAANDH?; then the camera rises and becomes the tracked camera of map E1, over the same real land.      blender -b --python build_hook_v3.py  ->  hook3.blend, hook_points_v3.json      (versions 1 and 2: build_hook.py, build_hook_v2.py)
"Chandigarh waalo, Sukhna Lake ko bachaane ke liye 190 baandh?"  Real: the land, its colours, the lake's outline and place. Everything else is a dramatisation and the picture says so: silt comes slowly with every monsoon, not as one flood; the two ridges and the dam are not there."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, dam190
from lib import Mesh
from land import *
UP = 100; F0, F1 = -18 + UP, 150 + UP; SC, C = scene('H Hook', F0, F1); FR = range(F0, F1 + 1); r = np.random.default_rng(8); import real_land as RL; E1 = {int(k): v for k, v in json.load(open(os.path.join(HERE, 'e1_cam.json'))).items()}
HIT, OFF = 84 + UP, (122 + UP, 139 + UP)                         # the dam lands; everything that is not real sinks away
AZ = -27.0; DAM = Vector((.9, 4.1, 0)); ca, sa = math.cos(math.radians(AZ)), math.sin(math.radians(AZ)); SCALE = .92; uv = lambda x, y: (((x - DAM.x) * ca + (y - DAM.y) * sa) / SCALE, (-(x - DAM.x) * sa + (y - DAM.y) * ca) / SCALE); xy = lambda u, v: (DAM.x + SCALE * (u * ca - v * sa), DAM.y + SCALE * (u * sa + v * ca)); gone = lambda f: smooth((f - OFF[0]) / (OFF[1] - OFF[0])); born = lambda f: smooth((f - F0 - 2) / 14); there = lambda f: born(f) * (1 - gone(f))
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
# ------------------------------------------------------------------ the valley: two green ridges that hold the flood and the dam. They come up while the camera falls and sink away before the map
def ridge(u, v):
    a = np.abs(u); s = np.where(u < 0, 3.0, 17.0); n1 = kit.fbm(a * .20 + s, v * .17 + s, 71, 4) - .5; n2 = kit.fbm(a * .55 + s, v * .55, 72, 3) - .5
    return 7.6 * kit.sm((a - 7.5 - 1.1 * n1) / 3.6) * (1 - kit.sm((a - 13.0 - 5 * n1) / 9.0)) * kit.sm((v + 2.9 - 1.6 * n1) / 3.6) * (1 - kit.sm((v - 25 - 8 * n1) / 16)) * (1 + .75 * n1) + .9 * n2 * kit.sm((a - 8.6) / 2) * (1 - kit.sm((a - 16) / 6))
HILL = lib.empty('Valley', C['Land']); [(setattr(HILL, 'location', (0, 0, -11.0 * (1 - there(f)))), HILL.keyframe_insert('location', frame=f)) for f in FR]; gu, gv = np.meshgrid(np.linspace(6.6, 24, 90), np.linspace(-5, 44, 230))
for s_ in (-1, 1):
    U, V = s_ * gu, gv; Z = ridge(U, V); a, b = xy(U, V); base = np.maximum(RL.at(a, b), 0); keep = kit.sm((Z - .1) / .9); w = kit.fbm(U * .9, V * .9, 5, 4); col = kit.mixc(kit.mixc(np.broadcast_to(S('#2E5A22'), U.shape + (3,)), np.broadcast_to(S('#6E9440'), U.shape + (3,)), kit.sm((w - .36) / .3)), np.broadcast_to(S('#A98455'), U.shape + (3,)), .55 * kit.sm((1.4 - np.abs(np.abs(U) - 8.3)) / 1.0) * kit.sm((w - .44) / .12))
    o = mesh_from(f'Ridge {s_}', np.stack([a, b, base * keep + Z - .55], -1).reshape(-1, 3), grid_faces(*U.shape, s_ > 0), C['Land'], 'ground', col=col.reshape(-1, 3)); o.parent = HILL
    n = 16000; u_, v_ = s_ * r.uniform(7.4, 23, n), r.uniform(-3.4, 42, n); h = ridge(u_, v_); g_ = kit.fbm(u_ * .5, v_ * .5, 9, 3); k_ = (h > 1.05) & (np.abs(u_) > 8.3 + 1.1 * g_); u_, v_, h = u_[k_], v_[k_], h[k_]; q_ = np.floor(np.c_[u_, v_] / .56).astype(int); _, k_ = np.unique(q_[:, 0] * 1000 + q_[:, 1], return_index=True); u_, v_, h = u_[k_], v_[k_], h[k_]; a, b = xy(u_, v_); n = len(a)
    stand(f'Ridge forest {s_}', C['Plants'], tree_types(), np.c_[a, b, np.maximum(RL.at(a, b), 0) * kit.sm((h - .1) / .9) + h - .6], r.uniform(0, TAU, n), r.uniform(.066, .105, n), r.choice(6, n, p=(.33, .31, .06, .19, .10, .01)), .02).parent = HILL; print('ridge trees', n)
# ------------------------------------------------------------------ the flood: rows run from the nose (s = 0) up the valley, columns across it (w = -1..1); it piles up behind the dam and stays there as brown water
LV = dam190.LEVEL; NS, NU = 240, 190; SS = 78 * np.linspace(0, 1, NS) ** 1.9; WW = np.linspace(-1, 1, NU); s, w = np.meshgrid(SS, WW, indexing='ij'); run = kit.pchip([F0, UP, UP + 24, UP + 46, UP + 61, HIT, HIT + 4, F1], [24, 15.5, 11.2, 5.4, .4, -3.0, 1.25, 1.25]); floor = lambda v: np.interp(v, [0, 10, 16, 22, 30, 50, 80], [0, .1, .6, 1.4, 1.9, 2.4, 3.3]); wide = lambda v: np.interp(v, [-12, -4, 0, 28, 46, 80], [12.4, 11.4, 10.6, 10.6, 6.6, 4.8]); bendu = lambda v: 3.6 * np.sin(np.maximum(v - 18, 0) / 12.0) * kit.sm((v - 18) / 16); calm = lambda f: smooth((f - HIT + 2) / 13)
SPEED = kit.pchip([F0, UP, HIT, HIT + 14, F1], [-8.0, 0, 27.0, 30.0, 32.0])      # how far the surface has run by frame f: faster than the nose, so waves roll forward over it
fb = lambda x, y, k, o=4: kit.fbm(x, y, k, o) - .5
def flood(f):                                                    # (u, v, z) of every point, in the dam's own frame
    t = (f - UP) / 30.0; c = calm(f); H = 1.9 + .4 * smooth((f - UP) / 60); near = np.exp(-(s / 7.0) ** 2)
    v = run(f) + s + (1 - c) * (4.4 * np.abs(w) ** 2.6 + (5.6 * fb(w * 2.3 + 4, 0 * w + t * .5, 31, 2) + 3.4 * fb(w * 6.5 + 1, 0 * w + t * .9, 32, 3)) * np.exp(-s / 8)); u = bendu(v) + w * wide(v) * (1 + .12 * c); L = v + SPEED(f)
    p = (1 - (1 - np.minimum(s / 6.4, 1)) ** 2.0) * (1 + .16 * np.exp(-((s - 6.6) / 3.4) ** 2)) * (1 - .06 * kit.sm((s - 9) / 14)); far = kit.sm((v - 29) / 12); e = (1 - np.abs(w) ** 14) * (1 - far) + far * (1 - w * w) ** .7; lump = np.minimum(1, s / 2.2) * e
    n1, n2, n3 = fb(u * .24, L * .30, 21, 3), fb(u * .55 + 3, L * .85, 33, 2), kit.vn(u * 1.1, L * 1.5, 44) - .5; roll = 1 - np.abs(np.sin(L * .42 + 4.0 * fb(u * .13, L * .07, 61, 2))); z = floor(v) + e * H * p + (1 - .82 * c) * lump * (.8 * n1 + (.45 + 1.25 * near) * n2 + (.06 + .34 * near) * n3 + .70 * (roll ** 2 - .35) * (.5 + .5 * near))
    k = (f - HIT); surge = (3.2 * math.exp(-((k - 5) / 4.0) ** 2) * np.exp(-s / 3.4) + .8 * math.exp(-max(k, 0) / 9) * np.cos(s * .62 - k * .55) * np.exp(-s / 16)) if k > -3 else 0.0; zc = np.maximum(LV - .1 + .10 * n1 + .07 * n2 + surge * (.6 + .9 * (fb(u * .5, 0 * u + k * .1, 91, 3) + .5)), floor(v) + 2.0 + .3 * n1 + .2 * n2) * np.minimum(1, s / .25 + 1e-3)
    return u, v, z * (1 - c) + zc * c
def world(f): U, V, Z = flood(f); a, b = xy(U, V); return np.stack([a, b, Z * SCALE - 9.5 * (1 - there(f))], -1)
def mud():                                                       # muddy water: marbled browns that run with the stream, a torn line of cream foam where the front rolls over, streaks of foam behind it
    m, g, b, o = node_mat('Mud flood'); F = value(g, 'Frame', lambda f: f - UP); w_, s_ = sattr(g, 'w')[2], sattr(g, 's')[2]; k = value(g, 'Calm', calm); live = g.m('SUBTRACT', 1.0, k); x_, y_, z_ = g.sep(pos(g)); du, dv = g.m('SUBTRACT', x_, DAM.x), g.m('SUBTRACT', y_, DAM.y); u_ = g.m('ADD', g.m('MULTIPLY', du, ca / SCALE), g.m('MULTIPLY', dv, sa / SCALE)); L = g.m('ADD', g.m('ADD', g.m('MULTIPLY', du, -sa / SCALE), g.m('MULTIPLY', dv, ca / SCALE)), value(g, 'Run', lambda f: float(SPEED(f))))
    big = noise(g, g.xyz(g.m('MULTIPLY', u_, .16), g.m('MULTIPLY', L, .10), g.m('MULTIPLY', F, .008)), 1.0, 4.0, .55, 1.2); st = noise(g, g.xyz(g.m('MULTIPLY', u_, .95), g.m('MULTIPLY', L, .17), g.m('MULTIPLY', z_, .35)), 1.0, 5.0, .56, .9); fine = noise(g, g.xyz(g.m('MULTIPLY', u_, 5.2), g.m('MULTIPLY', L, 4.4), g.m('MULTIPLY', z_, 4.6)), 1.0, 5.0, .62, .3); torn = noise(g, g.xyz(g.m('MULTIPLY', u_, 1.3), g.m('MULTIPLY', L, .9), 0.0), 1.0, 4.0, .6)
    rip = noise(g, g.xyz(g.m('MULTIPLY', u_, 1.1), g.m('MULTIPLY', L, 2.0), g.m('MULTIPLY', F, .03)), 1.0, 3.0, .5, .6); rip2 = noise(g, g.xyz(g.m('MULTIPLY', u_, 3.4), g.m('MULTIPLY', L, 4.6), g.m('MULTIPLY', F, .05)), 1.0, 2.0, .5)
    c = ramp_of(g, g.m('ADD', g.m('MULTIPLY', st, .55), g.m('MULTIPLY', big, .45)), [(.30, '#64401B'), (.50, '#805828'), (.70, '#9C7038')]); vein = g.m('SUBTRACT', 1.0, g.step(g.m('ABSOLUTE', g.m('SUBTRACT', st, .5)), .0, .012)); toe = g.m('SUBTRACT', 1.0, g.step(g.m('ADD', s_, g.m('MULTIPLY', g.m('SUBTRACT', torn, .5), 15.0)), .8, 3.6)); lip = g.m('SUBTRACT', 1.0, g.step(s_, .35, 1.1)); toe = g.m('MAXIMUM', toe, lip); lace = g.step(fine, .40, .53)
    froth = g.m('MULTIPLY', g.m('ADD', .10, g.m('MULTIPLY', live, .90)), g.m('MAXIMUM', g.m('MULTIPLY', toe, lace), g.m('MULTIPLY', vein, g.m('MULTIPLY', g.step(fine, .42, .56), .60))))
    c = mix(g, g.m('MULTIPLY', froth, .92), c, S('#F5E8CE')); g.L.new(c, b.inputs['Base Color']); g.L.new(g.m('ADD', g.m('ADD', .09, g.m('MULTIPLY', k, .10)), g.m('MULTIPLY', froth, .50)), b.inputs['Roughness']); g.L.new(g.m('SUBTRACT', .5, g.m('MULTIPLY', k, .36)), b.inputs['Specular IOR Level']); b.inputs['IOR'].default_value = 1.38; bump(g, b, g.m('ADD', g.m('ADD', g.m('MULTIPLY', st, .35), g.m('MULTIPLY', rip, .60)), g.m('MULTIPLY', rip2, .22)), .62, .26); M['flood'] = m
mud(); W0 = world(F0); fl_ = mesh_from('Mud flood', W0.reshape(-1, 3), grid_faces(NS, NU, True), C['Water'], 'flood', attrs={'w': w.ravel(), 's': s.ravel()}); T3 = list(range(F0, OFF[1] + 4, 3)); fl_.shape_key_add(name='Basis'); KEYS = []
for f in T3: k = fl_.shape_key_add(name=f'f{f}', from_mix=False); k.data.foreach_set('co', world(f).astype(np.float32).ravel()); KEYS.append(k)
def linear(o):
    a = o.animation_data.action
    for fc in (a.fcurves if hasattr(a, 'fcurves') else a.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for i, k in enumerate(KEYS):
    for j in (i - 1, i, i + 1):
        if 0 <= j < len(T3): k.value = float(i == j); k.keyframe_insert('value', frame=T3[j])
    if i == len(KEYS) - 1: k.value = 1.0; k.keyframe_insert('value', frame=F1)
linear(fl_.data.shape_keys)
for f, h in ((F0, True), (F0 + 2, True), (F0 + 3, False), (OFF[1] + 2, False), (OFF[1] + 3, True)): fl_.hide_render = h; fl_.keyframe_insert('hide_render', frame=f)
# the lake turns brown where the flood runs in, and is clear again once the dam stands
m = M['lake']; g = parts.NG.__new__(parts.NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; b = g.N['Principled BSDF']; c0 = b.inputs['Base Color'].links[0].from_socket; P = pos(g); x_, y_, _ = g.sep(P); du, dv = g.m('SUBTRACT', x_, DAM.x), g.m('SUBTRACT', y_, DAM.y); lu, lv = g.m('ADD', g.m('MULTIPLY', du, ca / SCALE), g.m('MULTIPLY', dv, sa / SCALE)), g.m('ADD', g.m('MULTIPLY', du, -sa / SCALE), g.m('MULTIPLY', dv, ca / SCALE))
dist = g.m('SQRT', g.m('ADD', g.m('POWER', g.m('ABSOLUTE', g.m('DIVIDE', lu, 1.45)), 2.0), g.m('POWER', g.m('ABSOLUTE', g.m('SUBTRACT', lv, .4)), 2.0))); nn = noise(g, g.v('ADD', P, g.xyz(0.0, g.m('MULTIPLY', value(g, 'Drift', lambda f: (f - UP) * .02), 1.0), 0.0)), .42, 6.0, .60, 1.2); reach = value(g, 'Reach', kit.pchip([F0, UP + 54, UP + 62, UP + 72, HIT, HIT + 8, F1], [-5, -3.5, 1.6, 6.0, 9.6, 10.4, 11.0])); amp = value(g, 'Stain', lambda f: smooth((f - UP - 54) / 6) * (1 - smooth((f - HIT - 4) / 22)))
stain = g.m('MULTIPLY', g.step(g.m('ADD', g.m('SUBTRACT', reach, dist), g.m('MULTIPLY', g.m('SUBTRACT', nn, .5), 7.0)), 0.0, 1.5), g.m('MULTIPLY', amp, .94)); g.L.new(mix(g, stain, c0, mix(g, g.step(nn, .40, .62), S('#6E4520'), S('#96682F'))), b.inputs['Base Color'])
# ------------------------------------------------------------------ what it carries: tree trunks and whole trees; drops that fly off the nose; the burst at the dam
q = random.Random(2); CA = []
for i, h in enumerate(('#5C4330', '#7A5B3E', '#3F2F24')): k = Mesh(); k.tube([Vector((-1.3, 0, 0)), Vector((0, .08 * i, .06)), Vector((1.3, 0, 0))], [.17, .19, .12], 9, 'stone', S(h)); CA.append(k.build(f'Trunk {i}', C['Things'], shade=True))
TR = tree_types(); PICK = []
for i in range(24):
    src = CA[i % 3].data if i % 3 else list(TR.objects)[i % 5].data; o = bpy.data.objects.new(f'Carried {i}', src); C['Things'].objects.link(o); PICK.append((o, q.uniform(-.78, .78), q.uniform(3.4, 26), q.uniform(.75, 1.25) * (1 if i % 3 else .11), [q.uniform(-.12, .12), q.uniform(-.12, .12) + (0 if i % 3 else 1.25), q.uniform(0, 6)], [0, 0, q.uniform(-.03, .03)]))
[bpy.data.objects.remove(o) for o in CA]
for f in T3:
    P_ = world(f)
    for o, ww, ss, sc_, ro, sp in PICK: i, j = int(np.argmin(np.abs(SS - ss))), int((ww + 1) / 2 * (NU - 1)); p = P_[i, j]; o.location = (p[0], p[1], p[2] - .04); o.rotation_euler = [a + b * (min(f, HIT + 12) - F0) for a, b in zip(ro, sp)]; o.scale = (sc_ * (1 - gone(f)) + 1e-3,) * 3; [o.keyframe_insert(x_, frame=f) for x_ in ('location', 'rotation_euler', 'scale')]
DR = ball_types('Mud drops', ('#8A5E30', '#EFE2C8', '#B98A50', '#F8F1E2'), .5, 'paint', 8, 6); L = []
for _ in range(5200): f = q.uniform(UP - 8, HIT - 1); ww = q.uniform(-.97, .97); vf = run(f) + 4.4 * abs(ww) ** 2.6; a, b = xy(bendu(vf) + ww * wide(vf), vf + q.uniform(-.2, 4.0)); s_ = q.uniform(6, 13); vz = q.uniform(1.0, 5.5); L.append(dict(p=(a, b, (float(floor(vf)) + q.uniform(.3, 2.2)) * SCALE), v=(sa * s_ + q.gauss(0, 1.2), -ca * s_ + q.gauss(0, 1.2), vz), t0=f, life=q.uniform(.18, .45), g=17, size=q.uniform(.035, .11), pick=q.randrange(4)))
for _ in range(620): u = q.uniform(-9, 9); a, b = xy(u, q.uniform(1.2, 2.4)); s_ = q.gauss(-.6, 1.8); vz = q.uniform(3, 10); L.append(dict(p=(a, b, 5.3), v=(sa * s_ + ca * q.gauss(0, 2.4), -ca * s_ + sa * q.gauss(0, 2.4), vz), t0=HIT + q.uniform(0, 4), life=min(.62, 2 * vz / 28), g=28, size=q.uniform(.08, .27), pick=q.randrange(4)))
kit.fly('Mud drops', C['Things'], kit.flying('Mud drops', DR), L); DU = ball_types('Spray', ('#FFFFFF', '#DDF4EF', '#F2E6CE'), .5, 'paint', 9, 6); L = []
for _ in range(620): a_ = q.uniform(0, TAU); u, v = 9.6 * math.cos(a_), -1.0 + 1.9 * math.sin(a_); a, b = xy(u, v); s_ = q.uniform(2.5, 8); L.append(dict(p=(a, b, .2), v=(s_ * (math.cos(a_) * .7 * ca - math.sin(a_) * .7 * sa), s_ * (math.cos(a_) * .7 * sa + math.sin(a_) * .7 * ca), q.uniform(2.5, 9)), t0=HIT + q.uniform(-.5, 2), life=q.uniform(.4, .9), g=17, size=q.uniform(.08, .32), pick=q.randrange(3)))
SPRAY = L
# ------------------------------------------------------------------ the dam that is the number: it falls, lands with one short bounce, stands, and sinks away before the map
root = lib.empty('Dam', C['Things'], DAM); root.rotation_euler = (0, 0, math.radians(AZ)); FA = 15; before = set(C['Things'].objects); RD, HO, spots = dam190.build(C['Things'], root, FR, ends=9.7); WET = [o for o in C['Things'].objects if o not in before and any(w_ in o.name for w_ in ('all ', 'Foam', 'White water')) and 'wall' not in o.name.lower()]
def drop(f):
    if f < HIT - FA: return 60.0
    if f < HIT: return 34.0 * (1 - ((f - HIT + FA) / FA) ** 1.7)
    t = f - HIT; return .55 * abs(math.sin(t * .55)) * math.exp(-t * .30) if t < 14 else 0.0
for f in FR: sq = .10 * math.exp(-(f - HIT) * .28) * math.cos((f - HIT) * .9) if f >= HIT else 0.0; root.location.z = drop(f) - 10.5 * SCALE * gone(f); root.scale = (SCALE * (1 + .5 * sq), SCALE * (1 + .5 * sq), SCALE * (1 - sq)); [root.keyframe_insert(x_, frame=f) for x_ in ('location', 'scale')]
for o in WET: [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=f)) for f, h in ((F0, True), (HIT + 5, True), (HIT + 6, False))]
# ------------------------------------------------------------------ the word on the water: six rafts carry SUKHNA; on "baandh?" each turns over and shows the letter that was under water, the seventh comes up
font = bpy.data.fonts.load(os.path.join(HERE, 'ArchivoBlack-Regular.ttf'), check_existing=True); M['float'] = mat('Float', S('#E4452F'), .4, coat=.3); T0 = 96 + UP; ROW = -6.8; SIZE = 3.0; GAP = .18; PAIR = list(zip('SUKHNA ', 'BAANDH?')); O = []
def letter(ch, name):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = ch; cu.font = font; cu.size = SIZE; cu.extrude = .32; cu.bevel_depth = .06; cu.bevel_resolution = 3; cu.resolution_u = 14; cu.materials.append(M['ivory']); o = bpy.data.objects.new(name, cu); C['Things'].objects.link(o); bpy.context.view_layer.update(); xs = [p[0] for p in o.bound_box]; return o, min(xs), max(xs)
for i, (a_, b_) in enumerate(PAIR): A_ = letter(a_, f'Letter {i} a') if a_ != ' ' else None; B_ = letter(b_, f'Letter {i} b'); O.append((A_, B_, max(B_[2] - B_[1], A_[2] - A_[1] if A_ else 0)))
row = lambda W_: [(-(sum(W_) + GAP * (len(W_) - 1)) / 2 + sum(W_[:i]) + GAP * i + W_[i] / 2) for i in range(len(W_))]; W1 = [A_[2] - A_[1] for A_, _, _ in O if A_]; W2 = [B_[2] - B_[1] for _, B_, _ in O]; X1, X2 = row(W1) + [row(W2)[-1]], row(W2)
for i, (A_, B_, wd) in enumerate(O):
    e = lib.empty(f'Float {i}', C['Things'], xy(0, 0) + (0,)); e.rotation_mode = 'XYZ'; T_ = T0 + 1.3 * i
    if A_: A_[0].parent = e; A_[0].location = (-(A_[1] + A_[2]) / 2, 0, .10); A_[0].rotation_euler = (math.pi / 2, 0, 0)
    B_[0].parent = e; B_[0].location = (-(B_[1] + B_[2]) / 2, 0, -.10); B_[0].rotation_euler = (math.pi / 2 + math.pi, 0, 0)
    if not A_: B_[0].location.z, B_[0].rotation_euler = .10, (math.pi / 2, 0, 0)
    k = Mesh(); k.box((-wd / 2 - .04, -.58, -.20), (wd / 2 + .04, .58, .20), 'float'); rf = k.build(f'Raft {i}', C['Things'], bevel=.10); rf.parent = e
    WA = (A_[2] - A_[1] if A_ else wd) / wd; WB = (B_[2] - B_[1]) / wd
    for f in FR:
        rf.scale.x = WA + (WB - WA) * smooth((f - T0) / 12); rf.keyframe_insert('scale', frame=f); a_ = TAU * f / 38 + i * .9; q_ = lib.settle((f - T_) / 13) if f > T_ else 0.0; m_ = smooth((f - T0) / 12); X_ = X1[i] * (1 - m_) + X2[i] * m_; x_, y_ = xy(X_ / SCALE, ROW + .14 * abs(X_) / 4); storm = .7 + 1.2 * smooth((f - UP - 58) / 12) * (1 - smooth((f - HIT - 14) / 14)); up = born(f) if A_ else q_
        e.location = (x_ - .45 * ca, y_ - .45 * sa, .07 + .09 * storm * math.sin(a_) - 3.1 * (1 - up)); e.rotation_euler = (math.radians(-4 + 2.6 * storm * math.sin(a_ + .8)) + (math.pi * q_ if A_ else 0), math.radians(1.3 * storm * math.sin(a_ * .7 + i)), math.radians(AZ)); e.scale = (max(1e-3, 1 - smooth((f - OFF[0] - 2 - 1.0 * i) / 8)) if up > 0 else 1e-3,) * 3; [e.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
    for _ in range(46): s_ = q.uniform(.5, 2.4); an = q.uniform(0, TAU); x_, y_ = xy(X2[i] / SCALE + q.uniform(-.5, .5) * wd, ROW); SPRAY.append(dict(p=(x_, y_, .1), v=(s_ * math.cos(an), s_ * math.sin(an), q.uniform(1.5, 5)), t0=T_ + q.uniform(2, 7), life=q.uniform(.25, .5), g=15, size=q.uniform(.05, .15), pick=q.randrange(2)))
kit.fly('Spray', C['Things'], kit.flying('Spray', DU), SPRAY)
# ------------------------------------------------------------------ the boats flee towards us (they stay in the water, and none is where a letter turns)
def track(u0, v0, du, dv, h): return lambda f: (*xy(u0 + du * (f - UP) / 30, v0 + dv * (f - UP) / 30), h + AZ)
B = [(swan(C['Things']), track(-5.0, -9.0, .15, -.20, -100), 1.35, 0), (pedal(C['Things']), track(1.9, -9.3, -.20, -.20, -110), 1.25, 2), (pedal(C['Things'], 'Boat 3', '#38A9C9', '#F29A2E'), track(-9.4, -6.2, .20, -.15, -60), 1.1, 4), (swan(C['Things'], 'Swan 2', '#2E9E8F'), track(-1.9, -9.8, .10, -.15, -95), 1.05, 1)]
for o, p, s0, ph in B:
    afloat(o, FR, p, scale=s0, phase=ph, period=17, bob=.06)
    for f in FR: o.scale = (max(1e-3, s0 * (1 - smooth((f - OFF[1] + 4) / 8))),) * 3; o.keyframe_insert('scale', frame=f)
# ------------------------------------------------------------------ camera: above, down, the flood runs towards us, the blow, brown behind and blue in front, up into the tracked camera of map E1
TOP = lambda f: ((E1[f - UP][0], E1[f - UP][1], 0), E1[f - UP][2], 0, 89.95); ST = ((0, 0, 0), 37.39, 0, 89.95); T = lambda u, v, z: (*xy(u, v), z)
CAM = pose_of([(F0, *ST, 34), (F0 + 3, *ST, 34), (97, T(0, .2, 1.5), 22.4, AZ + 6, 29.0, 42), (UP + 50, T(0, 0, 1.5), 21.4, AZ + 2, 27.5, 42), (HIT - 4, T(0, -.2, 1.5), 20.6, AZ, 26.5, 42), (HIT + 4, T(0, -.2, 1.5), 20.6, AZ - 1, 27.0, 42), (HIT + 26, T(0, -.1, 1.4), 21.3, AZ + 3, 30.0, 42), (HIT + 36, T(0, 0, 1.3), 21.8, AZ + 4, 32.0, 41)] + [(f, *TOP(f), 34) for f in range(UP + 142, F1 + 1, 2)])
def cam(f): (a, b, c), D_, az, el, h, _ = CAM(f); k = .36 * math.exp(-(f - HIT) / 4.5) if f >= HIT else .03 * smooth((f - UP) / 60); return (a + k * math.sin(f * 2.3), b, c + k * math.cos(f * 2.9)), D_, az, el, h, D_
parts.bake('Camera H', SC, C['Studio'], cam, F0, F1, None, (.5, 4000)); soft_sky(SC, 'Clear light', .92, '#D6E9EA', '#62B2CC', '#2C7D9C', .75); RP = [n_ for n_ in SC.world.node_tree.nodes if n_.type == 'VALTORGB'][0].color_ramp.elements; RP[0].position, RP[1].position, RP[2].position = .500, .540, .70; air('land', '#D6E6E4', 52, 104, .85, 60); air('flood', '#D6E6E4', 52, 98, .75, 70)
parts.light('Sun', SC, 'SUN', (-46, -30, 40), (0, 0, 0), 5.2, colour='#FFE8C2', angle=.9); parts.light('Rim', SC, 'SUN', (30, 60, 34), (0, 0, 0), 1.3, colour='#FFC480', angle=2.0); parts.light('Front', SC, 'AREA', (*xy(-3, -30), 15), (*xy(0, 0), 3.5), 1300, 14, '#FFF3DC', glossy=False)
key_values(FR); SC['blur'] = f'{F0}-95,{HIT - FA}-{HIT + 3},{OFF[0] + 2}-{UP + 141}'; px = {'digits': {f: [kit.pixel('Camera H', f, (*xy(p[0], p[1]), p[2] * SCALE)) for p in ((-8.3, -1, 0), (8.3, -1, 0), (-8.3, -1, 7.4), (8.3, -1, 7.4))] for f in range(HIT, OFF[0])}, 'word': {f: [kit.pixel('Camera H', f, (*xy(p[0], ROW), p[1])) for p in ((-7.2, 0), (7.2, 0), (-7.2, 2.0), (7.2, 2.0))] for f in range(UP, OFF[0])}, 'nose': {f: kit.pixel('Camera H', f, (*xy(0, run(f)), 0)) for f in range(UP, HIT)}, 'lake': {f: [kit.pixel('Camera H', f, (p[0], p[1], 0)) for p in RL.LK.tolist()[::12]] for f in FR}}
json.dump(px, open(os.path.join(HERE, 'hook_points_v3.json'), 'w')); print('nose', px['nose'][UP], px['nose'][UP + 60], 'digits at the end', px['digits'][HIT + 26], 'word', px['word'][UP], px['word'][HIT + 26]); parts.finish([SC], 'hook3.blend', exposure=.08)
