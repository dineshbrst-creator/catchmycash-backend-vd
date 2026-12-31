"""M, the hint of the opening (reel frames 160-252 = scene frames 0-92): under the floating plant, looking along the panel rows. Curtains of light fall through the slits between them, a shape comes out of the dark, it is a rohu; it passes the camera and is gone.
Real: the plant above (same model as in the opening), the shallow water (bed 2.5 m down), rohu as a fish of these lakes. Illustration: how clear the water is, the number of fish.
  blender -b --python build_fish.py  ->  fish.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, real, rohu
from lib import Mesh, leaf, smooth, lerp, clamp, TAU
from land import *
from real import *
from kit import pchip
F0, F1 = 0, 92; SC, C = land.scene('M Machhli', F0, F1); FR = range(F0, F1 + 1); setup(); rohu.materials(); q = random.Random(6); r = np.random.default_rng(6)
# the camera floats 1.25 m under the surface below the plant and looks west along the rows. P(right, forward, up) = metres from the camera; right = north
modules, rows = plant(C['Things']); BED = -2.5; ROW = 5; SLIT = rows[ROW][0] - 1.13 * math.cos(math.radians(9)) + .32 + 3.08; U0, V0 = 14.0, SLIT + .98         # SLIT: the middle of the open strip between two rows, in the plant's own axes
P = lambda a, b, z: Vector((*ROT((U0 - b, V0 + a)), z)); O_, R_, F_ = P(0, 0, 0), P(1, 0, 0) - P(0, 0, 0), P(0, 1, 0) - P(0, 0, 0)
# old floats are green under water
m = M['float']; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; b = g.N['Principled BSDF']; old = b.inputs['Base Color'].links[0].from_socket; z_ = g.sep(pos(g))[2]; g.L.new(mix(g, g.m('MULTIPLY', g.step(z_, .03, -.03), g.m('ADD', .55, g.m('MULTIPLY', noise(g, pos(g), 3.0, 5.0), .45))), old, S('#57663A')), b.inputs['Base Color'])
# the black floats under the panels: a film of algae, the joints between the floats, ribs
m = M['black']; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; b = g.N['Principled BSDF']; Q = pos(g); X_, Y_ = g.sep(Q)[0], g.sep(Q)[1]; ca, sa = math.cos(A_), math.sin(A_)
ux, uy = g.m('ADD', g.m('MULTIPLY', X_, ca), g.m('MULTIPLY', Y_, sa)), g.m('SUBTRACT', g.m('MULTIPLY', Y_, ca), g.m('MULTIPLY', X_, sa)); line = lambda v, d, w: g.step(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('DIVIDE', v, d)), .5)), .5 - w * 1.6, .5 - w * .6)
joint = g.m('MAXIMUM', line(ux, 1.05, .013), line(uy, .98, .013)); rib = g.m('POWER', g.m('ABSOLUTE', g.m('SINE', g.m('MULTIPLY', ux, 15.0))), 2.0); film = g.m('MULTIPLY', noise(g, Q, 1.7, 6.0, .62), g.m('ADD', .55, g.m('MULTIPLY', noise(g, Q, 9.0, 4.0), .8)))
g.L.new(mix(g, joint, mix(g, g.step(film, .18, .62), S('#1D2320'), S('#5B6450')), S('#0C100D')), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; bump(g, b, g.m('SUBTRACT', g.m('ADD', g.m('MULTIPLY', rib, .5), g.m('MULTIPLY', film, .8)), g.m('MULTIPLY', joint, 1.4)), .9, .05)
# ------------------------------------------------------------------ the surface seen from below: a bright window straight above, a dark mirror further away; for the sun it is a lens that makes dancing nets of light
m = bpy.data.materials.new('Surface from below'); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); Q = pos(g); t = value(g, 'Time', lambda f: f / 30.0); geo = g.n('ShaderNodeNewGeometry')
def net(scale, speed, k):
    n = g.n('ShaderNodeTexNoise', {'Vector': g.v('ADD', Q, g.v('SCALE', g.n('ShaderNodeTexNoise', {'Vector': Q, 'W': g.m('MULTIPLY', t, speed), 'Scale': scale * .7, 'Detail': 2.0}, noise_dimensions='4D').outputs[1], .22)), 'W': g.m('MULTIPLY', t, speed), 'Scale': scale, 'Detail': 1.0}, noise_dimensions='4D').outputs[0]; return g.m('POWER', g.m('SUBTRACT', 1.0, g.m('ABSOLUTE', g.m('MULTIPLY', g.m('SUBTRACT', n, .5), 4.2)), ), k)
nets = g.m('ADD', g.m('MULTIPLY', g.m('MAXIMUM', net(1.5, .55, 3.0), 0.0), .8), g.m('MULTIPLY', g.m('MAXIMUM', net(3.1, .8, 4.0), 0.0), .6)); shade = g.n('ShaderNodeBsdfTransparent', {'Color': g.v('SCALE', (.92, 1.0, .94), g.m('MINIMUM', g.m('ADD', .16, nets), 1.0))})
up = g.m('MULTIPLY', g.sep(geo.outputs['Incoming'])[2], -1.0); wob = g.n('ShaderNodeTexNoise', {'Vector': g.v('MULTIPLY', Q, (1.0, .55, 1.0)), 'W': g.m('MULTIPLY', t, 1.1), 'Scale': 5.5, 'Detail': 5.0, 'Roughness': .62}, noise_dimensions='4D').outputs[0]; w = g.step(g.m('ADD', up, g.m('MULTIPLY', g.m('SUBTRACT', wob, .5), .85)), .16, .52)
sky = g.v('SCALE', (.60, .95, .84), g.m('ADD', .55, g.m('MULTIPLY', nets, 2.6))); under = g.v('SCALE', (.050, .125, .085), g.m('ADD', .5, g.m('MULTIPLY', wob, 1.0))); e = g.n('ShaderNodeEmission', {'Color': mix(g, w, under, sky), 'Strength': 1.0}); k = g.n('ShaderNodeMixShader', {'Fac': g.n('ShaderNodeLightPath').outputs['Is Camera Ray']}); g.L.new(shade.outputs[0], k.inputs[1]); g.L.new(e.outputs[0], k.inputs[2]); g.L.new(k.outputs[0], g.N['Material Output'].inputs['Surface']); m.cycles.emission_sampling = 'NONE'; M['under'] = m
mesh_from('Surface', [P(-22, -6, -.03), P(24, -6, -.03), P(24, 60, -.03), P(-22, 60, -.03)], [(0, 1, 2, 3)], C['Water'], 'under', shade=False)
# ------------------------------------------------------------------ the water itself: green, clear for a few metres
m = bpy.data.materials.new('Lake inside'); m.use_nodes = True; N, L_ = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); s_ = N.new('ShaderNodeVolumeScatter'); s_.inputs['Color'].default_value = (.55, .95, .76, 1); s_.inputs['Density'].default_value = .100; s_.inputs['Anisotropy'].default_value = .70; a_ = N.new('ShaderNodeVolumeAbsorption'); a_.inputs['Color'].default_value = (.08, .80, .56, 1); a_.inputs['Density'].default_value = .125; ad = N.new('ShaderNodeAddShader'); L_.new(s_.outputs[0], ad.inputs[0]); L_.new(a_.outputs[0], ad.inputs[1]); L_.new(ad.outputs[0], N['Material Output'].inputs['Volume']); M['inside'] = m
k = Mesh(); k.box((O_.x - 46, O_.y - 17, -3.2), (O_.x + 3.0, O_.y + 19, -.035), 'inside'); k.build('Lake', C['Water'])
# ------------------------------------------------------------------ the bed: mud, stones, ribbon weed on the open side
x, y = np.linspace(O_.x - 47, O_.x + 4, 380), np.linspace(O_.y - 18, O_.y + 20, 300); X, Y = np.meshgrid(x, y); n = fbm(X * .5, Y * .5, 3, 6); Z = BED + .42 * (n - .5) + .10 * (fbm(X * 3, Y * 3, 9, 4) - .5); m, g, b, o = node_mat('Mud'); no = noise(g, pos(g), 2.2, 9.0, .68); g.L.new(g.v('SCALE', sattr(g, 'Col')[0], g.m('ADD', .5, no)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; bump(g, b, no, .9, .06); M['mud'] = m; height_mesh('Bed', C['Land'], x, y, Z, 'mud', kit.mixc(S('#4A4A34'), S('#77704C'), n))
M['weed'] = mat('Weed', (1, 1, 1), .5, attr=True, translucent=.5); lib.SHAPE.setdefault('ribbon', [(0, .006), (.3, .014), (.8, .011), (1, .0)]); W0 = bpy.data.collections.new('Weed types'); land.PROTO.children.link(W0)
for i in range(4):
    k = Mesh()
    for _ in range(34): h = q.uniform(.35, 1.15); leaf(k, Vector((q.gauss(0, .13), q.gauss(0, .13), -.03)), Vector((q.gauss(.10, .16), q.gauss(0, .16), 1)), Vector((q.gauss(0, 1), q.gauss(0, 1), .1)), h, 'ribbon', S('#2F5A2C'), S('#8FB04E'), q.uniform(.10, .38), .15, 'weed')
    k.build(f'Weed {i}', W0)
L = np.array([P(a, b_, 0)[:2] for a, b_ in [(q.uniform(-4.5, 5), q.uniform(1.9, 13)) for _ in range(300)] if fbm(np.array([a * .5]), np.array([b_ * .5]), 21)[0] > .55]); zz = [float(Z[np.abs(y - p[1]).argmin(), np.abs(x - p[0]).argmin()]) for p in L]; stand('Weed', C['Plants'], W0, np.c_[L, zz], r.uniform(0, TAU, len(L)), r.uniform(.6, 1.25, len(L)), r.integers(0, 4, len(L)), .10)
# ------------------------------------------------------------------ the fish: one comes close, the others stay shapes in the light
KEY = [(-14, 2.25, 3.85, -1.48), (0, 1.72, 3.25, -1.43), (16, 1.18, 2.55, -1.35), (30, .68, 1.95, -1.26), (44, .24, 1.48, -1.16), (58, -.03, 1.22, -1.11), (72, -.38, 1.07, -1.11), (82, -.95, 1.01, -1.15), (98, -2.6, 1.06, -1.28)]; T_K = [k_[0] for k_ in KEY]; way = [pchip(T_K, [k_[i] for k_ in KEY]) for i in (1, 2, 3)]
hero = rohu.rohu('Rohu', C['Things'], .70, 1.0, freq=2.5, phase=.4, bend=lambda f: -.10 * math.exp(-((f - 54) / 15.0) ** 2) + .15 * math.exp(-((f - 79) / 6.0) ** 2), amp=1.0); rohu.swim(hero, FR, lambda f: tuple(P(way[0](f), way[1](f), way[2](f))), roll=lambda f: 8 * math.exp(-((f - 56) / 16.0) ** 2))
for i in range(13):
    a, b_, z0 = q.uniform(-2.6, 2.8), 3.6 + 7.0 * (i / 12) ** .9, q.uniform(-2.0, -.60); a += .9 * (-.5 < a < 1.0) * (b_ < 6); v = q.uniform(.28, .55); hd = q.uniform(-.35, .5) + (0 if i % 4 else 1.5); s0 = q.uniform(.34, .58); wb = q.uniform(0, 6)
    e = rohu.rohu(f'Rohu {i}', C['Things'], s0, .34, freq=q.uniform(1.5, 2.1), phase=q.uniform(0, 6), amp=.85); rohu.swim(e, FR, lambda f, a=a, b_=b_, z0=z0, v=v, hd=hd, wb=wb: tuple(P(a + math.sin(hd) * v * f / 30 * 1.0, b_ - math.cos(hd) * v * f / 30, z0 + .05 * math.sin(f * .05 + wb))))
# ------------------------------------------------------------------ specks in the water, a few bubbles
def dust(name, n, box, r0, r1, mt, vz):
    c = np.array([P(q.uniform(*box[0]), q.uniform(*box[1]) , q.uniform(*box[2])) for _ in range(n)]); s = r.uniform(r0, r1, n) ; U = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); T_ = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); o = mesh_from(name, (c[:, None] + U[None] * s[:, None, None]).reshape(-1, 3), (T_[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3), C['Things'], mt)
    for f in FR: o.location = (.0011 * f, .0006 * f, vz * f); o.keyframe_insert('location', frame=f)
M['speck'] = mat('Specks', S('#CFD8B8'), .8); dust('Specks near', 420, ((-.9, .9), (.35, 1.7), (-2.0, -.4)), .0007, .0019, 'speck', -.0003); dust('Specks', 2600, ((-4.5, 5), (1.2, 8), (-2.4, -.1)), .0012, .0036, 'speck', -.0004)
# ------------------------------------------------------------------ sun, sky, camera
D_ = (R_ * -.50 + F_ * .20 + Vector((0, 0, .90))).normalized(); l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 32.0; l.color = lib.srgb('#FFF1CF'); l.angle = math.radians(.8); o = bpy.data.objects.new('Sun', l); SC.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (-D_).to_track_quat('-Z', 'Y')
w = bpy.data.worlds.new('Sky over the lake'); w.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = w.node_tree, w.node_tree.nodes, w.node_tree.links; z_ = g.sep(g.n('ShaderNodeTexCoord').outputs['Generated'])[2]; g.L.new(mix(g, g.step(z_, .0, .5), (.012, .034, .022), (.62, .90, .82)), g.N['Background'].inputs[0]); g.N['Background'].inputs[1].default_value = 1.35; SC.world = w
f_ = parts.light('Fill', SC, 'AREA', P(-.7, -.5, -.70), P(-.1, 1.4, -1.2), 22.0, .9, '#CFF2E2', glossy=False); f_.visible_volume_scatter = False; f_.visible_camera = False
# light that the pale bed throws back up, on the floats and the fish only: without it the floats overhead were a black hole (30 % of the picture darker than 16 of 255)
CX = bpy.data.collections.new('Not in the bounce light'); [CX.objects.link(x_) for x_ in [bpy.data.objects['Weed'], bpy.data.objects['Bed'], *W0.objects]]
for x_ in CX.collection_objects: x_.light_linking.link_state = 'EXCLUDE'
for n_, (x0, y0), e_ in [('Bounce near', (.45, 1.3), 17.0), ('Bounce middle', (.55, 3.3), 26.0), ('Bounce far', (.6, 6.0), 40.0)]:
    u_ = parts.light(n_, SC, 'AREA', P(x0, y0, -2.2), P(x0 + .1, y0 + .4, 0), e_, 2.6, '#BFE6D6', glossy=False); u_.visible_volume_scatter = False; u_.visible_camera = False; u_.light_linking.receiver_collection = CX
# the fish's own light: the same nets of light, from the camera's side, on from the moment it swims into the beam. It touches only this fish
k_ = (R_ * -.62 + F_ * -.52 + Vector((0, 0, .72))).normalized(); l2 = bpy.data.lights.new('Beam on the fish', 'SUN'); l2.color = lib.srgb('#FFF3D2'); l2.angle = math.radians(1.0); o2 = bpy.data.objects.new('Beam on the fish', l2); SC.collection.objects.link(o2); o2.rotation_mode = 'QUATERNION'; o2.rotation_quaternion = (-k_).to_track_quat('-Z', 'Y')
CR, CB = bpy.data.collections.new('Lit by the beam'), bpy.data.collections.new('Shades the beam'); [CR.objects.link(x_) for x_ in hero.children]; [CB.objects.link(x_) for x_ in list(hero.children) + [bpy.data.objects['Surface']]]; o2.light_linking.receiver_collection, o2.light_linking.blocker_collection = CR, CB
for f in FR: l2.energy = 2.0 + 72.0 * smooth((f - 24) / 20); l2.keyframe_insert('energy', frame=f)
# a little light from the camera's side, so that the fish is not only an outline
pan = pchip([0, 30, 50, 68, 92], [5.0, 4.5, 2.5, -1.5, -9.0]); push = pchip([0, 60, 92], [0.0, .30, .34]); fol = pchip([0, 30, 46, 62, 92], [3.4, 1.80, 1.18, .92, 1.1])
parts.bake('Camera M', SC, C['Studio'], lambda f: (P(.0, push(f), -1.25 + .016 * math.sin(f * .06)), .0001, 90 + math.degrees(A_) - pan(f), -6.5 + .8 * math.sin(f * .045), 60.0, fol(f)), F0, F1, 3.2, (.03, 200))
key_values(FR); wet.bloom(SC, 1.2, .30, .6); SC['blur'] = f'{F0}-{F1}'; SC.cycles.volume_bounces = 1; SC.cycles.film_exposure = 1.35; parts.finish([SC], 'fish.blend', view='AgX', look='AgX - Medium High Contrast', clear=24)
