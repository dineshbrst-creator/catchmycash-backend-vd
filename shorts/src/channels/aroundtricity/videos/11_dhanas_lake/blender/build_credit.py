"""B, the twist (reel frames 1040-1364): the power is made here, but the credit for it sits in other bills. Dusk on the same lake: light runs through the panels and over the water to an electricity bill as high as a house; its credit line lights up. Then fourteen small offices come up out of the lake, one golden one in front of them, and at the end a small bill with a tick hangs over each of the fifteen.
Real: the credit was adjusted in the bills of fourteen Forest Department buildings and one building of the UT Secretariat (government presentation, February 2023). Illustration: everything you see here but the lake and the plant; the houses are symbols, not the real buildings, and their place on the water says nothing about where those stand. No amount, no number, no account is on the bill.
  blender -b --python build_credit.py  ->  credit.blend, credit_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, real, lake, spray, town
from lib import settle
from land import *
from real import *
F0, F1 = 1040, 1364; SC, C = land.scene('B Bills', F0, F1); FR = range(F0, F1 + 1); setup(); ground_mat(); water_mat(film=lambda f: .55, ior=1.45, calm=.70, tint='#3E5240', green='#66784F', deep='#3C5A45'); town.materials(); spray.spray_mat(); SUN = (243.0, 3.0)
CREDIT, SEAL, COUNT, GOLD, LAKE, ALL = 1084, 1121, (1147, 1198), 1217, 1294, (1324, 1354)      # the words: credit, adjust, fourteen buildings, one more, one lake, fifteen bills
# ------------------------------------------------------------------ light in the panels, then a ring over the water; twice
pulse(lambda f: lerp(-44.0, 60.0, clamp((f - 1044) / 16, 0, 1.0)) if f < 1200 else lerp(-44.0, 60.0, clamp((f - 1284) / 20, 0, 1.0)), along=(1.0, .08), width=2.6, tail=17.0, strength=34.0, colour='#FFB020')
RAD = lambda f: lerp(30.0, 120.0, clamp((f - 1054) / 36, 0, 1.0)) if f < 1200 else lerp(30.0, 124.0, clamp((f - 1296) / 56, 0, 1.0)); ring(RAD, lambda f: 3.6 * smooth((f - 1054) / 4) * (1 - smooth((f - 1080) / 12)) + 4.4 * smooth((f - 1297) / 5) * (1 - smooth((f - 1342) / 12)))
NEAR = lambda a, b: 84 < a < 190 and abs(b - 8) < 70; lake.world(C, F0, F1, SUN, box=((-345, 150), (-330, 130)), lower=True, life=False, clear=NEAR)
# ------------------------------------------------------------------ the bill
BX, BY = 62.0, 5.0; e, cr, seal, tot = town.bill(C['Things']); e.location = (BX, BY, 0); up = lambda f: lerp(-15.5, .1, settle((f - 1050) / 22)) if f < 1138 else lerp(.1, -16.0, smooth((f - 1140) / 13) ** 1.4)
for f in FR:
    e.location.z = up(f) + .05 * math.sin(f * .11); e.rotation_euler = (0, .012 * math.sin(f * .07), 0); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
    k = settle((f - CREDIT + 4) / 13) if f > CREDIT - 5 else 0.0; cr.scale = (max(.001, k),) * 3; cr.keyframe_insert('scale', frame=f); u = (f - SEAL + 4) / 5; s = 0.001 if u <= 0 else lerp(2.6, 1.0, min(1, u) ** 2) + (.10 * math.exp(-(f - SEAL - 1) / 3.0) * math.cos((f - SEAL) * 1.3) if u > 1 else 0); seal.scale = (s,) * 3; seal.rotation_euler = (lerp(-.9, .22, smooth(u)), 0, 0); [seal.keyframe_insert(k_, frame=f) for k_ in ('scale', 'rotation_euler')]
for i, o in enumerate(tot):                                      # the credit makes the last bar shorter: symbolic, no amount
    t = SEAL + 3 + (19 - i)
    if i > 8: o['gone'] = t
for o in [e] + list(e.children_recursive):                       # under water nothing of it may show in a reflection
    for f, h in ((F0, True), (1049, False), (o.get('gone', 1156), True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
# ------------------------------------------------------------------ fourteen offices left and right of a free lane, the golden one in the lane
T = [town.office(k, 3 + k, land.PROTO) for k in range(4)]; q = random.Random(21); H = []; PLACES = []
for x, ys in ((45.0, (11.5, 22.0)), (56.5, (14.5, 25.0)), (68.0, (11.5, 21.5)), (79.5, (13.0,))): PLACES += [(x + q.uniform(-.8, .8), BY + 1 + s * y) for y in ys for s in (-1, 1)]
PLACES = PLACES[:14]; order = sorted(range(14), key=lambda i: (PLACES[i][0] + .35 * abs(PLACES[i][1] - 6), PLACES[i][1])); kinds = [0, 2, 1, 3, 2, 0, 3, 1, 0, 2, 1, 3, 2, 0]; pts = {}
def splash_ring(name, x, y, w, d, t, seed, n=3600, big=1.0):              # drops thrown up along the edge of the raft when it breaks through the surface
    r = np.random.default_rng(seed); u = r.uniform(0, 2 * (w + d), n); px = np.where(u < d, u - d / 2, np.where(u < d + w, d / 2, np.where(u < 2 * d + w, d / 2 - (u - d - w), -d / 2))); py = np.where(u < d, -w / 2, np.where(u < d + w, u - d - w / 2, np.where(u < 2 * d + w, w / 2, w / 2 - (u - 2 * d - w)))); out = np.c_[px / (d / 2), py / (w / 2)]; out /= np.linalg.norm(out, axis=1)[:, None]; v = big * (1.0 + 7.4 * r.random(n) ** 2.2) * (.55 + .45 * np.sin(u * 2.1 + seed) * np.sin(u * .9 + 2 * seed))
    V = np.c_[out * (v * r.uniform(.05, .48, n))[:, None], v]; k = np.full(n, .5); tr = np.full(n, 9.0); p = np.c_[x + px, y + py, np.full(n, .02)]; L, _ = spray.life(p, V, k, tr, k); return spray.cloud(name, C['Water'], dict(p=p, v=V, k1=k, tr=tr, k2=k, L=L, ph=0 * L, t0=t + r.uniform(0, 8, n), r=.012 * np.exp(r.uniform(0, 1.5, n))), 'Spray', once=True)
def foam(name, x, y, w, d, t, hold=26):
    h = lib.empty(name + ' home', C['Water']); foam_patch(name, C['Water'], h, x, y, d * .82, w * .80, z=.03, n=60)
    for f, z in ((F0, -.3), (t - 1, -.3), (t + 1, 0.0), (t + hold, 0.0), (t + hold + 12, -.12)): h.location.z = z; h.keyframe_insert('location', frame=f)
foam_mat(); splash_ring('Bill splash', BX, BY, 11, 6, 1051, 5, 24000, 1.45); foam('Bill foam', BX, BY, 11, 6, 1052); splash_ring('Bill down', BX, BY, 11, 6, 1147, 6, 9000)
def rise(o, t, top, lit, frames, size=1.0):
    """comes up like a cork, bobs, then its windows light up"""
    for f in frames: k = settle((f - t) / 20) if f > t else 0.0; o.location.z = lerp(-top - .8, 0.0, k) + .045 * math.sin(f * .10 + t); o.keyframe_insert('location', frame=f)
    for f, h in ((F0, True), (t, True), (t + 1, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
    for f in frames: on = smooth((f - t - lit) / 9); fl = 1 if f > t + lit + 9 else (.35 + .65 * ((f * 7 + t) % 5 > 1)); o.color = (on * fl, max(0.0, 1 - abs(f - t - lit - 4) / 14), 0, 1); o.keyframe_insert('color', frame=f)
for n_, i in enumerate(order):
    (x, y), (me, (w, d, top)) = PLACES[i], T[kinds[n_]]; t = round(lerp(COUNT[0], COUNT[1] - 4, n_ / 13)); o = bpy.data.objects.new(f'Office {n_ + 1}', me); C['Things'].objects.link(o); o.location = (x, y, 0); o.rotation_euler[2] = math.atan2(6 - y, 128 - x) * .55 + q.uniform(-.03, .03); rise(o, t, top, 9, range(t - 1, F1 + 1)); splash_ring(f'Splash {n_}', x, y, w + 2.2, d + 3, t + 1, 40 + n_); foam(f'Foam {n_}', x, y, w + 2.2, d + 3, t + 1); H.append((x, y, top, t)); pts[f'b{n_ + 1}'] = (x, y, top + .6)
GX, GY = 90.0, 6.0; g_, top = town.golden(C['Things']); g_.location = (GX, GY, 0); rise(g_, GOLD, top, 10, range(GOLD - 1, F1 + 1)); splash_ring('Golden splash', GX, GY, 11.4, 11, GOLD + 1, 77, 20000, 1.3); foam('Golden foam', GX, GY, 11.4, 11, GOLD + 1, 34); H.append((GX, GY, top, GOLD)); pts['gold'] = (GX, GY, top + .6)
# ------------------------------------------------------------------ fifteen small bills with a tick, when the ring of light has passed the house
for i, (x, y, top, t) in enumerate(H):
    t1 = round(lerp(ALL[0], ALL[1] - 6, i / 14)); b = town.small_bill(C['Things'], f'Small bill {i + 1}', (x + 1.2, y, top + 1.5), 1.95 if i < 14 else 2.2)
    for f in range(t1 - 1, F1 + 1): k = settle((f - t1) / 13) if f > t1 else 0.001; s = (1.95 if i < 14 else 2.2) * max(.001, k); b.scale = (s,) * 3; b.location.z = top + 1.3 + .18 * math.sin(f * .13 + i); b.rotation_euler[2] = lerp(-2.2, 0, smooth((f - t1) / 12)) + math.atan2(6 - y, 134 - x) * .6; [b.keyframe_insert(k_, frame=f) for k_ in ('scale', 'location', 'rotation_euler')]
    for c_ in b.children:
        for f, h in ((F0, True), (t1, False)): c_.hide_render = h; c_.keyframe_insert('hide_render', frame=f)
    pts[f's{i + 1}'] = (x + 1.2, y, top + 1.5 + 2.2)
# ------------------------------------------------------------------ evening light, camera
haze(('leaf', 'bark', 'ground'), lambda f: .9, SUN[0], SUN[1], 900.0, sunny=(1.10, .50, .24), shade=(.17, .16, .24), most=.86)
morning(SC, SUN[0], SUN[1], sky=.070, sun=5.2, colour='#FF9A56', disc=170, cloud=.95, haze=1.2, rich=1.0, amb=(1.7, 1.9, 2.6))
k_ = parts.light('Front light', SC, 'AREA', (150, -26, 44), (70, 6, 3), 52000.0, 46.0, '#FFD9B4', glossy=False); k_.visible_camera = False; k2 = parts.light('Bill light', SC, 'AREA', (84, 14, 15), (BX, BY, 6.6), 900.0, 7.0, '#FFF0DA', glossy=False); k2.visible_camera = False
for f, e_ in ((F0, 0.0), (1052, 0.0), (1064, 2600.0), (1138, 2600.0), (1150, 0.0)): k2.data.energy = e_; k2.data.keyframe_insert('energy', frame=f)
KEYS = [(F0, (92.0, 20.0, 12.0), (4, -1, -1.0), 50.0), (1052, (88.0, 14.0, 9.6), (34, 2, 2.4), 51.0), (1070, (81.6, 6.6, 6.9), (62, 5.0, 6.4), 47.0), (1096, (79.4, 5.6, 6.9), (62, 5, 6.7), 46.0), (1134, (78.6, 5.0, 7.0), (62, 5, 6.7), 46.0), (1150, (98.0, 5.2, 16.5), (58, 5.6, 2.6), 53.0), (1168, (114.0, 5.8, 25.0), (61, 6, .9), 55.0), (1206, (117.0, 6.0, 26.0), (61, 6, .9), 55.0), (1236, (118.0, 7.2, 17.0), (86, 6, 5.0), 51.0), (1276, (115.5, 8.8, 15.5), (86, 6, 5.6), 50.0), (1304, (121.0, 7.0, 27.0), (57, 6, .8), 55.5), (F1, (126.0, 6.0, 32.0), (53, 6, 2.2), 55.5)]
parts.bake('Camera B', SC, C['Studio'], lake.path(KEYS), F0, F1, None, (.3, 5000))
for f, x in ((F0, 1.0), (1100, 1.0), (1160, 1.08), (F1, 1.08)): SC.cycles.film_exposure = x; SC.cycles.keyframe_insert('film_exposure', frame=f)
pts.update(bill=(BX, BY, 13.2), foot=(BX, BY, 0.0), plant=(0, 0, .5)); json.dump({n: {f: [round(v) for v in kit.pixel('Camera B', f, p)[:2]] for f in FR} for n, p in pts.items() if n[0] != 's'}, open(os.path.join(HERE, 'credit_points.json'), 'w'), separators=(',', ':'))
key_values(FR); wet.bloom(SC, 2.2, .24, .6); SC['blur'] = f'{F0}-{F1}'; parts.finish([SC], 'credit.blend', view='AgX', look='AgX - Medium High Contrast', shutter=.18)
