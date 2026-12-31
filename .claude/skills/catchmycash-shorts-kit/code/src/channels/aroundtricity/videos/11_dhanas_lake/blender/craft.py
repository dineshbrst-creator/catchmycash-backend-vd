"""What people thought it was: the underside and lights of a flying saucer for the plant, a landing sign, a helicopter. Original models, Blender 5.x; front of the helicopter = +x."""
import bpy, math, random
import numpy as np
from mathutils import Vector
import lib, kit, parts, land
from lib import Mesh, M, mat, TAU, smooth, lerp
from kit import NG, S
from parts import node_mat, sattr, mix
from land import value, noise, pos, obj, bump
def glow_mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; g.N.remove(g.N['Principled BSDF']); M[name] = m; m.cycles.emission_sampling = 'NONE'; return m, g
def saucer(home, ship, on, rx=37.0, q=.955):
    """hull, rings of light, lamps on the rim that run round, a beam down to the water. on(frame) 0..1"""
    m, g, b, o = node_mat('Hull'); P = obj(g); x, y, z = g.sep(P); an = g.m('ARCTAN2', y, x); rr = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', x, x), g.m('MULTIPLY', y, y))); seam = g.m('MAXIMUM', g.step(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('MULTIPLY', an, 24 / TAU)), .5)), .482, .495), g.step(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('MULTIPLY', rr, .22)), .5)), .470, .490)); c = mix(g, seam, S('#5D6973'), S('#171C20')); g.L.new(g.v('SCALE', c, g.m('ADD', .75, g.m('MULTIPLY', noise(g, P, .5, 5.0), .5))), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .9; b.inputs['Roughness'].default_value = .34; M['hull'] = m
    k = Mesh(); k.lathe([(rx + .35, .16), (rx + .9, -.25), (rx + .3, -.8), (33, -2.0), (25, -3.9), (15, -5.3), (9, -5.9), (8.2, -6.9), (.01, -7.2)], 96, 'hull', sq=q); hull = k.build('Saucer hull', home, shade=True); hull.parent = ship
    m, g = glow_mat('Rim lamps'); i_ = g.sep(sattr(g, 'Col')[0])[0]; F = value(g, 'Lamp frame', lambda f: f); w = g.m('POWER', g.m('ADD', .5, g.m('MULTIPLY', .5, g.m('SINE', g.m('MULTIPLY', TAU, g.m('SUBTRACT', g.m('MULTIPLY', i_, 6.0), g.m('MULTIPLY', F, .085)))))), 3.0); col = mix(g, g.m('GREATER_THAN', g.m('FRACT', g.m('MULTIPLY', i_, 18.0)), .5), S('#35E8FF'), S('#FFB31A')); e = g.n('ShaderNodeEmission', {'Color': col, 'Strength': g.m('MULTIPLY', value(g, 'Lamps on', on), g.m('ADD', 2.2, g.m('MULTIPLY', w, 26.0)))}); g.L.new(e.outputs[0], g.N['Material Output'].inputs['Surface'])
    k = Mesh(); [k.ball(((rx + .8) * math.cos(TAU * i / 36), (rx + .8) * q * math.sin(TAU * i / 36), -.28), .78, 'Rim lamps', 14, 9, (i / 36, 0, 0)) for i in range(36)]; a = k.build('Saucer lamps', home, shade=True); a.parent = ship
    m, g = glow_mat('Saucer rings'); e = g.n('ShaderNodeEmission', {'Color': (*S('#66F2FF'), 1), 'Strength': g.m('MULTIPLY', value(g, 'Rings on', on), 8.0)}); g.L.new(e.outputs[0], g.N['Material Output'].inputs['Surface']); k = Mesh()
    for r, z, t in ((29.0, -3.15, .30), (20.0, -4.72, .26), (8.7, -6.4, .34)): k.tube([Vector((r * math.cos(TAU * i / 96), r * q * math.sin(TAU * i / 96), z)) for i in range(97)], [t] * 97, 8, 'Saucer rings')
    c_ = k.build('Saucer rings', home, shade=True); c_.parent = ship
    m, g = glow_mat('Beam'); u, v = sattr(g, 'u')[2], sattr(g, 'v')[2]; F = value(g, 'Beam frame', lambda f: f); lw = g.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; st = noise(g, g.xyz(g.m('MULTIPLY', u, 9.0), g.m('ADD', g.m('MULTIPLY', v, 2.2), g.m('MULTIPLY', F, .045)), 0.0), 2.4, 3.0); soft = g.m('MULTIPLY', g.m('POWER', g.m('SUBTRACT', 1.0, lw), 1.6), g.m('ADD', .45, st)); a_ = g.m('MULTIPLY', g.m('MULTIPLY', soft, g.m('SUBTRACT', 1.0, g.m('MULTIPLY', v, .55))), g.m('MULTIPLY', value(g, 'Beam on', on), .62)); e = g.n('ShaderNodeEmission', {'Color': (*S('#7DF7F0'), 1), 'Strength': 1.7}); t = g.n('ShaderNodeBsdfTransparent'); x_ = g.n('ShaderNodeMixShader', {0: a_}); g.L.new(t.outputs[0], x_.inputs[1]); g.L.new(e.outputs[0], x_.inputs[2]); g.L.new(x_.outputs[0], g.N['Material Output'].inputs['Surface'])
    th, h = np.meshgrid(np.linspace(0, TAU, 73), np.linspace(0, 1, 14)); r = 8.0 + 13.0 * h; d = kit.mesh_from('Saucer beam', np.stack([r * np.cos(th), r * q * np.sin(th), -7.0 - 26.0 * h], -1).reshape(-1, 3), kit.grid_faces(14, 73), home, 'Beam', attrs={'u': np.cos(th).ravel(), 'v': h.ravel()}); d.parent = ship; d.visible_shadow = False; return [hull, a, c_, d]
def pad(home, ship, on, size=27.0, z=1.35):
    """the H of a landing place, as bars of light over the panels"""
    m, g = glow_mat('Pad'); e = g.n('ShaderNodeEmission', {'Color': (*S('#FFFFFF'), 1), 'Strength': g.m('MULTIPLY', value(g, 'Pad on', on), 5.0)}); g.L.new(e.outputs[0], g.N['Material Output'].inputs['Surface']); m2, g = glow_mat('Pad ring'); e = g.n('ShaderNodeEmission', {'Color': (*S('#FFB31A'), 1), 'Strength': g.m('MULTIPLY', value(g, 'Pad ring on', on), 5.5)}); g.L.new(e.outputs[0], g.N['Material Output'].inputs['Surface'])
    p = lib.empty('Landing sign', home, (0, 0, z), ship); k = Mesh(); a, b, t = size * .5, size * .30, size * .075
    for s in (-1, 1): k.box((-a, s * b - t, 0), (a, s * b + t, .3), 'Pad')
    k.box((-t, -b, 0), (t, b, .3), 'Pad'); o = k.build('Landing H', home); o.parent = p; k = Mesh(); r = size * .80; k.tube([Vector((r * math.cos(TAU * i / 96), r * math.sin(TAU * i / 96), .1)) for i in range(97)], [.85] * 97, 8, 'Pad ring'); o2 = k.build('Landing ring', home, shade=True); o2.parent = p; return p, [o, o2]
def helicopter(home, name='Helicopter', body='#E4512B', belly='#F4EFE2'):
    """about 13 m long. Returns the empty that carries it, the main rotor and the tail rotor (turn them about z and y)"""
    M['heli'] = mat('Helicopter paint', (1, 1, 1), .28, attr=True, coat=.7); M['cockpit'] = mat('Cockpit', S('#0B1A22'), .05, coat=1.0); M['dark'] = mat('Dark metal', S('#20262A'), .4, metal=.6); M['beacon'] = mat('Beacon', S('#FF3020'), .4, emit=9.0); M['landing'] = mat('Landing lamp', S('#FFF6DD'), .4, emit=22.0)
    e = lib.empty(name, home); SEC = [(3.55, .10, .85, 1.02), (3.40, .42, .60, 1.30), (3.0, .74, .40, 1.66), (2.3, .98, .22, 2.12), (1.3, 1.10, .12, 2.42), (.2, 1.12, .10, 2.50), (-.9, 1.05, .20, 2.46), (-1.9, .78, .55, 2.34), (-2.7, .46, .98, 2.16), (-3.6, .30, 1.26, 2.02), (-6.4, .19, 1.52, 1.94), (-7.7, .13, 1.62, 1.92)]; n = 28; X = [s[0] for s in SEC]; C_ = [kit.pchip(X[::-1], [s[i] for s in SEC][::-1]) for i in (1, 2, 3)]; xs = np.r_[np.linspace(3.55, -2.7, 34), np.linspace(-3.0, -7.7, 12)]; k = Mesh(); rows, cols = [], []; cb, cw = S(body), S(belly)
    for x in xs:
        w, z0, z1 = [f(x) for f in C_]; row = []
        for j in range(n): a = TAU * j / n; c, s = math.cos(a), math.sin(a); y = w * math.copysign(abs(c) ** .78, c); z = (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(s) ** .78, s); row.append(Vector((x, y, z))); stripe = z < 1.02 - .04 * x if x > -2.6 else z < 1.66; cols.append(cw if stripe else cb)
        rows.append(row)
    k.grid(rows, 'heli', cols, True)
    for f_i, f in enumerate(k.f):                                # the big round window in front and the doors
        p = sum((Vector(k.v[i]) for i in f), Vector()) / len(f)
        if (p.x > 1.25 and p.z > 1.02 and p.z < 2.42 - .10 * max(0, 2.2 - p.x) and not (1.95 < p.x < 2.12 and abs(p.y) > .5)) or (-1.1 < p.x < .95 and 1.35 < p.z < 2.10 and abs(p.y) > .8 and not (-.12 < p.x < .06)): k.m[f_i] = 'cockpit'
    c0 = lambda c: (c,)
    k.box((-7.95, -.06, 1.7), (-7.1, .06, 3.15), 'heli', cb); k.box((-6.7, -1.15, 1.72), (-6.15, 1.15, 1.80), 'heli', cw); k.box((-1.5, -.42, 2.40), (.9, .42, 2.86), 'heli', cb)
    for s in (-1, 1):
        k.tube([Vector((2.6, s * 1.15, -.30)), Vector((2.2, s * 1.18, -.52)), Vector((-1.7, s * 1.18, -.52))], [.06] * 3, 10, 'dark', (1, 1, 1))
        for x in (1.3, -.8): k.tube([Vector((x, s * .7, .3)), Vector((x, s * 1.18, -.52))], [.05, .05], 8, 'dark', (1, 1, 1))
    k.tube([Vector((-.2, 0, 2.8)), Vector((-.2, 0, 3.32))], [.13, .10], 12, 'dark', (1, 1, 1)); k.ball((-1.4, 0, 2.95), .13, 'beacon', 10, 8, (1, 1, 1)); k.ball((2.9, 0, .30), .16, 'landing', 12, 8, (1, 1, 1)); o = k.build(name + ' body', home, bevel=.012, shade=False); o.data.polygons.foreach_set('use_smooth', [i < (len(xs) - 1) * n for i in range(len(o.data.polygons))]); o.parent = e
    r = lib.empty(name + ' rotor', home, (-.2, 0, 3.34), e); k = Mesh(); [k.box((.3, -.17, -.03), (5.6, .17, .02), 'dark') for _ in (0,)]; blade = k.build(name + ' blade 0', home); blade.parent = r
    for i in range(1, 4): b = bpy.data.objects.new(f'{name} blade {i}', blade.data); home.objects.link(b); b.parent = r; b.rotation_euler[2] = TAU * i / 4
    k = Mesh(); k.ball((0, 0, 0), .26, 'dark', 12, 8, None, (1, 1, .6)); h = k.build(name + ' hub', home, shade=True); h.parent = r; t = lib.empty(name + ' tail rotor', home, (-7.7, .20, 2.55), e); k = Mesh(); k.box((-.95, -.02, -.07), (.95, .02, .07), 'dark'); k.box((-.07, -.02, -.95), (.07, .02, .95), 'dark'); o = k.build(name + ' tail blades', home); o.parent = t; return e, r, t
