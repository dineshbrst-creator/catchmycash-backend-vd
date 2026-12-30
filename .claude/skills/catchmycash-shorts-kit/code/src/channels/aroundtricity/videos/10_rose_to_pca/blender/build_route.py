"""R, the whole way (reel frames 1185-1499): from the Ghaggar back to Chandigarh along the gold thread, then up until the whole channel is in the picture: "wahaan se yahaan tak... kareeb sattar kilometre!"
1 unit = 1 km, x = east, y = north (76.71 E, 30.50 N). The line of the N-Choe and the Ghaggar are the mapped ones (OpenStreetMap, 74 km); rose, stadium, number drops and letters are far too big on purpose; city lights, fields and hills are drawn.
blender -b --python build_route.py  ->  route.blend        An illustration, no survey."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts, land, wet
from land import scene, value, key_values, noise, obj, pos
from wet import *
F0, F1 = 1185, 1500; SC, C = scene('R Route', F0, F1); FR = range(F0, F1 + 1); T, LAND, WA, ST = C['Things'], C['Land'], C['Water'], C['Studio']; q = random.Random(12); HERE = os.path.dirname(os.path.abspath(__file__)); Z = np.load('route.npz'); water_mat(); velvet(); foliage()
COMET, NUM = (1267, 1318), 1313                                  # "wahaan se yahaan tak": a light runs from the rose to the river | "sattar": the number rises
def line(P, step=.12, n=5):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.arange(0, s[-1], step); x, y = np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1]); f = lambda a: np.convolve(np.pad(a, n // 2, 'edge'), np.ones(n) / n, 'valid'); return f(x), f(y), t
cx, cy, cs = line(Z['choe'], .10, 7); GH = Z['ghaggar']; GH = GH[(GH[:, 1] < 24) & (GH[:, 1] > -37)]; gx, gy, gs = line(GH, .15, 9); J = Vector((float(cx[-1]), float(cy[-1]), 0)); LEN = float(cs[-1]); print('line', round(LEN, 1), 'km, ends', [round(v, 2) for v in J])
at = lambda k: (float(np.interp(k, cs, cx)), float(np.interp(k, cs, cy)))
def strip(name, x, y, s, w, z, material, c): tx, ty = np.gradient(x), np.gradient(y); L = np.hypot(tx, ty) + 1e-9; nx, ny = -ty / L, tx / L; W_ = np.broadcast_to(w, x.shape); V = np.stack([np.stack([x + nx * W_ * e, y + ny * W_ * e, np.full(len(x), z + .02 * (1 - e * e))], -1) for e in np.linspace(-1, 1, 5)], 1).reshape(-1, 3); return mesh_from(name, V, grid_faces(len(x), 5), c, material, None, {'along': np.repeat(s, 5), 'side': np.tile(np.linspace(-1, 1, 5), len(x))})

# ------------------------------------------------------------------ the land: fields like a patchwork, green along the water, dark hills in the north-east
m, g, b, o_ = node_mat('Fields'); P_ = pos(g); a = math.radians(33); x, y, z = g.sep(P_); u, v = g.m('ADD', g.m('MULTIPLY', x, math.cos(a)), g.m('MULTIPLY', y, math.sin(a))), g.m('SUBTRACT', g.m('MULTIPLY', y, math.cos(a)), g.m('MULTIPLY', x, math.sin(a)))
def vor(k, feat='F1'): t = g.n('ShaderNodeTexVoronoi', {'Vector': g.xyz(u, g.m('MULTIPLY', v, .62), 0.0), 'Scale': k, 'Randomness': .82}); t.distance = 'CHEBYCHEV'; return t.outputs
def tone(k): cx_, cy_, _ = g.sep(vor(k)[1]); return cx_
big = noise(g, P_, .16, 6.0); fine = noise(g, P_, 3.0, 6.0); f_ = g.m('ADD', g.m('ADD', g.m('MULTIPLY', tone(1.5), .24), g.m('MULTIPLY', tone(3.4), .18)), g.m('ADD', g.m('MULTIPLY', big, .46), g.m('MULTIPLY', fine, .16))); c = ramp_of(g, f_, [(.28, '#123C30'), (.42, '#1C5236'), (.52, '#2F6A3A'), (.62, '#557A3E'), (.74, '#83803F')]); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; bump(g, b, fine, .5, .06); M['fields'] = m
M['hill'] = mat('Hill', (1, 1, 1), 1.0, attr=True); xs, ys = np.linspace(-70, 70, 260), np.linspace(-60, 110, 300); X, Y = np.meshgrid(xs, ys); up = np.clip((Y - (33 - .72 * (X - 8))) / 26, 0, 1); hz = land.soft_hills(X * .55, Y * .55, 430, .16); HZ = up ** 1.1 * (1.0 + 7.5 * hz); col = np.zeros((*X.shape, 3)); base = S('#1F4A35') * (.6 + .8 * hz[..., None]) + S('#3D5C74') * np.clip(up - .35, 0, 1)[..., None] * .5; land.height_mesh('Land', LAND, xs, ys, np.where(up > 0, HZ, 0) - .02, 'fields', col); hills = land.height_mesh('Hills', LAND, xs, ys, np.where(up > .02, HZ + .06, -1.0), 'hill', base)
# ------------------------------------------------------------------ the two waters: olive for the choe under its gold thread, the broad Ghaggar in moonlit steel
m, g, b, o_ = node_mat('Ghaggar'); F = value(g, 'Frame', lambda f: f); x, y, z = g.sep(pos(g)); n0 = noise(g, g.xyz(g.m('ADD', x, g.m('MULTIPLY', F, .012)), g.m('ADD', y, g.m('MULTIPLY', F, .010)), 0.0), 1.4, 5.0); c = mix(g, g.step(n0, .35, .66), S('#46625F'), S('#6F8B84')); g.L.new(c, b.inputs['Base Color']); g.L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .22; b.inputs['Roughness'].default_value = .10; bump(g, b, noise(g, g.xyz(g.m('ADD', x, g.m('MULTIPLY', F, .016)), y, 0.0), 6.0, 3.0), .35, .05); M['ghaggar'] = m
strip('Ghaggar', gx, gy, gs, .34 + .10 * np.sin(gs / 1.7), .05, 'ghaggar', WA); M['bank'] = mat('River bank', S('#6E6A46'), .95, .2, 2.0); strip('Ghaggar bank', gx, gy, gs, .62 + .14 * np.sin(gs / 1.1), .02, 'bank', WA)
m, g, b, o_ = node_mat('Gold thread'); al = sattr(g, 'along')[2]; co_ = value(g, 'Comet', lambda f: lerp(-8, LEN + 14, smooth((f - COMET[0]) / (COMET[1] - COMET[0])) if f < 1400 else ((f - 1400) / 60) % 1.0)); d = g.m('SUBTRACT', co_, al); tail = g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', g.m('MAXIMUM', d, 0.0), -.16)), g.m('GREATER_THAN', d, 0.0)); em = g.n('ShaderNodeEmission', {'Color': (*S('#FFB012'), 1)}); g.L.new(g.m('ADD', 3.4, g.m('MULTIPLY', tail, 10.0)), em.inputs['Strength']); g.L.new(em.outputs[0], o_.inputs['Surface']); M['thread'] = m
R_ = .15; V = np.stack([np.stack([cx - np.gradient(cy) / .1 * R_ * math.cos(t), cy + np.gradient(cx) / .1 * R_ * math.cos(t), .16 + R_ * .9 * math.sin(t) + 0 * cx], -1) for t in np.linspace(0, TAU, 8, endpoint=False)], 1).reshape(-1, 3); n_ = len(cx); thread = mesh_from('Gold thread', V, [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(n_ - 1) for j in range(8)], T, 'thread', None, {'along': np.repeat(cs, 8)})

# ------------------------------------------------------------------ lights: the planned city as a lit grid, towns and villages as small heaps of light
M['lampw'] = mat('Street light', S('#FFD9A0'), .5, emit=5.0); M['lampc'] = mat('White light', S('#DCEBFF'), .5, emit=5.0); LT = bpy.data.collections.new('Light types'); land.PROTO.children.link(LT)
for i, k_ in enumerate(('lampw', 'lampc')): k = Mesh(); k.ball((0, 0, 0), 1, k_, 6, 4); k.build(f'Light {i}', LT)
L = []; a = math.radians(-36); ca, sa = math.cos(a), math.sin(a); O_ = (5.4, 25.4)
def lamp_at(x, y, s=.034): L.append((Vector((x, y, .10 + q.random() * .05)), (0, 0, 0), s * q.uniform(.6, 1.35), 0, 0 if q.random() < .8 else 1))
def incity(x, y): return ((x - 5.6) / 8.5) ** 2 + ((y - 23.8) / 8.0) ** 2 + .35 * math.sin(x * 1.3 + y) * .3 < 1 and Y_h(x, y) <= 0
Y_h = lambda x, y: (y - (31.5 - .72 * (x - 8)))
for i in range(-14, 15):
    for j in range(0, 480):
        t = -12 + j * .05
        for u, v in ((i * .82, t), (t, i * 1.22)):
            x, y = O_[0] + u * ca - v * sa, O_[1] + u * sa + v * ca
            if incity(x, y): lamp_at(x + q.gauss(0, .012), y + q.gauss(0, .012), .021)
for _ in range(9000):
    x, y = q.uniform(-4, 16), q.uniform(14, 33)
    if incity(x, y): lamp_at(x, y, .015)
for x, y, r, n in ((10.8, 14.5, 1.6, 420), (-9.6, -1.8, 2.0, 620), (0.9, 6.4, 1.2, 330), (-15, 9, 1.5, 330), (12, 2, 1.4, 260), (-3, -9.5, 1.0, 200), (7.5, -7, 1.1, 220), (-16, -14, 1.6, 300)) + tuple((q.uniform(-22, 24), q.uniform(-34, 13), q.uniform(.22, .5), q.randrange(24, 64)) for _ in range(95)):
    for _ in range(n): d_ = r * abs(q.gauss(0, .55)); t = q.uniform(0, TAU); lamp_at(x + d_ * math.cos(t), y + d_ * math.sin(t), .020)
lib.points('City lights', L, LAND, lib.scatter('City lights', LT, 0.0)); print('lights', len(L))
TT = bpy.data.collections.new('Groves'); land.PROTO.children.link(TT)
for i, (a_, b_) in enumerate((('#0F3A24', '#2F6A34'), ('#143F26', '#3C7738'), ('#0D3322', '#285E30'))): qq = random.Random(i); k = Mesh(); [k.ball((qq.gauss(0, .5), qq.gauss(0, .5), .35), qq.uniform(.35, .6), 'paint', 8, 5, S(b_) * qq.uniform(.6, 1.0)) for _ in range(6)]; k.build(f'Grove {i}', TT, shade=True)
G_ = []
for _ in range(5200):
    if q.random() < .62: i = q.randrange(len(cx)); o_2 = q.choice((-1, 1)) * (.16 + abs(q.gauss(0, .35))); x, y = float(cx[i]) + o_2, float(cy[i]) + q.gauss(0, .2)
    else: x, y = q.uniform(-26, 28), q.uniform(-36, 30)
    if min(abs(x - float(np.interp(-y, -cy, cx))), 9) < .12: continue
    G_.append((Vector((x, y, -.02)), (0, 0, q.uniform(0, 6)), q.uniform(.07, .17), 0, q.randrange(3)))
lib.points('Trees', G_, LAND, lib.scatter('Groves', TT, 0.0))

# ------------------------------------------------------------------ the giants: rose, number drops, stadium, and the last drop at the river
rx, ry = 6.86, 27.32; A = Vector((-.10, -.80, .60)).normalized(); Q = np.array(A.to_track_quat('Z', 'Y').to_matrix()); rs = [((P2 @ Q.T) + np.array((rx + .5, ry + .4, 3.7)), c2, u2) for P2, c2, u2 in rose_sheets(3.1, n=36, nu=21, nv=31)]; sheets_to_mesh('Rose', rs, T); k = Mesh(); k.tube([Vector((rx + .5, ry + .55, 3.6)), Vector((rx + .45, ry + .8, 2.2)), Vector((rx + .1, ry + .5, 0))], [.16, .13, .18], 12, 'rleaf', S('#3E7A35')); k.build('Stem', T, shade=True); sheets_to_mesh('Rose leaves', spray((rx + .4, ry + .7, 1.5), (-1, -.3, .35), (0, -.4, .9), 2.6, q) + spray((rx + .4, ry + .7, 1.9), (1, -.3, .30), (0, -.4, .9), 2.6, q), T, 'rleaf')
wet.dew('Dew', T, beads_on(rs[8:], q, 130, .03, .13, (0, -1, .3)))
M['coinf'] = mat('Coin face', S('#0E4A3E'), .85, emit=.30); M['coinr'] = mat('Coin rim', S('#FFC63A'), .25, metal=.7, coat=.6, emit=.35); M['coint'] = mat('Coin number', S('#FFFFFF'), .4, emit=1.1); M['pinrod'] = mat('Pin rod', S('#FFC63A'), .3, metal=.6, emit=.5)
def numbered(txt, k_, h, size):                                   # a round sign on a golden pin, over its place on the line
    x, y = at(k_); k = Mesh(); k.lathe([(size * .86, .16), (size * .86, -.06), (size, -.06), (size * 1.02, .06), (size, .24), (size * .86, .24), (size * .86, .16), (.01, .16)], 48, 'coinr'); k.m = ['coinf' if i >= len(k.m) - 49 else m for i, m in enumerate(k.m)]; k.lathe([(.01, -.06), (size, -.06)], 48, 'coinr'); o = k.build('Sign ' + txt, T, shade=False); o.location = (x, y, h); o.rotation_euler = (math.radians(66), 0, 0); cu = bpy.data.curves.new('n' + txt, 'FONT'); cu.body = txt; cu.size = 1.42 * size; cu.extrude = .05; cu.bevel_depth = .02; cu.align_x, cu.align_y = 'CENTER', 'CENTER'; cu.font = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-Bold.ttf'), check_existing=True); cu.materials.append(M['coint']); n = bpy.data.objects.new('n' + txt, cu); T.objects.link(n); n.parent = o; n.location = (0, -.02, .24); k = Mesh(); k.tube([Vector((x, y, .1)), Vector((x, y, h - size * .85))], [.06, .06], 10, 'pinrod'); k.build('Pin ' + txt, T)
numbered('36', 6.1, 3.5, 1.1); numbered('53', 8.8, 2.1, 1.1)
stadium_mats(lambda f: 1.0, lambda f: 1.0, lambda f: 0.0); hold = lib.empty('Stadium', T, (2.63 + 1.35, 21.17 - .1, .12)); hold.scale = (.0118,) * 3; hold.rotation_euler = (0, 0, math.radians(-150))
for o in stadium(T): o.parent = hold
gd = drop('Last drop', T); gd.data.shape_keys.key_blocks['flat'].value = .35
for f in FR:
    r = 1 - smooth((f - 1192) / 16); s = 1.0 * r; h = 1.5 - 1.6 * smooth((f - 1190) / 14); [setattr(o, 'scale', (max(1e-3, s),) * 3) for o in (gd,)]
    for o in (gd,): o.location = (J.x, J.y, h); o.hide_render = r < .02; o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f); o.keyframe_insert('hide_render', frame=f)

# ------------------------------------------------------------------ kilometre lights along the thread and the number
KM = []
for k_ in range(10, 75, 10):
    x, y = at(k_); k = Mesh(); k.lathe([(.01, .62), (.10, .60), (.12, .30), (.05, .12), (.30, .04), (.30, 0)][::1], 20, 'qgold' if 'qgold' in M else 'thread'); o = k.build(f'km {k_}', T, shade=True); o.location = (x, y, .1); f0 = COMET[0] + (COMET[1] - COMET[0]) * (k_ / LEN * .80 + .10)
    for f in FR: s = max(1e-3, 1.5 * settle((f - f0) / 12)); o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
M['gold'] = mat('Gold letters', S('#FFC21A'), .20, metal=.75, coat=.8, emit=.34); font = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-Bold.ttf'), check_existing=True); LETT = []
for txt, size, loc in (('70', 17.0, (15.2, -5.0, 0)), ('KM', 9.6, (15.0, -14.6, 0))):
    cu = bpy.data.curves.new(txt, 'FONT'); cu.body = txt; cu.size = size; cu.extrude = .6; cu.bevel_depth = .10; cu.bevel_resolution = 3; cu.align_x = 'CENTER'; cu.font = font; cu.materials.append(M['gold']); o = bpy.data.objects.new(txt, cu); T.objects.link(o); LETT.append((o, loc))
k = Mesh(); [k.tube([Vector((-2.4 + 4.8 * i / 24, dy + .75 * math.sin(TAU * i / 24), .4)) for i in range(25)], [.60] * 25, 12, 'gold') for dy in (4.2, 7.2)]; o = k.build('About', T, shade=True); LETT.append((o, (4.6, -5.0, 0)))      # the wave sign "about": the font has none
for f in FR:
    for i, (o, loc) in enumerate(LETT): r = settle((f - NUM - 5 * i) / 18) * (1 - smooth((f - 1388 - 3 * i) / 12)); o.rotation_euler = (math.radians(lerp(0, 58, r)), 0, 0); s = max(1e-3, clamp(r * 1.2, 0, 1.06)); o.scale = (s, s, s); o.hide_render = f < NUM + 5 * i or f > 1408; o.location = (loc[0], loc[1], .25); [o.keyframe_insert(p, frame=f) for p in ('rotation_euler', 'scale', 'hide_render')]

# ------------------------------------------------------------------ camera
pose = land.pose_of([(1185, (J.x, J.y + .3, .7), 7.0, 14, 24, 34), (1196, (J.x + .2, J.y + 1.2, .6), 7.6, 10, 23, 34), (1216, (-5.5, -4, .8), 16, -2, 25, 36), (1234, (2.2, 15, 1.4), 15, -4, 22, 36), (1252, (rx + .25, ry - .6, 2.6), 9.6, -5, 15, 34), (1266, (rx + .2, ry - .7, 2.7), 9.2, -4, 14, 34), (1300, (3.6, 0.0, 0), 42, -1, 44, 34), (1318, (4.0, -4.6, 0), 45, 0, 50, 34), (1388, (4.0, -4.2, 0), 43.5, 2, 49, 34), (1440, (4.6, 8.0, 0), 34, 5, 38, 34), (1500, (5.4, 22.0, 1.6), 17, 2, 21, 34)])
co = parts.bake('Camera R', SC, ST, pose, F0, F1, None, (.05, 900))

# ------------------------------------------------------------------ blue hour with the last light on the hills
parts.light('Moon', SC, 'SUN', (-60, -40, 90), (0, 0, 0), 1.5, colour='#AFC8FF', angle=3.0); parts.light('Last light', SC, 'SUN', (-90, 10, 22), (0, 0, 0), 1.7, colour='#FF9E6A', angle=3.0); kk = parts.light('Rose light', SC, 'AREA', (rx - 4, ry - 9, 9), (rx, ry, 3), 900, (4, 4), '#FFF1E2'); k2 = parts.light('Rose rim', SC, 'AREA', (rx + 6, ry + 6, 8), (rx, ry, 3.4), 1000, (4, 4), '#FFB0A0'); ll = parts.light('Letter light', SC, 'AREA', (4, -34, 26), (10, -7, 2), 8200, (16, 8), '#FFF4DA'); ll.visible_glossy = True
SC.world = kit.sky('Blue hour', '#FFB48C', '#7484C0', '#142458', '#FF9A5C', (-1, .35, .04), 6.0, .55, .40, .62, below='#26305A'); kit.haze_group(); [kit.hazed(M[k_]) for k_ in ('fields', 'hill', 'paint', 'ghaggar', 'bank') if k_ in M]; kit.haze_keys([(F0, F1, '#4A5A94', 40, 130, .85)])
key_values(FR); SC['blur'] = '1185-1322,1442-1500'; parts.finish([SC], 'route.blend', samples=96, exposure=.0, clear=24); SC.cycles.transmission_bounces = 12; SC.cycles.max_bounces = 14; bloom(SC, 1.5, .30, .55); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('route.blend'), compress=True); 
json.dump({n: [[round(v, 1) for v in kit.pixel('Camera R', f, p)[:2]] for f in FR] for n, p in {'rose': (rx + .5, ry + .4, 6.6), 'garden': (rx, ry, 0), 's36': (*at(6.1), 4.7), 's53': (*at(8.8), 3.3), 'pca': (3.98, 21.07, .5), 'ghaggar': (J.x, J.y, 0)}.items()}, open('track_R.json', 'w')); print('DONE route')
