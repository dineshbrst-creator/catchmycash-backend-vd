"""O, the hook (reel frames 0-233 and, for the loop, the last twelve frames of the reel): "Rose Garden ki ye boond, kahan tak ja sakti hai?" A drop hangs from a rose, tears off and falls through the garden, the camera falls with it.
"Ruko!": time stops, the rain stands still in the air. "Ek hint": the light goes down, inside the drop a small cricket ground under floodlights lights up; "par manzil kuch aur!": it sinks, a golden question mark stays. Then time runs again.
File frame = reel frame + 100 (the loop needs frames before 0). The drop stays at the origin; the garden moves.
blender -b --python build_hook.py  ->  hook.blend        An illustration: rose, garden, drop and stadium are models."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts, land, wet
from land import scene, value, key_values, noise, obj
from wet import *
OFF, F0, F1 = 100, -14, 222; OFFSET, STOP, DARK, GROW, ON, SINK, ASK, GO = 33, 88, 116, 124, (143, 149, 155, 161), 193, 201, 213     # tears off | time stops | light goes down | stadium grows | its lights | it sinks | the question mark | time runs again
SC, C = scene('O Open', F0 + OFF, F1 + OFF); FR = range(F0 + OFF, F1 + OFF + 1); T, LAND, ST = C['Things'], C['Land'], C['Studio']; R = lambda fn: (lambda f: fn(f - OFF))
water_mat(); velvet(); foliage(); q = random.Random(11)

# ------------------------------------------------------------------ how far everything has fallen at reel frame f
VT = 1.05                                                        # rain speed, units a frame
def speed(f): return 0.0 if f < OFFSET else min(VT, .055 * (f - OFFSET)) if f < STOP else VT * (1 - smooth((f - STOP + 1) / 4)) + .004 if f < GO else .004 + 1.9 * smooth((f - GO) / 7)
FALL, RAIN = {F0 - 1: 0.0}, {F0 - 1: 0.0}
for f in range(F0, F1 + 2): FALL[f] = FALL[f - 1] + speed(f - .5); RAIN[f] = RAIN[f - 1] + (VT if f < STOP else speed(f - .5))
garden = lib.empty('Garden', LAND)
for f in range(F0, F1 + 1): garden.location = (0, 0, FALL[f]); garden.keyframe_insert('location', frame=f + OFF)

# ------------------------------------------------------------------ the rose the drop hangs from: it nods towards the camera; its lowest petal tip is the origin of everything
TIP = 1.74; sheets = rose_sheets(6.0, n=38, nu=31, nv=45); A = Vector((.08, -.90, .42)).normalized(); Q = A.to_track_quat('Z', 'Y'); Q = np.array((Q.to_matrix()))
turn = lambda a: np.array(Matrix.Rotation(a, 3, 'Z'))
best = None
for a in np.linspace(0, TAU, 72, endpoint=False):               # spin the flower until one outer petal points straight down
    B = Q @ turn(a); lows = [((B @ P[-1, 15]), i) for i, (P, _, _) in enumerate(sheets) if i > 24]; p, i = min(lows, key=lambda x: x[0][2]); s = abs(p[0]) - .25 * p[2]
    if best is None or s < best[0]: best = (s, a, i, p)
B = Q @ turn(best[1]); shift = np.array((0, 0, TIP)) - best[3]; ROSE = [((P @ B.T) + shift, col, u) for P, col, u in sheets]; rose = sheets_to_mesh('Rose', ROSE, LAND); rose.parent = garden
heart = Vector(shift); k = Mesh(); up = (Vector((0, .75, .35))).normalized(); k.tube([heart + Vector(-A) * .1, heart - A * 1.3 + Vector((0, 0, .1)), heart - A * 4 + Vector((.4, 0, -.9)), heart - A * 9 + Vector((1.2, 0, -5))], [.55, .30, .26, .28], 14, 'rleaf', S('#3E7A35')); stem = k.build('Stem', LAND, shade=True); stem.parent = garden
LV = []
for base, d, L in (((-2.2, 2.2, 1.6), (-1, -.25, -.30), 5.2), ((2.6, 2.4, 1.2), (1, -.15, -.55), 5.0), ((-1.2, 3.4, 5.5), (-1, .1, .75), 6.0), ((2.0, 3.6, 6.4), (.9, 0, .8), 6.0)): LV += spray(heart * .0 + Vector(base), d, (0, -.55, .85), L, q)
lv = sheets_to_mesh('Leaves of the rose', LV, LAND, 'rleaf'); lv.parent = garden
look = (0, -1, .08); D1 = dew('Dew on the rose', LAND, beads_on(ROSE[8:], q, 330, .05, .30, look)); D2 = dew('Dew on the leaves', LAND, beads_on(LV, q, 110, .05, .24, look)); D1.parent = D2.parent = garden
print('hero petal', best[2], 'tip', np.round(best[3] + shift, 2), 'heart of the rose', np.round(shift, 2))

# ------------------------------------------------------------------ the garden it falls through: rose bushes round the fall line, sunlit dew far away
PR = bpy.data.collections.new('Bush types'); land.PROTO.children.link(PR)
rose_bushes(PR)
def place(n, r0, r1, z0, z1, qq, s0=.8, s1=1.35):
    L = []
    while len(L) < n:
        a = qq.uniform(0, TAU); r = math.sqrt(qq.uniform(r0 * r0, r1 * r1)); z = qq.uniform(z0, z1); az = math.degrees(math.atan2(math.sin(a), -math.cos(a)))      # az 0 = the camera's side, + = to its right
        if -28 < az < 66 and r < 24: continue                     # the camera stands and turns there
        if z > -16 and r < 9.5: continue
        if z > -34 and abs(r * math.sin(a)) < 2.6 and math.cos(a) > 0 and r < 30: continue      # no stem straight behind the hanging drop
        L.append((Vector((r * math.sin(a), r * math.cos(a), z)), (qq.uniform(-.35, .35), qq.uniform(-.35, .35), qq.uniform(-1.2, 1.2)), qq.uniform(s0, s1), qq.random(), qq.randrange(6)))
    return L
ng = lib.scatter('Bushes', PR, .02); o = lib.points('Bushes near', place(60, 6.5, 15, -112, -2, random.Random(5)), LAND, ng, garden); o = lib.points('Bushes far', place(190, 15, 52, -150, 24, random.Random(6), 1.0, 1.9), LAND, ng, garden)
M['spark'] = mat('Sunlit dew', S('#FFE3A3'), .3, emit=34); M['spark2'] = mat('Sunlit leaves', S('#B8F06A'), .3, emit=13); SP = bpy.data.collections.new('Spark types'); land.PROTO.children.link(SP)
for i, m in enumerate(('spark', 'spark2')): k = Mesh(); k.ball((0, 0, 0), 1, m, 10, 6); k.build(f'Spark {i}', SP)
qq = random.Random(8); L = []
while len(L) < 520:
    a = qq.uniform(0, TAU); r = math.sqrt(qq.uniform(14 ** 2, 60 ** 2)); az = math.degrees(math.atan2(math.sin(a), -math.cos(a)))
    if -30 < az < 70: continue
    L.append((Vector((r * math.sin(a), r * math.cos(a), qq.uniform(-150, 40))), (0, 0, 0), qq.uniform(.035, .10), 0.0, 0 if qq.random() < .6 else 1))
lib.points('Sunlit dew', L, LAND, lib.scatter('Sparks', SP, 0.0), garden)

# ------------------------------------------------------------------ rain: beads of water that fall at the same speed as the drop, so they stand round it; before it tears off they fall past
BD = bpy.data.collections.new('Bead types'); land.PROTO.children.link(BD)
for i, z in enumerate((1.0, 1.12, .94)): k = Mesh(); k.ball((0, 0, 0), 1, 'Crystal water', 24, 14, sq=(1, 1, z)); k.build(f'Bead {i}', BD, shade=True)
def rain():
    H = 34.0; g = rain_nodes(BD, range(F0, F1 + 1), lambda f: (FALL[f] - RAIN[f]) - (FALL[STOP] - RAIN[STOP]), lambda f: RAIN[f] - RAIN[STOP], H, OFF)
    qq = random.Random(21); P, a_ = [], {'vz': [], 'size': [], 'pick': [], 'far': []}
    while len(P) < 900:
        x, y, z = qq.uniform(-11, 11), qq.uniform(-9, 17), qq.uniform(0, H); zf = z - H / 2                     # the place it stands at when time stops
        if math.hypot(x, y) < 2.1 and -3 < zf < 5: continue
        s = .045 * (.34 / .045) ** (qq.random() ** 1.8)
        # nothing big between the camera and the drop while time stands still (the camera turns from 0 to 50 degrees there)
        az = math.degrees(math.atan2(x, -y)); r = math.hypot(x, y)
        if -16 < az < 64 and -1.3 < zf - r * math.tan(math.radians(12)) < 1.75: continue
        if r > 6 and -20 < az < 70: s = min(s, .10)              # close to the lens: only small ones
        P.append((x, y, z)); a_['vz'].append(qq.uniform(-.16, .16)); a_['size'].append(s); a_['pick'].append(qq.randrange(3)); a_['far'].append(1.0)
    o = mesh_points('Rain', P, T, a_); modifier(o, g, 'Rain')
rain()

# the camera's curves (used by everything that looks at the camera)
X = lambda *k: pchip([a for a, _ in k], [b for _, b in k])
az = X((-14, -7), (0, -4), (33, 0), (80, 4), (88, 5), (112, 40), (150, 47), (236, 58)); el = X((-14, -9), (0, -8), (33, -4), (60, 6), (88, 9), (112, 13), (236, 16)); wid = X((-14, 6.9), (0, 6.6), (33, 6.2), (60, 7.4), (88, 6.2), (112, 4.7), (134, 2.95), (190, 2.62), (236, 2.5)); py = X((-14, 1235), (33, 1225), (60, 1010), (88, 960), (134, 930), (236, 930))

# ------------------------------------------------------------------ the drop
d = drop('Drop', T); ease = lambda x: 1 - math.exp(-3.2 * max(0, x))
hang = lambda f: 1.0 if f < OFFSET - 5 else 1 + .22 * smooth((f - OFFSET + 5) / 5) if f < OFFSET else max(0.0, 1.22 - .30 * (f - OFFSET))
tear = lambda f: 0.0 if f < OFFSET else (.95 * math.exp(-.085 * (f - OFFSET)) * math.cos(.42 * (f - OFFSET)) if f < STOP else 0.0) + .10 * smooth((f - STOP + 3) / 6)
flat = lambda f: (.75 * smooth((f - 44) / 10) + .42 * math.sin(.62 * f) * smooth((f - 40) / 10)) * (1 - smooth((f - STOP + 3) / 5)) if f < GO else .9 * smooth((f - GO) / 6)
shape(d, 'hang', R(hang), FR); shape(d, 'tear', R(tear), FR); shape(d, 'flat', R(flat), FR)
for f in FR: r = f - OFF; s = .94 + .06 * smooth((r + 14) / 40) + .010 * math.sin(r * .55) * (r < OFFSET); d.scale = (s, s, s); d.keyframe_insert('scale', frame=f)
k = Mesh(); k.ball((0, 0, TIP - .10), .17, 'Crystal water', 24, 14, sq=(1, 1, .8)); rest = k.build('What stays on the petal', LAND, shade=True); rest.parent = garden

# inside: a night sky on the far side only, then the little stadium, then the question mark
night = lambda f: smooth((f - DARK - 4) / 16) * (1 - .0 * f); warm = lambda f: smooth((f - SINK) / 12)
m, g, b, o_ = node_mat('Inner sky'); geo = g.n('ShaderNodeNewGeometry'); x, y, z = g.sep(g.v('NORMALIZE', obj(g))); h = g.m('ADD', g.m('MULTIPLY', z, .5), .5); W = value(g, 'Warm', R(warm)); st = g.n('ShaderNodeTexVoronoi', {'Vector': obj(g), 'Scale': 15.0}).outputs[0]; star = g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.step(st, .02, .07)), g.step(z, .1, .5))
c1 = ramp_of(g, h, [(0, '#06141C'), (.28, '#0E5566'), (.42, '#12517C'), (.68, '#0A2350'), (1, '#050A22')]); c2 = ramp_of(g, h, [(0, '#2A0818'), (.30, '#B23A24'), (.46, '#7A1D44'), (.72, '#34103F'), (1, '#12061E')]); c = mix(g, W, c1, c2); c = mix(g, g.m('MULTIPLY', star, g.m('SUBTRACT', 1.0, W)), c, (1, 1, 1)); em = g.n('ShaderNodeEmission', {'Color': c, 'Strength': .62}); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); lp = g.n('ShaderNodeLightPath'); face = g.m('ABSOLUTE', g.v('DOT_PRODUCT', geo.outputs['Normal'], geo.outputs['Incoming'], out=1)); soft = g.m('MULTIPLY', g.step(face, .10, .72), .90)
g.L.new(g.m('MULTIPLY', g.m('MULTIPLY', g.m('MULTIPLY', geo.outputs['Backfacing'], soft), value(g, 'Night', R(night))), g.m('SUBTRACT', 1.0, lp.outputs['Is Shadow Ray'])), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o_.inputs['Surface']); M['night'] = m
k = Mesh(); k.ball((0, 0, -.02), .74, 'night', 64, 40); sky_in = k.build('Inner sky', T, shade=True); sky_in.visible_shadow = False
def lamp(f): return sum(.25 * (0 if f < a else .35 if f - a == 1 else 1) for a in ON) * (1 - smooth((f - SINK + 3) / 4))
stadium_mats(R(lamp), R(lambda f: 1.0), R(lambda f: 1.0 if f > 160 else 0.0)); tilt = lib.empty('Stadium tilt', T); hold = lib.empty('Stadium', T, (0, 0, 0), tilt); sco = bpy.data.collections.new('Little stadium'); T.children.link(sco)
for o in stadium(sco): o.parent = hold
SS = .66 / 112
for f in FR:
    r = f - OFF; s = max(1e-6, SS * settle((r - GROW) / 20) * (1 - smooth((r - SINK) / 9))) if r >= GROW else 1e-6; hold.scale = (s, s, s); hold.rotation_euler = (0, 0, math.radians(lerp(-60, 28, clamp((r - GROW) / 85)))); tilt.rotation_euler = (math.radians(20), 0, math.radians(az(r))); tilt.location = (0, 0, -.16 - .40 * smooth((r - SINK) / 9))
    for e in (hold, tilt):
        for p_ in ('scale', 'rotation_euler', 'location'): e.keyframe_insert(p_, frame=f)
for o in sco.objects:
    for f, h_ in ((F0 + OFF, True), (GROW + OFF, False), (SINK + 10 + OFF, True)): o.hide_render = h_; o.keyframe_insert('hide_render', frame=f)
qm = question('Question mark', T, .98, emit=.30)
for f in FR: r = f - OFF; s = max(1e-4, settle((r - ASK + 3) / 13)); qm.scale = (s, s, s); qm.rotation_euler = (0, 0, math.radians(az(r) + lerp(-150, 0, 1 - math.exp(-.20 * max(0, r - ASK + 3))) + 7 * math.sin(r * .16))); qm.location = (0, 0, .06); qm.hide_render = r < ASK - 3; qm.keyframe_insert('scale', frame=f); qm.keyframe_insert('rotation_euler', frame=f); qm.keyframe_insert('location', frame=f); qm.keyframe_insert('hide_render', frame=f)
def glow(name, at, colour, size, fn):
    l = bpy.data.lights.new(name, 'POINT'); l.color = S(colour); l.shadow_soft_size = size; o = bpy.data.objects.new(name, l); T.objects.link(o); o.location = at; o.visible_glossy = o.visible_transmission = False
    for f in FR: l.energy = fn(f - OFF); l.keyframe_insert('energy', frame=f)
glow('Floodlight glow', (0, 0, .42), '#E6F0FF', .22, lambda f: 8 * lamp(f)); glow('Gold glow', (0, -.35, .1), '#FFB63A', .12, lambda f: 30 * smooth((f - ASK) / 9) * (1 - .3 * smooth((f - GO) / 6)))

# ------------------------------------------------------------------ light: the sun behind the rose, a window of sky for the clear highlights on the water; it all goes down for the hint
day = lambda f: 1 - .80 * smooth((f - DARK) / 20) + .80 * smooth((f - GO + 2) / 8)
def dim(l, e):
    for f in FR: l.energy = e * day(f - OFF); l.keyframe_insert('energy', frame=f)
s1 = parts.light('Sun', SC, 'SUN', (14, 30, 20), (0, 0, 0), 7.5, colour='#FFE2AE', angle=2.0); dim(s1.data, 7.5); s2 = parts.light('Front light', SC, 'SUN', (-18, -26, 22), (0, 0, 0), 2.1, colour='#FFF6EA', angle=14.0); dim(s2.data, 2.1)
w1 = parts.light('Window', SC, 'AREA', (-7, -9, 10), (0, 0, 0), 900, (5, 7), '#FFFFFF'); dim(w1.data, 900); w2 = parts.light('Edge light', SC, 'AREA', (9, 5, 3), (0, 0, 0), 500, (3, 9), '#CFF6FF'); dim(w2.data, 500)
w = kit.sky('Garden air', '#5E8F3E', '#A8CC74', '#6FB9D6', '#FFD27A', (14, 30, 20), 9.0, .8, .25, 1.0, below='#0C2A1A'); SC.world = w; bg = w.node_tree.nodes['Background']
for f in FR: bg.inputs[1].default_value = .95 * day(f - OFF); bg.inputs[1].keyframe_insert('default_value', frame=f)

# ------------------------------------------------------------------ the camera falls with the drop, stops with it, walks round it and comes close
HF = 26.0
def cam(f):
    r = f - OFF; w_ = wid(r); D = w_ / (2 * math.tan(math.radians(HF / 2))); T_ = kit.aim((0, 0, .06), 540, py(r), D, az(r), el(r), HF); return T_, D, az(r), el(r), HF, D
co = parts.bake('Camera O', SC, ST, cam, F0 + OFF, F1 + OFF, 1.0, (.05, 900))
for f in FR: w_ = wid(f - OFF); D = w_ / (2 * math.tan(math.radians(HF / 2))); A_ = .034 * D; co.data.dof.aperture_fstop = (co.data.lens / 1000) / A_; co.data.dof.keyframe_insert('aperture_fstop', frame=f)
key_values(FR); SC['blur'] = f'{F0 + OFF}-{STOP + 4 + OFF},{GO + OFF}-{F1 + OFF}'; parts.finish([SC], 'hook.blend', samples=96, exposure=.05, clear=24); SC.cycles.transmission_bounces = 14; SC.cycles.max_bounces = 16; SC.cycles.glossy_bounces = 6; bloom(SC, 1.5, .22, .5); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('hook.blend'), compress=True); print('DONE hook')
