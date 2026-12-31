"""Parts shared by every scene of this reel: trees that can bloom, houses with windows, cars, exact cameras, lights. Blender 5.x, original geometry."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, kit
from lib import Mesh, mat, M, srgb, lerp, clamp, smooth, leaf, SHAPE, TAU
from kit import NG, S, basis, CAMS, CAMF, mesh_from, modifier
SHAPE['spray'] = [(0, .05), (.25, .30), (.6, .36), (.88, .20), (1, 0)]; SHAPE['drop'] = [(0, .10), (.3, .22), (.7, .17), (1, .02)]

def node_mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; g = NG.__new__(NG); g.t, g.N, g.L = nt, nt.nodes, nt.links; return m, g, nt.nodes['Principled BSDF'], nt.nodes['Material Output']
def sattr(g, name, kind='GEOMETRY'): a = g.n('ShaderNodeAttribute'); a.attribute_name = name; a.attribute_type = kind; return a.outputs
def mix(g, f, a, b, blend='MIX'): x = g.n('ShaderNodeMix', data_type='RGBA', blend_type=blend); g.put(x.inputs[0], f); g.put(x.inputs[6], a if isinstance(a, bpy.types.NodeSocket) else (*a, 1)); g.put(x.inputs[7], b if isinstance(b, bpy.types.NodeSocket) else (*b, 1)); return x.outputs[2]
def leaf_material(name='Leaf', gold='#F7CC05', translucent=.30, rough=.55):   # Col = green; where fl = 1 it turns gold with the instance attribute "gold" (0..1)
    m, g, b, o = node_mat(name); c = sattr(g, 'Col')[0]; fl = sattr(g, 'fl')[2]; gd = sattr(g, 'gold', 'INSTANCER')[2]; r = g.n('ShaderNodeObjectInfo').outputs['Random']; lum = g.n('ShaderNodeRGBToBW'); g.L.new(c, lum.inputs[0])
    gcol = g.v('SCALE', tuple(srgb(gold)), g.m('ADD', .80, g.m('MULTIPLY', lum.outputs[0], 1.6))); k = mix(g, g.m('MULTIPLY', fl, gd), c, gcol); k = g.v('SCALE', k, g.m('ADD', .84, g.m('MULTIPLY', r, .32)))
    h = g.n('ShaderNodeHueSaturation', {'Color': k}); g.put(h.inputs['Hue'], g.m('ADD', .488, g.m('MULTIPLY', g.m('FRACT', g.m('MULTIPLY', r, 7.13)), .024))); k = h.outputs[0]; g.L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    t = g.n('ShaderNodeBsdfTranslucent', {'Color': k}); x = g.n('ShaderNodeMixShader', {0: translucent}); g.L.new(b.outputs[0], x.inputs[1]); g.L.new(t.outputs[0], x.inputs[2]); g.L.new(x.outputs[0], o.inputs['Surface']); return m
def wall_material(name, bay, glass='#1B2E36'):                   # win = (bay number along the wall, floor number, bays on this wall); Col = the wall
    m, g, b, o = node_mat(name); u, v, n = g.sep(sattr(g, 'win')[1]); c = sattr(g, 'Col')[0]; fu, fv = g.m('FRACT', u), g.m('FRACT', v); w0, w1, h0, h1 = bay
    def inside(e): return g.m('MULTIPLY', g.m('MULTIPLY', g.m('GREATER_THAN', fu, w0 - e), g.m('LESS_THAN', fu, w1 + e)), g.m('MULTIPLY', g.m('GREATER_THAN', fv, h0 - e), g.m('LESS_THAN', fv, h1 + e)))
    cell = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.xyz(g.m('FLOOR', u), g.m('FLOOR', v), g.sep(sattr(g, 'cen')[1])[0])}, noise_dimensions='3D').outputs[0]; real = g.m('GREATER_THAN', n, .5); some = g.m('MULTIPLY', real, g.m('LESS_THAN', cell, .86)); gl, fr = g.m('MULTIPLY', inside(0.0), some), g.m('MULTIPLY', inside(.035), some)
    bar = g.m('MULTIPLY', gl, g.m('LESS_THAN', g.m('ABSOLUTE', g.m('SUBTRACT', fu, (w0 + w1) / 2)), .018)); t = g.n('ShaderNodeTexNoise', {'Vector': g.n('ShaderNodeTexCoord').outputs['Object'], 'Scale': 1.1, 'Detail': 5.0}); c = g.v('SCALE', c, g.m('ADD', .84, g.m('MULTIPLY', t.outputs[0], .30)))
    k = mix(g, fr, c, S('#E9E2D2')); gc = mix(g, g.m('MULTIPLY', cell, 1.1), S(glass), S('#5B6D6C')); gmask = g.m('SUBTRACT', gl, bar); k = mix(g, gmask, k, gc); g.L.new(k, b.inputs['Base Color']); g.L.new(g.m('SUBTRACT', .82, g.m('MULTIPLY', gmask, .70)), b.inputs['Roughness']); return m
def hazed(m): return kit.hazed(m)

# ------------------------------------------------------------------ trees: one mesh each, so that tens of thousands can stand in a scene
def leafcloud(k, blobs, n, size, q, base, tip, flower=0.0, hang=0.0, kind='spray'):
    A = sum(r * r for _, r in blobs); fl = []
    for c, r in blobs:
        for i in range(max(3, int(n * r * r / A))):
            h = q.uniform(-.55, 1); a = q.uniform(0, TAU); s = math.sqrt(max(0, 1 - h * h)); d = Vector((s * math.cos(a), s * math.sin(a), h)); p = c + Vector((d.x, d.y, d.z * .84)) * r * q.uniform(.80, 1.08); j = q.uniform(.75, 1.25) * (.70 + .42 * clamp((p.z - c.z) / r * .5 + .5)); f = q.random() < flower
            if f and q.random() < hang: dr = Vector((q.gauss(0, .16), q.gauss(0, .16), -1)); nn = Vector((d.x, d.y, .05)); L = size * q.uniform(1.0, 1.7); kd = 'drop'
            else: dr = (Vector((0, 0, 1)).cross(d) * q.uniform(-1, 1) + Vector((q.gauss(0, .4), q.gauss(0, .4), -.35))); nn = d + Vector((q.gauss(0, .28), q.gauss(0, .28), .25)); L = size * q.uniform(.75, 1.25); kd = kind
            if dr.length < 1e-3: continue
            m0 = len(k.v); leaf(k, p - dr.normalized() * L * .45, dr, nn.normalized(), L, kd, [x * j for x in base], [x * j for x in tip], .22, .22); fl += [1.0 if f else 0.0] * (len(k.v) - m0)
    return fl
def tree_mesh(name, c, seed, H, R, n, size, base, tip, flower=0.0, hang=0.0, blobs=7, flat=.8, trunk=.36, bark='#6A5139', core=True):
    q = random.Random(seed); k = Mesh(); zc = H * trunk + R * .62; BL = [(Vector((0, 0, zc + R * .22)), R * .62)]
    for i in range(blobs): a = TAU * i / blobs + q.uniform(-.35, .35); u = q.uniform(.45, .66); BL.append((Vector((math.cos(a) * R * u, math.sin(a) * R * u, zc + R * q.uniform(-.24, .30) * flat)), R * q.uniform(.36, .52)))
    b0 = S(bark); top = Vector((q.uniform(-.06, .06) * H, q.uniform(-.06, .06) * H, H * trunk)); k.tube([Vector((0, 0, -.2)), Vector((0, 0, .1)), top * .5 + Vector((0, 0, 0)), top], [H * .034, H * .026, H * .021, H * .018], 8, 'bark', b0)
    for c_, r in BL[1:]: k.tube([top, top.lerp(c_, .55) + Vector((0, 0, -.03 * H)), c_], [H * .012, H * .008, H * .004], 5, 'bark', b0)
    nt = len(k.v)                                                # wood ends here: only leaves and the dense inside can turn gold
    if core:
        for c_, r in BL: k.ball(tuple(c_), r * .80, 'leaf', 10, 6, [x * .42 for x in base], (1, 1, .84))
    n0 = len(k.v); fl = [.9 if flower > .5 and q_ >= nt else 0.0 for q_ in range(n0)] + leafcloud(k, BL, n, size, q, base, tip, flower, hang); o = k.build(name, c); a = o.data.attributes.new('fl', 'FLOAT', 'POINT'); a.data.foreach_set('value', fl); return o
def car_mesh(name, c, colour):                                   # a small plain car, front towards +x, in metres
    k = Mesh(); col = S(colour); dk, gl = S('#1D2226'), S('#22323A')
    def loft(sec, m, cc): i = len(k.v); k.v += [p for s in sec for p in s]; n = len(sec[0]); k.c += [tuple(cc)] * (len(sec) * n); [(k.f.append((i + a * n + b, i + a * n + (b + 1) % n, i + (a + 1) * n + (b + 1) % n, i + (a + 1) * n + b)), k.m.append(m)) for a in range(len(sec) - 1) for b in range(n)]; k.f += [tuple(range(i, i + n))[::-1], tuple(range(i + (len(sec) - 1) * n, i + len(sec) * n))]; k.m += [m] * 2
    R_ = lambda x, w, z0, z1, e=.16: [(x, -w + e, z0), (x, w - e, z0), (x, w, z0 + e), (x, w, z1 - e), (x, w - e, z1), (x, -w + e, z1), (x, -w, z1 - e), (x, -w, z0 + e)]
    loft([R_(-2.05, .74, .40, .84), R_(-1.9, .84, .28, .92), R_(-1.0, .87, .26, .95), R_(.9, .87, .26, .92), R_(1.75, .82, .28, .80), R_(2.02, .70, .40, .70)], 'car', col); loft([R_(-1.72, .62, .88, .96, .03), R_(-1.30, .70, .88, 1.44, .10), R_(.10, .70, .88, 1.46, .10), R_(1.02, .66, .88, .94, .03)], 'glass', gl); k.box((-1.22, -.62, 1.42), (.04, .62, 1.485), 'car', col)
    for x in (-1.25, 1.25):
        for s in (-1, 1): k.tube([Vector((x, s * .70, .32)), Vector((x, s * .90, .32))], [.33, .33], 14, 'tyre', dk)
    for s in (-1, 1): k.box((1.9, s * .62 - .14, .56), (2.03, s * .62 + .14, .70), 'lamp', S('#FFF3D0')); k.box((-2.07, s * .62 - .13, .60), (-1.98, s * .62 + .13, .76), 'tail', S('#B3261A'))
    return k.build(name, c)

def shrub_mesh(name, c, seed, n, base, tip, flower=0.0):
    q = random.Random(seed); k = Mesh(); BL = [(Vector((q.gauss(0, .3), q.gauss(0, .3), .42)), q.uniform(.45, .62)) for _ in range(3)]
    for c_, r in BL: k.ball(tuple(c_), r * .82, 'leaf', 8, 5, [x * .42 for x in base])
    fl = [0.0] * len(k.v) + leafcloud(k, BL, n, .34, q, base, tip, flower); o = k.build(name, c); a = o.data.attributes.new('fl', 'FLOAT', 'POINT'); a.data.foreach_set('value', fl); return o

# ------------------------------------------------------------------ cameras baked from a function: f -> (target, distance, azimuth, elevation, horizontal angle, focus)
def bake(name, scene, c, fn, f0, f1, fstop=None, clip=(.05, 6000)):
    cd = bpy.data.cameras.new(name); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_start, cd.clip_end = clip; o = bpy.data.objects.new(name, cd); c.objects.link(o); o.rotation_mode = 'QUATERNION'; last = None
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    for f in range(f0, f1 + 1):
        T, D, az, el, h, fo = fn(f); T = Vector(T); r, u, b = basis(az, el); o.location = T + b * D; q = Matrix((r, u, b)).transposed().to_quaternion()
        if last and last.dot(q) < 0: q.negate()
        CAMF[name, f] = (T + b * D, r, u, b, 540 / math.tan(math.radians(h) / 2)); last = q.copy(); o.rotation_quaternion = q; cd.lens = 18 / math.tan(math.radians(h) / 2); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
        if fstop: cd.dof.focus_distance = fo or D; cd.dof.keyframe_insert('focus_distance', frame=f)
    scene.camera = o; CAMS[name] = (o, f0, f1); return o
def light(name, sc, kind, at, to, power, size=1, colour='#FFFFFF', angle=1.0, glossy=True):
    l = bpy.data.lights.new(name, kind); l.energy = power; l.color = srgb(colour); o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = glossy
    if kind == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = size if isinstance(size, tuple) else (size, size)
    if kind == 'SUN': l.angle = math.radians(angle)
    return o
def vattr(o, name, V): a = o.data.attributes.new(name, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(V, np.float32).ravel())
def finish(scenes, blend, samples=96, view='Khronos PBR Neutral', look='None', exposure=0.0, clear=8, shutter=.18):     # clear: how many see-through sheets may stand one behind the other before the picture turns black there
    import os
    for s in scenes:
        s.render.engine = 'CYCLES'; cy = s.cycles; cy.samples = samples; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = clear; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02
        s.render.resolution_x, s.render.resolution_y = 1080, 1920; s.render.use_persistent_data = True; s.render.motion_blur_shutter = shutter; s.view_settings.view_transform = view; s.view_settings.look = look; s.view_settings.exposure = exposure; s.frame_set(s.frame_start)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend), compress=True); print('SAVED', blend, round(os.path.getsize(blend) / 1e6, 1), 'MB', len(bpy.data.objects), 'objects')
