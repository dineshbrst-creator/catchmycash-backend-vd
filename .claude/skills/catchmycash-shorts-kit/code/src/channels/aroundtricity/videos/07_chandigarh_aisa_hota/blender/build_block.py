"""S, one neighbourhood of the first plan (reel frames 750-978): the whole model is petrol, then colour flows into one block: the green, the homes, its own market. "Ise kehte the superblock."
blender -b --python build_block.py   ->  block.blend     1 unit = 1 m on the model; the block has the outline of one cell of plan B. Original design, no real street."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts, people, amaltas, city_model as cm
from lib import mat, M, srgb, lerp, clamp, smooth, Mesh, TAU, brickify, empty, points, settle
from kit import *
from parts import *
from people import person
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Poppins-Bold.ttf'); S_ = lib.start(30, 750, 978); S_.name = 'S Superblock'; rnd = random.Random(6)
col = lambda n: (lambda c: (S_.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); BASE, GREEN, HOMES, MARKET, WORD, AROUND = col('Base'), col('The green'), col('Homes'), col('Market'), col('Word'), col('The petrol model'); PROTO = bpy.data.collections.new('Prototypes')
T = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plan.npz'))['B']; NU, NV = T.shape[0] - 1, T.shape[1] - 1; SC = 8.2
def cell(a, b): u, v = np.clip(np.asarray(4 + np.asarray(a, float)) / 6 * NU, 0, NU - 1e-6), np.clip(np.asarray(2 + np.asarray(b, float)) / 5 * NV, 0, NV - 1e-6); i, j = np.floor(u).astype(int), np.floor(v).astype(int); p, q = (u - i)[..., None], (v - j)[..., None]; return (T[i, j] * (1 - p) + T[i + 1, j] * p) * (1 - q) + (T[i, j + 1] * (1 - p) + T[i + 1, j + 1] * p) * q
C0 = cell(.5, .5); ex = cell(.55, .5) - cell(.45, .5); RZ = -math.atan2(ex[1], ex[0]); RM = np.array([[math.cos(RZ), -math.sin(RZ)], [math.sin(RZ), math.cos(RZ)]])
def Q(a, b, z=0.0): p = RM @ ((cell(a, b) - C0) * SC); return Vector((p[0], p[1], z))   # a: 0 left .. 1 right, b: 0 back .. 1 front
print('block', [tuple(round(x, 1) for x in Q(a, b)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
def ang(a, b): d = Q(a + .02, b) - Q(a - .02, b); return math.atan2(d.y, d.x)
def rim(m, n=40): return [Q(*p) for p in [(lerp(m, 1 - m, i / n), 1 - m) for i in range(n)] + [(1 - m, lerp(1 - m, m, i / n)) for i in range(n)] + [(lerp(1 - m, m, i / n), m) for i in range(n)] + [(m, lerp(m, 1 - m, i / n)) for i in range(n)]]

# ================================================================== materials
M.update({'board': mat('Petrol lacquer', S('#0F4350'), .32, .10, .10, coat=.3), 'table': mat('Table', S('#0A2F39'), .55, .12, .02), 'brass': mat('Brass', S('#E8B64A'), .24, metal=1.0), 'soil': mat('Soil', S('#8A6440'), .95, .4, .9, .5), 'asphalt': mat('Asphalt', S('#4C4E53'), .9, .16, 1.4), 'kerb': mat('Kerb', S('#D8CFBC'), .85, .08, 3.0), 'lawnA': mat('Lawn of the plots', S('#6FA64A'), .95, .22, .5, .3, detail=8), 'lawnB': mat('The green', S('#83BE55'), .95, .16, .35, .3, detail=8), 'path': mat('Path', S('#E6D3A8'), .92, .1, 2.0), 'pitch': mat('Pitch', S('#D9BE8A'), .95, .15, 2.0), 'white': mat('White paint', S('#F6F2E6'), .7),
    'blade': mat('Grass blades', (1, 1, 1), .6, attr=True, translucent=.35), 'petal': mat('Amaltas petals', (1, 1, 1), .55, attr=True, translucent=.42), 'leafA': mat('Amaltas leaves', (1, 1, 1), .5, .1, 6.0, attr=True, translucent=.36), 'barkA': mat('Amaltas bark', S('#8A7256'), .92, .4, 7.0, .7), 'bark': mat('Bark', (1, 1, 1), .92, .3, 6.0, .6, attr=True),
    'brick': mat('Brick', S('#A6492F'), .9), 'cream': mat('Cream plaster', S('#F2E8D3'), .82, .06, 1.0), 'slab': mat('Concrete', S('#D6CDBB'), .85, .10, 1.4, .1), 'sandp': mat('Sand plaster', S('#E2B983'), .85, .06, 1.0), 'rose': mat('Rose plaster', S('#D98F72'), .85, .06, 1.0), 'glassw': mat('Window', S('#1E3A44'), .08), 'woodd': mat('Teak', S('#7A4A2A'), .5, .2, 5.0), 'teal': mat('Teal door', S('#147C82'), .5), 'darkin': mat('Shade inside', S('#33302B'), .9), 'awnA': mat('Awning coral', S('#EE5E3F'), .8), 'awnB': mat('Awning cream', S('#FBF1DC'), .8), 'crate': mat('Crate', S('#B9824C'), .8, .2, 4.0), 'fruit': mat('Fruit', (1, 1, 1), .38, attr=True), 'tankb': mat('Water tank', S('#1C1F21'), .5), 'clothes': mat('Washing', (1, 1, 1), .85, attr=True, translucent=.25)})
brickify(M['brick'], S('#A8492E'), S('#C26A45'), S('#CDBFA8'), 5.0, True); M['leaf'] = leaf_material(); people.materials(M, mat); rib, g, b, o = node_mat('Gold line'); em = g.n('ShaderNodeEmission', {0: (*srgb('#FFC21A'), 1), 1: 1.15}); g.L.new(em.outputs[0], o.inputs['Surface']); M['ribbon'] = rib

def flood(m):                                                    # a material stays petrol until the wave of colour has reached the point
    g = NG.__new__(NG); g.t = m.node_tree; g.N, g.L = g.t.nodes, g.t.links; b = g.N['Principled BSDF']; so = b.inputs['Base Color']; l = so.links[0].from_socket if so.links else None; base = tuple(so.default_value); gg = g.N.new('ShaderNodeGroup'); gg.node_tree = WAVE; mx = g.N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; g.L.new(gg.outputs[0], mx.inputs[0]); lum = .30 + .9 * (sum(base[:3]) / 3 if not l else .3); mx.inputs[6].default_value = (*[c * lum for c in S('#2A7886')], 1); (g.L.new(l, mx.inputs[7]) if l else setattr(mx.inputs[7], 'default_value', base)); g.L.new(mx.outputs[2], so); return m
WAVE = bpy.data.node_groups.new('Wave of colour', 'ShaderNodeTree'); WAVE.interface.new_socket('Fac', in_out='OUTPUT', socket_type='NodeSocketFloat')
_g = NG.__new__(NG); _g.t = WAVE; _g.N, _g.L = WAVE.nodes, WAVE.links; _o = _g.N.new('NodeGroupOutput'); _v = _g.N.new('ShaderNodeValue'); _v.name = 'Wave'; _p = _g.sep(_g.N.new('ShaderNodeNewGeometry').outputs['Position']); _d = _g.m('SQRT', _g.m('ADD', _g.m('MULTIPLY', _p[0], _p[0]), _g.m('MULTIPLY', _g.m('SUBTRACT', _p[1], 1.5), _g.m('SUBTRACT', _p[1], 1.5)))); _g.L.new(_g.m('SUBTRACT', 1.0, _g.step(_d, _g.m('SUBTRACT', _v.outputs[0], 5.0), _v.outputs[0])), _o.inputs[0])
for f_, v_ in ((750, 0.0), (800, 0.0), (822, 15.0), (850, 21.0), (884, 62.0), (978, 62.0)): _v.outputs[0].default_value = v_; _v.outputs[0].keyframe_insert('default_value', frame=f_)
[flood(M[k]) for k in ('lawnA', 'lawnB', 'path', 'pitch', 'kerb', 'asphalt')]
M.update({'petg': mat('Petrol ground', S('#0E3C48'), .9, .05, .1), 'petl': mat('Petrol lawns', S('#1B5F6C'), .9, .08, .2), 'house': mat('Petrol houses', (1, 1, 1), .7, attr=True), 'petleaf': None}); M.pop('petleaf')
dim, g, b, o = node_mat('Gold line, resting'); em = g.n('ShaderNodeEmission', {0: (*srgb('#FFC21A'), 1), 1: .42}); g.L.new(em.outputs[0], o.inputs['Surface']); M['ribdim'] = dim
# ================================================================== the base: a slice of the city with its own roads
def plate(name, R0, z0, z1, m, home=BASE, bev=0.0): k = Mesh(); n = len(R0); k.v = [(p.x, p.y, z0) for p in R0] + [(p.x, p.y, z1) for p in R0]; k.f = [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; k.m = [m] * (n + 1); return k.build(name, home, bev)
def frame_(name, a, b, z, m, home=BASE): A, B = rim(a), rim(b); n = len(A); k = Mesh(); k.v = [(p.x, p.y, z) for p in A] + [(p.x, p.y, z) for p in B]; k.f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; k.m = [m] * n; return k.build(name, home)
plate('Lacquer base', rim(-.036), -4.6, -.35, 'board', bev=.08); plate('Brass edge', rim(-.039), -.80, -.50, 'brass'); plate('Road bed', rim(-.034), -.35, .0, 'asphalt', bev=.05); frame_('Gold line', .0045, -.0045, .03, 'ribbon'); plate('Kerb of the block', rim(.055), 0, .22, 'kerb', bev=.03); plate('Plots', rim(.068), .1, .26, 'lawnA')
SEAT = [(a, .135, 0.0) for a in np.linspace(.135, .865, 7)] + [(a, .845, 0.0) for a in (.135, .257, .743, .865)] + [(a, b, math.pi / 2) for b in (.325, .50, .675) for a in (.128, .872)]
def petrol_city():                                               # the rest of the plan in petrol: plain houses, lawns, trees; the same outline as plan B
    q = random.Random(21); H, TR = [], []; W1, W2 = [S(h) for h in ('#236C79', '#1E616E', '#2A7684')], [S(h) for h in ('#2F8391', '#34909C', '#2A7886')]; k = Mesh(); k.box((-700, -500, -.40), (700, 500, -.06), 'petg'); k.build('Ground of the model', AROUND); k = Mesh()
    for i in range(-4, 2):
        for j in range(-2, 3):
            main = (i, j) == (0, 0); g_ = lambda m, n=14: [Q(i + a, j + b) for a, b in [(lerp(m, 1 - m, t / n), 1 - m) for t in range(n)] + [(1 - m, lerp(1 - m, m, t / n)) for t in range(n)] + [(lerp(1 - m, m, t / n), m) for t in range(n)] + [(m, lerp(m, 1 - m, t / n)) for t in range(n)]]
            if not main: R = g_(.058); n0 = len(k.v); k.v += [(p.x, p.y, .16) for p in R]; k.f.append(tuple(range(n0, n0 + len(R)))); k.m.append('petl')
            for a, b, t in SEAT:
                p = Q(i + a, j + b); an = ang2(i + a, j + b) + t; c, r = q.choice(W1), q.choice(W2); f0 = (F2 + int(3.0 * abs(math.atan2(b - .5, a - .5) + 1.5)) - 5) if main else F3 - 20 + 7 * abs(a - .5) if (i, j) == (0, 1) else cm.FAR_; X = (p.x, p.y, -99.0, f0); z0 = .26 if main else .16; h = 5.9; H += [(p.x, p.y, 4.1, 3.2, an, z0, z0 + h, *c, *X), (p.x, p.y, 4.5, 3.6, an, z0 + h, z0 + h + .25, *r, *X), (p.x, p.y, 4.4, 3.4, an, z0 + 2.75, z0 + 2.95, *r, *X), (p.x + 1.6 * math.cos(an), p.y + 1.6 * math.sin(an), 1.4, 1.4, an, z0 + h + .25, z0 + h + 2.2, *c, *X)]
            p = Q(i + .5, j + .835); an = ang2(i + .5, j + .85); f0 = F3 - 5 if main else F3 - 16 if (i, j) == (0, 1) else cm.FAR_; X = (p.x, p.y, -99.0, f0); H += [(p.x, p.y, 8.0, 3.6, an, .2, 3.3, *W1[0], *X), (p.x, p.y, 8.3, 3.9, an, 3.3, 3.55, *W2[0], *X), (p.x, p.y + .8, 7.6, 2.4, an, 3.55, 5.6, *W1[1], *X)]
            for t in range(15): e = TAU * t / 15 + q.uniform(-.1, .1); a, b = .5 + .215 * math.cos(e) * q.uniform(.86, 1.02), .47 + .185 * math.sin(e) * q.uniform(.86, 1.02); p = Q(i + a, j + b); TR.append((p.x, p.y, q.uniform(.55, .82), q.randrange(3), (F1 - 3 + t) if main else F3 - 18 if (i, j) == (0, 1) else cm.FAR_))
            for a, b in ((.075, .075), (.925, .08), (.075, .92), (.925, .92), (.31, .215), (.5, .215), (.69, .215), (.196, .745), (.804, .745), (.21, .415), (.79, .41), (.21, .59), (.79, .59)): p = Q(i + a, j + b); TR.append((p.x, p.y, q.uniform(.42, .60), q.randrange(3), (F2 + 4) if main else F3 - 18 if (i, j) == (0, 1) else cm.FAR_))
    k.build('Lawns of the model', AROUND); cm.boxes('Petrol houses', H, AROUND, 'house'); PT = bpy.data.collections.new('Petrol trees'); PROTO.children.link(PT); [tree_mesh(f'Petrol tree {i}', PT, 60 + i, 8.6, 3.9, 700, 1.0, S('#1A5F6C'), S('#3C98A2')) for i in range(3)]; TR = np.array(TR); o = mesh_points('Petrol trees', np.c_[TR[:, :2], np.full(len(TR), .2)], AROUND, {'t0': np.full(len(TR), -99.0), 't1': TR[:, 4], 'rz': [q.uniform(0, TAU) for _ in TR], 'pick': TR[:, 3], 'size': TR[:, 2]}); modifier(o, cm.forest(PT), 'Forest'); cm.forest(PT).wind.default_value = 0.0
    for ax, n in (('u', range(-4, 3)), ('v', range(-2, 4))):    # the curving roads of the plan, resting
        for i in n: t = np.linspace(-2, 3, 160) if ax == 'u' else np.linspace(-4, 2, 160); P = [Q(i, x, -.03) if ax == 'u' else Q(x, i, -.03) for x in t]; L = np.array([(p.x, p.y) for p in P]); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; N = np.stack([-d[:, 1], d[:, 0]], 1); V = np.stack([np.c_[L + N * .30, np.full(160, -.03)], np.c_[L - N * .30, np.full(160, -.03)]], 1).reshape(-1, 3); mesh_from('Resting road', V, grid_faces(160, 2), AROUND, 'ribdim', shade=False)
def ang2(a, b): d = Q(a + .02, b) - Q(a - .02, b); return math.atan2(d.y, d.x)
F1, F2, F3, F4 = 806, 850, 888, 930; petrol_city()
def ell(ra, rb, n=80, ca=.5, cb=.47): return [Q(ca + ra * math.cos(t) * (abs(math.cos(t)) ** -.25 if abs(math.cos(t)) > .01 else 1), cb + rb * math.sin(t) * (abs(math.sin(t)) ** -.25 if abs(math.sin(t)) > .01 else 1)) for t in [-TAU * i / n for i in range(n)]]
def group(name, home, at, f0): e = empty(name, home, at); lib.pop(e, f0, 16); return e
# lane between the houses and the green
k = Mesh(); A, B_ = ell(.245, .215), ell(.225, .193); n = len(A); k.v = [(p.x, p.y, .275) for p in A] + [(p.x, p.y, .275) for p in B_]; k.f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; k.m = ['path'] * n; k.build('Garden lane', BASE); plate('The green', ell(.222, .190), .2, .30, 'lawnB', GREEN)

# ================================================================== 1. the green: a cricket game, trees, a charpai  (frame 810)
c = Q(.5, .47); k = Mesh(); an = ang(.5, .47); r = Matrix.Rotation(an, 3, 'Z'); W = lambda x, y, z=.30: tuple(c + r @ Vector((x, y, z)))
k.v = [W(x, y, .315) for x, y in ((-5.4, -.9), (5.4, -.9), (5.4, .9), (-5.4, .9))]; k.f = [(0, 1, 2, 3)]; k.m = ['pitch']; k.build('Pitch', GREEN); g_ = group('Cricket', GREEN, tuple(c), F1 + 6); k = Mesh(); off = lambda x, y, z=.30: tuple((r @ Vector((x, y, 0))) + Vector((0, 0, z)))
person(k, off(4.3, .55), an + math.pi, '#F4F0E6', '#F4F0E6', pose='bat', h=1.9, seed=1, head='#D9473A'); person(k, off(-5.0, -.35), an, '#2F8FB3', '#EDE4D0', pose='bowl', h=1.9, seed=2); person(k, off(1.2, 5.0), an - 1.9, '#F2B21E', '#3B4A5A', pose='run', h=1.7, seed=3); person(k, off(-2.2, -5.2), an + 1.4, '#D9473A', '#F0E7D4', pose='stand', h=1.7, seed=4); person(k, off(6.6, .4), an + math.pi, '#43A06B', '#2F3B48', pose='sit', h=1.75, seed=5); person(k, off(8.8, 4.6), an - 2.4, '#8E5BB5', '#EDE4D0', pose='walk', h=1.65, seed=6)
for x in (5.2, -5.6): [k.tube([Vector(off(x, y)), Vector(off(x, y, 1.05))], [.035, .035], 8, 'wood', S('#E3B469')) for y in (-.14, 0, .14)]
k.ball(off(.6, .2, 1.5), .11, 'cloth', 10, 7, S('#C8281C')); o = k.build('Players', GREEN, shade=True); o.parent = g_
NB, NL, NF, FA = amaltas.kinds(PROTO); AM = [amaltas.tree(f'Amaltas {i}', PROTO, 11 + i, NB, NL, 1.3) for i in range(3)]; GR = bpy.data.collections.new('Green trees'); PROTO.children.link(GR); G = [('#2F6B2B', '#7DB24A'), ('#285E2A', '#69A344'), ('#3A7A31', '#96C255')]; GT = [tree_mesh(f'Green tree {i}', GR, 20 + i, (8.5, 9.5, 7.6)[i], (3.9, 4.3, 3.6)[i], 2400, .60, S(a), S(b_)) for i, (a, b_) in enumerate(G)]
SH = bpy.data.collections.new('Shrubs'); PROTO.children.link(SH); SB = [shrub_mesh(f'Shrub {i}', SH, 80 + i, 420, S(a), S(b_)) for i, (a, b_) in enumerate((('#2F6B2B', '#7DB24A'), ('#C22F6B', '#F07FB0'), ('#D9A300', '#FFD93B')))]
def plant(kind, a, b, s, f0, home=GREEN, z=.28):
    e = group(f'Tree {a:.2f} {b:.2f}', home, tuple(Q(a, b, z)), f0); e.rotation_euler = (0, 0, rnd.uniform(0, TAU))
    for o in (AM[kind - 10] if kind >= 10 else [SB[kind - 5]] if kind >= 5 else [GT[kind]]): q = o.copy(); q.parent = e; q.scale = (s,) * 3; home.objects.link(q)
for i, (kd, a, b, s) in enumerate(((10, .315, .355, .95), (11, .69, .36, 1.0), (12, .325, .60, .9), (10, .68, .60, .95), (0, .39, .315, .72), (1, .50, .305, .75), (2, .61, .315, .72), (1, .30, .47, .62), (0, .705, .48, .62))): plant(kd, a, b, s, F1 + 2 * i)
for i in range(16): t = TAU * i / 16 + .1; plant(5 + (i % 3), .5 + .213 * math.cos(t), .47 + .182 * math.sin(t), .85, F1 + i)
g_ = group('Charpai', GREEN, tuple(Q(.345, .625, .3)), F1 + 14); k = Mesh(); [k.box((x - .05, y - .05, 0), (x + .05, y + .05, .55), 'woodd') for x in (-1, 1) for y in (-.5, .5)]; k.box((-1.05, -.55, .42), (1.05, .55, .50), 'awnB'); [k.box((-1.05, y - .04, .44), (1.05, y + .04, .52), 'woodd') for y in (-.55, .55)]; o = k.build('Charpai', GREEN); o.parent = g_; k = Mesh(); person(k, (.2, -.1, -.02), -1.5, '#F4F0E6', '#F4F0E6', pose='sit', h=1.75, head='#0E7F86', seed=9); person(k, (1.9, -.9, 0), 2.4, '#D9473A', '#D9473A', pose='stand', h=1.6, skirt='#D9473A', seed=11); o = k.build('Elders', GREEN, shade=True); o.parent = g_

# ================================================================== 2. homes round the green  (frame 852)
def cottage(name, seed):                                          # 8 x 6.4 m, two floors, flat roof with a terrace; front towards -y
    q = random.Random(seed); k = Mesh(); wall = ('brick', 'cream', 'brick', 'sandp', 'brick', 'rose')[seed % 6]; tr = 'cream' if wall != 'cream' else 'slab'; X, D, H = 4.0, 6.2, 2.9; k.box((-X - .25, -.9, 0), (X + .25, D + .2, .25), 'slab')
    for f in range(2):
        z = .25 + f * H; back = 1.7 if f == 0 else 0.0; side = q.choice((-1, 1)); xa, xb = (-X, -.4) if side > 0 else (.4, X); k.box((-X, 0 if f else 1.6, z), (X, D, z + H - .18), wall); (k.box((min(xa, xb), 0, z), (max(xa, xb), 1.7, z + H - .18), wall) if f == 0 else None); k.box((-X - .45, -.95 + .35 * f, z + H - .18), (X + .45, D + .25, z + H), 'slab')
        ox0, ox1 = (-.4, X) if side > 0 else (-X, .4)
        if f == 0:
            for x in (ox0 + .12 if side > 0 else ox0, ox1 - .22): k.box((x, -.6, z), (x + .22, -.38, z + H - .18), tr)
            dx = (ox0 + ox1) / 2; k.box((dx - .5, 1.52, z), (dx + .5, 1.62, z + 2.1), 'teal' if seed % 2 else 'woodd'); k.box((dx + .85, 1.54, z + .8), (dx + 1.6, 1.62, z + 1.9), 'glassw'); wx = (xa + xb) / 2; W_ = [(wx, 0.0)]
        else: W_ = [(-X * .52, 0.0), (X * .52, 0.0)]
        for wx, y in W_: k.box((wx - .95, y - .07, z + .75), (wx + .95, y + .02, z + 2.05), tr); k.box((wx - .82, y - .10, z + .88), (wx + .82, y - .05, z + 1.92), 'glassw'); [k.box((wx + o_ - .035, y - .14, z + .8), (wx + o_ + .035, y - .06, z + 2.0), tr) for o_ in (-.86, -.29, .29, .86)]; k.box((wx - 1.15, y - .60, z + 2.12), (wx + 1.15, y + .02, z + 2.22), 'slab')
        for sx in (-1, 1): k.box((sx * X - .04 * (sx < 0) - .02, 2.2, z + .85), (sx * X + .05 * (sx > 0) + .02, 4.0, z + 1.95), 'glassw')
    z = .25 + 2 * H; [k.box(p, r_, tr) for p, r_ in (((-X - .1, -.12, z), (X + .1, .02, z + .7)), ((-X - .1, D, z), (X + .1, D + .14, z + .7)), ((-X - .1, -.1, z), (-X + .04, D, z + .7)), ((X - .04, -.1, z), (X + .1, D, z + .7)))]; sx = q.choice((-1, 1)); k.box((sx * 2.2 - 1.2, 3.4, z), (sx * 2.2 + 1.2, D - .1, z + 2.1), wall); k.box((sx * 2.2 - 1.45, 3.15, z + 2.1), (sx * 2.2 + 1.45, D + .1, z + 2.22), 'slab'); k.box((sx * 2.2 - .4, 3.33, z), (sx * 2.2 + .4, 3.42, z + 1.8), 'teal'); o = k.build(name, PROTO, .02); k = Mesh(); k.lathe([(.55, 0), (.56, .8), (.4, 1.0), (.14, 1.1), (.02, 1.11)], 18, 'tankb', (-sx * 2.6, 4.8, z)); 
    if q.random() < .75:                                          # washing on the roof
        y0 = 1.4; k.tube([Vector((-3.2, y0, z)), Vector((-3.2, y0, z + 1.75))], [.03, .03], 6, 'woodd'); k.tube([Vector((3.2, y0, z)), Vector((3.2, y0, z + 1.75))], [.03, .03], 6, 'woodd'); k.tube([Vector((-3.2, y0, z + 1.7)), Vector((0, y0, z + 1.58)), Vector((3.2, y0, z + 1.7))], [.012] * 3, 4, 'woodd'); t = Mesh(); x = -2.8
        while x < 2.6: w = q.uniform(.5, .95); h = q.uniform(.6, 1.1); c_ = S(q.choice(('#E94F37', '#F6AE2D', '#2A9D8F', '#FBF5E8', '#3D6FB0', '#E77AA6'))); rows = [[(x + w * i / 6, y0 + .07 * math.sin(i * 1.5 + j) * j / 3, z + 1.62 - h * j / 4) for i in range(7)] for j in range(5)]; t.grid(rows, 'clothes', [tuple(c_)] * 35); x += w + q.uniform(.1, .3)
        t.build(name + ' washing', PROTO, shade=True)
    k.build(name + ' tank', PROTO, shade=True); return [x for x in PROTO.objects if x.name.startswith(name)]
CO = [cottage(f'Cottage {i} ', i) for i in range(6)]; SP = []
for i, a in enumerate(np.linspace(.135, .865, 7)): SP.append((a, .135, math.pi)); 
for a in (.135, .257, .743, .865): SP.append((a, .845, 0.0))
for b in (.325, .50, .675): SP.append((.128, b, math.pi / 2 * -1)); SP.append((.872, b, math.pi / 2))
for i, (a, b, t) in enumerate(SP):
    out_ = {math.pi: 0.0, 0.0: math.pi, -math.pi / 2: math.pi / 2, math.pi / 2: -math.pi / 2}[t]; e = group(f'Home {i + 1}', HOMES, tuple(Q(a, b, .26)), F2 + int(3.0 * abs(math.atan2(b - .5, a - .5) + 1.5))); e.rotation_euler = (0, 0, ang(a, b) + {0.0: math.pi, math.pi: 0.0}.get(t, 0) + (math.pi / 2 if t > 0 and t < 3 else -math.pi / 2 if t < 0 else 0))
    for o in CO[(i * 5 + 1) % 6]: q = o.copy(); q.parent = e; q.location = (0, -3.0, 0); HOMES.objects.link(q)
for i, (a, b, s) in enumerate(((.075, .075, .55), (.925, .08, .55), (.195, .22, .42), (.805, .22, .42), (.21, .415, .40), (.79, .41, .40), (.21, .59, .40), (.79, .59, .40), (.075, .92, .5), (.925, .92, .5), (.31, .215, .40), (.44, .215, .38), (.56, .215, .40), (.69, .215, .40), (.196, .745, .45), (.804, .745, .45), (.075, .41, .42), (.925, .41, .42), (.075, .59, .42), (.925, .59, .42))): plant(i % 3, a, b, s, F2 + 6 + i, HOMES)

# ================================================================== 3. its own market  (frame 888)
mk = group('Market', MARKET, tuple(Q(.5, .835, .26)), F3); mk.rotation_euler = (0, 0, ang(.5, .85)); k = Mesh(); BAY, N = 3.1, 5; W2 = BAY * N / 2; q = random.Random(12); k.box((-W2 - .4, -4.4, 0), (W2 + .4, 4.4, .18), 'path')
for i in range(N + 1): x = -W2 + i * BAY; k.box((x - .13, -.9, .18), (x + .13, -.64, 3.1), 'cream'); k.box((x - .08, .9, .18), (x + .08, 4.2, 3.2), 'cream')
k.box((-W2 - .3, -1.1, 3.1), (W2 + .3, 4.3, 3.35), 'slab'); k.box((-W2 - .3, -1.12, 3.35), (W2 + .3, -.95, 4.0), 'cream'); k.box((-W2, 4.0, .18), (W2, 4.2, 3.2), 'brick'); k.box((-W2 - .1, 1.2, 3.35), (W2 + .1, 4.2, 5.6), 'brick'); k.box((-W2 - .4, .9, 5.6), (W2 + .4, 4.4, 5.8), 'slab')
for i in range(N):
    a, b_ = -W2 + i * BAY + .12, -W2 + (i + 1) * BAY - .12; k.box((a, 2.6, .18), (b_, 2.7, 3.1), 'sandp'); k.box((a + .5, 1.10, 4.0), (b_ - .5, 1.22, 5.1), 'glassw'); k.box((a + .35, .75, 5.12), (b_ - .35, 1.25, 5.22), 'slab')
    for s in range(3): z = .7 + s * .72; k.box((a + .15, 2.15, z), (b_ - .15, 2.6, z + .06), 'woodd'); [k.box((a + .22 + j * .33, 2.2, z + .06), (a + .22 + j * .33 + q.uniform(.16, .28), 2.5, z + .06 + q.uniform(.18, .48)), q.choice(('awnA', 'teal', 'awnB', 'sandp', 'rose'))) for j in range(7)]
    k.box((a + .1, .4, .18), (b_ - .1, .8, 1.05), 'woodd')
    for j in range(8): x0, x1 = lerp(a, b_, j / 8), lerp(a, b_, (j + 1) / 8); m = 'awnA' if j % 2 else 'awnB'; i0 = len(k.v); k.v += [(x0, -.95, 3.05), (x1, -.95, 3.05), (x1, -2.5, 2.45), (x0, -2.5, 2.45), (x1, -2.52, 2.2), (x0, -2.52, 2.2)]; k.f += [(i0, i0 + 3, i0 + 2, i0 + 1), (i0 + 3, i0 + 5, i0 + 4, i0 + 2)]; k.m += [m] * 2
o = k.build('Shops', MARKET, .015); o.parent = mk; M['signp'] = mat('Sign board', S('#0F4A57'), .5, coat=.3); k = Mesh(); k.box((-4.4, -1.24, 3.42), (4.4, -1.12, 4.52), 'signp'); o = k.build('Sign board', MARKET, .02); o.parent = mk; cu = bpy.data.curves.new('Sign', 'FONT'); cu.body = 'APNI MARKET'; cu.size = .98; cu.extrude = .05; cu.bevel_depth = .008; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(FT, check_existing=True); cu.materials.append(M['ribbon']); o = bpy.data.objects.new('Sign', cu); MARKET.objects.link(o); o.parent = mk; o.location = (0, -1.30, 3.97); o.rotation_euler = (math.pi / 2, 0, 0); k = Mesh(); fr = {'orange': ('#F58A1F', .115), 'apple': ('#C9302C', .10), 'lime': ('#9CC43B', .09), 'brinjal': ('#4B2A5E', .10), 'mango': ('#F6BE2C', .11)}
for i, (x, kd) in enumerate(((-6.4, 'orange'), (-5.2, 'apple'), (-3.2, 'lime'), (-2.0, 'orange'), (-.2, 'mango'), (1.0, 'orange'), (2.9, 'brinjal'), (4.1, 'apple'), (5.9, 'mango'), (7.0, 'orange'))):
    for r_, (y, z) in enumerate(((-1.75, .34), (-1.25, .72))): cr = Mesh(); [k.box(p, r2, 'crate') for p, r2 in (((x - .52, y - .24, z), (x + .52, y - .20, z + .30)), ((x - .52, y + .20, z), (x + .52, y + .24, z + .30)), ((x - .52, y - .24, z), (x - .48, y + .24, z + .30)), ((x + .48, y - .24, z), (x + .52, y + .24, z + .30)), ((x - .5, y - .22, z), (x + .5, y + .22, z + .05)))]; k.box((x - .5, y - .2, .18), (x + .5, y + .2, z), 'woodd')
k.c = []; o = k.build('Crates', MARKET, .008); o.parent = mk; k = Mesh()
for i, (x, kd) in enumerate(((-6.4, 'orange'), (-5.2, 'apple'), (-3.2, 'lime'), (-2.0, 'orange'), (-.2, 'mango'), (1.0, 'orange'), (2.9, 'brinjal'), (4.1, 'apple'), (5.9, 'mango'), (7.0, 'orange'))):
    h, r0 = fr[kd]
    for y, z in ((-1.75, .34), (-1.25, .72)):
        for lay in range(3):
            for u in range(5 - lay):
                for w in range(2 if lay < 2 else 1): k.ball((x - .40 + lay * .10 + u * .20 + q.uniform(-.015, .015), y - .10 + w * .20 + (.1 if lay == 2 else 0), z + .14 + lay * .15), r0, 'fruit', 10, 7, S(h) * q.uniform(.85, 1.12))
o = k.build('Fruit', MARKET, shade=True); o.parent = mk; k = Mesh()
for x, y, rz, top, bot, pose, hd, sk, h in ((-5.6, -3.2, 1.5, '#1E8C93', '#1E8C93', 'stand', None, '#1E8C93', 1.72), (-4.4, -3.4, 2.0, '#F6AE2D', '#F0E7D4', 'stand', None, None, 1.35), (-1.6, -3.0, 1.3, '#F4F0E6', '#F4F0E6', 'stand', '#D9473A', None, 1.85), (.7, -3.5, .2, '#C23A6B', '#C23A6B', 'walk', None, '#C23A6B', 1.72), (3.4, -3.0, 1.6, '#3D6FB0', '#EDE4D0', 'stand', None, None, 1.8), (5.6, -3.3, 2.6, '#F4F0E6', '#8A6A4A', 'walk', '#0E7F86', None, 1.85), (-6.0, .1, -1.57, '#E94F37', '#EDE4D0', 'stand', None, None, 1.75), (-.4, .1, -1.57, '#F4F0E6', '#F4F0E6', 'stand', '#F0A81C', None, 1.8), (4.6, .1, -1.57, '#43A06B', '#EDE4D0', 'stand', None, None, 1.75)): person(k, (x, y, .18), rz, top, bot, pose=pose, head=hd, skirt=sk, h=h, seed=int(x * 10) % 97)
o = k.build('People at the market', MARKET, shade=True); o.parent = mk
rt, pose = people.rider(MARKET, '#F0A81C', '#BFD8DA', '#C23A28'); a_ = ang(.20, 1.02)
for f in range(748, 979): u = (f - 748) / 230; aa = lerp(-.02, .74, u); pose(f, tuple(Q(aa, 1.012, .02)), ang(max(aa, .03), 1.0), aa * 66, .03)

# ================================================================== the word: big letters on the front edge of the tile
WV = 1.17                                                        # on the lawn of the front neighbour, whose houses have sunk (frames 868-888); straight to the camera of frame 960
def front(s): r_ = basis(11, 45)[0]; p = Q(.5, WV); return Vector((p.x, p.y, 0)) + r_ * s + Vector((0, 0, 3.4)), math.radians(11)
M['goldl'] = mat('Gold letters', S('#FFC72E'), .28, metal=.4, emit=.35, coat=.3); LT = lib.letters('SUPERBLOCK', WORD, FT, 10.4, 'goldl', front, 'Word')
for i, o in enumerate(LT): o.data.extrude = .60; o.data.bevel_depth = .10; o.data.bevel_resolution = 3; o.rotation_euler.x = math.radians(58); lib.pop(o, F4 + 2 * i, 14)
LIFT = empty('The tile', BASE)
for o in list(BASE.objects) + list(GREEN.objects) + list(HOMES.objects) + list(MARKET.objects):
    if o.parent is None and o is not LIFT: o.parent = LIFT
for f in range(750, 979): u = lib.settle((f - 786) / 22); LIFT.location.z = -.02 + 2.6 * u; LIFT.keyframe_insert('location', frame=f)

# ================================================================== camera and light
wide = lambda w, h: w / (2 * math.tan(math.radians(h) / 2)); mq = Q(.5, .895, 4.6)
KY = [(750, (0, 6, 0), wide(150, 26), -30, 66), (800, (0, 1, 2), wide(64, 26), -24, 50), (846, (0, 0, 3), wide(56, 26), -14, 45), (882, (0, -1, 4), wide(64, 26), -5, 42), (904, tuple(mq), wide(17.5, 26), 5, 17), (922, tuple(mq + Vector((1.0, 0, 0))), wide(16, 26), 9, 15), (946, (.6, -11.5, 3), wide(73, 26), 9, 46), (978, (.6, -11.5, 3), wide(69.5, 26), 13, 44)]; X = [k_[0] for k_ in KY]; fn = [pchip(X, v) for v in ([k_[1][0] for k_ in KY], [k_[1][1] for k_ in KY], [k_[1][2] for k_ in KY], [math.log(k_[2]) for k_ in KY], [k_[3] for k_ in KY], [k_[4] for k_ in KY])]
bake('Camera S', S_, BASE, lambda f: ((fn[0](f), fn[1](f), fn[2](f)), math.exp(fn[3](f)), fn[4](f), fn[5](f), 26.0, None), 750, 978, clip=(.2, 3000)); S_['blur'] = '886-944'
for f in (806, 846, 886, 914, 960): print(f, {n: [int(v) for v in pixel('Camera S', f, p)] for n, p in {'left': Q(0, 1), 'right': Q(1, 1), 'back left': Q(0, 0), 'back right': Q(1, 0), 'base': Q(.5, 1.045, -4.6), 'market': Q(.5, .84, 3), 'word left': front(-28)[0] - Vector((0, 0, 3.4)), 'word right': front(28)[0] - Vector((0, 0, 3.4)), 'word top': front(0)[0] + Vector((0, 0, 3.2)), 'front edge': Q(.5, 1.045, 2.6)}.items()})
S_.world = sky('Petrol room', '#2A7684', '#175463', '#0D3C48', '#FFE2A8', (-.6, .5, .5), 3, .25, .0, 1.0, '#0A2E38'); light('Warm key', S_, 'SUN', (-52, -30, 60), (0, 0, 0), 4.3, colour='#FFEBCB', angle=1.2); light('Cool fill', S_, 'SUN', (40, -60, 50), (0, 0, 0), 1.0, colour='#B5E4EA', angle=30, glossy=False)
finish([S_], 'block.blend', exposure=.3)
