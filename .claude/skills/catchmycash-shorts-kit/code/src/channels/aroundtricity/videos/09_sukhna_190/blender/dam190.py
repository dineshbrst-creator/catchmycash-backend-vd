"""The dam made of the number 190: a stone wall that carries three giant digits; brown flood water stands behind it, clear water falls through the hole of the 0 and over the lip on both sides.
The number must read at once on a phone: no water in front of the 9 (a fall there closed its open side and "190" read as "100"), its open side is twice as high as in the font (nine.json), and the edges of the digits are darker than their faces.
Used by the opening (build_hook.py, in the landscape) and by the title on map E3 (build_190.py, alone, see-through ground). Local axes: x along the dam, -y = the clear side, z up; the foot is z = 0."""
import bpy, json, math, random
import numpy as np
from mathutils import Vector
import lib, kit, land
from land import *
H, W, LEVEL, WALL, TH = 7.4, 16.6, 5.55, 6.05, 2.1            # height of the digits, width of the number, level of the brown water, height of the wall, thickness
def number_mat():
    m = mat('Number', S('#FFC010'), .42, coat=.22, emit=.16); nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Normal'], sx.inputs[0]); ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sx.outputs[2], ab.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .45; mr.inputs['From Max'].default_value = .85; L.new(ab.outputs[0], mr.inputs['Value']); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; q = [i for i in mx.inputs if i.type == 'RGBA']; q[0].default_value = (*S('#B4500A'), 1); q[1].default_value = (*S('#FFC010'), 1); L.new(mr.outputs['Result'], mx.inputs[0]); c = [o for o in mx.outputs if o.type == 'RGBA'][0]; L.new(c, b.inputs['Base Color']); L.new(c, b.inputs['Emission Color']); return m
def nine(cu, height):                                           # the 9 from nine.json (Archivo Black's own, its open side cut twice as high), as tall as the font's
    O = json.load(open(os.path.join(HERE, 'nine.json'))); k = height / (max(y for _, y in O[0]) - min(y for _, y in O[0])); c = bpy.data.curves.new(cu.name + ' open', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'
    for a in ('extrude', 'bevel_depth', 'bevel_resolution'): setattr(c, a, getattr(cu, a))
    for P in O: s = c.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = True; s.use_smooth = True; s.points.foreach_set('co', [v for x, y in P for v in (x * k, y * k, 0, 1)])
    c.materials.append(M['gold']); return c
def digits(home, parent, name='Number', extrude=.75):
    """190 in Archivo Black, a little taller than drawn; returns the three objects and, for the 9 and the 0, the middle and the size of the hole"""
    font = bpy.data.fonts.load(os.path.join(HERE, 'ArchivoBlack-Regular.ttf'), check_existing=True); O, x = [], 0.0; M['gold'] = number_mat(); size = H / .686; kx = .80
    for ch in '190':
        cu = bpy.data.curves.new(f'{name} {ch}', 'FONT'); cu.body = ch; cu.font = font; cu.size = size; cu.extrude = extrude; cu.bevel_depth = .16; cu.bevel_resolution = 4; cu.resolution_u = 16; cu.materials.append(M['gold']); o = bpy.data.objects.new(f'{name} {ch}', cu); home.objects.link(o); bpy.context.view_layer.update(); b = o.bound_box
        if ch == '9': h = max(p[1] for p in b) - min(p[1] for p in b) - 2 * cu.bevel_depth; bpy.data.objects.remove(o); o = bpy.data.objects.new(f'{name} 9', nine(cu, h)); home.objects.link(o); bpy.context.view_layer.update(); b = o.bound_box
        lo, hi = min(p[0] for p in b), max(p[0] for p in b); bot, top = min(p[1] for p in b), max(p[1] for p in b); O.append((o, lo, hi, bot, top))
    tot = sum(hi - lo for _, lo, hi, _, _ in O); gap = .55; k = (W - 2 * gap) / tot; x = -W / 2; R = []
    for o, lo, hi, bot, top in O:
        z = H / (top - bot); o.scale = (k, z, 1); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x - lo * k, -TH / 2 - extrude + .45, -bot * z); o.parent = parent; R.append((o, x, x + (hi - lo) * k)); x += (hi - lo) * k + gap
    return R
def holes(R):                                                   # measured by looking through the digits: from the middle outwards until the letter is hit
    out = []; dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    for (o, x0, x1), zc in zip(R[1:], (5.05, 3.7)):
        lx, lz = lambda x: (x - o.location.x) / o.scale.x, lambda z: (z - o.location.z) / o.scale.y; e = o.evaluated_get(dg); free = lambda x, z: not e.ray_cast(Vector((lx(x), lz(z), 9)), Vector((0, 0, -1)))[0]; cx = (x0 + x1) / 2
        def run(dx, dz):
            t = 0.0
            while t < 4 and free(cx + dx * t, zc + dz * t): t += .02
            return t
        r, l, u, d = run(1, 0), run(-1, 0), run(0, 1), run(0, -1); out.append((cx + (r - l) / 2, zc + (u - d) / 2, (r + l) / 2, (u + d) / 2))
    return out                                                   # (middle x, middle z, half width, half height)
def stream(name, home, parent, x, z, w, y0, reach, drop, frames, mat_='falls', n=40, m=26, spread=1.25):
    """a sheet of water that leaves the wall at height z and falls to the foot in a curve"""
    v, u = np.linspace(0, 1, n), np.linspace(0, 1, m); V, U = np.meshgrid(v, u, indexing='ij'); t = V ** .85; yy = y0 - reach * t; zz = z - (z - drop) * t ** 2; ww = w * (1 + (spread - 1) * V); xx = x + (U - .5) * ww; yy = yy - .16 * np.sin(math.pi * U) * (.6 + V); o = mesh_from(name, np.stack([xx, yy, zz], -1).reshape(-1, 3), grid_faces(n, m), home, mat_, attrs={'u': U.ravel(), 'v': (V * (z - drop) * .5).ravel()}); o.parent = parent; o.visible_shadow = False; return o
def splash(name, home, parent, spots, frames, seed=1, rate=5):
    """foam that jumps up where the water lands: small white drops, all the time"""
    c = bpy.data.collections.get('Foam types') or ball_types('Foam types', ('#FFFFFF',), .5, 'foam', 8, 6); q = random.Random(seed); L = []
    for x, y, w in spots:
        for f in range(frames[0] - 30, frames[-1]):
            for _ in range(rate if q.random() < .8 else rate + 2): vz = q.uniform(.6, 3.2); L.append(dict(p=(x + q.uniform(-.5, .5) * w, y + q.uniform(-.22, .22), .03), v=(q.gauss(0, .8), q.gauss(-.5, .7), vz), t0=f + q.random(), life=2 * vz / 9.8, g=9.8, size=q.uniform(.05, .17), pick=0))
    o = kit.fly(name, home, kit.flying(name, c), L); o.parent = parent; return o
def build(home, parent, frames, ends=9.6, foam_z=0.0, half=None):
    """wall, digits, falling water. ends = half length of the wall"""
    falls('falls'); foam_mat(); R = digits(home, parent); HO = holes(R); k = Mesh(); k.box((-ends, -TH / 2 + .35, -2.2), (ends, TH / 2, WALL), 'masonry'); k.box((-ends - .12, -TH / 2 + .22, WALL), (ends + .12, TH / 2 + .13, WALL + .28), 'cap')
    M['cap'] = mat('Coping', S('#D8CBB0'), .75, .16, 3.0, .3)
    for x in np.linspace(-ends, ends, 5) if ends > W / 2 + 1 else (): 
        if abs(x) > W / 2 + .35: k.box((x - .42, -TH / 2 - .35, -2.2), (x + .42, -TH / 2 + .4, WALL - .7), 'masonry')
    o = k.build('Dam wall', home, bevel=.05); o.parent = parent; spots = []
    for i, (cx, zc, hw, hh) in enumerate(HO):                    # the holes are openings of the dam: dark behind, water comes out and falls down in front of the digit
        c = Mesh(); seg = 40; c.v = [(cx + (hw + .10) * math.cos(TAU * j / seg), -TH / 2 + .34, zc + (hh + .10) * math.sin(TAU * j / seg)) for j in range(seg)]; c.f = [tuple(range(seg))]; c.m = ['dark']; M['dark'] = M.get('dark') or mat('Opening', S('#0C3A44'), .3); d = c.build(f'Opening {i}', home); d.parent = parent
        if i == 0: continue                                      # no water in front of the 9
        z0 = zc - hh * .42; stream(f'Fall {i}', home, parent, cx, z0, hw * 1.80, -TH / 2 + .30, 2.9, foam_z, frames, spread=1.12); stream(f'Fall {i} inner', home, parent, cx, z0 - .12, hw * 1.4, -TH / 2 + .22, 2.6, foam_z, frames, spread=1.08); spots.append((cx, -TH / 2 - 2.55, hw * 2.0))
    if ends > W / 2 + 1:
        for s in (-1, 1): x = s * (W / 2 + (ends - W / 2) * .52); stream(f'Side fall {s}', home, parent, x, WALL + .33, (ends - W / 2) * .62, -TH / 2 + .20, 1.15, foam_z, frames, spread=1.1); spots.append((x, -TH / 2 - .95, (ends - W / 2) * .66))
    splash('Foam', home, parent, [(x, y, w) for x, y, w in spots], frames); [foam_patch(f'White water {i}', home, parent, x, y - .1, w * .5 + 1.15, 1.25, foam_z + .03) for i, (x, y, w) in enumerate(spots)]; return R, HO, spots
