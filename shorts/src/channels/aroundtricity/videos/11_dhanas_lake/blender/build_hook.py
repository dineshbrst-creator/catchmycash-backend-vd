"""H, the opening (reel frames 0-120): what is floating on this lake? A misty winter morning on Dhanas Lake: the giant round plant lies in the fog like a gold mirror, the light runs over it, then the camera shoots up until it looks straight down (north at the top, 320 m wide) and the real satellite map takes over.
  P: the answer in daylight, out of the same world.
  blender -b --python build_hook.py  ->  hook.blend, hook_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, real
from lib import Mesh
from land import *
from real import *
F0, F1 = 0, 124; SC, C = land.scene('H Hook', F0, F1); FR = range(F0, F1 + 1); setup(); ground_mat(); DAY = lambda f: smooth((f - 76) / 30); water_mat(film=DAY, ior=1.62, calm=.30); r = np.random.default_rng(8); SUN = (116.0, 6.5); RISE = lambda f: 5.2 + 3.0 * smooth((f + 12) / 70)
# ------------------------------------------------------------------ land: fine near the lake, coarse to the horizon
ax = lambda a, b: np.concatenate([a - np.geomspace(1.2, 1900, 120)[::-1], np.arange(a, b, 1.1), b + np.geomspace(1.2, 1900, 120)])
x, y = ax(-190, 175), ax(-300, 300); X, Y = np.meshgrid(x, y); Z, I, D, RD, RV = ground(X, Y); n = fbm(X * .06, Y * .06, 5); W = west(X, Y)
c = mixc(S('#3E4326'), S('#6B6A3C'), n); c = mixc(c, mixc(S('#8A7F5A'), S('#5F6B35'), n), sm((9 - D) / 7) * ~I); c = mixc(c, S('#7A7263'), sm((1.6 - D) / 1.0) * ~I); c = mixc(c, S('#8B8168'), sm((14 - RV) / 6) * ~I); c = mixc(c, S('#4A4A48'), sm((4.0 - RD) / .5) * ~I); c = mixc(c, S('#9A8F78'), sm((5.4 - RD) / .5) * sm((RD - 3.9) / .3) * ~I); c = mixc(c, S('#27332A'), sm(D / 1.5) * I); bank_ = seg(X, Y, DAM); c = mixc(c, mixc(S('#8E8672'), S('#B3AA94'), n), sm((8.0 - bank_) / 1.0) * ~I); c = mixc(c, S('#C2B79E'), sm((1.7 - bank_) / .4) * ~I); near_b = sm((30 - np.hypot(X + 74, Y - 34)) / 12) * sm((RD - 6.5) / 4); wood = sm((W - 6) / 10) * sm((D - 5) / 8); c = mixc(c, mixc(S('#25331F'), S('#3B472A'), n), wood * ~I * sm((RD - 6) / 5) * (bank_ > 9) * .9); c = mixc(c, mixc(S('#A99C80'), S('#7F7A5E'), n), sm((3.6 - D) / 1.2) * ~I * (W > 0) * (1 - near_b)); c = mixc(c, mixc(S('#3E4326'), S('#57552F'), n), near_b * ~I * 1.0); Z = np.where((bank_ < 8.0) & ~I, np.minimum(1.5, .10 + D * .55), Z)
height_mesh('Land', C['Land'], x, y, Z, 'ground', c); w = np.linspace(-460, 460, 24); height_mesh('Lake', C['Water'], w, w, 0 * np.zeros((24, 24)), 'water', np.zeros((24, 24, 3)))
# ------------------------------------------------------------------ the plant, its bridge, a second small raft beside it
modules, rows = plant(C['Things']); bridge(C['Things'])
# ------------------------------------------------------------------ forest: dense round the lake, thinner far away (the mist hides it), a row of trees along the road
T = forest_types(); P, cell = [], {}
def put(a, b, gap, s):
    i, j = int(a // 6), int(b // 6)
    for p in (q for u in (-1, 0, 1) for v in (-1, 0, 1) for q in cell.get((i + u, j + v), ())):
        if (p[0] - a) ** 2 + (p[1] - b) ** 2 < gap * gap: return
    cell.setdefault((i, j), []).append((a, b)); P.append((a, b, s))
Q = np.stack([r.uniform(-190, 430, 78000), r.uniform(-430, 430, 78000)], 1); I_, D_, R_, V_ = where(Q[:, 0], Q[:, 1]); I_ = I_ | (seg(Q[:, 0], Q[:, 1], DAM) < 10); W_ = west(Q[:, 0], Q[:, 1]); thick = fbm(Q[:, 0] * .02, Q[:, 1] * .02, 77); high = np.clip(fbm(Q[:, 0] * .028, Q[:, 1] * .028, 31, 4) * 1.9 - .45, 0, 1)
off_ = np.abs((np.degrees(np.arctan2(Q[:, 0] + 40, Q[:, 1] - 18)) - 117 + 180) % 360 - 180); high = high * np.clip((off_ - 7) / 14, 0, 1) - .34 * np.clip((15 - off_) / 9, 0, 1) * (Q[:, 0] > 20)       # a gap in the forest where the sun comes up
for k_i, (q, i, d, rd, rv, wd, t) in enumerate(zip(Q, I_, D_, R_, V_, W_, thick)):
    if i or rd < 6.5 or rv < 13 or d < (3.2 if wd > 0 else 99) or (d < 9 and r.uniform() < .5): continue
    if wd < 0 and r.uniform() < .55: continue
    if -105 < q[0] < -40 and -40 < q[1] < 75 and wd > 0: continue        # the bank below the camera stays open
    put(*q, 4.1 + 2.6 * (1 - t), r.uniform(.72, 1.18) * (.72 if d < 12 else 1) * float(.78 + .75 * high[k_i]))
Q = np.stack([r.uniform(430, 1700, 30000), r.uniform(-900, 700, 30000)], 1); [put(*q, 8.5, r.uniform(1.0, 1.45)) for q in Q if abs((q[1] + .488 * q[0])) < 180 + .62 * q[0]]
P = np.array(P); n = len(P); z = ground(P[:, 0], P[:, 1])[0]; print('trees', n); stand('Forest', C['Plants'], T, np.c_[P[:, :2], z - .1], r.uniform(0, TAU, n), P[:, 2][:, None] * np.c_[r.uniform(.9, 1.12, n), r.uniform(.9, 1.12, n), r.uniform(.85, 1.15, n)], r.choice(7, n, p=(.20, .17, .17, .12, .12, .13, .09)), .006)
# scrub under the trees at the water's edge, reeds on the near bank and in tufts all along the shore
G = reed_types(); Q = np.stack([r.uniform(-120, 140, 60000), r.uniform(-130, 90, 60000)], 1); I_, D_, R_, V_ = where(Q[:, 0], Q[:, 1]); near_ = np.hypot(Q[:, 0] + 74, Q[:, 1] - 34) < 26; clump = fbm(Q[:, 0] * .09, Q[:, 1] * .09, 12); k_ = (R_ > 5) & (((D_ < 2.4) & (clump > .52)) | ((D_ < 13) & near_ & (clump > .36) & ~I_) | (I_ & (D_ < 1.8) & near_ & (clump > .47))); L = Q[k_][:5200]; q_ = r.normal(0, 1, (26000, 2)) * (15, 12) + (-74, 34); i_, d_, r_, _ = where(q_[:, 0], q_[:, 1]); q_ = q_[~i_ & (d_ < 7) & (r_ > 5) & (fbm(q_[:, 0] * .13, q_[:, 1] * .13, 12) > .40)][:2300]; L = np.r_[L, q_]; z = np.maximum(ground(L[:, 0], L[:, 1])[0], -.25); stand('Reeds', C['Plants'], G, np.c_[L, z], r.uniform(0, TAU, len(L)), r.uniform(.45, .95, len(L)), r.integers(0, 5, len(L)), .035)
Q = np.stack([r.uniform(-120, 145, 9000), r.uniform(-130, 95, 9000)], 1); I_, D_, R_, _ = where(Q[:, 0], Q[:, 1]); k_ = ~I_ & (D_ > 1.2) & (D_ < 11) & (R_ > 6) & (west(Q[:, 0], Q[:, 1]) > 0) & (np.hypot(Q[:, 0] + 80, Q[:, 1] - 38) > 34) & (seg(Q[:, 0], Q[:, 1], DAM) > 10); L = Q[k_][:1500]; z = ground(L[:, 0], L[:, 1])[0]; stand('Scrub', C['Plants'], T, np.c_[L, z - .5], r.uniform(0, TAU, len(L)), r.uniform(.16, .36, len(L)), r.choice((0, 4, 6), len(L)), .01)
# ------------------------------------------------------------------ life: birds that cross the sun, white geese on the water, two people on the plant (they show how big it is), lamps on the bank
B = bird_types(); q = random.Random(12); s_ = sun_dir(*SUN); cross = Vector((s_.y, -s_.x, 0)).normalized(); fl = []
CAM0 = Vector((-1, -5, 3)) + kit.basis(-117.0, 8.6)[2] * 96
for i in range(11): row = abs(i - 4); at = CAM0 + s_ * 74 + Vector((0, 0, 3.2)) - cross * (-17.5 - 2.6 * row * .8 + q.gauss(0, .4)) * 1.0 + Vector((s_.x, s_.y, 0)) * ((i - 4) * 2.4 + q.gauss(0, .5)) + Vector((0, 0, q.gauss(0, .5) + .3 * row)); fl.append((tuple(at), tuple(-cross * 10.5 + Vector((0, 0, .5))), q.uniform(0, TAU), q.uniform(1.05, 1.3)))
flock('Flock', C['Things'], B, fl)
k = Mesh(); W0 = S('#F4F4F0'); k.ball((0, 0, .06), .23, 'bird', 14, 10, W0, (1.5, .82, .72)); k.tube([Vector(p) for p in ((.24, 0, .13), (.33, 0, .30), (.32, 0, .50), (.37, 0, .60))], [.075, .05, .045, .05], 10, 'bird', W0); k.ball((.39, 0, .62), .065, 'bird', 10, 8, W0, (1.25, 1, 1)); k.tube([Vector((.45, 0, .615)), Vector((.55, 0, .59))], [.032, .014], 7, 'bird', S('#E08A2A')); G0 = k.build('Goose 0', C['Things'], shade=True)
for i in range(9): o = G0 if not i else bpy.data.objects.new(f'Goose {i}', G0.data); i and C['Things'].objects.link(o); a, b = -48.5 - 1.35 * i + q.gauss(0, .5), 2.0 + 1.15 * i + q.gauss(0, .7); o.rotation_euler[2] = 2.3 + q.gauss(0, .25); [(setattr(o, 'location', (a - .0075 * f, b + .0085 * f, .012 * math.sin(f * .13 + i))), o.keyframe_insert('location', frame=f)) for f in range(F0, F1 + 1, 4)]
person('Visitor 1', C['Things'], (*ROT((-36.0, 4.0)), .30), 1.4, '#E4572E', arm=.0); person('Visitor 2', C['Things'], (*ROT((-36.4, 5.3)), .30), 2.2, '#F2F2EE', '#3A4A66', arm=.8)
i = np.argsort(ROAD[:, 1]); k = Mesh()
for yy in np.arange(-110, 200, 22.0): xx = float(np.interp(yy, ROAD[i, 1], ROAD[i, 0])) + 5.6; k.tube([Vector((xx, yy, 1.0)), Vector((xx, yy, 6.6)), Vector((xx + .5, yy, 7.2)), Vector((xx + 1.5, yy, 7.3))], [.08, .055, .045, .04], 8, 'lamp'); k.box((xx + 1.2, yy - .12, 7.2), (xx + 1.9, yy + .12, 7.32), 'lamp')
k.build('Lamps', C['Things']); [setattr(parts.car_mesh(f'Car {i}', C['Things'], col), 'location', (float(np.interp(yy, ROAD[np.argsort(ROAD[:, 1]), 1], ROAD[np.argsort(ROAD[:, 1]), 0])) + dx, yy, 1.28)) for i, (yy, dx, col) in enumerate(((118, 1.6, '#D8D8D4'), (182, -1.6, '#8E1F1F'), (-66, 1.5, '#3A4A5A')))] if 'car' in M else None
# ------------------------------------------------------------------ mist, sky, camera
mist(C['Studio'], density=lambda f: lerp(lerp(.085, .0215, smooth((f + 6) / 66)), .0022, smooth((f - 66) / 38)), near=((-.896, .443), 40, 72, .30)); haze(('leaf', 'bark', 'ground'), lambda f: 1 - DAY(f) if f < 200 else .16, SUN[0], 5.0, 2300.0)
morning(SC, SUN[0], RISE, sky=.078, sun=5.6, colour='#FFA052', disc=260, day=DAY, amb=(1.7, 2.1, 3.0))
K = [(0, (-1, -5, 4.0), 98, -117.0, 7.6, 54.0), (40, (-1, -4, 3.6), 90, -115.5, 8.6, 54.0), (74, (-1, -3, 2.6), 83, -113.0, 11.0, 54.0), (84, (-1, -2, 1.0), 92, -106.0, 26.0, 53.0), (92, (0, -1, 0), 123, -88.0, 49.0, 51.0), (100, (0, 0, 0), 186, -47.0, 73.0, 48.5), (107, (0, 0, 0), 262, -14.0, 87.0, 46.8), (114, (0, 0, 0), 377, 0.0, 90.0, 46.0), (F1, (0, 0, 0), 377 * math.exp(.065 * (F1 - 114)), 0.0, 90.0, 46.0)]
Xk = [k[0] for k in K]; Zk = [kit.pchip(Xk, v) for v in ([k[1][0] for k in K], [k[1][1] for k in K], [k[1][2] for k in K], [math.log(k[2]) for k in K], [k[3] for k in K], [k[4] for k in K], [k[5] for k in K])]
parts.bake('Camera H', SC, C['Studio'], lambda f: ((Zk[0](f), Zk[1](f), Zk[2](f)), math.exp(Zk[3](f)), Zk[4](f), Zk[5](f), Zk[6](f), math.exp(Zk[3](f))), F0, F1, 1.6, (.5, 5000))
for f, e in ((0, 1.08), (45, 1.0), (74, .98), (84, 1.25), (93, 1.52), (102, 1.42), (112, 1.35), (F1, 1.35)): SC.cycles.film_exposure = e; SC.cycles.keyframe_insert('film_exposure', frame=f)
# ------------------------------------------------------------------ P, the answer (reel frames 281-441): the satellite picture dives on into the bright morning, down to the rows of panels, where the sun runs over the glass. The same world, its own sun and camera
P0, P1 = 281, 441; SP = bpy.data.scenes.new('P Panels'); SP.render.fps = 30; SP.frame_start, SP.frame_end = P0, P1; CP = bpy.data.collections.new('Studio P'); SP.collection.children.link(CP); [SP.collection.children.link(C[n_]) for n_ in ('Land', 'Water', 'Things', 'Plants')]
morning(SP, 136.0, 27.0, sky=.050, sun=4.8, colour='#FFEBCB', disc=60, cloud=.85, haze=.9, rich=.30)
KP = [(272, (0, 0, 0), 377 * math.exp(.065 * 14), 0.0, 90.0, 46.0), (286, (0, 0, 0), 377, 0.0, 90.0, 46.0), (292, (0, 0, .5), 236, -14.0, 84.0, 46.0), (300, (3, -3, .6), 106, -56.0, 60.0, 48.0), (310, (5, -6, .7), 46, -106.0, 33.0, 50.0), (322, (6.0, -8.0, .8), 26, -128.0, 18.5, 52.0), (345, (9.0, -11.0, .8), 20.5, -136.0, 14.5, 52.0), (P1, (24.0, -25.0, .8), 18.5, -141.0, 13.0, 52.0)]
Xp = [k[0] for k in KP]; Zp = [kit.pchip(Xp, v) for v in ([k[1][0] for k in KP], [k[1][1] for k in KP], [k[1][2] for k in KP], [math.log(k[2]) for k in KP], [k[3] for k in KP], [k[4] for k in KP], [k[5] for k in KP])]
parts.bake('Camera P', SP, CP, lambda f: ((Zp[0](f), Zp[1](f), Zp[2](f)), math.exp(Zp[3](f)), Zp[4](f), Zp[5](f), Zp[6](f), math.exp(Zp[3](f)) * .92), P0, P1, 2.4, (.3, 5000))
for f, e in ((P0, 1.35), (296, 1.28), (312, 1.05), (P1, 1.0)): SP.cycles.film_exposure = e; SP.cycles.keyframe_insert('film_exposure', frame=f)
wet.bloom(SP, 1.9, .28, .6); SP['blur'] = f'{P0}-{P1}'
key_values(list(FR) + list(range(P0, P1 + 1))); json.dump({n: {f: kit.pixel('Camera H', f, p) for f in FR} for n, p in {'mid': (0, 0, .5), 'n': (*ROT((0, 36.2)), .3), 's': (*ROT((0, -36.2)), .3), 'w': (*ROT((-38, 0)), .3), 'e': (*ROT((38, 0)), .3)}.items()}, open(os.path.join(HERE, 'hook_points.json'), 'w'))
wet.bloom(SC, 2.2, .22, .6); SC['blur'] = f'64-{F1}'; SC.cycles.volume_bounces = 1; SC.cycles.volume_step_rate = 1.0; parts.finish([SC, SP], 'hook.blend', view='AgX', look='AgX - Medium High Contrast')
