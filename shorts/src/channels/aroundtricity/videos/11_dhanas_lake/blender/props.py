"""Things of the two parts the owner asked for on 2026-12-31: the second secret (a town of 14 + 1 small houses on the bed of the lake, two chains, a golden padlock with the number 15) and the sign that comes out of the lake
(a board, two buttons that turn over, a bell). Original models, no platform's logo or button is copied. Front = +x. Blender 5.x."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Quaternion
import lib, kit, parts, land, spray, town
from lib import Mesh, M, mat, TAU, settle, smooth, lerp, clamp
from kit import NG, S
from parts import node_mat, sattr, mix
from land import noise, pos, obj, bump, value
G_ = 9.81
# ------------------------------------------------------------------ materials
def materials():
    m, g, b, o = node_mat('Brass'); P = obj(g); n = noise(g, P, 5.0, 7.0, .62); br = noise(g, g.v('MULTIPLY', P, (1.0, 1.0, 34.0)), 9.0, 3.0); c = mix(g, g.step(n, .34, .70), S('#F6B32C'), S('#C87E14')); g.L.new(c, b.inputs['Base Color']); b.inputs['Metallic'].default_value = .78; g.L.new(g.m('ADD', .24, g.m('MULTIPLY', g.m('ADD', n, br), .13)), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .4; b.inputs['Emission Color'].default_value = (*S('#FFA21C'), 1); b.inputs['Emission Strength'].default_value = .10; bump(g, b, g.m('ADD', n, g.m('MULTIPLY', br, .5)), .16, .004); M['brass'] = m
    m, g, b, o = node_mat('Chain steel'); P = obj(g); n = noise(g, P, 26.0, 6.0, .6); g.L.new(mix(g, g.step(n, .48, .66), S('#A9B3B4'), S('#6E5A44')), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .85; g.L.new(g.m('ADD', .26, g.m('MULTIPLY', n, .3)), b.inputs['Roughness']); bump(g, b, n, .25, .002); M['chain'] = m
    M['enamel'] = mat('Enamel', S('#0B3D31'), .30, coat=.6, emit=.06); M['steel2'] = mat('Shackle', S('#DDE3E4'), .20, metal=.9)
    m, g, b, o = node_mat('Keyhole light'); g.L.new(mix(g, g.step(noise(g, obj(g), 9.0, 2.0), .3, .7), S('#FFB02A'), S('#FFE9B0')), b.inputs['Emission Color']); g.L.new(g.m('MULTIPLY', g.sep(g.n('ShaderNodeObjectInfo').outputs['Color'])[0], 7.0), b.inputs['Emission Strength']); b.inputs['Base Color'].default_value = (.03, .02, .01, 1); m.cycles.emission_sampling = 'NONE'; M['keyhole'] = m
    # the buttons shine like lit glass; the object's own colour (red channel) = how bright
    for n_, c, k in (('b_gold', '#FF9E08', .80), ('b_red', '#E8321F', .95), ('b_done', '#12A35A', .85), ('b_board', '#0C4030', .42)):
        m, g, b, o = node_mat(n_); P = obj(g); x, y, z = g.sep(P); r_ = g.sep(g.n('ShaderNodeObjectInfo').outputs['Color'])[0]; b.inputs['Base Color'].default_value = (*S(c), 1); b.inputs['Roughness'].default_value = .22; b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .06; b.inputs['Emission Color'].default_value = (*S(c), 1); g.L.new(g.m('MULTIPLY', g.m('MULTIPLY', r_, k), g.m('ADD', .84, g.m('MULTIPLY', g.step(z, -.45, .45), .34))), b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'; M[n_] = m
    M['b_rim'] = mat('Rim', S('#FFF6E2'), .3, coat=.5, emit=.75); M['b_ink'] = mat('Dark letters', S('#062A20'), .4, emit=.02); M['b_white'] = mat('Light letters', S('#FFFFFF'), .4, emit=1.15); M['b_letgold'] = mat('Gold letters', S('#FFB52E'), .35, metal=.2, emit=1.0)
def drop_mat(name='Drop'):
    """a drop close to the camera: clear water that bends the light and shines; it throws almost no shadow"""
    m = bpy.data.materials.new(name); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); a = g.n('ShaderNodeBsdfGlass', {'Color': (.97, .99, 1, 1), 'Roughness': .0, 'IOR': 1.33}); e = g.n('ShaderNodeEmission', {'Color': (1, .97, .92, 1), 'Strength': .10}); ad = g.n('ShaderNodeAddShader'); g.L.new(a.outputs[0], ad.inputs[0]); g.L.new(e.outputs[0], ad.inputs[1])
    t = g.n('ShaderNodeBsdfTransparent', {'Color': (.96, .97, .98, 1)}); z = g.n('ShaderNodeMixShader', {0: g.n('ShaderNodeLightPath').outputs['Is Shadow Ray']}); g.L.new(ad.outputs[0], z.inputs[1]); g.L.new(t.outputs[0], z.inputs[2]); g.L.new(z.outputs[0], g.N['Material Output'].inputs['Surface']); m.cycles.emission_sampling = 'NONE'; M[name] = m; return m
def rounded(w, h, r, n=10):                                       # the outline of a plate in the y-z plane, against the clock seen from the front
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4); out = []
    for cy, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): out += [(cy + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out
def plate(name, home, parent, w, h, d, r, m, at=(0, 0, 0), bevel=.012, seg=3):
    """a plate with round corners: w wide (y), h high (z), d thick, its back at x = at[0]"""
    P = rounded(w, h, r); n = len(P); k = Mesh(); k.v = [(d, y, z) for y, z in P] + [(0, y, z) for y, z in P]; k.f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; k.m = [m] * (n + 2); o = k.build(name, home, bevel=bevel, seg=seg); o.location = at; o.parent = parent; o.color = (1, 1, 1, 1); return o
def words(s, size, m, at, home, parent, depth=.02, bev=.0, back=False, align='CENTER'): return town.letters(s, size, m, at, home, parent, depth, (math.pi / 2, 0, -math.pi / 2 if back else math.pi / 2), align, bev)

# ------------------------------------------------------------------ the padlock: about 0.34 wide and 0.5 high, the shackle's bow at the origin (that is where the chains cross)
def padlock(home, name='Lock'):
    """returns (carrier, shackle, keyhole): bow_pose(shackle, 0) = shut, 1 = open; keyhole.color[0] = its light"""
    e = lib.empty(name, home); W, H, D, Z = .34, .30, .125, -.285; plate(name + ' body', home, e, W, H, D, .055, 'brass', (-D / 2, 0, Z), .016, 4); plate(name + ' face', home, e, W - .055, H - .055, .012, .040, 'enamel', (D / 2 - .003, 0, Z), .003)
    for sy in (-1, 1):
        for sz in (-1, 1): k = Mesh(); k.lathe([(.001, .010), (.006, .009), (.0095, .005), (.0105, 0)], 14, 'brass'); o = k.build(name + ' rivet', home, shade=True); o.rotation_euler = (0, math.pi / 2, 0); o.location = (D / 2 + .008, sy * (W / 2 - .045), Z + sz * (H / 2 - .045)); o.parent = e
    words('15', .150, 'b_letgold', (D / 2 + .010, 0, Z + .058), home, e, .008, .002)
    k = Mesh(); k.lathe([(.001, .010), (.040, .010), (.052, .006), (.054, 0)], 36, 'brass'); o = k.build(name + ' plate', home, shade=True); o.rotation_euler = (0, math.pi / 2, 0); o.location = (D / 2 + .008, 0, Z - .062); o.parent = e
    n = 24; pts = [(.0170 * math.cos(a), .0170 * math.sin(a)) for a in np.linspace(-math.pi / 2 + .55, 1.5 * math.pi - .55, n)] + [(-.0150, -.044), (.0150, -.044)]; k = Mesh(); k.v = [(0, y, z) for y, z in pts]; k.f = [tuple(range(len(pts)))]; k.m = ['keyhole']; key = k.build(name + ' keyhole', home); key.location = (D / 2 + .0195, 0, Z - .052); key.parent = e; key.color = (0, 0, 0, 1)
    s = lib.empty(name + ' shackle', home, (0, 0, 0), e); R = .088; P = [Vector((0, R, -.17)), Vector((0, R, -.10))] + [Vector((0, R * math.cos(a), -.045 + R * math.sin(a))) for a in np.linspace(0, math.pi, 22)] + [Vector((0, -R, -.10)), Vector((0, -R, -.17))]; k = Mesh(); k.tube(P, [.0205] * len(P), 20, 'steel2'); k.tube([Vector((0, -R, -.12)), Vector((0, -R, -.27))], [.0205] * 2, 20, 'steel2'); o = k.build(name + ' bow', home, shade=True); o.parent = s; return e, s, key
def bow_pose(s, u, up=.108, turn=-40.0, R=.088):
    """the shackle: 0 = shut, 1 = open. Its long leg stays in the lock, the other one comes out and swings round to the front"""
    a = math.radians(turn) * u; s.location = (-R * math.sin(a), -R + R * math.cos(a), up * u); s.rotation_euler[2] = a
def link_mesh(home, L=.104, W=.068, r=.0098):                     # one link of a chain, long side along x
    k = Mesh(); a, b = L / 2 - W / 2, W / 2 - r; P = [Vector((a + b * math.cos(t), b * math.sin(t), 0)) for t in np.linspace(-math.pi / 2, math.pi / 2, 12)] + [Vector((-a + b * math.cos(t), b * math.sin(t), 0)) for t in np.linspace(math.pi / 2, 1.5 * math.pi, 12)]; rows = []
    for i, p in enumerate(P): q = (P[(i + 1) % len(P)] - P[i - 1]).normalized(); n_ = Vector((0, 0, 1)); s = q.cross(n_); rows.append([p + (s * math.cos(t) + n_ * math.sin(t)) * r for t in np.linspace(0, TAU, 11)[:-1]])
    k.grid(rows + [rows[0]], 'chain', close=True); o = k.build('Link', home, shade=True); return o.data, L - 4 * r
def chain(home, name, me, pitch, A, B, frames, t0, t1, shake=.016):
    """a straight chain from A to B that shoots in between the frames t0 and t1 (its head runs from A to B), then trembles like a string"""
    A, B = Vector(A), Vector(B); D = B - A; L = D.length; d = D / L; n = int(L / pitch); side = d.cross(Vector((0, 0, 1))).normalized(); up = side.cross(d); q0 = d.to_track_quat('X', 'Z'); rr = random.Random(name)
    for i in range(n):
        o = bpy.data.objects.new(f'{name} {i}', me); home.objects.link(o); o.rotation_mode = 'QUATERNION'; u = (i + .5) / n; tw = rr.uniform(-.13, .13); o.rotation_quaternion = q0 @ Quaternion((1, 0, 0), (math.pi / 2 if i % 2 else 0) + .55 + tw); last = None
        for f in frames:
            k = clamp((f - t0) / (t1 - t0)); k = 1 - (1 - k) ** 1.7; s = A + d * ((u + k - 1) * L); w = math.sin(math.pi * u)
            if f <= t1: s = s + up * (.05 * math.sin(9 * u + f * 1.9) * (1 - k)) + side * (.05 * math.cos(7 * u + f * 1.6) * (1 - k))
            else: q = f - t1; s = s + (up * math.cos(q * 1.75) + side * math.sin(q * 1.35) * .6) * shake * w * math.exp(-q / 8.0) - up * (.010 * w)
            o.location = s; o.keyframe_insert('location', frame=f); vis = u + k - 1 > -.02
            if vis != last: o.hide_render = not vis; o.keyframe_insert('hide_render', frame=f); last = vis

# ------------------------------------------------------------------ water that is thrown about by things and fish: drops from closed formulas (spray.py)
def crown(name, home, x, y, t, n=2600, big=1.0, wide=.30, z=.02, lean=(0.0, 0.0), last=1.2, seed=1, size=.0052, material='Spray'):
    """the ring of drops where something breaks through the surface. big = speed, wide = radius of the ring in metres, lean = where it is thrown to (m/s)"""
    r = np.random.default_rng(seed); a = r.uniform(0, TAU, n); lump = .55 + .45 * np.sin(a * 5 + seed) * np.sin(a * 13 + 2 * seed); v = big * (.7 + 4.6 * r.random(n) ** 1.9) * lump; out = r.uniform(.10, .62, n); V = np.c_[np.cos(a) * v * out + lean[0] * r.uniform(.4, 1.1, n), np.sin(a) * v * out + lean[1] * r.uniform(.4, 1.1, n), v]; k = np.full(n, .5); tr = np.full(n, 9.0); p = np.c_[x + wide * np.cos(a) * r.uniform(.6, 1.0, n), y + wide * np.sin(a) * r.uniform(.6, 1.0, n), np.full(n, z)]; L, _ = spray.life(p, V, k, tr, k); L = np.minimum(L, last)
    return spray.cloud(name, home, dict(p=p, v=V, k1=k, tr=tr, k2=k, L=L, ph=0 * L, t0=t + r.uniform(0, 5, n), r=size * np.exp(r.uniform(0, 1.55, n)) * big ** .25), material, once=True)
def trail(name, home, path, t0, t1, n=1500, spread=.05, keep=.72, seed=1, size=.0050, material='Spray'):
    """drops that stream off something on its way path(frame) -> place, between two frames"""
    r = np.random.default_rng(seed); te = t0 + (t1 - t0) * r.random(n) ** 1.25; p, V = [], []
    for f in te: a, b = Vector(path(f - .5)), Vector(path(f + .5)); p.append(Vector(path(f)) + Vector(r.normal(0, spread, 3).tolist())); V.append((b - a) * 30.0 * keep * r.uniform(.6, 1.05) + Vector(r.normal(0, .38, 3).tolist()))
    p, V = np.array(p), np.array(V); keep_ = p[:, 2] > .02; p, V, te = p[keep_], V[keep_], te[keep_]; m = len(p); k = np.full(m, .45); tr = np.full(m, 9.0); L, _ = spray.life(p, V, k, tr, k); return spray.cloud(name, home, dict(p=p, v=V, k1=k, tr=tr, k2=k, L=np.maximum(L, .08), ph=0 * L, t0=te, r=size * np.exp(r.uniform(0, 1.4, m))), material, once=True)
def drip(name, home, P, V, t0, t1, n=6000, seed=1, size=.0062, floor=0.0, material='Spray'):
    """water that runs off a thing which has just come up: P = (a, b) corners of the lines it falls from, V = speed of the thing (m/s, up)"""
    r = np.random.default_rng(seed); i = r.integers(0, len(P), n); A, B = np.array([q[0] for q in P])[i], np.array([q[1] for q in P])[i]; u = r.random(n)[:, None]; p = A * (1 - u) + B * u + r.normal(0, .02, (n, 3)); te = t0 + (t1 - t0) * r.random(n) ** 1.9; v = np.c_[r.normal(0, .22, n), r.normal(0, .22, n), r.normal(0, .25, n)]; k = np.full(n, .4); tr = np.full(n, 9.0); L, _ = spray.life(p, v, k, tr, k, floor=floor); return spray.cloud(name, home, dict(p=p, v=v, k1=k, tr=tr, k2=k, L=L, ph=0 * L, t0=te, r=size * np.exp(r.uniform(0, 1.3, n))), material, once=True)
def waves(L, material='water', speed=1.25, long_=.42):
    """rings that run over the water from every place where something went in or out: L = (x, y, frame, strength). They are added to the ripples of the water material"""
    m = M[material]; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; bp = [q for q in g.N if q.type == 'BUMP'][0]; old = bp.inputs['Height'].links[0].from_socket; x, y, _ = g.sep(pos(g)); F = value(g, 'Wave frame', lambda f: f); tot = old
    for (cx, cy, t0, amp) in L:
        T = g.m('DIVIDE', g.m('MAXIMUM', g.m('SUBTRACT', F, float(t0)), 0.0), 30.0); dx, dy = g.m('SUBTRACT', x, cx), g.m('SUBTRACT', y, cy); r_ = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', dx, dx), g.m('MULTIPLY', dy, dy))); front = g.m('ADD', .15, g.m('MULTIPLY', T, speed)); q = g.m('SUBTRACT', r_, front); w = g.m('ADD', .30, g.m('MULTIPLY', T, .55)); env = g.m('EXPONENT', g.m('MULTIPLY', g.m('POWER', g.m('DIVIDE', g.m('ADD', q, g.m('MULTIPLY', w, .6)), w), 2.0), -1.0)); a = g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', T, -1.05)), g.m('MULTIPLY', g.m('MINIMUM', g.m('MULTIPLY', T, 9.0), 1.0), amp)); tot = g.m('ADD', tot, g.m('MULTIPLY', g.m('MULTIPLY', g.m('SINE', g.m('MULTIPLY', q, TAU / long_)), env), a))
    g.L.new(tot, bp.inputs['Height'])

# ------------------------------------------------------------------ a leap out of the water: a thrown body, so the height gives the time
def leap(p0, top, t_top, p1=None):
    """p0 = (x, y) where it leaves the water, top = (x, y, z) of the highest point at frame t_top, p1 = (x, y) where it falls in again. Returns path(frame), the frame it comes out, the frame it goes in"""
    z = top[2]; T = math.sqrt(2 * z / G_); a, b = t_top - 30 * T, t_top + 30 * T; p1 = p1 or (2 * top[0] - p0[0], 2 * top[1] - p0[1])
    def path(f): t = (f - t_top) / 30.0; u = t / T; q = p0 if u < 0 else p1; return (top[0] + (q[0] - top[0]) * abs(u), top[1] + (q[1] - top[1]) * abs(u), z - G_ / 2 * t * t)
    return path, a, b
def puff(name, home, P, S_, rise, r, t0, life, material='Bubble', seed=1):
    """air under water: from the places P every bubble shoots out by the vector S_ (slowing down), then floats up with `rise` m/s, wriggling, for `life` seconds"""
    n = len(P); rr = np.random.default_rng(seed); o = kit.mesh_points(name, P, home, {'t0': np.broadcast_to(t0, n), 'rise': np.broadcast_to(rise, n), 'r': np.broadcast_to(r, n), 'life': np.broadcast_to(life, n), 'w': rr.uniform(0, TAU, n)}, {'s': S_}); g = NG(name); F = g.frame(); A = g.attr; t = g.m('MAXIMUM', g.m('DIVIDE', g.m('SUBTRACT', F, A('t0')), 30.0), 0.0); e = g.m('SUBTRACT', 1.0, g.m('EXPONENT', g.m('DIVIDE', t, -.16)))
    wig = g.xyz(g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', t, 9.0), A('w'))), .008), g.m('MULTIPLY', g.m('COSINE', g.m('ADD', g.m('MULTIPLY', t, 8.0), A('w'))), .008), g.m('MULTIPLY', A('rise'), t)); q = g.v('ADD', g.v('ADD', g.n('GeometryNodeInputPosition').outputs[0], g.v('SCALE', A('s', 'FLOAT_VECTOR'), e)), wig); on = g.m('MULTIPLY', g.step(g.m('SUBTRACT', F, A('t0')), 0.0, 1.5), g.m('SUBTRACT', 1.0, g.step(t, g.m('MULTIPLY', A('life'), .75), A('life'))))
    mp = g.n('GeometryNodeMeshToPoints'); g.L.new(g.i.outputs[0], mp.inputs['Mesh']); g.L.new(q, mp.inputs['Position']); g.L.new(g.m('MULTIPLY', A('r'), on), mp.inputs['Radius']); s = g.n('GeometryNodeSetMaterial'); s.inputs['Material'].default_value = M[material]; g.L.new(mp.outputs[0], s.inputs[0]); g.L.new(s.outputs[0], g.o.inputs[0]); kit.modifier(o, g, 'Bubbles'); return o
