"""N, the title over map E3 (reel frames 1206-1380): the dam that is the number 190 as a small model on a see-through ground. The digits come up one after the other while the voice says "190", then the water starts.
  blender -b --python build_190.py  ->  n190.blend        "Aise 190 silt retention dams Sukhna ke peeche pahaadiyon mein banaaye gaye."        A title, not a place: nothing on the map says where the 190 are."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, dam190
from land import *
F0, F1 = 1206, 1380; SC, C = scene('N Number', F0, F1); FR = range(F0, F1 + 1); r = np.random.default_rng(3); root = lib.empty('Model', C['Things'], (0, 0, 0)); ENDS = dam190.W / 2 + .55
RD, HO, spots = dam190.build(C['Things'], root, FR, ends=ENDS); falls('falls2', front=lambda f: 9 * smooth((f - 1236) / 16)); pop = lambda f, t: 1e-3 if f <= t else min(1.0, (f - t) / 9) if False else 1 - math.exp(-(f - t) / 3.4) * math.cos((f - t) * .52)
for i, (o, *_) in enumerate(RD):
    s = o.scale.y; z = o.location.z
    for f in FR: p = max(1e-3, pop(f, 1211 + 6 * i)); o.scale.y = s * p; o.location.z = z * p; o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f)
for o in C['Things'].objects:
    if o.name.startswith('Fall '): o.data.materials.clear(); o.data.materials.append(M['falls2'])
    if o.name.startswith(('Foam', 'White water', 'Opening')):
        for f, h in ((F0, True), (1246 if not o.name.startswith('Opening') else 1231, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
# the ground of the model: a round-cornered slab of earth with clear water on it
L, Wd, RA = ENDS + 1.0, 4.6, 1.5; k = Mesh(); y0 = -2.6; ang = np.concatenate([np.linspace(a, a + math.pi / 2, 10) for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]); cxy = np.repeat([(1, 1), (-1, 1), (-1, -1), (1, -1)], 10, 0); E = np.c_[cxy[:, 0] * (L - RA) + RA * np.cos(ang), y0 + cxy[:, 1] * (Wd - RA) + RA * np.sin(ang)]; n = len(E)
def slab(E, z0, z1, m): i = len(k.v); k.v += [(*p, z0) for p in E] + [(*p, z1) for p in E]; k.f += [tuple(range(i + n, i + 2 * n)), tuple(range(i + n - 1, i - 1, -1))] + [(i + j, i + (j + 1) % n, i + n + (j + 1) % n, i + n + j) for j in range(n)]; k.m += [m] * (n + 2)
M['earth'] = mat('Earth', S('#8A4B26'), .9, .2, 2.0, .3); c0 = np.array([0, y0]); slab(E, -1.5, -.12, 'earth'); slab(c0 + (E - c0) * 1.02, -.42, .10, 'path'); o = k.build('Slab', C['Land'], bevel=.05); o.parent = root; water('lake', '#138F95', '#2FB9AE', .62, .50, 1.4); o = mesh_from('Lake', [(*(c0 + (p - c0) * .965), .12) for p in E], [tuple(range(n))], C['Water'], 'lake', shade=False); o.parent = root
for o in C['Things'].objects:
    if o.name.startswith('White water'): o.location.z = .10
n = 90; x0 = r.uniform(-L + .4, L - .4, n); side = r.uniform(size=n) < .5; y1 = np.where(side, y0 + Wd - .5, y0 - Wd + .45); ok = side | (np.abs(x0) > L - 2.2); stand('Reeds', C['Plants'], grass_types(), np.c_[x0, y1, np.full(n, .1)][ok], r.uniform(0, TAU, ok.sum()), r.uniform(.4, .75, ok.sum()), r.integers(0, 3, ok.sum()), .07)
CAM = pose_of([(F0, (0, -1.2, 2.65), 27.5, -18, 17), (1240, (0, -1.6, 2.55), 25.6, -9, 14), (F1, (0, -1.6, 2.55), 25.0, 10, 13)]); parts.bake('Camera N', SC, C['Studio'], CAM, F0, F1, None, (.5, 4000)); soft_sky(SC, 'Morning', .95); SC.render.film_transparent = True; SC['tall'] = .60
parts.light('Sun', SC, 'SUN', (-40, -52, 58), (0, 0, 0), 4.4, colour='#FFEDD0', angle=2.0); parts.light('Rim', SC, 'SUN', (30, 60, 34), (0, 0, 0), 1.6, colour='#FFC480', angle=2.0); parts.light('Front', SC, 'AREA', (4, -30, 10), (0, 0, 3), 2200, 14, '#FFF3DC', glossy=False)
key_values(FR); parts.finish([SC], 'n190.blend', exposure=.08)
