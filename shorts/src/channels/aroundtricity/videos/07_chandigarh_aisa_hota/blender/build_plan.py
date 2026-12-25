"""The plan scenes on the table: F the straight model empties, golden curves are drawn, the hand fan lifts off the whole plan (reel frames 480-750); C grid and compare (1332-1572); V vote (1572-1728).
blender -b --python build_plan.py   ->  plan.blend     Illustration of planning ideas; the fan-shaped plan keeps the kit's outline. 1 unit = 1 cm on the table."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Matrix, Vector
import lib, kit, parts, city_model as cm
from lib import mat, M, srgb, lerp, clamp, smooth, Mesh, TAU
from kit import *
from parts import *
from city_model import A, B
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Poppins-Bold.ttf')
F_ = lib.start(30, 480, 750); F_.name = 'F Fan plan'
def scene(n, a, b): s = bpy.data.scenes.new(n); s.render.fps, s.frame_start, s.frame_end = 30, a, b; return s
C_, V_ = scene('C Compare', 1332, 1572), scene('V Vote', 1572, 1728)
def col(n, *sc): c = bpy.data.collections.new(n); [s.collection.children.link(c) for s in sc]; return c
PROTO = bpy.data.collections.new('Prototypes'); cm.materials(); M['leaf'] = leaf_material(translucent=.2); TK = cm.trees_kinds(PROTO)
def table(home): k = Mesh(); k.box((-400, -400, -2.2), (400, 400, -1.72), 'table'); k.build('Table', home)

# ================================================================== F: 16-25 s
FA, FB, FT_, FAN = col('Board', F_), col('City A', F_), col('City B', F_), col('Hand fan', F_); table(FA); PR = col('Things on the table', F_); cm.roll(PR, (-61, 52, -1.7), .16, 52, 2.4, 'red'); cm.roll(PR, (-58, 58, -1.7), .10, 50, 2.0, 'tealp'); cm.pencil(PR, (12, -45, -1.3), .22, 'red'); cm.pencil(PR, (-34, -41, -1.3), -.30, 'tealp'); cm.board(FA, B, 3); rq = random.Random(8)
LIFT = 494.0                                                     # "hata ke": the straight roads fly off, the houses sink
cm.city(FB, A, TK, 5, t1=lambda u, v: LIFT + 8 + 1.6 * (5 - v)); cm.head(FB, A, t1=LIFT + 6.0)
for ax, i, o in cm.roads(FB, A, 'mint'):
    f0 = LIFT + rq.uniform(0, 9) + (i * 1.2 if ax == 'u' else i * 1.0); rx, ry = rq.uniform(-.5, .5), rq.uniform(-.5, .5)
    for f in range(int(f0), int(f0) + 40): u = (f - f0) / 38; e = max(0, u) ** 2.1; o.location = ((3 * i - 9 if ax == 'u' else 0) * e, (6 - 3 * i if ax == 'v' else 0) * e, 120 * e); o.rotation_euler = (rx * e, ry * e, 0); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    o.hide_render = False; o.keyframe_insert('hide_render', frame=480); o.hide_render = True; o.keyframe_insert('hide_render', frame=int(f0) + 40)
# the curved roads: the gold line runs ahead along the arc v = 4 (it turns by 42 degrees), the camera follows it, everything opens beside it as it passes
RV, H0, H1 = 4.0, 522.0, 626.0; at_u = lambda u: lerp(H0, H1, clamp(u / 6)); open_ = lambda u, v: at_u(u) + 3 + 6.5 * abs(v - RV)
cm.city(FT_, B, TK, 6, t0=open_); cm.head(FT_, B, t0=640.0)
for ax, i, o in cm.roads(FT_, B, 'gold', time=lambda ax, i: (at_u(0) + 7 * abs(i - RV), at_u(6) + 7 * abs(i - RV)) if ax == 'v' else (at_u(i) + 4, at_u(i) + 34)): pass
cm.wire('Contour', B.outline(1.15), .28, FT_, 'trace', .30, 676.0, 732.0, closed=True)
root, hinge = cm.pankha(FAN); piv = lib.empty('Hand', FAN); root.parent = piv; root.location = -hinge
FS = .52                                                         # its size when it floats above the plan, for the comparison
def fan_at(f):                                                   # it sweeps in front of the lens, lies exactly over the plan, waves twice (its free edge lifts; downwards it would cut through the city: check_fan.py measures the gap), then floats upright above the board, the same outline in small
    k = [(636, (74, -34, 66), (0, 0, -78)), (650, (26, 16, 50), (4, 0, -28)), (662, (0, 0, 8.5), (0, 0, 0)), (664, (0, 0, 8.5), (0, 0, 0)), (670, (0, 0, 8.8), (-9, 0, 0)), (678, (0, 0, 8.5), (0, 0, 0)), (686, (0, 2, 12), (-10, 0, 0)), (712, (3.5, 45.5, 13), (6, 0, 0)), (750, (3.5, 45.5, 13), (6, 0, 0))]; X = [q[0] for q in k]; fn = [pchip(X, [q[1 + a][b] for q in k]) for a in (0, 1) for b in range(3)]; v = [g(f) for g in fn]; c = clamp((f - 704) / 10); w = 9 * math.sin((f - 704) * .30) * c; sc = lerp(1, FS, smooth((f - 686) / 26)); return Vector(v[:3]) + hinge * sc, (math.radians(v[3] + w), math.radians(v[4]), math.radians(v[5] + 2.5 * math.sin((f - 704) * .15) * c)), sc
for f in range(634, 751): piv.location, piv.rotation_euler, sc_ = fan_at(f); piv.scale = (sc_,) * 3; [piv.keyframe_insert(c, frame=f) for c in ('location', 'rotation_euler', 'scale')]
for o in root.children: o.hide_render = True; o.keyframe_insert('hide_render', frame=480); o.hide_render = False; o.keyframe_insert('hide_render', frame=636)
W_ = cm.forest(TK).wind
for f, w in ((480, .012), (655, .012), (668, .16), (690, .22), (720, .10), (750, .06), (1332, .012)): W_.default_value = w; W_.keyframe_insert('default_value', frame=f)
wide = lambda w, h: w / (2 * math.tan(math.radians(h) / 2)); arc = lambda t: B.at(np.array(6 * clamp(t)), np.array(RV))
def camF(f):
    q = clamp((f - 480) / 60); p1 = (Vector((0, 1.0, 0)), wide(lerp(66, 62, q), 32), lerp(-17, -11, q), lerp(50, 47, q), 32.0)
    t = lerp(.03, .54, clamp((f - 546) / 100)); a, b = arc(t + .02), arc(t + .22); d = b - a; T = arc(t + .17); p2 = (Vector((*T, .3)), 15.5, math.degrees(math.atan2(d[1], d[0])) - 90, 37.0, 42.0)
    p3 = (Vector((0, lerp(6.0, 7.4, smooth((f - 690) / 30)), 0)), wide(lerp(66, 63.5, clamp((f - 662) / 88)), 32), lerp(-3, 0, clamp((f - 662) / 60)), lerp(80, 72, smooth((f - 664) / 80)), 32.0)
    def bl(a, b, u): return (a[0].lerp(b[0], u), math.exp(lerp(math.log(a[1]), math.log(b[1]), u)), *[lerp(a[i], b[i], u) for i in (2, 3, 4)])
    P_ = bl(bl(p1, p2, smooth((f - 520) / 42)), p3, smooth((f - 626) / 38)); return (*P_, None)
bake('Camera F', F_, FA, camF, 480, 750, clip=(.2, 3000)); F_['blur'] = '500-545,630-664'

# ================================================================== C: 44.4-52.4 s and V: 52.4-57.6 s
OA, OB = (9.0, 34.5, 0), (9.0, -25.0, 0); CB, CV = col('Compare', C_, V_), col('Vote', V_); CO = col('Compare only', C_); table(CB)
UP = {}
for p, off, m, sd in ((A, OA, 'mint', 7), (B, OB, 'gold', 8)):
    had = set(CB.objects)
    cm.board(CB, p, sd, off, w=30.0, y0=-24.5, y1=30.5, layers=7); cm.city(CB, p, TK, sd, off); cm.roads(CB, p, m, off); UP[p.key] = [o for o in CB.objects if o not in had]
GL = {}
def glow(name, colour):                                          # blocks that start to shine when their number is spoken
    m, g, b, o = node_mat(name); b.inputs['Base Color'].default_value = (*S('#FBF5E8'), 1); b.inputs['Roughness'].default_value = .5; b.inputs['Emission Color'].default_value = (*srgb(colour), 1); GL[name] = b.inputs['Emission Strength']; M[name] = m
glow('gov', '#FFF3CF'); glow('biz', '#FF7A55'); HD, HDO = [], {}
for p, off in ((A, OA), (B, OB)): had = set(CB.objects); HD.append((p, off, cm.head(CB, p, off, m='gov'))); HDO[p.key] = [o for o in CB.objects if o not in had]
for f, a, b in ((1332, 0, 0), (1440, 0, 0), (1449, 1.1, 0), (1490, .75, 0), (1498, .55, 1.0), (1540, .5, .7), (1572, .3, .4), (1728, .25, .35)):
    for k, v in (('gov', a), ('biz', b)): GL[k].default_value = v; GL[k].keyframe_insert('default_value', frame=f)
def text3(home, s, at, size, m, depth=.8, rot=(math.pi / 2, 0, 0), name=None):
    cu = bpy.data.curves.new(name or s, 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth / 2; cu.bevel_depth = size * .012; cu.bevel_resolution = 3; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(FT, check_existing=True); cu.materials.append(M[m]); o = bpy.data.objects.new(name or s, cu); home.objects.link(o); o.location = at; o.rotation_euler = rot; return o
EL = 60.0; face = (math.radians(EL + 0), 0, 0)
for s, off, m in (('A', OA, 'mint'), ('B', OB, 'gold')): text3(CB, s, (-33.5, off[1] + 4, 4.0), 23, m, 3.0, (math.radians(38), 0, 0), 'Letter ' + s)
for n_, c_, e_ in (('pin1', '#FFF6E0', .85), ('pin2', '#FF6A45', .95)): M[n_] = mat('Plate ' + n_, S(c_), .5, emit=e_)
M['pinink'] = mat('Number ink', S('#08242B'), .6); M['pinivory'] = mat('Number ivory', S('#FFF8E8'), .6, emit=.9)
def pin(home, n, at, lean, m, ink, f0):                          # a numbered pin that drops onto its place; the plate faces the camera
    e = empty_(f'Pin {n}', home, at); L = Vector(lean); k = Mesh(); k.tube([Vector((0, 0, 0)), L * .5, L], [.12, .22, .28], 14, 'brass'); o = k.build('Needle', home, shade=True); o.parent = e; d = empty_('Disc', home, tuple(L)); d.parent = e; d.rotation_euler = (math.radians(90 - EL), 0, 0); k = Mesh(); k.lathe([(0, -.4), (3.3, -.4), (3.55, -.2), (3.55, .2), (3.3, .4), (0, .4)], 64, m); o = k.build('Plate', home, shade=False); o.parent = d; k = Mesh(); k.tube([Vector((3.72 * math.cos(a), 3.72 * math.sin(a), .1)) for a in [TAU * i / 64 for i in range(65)]], [.24] * 65, 10, 'brass'); o = k.build('Ring', home, shade=True); o.parent = d; t = text3(home, str(n), (0, -.1, .46), 7.0, ink, .2, (0, 0, 0), f'Number {n}'); t.parent = d
    for f in range(f0, f0 + 19): u = lib.settle((f - f0) / 18); e.location = (at[0], at[1], at[2] + 34 * (1 - u)); e.keyframe_insert('location', frame=f)
    for q in [e] + list(e.children_recursive): q.hide_render = True; q.keyframe_insert('hide_render', frame=f0 - 1); q.hide_render = False; q.keyframe_insert('hide_render', frame=f0)
empty_ = lib.empty
M['halo1'], M['halo2'] = mat('Halo ivory', S('#FFF6E0'), .5, emit=1.3), mat('Halo coral', S('#FF6A45'), .5, emit=1.5)
for p, off, c in HD:                                             # government at the head: 1; business centre inside: 2. The plate leans aside, so the place itself stays visible
    had = set(CB.objects); pin(CB, 1, (c[0] + off[0], c[1] + off[1] + 1.8, 1.0), (-4.6, 3.6, 5.6), 'pin1', 'pinink', 1438); b = p.at(np.array(2.5), np.array(1.5)); pin(CB, 2, (b[0] + off[0], b[1] + off[1], 2.0), (6.8, .6, 5.0), 'pin2', 'pinivory', 1492)
    t = np.linspace(0, 1, 25)[:-1]; R1 = np.array([(c[0] + 4.6 * math.cos(a), c[1] + .4 + 2.5 * math.sin(a)) for a in np.linspace(0, TAU, 73)[:-1]]); R2 = np.concatenate([p.at(2.03 + .94 * t, 0 * t + 1.03), p.at(0 * t + 2.97, 1.03 + .94 * t), p.at(2.97 - .94 * t, 0 * t + 1.97), p.at(0 * t + 2.03, 1.97 - .94 * t)])
    for k_, (nm_, R_, m_, f_, z_) in enumerate((('Halo 1', R1, 'halo1', 1438, .55), ('Halo 2', R2, 'halo2', 1492, .62))): cm.wire(nm_, R_ + np.array(off[:2]), .30, CB, m_, z_, f_ + 4.0, f_ + 20.0, closed=True)
    UP[p.key] += [o for o in CB.objects if o not in had]
def hop(u): return 0.0 if u <= 0 or u >= 1 else math.sin(math.pi * min(1, u / .62)) if u < .62 else .22 * math.sin(math.pi * (u - .62) / .38)
for k_, off, o0, f0 in (('A', OA, 0, 1630), ('B', OB, 1, 1656)):  # "A ka grid, ya B ke curves?": the whole model jumps on its letter
    e = lib.empty('Lift ' + k_, CB, (off[0], off[1], 0)); back = Matrix.Translation((-off[0], -off[1], 0))   # not e.matrix_world: it is still empty for an object of another scene
    for o in UP[k_] + [o for q, off_, _ in HD if q.key == k_ for o in HDO[k_]]:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = back
    for f in (1572, *range(f0 - 1, f0 + 27)): u = hop((f - f0) / 26); e.location = (off[0], off[1], 7.0 * u); e.rotation_euler = (math.radians(-5.0 * u), 0, 0); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
LET = [o for o in CB.objects if o.name.startswith('Letter')]
for o, f0 in zip(sorted(LET, key=lambda o: o.name), (1630, 1656)):   # "A ka grid, ya B ke curves?": each letter hops on its word
    z = o.location.z; [(setattr(o, 'location', (o.location.x, o.location.y, z + 9 * math.sin(math.pi * clamp((f - f0) / 16)) + 2.4 * math.sin(math.pi * clamp((f - f0 - 16) / 8)))), o.keyframe_insert('location', frame=f)) for f in range(f0 - 1, f0 + 26)]
for m, f0 in (('mint', 1630), ('gold', 1656)):
    e = M[m].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; b0 = e.default_value
    for f, v in ((480, b0), (1372, b0), (f0 - 6, b0), (f0 + 6, 1.5), (f0 + 40, b0 * 1.2), (1728, b0)): e.default_value = v; e.keyframe_insert('default_value', frame=f)
PAIR, WPAIR = (-.3, -.2, 0), 96.0                               # both models between the headline (ends y 392) and the captions (start y 1,526)
def camC(f):                                                     # 1332: close over the grid (A); from 1386 both boards
    a = (Vector((OA[0], OA[1] + 1.5, 0)), wide(64, 30), lerp(14, 6, clamp((f - 1332) / 60)), 50.0, 30.0); b = (Vector(PAIR), wide(lerp(99.5, WPAIR, clamp((f - 1390) / 180)), 30), lerp(-3, 2, clamp((f - 1386) / 186)), EL, 30.0); u = smooth((f - 1366) / 40); return (a[0].lerp(b[0], u), math.exp(lerp(math.log(a[1]), math.log(b[1]), u)), *[lerp(a[i], b[i], u) for i in (2, 3, 4)], None)
bake('Camera C', C_, CO, camC, 1332, 1572, clip=(.2, 3000)); C_['blur'] = '1366-1400'; bake('Camera V', V_, CV, lambda f: (Vector(PAIR), wide(WPAIR, 30), lerp(2, -2, clamp((f - 1572) / 156)), EL, 30.0, None), 1572, 1728, clip=(.2, 3000))

# ================================================================== light: warm sun, petrol room
for s in (F_, C_, V_):
    s.world = sky('Petrol room ' + s.name[0], '#2A7684', '#175463', '#0D3C48', '#FFE2A8', (-.6, .5, .5), 3, .25, .0, 1.0, '#0A2E38'); light('Warm key ' + s.name[0], s, 'SUN', (-52, -30, 60), (0, 0, 0), 4.3, colour='#FFEBCB', angle=1.6); light('Cool fill ' + s.name[0], s, 'SUN', (40, -60, 50), (0, 0, 0), 1.0, colour='#B5E4EA', angle=30, glossy=False)
finish([F_, C_, V_], 'plan.blend', exposure=.35)
