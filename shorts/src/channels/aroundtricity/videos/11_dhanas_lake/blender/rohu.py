"""A rohu (Labeo rohita, the common big carp of North Indian lakes) as an original model: body, scales, gill cover, eye and seven fins from measured carp proportions
(greatest depth 27 % of the length, head 22 %, 44 scales along the side, forked tail). Length 1 = snout to the root of the tail; head towards +x; the origin sits 35 % behind the snout.
The scales are a picture that is computed here (no photo, no downloaded texture). Swimming = a wave that runs down the body and grows towards the tail."""
import bpy, math
import numpy as np
from mathutils import Vector
import kit, parts, land
from lib import M, TAU
from kit import NG, S, mesh_from, grid_faces, modifier, fbm, pchip
from parts import node_mat, sattr, mix
from land import noise, value
SX = [0, .012, .03, .06, .10, .15, .20, .26, .33, .41, .50, .60, .70, .80, .88, .94, 1.0]
TOP = [-.002, .021, .037, .055, .075, .096, .115, .134, .148, .154, .148, .128, .102, .075, .058, .054, .060]
BOT = [-.018, -.036, -.047, -.058, -.070, -.083, -.094, -.105, -.113, -.116, -.110, -.095, -.075, -.057, -.047, -.047, -.056]
WID = [.006, .026, .036, .046, .056, .064, .070, .074, .076, .075, .070, .059, .045, .030, .019, .012, .006]
_t, _b, _w = pchip(SX, TOP), pchip(SX, BOT), pchip(SX, WID); T_, B_, W_ = [np.vectorize(f) for f in (_t, _b, _w)]
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); PIV = .35
GILL = lambda v: .222 - .034 * ((np.asarray(v) - .47) / .36) ** 2           # the rear edge of the gill cover, v = 0 belly .. 1 back
def surface(s, v, side=1.0):                                     # a point on the skin
    s, v = np.asarray(s, float), np.asarray(v, float); t, b, w = T_(s), B_(s), W_(s); ph = v * math.pi; cover = 1 + .055 * sm(s, .10, .19) * (1 - sm(s, GILL(v) - .0015, GILL(v) + .0025)) * sm(v, .10, .22) * (1 - sm(v, .74, .86))
    y = w * np.abs(np.sin(ph)) ** (.80 + .16 * (1 - sm(s, .05, .25))) * cover; z = (t + b) / 2 - (t - b) / 2 * np.cos(ph); return np.stack(np.broadcast_arrays(PIV - s, side * y, z), -1)

# ------------------------------------------------------------------ the skin: colour, relief, gloss, metal, computed on a grid along the fish (columns) and round one side (rows)
def skin(W=2400, H=900, seed=5):
    s, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); N, R = 44, 15; x, y = (s - .205) / (.79 / N), (v - .015) / .97 * R; best = np.full(s.shape, 1e9); dx, dy, idn = np.zeros(s.shape), np.zeros(s.shape), np.zeros(s.shape)
    for dr in (-1, 0, 1):                                        # overlapping scales: the one nearer to the head lies on top
        r = np.floor(y) + dr; off = .5 * (r % 2)
        for dc in (-2, -1, 0, 1):
            xc = np.floor(x - off) + dc + off; u, w = (x - xc) / 1.30, (y - r - .5) / .88; k = (u * u + w * w <= 1) & (xc < best); best = np.where(k, xc, best); dx, dy = np.where(k, u, dx), np.where(k, w, dy); idn = np.where(k, xc * 7.31 + r * 131.7, idn)
    rr = np.hypot(dx, dy); h1 = np.modf(np.abs(np.sin(idn * 12.9898 + seed) * 43758.5453))[0]; h2 = np.modf(h1 * 57.31)[0]; rim = 1 - sm(1 - rr, .015, .20); on = sm(s, GILL(v) + .001, GILL(v) + .010) * (1 - sm(s, .955, .99)); on = on * sm(v, .01, .05)
    lay = lambda *L: [S(L[0][1]) * np.ones((*s.shape, 1))][0] if len(L) == 1 else None
    def ramp(L):
        c = np.ones((*s.shape, 1)) * S(L[0][1])
        for (a, _), (b, h) in zip(L, L[1:]): t = sm(v, a, b)[..., None]; c = c * (1 - t) + S(h) * t
        return c
    n1, n2 = fbm(s * 26, v * 9, 3, 5), fbm(s * 150, v * 60, 8, 4); vv = v + .03 * (n1 - .5)
    body = ramp([(.06, '#DCD8CA'), (.24, '#BDBBA8'), (.52, '#A3A48F'), (.72, '#6F735C'), (.92, '#31382B')]); mix_ = lambda a, b, t: a * (1 - t[..., None]) + np.asarray(b) * t[..., None]
    c = body * (.84 + .32 * h1)[..., None]; c = mix_(c, S('#A97760'), .26 * sm(rr, 1.0, .25) * sm(v, .18, .34) * (1 - sm(v, .70, .86)) * (.5 + h2)); c = c * (1 - .60 * rim * (.45 + .55 * sm(v, .10, .40)))[..., None]; c = c * (1 - .42 * (np.abs(dy) < .11) * sm(dx, .15, .3) * (np.floor(y) == 7))[..., None]
    head = ramp([(.10, '#D2CCBA'), (.34, '#A9A48C'), (.56, '#85836B'), (.76, '#4A4F3C'), (.95, '#2A3025')]) * (.80 + .40 * n1)[..., None]; head = mix_(head, S('#B58F52'), .30 * sm(s, .13, .17) * sm(v, .22, .36) * (1 - sm(v, .56, .70)) * n1 * 1.6); head = head * (1 - .20 * (n2 > .60))[..., None]
    c = mix_(head, c, on); g = GILL(v); vis = sm(v, .12, .22) * (1 - sm(v, .74, .84)); line = lambda d, w: np.exp(-(d / w) ** 2)
    c = c * (1 - .80 * line(s - g - .0035, .0034) * vis)[..., None]; c = mix_(c, S('#6E2A22'), .45 * line(s - g - .0068, .0030) * vis); pre = .166 - .030 * ((v - .42) / .30) ** 2; pv = sm(v, .16, .28) * (1 - sm(v, .60, .70)); c = c * (1 - .42 * line(s - pre, .0016) * pv)[..., None]
    mouth = line(v - (.36 - 2.6 * s), .020) * (1 - sm(s, .026, .040)); c = c * (1 - .86 * mouth)[..., None]; lip = line(v - (.45 - 2.4 * s), .055) * (1 - sm(s, .022, .040)); c = mix_(c, S('#C79A84'), .42 * lip)
    for a, b, q in ((.043, .735, .0042), (.050, .755, .0030)): c = c * (1 - .85 * np.exp(-(((s - a) / q) ** 2 + ((v - b) / (q * 5.6)) ** 2)))[..., None]
    e = np.hypot((s - .092) / .0225, (v - .600) / .118); c = mix_(c, S('#D9C79A'), .5 * line(e - 1.12, .13)); c = c * (1 - .70 * line(e - .98, .10))[..., None]
    z = on * (.62 * dx + .50 * np.sqrt(np.clip(1 - rr * rr, 0, 1)) + .025 * np.sin(rr * 62)) + (1 - on) * (.40 + .10 * n1 + .06 * n2) - .9 * line(s - g - .0035, .0034) * vis - .35 * line(s - pre, .0016) * pv - .9 * mouth + .25 * lip
    rough = .30 + .10 * (1 - on) + .14 * rim * on + .06 * n2; metal = (.34 * on + .24 * (1 - on)) * (1 - .62 * sm(v, .66, .92)); return np.clip(c, 0, 1), z, rough, metal
def image(name, A):
    H, W = A.shape[:2]; im = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True, is_data=True); q = np.ones((H, W, 4), np.float32); q[..., :A.shape[2]] = A; im.pixels.foreach_set(q.ravel()); im.pack(); return im
def materials(W=2400, H=900):
    c, z, r, k = skin(W, H); A, B = image('Rohu colour', c), image('Rohu relief', np.stack([z, r, k], -1)); m, g, b, o = node_mat('Rohu skin'); uv = sattr(g, 'sv')[1]
    ta, tb = [g.n('ShaderNodeTexImage', {'Vector': uv}, image=i, interpolation='Cubic', extension='EXTEND') for i in (A, B)]; x, y, w = g.sep(tb.outputs[0]); g.L.new(ta.outputs[0], b.inputs['Base Color']); g.L.new(y, b.inputs['Roughness']); g.L.new(w, b.inputs['Metallic']); b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .16
    bp = g.n('ShaderNodeBump', {'Strength': 1.0, 'Distance': .0022, 'Height': x}); g.L.new(bp.outputs[0], b.inputs['Normal']); M['rohu'] = m
    m, g, b, o = node_mat('Rohu eye'); a = sattr(g, 'ea')[2]; c = mix(g, g.step(a, .50, .54), S('#050505'), S('#E3B457')); c = mix(g, g.step(a, .60, .80), c, S('#A0502A')); c = mix(g, g.step(a, 1.05, 1.30), c, S('#2A1A12')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .25; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = .015; b.inputs['Coat IOR'].default_value = 1.55; M['rohu eye'] = m
    m, g, b, o = node_mat('Rohu fins'); q = sattr(g, 'fn')[1]; ray, out, base = g.sep(q); st = g.step(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', ray), .5)), .16, .34); dark = g.m('ADD', .62, g.m('MULTIPLY', st, .38)); c = mix(g, g.step(out, .05, .75), S('#8A5240'), S('#6B5A4A')); c = g.v('SCALE', c, dark); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42
    t = g.n('ShaderNodeBsdfTranslucent', {'Color': g.v('SCALE', c, 1.5)}); x = g.n('ShaderNodeMixShader', {0: .48}); g.L.new(b.outputs[0], x.inputs[1]); g.L.new(t.outputs[0], x.inputs[2]); tr = g.n('ShaderNodeBsdfTransparent'); ed = noise(g, g.xyz(g.m('MULTIPLY', ray, .9), g.m('MULTIPLY', out, 2.0), 0.0), 2.2, 3.0); al = g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.m('MULTIPLY', g.m('MULTIPLY', st, .46), g.step(out, .02, .25))), g.m('SUBTRACT', 1.0, g.step(g.m('ADD', out, g.m('MULTIPLY', ed, .16)), 1.04, 1.10)))
    y = g.n('ShaderNodeMixShader', {0: al}); g.L.new(tr.outputs[0], y.inputs[1]); g.L.new(x.outputs[0], y.inputs[2]); g.L.new(y.outputs[0], o.inputs['Surface']); M['rohu fin'] = m

# ------------------------------------------------------------------ the mesh
def fins():
    """(points, faces, s of the body where each point hangs, (ray number, 0 root .. 1 edge, kind))"""
    V, F, SV, Q = [], [], [], []
    def fan(P, D, L, rays, na=34, nb=12, wave=.0, kind=0.0, back=(0, 0, 0)):
        a = np.linspace(0, 1, na); b = np.linspace(0, 1, nb); p, d, l = np.array([P(t) for t in a], float), np.array([D(t) for t in a], float), np.array([L(t) for t in a], float); d /= np.linalg.norm(d, axis=1)[:, None]; off = sum(len(x) for x in V)
        G = p[:, None] + d[:, None] * (l[:, None] * b[None])[..., None] + np.asarray(back, float) * (l[:, None] * b[None] ** 2)[..., None]; G[..., 1] += wave * np.sin(a * 7.0)[:, None] * b[None] ** 2; V.append(G.reshape(-1, 3)); F.append(grid_faces(na, nb, off=off)); SV.append((PIV - G[..., 0]).ravel()); Q.append(np.stack([np.repeat(a * rays, nb), np.tile(b, na), np.full(na * nb, kind)], -1))
    an = lambda t: (-math.cos(math.radians(t)), 0, math.sin(math.radians(t))); L = lambda *K: (lambda t: float(np.interp(t, *zip(*K))))
    fan(lambda t: (PIV - (.375 + .205 * t), 0, _t(.375 + .205 * t) - .006), lambda t: an(66 - 36 * t), L((0, .08), (.08, .168), (.25, .150), (.55, .100), (1, .062)), 16, wave=.006)          # back fin
    fan(lambda t: (PIV - .984 - .010 * math.cos((t - .5) * math.pi), 0, -.050 + .104 * t), lambda t: an(-37 + 74 * t), lambda t: .108 + .150 * abs(2 * t - 1) ** 1.45 * (1 - .28 * max(0, abs(2 * t - 1) - .93) / .07), 22, na=52, nb=14, wave=.004)          # tail
    fan(lambda t: (PIV - (.690 + .072 * t), 0, _b(.690 + .072 * t) + .006), lambda t: an(-64 + 34 * t), L((0, .06), (.10, .128), (.40, .098), (1, .046)), 8, na=22, wave=.004)          # under the tail
    for sd in (-1, 1):
        fan(lambda t: (PIV - .236 - .006 * t, sd * .046, -.052 - .024 * t), lambda t: (-.95 + .34 * t, sd * (.24 + .06 * t), -.06 - .62 * t), L((0, .10), (.12, .150), (.5, .128), (1, .070)), 15, na=26, wave=.003, kind=1.0, back=(-.05, 0, -.02))          # breast fins
        fan(lambda t: (PIV - .455 - .030 * t, sd * .024, -.104), lambda t: (-.86 + .20 * t, sd * .26, -.46 - .26 * t), L((0, .07), (.12, .122), (.5, .100), (1, .055)), 9, na=20, wave=.003, back=(-.05, 0, 0))          # belly fins
    return np.concatenate(V), np.concatenate(F), np.concatenate(SV), np.concatenate(Q)
def eye(side, r=.0195, nu=30, nv=24):
    p = surface(.092, .600, side); q = surface(np.array([.080, .104, .092, .092]), np.array([.600, .600, .54, .66]), side); n = np.cross(q[1] - q[0], q[3] - q[2]); n /= np.linalg.norm(n); n = n if n[1] * side > 0 else -n; a = np.cross((0, 0, 1), n); a /= np.linalg.norm(a); b = np.cross(n, a); th, ph = np.meshgrid(np.linspace(0, 1.75, nv), np.linspace(0, TAU, nu), indexing='ij'); D = np.cos(th)[..., None] * n * .56 + np.sin(th)[..., None] * (np.cos(ph)[..., None] * a + np.sin(ph)[..., None] * b); return (p - n * .0042 + r * D).reshape(-1, 3), th.ravel(), grid_faces(nv, nu)
def rohu(name, home, size, dense=1.0, freq=2.3, phase=0.0, bend=None, amp=1.0, wave=.95):
    """one fish; returns an empty that carries it (key its place and heading). bend(frame): the curve of the body in a turn (+ = the tail to the left)"""
    n = lambda k: max(6, int(k * dense)); s = np.concatenate([np.linspace(0, .04, n(16)), np.linspace(.0425, .26, n(88)), np.linspace(.265, 1.0, n(110))]); ph = np.linspace(0, TAU, n(72) + 1); G, P = np.meshgrid(s, ph, indexing='ij'); v = 1 - np.abs(P / math.pi - 1); sd = np.where(P <= math.pi, 1.0, -1.0); V = surface(G, v, sd); body = mesh_from(name + ' body', V.reshape(-1, 3), grid_faces(len(s), len(ph)), home, 'rohu', attrs={'s': G.ravel()}); parts.vattr(body, 'sv', np.stack([G, v, 0 * v], -1))
    fv, ff, fs, fq = fins(); fin = mesh_from(name + ' fins', fv, ff, home, 'rohu fin', attrs={'s': fs}); parts.vattr(fin, 'fn', fq); O = [body, fin]
    for sd_ in (1, -1): ev, ea, ef = eye(sd_); O.append(mesh_from(f'{name} eye {sd_}', ev, ef, home, 'rohu eye', attrs={'s': PIV - ev[:, 0], 'ea': ea}))
    g = NG(name + ' swims'); a = g.attr('s'); F = g.frame(); A = g.m('MULTIPLY', g.m('ADD', .012, g.m('MULTIPLY', g.m('MULTIPLY', a, a), .072)), amp); y = g.m('MULTIPLY', A, g.m('SINE', g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', g.m('MULTIPLY', a, wave), g.m('MULTIPLY', F, freq / 30.0)), TAU), phase)))
    if bend: d = g.m('MAXIMUM', g.m('SUBTRACT', a, .18), 0.0); y = g.m('ADD', y, g.m('MULTIPLY', g.m('MULTIPLY', d, d), value(g, 'Bend', bend)))
    sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(0.0, y, 0.0), sp.inputs['Offset']); g.L.new(sp.outputs[0], g.o.inputs[0]); e = bpy.data.objects.new(name, None); home.objects.link(e); e.scale = (size,) * 3
    for o in O: modifier(o, g, 'Swim'); o.parent = e
    return e
def swim(e, frames, path, roll=lambda f: 0.0):                    # path(f) -> a point; the head follows the direction of travel
    last = None; e.rotation_mode = 'QUATERNION'
    for f in frames:
        p, q = Vector(path(f)), Vector(path(f + 1.2)) - Vector(path(f - 1.2)); r = q.to_track_quat('X', 'Z')
        if roll(f): r = r @ Vector((1, 0, 0)).to_track_quat('X', 'Z') @ __import__('mathutils').Quaternion((1, 0, 0), math.radians(roll(f)))
        if last and last.dot(r) < 0: r.negate()
        e.location = p; e.rotation_quaternion = r; last = r.copy(); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)
def school_types(name='Rohu poses', n=12, dense=.30, wave=.95, amp=1.0, ghost='Gone'):
    """the same fish as one piece, in n moments of one beat of its tail, for many fish at once (instances). Its own copies of the three materials can fade: the instance attribute `ghost` 0 = there, 1 = gone"""
    c = bpy.data.collections.new(name); land.PROTO.children.link(c); k_ = lambda k: max(6, int(k * dense)); s = np.concatenate([np.linspace(0, .04, k_(16)), np.linspace(.0425, .26, k_(88)), np.linspace(.265, 1.0, k_(110))]); ph = np.linspace(0, TAU, k_(72) + 1); G, P = np.meshgrid(s, ph, indexing='ij'); v = 1 - np.abs(P / math.pi - 1); V0 = surface(G, v, np.where(P <= math.pi, 1.0, -1.0)).reshape(-1, 3); F0 = np.asarray(grid_faces(len(s), len(ph))); fv, ff, fs, fq = fins(); E_ = [eye(sd) for sd in (1, -1)]
    parts_ = [(V0, F0, G.ravel(), 0)] + [(fv, np.asarray(ff), fs, 1)] + [(ev, np.asarray(ef), PIV - ev[:, 0], 2) for ev, ea, ef in E_]; V = np.concatenate([p[0] for p in parts_]); off = np.cumsum([0] + [len(p[0]) for p in parts_]); F = np.concatenate([p[1] + o for p, o in zip(parts_, off)]); sv = np.concatenate([p[2] for p in parts_]); mi = np.concatenate([np.full(len(p[1]), p[3]) for p in parts_]); nV = len(V); z3 = np.zeros((nV, 3)); a_sv, a_fn, a_ea = z3.copy(), z3.copy(), np.zeros(nV); a_sv[:len(V0)] = np.stack([G, v, 0 * v], -1).reshape(-1, 3); a_fn[off[1]:off[2]] = fq; a_ea[off[2]:] = np.concatenate([e[1] for e in E_])
    ms = []
    for k in ('rohu', 'rohu fin', 'rohu eye'):
        m = M[k].copy(); m.name = k + ' in the school'; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; out = [q for q in g.N if q.type == 'OUTPUT_MATERIAL'][0]; old = out.inputs['Surface'].links[0].from_socket; a = g.n('ShaderNodeAttribute'); a.attribute_name = ghost; a.attribute_type = 'INSTANCER'; t = g.n('ShaderNodeBsdfTransparent'); x = g.n('ShaderNodeMixShader', {0: a.outputs[2]}); g.L.new(old, x.inputs[1]); g.L.new(t.outputs[0], x.inputs[2]); g.L.new(x.outputs[0], out.inputs['Surface']); ms.append(m)
    for i in range(n):
        W = V.copy(); W[:, 1] += (.012 + sv ** 2 * .072) * amp * np.sin((sv * wave - i / n) * TAU); o = mesh_from(f'Pose {i:02d}', W, F, c, ms[0], attrs={'s': sv, 'ea': a_ea}); [o.data.materials.append(m) for m in ms[1:]]; o.data.polygons.foreach_set('material_index', mi); parts.vattr(o, 'sv', a_sv); parts.vattr(o, 'fn', a_fn)
    return c
def school(name, home, coll, Q, n=12):
    """Q: dicts p (place), a (radius of its slow circle), w (turns per second, + = to the left), ph, yaw (only when a is small), pitch (head up, degrees), size, beat (tail beats per second), gone (frame at which it fades; 1e6 = never), over (frames of the fade)"""
    G = lambda k, d=0.0: [float(q.get(k, d)) for q in Q]; o = kit.mesh_points(name, [q['p'] for q in Q], home, {k: G(k, d) for k, d in (('a', 0), ('w', .05), ('ph', 0), ('yaw', 0), ('pitch', 0), ('size', .3), ('beat', 1.4), ('gone', 1e6), ('over', 14), ('sink', 0))}); g = NG(name); F = g.frame(); T = g.m('DIVIDE', F, 30.0); A = lambda k: g.attr(k)
    th = g.m('ADD', g.m('MULTIPLY', g.m('MULTIPLY', T, A('w')), TAU), A('ph')); sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); fade = g.step(F, A('gone'), g.m('ADD', A('gone'), A('over'))); bob = g.m('ADD', g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', T, 1.7), g.m('MULTIPLY', A('ph'), 5.0))), .018), g.m('MULTIPLY', fade, g.m('MULTIPLY', A('sink'), -1.0))); g.L.new(g.xyz(g.m('MULTIPLY', A('a'), g.m('COSINE', th)), g.m('MULTIPLY', A('a'), g.m('SINE', th)), bob), sp.inputs['Offset'])
    ci = g.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip = g.n('GeometryNodeInstanceOnPoints'); g.L.new(sp.outputs[0], ip.inputs['Points']); g.L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; fi = g.n('FunctionNodeFloatToInt', rounding_mode='FLOOR'); g.L.new(g.m('FLOORED_MODULO', g.m('ADD', g.m('MULTIPLY', g.m('MULTIPLY', T, A('beat')), float(n)), g.m('MULTIPLY', A('ph'), n / TAU)), float(n)), fi.inputs[0]); g.L.new(fi.outputs[0], ip.inputs['Instance Index'])
    round_ = g.m('ADD', th, g.m('MULTIPLY', g.m('SIGN', A('w')), math.pi / 2)); still = g.m('ADD', A('yaw'), g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', T, .9), g.m('MULTIPLY', A('ph'), 3.0))), .16)); yaw = g.n('ShaderNodeMix', data_type='FLOAT'); g.put(yaw.inputs[0], g.step(A('a'), .10, .11)); g.put(yaw.inputs[2], still); g.put(yaw.inputs[3], round_); e = g.n('FunctionNodeEulerToRotation'); g.L.new(g.xyz(g.m('MULTIPLY', g.m('SINE', g.m('ADD', T, A('ph'))), .10), g.m('MULTIPLY', A('pitch'), -math.pi / 180), yaw.outputs[0]), e.inputs[0]); g.L.new(e.outputs[0], ip.inputs['Rotation']); g.L.new(A('size'), ip.inputs['Scale'])
    st = g.n('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='INSTANCE'); g.L.new(ip.outputs[0], st.inputs['Geometry']); st.inputs['Name'].default_value = 'Gone'; g.L.new(fade, [q for q in st.inputs if q.name == 'Value' and q.enabled][0]); g.L.new(st.outputs[0], g.o.inputs[0]); modifier(o, g, 'School'); return o
