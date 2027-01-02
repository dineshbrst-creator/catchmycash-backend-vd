"""The two wrong answers of the hook: a dam with water running over it, and a power house with chimneys and a cooling tower; and the red cross that strikes them out. Original models, no real dam or power station is copied. Front = +x, the water line is z = 0. Blender 5.x."""
import bpy, math
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, storm
from lib import Mesh, M, mat, TAU, settle, smooth, lerp
from kit import NG, S, mesh_from, grid_faces
from parts import sattr
from land import noise, value
CON, PALE, DARK = S('#BDB7A8'), S('#DAD5C6'), S('#6E6A60')
def materials():
    land.falls('falls'); M['lampw'] = mat('Warm lamps', S('#FFD9A0'), .4, emit=16.0); M['lampr'] = mat('Red lamps', S('#FF3A2A'), .4, emit=14.0); M['gate'] = mat('Gate steel', S('#2C6FA3'), .42, metal=.3, coat=.3); M['rail'] = mat('Rails', S('#E9ECEA'), .45, metal=.3)
    M['xred'] = mat('Cross', S('#E3150B'), .30, emit=.9, coat=.6); M['xtube'] = mat('Cross tube', S('#FF4A32'), .4, emit=7.0)
def prism(k, P, y0, y1, m, c):
    """a side view (x, z), drawn clockwise when seen from -y, pulled from y0 to y1"""
    n, i = len(P), len(k.v); k.v += [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P]; k.c += [tuple(c)] * (2 * n); k.f.append(tuple(i + j for j in range(n))[::-1]); k.m.append(m); k.f.append(tuple(i + n + j for j in range(n))); k.m.append(m)
    for j in range(n): a, b = j, (j + 1) % n; k.f.append((i + a, i + b, i + n + b, i + n + a)); k.m.append(m)
OGEE = [(-1.2, 6.7), (-.7, 7.25), (0, 7.4), (.8, 7.2), (1.6, 6.7), (2.5, 5.85), (3.5, 4.65), (4.6, 3.2), (5.7, 1.72), (6.8, .25), (7.6, -.85), (8.4, -2.0)]
def dam(home):
    """24 m wide, 10 m high: five bays, water over the three in the middle"""
    e = lib.empty('Dam', home); k = Mesh(); E = (-12.0, -7.2, -2.4, 2.4, 7.2, 12.0)
    for a, b in ((0, 1), (4, 5)): prism(k, [(-1.2, -9), (-1.2, 10), (1.1, 10), (1.1, 8.2), (8.9, -2.2), (8.9, -9)], E[a], E[b], 'conc', CON)
    for i in (1, 2, 3): prism(k, [(-1.2, -9)] + OGEE + [(8.4, -9)], E[i], E[i + 1], 'conc', CON)
    for y in E[1:5]: prism(k, [(-2.3, -9), (-2.3, 10), (2.5, 10), (4.3, 6.9), (9.5, -.1), (9.5, -9)], y - .42, y + .42, 'conc', PALE)
    for s in (-1, 1): prism(k, [(-2.0, -9), (-2.0, 11.2), (2.2, 11.2), (2.2, 9.0), (9.9, -1.2), (9.9, -9)], s * 12.0 - .55, s * 12.0 + .55, 'conc', PALE)
    k.box((-1.9, -12.5, 10.0), (2.1, 12.5, 10.42), 'conc', PALE)
    for z in (1.6, 3.2, 4.8, 6.4): [k.box((1.1 + (8.2 - z) * .75 - .02, E[a] + .1, z - .05), (1.1 + (8.2 - z) * .75 + .16, E[b] - .1, z + .05), 'conc', DARK) for a, b in ((0, 1), (4, 5))]      # the joints of the concrete lifts
    for y in E[1:5]: k.box((-1.3, y - .95, 10.42), (1.3, y + .95, 13.0), 'conc', PALE); k.box((-1.55, y - 1.2, 13.0), (1.55, y + 1.2, 13.28), 'conc', DARK)
    o = k.build('Dam body', home, bevel=.05); o.parent = e; k = Mesh()
    for y in E[1:5]: k.box((1.28, y - .5, 11.2), (1.36, y + .5, 12.5), 'lampw')
    for x in (-1.8, 2.0):
        for a, b in zip((-12.4, *[y + 1.0 for y in E[1:5]]), (*[y - 1.0 for y in E[1:5]], 12.4)):
            for z in (10.9, 11.35): k.tube([Vector((x, a, z)), Vector((x, b, z))], [.035, .035], 6, 'rail')
            for y in np.linspace(a, b, max(2, int((b - a) / 1.1) + 1)): k.tube([Vector((x, y, 10.4)), Vector((x, y, 11.38))], [.035, .035], 6, 'rail')
    for i in (1, 2, 3): y0, y1 = E[i] + .46, E[i + 1] - .46; k.box((-1.05, y0, 8.25), (-.80, y1, 9.95), 'gate'); [k.box((-.82, y0, z), (-.66, y1, z + .12), 'gate') for z in (8.3, 8.9, 9.5)]
    for s in (-1, 1): [k.ball((2.2 + (8.2 - z) * .75 * (z < 8.2), s * 9.6, z), .16, 'lampw', 8, 6) for z in (9.2,)]
    o = k.build('Dam fittings', home); o.parent = e
    P = np.array(OGEE[2:-1], float); d = np.gradient(P, axis=0); n = np.c_[-d[:, 1], d[:, 0]]; n = n / np.linalg.norm(n, axis=1)[:, None] * np.sign(n[:, 1:2] + 1e-9); t = np.linspace(0, 1, 40); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; X, Z = [np.interp(t * s_[-1], s_, P[:, j] + n[:, j] * .20) for j in (0, 1)]
    for i in (1, 2, 3): u = np.linspace(0, 1, 13); U, V = np.meshgrid(u, t); Y = E[i] + .44 + U * (4.8 - .88); q = mesh_from(f'Sheet {i}', np.stack([np.repeat(X[:, None], 13, 1), Y, np.repeat(Z[:, None], 13, 1)], -1).reshape(-1, 3), grid_faces(40, 13), home, 'falls', attrs={'u': U.ravel(), 'v': (V * s_[-1]).ravel() * .20}); q.parent = e      # v is squeezed: long strands that run down
    w = lib.empty('Dam foam', home)
    for i in (1, 2, 3): land.foam_patch(f'Foam {i}', home, w, 8.6, (E[i] + E[i + 1]) / 2, 2.9, 2.9, .05)
    return e, w
def steam(name, home, parent, at, r0, grow, high, density, lean=(-.02, .05), seed=0.0, colour='#F2F4F8', speed=.10):
    """a cloud that rises from a chimney: a real volume, in the object's own space, so it goes up and down with the house"""
    m, g, o = storm.shader(name); p = g.n('ShaderNodeTexCoord').outputs['Object']; x, y, z = g.sep(p); z2 = g.m('MULTIPLY', z, z); dx, dy = g.m('SUBTRACT', x, g.m('MULTIPLY', z2, lean[0])), g.m('SUBTRACT', y, g.m('MULTIPLY', z2, lean[1])); R = g.m('ADD', r0, g.m('MULTIPLY', z, grow)); rr = g.m('DIVIDE', g.m('SQRT', g.m('ADD', g.m('MULTIPLY', dx, dx), g.m('MULTIPLY', dy, dy))), R); F = value(g, name + ' f', lambda f: f)
    n = noise(g, g.xyz(g.m('ADD', dx, seed), dy, g.m('SUBTRACT', g.m('MULTIPLY', z, .8), g.m('MULTIPLY', F, speed))), .75 / max(.6, r0) ** .5, 5.0, .62, .8); d = g.m('MULTIPLY', g.step(g.m('ADD', g.m('SUBTRACT', 1.0, rr), g.m('MULTIPLY', g.m('SUBTRACT', n, .5), 1.9)), .18, .62), g.m('MULTIPLY', g.step(z, 0.0, .25), g.m('SUBTRACT', 1.0, g.step(z, high * .45, high)))); s = g.n('ShaderNodeVolumeScatter', {'Color': (*S(colour), 1), 'Density': g.m('MULTIPLY', d, density), 'Anisotropy': .25}); g.L.new(s.outputs[0], o.inputs['Volume'])
    e = r0 + grow * high + 1.0; k = Mesh(); k.box((-e - abs(lean[0]) * high ** 2, -e, 0), (e, e + abs(lean[1]) * high ** 2, high), name); q = k.build(name, home); q.location = at; q.parent = parent; return q
def power_house(home):
    """a hall with tall lit windows, two chimneys, a cooling tower, a small pylon"""
    e = lib.empty('Power house', home); k = Mesh(); k.box((-7.5, -11.5, -9), (5.6, 12.5, .5), 'conc', DARK); k.box((-4.2, -10.2, .5), (3.0, 2.6, 7.2), 'conc', CON); k.box((-4.5, -10.5, 7.2), (3.3, 2.9, 7.62), 'conc', PALE); k.box((-3.0, -9.0, 7.62), (1.6, 1.4, 8.7), 'conc', CON); k.box((-3.2, -9.3, 8.7), (1.9, 1.7, 8.98), 'conc', PALE)
    for i in range(9): y = -10.2 + i * 12.8 / 8; k.box((2.9, y - .22, .5), (3.42, y + .22, 7.2), 'conc', PALE)
    k.box((-3.0, 2.6, .5), (3.6, 6.0, 4.2), 'conc', CON); k.box((-3.2, 2.5, 4.2), (3.9, 6.3, 4.5), 'conc', PALE)
    for y in (-7.9, -3.7):                                       # chimneys with red and white rings
        for z0, z1, c in ((.5, 11.2, CON), (11.2, 12.6, S('#C5261C')), (12.6, 14.0, S('#F3F1EA')), (14.0, 15.4, S('#C5261C')), (15.4, 16.8, S('#F3F1EA'))): r = lambda z: 1.02 - .022 * z; k.lathe([(r(z0), z0), (r(z1), z1)], 30, 'conc', (-5.6, y, 0), c)
        k.lathe([(.82, 16.8), (.82, 17.1), (.60, 17.1), (.55, 15.0)], 30, 'conc', (-5.6, y, 0), DARK)
    Z = np.linspace(.5, 11.6, 24); k.lathe([(2.75 * math.sqrt(1 + ((z - 8.4) / 5.9) ** 2), z) for z in Z] + [(2.92, 11.75), (2.78, 11.75), (2.6, 9.0), (2.7, 6.5)], 56, 'conc', (-2.6, 9.0, 0), PALE)
    for a in np.linspace(0, TAU, 20, endpoint=False): x, y = 4.78 * math.cos(a), 4.78 * math.sin(a); k.box((-2.6 + x - .09, 9.0 + y - .09, .3), (-2.6 + x + .09, 9.0 + y + .09, 1.5), 'conc', DARK)
    o = k.build('Power house body', home, bevel=.04); o.parent = e; k = Mesh(); q = np.random.default_rng(5)
    for i in range(8):
        y0 = -10.2 + i * 12.8 / 8 + .30; y1 = y0 + 1.0
        for j in range(5): k.box((3.0, y0, 1.2 + j * 1.12), (3.10, y1, 2.22 + j * 1.12), 'pane', (q.uniform(.75, 1.0), q.random() * .6, 0))
    for i in range(3): k.box((3.6, 3.0 + i * 1.0, 1.6), (3.7, 3.7 + i * 1.0, 3.2), 'pane', (1, .4, 0))
    o = k.build('Power house windows', home); o.parent = e; o.color = (1.0, 0, 0, 1); k = Mesh()
    for y in (-7.9, -3.7): [k.ball((-5.6 + .78 * math.cos(a), y + .78 * math.sin(a), 15.0), .13, 'lampr', 8, 6) for a in (.3, 1.9, -1.3)]
    k.box((3.34, -9.9, 6.55), (3.44, 2.3, 6.68), 'lampw'); k.tube([Vector((-4.6, -7.9, 5.5)), Vector((-5.2, -7.9, 5.5))], [.5, .5], 14, 'rail'); k.tube([Vector((-4.6, -3.7, 5.5)), Vector((-5.2, -3.7, 5.5))], [.5, .5], 14, 'rail')
    X0, Y0 = 3.9, 10.8; B = [(-.9, -.9), (.9, -.9), (.9, .9), (-.9, .9)]; at = lambda i, z: Vector((X0 + B[i % 4][0] * (1 - z / 10.5), Y0 + B[i % 4][1] * (1 - z / 10.5), .5 + z))
    for i in range(4):
        k.tube([at(i, 0), at(i, 8.6)], [.07, .04], 6, 'rail'); Zs = (0, 1.9, 3.6, 5.1, 6.4, 7.5, 8.4)
        for a, b in zip(Zs, Zs[1:]): k.tube([at(i, a), at(i + 1, b)], [.035, .035], 5, 'rail'); k.tube([at(i + 1, a), at(i, b)], [.035, .035], 5, 'rail')
    for z, w in ((6.4, 1.9), (7.6, 1.5)): k.tube([Vector((X0, Y0 - w, .5 + z)), Vector((X0, Y0 + w, .5 + z))], [.05, .05], 6, 'rail')
    o = k.build('Power house fittings', home); o.parent = e
    steam('Smoke 1', home, e, (-5.6, -7.9, 17.0), .62, .17, 8.0, 1.1, (-.02, .055), 3.0, '#B9BCC4', .13); steam('Smoke 2', home, e, (-5.6, -3.7, 17.0), .62, .17, 8.0, 1.1, (-.02, .055), 11.0, '#B9BCC4', .13); steam('Steam', home, e, (-2.6, 9.0, 11.3), 2.35, .22, 8.5, .75, (-.02, .035), 20.0)
    return e
def cross(name, home, at, size=13.0, wide=1.7, deep=.8):
    """two bars with a bright tube on each; its own origin in the middle"""
    e = lib.empty(name, home, at)
    for s in (-1, 1):
        k = Mesh(); k.box((-deep / 2, -size / 2, -wide / 2), (deep / 2, size / 2, wide / 2), 'xred'); o = k.build(f'{name} bar {s}', home, bevel=.28, seg=4); o.parent = e; o.rotation_euler[0] = s * math.radians(44); o.location.x = .02 * s
        k = Mesh(); h = wide * .27; L = size / 2 - .75; P = [Vector((deep / 2 + .06, y, z)) for y, z in ((-L, -h), (L, -h), (L + .30, 0), (L, h), (-L, h), (-L - .30, 0), (-L, -h))]; k.tube(P, [.11] * len(P), 8, 'xtube'); o = k.build(f'{name} tube {s}', home, shade=True); o.parent = e; o.rotation_euler[0] = s * math.radians(44); o.location.x = .02 * s + .01 * s
    return e
