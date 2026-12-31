"""K, this reel's 3D icons for the maps and the row at the top: every thing stands on its own small round float, like the plant on the lake. Square pictures with a clear background, one frame each:
1 the floating plant, 2 the rohu, 3 a bill with a question mark, 4 the same bill with the credit, 5 a bolt, 6 an office building, 7 the fountain, 8 a satellite (no float), 9 an empty float, 10 the padlock of the second secret, 11 the same lock open.
blender -b --python build_icons.py  ->  icons.blend        Original models. The bill has no numbers on purpose (none are known)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, rohu, props
from lib import Mesh, M, TAU, lerp, srgb as S, mat
from land import scene, key_values, noise, obj, ramp_of
from parts import node_mat, mix
N = 11; SC, C = scene('K Icons', 1, N); SC['tall'] = 1.0; T, ST = C['Things'], C['Studio']; HERE = os.path.dirname(os.path.abspath(__file__)); wet.water_mat(); land.foam_mat(); font = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-Bold.ttf'), check_existing=True)
def show(o, *fr):
    for f in range(1, N + 1): o.hide_render = f not in fr; o.keyframe_insert('hide_render', frame=f)
for n, c, r, kw in (('float', '#F7F3E6', .34, dict(coat=.5)), ('floatd', '#C9C2AE', .5, {}), ('pv2', '#0C2F63', .12, dict(metal=.25, coat=1.0)), ('grid', '#DCE8F2', .35, dict(metal=.4)), ('paper', '#FFFDF4', .6, dict(emit=.10)), ('head', '#0E5A48', .45, dict(emit=.08)), ('ink', '#A9B3AC', .6, {}), ('gold', '#FFBE1E', .20, dict(metal=.60, coat=.8, emit=.42)), ('goldd', '#D98A06', .30, dict(metal=.6, emit=.20)),
                    ('green', '#17A35B', .35, dict(coat=.5, emit=.18)), ('wall', '#F1E4C8', .7, dict(emit=.05)), ('wall2', '#D9C49C', .75, {}), ('glass', '#10506A', .10, dict(metal=.35, coat=1.0)), ('door', '#7A3E1D', .5, {}), ('leafy', '#3F8F3A', .7, dict(noise=.35, nscale=9.0, emit=.06)), ('white', '#FFFFFF', .35, dict(emit=.10)), ('silver', '#D7DEE6', .22, dict(metal=.8)), ('foil', '#E9A93A', .28, dict(metal=.85, emit=.08)), ('red', '#E4472F', .4, dict(emit=.1))):
    M[n] = mat(n, S(c), r, **kw)
m, g, b, o_ = node_mat('Lake'); h = noise(g, g.v('MULTIPLY', obj(g), (1, 1, 1)), 7.0, 3.0); c = mix(g, h, S('#0A4A4C'), S('#1FA08F')); g.L.new(c, b.inputs['Base Color']); g.L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16; b.inputs['Roughness'].default_value = .05; b.inputs['Coat Weight'].default_value = 1.0; land.bump(g, b, h, .35, .05); M['lake'] = m
# the float: a thick white ring with the lake inside
k = Mesh(); k.lathe([(1.0 + .115 * math.cos(a), .115 * math.sin(a)) for a in np.linspace(-math.pi, math.pi, 25)], 96, 'float'); o = k.build('Float ring', T, shade=True); show(o, *[f for f in range(1, N + 1) if f != 8])
k = Mesh(); k.lathe([(.95, -.16), (.95, .045), (.01, .045)], 96, 'lake'); o = k.build('Lake disc', T); show(o, *[f for f in range(1, N + 1) if f != 8])
k = Mesh()
for i in range(8): a = TAU * (i + .5) / 8; P = [Vector((math.cos(a + d) * (1.0 + .122 * math.cos(q)), math.sin(a + d) * (1.0 + .122 * math.cos(q)), .122 * math.sin(q))) for d in (0,) for q in np.linspace(-.6, 2.6, 9)]; k.tube(P, [.020] * 9, 8, 'head')
o = k.build('Float straps', T, shade=True); show(o, *[f for f in range(1, N + 1) if f != 8])
def text(s, size, m, at, fr, depth=.012, bev=.0, rot=(math.pi / 2, 0, 0), par=None):
    cu = bpy.data.curves.new(s, 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.align_x = cu.align_y = 'CENTER'; cu.font = font; cu.materials.append(M[m]); o = bpy.data.objects.new(s, cu); T.objects.link(o); o.rotation_euler = rot; o.location = at; o.parent = par; show(o, *fr); return o
# 1 the plant: an eight-sided white deck, six rows of panels, a walkway across
R_ = .80; octa = [(R_ * math.cos(TAU * (i + .5) / 8), R_ * math.sin(TAU * (i + .5) / 8)) for i in range(8)]; k = Mesh(); i0 = len(k.v); k.v += [(x, y, .05) for x, y in octa] + [(x, y, .15) for x, y in octa]; k.f += [tuple(range(8, 16))] + [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)]; k.m += ['float'] * 9; hold1 = lib.empty('Plant', T, (0, 0, .02)); o = k.build('Deck', T, bevel=.03); o.parent = hold1; show(o, 1)
k = Mesh(); half = lambda y: min(R_ * math.cos(math.pi / 8), R_ * math.cos(math.pi / 8) * math.sqrt(2) - abs(y)); tl = math.radians(14); hy = .185
for i, y in enumerate((-.60, -.375, -.15, .14, .365, .59)):
    w = min(half(y - hy / 2), half(y + hy / 2)) - .055; n = int(2 * w // .19); W = 2 * w / n
    for j in range(n):
        x0, x1 = -w + j * W + .008, -w + (j + 1) * W - .008; P = lambda u, v, h=0: (x0 + (x1 - x0) * u, y - hy / 2 * math.cos(tl) + hy * v * math.cos(tl) - h * math.sin(tl), .185 + hy * v * math.sin(tl) + h * math.cos(tl)); a = len(k.v); k.v += [P(0, 0), P(1, 0), P(1, 1), P(0, 1), P(0, 0, -.03), P(1, 0, -.03), P(1, 1, -.03), P(0, 1, -.03)]; k.f += [(a, a + 1, a + 2, a + 3), (a, a + 4, a + 5, a + 1), (a + 1, a + 5, a + 6, a + 2), (a + 2, a + 6, a + 7, a + 3), (a + 3, a + 7, a + 4, a)]; k.m += ['pv2'] * 5
        for u in (1 / 3, 2 / 3): q = len(k.v); k.v += [P(u - .022, 0, .003), P(u + .022, 0, .003), P(u + .022, 1, .003), P(u - .022, 1, .003)]; k.f.append((q, q + 1, q + 2, q + 3)); k.m.append('grid')
        q = len(k.v); k.v += [P(0, .47, .003), P(1, .47, .003), P(1, .53, .003), P(0, .53, .003)]; k.f.append((q, q + 1, q + 2, q + 3)); k.m.append('grid')
o = k.build('Panels', T); o.parent = hold1; show(o, 1); hold1.rotation_euler = (math.radians(13), 0, math.radians(18)); hold1.location = (0, .02, .10)
# 2 the rohu leaps out of its float
rohu.materials(); e = rohu.rohu('Icon rohu', T, 1.42, bend=lambda f: .62, phase=.6, amp=.8); d = Vector((-.62, -.20, .76)).normalized(); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = d.to_track_quat('X', 'Z'); e.location = Vector((.32, .08, .09)) + d * (1.17 - rohu.PIV) * 1.42
for o in e.children: show(o, 2)
q = random.Random(5); k = Mesh(); f0 = Vector((.33, .06, .06))
for i in range(46): a = q.uniform(0, TAU); r = q.uniform(.10, .34); h = q.uniform(0, .52) * (1.1 - r * 1.6); k.ball((f0.x + r * math.cos(a), f0.y + r * math.sin(a), .07 + max(0, h)), q.uniform(.012, .034), 'white', 12, 8)
for j, r in enumerate((.16, .30, .46)): k.lathe([(r + .018 * math.cos(a), .055 + .016 * math.sin(a)) for a in np.linspace(-math.pi, math.pi, 9)], 60, 'white', at=(f0.x, f0.y, 0))
o = k.build('Splash', T, shade=True); show(o, 2)
# 3, 4 the bill: a curled sheet, no numbers
bill = lib.empty('Bill', T, (0, 0, .92)); bill.rotation_euler = (math.radians(-7), math.radians(4), math.radians(-13)); w, h = .60, .82; bow = lambda x, z: -.10 * (1 - (x / w) ** 2) + .05 * max(0, z / h) ** 2; nx, nz = 24, 30
def sheet(x0, x1, z0, z1, m, off=0.0): k = Mesh(); X, Z = np.linspace(x0, x1, nx), np.linspace(z0, z1, nz); k.grid([[Vector((x, bow(x, z) - off, z)) for x in X] for z in Z], m); return k
k = sheet(-w, w, -h, h, 'paper'); b2 = sheet(-w, w, -h, h, 'paper', -.018); i = len(k.v); k.v += b2.v; k.f += [tuple(i + a for a in reversed(f)) for f in b2.f]; k.m += b2.m; o = k.build('Paper', T, shade=True); o.parent = bill; show(o, 3, 4)
k = sheet(-w, w, h - .34, h, 'head', .004); o = k.build('Bill head', T, shade=True); o.parent = bill; show(o, 3, 4); k = Mesh()
for z, a, b_ in ((.33, -.48, .10), (.20, -.48, .34), (.07, -.48, -.05), (-.50, -.48, .20), (-.63, -.48, -.10)):
    X = np.linspace(a, b_, 10); k.grid([[Vector((x, bow(x, z) - .004, z + d)) for x in X] for d in (-.026, .026)], 'ink')
o = k.build('Lines', T); o.parent = bill; show(o, 3, 4); text('BIJLI BILL', .205, 'white', (0, -.086, h - .175), (3, 4), .008, par=bill)
qm = wet.question('Question', T, .98, colour='#FFB31A', emit=.40); qm.location = (.20, -.30, -.18); qm.rotation_euler = (0, 0, math.radians(8)); qm.parent = bill; show(qm, 3)
k = Mesh(); k.lathe([(.01, -.045), (.40, -.045), (.43, -.02), (.43, .02), (.40, .045), (.01, .045)], 72, 'green'); o = k.build('Credit seal', T, shade=False, bevel=.0); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (.24, -.26, -.24); o.parent = bill; show(o, 4)
k = Mesh(); k.tube([Vector((-.19, 0, -.01)), Vector((-.06, 0, -.15)), Vector((.21, 0, .16))], [.052] * 3, 16, 'white'); [k.ball(p, .052, 'white', 16, 10) for p in ((-.19, 0, -.01), (-.06, 0, -.15), (.21, 0, .16))]; o = k.build('Tick', T, shade=True); o.location = (.24, -.33, -.24); o.parent = bill; show(o, 4)
def coin(at, r, fr, tilt): e = lib.empty('Coin', T, at); e.rotation_euler = tilt; k = Mesh(); k.lathe([(.01, -.05), (r * .93, -.05), (r, -.03), (r, .03), (r * .93, .05), (r * .84, .05), (r * .82, .035), (.01, .035)], 72, 'gold'); o = k.build('Coin body', T); o.rotation_euler = (math.pi / 2, 0, 0); o.parent = e; show(o, *fr); k = Mesh(); q = r * .060; V_ = lambda x, z: Vector((x * r, -.046, z * r)); k.tube([V_(-.36, .50), V_(.40, .50)], [q] * 2, 12, 'goldd'); k.tube([V_(-.36, .24), V_(.40, .24)], [q] * 2, 12, 'goldd'); k.tube([V_(-.30, .50)] + [V_(-.06 + .27 * math.cos(a), .235 + .265 * math.sin(a)) for a in np.linspace(math.pi / 2, -math.pi / 2, 14)] + [V_(-.30, -.03)], [q] * 16, 12, 'goldd'); k.tube([V_(-.20, -.03), V_(.26, -.56)], [q] * 2, 12, 'goldd'); o = k.build('Rupee sign', T, shade=True); o.parent = e; show(o, *fr)
coin((-.60, -.52, .34), .29, (3, 4), (math.radians(-8), 0, math.radians(-16)))
# 5 the bolt
B = [(.16, 1.02), (-.42, .02), (-.06, .02), (-.24, -.82), (.44, .28), (.08, .28), (.36, 1.02)]; me = bpy.data.curves.new('Bolt', 'CURVE'); me.dimensions = '2D'; me.fill_mode = 'BOTH'; me.extrude = .10; me.bevel_depth = .045; me.bevel_resolution = 4; sp = me.splines.new('POLY'); sp.points.add(len(B) - 1); sp.use_cyclic_u = True
for p, (x, y) in zip(sp.points, B): p.co = (x, y, 0, 1)
me.materials.append(M['gold']); o = bpy.data.objects.new('Bolt', me); T.objects.link(o); o.rotation_euler = (math.radians(84), 0, math.radians(-14)); o.location = (0, 0, 1.02); show(o, 5)
# 6 the office: Chandigarh's plain concrete with sun breakers
k = Mesh(); X, Y, Z = .62, .40, 1.34; k.box((-X, -Y, .04), (X, Y, Z), 'glass'); k.box((-X - .05, -Y - .06, Z), (X + .05, Y + .05, Z + .09), 'wall'); k.box((-X - .05, -Y - .06, .04), (X + .05, Y + .05, .12), 'wall2')
for i in range(1, 4): z = .12 + (Z - .12) * i / 4; k.box((-X - .05, -Y - .09, z - .035), (X + .05, Y + .05, z + .035), 'wall')
for i in range(6): x = lerp(-X, X, i / 5); k.box((x - .032, -Y - .09, .04), (x + .032, -Y + .02, Z), 'wall')
for i in range(4): y = lerp(-Y, Y, i / 3); k.box((X - .02, y - .03, .04), (X + .05, y + .03, Z), 'wall'); k.box((-X - .05, y - .03, .04), (-X + .02, y + .03, Z), 'wall')
k.box((-.13, -Y - .11, .05), (.13, -Y - .02, .36), 'door'); k.box((-.24, -Y - .22, .36), (.24, -Y, .41), 'wall'); hold = lib.empty('Office', T, (.02, .06, 0)); hold.rotation_euler = (0, 0, math.radians(-24)); o = k.build('Building', T, bevel=.012); o.parent = hold; show(o, 6)
k = Mesh(); [k.ball((x, y, .05 + r), r, 'leafy', 20, 14, sq=(1, 1, .92)) for x, y, r in ((-.72, -.42, .17), (-.50, -.60, .12), (.62, -.58, .15))]; o = k.build('Bushes', T, shade=True); show(o, 6)
# 7 the fountain: one tall jet, a ring of low ones
k = Mesh(); q = random.Random(11)
def jet(x, y, vx, vy, vz, r, n=26):
    t1 = 2 * vz / 9.8; P = [Vector((x + vx * t, y + vy * t, .06 + vz * t - 4.9 * t * t)) for t in np.linspace(0, t1, n)]; k.tube(P, [r * (.55 + .8 * i / n) for i in range(n)], 8, 'white')
for i in range(40): a = q.uniform(0, TAU); s = q.uniform(.02, .34); jet(0, 0, s * math.cos(a), s * math.sin(a), q.uniform(4.6, 5.7), .012)
for i in range(20): a = TAU * i / 20; jet(.62 * math.cos(a), .62 * math.sin(a), -.42 * math.cos(a), -.42 * math.sin(a), 3.0, .013)
for i in range(150): a = q.uniform(0, TAU); r = .30 * math.sqrt(q.random()); z = q.uniform(.2, 1.72); k.ball((r * math.cos(a) * (.3 + z * .5), r * math.sin(a) * (.3 + z * .5), z), q.uniform(.008, .022), 'white', 8, 6)
o = k.build('Fountain', T, shade=True); show(o, 7)
# 8 a satellite, seen a little from below: body in gold foil, two solar wings, a dish
sat = lib.empty('Satellite', T, (0, 0, .82)); sat.rotation_euler = (math.radians(16), math.radians(-22), math.radians(-28)); k = Mesh(); k.box((-.24, -.26, -.30), (.24, .26, .30), 'foil'); k.box((-.26, -.10, -.32), (.26, .10, .32), 'silver')
for s in (-1, 1):
    k.tube([Vector((s * .24, 0, 0)), Vector((s * .42, 0, 0))], [.03, .03], 12, 'silver')
    for j in range(2):
        for i in range(3): x0 = s * (.42 + i * .27); x1 = x0 + s * .255; z0 = -.28 + j * .285; k.box((min(x0, x1), -.014, z0), (max(x0, x1), .014, z0 + .27), 'pv2'); k.box((min(x0, x1), -.019, z0 + .128), (max(x0, x1), -.015, z0 + .142), 'grid'); k.box(((x0 + x1) / 2 - .007, -.019, z0), ((x0 + x1) / 2 + .007, -.015, z0 + .27), 'grid')
o = k.build('Satellite body', T, bevel=.010); o.parent = sat; show(o, 8); k = Mesh(); k.lathe([(.02, 0), (.12, .018), (.22, .07), (.29, .15), (.275, .155), (.20, .085), (.10, .035), (.01, .02)], 48, 'white'); k.tube([Vector((0, 0, .02)), Vector((0, 0, .24))], [.012, .012], 8, 'silver'); k.ball((0, 0, .25), .032, 'red', 14, 10); o = k.build('Dish', T, shade=True); o.parent = sat; o.location = (0, -.40, -.05); o.rotation_euler = (math.radians(112), 0, math.radians(18)); show(o, 8)
# 10, 11 the padlock, shut and open
props.materials()
for f_, open_ in ((10, 0.0), (11, 1.0)):
    lock, bow, key = props.padlock(T, f'Lock {f_}'); lock.scale = (3.5,) * 3; lock.location = (0, .02, 1.55 if f_ == 10 else 1.50); lock.rotation_euler = (0, math.radians(-4), math.radians(-90 - 16)); props.bow_pose(bow, open_); key.color = (.9 if f_ == 11 else .35, 0, 0, 1); [show(q_, f_) for q_ in lock.children_recursive if q_.type != 'EMPTY']
parts.light('Sun', SC, 'SUN', (-9, -12, 15), (0, 0, 0), 3.4, colour='#FFF0D2', angle=4.0); parts.light('Edge light', SC, 'AREA', (7, 7, 5), (0, 0, .6), 700, (4, 8), '#BFEFFF'); parts.light('Window', SC, 'AREA', (6, -8, 7), (0, 0, .6), 420, (6, 6), '#FFFFFF')
SC.world = kit.sky('Studio air', '#CFE4C8', '#EAF4E6', '#9CCBDA', '#FFE2A8', (-14, -20, 22), 9.0, .5, .1, .85, below='#6E8C7C')
cam = lambda f: ((0, 0, .30 if f in (1, 9) else .82 if f == 8 else .72), (2.55 if f in (1, 9) else 2.62 if f == 8 else 3.05) / (2 * math.tan(math.radians(13))), 0, {1: 38, 9: 38, 8: 6}.get(f, 17), 26, None); co = parts.bake('Camera K', SC, ST, cam, 1, N, None, (.05, 100)); co.data.sensor_fit = 'HORIZONTAL'
SC.render.film_transparent = True; key_values(range(1, N + 1)); parts.finish([SC], 'icons.blend', samples=128, exposure=.05, clear=24); SC.render.film_transparent = True; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('icons.blend'), compress=True); print('DONE icons')
