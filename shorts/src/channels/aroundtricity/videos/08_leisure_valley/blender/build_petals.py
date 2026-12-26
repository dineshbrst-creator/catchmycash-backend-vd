"""Loose petals, leaves and blossoms on a transparent ground, laid over the photos and paintings of the hook: they drift past the rose and sweep across the picture at the cuts.
Scenes: D drifting rose petals (reel -24..46), P pink sweep (cut at 36 and at 1728), L leaves (cut at 84), W white blossoms (cut at 126), B bougainvillea (cuts at 1431 and 1503).
The frame in the file = the reel frame + 100; for B the cut is at 100.      blender -b --python build_petals.py   ->  petals.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts
from lib import *
S0 = lib.start(30, 74, 146); S0.name = 'D Drift'
from kit import S, fly, flying, basis
from flora import *
flora_materials(); PROTO = bpy.data.collections.new('Single petals'); H_ = 40.0; DIST = 6.0
def shape(name, fn): c = bpy.data.collections.new(name); PROTO.children.link(c); return [fn(i, c) for i in range(4)], c
def pink(i, c): k = Mesh(); q = random.Random(i); rose_petal(k, 0, .50, .95, (.35, .55, .75, .2)[i], (.95, .85, .8, 1.0)[i], (.1, .2, .28, .05)[i], S('#CF3F82'), S('#FBB4D4'), q); mid = np.mean(k.v, 0); k.v = [tuple(np.array(v) - mid) for v in k.v]; return k.build(f'Rose petal {i}', c, shade=True)
def leaf(i, c): k = Mesh(); a, b = (('#2F6F2E', '#8DC453'), ('#3F7F2C', '#B5D35C'), ('#256334', '#76B24C'), ('#7F8F22', '#F0C840'))[i]; leaf_sheet(k, (-.55, 0, 0), 0.0, 1.1, .27, .16, .30 + .1 * i, a, b, fold=.35); return k.build(f'Leaf {i}', c, shade=True)
def white(i, c):
    k = Mesh()
    if i < 3: star(k, (0, 0, 0), (0, 0, 1), .56, seed=i, long=(1, 1.08, .95)[i])
    else: leaf_sheet(k, (-.55, 0, 0), 0.0, 1.1, .27, .16, .30, '#2F6F2E', '#8DC453', fold=.35)
    return k.build(f'White {i}', c, shade=True)
def boug(i, c): k = Mesh(); bract(k, 1.05, ('#B0106E', '#C2187C', '#9E0E72', '#C92A8E')[i], ('#F03BA8', '#FF6AC2', '#E02C9E', '#FF8AD0')[i]); return k.build(f'Bract {i}', c, shade=True)
T_ = math.tan(math.radians(H_) / 2)
def at(sx, sy, d): return Vector((sx * d * T_, d - DIST, sy * d * T_))      # sx, sy in half picture widths, d = distance from the camera
def sweep(sc, home, kind, cut, seed, ang, speed=5.4, cells=(9, 17), size=.80, back=False):   # everything crosses the picture at the cut; the picture is free of petals 18 frames before and after it, so render cut - 17 .. cut + 17
    q = random.Random(seed); L = []; nx, ny = cells; e = Vector((math.cos(ang), 0, math.sin(ang)))
    for i in range(nx):
        for j in range(ny):
            d = q.uniform(1.7, 4.2); sx, sy = -1 + 2 * (i + q.uniform(.1, .9)) / nx, (16 / 9) * (-1 + 2 * (j + q.uniform(.1, .9)) / ny); w = d * T_; v = (e * speed * q.uniform(.80, 1.25) + Vector((q.uniform(-.5, .5), 0, q.uniform(-.7, .7)))) * w; p = at(sx * 1.10, sy * 1.06, d); a = 19; L.append(dict(p=tuple(p - v * (a / 30)), v=tuple(v), t0=cut - a, life=1.4, end=cut + 20, g=0, size=w * size * q.uniform(.75, 1.35) * .62, pick=q.randrange(4), rot=(q.uniform(0, 6.28), q.uniform(0, 6.28), q.uniform(0, 6.28)), spin=(q.uniform(-5, 5), q.uniform(-5, 5), q.uniform(-5, 5)))); L[-1]['rot'] = tuple(r - .2 * k for r, k in zip(L[-1]['rot'], L[-1]['spin']))
    fly(f'Sweep {sc.name}', home, flying(f'Sweep {sc.name}', kind), L); return len(L)
def world(sc):
    sc.render.film_transparent = True; sc.world = kit.sky(f'Light {sc.name}', '#FFF1D8', '#DCEBEA', '#A9CDD6', '#FFF6E0', (-.4, -1, .5), 6, .8, 0, 1.05, '#7F8F80'); parts.light(f'Sun {sc.name}', sc, 'SUN', (-5, -8, 9), (0, 0, 0), 3.4, colour='#FFF3DD', angle=3); parts.light(f'Back {sc.name}', sc, 'SUN', (6, 9, 6), (0, 0, 0), 2.2, colour='#FFE3C0', angle=4)
def scene(name, f0, f1, fstop=4.5):
    sc = S0 if name[0] == 'D' else bpy.data.scenes.new(name); sc.name = name; sc.render.fps, sc.frame_start, sc.frame_end = 30, f0, f1; c = bpy.data.collections.new('Things ' + name[0]); sc.collection.children.link(c); parts.bake('Camera ' + name[0], sc, c, lambda f: ((0, 0, 0), DIST, 0, 0, H_, 4.2), f0 - 2, f1 + 2, fstop, (.05, 100)); world(sc); return sc, c
P_, L_, W_, B_ = shape('Pink petals', pink)[1], shape('Leaves', leaf)[1], shape('Blossoms', white)[1], shape('Bracts', boug)[1]; ALL = []
sc, c = scene('D Drift', 74, 146); q = random.Random(21); L = []                   # slow petals round the rose; a few come very near
for i in range(17): d = q.uniform(3.0, 6.5) if i > 3 else q.uniform(2.1, 2.7); sx, sy = q.choice((-1, 1)) * q.uniform(.30, 1.05), q.uniform(-1.7, 1.7); v = Vector((q.uniform(.12, .40), q.uniform(-.3, .1), q.uniform(-.42, -.14))) * d * T_ * 1.5; p = at(sx, sy, d); L.append(dict(p=tuple(p - v * 1.2667), v=tuple(v), t0=73, life=3.4, end=150, g=0, size=q.uniform(.26, .44) * (1 if i > 3 else .85), pick=q.randrange(4), rot=(q.uniform(0, 6.28), q.uniform(0, 6.28), q.uniform(0, 6.28)), spin=(q.uniform(-1.8, 1.8), q.uniform(-1.8, 1.8), q.uniform(-1.8, 1.8))))
fly('Drift', c, flying('Drift', P_), L); sc['blur'] = ''; ALL.append(sc)
for nm, kind, cut, seed, ang, spd in (('P Pink', P_, 136, 31, .38, 5.6), ('L Leaves', L_, 184, 32, math.pi - .30, 5.4), ('W White', W_, 226, 33, .55, 5.4), ('B Bracts', B_, 100, 34, math.pi - .42, 5.4)):
    sc, c = scene(nm, cut - 18, cut + 18); n = sweep(sc, c, kind, cut, seed, ang, spd); sc['blur'] = '1-999'; ALL.append(sc); print(nm, n)
parts.finish(ALL, 'petals.blend', exposure=.10)
for sc in ALL: sc.render.motion_blur_shutter = .30; sc.render.image_settings.color_mode = 'RGBA'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('petals.blend'), compress=True)
