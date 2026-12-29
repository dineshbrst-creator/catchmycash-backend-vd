"""K, the icons that stand on the owner's maps: small turning models on a see-through ground (90 frames each, square pictures).      blender -b --python build_toys.py  ->  toys.blend
k0000-0089 the swan boat on a round piece of lake = Sukhna Lake   k0100-0189 a small stone dam with water = "baandh"   k0200-0289 a drop over a ring of water = water you can see on the map   k0300-0389 two eyes that look
round ("nazar hatao", "peeche dekho"): 0-29 they look down to the boats, 30-89 up to the hills."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
import numpy as np
from mathutils import Vector
import lib, kit, parts, land
from land import *
F0, F1 = 0, 389; SC, C = scene('K Icons', F0, F1); r = np.random.default_rng(6); G = 60.0; T0 = lambda n: n * 100
hold = lambda n: range(n * 100, n * 100 + 90)
def disc(name, home, R, z0, z1, m, n=72): k = Mesh(); k.v = [(R * math.cos(TAU * i / n), R * math.sin(TAU * i / n), z) for z in (z0, z1) for i in range(n)]; k.f = [tuple(range(n, 2 * n)), tuple(range(n - 1, -1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; k.m = [m] * (n + 2); return k.build(name, home, bevel=.04)
def turn(n, a0=-24, a1=26): e = lib.empty(f'Turn {n}', C['Things'], (n * G, 0, 0)); [(setattr(e, 'rotation_euler', (0, 0, math.radians(lerp(a0, a1, .5 - .5 * math.cos(math.pi * (f - T0(n)) / 89))))), e.keyframe_insert('rotation_euler', frame=f)) for f in hold(n)]; return e
def under(o, e): o.parent = e; return o
M['rim'] = mat('Rim', S('#FFF3DA'), .45, coat=.4); M['lawn'] = mat('Lawn', S('#7DB348'), .9, .25, 5.0, .3); M['earth'] = mat('Earth', S('#9A5328'), .9, .2, 2.0, .3); water('lake', '#138F95', '#35C9BE', 1.0, .8, 1.4); water('mudlake', '#9A6232', '#C08A50', 1.0, .7, 1.4, mud=.7, rough=.3); falls('falls'); foam_mat()
# 0 the swan boat
e = turn(0); under(disc('Rim 0', C['Things'], 3.15, -.55, 0, 'rim'), e); under(disc('Lake 0', C['Things'], 2.86, -.2, .05, 'lake'), e); s = under(swan(C['Things']), e)
for f in hold(0): a = TAU * f / 45; s.location = (0, 0, .02 + .05 * math.sin(a)); s.rotation_euler = (math.radians(2.6 * math.sin(a + .6)), math.radians(3.2 * math.sin(a)), 0); s.scale = (3.0,) * 3; [s.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
for j in range(2): k = Mesh(); n = 64; w = 1.75 + .5 * j; k.v = [(w * q * math.cos(TAU * i / n) * 1.12, w * q * .78 * math.sin(TAU * i / n), .07) for q in (1, 1.035) for i in range(n)]; k.f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; k.m = ['foam'] * n; under(k.build(f'Wave {j}', C['Things']), e)
# 1 the small dam: brown water behind, clear water in front
e = turn(1, -30, 14); under(disc('Rim 1', C['Things'], 3.15, -.75, 0, 'rim'), e); under(disc('Ground 1', C['Things'], 2.9, -.2, .06, 'lawn'), e); k = Mesh()
def prism(k, pts, x0, x1, m): i, n = len(k.v), len(pts); k.v += [(x0, *p) for p in pts] + [(x1, *p) for p in pts]; k.f += [tuple(range(i + n - 1, i - 1, -1)), tuple(range(i + n, i + 2 * n))] + [(i + j, i + (j + 1) % n, i + n + (j + 1) % n, i + n + j) for j in range(n)]; k.m += [m] * (n + 2)
M['cap'] = mat('Coping', S('#F0E4C8'), .7, .1, 3.0, .2); W_ = 2.75
for a, b, h in ((-W_, -.62, 1.75), (.62, W_, 1.75), (-.62, .62, 1.15)): prism(k, [(-.50, 0), (.42, 0), (.30, h), (-.18, h)], a, b, 'masonry'); prism(k, [(-.26, h), (.38, h), (.38, h + .15), (-.26, h + .15)], a - .02, b + .02, 'cap')
under(k.build('Dam 1', C['Things'], bevel=.03), e); th = np.linspace(0, math.pi, 40); q = [(2.84 * math.cos(t), 2.84 * math.sin(t)) for t in th]; under(mesh_from('Brown water', [(x, max(.3, y), 1.22) for x, y in q], [tuple(range(40))], C['Things'], 'mudlake', shade=False), e); k = Mesh(); k.v = [(x, max(.3, y), z) for z in (0, 1.22) for x, y in q]; k.f = [(i, i + 1, 41 + i, 40 + i) for i in range(39)]; k.m = ['earth'] * 39; under(k.build('Bank 1', C['Things']), e)
V, U = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 14), indexing='ij'); s_ = V * 2.1; under(mesh_from('Fall 1', np.stack([(U - .5) * 1.12, np.interp(s_, [0, .5, .8, 2.1], [.36, -.28, -.50, -.86]), np.interp(s_, [0, .5, .8, 2.1], [1.33, 1.33, 1.12, .08])], -1).reshape(-1, 3), grid_faces(30, 14), C['Things'], 'falls', attrs={'u': U.ravel(), 'v': s_.ravel()}), e)
under(mesh_from('Clear water', [(1.0 * (1 + .45 * v) * u, -.7 - 2.1 * v, .09) for v in np.linspace(0, 1, 8) for u in (-.75, .75)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(7)], C['Things'], 'lake', shade=False), e); foam_patch('White 1', C['Things'], e, 0, -.98, .85, .42, .12)
P = [(-2.1, -1.0), (-1.45, -1.9), (2.0, -1.1), (1.5, -1.95), (-2.35, -.2 - .3)]; n = len(P); under(stand('Trees 1', C['Things'], tree_types(), np.c_[np.array(P), np.full(n, .05)], r.uniform(0, 6, n), np.array([.22, .17, .20, .16, .15]), np.arange(n) % 6, .02), e)
# 2 the drop
e = turn(2, 0, 0); m, g, b, o = node_mat('Drop'); x, y, z = g.sep(pos(g)); c = mix(g, g.step(z, .4, 3.6), S('#0791C9'), S('#7FEBFF')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .06; b.inputs['Coat Weight'].default_value = 1.0; g.L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .22; M['drop'] = m; M['shine'] = mat('Shine', S('#FFFFFF'), .1, emit=1.0)
n, h = 48, 40; t = np.linspace(0, math.pi, h); rad = np.sin(t) * (np.sin(t / 2) ** 1.6) * 1.42; zz = -np.cos(t) * 1.75 * np.where(t > math.pi / 2, 1.0, 1.0); zz = np.interp(t, [0, math.pi], [1.0, 1.0]) * np.cos(t) * 1.9; TH, _ = np.meshgrid(np.linspace(0, TAU, n + 1), t); d = under(mesh_from('Drop', np.stack([rad[:, None] * np.cos(TH), rad[:, None] * np.sin(TH), zz[:, None] + 0 * TH], -1).reshape(-1, 3), grid_faces(h, n + 1), C['Things'], 'drop'), e)
for f in hold(2): a = TAU * (f - 200) / 45; d.location = (0, 0, 2.35 + .18 * math.sin(a)); d.scale = (1 + .03 * math.sin(a * 2),) * 2 + (1 - .03 * math.sin(a * 2),); d.keyframe_insert('location', frame=f); d.keyframe_insert('scale', frame=f)
sh = Mesh(); sh.v, sh.f, sh.m = [], [], []
for (cx, cz, w, hh, ro) in ((-.50, -.55, .15, .42, -.30), (-.62, -1.12, .10, .13, 0)):
    i = len(sh.v); q_ = [(cx + w * math.cos(u) * math.cos(ro) - hh * math.sin(u) * math.sin(ro), cz + w * math.cos(u) * math.sin(ro) + hh * math.sin(u) * math.cos(ro)) for u in np.linspace(0, TAU, 28, endpoint=False)]; rz = lambda z_: float(np.interp(-z_, -zz, rad)); sh.v += [(px, -math.sqrt(max(.01, rz(pz) ** 2 - px ** 2)) - .11, pz) for px, pz in q_]; sh.f += [tuple(range(i, i + 28))]; sh.m += ['shine']
sh.build('Shine', C['Things']).parent = d
under(disc('Rim 2', C['Things'], 2.35, -.35, 0, 'rim'), e); under(disc('Lake 2', C['Things'], 2.1, -.2, .05, 'lake'), e)
# 3 the eyes
e = lib.empty('Eyes', C['Things'], (3 * G, 0, 0)); m, g, b, o = node_mat('Eyeball'); up = lambda f: smooth((f - 330) / 9); gx = lambda f: lerp(-.40, .24, up(f)) + .05 * math.sin((f - 300) * .23) * up(f); gz = lambda f: lerp(-.50, .56, up(f)); gy = lambda f: -math.sqrt(1 - gx(f) ** 2 - gz(f) ** 2); q = [sattr(g, n)[2] for n in ('dx', 'dy', 'dz')]
dot = lambda A: g.m('ADD', g.m('ADD', g.m('MULTIPLY', q[0], A[0]), g.m('MULTIPLY', q[1], A[1])), g.m('MULTIPLY', q[2], A[2])); G3 = [value(g, n, fn) for n, fn in (('Gx', gx), ('Gy', gy), ('Gz', gz))]; d_ = dot(G3); hv = lambda f: np.array([gx(f) + .15, gy(f), gz(f) + .19]) / np.linalg.norm([gx(f) + .15, gy(f), gz(f) + .19]); H3 = [value(g, n, lambda f, i=i: float(hv(f)[i])) for i, n in enumerate(('Hx', 'Hy', 'Hz'))]
c = mix(g, g.step(d_, .795, .805), S('#FFFFFF'), S('#0B4E63')); c = mix(g, g.step(d_, .825, .845), c, S('#19A9B5')); c = mix(g, g.step(d_, .918, .926), c, S('#04141A')); c = mix(g, g.step(dot(H3), .9885, .9915), c, S('#FFFFFF')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .16; b.inputs['Coat Weight'].default_value = .9; g.L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .20; M['white'] = m
th, ph = np.meshgrid(np.linspace(0, math.pi, 90), np.linspace(0, TAU, 181), indexing='ij'); U = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1).reshape(-1, 3)
for s_ in (-1, 1):
    o = under(mesh_from(f'Eye {s_}', U * np.array([1.35, 1.05, 1.62]), grid_faces(90, 181), C['Things'], 'white', attrs={'dx': U[:, 0], 'dy': U[:, 1], 'dz': U[:, 2]}), e); o.location = (1.42 * s_, 0, 1.75)
    for f in hold(3): blink = max(math.exp(-((f - 333) / 1.7) ** 2), math.exp(-((f - 372) / 1.5) ** 2)); o.scale = (1, 1, 1 - .88 * blink); o.keyframe_insert('scale', frame=f)
AIM = {0: ((0, 0, 1.15), 8.3, 0, 21), 1: ((0, 0, .72), 8.1, 0, 27), 2: ((0, 0, 1.75), 6.9, 0, 21), 3: ((0, 0, 1.75), 7.4, 0, 4)}
def cam(f): n = min(3, f // 100); t, w, az, el = AIM[n]; return (t[0] + n * G, t[1], t[2]), w * 2.6, az, el, 2 * math.degrees(math.atan(.5 / 2.6)), w * 2.6
SC.render.resolution_x = SC.render.resolution_y = 1080; parts.bake('Camera K', SC, C['Studio'], cam, F0, F1, None, (.5, 4000)); soft_sky(SC, 'Morning', 1.0); SC.render.film_transparent = True; SC['tall'] = 1.0
parts.light('Sun', SC, 'SUN', (-40, -52, 58), (0, 0, 0), 4.2, colour='#FFF0D8', angle=3.0); parts.light('Rim light', SC, 'SUN', (40, 60, 30), (0, 0, 0), 2.0, colour='#CFF3FF', angle=3.0); key_values(range(F0, F1 + 1)); parts.finish([SC], 'toys.blend', exposure=.10)
