"""The plan as an architect's model: board with rivers and layered hills, superblocks with houses, parks, small markets and trees, wire roads, the two centres, a woven hand fan.
1 unit = 1 cm on the table. Everything is placed by (u, v) of plan.npz, so each house has its place in both plans. Illustration: no real buildings, no sector numbers."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector
import lib
from lib import Mesh, M, lerp, srgb, TAU, mat
from kit import NG, S, mesh_from, grid_faces, modifier, mesh_points, fbm, vn, sm, mixc
from parts import vattr, sattr, mix, tree_mesh, node_mat
NPZ = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plan.npz')); FAR_ = 99999.0
class Plan:
    def __init__(s, key): s.key, s.T = key, NPZ[key]
    def at(s, u, v):
        a, b = np.clip(np.asarray(u, float) / 6, 0, 1) * (s.T.shape[0] - 1), np.clip(np.asarray(v, float) / 5, 0, 1) * (s.T.shape[1] - 1); i, j = np.minimum(np.floor(a).astype(int), s.T.shape[0] - 2), np.minimum(np.floor(b).astype(int), s.T.shape[1] - 2); p, q = (a - i)[..., None], (b - j)[..., None]
        return (s.T[i, j] * (1 - p) + s.T[i + 1, j] * p) * (1 - q) + (s.T[i, j + 1] * (1 - p) + s.T[i + 1, j + 1] * p) * q
    def ang(s, u, v): d = s.at(np.asarray(u) + .04, v) - s.at(np.asarray(u) - .04, v); return np.arctan2(d[..., 1], d[..., 0])
    def outline(s, grow=0.0, n=60):
        a, b = np.linspace(0, 6, n), np.linspace(0, 5, n); z, o = 0 * a, 0 * a; P = np.concatenate([s.at(a, z)[:-1], s.at(o + 6, b)[:-1], s.at(a[::-1], z + 5)[:-1], s.at(o, b[::-1])[:-1]]); Q = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = np.stack([-Q[:, 1], Q[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
        for _ in range(6): N = (np.roll(N, 1, 0) + N * 2 + np.roll(N, -1, 0)); N /= np.linalg.norm(N, axis=1)[:, None]
        P = P + N * grow; return P
A, B = Plan('A'), Plan('B')
MAIN_U, MAIN_V = {0, 2, 3, 6}, {0, 1, 2, 5}

def blueprint(name, base, line, step=5.0, major=25.0, w=.045):    # the petrol table with fine drawing lines, like a cutting mat
    m, g, b, o = node_mat(name); x, y, z = g.sep(g.n('ShaderNodeTexCoord').outputs['Object']); near = lambda q, st, wd: g.m('SUBTRACT', 1.0, g.step(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('ADD', g.m('DIVIDE', q, st), .5)), .5)), wd * .55 / st, wd / st)); k = g.m('MAXIMUM', g.m('MULTIPLY', g.m('MAXIMUM', near(x, step, w), near(y, step, w)), .55), g.m('MAXIMUM', near(x, major, w * 1.7), near(y, major, w * 1.7))); mx = g.n('ShaderNodeMix', data_type='RGBA'); g.L.new(k, mx.inputs[0]); mx.inputs[6].default_value = (*S(base), 1); mx.inputs[7].default_value = (*S(line), 1); g.L.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .08; return m
def materials(hazed=lambda m: m):
    M.update({'board': mat('Petrol lacquer', S('#125566'), .42, .06, .22, coat=.15), 'table': blueprint('Blueprint table', '#0B3843', '#2A6D79'), 'brass': mat('Brass', S('#E8B64A'), .24, metal=1.0), 'river': mat('Blue resin', S('#2C9DB6'), .08, coat=.8), 'bank': mat('River bank', S('#CDB98C'), .85, .1, 2.0), 'lawnc': mat('Felt lawn', (1, 1, 1), .95, .16, 2.2, .3, attr=True), 'house': house_material(), 'lane': mat('Inner lanes', S('#E9DDBF'), .8), 'bark': mat('Bark', (1, 1, 1), .9, attr=True),
        'hill': mat('Layered hills', (1, 1, 1), .6, .08, .5, attr=True), 'gold': mat('Gold roads', S('#FFC326'), .26, metal=.55, emit=.42, coat=.3), 'mint': mat('Mint roads', S('#4FDDB0'), .30, emit=.42, coat=.4), 'steel': mat('Steel', S('#D5DADB'), .16, metal=1.0), 'red': mat('Red lacquer', S('#C93E2A'), .25, coat=.5), 'tealp': mat('Teal lacquer', S('#138088'), .25, coat=.5), 'paper': mat('Drawing paper', S('#F6EEDB'), .9, .03, .5), 'pine': mat('Pine', S('#E3BC84'), .6, .2, 2.0), 'lead': mat('Graphite', S('#22282B'), .4), 'trace': mat('Contour light', S('#FFE9A8'), .4, emit=2.4), 'ivory': mat('Ivory', S('#F6EEDC'), .5, coat=.2), 'coral': mat('Coral', S('#FF7E5C'), .5, coat=.2), 'ink': mat('Petrol ink', S('#09272E'), .5),
        'palm': mat('Palm strips', (1, 1, 1), .72, .10, 1.2, .2, attr=True), 'frill': mat('Frill', (1, 1, 1), .8, attr=True, translucent=.15), 'handle': mat('Painted handle', (1, 1, 1), .3, attr=True, coat=.5)})
# ------------------------------------------------------------------ rise out of the board (frame t0) and sink back (frame t1); hidden parts wait inside the solid board
def _k(g, dur=15.0): F = g.frame(); u = g.m('MINIMUM', g.m('MAXIMUM', g.m('DIVIDE', g.m('SUBTRACT', F, g.attr('t0')), dur), 0.0), 1.0); k = g.m('SUBTRACT', 1.0, g.m('MULTIPLY', g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', u, -5.2)), g.m('COSINE', g.m('MULTIPLY', u, 6.4))), g.m('SUBTRACT', 1.0, u))); return g.m('MULTIPLY', k, g.m('SUBTRACT', 1.0, g.step(F, g.attr('t1'), g.m('ADD', g.attr('t1'), 16.0))))
_G = {}
def rise():
    if 'rise' not in _G:
        g = _G['rise'] = NG('Rise'); k = _k(g); p = g.n('GeometryNodeInputPosition').outputs[0]; c = g.attr('cen', 'FLOAT_VECTOR'); d = g.v('SUBTRACT', p, c); x, y, z = g.sep(d); cx, cy, cz = g.sep(c); w = g.m('ADD', .3, g.m('MULTIPLY', k, .7)); s = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], s.inputs['Geometry']); g.L.new(g.xyz(g.m('ADD', cx, g.m('MULTIPLY', x, w)), g.m('ADD', cy, g.m('MULTIPLY', y, w)), g.m('ADD', cz, g.m('SUBTRACT', g.m('MULTIPLY', z, k), g.m('MULTIPLY', g.m('SUBTRACT', 1.0, k), .55)))), s.inputs['Position']); g.L.new(s.outputs[0], g.o.inputs[0])
    return _G['rise']
def forest(coll):                                                # tree instances that rise with their block and sway with the attribute-free value "Wind"
    if coll.name not in _G:
        g = _G[coll.name] = NG('Forest ' + coll.name); k = _k(g); ci = g.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip = g.n('GeometryNodeInstanceOnPoints'); g.L.new(g.i.outputs[0], ip.inputs['Points']); g.L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; fi = g.n('FunctionNodeFloatToInt'); g.L.new(g.attr('pick'), fi.inputs[0]); g.L.new(fi.outputs[0], ip.inputs['Instance Index'])
        w = g.n('ShaderNodeValue'); w.name = w.label = 'Wind'; w.outputs[0].default_value = .015; g.wind = w.outputs[0]; F = g.frame(); x, y, z = g.sep(g.n('GeometryNodeInputPosition').outputs[0]); ph = g.m('ADD', g.m('MULTIPLY', F, .42), g.m('ADD', g.m('MULTIPLY', y, -.16), g.attr('rz'))); e = g.n('FunctionNodeEulerToRotation'); g.L.new(g.xyz(g.m('MULTIPLY', g.m('ADD', .5, g.m('SINE', ph)), w.outputs[0]), g.m('MULTIPLY', g.m('COSINE', ph), g.m('MULTIPLY', w.outputs[0], .5)), g.attr('rz')), e.inputs[0]); g.L.new(e.outputs[0], ip.inputs['Rotation']); g.L.new(g.m('MULTIPLY', k, g.attr('size')), ip.inputs['Scale']); g.L.new(ip.outputs[0], g.o.inputs[0])
    return _G[coll.name]
FACES = np.array([(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def house_material():                                            # ivory card houses; windows only show when the camera is close, so the far views stay calm
    m, g, b, o = node_mat('Ivory houses'); u, v, on = g.sep(sattr(g, 'win')[1]); c = sattr(g, 'Col')[0]; fu, fv = g.m('FRACT', u), g.m('FRACT', v); cx, cy, _ = g.sep(sattr(g, 'cen')[1])
    near = g.m('SUBTRACT', 1.0, g.step(g.n('ShaderNodeCameraData').outputs['View Distance'], 36.0, 70.0)); cell = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.xyz(g.m('FLOOR', u), g.m('FLOOR', v), g.m('ADD', cx, g.m('MULTIPLY', cy, 3.1)))}, noise_dimensions='3D').outputs[0]
    some = g.m('MULTIPLY', g.m('MULTIPLY', on, near), g.m('LESS_THAN', cell, .90)); inside = lambda x0, x1, y0, y1: g.m('MULTIPLY', g.m('MULTIPLY', g.m('GREATER_THAN', fu, x0), g.m('LESS_THAN', fu, x1)), g.m('MULTIPLY', g.m('GREATER_THAN', fv, y0), g.m('LESS_THAN', fv, y1)))
    fr = g.m('MULTIPLY', inside(.17, .83, .20, .86), some); gl = g.m('MULTIPLY', g.m('MULTIPLY', inside(.24, .76, .28, .79), some), g.m('GREATER_THAN', g.m('ABSOLUTE', g.m('SUBTRACT', fu, .5)), .035))
    k = mix(g, fr, c, S('#FFF9EA')); k = mix(g, gl, k, mix(g, g.m('MULTIPLY', cell, 1.05), S('#1C4A56'), S('#5E9AA0'))); g.L.new(k, b.inputs['Base Color']); g.L.new(g.m('SUBTRACT', .62, g.m('MULTIPLY', gl, .50)), b.inputs['Roughness']); return m
def boxes(name, Q, home, m='house', off=(0, 0, 0)):              # Q rows: x, y, half length, half depth, angle, z0, z1, colour(3), centre x, y, t0, t1. Every face has its own corners: crisp edges
    Q = np.array(Q, float); n = len(Q); c = np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float); X, Y = c[None, :, 0] * Q[:, 2:3], c[None, :, 1] * Q[:, 3:4]; co, si = np.cos(Q[:, 4:5]), np.sin(Q[:, 4:5]); V = np.stack([Q[:, 0:1] + X * co - Y * si + off[0], Q[:, 1:2] + X * si + Y * co + off[1], np.where(c[None, :, 2] > 0, Q[:, 6:7], Q[:, 5:6]) + off[2]], -1)
    V = V[:, FACES].reshape(-1, 3); F = np.arange(20 * n).reshape(-1, 4); h = Q[:, 6] - Q[:, 5]; W = np.zeros((n, 5, 4, 3)); fl = np.maximum(1, np.round(h / .20)); r20 = lambda a: np.repeat(a, 20, 0)
    for f in range(1, 5): bays = np.maximum(1, np.round(2 * Q[:, 2 if f % 2 else 3] / .175)); W[:, f, 1, 0] = W[:, f, 2, 0] = bays; W[:, f, 2, 1] = W[:, f, 3, 1] = fl; W[:, f, :, 2] = (h > .2)[:, None]
    o = mesh_from(name, V, F, home, m, r20(Q[:, 7:10]), {'t0': r20(Q[:, 12]), 't1': r20(Q[:, 13])}, shade=False); vattr(o, 'cen', np.c_[r20(Q[:, 10:12]) + np.array(off[:2]), np.full(20 * n, off[2])]); vattr(o, 'win', W.reshape(-1, 3)); modifier(o, rise(), 'Rise'); return o
def trees_kinds(home):
    c = bpy.data.collections.new('Model trees'); home.children.link(c); G = [('#2F6B2B', '#7DB24A'), ('#285E2A', '#69A344'), ('#3A7A31', '#96C255'), ('#2E6636', '#74AE58')]
    for i, (a, b) in enumerate(G): tree_mesh(f'Model tree {i}', c, 10 + i, (9.5, 10.5, 8.5, 9)[i], (4.4, 4.7, 4.0, 4.2)[i], 620, 1.15, S(a), S(b))
    for i in range(2): tree_mesh(f'Model tree {4 + i} gold', c, 30 + i, 8.8, 4.2, 800, 1.0, S('#C98F00'), S('#FFD028'))
    return c
def wire(name, P, r, home, m, z=.16, f0=-10.0, f1=-5.0, flat=.7, closed=False):   # a road or contour as a wire that draws itself between frames f0 and f1
    P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if closed else P; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(12, int(L[-1] / .35)); t = np.linspace(0, L[-1], n); P = np.stack([np.interp(t, L, P[:, i]) for i in range(2)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); a = np.linspace(0, TAU, 11)[:-1]
    V = np.concatenate([(P[:, None] + N[:, None] * (np.cos(a) * r)[None, :, None]), np.broadcast_to((z + np.sin(a) * r * flat)[None, :, None], (n, 10, 1))], -1).reshape(-1, 3); F = np.array([(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(n - 1) for j in range(10)]); o = mesh_from(name, V, F, home, m, attrs={'u': np.repeat(t / L[-1], 10), 'f0': np.full(n * 10, f0), 'f1': np.full(n * 10, f1)})
    if 'grow' not in _G:
        import kit; _G['grow'] = kit.growing('Draw itself')
    modifier(o, _G['grow'], 'Draw'); return o

# ------------------------------------------------------------------ the board: petrol lacquer with a brass edge, two rivers, hills in layers at the head
def board(home, plan, seed=1, off=(0, 0, 0), w=33.0, y0=-27.0, y1=34.0, th=1.7, layers=9):
    ox, oy, oz = off; k = Mesh(); R = 1.6; ring = [(sx * (w - R) + R * math.cos(a), (y1 - R if sy > 0 else y0 + R) + R * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + 15 * i) for i in range(7)]]; n = len(ring)
    def slab(rg, z0, z1, m): i = len(k.v); k.v += [(x + ox, y + oy, z0 + oz) for x, y in rg] + [(x + ox, y + oy, z1 + oz) for x, y in rg]; k.f += [tuple(range(i + n, i + 2 * n))] + [(i + j, i + (j + 1) % n, i + n + (j + 1) % n, i + n + j) for j in range(n)]; k.m += [m] * (n + 1)
    slab(ring, -th, 0.0, 'board'); cx, cy = 0, (y0 + y1) / 2; big = [(x + .16 * np.sign(x - cx), y + .16 * np.sign(y - cy)) for x, y in ring]; slab(big, -th + .18, -.22, 'brass'); k.build('Board', home, .05)
    for sd in (-1, 1):                                           # the two seasonal rivers beside the city, each with a sandy bank
        t = np.linspace(0, 1, 160); y = lerp(y1 - 3, y0 + .02, t); edge = np.interp(y, *(lambda q: (q[:, 1][np.argsort(q[:, 1])], q[:, 0][np.argsort(q[:, 1])]))(plan.at(np.full(60, 6.0 if sd > 0 else 0.0), np.linspace(0, 5, 60)))); x = np.clip(edge + sd * 3.8, -w + 1.9, w - 1.9) * .5 + .5 * sd * (w - 3.2) + .55 * np.sin(y * .21 + seed + sd) + .22 * np.sin(y * .53 + 2 * sd)
        for nme, wd, z_, m_ in (('River bank', 1.02 + .35 * t + .14 * np.sin(y * .5), .015, 'bank'), ('River', .60 + .34 * t + .10 * np.sin(y * .7), .035, 'river')): V = np.stack([np.stack([x + s * wd + ox, y + oy, 0 * y + z_ + oz], 1) for s in (-1, 1)], 1).reshape(-1, 3); mesh_from(nme, V, grid_faces(160, 2, True), home, m_, shade=False)
    x = np.linspace(-w + .5, w - .5, 260); prev = None; hc = [S(c) for c in ('#1A5F6B', '#1F6D78', '#267C85', '#2E8B92', '#38999D', '#46A7A7', '#57B3AF', '#6CBFB7', '#86CBC0')]
    for i in range(layers):
        f = y1 - 13.2 + 1.36 * i + 5.0 * (fbm(x * .055, 0 * x + 3.7, seed + 40, 3, .5) - .5) + (1.1 + .30 * i) * (fbm(x * .16, 0 * x + i * .21, seed + 50, 3, .5) - .5) * 2 + 1.2 * np.abs(x / w) ** 3 * (-1 if i < 4 else 0); f = f if prev is None else np.maximum(f, prev + .5); f = np.minimum(f, y1 - .5 - .10 * (layers - i)); prev = f; z0, z1 = .5 * i - .02 + oz, .5 * (i + 1) + oz; m = len(x); V = np.concatenate([np.stack([x + ox, f + oy, 0 * x + z1], 1), np.stack([x + ox, 0 * x + y1 - .4 + oy, 0 * x + z1], 1), np.stack([x + ox, f + oy, 0 * x + z0], 1), np.stack([x + ox, f + oy, 0 * x + z1], 1)]); F = np.concatenate([grid_faces(2, m), grid_faces(2, m, False, 2 * m)]); c = np.concatenate([np.tile(hc[i], (2 * m, 1)), np.tile(S('#E7C27A') * (.62 + .05 * i), (2 * m, 1))]); mesh_from(f'Hill layer {i + 1}', V, F, home, 'hill', c, shade=False)

# ------------------------------------------------------------------ the city on it
IV = [S(h) for h in ('#F5ECD9', '#EFE2C6', '#FAF4E6', '#E9D8B8')]; RF = [S(h) for h in ('#F1E6CE', '#E6D3AC', '#D98F63', '#C96F4C', '#FBF6EA')]
def city(home, plan, T, seed=5, off=(0, 0, 0), t0=lambda u, v: -99.0, t1=lambda u, v: FAR_, dense=1.0):
    q = random.Random(seed); H, TR, CE, LA = [], [], [], []; pt = lambda u, v: plan.at(np.array(u), np.array(v)); mu, mv = .078, .088
    for i in range(6):
        for j in range(5):
            cu, cv = i + .5, j + .5; a, b = np.linspace(i + mu, i + 1 - mu, 11), np.linspace(j + mv, j + 1 - mv, 10); AA, BB = np.meshgrid(a, b); top = plan.at(AA, BB); g = mixc(S('#5E9A45'), S('#86B95A'), np.array([q.random()]))[0]; CE.append((top, g, pt(cu, cv), t0(cu, cv), t1(cu, cv)))
            def add(ua, vb, l, d, h, m=0, col=None, rf=None):
                u, v = i + ua, j + vb; p = pt(u, v); an = float(plan.ang(np.array(u), np.array(v))) + m; t, s = t0(u, v) + q.uniform(3, 9), t1(u, v) + q.uniform(0, 6); c = q.choice(IV) if col is None else col; r = q.choices(RF, [6, 4, 2, 1.4, 3])[0] if rf is None else rf; H.append((*p, l, d, an, .10, .14 + h, *c, *p, t, s)); H.append((*p, l + .035, d + .035, an, .14 + h, .20 + h, *r, *p, t, s))
                if rf is None and q.random() < .35: o = q.uniform(-.4, .4) * l; H.append((p[0] + o * math.cos(an), p[1] + o * math.sin(an), l * .34, d * .55, an, .20 + h, .34 + h, *c, *p, t, s))
            biz = (i, j) == (2, 1)
            if biz:                                              # the business centre: taller blocks round a square
                for ua, vb, l, d, h, m in ((.22, .24, .62, .30, 1.15, 0), (.50, .20, .80, .28, 1.7, 0), (.78, .24, .62, .30, 1.3, 0), (.16, .52, .62, .28, 1.5, 1.57), (.84, .52, .62, .28, 1.9, 1.57), (.24, .80, .62, .30, 1.4, 0), (.50, .82, .80, .28, 1.1, 0), (.76, .80, .62, .30, 1.6, 0), (.36, .50, .34, .34, 2.5, 0), (.64, .50, .34, .34, 2.1, 0)): add(ua, vb, l, d, h, m, S('#F8F0DF'), S('#FF8F6C'))
            else:
                rows = [(b_, x) for b_ in (.105, .205, .795, .895) for x in np.arange(.085, .93, .066 / dense)] + [(b_, x) for b_ in (.305, .695) for x in np.arange(.09, .27, .066)] + [(b_, x) for b_ in (.305, .695) for x in np.arange(.74, .93, .066)]
                for b_, x in rows:
                    if q.random() < .13: continue
                    add(x + q.uniform(-.006, .006), b_ + q.uniform(-.008, .008), .205 * q.uniform(.82, 1.12), .165 * q.uniform(.85, 1.15), q.uniform(.26, .50))
                for b_ in np.arange(.40, .64, .085):
                    for x in (.085, .165, .835, .915):
                        if q.random() > .15: add(x, b_, .19, .165, q.uniform(.26, .48), math.pi / 2)
                add(.5, .315, .95, .16, .26, 0, S('#F6E7C8'), S('#FF8F6C')); add(.40, .69, .42, .24, .34, 0, S('#EDE2CB'), S('#D9C7A2')); add(.60, .69, .30, .24, .28, math.pi / 2, S('#EDE2CB'), S('#D9C7A2'))      # its own small market and a school
                for _ in range(26):
                    r, an = math.sqrt(q.random()), q.uniform(0, TAU); ua, vb = .5 + .235 * r * math.cos(an), .505 + .125 * r * math.sin(an)
                    if abs(math.hypot((ua - .5) / .235, (vb - .505) / .125)) > .35: TR.append((i + ua, j + vb, q.uniform(.055, .082), q.choice((0, 1, 2, 3))))
            for b_ in (.155, .845): LA.append((i, j, [(x, b_) for x in np.linspace(.05, .95, 24)]))
            for x in (.125, .875): LA.append((i, j, [(x, b_) for b_ in np.linspace(.155, .845, 20)]))
            LA.append((i, j, [(.5 + .26 * math.cos(a), .505 + .145 * math.sin(a)) for a in np.linspace(0, TAU, 44)]))
    for i in range(7):                                           # street trees on both sides of every road
        for v in np.arange(.12, 4.95, .115):
            if abs(v - round(v)) < .12: continue
            for s in (-1, 1):
                u = i + s * .098
                if 0 < u < 6 or i in (0, 6): p = u; TR.append((min(max(p, -.0), 6.0), v, q.uniform(.045, .062), 4 + q.randrange(2) if plan.key == 'B' and q.random() < .30 else q.randrange(4)) if 0 < u < 6 else (0, 0, 0, 0))
    for j in range(6):
        for u in np.arange(.13, 5.95, .10):
            if abs(u - round(u)) < .12: continue
            for s in (-1, 1):
                v = j + s * .112
                if 0 < v < 5: TR.append((u, v, q.uniform(.045, .062), 4 + q.randrange(2) if plan.key == 'B' and q.random() < .30 else q.randrange(4)))
    TR = [t for t in TR if t[2] > 0]; ox, oy, oz = off; V, F, C, CN, T0, T1 = [], [], [], [], [], []
    for top, g, cn, a, b in CE:                                  # raised felt lawns, one per superblock
        ny, nx = top.shape[:2]; n0 = sum(len(x) for x in V); tp = np.c_[top.reshape(-1, 2), np.full(ny * nx, .12)]; rim = [*range(nx), *[r * nx + nx - 1 for r in range(1, ny)], *[(ny - 1) * nx + c for c in range(nx - 2, -1, -1)], *[r * nx for r in range(ny - 2, 0, -1)]]; low = tp[rim] * (1, 1, 0) - (0, 0, .05); nr = len(rim); V.append(np.r_[tp, low]); F.append(grid_faces(ny, nx, True) + n0); F.append(np.array([(rim[r], rim[(r + 1) % nr], ny * nx + (r + 1) % nr, ny * nx + r) for r in range(nr)]) + n0); m_ = len(V[-1]); C.append(np.tile(g, (m_, 1))); CN.append(np.tile([*cn, 0], (m_, 1))); T0.append(np.full(m_, a)); T1.append(np.full(m_, b))
    V = np.concatenate(V) + np.array(off); CN = np.concatenate(CN) + np.array(off); o = mesh_from('Superblocks', V, np.concatenate(F), home, 'lawnc', np.concatenate(C), {'t0': np.concatenate(T0), 't1': np.concatenate(T1)}, shade=False); vattr(o, 'cen', CN); modifier(o, rise(), 'Rise')
    V, F, T0, T1, CN = [], [], [], [], []
    for i, j, L in LA:                                           # the pale lanes inside each block
        L = np.array(L); P = plan.at(i + L[:, 0], j + L[:, 1]); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; N = np.stack([-t[:, 1], t[:, 0]], 1); n0 = len(V) * 1; m_ = len(P); base = sum(len(x) for x in V); V.append(np.stack([np.c_[P - N * .055, np.full(m_, .135)], np.c_[P + N * .055, np.full(m_, .135)]], 1).reshape(-1, 3)); F.append(grid_faces(m_, 2, True) + base); T0.append(np.full(2 * m_, t0(i + .5, j + .5) + 2)); T1.append(np.full(2 * m_, t1(i + .5, j + .5))); CN.append(np.tile([*pt(i + .5, j + .5), 0], (2 * m_, 1)))
    o = mesh_from('Inner lanes', np.concatenate(V) + np.array(off), np.concatenate(F), home, 'lane', None, {'t0': np.concatenate(T0), 't1': np.concatenate(T1)}, shade=False); vattr(o, 'cen', np.concatenate(CN) + np.array(off)); modifier(o, rise(), 'Rise')
    boxes('Houses', H, home, 'house', off); TR = np.array(TR); P = plan.at(TR[:, 0], TR[:, 1]); o = mesh_points('Trees', np.c_[P + np.array(off[:2]), np.full(len(P), .11 + oz)], home, {'t0': [t0(u, v) + q.uniform(4, 12) for u, v in TR[:, :2]], 't1': [t1(u, v) + q.uniform(0, 6) for u, v in TR[:, :2]], 'rz': [q.uniform(0, TAU) for _ in P], 'pick': TR[:, 3], 'size': TR[:, 2]}); modifier(o, forest(T), 'Forest'); print(plan.key, 'houses', len(H), 'trees', len(P))
def head(home, plan, off=(0, 0, 0), t0=-99.0, t1=FAR_, m='house'):   # the government centre at the head of the plan: a plain group of blocks, no real building
    c = plan.at(np.array(2.5), np.array(0.0)); an = float(plan.ang(np.array(2.5), np.array(.02))); I, R = S('#FBF5E8'), S('#F3E4BE'); Q = []
    for x, y, l, d, h in ((0, 1.75, 3.3, 1.10, .16), (-1.75, 1.95, 1.05, .34, 1.35), (.35, 2.0, .62, .52, 1.0), (1.95, 1.8, .72, .62, 1.2), (0, 1.05, 1.5, .18, .3)): px, py = c[0] + x * math.cos(an) - y * math.sin(an), c[1] + x * math.sin(an) + y * math.cos(an); Q += [(px, py, l, d, an, -.02, h, *I, *c, t0, t1), (px, py, l + .07, d + .07, an, h, h + .09, *R, *c, t0, t1)]
    boxes('Government centre', Q, home, m, off); return c
def roads(home, plan, m, off=(0, 0, 0), time=lambda ax, i: (-10.0, -5.0), z=.15):   # every road its own wire object
    O = []
    for ax, n, main in (('u', 7, MAIN_U), ('v', 6, MAIN_V)):
        for i in range(n): t = np.linspace(0, 5 if ax == 'u' else 6, 120); P = plan.at(np.full(120, float(i)), t[::-1]) if ax == 'u' else plan.at(t, np.full(120, float(i))); f0, f1 = time(ax, i); o = wire(f'Road {plan.key} {ax}{i}', P, .30 if i in main else .19, home, m, z, f0, f1); o.location = off; O.append((ax, i, o))
    return O

# ------------------------------------------------------------------ a hand fan woven from palm strips; its blade has the outline of plan B, the handle sits at the narrow end
def pankha(home, plan=B):
    root = lib.empty('Hand fan', home); q = random.Random(3); nu, nv = 30, 26; V, F, C = [], [], []; pal = {'p': S('#E9CB8C'), 'r': S('#C23A28'), 't': S('#12777E'), 'g': S('#F0A81C')}; e = lambda a: 1 - (a / 1) ** 2
    def ribbon(fix, i, n, m, w, pick):
        k = m * 6 + 1; t = np.linspace(0, 1, k); a = np.full(k, (i + .5) / n); zz = .11 * np.cos(np.pi * (t * m - .5)) * (1 if (i % 2) ^ (fix == 'v') else -1); L = []
        for s in (-1, 1): b = a + s * w / n; uv = (b * 6, t * 5) if fix == 'u' else (t * 6, b * 5); p = plan.at(*uv); L.append(np.c_[p * 1.035, zz + .02 * fix.count('v')])
        base = sum(len(x) for x in V); V.append(np.stack(L, 1).reshape(-1, 3)); F.append(grid_faces(k, 2) + base); C.append(np.tile(pal[pick] * q.uniform(.86, 1.10), (2 * k, 1)))
    pat = lambda i, n: 'r' if i in (1, n - 2) else 't' if i in (3, n - 4, n // 2) else 'g' if i in (5, n - 6) else 'p'
    for i in range(nu): ribbon('u', i, nu, nv, .43, pat(i, nu))
    for j in range(nv): ribbon('v', j, nv, nu, .43, pat(j, nv))
    o = mesh_from('Woven blade', np.concatenate(V), np.concatenate(F), home, 'palm', np.concatenate(C), shade=False); o.parent = root
    O = plan.outline(1.0, 90); n = len(O); a = np.arange(n); Tn = np.roll(O, -1, 0) - np.roll(O, 1, 0); N = np.stack([-Tn[:, 1], Tn[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None]; s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([O, O[:1]]), axis=0), axis=1))]; m = 1100; t = np.linspace(0, s0[-1], m, endpoint=False); P = np.stack([np.interp(t, s0, np.r_[O[:, i], O[0, i]]) for i in range(2)], 1); Nn = np.stack([np.interp(t, s0, np.r_[N[:, i], N[0, i]]) for i in range(2)], 1); pl = np.sin(t * TAU / 1.25); R_ = [np.c_[P + Nn * r, z * pl + zz] for r, z, zz in ((-.55, .0, .16), (.1, .10, .22), (1.3, .34, .05), (2.5, .55, -.15), (2.7, .56, -.17))]; V = np.stack(R_, 1).reshape(-1, 3); k = 5; F = np.array([(i * k + j, ((i + 1) % m) * k + j, ((i + 1) % m) * k + j + 1, i * k + j + 1) for i in range(m) for j in range(k - 1)]); c = np.tile(np.stack([S('#E0A21A'), S('#B62E22'), S('#C83A2A'), S('#C83A2A'), S('#FFD25A')]), (m, 1)); o = mesh_from('Frill', V, F, home, 'frill', c); o.parent = root
    top = plan.at(np.array(3.0), np.array(0.0)); k = Mesh(); prof = [(.0, -20), (.62, -20), (.78, -12), (.70, -2), (.80, 0), (.70, .4), (.95, 1.0), (1.15, 1.8), (.85, 2.8), (.72, 4), (.95, 9), (1.05, 13), (.80, 15.6), (1.2, 16.6), (1.35, 17.8), (.9, 19.0), (.0, 19.4)]; cs = ['#7A3B1E', '#7A3B1E', '#7A3B1E', '#7A3B1E', '#E0A21A', '#E0A21A', '#B62E22', '#B62E22', '#12777E', '#8A4423', '#8A4423', '#8A4423', '#E0A21A', '#B62E22', '#B62E22', '#E0A21A', '#E0A21A']; seg = 28
    for (r, y), h in zip(prof, cs):
        for b in range(seg): an = TAU * b / seg; k.v.append((top[0] + r * math.cos(an), top[1] + y, .1 + r * .9 * math.sin(an))); k.c.append(tuple(S(h)))
    for i in range(len(prof) - 1):
        for b in range(seg): k.f.append((i * seg + b, (i + 1) * seg + b, (i + 1) * seg + (b + 1) % seg, i * seg + (b + 1) % seg)); k.m.append('handle')
    o = k.build('Handle', home, shade=True); o.parent = root; return root, Vector((top[0], top[1] + 14, 0))

# ------------------------------------------------------------------ a few things of an architect at the corners of the table
def pencil(home, at, rz, body, L=17.5):
    k = Mesh(); k.tube([Vector((0, 0, 0)), Vector((L, 0, 0))], [.40, .40], 6, body); k.tube([Vector((L, 0, 0)), Vector((L + 1.8, 0, 0))], [.40, .11], 6, 'pine'); k.tube([Vector((L + 1.8, 0, 0)), Vector((L + 2.3, 0, 0))], [.11, .01], 6, 'lead'); k.tube([Vector((-.8, 0, 0)), Vector((0, 0, 0))], [.41, .41], 16, 'brass'); o = k.build('Pencil', home); o.location, o.rotation_euler = at, (0, 0, rz); return o
def roll(home, at, rz, L=46.0, r=2.3, band='red'):
    k = Mesh(); a, b = Vector((0, 0, r)), Vector((L, 0, r)); k.tube([a, b], [r, r], 40, 'paper'); [k.tube([a.lerp(b, u), a.lerp(b, u + .016)], [r + .06, r + .06], 40, band) for u in (.2, .78)]; o = k.build('Rolled drawing', home); o.location, o.rotation_euler = at, (0, 0, rz); return o
