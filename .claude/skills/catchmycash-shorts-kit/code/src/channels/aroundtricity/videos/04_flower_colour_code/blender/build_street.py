"""Chandigarh ka flower colour code: the miniature market street (Blender 5.x, original geometry, no downloaded assets).

  python build_street.py -- street.blend                      (bpy module)      or
  blender -b --python build_street.py -- street.blend         (Blender itself)

One modular street (concrete arcade, shops, pavements, road, one cycle) is built once and shown twice, 300 m apart:
  street 16 (x = 0)    Amaltas, Cassia fistula: open vase of thin irregular branches, long hanging yellow bunches, buds at the tips
  street 27 (x = 300)  Pink Cassia, Cassia javanica: wide spreading crown, feathery leaves, pink clusters sitting along the branches
Shapes were studied on the owner's reference photographs 04, 05 and 06; no photograph is used as a texture.
It is an ILLUSTRATION of the planting idea, not a survey of a real street.

Scene frame = reel frame (30 fps): 270-389 the Sector 16 model · 600-840 the comparison (cameras 16 and 27, one panel each; 840 is held) ·
1110-1169 the flowers fade. render.py renders the shots.
"""
import bpy, math, random, sys, os
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'street.blend'
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Poppins-Bold.ttf')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps, sc.frame_start, sc.frame_end = 30, 0, 1349
R = random.Random(16)
smooth = lambda u: (lambda x: x * x * x * (x * (x * 6 - 15) + 10))(min(1, max(0, u)))
lerp = lambda a, b, u: a + (b - a) * u
col = {}
def coll(name, parent=None, hide=False):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c); col[name] = c
    return c
LIB = coll('LIBRARY (instanced, not rendered)'); ARCH = coll('ARCADE', LIB); FL = coll('FLOWERS', LIB)
S16, S27, STUDIO = coll('STREET 16 Amaltas'), coll('STREET 27 Pink Cassia'), coll('STUDIO')
OFF = {'16': Vector((0, 0, 0)), '27': Vector((300, 0, 0))}

# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.8, noise=0.0, nscale=3.0, bump=0.0, metal=0.0, translucent=0.0, attr=False, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Base Color'].default_value = (*rgb, 1); m.diffuse_color = (*rgb, 1)
    out = N['Material Output']; colour = None
    if attr:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; colour = a.outputs['Color']
    if noise:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = nscale; t.inputs['Detail'].default_value = 4
        g = N.new('ShaderNodeTexCoord'); L.new(g.outputs['Object'], t.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - noise; mr.inputs['To Max'].default_value = 1 + noise * 0.6
        L.new(t.outputs['Fac'], mr.inputs['Value'])
        mx = N.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; mx.inputs[0].default_value = rgb
        L.new(mr.outputs['Result'], mx.inputs['Scale']); colour = mx.outputs[0]
        if bump:
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.03
            L.new(t.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    if colour: L.new(colour, b.inputs['Base Color'])
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    if translucent:
        tr = N.new('ShaderNodeBsdfTranslucent'); mixs = N.new('ShaderNodeMixShader'); mixs.inputs[0].default_value = translucent
        if colour: L.new(colour, tr.inputs['Color'])
        else: tr.inputs['Color'].default_value = (*rgb, 1)
        L.new(b.outputs[0], mixs.inputs[1]); L.new(tr.outputs[0], mixs.inputs[2]); L.new(mixs.outputs[0], out.inputs['Surface'])
    return m
M = {
    'cream': mat('Concrete cream', (0.78, 0.70, 0.58), 0.85, 0.10, 1.4, 0.25),
    'slab': mat('Concrete light', (0.84, 0.78, 0.68), 0.85, 0.08, 2.0, 0.2),
    'grey': mat('Concrete grey', (0.50, 0.47, 0.42), 0.9, 0.12, 2.0, 0.3),
    'brick': mat('Brick', (0.46, 0.19, 0.11), 0.9),
    'glass': mat('Shop glass', (0.045, 0.06, 0.07), 0.12),
    'warm': mat('Shop inside', (0.85, 0.52, 0.24), 0.8, emit=0.55),
    'shut': mat('Shutter', (0.34, 0.38, 0.40), 0.55, metal=0.25),
    'char': mat('Charcoal metal', (0.045, 0.05, 0.055), 0.45, metal=0.3),
    'road': mat('Asphalt', (0.115, 0.115, 0.12), 0.95, 0.18, 6.0, 0.35),
    'line': mat('Road paint', (0.80, 0.77, 0.70), 0.7),
    'pave': mat('Pavement', (0.60, 0.53, 0.44), 0.9),
    'soil': mat('Soil', (0.16, 0.10, 0.06), 1.0, 0.25, 8.0, 0.5),
    'base': mat('Model base', (0.30, 0.19, 0.11), 0.5, 0.15, 1.2),
    'studio': mat('Studio floor', (0.82, 0.74, 0.62), 0.95),
    'barkA': mat('Bark Amaltas', (0.20, 0.135, 0.09), 0.95, 0.3, 5.0, 0.6),
    'barkP': mat('Bark Pink Cassia', (0.27, 0.225, 0.18), 0.95, 0.3, 5.0, 0.6),
    'leaf': mat('Leaves', (0.1, 0.3, 0.05), 0.55, translucent=0.35, attr=True),
    'petal': mat('Petals', (1, 0.7, 0.05), 0.6, translucent=0.38, attr=True),
    'figure': mat('Scale figure', (0.88, 0.84, 0.78), 0.7),
    'plate': mat('Sign plate', (0.90, 0.86, 0.78), 0.45),
    'digit': mat('Sign digits', (0.035, 0.04, 0.045), 0.5),
}
def brickify(m, a, b, mortar, scale):
    nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexBrick'); g = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    t.inputs['Color1'].default_value, t.inputs['Color2'].default_value, t.inputs['Mortar'].default_value = (*a, 1), (*b, 1), (*mortar, 1)
    t.inputs['Scale'].default_value = scale; t.inputs['Mortar Size'].default_value = 0.012
    nt.links.new(g.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
    nt.links.new(t.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); return mp
brickify(M['brick'], (0.50, 0.20, 0.115), (0.40, 0.155, 0.09), (0.55, 0.44, 0.34), 2.2).inputs['Rotation'].default_value[0] = math.pi / 2
brickify(M['pave'], (0.62, 0.55, 0.46), (0.54, 0.475, 0.40), (0.40, 0.35, 0.29), 0.95)

# ------------------------------------------------------------------ mesh helpers
class Mesh:
    def __init__(s): s.v, s.f, s.m, s.c = [], [], [], []
    def box(s, a, b, m, c=None):
        i = len(s.v); x0, y0, z0 = a; x1, y1, z1 = b
        s.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.f.append(tuple(i + k for k in q)); s.m.append(m)
    def tube(s, P, rad, sides, m):
        n0 = None; t0 = None
        for k, p in enumerate(P):
            t = ((P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized() or Vector((0, 0, 1)))
            if n0 is None: n0 = t.orthogonal().normalized()
            else: n0 = (n0 - t * n0.dot(t)).normalized()
            b = t.cross(n0); i = len(s.v)
            for j in range(sides):
                a = 2 * math.pi * j / sides; s.v.append(tuple(p + (n0 * math.cos(a) + b * math.sin(a)) * rad[k]))
            if k:
                for j in range(sides): s.f.append((i - sides + j, i - sides + (j + 1) % sides, i + (j + 1) % sides, i + j)); s.m.append(m)
    def ball(s, c, r, m, seg=8, ring=5, colour=None, sq=(1, 1, 1)):
        i = len(s.v)
        for a in range(ring + 1):
            for b in range(seg):
                th, ph = math.pi * a / ring, 2 * math.pi * b / seg
                s.v.append((c[0] + r * sq[0] * math.sin(th) * math.cos(ph), c[1] + r * sq[1] * math.sin(th) * math.sin(ph), c[2] + r * sq[2] * math.cos(th)))
                if colour: s.c.append(colour)
        for a in range(ring):
            for b in range(seg): s.f.append((i + a * seg + b, i + (a + 1) * seg + b, i + (a + 1) * seg + (b + 1) % seg, i + a * seg + (b + 1) % seg)); s.m.append(m)
    def build(s, name, c, mats, bevel=0.0, shade=False):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); names = list(dict.fromkeys(s.m))
        for n in names: me.materials.append(M[n])
        me.polygons.foreach_set('material_index', [names.index(m) for m in s.m])
        if s.c:
            at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', [x for q in s.c for x in (*q, 1)])
        if shade: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.update(); o = bpy.data.objects.new(name, me); c.objects.link(o)
        if bevel:
            b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
        return o

# ------------------------------------------------------------------ the street (1 unit = 1 m)
HALF, BAY, NB = 18.9, 4.2, 9
g = Mesh()                                                                     # ground
g.box((-HALF - 2.6, -8.6, -0.9), (HALF + 2.6, 17.4, -0.12), 'base')
g.box((-HALF - 2.4, -8.4, -0.12), (HALF + 2.4, 17.2, 0.0), 'grey')
g.box((-HALF - 2.4, -4.0, 0.0), (HALF + 2.4, 4.0, 0.03), 'road')
for y0, y1 in ((4.0, 17.2), (-8.4, -4.0)):
    g.box((-HALF - 2.4, y0, 0.0), (HALF + 2.4, y1, 0.16), 'pave')
for y in (4.0, -4.0): g.box((-HALF - 2.4, y - 0.13, 0.0), (HALF + 2.4, y + 0.13, 0.2), 'slab')
x = -HALF - 1.4
while x < HALF + 1.4: g.box((x, -0.08, 0.03), (x + 1.6, 0.08, 0.036), 'line'); x += 3.4
for k in range(6): g.box((HALF - 3.6 + 0 * k, -3.5 + k * 1.2, 0.03), (HALF - 1.0, -2.9 + k * 1.2, 0.037), 'line')
g.build('Ground', ARCH, M, 0.025)

b = Mesh()                                                                     # the concrete arcade with shops
Y = 7.4
b.box((-HALF, 9.8, 0.16), (HALF, 15.8, 0.3), 'grey')
for i in range(NB + 1):
    x = -HALF + i * BAY
    b.box((x - 0.22, Y, 0.16), (x + 0.22, Y + 0.5, 3.35), 'cream')             # columns
    b.box((x - 0.12, 9.7, 0.16), (x + 0.12, 15.8, 6.7), 'cream')               # party walls
    b.box((x - 0.12, 8.0, 3.6), (x + 0.12, 9.7, 6.7), 'cream')                 # fins between the upper rooms
b.box((-HALF - 0.3, 15.7, 0.16), (HALF + 0.3, 15.95, 6.7), 'cream')
b.box((-HALF - 0.45, Y - 0.35, 3.35), (HALF + 0.45, 15.95, 3.65), 'slab')      # first floor slab over the walkway
b.box((-HALF - 0.45, Y - 0.35, 3.65), (HALF + 0.45, Y - 0.2, 4.25), 'cream')   # balcony edge
b.box((-HALF - 0.45, 8.3, 6.7), (HALF + 0.45, 15.95, 6.95), 'slab')            # roof, with a gap behind the centre parapet for the plate
for x0, x1 in ((-HALF - 0.45, -2.3), (2.3, HALF + 0.45)): b.box((x0, Y - 0.05, 6.7), (x1, 8.35, 6.95), 'slab')
b.box((-HALF - 0.45, Y - 0.05, 6.95), (HALF + 0.45, Y + 0.13, 7.85), 'cream')  # front parapet
b.box((-HALF - 0.45, 15.8, 6.95), (HALF + 0.45, 15.95, 7.6), 'cream')
for sx in (-1, 1): b.box((min(sx * (HALF + 0.3), sx * (HALF + 0.45)), Y + 0.13, 6.95), (max(sx * (HALF + 0.3), sx * (HALF + 0.45)), 15.8, 7.6), 'cream')
q = random.Random(7)
for i in range(NB):
    a, c = -HALF + i * BAY + 0.12, -HALF + (i + 1) * BAY - 0.12
    b.box((a, Y + 0.02, 2.75), (c, Y + 0.12, 3.35), 'char' if i % 3 else 'shut')                       # blank name board (no text)
    if i in (2, 6): b.box((a, 9.75, 0.3), (c, 9.85, 2.9), 'shut'); [b.box((a, 9.70, 0.4 + k * 0.2), (c, 9.76, 0.47 + k * 0.2), 'shut') for k in range(12)]
    else:
        b.box((a, 12.6, 0.3), (c, 12.7, 3.3), 'warm')
        b.box((a, 9.78, 0.3), (a + 0.1, 9.88, 2.9), 'char'); b.box((c - 0.1, 9.78, 0.3), (c, 9.88, 2.9), 'char'); b.box((a, 9.78, 2.8), (c, 9.88, 2.9), 'char')
        b.box((a + 1.9, 9.78, 0.3), (a + 2.0, 9.88, 2.9), 'char'); b.box((a, 9.80, 0.3), (a + 1.9, 9.84, 1.0), 'char')
        for s in range(3): b.box((a + 0.3, 11.9, 0.7 + s * 0.75), (c - 0.3, 12.4, 0.78 + s * 0.75), 'char'); [b.box((a + 0.4 + k * 0.42, 11.95, 0.78 + s * 0.75), (a + 0.4 + k * 0.42 + q.uniform(0.18, 0.34), 12.3, 0.78 + s * 0.75 + q.uniform(0.2, 0.5)), q.choice(['slab', 'cream', 'shut', 'brick'])) for k in range(8)]
    if i == 4:                                                                 # centre bay: a blank slot wall, the number plate slides down behind it
        b.box((a - 0.3, Y - 0.02, 3.65), (c + 0.3, Y + 0.12, 6.95), 'cream'); b.box((a - 0.3, 8.3, 3.65), (c + 0.3, 8.45, 6.7), 'cream')
        for xx in (a - 0.3, c + 0.18): b.box((xx, Y, 3.65), (xx + 0.12, 8.45, 6.7), 'cream')
        for zz in (4.55, 5.45, 6.35): b.box((a - 0.3, Y - 0.05, zz), (c + 0.3, Y - 0.02, zz + 0.06), 'grey')
    elif i % 2:                                                                # upper floor: brick screen or window with concrete fins
        b.box((a, 8.6, 3.65), (c, 8.75, 6.7), 'brick')
        b.box((a + 1.1, 8.52, 4.5), (c - 1.1, 8.62, 6.0), 'glass'); b.box((a + 0.95, 8.35, 6.0), (c - 0.95, 8.75, 6.12), 'slab'); b.box((a + 0.95, 8.4, 4.38), (c - 0.95, 8.75, 4.5), 'slab')
    else:
        b.box((a, 9.1, 3.65), (c, 9.2, 6.7), 'glass')
        for k in range(1, 6): xx = lerp(a, c, k / 6); b.box((xx - 0.05, 8.2, 4.25), (xx + 0.05, 9.05, 6.7), 'cream')
        b.box((a, 8.2, 5.35), (c, 9.05, 5.43), 'cream')
for x, y in ((-13, 12.5), (-6.5, 13.4), (5.4, 12.8), (14, 13)):                # roof: water tanks and stair heads
    b.box((x - 0.9, y - 0.9, 6.95), (x + 0.9, y + 0.9, 7.35), 'grey')
for x in (-9.6, 10.2): b.box((x - 1.3, 11.5, 6.95), (x + 1.3, 14.4, 9.0), 'cream'); b.box((x - 1.5, 11.3, 9.0), (x + 1.5, 14.6, 9.15), 'slab')
b.build('Arcade', ARCH, M, 0.03)
t = Mesh()
for x, y in ((-13, 12.5), (-6.5, 13.4), (5.4, 12.8), (14, 13)):
    t.tube([Vector((x, y, z)) for z in (7.35, 7.4, 8.5, 8.75, 8.8)], [0.72, 0.78, 0.78, 0.45, 0.02], 20, 'char')
for x in (-17.5, 20.2):                                                        # two street lamps
    t.tube([Vector((x, -4.7, 0.1)), Vector((x, -4.7, 5.6)), Vector((x, -4.4, 6.1)), Vector((x, -3.3, 6.2))], [0.09, 0.06, 0.05, 0.05], 10, 'char')
t.build('Tanks and lamps', ARCH, M, shade=True)
f = Mesh()                                                                     # benches, planters, bollards
for x in (-4.2, 12.6):
    f.box((x - 1.0, 6.2, 0.55), (x + 1.0, 6.75, 0.66), 'slab'); f.box((x - 0.85, 6.3, 0.16), (x - 0.65, 6.65, 0.55), 'grey'); f.box((x + 0.65, 6.3, 0.16), (x + 0.85, 6.65, 0.55), 'grey')
for x in (-16.8, -8.4, 0, 8.4, 16.8): f.box((x - 0.8, 4.65, 0.12), (x + 0.8, 6.15, 0.2), 'soil'); [f.box(p, r, 'slab') for p, r in (((x - 0.92, 4.55, 0.16), (x + 0.92, 4.67, 0.27)), ((x - 0.92, 6.13, 0.16), (x + 0.92, 6.25, 0.27)), ((x - 0.92, 4.6, 0.16), (x - 0.8, 6.2, 0.27)), ((x + 0.8, 4.6, 0.16), (x + 0.92, 6.2, 0.27)))]
for i in range(9): x = -16.8 + i * 4.2 + 2.1; f.box((x - 0.1, 4.35, 0.16), (x + 0.1, 4.55, 0.85), 'char')
f.build('Street furniture', ARCH, M, 0.02)

# plain scale figures, as on an architect's model
pf = Mesh()
for x, y, rz in ((-10.6, 6.9, 0.4), (-9.8, 7.0, 2.8), (3.1, 6.6, 1.2), (7.0, 8.7, -0.6), (-3.2, 8.6, 2.0), (13.4, 6.8, 0.1), (14.1, 6.9, 3.0), (-15.0, 6.6, 1.0)):
    dx, dy = math.cos(rz) * 0.13, math.sin(rz) * 0.13
    for sd in (-1, 1): pf.tube([Vector((x + sd * dx + (0.10 * sd * -math.sin(rz)), y + sd * dy + 0.10 * sd * math.cos(rz), 0.16)), Vector((x + sd * dx * 0.7, y + sd * dy * 0.7, 0.98))], [0.055, 0.085], 8, 'figure'); pf.tube([Vector((x + sd * dx * 1.7, y + sd * dy * 1.7, 1.5)), Vector((x + sd * dx * 2.0, y + sd * dy * 2.0, 1.2)), Vector((x + sd * dx * 1.8, y + sd * dy * 1.8 + 0.06, 0.95))], [0.05, 0.045, 0.035], 6, 'figure')
    pf.tube([Vector((x, y, z)) for z in (0.92, 1.15, 1.42, 1.54)], [0.15, 0.16, 0.18, 0.06], 12, 'figure'); pf.ball((x, y, 1.68), 0.115, 'figure', 14, 10, sq=(1, 1, 1.15))
pf.build('Scale figures', ARCH, M, shade=True)

# ------------------------------------------------------------------ one cycle with a rider (a plain architectural scale figure)
CYC = coll('CYCLE', LIB); WR, Lth, Lsh, CR = 0.34, 0.46, 0.47, 0.17
def poly(name, P, r, m, c=CYC, sides=8): k = Mesh(); k.tube([Vector(p) for p in P], [r] * len(P) if not isinstance(r, list) else r, sides, m); return k.build(name, c, M, shade=True)
root = bpy.data.objects.new('Cycle root', None); CYC.objects.link(root)
rear, front, bb, seat, head, bar = (-0.52, 0, WR), (0.53, 0, WR), (-0.06, 0, 0.30), (-0.2, 0, 0.92), (0.36, 0, 0.86), (0.34, 0, 1.02)
body = [poly('Frame', p, 0.02, 'char') for p in ((rear, bb), (rear, (-0.17, 0, 0.8)), (bb, (-0.2, 0, 0.92)), (bb, (0.38, 0, 0.72)), ((-0.17, 0, 0.8), head), (front, head, bar), ((0.30, -0.27, 1.04), (0.36, -0.1, 1.04), (0.36, 0.1, 1.04), (0.30, 0.27, 1.04)), ((-0.34, 0, 0.94), (-0.08, 0, 0.95)))]
for o in body: o.parent = root
wheels = []
for nme, c in (('Wheel rear', rear), ('Wheel front', front)):
    k = Mesh(); ring = [Vector((WR * math.cos(a), 0, WR * math.sin(a))) for a in [2 * math.pi * i / 28 for i in range(29)]]
    k.tube(ring, [0.022] * 29, 6, 'char')
    for i in range(10): a = 2 * math.pi * i / 10; k.tube([Vector((0, 0, 0)), Vector((WR * math.cos(a), 0, WR * math.sin(a)))], [0.005, 0.005], 4, 'shut')
    o = k.build(nme, CYC, M, shade=True); o.location = c; o.parent = root; wheels.append(o)
fig = Mesh(); fig.tube([Vector(p) for p in ((-0.2, 0, 0.93), (-0.15, 0, 1.15), (-0.04, 0, 1.38), (0.0, 0, 1.47))], [0.15, 0.17, 0.16, 0.06], 12, 'figure'); fig.ball((0.05, 0, 1.63), 0.115, 'figure', 14, 10, sq=(1, 0.86, 1.12))
for s in (-1, 1): fig.tube([Vector((0.0, s * 0.17, 1.38)), Vector((0.12, s * 0.25, 1.17)), Vector((0.32, s * 0.24, 1.06))], [0.05, 0.043, 0.035], 8, 'figure')
fo = fig.build('Rider', CYC, M, shade=True); fo.parent = root
legs = []
for s in (-1, 1):
    th = poly('Thigh', [(0, 0, 0), (0, 0, -Lth)], [0.075, 0.055], 'figure'); sh = poly('Shin', [(0, 0, 0), (0, 0, -Lsh)], [0.055, 0.035], 'figure')
    for o in (th, sh): o.parent = root; o.rotation_mode = 'XYZ'
    legs.append((s, th, sh))
def cycle_at(fr, x):
    root.location = (x, -1.9, 0.03); root.keyframe_insert('location', frame=fr)
    a = -x / WR
    for w in wheels: w.rotation_euler = (0, -a, 0); w.keyframe_insert('rotation_euler', frame=fr)
    for s, th, sh in legs:
        p = -x / WR * 0.42 + (0 if s > 0 else math.pi); hip = Vector((-0.18, s * 0.09, 0.95)); ped = Vector((bb[0] + CR * math.cos(-p), s * 0.12, bb[2] + CR * math.sin(-p) + 0.07))
        d = ped - hip; D = min(d.length, Lth + Lsh - 0.004); base = math.atan2(d.x, -d.z); k = math.acos((Lth ** 2 + D ** 2 - Lsh ** 2) / (2 * Lth * D)); A = base + k
        knee = hip + Vector((math.sin(A) * Lth, 0, -math.cos(A) * Lth)); e = ped - knee; B = math.atan2(e.x, -e.z)
        th.location, th.rotation_euler = hip, (0, -A, 0); sh.location, sh.rotation_euler = knee, (0, -B, 0)
        for o in (th, sh): o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
for a0, a1, x0, x1 in ((270, 390, 17.0, 2.0), (600, 838, 16.0, -23.0), (1110, 1170, 6.0, -1.5)):
    for fr in range(a0, a1 + 1, 2): cycle_at(fr, lerp(x0, x1, (fr - a0) / (a1 - a0)))
root.scale = (-1, 1, 1)

# ------------------------------------------------------------------ flowers and leaves (small meshes, instanced)
def petal(k, c, axis, spread, L, W, colour, tipc, rnd):
    """A cupped petal: 6 vertices, 2 quads."""
    side = axis.cross(spread).normalized(); i = len(k.v)
    p0 = c; p1 = c + spread * L * 0.55 + axis * L * 0.22; p2 = c + spread * L + axis * L * 0.12
    k.v += [tuple(p0 - side * W * 0.12), tuple(p0 + side * W * 0.12), tuple(p1 - side * W * 0.5), tuple(p1 + side * W * 0.5), tuple(p2 - side * W * 0.26), tuple(p2 + side * W * 0.26)]
    j = 1 + rnd.uniform(-0.12, 0.10); k.c += [tuple(v * j for v in colour)] * 4 + [tuple(v * j for v in tipc)] * 2
    k.f += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 5, i + 4)]; k.m += ['petal'] * 2
def flower(k, c, axis, size, colour, tipc, rnd, stamen):
    axis = axis.normalized(); u = axis.orthogonal().normalized(); v = axis.cross(u); a0 = rnd.uniform(0, 6.28)
    for i in range(5):
        a = a0 + i * 2 * math.pi / 5; petal(k, c, axis, u * math.cos(a) + v * math.sin(a), size * rnd.uniform(0.85, 1.12), size * 0.72, colour, tipc, rnd)
    i = len(k.v); w = size * 0.07; e = c + axis * size * 0.45
    k.v += [tuple(c - u * w), tuple(c + u * w), tuple(e + u * w), tuple(e - u * w)]; k.c += [stamen] * 4; k.f.append((i, i + 1, i + 2, i + 3)); k.m.append('petal')
def stem(k, P, r, c=(0.16, 0.26, 0.05)):
    n = len(k.v); k.tube(P, r, 4, 'leaf'); k.c += [c] * (len(k.v) - n)
AMA, PNK, LFA, LFP = coll('Amaltas bunches', FL), coll('Pink Cassia clusters', FL), coll('Amaltas leaves', FL), coll('Pink Cassia leaves', FL)
YEL, YEL2, YBUD = (1.0, 0.72, 0.008), (1.0, 0.86, 0.07), (0.92, 0.58, 0.01)
for n in range(4):                                                             # Amaltas: a hanging bunch, open flowers above, buds at the tip
    rnd = random.Random(100 + n); k = Mesh(); L = 1.3; bend = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0))
    P = [Vector((bend.x * (i / 6) ** 2, bend.y * (i / 6) ** 2, -L * i / 6)) for i in range(7)]; stem(k, P, [0.012] * 6 + [0.004])
    N = 52
    for i in range(N):
        u = 0.05 + 0.95 * i / N; c0 = Vector((bend.x * u * u, bend.y * u * u, -L * u)); a = i * 2.39996 + rnd.uniform(-0.3, 0.3)
        wide = 0.19 * (1 - 0.72 * max(0, u - 0.25) / 0.75) * rnd.uniform(0.6, 1.15); out = Vector((math.cos(a), math.sin(a), 0)); c = c0 + out * wide + Vector((0, 0, -0.03))
        if u < 0.74: flower(k, c, (out + Vector((0, 0, rnd.uniform(-0.55, 0.35)))), rnd.uniform(0.085, 0.112), YEL, YEL2, rnd, (0.55, 0.22, 0.01))
        else: k.ball(tuple(c), 0.032 * (1.35 - 0.6 * u), 'petal', 6, 4, YBUD, (1, 1, 1.45)); stem(k, [c0, c], [0.004, 0.003])
    k.build(f'Amaltas bunch {n}', AMA, M)
PK1, PK2, PKD = (0.88, 0.15, 0.33), (0.97, 0.50, 0.62), (0.72, 0.05, 0.18)
for n in range(4):                                                             # Pink Cassia: a rounded cluster that sits along a branch (local x)
    rnd = random.Random(200 + n); k = Mesh()
    for i in range(44):
        a = i * 2.39996; h = 1 - 2 * (i + 0.5) / 44; r = math.sqrt(1 - h * h); d = Vector((h, r * math.cos(a), r * math.sin(a)))
        c = Vector((d.x * 0.42, d.y * 0.24, d.z * 0.24 + 0.05)) * rnd.uniform(0.75, 1.1); w = rnd.random()
        if w < 0.84: flower(k, c, d + Vector((0, 0, 0.25)), rnd.uniform(0.10, 0.128), PK1 if w < 0.42 else PK2, PK2 if w < 0.42 else (1.0, 0.80, 0.84), rnd, (0.95, 0.42, 0.02))
        else: k.ball(tuple(c * 1.08), 0.034, 'petal', 6, 4, PKD, (1, 1, 1.25))
    k.build(f'Pink Cassia cluster {n}', PNK, M)
def frond(name, c, L, pairs, lw, base, tip, seed, droop):                      # a feathery (pinnate) leaf along local x, drooping
    rnd = random.Random(seed); k = Mesh(); P = [Vector((L * u, 0, -droop * L * u * u)) for u in [i / 6 for i in range(7)]]; stem(k, P, [0.012] * 6 + [0.003])
    for i in range(pairs):
        u = 0.16 + 0.84 * i / (pairs - 1); p = Vector((L * u, 0, -droop * L * u * u)); s = math.sin(math.pi * min(1, 0.25 + 0.72 * u)) * 0.5 + 0.5
        for sd in (-1, 1):
            l = lw * 2.5 * s; d = Vector((0.42, sd * 0.9, -0.18 + rnd.uniform(-0.12, 0.12))).normalized(); w = Vector((1, 0, 0)) * lw * 0.5; j = len(k.v); q = rnd.uniform(0.82, 1.15)
            k.v += [tuple(p), tuple(p + d * l * 0.5 - w), tuple(p + d * l), tuple(p + d * l * 0.5 + w)]; mixc = [lerp(base[z], tip[z], u) * q for z in range(3)]
            k.c += [tuple(mixc)] * 4; k.f.append((j, j + 1, j + 2, j + 3)); k.m.append('leaf')
    k.build(name, c, M)
for n in range(3): frond(f'Amaltas leaf {n}', LFA, 0.95, 6, 0.15, (0.13, 0.27, 0.035), (0.24, 0.40, 0.05), 300 + n, 0.45)
for n in range(3): frond(f'Pink Cassia leaf {n}', LFP, 1.0, 11, 0.095, (0.07, 0.22, 0.03), (0.16, 0.36, 0.045), 400 + n, 0.55)
FALL = coll('Fallen petals', FL)
for nme, c1, c2 in (('Fallen yellow', YEL, YEL2), ('Fallen pink', PK1, PK2)):
    k = Mesh(); rnd = random.Random(5); flower(k, Vector((0, 0, 0.0)), Vector((0, 0, 1)), 0.1, c1, c2, rnd, c1); k.build(nme, coll(nme + ' set', FALL), M)

# ------------------------------------------------------------------ geometry nodes: instance on points, with a shared 'Bloom' value (0 bare ... 1 full)
bloom = {}
def scatter(name, collection, key):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree'); N, L = ng.nodes, ng.links
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = collection
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    def attr(n, t):
        a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs['Name'].default_value = n; return a.outputs['Attribute']
    ip = N.new('GeometryNodeInstanceOnPoints'); L.new(gi.outputs[0], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True
    L.new(attr('pick', 'INT'), ip.inputs['Instance Index']); rot = N.new('FunctionNodeEulerToRotation'); L.new(attr('rot', 'FLOAT_VECTOR'), rot.inputs[0]); L.new(rot.outputs[0], ip.inputs['Rotation'])
    v = N.new('ShaderNodeValue'); v.name = v.label = 'Bloom'; v.outputs[0].default_value = 1.0; bloom[key] = v.outputs[0]
    # size x smoothstep((bloom x 1.6 - delay x 0.6)): every bunch opens at its own moment
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = 1.6; L.new(v.outputs[0], m1.inputs[0])
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.6; L.new(attr('delay', 'FLOAT'), m2.inputs[0])
    m3 = N.new('ShaderNodeMath'); m3.operation = 'SUBTRACT'; L.new(m1.outputs[0], m3.inputs[0]); L.new(m2.outputs[0], m3.inputs[1])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(m3.outputs[0], mr.inputs['Value'])
    m4 = N.new('ShaderNodeMath'); m4.operation = 'MULTIPLY'; L.new(mr.outputs[0], m4.inputs[0]); L.new(attr('size', 'FLOAT'), m4.inputs[1]); L.new(m4.outputs[0], ip.inputs['Scale'])
    L.new(ip.outputs[0], go.inputs[0]); return ng
NG = {'ama': scatter('Amaltas flowers', AMA, 'ama'), 'pnk': scatter('Pink Cassia flowers', PNK, 'pnk'), 'lfa': scatter('Amaltas leaves', LFA, 'lfa'), 'lfp': scatter('Pink Cassia leaves', LFP, 'lfp'),
      'fally': scatter('Fallen yellow petals', col['Fallen yellow set'], 'fally'), 'fallp': scatter('Fallen pink petals', col['Fallen pink set'], 'fallp')}
def points(name, P, c, ng, parent=None):                                       # P: (position, rotation, size, delay, pick)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p[0]) for p in P], [], [])
    for n, t, k in (('rot', 'FLOAT_VECTOR', 1), ('size', 'FLOAT', 2), ('delay', 'FLOAT', 3), ('pick', 'INT', 4)):
        a = me.attributes.new(n, t, 'POINT')
        if t == 'FLOAT_VECTOR': a.data.foreach_set('vector', [x for p in P for x in p[k]])
        else: a.data.foreach_set('value', [p[k] for p in P])
    o = bpy.data.objects.new(name, me); c.objects.link(o); md = o.modifiers.new('Scatter', 'NODES'); md.node_group = ng; o.parent = parent; return o

# ------------------------------------------------------------------ trees
def rot_towards(d, ang, rnd):                                                  # bend a direction by ang radians in a random plane
    ax = d.orthogonal().normalized(); ax.rotate(Matrix.Rotation(rnd.uniform(0, 6.283), 3, d)); v = d.copy(); v.rotate(Matrix.Rotation(ang, 3, ax)); return v.normalized()
def limb(k, p, d, L, r, segs, rnd, wander, pull, m, end=0.55):
    P, rad = [p.copy()], [r]
    for i in range(segs):
        d = (d + Vector((rnd.gauss(0, wander), rnd.gauss(0, wander), rnd.gauss(0, wander * 0.8))) + pull).normalized(); p = p + d * L / segs; P.append(p.copy()); rad.append(lerp(r, r * end, (i + 1) / segs))
    k.tube(P, rad, 7 if r > 0.05 else 5 if r > 0.02 else 4, m); return P, d, rad[-1]
def amaltas(seed):
    """An open vase: 4-5 rising limbs, thin crooked twigs, clear gaps; bunches hang from the outer twigs."""
    rnd = random.Random(seed); k = Mesh(); fl, lf = [], []
    T, d, r = limb(k, Vector((0, 0, 0)), Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), 1)).normalized(), 2.3, 0.17, 5, rnd, 0.05, Vector((0, 0, 0.05)), 'barkA', 0.75)
    def hang(P, a, n0, sz):
        for i in range(n0):
            u = rnd.uniform(a, 1); j = min(len(P) - 2, int(u * (len(P) - 1))); p = P[j].lerp(P[j + 1], u * (len(P) - 1) - j)
            fl.append((p, (rnd.gauss(0, 0.10), rnd.gauss(0, 0.10), rnd.uniform(0, 6.28)), sz * rnd.uniform(0.72, 1.18), rnd.random(), rnd.randrange(4)))
    n = 5; a0 = rnd.uniform(0, 6.28)
    for i in range(n):
        a = a0 + i * 2 * math.pi / n + rnd.uniform(-0.25, 0.25); t = rnd.uniform(0.50, 0.80); d1 = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        P1, e1, r1 = limb(k, T[-1] - Vector((0, 0, rnd.uniform(0, 0.4))), d1, rnd.uniform(1.6, 2.1), 0.085, 5, rnd, 0.12, Vector((0, 0, 0.05)), 'barkA')
        for j in range(3):
            P2, e2, r2 = limb(k, P1[-1] if j < 2 else P1[3], rot_towards(e1, rnd.uniform(0.35, 0.75), rnd), rnd.uniform(1.2, 1.7), r1 * 0.75, 5, rnd, 0.16, Vector((0, 0, 0.03)), 'barkA'); hang(P2, 0.35, 2, 0.95)
            for q in range(3):
                P3, e3, r3 = limb(k, P2[-1] if q < 2 else P2[2], rot_towards(e2, rnd.uniform(0.4, 0.95), rnd), rnd.uniform(0.7, 1.2), r2 * 0.7, 4, rnd, 0.2, Vector((0, 0, 0.02)), 'barkA', 0.35); hang(P3, 0.3, 2, 1.0)
                for w in range(2): limb(k, P3[rnd.randrange(1, 4)], rot_towards(e3, rnd.uniform(0.5, 1.0), rnd), rnd.uniform(0.35, 0.7), r3 * 0.8, 3, rnd, 0.2, Vector((0, 0, 0.05)), 'barkA', 0.3)
                if rnd.random() < 0.75: lf.append((P3[-1], (0, rnd.uniform(-0.3, 0.5), rnd.uniform(0, 6.28)), rnd.uniform(0.55, 0.85), rnd.random(), rnd.randrange(3)))
                if rnd.random() < 0.55: lf.append((P3[2], (0, rnd.uniform(-0.2, 0.5), rnd.uniform(0, 6.28)), rnd.uniform(0.5, 0.8), rnd.random(), rnd.randrange(3)))
    return k, fl, lf
def cassia(seed):
    """A wide umbrella: limbs spread low and flat, the tips droop; clusters sit on the outer branches, feathery leaves all along."""
    rnd = random.Random(seed); k = Mesh(); fl, lf = [], []
    T, d, r = limb(k, Vector((0, 0, 0)), Vector((rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), 1)).normalized(), 2.5, 0.2, 5, rnd, 0.07, Vector((0, 0, 0.05)), 'barkP', 0.75)
    def along(P, step, a, fsz, lsz):
        n = max(1, int(sum((P[i + 1] - P[i]).length for i in range(len(P) - 1)) / step))
        for i in range(n):
            u = lerp(a, 1, (i + rnd.random()) / n); j = min(len(P) - 2, int(u * (len(P) - 1))); p = P[j].lerp(P[j + 1], u * (len(P) - 1) - j); t = (P[j + 1] - P[j]).normalized(); yaw = math.atan2(t.y, t.x)
            if fsz: fl.append((p + Vector((0, 0, 0.10)), (rnd.gauss(0, 0.3), -math.asin(max(-1, min(1, t.z))), yaw), fsz * rnd.uniform(0.75, 1.2), rnd.random(), rnd.randrange(4)))
            for s in (-1, 1): lf.append((p, (0, rnd.uniform(-0.25, 0.35), yaw + s * rnd.uniform(0.5, 1.25)), lsz * rnd.uniform(0.75, 1.15), rnd.random(), rnd.randrange(3)))
    n = 6; a0 = rnd.uniform(0, 6.28)
    for i in range(n):
        a = a0 + i * 2 * math.pi / n + rnd.uniform(-0.2, 0.2); t = rnd.uniform(0.85, 1.1); d1 = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        P1, e1, r1 = limb(k, T[-1] - Vector((0, 0, rnd.uniform(0, 0.35))), d1, rnd.uniform(1.7, 2.2), 0.1, 5, rnd, 0.07, Vector((0, 0, -0.03)), 'barkP'); along(P1, 0.8, 0.45, 0.8, 0.9)
        for j in range(3):
            e = e1.copy(); e.rotate(Matrix.Rotation((j - 1) * rnd.uniform(0.45, 0.7), 3, 'Z')); P2, e2, r2 = limb(k, P1[-1] if j != 1 else P1[-1], e, rnd.uniform(1.2, 1.7), r1 * 0.7, 5, rnd, 0.10, Vector((0, 0, 0.0)), 'barkP'); along(P2, 0.46, 0.15, 0.98, 0.95)
            for q in range(2):
                e = e2.copy(); e.rotate(Matrix.Rotation((q - 0.5) * rnd.uniform(0.7, 1.1), 3, 'Z')); P3, e3, r3 = limb(k, P2[-1] if q else P2[3], e, rnd.uniform(0.7, 1.1), r2 * 0.6, 4, rnd, 0.14, Vector((0, 0, -0.07)), 'barkP', 0.35); along(P3, 0.45, 0.2, 0.9, 0.9)
        P2, e2, r2 = limb(k, P1[2], rot_towards(Vector((0.3 * d1.x, 0.3 * d1.y, 1)).normalized(), 0.35, rnd), rnd.uniform(1.0, 1.5), 0.05, 5, rnd, 0.12, Vector((0, 0, 0)), 'barkP', 0.4); along(P2, 0.42, 0.25, 0.92, 0.9)
    return k, fl, lf
TX = (-16.8, -8.4, 0.0, 8.4, 16.8)
for key, street, grow, ngf, ngl, nm in (('16', S16, amaltas, 'ama', 'lfa', 'Amaltas'), ('27', S27, cassia, 'pnk', 'lfp', 'Pink Cassia')):
    var = []
    for s in range(3):
        k, fl, lf = grow(31 + s * 7 + (0 if key == '16' else 50)); var.append((k, fl, lf)); print(nm, s, 'faces', len(k.f), 'flower bunches', len(fl), 'leaves', len(lf), 'width %.1f height %.1f' % (max(v[0] for v in k.v) - min(v[0] for v in k.v), max(v[2] for v in k.v)))
    built = {}
    for i, (x, y, zrot, scl) in enumerate([(x, 5.4, 1.3 * j, (1.2 if key == '16' else 1.08) - 0.05 * (j % 2)) for j, x in enumerate(TX)] + [(-18.4, -6.3, 2.2, 0.92), (18.4, -6.3, 4.0, 0.95)]):
        k, fl, lf = var[i % 3]; e = bpy.data.objects.new(f'{nm} tree {i + 1}', None); street.objects.link(e); e.empty_display_size = 0.5
        e.location = OFF[key] + Vector((x, y, 0.15)); e.rotation_euler = (0, 0, zrot); e.scale = (scl,) * 3
        if i % 3 not in built:
            built[i % 3] = (k.build(f'{nm} wood {i % 3}', street, M, shade=True), points(f'{nm} flowers {i % 3}', fl, street, NG[ngf]), points(f'{nm} leaves {i % 3}', lf, street, NG[ngl]))
            for o in built[i % 3]: o.parent = e
        else:
            for o in built[i % 3]: c = o.copy(); street.objects.link(c); c.parent = e
    rnd = random.Random(int(key)); P = []                                      # fallen petals under the trees
    for x in TX:
        for _ in range(260): a, r = rnd.uniform(0, 6.28), abs(rnd.gauss(0, 1.9)); yy = 5.4 + r * math.sin(a) * 0.8; P.append((Vector((x + r * math.cos(a), max(-3.7, min(7.2, yy)), 0.19 if yy > 4.1 else 0.05)), (rnd.gauss(0, 0.2), rnd.gauss(0, 0.2), rnd.uniform(0, 6.28)), rnd.uniform(0.6, 1.1), rnd.random(), 0))
    o = points(f'{nm} fallen petals', P, street, NG['fally' if key == '16' else 'fallp']); o.location = OFF[key]
    for n, c in (('Arcade', ARCH), ('Cycle', CYC)):                            # the same street in both places
        e = bpy.data.objects.new(f'{n} {key}', None); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = OFF[key]; street.objects.link(e)
    # the sector number plate behind the parapet
    p = Mesh(); p.box((-2.2, 0, 0), (2.2, 0.14, 3.1), 'plate')
    for a, c in (((-2.08, 0.12), (2.08, 0.24)), ((-2.08, 2.86), (2.08, 2.98)), ((-2.08, 0.12), (-1.96, 2.98)), ((1.96, 0.12), (2.08, 2.98))): p.box((a[0], -0.02, a[1]), (c[0], 0.02, c[1]), 'digit')   # the same dark frame as the drawn plate
    p.box((-1.5, 0.05, -0.4), (-1.35, 0.12, 0), 'char'); p.box((1.35, 0.05, -0.4), (1.5, 0.12, 0), 'char')
    po = p.build(f'Plate {key}', street, M, 0.03); cu = bpy.data.curves.new(f'Digits {key}', 'FONT'); cu.body = key; cu.size = 2.7; cu.extrude = 0.03; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    if os.path.exists(FONT): cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    dg = bpy.data.objects.new(f'Digits {key}', cu); cu.materials.append(M['digit']); street.objects.link(dg); dg.parent = po; dg.location = (0, -0.03, 1.30); dg.rotation_euler = (math.pi / 2, 0, 0)
    ct = bpy.data.curves.new(f'Word {key}', 'FONT'); ct.body = 'SECTOR'; ct.size = 0.5; ct.extrude = 0.02; ct.align_x = 'CENTER'; ct.align_y = 'CENTER'; ct.space_character = 1.35; ct.font = cu.font; ct.materials.append(M['digit']); wd = bpy.data.objects.new(f'Word {key}', ct); street.objects.link(wd); wd.parent = po; wd.location = (0, -0.03, 2.52); wd.rotation_euler = (math.pi / 2, 0, 0)
    up, down = 7.95, 4.1                                                       # 'board hata ke': down behind the parapet at 641-658, back up at 748-764
    for a0, a1, z0, z1 in ((270, 271, up, up), (600, 601, up, up), (641, 658, up, down), (748, 764, down, up), (899, 900, up, up), (1110, 1111, up, up)):
        for fr in range(a0, a1 + 1): po.location = OFF[key] + Vector((0, 7.72, lerp(z0, z1, smooth((fr - a0) / (a1 - a0))))); po.keyframe_insert('location', frame=fr)
if os.path.exists(FONT): bpy.ops.file.pack_all()

# ------------------------------------------------------------------ bloom: the time-lapse at 09-13 s, full at 20-30 s, fading at 37-39 s
def keys(s, ks):
    for fr, v in ks: s.default_value = v; s.keyframe_insert('default_value', frame=fr)
keys(bloom['ama'], [(270, 0.0), (288, 0.02), (352, 1.0), (600, 1.0), (1112, 1.0), (1160, 0.5)])
keys(bloom['fally'], [(270, 0.0), (310, 0.0), (375, 1.0), (600, 1.0), (1112, 1.0), (1165, 0.0)])
for k in ('pnk', 'fallp'): keys(bloom[k], [(600, 1.0), (1112, 1.0), (1160 if k == 'pnk' else 1165, 0.5 if k == 'pnk' else 0.0)])

# ------------------------------------------------------------------ studio, light, cameras
s = Mesh(); s.box((-400, -400, -1.0), (700, 400, -0.9), 'studio'); s.build('Studio floor', STUDIO, M)
sun = bpy.data.lights.new('Morning sun', 'SUN'); sun.energy = 4.4; sun.angle = math.radians(1.6); sun.color = (1.0, 0.91, 0.78); so = bpy.data.objects.new('Morning sun', sun); STUDIO.objects.link(so)
so.rotation_euler = Vector((0.62, 0.62, -0.72)).to_track_quat('-Z', 'Y').to_euler()   # from the front left, 39 degrees high
w = bpy.data.worlds.new('Soft sky'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.76, 1.0, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.75
wn, wl = w.node_tree.nodes, w.node_tree.links; bg2 = wn.new('ShaderNodeBackground'); bg2.inputs[0].default_value = (1.0, 0.945, 0.86, 1); bg2.inputs[1].default_value = 1.0   # the camera sees studio cream, the light stays sky blue
lp, mxs = wn.new('ShaderNodeLightPath'), wn.new('ShaderNodeMixShader'); wl.new(lp.outputs['Is Camera Ray'], mxs.inputs[0]); wl.new(wn['Background'].outputs[0], mxs.inputs[1]); wl.new(bg2.outputs[0], mxs.inputs[2]); wl.new(mxs.outputs[0], wn['World Output'].inputs['Surface'])
def camera(name, lens, ks, off, dof=None):
    """ks: (frame, target, distance, azimuth, elevation); smooth between keys, baked on every frame."""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.sensor_fit = 'HORIZONTAL'; cd.clip_end = 2000; o = bpy.data.objects.new(name, cd); STUDIO.objects.link(o); o.rotation_mode = 'QUATERNION'; last = None
    if dof: cd.dof.use_dof = True; cd.dof.aperture_fstop = dof
    for (f0, *a), (f1, *b) in zip(ks, ks[1:]):
        for fr in range(f0, f1 + 1):
            u = smooth((fr - f0) / (f1 - f0)); T = Vector(a[0]).lerp(Vector(b[0]), u) + off; D, az, el = [lerp(a[i], b[i], u) for i in (1, 2, 3)]; az, el = math.radians(az), math.radians(el)
            back = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))); up = Vector((-math.sin(el) * math.cos(az), -math.sin(el) * math.sin(az), math.cos(el))); right = up.cross(back)
            o.location = T + back * D; o.rotation_quaternion = Matrix((right, up, back)).transposed().to_quaternion()
            if last and last.dot(o.rotation_quaternion) < 0: o.rotation_quaternion.negate()
            last = o.rotation_quaternion.copy(); o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr)
            if dof: cd.dof.focus_distance = D; cd.dof.keyframe_insert('focus_distance', frame=fr)
    return o
# A: the plan view starts with the road at the same angle as Sector 16's street in the satellite shot (51 degrees), then tilts down
A = camera('CAM A model 270-389', 50, [(270, (0, 4.2, 0), 66, -38.7, 89.5), (274, (0, 4.2, 0), 65.6, -38.7, 89.5), (354, (1.6, 5.2, 3.7), 26, -46, 18), (390, (0.4, 5.2, 4.1), 22.5, -48, 14.5)], OFF['16'], 0.24)
B = {}
for k in ('16', '27'):
    B[k] = camera(f'CAM B{k} comparison 600-840', 50, [(600, (0, 5.2, 4.7), 40, -99, 19), (740, (0, 5.2, 4.7), 36, -92, 16.5), (838, (0, 3.6, 0), 58, -90, 89.5), (840, (0, 3.6, 0), 58, -90, 89.5)], OFF[k])
    # 1110-1169: back at the street, closer
    o = B[k]
    C = camera(f'CAM C{k} today 1110-1169', 50, [(1110, (0, 5.2, 4.7), 37.5, -95, 17), (1170, (0, 5.2, 4.7), 35.5, -91, 16.5)], OFF[k])
sc.camera = A
for fr, o in ((270, A), (600, B['16']), (1110, bpy.data.objects['CAM C16 today 1110-1169'])): m = sc.timeline_markers.new(o.name, frame=fr); m.camera = o
def view_exclude(lc):                                                          # the library is only instanced
    for c in lc.children:
        if c.collection == LIB: c.exclude = True
        view_exclude(c)
view_exclude(bpy.context.view_layer.layer_collection)
for a in bpy.data.actions:                                                     # baked keys: straight lines between them
    for lay in getattr(a, 'layers', []):
        for st in lay.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if len(fc.keyframe_points) > 12 else 'BEZIER'
# ------------------------------------------------------------------ where things are on screen, for the drawn marks of the edit
import json                                                                    # px = width / 2 + dx * width, py = height / 2 + dy * width
def anchors(o, pts, f0, f1):
    r = {}
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr); m = o.matrix_world.inverted(); r[fr] = {k: [round(v, 5) for v in (lambda q: (q.x / -q.z * o.data.lens / 36, -q.y / -q.z * o.data.lens / 36))(m @ Vector(p))] for k, p in pts.items()}
    return r
AN = {'A': anchors(A, {'tree': (0, 5.4, 5.0), 'plate': (0, 7.7, 9.2)}, 270, 390)}
for k in ('16', '27'):
    P0 = {n: tuple(OFF[k] + Vector(v)) for n, v in {'t1': (-8.4, 5.4, 4.6), 't2': (0, 5.4, 4.6), 't3': (8.4, 5.4, 4.6), 'plate': (0, 7.7, 9.5), 'r0': (-19, 0, 0), 'r1': (19, 0, 0), 'roof': (0, 12, 7)}.items()}
    AN['B' + k] = anchors(B[k], P0, 600, 840); AN['C' + k] = anchors(bpy.data.objects[f'CAM C{k} today 1110-1169'], P0, 1110, 1169)
json.dump(AN, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model_anchors.json'), 'w'), separators=(',', ':'))
sc.frame_set(270)
# ------------------------------------------------------------------ render settings (render.py overrides size and samples)
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = 8; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 2; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.transmission_bounces = 2; cy.transparent_max_bounces = 4
cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True); print('saved', OUT)
