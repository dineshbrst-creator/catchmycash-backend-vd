"""H, the opening (reel frames 0-120): what is floating on this lake? A misty winter morning on Dhanas Lake: the giant round plant lies in the fog like a gold mirror, the light runs over it, then the camera shoots up until it looks straight down (north at the top, 320 m wide) and the real satellite map takes over.
  P: the answer in daylight, out of the same world.
  blender -b --python build_hook.py  ->  hook.blend, hook_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, real, lake
from lib import Mesh
from land import *
from real import *
F0, F1 = 0, 124; SC, C = land.scene('H Hook', F0, F1); FR = range(F0, F1 + 1); setup(); ground_mat(); DAY = lambda f: smooth((f - 76) / 30); water_mat(film=DAY, ior=1.62, calm=.30); SUN = (116.0, 6.5); RISE = lambda f: 5.2 + 3.0 * smooth((f + 12) / 70)
lake.world(C, F0, F1, SUN)                                        # land, plant, bridge, forest, reeds, birds, geese, people, lamps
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
