"""Morni Hills ki teesri jheel: the five Blender scenes of the reel.   blender -b --python build_sherla.py   ->  sherla.blend + model_anchors.json
The scene frame IS the reel frame (30 fps): A Rain 645-824 | B 2023 865-1080 | C Layers 1070-1160 | D Corer 1177-1306 | E Core 1347-1536.
An illustration: no real measurements. All geometry is original and made here; the layer colours are one table used in every shot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector, Matrix, Euler
import lib, kit
from lib import Mesh, mat, M, srgb, lerp, clamp, smooth, tuft, crown, scatter, points, bend, taper, leaf, SHAPE, TAU, empty
from kit import *
A = lib.start(30, 645, 824); A.name = 'A Rain'
def scene(n, a, b): s = bpy.data.scenes.new(n); s.render.fps, s.frame_start, s.frame_end = 30, a, b; return s
B, Cs, D, E = scene('B 2023', 865, 1080), scene('C Layers', 1070, 1160), scene('D Corer', 1177, 1306), scene('E Core', 1347, 1536)
def col(name, *scenes): c = bpy.data.collections.new(name); [s.collection.children.link(c) for s in scenes]; return c
PROTO = col('Prototypes'); BLOCK, GREENS, WATER = col('Pond block', A, B, D), col('Plants and stones', A, B, D), col('Water', A, B, D); SILT, RAIN, STREAMS = col('Silt, before and 2023', A, B), col('Rain', A), col('Rivulets', A); DIG, CORE_D, MACRO, CORE_E = col('2023 earthworks', B), col('Corer', D), col('Layers close up', Cs), col('Core close up', E)
rnd = random.Random(5); rg = np.random.default_rng(11)

# ================================================================== materials
haze_group(); T0 = {0: 868, 1: 916, 2: 964}                     # the three digging passes
M.update({'ground': mat('Hill grass and earth', (1, 1, 1), .92, .42, 7.0, .55, attr=True), 'soil': mat('Cut earth', (1, 1, 1), .95, .45, 3.2, .8, attr=True), 'mud': mat('Dug mud', (1, 1, 1), .62, .45, 5.0, 1.0, attr=True, coat=.25), 'far': mat('Far ridges', (1, 1, 1), .95, .30, .9, .4, attr=True),
    'leaf': mat('Leaf', (1, 1, 1), .52, .10, 9.0, attr=True, translucent=.34), 'grass': mat('Grass blade', (1, 1, 1), .7, attr=True, translucent=.30), 'needle': mat('Pine needle', (1, 1, 1), .55, attr=True, translucent=.22), 'bark': mat('Bark', (1, 1, 1), .92, .45, 14.0, .7, attr=True), 'stone': mat('Stone', (1, 1, 1), .82, .30, 5.0, .5, attr=True), 'lily': mat('Lily pad', S('#5E8A3A'), .42, .25, 6.0, .1),
    'paint': mat('Machine paint', S('#E5A11C'), .42, .22, 3.0, .08, coat=.35), 'dark': mat('Machine dark', S('#2A2D2E'), .6, .25, 6.0, .2), 'track': mat('Track steel', S('#4A4139'), .7, .4, 9.0, .4, metal=.35), 'rod': mat('Polished rod', S('#D5D9DA'), .16, metal=1.0), 'steel': mat('Steel', S('#AEB6B8'), .30, .12, 5.0, .05, metal=.9)})
def node_mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; g = NG.__new__(NG); g.t, g.N, g.L = nt, nt.nodes, nt.links; return m, g, nt.nodes['Principled BSDF'], nt.nodes['Material Output']
def drv(sock, expr): d = sock.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = expr
IMG = layer_image()
# the silt: the layer table, read by the attribute v and slightly bent by noise
def silt_material(name, warp=.010, fine=1.0, rough=.58):
    m, g, b, o = node_mat(name); at = g.n('ShaderNodeAttribute'); at.attribute_name = 'v'; tc = g.n('ShaderNodeTexCoord').outputs['Object']; w = g.n('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 1.7 * fine, 'Detail': 5.0}); w2 = g.n('ShaderNodeTexNoise', {'Vector': g.v('MULTIPLY', tc, (9 * fine, 9 * fine, 34 * fine)), 'Scale': 1.0, 'Detail': 4.0})
    v = g.m('ADD', at.outputs['Fac'], g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', w.outputs[0], .5), warp * 4), g.m('MULTIPLY', g.m('SUBTRACT', w2.outputs[0], .5), warp))); im = g.n('ShaderNodeTexImage', image=IMG, extension='EXTEND', interpolation='Linear'); g.L.new(g.xyz(.5, v, 0.0), im.inputs[0])
    gr = g.n('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 26 * fine, 'Detail': 7.0}); k = g.n('ShaderNodeMapRange', {'Value': gr.outputs[0]}); k.inputs['To Min'].default_value, k.inputs['To Max'].default_value = .55, 1.5; g.L.new(g.v('SCALE', im.outputs[0], k.outputs[0]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = .18; b.inputs['Coat Roughness'].default_value = .35
    h = g.n('ShaderNodeRGBToBW'); g.L.new(im.outputs[0], h.inputs[0]); bp = g.n('ShaderNodeBump', {'Strength': .55, 'Distance': .02 / fine, 'Height': g.m('ADD', g.m('MULTIPLY', h.outputs[0], 2.0), gr.outputs[0])}); g.L.new(bp.outputs[0], b.inputs['Normal']); return m
M['mud'].node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = .45
M['silt'] = silt_material('Silt layers'); M['silt core'] = silt_material('Silt layers, core', .003, 4.0, .5)
# water: clear green, light passes to the bed (shadow rays go straight through)
def water():
    m, g, b, o = node_mat('Pond water'); b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Roughness'].default_value = .025; b.inputs['IOR'].default_value = 1.333; b.inputs['Transmission Weight'].default_value = 1.0
    n = g.n('ShaderNodeTexNoise', noise_dimensions='4D'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 3.0; g.L.new(g.v('MULTIPLY', g.n('ShaderNodeTexCoord').outputs['Object'], (1.0, 1.9, 1.0)), n.inputs['Vector']); drv(n.inputs['W'], 'frame/46'); bp = g.n('ShaderNodeBump', {'Strength': .10, 'Distance': .10, 'Height': n.outputs[0]}); g.L.new(bp.outputs[0], b.inputs['Normal'])
    z = g.sep(g.n('ShaderNodeTexCoord').outputs['Object'])[2]; jade = g.n('ShaderNodeMix', data_type='RGBA'); g.L.new(g.step(z, -1.9, .02), jade.inputs[0]); jade.inputs[6].default_value, jade.inputs[7].default_value = (*S('#1A4635'), 1), (*S('#4F9A72'), 1); df = g.n('ShaderNodeBsdfDiffuse'); g.L.new(jade.outputs[2], df.inputs[0]); lw = g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .22; g.L.new(bp.outputs[0], lw.inputs['Normal']); milky = g.n('ShaderNodeMixShader'); g.L.new(g.m('MULTIPLY', .42, g.m('SUBTRACT', 1.0, g.m('MINIMUM', 1.0, g.m('MULTIPLY', lw.outputs['Fresnel'], 1.5)))), milky.inputs[0]); g.L.new(b.outputs[0], milky.inputs[1]); g.L.new(df.outputs[0], milky.inputs[2])
    tr = g.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.88, .98, .92, 1); lp = g.n('ShaderNodeLightPath'); mx = g.n('ShaderNodeMixShader'); g.L.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); g.L.new(milky.outputs[0], mx.inputs[1]); g.L.new(tr.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface'])
    va = g.n('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value = (.30, .74, .47, 1); va.inputs['Density'].default_value = .15; g.L.new(va.outputs[0], o.inputs['Volume']); return m
M['water'] = water()
def drop_material(name, c, s, a):                               # a streak of rain: bright, half see-through
    m, g, b, o = node_mat(name); e = g.n('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s; t = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); mx.inputs[0].default_value = a; g.L.new(t.outputs[0], mx.inputs[1]); g.L.new(e.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface']); return m
M['rain'] = drop_material('Rain streak', (.80, .93, .92), .95, .40); M['thin rain'] = drop_material('Fine rain', (.78, .94, .92), .9, .34); M['bead'] = drop_material('Water bead', (.80, .95, .92), .85, .60); M['shower'] = drop_material('Shower', (.80, .95, .93), 1.0, .52)
def stream():                                                   # a tiny rivulet: moving glints on clear water
    m, g, b, o = node_mat('Rivulet'); s, w = g.n('ShaderNodeAttribute'), g.n('ShaderNodeAttribute'); s.attribute_name, w.attribute_name = 's', 'w'; t = g.n('ShaderNodeValue'); drv(t.outputs[0], 'frame/30*2.3'); n = g.n('ShaderNodeTexNoise', {'Vector': g.xyz(g.m('MULTIPLY', w.outputs['Fac'], 1.5), g.m('SUBTRACT', g.m('MULTIPLY', s.outputs['Fac'], 1.0), t.outputs[0]), 0.0), 'Scale': 3.2, 'Detail': 4.0, 'Roughness': .62})
    f = g.step(n.outputs[0], .44, .60); cl = g.n('ShaderNodeMix', data_type='RGBA'); g.L.new(f, cl.inputs[0]); cl.inputs[6].default_value = (*S('#6FA9A0'), 1); cl.inputs[7].default_value = (*S('#F2FBF6'), 1); g.L.new(cl.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .12; b.inputs['Emission Strength'].default_value = .32; g.L.new(cl.outputs[2], b.inputs['Emission Color'])
    bp = g.n('ShaderNodeBump', {'Strength': .7, 'Distance': .03, 'Height': n.outputs[0]}); g.L.new(bp.outputs[0], b.inputs['Normal']); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.L.new(g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.m('POWER', g.m('ABSOLUTE', w.outputs['Fac']), 3.0)), g.m('ADD', .55, g.m('MULTIPLY', f, .45))), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(b.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface']); return m
M['stream'] = stream()
def tube_glass(name='Clear tube', fade=None):                    # a clear tube: see-through in the middle, teal light on its edges
    m, g, b, o = node_mat(name); lw = g.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; tr = g.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.93, .985, .97, 1); gl = g.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .06; em = g.n('ShaderNodeEmission'); em.inputs[0].default_value = (*S('#7FD6CC'), 1); em.inputs[1].default_value = .34
    a, c = g.n('ShaderNodeMixShader'), g.n('ShaderNodeMixShader'); g.L.new(g.m('ADD', .03, g.m('MULTIPLY', lw.outputs['Fresnel'], .7)), a.inputs[0]); g.L.new(tr.outputs[0], a.inputs[1]); g.L.new(gl.outputs[0], a.inputs[2]); g.L.new(g.m('MULTIPLY', g.m('POWER', lw.outputs['Facing'], 7.0), .7), c.inputs[0]); g.L.new(a.outputs[0], c.inputs[1]); g.L.new(em.outputs[0], c.inputs[2]); g.L.new(c.outputs[0], o.inputs['Surface'])
    if fade:
        z = g.n('ShaderNodeMixShader'); t2 = g.n('ShaderNodeBsdfTransparent'); g.L.new(c.outputs[0], z.inputs[1]); g.L.new(t2.outputs[0], z.inputs[2]); g.L.new(z.outputs[0], o.inputs['Surface'])
        for f, v in fade: z.inputs[0].default_value = v; z.inputs[0].keyframe_insert('default_value', frame=f)
    return m
M['tube'], M['tube close'] = tube_glass(), tube_glass('Clear tube, close up', ((1347, 0.0), (1360, 0.0), (1376, 1.0), (1536, 1.0))); m, g, b, o = node_mat('Cab glass'); b.inputs['Base Color'].default_value = (*S('#27504F'), 1); b.inputs['Roughness'].default_value = .08; b.inputs['Coat Weight'].default_value = 1; M['glass'] = m
for k in ('ground', 'soil', 'mud', 'far', 'leaf', 'grass', 'needle', 'bark', 'stone', 'lily'): hazed(M[k])

# ================================================================== the pond: a bowl between two slopes, cut open at y = 0
AX, BY, DEEP, HARD, PAD = 4.35, 8.8, 1.30, 3.80, .52
def rr(x, y): th = np.arctan2(y, x); return np.sqrt((x / AX) ** 2 + (y / BY) ** 2) / (1 + .035 * np.sin(3 * th + .6) + .022 * np.sin(7 * th + 2.1) + .014 * np.sin(13 * th))
def dist(x, y): r = rr(x, y); return (r - 1) * np.sqrt(x * x + y * y + 1e-9) / np.maximum(r, 1e-6) * np.sqrt((x / AX) ** 2 + (y / BY) ** 2 + 1e-9) / np.sqrt(((x / AX ** 2) ** 2 + (y / BY ** 2) ** 2) * (x * x + y * y + 1e-9) + 1e-12)
bed = lambda r: -DEEP * (1 - np.clip(r, 0, 1) ** 3.0); hard = lambda r: -HARD * (1 - np.clip(r, 0, 1) ** 2.3)
def ground(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); r, d = rr(x, y), dist(x, y); side = np.abs(np.cos(np.arctan2(y * .62, x))); Hm = 2.1 + 5.4 * side ** 1.3 + .7 * (x > 0) * side
    g = .05 + .26 * sm(d / .8) + Hm * (1 - np.exp(-(np.maximum(d, 0) / 7.5) ** 1.45)); g = g + sm(d / 2.2) * (.75 * (fbm(x * .23, y * .23, 3) - .5) + .26 * (fbm(x * .8, y * .8, 9) - .5)); m = sm((x - 4.62) / .5) * (1 - sm((x - 9.0) / 1.8)) * (1 - sm((y - 3.0) / 1.4)); g = g * (1 - m) + (PAD + .05 * (fbm(x * 1.3, y * 1.3, 21) - .5)) * m
    return np.where(r < 1, bed(r), g)
# ---- the rivulets first: they find their own way down
def downhill(x, y, seed, n=700):
    P = []; q = random.Random(seed); ph = q.uniform(0, 6)
    for i in range(n):
        if rr(np.array(x), np.array(y)) < .985: break
        P.append((x, y)); e = .12; gx = float(ground(x + e, y) - ground(x - e, y)); gy = float(ground(x, y + e) - ground(x, y - e)); l = math.hypot(gx, gy) or 1; tx, ty = -x, 1.5 - y; k = math.hypot(tx, ty) or 1; dx, dy = -gx / l + .55 * tx / k, -gy / l + .55 * ty / k; w = .85 * math.sin(i * .16 + ph) + .45 * math.sin(i * .37 + 2 * ph); dx, dy = dx - dy * w, dy + dx * w; l = math.hypot(dx, dy) or 1; x, y = x + .035 * dx / l, y + .035 * dy / l
    return np.array(P)
STREAM = [downhill(7.2, 5.4, 1), downhill(5.3, 10.6, 2), downhill(-7.0, 4.9, 3), downhill(-4.9, 11.2, 4), downhill(.6, 13.4, 5)]; SW = [.150, .125, .140, .115, .120]
def near_stream(x, y): return np.min([np.min(np.hypot(x[..., None] - P[::4, 0], y[..., None] - P[::4, 1]), -1) for P in STREAM], 0)
# ---- how much each pass takes out of the bed, and when the bucket passes there
def take(x, y): r = rr(x, y); t = .215 * sm((.88 - r) / .36); return {f'a{i}': t for i in range(3)} | {f't{i}': T0[i] + 8 + 12 * np.clip((x + 1.5) / 3.6, 0, 1.3) + 1.0 * np.abs(y) for i in range(3)}
CUT = stages('Dig the bed', 3, True, 7.0)
gx = np.unique(np.concatenate([np.linspace(-17, -6.6, 60), np.linspace(-6.6, 6.6, 331), np.linspace(6.6, 17, 60)])); gy = np.concatenate([np.linspace(0, 10, 230), np.linspace(10.1, 34, 120)]); X, Y = np.meshgrid(gx, gy); Z = ground(X, Y); R_, Dd = rr(X, Y), dist(X, Y); wet = near_stream(X, Y); Z = Z - np.where(R_ >= 1, .07 * np.exp(-(wet / .20) ** 2), 0)
n1, n2, n3 = fbm(X * .55, Y * .55, 40), fbm(X * 2.1, Y * 2.1, 41), fbm(X * .19, Y * .19, 42); c = mixc(S('#66752F'), S('#8F8A3C'), sm((n1 - .38) / .3)); c = mixc(c, S('#A97C3E'), sm((n2 - .56) / .14) * .75); c = mixc(c, S('#4F6A33'), sm((n3 - .5) / .2) * .5); c = mixc(c, S('#7A5A38'), np.exp(-(np.maximum(Dd, 0) / .34) ** 2) * (R_ >= 1)); m = sm((X - 4.5) / .5) * (1 - sm((X - 8.7) / 1.4)) * (1 - sm((Y - 2.7) / 1.2)); c = mixc(c, S('#A17A4C'), m * .8); c = mixc(c, S('#5A4128'), .85 * np.exp(-(wet / .30) ** 2)); c = np.where((R_ < 1)[..., None], mixc(S('#463628'), S('#5B4A33'), n2), c)
ter = mesh_from('Hills and bed', np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(len(gy), len(gx)), BLOCK, 'ground', c.reshape(-1, 3), {'top0': np.where(R_ < 1, Z, 99).ravel(), **{k: np.where(R_ < 1, v, 0).ravel() for k, v in take(X, Y).items()}}); modifier(ter, CUT, 'Dig the bed')
# ---- the cut face: earth
fx = np.unique(np.concatenate([np.linspace(-17, -8, 60), np.linspace(-8, 9.5, 700), np.linspace(9.5, 17, 50)])); q = np.linspace(0, 1, 260) ** 1.7; r0 = rr(fx, 0 * fx); top = np.where(r0 < 1, hard(r0), ground(fx, 0 * fx)); XX = np.broadcast_to(fx, (len(q), len(fx))); ZZ = top + (-15 - top) * q[:, None]; dep = top - ZZ; dg = np.maximum(ground(fx, 0 * fx), 0) - ZZ; nb = fbm(XX * .5, ZZ * 1.6, 50); nf = fbm(XX * 3.1, ZZ * 3.1, 51, 5)
bands = .5 + .5 * np.sin(5.2 * (ZZ + .9 * (fbm(XX * .22, ZZ * .22, 52) - .5) * 2)); c = mixc(S('#A98455'), S('#8C6338'), sm((nb - .35) / .3)); c = mixc(c, S('#6A4A2E'), sm(dg / 6.0)); c = mixc(c, S('#7A5533'), .5 * bands * sm(dg / 1.2)); sq_ = np.abs(((ZZ + .55 * fbm(XX * .35, 0 * XX, 53) + .10 * fbm(XX * 2.2, 0 * XX, 54)) / .92) % 1 - .5); c = mixc(c, S('#4A3524'), .55 * np.exp(-(sq_ / .035) ** 2) * sm((dg - .7) / .6)); c = mixc(c, S('#20292A'), sm((dg - 4.6) / 6.0) * .92); c = mixc(c, S('#33241A'), (1 - sm((dep - .10 - .12 * nf) / .12)) * (r0 >= 1)); c = mixc(c, S('#6B5338'), (1 - sm((dep - .03 - .07 * nf) / .10)) * (r0 < 1)); c = c * (.72 + .56 * nf)[..., None]
mesh_from('Cut earth', np.stack([XX, np.minimum(-.05 * (nf - .5) - .018, -.008), ZZ], -1).reshape(-1, 3), grid_faces(len(q), len(fx), True), BLOCK, 'soil', c.reshape(-1, 3))
# ---- the cut face: silt. v follows the bowl, so the layers hang like bowls in a bowl
def silt_face(name, c, hole=None):
    x = np.unique(np.concatenate([np.linspace(-4.7, 4.9, 520), [-.15, .15]])); r = rr(x, 0 * x); x, r = x[r < .998], r[r < .998]; w = np.linspace(0, 1, 190); XX = np.broadcast_to(x, (len(w), len(x))); W = np.broadcast_to(w[:, None], XX.shape); ZZ = hard(r) + (bed(r) - hard(r)) * W; F = grid_faces(len(w), len(x))
    if hole: mx, mw = XX.ravel()[F].mean(1), ZZ.ravel()[F].mean(1); F = F[~((np.abs(mx) < .15) & (mw > hole))]
    o = mesh_from(name, np.stack([XX, np.full(XX.shape, -.022) - .02 * (lam(W, LOUT) * .5 + .5), ZZ], -1).reshape(-1, 3), F, c, 'silt', None, {'v': W.ravel(), 'top0': np.broadcast_to(bed(r), XX.shape).ravel(), **{k: np.broadcast_to(v, XX.shape).ravel() for k, v in take(x, 0 * x).items()}}); return o
modifier(silt_face('Silt, cut face', SILT), CUT, 'Dig the bed')
# ---- stones and roots in the cut
def rock(k, c, r, seed, tone, sq=(1, 1, .75)):
    i = len(k.v); k.ball(c, r, 'stone', 14, 9, tone, sq)
    for j in range(i, len(k.v)): p = Vector(k.v[j]) - Vector(c); q = p.normalized(); s = 1 + .34 * (float(vn(q.x * 1.7 + seed, q.y * 1.7 + q.z * 1.3, seed)) - .5) + .16 * (float(vn(q.x * 4 + seed, q.z * 4 + q.y * 3, seed + 5)) - .5); k.v[j] = tuple(Vector(c) + p * s)
TONE = [S(h) for h in ('#8D8474', '#A39175', '#7B6E5C', '#9C7F5C', '#6F6A60')]; k = Mesh()
for z0, w_, n_ in ((-5.3, .16, 420), (-8.2, .22, 420)):          # two seams of gravel
    for i in range(n_): x = rnd.uniform(-9, 11); s = .018 + .05 * rnd.random() ** 2; rock(k, (x, .2 * s, z0 + .55 * (float(fbm(x * .3, 0, 57)) - .5) * 2 + rnd.gauss(0, w_)), s, 900 + i, rnd.choice(TONE) * .75, (1.2, .8, .75))
for i in range(95):
    x = rnd.uniform(-7.5, 9); r = float(rr(np.array(x), np.array(0.0))); t = float(hard(np.array(r))) if r < 1 else float(ground(x, 0.0)); z = t - .25 - 9 * rnd.random() ** 1.6; s = .035 + .17 * rnd.random() ** 3.0; rock(k, (x, .28 * s, z), s, i, rnd.choice(TONE) * .72, (1.15, .8, .7))
for i in range(210):                                            # along the shore
    a = rnd.uniform(.0, math.pi); f = rnd.uniform(1.0, 1.10); x, y = AX * f * math.cos(a), BY * f * math.sin(a) + .05; s = .03 + .12 * rnd.random() ** 3; rock(k, (x, y, float(ground(x, y)) + s * .15), s, 300 + i, rnd.choice(TONE))
k.build('Stones', GREENS, shade=True); k = Mesh()
for i in range(26):
    s = rnd.choice((-1, 1)); x = s * rnd.uniform(4.6, 7.8); z = float(ground(x, 0.0)) - .06; L = rnd.uniform(.5, 1.5); P = [Vector((x, -.05, z))]
    for j in range(9): P.append(P[-1] + Vector((rnd.uniform(-.10, .10) - s * .02, rnd.uniform(-.02, .02), -L / 9 * rnd.uniform(.7, 1.2))))
    for p in P: p.y = min(-.035, max(-.09, p.y))
    k.tube(P, taper(.022 * rnd.uniform(.7, 1.5), .004, 9), 6, 'bark', S('#8A6A45'))
k.build('Roots', GREENS, shade=True)

# ================================================================== plants
TUFT, PINE, GRASS, REED = [col(n) for n in ('Leaf sprays', 'Needle sprays', 'Grass tufts', 'Reeds')]; [PROTO.children.link(x) for x in (TUFT, PINE, GRASS, REED)]
SHAPE['round'] = [(0, .10), (.12, .28), (.35, .40), (.62, .36), (.85, .18), (1, 0)]
for i, (a, b_) in enumerate((('#34501E', '#6D8A33'), ('#3F5E24', '#8A9E3C'), ('#4A6A2A', '#9DAE48'), ('#2F4A1F', '#5E7F31'), ('#5A6E2C', '#B0AE4E'), ('#3B5A26', '#7C9438'))): tuft(f'Spray {i}', TUFT, 'round', 15, .155, S(a), S(b_), 60 + i, 1.35, .45)
for i in range(4):
    k = Mesh(); q = random.Random(80 + i)
    for j in range(64): a = j * 2.39996; t = 1.25 * math.sqrt((j + .5) / 64); d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t) + .15)); leaf(k, d * .02, d, d.orthogonal(), .40 * q.uniform(.75, 1.15), 'grass', S('#4A6A30') * q.uniform(.8, 1.2), S('#A2B25A') * q.uniform(.85, 1.2), .62, 0, 'needle')
    k.build(f'Needles {i}', PINE)
for i, (a, b_) in enumerate((('#5D6B2C', '#A89B4B'), ('#6E7431', '#C0A756'), ('#4F6329', '#8F9443'), ('#8A7A3B', '#D0B469'))):
    k = Mesh(); q = random.Random(90 + i)
    for j in range(13): an = q.uniform(0, TAU); le = q.uniform(.15, .55); d = Vector((math.cos(an) * le, math.sin(an) * le, 1)).normalized(); leaf(k, Vector((q.gauss(0, .035), q.gauss(0, .035), 0)), d, Vector((-math.sin(an), math.cos(an), .1)), q.uniform(.10, .23), 'grass', S(a) * q.uniform(.8, 1.2), S(b_) * q.uniform(.85, 1.15), .5, 0, 'grass')
    k.build(f'Grass {i}', GRASS)
for i in range(3):
    k = Mesh(); q = random.Random(120 + i)
    for j in range(15): an = q.uniform(0, TAU); le = q.uniform(.05, .32); d = Vector((math.cos(an) * le, math.sin(an) * le, 1)).normalized(); leaf(k, Vector((q.gauss(0, .07), q.gauss(0, .07), -.05)), d, Vector((-math.sin(an), math.cos(an), .1)), q.uniform(.45, .95), 'grass', S('#4E6A2B') * q.uniform(.8, 1.2), S('#A3A855') * q.uniform(.85, 1.15), .35, 0, 'grass')
    k.build(f'Reed {i}', REED)
NG_LEAF, NG_PINE, NG_GRASS, NG_REED = scatter('Leaves', TUFT, .035), scatter('Needles', PINE, .03), scatter('Grass', GRASS, .07), scatter('Reeds', REED, .05)
def loose(blobs, dens, size, q, npick):                          # leaf sprays all through a cloud of small blobs, looser below
    P = []
    for c, r in blobs:
        for i in range(int(dens * r * r * 12.6)):
            d = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.25, 1))).normalized(); p = c + Vector((d.x, d.y, d.z * .74)) * r * q.uniform(.45, 1.12)
            if d.z < -.2 and q.random() < .55: continue
            nn = d * .8 + Vector((q.gauss(0, .5), q.gauss(0, .5), .55 + q.gauss(0, .4))); P.append((p, lib.rot_of(nn.normalized(), q.uniform(0, TAU)), size * q.uniform(.6, 1.35), q.random(), q.randrange(npick)))
    return P
def tree(name, seed, H, spread, n=7):                           # a broad tree: a leaning trunk, limbs that fork, small clumps of leaves with sky between them
    q = random.Random(seed); k = Mesh(); base = Vector((0, 0, -.1)); fork = Vector((q.uniform(-.22, .22), q.uniform(-.15, .15), H * .36)); k.tube(bend(base, fork, Vector((q.uniform(-.18, .18), 0, 0)), q, 8, .02), taper(.115 * H / 2.2, .07 * H / 2.2, 8), 10, 'bark', S('#6B5138')); BL = []
    for i in range(n):
        a = TAU * i / n + q.uniform(-.4, .4); u = q.uniform(.45, 1.0); e = fork + Vector((math.cos(a) * spread * u * .8, math.sin(a) * spread * u * .8, H * q.uniform(.14, .44))); k.tube(bend(fork + Vector((0, 0, -.05 * i / n)), e, Vector((0, 0, -.10)), q, 7, .03), taper(.042 * H / 2.2, .014, 7), 6, 'bark', S('#6B5138'))
        for j in range(3): e2 = e + Vector((q.gauss(math.cos(a) * .22, .20), q.gauss(math.sin(a) * .22, .20), q.uniform(-.02, .36))) * spread; k.tube([e.lerp(fork, .2), e.lerp(e2, .5) + Vector((0, 0, .02)), e2], [.016, .010, .005], 5, 'bark', S('#6B5138')); BL.append((e2, spread * q.uniform(.20, .36)))
    for j in range(4): BL.append((fork + Vector((q.gauss(0, .3) * spread, q.gauss(0, .3) * spread, H * q.uniform(.36, .58))), spread * q.uniform(.26, .40)))
    return [k.build(name + ' wood', PROTO, shade=True), points(name + ' leaves', loose(BL, 34, 1.0, q, 6), PROTO, NG_LEAF)]
def pine(name, seed, H):                                         # a chir pine: a tall bare trunk, few open branches, long needles in bunches at their ends
    q = random.Random(seed); k = Mesh(); P = [Vector((.16 * math.sin(u * 2.0 + seed), .10 * math.cos(u * 1.7), u * H)) for u in [i / 12 for i in range(13)]]; P[0].z = -.1; k.tube(P, taper(.080, .018, 12), 9, 'bark', S('#8A5A3A')); T = []
    for i in range(20):
        u = lerp(.46, .97, i / 19); w = u * 12; a_ = int(w); c = P[a_].lerp(P[min(12, a_ + 1)], w - a_); L = (lerp(.34, 1.0, min(1, (i + 2) / 7)) if i < 7 else lerp(1.0, .22, (i - 7) / 12)) * q.uniform(.7, 1.15) * H / 3.6; a = i * 2.4 + q.uniform(-.5, .5); d = Vector((math.cos(a), math.sin(a), q.uniform(.10, .55))); e = c + d * L; mid = c.lerp(e, .55) + Vector((0, 0, -.07 * L)); k.tube([c, mid, e], [.020, .013, .006], 5, 'bark', S('#8A5A3A'))
        for j in range(5 if L > .5 else 3): w2 = q.uniform(.62, 1.05); p = mid.lerp(e, (w2 - .55) / .45) + Vector((q.gauss(0, .12), q.gauss(0, .12), q.gauss(.03, .06))) * L; T.append((p, lib.rot_of((d * .7 + Vector((q.gauss(0, .4), q.gauss(0, .4), .8))).normalized(), q.uniform(0, 6)), q.uniform(.62, .95) * H / 3.6, q.random(), q.randrange(4)))
    for j in range(3): T.append((P[-1] + Vector((q.gauss(0, .06), q.gauss(0, .06), -.12 * j)), (q.gauss(0, .3), q.gauss(0, .3), 0), .7, .5, j))
    return [k.build(name + ' wood', PROTO, shade=True), points(name + ' needles', T, PROTO, NG_PINE)]
KINDS = [tree('Broad tree 1', 1, 2.7, .95, 8), tree('Broad tree 2', 2, 2.2, .85, 7), tree('Broad tree 3', 3, 1.7, .75, 6), pine('Pine 1', 4, 4.2), pine('Pine 2', 5, 3.5)]
def plant(kind, x, y, s, rz, name): 
    e = empty(name, GREENS, (x, y, float(ground(x, y)) - .02)); e.scale = (s,) * 3; e.rotation_euler = (0, 0, rz)
    for o in KINDS[kind]: q = o.copy(); q.parent = e; GREENS.objects.link(q)
SET = [(0, -5.65, 2.6, 1.10, .4), (3, -6.3, 7.2, 1.0, 2.2), (2, -7.0, 1.2, .72, 1.0), (3, 5.9, 7.6, 1.05, .3), (4, 6.9, 8.7, 1.0, 1.4), (4, 9.3, 4.9, 1.1, 2.4), (1, 8.8, 7.2, 1.0, .2), (0, -8.8, 3.4, 1.0, 2.9), (4, -7.6, 8.8, 1.0, .7), (2, -2.6, 12.4, .9, 1.9), (1, 2.9, 12.8, .95, 2.6), (2, -6.2, 12.6, 1.1, .5), (3, 7.4, 12.0, 1.0, 1.1)]; k = 0; used = [(x, y) for _, x, y, *_ in SET]
for i, (kd, x, y, s, a) in enumerate(SET): plant(kd, x, y, s, a, f'Tree {i + 1}')
while k < 64:
    x, y = rnd.uniform(-15, 15), 6 + 26 * rnd.random() ** 1.2; d = float(dist(np.array(x), np.array(y)))
    if d < 1.6 or min(math.hypot(x - a, y - b_) for a, b_ in used) < 1.05 or float(near_stream(np.array(x), np.array(y))) < 1.5: continue
    used.append((x, y)); plant(rnd.choice((0, 1, 1, 2, 2, 3, 4)), x, y, rnd.uniform(.75, 1.2), rnd.uniform(0, 6), f'Tree {len(used)}'); k += 1
def bush(x, y, s, i): BL = [(Vector((q[0] * s, q[1] * s, .16 * s + q[2] * s)), .30 * s) for q in ((0, 0, .08), (.24, .08, 0), (-.22, .05, .02), (.05, -.16, -.02))]; o = points(f'Bush {i}', loose(BL, 95, .80 * s ** .3, rnd, 6), GREENS, NG_LEAF); o.location = (x, y, float(ground(x, y)))
for i in range(74):
    a = rnd.uniform(.05, math.pi - .05); f = rnd.uniform(1.10, 1.75); x, y = AX * f * math.cos(a), BY * f * math.sin(a) ** .9
    if (x > 4 and y < 4.0) or y < .5 or float(near_stream(np.array(x), np.array(y))) < .75: continue
    bush(x, y, rnd.uniform(.6, 1.35), i)
N = 52000; gxx, gyy = rg.uniform(-9.5, 9.5, N), 15 * rg.random(N) ** 1.35; gd = dist(gxx, gyy); keep = (gd > .14) & (fbm(gxx * .9, gyy * .9, 77) + .30 * rg.random(N) > .48) & ~((gxx > 4.55) & (gxx < 8.8) & (gyy < 3.1) & (rg.random(N) > .06)) & (near_stream(gxx, gyy) > .26); gxx, gyy = gxx[keep], gyy[keep]; gz = ground(gxx, gyy)
points('Grass', [((x, y, z), (rnd.gauss(0, .16), rnd.gauss(0, .16), rnd.uniform(0, 6.3)), rnd.uniform(.6, 1.35), rnd.random(), rnd.randrange(4)) for x, y, z in zip(gxx.tolist(), gyy.tolist(), gz.tolist())], GREENS, NG_GRASS)
P = []
for x0, y0, n in ((-3.95, 1.0, 9), (-3.8, 2.6, 12), (-3.35, 4.4, 9), (3.75, 3.6, 10), (3.2, 5.6, 9), (-2.2, 7.4, 10), (1.9, 7.7, 9)):
    for i in range(n): x, y = x0 + rnd.gauss(0, .20), max(.12, y0 + rnd.gauss(0, .34)); P.append(((x, y, float(ground(x, y))), (0, 0, rnd.uniform(0, 6)), rnd.uniform(.7, 1.25), rnd.random(), rnd.randrange(3)))
points('Reeds', P, GREENS, NG_REED); k = Mesh()
for x0, y0, n in ((-3.0, 3.1, 5), (2.9, 4.8, 4), (-2.7, 5.6, 4), (2.4, 6.9, 3)):
    for i in range(n):
        x, y, r = x0 + rnd.gauss(0, .30), y0 + rnd.gauss(0, .30), rnd.uniform(.09, .19); a0 = rnd.uniform(0, 6); i0 = len(k.v); k.v.append((x, y, .012)); k.v += [(x + r * math.cos(a0 + .35 + (TAU - .7) * j / 22), y + r * math.sin(a0 + .35 + (TAU - .7) * j / 22), .016) for j in range(23)]; k.f += [(i0, i0 + 1 + j, i0 + 2 + j) for j in range(22)]; k.m += ['lily'] * 22
k.build('Lily pads', GREENS)
for i, (y0, h, w, a, b_) in enumerate(((30, 5.2, .115, '#55652F', '#7E7B3E'), (42, 8.2, .085, '#526237', '#77773F'), (58, 11.5, .062, '#4C5F40', '#6A7146'), (80, 16.5, .046, '#4A5E48', '#64704E'))):      # ridges behind
    x = np.linspace(-75, 75, 760); u = np.linspace(0, 1, 60); XX, U = np.meshgrid(x, u); rd = fbm(x * w * .8, 0 * x + 5.3 * i, 60 + i, 3, .42); hh = h * (.10 + 1.30 * np.clip(rd, 0, 1) ** 1.35) + .30 * vn(x * 1.5, 0 * x, 66 + i) + .20 * vn(x * 3.7, 0 * x, 67 + i) + .10 * vn(x * 8.3, 0 * x, 68 + i); ZZ = -1 + (hh + 1) * U ** .85 + 1.1 * (fbm(XX * .30 + 2.2 * U, U * 5.0, 80 + i) - .5) * np.sin(math.pi * U) * h / 5; YY = y0 + 9 * U + 3.4 * (fbm(XX * .26 - 1.7 * U, U * 3.6, 84 + i) - .5) * (1 - U ** 6); c = mixc(S(a), S(b_), sm((fbm(XX * .35, ZZ * .8, 70 + i) - .35) / .3)) * (.62 + .76 * fbm(XX * 1.9, ZZ * 3.1, 74 + i, 3))[..., None]; mesh_from(f'Far ridge {i + 1}', np.stack([XX, YY, ZZ], -1).reshape(-1, 3), grid_faces(60, 760), GREENS, 'far', c.reshape(-1, 3))

# ================================================================== water with rings, rain, splashes, rivulets
RAINY = []; P0 = (.35, 4.1)                                      # P0: the first ring sits on the ring of illustration 06 (check.ts)
RAINY.append((*P0, 623.8, .085, .78)); q = random.Random(21); f = 652.0
while f < 823:
    a, r = q.uniform(0, math.pi), .93 * math.sqrt(q.random()); x, y = AX * r * math.cos(a), max(.12, BY * r * math.sin(a))
    if f < 700: x, y = q.uniform(-1.6, 2.3), q.uniform(1.6, 8.0)
    RAINY.append((x, y, round(f, 1), q.uniform(.016, .030), q.uniform(.62, .86))); f += q.uniform(1.6, 4.6) if f < 676 else q.uniform(.9, 2.3)
MOUTH = [tuple(P_[-1]) for P_ in STREAM]; F1 = [772, 780, 770, 783, 786]
for (x, y), f1 in zip(MOUTH, F1):
    for j in range(8): RAINY.append((x * .985 + q.uniform(-.04, .04), y * .985 + q.uniform(-.04, .04), f1 + 1 + j * 7.0, .012, .50))
DUGR = [(x, 1.4, T0[i] + t, a, .8) for i in range(3) for x, t, a in ((-.55, 6, .030), (-.2, 9, .016), (2.35, 23, .028), (2.2, 27, .014))]; CORER = [(.0, .03, t, a, .7) for t, a in ((1177, .02), (1183, .014), (1189, .010), (1243, .026), (1247, .022), (1252, .016), (1259, .012), (1266, .010), (1273, .009), (1281, .008))]
IMP = impacts('Where drops land', RAINY + DUGR + CORER, WATER); IMP.hide_render = True
wx, wy = np.linspace(-4.85, 4.95, 250), np.concatenate([[.006], np.linspace(.03, 9.7, 236)]); X, Y = np.meshgrid(wx, wy); n = X.size; V = np.concatenate([np.stack([X, Y, 0 * X], -1).reshape(-1, 3), np.stack([X, Y, 0 * X - 2.35], -1).reshape(-1, 3)]); ny, nx = len(wy), len(wx); i = np.arange(n).reshape(ny, nx); side = lambda L: np.stack([L[:-1], L[:-1] + n, L[1:] + n, L[1:]], 1)
Fw = np.concatenate([grid_faces(ny, nx), grid_faces(ny, nx, True, n), side(i[0]), side(i[-1][::-1]), side(i[::-1, 0]), side(i[:, -1])]); tp = np.concatenate([np.ones(n), np.zeros(n)]); wat = mesh_from('Pond water', V, Fw, WATER, 'water', None, {'top': tp}); wat.data.polygons.foreach_set('use_smooth', np.arange(len(Fw)) < (ny - 1) * (nx - 1)); sb = wat.modifiers.new('Finer water', 'SUBSURF'); sb.subdivision_type = 'SIMPLE'; sb.levels = sb.render_levels = 1      # 2 cm: on a 4 cm mesh one flat patch mirrored the whole sun as a white square
modifier(wat, ripples(IMP, len(RAINY) + len(DUGR) + len(CORER)), 'Ripples')
DROP, BEAD, CLOD = [col(n) for n in ('Rain drop', 'Beads', 'Clods')]; [PROTO.children.link(x) for x in (DROP, BEAD, CLOD)]
for i, L in enumerate((.95, 1.25, .75)): k = Mesh(); k.lathe([(.0008, 0), (.0040, .05), (.0044, L * .35), (.0030, L * .7), (.0004, L)], 6, 'rain'); k.build(f'Drop {i}', DROP, shade=True)
FINE = col('Fine rain'); PROTO.children.link(FINE)
for i, L in enumerate((1.2, 1.7, .9)): k = Mesh(); k.lathe([(.0004, 0), (.0020, .1), (.0022, L * .5), (.0003, L)], 5, 'thin rain'); k.build(f'Fine drop {i}', FINE, shade=True)
SHORT = col('Shower'); PROTO.children.link(SHORT)                # rain close to the camera (beside the core): short thin streaks
for i, L in enumerate((.34, .46, .27)): k = Mesh(); k.lathe([(.0004, 0), (.0026, .02), (.0028, L * .4), (.0003, L)], 6, 'shower'); k.build(f'Shower drop {i}', SHORT, shade=True)
k = Mesh(); k.ball((0, 0, 0), 1, 'bead', 10, 7); k.build('Bead', BEAD, shade=True)
for i in range(4): k = Mesh(); rock(k, (0, 0, 0), 1, 500 + i, S(('#4A382A', '#57422F', '#3E2F24', '#66503A')[i]), (1, .9, .8)); k.m = ['mud'] * len(k.m); k.build(f'Clod {i}', CLOD, shade=True)
FLY_RAIN, FLY_BEAD, FLY_CLOD = flying('Falling rain', DROP), flying('Beads of water', BEAD), flying('Clods', CLOD); Q, SPL = [], []; VR = 13.0
for x, y, t, a, s in RAINY[1:]:
    if a < .013: continue
    H = 9.0; Q.append(dict(p=(x, y, H), v=(0, 0, -VR), t0=t - H / VR * 30, life=H / VR, pick=q.randrange(3), size=1.25)); w = 1.0 if f < 700 else .8
    for j in range(6): an = q.uniform(0, TAU); v = q.uniform(.30, .65); up = q.uniform(.8, 1.5); SPL.append(dict(p=(x, y, .01), v=(v * math.cos(an), v * math.sin(an), up), g=9.0, t0=t + .5, life=2 * up / 9.0, size=q.uniform(.006, .011) * (.55 if t < 700 else 1)))
    SPL.append(dict(p=(x, y, .02), v=(0, 0, 1.5), g=9.0, t0=t + 4, life=.32, size=.013 * (.55 if t < 700 else 1)))
for i in range(2300): t = 645 + 191 * q.random() ** .82; y = q.uniform(2.2 if t < 745 else .15, 22); x = q.uniform(-1, 1) * (3.5 + .42 * abs(y + 8)); H = 11.0; gd_ = float(ground(x, y)); Q.append(dict(p=(x, y, gd_ + H), v=(0, 0, -VR), t0=t - H / VR * 30, life=H / VR, pick=q.randrange(3), size=q.uniform(.8, 1.2)))
fly('Rain', RAIN, FLY_RAIN, Q); fly('Splashes', RAIN, FLY_BEAD, SPL)
GROW = growing('Run downhill')
for i, (P_, w, f1) in enumerate(zip(STREAM, SW, F1)):
    n = len(P_); t = np.gradient(P_, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; nn = np.stack([-t[:, 1], t[:, 0]], 1); W = np.linspace(-1, 1, 7); s = np.arange(n) * .035; wd = w * (.62 + .55 * vn(s * 1.6, 0 * s, 200 + i)) * (.55 + .45 * np.clip(s / 1.5, 0, 1)); PX = P_[:, None] + nn[:, None] * (W[None, :, None] * wd[:, None, None]); z = ground(PX[..., 0], PX[..., 1]); z = np.where(rr(PX[..., 0], PX[..., 1]) < 1, 0.0, z) - .07 * np.exp(-(np.abs(W)[None] * wd[:, None] / .20) ** 2) + .045 * (1 - W[None] ** 2) + .022
    o = mesh_from(f'Rivulet {i + 1}', np.concatenate([PX, z[..., None]], -1).reshape(-1, 3), grid_faces(n, 7), STREAMS, 'stream', None, {'u': np.repeat(np.arange(n) / n, 7), 's': np.repeat(s, 7), 'w': np.tile(W, n), 'f0': np.full(n * 7, 727.0 + 2 * i), 'f1': np.full(n * 7, float(f1))}); modifier(o, GROW, 'Run downhill')

# ================================================================== 2023: a thin band leaves the bed and becomes the edge
HEAP = stages('Raise the edge', 3, False, 10.0); PH0 = math.asin(4.1 / BY); ph = np.linspace(0, math.pi, 260); s = np.linspace(-.70, 1.40, 48); wob = lambda x, y: 1 / (rr(x, y) / np.sqrt((x / AX) ** 2 + (y / BY) ** 2)); bx, by = AX * np.cos(ph), BY * np.sin(ph); w = wob(bx, by + 1e-6); bx, by = bx * w, by * w; nx_, ny_ = bx / AX ** 2, by / BY ** 2; l = np.hypot(nx_, ny_); nx_, ny_ = nx_ / l, ny_ / l; PX = bx[:, None] + nx_[:, None] * s; PY = np.maximum(by[:, None] + ny_[:, None] * s, 0.0); base = ground(PX, PY); base = np.where(rr(PX, PY) < 1, np.minimum(base, 0), base) - .05
lump = .84 + .30 * fbm(PX * .9, PY * .9, 88) + .10 * (fbm(PX * 5, PY * 5, 89) - .5); hgt = .92 * np.exp(-np.abs((s - .34) / .47) ** 2.2)[None] * lump; far = np.abs(ph - PH0) / math.pi; tt = {f't{i}': np.broadcast_to((T0[i] + 38 + far * 34)[:, None], PX.shape) for i in range(3)}; aa = {f'a{i}': hgt * k_ for i, k_ in enumerate((.30, .33, .37))}; nn = fbm(PX * 3, PY * 3, 90); cc = mixc(S('#4A382A'), S('#6B5239'), nn)
mesh_from('Raised edge', np.stack([PX, PY, base], -1).reshape(-1, 3), grid_faces(len(ph), len(s)), DIG, 'mud', cc.reshape(-1, 3), {k_: v.ravel() for k_, v in {**aa, **tt}.items()}); modifier(DIG.objects['Raised edge'], HEAP, 'Raise the edge')
for e_, name in ((0, 'right'), (-1, 'left')):                    # its cut face at y = 0
    X2 = np.stack([PX[e_]] * 12); b2 = base[e_]; k2 = np.linspace(0, 1, 12)[:, None]; Z2 = np.broadcast_to(b2 - .02, X2.shape).copy(); A2 = {k_: (v[e_] * k2) for k_, v in aa.items()} | {k_: np.broadcast_to(v[e_], X2.shape) for k_, v in tt.items()}; c2 = mixc(S('#46352A'), S('#6A5038'), fbm(X2 * 4, k2 * 5 + 0 * X2, 91)); modifier(mesh_from(f'Raised edge, cut {name}', np.stack([X2, np.full(X2.shape, -.02), Z2], -1).reshape(-1, 3), grid_faces(12, len(s), e_ == 0), DIG, 'mud', c2.reshape(-1, 3), {k_: v.ravel() for k_, v in A2.items()}), HEAP, 'Raise the edge')
def recalc(o):
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def plate(k, P, y0, y1, m):                                      # a flat shape (x, z) with thickness in y
    i, n = len(k.v), len(P); k.v += [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P]; k.f += [tuple(range(i, i + n)), tuple(range(i + n, i + 2 * n))[::-1]] + [(i + j, i + (j + 1) % n, i + n + (j + 1) % n, i + n + j) for j in range(n)]; k.m += [m] * (n + 2)
def wheel(k, x, z, y0, y1, r, m, seg=20): plate(k, [(x + r * math.cos(TAU * j / seg), z + r * math.sin(TAU * j / seg)) for j in range(seg)], y0, y1, m)
MC = Vector((6.72, 1.42, PAD)); L1, L2, OB = 4.35, 2.65, (-.72, 1.18); house = empty('Machine', DIG, MC); k = Mesh()
for sy in (-1, 1):                                               # tracks
    y0, y1 = sorted((sy * .58, sy * 1.06)); r, h = .31, 1.12; per = [(-h, 0), (h, 0)]; L = 4 * h + TAU * r; N = 38
    plate(k, [(h + r * .9 * math.cos(a), r + r * .9 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)] + [(-h + r * .9 * math.cos(a), r + r * .9 * math.sin(a)) for a in np.linspace(math.pi / 2, 1.5 * math.pi, 9)], y0 + .06, y1 - .06, 'dark')
    for j in range(N):
        u = L * j / N
        if u < 2 * h: c0, a = (-h + u, 0.0), 0
        elif u < 2 * h + math.pi * r: q_ = (u - 2 * h) / r - math.pi / 2; c0, a = (h + r * math.cos(q_), r + r * math.sin(q_)), q_ + math.pi / 2
        elif u < 4 * h + math.pi * r: c0, a = (h - (u - 2 * h - math.pi * r), 2 * r), math.pi
        else: q_ = (u - 4 * h - math.pi * r) / r + math.pi / 2; c0, a = (-h + r * math.cos(q_), r + r * math.sin(q_)), q_ + math.pi / 2
        ca, sa = math.cos(a), math.sin(a); plate(k, [(c0[0] + x * ca - z * sa, c0[1] + x * sa + z * ca) for x, z in ((-.082, -.025), (.082, -.025), (.082, .015), (.02, .02), (.015, .055), (-.015, .055), (-.02, .02), (-.082, .015))], y0, y1, 'track')
    for x in (-.78, -.39, 0, .39, .78): wheel(k, x, .17, y0 - .012, y1 + .012, .125, 'track')
    for x in (-h, h): wheel(k, x, r, y0 - .02, y1 + .02, .215, 'track'); wheel(k, x, r, y0 - .035, y1 + .035, .09, 'paint')
    plate(k, [(-.85, .24), (.85, .24), (.80, .44), (-.80, .44)], y0 - .004, y1 + .004, 'paint')
plate(k, [(-.7, .22), (.7, .22), (.55, .58), (-.55, .58)], -.6, .6, 'dark'); wheel(k, 0, .60, -.01, .01, .01, 'dark'); k.lathe([(.55, .56), (.55, .70)], 28, 'dark'); t = recalc(k.build('Tracks', DIG)); t.parent = house
swing = empty('Swing', DIG, (0, 0, 0), house); k = Mesh(); plate(k, [(-1.12, .70), (1.18, .70), (1.18, .86), (-1.12, .86)], -.98, .98, 'dark'); plate(k, [(.02, .86), (1.42, .86), (1.50, 1.05), (1.46, 1.58), (1.30, 1.70), (.10, 1.70), (.02, 1.60)], -.96, .96, 'paint'); plate(k, [(-.98, .86), (-.02, .86), (-.02, 1.36), (-.90, 1.36)], .30, .96, 'paint')
for j in range(6): plate(k, [(.30 + j * .13, 1.12), (.36 + j * .13, 1.12), (.36 + j * .13, 1.42), (.30 + j * .13, 1.42)], -.972, -.94, 'dark')
wheel(k, .95, 1.80, .30, .44, .05, 'dark'); k.box((.90, .32, 1.68), (1.0, .42, 1.98), 'dark'); plate(k, [(1.18, .74), (1.50, .80), (1.56, 1.02), (1.52, 1.44), (1.42, 1.52), (1.18, 1.52)], -.90, .90, 'dark'); hs = recalc(k.build('House', DIG, bevel=.03)); hs.parent = swing; k = Mesh()
CB = [(-1.06, .90), (-.04, .90), (-.04, 2.10), (-.18, 2.20), (-.82, 2.20), (-1.06, 1.62)]; plate(k, CB, -.955, -.18, 'glass'); cab = recalc(k.build('Cab glass', DIG, bevel=.02)); cab.parent = swing; k = Mesh()
for y0, y1 in ((-.975, -.93), (-.205, -.16)):
    for a, b_ in zip(CB, CB[1:] + CB[:1]): d = Vector((b_[0] - a[0], b_[1] - a[1])).normalized(); n_ = Vector((-d.y, d.x)) * .032; plate(k, [(a[0] - n_.x - d.x * .02, a[1] - n_.y - d.y * .02), (b_[0] - n_.x + d.x * .02, b_[1] - n_.y + d.y * .02), (b_[0] + n_.x + d.x * .02, b_[1] + n_.y + d.y * .02), (a[0] + n_.x - d.x * .02, a[1] + n_.y - d.y * .02)], y0, y1, 'dark')
    plate(k, [(-.56, .92), (-.50, .92), (-.50, 2.18), (-.56, 2.18)], y0, y1, 'dark')
plate(k, [(-.86, 2.19), (-.14, 2.19), (-.14, 2.26), (-.86, 2.26)], -.99, -.14, 'paint'); plate(k, [(-1.08, .86), (-.02, .86), (-.02, 1.16), (-1.10, 1.16)], -.985, -.15, 'paint'); cf = recalc(k.build('Cab frame', DIG, bevel=.008)); cf.parent = swing
def beam(name, P, wd):                                           # an arm in its own frame: the pivot at the origin, the far joint towards -x
    k = Mesh(); plate(k, P, -wd, wd, 'paint'); o = recalc(k.build(name, DIG, bevel=.028)); o.parent = swing; return o
Bm = beam('Boom', [(.16, -.15), (.12, .16), (-1.45, .92), (-2.05, 1.02), (-2.6, .90), (-L1 + .05, .20), (-L1 - .16, .08), (-L1 - .14, -.14), (-L1 + .12, -.18), (-2.6, .36), (-2.1, .46), (-1.6, .34)], .17); St = beam('Stick', [(.62, .10), (.60, .30), (.12, .42), (-.35, .34), (-L2 - .06, .13), (-L2 - .13, 0), (-L2 - .05, -.12), (-.2, -.17), (.12, -.17)], .135)
k = Mesh(); BP = [(.16, -.02), (-.12, .05), (-.40, -.08), (-.58, -.34), (-.58, -.64), (-.40, -.90), (-.06, -1.02), (.34, -1.0)]; IN = [(.16, -.08), (-.10, -.01), (-.36, -.12), (-.52, -.36), (-.52, -.62), (-.36, -.85), (-.05, -.965), (.34, -.955)]
for a, b_, c_, d_ in zip(BP, BP[1:], IN[1:], IN): plate(k, [a, b_, c_, d_], -.52, .52, 'paint')
for y0 in (-.52, .485): plate(k, BP, y0, y0 + .035, 'paint')
for j in range(5): y = -.44 + .22 * j; plate(k, [(.28, -1.03), (.52, -.985), (.52, -.965), (.28, -.94)], y - .05, y + .05, 'steel')
for y0 in (-.16, .11): plate(k, [(-.14, .02), (.14, -.02), (.10, .16), (-.10, .20)], y0, y0 + .05, 'dark')
Bk = recalc(k.build('Bucket', DIG)); Bk.parent = swing; k = Mesh(); rock(k, (-.10, 0, -.52), .46, 700, S('#4A382A'), (.94, 1.0, .92)); k.m = ['mud'] * len(k.m); Ld = k.build('Mud in the bucket', DIG, shade=True); Ld.parent = Bk
def rodpair(name, r): 
    k = Mesh(); k.tube([Vector((0, 0, 0)), Vector((-1, 0, 0))], [r, r], 12, 'dark'); a = k.build(name + ' barrel', DIG, shade=True); k = Mesh(); k.tube([Vector((0, 0, 0)), Vector((-1, 0, 0))], [r * .55, r * .55], 10, 'rod'); b_ = k.build(name + ' rod', DIG, shade=True); a.parent = b_.parent = swing; return a, b_
CY = {'boom 1': rodpair('Boom cylinder 1', .085), 'boom 2': rodpair('Boom cylinder 2', .085), 'stick': rodpair('Stick cylinder', .075), 'bucket': rodpair('Bucket cylinder', .06)}
POSE = []                                                        # frame, pivot of the bucket in the machine's frame (x, z), bucket turn, swing, load
for i in range(3): t = T0[i]; POSE += [(t, (-5.3, 1.35), 38, 0, 0), (t + 8, (-7.0, -.98 - .10 * i), 34, 0, 0), (t + 14, (-5.8, -1.02 - .13 * i), 4, 0, .45), (t + 20, (-4.55, -.90 - .10 * i), -44, 0, 1), (t + 27, (-4.2, 1.35), -78, 6, 1), (t + 35, (-3.55, 1.72), -70, 54, 1), (t + 38, (-3.5, 1.72), 6, 56, .85), (t + 42, (-3.55, 1.80), 66, 54, 0)]
POSE = [(856, (-4.9, 1.7), 20, 8, 0)] + POSE + [(1018, (-3.70, 1.98), 46, 54, 0), (1040, (-3.78, 1.95), 36, 53, 0), (1076, (-3.80, 1.92), 34, 52, 0)]; PF = [p[0] for p in POSE]; CH = [pchip(PF, [g(p) for p in POSE]) for g in (lambda p: p[1][0], lambda p: p[1][1], lambda p: p[2], lambda p: p[3], lambda p: p[4])]; TIP = {}
def put(o, x, z, ang, f, sx=None):                               # ang: direction of the part's -x axis in the x-z plane
    o.location = (x, 0, z); o.rotation_euler = (0, math.pi - ang, 0); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    if sx is not None: o.scale = (sx, 1, 1); o.keyframe_insert('scale', frame=f)
loc = lambda o_, a, x, z: (o_[0] - x * math.cos(a) + z * math.sin(a), o_[1] - x * math.sin(a) - z * math.cos(a))     # a point of a part (its own x, z) in the machine's frame
for f in range(856, 1082):
    px_, pz, tb, sw, ld = [c_(f) for c_ in CH]; dx, dz = px_ - OB[0], pz - OB[1]; c0 = min(math.hypot(dx, dz), L1 + L2 - .02); ph_ = math.atan2(dz, dx) % TAU; al = math.acos(clamp((L1 ** 2 + c0 ** 2 - L2 ** 2) / (2 * L1 * c0), -1, 1)); a1 = ph_ - al; Ex, Ez = OB[0] + L1 * math.cos(a1), OB[1] + L1 * math.sin(a1); tx, tz = OB[0] + c0 * math.cos(ph_), OB[1] + c0 * math.sin(ph_); a2 = math.atan2(tz - Ez, tx - Ex)
    put(Bm, OB[0], OB[1], a1, f); put(St, Ex, Ez, a2, f); Bk.location = (tx, 0, tz); Bk.rotation_euler = (0, math.radians(tb), 0); Bk.keyframe_insert('location', frame=f); Bk.keyframe_insert('rotation_euler', frame=f); Ld.scale = (max(.001, ld),) * 3; Ld.keyframe_insert('scale', frame=f); swing.rotation_euler = (0, 0, -math.radians(sw)); swing.keyframe_insert('rotation_euler', frame=f)
    J = {'boom 1': ((-1.0, .84), loc((OB[0], OB[1]), a1, -1.75, .30)), 'boom 2': ((-1.0, .84), loc((OB[0], OB[1]), a1, -1.75, .30)), 'stick': (loc((OB[0], OB[1]), a1, -1.75, 1.05), loc((Ex, Ez), a2, .60, .22)), 'bucket': (loc((Ex, Ez), a2, -.05, .42), loc((tx, tz), a2, .10, .30))}
    for n_, (p, q_) in J.items():
        a = math.atan2(q_[1] - p[1], q_[0] - p[0]); L = math.hypot(q_[0] - p[0], q_[1] - p[1]); put(CY[n_][0], *p, a, f, L * .58); put(CY[n_][1], *q_, a + math.pi, f, L * .60)
        for o_ in CY[n_]: o_.location.y = {'boom 1': -.26, 'boom 2': .26}.get(n_, 0); o_.keyframe_insert('location', frame=f)
    s_ = math.radians(sw); r_ = tx - .12; TIP[f] = MC + Vector((r_ * math.cos(s_), -r_ * math.sin(s_), tz - .55))
CL, DR = [], []
for i in range(3):
    for j in range(44): f = T0[i] + 36.5 + 6.5 * q.random(); p = TIP[int(f)] + Vector((q.gauss(0, .16), q.gauss(0, .22), q.uniform(-.1, .2))); v = Vector((q.gauss(-.05, .25), q.gauss(.1, .3), -.4)); gd_ = float(ground(p.x, p.y)) + .20 * (i + 1) + .1; h = max(.3, p.z - gd_); life = (v.z + math.sqrt(v.z ** 2 + 2 * 9 * h)) / 9; CL.append(dict(p=tuple(p), v=tuple(v), g=9.0, t0=f, life=life, end=1160, size=.035 + .085 * q.random() ** 2, pick=q.randrange(4), rot=(q.uniform(0, 6), q.uniform(0, 6), 0), spin=(q.uniform(-7, 7), q.uniform(-7, 7), 0)))
    for j in range(34): f = T0[i] + 21 + 16 * q.random() ** 1.4; p = TIP[int(f)] + Vector((q.gauss(0, .28), q.gauss(0, .25), -.35)); DR.append(dict(p=tuple(p), v=(0, 0, -.1), g=9.0, t0=f, life=max(.05, math.sqrt(max(.02, 2 * p.z / 9))), size=q.uniform(.012, .024)))
fly('Clods', DIG, FLY_CLOD, CL); fly('Dripping water', DIG, FLY_BEAD, DR)

# ================================================================== the corer: a clear tube goes down, an unbroken core comes up
CL_, SB, RT, RC = 2.25, -DEEP, .155, .132; BOT = SB - CL_; silt_face('Silt, cut face with the slot', CORE_D, BOT - .02); KB = [(1170, .55), (1178, -.05), (1189, -1.22), (1194, -1.32), (1223, BOT), (1231, BOT), (1262, .30), (1296, 2.95), (1306, 3.0)]; zb = pchip([k_[0] for k_ in KB], [k_[1] for k_ in KB]); v0 = (BOT + HARD) / (HARD - DEEP)
CB_, ib = clip_z('Below the tube', True); CA_, ia = clip_z('Inside the tube', False)
x = np.linspace(-.15, .15, 26); w = np.linspace(BOT - .02, SB, 160); XX, ZZ = np.meshgrid(x, w); plug = mesh_from('Silt, not cored yet', np.stack([XX, np.full(XX.shape, -.03), ZZ], -1).reshape(-1, 3), grid_faces(160, 26), CORE_D, 'silt', None, {'v': ((ZZ + HARD) / (HARD - DEEP)).ravel()}); modifier(plug, CB_, 'Below the tube')
th = np.linspace(0, math.pi, 30); XX, ZZ = np.meshgrid(th, w); mesh_from('The hole it leaves', np.stack([.15 * np.cos(XX), .15 * np.sin(XX) - .01, ZZ], -1).reshape(-1, 3), grid_faces(160, 30, True), CORE_D, 'silt', None, {'v': ((ZZ + HARD) / (HARD - DEEP)).ravel()})
def core_mesh(name, c, R0, L, rows, cols, arc, material, bump, off=0.0):
    a = np.linspace(-arc, arc, cols) - math.pi / 2; z = np.linspace(0, 1, rows); T_, W = np.meshgrid(a, z); u = T_ * 3.1; v = v0 + (1 - v0) * W + .0035 * (fbm(u * 1.4, W * 40 + 0 * u, 95) - .5) * 2 + .0016 * (fbm(u * 6, W * 160, 96) - .5) * 2; v = np.clip(v, 0, 1); gr = lam(v, LGRAIN); q_ = bump * (.42 * lam(v, LOUT) + 1.5 * (fbm(T_ * 30, W * L / R0 * 30, 97, 4) - .5) * (.45 + gr) + .9 * (fbm(T_ * 4, W * L / R0 * 7, 98) - .5)); r_ = R0 * (1 + q_); cc = lam(v) * (.66 + .70 * fbm(T_ * 44, W * L / R0 * 44, 99, 4))[..., None]
    return mesh_from(name, np.stack([r_ * np.cos(T_), r_ * np.sin(T_), off + L * W], -1).reshape(-1, 3), grid_faces(rows, cols), c, material, cc.reshape(-1, 3), {'v': v.ravel()})
core = core_mesh('Core', CORE_D, RC, CL_, 700, 130, math.pi, 'silt core', .014, BOT); modifier(core, CA_, 'Inside the tube'); k = Mesh(); k.lathe([(RC, CL_), (.001, CL_ + .004)], 48, 'mud', (0, 0, BOT), S('#4A382A')); cap = k.build('Core top', CORE_D, shade=True)
corer = empty('Corer', CORE_D); k = Mesh(); k.lathe([(RT, .05), (RT, CL_ + .12)], 72, 'tube'); g_ = k.build('Clear tube', CORE_D, shade=True); k = Mesh(); k.lathe([(RC + .004, -.045), (RT + .012, .0), (RT + .016, .02), (RT + .016, .075), (RT, .085)], 64, 'steel'); k.lathe([(RT, CL_ + .10), (RT + .016, CL_ + .11), (RT + .016, CL_ + .17), (RT - .02, CL_ + .20), (.045, CL_ + .215), (.045, CL_ + .30), (.022, CL_ + .31), (.022, CL_ + 9)], 64, 'steel'); st_ = k.build('Steel head and rod', CORE_D, shade=True); g_.parent = st_.parent = corer
g_.data.polygons.foreach_set('use_smooth', [True] * len(g_.data.polygons)); lowest = 9.0
for f in range(1170, 1307):
    z = zb(f); lowest = min(lowest, z); corer.location = (0, 0, z); corer.keyframe_insert('location', frame=f); ib.default_value = lowest; ib.keyframe_insert('default_value', frame=f); ia.default_value = z if f <= 1223 else -99; ia.keyframe_insert('default_value', frame=f); up = max(0.0, z - BOT) if f > 1223 else 0.0
    for o_ in (core, cap): o_.location = (0, 0, up); o_.keyframe_insert('location', frame=f)
    cap.hide_render = z > SB; cap.keyframe_insert('hide_render', frame=f)
DP = [dict(p=(q.uniform(-.14, .14), q.uniform(-.12, .12), 0), v=(q.uniform(-.55, .55), q.uniform(-.3, .3), q.uniform(.02, .35)), g=.35, t0=1191 + 10 * q.random(), life=1.3, end=1236, size=q.uniform(.006, .020), pick=q.randrange(4)) for _ in range(70)]
for d_ in DP: d_['p'] = (d_['p'][0], d_['p'][1], SB + .03)
fly('Silt stirred up', CORE_D, FLY_CLOD, DP); DR = []
for j in range(56): f = 1243 + 58 * q.random() ** 1.3; z = zb(f) - .03; DR.append(dict(p=(q.uniform(-.14, .14), q.uniform(-.13, .10), z), v=(0, 0, 0), g=9.0, t0=f, life=max(.05, math.sqrt(max(.02, 2 * z / 9))), size=q.uniform(.008, .015)))
fly('Drips from the corer', CORE_D, FLY_BEAD, DR)

# ================================================================== the layers up close: the same place in the cut face; colour, grain and relief worked out per pixel
def silt_macro():
    m, g, b, o = node_mat('Silt, close up'); at = g.n('ShaderNodeAttribute'); at.attribute_name = 'v'; tc = g.n('ShaderNodeTexCoord').outputs['Object']; N = lambda sx, sz, det, seed, rg_=.55, dist_=0.0: g.n('ShaderNodeTexNoise', {'Vector': g.v('ADD', g.v('MULTIPLY', tc, (sx, sx, sz)), (seed * 3.7, seed * 1.9, seed * 7.3)), 'Scale': 1.0, 'Detail': det, 'Roughness': rg_, 'Distortion': dist_}).outputs[0]; C = lambda x: g.m('SUBTRACT', x, .5)
    warp = g.m('ADD', g.m('ADD', g.m('MULTIPLY', C(N(4.5, 13, 5, 1)), .020), g.m('MULTIPLY', C(N(22, 70, 5, 2)), .0062)), g.m('MULTIPLY', C(N(120, 240, 4, 3, .6)), .0021)); v = g.m('ADD', at.outputs['Fac'], warp); im = g.n('ShaderNodeTexImage', image=IMG, extension='EXTEND', interpolation='Cubic'); g.L.new(g.xyz(.5, v, 0.0), im.inputs[0]); bw = g.n('ShaderNodeRGBToBW'); g.L.new(im.outputs[0], bw.inputs[0]); sandy = g.step(bw.outputs[0], .035, .24)
    def cells(scale, seed): x = g.n('ShaderNodeTexVoronoi', {'Vector': g.v('ADD', tc, (seed, seed * .7, seed * 1.3)), 'Scale': scale, 'Randomness': 1.0}, feature='F1'); return x.outputs['Distance'], g.sep(x.outputs['Color'])[0]
    d1, c1 = cells(170.0, 1.0); d2, c2 = cells(430.0, 5.0); fib = N(34, 330, 6, 5, .62, .4); clay = N(75, 95, 8, 6, .66); fine = N(420, 460, 5, 7, .6)
    tone = g.m('ADD', .30, g.m('ADD', g.m('MULTIPLY', clay, .60), g.m('ADD', g.m('MULTIPLY', fib, .50), g.m('MULTIPLY', fine, .34)))); speck = g.m('ADD', 1.0, g.m('MULTIPLY', sandy, g.m('ADD', g.m('MULTIPLY', C(c1), .85), g.m('MULTIPLY', C(c2), .75)))); g.L.new(g.v('SCALE', im.outputs[0], g.m('MULTIPLY', g.m('MULTIPLY', tone, speck), 1.18)), b.inputs['Base Color'])
    grains = g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', .5, g.m('MULTIPLY', d1, 1.0)), 1.0), g.m('MULTIPLY', g.m('SUBTRACT', .5, d2), .45)); h = g.m('ADD', g.m('ADD', g.m('MULTIPLY', bw.outputs[0], 2.6), g.m('MULTIPLY', fib, .85)), g.m('ADD', g.m('MULTIPLY', clay, .95), g.m('ADD', g.m('MULTIPLY', fine, .20), g.m('MULTIPLY', grains, g.m('ADD', .10, g.m('MULTIPLY', sandy, .85))))))
    bp = g.n('ShaderNodeBump', {'Strength': .95, 'Distance': .0085, 'Height': h}); g.L.new(bp.outputs[0], b.inputs['Normal']); g.L.new(g.m('ADD', .36, g.m('ADD', g.m('MULTIPLY', sandy, .34), g.m('MULTIPLY', C(clay), .35))), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .22; b.inputs['Coat Roughness'].default_value = .28; return m
M['silt macro'] = silt_macro(); M['silt fine'] = mat('Silt, core close up', (1, 1, 1), .50, .35, 60.0, .35, attr=True, coat=.30); M['silt fine'].node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = .30
x, z = np.linspace(-.72, 1.12, 420), np.linspace(-3.78, -1.62, 620); XX, ZZ = np.meshgrid(x, z); r = rr(x, 0 * x); v = (ZZ - hard(r)) / (bed(r) - hard(r)) + .008 * (fbm(XX * 1.7, ZZ * 1.7, 101) - .5) * 2; rel = .013 * lam(v, LOUT) + .034 * (fbm(XX * 3.0, ZZ * 6.0, 103) - .5) + .012 * (fbm(XX * 9 + 2.1 * ZZ, ZZ * 22, 105, 3) - .5)
mesh_from('Fine layers', np.stack([XX, -.03 - rel, ZZ], -1).reshape(-1, 3), grid_faces(len(z), len(x)), MACRO, 'silt macro', None, {'v': v.ravel()}); k = Mesh()
for i in range(420): x_, z_ = q.uniform(-.5, .9), q.uniform(-3.5, -1.9); s_ = .0025 + .009 * q.random() ** 3; rock(k, (x_, -.045 - s_ * .3, z_), s_, 800 + i, rnd.choice([S('#B9A27E'), S('#8E7657'), S('#D8C6A2'), S('#6C5A47')]), (1, .8, .8))
k.build('Grains', MACRO, shade=True); M['mica'] = mat('Mica', S('#F4E7C8'), .12, metal=1.0); k = Mesh()
for i in range(900): x_, z_, s_ = q.uniform(-.5, .9), q.uniform(-3.5, -1.9), q.uniform(.0012, .0034); n_ = Vector((q.gauss(0, .5), -1, q.gauss(0, .5))).normalized(); u_ = n_.orthogonal().normalized(); w_ = n_.cross(u_); c_ = Vector((x_, -.052, z_)); i0 = len(k.v); k.v += [tuple(c_ + u_ * s_ * a + w_ * s_ * b_) for a, b_ in ((-1, -.7), (1, -.6), (.8, .8), (-.7, 1))]; k.f.append((i0, i0 + 1, i0 + 2, i0 + 3)); k.m.append('mica')
k.build('Mica glints', MACRO)
# ================================================================== the core up close (its own scale: radius 1)
LE = CL_ / RC; SC = 1 / RC; ce = core_mesh('Core, close up', CORE_E, 1.0, LE, 3000, 400, 1.85, 'silt fine', .020); k = Mesh(); k.lathe([(RT * SC, -.12 * SC * .3), (RT * SC, LE + .5)], 96, 'tube close'); k.build('Clear tube, close up', CORE_E, shade=True); k = Mesh(); k.lathe([(1.0, LE), (.001, LE + .02)], 64, 'mud', (0, 0, 0), S('#4A382A')); k.lathe([(.001, 0), (1.0, .0)], 64, 'mud', (0, 0, 0), S('#33271E')); k.build('Core ends', CORE_E)
m, g, b, o = node_mat('Teal backdrop'); z_ = g.sep(g.n('ShaderNodeTexCoord').outputs['Object'])[2]; rp = g.n('ShaderNodeValToRGB'); g.L.new(g.m('DIVIDE', g.m('ADD', z_, 30.0), 60.0), rp.inputs[0]); el = rp.color_ramp.elements; el[0].position, el[0].color = .10, (*S('#04100F'), 1); el[1].position, el[1].color = 1.0, (*S('#0C2B2B'), 1)
for p, h in ((.28, '#092524'), (.42, '#113C39'), (.50, '#1F5953'), (.56, '#1B4C48'), (.64, '#143C39'), (.78, '#1A4643')): q_ = el.new(p); q_.color = (*S(h), 1)
em = g.n('ShaderNodeEmission'); g.L.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = .9; g.L.new(em.outputs[0], o.inputs['Surface']); M['teal'] = m; k = Mesh(); k.v += [(-60, 30, -30), (60, 30, -30), (60, 30, 30), (-60, 30, 30)]; k.f.append((0, 1, 2, 3)); k.m.append('teal'); bd = k.build('Teal backdrop', CORE_E); bd.location = (0, 0, 9.5)
RQ = []                                                          # two kinds of rain on the words "kam" and "zyada"
for f0, f1, n_, s0, s1, front in ((1474, 1512, 230, .8, 1.1, 0), (1513, 1541, 3000, .9, 1.5, .10)):      # the shower is slanted, and a few drops fall in front of the core
    for i in range(n_):
        y_ = q.uniform(-2.3, -1.5) if q.random() < front else 1.2 + 5.2 * q.random() ** 1.4; x_ = q.uniform(-1, 1) * (2.6 + .25 * max(0, y_)) - .9; t = q.uniform(f0, f1); RQ.append(dict(p=(x_, y_, 16), v=(1.55, 0, -17), t0=t - 12, life=1.05, end=min(t + 20, f1 + 4), size=q.uniform(s0, s1), pick=q.randrange(3), rot=(0, -.091, 0)))
fly('Two rains', CORE_E, flying('Shower falls', SHORT), RQ)

# ================================================================== light, sky, haze (the soft lamps never show in water or glass: a white square on a ripple)
def light(name, sc_, kind, at, to, power, size, colour, angle=None):
    l = bpy.data.lights.new(name, kind); l.energy = power; l.color = srgb(colour); o_ = bpy.data.objects.new(name, l); sc_.collection.objects.link(o_); o_.location = at; o_.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = size if isinstance(size, tuple) else (size, size)
    if kind == 'SUN': l.angle = math.radians(angle)
    return o_
A.world = sky('Storm light', '#D9C49A', '#4C6F6C', '#173A3D', '#FFC777', (-.30, 1, .20), 14, 1.5, .80, .95); sunA = light('Low sun through the clouds', A, 'SUN', (-9, 26, 15), (0, 0, 0), 5.2, 0, '#FFD9A0', 3); light('Soft front light', A, 'AREA', (-7, -15, 11), (0, 2, -1), 4200, 12, '#D9EBE2').visible_glossy = False
# the same sun for the water, but its mirror image is a hundred times weaker: soft glints on the rings, no burnt white spots (light linking)
def linked(name, state): c = bpy.data.collections.new(name); c.objects.link(wat); c.collection_objects[0].light_linking.link_state = state; return c
sunA.light_linking.receiver_collection = linked('All but the water', 'EXCLUDE'); ONLY_WATER = linked('Only the water', 'INCLUDE')
for n_, e_, gl_ in (('Low sun on the water, no mirror image', 5.15, False), ('Low sun on the water, its glints', .05, True)): o_ = light(n_, A, 'SUN', (-9, 26, 15), (0, 0, 0), e_, 0, '#FFD9A0', 3); o_.visible_glossy = gl_; o_.light_linking.receiver_collection = ONLY_WATER
B.world = sky('Dusty afternoon', '#F0D3A0', '#A9B79F', '#3E6C6A', '#FFE0A8', (.55, 1, .34), 10, .8, .30, .85); light('Afternoon sun', B, 'SUN', (-11, -10, 13), (0, 0, 0), 4.2, 0, '#FFDDAA', 2.2); light('Soft front light', B, 'AREA', (6, -17, 7), (0, 1, -2), 1700, 14, '#E4EDE2').visible_glossy = False
D.world = sky('Quiet morning', '#BFD0BE', '#4F7D79', '#1B4A4C', '#F6E2B8', (.35, 1, .16), 12, .7, .45, .85); light('First sun', D, 'SUN', (12, 14, 10), (0, 0, 0), 3.6, 0, '#FFE3B5', 3); light('Soft front light', D, 'AREA', (-6, -14, 8), (0, 0, -1), 2500, 11, '#DDEFE8').visible_glossy = False; light('Edge light on the tube', D, 'AREA', (3.4, 2.4, 3.6), (0, 0, 2.6), 190, 2.2, '#BFF3EA')
haze_keys([(645, 824, '#8DA596', 17, 84, .88), (865, 1080, '#D6C39C', 22, 95, .80), (1177, 1306, '#93B3A8', 14, 66, .90)])
Cs.world = sky('Dark', '#0A1A1A', '#0A1A1A', '#0A1A1A', '#0A1A1A', (0, 1, 0), 9, 0, 0, .30, '#0A1A1A'); swp = light('Light that finds the layers', Cs, 'AREA', (-1.3, -.30, -1.5), (.2, -.03, -2.6), 1, (.20, .9), '#FFE2BC'); fl = light('Teal fill', Cs, 'AREA', (1.2, -1.7, -3.3), (.2, 0, -2.6), 1, 1.8, '#8CCBC4'); fl.visible_glossy = False
for f, p in ((1066, 44), (1076, 26), (1090, 15), (1160, 13)): fl.data.energy = p; fl.data.keyframe_insert('energy', frame=f)
for f, x_, z_, p in ((1066, -.95, -1.75, 26), (1078, -.85, -1.72, 24), (1092, -.45, -1.70, 22), (1112, .08, -1.70, 21), (1136, .62, -1.76, 21), (1160, .98, -1.90, 20)):
    swp.location = (x_, -.34, z_); swp.rotation_euler = (Vector((.2 + .2 * x_, -.02, -2.62)) - Vector(swp.location)).to_track_quat('-Z', 'Y').to_euler(); swp.data.energy = p; swp.keyframe_insert('location', frame=f); swp.keyframe_insert('rotation_euler', frame=f); swp.data.keyframe_insert('energy', frame=f)
for o_ in (light('Warm key', E, 'AREA', (-8, -5.5, 12), (0, 0, 10), 3300, (3, 24), '#FFE6C2'), light('Teal rim', E, 'AREA', (6.5, 3.5, 10), (0, 0, 9), 1700, (2.5, 18), '#8FE3D8'), light('Low fill', E, 'AREA', (2, -14, 9), (0, 0, 9), 620, 12, '#D3E8E0')): o_.visible_glossy = False      # no lamp shapes on the glass
E.world = sky('Dark room', '#15403F', '#0D2A2A', '#081A1A', '#15403F', (0, 1, 0), 9, 0, 0, .5, '#050F0F')

# ================================================================== cameras
W = lambda width, h: width / (2 * math.tan(math.radians(h) / 2))   # distance for a frame of this width
a0 = aim((*P0, 0), 686, 1339, 6.8, 3, 1.0, 28); camera('Camera A', A, RAIN, [(645, tuple(a0), 6.8, 3, 1.0, 28, None), (684, tuple(a0 + Vector((-.25, -.5, .0))), 7.9, 1, 3.2, 28, 7.6), (738, (.0, 2.9, .95), 17.5, -3, 17.5, 28, 18), (790, (.0, 3.1, 1.0), W(12.0, 28), -5, 25.0, 28, 25), (824, (.0, 3.1, .95), W(12.4, 28), -6, 26.0, 28, 25.6)], .55)
Bk_ = [(865, (1.95, 1.2, 1.35), W(14.6, 28), 5, 17.5, 28, None), (940, (1.65, 1.1, 1.05), W(13.9, 28), 2, 16.0, 28, None), (1008, (.85, .9, .55), W(11.6, 28), -1, 13.5, 28, None), (1044, (.45, .8, .30), W(10.7, 28), -3, 12.0, 28, None), (1053, (.40, .5, -.35), W(9.2, 28), -3, 10.0, 28, None), (1068, (.30, .0, -2.45), W(1.35, 28), -3, 3, 28, None), (1080, (.22, -.03, -2.62), W(.80, 28), -5, 1, 28, None)]
camera('Camera B', B, DIG, Bk_, .6); camera('Camera C', Cs, MACRO, Bk_[-3:] + [(1120, (.20, -.03, -2.52), W(.60, 28), -12, 3, 28, None), (1160, (.24, -.03, -2.36), W(.52, 28), -18, 5, 28, None)], .8)
TL = CL_ + .20; wD = 1080 * TL / 1343; dc = lambda f: zb(f) + TL / 2 - .045
camera('Camera D', D, CORE_D, [(1170, (.0, .2, -1.35), W(6.6, 24), -9, 9.5, 24, None), (1177, (.0, .2, -1.38), W(6.5, 24), -9, 9.0, 24, None), (1224, (.0, .0, -2.0), W(5.2, 24), -4, 6.5, 24, None), (1238, (.0, .0, -1.7), W(4.9, 24), -3, 6.0, 24, None), (1296, (0, 0, dc(1296) - 56.5 / 1080 * wD), W(wD, 24), 0, 1.5, 24, None), (1306, (0, 0, dc(1306) - 56.5 / 1080 * wD), W(wD, 24), 0, 1.5, 24, None)], .40)
wE = 1080 * TL * SC / 1343; zE = (TL / 2 - .045) * SC; cE = lambda z, w, px, az, el: tuple(aim((0, 0, z), px, 960, W(w, 24), az, el, 24))
camera('Camera E', E, CORE_E, [(1347, tuple(aim((0, 0, zE), 540, 903.5, W(wE, 24), 0, .5, 24)), W(wE, 24), 0, .5, 24, None), (1354, tuple(aim((0, 0, zE), 540, 903.5, W(wE * .985, 24), 0, .5, 24)), W(wE * .985, 24), 0, .5, 24, None), (1384, cE(14.7, 3.7, 650, -14, 5), W(3.7, 24), -14, 5, 24, W(3.7, 24) - .95), (1474, cE(6.3, 3.3, 660, -20, 3), W(3.3, 24), -20, 3, 24, W(3.3, 24) - .95), (1536, cE(4.9, 3.1, 665, -23, 2), W(3.1, 24), -23, 2, 24, W(3.1, 24) - .95)], .9)

# ================================================================== numbers for the drawn parts, render settings, save
an = {'B': {}, 'D': {}, 'E': {}, 'A': {'ring': pixel('Camera A', 645, (*P0, 0))}}; ox = np.linspace(-3.55, 3.70, 40); oz = bed(rr(ox, 0 * ox))
for f in range(727, 825): an['A'][f] = {f's{i}': [pixel('Camera A', f, (float(P_[j][0]), float(P_[j][1]), float(ground(P_[j][0], P_[j][1])) + .05)) for j in np.linspace(0, len(P_) - 1, 9).astype(int)] for i, P_ in enumerate(STREAM)}
for f in range(865, 1064): an['B'][f] = {'old': [pixel('Camera B', f, (x_, -.04, z_)) for x_, z_ in zip(ox.tolist(), oz.tolist())], 'new': pixel('Camera B', f, (.2, -.04, -DEEP - .645)), 'was': pixel('Camera B', f, (.2, -.04, -DEEP)), 'left': pixel('Camera B', f, (float(PX[-1][24]), 0, float(base[-1][24] + hgt[-1][24]))), 'right': pixel('Camera B', f, (float(PX[0][24]), 0, float(base[0][24] + hgt[0][24])))}
for f in range(1177, 1307): z = zb(f); an['D'][f] = {'top': pixel('Camera D', f, (0, 0, z + CL_)), 'bottom': pixel('Camera D', f, (0, 0, z)), 'bed': pixel('Camera D', f, (0, 0, SB))}
for f in range(1347, 1537): an['E'][f] = {'top': pixel('Camera E', f, (0, -1, LE)), 'bottom': pixel('Camera E', f, (0, -1, 0)), 'left': pixel('Camera E', f, (-1, 0, 8))}
json.dump(an, open('model_anchors.json', 'w')); print('ring', an['A']['ring'], '| D end', an['D'][1300], '| E start', an['E'][1347])
for s_ in (A, B, Cs, D, E):
    s_.render.engine = 'CYCLES'; cy = s_.cycles; cy.samples = 96; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 10; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 8; cy.transparent_max_bounces = 14; cy.volume_bounces = 0; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02
    s_.render.resolution_x, s_.render.resolution_y = 1080, 1920; s_.render.use_persistent_data = True; s_.render.motion_blur_shutter = .42; s_.render.filepath = '//frames/'; s_.view_settings.view_transform = 'AgX'; s_.view_settings.look = 'AgX - Medium High Contrast'; s_.frame_set(s_.frame_start)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('sherla.blend'), compress=True); print('SAVED', round(os.path.getsize('sherla.blend') / 1e6, 1), 'MB', len(bpy.data.objects), 'objects')
