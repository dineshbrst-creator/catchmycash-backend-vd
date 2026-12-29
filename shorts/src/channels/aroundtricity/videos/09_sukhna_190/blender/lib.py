"""Shared parts for build_sherla.py: materials, mesh builder, instancing nodes, leaves, crowns, cameras (Blender 5.x, original geometry)."""
import bpy, math, random, os
from mathutils import Vector, Matrix, Euler
TAU = 2 * math.pi
clamp = lambda x, a=0.0, b=1.0: min(b, max(a, x))
smooth = lambda u: (lambda x: x * x * x * (x * (x * 6 - 15) + 10))(clamp(u))
lerp = lambda a, b, u: a + (b - a) * u
ramp = lambda f, a, b: smooth((f - a) / (b - a))
def settle(x):                                                # 0 -> 1 with one soft overshoot
    u = clamp(x); return 1.0 if u >= 1 else 1 - math.exp(-5.2 * u) * math.cos(6.4 * u) * (1 - u)
def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
sc = None; M = {}; COL = {}
def start(fps, f0, f1):
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps, sc.frame_start, sc.frame_end = fps, f0, f1; return sc
def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c); COL[name] = c; return c

# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.8, noise=0.0, nscale=3.0, bump=0.0, metal=0.0, translucent=0.0, attr=False, emit=0.0, coat=0.0, detail=4):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Base Color'].default_value = (*rgb, 1); m.diffuse_color = (*rgb, 1); b.inputs['Coat Weight'].default_value = coat
    out = N['Material Output']; colour = None
    if attr: a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; colour = a.outputs['Color']
    if noise:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = nscale; t.inputs['Detail'].default_value = detail; g = N.new('ShaderNodeTexCoord'); L.new(g.outputs['Object'], t.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - noise; mr.inputs['To Max'].default_value = 1 + noise * 0.6; L.new(t.outputs['Fac'], mr.inputs['Value'])
        mx = N.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; mx.inputs[0].default_value = rgb
        if colour: L.new(colour, mx.inputs[0])
        L.new(mr.outputs['Result'], mx.inputs['Scale']); colour = mx.outputs[0]
        if bump: bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.03; L.new(t.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    if colour: L.new(colour, b.inputs['Base Color'])
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    if translucent:
        tr = N.new('ShaderNodeBsdfTranslucent'); ms = N.new('ShaderNodeMixShader'); ms.inputs[0].default_value = translucent
        if colour: L.new(colour, tr.inputs['Color'])
        else: tr.inputs['Color'].default_value = (*rgb, 1)
        L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs['Surface'])
    return m
def brickify(m, a, b, mortar, scale, wall=False):
    nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexBrick'); g = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    t.inputs['Color1'].default_value, t.inputs['Color2'].default_value, t.inputs['Mortar'].default_value = (*a, 1), (*b, 1), (*mortar, 1); t.inputs['Scale'].default_value = scale; t.inputs['Mortar Size'].default_value = 0.012
    nt.links.new(g.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    if wall: mp.inputs['Rotation'].default_value[0] = math.pi / 2
    return m

# ------------------------------------------------------------------ mesh builder
class Mesh:
    def __init__(s): s.v, s.f, s.m, s.c = [], [], [], []
    def col(s, n, c): s.c += [tuple(c)] * n
    def box(s, a, b, m, c=None):
        i = len(s.v); (x0, y0, z0), (x1, y1, z1) = a, b; s.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.f.append(tuple(i + k for k in q)); s.m.append(m)
        if c is not None: s.col(8, c)
    def tube(s, P, rad, sides, m, c=None, flute=None):
        n0 = None
        for k, p in enumerate(P):
            t = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
            n0 = t.orthogonal().normalized() if n0 is None else (n0 - t * n0.dot(t)).normalized(); b = t.cross(n0); i = len(s.v)
            for j in range(sides): a = TAU * j / sides; r = rad[k] * (flute(a, k / (len(P) - 1)) if flute else 1); s.v.append(tuple(p + (n0 * math.cos(a) + b * math.sin(a)) * r))
            if c is not None: s.col(sides, c)
            if k:
                for j in range(sides): s.f.append((i - sides + j, i - sides + (j + 1) % sides, i + (j + 1) % sides, i + j)); s.m.append(m)
        i = len(s.v) - sides; s.f.append(tuple(range(i, i + sides))); s.m.append(m)
    def ball(s, c, r, m, seg=8, ring=5, colour=None, sq=(1, 1, 1)):
        i = len(s.v)
        for a in range(ring + 1):
            for b in range(seg): th, ph = math.pi * a / ring, TAU * b / seg; s.v.append((c[0] + r * sq[0] * math.sin(th) * math.cos(ph), c[1] + r * sq[1] * math.sin(th) * math.sin(ph), c[2] + r * sq[2] * math.cos(th)))
        if colour is not None: s.col((ring + 1) * seg, colour)
        for a in range(ring):
            for b in range(seg): s.f.append((i + a * seg + b, i + (a + 1) * seg + b, i + (a + 1) * seg + (b + 1) % seg, i + a * seg + (b + 1) % seg)); s.m.append(m)
    def lathe(s, prof, seg, m, at=(0, 0, 0), c=None, sq=1.0):       # prof: (radius, z)
        i = len(s.v)
        for r, z in prof:
            for b in range(seg): a = TAU * b / seg; s.v.append((at[0] + r * math.cos(a), at[1] + r * sq * math.sin(a), at[2] + z))
        if c is not None: s.col(len(prof) * seg, c)
        for a in range(len(prof) - 1):
            for b in range(seg): s.f.append((i + a * seg + b, i + a * seg + (b + 1) % seg, i + (a + 1) * seg + (b + 1) % seg, i + (a + 1) * seg + b)); s.m.append(m)
        s.f.append(tuple(i + (len(prof) - 1) * seg + b for b in range(seg))); s.m.append(m)
    def grid(s, rows, m, cols=None, close=False):                  # rows: list of equally long point lists
        i, n = len(s.v), len(rows[0])
        for r in rows: s.v += [tuple(p) for p in r]
        if cols: s.c += cols
        for a in range(len(rows) - 1):
            for b in range(n if close else n - 1): s.f.append((i + a * n + b, i + a * n + (b + 1) % n, i + (a + 1) * n + (b + 1) % n, i + (a + 1) * n + b)); s.m.append(m)
    def build(s, name, c, bevel=0.0, shade=False, seg=2):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); names = list(dict.fromkeys(s.m))
        for n in names: me.materials.append(M[n])
        me.polygons.foreach_set('material_index', [names.index(m) for m in s.m])
        if s.c: assert len(s.c) == len(s.v), (name, len(s.c), len(s.v)); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', [x for q in s.c for x in (*q[:3], 1)])
        if shade: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.update(); o = bpy.data.objects.new(name, me); c.objects.link(o)
        if bevel: b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
        return o
def empty(name, c, at=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.4; e.location = at; e.parent = parent; c.objects.link(e); return e
def key(o, path, ks):                                          # ks: (frame, value)
    for f, v in ks: setattr(o, path, v); o.keyframe_insert(path, frame=f)
def pop(o, f0, n=16, s=1.0, out=None, m=12):                       # grows out of its origin (and shrinks back)
    fr = [(0, 0.0)] + [(f0 + i, settle(i / n)) for i in range(n + 1)] + ([(out + i, 1 - smooth(i / m)) for i in range(m + 1)] if out else [])
    key(o, 'scale', [(f, (max(1e-4, u) * s,) * 3) for f, u in fr])
    for f, u in fr: o.hide_render = u < 1e-3; o.keyframe_insert('hide_render', frame=f)
def sink(o, f0, f1, dz):                                        # disappears into the ground
    z = o.location.z; key(o, 'location', [(f, (o.location.x, o.location.y, z - dz * smooth((f - f0) / (f1 - f0)))) for f in range(f0, f1 + 1)]); o.hide_render = False; o.keyframe_insert('hide_render', frame=f0); o.hide_render = True; o.keyframe_insert('hide_render', frame=f1 + 1)

# ------------------------------------------------------------------ instancing on points; every instance sways a little; 'Grow' opens them
GROW = {}
def scatter(name, collection, sway=0.05):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree'); N, L = ng.nodes, ng.links
    for d in ('INPUT', 'OUTPUT'): ng.interface.new_socket('Geometry', in_out=d, socket_type='NodeSocketGeometry')
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = collection; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    def attr(n, t): a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs['Name'].default_value = n; return a.outputs['Attribute']
    def mth(op, a, b=None):
        m = N.new('ShaderNodeMath'); m.operation = op
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): m.inputs[i].default_value = x
            else: L.new(x, m.inputs[i])
        return m.outputs[0]
    ip = N.new('GeometryNodeInstanceOnPoints'); L.new(gi.outputs[0], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; L.new(attr('pick', 'INT'), ip.inputs['Instance Index'])
    dl = attr('delay', 'FLOAT'); tm = N.new('GeometryNodeInputSceneTime').outputs['Seconds']
    sx = mth('MULTIPLY', mth('SINE', mth('ADD', mth('MULTIPLY', tm, 2.1), mth('MULTIPLY', dl, 31.0))), sway); sy = mth('MULTIPLY', mth('SINE', mth('ADD', mth('MULTIPLY', tm, 1.6), mth('MULTIPLY', dl, 57.0))), sway)
    cv = N.new('ShaderNodeCombineXYZ'); L.new(sx, cv.inputs[0]); L.new(sy, cv.inputs[1]); ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L.new(attr('rot', 'FLOAT_VECTOR'), ad.inputs[0]); L.new(cv.outputs[0], ad.inputs[1])
    ro = N.new('FunctionNodeEulerToRotation'); L.new(ad.outputs[0], ro.inputs[0]); L.new(ro.outputs[0], ip.inputs['Rotation'])
    v = N.new('ShaderNodeValue'); v.name = v.label = 'Grow'; v.outputs[0].default_value = 1.0; GROW[name] = v.outputs[0]
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(mth('SUBTRACT', mth('MULTIPLY', v.outputs[0], 1.6), mth('MULTIPLY', dl, 0.6)), mr.inputs['Value'])
    L.new(mth('MULTIPLY', mr.outputs[0], attr('size', 'FLOAT')), ip.inputs['Scale']); L.new(ip.outputs[0], go.inputs[0]); return ng
def points(name, P, c, ng, parent=None):                       # P: (position, rotation, size, delay 0..1, pick)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p[0]) for p in P], [], [])
    for n, t, k in (('rot', 'FLOAT_VECTOR', 1), ('size', 'FLOAT', 2), ('delay', 'FLOAT', 3), ('pick', 'INT', 4)):
        a = me.attributes.new(n, t, 'POINT'); a.data.foreach_set('vector' if t == 'FLOAT_VECTOR' else 'value', [x for p in P for x in p[k]] if t == 'FLOAT_VECTOR' else [p[k] for p in P])
    o = bpy.data.objects.new(name, me); c.objects.link(o); o.modifiers.new('Scatter', 'NODES').node_group = ng; o.parent = parent; return o

# ------------------------------------------------------------------ leaves: outline = (position along the leaf 0..1, half width); a fold along the midrib
SHAPE = {'mango': [(0, .02), (.12, .10), (.35, .17), (.6, .16), (.85, .08), (1, 0)], 'banyan': [(0, .05), (.06, .17), (.18, .29), (.38, .36), (.6, .34), (.8, .23), (.93, .11), (1, 0)], 'peepal': [(0, .20), (.05, .37), (.15, .49), (.28, .51), (.45, .41), (.60, .24), (.72, .11), (.84, .035), (1, 0)], 'arjun': [(0, .08), (.15, .19), (.5, .21), (.85, .17), (1, .03)], 'grass': [(0, .06), (.5, .05), (1, 0)]}
def leaf(k, p, d, n, L, kind, c0, c1, droop=0.25, fold=0.25, m='leaf'):
    d = d.normalized(); s = d.cross(n).normalized(); n = s.cross(d); rows, cols = [], []
    for u, w in SHAPE[kind]: q = p + d * L * u - n * droop * L * u * u; up = n * fold * w * L; rows.append([q - s * w * L + up, q, q + s * w * L + up]); g = [lerp(c0[i], c1[i], u) for i in range(3)]; cols += [g, [x * 1.22 for x in g], g]
    k.grid(rows, m, cols)
def tuft(name, c, kind, n, L, base, tip, seed, spread=1.15, droop=0.35, new=None):   # a small spray of leaves; local +z points out of the crown
    r = random.Random(seed); k = Mesh()
    for i in range(n):
        a = i * 2.39996 + r.uniform(-.3, .3); t = spread * math.sqrt((i + .5) / n) * r.uniform(.8, 1.1); d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))); j = r.uniform(.72, 1.2); cc = (new if new and i < 2 else None)
        nn = (Vector((0, 0, 1)) - d * d.z + Vector((r.gauss(0, .2), r.gauss(0, .2), 0.01))); leaf(k, d * 0.06, d, nn if nn.length > 1e-3 else Vector((1, 0, 0)), L * r.uniform(.75, 1.15), kind, [x * j for x in (cc or base)], [x * j for x in (cc or tip)], droop * r.uniform(.6, 1.4))
    return k.build(name, c, shade=True)
def rot_of(n, spin): e = n.to_track_quat('Z', 'Y').to_euler(); q = (n.to_track_quat('Z', 'Y') @ Euler((0, 0, spin)).to_quaternion()).to_euler(); return tuple(q)
def crown(blobs, dens, size, rnd, npick, squash=0.82, under=0.35):    # leaf points on the outside of a cloud of blobs; fewer underneath
    P = []
    for bi, (c, r) in enumerate(blobs):
        n = int(dens * r * r * 4 * math.pi)
        for i in range(n):
            h = 1 - 2 * (i + .5) / n; q = math.sqrt(1 - h * h); a = i * 2.39996; d = Vector((q * math.cos(a), q * math.sin(a), h)); p = c + Vector((d.x * r, d.y * r, d.z * r * squash)) * rnd.uniform(.86, 1.05)
            if d.z < -0.35 and rnd.random() > under: continue
            if any(j != bi and ((p - c2) * 1).length < r2 * 0.86 for j, (c2, r2) in enumerate(blobs)): continue
            nn = (d + Vector((rnd.gauss(0, .25), rnd.gauss(0, .25), rnd.gauss(0.12, .25)))).normalized(); P.append((p, rot_of(nn, rnd.uniform(0, TAU)), size * rnd.uniform(.75, 1.25), rnd.random(), rnd.randrange(npick)))
    return P
def bend(a, b, sag, rnd, n=9, wob=0.12):                        # a curved limb from a to b
    m = a.lerp(b, .5) + sag; P = []
    for i in range(n + 1): u = i / n; p = a.lerp(m, u).lerp(m.lerp(b, u), u); P.append(p + (Vector((rnd.gauss(0, wob), rnd.gauss(0, wob), rnd.gauss(0, wob))) if 0 < i < n else Vector()))
    return P
def taper(a, b, n, e=1.0): return [lerp(a, b, (i / n) ** e) for i in range(n + 1)]
def flower_petals(k, c, axis, size, colour, tipc, rnd, stamen, m='petal'):
    axis = axis.normalized(); u = axis.orthogonal().normalized(); v = axis.cross(u); a0 = rnd.uniform(0, 6.28)
    for i in range(5):
        a = a0 + i * TAU / 5; sp = u * math.cos(a) + v * math.sin(a); L = size * rnd.uniform(.85, 1.12); W = size * .72; side = axis.cross(sp).normalized(); q = len(k.v); p1 = c + sp * L * .55 + axis * L * .22; p2 = c + sp * L + axis * L * .12
        k.v += [tuple(c - side * W * .12), tuple(c + side * W * .12), tuple(p1 - side * W * .5), tuple(p1 + side * W * .5), tuple(p2 - side * W * .26), tuple(p2 + side * W * .26)]; j = 1 + rnd.uniform(-.12, .10)
        k.c += [tuple(x * j for x in colour)] * 4 + [tuple(x * j for x in tipc)] * 2; k.f += [(q, q + 1, q + 3, q + 2), (q + 2, q + 3, q + 5, q + 4)]; k.m += [m] * 2
    i = len(k.v); w = size * .07; e = c + axis * size * .45; k.v += [tuple(c - u * w), tuple(c + u * w), tuple(e + u * w), tuple(e - u * w)]; k.c += [stamen] * 4; k.f.append((i, i + 1, i + 2, i + 3)); k.m.append(m)

# ------------------------------------------------------------------ cameras: orthographic; width = metres across the 1080 px; lift moves the subject up the frame (share of the width)
CAMS = {}
def camera(name, c, off, ks, sway=None):
    """ks: (frame, target, width, azimuth, elevation, lift), smooth between keys, baked on every frame"""
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.sensor_fit = 'HORIZONTAL'; cd.clip_start = 0.1; cd.clip_end = 900; o = bpy.data.objects.new(name, cd); c.objects.link(o); o.rotation_mode = 'QUATERNION'; last = None; CAMS[name] = (o, ks[0][0], ks[-1][0])
    for (f0, *a), (f1, *b) in zip(ks, ks[1:]):
        for fr in range(f0, f1 + 1):
            u = smooth((fr - f0) / (f1 - f0)); T = Vector(a[0]).lerp(Vector(b[0]), u) + off; W = math.exp(lerp(math.log(a[1]), math.log(b[1]), u)); az, el, li = [lerp(a[i], b[i], u) for i in (2, 3, 4)]; az, el = math.radians(az), math.radians(el)
            back = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))); up = Vector((-math.sin(el) * math.cos(az), -math.sin(el) * math.sin(az), math.cos(el))); right = up.cross(back)
            o.location = T + back * 170 - up * li * W; o.rotation_quaternion = Matrix((right, up, back)).transposed().to_quaternion()
            if last and last.dot(o.rotation_quaternion) < 0: o.rotation_quaternion.negate()
            last = o.rotation_quaternion.copy(); cd.ortho_scale = W; o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr); cd.keyframe_insert('ortho_scale', frame=fr)
    return o
def screen(o, p):                                              # a world point on the 1080 x 1920 frame
    q = o.matrix_world.inverted() @ Vector(p); s = 1080 / o.data.ortho_scale; return [round(540 + q.x * s, 1), round(960 - q.y * s, 1)]

# ------------------------------------------------------------------ raised letters on the model bases
def letters(text, c, font, size, mat_name, place, name):       # place(distance along the base) -> (location, rotation about z); one object per letter
    root = []; x = 0.0; O = []
    for ch in text:
        if ch == ' ': x += size * .38; continue
        cu = bpy.data.curves.new(f'{name} {ch}', 'FONT'); cu.body = ch; cu.size = size; cu.extrude = .035; cu.bevel_depth = .006; cu.align_x = 'LEFT'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(font, check_existing=True); cu.materials.append(M[mat_name])
        o = bpy.data.objects.new(f'{name} {ch}', cu); c.objects.link(o); bpy.context.view_layer.update(); w = o.dimensions.x; O.append((o, x + w / 2, w)); x += w + size * .13
    for o, m, w in O: o.data.align_x = 'CENTER'; at, rz = place(m - x / 2 + size * .06); o.location = at; o.rotation_euler = (math.pi / 2, 0, rz)
    return [o for o, _, _ in O]
