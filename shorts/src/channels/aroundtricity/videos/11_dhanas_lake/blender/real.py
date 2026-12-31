"""Realistic parts for the Dhanas Lake reel. 1 unit = 1 m, x east, y north, origin = the middle of the floating plant, water at z = 0.
Real: the outlines of both basins, the plant and the road (OpenStreetMap, place.json); the plant as built, after reference pictures: twenty double rows of panels, one wide walkway, stepped edges, straight plank borders east and west, a curved floating bridge.
Illustration: sizes of trees, reeds, birds, mist. Blender 5.x, original geometry."""
import bpy, math, random, json, os
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts, land
from lib import Mesh, mat, M, srgb, lerp, clamp, smooth, leaf, TAU
from kit import NG, S, mesh_from, grid_faces, modifier, mesh_points, fbm
from parts import node_mat, sattr, mix
from land import noise, pos, obj, ramp_of, bump, value, stand
HERE = os.path.dirname(os.path.abspath(__file__)); PL = json.load(open(os.path.join(HERE, 'place.json'))); sm = lambda u: (lambda t: t * t * (3 - 2 * t))(np.clip(u, 0, 1)); mixc = lambda a, b, t: np.asarray(a) * (1 - np.asarray(t)[..., None]) + np.asarray(b) * np.asarray(t)[..., None]
UP, LO, RAFT, ROAD, RIV = [np.array(PL[k], float) for k in ('upper', 'lower', 'raft', 'road', 'river')]
def seg(x, y, P):                                                # distance to a line of points
    d = np.full(np.shape(x), 1e9)
    for p, q in zip(P[:-1], P[1:]): e = q - p; t = np.clip(((x - p[0]) * e[0] + (y - p[1]) * e[1]) / max(1e-9, e @ e), 0, 1); d = np.minimum(d, np.hypot(x - p[0] - t * e[0], y - p[1] - t * e[1]))
    return d
def inside(x, y, P):
    k = np.zeros(np.shape(x), bool)
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]): k ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return k
def soften(P, n=14, r=.34):                                      # the mapped outline has 12 corners; real banks are round
    Q = P[:-1]; out = []
    for i in range(len(Q)):
        a, b, c = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]; p, q = b + (a - b) * r, b + (c - b) * r
        for t in np.linspace(0, 1, n): out.append((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q)
    return np.array(out + out[:1])
UPS, LOS = soften(UP), soften(LO)
DAM = np.array([(-93.0, -9.5), (-24.0, -117.0)]); DAM_N = np.array([.8415, .5402])            # the straight stone bank between the two basins, and the way across it (towards the plant)
def where(x, y):                                                 # in the water?, distance to the nearest shore, distance to the road, to the dry stream
    x, y = np.asarray(x, float), np.asarray(y, float); w = 1.6 * (fbm(x * .11, y * .11, 41, 4) - .5) * 2; I = inside(x + w * .5, y - w * .5, UPS) | inside(x + w * .5, y - w * .5, LOS); return I, np.minimum(seg(x, y, UPS), seg(x, y, LOS)), seg(x, y, ROAD), seg(x, y, RIV)
def west(x, y): i = np.argsort(ROAD[:, 1]); return np.asarray(x) - np.interp(y, ROAD[i, 1], ROAD[i, 0])      # > 0: on the forest side of the road
def ground(x, y):
    I, d, r, v = where(x, y); n = fbm(np.asarray(x) * .035, np.asarray(y) * .035, 9, 5); z = np.where(I, -np.minimum(1.7, .10 + d * .34), np.minimum(1.15, .06 + d * .42) + .9 * (n - .5) * sm((d - 3) / 12)); z = np.where(~I, z + 7.0 * sm((d - 260) / 1500) * n, z); f = sm((r - 4.2) / 3.0); z = np.where(I, z, z * f + 1.25 * (1 - f)); b = sm((v - 9) / 9); return np.where(I, z, z * b + (.22 + .25 * n) * (1 - b)), I, d, r, v

# ------------------------------------------------------------------ materials
def setup():
    M.update({'float': None, 'black': mat('Black floats', S('#15181A'), .55), 'alu': mat('Aluminium', S('#C6CCD0'), .32, metal=.85), 'buoy': mat('Buoys', S('#F2A900'), .4, coat=.3), 'white': mat('White plastic', S('#EDEFEE'), .42, coat=.2), 'bark': mat('Bark', (1, 1, 1), .92, .25, 3.0, .3, attr=True), 'skin': mat('Clothes', (1, 1, 1), .8, attr=True), 'bird': mat('Birds', (1, 1, 1), .7, attr=True), 'lamp': mat('Lamp post', S('#2F3A3C'), .5, metal=.4)})
    m, g, b, o = node_mat('Floats'); r = g.n('ShaderNodeObjectInfo').outputs['Random']; n = noise(g, pos(g), 2.1, 5.0, .6); n2 = noise(g, pos(g), 17.0, 4.0); c = g.v('SCALE', tuple(S('#D9DEDF')), g.m('ADD', .70, g.m('ADD', g.m('MULTIPLY', r, .16), g.m('ADD', g.m('MULTIPLY', n, .22), g.m('MULTIPLY', n2, .10))))); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .46; bump(g, b, n2, .12, .01); M['float'] = m
    # a solar module: 12 x 6 cells under one sheet of glass, silver frame. uv = place inside the module (0..1), rnd = its own number
    m, g, b, o = node_mat('Solar glass'); u, v, rn = g.sep(sattr(g, 'cell')[1]); W, H = 2.28, 1.13
    x, y = g.m('MULTIPLY', u, W), g.m('MULTIPLY', v, H); edge = g.m('MINIMUM', g.m('MINIMUM', x, g.m('SUBTRACT', W, x)), g.m('MINIMUM', y, g.m('SUBTRACT', H, y))); frame = g.m('LESS_THAN', edge, .028)
    cx, cy = g.m('DIVIDE', g.m('SUBTRACT', x, .045), (W - .09) / 12), g.m('DIVIDE', g.m('SUBTRACT', y, .035), (H - .07) / 6); gx, gy = [g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', q), .5)) for q in (cx, cy)]; gap = g.m('GREATER_THAN', g.m('MAXIMUM', gx, gy), .482); half = g.m('LESS_THAN', g.m('ABSOLUTE', g.m('SUBTRACT', x, W / 2)), .010); bus = g.m('MULTIPLY', g.m('LESS_THAN', g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('MULTIPLY', cy, 5.0)), .5)), .045), .35)
    cell = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.xyz(g.m('FLOOR', cx), g.m('FLOOR', cy), rn)}, noise_dimensions='3D').outputs[0]; k = g.v('SCALE', tuple(S('#101B38')), g.m('ADD', .75, g.m('MULTIPLY', cell, .5))); k = mix(g, bus, k, S('#8C97A6')); k = mix(g, g.m('MULTIPLY', g.m('MAXIMUM', gap, half), .80), k, S('#8FA0B4')); k = mix(g, frame, k, S('#C9D0D4')); dust = noise(g, pos(g), .9, 5.0, .6); k = mix(g, g.m('MULTIPLY', g.step(dust, .45, .8), .10), k, S('#A79A84'))
    g.L.new(k, b.inputs['Base Color']); g.L.new(g.m('ADD', .30, g.m('MULTIPLY', frame, .1)), b.inputs['Roughness']); g.L.new(g.m('MULTIPLY', frame, .8), b.inputs['Metallic']); b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat IOR'].default_value = 1.45; g.L.new(g.m('ADD', .075, g.m('MULTIPLY', g.step(dust, .4, .8), .05)), b.inputs['Coat Roughness']); M['pv'] = m
def pulse(front, along=(-.69, -.72), width=1.6, tail=7.0, strength=9.0, colour='#FFA406', stay=0.0):
    """power runs through the plant: a wave of light on the frames and joints of the modules. front(frame) = how far it has come along the direction `along` (metres from the middle). stay = what keeps glowing behind it"""
    m = M['pv']; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; b = g.N['Principled BSDF']; u, v, _ = g.sep(sattr(g, 'cell')[1]); x, y = g.m('MULTIPLY', u, 2.28), g.m('MULTIPLY', v, 1.13); e = g.m('MINIMUM', g.m('MINIMUM', x, g.m('SUBTRACT', 2.28, x)), g.m('MINIMUM', y, g.m('SUBTRACT', 1.13, y))); line = g.m('SUBTRACT', 1.0, g.step(e, .015, .060))
    cx, cy = [g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', q), .5)) for q in (g.m('DIVIDE', x, .19), g.m('DIVIDE', y, .1883))]; grid = g.step(g.m('MAXIMUM', cx, cy), .455, .492); P = pos(g); X_, Y_, _ = g.sep(P); d = g.m('SUBTRACT', g.m('ADD', g.m('MULTIPLY', X_, along[0]), g.m('MULTIPLY', Y_, along[1])), g.m('ADD', value(g, 'Front', front), g.m('MULTIPLY', g.m('SUBTRACT', noise(g, P, .16, 3.0), .5), 9.0)))
    band = g.m('EXPONENT', g.m('MINIMUM', g.m('DIVIDE', d, tail), g.m('MULTIPLY', g.m('MAXIMUM', d, 0.0), -1.0 / width))); band = g.m('ADD', band, g.m('MULTIPLY', g.m('LESS_THAN', d, 0.0), stay)); s_ = g.m('MULTIPLY', g.m('MULTIPLY', band, g.m('ADD', line, g.m('MULTIPLY', grid, .30))), strength); b.inputs['Emission Color'].default_value = (*S(colour), 1); g.L.new(s_, b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'
def ring(radius, strength, width=.9, tail=7.0, colour='#FFB63A', centre=(0.0, 0.0)):
    """a circle of light that runs over the water, away from the plant. radius(frame) in metres, strength(frame)"""
    m = M['water']; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; b = g.N['Principled BSDF']; P = pos(g); x, y, _ = g.sep(P); dx, dy = g.m('SUBTRACT', x, centre[0]), g.m('SUBTRACT', y, centre[1]); wob = g.m('MULTIPLY', g.m('SUBTRACT', noise(g, P, .55, 4.0, .6), .5), 3.2); d = g.m('SUBTRACT', g.m('ADD', g.m('SQRT', g.m('ADD', g.m('MULTIPLY', dx, dx), g.m('MULTIPLY', dy, dy))), wob), value(g, 'Radius', radius)); rip = g.step(noise(g, g.v('ADD', g.v('MULTIPLY', P, (1.0, .42, 1.0)), g.xyz(0.0, 0.0, g.m('MULTIPLY', value(g, 'Ring frame', lambda f: f), .035))), 5.6, 4.0, .70), .50, .74)
    band = g.m('EXPONENT', g.m('MINIMUM', g.m('DIVIDE', d, tail), g.m('MULTIPLY', g.m('MAXIMUM', d, 0.0), -1.0 / width))); b.inputs['Emission Color'].default_value = (*S(colour), 1); g.L.new(g.m('MULTIPLY', g.m('MULTIPLY', band, g.m('ADD', .13, g.m('MULTIPLY', rip, 1.5))), value(g, 'Ring', strength)), b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'
def ground_mat():
    m, g, b, o = node_mat('Ground'); P = pos(g); n = noise(g, P, .55, 8.0, .65); n5 = noise(g, P, 5.5, 6.0, .6); c = g.v('SCALE', sattr(g, 'Col')[0], g.m('ADD', .45, g.m('ADD', g.m('MULTIPLY', n, .62), g.m('MULTIPLY', n5, .48)))); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .2; bump(g, b, g.m('ADD', n, g.m('MULTIPLY', n5, .6)), .7, .18); M['ground'] = m
def water_mat(tint='#1E2F27', calm=.35, speed=1.0, rough=.018, size=1.0, film=None, deep='#143A32', green='#48694E', low='#38613C', ior=1.333):
    """still lake water: a mirror with small ripples, wind lanes where it is rougher, green and murky when you look straight down.
    film(frame) 0..1: the colours of the real picture from space: a green film of plants on the water, open dark water along the bank, the lower basin greener"""
    m, g, b, o = node_mat('Lake water'); P = pos(g); F = value(g, 'Frame', lambda f: f); x, y, z = g.sep(P); t = g.m('MULTIPLY', F, .020 * speed)
    w = [g.n('ShaderNodeTexNoise', {'Vector': g.xyz(g.m('ADD', x, g.m('MULTIPLY', F, a * speed)), g.m('MULTIPLY', y, st), z), 'W': g.m('MULTIPLY', t, k), 'Scale': sc * size, 'Detail': 3.0, 'Roughness': .55}, noise_dimensions='4D').outputs[0] for sc, st, a, k in ((.42, 1.5, .010, .9), (1.7, 1.25, -.008, 1.6), (6.0, 1.1, .006, 2.6))]
    lanes = g.step(noise(g, g.v('MULTIPLY', P, (.012, .035, 0.0)), 1.0, 4.0, .55, .6), .40, .66); h = g.m('ADD', g.m('MULTIPLY', w[0], .62), g.m('ADD', g.m('MULTIPLY', w[1], .24), g.m('MULTIPLY', w[2], .075))); h = g.m('MULTIPLY', h, g.m('ADD', calm, g.m('MULTIPLY', lanes, 1 - calm)))
    c = g.v('SCALE', tuple(S(tint)), g.m('ADD', .7, g.m('MULTIPLY', noise(g, P, .03, 4.0), .6)))
    if film:
        across = g.m('ADD', g.m('MULTIPLY', g.m('ADD', x, 93.0), float(DAM_N[0])), g.m('MULTIPLY', g.m('ADD', y, 9.5), float(DAM_N[1]))); edge = g.m('ADD', across, g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', noise(g, P, .055, 6.0, .62, 1.2), .5), 34.0), g.m('MULTIPLY', g.m('SUBTRACT', noise(g, P, .5, 4.0, .6), .5), 5.0)))
        streak = noise(g, g.v('MULTIPLY', P, (.05, .16, 0.0)), 1.0, 6.0, .6, .8); mot = noise(g, P, .9, 5.0, .65); gr = g.v('SCALE', tuple(S(green)), g.m('ADD', .62, g.m('ADD', g.m('MULTIPLY', streak, .44), g.m('MULTIPLY', mot, .28)))); dk = g.v('SCALE', tuple(S(deep)), g.m('ADD', .8, g.m('MULTIPLY', streak, .4))); lw = g.v('SCALE', tuple(S(low)), g.m('ADD', .72, g.m('MULTIPLY', streak, .5)))
        top = mix(g, g.step(edge, 33.0, 38.0), dk, gr); top = mix(g, g.step(across, 0.0, 1.0), lw, top); c = mix(g, value(g, 'Film', film), c, top)
    g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['IOR'].default_value = ior; bp = g.n('ShaderNodeBump', {'Strength': 1.0, 'Distance': .055, 'Height': h}); g.L.new(bp.outputs[0], b.inputs['Normal']); M['water'] = m; return m

# ------------------------------------------------------------------ the plant
A_ = math.radians(5.4); ROT = lambda p: (p[0] * math.cos(A_) - p[1] * math.sin(A_), p[0] * math.sin(A_) + p[1] * math.cos(A_)); LOC = np.stack([RAFT[:, 0] * math.cos(A_) + RAFT[:, 1] * math.sin(A_), -RAFT[:, 0] * math.sin(A_) + RAFT[:, 1] * math.cos(A_)], 1)
def span(y):                                                     # from .. to of the plant along x at the height y (its own axes)
    X = [p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) for p, q in zip(LOC[:-1], LOC[1:]) if (p[1] > y) != (q[1] > y)]; return (min(X), max(X)) if X else (0, 0)
def cube_type():
    k = Mesh(); k.box((-.247, -.247, -.14), (.247, .247, .30), 'float'); c = bpy.data.collections.new('Float cube'); land.PROTO.children.link(c); o = k.build('Cube', c, .045); return c
def cubes(name, home, P, parent=None):
    P = np.asarray(P, float); n = len(P); r = np.random.default_rng(3); o = stand(name, home, bpy.data.collections.get('Float cube') or cube_type(), np.c_[P[:, 0], P[:, 1], r.normal(0, .010, n)], np.full(n, A_) if P.shape[1] < 3 else P[:, 2], np.ones(n), np.zeros(n)); return o
def plant(home, tilt=9.0, seed=4):
    """returns the number of modules and the list of rows (middle y in the plant's own axes, from x, to x)"""
    r = np.random.default_rng(seed); y0, y1 = LOC[:, 1].min(), LOC[:, 1].max(); WALK, EDGE = 2.0, 1.25; pitch = (y1 - y0 - WALK - 2 * EDGE) / 20; W, H, T = 2.28, 1.13, math.radians(tilt); V, F, U, MI, CU, rows = [], [], [], [], [], []; black = Mesh()
    def quad(a, b, c, d, uv, rn): i = len(V); V.extend([a, b, c, d]); F.append((i, i + 1, i + 2, i + 3)); U.extend([(*q, rn) for q in uv])
    for i in range(20):
        yc = y0 + EDGE + pitch * (i + .5) + (WALK if i >= 11 else 0); a0, b0 = span(yc - pitch * .42); a1, b1 = span(yc + pitch * .42); a, b = max(a0, a1), min(b0, b1); n = int((b - a - 3.6) // (W + .022)); L = n * (W + .022); x0 = (a + b) / 2 - L / 2; rows.append((yc, x0, x0 + L)); yl = yc - H * math.cos(T) + .32; zl = .50
        for j in range(n):
            for k in range(2):                                   # two modules deep, low edge to the south
                e = k * (H + .02); q0, q1 = [(yl + (e + s) * math.cos(T), zl + (e + s) * math.sin(T)) for s in (0, H)]; X0 = x0 + j * (W + .022); dz = r.normal(0, .0045, 4); rn = r.uniform(0, 97); P4 = [(X0, q0[0], q0[1] + dz[0]), (X0 + W, q0[0], q0[1] + dz[1]), (X0 + W, q1[0], q1[1] + dz[2]), (X0, q1[0], q1[1] + dz[3])]; quad(*P4, ((0, 0), (1, 0), (1, 1), (0, 1)), rn)
                lo = [(p[0], p[1], p[2] - .035) for p in P4]
                for s in range(4): quad(P4[s], lo[s], lo[(s + 1) % 4], P4[(s + 1) % 4], ((0, 0),) * 4, rn)
        black.box((x0 + .1, yl + .10, -.1), (x0 + L - .1, yl + 2 * H * math.cos(T) - .12, .42), 'black')
        yw = yl + 2 * H * math.cos(T) + .32                      # the narrow walkway behind each row, and the white pads at both ends
        if i != 10 and i != 19: CU += [(x, yw) for x in np.arange(max(span(yw)[0], a - .4), min(span(yw)[1], b + .4), .5)]
        for x_, s in ((x0 - .30, -1), (x0 + L + .30, 1)):
            far = a if s < 0 else b; m = max(2, int(abs(far - x_) / .5) + 1); CU += [(x_ + s * .5 * q, yc + (t - 2.5) * .5) for q in range(m) for t in range(6)]
    yw = y0 + EDGE + pitch * 11 + WALK / 2; a, b = span(yw); CU += [(x, yw + t * .5) for x in np.arange(a, b, .5) for t in (-1.5, -.5, .5, 1.5)]
    for y_, s in ((y0 + .25, 1), (y1 - .25, -1)): a, b = span(y_ + s * .4); CU += [(x, y_ + s * .5 * t) for x in np.arange(a + .2, b - .2, .5) for t in range(3)]
    for s in (-1, 1): X = LOC[:, 0].min() if s < 0 else LOC[:, 0].max(); lim = sorted([p[1] for p in LOC[:-1] if abs(p[0] - X) < 2.2]); CU += [(X - s * (.25 + .5 * t), y_) for y_ in np.arange(lim[0], lim[-1], .5) for t in range(6)]
    CU = np.unique(np.round(np.array(CU) * 2) / 2, axis=0); CU = CU[[not any(x0 - .05 < x < x1 + .05 and yc - 1.0 < y < yc + 1.15 for yc, x0, x1 in rows) for x, y in CU]]
    P = np.array([ROT(p) for p in CU]); cubes('Plant floats', home, P); V = np.array(V); V[:, :2] = np.stack([V[:, 0] * math.cos(A_) - V[:, 1] * math.sin(A_), V[:, 0] * math.sin(A_) + V[:, 1] * math.cos(A_)], 1)
    o = mesh_from('Solar modules', V, F, home, 'pv', shade=False); parts.vattr(o, 'cell', U); b = black.build('Under the panels', home); b.rotation_euler[2] = A_
    yw = y0 + EDGE + pitch * 11 + WALK / 2; a, b = span(yw); k = Mesh()      # small things on the wide walkway: white domes, boxes, one weather mast; buoys round the edge
    [k.lathe([(.46, .28), (.46, .36), (.40, .52), (.24, .64), (.03, .68)], 20, 'white', (x + d, yw, 0)) for x in np.linspace(a + 6, b - 6, 5) for d in (0, 1.15)]; [k.box((x, yw + .45, .3), (x + .7, yw + .85, 1.25), 'white') for x in np.linspace(a + 11, b - 11, 4)]; k.tube([Vector((b - 2, yw, .3)), Vector((b - 2, yw, 3.4))], [.035, .025], 8, 'alu'); k.box((b - 2.25, yw - .12, 2.6), (b - 1.75, yw + .12, 3.0), 'white')
    for i in range(18): t = TAU * i / 18; q = 41.2; k.ball((q * math.cos(t), q * .955 * math.sin(t), .10), .20, 'buoy', 12, 8)
    o = k.build('Things on the plant', home, shade=True); o.rotation_euler[2] = A_; print('modules', len(F) // 5, 'float cubes', len(CU), 'pitch', round(pitch, 2)); return len(F) // 5, rows
def bridge(home, pts=((-36.5, 15.5), (-47, 27), (-60, 27), (-69.5, 13.5))):          # the curved floating footbridge from the plant's north-west corner to the bank
    p = [np.array(q, float) for q in pts]; L = []; last = None
    for t in np.linspace(0, 1, 900):
        q = (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]; d = 3 * (1 - t) ** 2 * (p[1] - p[0]) + 6 * t * (1 - t) * (p[2] - p[1]) + 3 * t * t * (p[3] - p[2]); h = math.atan2(d[1], d[0]); n = np.array([-math.sin(h), math.cos(h)])
        if last is None or np.hypot(*(q - last)) >= .5: last = q; L += [(*(q + n * s), h) for s in (-.25, .25)]
    cubes('Footbridge', home, L)

# ------------------------------------------------------------------ trees as they stand there: broad crowns, slim eucalyptus, thorny scrub, reeds. Leaves are single small cards, so the outline is loose like a real tree
def real_tree(name, c, seed, H, R, leaves, size, base, tip, trunk=.32, slim=False, bark='#7A6A58'):
    q = random.Random(seed); k = Mesh(); BL = []; b0 = S(bark); lean = Vector((q.gauss(0, .035) * H, q.gauss(0, .035) * H, 0)); T0 = Vector((0, 0, -.3)); top = Vector((lean.x, lean.y, H * (.82 if slim else trunk + .22))); mid = top * .5 + Vector((q.gauss(0, .02) * H, q.gauss(0, .02) * H, 0)); k.tube([T0, Vector((0, 0, .3)), mid, top], [H * .024, H * .017, H * .012, H * .005], 8, 'bark', b0)
    n = 16 if slim else 26
    for i in range(n):
        u = (i + .5) / n; h = H * (trunk + (1 - trunk) * (u ** .85)); prof = math.sin(math.pi * clamp((u * .92 + .10), 0, 1)) ** .7; a = i * 2.39996 + q.uniform(-.5, .5); rr = R * prof * q.uniform(.35, .95) * (.75 if slim else 1); p = Vector((math.cos(a) * rr, math.sin(a) * rr, h)) + lean * (h / H); s = R * q.uniform(.26, .46) * (.72 if slim else 1) * (1.15 - .45 * u); BL.append((p, s)); st = lean * (h / H) * .9 + Vector((0, 0, max(H * trunk * .7, h - rr * .8 - .4))); st.z = min(st.z, top.z); k.tube([st, st.lerp(p, .55) + Vector((0, 0, .06 * H * q.random())), p], [H * .0065, H * .004, H * .0015], 5, 'bark', b0)
    for p, s in BL: k.ball(tuple(p), s * .62, 'leaf', 8, 6, [x * .30 for x in base], (1, 1, .8))
    n0 = len(k.v); parts.leafcloud(k, BL, leaves, size, q, base, tip); o = k.build(name, c); a = o.data.attributes.new('fl', 'FLOAT', 'POINT'); a.data.foreach_set('value', [0.0] * len(k.v)); return o
def forest_types(leaves=5200):
    c = bpy.data.collections.new('Forest types'); land.PROTO.children.link(c); M['leaf'] = parts.leaf_material('Forest leaves', translucent=.34, rough=.62)
    L = [(12.5, 5.0, 1, .42, '#1D3D28', '#4E7A48', .30, False), (11.0, 4.6, 1, .40, '#23472C', '#5C8250', .28, False), (17.5, 3.0, .7, .44, '#2C4D38', '#6F967A', .30, True), (15.5, 2.7, .62, .42, '#33543E', '#7A9E82', .34, True), (8.2, 4.4, .8, .34, '#2F4727', '#7C8A4C', .24, False), (13.8, 5.6, 1.1, .44, '#183624', '#44704A', .30, False), (9.6, 3.7, .7, .36, '#434F2C', '#94985A', .30, False)]
    for i, (H, R, n, s, a, b, t, sl) in enumerate(L): real_tree(f'Tree {i}', c, 60 + i, H, R, int(leaves * n), s, S(a), S(b), t, sl, '#8F8674' if sl else '#5A4C3D')
    return c
def reed_types():
    c = bpy.data.collections.new('Reed types'); land.PROTO.children.link(c); M['grass'] = mat('Reeds', (1, 1, 1), .7, attr=True, translucent=.4); lib.SHAPE.setdefault('blade', [(0, .012), (.35, .016), (.75, .010), (1, .0)])
    for i in range(5):
        k = Mesh(); r = random.Random(900 + i)
        for _ in range(46): leaf(k, Vector((r.gauss(0, .30), r.gauss(0, .30), -.1)), Vector((r.gauss(0, .16), r.gauss(0, .16), 1)), Vector((r.gauss(0, 1), r.gauss(0, 1), .1)), r.uniform(1.1, 2.5), 'blade', S('#4A5128'), S('#A79A5A'), r.uniform(.05, .32), .3, 'grass')
        if i % 2: [k.tube([Vector((x, y, 1.0)), Vector((x * 1.1, y * 1.1, h))], [.010, .008], 5, 'grass', S('#7A6A3A')) or k.ball((x * 1.1, y * 1.1, h + .16), .035, 'grass', 7, 6, S('#5A3A22'), (1, 1, 5.0)) for x, y, h in [(r.gauss(0, .3), r.gauss(0, .3), r.uniform(1.7, 2.5)) for _ in range(5)]]
        k.build(f'Reed {i}', c)
    return c

# ------------------------------------------------------------------ birds: twelve wing positions, one picked for every frame
def bird_types(name='Wing beats', body='#2A2622', wing='#3A352F', s=1.0, n=12):
    c = bpy.data.collections.new(name); land.PROTO.children.link(c); B, W_ = S(body), S(wing)
    for i in range(n):
        ph = TAU * i / n; k = Mesh(); up = .55 * math.sin(ph) + .12; tipu = .75 * math.sin(ph - .9); k.tube([Vector((x * s, 0, z * s)) for x, z in ((-.34, .02), (-.22, .02), (0, 0), (.16, .02), (.30, .05), (.44, .07), (.52, .07))], [v * s for v in (.012, .055, .085, .06, .030, .034, .006)], 10, 'bird', B); [k.grid([[(-.32 * s, 0, .02 * s), (-.52 * s, y * s, .02 * s)] for y in (-.09, .09)], 'bird', [tuple(B)] * 4)]
        for sg in (-1, 1):
            R = []
            for u in np.linspace(0, 1, 9): y = u * .86; z = (up * min(u, .45) / .45 * .30 + (max(0, u - .45) / .55) * (.26 * up + .34 * tipu)); ch = .20 * (1 - u ** 2.4) + .03; x = .08 - .16 * u ** 1.5; R.append([((x + ch * .45) * s, sg * y * s, z * s), ((x - ch * .1) * s, sg * y * s, (z + .015) * s), ((x - ch * .8) * s, sg * y * s, (z - .01) * s)])
            k.grid(R, 'bird', [tuple(W_)] * 27)
        k.build(f'Beat {i:02d}', c, shade=True)
    return c
def flock(name, home, coll, Q, rate=.55, n=12):                  # Q: (position at frame 0, speed m/s as a vector, phase, size)
    o = mesh_points(name, [q[0] for q in Q], home, {'ph': [q[2] for q in Q], 'scl': [q[3] for q in Q], 'rz': [math.atan2(q[1][1], q[1][0]) for q in Q]}, {'v': [q[1] for q in Q]}); g = NG(name); F = g.frame(); sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); bob = g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', F, rate * TAU / n), g.attr('ph'))), -.07); g.L.new(g.v('ADD', g.v('SCALE', g.attr('v', 'FLOAT_VECTOR'), g.m('DIVIDE', F, 30.0)), g.xyz(0.0, 0.0, bob)), sp.inputs['Offset'])
    ci = g.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip = g.n('GeometryNodeInstanceOnPoints'); g.L.new(sp.outputs[0], ip.inputs['Points']); g.L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; fi = g.n('FunctionNodeFloatToInt', rounding_mode='FLOOR'); g.L.new(g.m('FLOORED_MODULO', g.m('ADD', g.m('MULTIPLY', F, rate), g.m('MULTIPLY', g.attr('ph'), n / TAU)), float(n)), fi.inputs[0]); g.L.new(fi.outputs[0], ip.inputs['Instance Index']); e = g.n('FunctionNodeEulerToRotation'); g.L.new(g.xyz(0.0, 0.0, g.attr('rz')), e.inputs[0]); g.L.new(e.outputs[0], ip.inputs['Rotation']); g.L.new(g.attr('scl'), ip.inputs['Scale']); g.L.new(ip.outputs[0], g.o.inputs[0]); modifier(o, g, 'Fly'); return o
def person(name, c, at, face=0.0, shirt='#E4572E', legs='#2C3440', arm=0.0, s=1.0):
    k = Mesh(); q = lambda *p: Vector(p) * s
    for d in (-1, 1): k.tube([q(d * .10, .02 * d, 0), q(d * .10, .03 * d, .45), q(d * .08, 0, .86)], [.055 * s, .065 * s, .085 * s], 8, 'skin', S(legs)); k.tube([q(d * .19, 0, 1.42), q(d * (.27 + .10 * arm), .04, 1.16 + .10 * arm), q(d * (.25 + .2 * arm), .10, .90 + .5 * arm)], [.05 * s, .04 * s, .034 * s], 7, 'skin', S(shirt))
    k.tube([q(0, 0, .84), q(0, 0, 1.12), q(0, 0, 1.40), q(0, 0, 1.52)], [.13 * s, .135 * s, .165 * s, .07 * s], 10, 'skin', S(shirt)); k.ball(tuple(q(0, .01, 1.66)), .105 * s, 'skin', 12, 9, S('#8A5A3E'), (.92, 1, 1.15)); k.ball(tuple(q(0, -.015, 1.70)), .108 * s, 'skin', 12, 9, S('#1A1512'), (.95, 1.02, 1.05)); o = k.build(name, c, shade=True); o.location = at; o.rotation_euler[2] = face; return o

# ------------------------------------------------------------------ sky, sun, mist
def sun_dir(az, el): a, e = math.radians(az), math.radians(el); return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))      # az = compass
def morning(sc, az=116.0, el=6.5, sky=1.0, sun=4.2, colour='#FFB36B', disc=140.0, cloud=.75, haze=1.6, size=.62, day=None, day_sky=.05, day_sun=4.6, day_az=138.0, day_el=36.0, rich=1.0, amb=None, sky_el=None):
    """real sky (Blender's scattering model) with high thin clouds that are lit from the sun's side, the sun itself and its glow. day(frame) 0..1 = the morning turns into bright day (the picture of a satellite).
    The colours of the sky stand still: they belong to the sun's height in picture frame_start + 40 (Blender keeps frame_start at 0 or above), or to sky_el, for a scene that must match another one"""
    w = bpy.data.worlds.new('Morning ' + sc.name); w.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = w.node_tree, w.node_tree.nodes, w.node_tree.links; d = g.n('ShaderNodeTexCoord').outputs['Generated']; x, y, z = g.sep(d); elf = el if callable(el) else (lambda f: el); el = elf(sc.frame_start + 40) if sky_el is None else sky_el; D = sun_dir(az, el); DV = g.xyz(*[value(g, 'Sun ' + 'XYZ'[i], (lambda f, i=i: sun_dir(az, elf(f))[i])) for i in range(3)])
    t = g.n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING', sun_disc=False, sun_elevation=math.radians(el), sun_rotation=math.radians(az), aerosol_density=haze, air_density=1.0, ozone_density=1.2, altitude=350); base = g.v('SCALE', t.outputs[0], sky)
    cs = g.v('DOT_PRODUCT', d, DV, out=1); near = g.m('MAXIMUM', cs, 0.0); low = g.m('SUBTRACT', 1.0, g.step(z, .0, .42)); warm = g.m('MULTIPLY', g.m('MULTIPLY', g.m('ADD', .25, g.m('MULTIPLY', g.m('POWER', near, 2.0), .75)), low), rich); base = mix(g, warm, base, g.v('MULTIPLY', base, (1.30, .80, .42)))
    q = g.m('DIVIDE', 1.0, g.m('ADD', g.m('MAXIMUM', z, 0.0), .10)); P = g.xyz(g.m('MULTIPLY', x, q), g.m('MULTIPLY', y, q), 0.0); wp = g.v('ADD', P, g.v('SCALE', noise(g, P, .55, 3.0, out=1), 1.3)); n1 = noise(g, g.v('MULTIPLY', wp, (.55, 1.25, 1.0)), .62, 9.0, .60, .3); n2 = noise(g, g.v('MULTIPLY', wp, (1.0, 2.6, 1.0)), 2.1, 7.0, .62); f = g.m('MULTIPLY', g.step(g.m('ADD', g.m('MULTIPLY', n1, .72), g.m('MULTIPLY', n2, .28)), .47, .68), g.m('MULTIPLY', g.step(z, .015, .16), cloud))
    lit = g.m('POWER', near, 2.2); cc = mix(g, lit, S('#7F86A8'), S('#FF9E5E')); cl = g.v('SCALE', cc, g.m('MULTIPLY', sky, g.m('ADD', 3.6, g.m('ADD', g.m('MULTIPLY', lit, 7.0), g.m('MULTIPLY', g.m('POWER', near, 24.0), 14.0))))); c = mix(g, f, base, cl)
    ang = g.m('ARCCOSINE', g.m('MINIMUM', cs, 1.0)); r0 = math.radians(size / 2); dk = g.step(ang, r0 * 1.35, r0 * .55); glow = g.m('ADD', g.m('ADD', g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', ang, -26.0)), 18.0), g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', ang, -85.0)), 90.0)), g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', ang, -7.0)), 5.0)); c = g.v('ADD', c, g.v('SCALE', tuple(S('#FFB066')), g.m('MULTIPLY', sky, g.m('ADD', g.m('MULTIPLY', dk, disc), glow))))
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = sun; l.color = srgb(colour); l.angle = math.radians(size); o = bpy.data.objects.new('Sun', l); sc.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (-D).to_track_quat('-Z', 'Y'); g.N['Background'].inputs[1].default_value = 1.0; sc.world = w
    if day:
        t2 = g.n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING', sun_disc=False, sun_elevation=math.radians(day_el), sun_rotation=math.radians(day_az), aerosol_density=.8, air_density=1.0, ozone_density=1.0, altitude=350); c = mix(g, value(g, 'Day', day), c, g.v('SCALE', t2.outputs[0], day_sky))
        for fr in range(sc.frame_start, sc.frame_end + 1): u = day(fr); o.rotation_quaternion = (-sun_dir(lerp(az, day_az, u), lerp(elf(fr), day_el, u))).to_track_quat('-Z', 'Y'); o.keyframe_insert('rotation_quaternion', frame=fr); l.energy = lerp(sun, day_sun, u); l.keyframe_insert('energy', frame=fr); l.color = [lerp(p, q_, u) for p, q_ in zip(srgb(colour), srgb('#FFF3E0'))]; l.keyframe_insert('color', frame=fr)
    if amb: lp = g.n('ShaderNodeLightPath'); c = mix(g, g.m('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']), g.v('MULTIPLY', c, amb), c)
    g.L.new(c, g.N['Background'].inputs[0]); return o
def mist(home, name='Mist', box=(-330, 420, -330, 330), top=17.0, density=.0075, h=4.5, scale=.016, drift=.012, g_=.62, clear=.25, colour='#FFFFFF', near=None):
    """ground fog over the water: thick at the surface, gone at `top`; patches drift with the wind. A real volume, so the sun makes shafts between the trees"""
    x0, x1, y0, y1 = box; m = bpy.data.materials.new(name); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); P = pos(g); x, y, z = g.sep(P); F = value(g, 'Frame', lambda f: f); n = noise(g, g.xyz(g.m('ADD', x, g.m('MULTIPLY', F, drift * 30)), y, g.m('ADD', g.m('MULTIPLY', z, 2.6), g.m('MULTIPLY', F, .05))), scale, 5.0, .58, .4); dn = g.m('MULTIPLY', g.m('EXPONENT', g.m('DIVIDE', g.m('MAXIMUM', z, 0.0), -h)), g.m('ADD', clear, g.m('MULTIPLY', g.step(n, .40, .72), 2.0))); dn = g.m('MULTIPLY', g.m('MULTIPLY', dn, g.m('SUBTRACT', 1.0, g.step(z, top * .55, top))), value(g, 'Density', density if callable(density) else (lambda f: density)))
    if near: (ux, uy), a0, a1, low = near; dn = g.m('MULTIPLY', dn, g.m('SUBTRACT', 1.0, g.m('MULTIPLY', g.step(g.m('ADD', g.m('MULTIPLY', x, ux), g.m('MULTIPLY', y, uy)), a0, a1), 1.0 - low)))       # thinner on the camera's side
    v = g.n('ShaderNodeVolumeScatter', {'Color': (*S(colour), 1), 'Density': dn, 'Anisotropy': g_}); g.L.new(v.outputs[0], g.N['Material Output'].inputs['Volume']); M[name] = m; k = Mesh(); k.box((x0, y0, .02), (x1, y1, top), name); o = k.build(name, home); return o
def haze(names, amount, az=116.0, el=5.0, reach=1500.0, sunny=(1.10, .66, .36), shade=(.26, .28, .38), most=.92):
    """amount(frame) 0..1; mixes the colour of the morning air into materials by their distance from the camera"""
    for nm in names:
        m = M.get(nm)
        if not m: continue
        g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; out = [n for n in g.N if n.type == 'OUTPUT_MATERIAL'][0]; old = out.inputs['Surface'].links[0].from_socket; cd = g.n('ShaderNodeCameraData'); I = g.n('ShaderNodeNewGeometry').outputs['Incoming']; cs = g.m('MAXIMUM', g.m('MULTIPLY', g.v('DOT_PRODUCT', I, tuple(sun_dir(az, el)), out=1), -1.0), 0.0)
        f = g.m('MULTIPLY', g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.m('EXPONENT', g.m('DIVIDE', cd.outputs['View Distance'], -reach))), most), value(g, 'Haze', amount)); col = mix(g, g.m('POWER', cs, 7.0), shade, sunny); e = g.n('ShaderNodeEmission', {'Color': col, 'Strength': 1.0}); k = g.n('ShaderNodeMixShader', {'Fac': f}); g.L.new(old, k.inputs[1]); g.L.new(e.outputs[0], k.inputs[2]); g.L.new(k.outputs[0], out.inputs['Surface']); m.cycles.emission_sampling = 'NONE'
