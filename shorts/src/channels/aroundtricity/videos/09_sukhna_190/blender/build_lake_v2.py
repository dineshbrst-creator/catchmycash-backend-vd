"""L, version 2, "34 %": the real Sukhna Lake cut open (reel frames 504-756). Version 1 (build_lake.py) was a plain bowl; the owner asked for the real lake.
  blender -b --python build_lake_v2.py  ->  lake2.blend, lake_points_v2.json
Real: the outline of the lake (OpenStreetMap, lake.json) with its curved stone bank and its ragged forest shore, turned so that you look up the lake (bearing 300 degrees) from a cut between bank and forest; after photographs:
the promenade on the bank, the brick tower with its concrete ring and footbridge, the floating jetty with painted rowing boats, the white geese in a line, the garden island with the wind wheel, the low hills to the right.
Illustration: the depth (still too deep, the picture says so), sizes of trees and boats. "Sukhna Lake bani 1958 mein. Sirf 30 saal baad, 1988 tak, bas 34% storage capacity bachi thi." 8,710 acre-feet in 1958, 2,970 in 1988:
the share of the CUT FACE that is mud is exactly that share (measured below)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land
from lib import Mesh
from land import *
F0, F1 = 504, 756; SC, C = scene('L Lake', F0, F1); FR = range(F0, F1 + 1); r = np.random.default_rng(5); LOST = 1 - 2970 / 8710; DEEP = .65; D_, BASE = 6.7 * DEEP, -9.0      # DEEP: the owner's wish after draft v3 (35 % less deep; 1 and BASE -10.9 = draft v3)
# ------------------------------------------------------------------ the real outline, in units of 49 m: origin in the middle of the cut, +y up the lake, +x to the forest
J = np.array(json.load(open(os.path.join(HERE, 'lake.json')))['lake']); K_, MID = 2.035, np.array([-1.143, -1.26]); RX, BK = np.array([.5, .8660]), np.array([-.8660, .5]); loc = lambda P: np.stack([(np.asarray(P) - MID) @ RX, (np.asarray(P) - MID) @ BK], -1) * K_
LK = loc(J); a, b = [int(np.argmin(np.hypot(*(J - np.array(q)).T))) for q in ((-9.85, 2.03), (7.36, -3.55))]; EMB = LK[a:b + 1]; NAT = np.concatenate([LK[b:], LK[:a + 1]]); ISL = loc([[-9.35, 3.98]])[0]; print('outline', len(LK), 'stone bank', len(EMB), 'island', ISL.round(1), 'lake reaches back to', LK[:, 1].max().round(1))
def seg(x, y, P):
    d = np.full(np.shape(x), 1e9)
    for p, q in zip(P[:-1], P[1:]): e = q - p; t = np.clip(((x - p[0]) * e[0] + (y - p[1]) * e[1]) / max(1e-9, e @ e), 0, 1); d = np.minimum(d, np.hypot(x - p[0] - t * e[0], y - p[1] - t * e[1]))
    return d
def inside(x, y):
    k = np.zeros(np.shape(x), bool)
    for (x0, y0), (x1, y1) in zip(LK, np.roll(LK, -1, 0)): k ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return k
def ground(x, y):                                                # height of the land and of the lake's bed; also: inside, distance to the stone bank, distance to the forest shore
    x, y = np.asarray(x, float), np.asarray(y, float); I = inside(x, y); e, n = seg(x, y, EMB), seg(x, y, NAT); g = lambda u: 1 - (1 - np.clip(u, 0, 1)) ** 2.3; bed = -D_ * g(e / 4.3) * g(n / 5.4)
    crest = .62 * sm(e / .75) - 1.45 * sm((e - 2.7) / 2.6); wood = .10 + .38 * sm(n / 1.2) + .7 * (fbm(x * .35, y * .35, 9) - .5) * sm(n / 2.5) + .02 * np.maximum(n - 3, 0); w = sm((n - e) / 1.6 + .5); out = w * crest + (1 - w) * wood; z = np.where(I, bed, out)
    i = np.hypot(x - ISL[0], (y - ISL[1])); return np.maximum(z, np.where(i < 1.5, .34 * (1 - sm((i - .75) / .7)) - .05, -99)), I, e, n
xs = np.linspace(-17, 17, 6801); zz0, in0, e0, n0 = ground(xs, 0 * xs); W0, W1 = xs[in0].min(), xs[in0].max(); assert abs(in0.sum() * .005 - (W1 - W0)) < .1, 'the cut meets the lake more than once'
bedline = lambda x: np.interp(x, xs, np.where(in0, zz0, 0.0)); xw = np.linspace(W0, W1, 4001); zb = bedline(xw); area = np.trapezoid(-zb, xw); print(f'cut {W0:.2f} to {W1:.2f} ({(W1 - W0) / K_ * 100:.0f} m), deepest {zb.min():.2f}')
def level_of(share):
    a, b = -D_, 0.0
    for _ in range(50): m = (a + b) / 2; a, b = (m, b) if np.trapezoid(np.maximum(0, m - zb), xw) < share * area else (a, m)
    return a
share = lambda f: LOST * smooth((f - 583) / 85); RISE = .15; LV = {f: level_of(max(share(f), 0)) - RISE * (1 - smooth((f - 583) / 14)) for f in FR}; lvl = lambda f: LV[int(clamp(f, F0, F1))]
print(f'mud share at 668: {np.trapezoid(np.maximum(0, lvl(668) - zb), xw) / area:.4f} (wanted {LOST:.4f}), level {lvl(668):.2f}')
# ------------------------------------------------------------------ land with the lake in it, cut in front
YB = 40.0; XE = 52.0; x, y = np.concatenate([np.linspace(-XE, -17.2, 150), np.linspace(-17, 17, 700), np.linspace(17.2, XE, 150)]), np.concatenate([np.linspace(0, 10, 220), np.linspace(10.06, YB, 330)]); X, Y = np.meshgrid(x, y); Z, I, E, N = ground(X, Y); bank = E < N
grass = mixc(S('#5F8F3A'), S('#93AE4C'), fbm(X * .6, Y * .6, 3)); c = mixc(grass, S('#A98A5E'), sm((.22 - Z) / .16) * ~bank); fair = sm((fbm(X * .22, Y * .22, 31, 3) - .5) / .06); c = np.where((bank & (E > 4.6) & ~I)[..., None], mixc(S('#4F8A3C'), S('#9CC257'), fair), c)
c = np.where((bank & ~I & (E > .92) & (E < 2.05))[..., None], S('#CDB49A'), c); c = np.where((bank & ~I & (((E > .84) & (E < .93)) | ((E > 2.04) & (E < 2.12))))[..., None], S('#F1E8D6'), c); c = np.where((bank & ((I & (Z > -2.4)) | (~I & (E < .84))))[..., None], S('#8E8778'), c); c = mixc(c, mixc(S('#8FB79A'), S('#2C6B62'), sm(-Z / 5.5)), sm((-Z - .05) / .5) * I)
height_mesh('Ground', C['Land'], x, y, Z, 'ground', c); v = np.linspace(0, 1, 90) ** 1.2
def wall(name, along, top, at, flip): zz = top[None] + (BASE - top[None]) * v[:, None]; P = at(np.broadcast_to(along, zz.shape), zz, .07 * (fbm(along[None] * 1.1 + 0 * zz, zz * 3.0, 21, 5) - .5) * sm(v[:, None] / .08)); mesh_from(name, np.stack(P, -1).reshape(-1, 3), grid_faces(90, len(along), flip), C['Land'], 'soil', attrs={'dep': ((.3 - zz) * .50).ravel()})
wall('Cut', x, Z[0], lambda a, z, q: (a, -q, z), True)
for sx in (-1, 1): wall(f'Side {sx}', y, Z[:, -1 if sx > 0 else 0], lambda a, z, q, sx=sx: (np.full(z.shape, sx * XE), a, z), sx < 0)
table(C['Studio'], BASE)
def hills(X, Y): R = soft_hills(X, Y); e_ = np.interp(Y, [YB - 1, YB + 5, 60, 80, 110, 150], [.3, 1.0, 3.0, 6.0, 10.0, 13.0]); side = .30 + .70 * sm((X / np.maximum(Y, 1) + .16) / .34); return np.where(Y < YB + .6, .28, e_ * side * (.22 + .92 * R)), R
x, y = np.linspace(-120, 120, 860), YB - .3 + 115 * np.linspace(0, 1, 280) ** 1.25; X, Y = np.meshgrid(x, y); Zh, R = hills(X, Y); height_mesh('Foothills', C['Land'], x, y, Zh, 'hill', hill_colour(X, Y, Zh, R, .60 * sm((Y - 60) / 60)))
# ------------------------------------------------------------------ mud: front face and top, both follow the level. Its ripples are up to .075 high: it starts RISE below the bed and comes up within 14 frames, or whole patches would appear in one frame
def follow(face):
    g = NG('Mud ' + ('face' if face else 'top')); L = value(g, 'Level', lvl); x, y, z = g.sep(g.n('GeometryNodeInputPosition').outputs[0]); wv = g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', x, 1.3), g.m('MULTIPLY', y, .7))), .05); lv = g.m('ADD', L, g.m('ADD', wv, g.m('MULTIPLY', g.m('SINE', g.m('MULTIPLY', x, 3.1)), .025)))
    nz = g.m('ADD', g.attr('zb'), g.m('MULTIPLY', g.attr('v'), g.m('MAXIMUM', g.m('SUBTRACT', lv, g.attr('zb')), 0.0))) if face else lv; sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(x, y if face else g.m('ADD', y, g.m('MULTIPLY', g.m('GREATER_THAN', g.attr('zb'), g.m('SUBTRACT', lv, .02)), .15)), nz), sp.inputs['Position'])      # the top sheet: where the bed is higher than the mud its front edge goes behind the cut
    g.L.new(sp.outputs[0], g.o.inputs[0]); return g
def masked(x, y, keep):                                          # a flat sheet that only covers the lake
    X, Y = np.meshgrid(x, y); F = grid_faces(len(y), len(x)); k = keep(X, Y).ravel(); return np.stack([X, Y, 0 * X], -1).reshape(-1, 3), F[k[F].all(1)]
wet = lambda X, Y: inside(X, Y) | (np.minimum(seg(X, Y, EMB), seg(X, Y, NAT)) < .16)
silt(base=-D_, freq=30 / (level_of(LOST) + D_)); xf = np.linspace(W0 + .01, W1 - .01, 500); v = np.linspace(0, 1, 40); zz = np.broadcast_to(bedline(xf), (40, 500)); o = mesh_from('Mud, cut face', np.stack([np.broadcast_to(xf, zz.shape), np.full(zz.shape, -.045), zz], -1).reshape(-1, 3), grid_faces(40, 500), C['Land'], 'silt', attrs={'zb': zz.ravel(), 'v': np.broadcast_to(v[:, None], zz.shape).ravel()}); modifier(o, follow(True), 'Level')
P, F = masked(np.linspace(-12, 16, 260), np.linspace(-.045, 26, 240), lambda X, Y: wet(X, Y) & ((Y > .06) | (bedline(X) < level_of(LOST) + .02))); o = mesh_from('Mud, top', P, F, C['Land'], 'silt', attrs={'zb': bedline(P[:, 0])}); modifier(o, follow(False), 'Level')
# ------------------------------------------------------------------ water: Sukhna's grey green, clear enough to look into
water('lake', '#4E9C8C', '#79BFA6', .9, .42); sheet_water('sheet', '#7FD6BE', '#1F6C6C', D_, .20, mudf=lambda f: .34 * math.exp(-((f - 628) / 30) ** 2))
P, F = masked(np.linspace(-12, 16, 420), np.linspace(-.05, 26, 390), wet); o = mesh_from('Water surface', P, F, C['Water'], 'lake'); o.visible_shadow = False
zz = bedline(xf)[None] * v[:, None]; o = mesh_from('Water, cut face', np.stack([np.broadcast_to(xf, zz.shape), np.full(zz.shape, -.03), zz], -1).reshape(-1, 3), grid_faces(40, 500, True), C['Water'], 'sheet', attrs={'mud': 0 * zz.ravel()}); o.visible_shadow = False
# ------------------------------------------------------------------ grains of mud that sink through the water while the years go by
GR = ball_types('Grains', ('#E8A23C', '#C97A2B', '#F2BE66', '#A85E22'), .5, 'paint', 7, 5); q = random.Random(3); L = []
for _ in range(1500):
    x0 = q.uniform(W0 + .5, W1 - .7); t0 = q.uniform(548, 662); y0 = -.02 + 2.6 * q.random() ** 2; vz = q.uniform(1.7, 3.0); f = t0; g0 = float(ground(x0, y0)[0])
    while f < t0 + 200 and -vz * (f - t0) / 30 > max(LV[int(clamp(f, F0, F1))], g0): f += 1
    L.append(dict(p=(x0, y0, 0), v=(q.uniform(-.25, .25), 0, -vz), t0=t0, life=(f - t0) / 30, g=0, size=q.uniform(.05, .13), pick=q.randrange(4)))
kit.fly('Sinking mud', C['Things'], kit.flying('Sinking mud', GR), L)
# ------------------------------------------------------------------ fish as they live here: big golden and silver carp
FISH = [('#D99A3C', '#F8DFA8', 2.2, .75, .16, 5.0, 150, .2), ('#9DB0A8', '#F4F2E2', 1.8, 1.7, .55, 4.4, 126, 2.4), ('#C8783A', '#F6CE98', 2.0, .45, .84, 4.7, 168, 4.2), ('#B9BE9A', '#F7F3DC', 1.6, 1.2, .36, 4.8, 136, 5.4), ('#A98B4E', '#F1DDA9', 1.4, 2.2, .68, 4.1, 144, 1.3)]
for i, (a, b, s, y0, u, w, per, ph) in enumerate(FISH):
    s *= .45 + .45 * DEEP
    o = fish(C['Things'], f'Fish {i}', a, b, a); last = None
    for f in FR:
        t = TAU * f / per + ph; x0 = w * math.sin(t) - .6; lo, hi = lvl(f) + .24 * s, -.30 * s; z0 = lerp(lo, hi, clamp(u + .10 * math.sin(t * 1.7 + i))); d = math.cos(t); turn = math.degrees(math.atan2(-.75 * math.sin(t) * (1 if i % 2 else -1), d)); turn = turn if last is None else last + ((turn - last + 180) % 360 - 180); last = turn; o.location = (x0, y0 + .35 * (1 + math.sin(t * 2)), z0); o.rotation_euler = (0, math.radians(8 * math.cos(t * 1.7 + i)), math.radians(turn)); o.scale = (s,) * 3
        for p in ('location', 'rotation_euler'): o.keyframe_insert(p, frame=f)
# ------------------------------------------------------------------ the bank: points along it by distance, lamps, people, the tower with its footbridge, the jetty and the rowing boats
sl = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(EMB, axis=0).T))])
def along(s, t):                                                 # s along the stone bank, t out from the water's edge (- = over the water)
    p = np.array([np.interp(s, sl, EMB[:, k]) for k in (0, 1)]); q = np.array([np.interp(min(s + .6, sl[-1]), sl, EMB[:, k]) - np.interp(max(s - .6, 0), sl, EMB[:, k]) for k in (0, 1)]); q = q / np.hypot(*q); n = np.array([q[1], -q[0]]); n = n if inside(*(p - n * .3)) else -n; return p + n * t, math.degrees(math.atan2(q[1], q[0]))
s_of = lambda yy: min((abs(np.interp(s, sl, EMB[:, 1]) - yy), s) for s in np.linspace(0, sl[-1], 900) if np.interp(s, sl, EMB[:, 0]) < 3)[1]; S0, S9 = sorted((s_of(.1), s_of(LK[:, 1].max() - 2))); H = lambda p: float(ground(p[0], p[1])[0])
M['brick'] = mat('Tower brick', (1, 1, 1), .9); lib.brickify(M['brick'], S('#B4623F'), S('#8F4A31'), S('#C9B49C'), 5.2, True); M['concrete'] = mat('Concrete', S('#B9AF9E'), .85, .18, 5.0, .2); k = Mesh()
for s in np.arange(S0 + .5, S9, 1.7): p, _ = along(s, .88); h = H(p); k.tube([Vector((*p, h)), Vector((*p, h + .92))], [.022, .016], 6, 'steel', (1, 1, 1)); k.ball((*p, h + .98), .075, 'ivory', 8, 6, (1, 1, 1))
k.build('Lamps', C['Things']); st = s_of(5.2); T_, az = along(st, -1.75); ta = math.radians(az); k = Mesh(); k.lathe([(.62, -D_), (.62, 1.75)], 40, 'brick', (*T_, 0)); k.lathe([(.60, 1.72), (.98, 1.76), (1.0, 1.80), (1.0, 2.10), (.93, 2.10), (.93, 1.86), (.0, 1.86)], 40, 'concrete', (*T_, 0)); k.lathe([(.46, 1.8), (.46, 2.75), (.56, 2.78), (.56, 2.9), (.0, 3.02)], 32, 'brick', (*T_, 0)); k.lathe([(.60, 2.86), (.62, 2.96), (.0, 3.10)], 32, 'concrete', (*T_, 0)); k.build('Tower', C['Things'])
E_, _ = along(st, 1.0); dv = E_ - T_; L_ = np.hypot(*dv); o = Mesh(); o.box((.8, -.24, 1.62), (L_, .24, 1.74), 'concrete'); [o.box((.8, s_ * .24 - .03, 1.74), (L_, s_ * .24 + .03, 2.02), 'concrete') for s_ in (-1, 1)]; o.box((L_ - .9, -.17, .3), (L_ - .6, .17, 1.66), 'brick'); o.box((1.55, -.13, -D_ + 1), (1.8, .13, 1.66), 'brick'); o = o.build('Footbridge', C['Things']); o.location = (*T_, 0); o.rotation_euler = (0, 0, math.atan2(dv[1], dv[0]))
if H(E_) < 1.6: k = Mesh(); [k.box((-.22, i * .17, 0), (.22, i * .17 + .17, 1.74 - H(E_) - i * .17), 'concrete') for i in range(6)]; o = k.build('Steps', C['Things']); o.location = (*E_, H(E_)); o.rotation_euler = (0, 0, math.atan2(dv[1], dv[0]) - math.pi / 2)
q = random.Random(4); k = Mesh(); JS = s_of(.55)
for i in range(16):
    for j in range(3): p, h = along(JS - i * .27, -.62 - j * .27); a = math.radians(h); cc = S(('#2E6FC0', '#8FA0AE', '#2E6FC0')[j] if i % 8 < 6 else '#F0703A'); n = len(k.v); k.box((-.125, -.125, .0), (.125, .125, .15), 'paint', cc); k.v[n:] = [(p[0] + x_ * math.cos(a) - y_ * math.sin(a), p[1] + x_ * math.sin(a) + y_ * math.cos(a), z_) for x_, y_, z_ in k.v[n:]]
k.build('Jetty', C['Things'], .02)
def rowboat(name, col):
    k = Mesh(); c, d = S(col), mixc(S(col), S('#3A2A1D'), np.array(.45)); n = 14; R = []
    for i in range(n + 1): u = i / n; w = .17 * (1 - max(0, (u - .45) / .55) ** 2.2) * (.80 + .20 * min(1, u * 4)); up = .10 * max(0, (u - .5) / .5) ** 2; X_ = -.5 + u; R.append([(X_, -w, .15 + up), (X_, -w * .72, -.03 + up * .6), (X_, w * .72, -.03 + up * .6), (X_, w, .15 + up)])
    k.grid(R, 'paint', [tuple(c)] * (4 * (n + 1))); [k.tube([Vector(q[e]) for q in R], [.016] * (n + 1), 6, 'paint', c) for e in (0, 3)]; [k.box((x0, -.15, .08), (x0 + .09, .15, .105), 'paint', d) for x0 in (-.36, -.12, .10)]; k.box((-.5, -.13, 0), (-.485, .13, .15), 'paint', c); return k.build(name, C['Things'])
BO = []
for i, col in enumerate(('#E2A62B', '#2B86C8', '#C9343F', '#E27A2C', '#2E7D4F', '#E2A62B', '#2B86C8', '#C9343F')): p, h = along(JS - .3 - i * .52, -2.05); o = rowboat(f'Rowing boat {i}', col); afloat(o, FR, lambda f, p=p, h=h: (p[0], p[1], h + 90 if inside(*(p + .3 * np.array([math.cos(math.radians(h + 90)), math.sin(math.radians(h + 90))]))) and seg(*(p + .3 * np.array([math.cos(math.radians(h + 90)), math.sin(math.radians(h + 90))])), EMB) > 2.05 else h - 90), scale=1.25, phase=i * 1.3); BO.append(o)
def person(i, shirt, legs): k = Mesh(); [k.tube([Vector((0, s * .045, 0)), Vector((0, s * .05, .24))], [.030, .042], 7, 'paint', S(legs)) for s in (-1, 1)]; k.ball((0, 0, .36), .115, 'paint', 10, 8, S(shirt), (.70, .95, 1.35)); k.ball((0, 0, .575), .066, 'paint', 10, 8, S('#8A5A3C')); k.ball((-.012, 0, .60), .068, 'paint', 10, 8, S('#1D1713'), (1, 1, .85)); return k.build(f'Person {i}', PE, shade=True)
PE = bpy.data.collections.new('People'); land.PROTO.children.link(PE); [person(i, a, b) for i, (a, b) in enumerate((('#D85A8A', '#D85A8A'), ('#2E6FC0', '#2B2F3A'), ('#F2C230', '#5A4632'), ('#FFFFFF', '#3A4A5A'), ('#E4562F', '#2B2F3A'), ('#3A9E7E', '#3A9E7E')))]
P = [];
for _ in range(34): s = S9 - q.uniform(.2, 19); p, h = along(s, q.uniform(1.1, 1.9)); P.append((*p, H(p) + .01, math.radians(h + q.choice((0, 180)) + q.gauss(0, 12))))
P = np.array(P); stand('Walkers', C['Things'], PE, P[:, :3], P[:, 3], r.uniform(.95, 1.2, len(P)), r.integers(0, 6, len(P)))
# ------------------------------------------------------------------ afloat: a swan boat, two shikaras, the geese in their line
swan1 = swan(C['Things']); afloat(swan1, FR, lambda f: (1.6 + (f - F0) * .010, 2.1, 6), scale=1.55); sh = [pedal(C['Things'], 'Shikara 1', '#7A4A2A', '#D8342F'), pedal(C['Things'], 'Shikara 2', '#6B4428', '#2F6FC4')]; afloat(sh[0], FR, lambda f: (4.6 - (f - F0) * .008, 5.2, 168), scale=1.35, phase=2); afloat(sh[1], FR, lambda f: (-.8 + (f - F0) * .007, 9.0, 14), scale=1.3, phase=4)
k = Mesh(); W_ = S('#FFFFFF'); k.ball((0, 0, .05), .12, 'paint', 12, 8, W_, (1.45, .8, .72)); k.ball((-.14, 0, .10), .05, 'paint', 8, 6, W_, (1.3, .7, .7)); k.tube([Vector(p) for p in ((.11, 0, .08), (.155, 0, .16), (.15, 0, .24), (.17, 0, .29))], [.038, .028, .025, .026], 8, 'paint', W_); k.ball((.185, 0, .30), .036, 'paint', 8, 6, W_, (1.25, 1, 1)); k.ball((.235, 0, .293), .018, 'paint', 7, 5, S('#F08A24'), (1.6, .9, .6)); G0 = k.build('Goose 0', C['Things'], shade=True); GE = [G0]
for i in range(1, 15): o = bpy.data.objects.new(f'Goose {i}', G0.data); C['Things'].objects.link(o); GE.append(o)
gp = lambda u: (-3.6 + 2.4 * math.sin(u * .55), 1.3 + u * .62)
for i, o in enumerate(GE): afloat(o, FR, lambda f, i=i: (lambda u: (*gp(u), math.degrees(math.atan2(gp(u - .1)[1] - gp(u)[1], gp(u - .1)[0] - gp(u)[0]))))(i * .62 + 1.2 - (f - F0) * .0045), scale=1.0, bob=.012, period=33, phase=i * .9)
[setattr(o, 'visible_shadow', False) for o in [swan1, *sh, *BO, *GE, bpy.data.objects['Tower'], bpy.data.objects['Footbridge']]]      # their shadows would lie on the bed like dark fish
# ------------------------------------------------------------------ the island with trees and the wind wheel; a white dome on the hill
k = Mesh(); k.tube([Vector((ISL[0] + .5, ISL[1], .2)), Vector((ISL[0] + .5, ISL[1], 2.5))], [.05, .03], 8, 'ivory', (1, 1, 1)); k.build('Wind wheel mast', C['Things']); k = Mesh(); [k.box((-.035, -.02, .05), (.035, .02, .92), 'ivory', (1, 1, 1)) for _ in (0,)]; blade = k.build('Blade 0', C['Things'])
for i in range(3):
    o = blade if not i else bpy.data.objects.new(f'Blade {i}', blade.data); i and C['Things'].objects.link(o); o.location = (ISL[0] + .5, ISL[1] - .08, 2.5)
    for f in (F0, F1): o.rotation_euler = (0, i * TAU / 3 + (f - F0) * .045, 0); o.keyframe_insert('rotation_euler', frame=f)
    kit_fc = o.animation_data.action; [setattr(kp, 'interpolation', 'LINEAR') for fc in (kit_fc.fcurves if hasattr(kit_fc, 'fcurves') else kit_fc.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves) for kp in fc.keyframe_points]
dx, dy = 27.0, 74.0; dz = float(hills(np.array([dx]), np.array([dy]))[0][0]); k = Mesh(); k.lathe([(1.0, -.6), (1.0, .7), (1.15, .72), (1.12, 1.1), (.85, 1.7), (.35, 2.1), (.06, 2.3), (.03, 2.8)], 24, 'ivory', (dx, dy, dz), (1, 1, 1)); k.build('White dome', C['Things'], shade=True)
# ------------------------------------------------------------------ trees: a real forest on the right shore, avenue trees on the bank, single trees on the golf course
T = tree_types(); P, cell = [], {}
def put(x0, y0, gap, z, s):
    i, j = int(x0 // 1.2), int(y0 // 1.2)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for p in cell.get((i + a, j + b), ()):
                if (p[0] - x0) ** 2 + (p[1] - y0) ** 2 < gap * gap: return
    p = (x0, y0, z, s); cell.setdefault((i, j), []).append(p); P.append(p)
for s in np.arange(S0 + .25, S9, .92): p, _ = along(s + r.normal(0, .08), 2.45); put(*p, .3, H(p) - .02, r.uniform(.105, .135))
Q = np.concatenate([np.stack([r.uniform(-17, 17, 26000), r.uniform(.25, YB - .2, 26000)], 1), np.stack([r.choice((-1, 1), 34000) * r.uniform(17, XE - .3, 34000), r.uniform(.25, YB - .2, 34000)], 1)]); z, I, E, N = ground(Q[:, 0], Q[:, 1])
for (x0, y0), z_, i_, e_, n_ in zip(Q, z, I, E, N):
    if i_: 
        if z_ > .1: put(x0, y0, .52, z_, r.uniform(.07, .10))
    elif e_ < n_:
        if e_ > 3.1 and fbm(np.array([x0 * .22]), np.array([y0 * .22]), 31, 3)[0] < .49: put(x0, y0, .72, z_, r.uniform(.10, .15))
    elif n_ > .34: put(x0, y0, .60 if abs(x0) < 17 else .82, z_, r.uniform(.10, .165) * (1.0 if y0 > 1.2 else .9))
for _ in range(5200):
    y0 = YB + 34 * r.uniform() ** 1.5; x0 = r.uniform(-1, 1) * (20 + .55 * y0); put(x0, y0, .95, float(hills(np.array([x0]), np.array([y0]))[0][0]) - .05, r.uniform(.12, .17))
P = np.array(P); n = len(P); print('trees', n); stand('Trees', C['Plants'], T, P[:, :3], r.uniform(0, TAU, n), P[:, 3], r.choice(6, n, p=(.30, .28, .09, .19, .12, .02)), .02)
G = grass_types(); L = []; [L.append((x_, y_)) for x_, y_ in np.stack([r.uniform(-16.8, 16.8, 9000), 5 * r.uniform(size=9000) ** 2 + .02], 1)]; L = np.array(L); z, I, E, N = ground(L[:, 0], L[:, 1]); k_ = ~I & (((E < N) & (E > 2.2)) | ((E >= N) & (N > .1))); L = np.c_[L, z][k_]; stand('Grass', C['Plants'], G, L, r.uniform(0, TAU, len(L)), r.uniform(.11, .22, len(L)), r.integers(0, 3, len(L)), .06)
L = []                                                           # the round stones of the bank: dense near the cut, down into the water
for _ in range(9000): s = S9 + .5 - 22 * r.uniform() ** 1.5; p, h = along(clamp(s, 0, sl[-1]), r.uniform(-1.0, .80)); L.append((p[0], p[1], H(p) - .02)) if p[1] > .03 else None
L = np.array(L); n = len(L); stand('Bank stones', C['Plants'], pebble_types(), L, r.uniform(0, TAU, n), r.uniform(.16, .30, n), r.integers(0, 5, n))
# ------------------------------------------------------------------ camera, light
CAM = pose_of([(F0, (-.6, 9.0, -1.0), 39.0, -15, 50), (524, (-.4, 4.6, -.9), 28.5, -13, 33), (560, (-.2, 0, -1.4), 20.8, -9, 16.0), (668, (0, 0, -1.5), 19.0, 3, 11.0), (F1, (.2, 0, -1.2), 17.2, 8, 9.6)])
parts.bake('Camera L', SC, C['Studio'], CAM, F0, F1, None, (.5, 4000)); soft_sky(SC, 'Morning', .95, '#FFE7C4', '#A9D3D6', '#4C93A8'); air('table', '#FFE3B6', 30, 105, 1.0); air('hill', '#E9DDC2', 60, 165, .72)
parts.light('Sun', SC, 'SUN', (-46, -40, 50), (0, 0, 0), 4.3, colour='#FFEDD0', angle=2.0); parts.light('Fill', SC, 'AREA', (6, -26, 9), (0, 0, -3), 1500, 16, '#E4F5FF', glossy=False)
key_values(FR); px = {n: {f: kit.pixel('Camera L', f, p(f)) for f in FR} for n, p in {'top': lambda f: (W0 + .5, 0, 0), 'mud': lambda f: (W0 + 2.2, 0, lvl(f)), 'bed': lambda f: (0, 0, float(zb.min())), 'waterR': lambda f: (4.6, 0, lvl(f) / 2), 'mudR': lambda f: (3.2, 0, (lvl(f) + bedline(3.2)) / 2)}.items()}
json.dump(px, open(os.path.join(HERE, 'lake_points_v2.json'), 'w')); parts.finish([SC], 'lake2.blend', exposure=.10)
