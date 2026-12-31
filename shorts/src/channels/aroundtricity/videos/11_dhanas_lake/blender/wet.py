"""What the 3D scenes of "Rose Garden se PCA Stadium tak?" share: crystal water, the drop with the golden question mark, a velvet rose for close-ups, the PCA ground (16 low floodlights). Blender 5.x, original geometry, nothing is downloaded.
Colour code: CRIMSON = Rose Garden, CLEAR WATER + GOLD "?" = the drop and its unknown destination, NIGHT BLUE + WHITE LIGHT = the stadium."""
import bpy, math, random, os, sys
import numpy as np
from mathutils import Vector, Matrix, Quaternion
import lib, kit, parts, land
from lib import Mesh, mat, M, lerp, clamp, smooth, settle, srgb, TAU
from kit import NG, S, sm, fbm, mesh_from, grid_faces, mesh_points, modifier, pchip
from parts import node_mat, sattr, mix
from land import value, noise, obj, pos, ramp_of, bump
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ materials
def water_mat(name='Crystal water', tint='#F4FFFD', rough=0.0, ior=1.333):
    """clear water. Light rays pass straight through it, so things inside a drop and under it are lit"""
    m, g, b, o = node_mat(name); b.inputs['Base Color'].default_value = (*S(tint), 1); b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Roughness'].default_value = rough; b.inputs['IOR'].default_value = ior; b.inputs['Specular IOR Level'].default_value = .62
    lp = g.n('ShaderNodeLightPath'); tr = g.n('ShaderNodeBsdfTransparent', {'Color': (.97, 1, .995, 1)}); mx = g.n('ShaderNodeMixShader'); g.L.new(g.m('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), mx.inputs[0]); g.L.new(b.outputs[0], mx.inputs[1]); g.L.new(tr.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface']); M[name] = m; return m
def velvet(name='velvet', translucent=.34):
    """petals: soft velvet sheen, light shines through, fine lengthwise veins (attribute "vein" = across the petal, along it)"""
    m, g, b, o = node_mat(name); c = sattr(g, 'Col')[0]; u, v, _ = g.sep(sattr(g, 'vein')[1]); n = noise(g, g.xyz(g.m('MULTIPLY', u, 26.0), g.m('MULTIPLY', v, 2.2), 0.0), 1.0, 5.0, .6); n2 = noise(g, obj(g), 3.0, 4.0); c = g.v('SCALE', c, g.m('ADD', .74, g.m('ADD', g.m('MULTIPLY', n, .28), g.m('MULTIPLY', n2, .24))))
    g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .66; b.inputs['Specular IOR Level'].default_value = .32; b.inputs['Sheen Weight'].default_value = .70; b.inputs['Sheen Roughness'].default_value = .35; b.inputs['Sheen Tint'].default_value = (1, .55, .60, 1); bump(g, b, n, .30, .03)
    t = g.n('ShaderNodeBsdfTranslucent', {'Color': g.v('MULTIPLY', c, (1.5, .85, .80))}); x = g.n('ShaderNodeMixShader', {0: translucent}); g.L.new(b.outputs[0], x.inputs[1]); g.L.new(t.outputs[0], x.inputs[2]); g.L.new(x.outputs[0], o.inputs['Surface']); M[name] = m; return m
def foliage(name='rleaf'):
    m, g, b, o = node_mat(name); c = sattr(g, 'Col')[0]; n = noise(g, obj(g), 5.0, 5.0); c = g.v('SCALE', c, g.m('ADD', .72, g.m('MULTIPLY', n, .56))); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .15; bump(g, b, n, .25, .03)
    t = g.n('ShaderNodeBsdfTranslucent', {'Color': g.v('SCALE', c, 1.4)}); x = g.n('ShaderNodeMixShader', {0: .28}); g.L.new(b.outputs[0], x.inputs[1]); g.L.new(t.outputs[0], x.inputs[2]); g.L.new(x.outputs[0], o.inputs['Surface']); M[name] = m; return m

# ------------------------------------------------------------------ the rose: petals as curved sheets on a spiral, the rims rolled back
def petal(az, R, H, op, wid, curl, c0, c1, q, nu=21, nv=33, rnd=2.5):
    """-> points (nv, nu, 3), colours, vein coordinates. u across, v from the base to the rim"""
    u, v = np.linspace(-1, 1, nu), np.sin(np.linspace(0, np.pi / 2, nv)); U, V = np.meshgrid(u, v); w = np.where(V < .56, .34 + .66 * np.sin(np.pi / 2 * np.clip(V / .56, 0, 1)), np.sqrt(np.clip(1 - (np.clip(V - .56, 0, 1) / .441) ** rnd, 0, 1))); tip = np.clip((V - .66) / .34, 0, 1); a, b = q.uniform(0, 6), q.uniform(0, 6)
    r = R * (.42 * np.sin(np.pi / 2 * np.clip(V * 1.7, 0, 1)) + op * V ** 1.55) + curl * .62 * tip ** 1.5 + .05 * R * np.abs(U) ** 3 * (1 + 2 * op); z = H * V * (1 - .42 * op * V) - curl * .55 * tip ** 2.2 - .10 * H * tip * np.abs(U) ** 2 + .035 * H * tip * np.exp(-(U / .22) ** 2)
    ph = az + U * wid * w; j = (.014 * np.sin(5 * U + a) * V + .012 * np.sin(9 * V + 4 * U + b) * V + .020 * np.sin(8 * U + a) * tip ** 2) * R / .3; r = r + j; P = np.stack([r * np.cos(ph), r * np.sin(ph), z + j], -1); t = np.clip(V ** 1.3 * .80 + .28 * np.abs(U) ** 2 * V, 0, 1)[..., None]; k = q.uniform(.86, 1.10)
    return P, (S(c0) * (1 - t) + S(c1) * t) * k, np.stack([U * w, V, 0 * U], -1)
def rose_sheets(s=1.0, c0='#5E0514', c1='#E01B3C', seed=3, n=34, nu=21, nv=33):
    q = random.Random(seed); L = []
    for i in range(n): t = i / (n - 1); L.append(petal(i * 2.39996 + q.uniform(-.12, .12), s * lerp(.085, .58, t ** 1.05), s * (.455 + .10 * math.sin(math.pi * t ** .9)), lerp(-.02, .88, t ** 1.35), lerp(1.75, .95, t ** .7), s * lerp(.035, .27, t ** 1.3), c0, c1, q, nu, nv, lerp(9.0, 3.4, t)))
    return L
def sheets_to_mesh(name, L, c, m='velvet', extra=None):
    V, F, C, W, off = [], [], [], [], 0
    for P, Q, U in L: a, b = P.shape[:2]; V.append(P.reshape(-1, 3)); F.append(np.asarray(grid_faces(a, b)) + off); C.append(np.broadcast_to(Q, P.shape).reshape(-1, 3)); W.append(U.reshape(-1, 3)); off += a * b
    V, F, C, W = np.concatenate(V), np.concatenate(F), np.concatenate(C), np.concatenate(W); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(M[m]); me.polygons.foreach_set('use_smooth', [True] * len(F)); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel()); a = me.attributes.new('vein', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', W.astype(np.float32).ravel()); me.update(); o = bpy.data.objects.new(name, me); c.objects.link(o); return o
def leaflet(base, d, up, L, W, c0='#1F5A28', c1='#6FB043', droop=.25, fold=.22, nu=9, nv=17):
    """one toothed leaf from base along d"""
    base, d, up = Vector(base), Vector(d).normalized(), Vector(up); s = d.cross(up).normalized(); up = s.cross(d); u, v = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); U, V = np.meshgrid(u, v); w = W * np.sin(np.pi * V ** .78) ** .85 * (1 + .07 * np.sin(V * 60) * (np.abs(U) > .8)); x = L * V; h = -droop * L * V ** 2 + fold * W * np.abs(U) * np.sin(np.pi * V) + .02 * L * np.sin(9 * V + 3 * U); P = np.array(base) + x[..., None] * np.array(d) + (U * w)[..., None] * np.array(s) + h[..., None] * np.array(up); t = np.clip(.18 + .8 * (1 - np.abs(U)) ** 4 + .25 * V, 0, 1)[..., None]
    return P, S(c0) * (1 - t) + S(c1) * t, np.stack([U, V, 0 * U], -1)
def spray(base, d, up, L, q):                                    # a rose leaf: five leaflets on one stalk
    d, up = Vector(d).normalized(), Vector(up); s = d.cross(up).normalized(); out = [leaflet(Vector(base) + d * L * .62, d, up, L * .50, L * .16)]
    for x in (.30, .52):
        for e in (-1, 1): out.append(leaflet(Vector(base) + d * L * x, d * .45 + s * e, up, L * q.uniform(.36, .44), L * .13))
    return out

# ------------------------------------------------------------------ the drop: radius 1, one mesh with shapes ("hang" = the long neck at the petal, "tear" = just torn off, "flat" = squeezed by the air)
def drop_profile(p, top, n=64):                                  # t = 0 at the tip
    t = np.linspace(1e-3, np.pi - 1e-3, n); r = np.sin(t) * np.sin(t / 2) ** p; r = r / r.max(); z = np.cos(t); z = np.where(z > 0, z * top, z); return r, z
def drop(name, c, material='Crystal water', seg=96):
    def V(p, top, sx=1.0, sz=1.0): r, z = drop_profile(p, top); a = np.linspace(0, TAU, seg, endpoint=False); return np.stack([np.outer(r * sx, np.cos(a)), np.outer(r * sx, np.sin(a)), np.outer(z * sz, np.ones(seg))], -1).reshape(-1, 3)
    n = 64; F = [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(n - 1) for j in range(seg)] + [tuple(range(seg))[::1], tuple(range((n - 1) * seg, n * seg))[::-1]]; k = Mesh(); k.v = V(.30, 1.22).tolist(); k.f = F; k.m = [material] * len(F); o = k.build(name, c, shade=True); o.shape_key_add(name='Basis')
    for k, a in (('hang', (1.5, 1.80)), ('tear', (.95, 1.65)), ('flat', (.12, .92, 1.07, .93))): b = o.shape_key_add(name=k); b.data.foreach_set('co', V(*a).astype(np.float32).ravel()); b.value = 0.0      # a new shape starts at 1 in Blender 5
    return o
def shape(o, name, fn, frames):
    k = o.data.shape_keys.key_blocks[name]; k.slider_min = -1.5; k.slider_max = 1.5
    for f in frames: k.value = fn(f); k.keyframe_insert('value', frame=f)
def beads_on(sheets, q, n, r0, r1, look, wet=.62):               # dew: flat domes on the petals and leaves, only where they can be seen from "look"
    out = []; look = Vector(look).normalized()
    while len(out) < n:
        P = q.choice(sheets)[0]; a, b = q.randrange(3, P.shape[0] - 2), q.randrange(2, P.shape[1] - 2); p = Vector(P[a, b]); nn = (Vector(P[a + 1, b]) - p).cross(Vector(P[a, b + 1]) - p)
        if nn.length < 1e-9: continue
        nn.normalize(); nn = -nn if nn.dot(look) < 0 else nn
        if nn.dot(look) < .25: continue
        r = r0 * (r1 / r0) ** (q.random() ** 2.2); out.append((p + nn * r * .22, nn, r))
    return out
def dew(name, c, B, material='Crystal water'):
    k = Mesh()
    for p, nn, r in B:
        Q = nn.to_track_quat('Z', 'Y').to_matrix(); i = len(k.v); seg, ring = 20, 10
        for a in range(ring + 1):
            for b in range(seg): th, ph = math.pi * a / ring, TAU * b / seg; k.v.append(tuple(p + Q @ Vector((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * .62 * math.cos(th)))))
        for a in range(ring):
            for b in range(seg): k.f.append((i + a * seg + b, i + (a + 1) * seg + b, i + (a + 1) * seg + (b + 1) % seg, i + a * seg + (b + 1) % seg)); k.m.append(material)
    return k.build(name, c, shade=True)
def question(name, c, size=1.35, depth=.12, colour='#FFC21A', emit=.9):
    if 'qgold' not in M: m = mat('Question mark', S(colour), .22, metal=.55, coat=.8, emit=emit); M['qgold'] = m
    k = Mesh(); R_, w = .30 * size, .105 * size; pts = []        # a thick round tube: three quarters of a circle, then down; a ball under it
    for i in range(33): a = math.radians(lerp(188, -48, i / 32)); pts.append(Vector((R_ * math.cos(a), 0, .20 * size + R_ * math.sin(a))))
    e = pts[-1]; c1 = e + Vector((-.17 * size, 0, -.155 * size)); c2 = Vector((0, 0, -.10 * size)); z_ = Vector((0, 0, -.24 * size)); pts += [e * (1 - t) ** 3 + c1 * 3 * t * (1 - t) ** 2 + c2 * 3 * t * t * (1 - t) + z_ * t ** 3 for t in (i / 12 for i in range(1, 13))]; k.tube(pts, [w] * len(pts), 24, 'qgold'); k.ball(tuple(pts[0]), w, 'qgold', 24, 14); k.ball(tuple(pts[-1]), w, 'qgold', 24, 14); k.ball((0, 0, -.47 * size), w * 1.16, 'qgold', 28, 18); o = k.build(name, c, shade=True); return o

# ------------------------------------------------------------------ the PCA ground, Mohali, Phase 9, in metres (x = east, y = north), after the owner's own Earth Studio picture: open grey stands all round, one roofed pavilion in the south, a gap in the north, 16 low floodlights
FIELD, IN, OUT_, RISE, ROWS = 77.0, 79.0, 105.5, 12.5, 18; PAV = (math.radians(231), math.radians(293)); GAPN = (math.radians(75), math.radians(86)); LAMPS = []; GLOWF = [.22, .34]               # own light of the grass and of the crowd when the lamps are on
def stadium_mats(lamp=lambda f: 1.0, crowd=lambda f: 1.0, flash=lambda f: 1.0):
    m, g, b, o = node_mat('Outfield'); x, y, z = g.sep(obj(g)); r = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', x, x), g.m('MULTIPLY', y, y))); ring = g.m('GREATER_THAN', g.m('SINE', g.m('MULTIPLY', r, .62)), 0.0); n = noise(g, obj(g), .35, 6.0); c = mix(g, ring, S('#2F8E3C'), S('#3FA64A')); c = g.v('SCALE', c, g.m('ADD', .78, g.m('MULTIPLY', n, .44))); sq = g.m('MULTIPLY', g.m('LESS_THAN', g.m('ABSOLUTE', x), 13.0), g.m('LESS_THAN', g.m('ABSOLUTE', y), 17.0)); c = mix(g, g.m('MULTIPLY', sq, .75), c, S('#A98F5E')); pit = g.m('MULTIPLY', g.m('LESS_THAN', g.m('ABSOLUTE', x), 1.7), g.m('LESS_THAN', g.m('ABSOLUTE', y), 11.0)); c = mix(g, pit, c, S('#E4CFA0'))
    rope = g.m('MULTIPLY', g.m('GREATER_THAN', r, 70.6), g.m('LESS_THAN', r, 71.6)); c = mix(g, rope, c, S('#FFFFFF')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; g.L.new(c, b.inputs['Emission Color']); g.L.new(g.m('MULTIPLY', value(g, 'Lamp', lamp), GLOWF[0]), b.inputs['Emission Strength']); M['outfield'] = m
    m, g, b, o = node_mat('Stands'); x, y, z = g.sep(obj(g)); r = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', x, x), g.m('MULTIPLY', y, y))); a = g.m('ARCTAN2', y, x); row = g.m('FLOOR', g.m('MULTIPLY', g.m('SUBTRACT', r, IN), ROWS * 1.0 / (OUT_ - IN))); seat = g.m('FLOOR', g.m('MULTIPLY', a, 150.0)); wn = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.xyz(seat, row, 0.0)}, noise_dimensions='3D'); q1, q2, q3 = g.sep(wn.outputs[1]); full = g.m('MULTIPLY', g.m('LESS_THAN', wn.outputs[0], .80), value(g, 'Crowd', crowd))
    base = ramp_of(g, q2, [(0, '#8F979B'), (.5, '#A7ADAF'), (1, '#BFC3C2')]); shirt = ramp_of(g, q1, [(0, '#0F5BE0'), (.26, '#1F7BF5'), (.32, '#FF7A10'), (.50, '#FF9A1A'), (.56, '#F4F1E8'), (.66, '#E0322C'), (.78, '#17349C'), (.90, '#12A36C'), (1, '#FFD23A')]); fu, fr_ = g.m('FRACT', g.m('MULTIPLY', a, 150.0)), g.m('FRACT', g.m('MULTIPLY', g.m('SUBTRACT', r, IN), ROWS * 1.0 / (OUT_ - IN))); blk = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.xyz(g.m('FLOOR', g.m('MULTIPLY', a, 7.0)), g.m('FLOOR', g.m('DIVIDE', row, 6.0)), 3.0)}, noise_dimensions='3D').outputs[0]; shirt = mix(g, .55, shirt, ramp_of(g, blk, [(0, '#0F5BE0'), (.45, '#1F7BF5'), (.5, '#FF8A14'), (.8, '#FF9A1A'), (.84, '#F4F1E8'), (1, '#E0322C')])); body = g.m('MULTIPLY', g.m('LESS_THAN', g.m('ABSOLUTE', g.m('SUBTRACT', fu, .5)), .36), g.m('LESS_THAN', g.m('ABSOLUTE', g.m('SUBTRACT', fr_, .5)), .34)); c = mix(g, g.m('MULTIPLY', full, body), base, shirt)
    F = value(g, 'Frame', lambda f: math.floor(f / 3)); w2 = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.xyz(seat, row, g.m('ADD', F, 5.0))}, noise_dimensions='3D').outputs[0]; fl = g.m('MULTIPLY', g.m('MULTIPLY', g.m('GREATER_THAN', w2, .9965), full), value(g, 'Flash', flash)); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; em = mix(g, fl, c, (1, 1, 1)); g.L.new(em, b.inputs['Emission Color']); g.L.new(g.m('ADD', g.m('MULTIPLY', value(g, 'Lamp', lamp), GLOWF[1]), g.m('MULTIPLY', fl, 14.0)), b.inputs['Emission Strength']); M['stands'] = m
    M['concrete'] = mat('Concrete', S('#B9BCB8'), .85, .12, .4); M['stroof'] = mat('Pavilion roof', S('#F3F1EA'), .55); M['aisle'] = mat('Aisle rails', S('#E3B53A'), .5); M['maroon'] = mat('Pavilion seats', S('#6E2230'), .7, .3, 1.5); M['board'] = mat('Boundary boards', S('#2B4FC0'), .5, emit=.25); M['mast'] = mat('Light masts', S('#D5DADB'), .4, metal=.4); M['stglass'] = mat('Pavilion glass', S('#16323D'), .12, coat=.6)
    m, g, b, o = node_mat('Floodlight'); b.inputs['Base Color'].default_value = (.9, .95, 1, 1); b.inputs['Emission Color'].default_value = (*S('#F2F8FF'), 1); g.L.new(g.m('MULTIPLY', value(g, 'Lamp', lamp), 46.0), b.inputs['Emission Strength']); M['flood'] = m
def stadium(c, seg=288, lights=True):
    """-> objects; z = 0 is the grass"""
    inside = lambda a, w: w[0] <= a % TAU <= w[1]; k = Mesh(); k.lathe([(OUT_ + 1.5, -.6), (IN - .6, -.6), (IN - .6, .02), (FIELD * .5, .04), (.01, .05)][1:], seg, 'outfield'); A = [TAU * i / seg for i in range(seg + 1)]
    prof = [(IN - 1.4, 0.0), (IN - 1.4, 1.5), (IN, 1.5)]
    for i in range(ROWS): z = 1.5 + RISE * (i + 1) / ROWS * (.72 + .28 * i / ROWS); prof += [(IN + (OUT_ - IN) * i / ROWS, z), (IN + (OUT_ - IN) * (i + 1) / ROWS, z)]
    zt = prof[-1][1]; prof += [(OUT_, zt + 1.1), (OUT_ + .6, zt + 1.1), (OUT_ + .6, 0.0)]; nb = len(prof)
    i0 = len(k.v); k.v += [(r * math.cos(a), r * math.sin(a), z) for a in A for r, z in prof]
    for i in range(seg):
        am = (A[i] + A[i + 1]) / 2
        if inside(am, GAPN): continue
        for j in range(nb - 1):
            if inside(am, PAV) and j > 3 + 2 * 10 and j < nb - 4: continue      # behind the pavilion's lower rows stands the building
            k.f.append((i0 + i * nb + j, i0 + (i + 1) * nb + j, i0 + (i + 1) * nb + j + 1, i0 + i * nb + j + 1)); k.m.append('board' if j < 2 else 'maroon' if inside(am, PAV) and j < nb - 4 else 'stands' if j < nb - 4 else 'concrete')
    P = lambda r, a, z: Vector((r * math.cos(a), r * math.sin(a), z))
    for i in range(17):                                          # stairs with yellow rails between the blocks
        a = TAU * (i + .35) / 17
        if inside(a, PAV) or inside(a, GAPN): continue
        for e in (-.010, .010): k.tube([P(IN, a + e, 2.7), P(OUT_, a + e, zt + 1.0)], [.17, .17], 5, 'aisle')
    a0, a1 = PAV; n = 40; aa = [lerp(a0, a1, i / n) for i in range(n + 1)]
    def band(rz, m):                                             # a swept wall or roof along the pavilion
        i1 = len(k.v); q = len(rz); k.v += [tuple(P(r, a, z)) for a in aa for r, z in rz]
        for i in range(n):
            for j in range(q): k.f.append((i1 + i * q + j, i1 + (i + 1) * q + j, i1 + (i + 1) * q + (j + 1) % q, i1 + i * q + (j + 1) % q)); k.m.append(m)
        k.f += [tuple(i1 + j for j in range(q))[::-1], tuple(i1 + n * q + j for j in range(q))]; k.m += [m] * 2
    band([(96, 0), (96, 9.0), (114, 9.0), (114, 0)], 'concrete'); band([(97, 9.0), (97, 13.2), (112, 13.2), (112, 9.0)], 'stglass'); band([(89, 17.4), (89, 18.2), (116, 16.0), (116, 15.0)], 'stroof'); band([(95.5, 13.2), (95.5, 14.2), (115, 14.2), (115, 13.2)], 'concrete')
    for i in range(0, n + 1, 5): k.tube([P(96.5, aa[i], 9), P(96.5, aa[i], 17.2)], [.3, .3], 6, 'mast'); k.tube([P(112.5, aa[i], 9), P(112.5, aa[i], 15.6)], [.3, .3], 6, 'mast')
    out = [k.build('PCA ground', c)]; LAMPS.clear(); k = Mesh()
    for i in range(16):                                          # sixteen low masts
        a = TAU * (i + .5) / 16; r = 119 if inside(a, (a0 - .05, a1 + .05)) else 109; H = 31; top = P(r, a, H); inn = (P(0, a, 0) - P(1, a, 0)); side = Vector((-math.sin(a), math.cos(a), 0)); up = (Vector((0, 0, 1)) + inn * .42).normalized(); nrm = side.cross(up).normalized(); nrm = nrm if nrm.dot(inn) > 0 else -nrm
        for e in (-1, 1): k.tube([P(r, a, 0) + side * e * 1.5, top + side * e * .9], [.34, .24], 6, 'mast')
        for h in range(4, 30, 4): k.tube([P(r, a, h) + side * -1.4, P(r, a, h + 3) + side * 1.3], [.12, .12], 4, 'mast')
        ctr = top + up * 2.6; q0 = len(k.v)
        for s0 in (-.25, .35): k.v += [tuple(ctr + side * x * 5.2 + up * y * 3.3 + nrm * s0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): k.f.append(tuple(q0 + j for j in f)); k.m.append('mast')
        for x in range(6):
            for y in range(4):
                p = ctr + side * (x - 2.5) * 1.68 + up * (y - 1.5) * 1.58 + nrm * .45; q1 = len(k.v); k.v += [tuple(p + side * math.cos(TAU * j / 10) * .66 + up * math.sin(TAU * j / 10) * .62) for j in range(10)]; k.f.append(tuple(q1 + j for j in range(10))); k.m.append('flood')
        LAMPS.append((ctr + nrm * 2, nrm))
    out.append(k.build('Floodlights', c)); return out

# ------------------------------------------------------------------ a soft glow round everything that is really bright (lamps, sun on water)
def bloom(sc, threshold=1.6, strength=.30, size=.55):
    t = bpy.data.node_groups.new('Glow ' + sc.name, 'CompositorNodeTree'); t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); r, g, o = t.nodes.new('CompositorNodeRLayers'), t.nodes.new('CompositorNodeGlare'), t.nodes.new('NodeGroupOutput'); r.scene = sc
    for k, v in {'Type': 'Bloom', 'Threshold': threshold, 'Strength': strength, 'Size': size, 'Smoothness': .3, 'Clamp': True, 'Maximum': 30.0}.items(): g.inputs[k].default_value = v
    t.links.new(r.outputs['Image'], g.inputs['Image']); t.links.new(g.outputs['Image'], o.inputs[0]); sc.compositing_node_group = t; sc.render.use_compositing = True

# ------------------------------------------------------------------ six garden roses with leaves and a stem, each one mesh (origin = under the flower)
def rose_bushes(PR, stem=9.0):
    import bmesh
    for i, (c0, c1) in enumerate((('#5E0514', '#E01B3C'), ('#8E1550', '#F47FB4'), ('#D9A441', '#FFE9A6'), ('#C9B8A0', '#FFF7EC'), ('#A32A10', '#FF7A3A'), ('#5E0514', '#D3122F'))):
        qq = random.Random(50 + i); a = Vector((qq.uniform(-.4, .4), -.75, .75)).normalized(); QQ = np.array(a.to_track_quat('Z', 'Y').to_matrix()); fl = [((P @ QQ.T), col, u) for P, col, u in rose_sheets(3.6, c0, c1, 30 + i, 22, 13, 19)]; o1 = sheets_to_mesh(f'Bush rose {i}', fl, PR); gr = []
        for j in range(5): b0 = Vector((qq.uniform(-.2, .2), .8, -1.4 - j * 1.35)); th = qq.uniform(0, TAU); gr += spray(b0, (math.cos(th), math.sin(th) * .8 - .2, qq.uniform(-.2, .5)), (0, -.3, .95), qq.uniform(2.8, 4.0), qq)
        k = Mesh(); k.tube([Vector((0, .3, -.4)), Vector((.05, .8, -2)), Vector((qq.uniform(-.8, .8), 1.0, -stem))], [.16, .13, .17], 10, 'rleaf', S('#3E7A35')); o3 = k.build(f'Bush stem {i}', PR, shade=True); o2 = sheets_to_mesh(f'Bush leaves {i}', gr, PR, 'rleaf')
        bpy.context.view_layer.update()
        for o in (o2, o3): o.parent = o1
        # one instance = flower + leaves + stem: joined by hand, materials kept
        bm = bmesh.new(); me = bpy.data.meshes.new(f'Bush {i}'); mats = []
        for o in (o1, o2, o3):
            n0 = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); mi = len(mats); mats.append(o.data.materials[0])
            for f in bm.faces[n0:]: f.material_index = mi; f.smooth = True
        bm.to_mesh(me); bm.free(); [me.materials.append(x) for x in mats]; [bpy.data.objects.remove(o) for o in (o2, o3)]; o1.data = me

def rain_nodes(BD, frames, rel, tau, H=34.0, off=0):       # beads that fall with speed ... and come back at the top; rel, tau: how far they have moved, their own drift time
    g = NG('Rain'); val = g.n('ShaderNodeValue'); val.name = 'Rel'; vt = g.n('ShaderNodeValue'); vt.name = 'Tau'; P = g.n('GeometryNodeInputPosition').outputs[0]; x, y, z = g.sep(P); zz = g.m('SUBTRACT', g.m('FLOORED_MODULO', g.m('ADD', g.m('ADD', z, g.m('MULTIPLY', val.outputs[0], g.attr('far'))), g.m('MULTIPLY', g.attr('vz'), vt.outputs[0])), H), H / 2); sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(x, y, zz), sp.inputs['Position'])
    ci = g.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = BD; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip = g.n('GeometryNodeInstanceOnPoints'); g.L.new(sp.outputs[0], ip.inputs['Points']); g.L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; fi = g.n('FunctionNodeFloatToInt'); g.L.new(g.attr('pick'), fi.inputs[0]); g.L.new(fi.outputs[0], ip.inputs['Instance Index']); g.L.new(g.attr('size'), ip.inputs['Scale']); g.L.new(ip.outputs[0], g.o.inputs[0])
    for f in frames: val.outputs[0].default_value = rel(f); val.outputs[0].keyframe_insert('default_value', frame=f + off); vt.outputs[0].default_value = tau(f); vt.outputs[0].keyframe_insert('default_value', frame=f + off)
    return g
