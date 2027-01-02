"""L, first the (refused) hook of the short version, frames 0-168; the short "Raaz" shows its frames 0-91 at reel frames 526-617. night on the lake. Light glows deep in the water, then lightning shoots UP out of it, splits into fifteen arms and each arm switches on one house (14 + 1, the golden one). Then it is gone, the houses stay lit, and the camera looks for a cable: there is none.
Real: the shape of the lake; fourteen Forest Department buildings and one of the UT Secretariat got the credit. Illustration: everything else. Lightning is a symbol for "no cable", houses are symbols.
Word times of voice take v2c (frames): pandrah 18, buildings 28, bijli 43, ghataye 56, bina 91, taar 113, kaise 141.
  blender -b --python build_bolt.py  ->  bolt.blend, bolt_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, real, lake, spray, town
from lib import Mesh, settle
from kit import NG
from parts import node_mat, sattr, mix
from land import *
from real import *
F0, F1 = 0, 168; SC, C = land.scene('L Lightning', F0, F1); FR = range(F0, F1 + 1); setup(); ground_mat(); water_mat(film=lambda f: .5, ior=1.5, calm=.62, tint='#123038', green='#1E4A4A', deep='#0E2C38'); town.materials(); spray.spray_mat(); spray.spray_mat('Hot spray', '#CFE9FF', glow=.5)
UP, HITS, OFF = 15, (28, 80), 98                                    # the strike, the first and the last house, the bolt dies
BX, BY, TOP = 64.0, 6.0, 33.0; NEAR = lambda a, b: 84 < a < 190 and abs(b - 8) < 70
flick = lambda f: .78 + .22 * math.sin(f * 2.4) * math.sin(f * 1.13 + 1) + (.55 if f in (34, 47, 48, 61, 73) else 0)
def power(f): return 0.0 if f < UP else (1.9 * math.exp(-(f - UP) / 4.0) + 1.0) * flick(f) * (1 - smooth((f - OFF + 4) / 7))
deepglow = lambda f: (.35 + .65 * smooth((f + 4) / 17)) * (1 + .15 * math.sin(f * 1.9)) * (1 - smooth((f - OFF) / 14))
ring(lambda f: 1.0 + 2.2 * max(0, f - UP), lambda f: 4.5 * smooth((f - UP) / 2) * math.exp(-max(0, f - UP) / 16), width=1.2, tail=9.0, colour='#5FC8FF', centre=(BX, BY))
lake.plant = lambda home, **k: (0, []); lake.bridge = lambda home, **k: None      # since the story "Raaz" (C3.61) the plant is the secret: it is not in this picture (the draft of the refused hook still had it in the dark behind the houses)
lake.world(C, F0, F1, (243.0, 3.0), box=((-345, 150), (-330, 130)), lower=True, life=False, clear=NEAR)
# ------------------------------------------------------------------ houses: seven on each side of a free lane, the golden one at its end
T = [town.office(k, 3 + k, land.PROTO) for k in range(4)]; q = random.Random(21); H = []
for x, ys in ((52.0, (14.5, 25.5)), (63.5, (18.0, 28.5)), (75.0, (14.0, 24.0)), (86.0, (17.5,))): H += [(x + q.uniform(-.8, .8), BY + s * y) for y in ys for s in (-1, 1)]
kinds = [0, 2, 1, 3, 2, 0, 3, 1, 0, 2, 1, 3, 2, 0]; order = [1, 6, 11, 2, 12, 5, 8, 3, 10, 7, 0, 13, 4, 9]; hit = {}; roofs = []; pts = {}
def lights(o, t):
    for f in FR: on = smooth((f - t) / 3) * (1 if f > t + 11 else (.45 + .55 * ((f * 7) % 5 > 1))); o.color = (on, max(0.0, 1 - abs(f - t - 1) / 9) if f >= t else 0.0, 0, 1); o.keyframe_insert('color', frame=f); o.location.z = .05 * math.sin(f * .10 + t) - .35 * math.exp(-max(0, f - t) / 5) * (f >= t) * math.cos((f - t) * .8); o.keyframe_insert('location', frame=f)
foam_mat()
for n_, i in enumerate(order):
    me, (w, d, top) = T[kinds[i]]; x, y = H[i]; t = round(lerp(HITS[0], HITS[1] - 8, n_ / 13)); o = bpy.data.objects.new(f'Office {n_ + 1}', me); C['Things'].objects.link(o); o.location = (x, y, 0); o.rotation_euler[2] = math.atan2(6 - y, 128 - x) * .6 + q.uniform(-.03, .03); lights(o, t); roofs.append((Vector((x, y, top + .1)), t)); pts[f'b{n_ + 1}'] = (x, y, top + .6)
GX = 45.0; g_, top = town.golden(C['Things']); g_.location = (GX, BY, 0); lights(g_, HITS[1]); roofs.append((Vector((GX + 1.5, BY, top + .1)), HITS[1])); pts['gold'] = (GX, BY, top + .6)
# ------------------------------------------------------------------ lightning: broken lines; Col = (how far along, core or glow); the object's colour = (front, brightness)
def spark_mat(name, colour, e):
    m = bpy.data.materials.new(name); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); u = g.sep(sattr(g, 'Col')[0])[0]; fr, br, _ = g.sep(g.n('ShaderNodeObjectInfo').outputs['Color'])
    s = g.n('ShaderNodeEmission', {'Color': (*S(colour), 1), 'Strength': g.m('MULTIPLY', br, e)}); x = g.n('ShaderNodeMixShader', {0: g.m('LESS_THAN', u, fr)}); g.L.new(g.n('ShaderNodeBsdfTransparent').outputs[0], x.inputs[1]); g.L.new(s.outputs[0], x.inputs[2]); g.L.new(x.outputs[0], g.N['Material Output'].inputs['Surface']); m.cycles.emission_sampling = 'NONE'; M[name] = m
spark_mat('core', '#A9DCFF', 17.0); spark_mat('branch', '#4FB4FF', 9.0)
def jag(a, b, r, amp, lev=6, arch=0.0):
    P = [Vector(a), Vector(b)]; L = (P[1] - P[0]).length; s = amp * L
    for _ in range(lev):
        Q = [P[0]]
        for p, n in zip(P, P[1:]): d = (n - p).normalized(); v = Vector(r.normal(0, 1, 3)); v -= d * v.dot(d); Q += [(p + n) / 2 + v * s * .5, n]
        P = Q; s *= .52
    return [p + Vector((0, 0, arch * math.sin(math.pi * i / (len(P) - 1)))) for i, p in enumerate(P)]
def strand(k, P, r0, r1, m, u0=0.0, u1=1.0, sides=6):
    n = len(P); i = len(k.c); k.tube(P, [lerp(r0, r1, j / (n - 1)) for j in range(n)], sides, m, (0, 0, 0)); k.c[i:] = [(lerp(u0, u1, (j // sides) / (n - 1)), 0, 0) for j in range(len(k.c) - i)]
def bolt(name, a, b, seed, r0, r1, amp, twigs, t, grow, looks=3, arch=0.0, lev=6, bright=1.0, hold=None):
    """the same way drawn `looks` times a little differently; they take turns, two frames each, so it crackles"""
    for v in range(looks):
        r = np.random.default_rng(seed); P = jag(a, b, r, amp, lev, arch); r = np.random.default_rng(seed * 31 + v + 1); P = [p + Vector(r.normal(0, r0 * .9, 3)) * math.sin(math.pi * i / (len(P) - 1)) for i, p in enumerate(P)]; k = Mesh(); strand(k, P, r0, r1, 'core')
        for _ in range(twigs): i = int(r.uniform(.08, .85) * len(P)); p = P[i]; d = (Vector(b) - Vector(a)).normalized(); e = Vector(r.normal(0, 1, 3)); e = (e - d * e.dot(d)).normalized(); l = (Vector(b) - Vector(a)).length * r.uniform(.10, .30); u = i / len(P); strand(k, jag(p, p + (e * .8 + d * .6) * l, r, .22, 4), r0 * .42, .012, 'branch', u, min(.999, u + .25), 5)
        o = k.build(f'{name} {v}', C['Things'], shade=True); o.visible_shadow = False
        for f in range(max(F0, t - 1), F1 + 1):
            live = f >= t and f < OFF + 2; o.hide_render = not (live and (f // 2) % looks == v); o.keyframe_insert('hide_render', frame=f)
            h = bright * (1.0 if f < t + grow + 3 else (hold if hold is not None else 1.0)) * flick(f) * (1 - smooth((f - OFF + 4) / 6)); o.color = (clamp((f - t + 1) / grow, 0, 1.01) if f >= t else 0.0, h, 0, 1); o.keyframe_insert('color', frame=f)
        o.hide_render = True; o.keyframe_insert('hide_render', frame=F0) if t > F0 + 1 else None
K = Vector((BX - 1, BY, TOP)); bolt('Trunk', (BX, BY, -.4), K, 11, .36, .24, .11, 13, UP, 4)
for j, (dx, dy, dz) in enumerate(((-6, -13, 15), (-4, 12, 18), (-10, 2, 22))): bolt(f'Crown {j}', K, K + Vector((dx, dy, dz)), 50 + j, .17, .02, .17, 6, UP + 3, 4, lev=5, bright=.7, hold=.45)
for n_, (p, t) in enumerate(roofs): bolt(f'Arm {n_ + 1}', K, p, 100 + n_, .11 if n_ < 14 else .22, .08 if n_ < 14 else .17, .10, 5 if n_ < 14 else 8, t - 4, 4, arch=3.5, lev=5, hold=.42)
for n_, (p, t) in enumerate(roofs):
    l = parts.light(f'Window light {n_}', SC, 'POINT', p + Vector((6.0, 0, -3.0)), (0, 0, 0), 1.0, 1, '#FFC27A', glossy=False); l.data.shadow_soft_size = 1.2; l.visible_camera = False
    for f, e_ in ((t - 1, 0.0), (t + 3, 900.0 if n_ < 14 else 2200.0)): l.data.energy = e_; l.data.keyframe_insert('energy', frame=f)
# sparks on every roof
def burst(name, p, t, seed, n, v0, mat_, r=(.02, .06)):
    r_ = np.random.default_rng(seed); a, e = r_.uniform(0, TAU, n), r_.uniform(.05, 1.35, n); s = v0 * r_.uniform(.25, 1, n); V = np.c_[np.cos(a) * np.cos(e) * s, np.sin(a) * np.cos(e) * s, np.sin(e) * s]; k_ = np.full(n, .9); L = r_.uniform(.25, .95, n)
    return spray.cloud(name, C['Water'], dict(p=np.tile(np.array(p), (n, 1)), v=V, k1=k_, tr=np.full(n, 9.0), k2=k_, L=L, ph=0 * L, t0=t + r_.uniform(0, 3, n), r=r_.uniform(*r, n)), mat_, once=True)
lib.mat('Ember', S('#FFD27A'), .5, emit=26.0); M.setdefault('Ember', bpy.data.materials.get('Ember'))
for n_, (p, t) in enumerate(roofs): burst(f'Sparks {n_}', p, t, 300 + n_, 260 if n_ < 14 else 700, 11 if n_ < 14 else 15, 'Ember')
# ------------------------------------------------------------------ the water bursts open: a crown of drops and a column
r = np.random.default_rng(4); n = 42000; a = r.uniform(0, TAU, n); ti = np.radians(np.where(r.random(n) < .55, r.normal(24, 6, n), np.abs(r.normal(0, 9, n)))); sp = (6 + 17 * r.random(n) ** 1.5) * (.8 + .2 * np.sin(a * 9 + 1) * np.sin(a * 4)); V = np.c_[np.sin(ti) * np.cos(a) * sp, np.sin(ti) * np.sin(a) * sp, np.cos(ti) * sp]; p = np.c_[BX + 1.3 * np.cos(a), BY + 1.3 * np.sin(a), np.full(n, .02)]; k1 = np.full(n, .22); tr = np.full(n, 9.0); L, _ = spray.life(p, V, k1, tr, k1)
spray.cloud('Crown of water', C['Water'], dict(p=p, v=V, k1=k1, tr=tr, k2=k1, L=L, ph=0 * L, t0=UP - 1 + r.uniform(0, 5, n), r=.012 * np.exp(r.uniform(0, 1.6, n))), 'Spray', once=True); spray.splashes('Boiling', C['Water'], (BX, BY), 5.5, 4000, UP - 2, 9, v=(2.0, 6.5), r=(.014, .05)).hide_render = False
# ------------------------------------------------------------------ light deep in the water: a soft glowing cloud just on the surface
m = bpy.data.materials.new('Deep glow'); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); P = pos(g); x, y, _ = g.sep(P); dx, dy = g.m('SUBTRACT', x, BX), g.m('SUBTRACT', y, BY); F = value(g, 'Glow frame', lambda f: f); n1 = noise(g, g.v('ADD', P, g.xyz(0, 0, g.m('MULTIPLY', F, .05))), .30, 6.0, .62, 1.0)
d = g.m('ADD', g.m('SQRT', g.m('ADD', g.m('MULTIPLY', dx, dx), g.m('MULTIPLY', dy, dy))), g.m('MULTIPLY', g.m('SUBTRACT', n1, .5), 13.0)); e_ = g.m('ADD', g.m('MULTIPLY', g.m('EXPONENT', g.m('DIVIDE', d, -6.0)), 1.7), g.m('MULTIPLY', g.m('EXPONENT', g.m('DIVIDE', d, -1.9)), 7.0)); s = g.n('ShaderNodeEmission', {'Color': (*S('#2FA8FF'), 1), 'Strength': g.m('MULTIPLY', e_, value(g, 'Glow', deepglow))}); ad = g.n('ShaderNodeAddShader'); g.L.new(g.n('ShaderNodeBsdfTransparent').outputs[0], ad.inputs[0]); g.L.new(s.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface']); m.cycles.emission_sampling = 'NONE'; M['deepglow'] = m
k = Mesh(); k.lathe([(.01, .05), (30, .05)], 64, 'deepglow', (BX, BY, 0)); k.build('Deep glow', C['Water'])
# ------------------------------------------------------------------ light from the bolt, night sky with clouds that flash, a cold moon
for nm, at, e_, s_ in (('Bolt low', (BX, BY, 7), 9000, 1.5), ('Bolt high', (BX, BY, 24), 60000, 3.0)):
    l = parts.light(nm, SC, 'POINT', at, (0, 0, 0), 1.0, 1, '#9CD4FF', glossy=False); l.data.shadow_soft_size = s_; l.visible_camera = False
    for f in FR: l.data.energy = e_ * (power(f) + (.10 * deepglow(f) if nm == 'Bolt low' else 0)); l.data.keyframe_insert('energy', frame=f)
w = bpy.data.worlds.new('Night'); w.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = w.node_tree, w.node_tree.nodes, w.node_tree.links; D = g.n('ShaderNodeTexCoord').outputs['Generated']; x, y, z = g.sep(D); base = mix(g, g.step(z, -.02, .55), S('#2C6E8E'), S('#0C1C44')); base = g.v('SCALE', base, .62)
q_ = g.m('DIVIDE', 1.0, g.m('ADD', g.m('MAXIMUM', z, 0.0), .16)); PP = g.xyz(g.m('MULTIPLY', x, q_), g.m('MULTIPLY', y, q_), 0.0); cl = g.step(noise(g, g.v('ADD', PP, g.v('SCALE', noise(g, PP, .8, 3.0, out=1), .9)), .9, 9.0, .62, .4), .40, .72); flash = value(g, 'Flash', lambda f: min(2.2, power(f)))
near = g.m('POWER', g.m('MAXIMUM', g.v('DOT_PRODUCT', g.v('NORMALIZE', D), tuple(Vector((-1, 0, .55)).normalized()), out=1), 0.0), 5.0); c = g.v('ADD', g.v('SCALE', base, g.m('SUBTRACT', 1.15, g.m('MULTIPLY', cl, .5))), g.v('SCALE', tuple(S('#5E8FE0')), g.m('MULTIPLY', g.m('MULTIPLY', cl, near), g.m('MULTIPLY', flash, .62)))); g.L.new(c, g.N['Background'].inputs[0]); g.N['Background'].inputs[1].default_value = 1.0; SC.world = w
mo = parts.light('Moon', SC, 'SUN', (80, -60, 90), (40, 0, 0), .9, 1, '#9FC4FF', 1.5); fl = parts.light('Front light', SC, 'AREA', (150, -26, 44), (66, 6, 3), 15000.0, 46.0, '#8FB6FF', glossy=False); fl.visible_camera = False
haze(('leaf', 'bark', 'ground'), lambda f: .9, 243.0, 3.0, 900.0, sunny=(.03, .07, .11), shade=(.022, .05, .085), most=.86)
# ------------------------------------------------------------------ camera: low over the water, thrown back by the strike; then slowly between the lit houses
sh = lambda f: 0 if f < UP else 1.0 * math.exp(-(f - UP) / 6.0) + (.25 * sum(math.exp(-(f - t) / 2.5) for _, t in roofs if f >= t))
KEYS = [(0, (116.0, 7.5, 6.5), (BX, BY, 10.0), 49.0), (UP, (112.0, 7.3, 6.0), (BX, BY, 10.5), 49.0), (UP + 8, (124.0, 7.0, 9.0), (BX, BY, 16.0), 54.0), (60, (127.5, 6.0, 14.6), (BX, BY, 13.0), 58.0), (92, (127.0, 5.0, 14.8), (60, BY, 10.0), 57.0), (122, (111.0, 4.8, 6.0), (54, BY, 6.5), 55.0), (F1, (131.0, 6.0, 15.5), (60, BY, 6.5), 57.0)]
pose = lake.path(KEYS)
def shaken(f): t, D_, az, el, h, fo = pose(f); s = sh(f) * .55; return (t[0], t[1] + s * math.sin(f * 2.9), t[2] + s * math.sin(f * 3.7 + 1)), D_, az, el, h, fo
parts.bake('Camera L', SC, C['Studio'], shaken, F0, F1, None, (.3, 5000))
pts.update(bolt=(BX, BY, 12.0), foot=(BX, BY, 0.0), knot=tuple(K)); json.dump({n_: {f: [round(v) for v in kit.pixel('Camera L', f, p_)[:2]] for f in FR} for n_, p_ in pts.items()}, open(os.path.join(HERE, 'bolt_points.json'), 'w'), separators=(',', ':'))
key_values(FR); wet.bloom(SC, 1.6, .26, .62); SC['blur'] = f'{F0}-{F1}'; parts.finish([SC], 'bolt.blend', view='AgX', look='AgX - Medium High Contrast', shutter=.18, clear=24)
