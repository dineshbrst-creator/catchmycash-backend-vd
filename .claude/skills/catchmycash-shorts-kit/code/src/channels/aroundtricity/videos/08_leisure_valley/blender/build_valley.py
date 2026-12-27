"""V, the whole valley on the studio table (reel frames 720-960, 1200-1430, 1503-1667): the map becomes a model, the city goes away in a wave, the cut land shows the valley, gardens and city come back round it,
the green belt starts in Sector 1, the seasonal stream near Sector 3, both run down to Sector 53.
blender -b --python build_valley.py   ->  valley.blend        The scene frame is the reel frame. An illustration: the valley is drawn deeper than it is, houses, trees and flower beds are invented."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
import numpy as np
from mathutils import Vector
import lib, kit, parts
SC = lib.start(30, 720, 1667); SC.name = 'V Valley'
from valley_model import *
col = lambda n: (lambda c: (SC.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); LAND, CITY, SMALL, SIGNS, SET = col('Land'), col('City'), col('Small things'), col('Signs'), col('Studio'); materials(); ground_material('ground_city.jpg', 'ground_nature.jpg')
# ------------------------------------------------------------------ when things go and come back
away = lambda x, y: np.maximum(0, np.abs(np.asarray(x, float) - axis_x(np.asarray(y, float))) - 2.4)
tout = lambda x, y: 838.0 + (np.asarray(y, float) - Y0) / 1.62 + .30 * away(x, y)                       # "Chalo, ek pal ke liye shehar hata dete hain" (801-873)
tin = lambda x, y: 1217.0 + (np.asarray(y, float) - Y0) / 2.05 + .80 * away(x, y)                       # "shehar ke gardens ka hissa bana diya" (1201-1254)
tin_g = lambda x, y: 1201.0 + (np.asarray(y, float) - Y0) / 2.7 + .5 * away(x, y)
tin_all = lambda x, y: (lambda u: tin_g(x, y) * (1 - u) + tin(x, y) * u)(sm((inval(x, y) - .98) / .22))
slab(LAND, tout, tin_all); city(CITY, tout, tin, tin_g); small_things(SMALL); table(SET)
hills(SET, 729.0, tree_types())                                                # the hills come up like a stage set while the camera tilts
# ------------------------------------------------------------------ cameras: (frame, target, width of the picture at the target, azimuth, elevation, horizontal lens angle)
MAPH = 2 * math.degrees(math.atan(math.tan(math.radians(10)) * 9 / 16))            # the lens of map 04 (20 degrees vertical): frame 720 is its last picture, seen from the same place
CAM = {'a': [(720, (0, 0, 0), 88.5, 0, 90, MAPH), (726, (0, 0, 0), 88.5, 0, 90, MAPH), (774, (.6, -10, 0), 47, -13, 48, 28), (806, (.8, -17, 0), 38, -17, 35, 34), (848, (.8, -21, -.2 * DK), 34, -9, 29.5, 34), (904, (.6, -34.4, -.75 * DK), 16.2, 4, 20.5, 34), (962, (.55, -38.3, -1.05 * DK), 10.6, 10, 13.5, 34)],
       'b': [(1198, (.55, -38.3, -1.05 * DK), 10.6, 10, 13.5, 34), (1212, (.55, -37.4, -1.0 * DK), 11.9, 8, 15, 34), (1250, (.8, -27, -.4 * DK), 27, -7, 27, 34), (1278, (.8, -13, 0), 38, -19, 38, 34), (1304, (0, 9, 0), 38, 24, 41, 34), (1346, (-1.3, 37.0, .6), 22, 9, 32, 34), (1434, (-1.7, 38.8, .9), 17, -3, 26, 34)],
       'c': [(1500, (.4, 35.2, .6), 20.5, -6, 32, 34), (1572, (.8, 33.8, .5), 18.5, 3, 30, 34), (1646, (.9, -18.6, 0), 43.4, -5, 35.5, 34), (1670, (.9, -18.9, 0), 43.9, -5.4, 35.6, 34)]}
def path(K):
    X = [k[0] for k in K]; F = [pchip(X, v) for v in ([k[1][0] for k in K], [k[1][1] for k in K], [k[1][2] for k in K], [math.log(k[2]) for k in K], [k[3] for k in K], [k[4] for k in K], [k[5] for k in K])]
    def fn(f): w, h = math.exp(F[3](f)), F[6](f); return (F[0](f), F[1](f), F[2](f)), w / (2 * math.tan(math.radians(h) / 2)), F[4](f), F[5](f), h, None
    return fn
from kit import pchip, pixel, CAMF
PATHS = {k: (path(K), K[0][0], K[-1][0]) for k, K in CAM.items()}
def pose(f): return next((fn for fn, a, b in PATHS.values() if a <= f <= b), PATHS['a'][0] if f < 1100 else PATHS['b'][0] if f < 1460 else PATHS['c'][0])(f)
FR = [*range(720, 963), *range(1198, 1435), *range(1500, 1671)]
cd = bpy.data.cameras.new('Camera V'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_start, cd.clip_end = .5, 4000; cam = bpy.data.objects.new('Camera V', cd); SET.objects.link(cam); cam.rotation_mode = 'QUATERNION'; SC.camera = cam; cd.dof.use_dof = True; last = None
from kit import basis
from mathutils import Matrix
for f in FR:
    T, D_, az, el, h, _ = pose(f); r, u, b = basis(az, el); q = Matrix((r, u, b)).transposed().to_quaternion()
    if last and last.dot(q) < 0: q.negate()
    last = q.copy(); cam.location = Vector(T) + b * D_; cam.rotation_quaternion = q; cd.lens = 18 / math.tan(math.radians(h) / 2); CAMF['V', f] = (Vector(T) + b * D_, r, u, b, 540 / math.tan(math.radians(h) / 2)); cd.dof.focus_distance = D_; cd.dof.aperture_fstop = lerp(.55, 6.0, smooth((el - 22) / 22))
    for o, p in ((cam, 'location'), (cam, 'rotation_quaternion'), (cd, 'lens')): o.keyframe_insert(p, frame=f)
    cd.dof.keyframe_insert('focus_distance', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f)
# ------------------------------------------------------------------ signs. Coins 1 and 3 fall in from above the picture; coin 53 is far away and seen from its first frame on, so it grows from a point in six frames
P1, P3, P53 = D['pt_rajendra'], D['pt_bougainvillea'], D['pt_edge53']; LANDS = {'1': (P1, 1368, '#19A866', 1.05), '3': (P3 + np.array((0, -.1, 0)), 1521, '#1F9BE0', 1.05), '53': ((P53[0], Y0 + 1.7, float(height(P53[0], Y0 + 1.7))), 1637, '#F2A91C', 1.15)}
for t, (p, f1, rim, r) in LANDS.items():
    root, head, ring, parts_ = coin(t, SIGNS, t, rim, tuple(float(v) for v in p), r)
    for f in FR:
        a = f - (f1 - 9); on = a >= 0; dist = (Vector(p) - CAMF['V', f][0]).length; s = max(1.0, dist / 44.0) * (max(.02, smooth((a + 1) / 6)) if t == '53' and on else 1.0); fall = 0.0 if a >= 9 else 14 * (1 - (max(0, a) / 9) ** 2.0); bounce = .55 * math.exp(-(a - 9) / 5.0) * abs(math.sin((a - 9) * .42)) if a >= 9 else 0.0
        root.location = (p[0], p[1], p[2] + fall + bounce); root.rotation_euler = (0, 0, math.radians(pose(f)[2])); root.scale = (s, s, s); [root.keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler', 'scale')]; head.rotation_euler = (-math.radians(pose(f)[3]) * .85, 0, 0); head.keyframe_insert('rotation_euler', frame=f)
        g = max(0.0, (a - 9) / 22); ring.scale = ((.6 + 3.4 * smooth(g)) * s,) * 2 + (1,); ring.keyframe_insert('scale', frame=f)
        for c in parts_ + [ring]: c.hide_render = not on or (c is ring and not (9 <= a <= 31)); c.keyframe_insert('hide_render', frame=f)
RG = D['ring'].astype(float); i0 = int(np.argmin(RG[:, 1])); RG = np.roll(RG, -i0, 0); z = height(RG[:, 0], np.clip(RG[:, 1], Y0, Y1)); keep = RG[:, 1] > Y0 + .04; ia = np.flatnonzero(keep); R1 = np.c_[RG[:, :2], z + .07][ia[0]:ia[-1] + 1]
fr_ring = light_material('ringlight', '#5BF2A0', 2.2); tube_line('Outline of the parkland', SIGNS, R1, .070, 'ringlight')
c = CHAN.astype(float); c = c[(c[:, 1] < 32.7) & (c[:, 1] > Y0 + .04)][::2]; fr_blue = light_material('bluelight', '#3FC3FF', 3.0, (1.15, .62, .030)); tube_line('Seasonal stream, schematic', SIGNS, np.c_[c[:, 0], c[:, 1], height(c[:, 0], c[:, 1]) + .16], .095, 'bluelight')
studio(SC, 'Studio'); AIR_KEYS = [(q, lambda f: smooth((f - 730) / 34)) for q in AIR['amount']] + [(q, lambda f: .95) for q in AIR['power']]
belt = pchip([1330, 1372, 1432, 1500, 1580, 1638, 1644], [49, 35, 27.5, 27, 25, -40, -43]); blue = pchip([1523, 1566, 1580, 1638, 1644], [33.0, 25.5, 24.5, -40, -43]); early = lambda fn, f0: (lambda f: 60.0 if f < f0 else fn(f)); glow = lambda f: 0.0 if f < 1322 else .85 * smooth((f - 1322) / 26)
key_values(FR, [(fr_ring, early(lambda f: belt(f), 1322)), (fr_blue, early(lambda f: blue(f), 1522)), (BELT['front'], early(lambda f: belt(f), 1322)), (BELT['light'], glow)] + AIR_KEYS)
# ------------------------------------------------------------------ light: one low warm sun from the left front, a soft teal room, a glow behind the hills
parts.light('Sun', SC, 'SUN', (-62, -46, 52), (0, 0, 0), 4.7, colour='#FFEDD0', angle=.8); SC['blur'] = '728-806,1236-1350,1580-1646'
SC.render.film_transparent = False; finish_ = parts.finish; finish_([SC], 'valley.blend', exposure=.20)
# ------------------------------------------------------------------ where things are in the picture (for the labels in the edit)
PTS = {k: tuple(float(v) for v in D['pt_' + k]) for k in ('rajendra', 'bougainvillea', 'rose', 'shanti', 'fragrance', 'edge53')}; PTS['front'] = (float(axis_x(Y0)), Y0, 0.0); PTS['coin1'], PTS['coin3'], PTS['coin53'] = [(float(p[0]), float(p[1]), float(p[2]) + 2.1 + r) for p, _, _, r in LANDS.values()]
# only what the edit draws beside: the three number coins, and the shape of the land along the front edge while the voice asks "Ye ghaati dekhi?"
PX_ = np.linspace(-9.5, 8.5, 46); PZ_ = height(PX_, np.full(46, Y0)); OUT_ = {k: {str(f): pixel('V', f, PTS[k]) for f in FR if f >= 1320} for k in ('coin1', 'coin3', 'coin53')}
OUT_['dip'] = {str(f): [pixel('V', f, (float(x), Y0 - .02, float(z) + .03)) for x, z in zip(PX_, PZ_)] for f in range(900, 961)}
json.dump(OUT_, open(os.path.join(HERE, 'valley_points.json'), 'w'), separators=(',', ':'))
for f in (720, 774, 850, 904, 959, 1250, 1304, 1346, 1428, 1503, 1575, 1620, 1660): print(f, {k: [round(v) for v in pixel('V', f, p)] for k, p in PTS.items() if k in ('rajendra', 'bougainvillea', 'rose', 'edge53', 'coin1', 'coin3', 'coin53')})
