"""What all 3D scenes of this reel share (first made for 09_sukhna_190): colours, water, silt, soil, trees, hills, boats, fish, sky, light. Blender 5.x, original geometry, nothing is downloaded.
Colour code of the reel: TURQUOISE = clean water, AMBER = mud, MARIGOLD = the number, IVORY = words."""
import bpy, math, random, os, json
import numpy as np
from mathutils import Vector
import lib, kit, parts
from lib import Mesh, mat, M, lerp, clamp, smooth, settle, srgb, TAU
from kit import NG, S, sm, fbm, vn, mixc, mesh_from, grid_faces, mesh_points, modifier
from parts import node_mat, sattr, mix, tree_mesh
HERE = os.path.dirname(os.path.abspath(__file__))
FRAME = []                                                        # shader values that hold a function of the frame: (socket, function)
def value(g, name, fn): x = g.n('ShaderNodeValue'); x.name = x.label = name; FRAME.append((x.outputs[0], fn)); return x.outputs[0]
def key_values(frames):
    for sock, fn in FRAME:
        for f in frames: sock.default_value = float(fn(f)); sock.keyframe_insert('default_value', frame=f)
def scene(name, f0, f1):
    sc = lib.start(30, f0, f1); sc.name = name; FRAME.clear(); _G.clear(); M.clear(); col = {}
    for n in ('Land', 'Water', 'Plants', 'Things', 'Studio'): c = bpy.data.collections.new(n); sc.collection.children.link(c); col[n] = c
    global PROTO
    PROTO = bpy.data.collections.new('Model parts'); materials(); return sc, col
PROTO = None; _G = {}

# ------------------------------------------------------------------ materials
def noise(g, P, scale, detail=4.0, rough=.55, dist=0.0, out=0): return g.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[out]
def obj(g): return g.n('ShaderNodeTexCoord').outputs['Object']
def pos(g): return g.n('ShaderNodeNewGeometry').outputs['Position']
def ramp_of(g, x, L):
    r = g.n('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = L[0][0], (*srgb(L[0][1]), 1); e[1].position, e[1].color = L[-1][0], (*srgb(L[-1][1]), 1)
    for p, c in L[1:-1]: q = e.new(p); q.color = (*srgb(c), 1)
    g.L.new(x, r.inputs[0]) if not isinstance(x, float) else None; return r.outputs[0]
def bump(g, b, h, strength=.5, dist=.04): bp = g.n('ShaderNodeBump', {'Strength': strength, 'Distance': dist, 'Height': h}); g.L.new(bp.outputs[0], b.inputs['Normal'])
def materials():
    M.update({'bark': mat('Bark', (1, 1, 1), .9, attr=True), 'stone': mat('Pebbles', (1, 1, 1), .8, .25, 9.0, .3, attr=True), 'table': mat('Table', S('#0D3B44'), .62, .06, .35), 'grass': mat('Grass blades', (1, 1, 1), .8, attr=True, translucent=.35), 'paint': mat('Paint', (1, 1, 1), .38, attr=True, coat=.35), 'cloth': mat('Cloth', (1, 1, 1), .75, attr=True, translucent=.2), 'eye': mat('Eye', S('#10181C'), .12, coat=1.0),
              'ivory': mat('Ivory', S('#FFF3DC'), .42, coat=.25), 'gold': mat('Number', S('#FFC010'), .42, coat=.22, emit=.16), 'path': mat('Promenade', S('#D9B79A'), .85, .12, 4.0), 'steel': mat('Steel', S('#C9CFD0'), .3, metal=.7)}); M['leaf'] = parts.leaf_material('Model leaves', translucent=.28, rough=.6)
    # masonry: courses of field stones with light joints, by position, so walls of any shape can use it
    m, g, b, o = node_mat('Masonry'); P = obj(g); x, y, z = g.sep(P); u = g.xyz(g.m('ADD', x, g.m('MULTIPLY', y, .73)), g.m('MULTIPLY', z, 1.55), g.m('MULTIPLY', y, .4)); v1 = g.n('ShaderNodeTexVoronoi', {'Vector': u, 'Scale': 1.55, 'Randomness': .78}, feature='DISTANCE_TO_EDGE').outputs[0]; v2 = g.n('ShaderNodeTexVoronoi', {'Vector': u, 'Scale': 1.55, 'Randomness': .78}).outputs[1]; r, _, _ = g.sep(v2); n = noise(g, P, 6.0, 7.0, .62)
    c = ramp_of(g, r, [(0, '#8D8273'), (.3, '#B5A78F'), (.55, '#9A8C7B'), (.8, '#C8BAA0'), (1, '#A3937D')]); c = g.v('SCALE', c, g.m('ADD', .72, g.m('MULTIPLY', n, .52))); joint = g.m('SUBTRACT', 1.0, g.step(v1, .015, .06)); c = mix(g, joint, c, S('#6E6456')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; bump(g, b, g.m('ADD', g.m('MULTIPLY', g.step(v1, .0, .16), 1.0), g.m('MULTIPLY', n, .5)), .8, .09); M['masonry'] = m
    # the cut land: straight, slightly wavy layers by depth
    m, g, b, o = node_mat('Soil layers'); P = pos(g); x, y, z = g.sep(P); n1 = noise(g, g.v('MULTIPLY', P, (1.2, 1.2, 9.0)), 1.0, 8.0, .62); n2 = noise(g, P, 7.0, 7.0, .6); dep = g.m('ADD', sattr(g, 'dep')[2], g.m('MULTIPLY', g.m('SUBTRACT', n1, .5), .22)); T = 6.0
    c = ramp_of(g, g.m('DIVIDE', g.m('MAXIMUM', dep, 0.0), T), [(0.0, '#3A2A1D'), (.03, '#5A3D28'), (.045, '#8C5B38'), (.16, '#9A6540'), (.175, '#CDA878'), (.25, '#C39C6C'), (.265, '#A9643C'), (.52, '#9C5A36'), (.54, '#8B7A62'), (.68, '#9C8A6E'), (.70, '#7C442C'), (1.0, '#4A2C22')]); c = g.v('SCALE', c, g.m('ADD', .70, g.m('MULTIPLY', n2, .62))); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; bump(g, b, g.m('ADD', n1, g.m('MULTIPLY', n2, .8)), .75, .07); M['soil'] = m
    # ground seen from above: grass with a little bare earth; Col tints it
    m, g, b, o = node_mat('Ground'); P = pos(g); n = noise(g, P, 1.3, 7.0, .62); n5 = noise(g, P, 14.0, 5.0); c = g.v('SCALE', sattr(g, 'Col')[0], g.m('ADD', .66, g.m('ADD', g.m('MULTIPLY', n, .42), g.m('MULTIPLY', n5, .28)))); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .93; b.inputs['Specular IOR Level'].default_value = .15; bump(g, b, g.m('ADD', n, g.m('MULTIPLY', n5, .7)), .6, .05); M['ground'] = m
    m, g, b, o = node_mat('Wooded hills'); c = sattr(g, 'Col')[0]; P = obj(g); n = noise(g, P, 2.4, 9.0, .68); vo = g.n('ShaderNodeTexVoronoi', {'Vector': g.v('ADD', P, g.v('SCALE', noise(g, P, 2.1, 3.0, out=1), .55)), 'Scale': 3.2}); g.L.new(g.v('SCALE', c, g.m('ADD', g.m('SUBTRACT', 1.06, g.m('MULTIPLY', vo.outputs[0], .30)), g.m('MULTIPLY', g.m('SUBTRACT', n, .5), .95))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1; bump(g, b, g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', 1.0, vo.outputs[0]), .35), n), .7, .16); M['hill'] = m

def water(name, a, b_, scale=1.0, wave=.35, speed=1.0, mud=0.0, rough=.05, drift=(0.0, 0.0), glow=.0):
    """a water surface: two moving ripple patterns; mud 0..1 = streaks of silt that drift with the stream"""
    m, g, b, o = node_mat(name); P = pos(g); F = value(g, 'Frame', lambda f: f); x, y, z = g.sep(P); q = g.xyz(g.m('SUBTRACT', x, g.m('MULTIPLY', F, drift[0])), g.m('SUBTRACT', y, g.m('MULTIPLY', F, drift[1])), g.m('MULTIPLY', F, .012 * speed)); n0 = noise(g, q, .32 * scale, 5.0, .55, .8); c = mix(g, g.step(n0, .36, .64), S(a), S(b_))
    if mud: n1 = noise(g, g.v('ADD', q, g.v('SCALE', noise(g, q, .5 * scale, 3.0, out=1), 1.6)), .55 * scale, 6.0, .58, 1.4); c = mix(g, g.m('MULTIPLY', g.step(n1, .52, .66), .85 * mud), c, S('#D9A668')); c = mix(g, g.m('MULTIPLY', g.step(n1, .44, .34), .55 * mud), c, S('#7A4B28'))
    g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['IOR'].default_value = 1.33; w1 = noise(g, g.xyz(g.m('ADD', x, g.m('MULTIPLY', F, .020 * speed)), g.m('MULTIPLY', y, 1.7), g.m('MULTIPLY', F, .030 * speed)), 2.6 * scale, 3.0, .5); w2 = noise(g, g.xyz(g.m('SUBTRACT', x, g.m('MULTIPLY', F, .014 * speed)), y, g.m('MULTIPLY', F, .022 * speed)), 7.5 * scale, 2.0); bump(g, b, g.m('ADD', w1, g.m('MULTIPLY', w2, .42)), wave, .10 / scale)
    if glow: g.L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    M[name] = m; return m
def sheet_water(name, top, deep, D, alpha=.52, level=lambda f: 0.0, mudcol='#C98A45', mudf=lambda f: 0.0):
    """the cut face of a body of water: you look into it like into an aquarium. Bright line at the surface, darker with depth, soft moving light. attribute "mud" 0..1 and mudf(frame) tint it"""
    m, g, b, o = node_mat(name); P = pos(g); x, y, z = g.sep(P); F = value(g, 'Frame', lambda f: f); L = value(g, 'Level', level); d = g.m('SUBTRACT', L, z); c = mix(g, g.step(d, 0.0, D), S(top), S(deep)); mu = g.m('MAXIMUM', g.m('MINIMUM', g.m('ADD', sattr(g, 'mud')[2], value(g, 'Mud', mudf)), 1.0), 0.0); c = mix(g, mu, c, S(mudcol))
    ray = noise(g, g.xyz(g.m('ADD', g.m('MULTIPLY', x, 1.1), g.m('MULTIPLY', z, .35)), g.m('MULTIPLY', F, .016), 0.0), 1.5, 3.0, .5); c = g.v('SCALE', c, g.m('ADD', .82, g.m('MULTIPLY', g.step(ray, .40, .72), .50))); line = g.m('SUBTRACT', 1.0, g.step(d, .035, .085)); c = mix(g, g.m('MULTIPLY', line, .85), c, S('#E9FFFB'))
    em = g.n('ShaderNodeEmission', {'Color': c, 'Strength': .62}); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .12; ad = g.n('ShaderNodeMixShader', {0: .55}); g.L.new(b.outputs[0], ad.inputs[1]); g.L.new(em.outputs[0], ad.inputs[2]); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.put(mx.inputs[0], g.m('MINIMUM', g.m('ADD', g.m('ADD', alpha, g.m('MULTIPLY', line, .4)), g.m('MULTIPLY', mu, .22)), 1.0)); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(ad.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface']); M[name] = m; return m
def depth_wall(name, top, deep, D, level=lambda f: 0.0):         # the far side inside the water: only colour, no light needed
    m, g, b, o = node_mat(name); x, y, z = g.sep(pos(g)); F = value(g, 'Frame', lambda f: f); d = g.m('SUBTRACT', value(g, 'Level', level), z); n = noise(g, g.xyz(g.m('MULTIPLY', x, .5), g.m('MULTIPLY', F, .01), z), .8, 3.0); c = mix(g, g.step(d, 0.0, D), S(top), S(deep)); c = g.v('SCALE', c, g.m('ADD', .75, g.m('MULTIPLY', n, .5))); em = g.n('ShaderNodeEmission', {'Color': c, 'Strength': .85}); g.L.new(em.outputs[0], o.inputs['Surface']); M[name] = m; return m
def silt(name='silt', base=0.0, freq=3.3):
    """settled mud: thin bands, one for every rainy season, lighter sand between darker clay"""
    m, g, b, o = node_mat('Settled mud'); P = pos(g); x, y, z = g.sep(P); n1 = noise(g, g.v('MULTIPLY', P, (.7, .7, 2.0)), 1.0, 5.0); n2 = noise(g, P, 11.0, 6.0, .65); h = g.m('ADD', z, g.m('MULTIPLY', g.m('SUBTRACT', n1, .5), .20)); fr = g.m('FRACT', g.m('MULTIPLY', g.m('SUBTRACT', h, base), freq)); big = noise(g, g.xyz(0.0, 0.0, g.m('MULTIPLY', h, 1.0)), 1.4, 2.0)
    c = ramp_of(g, fr, [(0, '#A9682A'), (.16, '#C98238'), (.50, '#DC9C46'), (.80, '#E9B566'), (.94, '#D08C3E'), (1, '#A9682A')]); c = g.v('SCALE', c, g.m('ADD', .62, g.m('ADD', g.m('MULTIPLY', n2, .40), g.m('MULTIPLY', big, .38)))); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; bump(g, b, g.m('ADD', n2, g.m('MULTIPLY', g.step(fr, .0, .12), .5)), .55, .05); g.L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .10; M[name] = m; return m
def falls(name, front=lambda f: 9.0):
    """falling water: white strands that run down along the attribute v (0 = lip), see-through between them"""
    m, g, b, o = node_mat(name); F = value(g, 'Frame', lambda f: f); u, v = sattr(g, 'u')[2], sattr(g, 'v')[2]; n = noise(g, g.xyz(g.m('MULTIPLY', u, 7.0), g.m('SUBTRACT', g.m('MULTIPLY', v, 1.7), g.m('MULTIPLY', F, .085)), 0.0), 1.7, 5.0, .6, .4); n2 = noise(g, g.xyz(g.m('MULTIPLY', u, 22.0), g.m('SUBTRACT', g.m('MULTIPLY', v, 2.6), g.m('MULTIPLY', F, .13)), 3.0), 1.5, 3.0); w = g.m('ADD', g.m('MULTIPLY', g.step(n, .34, .62), .72), g.m('MULTIPLY', g.step(n2, .45, .7), .38))
    c = mix(g, w, S('#7FD9DE'), S('#FFFFFF')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .25; g.L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .22; edge = g.m('MULTIPLY', g.step(u, .0, .10), g.m('SUBTRACT', 1.0, g.step(u, .90, 1.0))); a = g.m('MULTIPLY', g.m('MULTIPLY', g.m('MINIMUM', g.m('ADD', .46, w), 1.0), edge), g.m('SUBTRACT', 1.0, g.step(v, g.m('SUBTRACT', value(g, 'Front', front), .15), value(g, 'Front2', front)))); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.put(mx.inputs[0], a); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(b.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface']); M[name] = m; return m
def foam_patch(name, home, parent, x, y, w, h, z=.03, n=36):
    """white water round the place where a fall lands: thick in the middle, torn at the edge, always moving"""
    if 'patch' not in M:
        m, g, b, o = node_mat('Foam patch'); P = pos(g); F = value(g, 'Frame', lambda f: f); rd = sattr(g, 'rad')[2]; n1 = noise(g, g.v('ADD', P, g.xyz(0.0, 0.0, g.m('MULTIPLY', F, .055))), 3.4, 5.0, .62, .9); n2 = noise(g, g.v('ADD', P, g.xyz(0.0, 0.0, g.m('MULTIPLY', F, .09))), 9.0, 3.0); a = g.step(g.m('ADD', g.m('SUBTRACT', 1.0, g.m('MULTIPLY', rd, 1.25)), g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', n1, .5), 1.7), g.m('MULTIPLY', g.m('SUBTRACT', n2, .5), .7))), .22, .62); a = g.m('MULTIPLY', a, g.m('SUBTRACT', 1.0, g.step(rd, .80, 1.0)))
        b.inputs['Base Color'].default_value = (.92, .98, .98, 1); b.inputs['Roughness'].default_value = .6; tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.put(mx.inputs[0], g.m('MULTIPLY', a, .93)); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(b.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface']); M['patch'] = m
    rr, th = np.meshgrid(np.linspace(.001, 1, 12), np.linspace(0, TAU, n + 1)); o = mesh_from(name, np.stack([x + w * rr * np.cos(th), y + h * rr * np.sin(th), np.full(rr.shape, z)], -1).reshape(-1, 3), grid_faces(n + 1, 12), home, 'patch', attrs={'rad': rr.ravel()}); o.parent = parent; o.visible_shadow = False; return o
def foam_mat(): m = mat('Foam', S('#FFFFFF'), .4, translucent=.35, emit=.18); M['foam'] = m; return m

# ------------------------------------------------------------------ things that stand on points
def standing(coll, sway, grow=False):
    k = (coll.name, sway, grow)
    if k in _G: return _G[k]
    g = _G[k] = NG(f'{coll.name} stand {sway}'); ci = g.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip = g.n('GeometryNodeInstanceOnPoints'); g.L.new(g.i.outputs[0], ip.inputs['Points']); g.L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; fi = g.n('FunctionNodeFloatToInt'); g.L.new(g.attr('pick'), fi.inputs[0]); g.L.new(fi.outputs[0], ip.inputs['Instance Index'])
    F = g.frame(); rz = g.attr('rz'); e = g.n('FunctionNodeEulerToRotation'); g.L.new(g.xyz(g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', F, .13), g.m('MULTIPLY', rz, 9.0))), sway), g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', F, .10), g.m('MULTIPLY', rz, 17.0))), sway), rz), e.inputs[0]); g.L.new(e.outputs[0], ip.inputs['Rotation']); sc_ = g.attr('scl', 'FLOAT_VECTOR')
    if grow: u = g.m('MINIMUM', g.m('MAXIMUM', g.m('DIVIDE', g.m('SUBTRACT', F, g.attr('t0')), 11.0), 0.0), 1.0); sc_ = g.v('SCALE', sc_, g.m('SUBTRACT', 1.0, g.m('MULTIPLY', g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', u, -5.2)), g.m('COSINE', g.m('MULTIPLY', u, 6.4))), g.m('SUBTRACT', 1.0, u))))   # comes up out of the ground at frame t0
    g.L.new(sc_, ip.inputs['Scale']); g.L.new(ip.outputs[0], g.o.inputs[0]); return g
def stand(name, home, coll, P, rz, scl, pick, sway=0.0, t0=None):
    P = np.asarray(P, float); scl = np.asarray(scl, float); scl = np.repeat(scl[:, None], 3, 1) if scl.ndim == 1 else scl; o = mesh_points(name, P, home, {'rz': rz, 'pick': pick} | ({} if t0 is None else {'t0': t0}), {'scl': scl}); modifier(o, standing(coll, sway, t0 is not None), 'Stand'); return o
def tree_types():
    c = bpy.data.collections.get('Tree types')
    if c: return c
    c = bpy.data.collections.new('Tree types'); PROTO.children.link(c); G = [('#2A5F2C', '#6FA845'), ('#245628', '#5B983E'), ('#4A7A2A', '#A9BE4C'), ('#2B6238', '#67A353'), ('#3C7A33', '#93C158'), ('#6B7A24', '#D0B548')]
    for i, (a, b) in enumerate(G): tree_mesh(f'Tree {i}', c, 210 + i, (9.2, 10.4, 8.6, 9.6, 9.0, 7.6)[i], (4.5, 4.7, 4.2, 4.4, 3.5, 3.9)[i], 560, 1.25, S(a), S(b))
    return c
def grass_types():
    c = bpy.data.collections.get('Grass types')
    if c: return c
    c = bpy.data.collections.new('Grass types'); PROTO.children.link(c)
    for i, (a, b) in enumerate((('#4B7A2C', '#9CBB52'), ('#5E8431', '#C2C467'), ('#3E7030', '#86B04C'))): k = Mesh(); r = random.Random(70 + i); [lib.leaf(k, Vector((r.uniform(-.12, .12), r.uniform(-.12, .12), 0)), Vector((r.gauss(0, .45), r.gauss(0, .45), 1)), Vector((r.gauss(0, 1), r.gauss(0, 1), .2)), r.uniform(.6, 1.1), 'grass', S(a), S(b), .5, .2, 'grass') for _ in range(16)]; k.build(f'Tuft {i}', c)
    return c
def pebble_types():
    c = bpy.data.collections.get('Pebble types')
    if c: return c
    c = bpy.data.collections.new('Pebble types'); PROTO.children.link(c); q = random.Random(5)
    for i, h in enumerate(('#9A8F80', '#C9BDA6', '#7E7468', '#B79E7E', '#D9CDB6')):
        k = Mesh(); k.ball((0, 0, .12), .5, 'stone', 9, 6, S(h), (1, q.uniform(.68, .9), q.uniform(.5, .7))); k.v = [tuple(x * (1 + .10 * math.sin(7 * v[0] + 5 * v[1] + i)) for x in v) for v in k.v]; k.build(f'Pebble {i}', c, shade=True)
    return c
def ball_types(name, cols, r=.5, m='paint', seg=9, ring=6):
    c = bpy.data.collections.new(name); PROTO.children.link(c)
    for i, h in enumerate(cols): k = Mesh(); k.ball((0, 0, 0), r, m, seg, ring, S(h) if m in ('paint', 'stone', 'cloth') else None); k.build(f'{name} {i}', c, shade=True)
    return c

# ------------------------------------------------------------------ hills and the far land: h(x, y) comes from the scene
def ridged(x, y, seed, o=5):
    t = k = 0.0; a = 1.0; w = 1.0
    for i in range(o): n = (1 - np.abs(2 * vn(x * 2.03 ** i + 11.7 * i, y * 2.03 ** i - 5.3 * i, seed + 17 * i) - 1)) ** 2; t = t + a * n * w; k += a; w = np.clip(n * 1.6, 0, 1); a *= .5
    return t / k
def soft_hills(x, y, seed=430, f=.05):                            # wooded Shivalik ridges: long rounded crests with gullies, no peaks. 0..1
    wx, wy = x + 7 * (fbm(x * .05, y * .05, seed + 1, 3) - .5), y + 7 * (fbm(x * .05, y * .05, seed + 2, 3) - .5); r = 1 - np.abs(2 * vn(wx * f, wy * f * 1.5, seed) - 1); q = 1 - np.abs(2 * vn(wx * f * 2.3 + 5, wy * f * 3.1, seed + 3) - 1); g = 1 - np.abs(2 * vn(wx * f * 6 + 2, wy * f * 5.0, seed + 4) - 1); return np.clip(.56 * sm(r) + .26 * sm(q) * (.4 + .6 * r) + .13 * g * (.3 + .7 * q) + .05 * fbm(x * .8, y * .8, seed + 5, 3), 0, 1)
def hill_colour(X, Y, Z, crest, far=0.0):
    n = fbm(X * .30, Y * .30, 460, 4); c = mixc(S('#2B6644'), S('#649B54'), sm((n - .34) / .34)); c = mixc(c, S('#A3AD5E'), .40 * sm((crest - .60) / .25)); c = mixc(c, S('#B08F62'), .26 * sm((n - .56) / .12)); return mixc(c, S('#5E9A92'), np.clip(np.broadcast_to(far, n.shape), 0, 1)) * (.80 + .35 * np.clip(crest * 1.3, 0, 1))[..., None]
def height_mesh(name, home, x, y, Z, material, col, attrs=None): X, Y = np.meshgrid(x, y); return mesh_from(name, np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(len(y), len(x)), home, material, col.reshape(-1, 3), attrs)
def table(home, z, r=900): mesh_from('Table', [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)], [(0, 1, 2, 3)], home, 'table', shade=False)

# ------------------------------------------------------------------ boats (original, simple): a white swan with two seats, and a pedal boat with a canopy; about 1 unit long, bow to +x, waterline at z = 0
def swan(home, name='Swan boat', scarf='#F0524B'):
    k = Mesh(); W, Y, I = S('#FFFFFF'), S('#FFB02E'), S('#17323A'); k.ball((0, 0, .10), .5, 'paint', 20, 12, W, (1.05, .62, .46)); k.box((-.30, -.20, .16), (.12, .20, .30), 'paint', S('#2D8FA6'))
    for s in (-1, 1): k.ball((-.12, s * .27, .22), .30, 'paint', 14, 9, W, (1.25, .28, .62))
    P = [Vector(p) for p in ((.40, 0, .12), (.52, 0, .34), (.50, 0, .58), (.42, 0, .76), (.46, 0, .92), (.58, 0, .98))]; Q = [P[0].lerp(P[1], .0)]; n = 22
    for i in range(1, n + 1): t = i / n * (len(P) - 1); j = min(int(t), len(P) - 2); u = t - j; a, b, c, d = P[max(j - 1, 0)], P[j], P[j + 1], P[min(j + 2, len(P) - 1)]; Q.append(b * 1.0 + ((c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) * .5)
    k.tube(Q, [lerp(.125, .075, i / n) for i in range(n + 1)], 12, 'paint', W); k.ball((.60, 0, .98), .105, 'paint', 12, 8, W, (1.25, .9, .9)); k.lathe([(.055, 0), (.045, .09), (.012, .19)], 10, 'paint', (0, 0, 0), Y); nb = 30; k.v[-nb:] = [(.70 + z, y, .965 + x * .6 - z * .16) for x, y, z in k.v[-nb:]]
    for s in (-1, 1): k.ball((.645, s * .078, 1.01), .020, 'paint', 8, 6, I)
    k.tube([Vector((.515, 0, .60)), Vector((.475, 0, .69))], [.128, .122], 14, 'paint', S(scarf))
    for s in (-1, 1): k.ball((-.10, s * .105, .40), .085, 'paint', 10, 7, S('#E9A24B' if s > 0 else '#3E7BC4'), (1, 1, 1.35)); k.ball((-.10, s * .105, .575), .070, 'paint', 10, 7, S('#8A5A3C'))
    return k.build(name, home, shade=True)
def pedal(home, name='Pedal boat', hull='#F5C518', top='#E4452F'):
    k = Mesh(); H, C = S(hull), S(top)
    for s in (-1, 1): k.tube([Vector((-.52, s * .24, .06)), Vector((-.42, s * .24, .05)), Vector((.36, s * .24, .05)), Vector((.54, s * .24, .12))], [.05, .115, .115, .035], 12, 'paint', H)
    k.box((-.40, -.26, .11), (.34, .26, .17), 'paint', S('#FFFFFF')); k.box((-.30, -.21, .17), (-.05, .21, .30), 'paint', H); k.box((-.36, -.21, .28), (-.28, .21, .48), 'paint', H)
    for x in (-.34, .26):
        for s in (-1, 1): k.tube([Vector((x, s * .23, .16)), Vector((x, s * .23, .78))], [.014, .014], 6, 'paint', S('#EFE9DC'))
    n = 9; R = [[(lerp(-.46, .40, i / 8), .33 * math.cos(math.pi * (j / (n - 1))), .76 + .13 * math.sin(math.pi * j / (n - 1))) for j in range(n)] for i in range(9)]
    for i in range(8): a, b = R[i], R[i + 1]; k.grid([a, b], 'cloth', [(C if i % 2 else S('#FFF4DC'))] * (2 * n))
    for s, c in ((-1, '#2E9E8F'), (1, '#D85A8A')): k.ball((-.14, s * .11, .40), .085, 'paint', 10, 7, S(c), (1, 1, 1.35)); k.ball((-.14, s * .11, .575), .070, 'paint', 10, 7, S('#8A5A3C'))
    return k.build(name, home)
def afloat(o, frames, path, bob=.03, scale=1.0, period=46.0, phase=0.0, z=lambda f: 0.0):       # path(f) -> x, y, heading in degrees
    o.scale = (scale,) * 3
    for f in frames: x, y, h = path(f); a = TAU * f / period + phase; o.location = (x, y, z(f) + bob * scale * math.sin(a)); o.rotation_euler = (math.radians(2.2) * math.sin(a * .8 + 1), math.radians(1.8) * math.sin(a + 2), math.radians(h)); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ fish: body, tail and fins in one mesh; the tail swings with a wave along the body
def fish(home, name, a='#FF8A3C', b='#FFD9A8', stripe='#FFFFFF'):
    k = Mesh(); n, seg = 26, 16; A, B, W = S(a), S(b), S(stripe); prof = lambda u: .21 * (math.sin(math.pi * min(1, u * 1.02) ** .62) ** .85) * (1 - .55 * u) + .018
    rows, cols = [], []
    for i in range(n + 1):
        u = i / n; r = prof(u) if i else .004; x = .5 - u * .80
        for j in range(seg): t = TAU * j / seg; rows.append((x, r * .55 * math.cos(t), r * 1.08 * math.sin(t))); c = mixc(B, A, np.array(clamp(.5 + .9 * math.sin(t) + .15))); c = W if abs(u - .34) < .045 or abs(u - .62) < .035 else c; cols.append(tuple(c))
    k.v = rows; k.c = cols; [(k.f.append((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)), k.m.append('paint')) for i in range(n) for j in range(seg)]
    def fin(P, c): i = len(k.v); k.v += P; k.c += [tuple(S(c))] * len(P); k.f.append(tuple(range(i, i + len(P)))); k.m.append('cloth')
    fin([(-.28, 0, .02), (-.40, 0, .13), (-.56, 0, .21), (-.50, 0, .02), (-.56, 0, -.19), (-.40, 0, -.11)], a); fin([(.16, 0, .17), (.02, 0, .33), (-.14, 0, .28), (-.16, 0, .12)], a); fin([(.05, 0, -.17), (-.06, 0, -.28), (-.13, 0, -.13)], a)
    for s in (-1, 1): fin([(.16, s * .11, -.02), (.02, s * .22, -.10), (.00, s * .12, -.05)], a); k.ball((.375, s * .068, .045), .036, 'paint', 10, 7, S('#FFFFFF')); k.ball((.388, s * .092, .047), .020, 'eye', 8, 6, (0, 0, 0))
    o = k.build(name, home, shade=True); g = NG(name + ' swims'); F = g.frame(); x, y, z = g.sep(g.n('GeometryNodeInputPosition').outputs[0]); w = g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', F, .62), g.m('MULTIPLY', x, 5.0))), g.m('MULTIPLY', .16, g.m('POWER', g.m('MAXIMUM', g.m('SUBTRACT', .42, x), 0.0), 1.6))); sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(x, g.m('ADD', y, w), z), sp.inputs['Position']); g.L.new(sp.outputs[0], g.o.inputs[0]); modifier(o, g, 'Swim'); return o

# ------------------------------------------------------------------ sky, light, haze by distance to the back
def soft_sky(sc, name, strength=.95, low='#FFE3B6', mid='#93CFCB', top='#2A7F8F', cloud=.26):
    w = bpy.data.worlds.new(name); w.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = w.node_tree, w.node_tree.nodes, w.node_tree.links; d = g.n('ShaderNodeTexCoord').outputs['Generated']; x, y, z = g.sep(d); c = ramp_of(g, g.m('ADD', g.m('MULTIPLY', z, .5), .5), [(.508, low), (.625, mid), (.86, top)]); n = noise(g, g.v('MULTIPLY', d, (1.0, 1.0, 2.8)), 2.6, 9.0, .56, .25); f = g.m('MULTIPLY', g.m('MULTIPLY', g.step(n, .42, .68), g.step(z, .03, .20)), cloud); c = mix(g, f, c, (1.0, .985, .95)); bg = w.node_tree.nodes['Background']; g.L.new(c, bg.inputs[0]); bg.inputs[1].default_value = strength; sc.world = w; return bg.inputs[1]
def air(name, colour, y0, y1, most, side=70.0):                   # the far part of a material fades into the colour of the horizon
    g = NG.__new__(NG); m = M[name]; g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; o = g.N['Material Output']; s = o.inputs['Surface'].links[0].from_socket; x, y, z = g.sep(pos(g)); f = g.m('MULTIPLY', g.m('MAXIMUM', g.step(y, y0, y1), g.step(g.m('ABSOLUTE', x), side, side + 90.0)), most); em = g.n('ShaderNodeEmission', {'Color': (*S(colour), 1), 'Strength': 1.0}); mx = g.n('ShaderNodeMixShader'); g.put(mx.inputs[0], f); g.L.new(s, mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface'])
def pose_of(keys):                                                # (frame, target, picture width at the target, azimuth, elevation, [horizontal angle]) -> a smooth camera function for parts.bake
    X = [k[0] for k in keys]; Z = [kit.pchip(X, v) for v in ([k[1][0] for k in keys], [k[1][1] for k in keys], [k[1][2] for k in keys], [math.log(k[2]) for k in keys], [k[3] for k in keys], [k[4] for k in keys], [k[5] if len(k) > 5 else 34.0 for k in keys])]
    def pose(f): h = Z[6](f); D = math.exp(Z[3](f)) / (2 * math.tan(math.radians(h / 2))); return (Z[0](f), Z[1](f), Z[2](f)), D, Z[4](f), Z[5](f), h, D
    return pose
