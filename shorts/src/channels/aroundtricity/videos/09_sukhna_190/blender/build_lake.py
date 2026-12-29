"""L, "34 %": Sukhna Lake cut open (reel frames 504-756). The boats float as always, but under them the mud rises, one thin band for every rainy season, and the fish run out of room.
  blender -b --python build_lake.py  ->  lake.blend, lake_points.json
"Sukhna Lake bani 1958 mein. Sirf 30 saal baad, 1988 tak, bas 34% storage capacity bachi thi."  8,710 acre-feet in 1958, 2,970 in 1988: 34.1 % is left. The share of the CUT FACE that is mud is exactly
that share (measured below); the shape and the depth of the bowl are an illustration, the picture says so."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land
from land import *
F0, F1 = 504, 756; SC, C = scene('L Lake', F0, F1); FR = range(F0, F1 + 1); r = np.random.default_rng(5)
A_, D_, BASE, LOST = 8.1, 7.3, -11.4, 1 - 2970 / 8710
def bed(x, y=0.0): u = np.clip(np.abs(np.asarray(x, float) + .25 * np.sin(np.asarray(y) * .5)) / A_, 0, 1); w = np.clip(np.asarray(y, float) / 9.4, 0, 1); return -D_ * (1 - u ** 5) ** .85 * (1 - w ** 5) ** .8
xs = np.linspace(-A_, A_, 4001); zb = bed(xs); area = np.trapezoid(-zb, xs)
def level_of(share):                                             # the height up to which that share of the cut face is mud
    a, b = -D_, 0.0
    for _ in range(50): m = (a + b) / 2; a, b = (m, b) if np.trapezoid(np.maximum(0, m - zb), xs) < share * area else (a, m)
    return a
share = lambda f: LOST * smooth((f - 583) / 85); LV = {f: level_of(share(f)) if share(f) > 1e-5 else -D_ - .02 for f in range(F0, F1 + 1)}; lvl = lambda f: LV[int(clamp(f, F0, F1))]
print(f'mud share at 668: {np.trapezoid(np.maximum(0, lvl(668) - zb), xs) / area:.4f} (wanted {LOST:.4f}), level {lvl(668):.2f}, water left {-lvl(668):.2f} of {D_}')
# ------------------------------------------------------------------ land: a slab with the bowl in it, cut in front
x, y = np.linspace(-17, 17, 680), np.concatenate([np.linspace(0, 11, 260), np.linspace(11.3, 19, 40)]); X, Y = np.meshgrid(x, y); Zb = bed(X, Y); out = np.maximum((np.abs(X) - A_) / .7, (Y - 9.4) / .8); Z = np.where(Zb < -.02, Zb, 0) + .30 * sm(out + .25) * (1 + .5 * (fbm(X * .5, Y * .5, 9) - .5)) + .10 * (fbm(X * 1.2, Y * 1.2, 5) - .5) * sm(-Zb + .5)
grass = mixc(S('#6F9A3E'), S('#9DB552'), fbm(X * .6, Y * .6, 3)); c = mixc(grass, S('#B78A5A'), sm((.16 - Z) / .16)); c = mixc(c, mixc(S('#8FD8C8'), S('#1C7F8E'), sm(-Z / 6.5)), sm((-Z - .05) / .5)); height_mesh('Ground', C['Land'], x, y, Z, 'ground', c)
v = np.linspace(0, 1, 90) ** 1.2; top = np.where(bed(x) < -.02, bed(x), Z[0]); top = np.minimum(top, Z[0] + .02); zz = top[None] + (BASE - top[None]) * v[:, None]; rel = .07 * (fbm(x[None] * 1.1 + 0 * zz, zz * 3.0, 21, 5) - .5) * sm(v[:, None] / .08); mesh_from('Cut', np.stack([np.broadcast_to(x, zz.shape), -rel, zz], -1).reshape(-1, 3), grid_faces(90, len(x), True), C['Land'], 'soil', attrs={'dep': ((.3 - zz) * .50).ravel()})
for sx in (-1, 1): yy = y; t_ = Z[:, -1 if sx > 0 else 0]; zz = t_[None] + (BASE - t_[None]) * v[:, None]; mesh_from(f'Side {sx}', np.stack([np.full(zz.shape, sx * 17), np.broadcast_to(yy, zz.shape), zz], -1).reshape(-1, 3), grid_faces(90, len(yy), sx < 0), C['Land'], 'soil', attrs={'dep': ((.3 - zz) * .50).ravel()})
table(C['Studio'], BASE)
x, y = np.linspace(-95, 95, 760), 18.6 + 80 * np.linspace(0, 1, 260) ** 1.3; X, Y = np.meshgrid(x, y); R = soft_hills(X, Y); E = np.interp(Y, [18, 22, 30, 45, 70, 100], [.3, 1.0, 3.2, 6.2, 9.5, 12.0]); Z = E * (.20 + .95 * R); Z[Y < 19] = .28; height_mesh('Foothills', C['Land'], x, y, Z, 'hill', hill_colour(X, Y, Z, R, .60 * sm((Y - 34) / 50)))
# ------------------------------------------------------------------ mud: front face and top, both follow the level
def follow(face):
    g = NG('Mud ' + ('face' if face else 'top')); L = value(g, 'Level', lvl); x, y, z = g.sep(g.n('GeometryNodeInputPosition').outputs[0]); wv = g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', x, 1.3), g.m('MULTIPLY', y, .7))), .05); lv = g.m('ADD', L, g.m('ADD', wv, g.m('MULTIPLY', g.m('SINE', g.m('MULTIPLY', x, 3.1)), .025)))
    nz = g.m('ADD', g.attr('zb'), g.m('MULTIPLY', g.attr('v'), g.m('MAXIMUM', g.m('SUBTRACT', lv, g.attr('zb')), 0.0))) if face else lv; sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(x, y, nz), sp.inputs['Position']); g.L.new(sp.outputs[0], g.o.inputs[0]); return g
silt(base=-D_, freq=30 / (level_of(LOST) + D_)); x = np.linspace(-A_ + .01, A_ - .01, 500); v = np.linspace(0, 1, 40); zz = np.broadcast_to(bed(x), (40, 500)); o = mesh_from('Mud, cut face', np.stack([np.broadcast_to(x, zz.shape), np.full(zz.shape, -.045), zz], -1).reshape(-1, 3), grid_faces(40, 500), C['Land'], 'silt', attrs={'zb': zz.ravel(), 'v': np.broadcast_to(v[:, None], zz.shape).ravel()}); modifier(o, follow(True), 'Level')
x, y = np.linspace(-A_, A_, 200), np.linspace(-.045, 9.3, 120); X, Y = np.meshgrid(x, y); o = mesh_from('Mud, top', np.stack([X, Y, 0 * X], -1).reshape(-1, 3), grid_faces(120, 200), C['Land'], 'silt'); modifier(o, follow(False), 'Level')
# ------------------------------------------------------------------ water: the surface, and the cut face you look into
water('lake', '#1FA6A8', '#3CC4B8', .9, .42); sheet_water('sheet', '#4FE0D6', '#12809A', D_, .20, mudf=lambda f: .34 * math.exp(-((f - 628) / 30) ** 2))
x, y = np.linspace(-A_ - .1, A_ + .1, 60), np.linspace(-.05, 9.7, 60); X, Y = np.meshgrid(x, y); o = mesh_from('Water surface', np.stack([X, Y, 0 * X], -1).reshape(-1, 3), grid_faces(60, 60), C['Water'], 'lake'); o.visible_shadow = False
x = np.linspace(-A_ + .02, A_ - .02, 500); zz = bed(x)[None] * v[:, None]; o = mesh_from('Water, cut face', np.stack([np.broadcast_to(x, zz.shape), np.full(zz.shape, -.03), zz], -1).reshape(-1, 3), grid_faces(40, 500, True), C['Water'], 'sheet', attrs={'mud': 0 * zz.ravel()}); o.visible_shadow = False
# ------------------------------------------------------------------ grains of mud that sink through the water while the years go by
GR = ball_types('Grains', ('#E8A23C', '#C97A2B', '#F2BE66', '#A85E22'), .5, 'paint', 7, 5); q = random.Random(3); L = []
for _ in range(1500):
    x0 = q.uniform(-7.6, 7.6); t0 = q.uniform(548, 662); y0 = -.02 + 2.6 * q.random() ** 2; vz = q.uniform(1.7, 3.0); f = t0
    while f < t0 + 200 and -vz * (f - t0) / 30 > max(LV[int(clamp(f, F0, F1))], float(bed(x0, y0))): f += 1
    L.append(dict(p=(x0, y0, 0), v=(q.uniform(-.25, .25), 0, -vz), t0=t0, life=(f - t0) / 30, g=0, size=q.uniform(.05, .13), pick=q.randrange(4)))
kit.fly('Sinking mud', C['Things'], kit.flying('Sinking mud', GR), L)
# ------------------------------------------------------------------ fish: at first they have the whole lake, then less and less
FISH = [('#FF7A2C', '#FFE0B0', 2.1, .75, .16, 5.0, 150, .2), ('#F0486A', '#FFD3DA', 1.7, 1.7, .55, 4.4, 126, 2.4), ('#FFD21F', '#FFF6CC', 1.9, .45, .84, 4.7, 168, 4.2), ('#7E5BEA', '#DCD2FF', 1.5, 1.2, .36, 4.8, 136, 5.4)]
for i, (a, b, s, y0, u, w, per, ph) in enumerate(FISH):
    o = fish(C['Things'], f'Fish {i}', a, b); last = None
    for f in FR:
        t = TAU * f / per + ph; x0 = w * math.sin(t) - .4; lo, hi = lvl(f) + .24 * s, -.30 * s; z0 = lerp(lo, hi, clamp(u + .10 * math.sin(t * 1.7 + i))); d = math.cos(t); turn = math.degrees(math.atan2(-.75 * math.sin(t) * (1 if i % 2 else -1), d)) ; turn = turn if last is None else last + ((turn - last + 180) % 360 - 180); last = turn; o.location = (x0, y0 + .35 * (1 + math.sin(t * 2)), z0); o.rotation_euler = (0, math.radians(8 * math.cos(t * 1.7 + i)), math.radians(turn)); o.scale = (s,) * 3
        for p in ('location', 'rotation_euler'): o.keyframe_insert(p, frame=f)
# ------------------------------------------------------------------ boats, shore, trees (the boats throw no shadow into the water: dark blobs would look like something down there)
afloat(swan(C['Things']), FR, lambda f: (-3.4 + (f - F0) * .0135, 1.55, 8), scale=2.0); afloat(pedal(C['Things']), FR, lambda f: (3.9 - (f - F0) * .0105, 2.7, 172), scale=1.9, phase=2); afloat(pedal(C['Things'], 'Boat 3', '#38A9C9', '#F29A2E'), FR, lambda f: (-.4 + (f - F0) * .008, 6.0, 20), scale=1.75, phase=4); afloat(swan(C['Things'], 'Swan 2', '#2E9E8F'), FR, lambda f: (6.1 - (f - F0) * .006, 6.6, 195), scale=1.7, phase=1)
[setattr(o, 'visible_shadow', False) for o in C['Things'].objects if 'oat' in o.name or 'Swan' in o.name]; T = tree_types(); P = []
for _ in range(9000):
    x0, y0 = r.uniform(-34, 34), 9.7 + 26 * r.uniform() ** 1.6; side = abs(x0) > A_ + .55
    if side and abs(x0) < 16.6: y0 = r.uniform(.45, 18.4)
    elif y0 < 10.2 or abs(x0) > 16.6 and y0 < 18.8: continue
    if len(P) > 900: break
    if all((x0 - p[0]) ** 2 + (y0 - p[1]) ** 2 > (.95 + .02 * y0) ** 2 for p in P): P.append((x0, y0))
P = np.array(P); h = np.interp(P[:, 1], [18, 22, 30, 45], [.28, .6, 1.8, 4]); n = len(P); stand('Trees', C['Plants'], T, np.c_[P, np.where(P[:, 1] < 18.6, .24, h)], r.uniform(0, TAU, n), r.uniform(.20, .30, n), r.integers(0, 6, n), .02)
G = grass_types(); n = 2600; x0 = np.where(r.uniform(size=n) < .5, -1, 1) * r.uniform(A_ + .12, 13, n); y0 = 6 * r.uniform(size=n) ** 2.2 + .02; stand('Grass', C['Plants'], G, np.c_[x0, y0, np.full(n, .22)], r.uniform(0, TAU, n), r.uniform(.16, .34, n), r.integers(0, 3, n), .06)
stand('Shore stones', C['Plants'], pebble_types(), np.c_[r.uniform(-A_, A_, 700), 9.35 + r.normal(0, .12, 700), np.full(700, .02)], r.uniform(0, TAU, 700), r.uniform(.12, .32, 700), r.integers(0, 5, 700))
# ------------------------------------------------------------------ camera, light
CAM = pose_of([(F0, (0, 0, -2.6), 23.0, -17, 17), (556, (0, 0, -2.7), 20.6, -10, 13.5), (668, (0, 0, -2.8), 19.2, 4, 10), (F1, (.2, 0, -2.3), 17.2, 10, 8.6)])
parts.bake('Camera L', SC, C['Studio'], CAM, F0, F1, None, (.5, 4000)); soft_sky(SC, 'Morning', .95); air('table', '#FFE3B6', 30, 105, 1.0); air('hill', '#FFE3B6', 40, 110, .8)
parts.light('Sun', SC, 'SUN', (-40, -52, 58), (0, 0, 0), 4.4, colour='#FFEDD0', angle=2.5); parts.light('Fill', SC, 'AREA', (6, -26, 9), (0, 0, -3), 1500, 16, '#DDF3FF', glossy=False)
key_values(FR); px = {n: {f: kit.pixel('Camera L', f, p(f)) for f in FR} for n, p in {'top': lambda f: (-A_ + .5, 0, 0), 'mud': lambda f: (-A_ + .5, 0, lvl(f)), 'bed': lambda f: (-A_ + .5, 0, -D_), 'waterR': lambda f: (5.3, 0, lvl(f) / 2), 'mudR': lambda f: (4.6, 0, (lvl(f) - D_) / 2)}.items()}
json.dump(px, open(os.path.join(HERE, 'lake_points.json'), 'w')); parts.finish([SC], 'lake.blend', exposure=.12)
