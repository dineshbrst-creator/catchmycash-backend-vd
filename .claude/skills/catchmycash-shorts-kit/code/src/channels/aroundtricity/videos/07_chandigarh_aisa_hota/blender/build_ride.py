"""H2, the imagined curved road at street level (reel frames 152-240): a cyclist under blooming Amaltas trees, the gold line bends with the road, the hills ahead.
blender -b --python build_ride.py   ->  ride.blend      An imagined street ("Kalpana"), metres, +y = into the picture."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts, people, amaltas
from lib import mat, M, srgb, lerp, clamp, smooth, Mesh, TAU, brickify, empty, points
from kit import *
from parts import *
K_ = lib.start(30, 150, 240); K_.name = 'K Kalpana ride'; rnd = random.Random(4); rg = np.random.default_rng(4)
col = lambda n: (lambda c: (K_.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); STREET, TREES, HOUSES, FARL, RIDER = col('Street'), col('Trees'), col('Houses'), col('Far land'), col('Rider'); PROTO = bpy.data.collections.new('Prototypes')
CURV = 1 / 92.0                                                  # the bend: radius 92 m, to the left
def P(s, d=0.0, z=0.0):
    if s < 0: return Vector((-d, s, z))
    a = CURV * s; return Vector(((math.cos(a) - 1) / CURV - d * math.cos(a), math.sin(a) / CURV - d * math.sin(a), z))
A_ = lambda s: math.pi / 2 + CURV * max(s, 0)                     # direction of the road

# ================================================================== materials
haze_group(); M.update({'asphalt': mat('Asphalt', S('#5A5B5F'), .88, .20, 1.6, .25, detail=10), 'kerb': mat('Kerb stone', S('#CFC6B2'), .85, .12, 3.0, .2), 'pave': mat('Paving', S('#C7B08C'), .9), 'grassb': mat('Lawn', S('#5B9340'), .95, .3, 1.2, .3, detail=9), 'white': mat('Road paint', S('#F4F0E4'), .7, .1, 6.0), 'blade': mat('Grass blades', (1, 1, 1), .6, attr=True, translucent=.35),
    'petal': mat('Amaltas petals', (1, 1, 1), .55, attr=True, translucent=.42), 'leafA': mat('Amaltas leaves', (1, 1, 1), .5, .1, 6.0, attr=True, translucent=.36), 'barkA': mat('Amaltas bark', S('#8A7256'), .92, .4, 7.0, .7), 'bark': mat('Bark', (1, 1, 1), .92, .3, 6.0, .6, attr=True),
    'brick': mat('Brick', S('#A6492F'), .9), 'cream': mat('Cream plaster', S('#EFE5CF'), .85, .10, 1.0), 'slab': mat('Concrete', S('#C9C1B0'), .85, .14, 1.4, .1), 'glassw': mat('Window', S('#20343C'), .08), 'woodd': mat('Teak', S('#7A4A2A'), .5, .2, 5.0), 'darkin': mat('Shade inside', S('#2A2622'), .9), 'far': mat('Hill forest', (1, 1, 1), .95, .25, .006, attr=True, detail=8), 'landf': mat('Gardens', S('#5F9343'), .95, .3, .05, detail=8)})
brickify(M['brick'], S('#A8492E'), S('#C26A45'), S('#CDBFA8'), 6.4, True); brickify(M['pave'], S('#C9B390'), S('#B89E78'), S('#A8926F'), 2.6); M['leaf'] = leaf_material(); people.materials(M, mat); [hazed(M[k]) for k in ('far', 'landf', 'leaf', 'bark', 'brick', 'cream', 'slab', 'grassb', 'petal', 'leafA')]
rib, g, b, o = node_mat('Gold line'); em = g.n('ShaderNodeEmission', {0: (*srgb('#FFC21A'), 1), 1: 1.15}); g.L.new(em.outputs[0], o.inputs['Surface']); M['ribbon'] = rib

# ================================================================== the street, swept along the bend
def sweep(name, prof, m, s0=-14, s1=150, ds=.8, c=STREET, shade=False):  # prof: (d, z) from left to right
    ss = np.arange(s0, s1 + ds, ds); V = [tuple(P(s, d, z)) for s in ss for d, z in prof]; mesh_from(name, V, grid_faces(len(ss), len(prof)), c, m, shade=shade)
sweep('Road', [(3.6, 0), (0, .02), (-3.6, 0)], 'asphalt'); sweep('Gold line', [(.085, .026), (-.085, .026)], 'ribbon')
for s in (1, -1):
    q = lambda pr: [(s * d, z) for d, z in (pr if s < 0 else pr)][::1 if s < 0 else -1]
    sweep('Edge line', q([(3.28, .006), (3.40, .006)]), 'white'); sweep('Kerb', q([(3.58, -.02), (3.60, .13), (3.62, .15), (3.82, .15), (3.84, .10)]), 'kerb'); sweep('Verge', q([(3.82, .11), (5.5, .15), (7.2, .11)]), 'grassb'); sweep('Footpath', q([(7.18, .05), (7.2, .14), (9.1, .14), (9.12, .05)]), 'pave'); sweep('Garden strip', q([(9.1, .10), (12, .12), (46, .12)]), 'grassb', ds=2.0)
    for a, b_ in ((-14, 12.5), (16.5, 33.5), (37.5, 55), (59, 78), (82, 104), (108, 140)): sweep('Garden wall', q([(9.70, 0), (9.70, .92), (9.94, .92), (9.94, 0)]), 'brick', a, b_, .5); sweep('Coping', q([(9.63, .92), (9.63, 1.0), (10.01, 1.0), (10.01, .92)]), 'slab', a, b_, .5)
k = Mesh()
for s in (1, -1):
    for a in (12.5, 16.5, 33.5, 37.5, 55, 59, 78, 82, 104, 108):
        p = P(a, s * 9.82); r = Matrix.Rotation(A_(a), 3, 'Z'); i = len(k.v); k.box((-.24, -.24, 0), (.24, .24, 1.45), 'slab'); k.box((-.30, -.30, 1.45), (.30, .30, 1.55), 'slab'); k.v[i:] = [tuple(p + r @ Vector(v)) for v in k.v[i:]]
k.build('Gate posts', STREET, .012)

# ================================================================== houses of brick and concrete, my own plain design
def house(name, seed, floors=2):
    q = random.Random(seed); k = Mesh(); B, n = 3.9, 4; W = B * n; X0 = -W / 2; D, H = 9.5, 3.25; ver = q.randrange(n); jl = q.choice([i for i in range(n) if i != ver]); wall = 'brick' if seed % 3 else 'cream'
    k.box((X0 - .5, -1.6, 0), (X0 + W + .5, D, .32), 'slab')
    for f in range(floors):
        z = .32 + f * H; k.box((X0, 2.5, z), (X0 + W, D, z + H - .2), wall); k.box((X0 - .35, -1.0 - .25 * f, z + H - .2), (X0 + W + .35, D + .3, z + H), 'slab')
        for i in range(n + 1): x = X0 + i * B; k.box((x - .11, -.25, z), (x + .11, 2.6, z + H - .2), 'cream')
        for i in range(n):
            a, b_ = X0 + i * B + .11, X0 + (i + 1) * B - .11; kind = 'open' if (i == ver and f == 0) or (f == 1 and i == (ver + 2) % n) else 'jaali' if i == jl and f == floors - 1 else 'win'
            if kind == 'open':
                k.box((a, 2.40, z), (b_, 2.5, z + H - .2), 'darkin'); k.box((a + .35, 2.33, z), (a + 1.35, 2.42, z + 2.25), 'woodd'); k.box((a + 1.75, 2.34, z + .8), (b_ - .3, 2.42, z + 2.2), 'glassw'); (k.box((a, -.15, z), (b_, -.05, z + .85), 'cream') if f else None)
            elif kind == 'jaali':
                k.box((a, .6, z), (b_, .7, z + H - .2), 'darkin'); N, R_ = 9, 7; w, h = (b_ - a) / N, (H - .2) / R_
                for u in range(N + 1): k.box((a + u * w - .035, .0, z), (a + u * w + .035, .28, z + H - .2), 'cream')
                for v in range(R_ + 1): k.box((a, .0, z + v * h - .035), (b_, .28, z + v * h + .035), 'cream')
            else:
                k.box((a, .1, z), (b_, .3, z + .95), wall); k.box((a, .1, z + 2.35), (b_, .3, z + H - .2), wall); k.box((a, .1, z + .95), (a + .55, .3, z + 2.35), wall); k.box((b_ - .55, .1, z + .95), (b_, .3, z + 2.35), wall); k.box((a + .55, .22, z + .95), (b_ - .55, .27, z + 2.35), 'glassw'); x0, x1 = a + .55, b_ - .55
                for x in (x0, (x0 + x1) / 2 - .03, x1 - .06): k.box((x, .12, z + .95), (x + .06, .22, z + 2.35), 'cream')
                for zz in (.95, 1.78, 2.29): k.box((x0, .12, z + zz), (x1, .22, z + zz + .06), 'cream')
                k.box((a + .35, -.55, z + 2.42), (b_ - .35, .12, z + 2.52), 'slab')
    z = .32 + floors * H; [k.box(p, r, 'cream') for p, r in (((X0 - .2, -.9, z), (X0 + W + .2, -.75, z + .55)), ((X0 - .2, D, z), (X0 + W + .2, D + .15, z + .55)), ((X0 - .2, -.9, z), (X0 - .05, D, z + .55)), ((X0 + W + .05, -.9, z), (X0 + W + .2, D, z + .55)))]; x = q.uniform(X0 + 3, X0 + W - 3); k.box((x - 1.5, 4.5, z), (x + 1.5, 7.8, z + 2.3), wall); k.box((x - 1.8, 4.2, z + 2.3), (x + 1.8, 8.1, z + 2.42), 'slab'); return k.build(name, HOUSES, .012)
for i, (s, side, off) in enumerate(((8, 1, 17), (27, 1, 18), (46, 1, 17.5), (66, 1, 18), (4, -1, 17.5), (24, -1, 18.5), (45, -1, 17.5), (67, -1, 18), (90, -1, 17), (112, -1, 18), (92, 1, 18))):
    o = house(f'House {i + 1}', i + 1); o.location = P(s, side * off); o.rotation_euler = (0, 0, A_(s) + (0 if side > 0 else math.pi))

# ================================================================== trees, hedges, grass, petals
NB, NL, NF, FA = amaltas.kinds(PROTO); TREE = [amaltas.tree(f'Amaltas {i}', PROTO, 11 + i, NB, NL, 1.25) for i in range(4)]
for side in (1, -1):
    s, i = -9.0 + (2.5 if side < 0 else 0), 0
    while s < 128: amaltas.place(TREE[rnd.randrange(4)], TREES, P(s, side * (5.45 + rnd.uniform(-.25, .25)), .1), rnd.uniform(0, TAU), rnd.uniform(1.02, 1.22), f'Amaltas {side} {i}'); s += rnd.uniform(6.2, 7.6); i += 1
GR = bpy.data.collections.new('Green trees'); PROTO.children.link(GR); G = [('#2A5223', '#5F9640'), ('#24491F', '#4F8436'), ('#33602A', '#76A748'), ('#2D5829', '#69993F')]; [tree_mesh(f'Green tree {i}', GR, 20 + i, (10.5, 12, 9, 11)[i], (4.6, 5.0, 4.2, 4.8)[i], 2600, .62, S(a), S(b_)) for i, (a, b_) in enumerate(G)]
SH = bpy.data.collections.new('Shrubs'); PROTO.children.link(SH); [shrub_mesh(f'Shrub {i}', SH, 80 + i, 420, S(a), S(b_), fl) for i, (a, b_, fl) in enumerate((('#2A5223', '#5F9640', 0), ('#33602A', '#76A748', 0), ('#C22F6B', '#F07FB0', 0), ('#DCD6C4', '#FFFFFF', 0)))]
def scat(name, coll_, P_, home): return points(name, P_, home, lib.scatter(name, coll_, 0.0))
L = [(tuple(P(s, sd * d, .08)), (0, 0, rnd.uniform(0, TAU)), rnd.uniform(.85, 1.3), rnd.random(), rnd.randrange(4)) for sd in (1, -1) for s, d in [(rnd.uniform(-5, 150), rnd.uniform(13.2, 15.2)) for _ in range(26)] + [(rnd.uniform(-10, 190), rnd.uniform(31, 80)) for _ in range(190)]]; scat('Garden trees', GR, L, TREES)
L = [(tuple(P(s, sd * (10.55 + rnd.uniform(-.1, .1)), .02)), (0, 0, rnd.uniform(0, TAU)), rnd.uniform(1.0, 1.35), rnd.random(), rnd.choice((0, 0, 1, 1, 0, 1, 2 if (int(s / 9) + sd) % 3 == 0 else 0))) for sd in (1, -1) for s in np.arange(-12, 128, .72) if not any(a - .3 < s < b_ + .3 for a, b_ in ((12.5, 16.5), (33.5, 37.5), (55, 59), (78, 82), (104, 108)))]; scat('Hedges', SH, L, TREES)
TU = bpy.data.collections.new('Tufts'); PROTO.children.link(TU)
for i in range(4):
    k = Mesh(); q = random.Random(90 + i)
    for j in range(16): an = q.uniform(0, TAU); le = q.uniform(.15, .55); d = Vector((math.cos(an) * le, math.sin(an) * le, 1)).normalized(); leaf(k, Vector((q.gauss(0, .035), q.gauss(0, .035), 0)), d, Vector((-math.sin(an), math.cos(an), .1)), q.uniform(.07, .15), 'grass', S('#3E7A2C') * q.uniform(.8, 1.2), S('#93C25A') * q.uniform(.85, 1.15), .5, 0, 'blade')
    k.build(f'Tuft {i}', TU)
L = []
for sd in (1, -1):
    for _ in range(26000): s = 60 * rnd.random() ** 1.5 + 4; d = rnd.uniform(3.9, 7.15) if rnd.random() < .8 else rnd.uniform(9.15, 9.65); L.append((tuple(P(s, sd * d, .13)), (rnd.gauss(0, .15), rnd.gauss(0, .15), rnd.uniform(0, TAU)), rnd.uniform(.6, 1.25), rnd.random(), rnd.randrange(4)))
points('Grass', L, STREET, lib.scatter('Grass', TU, .06))
L = []
for _ in range(30000):
    s = 75 * rnd.random() ** 1.3 + 3; sd = rnd.choice((1, -1)); u = rnd.random(); d = (3.58 - rnd.expovariate(1 / .42)) if u < .42 else rnd.uniform(-3.4, 3.4) if u < .52 else rnd.gauss(5.5, 1.0) if u < .88 else rnd.uniform(7.2, 9.1); z = .008 if abs(d) < 3.58 else .19 if d < 7.2 else .145
    if d < -3.5: continue
    L.append((tuple(P(s, sd * d, z + .02 * (1 - (abs(d) / 3.6)) * (abs(d) < 3.6))), (rnd.gauss(0, .5), rnd.gauss(0, .5), rnd.uniform(0, TAU)), rnd.uniform(.62, 1.05), rnd.random(), rnd.randrange(3)))
points('Fallen petals', L, STREET, NF); FQ = []
for i in range(420):
    s, d = rnd.uniform(9, 46), rnd.uniform(-6, 6); z = rnd.uniform(1.2, 6.5); FQ.append(dict(p=tuple(P(s, d, z)), v=(rnd.gauss(.25, .2), rnd.gauss(0, .2), -rnd.uniform(.45, .85)), t0=rnd.uniform(105, 235), life=z / .65, g=0.0, size=rnd.uniform(1.0, 1.7), pick=rnd.randrange(3), rot=(rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6)), spin=(rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-2, 2))))
fly('Falling petals', TREES, flying('Falling petals', FA), FQ)

# ================================================================== far land and hills
a, b_ = np.meshgrid(np.linspace(-1500, 1500, 60), np.linspace(-60, 3000, 60)); mesh_from('Land', np.stack([a, b_, 0 * a - .06], -1).reshape(-1, 3), grid_faces(60, 60), FARL, 'landf', shade=False)
L = [(tuple(Vector((rnd.uniform(-420, 420), rnd.uniform(135, 700), 0))), (0, 0, rnd.uniform(0, TAU)), rnd.uniform(.9, 1.5), rnd.random(), rnd.randrange(4)) for _ in range(5200)]; scat('Far groves', GR, L, FARL)
for i, (y0, h, w, c0, c1) in enumerate(((1500, 330, .0034, '#40602F', '#6F8745'), (2300, 640, .0014, '#3E6038', '#6A8349'), (3300, 1150, .00066, '#466A4C', '#6B8762'), (4600, 1900, .00042, '#547A6C', '#76938A'))):
    xx_ = np.linspace(-3600, 3600, 1200); uu = np.linspace(0, 1, 80); XX, UU = np.meshgrid(xx_, uu); hh = h * (.34 + .95 * np.clip(fbm(XX * w, 0 * XX + 3.1 * i, 40 + i, 5, .46) * 1.5 - .30, 0, 1)); gull = np.abs(2 * fbm(XX * w * 5.5 + UU * 1.3, UU * 1.1 + 7 * i, 70 + i, 4, .5) - 1); zz = hh * UU ** .85 * (1 - .42 * np.clip(1 - 2.6 * gull, 0, 1) * np.sin(np.pi * UU) ** .8) - 2; yy = y0 + UU * h * 2.6 - 180 * np.clip(gull * 1.4, 0, 1) * np.sin(np.pi * UU); cc = mixc(S(c0), S(c1), sm((fbm(XX * .008, UU * 6, 75 + i) - .35) / .3)) * (.62 + .55 * np.clip(gull * 2.2, 0, 1))[..., None]; mesh_from(f'Hills {i + 1}', np.stack([XX, yy, zz], -1).reshape(-1, 3), grid_faces(80, 1200), FARL, 'far', cc.reshape(-1, 3))

# ================================================================== the rider and the camera
ro, pose = people.rider(RIDER); sr = lambda f: 9.0 + (f - 150) * .138
for f in range(148, 243): s = sr(f); sway = .035 * math.sin((f - 150) * .42); pose(f, tuple(P(s, 1.45 + sway, .018)), A_(s) + .02 * math.cos((f - 150) * .42), s, .045 + .012 * math.sin((f - 150) * .42))
def cam(f):                                                      # behind the rider, a slow push in and a little rise
    u = (f - 150) / 90; s = sr(f) - lerp(5.5, 4.9, smooth(u)); C = P(s, lerp(.75, .95, u), lerp(2.15, 2.42, smooth(u))); el = lerp(5.8, 9.9, smooth(u)); a = A_(s + 6.5) + math.radians(1.5); fw = Vector((math.cos(a), math.sin(a))); az = math.degrees(math.atan2(-fw.x, fw.y)); r, up, back = basis(az, el); D = 6.0; return C - back * D, D, az, el, 39.0, None
def curtain():
    q = random.Random(17); C0, D0, az, el, h, _ = cam(152); r, up, back = basis(az, el); E = Vector(C0) + back * D0; RC = bpy.data.collections.new('Curtain kinds'); PROTO.children.link(RC); L = []
    for _ in range(150): d = q.uniform(.55, 2.3); a, b_ = q.uniform(-1.05, 1.05), q.uniform(-1.0, 1.45); p = E - back * d + r * a * d * .40 + up * b_ * d * .62; L.append((tuple(p), (q.gauss(0, .5), q.gauss(0, .5), q.uniform(0, TAU)), q.uniform(1.1, 1.9), q.random(), q.randrange(3)))
    points('Flowers in front of the lens', L, TREES, NF)
curtain(); bake('Camera K', K_, STREET, cam, 150, 240, clip=(.05, 12000)); K_['blur'] = '150-240'
for f in (152, 170, 190, 210, 230, 239): print('K', f, 'rear wheel on the road, turban', [[int(v) for v in pixel('Camera K', f, P(sr(f) + d, 1.45, h))] for d, h in ((-.62, 0), (0, 1.95))])   # the captions start at y 1526
K_.world = sky('Clear evening', '#FBE6B8', '#4FA3AC', '#0E4654', '#FFD48A', (-.1, 1, .05), 18, .20, .0, 1.12, '#4A5A48'); light('Sun', K_, 'SUN', (330, -800, 960), (0, 0, 0), 4.9, colour='#FFEBCB', angle=.6); haze_keys([(150, 240, '#9CC4C2', 90, 5200, .80)])
finish([K_], 'ride.blend', exposure=.45)
