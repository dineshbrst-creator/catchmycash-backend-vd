"""H, the opening (reel frames -18 to 66; file number = reel frame + 100): the camera falls out of the sky, stops low over Sukhna Lake in front of the dam that is the number 190, and rises again until the lake lies
exactly as in the first picture of map E1 (width 37.39 units = 3,739 m, north up), where the reel dissolves.      blender -b --python build_hook.py  ->  hook.blend, hook_points.json
Real: the outline of the lake (OpenStreetMap), its place and size on the map. Everything else is an illustration: there is no such dam, and nothing here shows where the 190 dams are."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, dam190
from land import *
UP = 100; F0, F1 = -18 + UP, 66 + UP; SC, C = scene('H Hook', F0, F1); FR = range(F0, F1 + 1); r = np.random.default_rng(8); J = json.load(open(os.path.join(HERE, 'lake.json'))); LK = np.array(J['lake']); WIDTH = J['width']
def inside(x, y):                                                # even-odd rule for many points
    x, y = np.asarray(x, float), np.asarray(y, float); k = np.zeros(x.shape, bool); a, b = LK, np.roll(LK, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b): k ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return k
def dist(x, y):                                                  # distance to the shore, + on land, - on the lake
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.full(x.shape, 1e9); a, b = LK, np.roll(LK, -1, 0)
    for p, q in zip(a, b): e = q - p; t = np.clip(((x - p[0]) * e[0] + (y - p[1]) * e[1]) / max(1e-9, e @ e), 0, 1); d = np.minimum(d, np.hypot(x - p[0] - t * e[0], y - p[1] - t * e[1]))
    return np.where(inside(x, y), -d, d)
# the dam stands on the forest shore; (u, v) = along the dam, behind the dam
AZ = -27.0; DAM = Vector((.9, 4.1, 0)); ca, sa = math.cos(math.radians(AZ)), math.sin(math.radians(AZ)); SCALE = .92
uv = lambda x, y: (((x - DAM.x) * ca + (y - DAM.y) * sa) / SCALE, (-(x - DAM.x) * sa + (y - DAM.y) * ca) / SCALE); xy = lambda u, v: (DAM.x + SCALE * (u * ca - v * sa), DAM.y + SCALE * (u * sa + v * ca))
root = lib.empty('Dam', C['Things'], DAM); root.rotation_euler = (0, 0, math.radians(AZ)); root.scale = (SCALE,) * 3
# ------------------------------------------------------------------ land: the lake lies at z = 0; behind the dam a valley full of brown water, wooded hills round it
LV = dam190.LEVEL
def ground(x, y):
    d = dist(x, y); u, v = uv(x, y); n = fbm(x * .22, y * .22, 7, 5) - .5; low = .34 * sm(d / .5) + .5 * n * sm(d / 4); R = soft_hills(x, y); beh = sm((v + .2) / 1.5); w = 7.4 + 1.6 * (fbm(v * .16, v * 0 + 3, 12, 3) - .5) * sm(v / 5) - 3.4 * sm((v - 13) / 14) - 17 * sm((v - 22) / 16); val = sm((np.abs(u) - w) / 4.6); far = np.clip((v - 1) / 40, 0, 1)
    hill = beh * (LV - 2.2 + val * (2.6 + 6.0 * R * (.6 + .7 * far)) + 7.5 * sm((v - 22) / 30) * (.30 + .9 * R)); shoulder = sm((np.abs(u) - 8.6) / 1.2) * sm((v + 3.6) / 3.2) * (5.7 + 1.6 * R) * (1 - .0 * v); z = np.maximum(np.maximum(low, hill * SCALE), shoulder * SCALE * (v < 3.2)); z = np.where(d < 0, -.9 * sm(-d / 1.2), z); return z, d, u, v, R
x, y = np.linspace(-46, 60, 860), np.concatenate([np.linspace(-40, -14, 90), np.linspace(-13.9, 30, 560), np.linspace(30.4, 88, 190)]); X, Y = np.meshgrid(x, y); Z, D, U, VV, R = ground(X, Y); forest = sm((Y + .55 * X - 2.0) / 5)
g0 = mixc(S('#5E8F45'), S('#93A957'), fbm(X * .35, Y * .35, 3)); g0 = mixc(g0, S('#B79B6B'), .55 * sm((fbm(X * .55, Y * .55, 13, 4) - .56) / .08)); c = mixc(g0, hill_colour(X, Y, Z, R, .55 * sm((VV - 30) / 40)), np.maximum(forest, sm((Z - 1.2) / 1.5))); c = mixc(c, S('#A9835A'), sm((.30 - np.abs(D)) / .22) * .8); c = mixc(c, S('#9A6238'), sm((LV * SCALE + .55 - Z) / .5) * sm((VV - .6) / .8) * (np.abs(U) < 14) * (Z > 1.2)); height_mesh('Ground', C['Land'], x, y, Z, 'hill' if False else 'ground', c)
# promenade along the south-western dam of the lake: a light path with a railing line
P = LK[[i for i, p in enumerate(LK) if p[1] + .60 * p[0] < -1.2 or (p[0] < -8.5 and p[1] < 3.5)]]; P = P[np.argsort(P[:, 0] - .8 * P[:, 1])]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], 260); Q = np.stack([np.interp(t, s, P[:, i]) for i in (0, 1)], 1); ker = np.ones(21) / 21; Q = np.stack([np.convolve(np.pad(Q[:, i], 10, 'edge'), ker, 'valid') for i in (0, 1)], 1); N = np.gradient(Q, axis=0); N /= np.linalg.norm(N, axis=1)[:, None]; N = np.stack([N[:, 1], -N[:, 0]], 1); N *= np.sign((N * (Q - LK.mean(0))).sum(1))[:, None]
for a, b, h, mt in ((.35, 1.05, .52, 'path'), (.18, .35, .60, 'ivory')): E = np.stack([np.c_[Q + N * a, np.full(260, h)], np.c_[Q + N * b, np.full(260, h)], np.c_[Q + N * b, np.full(260, 0)], np.c_[Q + N * a, np.full(260, 0)]], 1); i = np.arange(259)[:, None] * 4; F = np.concatenate([np.stack([i[:, 0] + j, i[:, 0] + (j + 1) % 4, i[:, 0] + 4 + (j + 1) % 4, i[:, 0] + 4 + j], 1) for j in range(4)]); mesh_from('Promenade ' + mt, E.reshape(-1, 3), F, C['Land'], mt, shade=False)
# ------------------------------------------------------------------ water: the clear lake, the brown reservoir that presses towards the dam
water('lake', '#138F95', '#2FB9AE', .62, .50, 1.4); water('mud', '#8E5A31', '#A66E3C', .50, .55, 1.6, mud=.8, rough=.42, drift=(-sa * -.045 * -1, -ca * .045), glow=.10)
o = mesh_from('Lake', [(p[0], p[1], 0) for p in ((-14, -9), (14, -9), (14, 9), (-14, 9))], [(0, 1, 2, 3)], C['Water'], 'lake', shade=False)
uu, vv = np.linspace(-15, 15, 90), np.linspace(.9, 40, 120); UU, V2 = np.meshgrid(uu, vv); a, b = xy(UU, V2); o = mesh_from('Reservoir', np.stack([a, b, np.full(a.shape, LV * SCALE)], -1).reshape(-1, 3), grid_faces(120, 90), C['Water'], 'mud')
GONE = (126, 144); gone = lambda f: smooth((f - GONE[0]) / (GONE[1] - GONE[0]))
for f in FR: root.location.z = -10.5 * SCALE * gone(f); root.keyframe_insert('location', index=2, frame=f); o.location.z = -3.4 * smooth((f - GONE[0] - 2) / 16); o.keyframe_insert('location', index=2, frame=f)
RD, HO, spots = dam190.build(C['Things'], root, FR, ends=9.7)
# driftwood and mud lumps on the reservoir, moving towards the dam
LOG = bpy.data.collections.new('Driftwood'); land.PROTO.children.link(LOG); [(lambda k: (k.tube([Vector((-.8, 0, 0)), Vector((0, .06 * i, .05)), Vector((.8, 0, 0))], [.10, .12, .07], 8, 'stone', S(h)), k.build(f'Log {i}', LOG)))(Mesh()) for i, h in enumerate(('#5C4330', '#7A5B3E', '#3F2F24'))]
q = random.Random(2); L = []
for _ in range(20): u, v = q.uniform(-7, 7), q.uniform(2.2, 26); a, b = xy(u, v); L.append(dict(p=(a, b, LV * SCALE + .03), v=(sa * 1.0 * q.uniform(.7, 1.2), -ca * 1.0 * q.uniform(.7, 1.2), 0), t0=F0 - 40, life=9, g=0, size=q.uniform(.4, .8), pick=q.randrange(3), rot=(0, 0, q.uniform(0, 6)), spin=(0, 0, q.uniform(-.3, .3))))
kit.fly('Drifting wood', C['Things'], kit.flying('Drifting wood', LOG), L)
# ------------------------------------------------------------------ DAMS? : ivory letters that float on the lake; the boats
font = bpy.data.fonts.load(os.path.join(HERE, 'ArchivoBlack-Regular.ttf'), check_existing=True); M['float'] = mat('Float', S('#E4452F'), .4, coat=.3); word = 'DAMS?'; w = []; O = []
for i, ch in enumerate(word):
    cu = bpy.data.curves.new(f'Letter {i}', 'FONT'); cu.body = ch; cu.font = font; cu.size = 3.4; cu.extrude = .34; cu.bevel_depth = .07; cu.bevel_resolution = 3; cu.resolution_u = 14; cu.materials.append(M['ivory']); o = bpy.data.objects.new(f'Letter {i}', cu); C['Things'].objects.link(o); bpy.context.view_layer.update(); xs = [p[0] for p in o.bound_box]; w.append((min(xs), max(xs))); O.append(o)
tot = sum(b - a for a, b in w) + .20 * 4; pos_ = -tot / 2
for i, (o, (a, b)) in enumerate(zip(O, w)):
    mid = pos_ + (b - a) / 2; e = lib.empty(f'Float {i}', C['Things'], xy(0, 0) + (0,)); o.parent = e; o.location = (-(a + b) / 2, 0, .10); o.rotation_euler = (math.pi / 2, 0, 0); pos_ += b - a + .20; k = Mesh(); k.box((-(b - a) / 2 - .04, -.62, -.22), ((b - a) / 2 + .04, .62, .15), 'float'); k.build(f'Raft {i}', C['Things'], bevel=.10).parent = e; X_, Y_ = xy(mid / SCALE, -7.2 + .2 * abs(mid) / 4)
    for f in FR: a_ = TAU * f / 38 + i * .9; e.location = (X_, Y_, .07 + .10 * math.sin(a_)); e.rotation_euler = (math.radians(-3 + 3.0 * math.sin(a_ + .8)), math.radians(2.6 * math.sin(a_ * .7 + i)), math.radians(AZ)); e.scale = (max(1e-3, 1 - smooth((f - 132 - 1.5 * i) / 9)),) * 3; [e.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
def track(u0, v0, du, dv, h): return lambda f: (*xy(u0 + du * (f - UP) / 30, v0 + dv * (f - UP) / 30), h + AZ)
afloat(swan(C['Things']), FR, track(-3.9, -11.0, .55, 0, 4), scale=1.75); afloat(pedal(C['Things']), FR, track(3.7, -11.0, -.45, .1, 170), scale=1.65, phase=2); afloat(pedal(C['Things'], 'Boat 3', '#38A9C9', '#F29A2E'), FR, track(-7.9, -5.0, .3, 0, 20), scale=1.4, phase=4)
for o in [o for o in C['Things'].objects if o.type == 'MESH' and ('oat' in o.name and 'Raft' not in o.name)]:
    s0 = o.scale.x
    for f in FR: o.scale = (max(1e-3, s0 * (1 - smooth((f - 142) / 10))),) * 3; o.keyframe_insert('scale', frame=f)
# ------------------------------------------------------------------ trees: thick forest on the hills, loose rows elsewhere
T = tree_types(); n = 60000; x0, y0 = r.uniform(-40, 52, n), r.uniform(-30, 62, n); z0, d0, u0, v0, _ = ground(x0, y0); fo = y0 + .55 * x0 > 1.5; wood = ((v0 > .4) | (np.abs(u0) > 9.6)) & fo; dens = np.where(wood, .42, .055); near = (np.hypot(x0, y0) < 46) & ~((np.abs(u0) < 8.5) & (v0 < -9) & (v0 > -15.5)); pr = (d0 > .30) & ~((d0 < 1.35) & ~fo) & ~((np.abs(u0) < 10.3) & (v0 > -4.6) & (v0 < 1.6)) & ~((v0 >= 1.0) & (np.abs(u0) < 14) & (z0 < LV * SCALE + .45)) & (r.uniform(size=n) < dens) & near; x0, y0, z0, v0 = x0[pr], y0[pr], z0[pr], v0[pr]; n = len(x0); stand('Forest', C['Plants'], T, np.c_[x0, y0, z0 - .03], r.uniform(0, TAU, n), r.uniform(.115, .185, n), r.integers(0, 6, n), .02); print('trees', n)
n = 9000; u0, v0 = r.uniform(-13.5, 13.5, n), r.uniform(-1.2, 42, n) ; x0, y0 = xy(u0, v0); z0, d0, *_ = ground(x0, y0); ok = (d0 > .3) & (((v0 >= 1.0) & (z0 < LV * SCALE + .47)) | (v0 < 1.6) & (np.abs(u0) < 10.3)); u0, v0, x0, y0, z0 = u0[ok], v0[ok], x0[ok], y0[ok], z0[ok]; keep = r.uniform(size=len(x0)) < .62; x0, y0, z0, v0 = x0[keep], y0[keep], z0[keep], v0[keep]; n = len(x0)
stand('Forest closes', C['Plants'], T, np.c_[x0, y0, z0 - .03], r.uniform(0, TAU, n), r.uniform(.125, .19, n), r.integers(0, 6, n), .02, t0=GONE[0] + 6 + r.uniform(0, 9, n) + 5 * np.clip(1 - v0 / 14, 0, 1)); print('trees that close the forest', n)
i = np.arange(4, 256, 5); p_ = Q[i] + N[i] * 1.62 + r.normal(0, .08, (len(i), 2)); p_ = p_[np.abs(uv(p_[:, 0], p_[:, 1])[0]) > 8.5]; n = len(p_); stand('Promenade trees', C['Plants'], T, np.c_[p_, np.full(n, .30)], r.uniform(0, TAU, n), r.uniform(.12, .16, n), r.integers(0, 6, n), .02)
G = grass_types(); a = r.uniform(0, TAU, 5200); u_, v_ = r.uniform(-10.5, 10.5, 5200), r.uniform(-4.2, -.9, 5200); a_, b_ = xy(u_, v_); z_, d_, *_ = ground(a_, b_); ok = (d_ > .05) & (np.abs(u_) > 8.9); stand('Reeds', C['Plants'], G, np.c_[a_, b_, z_][ok], a[ok], r.uniform(.35, .7, ok.sum()), r.integers(0, 3, ok.sum()), .07)
# ------------------------------------------------------------------ camera: above, down, the stop at frame 0, up again. azimuth 0 / elevation 90 / width 37.39 round the origin = map E1, frame 0
foc = Vector((*xy(0, -2.2), 2.35)); TOP = ((0, 0, 0), WIDTH, 0, 89.95)
CAM = pose_of([(F0, *TOP), (F0 + 3, *TOP), (97, tuple(foc), 20.6, AZ, 25.5), (122, tuple(foc + Vector((0, 0, .10))), 18.9, AZ + 5, 23.5), (158, *TOP), (F1, *TOP)])
def cam(f): (x, y, z), D_, az, el, h, fo_ = CAM(f); k = .10 * math.exp(-abs(f - 98) / 5); return (x + k * math.sin(f * 2.3), y, z + k * math.cos(f * 2.9)), D_, az, el, h, D_
parts.bake('Camera H', SC, C['Studio'], cam, F0, F1, None, (.5, 4000)); soft_sky(SC, 'Morning', .90, '#FFD9A0', '#9ED3CC', '#2F8796', .3); air('ground', '#FFDDAA', 46, 96, .85)
parts.light('Sun', SC, 'SUN', (-46, -40, 50), (0, 0, 0), 4.6, colour='#FFE6BE', angle=.8); parts.light('Rim', SC, 'SUN', (30, 60, 34), (0, 0, 0), 1.3, colour='#FFC480', angle=2.0)
l = parts.light('Front', SC, 'AREA', (*xy(-3, -30), 15), (*xy(0, 0), 3.5), 1500, 14, '#FFF3DC', glossy=False); key_values(FR); SC['blur'] = f'{F0}-96,124-157'; px = {'E1': [kit.pixel('Camera H', 160, (p[0], p[1], 0)) for p in LK.tolist()[:3]], 'digits': {f: [kit.pixel('Camera H', f, root.matrix_world @ Vector(p)) if False else kit.pixel('Camera H', f, (*xy(p[0], p[1]), p[2] * SCALE)) for p in ((-8.3, -1, 0), (8.3, -1, 0), (-8.3, -1, 7.4), (8.3, -1, 7.4))] for f in FR}}
json.dump(px, open(os.path.join(HERE, 'hook_points.json'), 'w')); print('holes', [[round(v, 2) for v in h] for h in HO], 'digits at frame 0', px['digits'][100]); parts.finish([SC], 'hook.blend', exposure=.08)
