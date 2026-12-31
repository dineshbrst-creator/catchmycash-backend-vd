"""M, the two hints of the opening (reel frames 160-384 = scene frames 0-224): under the floating plant, looking along the panel rows. Curtains of light fall through the slits between them, a shape comes out of the dark, it is a rohu; it passes the camera (scene frames 0-84: the first hint, unchanged since draft v1).
84-224, the second secret (the owner, 2026-12-31): the camera turns after the fish, which swims over a dark little town on the bed of the lake: fourteen houses and a golden one, the same models that come up out of the water in the bill scene. Their windows light up, two chains shoot across, a padlock with "15" snaps shut and every light goes out. Only the keyhole glows; a young rohu looks in.
Real: the plant above (same model as in the opening), the shallow water (bed 2.5 m down), rohu as a fish of these lakes, the number 14 + 1. Illustration: how clear the water is, the number of fish. The town and the lock are symbols: no building stands in the lake.
  blender -b --python build_fish.py  ->  fish.blend, secret_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector, Quaternion, Matrix
import lib, kit, parts, land, wet, real, rohu, spray, town, props
import under as below
from lib import Mesh, leaf, smooth, lerp, clamp, TAU
from land import *
from real import *
from kit import pchip
F0, F1 = 0, 228; SC, C = land.scene('M Machhli', F0, F1); FR = range(F0, F1 + 1); setup(); rohu.materials(); q = random.Random(6); r = np.random.default_rng(6)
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
x, y = np.linspace(O_.x - 47, O_.x + 4, 380), np.linspace(O_.y - 18, O_.y + 20, 300); X, Y = np.meshgrid(x, y); n = fbm(X * .5, Y * .5, 3, 6); Z = BED + .42 * (n - .5) + .10 * (fbm(X * 3, Y * 3, 9, 4) - .5); EYE, TURN = (-1.80, 2.08), math.radians(55.0); FW, RT = (-math.sin(TURN), math.cos(TURN)), (math.cos(TURN), math.sin(TURN))      # the place from which the camera sees the town (right, forward), and the way it looks there: 55 degrees to the left
T_ = lambda along, side, z: P(EYE[0] + FW[0] * along + RT[0] * side, EYE[1] + FW[1] * along + RT[1] * side, z)
ax_, ay_ = X * math.cos(A_) + Y * math.sin(A_), -X * math.sin(A_) + Y * math.cos(A_); a_, b__ = ay_ - V0 - EYE[0], U0 - ax_ - EYE[1]; AL, SI = a_ * FW[0] + b__ * FW[1], a_ * RT[0] + b__ * RT[1]
hill = lambda al, si: -2.47 + 1.05 * kit.sm((al - 1.75) / 2.7) * (1 - kit.sm((al - 5.1) / 1.6)) * (1 - kit.sm((np.abs(si) - 1.35) / 1.2)); own = kit.sm((AL - .9) / .8) * (1 - kit.sm((AL - 5.6) / 1.2)) * (1 - kit.sm((np.abs(SI) - 1.7) / .9)); Z = Z * (1 - own) + (hill(AL, SI) + .10 * (fbm(X * 2.2, Y * 2.2, 14, 4) - .5)) * own
m, g, b, o = node_mat('Mud'); no = noise(g, pos(g), 2.2, 9.0, .68); g.L.new(g.v('SCALE', sattr(g, 'Col')[0], g.m('ADD', .5, no)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; bump(g, b, no, .9, .06); M['mud'] = m; height_mesh('Bed', C['Land'], x, y, Z, 'mud', kit.mixc(S('#4A4A34'), S('#77704C'), n))
M['weed'] = mat('Weed', (1, 1, 1), .5, attr=True, translucent=.5); lib.SHAPE.setdefault('ribbon', [(0, .006), (.3, .014), (.8, .011), (1, .0)]); W0 = bpy.data.collections.new('Weed types'); land.PROTO.children.link(W0)
for i in range(4):
    k = Mesh()
    for _ in range(34): h = q.uniform(.35, 1.15); leaf(k, Vector((q.gauss(0, .13), q.gauss(0, .13), -.03)), Vector((q.gauss(.10, .16), q.gauss(0, .16), 1)), Vector((q.gauss(0, 1), q.gauss(0, 1), .1)), h, 'ribbon', S('#2F5A2C'), S('#8FB04E'), q.uniform(.10, .38), .15, 'weed')
    k.build(f'Weed {i}', W0)
L = np.array([P(a, b_, 0)[:2] for a, b_ in [(q.uniform(-4.5, 5), q.uniform(1.9, 13)) for _ in range(300)] if fbm(np.array([a * .5]), np.array([b_ * .5]), 21)[0] > .55]); zz = [float(Z[np.abs(y - p[1]).argmin(), np.abs(x - p[0]).argmin()]) for p in L]; w3 = r.uniform(0, TAU, len(L)), r.uniform(.6, 1.25, len(L)), r.integers(0, 4, len(L))
def town_coord(p): u, v = p[0] * math.cos(A_) + p[1] * math.sin(A_), -p[0] * math.sin(A_) + p[1] * math.cos(A_); a, b = v - V0 - EYE[0], U0 - u - EYE[1]; return a * FW[0] + b * FW[1], a * RT[0] + b * RT[1]
free = np.array([not (-.9 < al < 5.6 and abs(si) < 1.75) for al, si in map(town_coord, L)]); stand('Weed', C['Plants'], W0, np.c_[L, zz][free], w3[0][free], w3[1][free], w3[2][free], .10)      # no weed where the town stands and in front of it
# ------------------------------------------------------------------ the fish: one comes close, the others stay shapes in the light
KEY = [(-14, 2.25, 3.85, -1.48), (0, 1.72, 3.25, -1.43), (16, 1.18, 2.55, -1.35), (30, .68, 1.95, -1.26), (44, .24, 1.48, -1.16), (58, -.03, 1.22, -1.11), (72, -.38, 1.07, -1.11), (82, -.95, 1.01, -1.15), (98, -2.6, 1.06, -1.28), (111, -3.45, 1.90, -1.20), (123, -3.80, 3.00, -1.08), (137, -4.30, 4.05, -1.02), (152, -5.10, 5.00, -.98), (178, -6.60, 6.40, -.95), (230, -9.6, 9.2, -.95)]; T_K = [k_[0] for k_ in KEY]; way = [pchip(T_K, [k_[i] for k_ in KEY]) for i in (1, 2, 3)]
hero = rohu.rohu('Rohu', C['Things'], .70, 1.0, freq=2.5, phase=.4, bend=lambda f: -.10 * math.exp(-((f - 54) / 15.0) ** 2) + .15 * math.exp(-((f - 79) / 6.0) ** 2), amp=1.0); rohu.swim(hero, FR, lambda f: tuple(P(way[0](f), way[1](f), way[2](f))), roll=lambda f: 8 * math.exp(-((f - 56) / 16.0) ** 2) - 22 * math.exp(-((f - 104) / 9.0) ** 2))
for i in range(13):
    a, b_, z0 = q.uniform(-2.6, 2.8), 3.6 + 7.0 * (i / 12) ** .9, q.uniform(-2.0, -.60); a += .9 * (-.5 < a < 1.0) * (b_ < 6); v = q.uniform(.28, .55); hd = q.uniform(-.35, .5) + (0 if i % 4 else 1.5); s0 = q.uniform(.34, .58); wb = q.uniform(0, 6)
    e = rohu.rohu(f'Rohu {i}', C['Things'], s0, .34, freq=q.uniform(1.5, 2.1), phase=q.uniform(0, 6), amp=.85); rohu.swim(e, FR, lambda f, a=a, b_=b_, z0=z0, v=v, hd=hd, wb=wb: tuple(P(a + math.sin(hd) * v * f / 30 * 1.0, b_ - math.cos(hd) * v * f / 30, z0 + .05 * math.sin(f * .05 + wb))))
# ------------------------------------------------------------------ specks in the water, a few bubbles
def dust(name, n, box, r0, r1, mt, vz):
    c = np.array([P(q.uniform(*box[0]), q.uniform(*box[1]) , q.uniform(*box[2])) for _ in range(n)]); s = r.uniform(r0, r1, n) ; U = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); T_ = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); o = mesh_from(name, (c[:, None] + U[None] * s[:, None, None]).reshape(-1, 3), (T_[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3), C['Things'], mt)
    for f in FR: o.location = (.0011 * f, .0006 * f, vz * f); o.keyframe_insert('location', frame=f)
M['speck'] = mat('Specks', S('#CFD8B8'), .8); dust('Specks near', 420, ((-.9, .9), (.35, 1.7), (-2.0, -.4)), .0007, .0019, 'speck', -.0003); dust('Specks', 2600, ((-4.5, 5), (1.2, 8), (-2.4, -.1)), .0012, .0036, 'speck', -.0004)
# ------------------------------------------------------------------ the second secret. Words of the voice in scene frames: "doosra raaz?" 92-114, "pandrah buildings" 129-150, "band hai" 156-168 (the lock falls while he says it and snaps shut in the breath after it, 174), "aur khulega" 180-194, "sabse aakhir mein!" 196-217
LIT, SNAP, LOOK = (126, 146), 174, 201; FALL = SNAP - 10; town.materials(); props.materials(); below.bubble_mat('Dark bubble', '#A5E6D8', .13); below.bubble_mat('Gold bubble', '#FFDFA0', .10); SCALE = .085; TW = lib.empty('Town', C['Things']); HOUSES, PTS = [], {}
ROWS = [(2.05, (-.74, .0, .74)), (2.66, (-1.06, -.36, .36, 1.06)), (3.28, (-.76, .0, .76)), (3.90, (-1.04, -.38, .38, 1.04))]; KINDS = [2, 1, 0, 3, 0, 2, 1, 0, 3, 2, 1, 0, 3, 2]; q2 = random.Random(15); TYPES = [town.office(k, 3 + k, land.PROTO) for k in range(4)]
def house(o, al, si, top, sc):
    z = float(hill(np.array(al), np.array(si))) - .034 * sc / .085; at = T_(al, si, z); o.location = at; to = P(*EYE, 0) - at; o.rotation_euler[2] = math.atan2(to.y, to.x) + q2.uniform(-.16, .16); o.scale = (sc,) * 3; HOUSES.append((o, at, to.normalized(), top * sc))
for al, side in ROWS:
    for si in side: me, (w_, d_, top) = TYPES[KINDS[len(HOUSES)]]; o = bpy.data.objects.new(f'House {len(HOUSES) + 1}', me); C['Things'].objects.link(o); house(o, al + q2.uniform(-.05, .05), si + q2.uniform(-.04, .04), top, SCALE * q2.uniform(.94, 1.06))
o, top = town.golden(C['Things']); o.name = 'Golden house'; house(o, 4.62, .0, top, SCALE * .98); assert len(HOUSES) == 15
WARM = lib.srgb('#FFB45A')
for i, (o, at, to, h) in enumerate(HOUSES):                      # the windows come on one after the other, tremble for a moment, and all go out when the lock snaps, from the front to the back
    t0 = lerp(LIT[0], LIT[1] - 3, i / 13) if i < 14 else LIT[1]; t1 = SNAP + 1 + .32 * i; l = bpy.data.lights.new(f'Window light {i + 1}', 'POINT'); l.color = WARM; l.shadow_soft_size = .05; p_ = bpy.data.objects.new(l.name, l); SC.collection.objects.link(p_); p_.location = at + Vector((to.x, to.y, 0)).normalized() * .36 + Vector((0, 0, .26 if i < 14 else .42)); p_.visible_camera = False; p_.visible_volume_scatter = i % 3 == 2
    for f in range(LIT[0] - 2, F1 + 1): on = smooth((f - t0) / 5) * (1 - smooth((f - t1) / 3)); fl = 1 if f > t0 + 7 else (.35 + .65 * ((f * 7 + i) % 5 > 1)); o.color = (1.55 * on * fl, .55 * on * fl * (i == 14), 0, 1); o.keyframe_insert('color', frame=f); l.energy = on * fl * (1.0 if i < 14 else 3.0); l.keyframe_insert('energy', frame=f)
    PTS[f'h{i + 1}'] = tuple(at + Vector((0, 0, h * .6)))
Q_ = [T_(al, si, float(hill(np.array(al), np.array(si))) - .02) for al, si in ((q2.uniform(1.5, 5.6), q2.choice((-1, 1)) * q2.uniform(1.42, 3.0)) for _ in range(150))]; w4 = np.random.default_rng(44); stand('Weed round the town', C['Plants'], W0, np.array([tuple(p) for p in Q_]), w4.uniform(0, TAU, len(Q_)), w4.uniform(.5, 1.0, len(Q_)), w4.integers(0, 4, len(Q_)), .10)
# two chains across the way in, and the lock that holds them together
X0 = Vector(T_(.985, .0, -1.512)); hd = math.atan2(-(FW[0] * R_ + FW[1] * F_).y, -(FW[0] * R_ + FW[1] * F_).x); right_, fwd_ = RT[0] * R_ + RT[1] * F_, FW[0] * R_ + FW[1] * F_; UPV = Vector((0, 0, 1)); NOTE = bpy.data.collections.new('Lock and chains'); SC.collection.children.link(NOTE); LM, PITCH = props.link_mesh(land.PROTO); fr = range(140, F1 + 1)
props.chain(NOTE, 'Chain A', LM, PITCH, X0 - right_ * 1.32 + UPV * 1.18 + fwd_ * .05, X0 + right_ * 1.32 - UPV * 1.18 + fwd_ * .02, fr, 147, 154); props.chain(NOTE, 'Chain B', LM, PITCH, X0 + right_ * 1.32 + UPV * 1.18 - fwd_ * .02, X0 - right_ * 1.32 - UPV * 1.18 - fwd_ * .03, fr, 153, 160)
lock, bow, key = props.padlock(NOTE); lock.rotation_mode = 'XYZ'
for f in fr:
    u = clamp((f - FALL) / (SNAP - 1 - FALL)); g_ = f - SNAP; dz = 1.25 * (1 - u ** 1.9) if g_ < 0 else -.020 * math.exp(-g_ / 5.0) * math.cos(g_ * 1.2); sw = math.radians(-13) * (1 - u) + (math.radians(6.5) * math.exp(-g_ / 11.0) * math.sin(g_ * .62) if g_ > 0 else 0.0); lock.location = X0 + UPV * dz; lock.rotation_euler = (sw, 0, hd + math.radians(16) * (1 - u) + (math.radians(5) * math.exp(-g_ / 14.0) * math.sin(g_ * .38) if g_ > 0 else 0.0)); [lock.keyframe_insert(k_, frame=f) for k_ in ('location', 'rotation_euler')]
    s_ = 1 - clamp((f - SNAP + 1) / 1.6); props.bow_pose(bow, s_, .082); [bow.keyframe_insert(k_, frame=f) for k_ in ('location', 'rotation_euler')]
    kl = smooth((f - SNAP - 7) / 9) * (.86 + .14 * math.sin(f * .55) * math.sin(f * .23)); key.color = (kl, 0, 0, 1); key.keyframe_insert('color', frame=f)
for c_ in lock.children_recursive:
    if c_.type != 'EMPTY':
        for f, h in ((F0, True), (FALL, False)): c_.hide_render = h; c_.keyframe_insert('hide_render', frame=f)
KEYH = X0 - UPV * .337 - fwd_ * .082; l = bpy.data.lights.new('Light from the keyhole', 'POINT'); l.color = lib.srgb('#FFB437'); l.shadow_soft_size = .012; o = bpy.data.objects.new(l.name, l); SC.collection.objects.link(o); o.location = KEYH - fwd_ * .035; o.visible_camera = False
for f in fr: l.energy = .22 * smooth((f - SNAP - 7) / 9) * (.86 + .14 * math.sin(f * .55) * math.sin(f * .23)); l.keyframe_insert('energy', frame=f)
# a young rohu that wants to know: it looks into the keyhole, then at us
KF = [(177, 1.30, .13, .24), (187, .80, .20, .10), (193, .46, .17, .02), (198, .235, .100, .004), (LOOK, .168, .070, .006), (207, .160, .068, .008), (214, .165, .072, .010), (219, .27, .17, .03), (228, .85, .40, .15)]; zf = [pchip([k[0] for k in KF], [k[i] for k in KF]) for i in (1, 2, 3)]      # to the right of the keyhole, towards the camera, up
HD = pchip([177, 187, 193, 198, 205, 212, 218, 223, 228], [10, 6, -2, -12, -14, 34, 66, 150, 172]); young = rohu.rohu('Young rohu', C['Things'], .36, .9, freq=2.2, phase=1.2, amp=.75, bend=lambda f: .30 * math.exp(-((f - 211) / 5.0) ** 2) - .5 * math.exp(-((f - 220) / 4.0) ** 2)); young.rotation_mode = 'QUATERNION'; last = None
for f in range(175, F1 + 1):                                     # heading: 0 = to the left, 90 = towards the camera
    h_ = math.radians(HD(f)); v_ = (-right_ * math.cos(h_) - fwd_ * math.sin(h_) + UPV * (.05 * math.sin(f * .2))).normalized(); r_ = v_.to_track_quat('X', 'Z'); young.location = KEYH + right_ * zf[0](f) - fwd_ * zf[1](f) + UPV * (zf[2](f) + .004 * math.sin(f * .45)); r_ = -r_ if last and last.dot(r_) < 0 else r_; young.rotation_quaternion = r_; last = r_.copy(); [young.keyframe_insert(k_, frame=f) for k_ in ('location', 'rotation_quaternion')]
for c_ in young.children:
    for f, h in ((F0, True), (175, False)): c_.hide_render = h; c_.keyframe_insert('hide_render', frame=f)
# air: a ring of bubbles when the lock snaps, a string of them behind the falling lock, a stream out of the keyhole at the end
w5 = np.random.default_rng(5); n = 900; a5 = w5.uniform(0, TAU, n); rv, fv, uv = [np.array(v) for v in (right_, fwd_, UPV)]; dirs = np.cos(a5)[:, None] * rv + np.sin(a5)[:, None] * uv - w5.uniform(-.2, .7, n)[:, None] * fv; props.puff('Snap', C['Things'], np.array(X0 - UPV * .16) + dirs * .12, dirs * w5.uniform(.05, .42, n)[:, None], w5.uniform(.10, .42, n), .0021 * np.exp(w5.uniform(0, 1.5, n)), SNAP + w5.uniform(0, 2, n), w5.uniform(.5, 1.5, n), 'Dark bubble')
n = 700; tt = w5.uniform(FALL, SNAP, n); hh = np.array([1.25 * (1 - clamp((t - FALL) / (SNAP - 1 - FALL)) ** 1.9) for t in tt]); props.puff('Behind the lock', C['Things'], np.array(X0) + w5.normal(0, .07, (n, 3)) + np.c_[0 * hh, 0 * hh, hh], w5.normal(0, .06, (n, 3)), w5.uniform(.15, .45, n), .0019 * np.exp(w5.uniform(0, 1.4, n)), tt, w5.uniform(.4, 1.1, n), 'Dark bubble', seed=2)
n = 850; props.puff('Out of the keyhole', C['Things'], np.array(KEYH) + w5.normal(0, .010, (n, 3)), -fv * w5.uniform(.05, .42, n)[:, None] + w5.normal(0, .10, (n, 3)), w5.uniform(.12, .40, n), .0015 * np.exp(w5.uniform(0, 1.35, n)), 213 + 15 * w5.random(n) ** .55, w5.uniform(.5, 1.2, n), 'Gold bubble', seed=3)
c5 = np.array([tuple(T_(w5.uniform(-.1, 1.3), w5.uniform(-.8, .8), w5.uniform(-2.3, -.8))) for _ in range(420)]); s5 = w5.uniform(.0007, .0018, 420); U5 = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); T5 = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); mesh_from('Specks at the lock', (c5[:, None] + U5[None] * s5[:, None, None]).reshape(-1, 3), (T5[None] + 6 * np.arange(420)[:, None, None]).reshape(-1, 3), C['Things'], 'speck')
# ------------------------------------------------------------------ sun, sky, camera
D_ = (R_ * -.50 + F_ * .20 + Vector((0, 0, .90))).normalized(); l = sun_ = bpy.data.lights.new('Sun', 'SUN'); l.energy = 32.0; l.color = lib.srgb('#FFF1CF'); l.angle = math.radians(.8); o = bpy.data.objects.new('Sun', l); SC.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (-D_).to_track_quat('-Z', 'Y')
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
pan = pchip([0, 30, 50, 68, 92], [5.0, 4.5, 2.5, -1.5, -9.0]); push = pchip([0, 60, 92], [0.0, .30, .34]); fol = pchip([0, 30, 46, 62, 92], [3.4, 1.80, 1.18, .92, 1.1]); up_ = lambda f: -6.5 + .8 * math.sin(f * .045)
CUT = 84; old = lambda f: (.0, push(f), -1.25 + .016 * math.sin(f * .06), -pan(f), up_(f), math.log(fol(f)))      # right, forward, height, turned to the left, looking down (degrees), focus: until 84 the approved shot
KC = [(80, *old(80)), (CUT, *old(CUT)), (98, -.34, .66, -1.29, 24.0, -1.0, math.log(1.9)), (112, -.98, 1.22, -1.38, 44.0, 5.5, math.log(2.8)), (126, -1.48, 1.76, -1.46, 53.5, 8.6, math.log(2.9)), (146, -1.76, 2.04, -1.51, 55.0, 9.4, math.log(2.9)), (SNAP, *EYE, -1.525, 55.0, 9.4, math.log(1.0)), (190, -1.95, 2.184, -1.548, 55.0, 8.9, math.log(.84)), (F1, -2.125, 2.308, -1.585, 55.0, 8.0, math.log(.60))]
ZC = [pchip([k[0] for k in KC], [k[i] for k in KC]) for i in range(1, 7)]
def shot(f):
    a, b_, z, lf, el, fo = old(f) if f <= CUT else [q_(f) for q_ in ZC]; j = math.exp(-(f - SNAP) / 4.5) if f >= SNAP else 0.0; return P(a, b_, z), .0001, 90 + math.degrees(A_) + lf + .30 * j * math.sin((f - SNAP) * 2.1 + .6), el + .55 * j * math.cos((f - SNAP) * 2.4), 60.0, math.exp(fo)
parts.bake('Camera M', SC, C['Studio'], shot, F0, F1, 3.2, (.03, 200))
# the day gets darker for the secret: less sun, then only the lights of the windows and the keyhole; a light from the camera's side that touches only the lock, the chains and the young fish
DIM = pchip([84, 120, 150, SNAP, SNAP + 8, F1], [1.0, .62, .50, .46, .19, .16]); BG = g.N['Background'].inputs[1]
for f in range(CUT, F1 + 1): sun_.energy = 32.0 * DIM(f); sun_.keyframe_insert('energy', frame=f); BG.default_value = 1.35 * DIM(f) ** .8; BG.keyframe_insert('default_value', frame=f)
CL = bpy.data.collections.new('Lit at the lock'); [CL.objects.link(x_) for x_ in list(NOTE.objects) + list(young.children) if x_.type != 'EMPTY']
for n_, at, to, e_, s_, c_ in (('Lock key', T_(.10, -.75, -.95), X0 - UPV * .2, 9.0, .5, '#FFF1D8'), ('Lock rim', T_(1.55, .70, -.90), X0 - UPV * .1, 12.0, .5, '#9FEFE0')):
    u_ = parts.light(n_, SC, 'AREA', at, to, e_, s_, c_); u_.visible_volume_scatter = False; u_.visible_camera = False; u_.light_linking.receiver_collection = CL
    for f in range(140, F1 + 1): u_.data.energy = e_ * (1 - .45 * smooth((f - SNAP) / 6)); u_.data.keyframe_insert('energy', frame=f)
for i in range(13):                                              # of the shapes in the background only those stay that are far from the lock
    e = bpy.data.objects[f'Rohu {i}']; SC.frame_set(150); p0 = e.matrix_world.translation.copy(); SC.frame_set(F1); p1 = e.matrix_world.translation.copy(); near_ = min((p - Vector(P(*EYE, -1.5))).length for p in (p0, p1, p0.lerp(p1, .5)))
    if near_ < 3.2:
        for c_ in e.children:
            for f, h in ((F0, False), (134, True)): c_.hide_render = h; c_.keyframe_insert('hide_render', frame=f)
        print('leaves the picture', e.name, round(near_, 1), [round(v) for v in kit.pixel('Camera M', 134, p0)])
u_ = parts.light('Young light', SC, 'AREA', T_(.30, .02, -1.98), KEYH + right_ * .30, 3.2, .35, '#FFDCA6'); u_.visible_volume_scatter = False; u_.visible_camera = False; CY = bpy.data.collections.new('Lit young fish'); [CY.objects.link(x_) for x_ in young.children if x_.type != 'EMPTY']; u_.light_linking.receiver_collection = CY
PTS.update(lock=tuple(X0 - UPV * .285), key=tuple(KEYH), bow=tuple(X0 + UPV * .04)); json.dump({n: {f: [round(v) for v in kit.pixel('Camera M', f, p)] for f in range(100, F1 + 1)} for n, p in PTS.items()}, open(os.path.join(HERE, 'secret_points.json'), 'w'), separators=(',', ':'))
key_values(FR); wet.bloom(SC, 1.2, .30, .6); SC['blur'] = f'{F0}-{F1}'; SC.cycles.volume_bounces = 1; SC.cycles.film_exposure = 1.35; parts.finish([SC], 'fish.blend', view='AgX', look='AgX - Medium High Contrast', clear=24)
