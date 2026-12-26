"""O, the hook (reel frames 0-239 and, for the loop, the last twelve frames of the reel): "Chandigarh ko utha kar dekhein, toh neeche kya milega?" The model city at dusk is lifted like a lid, light comes out from under it;
"Ruko!": it falls shut; "Pehle ek hint": a gap opens again and the shadows of people who walk down there cross the table; day breaks, the camera dives onto the Rose Garden and stops exactly on the first picture of map 01.
The answer (a valley) is not shown: the land is flat here, the light hides what is under it. File frame = reel frame + 100 (the loop needs frames before 0).
blender -b --python build_lid.py   ->  lid.blend + lid_points.json        An illustration: houses, trees, lights and walkers are invented."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts
OFF, F0, F1 = 100, -14, 241; SLAM, GAP, SHUT, LAND = 118, 152, 214, 237       # reel frames: the lid hits the table; the gap opens; it closes; the camera stands over the Rose Garden
SC = lib.start(30, F0 + OFF, F1 + OFF); SC.name = 'O Open'
import valley_model as VM
VM.GZ = VM.GZ * .05                                               # the city looks flat, as from a plane: the valley is the answer and comes later
def flat(k):                                                      # heights in the data follow the flat land; the trees of the open land are not there while the city stands
    A = VM_D[k]
    if k == 'tree': A = A[A[:, 5] != 2].copy()
    if k in ('tree', 'bed'): A = A.copy(); A[:, 2] = VM.height(A[:, 0].astype(float), A[:, 1].astype(float))
    return A
VM_D = VM.D; VM.D = {k: flat(k) for k in VM_D.files}
def hop_k(g, out=11.0, back=15.0):                                # everything on the lid jumps when it hits the table: a wave from the front edge to the hills
    a = g.m('MAXIMUM', g.m('SUBTRACT', g.frame(), g.attr('tout')), 0.0); return g.m('ADD', 1.0, g.m('MULTIPLY', g.m('MULTIPLY', .62, g.m('EXPONENT', g.m('MULTIPLY', a, -.20))), g.m('SINE', g.m('MULTIPLY', a, .92))))
VM.city_k = hop_k
from valley_model import *
from flora import *
from kit import pchip, pixel, CAMF, basis
from parts import node_mat, sattr, mix
D = VM.D; col = lambda n: (lambda c: (SC.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); GROUND, CITY, SMALL, WALK, AIRC, SET = col('Land'), col('City'), col('Small things'), col('Walkers'), col('Light and dust'), col('Studio'); materials(); ground_material('ground_city.jpg', 'ground_nature.jpg')
FR = range(F0 + OFF, F1 + OFF + 1); DUSK = []                    # shader values that are 1 at dusk and 0 by day
never = lambda x, y: 9999.0 + 0 * np.asarray(x, float); hit = lambda x, y: SLAM + OFF + (np.asarray(y, float) - Y0) / 5.2

# ------------------------------------------------------------------ dusk: lit windows, street lamps
def lit_windows():
    g = wrap(M['house']); b = g.N['Principled BSDF']; c = sattr(g, 'Col')[0]; r = g.n('ShaderNodeObjectInfo').outputs['Random']; bw = g.n('ShaderNodeRGBToBW'); g.L.new(c, bw.inputs[0]); on = g.m('MULTIPLY', g.m('LESS_THAN', bw.outputs[0], .065), g.m('GREATER_THAN', g.m('FRACT', g.m('MULTIPLY', r, 13.7)), .30)); q = value(g, 'Dusk', 1.0); DUSK.append(q)
    g.L.new(mix(g, g.m('FRACT', g.m('MULTIPLY', r, 5.3)), S('#FF9A2E'), S('#FFD27A')), b.inputs['Emission Color']); g.L.new(g.m('MULTIPLY', g.m('MULTIPLY', on, q), 1.55), b.inputs['Emission Strength'])
    g = wrap(M['wall']); b = g.N['Principled BSDF']; ro = b.inputs['Roughness'].links[0].from_socket; gl = g.m('DIVIDE', g.m('SUBTRACT', .82, ro), .70); u, v, n = g.sep(sattr(g, 'win')[1]); cell = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.xyz(g.m('FLOOR', u), g.m('FLOOR', v), g.m('ADD', g.sep(sattr(g, 'cen')[1])[0], 7.0))}, noise_dimensions='3D').outputs[0]; q = value(g, 'Dusk', 1.0); DUSK.append(q)
    g.L.new(mix(g, cell, S('#FFB049'), S('#FFE7B4')), b.inputs['Emission Color']); g.L.new(g.m('MULTIPLY', g.m('MULTIPLY', g.m('MULTIPLY', gl, g.m('GREATER_THAN', cell, .42)), q), 1.7), b.inputs['Emission Strength'])
lit_windows()
m, g, b, o_ = node_mat('Street lamp'); q_ = value(g, 'Dusk', 1.0); DUSK.append(q_); b.inputs['Base Color'].default_value = (*S('#FFF1CF'), 1); b.inputs['Emission Color'].default_value = (*S('#FFC668'), 1); g.L.new(g.m('MULTIPLY', q_, 9.0), b.inputs['Emission Strength']); M['lamp'] = m
def street_lamps(home):
    c = bpy.data.collections.new('Lamp types'); PROTO.children.link(c); k = Mesh(); k.ball((0, 0, 1.0), .5, 'lamp', 8, 6); k.build('Lamp', c); r = D['rim'].astype(float); mid, L = r.mean(1), np.linalg.norm(r[:, 1] - r[:, 0], axis=1); q = np.random.default_rng(8); n = q.poisson(L / 1.05); P = []
    for (a, b), k_ in zip(r, n):
        for _ in range(k_): P.append(a + (b - a) * q.uniform())
    P = np.array(P); P = P[(np.abs(P[:, 0]) < X1 - .1) & (P[:, 1] > Y0 + .1) & (P[:, 1] < Y1 - .1)]; cell = {tuple(np.round(p / .55).astype(int)): p for p in P}; P = np.array(list(cell.values())); m_ = len(P); stand('Street lamps', home, c, np.c_[P, height(P[:, 0], P[:, 1]) + .05], np.zeros(m_), q.uniform(.075, .10, m_), np.zeros(m_), 0, 0, 'still'); print('street lamps', m_)

# ------------------------------------------------------------------ the lid: the whole block of land with the city on it, hinged at its far end
slab(GROUND, never, never); city(CITY, hit, never, never); small_things(SMALL); street_lamps(CITY); table(SET); hills(SET, -999.0, tree_types())
x, y = np.linspace(X0, X1, 70), np.linspace(Y0, Y1, 170); XX, YY = np.meshgrid(x, y); edge = np.minimum(np.minimum(XX - X0, X1 - XX), np.minimum(YY - Y0, Y1 - YY)); zz = BASE + sm(edge / 1.2) * (.10 + .55 * fbm(XX * .45, YY * .45, 611, 5)); under = mesh_from('Underside', np.stack([XX, YY, zz], -1).reshape(-1, 3), grid_faces(len(y), len(x), True), GROUND, 'soil', attrs={'wob': wobble(XX, YY).ravel(), 'dep': np.full(XX.size, 3.0)})
fnt = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-Bold.ttf'), check_existing=True); cu = bpy.data.curves.new('City name', 'FONT'); cu.body = 'CHANDIGARH'; cu.size = 3.35; cu.extrude = .10; cu.bevel_depth = .025; cu.bevel_resolution = 3; cu.align_x, cu.align_y = 'CENTER', 'CENTER'; cu.space_character = 1.06; cu.font = fnt; cu.resolution_u = 24; M['sign'] = mat('City name', S('#FFF6E0'), .38, coat=.3, emit=.42); cu.materials.append(M['sign']); word = bpy.data.objects.new('City name', cu); GROUND.objects.link(word); word.rotation_euler = (math.pi / 2, 0, 0); word.location = (0, Y0 - .19, BASE * .52)
lid = lib.empty('Lid', SET, (0, Y1, BASE)); bpy.context.view_layer.update(); LEN = Y1 - Y0
for c in (GROUND, CITY, SMALL):
    for o in c.objects:
        if o.parent is None: o.parent = lid; o.matrix_parent_inverse = Matrix.Translation(Vector((0, -Y1, -BASE)))
_open = pchip([-14, -9, 0, 20, 60, 104], [0, 0, 5.3, 7.9, 9.6, 10.4]); _gap = pchip([GAP, GAP + 10, 180, SHUT - 4, SHUT + 7], [0, 5.3, 5.7, 5.5, 0])
def rise(f):                                                      # how far the front edge is off the table, in units, at reel frame f
    if f <= 106: return _open(f) + (.05 * math.sin(f * 1.7) + .04 * math.sin(f * 2.9)) * smooth((f - 0) / 12) * (1 - smooth((f - 96) / 10))
    if f < SLAM: return _open(106) * (1 - ((f - 106) / (SLAM - 106)) ** 2.1)
    if f < GAP: a = f - SLAM; return (1.05 * abs(math.sin(math.pi * a / 6.5)) if a < 6.5 else .34 * abs(math.sin(math.pi * (a - 6.5) / 4.5)) if a < 11 else 0.0)
    return _gap(f) + .06 * math.sin(f * .9) * smooth((f - GAP - 8) / 8) * (1 - smooth((f - SHUT + 6) / 6))
for f in FR: lid.rotation_euler = (-math.asin(rise(f - OFF) / LEN), 0, 0); lid.keyframe_insert('rotation_euler', frame=f)
ceil_ = lambda f, y: rise(f) * (Y1 - y) / LEN                     # clear height under the lid at y

# ------------------------------------------------------------------ the light under the city
POWER = lambda f: smooth(rise(f) / 3.4)
fx, fy = np.linspace(X0 + .5, X1 - .5, 150), np.linspace(Y0 + .6, Y0 + 70, 330); FX, FY = np.meshgrid(fx, fy); dd = np.abs(FX - (axis_x(FY) + .35 * np.sin(FY * .9))) / (1 + .25 * np.sin(FY * 1.7)); rel = .5 * fbm(FX * .5, FY * .5, 630, 5) + .25 * fbm(FX * 2.2, FY * 2.2, 631, 4); FZ = BASE + .03 + (.55 * rel) * sm((dd - .25) / 1.6)
m, g, b, o_ = node_mat('Ground below'); d_ = sattr(g, 'd')[2]; P = g.n('ShaderNodeTexCoord').outputs['Object']; n = g.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 1.6, 'Detail': 7.0, 'Roughness': .6}).outputs[0]; dn = g.m('ADD', d_, g.m('MULTIPLY', g.m('SUBTRACT', n, .5), 1.0)); pw = value(g, 'Power', 0.0); POW = [(pw, lambda f: POWER(f - OFF))]
ex = lambda w: g.m('EXPONENT', g.m('MULTIPLY', g.m('POWER', g.m('DIVIDE', g.m('MAXIMUM', dn, 0.0), w), 2.0), -1.0)); core, near, wide = ex(.55), ex(1.7), ex(6.5); b.inputs['Base Color'].default_value = (*S('#6B4A2C'), 1); b.inputs['Roughness'].default_value = .9
g.L.new(mix(g, core, mix(g, near, S('#FF8A1E'), S('#FFC23F')), S('#FFF3C4')), b.inputs['Emission Color']); g.L.new(g.m('MULTIPLY', g.m('ADD', g.m('ADD', g.m('MULTIPLY', core, 3.4), g.m('MULTIPLY', near, 1.15)), g.m('ADD', g.m('MULTIPLY', wide, .42), .05)), pw), b.inputs['Emission Strength']); M['below'] = m
mesh_from('Ground below', np.stack([FX, FY, FZ], -1).reshape(-1, 3), grid_faces(len(fy), len(fx)), AIRC, 'below', attrs={'d': dd.ravel()})
# glowing air in the gap: thin curtains, one behind the other, so that nothing down there can be made out
m, g, b, o_ = node_mat('Glowing air'); P = g.n('ShaderNodeTexCoord').outputs['Object']; px, py, pz = g.sep(P); n = g.n('ShaderNodeTexNoise', {'Vector': g.v('ADD', g.v('MULTIPLY', P, (.42, .5, .75)), g.xyz(0.0, g.m('MULTIPLY', g.n('ShaderNodeValue').outputs[0], 0.0), 0.0)), 'Scale': 1.0, 'Detail': 4.0}).outputs[0]; pw = value(g, 'Power', 0.0); POW.append((pw, lambda f: POWER(f - OFF)))
sx = g.m('SUBTRACT', 1.0, g.step(g.m('ABSOLUTE', px), 9.0, 16.0)); al = g.m('MULTIPLY', g.m('MULTIPLY', sx, g.m('ADD', .02, g.m('MULTIPLY', n, .34))), pw); em = g.n('ShaderNodeEmission'); em.inputs[0].default_value = (*S('#FFB03A'), 1); em.inputs[1].default_value = .95; tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.L.new(al, mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o_.inputs['Surface']); M['air'] = m
CURT = []
for i, d in enumerate((9.0, 15.0, 22.0, 30.0, 40.0)):
    o = mesh_from(f'Glowing air {i}', [(X0 + .5, 0, 0), (X1 - .5, 0, 0), (X1 - .5, 0, 1), (X0 + .5, 0, 1)], [(0, 1, 2, 3)], AIRC, 'air', shade=False); o.location = (0, Y0 + d, BASE + .03); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; CURT.append(o)
    for f in FR: h = ceil_(f - OFF, Y0 + d) - .5; o.scale = (1, 1, max(.001, h)); o.hide_render = h < .1; o.keyframe_insert('scale', frame=f); o.keyframe_insert('hide_render', frame=f)
# the light on the table in front of the gap. It shines through the lid (linked: only the walkers throw a shadow in it, only the table receives it)
RECV, BLOCK = bpy.data.collections.new('Lit by the gap'), bpy.data.collections.new('Shadows in the gap'); [RECV.objects.link(o) for o in SET.objects if o.name == 'Table']
def beam(name, at, to, angle, colour, soft):
    l = bpy.data.lights.new(name, 'SPOT'); l.color = S(colour); l.spot_size = math.radians(angle); l.spot_blend = 1.0; l.shadow_soft_size = soft; o = bpy.data.objects.new(name, l); AIRC.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.light_linking.receiver_collection = RECV; o.light_linking.blocker_collection = BLOCK; return o
LAMP = beam('Beam', (0, Y0 + 11.5, BASE + 6.9), (0, Y0 - 7, BASE), 128, '#FFB84A', .07)
tc = (.024, .040, .056); M['table'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*tc, 1)      # a little red in the blue table, or gold light on it turns green
lc = np.array([1.0, .50, .10]) / np.array(tc); LAMP.data.color = tuple(lc / lc.max())
for f in FR: LAMP.data.energy = 46000 * POWER(f - OFF); LAMP.data.keyframe_insert('energy', frame=f)

# ------------------------------------------------------------------ the walkers: flat figures between the lamp and the table; only their shadows are seen
M['dark'] = mat('Figure', (.004, .004, .005), 1.0); WY = Y0 + 1.15
def blob(k, pts): i = len(k.v); k.v += [(x, y, z) for y in (-.02, .02) for x, z in pts]; n = len(pts); k.f += [tuple(range(i, i + n)), tuple(range(i + 2 * n - 1, i + n - 1, -1))] + [(i + a, i + n + a, i + n + (a + 1) % n, i + (a + 1) % n) for a in range(n)]; k.m += ['dark'] * (n + 2)
def limb(name, L, r0, r1, root):                                  # a rounded strip that hangs down from its joint
    k = Mesh(); blob(k, [(r0 * math.cos(t), r0 * math.sin(t)) for t in np.linspace(0, math.pi, 9)] + [(r1 * math.cos(t), -L + r1 * math.sin(t)) for t in np.linspace(math.pi, TAU, 9)]); o = k.build(name, WALK); o.parent = root; return o
def outline(name, P, root): k = Mesh(); blob(k, P); o = k.build(name, WALK); o.parent = root; return o
circle = lambda cx, cz, rx, rz, n=20: [(cx + rx * math.cos(TAU * i / n), cz + rz * math.sin(TAU * i / n)) for i in range(n)]
FACE = [(0, .074), (.022, .070), (.040, .058), (.050, .040), (.0525, .022), (.050, .013), (.0625, -.007), (.054, -.0125), (.0565, -.021), (.052, -.026), (.054, -.034), (.047, -.040), (.049, -.053), (.038, -.064), (.016, -.058), (.004, -.072), (.004, -.125), (-.046, -.125), (-.043, -.080), (-.047, -.045), (-.060, -.012), (-.065, .020), (-.058, .047), (-.038, .066), (-.017, .074)]
HAIR = {'plain': [(.051, .036), (.052, .056), (.036, .076), (0, .088), (-.036, .080), (-.064, .056), (-.076, .020), (-.070, -.018), (-.056, -.040), (-.044, -.030), (-.022, .010), (.006, .022), (.030, .040)],
        'kurta': [(.050, .040), (.044, .064), (.018, .084), (-.022, .087), (-.058, .068), (-.079, .030), (-.083, -.012), (-.074, -.052), (-.058, -.088), (-.040, -.088), (-.026, -.040), (-.010, .010), (.020, .038)],
        'child': [(.052, .030), (.054, .058), (.036, .082), (0, .094), (-.042, .084), (-.070, .054), (-.078, .010), (-.066, -.028), (-.044, -.026), (-.016, .010), (.022, .026)],
        'turban': [(.055, .018), (.074, .032), (.078, .054), (.062, .086), (.034, .112), (.004, .119), (-.038, .106), (-.074, .078), (-.090, .042), (-.084, .004), (-.064, -.022), (-.046, -.016), (-.014, .008), (.026, .016)]}; HAIR['jogger'] = HAIR['kurta'][:7] + [(-.060, -.040), (-.036, -.030), (-.010, .010), (.020, .038)]
BODY = {'plain': [(-.052, -.03), (.056, -.03), (.060, .06), (.066, .15), (.076, .24), (.060, .300), (.030, .326), (-.030, .330), (-.064, .306), (-.078, .240), (-.070, .150), (-.056, .06)], 'kurta': [(-.062, -.03), (.060, -.03), (.050, .07), (.050, .12), (.074, .205), (.066, .262), (.044, .304), (.020, .326), (-.030, .328), (-.056, .306), (-.066, .240), (-.058, .150), (-.050, .09)]}
def person(name, H, x0, way, phase, kind, cycle=27.0, stride=.86, WY=WY):  # way = +1 walks to the right; joints from plain sine curves: hip, knee, shoulder, elbow
    root = lib.empty(name, WALK, (x0, WY, BASE + .02)); L1, L2, FT = .245 * H, .245 * H, .035 * H; body = lib.empty(name + ' body', WALK, parent=root); T = {}; run, lady = kind == 'jogger', kind in ('kurta', 'jogger'); sc = lambda P, k=1.0: [(a * H * k, b * H * k) for a, b in P]; slim = .86 if lady else 1.0
    for s in 'ab': T['th' + s] = limb(f'{name} thigh {s}', L1, .060 * H * slim, .044 * H * slim, body); T['sh' + s] = limb(f'{name} shin {s}', L2, .043 * H * slim, .027 * H, T['th' + s]); T['sh' + s].location = (0, 0, -L1); T['ft' + s] = outline(f'{name} foot {s}', sc([(-.038, .016), (.024, .024), (.060, .002), (.094, -.010), (.100, -.030), (-.036, -.030)]), T['sh' + s]); T['ft' + s].location = (0, 0, -L2)
    big = 1.22 if kind == 'child' else 1.06; up = outline(name + ' torso', sc(BODY['kurta' if lady else 'plain']), body); hd = lib.empty(name + ' head', WALK, (.012 * H, 0, (.442 + (.020 if kind == 'child' else 0)) * H), up); outline(name + ' face', sc(FACE, big), hd); outline(name + ' hair', sc(HAIR[kind], big), hd)
    if kind == 'turban': outline(name + ' beard', sc([(.050, -.030), (.052, -.060), (.036, -.100), (.006, -.112), (-.014, -.080), (-.010, -.040)], big), hd)
    if kind == 'jogger': T['tail'] = outline(name + ' ponytail', sc([(.006, .012), (.014, -.030), (.010, -.090), (-.010, -.150), (-.026, -.110), (-.030, -.050), (-.018, .006)]), hd); T['tail'].location = (-.074 * H, 0, .046 * H)
    if kind == 'kurta': T['tail'] = outline(name + ' plait', sc([(.012, .010), (.016, -.060), (.014, -.130), (.010, -.200), (.018, -.236), (-.002, -.262), (-.018, -.232), (-.010, -.200), (-.018, -.130), (-.018, -.060), (-.014, .010)]), hd); T['tail'].location = (-.068 * H, 0, -.052 * H); T['skirt'] = outline(name + ' kurta', sc([(-.054, .09), (.050, .09), (.066, .02), (.082, -.10), (.096, -.225), (-.100, -.225), (-.088, -.10), (-.070, .02)]), body)
    if kind == 'child': outline(name + ' bag', sc([(-.060, .30), (-.150, .275), (-.165, .12), (-.150, .06), (-.056, .06)]), up)
    sh = .285 * H
    for s in 'ab': T['ua' + s] = limb(f'{name} arm {s}', .165 * H, .032 * H * slim, .025 * H * slim, up); T['ua' + s].location = (-.004 * H, 0, sh); T['fa' + s] = limb(f'{name} forearm {s}', .165 * H, .024 * H * slim, .019 * H, T['ua' + s]); T['fa' + s].location = (0, 0, -.165 * H)
    if kind == 'turban': T['stick'] = limb(name + ' stick', .47 * H, .010 * H, .008 * H, T['fab']); T['stick'].location = (0, 0, -.170 * H)
    A, B = (34, 78) if run else (20, 46) if kind in ('kurta', 'child', 'turban') else (24, 52)
    for f in FR:
        t = (f - OFF - GAP) / cycle * TAU * (1.35 if run else 1) + phase; z = []
        for s, ph in (('a', t), ('b', t + math.pi)):
            u = ph % TAU; hip = A * math.cos(u) + (6 if run else 2); knee = (16 if run else 5) + B * math.exp(-((u - 1.38 * math.pi) / .62) ** 2) + 9 * math.exp(-((u - .28 * math.pi) / .5) ** 2); h1, h2 = math.radians(hip), math.radians(hip - knee); T['th' + s].rotation_euler = (0, -h1, 0); T['sh' + s].rotation_euler = (0, math.radians(knee), 0); T['ft' + s].rotation_euler = (0, math.radians((hip - knee) * .72), 0); z.append(L1 * math.cos(h1) + L2 * math.cos(h2) + .03 * H)
            arm = (30 if run else 23) * math.cos(u + math.pi); T['ua' + s].rotation_euler = (0, -math.radians(arm + 3), 0); T['fa' + s].rotation_euler = (0, -math.radians(82 if run else 20 + 11 * math.sin(u)), 0)
            for k_ in ('th', 'sh', 'ft', 'ua', 'fa'): T[k_ + s].keyframe_insert('rotation_euler', frame=f)
        if 'stick' in T: T['stick'].rotation_euler = (0, math.radians(20 + 11 * math.sin((t + math.pi) % TAU)) + math.radians(23 * math.cos(t + TAU) * .75), 0); T['stick'].keyframe_insert('rotation_euler', frame=f)
        if 'tail' in T: T['tail'].rotation_euler = (0, math.radians((46 + 18 * math.sin(2 * t)) if run else (5 + 6 * math.sin(2 * t))), 0); T['tail'].keyframe_insert('rotation_euler', frame=f)
        if 'skirt' in T: T['skirt'].rotation_euler = (0, math.radians(3.5 * math.sin(2 * t)), 0); T['skirt'].keyframe_insert('rotation_euler', frame=f)
        up.rotation_euler = (0, math.radians(9 if run else 3.0), 0); body.location = (0, 0, max(z) + (.035 * H * abs(math.sin(t)) if run else 0)); body.keyframe_insert('location', frame=f)
        x = x0 + way * (f - OFF - GAP) / cycle * stride * H * (1.9 if run else 1); root.location = (x, WY, BASE + .02); root.scale = (way, 1, 1); root.keyframe_insert('location', frame=f)
    return root
def dog(name, H, x0, way, phase, cycle=20.0, stride=1.5):          # a street dog: long legs, deep chest, pointed ears, curled tail
    root = lib.empty(name, WALK, (x0, WY + .25, BASE + .02)); body = lib.empty(name + ' body', WALK, (0, 0, .60 * H), root); q = lambda P: [(a * H, b * H) for a, b in P]; outline(name + ' trunk', q([(-.46, .06), (-.47, .16), (-.36, .225), (-.10, .215), (.14, .235), (.30, .33), (.42, .40), (.50, .30), (.42, .14), (.36, -.02), (.22, -.075), (.02, -.03), (-.18, .035), (-.34, .02)]), body); hd = lib.empty(name + ' head', WALK, (.46 * H, 0, .38 * H), body)
    outline(name + ' skull', q([(-.13, -.10), (-.12, .06), (-.03, .125), (.07, .105), (.13, .050), (.27, .010), (.285, -.030), (.245, -.062), (.10, -.085), (.02, -.13)]), hd); outline(name + ' ears', q([(-.10, .07), (-.115, .235), (-.015, .125), (.005, .220), (.060, .09)]), hd); tail = outline(name + ' tail', q([(.03, -.03), (-.09, .07), (-.13, .20), (-.08, .31), (.02, .33), (.055, .26), (0, .275), (-.055, .24), (-.075, .17), (-.03, .07), (.06, .02)]), body); tail.location = (-.42 * H, 0, .16 * H); T = {}
    for i, (px_, ph) in enumerate(((.30, 0), (.35, math.pi), (-.36, 2.2), (-.41, 2.2 + math.pi))): a = limb(f'{name} leg {i}', .31 * H, .066 * H, .036 * H, body); a.location = (px_ * H, 0, .03 * H); b_ = limb(f'{name} paw {i}', .31 * H, .035 * H, .028 * H, a); b_.location = (0, 0, -.31 * H); T[i] = (a, b_, ph)
    for f in FR:
        t = (f - OFF - GAP) / cycle * TAU + phase
        for a, b_, ph in T.values(): u = (t + ph) % TAU; a.rotation_euler = (0, -math.radians(22 * math.cos(u)), 0); b_.rotation_euler = (0, math.radians(8 + 44 * math.exp(-((u - 1.4 * math.pi) / .7) ** 2)), 0); a.keyframe_insert('rotation_euler', frame=f); b_.keyframe_insert('rotation_euler', frame=f)
        tail.rotation_euler = (0, math.radians(10 * math.sin(3 * t)), 0); tail.keyframe_insert('rotation_euler', frame=f); hd.rotation_euler = (0, math.radians(4 * math.sin(2 * t)), 0); hd.keyframe_insert('rotation_euler', frame=f); root.location = (x0 + way * (f - OFF - GAP) / cycle * stride * H, WY + .25, BASE + .02); root.scale = (way, 1, 1); root.keyframe_insert('location', frame=f)
    return root
person('Lady in a kurta', 3.05, -5.4, 1, .4, 'kurta', 27.0, .74); person('Child', 2.05, -3.3, 1, 1.9, 'child', 18.2, .74); person('Man', 3.3, 8.7, -1, 2.0, 'plain', 27.0, .82); dog('Dog', 1.35, 6.1, -1, .7, 20.0, 1.38); person('Gentleman with a stick', 3.2, -10.2, 1, 3.6, 'turban', 33.0, .74); person('Runner', 3.1, 16.8, -1, 1.1, 'jogger'); person('Deep man', 3.1, 9.0, -1, 1.0, 'plain', 29.0, .8, Y0 + 19); person('Deep lady', 2.9, -11.0, 1, 2.6, 'kurta', 29.0, .72, Y0 + 19)
for o in WALK.objects:
    if o.type == 'MESH': o.visible_diffuse = False; o.visible_glossy = False; o.name.startswith('Deep') or BLOCK.objects.link(o)
    if o.type == 'MESH':
        for f, h in ((F0 + OFF, True), (GAP + OFF - 2, False), (SHUT + 9 + OFF, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)

# ------------------------------------------------------------------ petals and leaves drift out of the gap and lie down on the table; sparks rise; dust when the lid falls
flora_materials(); PT = bpy.data.collections.new('Petal types'); SP = bpy.data.collections.new('Spark types'); PROTO.children.link(PT); PROTO.children.link(SP)
for i in range(4):
    k = Mesh(); q = random.Random(i); rose_petal(k, 0, .50, .95, (.35, .55, .75, .2)[i], (.95, .85, .8, 1.0)[i], (.1, .2, .28, .05)[i], S('#E23A5E'), S('#FFC2C6'), q); mid = np.mean(k.v, 0); k.v = [tuple(np.array(v) - mid) for v in k.v]; k.build(f'P{i} petal', PT, shade=True)
for i, (a, b) in enumerate((('#2F6F2E', '#8DC453'), ('#7F8F22', '#F0C840'))): k = Mesh(); leaf_sheet(k, (-.55, 0, 0), 0.0, 1.1, .27, .16, .30 + .1 * i, a, b, fold=.35); k.build(f'P{4 + i} leaf', PT, shade=True)
k = Mesh(); star(k, (0, 0, 0), (0, 0, 1), .52, seed=2); k.build('P6 blossom', PT, shade=True); M['spark'] = mat('Spark', S('#FFB03A'), .5, emit=1.0); [setattr(n.inputs['Emission Strength'], 'default_value', 5.0) for n in M['spark'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED']; k = Mesh(); k.ball((0, 0, 0), .5, 'spark', 8, 6); k.build('Spark', SP)
q = random.Random(77); Q, SPK = [], []; TABLE = BASE + .10
def toss(p, v, g, t0, size, pick, end=9999, tail=None):           # flies until it touches the table, lies there flat until frame `end`
    T = (v[2] + math.sqrt(max(0, v[2] ** 2 + 2 * g * max(.01, p[2] - TABLE)))) / g; sp = tuple(q.uniform(-4, 4) for _ in range(3)); ld = (q.choice((0, math.pi)) + q.uniform(-.25, .25), q.uniform(-.25, .25), q.uniform(0, TAU)); Q.append(dict(p=p, v=v, t0=t0, life=T, end=end, g=g, size=size, pick=pick, rot=tuple(a - b * T for a, b in zip(ld, sp)), spin=sp)); return (p[0] + v[0] * T, p[1] + v[1] * T, TABLE), t0 + T * 30
def shower(n, a, b, until, low=False):                                        # n petals between reel frames a and b
    for _ in range(n):
        f = q.uniform(a, b); h = max(.5, ceil_(f, Y0 + 1.5)); x = q.triangular(-15, 15, 0) if not low else q.choice((-1, 1)) * q.uniform(7.5, 13); p = (x, Y0 + q.uniform(-.3, 2.0), BASE + (q.uniform(.15, .9) * h if not low else q.uniform(.1, .5))); v = (x * .10 + q.uniform(-1.8, 1.8), -q.uniform(3.5, 12), q.uniform(1.0, 6.0) * (.45 if low else 1)); g = q.uniform(3.0, 5.0); s, pk = q.uniform(.85, 1.45), q.choice((0, 1, 2, 3, 0, 1, 4, 5, 6)); at_, t1 = toss(p, v, g, f + OFF, s, pk, (until or 9899) + OFF)
        if until and t1 < until + OFF: dx = at_[1] - Y0; toss(at_, (at_[0] * .12 + q.uniform(-2, 2), -q.uniform(4, 9), q.uniform(5, 10) * math.exp(dx / 26)), 16.0, until + OFF + .01 + max(0, -dx) * .12, s, pk)
        elif until: Q[-1]['end'] = 9999
shower(96, -7, 100, SLAM); shower(12, GAP + 3, SHUT - 24, None, True)
for _ in range(46): x = q.uniform(-16, 16); toss((x, Y0 - .3, BASE + .3), (x * .35 + q.uniform(-3, 3), -q.uniform(6, 20), q.uniform(4, 11)), 15.0, SLAM + OFF + q.uniform(0, 1.5), q.uniform(.8, 1.35), q.choice((0, 1, 2, 3, 4, 5, 6)))
for a, b, n in ((-6, 104, 210), (GAP + 2, SHUT - 6, 60)):
    for _ in range(n): f = q.uniform(a, b); x = q.triangular(-15.5, 15.5, 0); SPK.append(dict(p=(x, Y0 + q.uniform(-.4, 6), BASE + .1), v=(q.uniform(-1.4, 1.4) + x * .05, -q.uniform(.8, 5.5), q.uniform(1.5, 6.5)), t0=f + OFF, life=q.uniform(1.0, 2.2), g=-q.uniform(0, 1.2), size=q.uniform(.06, .13), pick=0))
for o in (kit.fly('Petals', AIRC, kit.flying('Petals', PT), Q), kit.fly('Sparks', AIRC, kit.flying('Sparks', SP), SPK)):   # a lasting number for every piece: without it motion blur draws lines between different pieces
    n = len(o.data.vertices); a_ = o.data.attributes.new('id', 'INT', 'POINT'); a_.data.foreach_set('value', np.arange(n, dtype=np.int32) + 1)
for o in [bpy.data.objects['Sparks'], *SP.objects]: o.cycles.use_motion_blur = False
m, g, b, o_ = node_mat('Dust'); P = g.n('ShaderNodeTexCoord').outputs['Object']; px, py, pz = g.sep(P); fd, sd = sattr(g, 'fade', 'OBJECT')[2], sattr(g, 'seed', 'OBJECT')[2]; rr = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', px, px), g.m('MULTIPLY', py, py))); n = g.n('ShaderNodeTexNoise', {'Vector': g.v('ADD', P, g.xyz(sd, sd, sd)), 'Scale': 3.0, 'Detail': 6.0, 'Roughness': .62}).outputs[0]; al = g.m('MULTIPLY', g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.step(rr, .08, .5)), g.step(n, .32, .70)), fd); al = g.m('MULTIPLY', al, g.step(g.sep(g.n('ShaderNodeNewGeometry').outputs['Position'])[2], BASE + .12, BASE + 2.0)); b.inputs['Base Color'].default_value = (*S('#D8C3A2'), 1); b.inputs['Roughness'].default_value = 1.0; b.inputs['Emission Color'].default_value = (*S('#E3B98A'), 1); b.inputs['Emission Strength'].default_value = .16; tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.L.new(al, mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(b.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o_.inputs['Surface']); M['dust'] = m; DUST = []
for i in range(44):
    side = 0 if i < 28 else 1 if i < 36 else -1; x = -17 + 34 * (i + .5) / 28 if side == 0 else side * (X1 + .4); y = Y0 - .4 if side == 0 else Y0 + 3 + ((i - 28) % 8) * 4.2; o = mesh_from(f'Dust {i}', [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], AIRC, 'dust', shade=False); o['fade'] = 0.0; o['seed'] = i * 3.7; o.visible_shadow = False; out = q.uniform(5, 10); up_ = q.uniform(.8, 2.2); big = q.uniform(5.5, 8.5); DUST.append(o)
    for f in range(SLAM - 1, SLAM + 36):
        a = f - SLAM; u = 1 - math.exp(-max(0, a) / 7.5); d_ = out * u; o.location = (x + (side * d_ if side else x * .02 * d_), y - (0 if side else d_), BASE + .7 + up_ * u); s_ = 1.4 + big * u; o.scale = (s_, s_, s_); o['fade'] = 0.0 if a < 0 else .80 * max(0, 1 - a / 33) ** 1.5; o.hide_render = a < 0 or a > 32
        for k_ in ('location', 'scale', '["fade"]', 'hide_render'): o.keyframe_insert(k_, frame=f + OFF)

# ------------------------------------------------------------------ camera: (reel frame, target, width of the picture at the target, azimuth, elevation, horizontal lens angle)
ROSE = D['pt_rose']; MAPH = 2 * math.degrees(math.atan(math.tan(math.radians(10)) * 9 / 16)); END = ((float(ROSE[0]), float(ROSE[1]), 0.0), 5.60, 0, 90, MAPH)      # 560 m wide, 20 degree lens: frame 0 of map 01
CAM = [(-14, (.7, -33.5, 1.2), 38, 25, 25, 34), (0, (.6, -34.0, 1.7), 36.5, 23, 24, 34), (44, (.4, -36.0, 2.6), 32.5, 15, 21, 34), (84, (.1, -38.5, 2.2), 28, 8, 17.5, 34), (105, (.0, -40.0, -.3), 19.5, 4, 11.5, 34), (118, (.0, -40.6, -1.0), 21.5, 2, 15.5, 34), (138, (.0, -41.3, -1.2), 21.0, -2, 24, 34), (160, (.0, -42.4, -1.6), 18.4, -3, 24.5, 34), (204, (-.2, -42.7, -1.7), 17.7, -6, 25.5, 34), (212, (.2, -40.5, -1.6), 18.6, -6, 30, 33), (225, (3.0, -8.0, 0), 25.0, -5, 57, 23), (LAND, *END), (F1, *END)]
def basis_euler(f): r, u, b = basis(FN[4](f), FN[5](f)); return Matrix((r, u, b)).transposed().to_euler()
X = [k[0] for k in CAM]; FN = [pchip(X, v) for v in ([k[1][0] for k in CAM], [k[1][1] for k in CAM], [k[1][2] for k in CAM], [math.log(k[2]) for k in CAM], [k[3] for k in CAM], [k[4] for k in CAM], [k[5] for k in CAM])]
def pose(ff):
    f = ff - OFF; w, h = math.exp(FN[3](f)), FN[6](f); a = f - SLAM; sh = .42 * math.exp(-a / 4.2) if a >= 0 else 0.0
    return (FN[0](f) + sh * .5 * math.sin(a * 2.7), FN[1](f), FN[2](f) + sh * math.cos(a * 2.2)), w / (2 * math.tan(math.radians(h) / 2)), FN[4](f), FN[5](f), h, None
cam = parts.bake('Camera O', SC, SET, pose, F0 + OFF, F1 + OFF, 3.2, (.5, 4000))
for o in DUST: o.rotation_euler = basis_euler(SLAM + 12)

# ------------------------------------------------------------------ sky and sun: dusk until the camera takes off, then morning
day = lambda ff: smooth((ff - OFF - 208) / 24); LOWD = '#FFC08A'; w = soft_sky('Dusk', 1.0, '#123B57', '#4F8E9C', .20); r_ = next(n for n in w.node_tree.nodes if n.type == 'VALTORGB'); ramp_ = r_.color_ramp; [ramp_.elements.remove(ramp_.elements[-1]) for _ in range(2)]; ramp_.elements[0].position = .500; ramp_.elements[0].color = (*srgb(LOWD), 1)
for p_, c_ in ((.511, '#F4AD8C'), (.524, '#A9A4B6'), (.545, '#5C90AE'), (.60, '#2A6E98'), (.74, '#16486F'), (.92, '#0C2A48')): q = ramp_.elements.new(p_); q.color = (*srgb(c_), 1)
SC.world = w; bg = w.node_tree.nodes['Background']
far_haze('table', LOWD, 46, 112, 1.0, 70); far_haze('hill', LOWD, 50, 122, .72)
sun = parts.light('Sun', SC, 'SUN', (-62, -46, 52), (0, 0, 0), 4.7, colour='#FFEDD0', angle=.8)
fill = parts.light('Front light', SC, 'AREA', (-26, Y0 - 46, 22), (0, Y0, -2), 0, size=(34, 20), colour='#FFEBD6', glossy=False)
for f in FR:
    d = day(f); fill.data.energy = 14000 * (1 - d); fill.data.keyframe_insert('energy', frame=f); s = lerp(.50, .95, d); bg.inputs[1].default_value = s; bg.inputs[1].keyframe_insert('default_value', frame=f); sun.data.energy = lerp(.60, 4.7, d); sun.data.color = [lerp(a, b, d) for a, b in zip(S('#A9C9F2'), S('#FFEDD0'))]; sun.data.keyframe_insert('energy', frame=f); sun.data.keyframe_insert('color', frame=f)
key_values(FR, POW + [(q, lambda f: 1 - day(f)) for q in DUSK] + [(q, lambda f: 1.0) for q in AIR['amount']] + [(q, lambda f: lerp(.50, .95, day(f))) for q in AIR['power']])
SC['blur'] = f'{OFF + 106}-{OFF + 124},{OFF + 210}-{OFF + 236}'; parts.finish([SC], 'lid.blend', exposure=.20, clear=48)
gap = {str(f - OFF): [*pixel('Camera O', f, (0, Y0, BASE + rise(f - OFF) * .5)), round(rise(f - OFF), 3)] for f in FR}
edge = {str(f - OFF): [pixel('Camera O', f, (-6.0, Y0 + .6, BASE)), pixel('Camera O', f, (6.0, Y0 + .6, BASE))] for f in FR}
json.dump({'gap': gap, 'edge': edge}, open(os.path.join(HERE, 'lid_points.json'), 'w'), separators=(',', ':'))
for f in (0, 40, 80, 106, 118, 130, 170, 204, 225, 240): print(f, {k: [round(v) for v in pixel('Camera O', f + OFF, p)] for k, p in (('table edge', (0, Y0, BASE)), ('lid edge', (0, Y0, BASE + rise(f))), ('left', (X0, Y0, BASE)), ('right', (X1, Y0, BASE)), ('far end', (0, Y1, 0)), ('rose', tuple(map(float, ROSE))))}, 'rise', round(rise(f), 2))
