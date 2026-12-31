"""F, the power of this plant runs the lake's three fountains (reel frames 436-541). Late afternoon: the camera skims over the rows of panels, a wave of light runs ahead through their frames, over the stone bank, and three jets rise out of the lower basin in front of the sun.
Real: three fountains, one 25 m, two 13 m high, in the lower basin (their places measured in an aerial photograph, about 10 m exact); the plant, the bank, the outline of the lake. Illustration: the light in the panels, all sizes of drops, wind.
  blender -b --python build_fountain.py  ->  fountain.blend, fountain_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, real, lake, spray
from land import *
from real import *
F0, F1 = 436, 541; SC, C = land.scene('F Favvaare', F0, F1); FR = range(F0, F1 + 1); setup(); ground_mat(); water_mat(film=lambda f: .55, ior=1.42, calm=.80, tint='#3E5240', green='#66784F', deep='#3C5A45', low='#5A7450'); SUN = (229.0, 9.5)
pulse(lambda f: lerp(-18.0, 46.0, clamp((f - 445) / 19, 0, 1.6))); lake.world(C, F0, F1, SUN, box=((-345, 110), (-330, 110)), lower=True, life=False)
# ------------------------------------------------------------------ the three fountains
W = Vector((.77, -.64)); WIND = tuple(W * 2.1); TALL, LEFT, RIGHT = (-138.0, -133.0), (-105.0, -112.0), (-167.0, -151.0); RATE = 1.30; spray.spray_mat()
spray.jet('Tall jet', C['Water'], TALL, 25.0, 150000, 464, 1, wind=tuple(W * 3.0), rate=RATE, spread=.017, nozzle=.16, tear=(.50, .98), k2=(.55, 1.5)); spray.veil('Tall mist', C['Water'], TALL, 25.0, tuple(W), 466, 46, width=3.0, reach=11.0, density=.24, rate=RATE)
CROWN = [(0, 0)] * 3 + [(t, 360 * i / n + 9 * j) for j, (t, n) in enumerate(((7.0, 9), (13.0, 14))) for i in range(n)]
for n_, at, t0, sd in (('Left', LEFT, 471, 2), ('Right', RIGHT, 477, 3)): spray.jet(n_ + ' jet', C['Water'], at, 13.0, 160000, t0, sd, wind=WIND, rate=RATE, lean=CROWN, spread=.012, r=(.009, .026), nozzle=.35); spray.veil(n_ + ' mist', C['Water'], at, 13.0, tuple(W), t0 + 2, 34, density=.10, crown=4.4, rate=RATE)
foam_mat()
for i, (at, r_, off, t0) in enumerate(((TALL, 3.4, W * 7.5, 478), (LEFT, 4.4, W * 2.5, 484), (RIGHT, 4.4, W * 2.5, 490))):
    spray.splashes(f'Splashes {i}', C['Water'], at, r_, 14000, t0 + 14, 20 + i, rate=RATE, off=tuple(off)); e = lib.empty(f'Foam home {i}', C['Water']); foam_patch(f'Foam {i}', C['Water'], e, at[0] + off[0] * .5, at[1] + off[1] * .5, r_ * 1.5 + abs(off[0]) * .4, r_ * 1.5 + abs(off[1]) * .4, z=.02, n=60)
    for f in (F0, t0 + 8, t0 + 34): e.scale = (1, 1, 1); e.location.z = -.2 if f < t0 + 9 else 0.0; e.keyframe_insert('location', frame=f)
# ------------------------------------------------------------------ white birds that leave the bank when the water comes
B = bird_types('Egrets', '#F2EFE6', '#FFFFFF', 1.15); q = random.Random(4); V = Vector((-.90, .30, .16)); flock('Egrets fly', C['Things'], B, [(tuple(Vector((-150 + q.gauss(0, 9), -128 + q.gauss(0, 7), 13.0 + q.gauss(0, 2.4))) - V * 8.5 * (500 / 30)), tuple(V * 8.5 + Vector((q.gauss(0, .5), q.gauss(0, .5), q.gauss(0, .2)))), q.uniform(0, TAU), q.uniform(.9, 1.2)) for _ in range(7)], rate=.42)
# ------------------------------------------------------------------ light, air, camera
haze(('leaf', 'bark', 'ground'), lambda f: .85, SUN[0], SUN[1], 1300.0, sunny=(1.05, .62, .30), shade=(.17, .19, .24), most=.80)
morning(SC, SUN[0], SUN[1], sky=.052, sun=11.0, colour='#FFCF94', disc=190, cloud=.85, haze=.9, rich=1.0, amb=(1.4, 1.6, 2.0))
KEYS = [(436, (13.0, 11.0, 5.4), (-24, -29, -1.0), 60.0), (450, (2.0, 1.0, 5.0), (-36, -40, -0.6), 60.0), (462, (-13.0, -11.5, 5.2), (-74, -70, 1.6), 57.0), (480, (-66.0, -49.0, 7.6), (-124, -118, 7.6), 43.0), (494, (-81.0, -59.0, 6.6), (-128, -126, 9.9), 37.0), (F1, (-86.0, -63.5, 5.8), (-129, -127, 10.6), 36.0)]
parts.bake('Camera F', SC, C['Studio'], lake.path(KEYS), F0, F1, None, (.3, 5000))
for f, e in ((F0, 1.0), (470, .95), (492, .82), (F1, .82)): SC.cycles.film_exposure = e; SC.cycles.keyframe_insert('film_exposure', frame=f)
json.dump({n: {f: kit.pixel('Camera F', f, p) for f in FR} for n, p in {'tall': (*TALL, 25.0), 'tall0': (*TALL, 0.0), 'left': (*LEFT, 13.0), 'left0': (*LEFT, 0.0), 'right': (*RIGHT, 13.0), 'right0': (*RIGHT, 0.0)}.items()}, open(os.path.join(HERE, 'fountain_points.json'), 'w'))
key_values(FR); wet.bloom(SC, 2.4, .20, .6); SC['blur'] = f'{F0}-{F1}'; SC.cycles.volume_bounces = 1; parts.finish([SC], 'fountain.blend', view='AgX', look='AgX - Medium High Contrast', shutter=.20)
