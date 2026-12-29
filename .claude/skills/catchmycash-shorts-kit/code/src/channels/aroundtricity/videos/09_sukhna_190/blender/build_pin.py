"""K, one more icon for the owner's maps: a location pin with a small dam on its badge (90 frames, square pictures, see-through ground).      blender -b --python build_pin.py  ->  pin.blend
k0400-0489: the point of the pin stands on the wall of a real dam (places.ts, DAMS); it turns 22 degrees to each side and never away from the viewer, so the badge can always be read."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
import numpy as np
import lib, kit, parts, land
from land import *
F0, F1 = 400, 489; SC, C = scene('K Pin', F0, F1); T = C['Things']
M['coral'] = mat('Coral', S('#F2452B'), .22, coat=1.0); M['rim'] = mat('Rim', S('#FFF6E2'), .4, coat=.5); M['cap'] = mat('Coping', S('#FFF3DA'), .6); M['grass'] = mat('Grass', S('#6DB33F'), .8); M['pond'] = mat('Pond', S('#12B5C4'), .25, emit=.25); M['fall'] = mat('Fall', S('#9FEFFF'), .4, emit=.35); M['wall'] = mat('Wall', S('#C2AE8C'), .8); M['joint'] = mat('Joint', S('#6F6150'), .8)
e = lib.empty('Turn', T, (0, 0, 0))
for f in range(F0, F1 + 1): e.rotation_euler = (0, 0, math.radians(lerp(-22, 22, .5 - .5 * math.cos(math.pi * (f - F0) / 89)))); e.keyframe_insert('rotation_euler', frame=f)
def under(o): o.parent = e; return o
# the pin: a ball that runs into a point, in one smooth line (the straight part touches the ball)
H, R = 2.62, 1.0; a0 = math.asin(R / H); t = np.linspace(0, math.pi / 2 + a0, 40); prof = [(R * math.sin(u), H + R * math.cos(u)) for u in t]; r1, z1 = prof[-1]; prof += [(r1 * (1 - v), z1 * (1 - v)) for v in np.linspace(.08, .985, 16)] + [(.0005, 0)]
n = 73; TH = np.linspace(0, TAU, n); V = [(r * math.cos(a), r * math.sin(a), z) for r, z in prof for a in TH]; under(mesh_from('Pin', V, grid_faces(len(prof), n), T, 'coral'))
def plate(name, P, y0, y1, m, bevel=.012): y0, y1 = y0 - OUT, y1 - OUT; k = Mesh(); q = len(P); k.v = [(x, y1, H + z) for x, z in P] + [(x, y0, H + z) for x, z in P]; k.f = [tuple(range(q)), tuple(range(2 * q - 1, q - 1, -1))] + [(q + j, q + (j + 1) % q, (j + 1) % q, j) for j in range(q)]; k.m = [m] * (q + 2); return under(k.build(name, T, bevel=bevel))
OUT = .16                                                             # the badge stands in front of the ball
ring = lambda r, a=0, b=TAU, m=64: [(r * math.cos(u), r * math.sin(u)) for u in np.linspace(a, b, m, endpoint=abs(b - a) < TAU - .01)]; cut = lambda r, z: math.sqrt(r * r - z * z)
plate('Badge', ring(.84), -.45, -.90, 'rim', .03); RI = .72; top, base = .20, -.36
arc = lambda z, up: ring(RI, math.asin(z / RI), math.pi - math.asin(z / RI)) if up else ring(RI, math.pi - math.asin(z / RI), TAU + math.asin(z / RI))
plate('Pond', arc(-.02, True), -.86, -.925, 'pond'); plate('Grass', arc(base + .06, False), -.86, -.925, 'grass')
for s in (-1, 1):                                                    # the wall, left and right of the notch, with three joints and a light coping
    side = [(s * .15, base), (s * cut(RI, base), base), (s * RI * .997, 0.0), (s * cut(RI, top), top), (s * .15, top)]; plate(f'Wall {s}', side if s < 0 else side[::-1], -.86, -1.02, 'wall', .015); x1 = cut(RI, top + .10); plate(f'Cap {s}', [(s * .12, top), (s * .12, top + .10), (s * x1, top + .10), (s * cut(RI, top), top)][::s], -.86, -1.07, 'cap', .015)
    for z in (-.17, .02): plate(f'Joint {s}{z}', [(s * .15, z - .014), (s * .15, z + .014), (s * (cut(RI, z) - .02), z + .014), (s * (cut(RI, z) - .02), z - .014)][::s], -.9, -1.026, 'joint', 0)
    for x, z in ((.32, -.265), (.52, -.265), (.24, -.075), (.43, -.075), (.60, -.075), (.33, .11), (.52, .11)): h = .10 if z < 0 else .088; plate(f'Joint {s}{x}{z}', [(s * x - .013, z - h), (s * x + .013, z - h), (s * x + .013, z + h), (s * x - .013, z + h)], -.9, -1.026, 'joint', 0)
plate('Notch', [(-.15, base), (.15, base), (.15, top - .14), (-.15, top - .14)], -.86, -.98, 'fall', .01); plate('Stream', [(-.24, -cut(RI, .24)), (.24, -cut(RI, .24)), (.15, base + .06), (-.15, base + .06)], -.88, -.945, 'fall', .01)
def cam(f): return (0, 0, 1.80), 4.1 * 2.6, 0, 7, 2 * math.degrees(math.atan(.5 / 2.6)), 4.1 * 2.6
SC.render.resolution_x = SC.render.resolution_y = 1080; parts.bake('Camera K', SC, C['Studio'], cam, F0, F1, None, (.5, 4000)); soft_sky(SC, 'Morning', 1.0); SC.render.film_transparent = True; SC['tall'] = 1.0
parts.light('Sun', SC, 'SUN', (-40, -52, 58), (0, 0, 0), 4.2, colour='#FFF0D8', angle=3.0); parts.light('Rim light', SC, 'SUN', (40, 60, 30), (0, 0, 0), 2.0, colour='#CFF3FF', angle=3.0); key_values(range(F0, F1 + 1)); parts.finish([SC], 'pin.blend', exposure=.10)
