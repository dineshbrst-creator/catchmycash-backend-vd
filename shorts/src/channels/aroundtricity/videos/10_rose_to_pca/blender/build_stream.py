"""G, the drop falls into the stream (reel frames 378-479): "Ye boond dekho. Agar ye dhaara mein gire..." It rolls down a rose leaf, hangs at the tip, falls into a shallow monsoon stream: crown, rings, and a thread of gold runs away with the current.
The water is olive brown and lightly clouded: a storm-water stream, never clean blue. blender -b --python build_stream.py  ->  stream.blend        An illustration, no real place."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
import lib, kit, parts, land, wet
from land import scene, value, key_values, noise, obj, pos
from wet import *
F0, F1, ROLL, LET, HIT = 378, 480, 392, 436, 451
SC, C = scene('G Gire', F0, F1); FR = range(F0, F1 + 1); T, LAND, WA, ST = C['Things'], C['Land'], C['Water'], C['Studio']; water_mat(); velvet(); foliage(); q = random.Random(4)

# ------------------------------------------------------------------ the leaf and the drop on it
TZ = 15.0; base = Vector((-12.5, 5.5, 20.4)); P, col, uv = leaflet((0, 0, 0), (1, -.42, -.05), (0, 0, 1), 14.0, 4.3, droop=.30, fold=.16, nu=25, nv=61); P = np.array(P, float); tp = np.sqrt(np.clip(1 - (np.maximum(0, np.arange(61) - 38) / 22.0) ** 2, 0, 1)) ** 1.15; P = P[:, 12:13] + (P - P[:, 12:13]) * np.maximum(tp, .012)[:, None, None]; tip = Vector(P[-1, 12]); base = Vector((0, 0, TZ)) - tip; piv = lib.empty('Leaf hinge', T, base); lf = sheets_to_mesh('Leaf', [(P, col, uv)] + [leaflet((-1.0, .5, -.6), d, (0, 0, 1), L, w) for d, L, w in (((.3, 1, .25), 12, 3.8), ((-.7, .7, .1), 11, 3.6), ((-.2, -1, -.35), 10, 3.4))], T, 'rleaf'); lf.parent = piv; so = lf.modifiers.new('Thick', 'SOLIDIFY'); so.thickness = .10
k = Mesh(); k.tube([Vector((.3, 0, -.1)), Vector((-3, 1.5, -.7)), Vector((-9, 5, -4)), Vector((-15, 9, -14))], [.16, .22, .30, .40], 12, 'rleaf', S('#5C8A3C')); s_ = k.build('Stalk', T, shade=True); s_.parent = piv
dw = dew('Dew on the leaf', T, beads_on([(P, col, uv)], q, 46, .07, .30, (0, -.4, 1))); dw.parent = piv
ang = lambda f: 7.5 * smooth((f - ROLL) / (LET - ROLL)) if f < LET else 7.5 * math.exp(-.085 * (f - LET)) * math.cos(.62 * (f - LET))
axis = Vector((.42, 1, 0)).normalized(); tilt = lambda f: Matrix.Rotation(math.radians(ang(f)), 3, axis)
for f in FR: piv.rotation_mode = 'QUATERNION'; piv.rotation_quaternion = tilt(f).to_quaternion(); piv.keyframe_insert('rotation_quaternion', frame=f)
mid = [Vector(P[i, 12]) for i in range(61)]; run = lambda f: .36 + .03 * math.sin((f - F0) * .25) * (f < ROLL) + .64 * clamp((f - ROLL) / (LET - ROLL)) ** 1.9
def on_leaf(f): t = clamp(run(f)) * 60; i = min(59, int(t)); p = mid[i].lerp(mid[i + 1], t - i); up = .84 * (1 - .0 * t); w = smooth((t - 52) / 8); return base + tilt(f) @ (p + Vector((0, 0, up)) * (1 - w) + Vector((.25, -.1, -1.25)) * w)
rel = on_leaf(LET); zf = lambda f: rel + Vector((0, 0, (-(rel.z + 1.2)) * (max(0, f - LET) / (HIT - LET)) ** 2))
at = lambda f: on_leaf(f) if f <= LET else zf(f)
d = drop('Drop', T); w_ = lambda f: smooth((run(f) * 60 - 52) / 8)
shape(d, 'flat', lambda f: (1.0 + .18 * math.sin(f * .5)) * (1 - w_(f)) if f <= LET else .55 * math.sin(.55 * (f - LET)) * smooth((f - LET) / 6), FR); shape(d, 'hang', lambda f: w_(f) * .85 if f <= LET else max(0, .85 - .25 * (f - LET)), FR); shape(d, 'tear', lambda f: 0 if f <= LET else .9 * math.exp(-.12 * (f - LET)), FR)
qm = question('Question mark', T, .92, emit=.45); spin = lambda f: 25 * math.sin((f - F0) * .07) - 420 * clamp((run(f) - .36) / .64) * (f <= LET) - (0 if f <= LET else 420)
for f in FR:
    p = at(f); d.location = p; d.keyframe_insert('location', frame=f); qm.location = p + Vector((0, 0, .05)); qm.rotation_euler = (0, 0, math.radians(-14 + 9 * math.sin(f * .16))); qm.keyframe_insert('location', frame=f); qm.keyframe_insert('rotation_euler', frame=f)
for o in (d, qm):
    for f, h in ((F0, False), (HIT + 1, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)

# ------------------------------------------------------------------ the stream: it comes from the camera's side and runs away round a bend
bendx = lambda y: 26 * np.sin((np.asarray(y, float) + 6) / 95.0) * smooth_(np.asarray(y, float) / 160.0)
def smooth_(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
HWID = lambda y: 34 + 5 * np.sin(np.asarray(y, float) / 23.0 + 1) + 4 * np.sin(np.asarray(y, float) / 9.0)
x = np.concatenate([np.linspace(-260, -62, 60), np.linspace(-60, 60, 150), np.linspace(62, 260, 60)]); y = np.concatenate([np.linspace(-60, 90, 190), np.linspace(92, 520, 120)]); X, Y = np.meshgrid(x, y); D = np.abs(X - bendx(Y)) - HWID(Y); n = fbm(X * .10, Y * .10, 3); n2 = fbm(X * .5, Y * .5, 9); Z = np.where(D < 0, -5.5 * (1 - np.exp(D / 9)), 13 * (1 - np.exp(-np.maximum(D, 0) / 16)) + .06 * np.maximum(D, 0)) + (n - .5) * 3.0 + (n2 - .5) * .9
soil = S('#8A6B45') * (.72 + .56 * n2[..., None]); wetc = S('#5F4B33') * (.75 + .5 * n[..., None]); grass = S('#5E8F35') * (.7 + .6 * n[..., None]); t = smooth_((D - 1) / 5)[..., None]; g_ = smooth_((D - 5 + 9 * (n - .5)) / 10)[..., None]; colr = (wetc * (1 - t) + soil * t) * (1 - g_) + grass * g_; land.height_mesh('Ground', LAND, x, y, Z, 'paint', colr)
m, g, b, o_ = node_mat('Stream water'); PP = pos(g); F = value(g, 'Frame', lambda f: f); X_, Y_, Z_ = g.sep(PP); flow = g.xyz(X_, g.m('SUBTRACT', g.m('MULTIPLY', Y_, .45), g.m('MULTIPLY', F, .30)), g.m('MULTIPLY', F, .012)); n0 = noise(g, flow, .085, 5.0, .55, 1.2); c = mix(g, g.step(n0, .36, .66), S('#6E6238'), S('#A08A55')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .035; b.inputs['IOR'].default_value = 1.33; b.inputs['Specular IOR Level'].default_value = .7
w1 = noise(g, flow, .34, 4.0, .5, .6); w2 = noise(g, g.v('SCALE', flow, 1.0), 1.3, 2.0); bump(g, b, g.m('ADD', w1, g.m('MULTIPLY', w2, .22)), .30, .9); clear = g.n('ShaderNodeBsdfTransparent', {'Color': (.72, .66, .45, 1)}); mx = g.n('ShaderNodeMixShader'); fr = g.n('ShaderNodeFresnel', {'IOR': 1.33}); g.L.new(g.m('MINIMUM', g.m('ADD', .66, fr.outputs[0]), 1.0), mx.inputs[0]); g.L.new(clear.outputs[0], mx.inputs[1]); g.L.new(b.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o_.inputs['Surface']); M['stream'] = m
K = 13.0; ax = lambda a, b_, n, p=2.0: np.sign(np.linspace(-1, 1, n)) * np.abs(np.linspace(-1, 1, n)) ** p * b_ + a
xs = np.sign(u := np.linspace(-1, 1, 380)) * (np.abs(u) * 2.2 + np.abs(u) ** 5 * 6.5); ys = np.concatenate([np.linspace(-3.5, -2.0, 40), np.linspace(-1.985, 2.4, 330), 2.4 + np.cumsum(np.linspace(.014, .55, 130))]); XX, YY = np.meshgrid(xs, ys); wa = mesh_from('Water', np.stack([XX, YY, 0 * XX], -1).reshape(-1, 3), grid_faces(len(ys), len(xs)), WA, 'stream', None, {'top': np.ones(XX.size)}); wa.scale = (K, K, K)
RI = [(0, 0, HIT, .125, 1.35), (0, 0, HIT + 13, .060, 1.15)] + [(q.uniform(-2.2, 2.2), q.uniform(-1.5, 4.5), q.uniform(F0 - 30, F1), q.uniform(.008, .020), q.uniform(.7, 1.0)) for _ in range(30)]; im = kit.impacts('Rings', RI, WA); im.hide_render = True; g2 = kit.ripples(im, len(RI)); kit.modifier(wa, g2, 'Rings')

# ------------------------------------------------------------------ the splash: a crown (one mesh with a shape for each frame), pearls that fly off, then the little column
TIPS = [(TAU * i + .6 * q.uniform(-1, 1)) / 13 for i in range(13)]; TH = [q.uniform(.62, 1.12) for _ in TIPS]; BALL = [(math.sin(math.pi * i / 7) * math.cos(TAU * j / 12), math.sin(math.pi * i / 7) * math.sin(TAU * j / 12), math.cos(math.pi * i / 7)) for i in range(8) for j in range(12)]      # 13 uneven fingers, each with a round pearl at its tip, as in a real splash
def crown_shape(t, nr=15, na=182):
    a = np.linspace(0, TAU, na, endpoint=False); u = np.linspace(0, 1, nr); R = 1.0 + 3.9 * (1 - math.exp(-t / 5.0)); H = 5.0 * math.sin(math.pi * min(1, (t + .8) / 17.5)) ** .8; dA = [np.abs((a - k + math.pi) % TAU - math.pi) for k in TIPS]; sp = sum(e * np.exp(-(x_ / .115) ** 2) for e, x_ in zip(TH, dA)); h = H * (.52 + .06 * np.sin(5 * a + 1) + .62 * sp * smooth(t / 5)); r = R + np.outer(u ** 1.9, .42 * R + .55 * sp); z = np.outer(np.sin(np.pi / 2 * u) ** 1.15, h) - .25; th = .15 * (1 - u) + .035
    bl = np.array(BALL); rb = [.10 + .020 * t * e for e in TH]; ends = [(float(np.interp(k % TAU, a, r[-1], period=TAU)), float(np.interp(k % TAU, a, z[-1], period=TAU)) + .5 * b0 + .012 * max(0, t - 6) ** 2 * e) for k, e, b0 in zip(TIPS, TH, rb)]; pearls_ = np.concatenate([bl * b0 + (e_[0] * math.cos(k), e_[0] * math.sin(k), e_[1]) for k, e_, b0 in zip(TIPS, ends, rb)])
    def ring(r, z): return np.stack([r * np.cos(a), r * np.sin(a), z], -1)
    return np.concatenate([ring(r[i] + th[i], z[i]) for i in range(nr)] + [ring(r[i] - th[i], z[i]) for i in range(nr - 1, -1, -1)] + [pearls_]).reshape(-1, 3)
na, nn = 182, 30; Fc = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nn - 1) for j in range(na)]; nb = na * nn; Fc += [(nb + k_ * 96 + i * 12 + j, nb + k_ * 96 + (i + 1) * 12 + j, nb + k_ * 96 + (i + 1) * 12 + (j + 1) % 12, nb + k_ * 96 + i * 12 + (j + 1) % 12) for k_ in range(13) for i in range(7) for j in range(12)]
cw = M['Crystal water'].copy(); cw.name = 'Crown water'; M['Crown water'] = cw; [setattr(n_.inputs['IOR'], 'default_value', 1.16) for n_ in cw.node_tree.nodes if 'IOR' in n_.inputs]
cr = mesh_from('Crown', crown_shape(0), Fc, T, 'Crown water'); cr.shape_key_add(name='Basis'); TS = list(range(0, 18))
for t_ in TS[1:]:
    b_ = cr.shape_key_add(name=f't{t_}'); b_.data.foreach_set('co', crown_shape(t_).astype(np.float32).ravel())
    for f, v in ((HIT + t_ - 1, 0), (HIT + t_, 1), (HIT + t_ + 1, 0)): b_.value = v; b_.keyframe_insert('value', frame=f)
for f, h in ((F0, True), (HIT, False), (HIT + 17, True)): cr.hide_render = h; cr.keyframe_insert('hide_render', frame=f)
BD = bpy.data.collections.new('Pearls'); land.PROTO.children.link(BD); k = Mesh(); k.ball((0, 0, 0), 1, 'Crystal water', 24, 14); k.build('Pearl', BD, shade=True); fg = kit.flying('Pearls fly', BD); QF = []
for i in range(120): a = q.uniform(0, TAU); v = q.uniform(14, 40); out = q.uniform(16, 44); QF.append(dict(p=(1.4 * math.cos(a), 1.4 * math.sin(a), .6), v=(out * math.cos(a), out * math.sin(a), v * 1.25), t0=HIT + q.uniform(0, 4), life=2 * v * 1.25 / 95 , g=95.0, size=.07 * (.34 / .07) ** (q.random() ** 1.8), pick=0, rot=(0, 0, 0), spin=(0, 0, 0)))
kit.fly('Splash pearls', T, fg, QF)
k = Mesh(); k.lathe([(2.6, -.2), (1.5, .15), (.85, .8), (.55, 1.9), (.42, 3.0), (.62, 3.9), (.70, 4.5), (.45, 5.05), (.01, 5.25)][::-1], 40, 'Crystal water'); jet = k.build('Column', T, shade=True)
for f in FR: t_ = f - HIT - 9; s = max(1e-4, math.sin(math.pi * clamp(t_ / 22)) ** .8) if 0 <= t_ <= 22 else 1e-4; jet.scale = (1.0, 1.0, s); jet.keyframe_insert('scale', frame=f); jet.hide_render = not 0 < t_ < 22; jet.keyframe_insert('hide_render', frame=f)

# ------------------------------------------------------------------ a thread of gold runs with the current; it starts where the drop went in
m, g, b, o_ = node_mat('Gold thread'); al = sattr(g, 'along')[2]; fr_ = value(g, 'Front', lambda f: 150 * max(0, (f - HIT - 6) / 24) ** 1.6); on = g.m('LESS_THAN', al, fr_); em = g.n('ShaderNodeEmission', {'Color': (*S('#FFC83A'), 1), 'Strength': 5.0}); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.L.new(on, mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o_.inputs['Surface']); M['thread'] = m
yy = np.linspace(0, 430, 260); cx = bendx(yy) + 1.3 * np.sin(yy / 24.0) * smooth_(yy / 30); V, Fc, A_ = [], [], []
for i, (a, b2) in enumerate(zip(cx, yy)):
    for j in range(8): th = TAU * j / 8; w = .30 + .0035 * b2; V.append((a + w * math.cos(th), b2, .34 + .16 * math.sin(th))); A_.append(b2)
Fc = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(259) for j in range(8)]; mesh_from('Gold thread', V, Fc, T, 'thread', None, {'along': A_})

# ------------------------------------------------------------------ pebbles, grass on the banks, roses behind
pb = lib.scatter('Pebbles', land.pebble_types(), 0.0); L = []
while len(L) < 620:
    px, py = q.uniform(-75, 75), q.uniform(-30, 230); dd = abs(px - float(bendx(py))) - float(HWID(py)); 
    if not -14 < dd < 9 and q.random() < .8: continue
    if math.hypot(px, py) < 9: continue
    ix, iy = np.searchsorted(x, px) - 1, np.searchsorted(y, py) - 1; s = 1.5 * (11 / 1.5) ** (q.random() ** 2.0); L.append((Vector((px, py, Z[iy, ix] - .10 * s)), (0, 0, q.uniform(0, 6)), s, 0, q.randrange(5)))
lib.points('Pebbles on the bank', L, LAND, pb)
GR = bpy.data.collections.new('Bank grass'); land.PROTO.children.link(GR)
for i in range(4):
    qq = random.Random(70 + i); LL = [leaflet((qq.uniform(-1.5, 1.5), qq.uniform(-1.5, 1.5), 0), (qq.uniform(-.7, .7), qq.uniform(-.7, .7), 1), (qq.uniform(-1, 1), -1, .2), qq.uniform(8, 17), qq.uniform(.35, .6), '#2F6B24', '#A9D053', droop=qq.uniform(.2, .6), fold=.1, nu=5, nv=13) for _ in range(24)]; sheets_to_mesh(f'Grass {i}', LL, GR, 'rleaf')
gs = lib.scatter('Grass', GR, .06); L = []
while len(L) < 900:
    px, py = q.uniform(-150, 150), q.uniform(2, 330); dd = abs(px - float(bendx(py))) - float(HWID(py))
    if dd < 5 or (dd > 60 and q.random() < .6): continue
    ix, iy = np.searchsorted(x, px) - 1, np.searchsorted(y, py) - 1; L.append((Vector((px, py, Z[iy, ix] - .5)), (0, 0, q.uniform(0, 6)), q.uniform(.7, 1.5), q.random() * .3, q.randrange(4)))
lib.points('Grass on the banks', L, LAND, gs)
PR = bpy.data.collections.new('Bush types'); land.PROTO.children.link(PR); rose_bushes(PR); bs = lib.scatter('Bushes', PR, .03); L = []
while len(L) < 150:
    px, py = q.uniform(-150, 150), q.uniform(22, 330); dd = abs(px - float(bendx(py))) - float(HWID(py))
    if not 10 < dd < 75: continue
    ix, iy = np.searchsorted(x, px) - 1, np.searchsorted(y, py) - 1; s = q.uniform(1.6, 3.2); L.append((Vector((px, py, Z[iy, ix] + 8.5 * s)), (q.uniform(-.25, .25), q.uniform(-.25, .25), q.uniform(-1, 1)), s, q.random() * .3, q.randrange(6)))
lib.points('Roses on the banks', L, LAND, bs)

# ------------------------------------------------------------------ light after the rain, camera
parts.light('Sun', SC, 'SUN', (30, 60, 42), (0, 0, 0), 5.2, colour='#FFE6B8', angle=1.6); parts.light('Front light', SC, 'SUN', (-25, -40, 40), (0, 0, 0), 1.5, colour='#EAF6FF', angle=16.0); parts.light('Window', SC, 'AREA', (-14, -16, 34), (0, 0, 12), 5200, (10, 14), '#FFFFFF'); SC.world = kit.sky('After the rain', '#F3EBCB', '#BFE0DC', '#6FB2CE', '#FFE09A', (30, 60, 30), 8.0, .9, .45, .95, below='#33401F')
at0, at1 = at(378) + Vector((1.5, 0, -1.1)), at(398) + Vector((1.3, 0, -1.2))
pose = land.pose_of([(378, tuple(at0), 10.4, -16, 13, 26), (398, tuple(at1), 9.6, -10, 11, 26), (428, (-.4, 0, 14.4), 9.4, 2, 6, 26), (437, (0, 0, 12.6), 10.5, 4, 5, 26), (446, (0, 0, 5.6), 15.0, 6, 9, 27), (453, (0, 0, 2.6), 17.5, 7, 13, 28), (466, (0, 1, 2.6), 21.0, 6, 12, 30), (480, (0, 8, 4.0), 30.0, 3, 10, 32)])
co = parts.bake('Camera G', SC, ST, pose, F0, F1, 1.0, (.05, 1500))
for f in FR: _, D, _, _, h_, _ = pose(f); W_ = 2 * D * math.tan(math.radians(h_ / 2)); co.data.dof.focus_distance = D; co.data.dof.aperture_fstop = (co.data.lens / 1000) / (.030 * D); co.data.dof.keyframe_insert('aperture_fstop', frame=f); co.data.dof.keyframe_insert('focus_distance', frame=f)
key_values(FR); SC['blur'] = f'{LET}-{HIT + 14}'; parts.finish([SC], 'stream.blend', samples=96, exposure=.0, clear=24); SC.cycles.transmission_bounces = 14; SC.cycles.max_bounces = 16; bloom(SC, 1.5, .22, .5); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('stream.blend'), compress=True); print('DONE stream')
