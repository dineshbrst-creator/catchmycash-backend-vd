"""Lightning that rises out of the water, and the night round it: bolts that crackle, sparks, the crown of water, light deep in the lake, a dark sky whose clouds flash. Every frame can be rendered alone. Blender 5.x, original.
(build_bolt.py, the first lightning scene, keeps its own copy: it is frozen as shown to the owner.)"""
import bpy, math
import numpy as np
from mathutils import Vector
import lib, kit, parts, spray
from lib import Mesh, M, lerp, clamp, smooth, TAU
from kit import NG, S
from parts import sattr, mix
from land import value, noise, pos
def shader(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); m.cycles.emission_sampling = 'NONE'; M[name] = m; return m, g, g.N['Material Output']
def spark_mat(name, colour, e):
    """Col.x = how far along the bolt, the object's colour = (how far it has grown, brightness)"""
    m, g, o = shader(name); u = g.sep(sattr(g, 'Col')[0])[0]; fr, br, _ = g.sep(g.n('ShaderNodeObjectInfo').outputs['Color']); s = g.n('ShaderNodeEmission', {'Color': (*S(colour), 1), 'Strength': g.m('MULTIPLY', br, e)}); x = g.n('ShaderNodeMixShader', {0: g.m('LESS_THAN', u, fr)}); g.L.new(g.n('ShaderNodeBsdfTransparent').outputs[0], x.inputs[1]); g.L.new(s.outputs[0], x.inputs[2]); g.L.new(x.outputs[0], o.inputs['Surface'])
def materials(core=17.0, branch=9.0): spark_mat('core', '#A9DCFF', core); spark_mat('branch', '#4FB4FF', branch); M['Ember'] = lib.mat('Ember', S('#FFD27A'), .5, emit=26.0)
def jag(a, b, r, amp, lev=6, arch=0.0, flat=1.0):
    P = [Vector(a), Vector(b)]; s = amp * (P[1] - P[0]).length
    for _ in range(lev):
        Q = [P[0]]
        for p, n in zip(P, P[1:]): d = (n - p).normalized(); v = Vector(r.normal(0, 1, 3)); v -= d * v.dot(d); v.z *= flat; Q += [(p + n) / 2 + v * s * .5, n]
        P = Q; s *= .52
    return [p + Vector((0, 0, arch * math.sin(math.pi * i / (len(P) - 1)))) for i, p in enumerate(P)]
def strand(k, P, r0, r1, m, u0=0.0, u1=1.0, sides=6):
    n = len(P); i = len(k.c); k.tube(P, [lerp(r0, r1, j / (n - 1)) for j in range(n)], sides, m, (0, 0, 0)); k.c[i:] = [(lerp(u0, u1, (j // sides) / (n - 1)), 0, 0) for j in range(len(k.c) - i)]
def bolt(name, home, a, b, seed, r0, r1, amp, twigs, t, off, grow=4, looks=3, arch=0.0, lev=6, bright=1.0, hold=None, flick=lambda f: 1.0, flat=1.0, fade=6):
    """one bolt from a to b, alive from frame t to frame off; drawn `looks` times a little differently, they take turns (two frames each), so it crackles"""
    A, B = Vector(a), Vector(b); D = (B - A).normalized(); L = (B - A).length
    for v in range(looks):
        r = np.random.default_rng(seed); P = jag(a, b, r, amp, lev, arch, flat); r = np.random.default_rng(seed * 31 + v + 1); P = [p + Vector(r.normal(0, r0 * .9, 3)) * math.sin(math.pi * i / (len(P) - 1)) for i, p in enumerate(P)]; k = Mesh(); strand(k, P, r0, r1, 'core')
        for _ in range(twigs): i = int(r.uniform(.08, .85) * len(P)); p = P[i]; e = Vector(r.normal(0, 1, 3)); e = (e - D * e.dot(D)); e.z *= flat; e.normalize(); l = L * r.uniform(.10, .30); u = i / len(P); strand(k, jag(p, p + (e * .8 + D * .6) * l, r, .22, 4, 0.0, flat), r0 * .42, .012, 'branch', u, min(.999, u + .25), 5)
        o = k.build(f'{name} {v}', home, shade=True); o.visible_shadow = False; o.hide_render = True; o.keyframe_insert('hide_render', frame=t - 1)
        for f in range(t, off + 2): o.hide_render = (f // 2) % looks != v; o.keyframe_insert('hide_render', frame=f); h = bright * (1.0 if f < t + grow + 3 else (hold if hold is not None else 1.0)) * flick(f) * (1 - smooth((f - off + fade - 2) / fade)); o.color = (clamp((f - t + 1) / grow, 0, 1.01), h, 0, 1); o.keyframe_insert('color', frame=f)
        o.hide_render = True; o.keyframe_insert('hide_render', frame=off + 2)
def burst(name, home, p, t, seed, n, v0, mat_='Ember', r=(.02, .06), up=.05, life=(.25, .95)):
    """sparks that fly off in all directions"""
    q = np.random.default_rng(seed); a, e = q.uniform(0, TAU, n), q.uniform(up, 1.35, n); s = v0 * q.uniform(.25, 1, n); V = np.c_[np.cos(a) * np.cos(e) * s, np.sin(a) * np.cos(e) * s, np.sin(e) * s]; k = np.full(n, .9); L = q.uniform(*life, n); return spray.cloud(name, home, dict(p=np.tile(np.array(p, float), (n, 1)), v=V, k1=k, tr=np.full(n, 9.0), k2=k, L=L, ph=0 * L, t0=t + q.uniform(0, 3, n), r=q.uniform(*r, n)), mat_, once=True)
def crown(name, home, x, y, t, n=42000, seed=4, v=(6, 17), r=.012):
    """the water bursts open round a point"""
    q = np.random.default_rng(seed); a = q.uniform(0, TAU, n); ti = np.radians(np.where(q.random(n) < .55, q.normal(24, 6, n), np.abs(q.normal(0, 9, n)))); sp = (v[0] + v[1] * q.random(n) ** 1.5) * (.8 + .2 * np.sin(a * 9 + 1) * np.sin(a * 4)); V = np.c_[np.sin(ti) * np.cos(a) * sp, np.sin(ti) * np.sin(a) * sp, np.cos(ti) * sp]; p = np.c_[x + 1.3 * np.cos(a), y + 1.3 * np.sin(a), np.full(n, .02)]; k = np.full(n, .22); tr = np.full(n, 9.0); L, _ = spray.life(p, V, k, tr, k)
    return spray.cloud(name, home, dict(p=p, v=V, k1=k, tr=tr, k2=k, L=L, ph=0 * L, t0=t - 1 + q.uniform(0, 5, n), r=r * np.exp(q.uniform(0, 1.6, n))), 'Spray', once=True)
def skirt(name, home, box, t, n=16000, seed=6, out=(1.0, 5.0), up=(3.0, 9.5), r=.016, last=5, mat_='Spray', whole=False):
    """water thrown up all round a big thing (x0, x1, y0, y1) that comes out of the lake or goes down; whole = the thing is round"""
    x0, x1, y0, y1 = box; q = np.random.default_rng(seed); s = q.random(n) * 2 * ((x1 - x0) + (y1 - y0)); p, d = np.zeros((n, 3)), np.zeros((n, 3)); w, h = x1 - x0, y1 - y0
    for i, z in enumerate(s):
        if whole: a = z / (2 * (w + h)) * TAU; u = 1 + .10 * math.sin(a * 5 + 1) * math.sin(a * 2); d[i, :2] = math.cos(a), math.sin(a); p[i, :2] = (x0 + x1) / 2 + w / 2 * u * math.cos(a), (y0 + y1) / 2 + h / 2 * u * math.sin(a)
        elif z < w: p[i, :2] = x0 + z, y0; d[i, :2] = 0, -1
        elif z < w + h: p[i, :2] = x1, y0 + z - w; d[i, :2] = 1, 0
        elif z < 2 * w + h: p[i, :2] = x0 + z - w - h, y1; d[i, :2] = 0, 1
        else: p[i, :2] = x0, y0 + z - 2 * w - h; d[i, :2] = -1, 0
    if not whole: p[:, :2] += d[:, :2] * (.9 * np.sin(s * .55 + seed) * np.sin(s * .21 + 1) + .3 + np.abs(q.normal(0, .55, n)))[:, None] + q.normal(0, .28, (n, 2))      # torn, never a straight line on the water
    lump = .55 + .45 * np.sin(s * .9 + 2) * np.sin(s * .37); V = d * (q.uniform(*out, n) * lump)[:, None] + q.normal(0, .5, (n, 3)); V[:, 2] = (up[0] + (up[1] - up[0]) * q.random(n) ** 1.7) * lump; p[:, 2] = .02; k = np.full(n, .28); tr = np.full(n, 9.0); L, _ = spray.life(p, V, k, tr, k)
    return spray.cloud(name, home, dict(p=p, v=V, k1=k, tr=tr, k2=k, L=L, ph=0 * L, t0=t + q.uniform(0, last, n), r=r * np.exp(q.uniform(0, 1.5, n))), mat_, once=True)
def boil(name, home, box, t, n=24000, seed=9, up=(.8, 7.5), r=.0115, last=12):
    """the water closes over a big thing that has gone down: it boils over the whole place, highest in the middle"""
    x0, x1, y0, y1 = box; q = np.random.default_rng(seed); a, u = q.uniform(0, TAU, n), np.sqrt(q.random(n)); w = 1 + .16 * np.sin(a * 3 + seed) + .10 * np.sin(a * 7 + 2); p = np.c_[(x0 + x1) / 2 + (x1 - x0) / 2 * u * w * np.cos(a), (y0 + y1) / 2 + (y1 - y0) / 2 * u * w * np.sin(a), np.full(n, .02)]
    lump = .45 + .55 * np.abs(np.sin(p[:, 0] * .9 + seed) * np.sin(p[:, 1] * .7 + 1)); V = q.normal(0, .55, (n, 3)); V[:, :2] += np.c_[np.cos(a), np.sin(a)] * (1.6 * u)[:, None]; V[:, 2] = (up[0] + (up[1] - up[0]) * q.random(n) ** 2.2) * lump * (1.15 - .75 * u); k = np.full(n, .28); tr = np.full(n, 9.0); L, _ = spray.life(p, V, k, tr, k)
    return spray.cloud(name, home, dict(p=p, v=V, k1=k, tr=tr, k2=k, L=L, ph=0 * L, t0=t + 5 * u + q.uniform(0, last, n), r=r * np.exp(q.uniform(0, 1.5, n))), 'Spray', once=True)
def deep_glow(home, name, x, y, strength, colour='#2FA8FF', r=30, wide=6.0, core=1.9, z=.05, ragged=13.0):
    """light deep in the water, seen on the surface as a torn, glowing cloud. strength(frame)"""
    m, g, o = shader(name); P = pos(g); px, py, _ = g.sep(P); dx, dy = g.m('SUBTRACT', px, x), g.m('SUBTRACT', py, y); F = value(g, name + ' frame', lambda f: f); n1 = noise(g, g.v('ADD', P, g.xyz(0, 0, g.m('MULTIPLY', F, .05))), .30, 6.0, .62, 1.0); d = g.m('ADD', g.m('SQRT', g.m('ADD', g.m('MULTIPLY', dx, dx), g.m('MULTIPLY', dy, dy))), g.m('MULTIPLY', g.m('SUBTRACT', n1, .5), ragged)); e = g.m('ADD', g.m('MULTIPLY', g.m('EXPONENT', g.m('DIVIDE', d, -wide)), 1.7), g.m('MULTIPLY', g.m('EXPONENT', g.m('DIVIDE', d, -core)), 7.0))
    edge = g.m('SUBTRACT', 1.0, g.step(g.m('SQRT', g.m('ADD', g.m('MULTIPLY', dx, dx), g.m('MULTIPLY', dy, dy))), r * .6, r)); s = g.n('ShaderNodeEmission', {'Color': (*S(colour), 1), 'Strength': g.m('MULTIPLY', g.m('MULTIPLY', e, edge), value(g, name, strength))}); ad = g.n('ShaderNodeAddShader'); g.L.new(g.n('ShaderNodeBsdfTransparent').outputs[0], ad.inputs[0]); g.L.new(s.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], o.inputs['Surface']); k = Mesh(); k.lathe([(.01, z), (r, z)], 64, name, (x, y, 0)); return k.build(name, home)
def only(lamps, things, yes):
    """yes = these lamps light only these things; no = they light everything but these"""
    c = bpy.data.collections.new('Lit ' + lamps[0]); [c.objects.link(o) for o in things]
    for q in c.collection_objects: q.light_linking.link_state = 'INCLUDE' if yes else 'EXCLUDE'
    for n in lamps: bpy.data.objects[n].light_linking.receiver_collection = c
def night(sc, flash, low='#2C6E8E', high='#0C1C44', dark=.62, cloud='#5E8FE0', look=(-1, 0, .55), glow=.62, stars=0.0):
    """a dark teal sky; its clouds light up with flash(frame), brightest in the direction `look`; stars = their brightness"""
    w = bpy.data.worlds.new('Night ' + sc.name); w.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = w.node_tree, w.node_tree.nodes, w.node_tree.links; D = g.n('ShaderNodeTexCoord').outputs['Generated']; x, y, z = g.sep(D); base = g.v('SCALE', mix(g, g.step(z, -.02, .55), S(low), S(high)), dark); q = g.m('DIVIDE', 1.0, g.m('ADD', g.m('MAXIMUM', z, 0.0), .16)); P = g.xyz(g.m('MULTIPLY', x, q), g.m('MULTIPLY', y, q), 0.0); cl = g.step(noise(g, g.v('ADD', P, g.v('SCALE', noise(g, P, .8, 3.0, out=1), .9)), .9, 9.0, .62, .4), .40, .72)
    near = g.m('POWER', g.m('MAXIMUM', g.v('DOT_PRODUCT', g.v('NORMALIZE', D), tuple(Vector(look).normalized()), out=1), 0.0), 5.0); c = g.v('ADD', g.v('SCALE', base, g.m('SUBTRACT', 1.15, g.m('MULTIPLY', cl, .5))), g.v('SCALE', tuple(S(cloud)), g.m('MULTIPLY', g.m('MULTIPLY', cl, near), g.m('MULTIPLY', value(g, 'Flash', lambda f: min(2.2, flash(f))), glow))))
    if stars:      # one small point in some of the cells of a sphere; none behind the clouds or near the horizon
        vo = g.n('ShaderNodeTexVoronoi', {'Vector': g.v('NORMALIZE', D), 'Scale': 64.0, 'Randomness': 1.0}); ch = g.sep(vo.outputs['Color']); far = g.m('SUBTRACT', 1.0, g.step(vo.outputs['Distance'], .030, .062)); c = g.v('ADD', c, g.v('SCALE', (.80, .90, 1.0), g.m('MULTIPLY', g.m('MULTIPLY', far, g.m('MULTIPLY', g.m('POWER', ch[0], 5.0), 2.6 * stars)), g.m('MULTIPLY', g.step(z, .05, .30), g.m('SUBTRACT', 1.0, g.m('MULTIPLY', cl, .85))))))
    g.L.new(c, g.N['Background'].inputs[0]); g.N['Background'].inputs[1].default_value = 1.0; sc.world = w
