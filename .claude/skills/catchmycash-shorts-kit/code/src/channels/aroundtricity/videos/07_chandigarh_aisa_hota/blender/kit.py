"""Helpers for build_sherla.py: number fields (numpy), silt layers, geometry-node effects (ripples, falling drops, digging, growing streams),
haze, skies and perspective cameras. Blender 5.x. Everything is computed here, nothing is downloaded."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
import lib
from lib import srgb, clamp, smooth, lerp, mat, M

# ------------------------------------------------------------------ number fields
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))
def _hash(ix, iy, s):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def vn(x, y, s=0):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); ix, iy = np.floor(x), np.floor(y); u, v = x - ix, y - iy; u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
    a, b, c, d = _hash(ix, iy, s), _hash(ix + 1, iy, s), _hash(ix, iy + 1, s), _hash(ix + 1, iy + 1, s); return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
def fbm(x, y, s=0, o=4, g=0.5):                                # 0..1, middle 0.5
    t = k = 0.0; a = 1.0
    for i in range(o): t = t + a * vn(np.asarray(x) * 2 ** i + 17.3 * i, np.asarray(y) * 2 ** i - 9.1 * i, s + 31 * i); k += a; a *= g
    return t / k
mixc = lambda a, b, u: np.asarray(a) * (1 - u[..., None]) + np.asarray(b) * u[..., None]
S = lambda h: np.array(srgb(h))

# ------------------------------------------------------------------ meshes from numpy
def mesh_from(name, V, F, c, material, col=None, attrs=None, shade=True):
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); me = bpy.data.meshes.new(name); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), k, np.int32))
    if material: me.materials.append(M[material] if isinstance(material, str) else material)
    if col is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.clip(np.asarray(col, np.float32), 0, 4), np.ones((len(V), 1), np.float32)], 1).ravel())
    for n, x in (attrs or {}).items(): a = me.attributes.new(n, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(x, np.float32).ravel())
    me.polygons.foreach_set('use_smooth', np.full(len(F), bool(shade)))   # a new mesh is smooth unless told otherwise
    me.update(); me.validate(); o = bpy.data.objects.new(name, me); c.objects.link(o); return o
def grid_faces(ny, nx, flip=False, off=0):                     # rows ny, columns nx
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel() + off; q = np.stack([i, i + 1, i + nx + 1, i + nx], 1); return q[:, ::-1] if flip else q

# ------------------------------------------------------------------ the silt layers: one table for every shot, v = 0 (oldest) .. 1 (youngest)
def layers(seed=7, n=4096):
    r = np.random.default_rng(seed); pal = {k: S(h) for k, h in {'black': '#2A211B', 'dark': '#3A2C22', 'brown': '#4C392A', 'umber': '#5E4732', 'olive': '#4B4735', 'tan': '#85694A', 'sand': '#A98C62', 'pale': '#C7AC80'}.items()}
    Z = [(0.00, .17, (.004, .011), {'black': 3, 'dark': 4, 'brown': 3, 'umber': 1.2}), (.17, .33, (.010, .026), {'brown': 2, 'tan': 3, 'sand': 3, 'umber': 2, 'pale': .7}), (.33, .55, (.003, .009), {'black': 2, 'dark': 4, 'olive': 2.4, 'brown': 3, 'tan': .5}), (.55, .70, (.012, .030), {'tan': 3, 'sand': 3, 'brown': 2, 'pale': 1, 'dark': 1}), (.70, .88, (.004, .012), {'dark': 4, 'brown': 3, 'black': 2, 'umber': 2, 'tan': .6}), (.88, 1.01, (.006, .018), {'brown': 3, 'umber': 3, 'olive': 2, 'tan': 1})]
    col, out, grain, v = np.zeros((n, 3)), np.zeros(n), np.zeros(n), 0.0; last = ''
    while v < 1:
        a, b, (t0, t1), w = next(z for z in Z if z[0] <= v < z[1]); ks = [k for k in w if k != last]; p = np.array([w[k] for k in ks]); k = ks[r.choice(len(ks), p=p / p.sum())]; last = k; t = r.uniform(t0, t1) * (1 if k not in ('pale', 'black') else .6)
        i, j = int(v * n), min(n, max(int(v * n) + 1, int((v + t) * n))); col[i:j] = pal[k] * r.uniform(.86, 1.16); out[i:j] = r.uniform(-1, 1); grain[i:j] = {'sand': 1, 'pale': .9, 'tan': .7}.get(k, .15); v += t
    return col, out, grain
LAM, LOUT, LGRAIN = layers()
def lam(v, T=LAM): x = np.clip(v, 0, .99999) * (len(T) - 1); i = np.floor(x).astype(int); u = x - i; q = T[np.minimum(i + 1, len(T) - 1)]; return T[i] * (1 - (u[..., None] if T.ndim > 1 else u)) + q * (u[..., None] if T.ndim > 1 else u)
def layer_image():
    im = bpy.data.images.new('Silt layers', 4, len(LAM), float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; px = np.ones((len(LAM), 4, 4), np.float32); px[..., :3] = LAM[:, None]; im.pixels.foreach_set(px.ravel()); im.pack(); return im

# ------------------------------------------------------------------ node helper
class NG:
    def __init__(s, name, kind='GeometryNodeTree', io=True):
        s.t = bpy.data.node_groups.new(name, kind); s.N, s.L = s.t.nodes, s.t.links
        if io:
            for d in ('INPUT', 'OUTPUT'): s.t.interface.new_socket('Geometry' if kind[0] == 'G' else 'Shader', in_out=d, socket_type='NodeSocketGeometry' if kind[0] == 'G' else 'NodeSocketShader')
            s.i, s.o = s.N.new('NodeGroupInput'), s.N.new('NodeGroupOutput')
    def n(s, t, _in=None, **kw):
        x = s.N.new(t)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (_in or {}).items(): s.put(x.inputs[k], v)
        return x
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.L.new(v, sock)
        else: sock.default_value = v
    def m(s, op, *a):
        x = s.N.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate(a): s.put(x.inputs[i], v)
        return x.outputs[0]
    def v(s, op, *a, out=0):
        x = s.N.new('ShaderNodeVectorMath'); x.operation = op
        for i, v in enumerate(a): s.put(x.inputs[3] if op == 'SCALE' and i == 1 else x.inputs[i], v)
        return x.outputs[out]
    def attr(s, name, t='FLOAT'): x = s.N.new('GeometryNodeInputNamedAttribute'); x.data_type = t; x.inputs['Name'].default_value = name; return x.outputs['Attribute']
    def frame(s): return s.N.new('GeometryNodeInputSceneTime').outputs['Frame']
    def step(s, x, a, b): r = s.N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; s.put(r.inputs['Value'], x); s.put(r.inputs['From Min'], a); s.put(r.inputs['From Max'], b); return r.outputs[0]
    def cmp(s, op, a, b): x = s.N.new('FunctionNodeCompare'); x.data_type = 'FLOAT'; x.operation = op; s.put(x.inputs[0], a); s.put(x.inputs[1], b); return x.outputs[0]
    def xyz(s, x, y, z): c = s.N.new('ShaderNodeCombineXYZ'); [s.put(c.inputs[i], v) for i, v in enumerate((x, y, z))]; return c.outputs[0]
    def sep(s, v): x = s.N.new('ShaderNodeSeparateXYZ'); s.put(x.inputs[0], v); return x.outputs
def modifier(o, ng, name): m = o.modifiers.new(name, 'NODES'); m.node_group = ng.t if isinstance(ng, NG) else ng; return m

# rings that open where a drop lands and die out. impacts: an object whose points carry t0 (frame), amp and the wave speed
def ripples(impacts, n):
    g = NG('Ripples'); F = g.frame(); P = g.n('GeometryNodeInputPosition').outputs[0]; oi = g.n('GeometryNodeObjectInfo', {'Object': impacts}).outputs['Geometry']
    a, b = g.n('GeometryNodeRepeatInput'), g.n('GeometryNodeRepeatOutput'); a.pair_with_output(b); b.repeat_items.clear(); b.repeat_items.new('FLOAT', 'h'); a.inputs['Iterations'].default_value = n; k = a.outputs['Iteration']
    def smp(v, t='FLOAT'): x = g.n('GeometryNodeSampleIndex', data_type=t, domain='POINT'); g.L.new(oi, x.inputs['Geometry']); g.L.new(v, x.inputs['Value']); g.L.new(k, x.inputs['Index']); return x.outputs[0]
    tau = g.m('DIVIDE', g.m('SUBTRACT', F, smp(g.attr('t0'))), 30.0); d = g.v('SUBTRACT', P, smp(P, 'FLOAT_VECTOR')); x, y, _ = g.sep(d); dist = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', x, x), g.m('MULTIPLY', y, y)))
    Rr = g.m('MULTIPLY', tau, smp(g.attr('speed'))); q = g.m('SUBTRACT', dist, Rr); w = g.m('ADD', 0.07, g.m('MULTIPLY', Rr, 0.20)); e = g.m('DIVIDE', q, w); env = g.m('EXPONENT', g.m('MULTIPLY', g.m('MULTIPLY', e, e), -1.0)); wave = g.m('COSINE', g.m('MULTIPLY', q, 34.0))
    amp = g.m('MULTIPLY', smp(g.attr('amp')), g.m('EXPONENT', g.m('MULTIPLY', tau, -1.55))); on = g.m('MULTIPLY', g.cmp('GREATER_THAN', tau, 0.0), g.cmp('LESS_THAN', tau, 2.6)); g.L.new(g.m('ADD', a.outputs['h'], g.m('MULTIPLY', g.m('MULTIPLY', g.m('MULTIPLY', env, wave), amp), on)), b.inputs['h'])
    sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(0.0, 0.0, g.m('MULTIPLY', b.outputs['h'], g.attr('top'))), sp.inputs['Offset']); g.L.new(sp.outputs[0], g.o.inputs[0]); return g
def impacts(name, L, c):                                       # L: (x, y, t0, amp, speed)
    return mesh_points(name, [(x, y, 0) for x, y, *_ in L], c, {'t0': [q[2] for q in L], 'amp': [q[3] for q in L], 'speed': [q[4] for q in L]})
def mesh_points(name, P, c, attrs, vec=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], [])
    for n, x in attrs.items(): me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(x, np.float32))
    for n, x in (vec or {}).items(): me.attributes.new(n, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(x, np.float32).ravel())
    o = bpy.data.objects.new(name, me); c.objects.link(o); return o

# points that fly: position + v*t - g*t*t/2 from frame t0, for `life` seconds, then gone (end < 0) or lying still until frame `end`
def flying(name, collection, align=False):
    g = NG(name); F = g.frame(); tau = g.m('DIVIDE', g.m('SUBTRACT', F, g.attr('t0')), 30.0); life = g.attr('life'); t = g.m('MINIMUM', tau, life); off = g.v('ADD', g.v('SCALE', g.attr('v', 'FLOAT_VECTOR'), t), g.xyz(0.0, 0.0, g.m('MULTIPLY', g.m('MULTIPLY', t, t), g.m('MULTIPLY', g.attr('g'), -0.5))))
    sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(off, sp.inputs['Offset'])
    gone = g.n('FunctionNodeBooleanMath', operation='OR'); g.L.new(g.cmp('LESS_THAN', tau, 0.0), gone.inputs[0]); g.L.new(g.cmp('GREATER_THAN', F, g.attr('end')), gone.inputs[1]); de = g.n('GeometryNodeDeleteGeometry', domain='POINT'); g.L.new(sp.outputs[0], de.inputs['Geometry']); g.L.new(gone.outputs[0], de.inputs['Selection'])
    ci = g.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = collection; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip = g.n('GeometryNodeInstanceOnPoints'); g.L.new(de.outputs[0], ip.inputs['Points']); g.L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True
    fi = g.n('FunctionNodeFloatToInt'); g.L.new(g.attr('pick'), fi.inputs[0]); g.L.new(fi.outputs[0], ip.inputs['Instance Index']); g.L.new(g.attr('size'), ip.inputs['Scale'])
    e2r = g.n('FunctionNodeEulerToRotation'); g.L.new(g.v('ADD', g.attr('rot', 'FLOAT_VECTOR'), g.v('SCALE', g.attr('spin', 'FLOAT_VECTOR'), t)), e2r.inputs[0]); g.L.new(e2r.outputs[0], ip.inputs['Rotation']); g.L.new(ip.outputs[0], g.o.inputs[0]); return g
def fly(name, c, ng, Q):                                        # Q: dicts with p, v, t0, life, end, g, size, pick, rot, spin
    G = lambda k, d: [q.get(k, d) for q in Q]
    o = mesh_points(name, G('p', None), c, {'t0': G('t0', 0), 'life': G('life', 1), 'end': [q.get('end', q['t0'] + q['life'] * 30) for q in Q], 'g': G('g', 0), 'size': G('size', 1), 'pick': G('pick', 0)}, {'v': G('v', (0, 0, 0)), 'rot': G('rot', (0, 0, 0)), 'spin': G('spin', (0, 0, 0))}); modifier(o, ng, 'Fly'); return o

# digging and heaping: every vertex carries k steps (a_i = amount, t_i = frame). cut: nothing stays above top0 - removed. add: the heap grows upwards. Undone after frame `until`
def stages(name, k, cut, dur=9.0, until=1161.0):
    g = NG(name); F = g.frame(); tot = 0.0
    for i in range(k): tot = g.m('ADD', tot, g.m('MULTIPLY', g.attr(f'a{i}'), g.step(F, g.attr(f't{i}'), g.m('ADD', g.attr(f't{i}'), dur))))
    tot = g.m('MULTIPLY', tot, g.cmp('LESS_THAN', F, until)); P = g.n('GeometryNodeInputPosition').outputs[0]; x, y, z = g.sep(P); nz = g.m('MINIMUM', z, g.m('SUBTRACT', g.attr('top0'), tot)) if cut else g.m('ADD', z, tot)
    sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(x, y, nz), sp.inputs['Position']); g.L.new(sp.outputs[0], g.o.inputs[0]); return g
# a strip that grows along its attribute u between frames f0 and f1
def growing(name):
    g = NG(name); F = g.frame(); fr = g.m('DIVIDE', g.m('SUBTRACT', F, g.attr('f0')), g.m('SUBTRACT', g.attr('f1'), g.attr('f0'))); de = g.n('GeometryNodeDeleteGeometry', domain='POINT'); g.L.new(g.i.outputs[0], de.inputs['Geometry']); g.L.new(g.cmp('GREATER_THAN', g.attr('u'), fr), de.inputs['Selection']); g.L.new(de.outputs[0], g.o.inputs[0]); return g
# nothing above / below a height that is keyed inside the group (the corer)
def clip_z(name, below):
    g = NG(name); x, y, z = g.sep(g.n('GeometryNodeInputPosition').outputs[0]); h = g.n('ShaderNodeValue'); h.name = h.label = 'Height'; sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(x, y, g.m('MINIMUM' if below else 'MAXIMUM', z, h.outputs[0])), sp.inputs['Position']); g.L.new(sp.outputs[0], g.o.inputs[0]); return g, h.outputs[0]

# ------------------------------------------------------------------ haze: every outdoor material fades into the air with distance; one node group, keyed per shot
HAZE = {}
def haze_group():
    g = NG('Haze', 'ShaderNodeTree'); cd = g.n('ShaderNodeCameraData'); near, far, top = g.n('ShaderNodeValue'), g.n('ShaderNodeValue'), g.n('ShaderNodeValue'); near.name, far.name, top.name = 'near', 'far', 'most'; near.outputs[0].default_value, far.outputs[0].default_value, top.outputs[0].default_value = 18, 70, .9
    col = g.n('ShaderNodeRGB'); f = g.m('MULTIPLY', g.step(cd.outputs['View Distance'], near.outputs[0], far.outputs[0]), top.outputs[0]); em = g.n('ShaderNodeEmission'); g.L.new(col.outputs[0], em.inputs[0]); mx = g.n('ShaderNodeMixShader'); g.L.new(f, mx.inputs[0]); g.L.new(g.i.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.o.inputs[0]); HAZE.update(tree=g.t, col=col.outputs[0], near=near.outputs[0], far=far.outputs[0], top=top.outputs[0])
def hazed(m):
    nt = m.node_tree; o = nt.nodes['Material Output']; s = o.inputs['Surface'].links[0].from_socket; h = nt.nodes.new('ShaderNodeGroup'); h.node_tree = HAZE['tree']; nt.links.new(s, h.inputs[0]); nt.links.new(h.outputs[0], o.inputs['Surface']); return m
def haze_keys(ks):                                             # (first frame, last frame, colour, near, far, most)
    for a, b, c, n, f, t in ks:
        for q in (a, b):
            for k, v in (('col', (*srgb(c), 1)), ('near', n), ('far', f), ('top', t)): HAZE[k].default_value = v; HAZE[k].keyframe_insert('default_value', frame=q)

def sky(name, low, mid, top, glow, gdir, gpow=9.0, gamt=1.0, cloud=0.35, strength=1.0, below='#0B1F20'):
    w = bpy.data.worlds.new(name); w.use_nodes = True; nt = w.node_tree
    class W(NG):
        def __init__(s): s.t, s.N, s.L = nt, nt.nodes, nt.links
    g = W(); d = g.n('ShaderNodeTexCoord').outputs['Generated']; x, y, z = g.sep(d); r = g.n('ShaderNodeValToRGB'); g.L.new(g.m('ADD', g.m('MULTIPLY', z, 0.5), 0.5), r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0.40, (*srgb(below), 1); e[1].position, e[1].color = 0.505, (*srgb(low), 1)
    for p, c in ((0.62, mid), (0.86, top)): q = e.new(p); q.color = (*srgb(c), 1)
    n = g.n('ShaderNodeTexNoise', {'Scale': 2.6, 'Detail': 9.0, 'Roughness': .56, 'Distortion': .25}); g.L.new(g.v('MULTIPLY', d, (1.0, 1.0, 2.8)), n.inputs['Vector']); f = g.m('MULTIPLY', g.step(n.outputs[0], .42, .68), cloud); mx = g.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); g.L.new(f, mx.inputs[0]); g.L.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.32, .40, .42, 1)
    gv = Vector(gdir).normalized(); dt = g.v('DOT_PRODUCT', d, tuple(gv), out=1); gl = g.m('MULTIPLY', g.m('POWER', g.m('MAXIMUM', dt, 0.0), gpow), g.m('MULTIPLY', gamt, g.m('SUBTRACT', 1.25, g.m('MULTIPLY', g.step(n.outputs[0], .45, .66), .9 if cloud else 0.0)))); em = g.n('ShaderNodeMix', data_type='RGBA', blend_type='ADD'); g.L.new(gl, em.inputs[0]); g.L.new(mx.outputs[2], em.inputs[6]); em.inputs[7].default_value = (*srgb(glow), 1); em.clamp_factor = False
    bg = nt.nodes['Background']; g.L.new(em.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength; return w

# ------------------------------------------------------------------ perspective cameras. A pose = target, distance, azimuth (0 = from the front, + = from the right), elevation, horizontal angle, focus distance
def pchip(X, Y):                                               # a smooth curve through the keys that never overshoots
    n = len(X); h = [X[i + 1] - X[i] for i in range(n - 1)]; d = [(Y[i + 1] - Y[i]) / h[i] for i in range(n - 1)]; m = [0.0] + [0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, n - 1)] + [0.0]
    def f(x):
        x = clamp(x, X[0], X[-1]); i = max(0, min(n - 2, next((k for k in range(n - 1) if x <= X[k + 1]), n - 2))); t = (x - X[i]) / h[i]; return (2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t * t) * Y[i + 1] + (t ** 3 - t * t) * h[i] * m[i + 1]
    return f
def basis(az, el):
    a, e = math.radians(az), math.radians(el); back = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); right = Vector((math.cos(a), math.sin(a), 0)); return right, back.cross(right), back
def aim(P, X, Y, dist, az, el, hfov):                          # the target that puts the point P on pixel X, Y (its distance along the view axis = dist)
    r, u, b = basis(az, el); k = math.tan(math.radians(hfov) / 2) / 540; return Vector(P) - r * ((X - 540) * k * dist) - u * ((960 - Y) * k * dist)
CAMS, CAMF = {}, {}
def camera(name, scene, c, keys, fstop=None):                  # keys: (frame, target, dist, az, el, hfov, focus or None)
    cd = bpy.data.cameras.new(name); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_start, cd.clip_end = 0.02, 600; o = bpy.data.objects.new(name, cd); c.objects.link(o); o.rotation_mode = 'QUATERNION'; X = [k[0] for k in keys]; Z = lambda g: pchip(X, [g(k) for k in keys])
    fx, fy, fz, fd, fa, fe, fh = (Z(lambda k: k[1][0]), Z(lambda k: k[1][1]), Z(lambda k: k[1][2]), Z(lambda k: math.log(k[2])), Z(lambda k: k[3]), Z(lambda k: k[4]), Z(lambda k: k[5])); ff = Z(lambda k: math.log(k[6] or k[2])); last = None
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    for f in range(X[0], X[-1] + 1):
        T, D, r, u, b, h = Vector((fx(f), fy(f), fz(f))), math.exp(fd(f)), *basis(fa(f), fe(f)), fh(f); o.location = T + b * D; q = Matrix((r, u, b)).transposed().to_quaternion()
        if last and last.dot(q) < 0: q.negate()
        CAMF[name, f] = (T + b * D, r, u, b, 540 / math.tan(math.radians(h) / 2)); last = q; o.rotation_quaternion = q; cd.lens = 18 / math.tan(math.radians(h) / 2); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
        if fstop: cd.dof.focus_distance = math.exp(ff(f)); cd.dof.keyframe_insert('focus_distance', frame=f)
    scene.camera = o; CAMS[name] = (o, X[0], X[-1]); return o
def pixel(name, f, p):                                         # a world point on the 1080 x 1920 picture at frame f
    C, r, u, b, k = CAMF[name, f]; d = Vector(p) - C; z = -d.dot(b); return [round(540 + d.dot(r) / z * k, 1), round(960 - d.dot(u) / z * k, 1)]
