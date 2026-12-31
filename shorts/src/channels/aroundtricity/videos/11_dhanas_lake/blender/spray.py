"""Water that is thrown into the air: fountain jets, splashes, bubbles under the surface. Every drop is a point with a closed formula (start speed, drag of the air, wind, gravity), so each frame can be rendered alone and the motion blur is right.
Blender 5.x, original; heights of the three fountains 25 m, 13 m, 13 m (press reports, facts.md), the shape after photographs: the tall one is one stream that the wind pulls into a flag, the low ones open like a crown."""
import bpy, math, random
import numpy as np
from mathutils import Vector
import kit, land
from lib import M, srgb, TAU
from kit import NG, S, sm, fbm, mesh_points, modifier
from parts import node_mat, sattr, mix
from land import value, noise, pos
G_ = 9.81
def spray_mat(name='Spray', tint='#F3FAFF', through=.72, glow=0.0):
    """a drop: light from behind shines through it (that is what makes a fountain glow against the sun); it shades the others only a little"""
    m = bpy.data.materials.new(name); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); c = (*S(tint), 1)
    a, b = g.n('ShaderNodeBsdfTranslucent', {'Color': c}), g.n('ShaderNodeBsdfDiffuse', {'Color': c}); x = g.n('ShaderNodeMixShader', {0: 1 - through}); g.L.new(a.outputs[0], x.inputs[1]); g.L.new(b.outputs[0], x.inputs[2]); last = x
    if glow: e = g.n('ShaderNodeEmission', {'Color': c, 'Strength': glow}); ad = g.n('ShaderNodeAddShader'); g.L.new(last.outputs[0], ad.inputs[0]); g.L.new(e.outputs[0], ad.inputs[1]); last = ad
    t = g.n('ShaderNodeBsdfTransparent', {'Color': (.90, .92, .93, 1)}); z = g.n('ShaderNodeMixShader', {0: g.n('ShaderNodeLightPath').outputs['Is Shadow Ray']}); g.L.new(last.outputs[0], z.inputs[1]); g.L.new(t.outputs[0], z.inputs[2]); g.L.new(z.outputs[0], g.N['Material Output'].inputs['Surface']); m.cycles.emission_sampling = 'NONE'; M[name] = m; return m
def cloud(name, home, D, material, wind=(0.0, 0.0), rate=1.0, once=False):
    """D: arrays p (start), v (start speed, m/s), k1, tr (seconds until the stream breaks up), k2 (drag after that), L (life), ph (0..1, when in its life the drop starts), t0 (frame of the first drop), r (radius)"""
    o = mesh_points(name, D['p'], home, {k: D[k] for k in ('k1', 'tr', 'k2', 'L', 'ph', 't0', 'r')}, {'v': D['v']}); g = NG(name); F = g.frame(); A = {k: g.attr(k) for k in ('k1', 'tr', 'k2', 'L', 'ph', 't0', 'r')}; v0 = g.attr('v', 'FLOAT_VECTOR'); T = g.m('SUBTRACT', g.m('MULTIPLY', g.m('DIVIDE', g.m('SUBTRACT', F, A['t0']), 30.0), rate), g.m('MULTIPLY', A['ph'], A['L']))
    on = g.m('GREATER_THAN', T, 0.0); on = g.m('MULTIPLY', on, g.m('LESS_THAN', T, A['L'])) if once else on; t = T if once else g.m('FLOORED_MODULO', T, A['L']); t1 = g.m('MINIMUM', t, A['tr']); t2 = g.m('MAXIMUM', g.m('SUBTRACT', t, A['tr']), 0.0)
    vt = lambda k: g.xyz(wind[0], wind[1], g.m('DIVIDE', -G_, k)); E = lambda k, q: g.m('DIVIDE', g.m('SUBTRACT', 1.0, g.m('EXPONENT', g.m('MULTIPLY', g.m('MULTIPLY', k, q), -1.0))), k); w1, w2 = vt(A['k1']), vt(A['k2']); d0 = g.v('SUBTRACT', v0, w1); vr = g.v('ADD', w1, g.v('SCALE', d0, g.m('EXPONENT', g.m('MULTIPLY', g.m('MULTIPLY', A['k1'], A['tr']), -1.0))))
    P = g.v('ADD', g.v('SCALE', w1, t1), g.v('SCALE', d0, E(A['k1'], t1))); P = g.v('ADD', P, g.v('ADD', g.v('SCALE', w2, t2), g.v('SCALE', g.v('SUBTRACT', vr, w2), E(A['k2'], t2)))); P = g.v('ADD', P, g.n('GeometryNodeInputPosition').outputs[0]); grow = g.m('MULTIPLY', g.step(t, 0.0, .06), g.m('SUBTRACT', 1.0, g.step(t, g.m('SUBTRACT', A['L'], .06), A['L']))); rad = g.m('MULTIPLY', g.m('MULTIPLY', A['r'], grow), on)
    mp = g.n('GeometryNodeMeshToPoints'); g.L.new(g.i.outputs[0], mp.inputs['Mesh']); g.L.new(P, mp.inputs['Position']); g.L.new(rad, mp.inputs['Radius']); s = g.n('GeometryNodeSetMaterial'); s.inputs['Material'].default_value = M[material]; g.L.new(mp.outputs[0], s.inputs[0]); g.L.new(s.outputs[0], g.o.inputs[0]); modifier(o, g, 'Fly'); return o
def life(p0, v, k1, tr, k2, wind=(0, 0), floor=0.0):
    """seconds until each drop is back at the water"""
    n = len(k1); T = np.linspace(0, 9.0, 700)[None]; k1, tr, k2 = [np.asarray(a, float)[:, None] for a in (k1, tr, k2)]; t1, t2 = np.minimum(T, tr), np.maximum(T - tr, 0); E = lambda k, q: (1 - np.exp(-k * q)) / k; w1, w2 = -G_ / k1, -G_ / k2; vz = np.asarray(v)[:, 2:3]; vr = w1 + (vz - w1) * np.exp(-k1 * tr)
    z = np.asarray(p0)[:, 2:3] + w1 * t1 + (vz - w1) * E(k1, t1) + w2 * t2 + (vr - w2) * E(k2, t2); below = (z < floor) & (T > .10); i = np.where(below.any(1), below.argmax(1), 699); return T[0, i], z.max(1)
def speed_for(h, k): lo, hi = 1.0, 60.0; f = lambda v: v / k - (G_ / k ** 2) * math.log(1 + v * k / G_); [(lo := m) if f(m) < h else (hi := m) for m in ((lo + hi) / 2 for _ in range(40))]; return (lo + hi) / 2          # the start speed that reaches the height h against the drag k
def jet(name, home, at, h, n, t0, seed, material='Spray', wind=(2.0, .6), rate=1.0, spread=.022, nozzle=.10, r=(.016, .050), lean=None, core=.10, tear=(.62, 1.02), k2=(.35, 1.1)):
    """one stream. lean = list of (tilt in degrees, compass angle) for a crown of streams"""
    q = np.random.default_rng(seed); hh = h * np.where(q.random(n) < .62, q.uniform(.90, 1.0, n), 1 - np.abs(q.normal(0, .22, n)).clip(0, .7)); k1 = np.full(n, core); v_h = np.linspace(.2 * h, 1.05 * h, 60); vs = np.array([speed_for(a, core) for a in v_h]); sp = np.interp(hh, v_h, vs)
    ax = np.zeros((n, 3)); ax[:, 2] = 1
    if lean: a = np.array(lean, float); c = a[q.integers(0, len(a), n)]; t, b = np.radians(c[:, 0]), np.radians(c[:, 1]); ax = np.stack([np.sin(t) * np.sin(b), np.sin(t) * np.cos(b), np.cos(t)], -1); sp = sp / np.cos(t)
    v = ax * sp[:, None] + q.normal(0, 1, (n, 3)) * np.c_[spread * sp, spread * sp, .010 * sp]; ta = sp / G_ * .92; tr = ta * q.uniform(*tear, n); k = np.exp(q.uniform(math.log(k2[0]), math.log(k2[1] * 2.4), n)); p = np.c_[at[0] + q.normal(0, nozzle, n), at[1] + q.normal(0, nozzle, n), np.full(n, .25)]; L, top = life(p, v, k1, tr, k)
    rr = np.exp(q.uniform(math.log(r[0]), math.log(r[1]), n)); print(name, 'top', round(float(np.percentile(top, 99.5)), 1), 'm, life', L.min().round(2), L.max().round(2)); return cloud(name, home, dict(p=p, v=v, k1=k1, tr=tr, k2=k, L=L, ph=q.random(n), t0=np.full(n, float(t0)), r=rr), material, wind, rate)
def splashes(name, home, at, reach, n, t0, seed, material='Spray', v=(1.2, 3.4), r=(.010, .030), rate=1.0, off=(0.0, 0.0)):
    """where the water lands: small drops jump up again all over the place"""
    q = np.random.default_rng(seed); a, d = q.uniform(0, TAU, n), np.abs(q.normal(0, .55, n)); p = np.c_[at[0] + off[0] * q.random(n) + reach * d * np.cos(a), at[1] + off[1] * q.random(n) + reach * d * np.sin(a), np.full(n, .01)]; s = q.uniform(*v, n) * np.exp(-d * .7); V = np.c_[q.normal(0, .30, n) * s, q.normal(0, .30, n) * s, s]; k = np.full(n, .4); tr = np.full(n, 9.0); L, _ = life(p, V, k, tr, k)
    return cloud(name, home, dict(p=p, v=V, k1=k, tr=tr, k2=k, L=L, ph=q.random(n) * 3, t0=np.full(n, float(t0)), r=q.uniform(*r, n)), material, rate=rate)
def veil(name, home, at, h, wind, t0, up, width=2.2, reach=9.0, density=.10, crown=0.0, colour='#FFFFFF', g_=.72, rate=1.0):
    """the finest spray round a jet as a real mist: between the stream and the line on which it falls. wind = unit vector it leans to; crown > 0 = opens to all sides (radius at the top). up = frames until it is full"""
    m = bpy.data.materials.new(name); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); x, y, z = g.sep(pos(g)); dx, dy = g.m('SUBTRACT', x, at[0]), g.m('SUBTRACT', y, at[1]); F = value(g, 'Frame', lambda f: f); H = value(g, 'Height', lambda f: h * (1 - (1 - min(1, max(0, (f - t0) / up))) ** 2)); u = g.m('DIVIDE', z, h)
    al, ac = g.m('ADD', g.m('MULTIPLY', dx, wind[0]), g.m('MULTIPLY', dy, wind[1])), g.m('SUBTRACT', g.m('MULTIPLY', dx, -wind[1]), g.m('MULTIPLY', dy, -wind[0])); fall = g.m('MULTIPLY', F, .30 * rate); nq = noise(g, g.xyz(g.m('MULTIPLY', al, .55), g.m('MULTIPLY', ac, .55), g.m('ADD', g.m('MULTIPLY', z, .30), fall)), .9, 5.0, .62, .6); n2 = noise(g, g.xyz(g.m('MULTIPLY', al, 2.2), g.m('MULTIPLY', ac, 2.2), g.m('ADD', g.m('MULTIPLY', z, .5), g.m('MULTIPLY', fall, 1.6))), 1.4, 3.0)
    if crown: rr = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', dx, dx), g.m('MULTIPLY', dy, dy))); R = g.m('ADD', .5, g.m('MULTIPLY', crown, g.m('SQRT', g.m('MAXIMUM', u, 0.0)))); body = g.m('EXPONENT', g.m('MULTIPLY', g.m('POWER', g.m('DIVIDE', g.m('SUBTRACT', rr, g.m('MULTIPLY', R, .60)), g.m('ADD', .45, g.m('MULTIPLY', R, .52))), 2.0), -1.0))
    else: A = g.m('MULTIPLY', reach, g.m('POWER', g.m('MAXIMUM', g.m('SUBTRACT', 1.0, u), 0.0), .62)); body = g.m('MULTIPLY', g.m('MULTIPLY', g.step(al, -.9, .5), g.m('SUBTRACT', 1.0, g.step(al, g.m('MULTIPLY', A, .55), g.m('ADD', g.m('MULTIPLY', A, 1.12), .8)))), g.m('EXPONENT', g.m('MULTIPLY', g.m('POWER', g.m('DIVIDE', ac, g.m('ADD', width * .45, g.m('MULTIPLY', g.m('ABSOLUTE', al), .16))), 2.0), -1.0)))
    d = g.m('MULTIPLY', g.m('MULTIPLY', body, g.m('ADD', .10, g.m('MULTIPLY', g.step(nq, .36, .70), g.m('ADD', .5, n2)))), g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.step(g.m('ADD', z, g.m('MULTIPLY', g.m('SUBTRACT', nq, .5), h * (.85 if crown else .20))), g.m('MULTIPLY', H, .50 if crown else .88), g.m('ADD', H, .3))), density)); s = g.n('ShaderNodeVolumeScatter', {'Color': (*S(colour), 1), 'Density': d, 'Anisotropy': g_}); g.L.new(s.outputs[0], g.N['Material Output'].inputs['Volume']); M[name] = m
    from lib import Mesh
    k = Mesh(); e = (crown + 2.5) if crown else 0; w = width * 1.6 + .16 * reach; box = ((at[0] - e, at[1] - e), (at[0] + e, at[1] + e)) if crown else None
    if box: k.box((*box[0], .05), (*box[1], h + .6), name); return k.build(name, home)
    k.box((-1.6, -w, .05), (reach * 1.15 + 1.6, w, h + .6), name); o = k.build(name, home); o.location = (at[0], at[1], 0); o.rotation_euler[2] = math.atan2(wind[1], wind[0]); return o
